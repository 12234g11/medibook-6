
import logging
import requests
import mysql.connector

from db import get_db_connection

from config import (
    PATIENT_SERVICE_URL,
    DOCTOR_SERVICE_URL,
    BILLING_SERVICE_URL,
    NOTIFICATION_SERVICE_URL,
    REQUEST_TIMEOUT
)


logger = logging.getLogger(__name__)


# Custom Booking Exception
class BookingError(Exception):

    def __init__(self, code, message, status, may_have_committed=False):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status
        # True when a remote write may have succeeded even though the caller
        # did not receive a reliable success response (for example, a timeout).
        self.may_have_committed = may_have_committed


# Step 1: Validate Booking Request
def validate_booking(data):

    required_fields = [
        "patient_id",
        "doctor_id",
        "slot_id",
        "reason"
    ]

    if not isinstance(data, dict):
        raise BookingError(
            "VALIDATION_ERROR",
            "Request body must be a JSON object",
            400
        )

    for field in required_fields:
        if field not in data:
            raise BookingError(
                "VALIDATION_ERROR",
                f"{field} is required",
                400
            )

    for field in ["patient_id", "doctor_id", "slot_id"]:

        if type(data[field]) is not int or data[field] <= 0:
            raise BookingError(
                "VALIDATION_ERROR",
                f"{field} must be a positive integer",
                400
            )

    if not isinstance(data["reason"], str):
        raise BookingError(
            "VALIDATION_ERROR",
            "Reason must be a string",
            400
        )

    if len(data["reason"]) > 255:
        raise BookingError(
            "VALIDATION_ERROR",
            "Reason must not exceed 255 characters",
            400
        )

    return data


# Helper: Call Another Service
def call_service(method, url, expected_status=200,
                 require_json=True, **kwargs):
    method = method.upper()
    is_write = method in {"POST", "PUT", "PATCH", "DELETE"}

    try:
        response = requests.request(
            method,
            url,
            timeout=REQUEST_TIMEOUT,
            **kwargs
        )

    except requests.exceptions.Timeout as error:
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "A required service timed out",
            503,
            may_have_committed=is_write
        ) from error

    except requests.exceptions.ConnectionError as error:
        # A refused connection means the remote application did not accept
        # the request. A reset/lost connection may happen after a write was
        # committed, so treat write requests as ambiguous in that case.
        message = str(error).lower()
        connection_refused = (
            "connection refused" in message
            or "actively refused" in message
            or "failed to establish a new connection" in message
        )
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "A required service is unavailable",
            503,
            may_have_committed=is_write and not connection_refused
        ) from error

    except requests.exceptions.RequestException as error:
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "A required service is unavailable",
            503,
            may_have_committed=is_write
        ) from error

    if response.status_code == expected_status:

        if not require_json:
            return None

        try:
            result = response.json()

            if not isinstance(result, dict):
                raise ValueError("Expected JSON object")

            return result

        except ValueError as error:
            raise BookingError(
                "SERVICE_UNAVAILABLE",
                "Invalid response from another service",
                503,
                may_have_committed=is_write
            ) from error

    if response.status_code in (404, 409):

        try:
            result = response.json()
            error_body = result.get("error", {})

            if not isinstance(error_body, dict):
                raise ValueError("Invalid error format")

        except (ValueError, AttributeError) as error:
            raise BookingError(
                "SERVICE_UNAVAILABLE",
                "Invalid response from another service",
                503,
                may_have_committed=is_write
            ) from error

        default_code = (
            "NOT_FOUND"
            if response.status_code == 404
            else "INVALID_STATUS"
        )

        code = error_body.get("code", default_code)
        raise BookingError(
            code,
            error_body.get("message", "Request failed"),
            response.status_code,
            may_have_committed=(is_write and code == "INVOICE_EXISTS")
        )

    raise BookingError(
        "SERVICE_UNAVAILABLE",
        "A required service failed to process the request",
        503,
        may_have_committed=is_write and response.status_code >= 500
    )


# Step 2: Verify Patient
def verify_patient(patient_id):

    return call_service(
        "GET",
        f"{PATIENT_SERVICE_URL}/api/patients/{patient_id}"
    )


# Step 3: Verify Slot and Doctor
def verify_slot(slot_id, doctor_id):

    slot = call_service(
        "GET",
        f"{DOCTOR_SERVICE_URL}/api/slots/{slot_id}"
    )

    if not all(key in slot for key in ("doctor_id", "slot_id", "slot_date", "start_time")):
        raise BookingError("SERVICE_UNAVAILABLE", "Invalid slot response", 503)

    if slot["doctor_id"] != doctor_id:
        raise BookingError(
            "VALIDATION_ERROR",
            "Slot does not belong to the selected doctor",
            400
        )

    return slot


# Retrieve Doctor Details
def get_doctor(doctor_id):

    doctor = call_service("GET", f"{DOCTOR_SERVICE_URL}/api/doctors/{doctor_id}")
    if not all(key in doctor for key in ("doctor_id", "name", "room")):
        raise BookingError("SERVICE_UNAVAILABLE", "Invalid doctor response", 503)
    return doctor


# Step 4: Reserve Slot
def reserve_slot(slot_id):

    call_service(
        "PUT",
        f"{DOCTOR_SERVICE_URL}/api/slots/{slot_id}/reserve",
        require_json=False
    )


# Helper: Release Slot
def release_slot(slot_id):

    call_service(
        "PUT",
        f"{DOCTOR_SERVICE_URL}/api/slots/{slot_id}/release",
        require_json=False
    )


# Step 5: Save Appointment
def save_appointment(patient_id, doctor_id, slot_id, reason):

    with get_db_connection() as conn:

        with conn.cursor() as cursor:

            sql = """
                INSERT INTO appointments
                (patient_id, doctor_id, slot_id, reason, status)
                VALUES (%s, %s, %s, %s, %s)
            """

            cursor.execute(
                sql,
                (
                    patient_id,
                    doctor_id,
                    slot_id,
                    reason,
                    "CONFIRMED"
                )
            )

            appointment_id = cursor.lastrowid

            conn.commit()

            return appointment_id


# Helper: Mark Appointment as Cancelled
def cancel_saved_appointment(appointment_id):

    with get_db_connection() as conn:

        with conn.cursor() as cursor:

            sql = """
                UPDATE appointments
                SET status = 'CANCELLED'
                WHERE appointment_id = %s
                AND status = 'CONFIRMED'
            """

            cursor.execute(
                sql,
                (appointment_id,)
            )

            conn.commit()


# Step 6: Create Invoice
def create_invoice(appointment_id, patient_id, doctor_id):

    try:
        invoice = call_service(
            "POST",
            f"{BILLING_SERVICE_URL}/api/billing/invoices",
            expected_status=201,
            json={
                "appointment_id": appointment_id,
                "patient_id": patient_id,
                "doctor_id": doctor_id
            }
        )

    except BookingError as error:
        # A 409 INVOICE_EXISTS means there is already an invoice for this
        # appointment. Other ambiguous write failures may also have committed.
        if error.code == "INVOICE_EXISTS":
            error.may_have_committed = True
        raise

    required_fields = [
        "total",
        "insurance_covered",
        "booking_fee"
    ]

    if not all(type(invoice.get(field)) in (int, float) for field in required_fields):
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "Invalid invoice response",
            503,
            may_have_committed=True
        )

    return invoice


# Compensation: Undo Failed Booking
def compensate_booking(slot_id, appointment_id=None, invoice_may_exist=False):
    """Best-effort saga compensation for a failed booking.

    If Billing may have committed an invoice before its response was lost,
    cancel it and verify the outcome before releasing the slot and cancelling
    the appointment. All remaining compensation actions are attempted even
    when one action fails.
    """
    errors = []

    if invoice_may_exist and appointment_id is not None:
        invoice_url = (
            f"{BILLING_SERVICE_URL}/api/billing/invoices/{appointment_id}"
        )
        cancel_url = invoice_url + "/cancel"

        try:
            cancelled = call_service("PUT", cancel_url)
            if cancelled.get("status") != "CANCELLED":
                errors.append("invoice cancellation")

        except BookingError as error:
            # There is no invoice to clean up if Billing explicitly says 404.
            if error.code == "NOT_FOUND" and error.status == 404:
                pass
            else:
                # A cancel timeout or "already cancelled" response is
                # ambiguous. Verify the persisted invoice state with GET.
                should_verify = (
                    error.may_have_committed
                    or (error.code == "INVALID_STATUS" and error.status == 409)
                )

                if should_verify:
                    try:
                        invoice = call_service("GET", invoice_url)
                        if invoice.get("status") != "CANCELLED":
                            errors.append("invoice cancellation")
                    except BookingError as verification_error:
                        if not (
                            verification_error.code == "NOT_FOUND"
                            and verification_error.status == 404
                        ):
                            logger.exception(
                                "Could not verify invoice cleanup for appointment %s",
                                appointment_id
                            )
                            errors.append("invoice cancellation")
                else:
                    logger.exception(
                        "Failed to cancel invoice for appointment %s",
                        appointment_id
                    )
                    errors.append("invoice cancellation")

    try:
        release_slot(slot_id)

    except BookingError:
        logger.exception("Failed to release slot %s", slot_id)
        errors.append("slot release")

    if appointment_id is not None:
        try:
            cancel_saved_appointment(appointment_id)

        except mysql.connector.Error:
            logger.exception(
                "Failed to cancel appointment %s",
                appointment_id
            )
            errors.append("appointment cancellation")

    if errors:
        logger.error(
            "Incomplete booking compensation: %s",
            ", ".join(errors)
        )

        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "Booking failed and compensation could not finish",
            503
        )


# Step 7: Send Confirmation Notification
def send_notification(appointment_id):

    result = call_service(
        "POST",
        f"{NOTIFICATION_SERVICE_URL}/api/notifications/send",
        expected_status=201,
        json={
            "appointment_id": appointment_id,
            "type": "CONFIRMED"
        }
    )
    if result.get("logged") != 2:
        raise BookingError("SERVICE_UNAVAILABLE", "Invalid notification response", 503)


# Main Booking Orchestrator
def book_appointment(data):

    # Step 1: Validation
    data = validate_booking(data)

    patient_id = data["patient_id"]
    doctor_id = data["doctor_id"]
    slot_id = data["slot_id"]
    reason = data["reason"]

    # Step 2: Verify Patient
    verify_patient(patient_id)

    # Step 3: Verify Slot and Doctor
    slot = verify_slot(slot_id, doctor_id)
    doctor = get_doctor(doctor_id)

    # Step 4: Reserve Slot
    reserve_slot(slot_id)

    # Step 5: Save Appointment
    try:
        appointment_id = save_appointment(
            patient_id,
            doctor_id,
            slot_id,
            reason
        )

    except mysql.connector.Error:

        logger.exception("Could not save appointment")

        compensate_booking(slot_id)

        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "Appointment database is unavailable",
            503
        )

    # Step 6: Create Invoice
    try:
        invoice = create_invoice(
            appointment_id,
            patient_id,
            doctor_id
        )

    except BookingError as invoice_error:

        compensate_booking(
            slot_id,
            appointment_id,
            invoice_may_exist=invoice_error.may_have_committed
        )

        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "Invoice creation failed. Booking was cancelled",
            503
        )

    # Step 7: Send Notification
    notification_status = "SENT"

    try:
        send_notification(appointment_id)

    except BookingError:
        notification_status = "FAILED"

    # Step 8: Return Booking Response
    return {
        "appointment_id": appointment_id,
        "status": "CONFIRMED",

        "doctor": {
            "doctor_id": doctor["doctor_id"],
            "name": doctor["name"],
            "room": doctor["room"]
        },

        "slot": {
            "slot_id": slot["slot_id"],
            "slot_date": slot["slot_date"],
            "start_time": slot["start_time"]
        },

        "invoice": {
            "total": invoice["total"],
            "insurance_covered": invoice["insurance_covered"],
            "booking_fee": invoice["booking_fee"]
        },

        "notification": notification_status
    }
