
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
<<<<<<< HEAD
    """An API-safe error raised by the booking orchestrator.

    may_have_committed is True when a remote write may have completed even
    though this service did not receive a valid success response (for example,
    a read timeout after Billing committed an invoice).
    """

    def __init__(self, code, message, status, may_have_committed=False):
=======

    def __init__(self, code, message, status):
>>>>>>> d63aace9cbbec977fdaad977a38112f3aafbaeea
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status
<<<<<<< HEAD
        self.may_have_committed = may_have_committed
=======
>>>>>>> d63aace9cbbec977fdaad977a38112f3aafbaeea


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


<<<<<<< HEAD
def request_may_have_committed(error):
    """Return True when a failed HTTP request may have reached its write."""
    if isinstance(error, requests.exceptions.Timeout):
        return True

    if isinstance(error, requests.exceptions.ConnectionError):
        # Connection-refused/DNS/network-unreachable failures happen before
        # an HTTP request reaches the service. Other connection errors (for
        # example, a reset while waiting for the response) are ambiguous.
        message = str(error).lower()
        definitely_not_sent = (
            "connection refused",
            "failed to establish a new connection",
            "name or service not known",
            "temporary failure in name resolution",
            "nodename nor servname provided",
            "network is unreachable",
            "actively refused",
            "no connection could be made",
            "failed to resolve",
            "getaddrinfo failed",
        )
        return not any(marker in message for marker in definitely_not_sent)

    return False


=======
>>>>>>> d63aace9cbbec977fdaad977a38112f3aafbaeea
# Helper: Call Another Service
def call_service(method, url, expected_status=200,
                 require_json=True, **kwargs):

    try:
        response = requests.request(
            method,
            url,
            timeout=REQUEST_TIMEOUT,
            **kwargs
        )

<<<<<<< HEAD
    except requests.exceptions.RequestException as error:
        # A timeout can happen after the remote service committed its write.
        # A connection failure before a response is normally a definite
        # failure, so do not claim that a write may have committed in that case.
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "A required service is unavailable",
            503,
            may_have_committed=request_may_have_committed(error),
        ) from error
=======
    except requests.exceptions.RequestException:
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "A required service is unavailable",
            503
        )
>>>>>>> d63aace9cbbec977fdaad977a38112f3aafbaeea

    if response.status_code == expected_status:

        if not require_json:
            return None

        try:
            result = response.json()

            if not isinstance(result, dict):
                raise ValueError("Expected JSON object")

            return result

        except ValueError:
            raise BookingError(
                "SERVICE_UNAVAILABLE",
                "Invalid response from another service",
<<<<<<< HEAD
                503,
                may_have_committed=True,
=======
                503
>>>>>>> d63aace9cbbec977fdaad977a38112f3aafbaeea
            )

    if response.status_code in (404, 409):

        try:
            result = response.json()
            error = result.get("error", {})

            if not isinstance(error, dict):
                raise ValueError("Invalid error format")

        except (ValueError, AttributeError):
            raise BookingError(
                "SERVICE_UNAVAILABLE",
                "Invalid response from another service",
                503
            )

        default_code = (
            "NOT_FOUND"
            if response.status_code == 404
            else "INVALID_STATUS"
        )

        raise BookingError(
            error.get("code", default_code),
            error.get("message", "Request failed"),
            response.status_code
        )

    raise BookingError(
        "SERVICE_UNAVAILABLE",
        "A required service failed to process the request",
<<<<<<< HEAD
        503,
        # A remote 5xx can be returned after a write was committed. 4xx
        # responses are treated as rejected requests.
        may_have_committed=response.status_code >= 500,
=======
        503
>>>>>>> d63aace9cbbec977fdaad977a38112f3aafbaeea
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

<<<<<<< HEAD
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
        # Billing's INVOICE_EXISTS response means an invoice is already stored
        # for this appointment. Since the booking is being compensated, that
        # invoice must also be cancelled.
        if error.code == "INVOICE_EXISTS":
            error.may_have_committed = True
        raise
=======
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
>>>>>>> d63aace9cbbec977fdaad977a38112f3aafbaeea

    required_fields = [
        "total",
        "insurance_covered",
        "booking_fee"
    ]

    if not all(type(invoice.get(field)) in (int, float) for field in required_fields):
<<<<<<< HEAD
        # Billing returned the expected create status, so the invoice may
        # already exist even though its response cannot be used.
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "Invalid invoice response",
            503,
            may_have_committed=True,
=======
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "Invalid invoice response",
            503
>>>>>>> d63aace9cbbec977fdaad977a38112f3aafbaeea
        )

    return invoice


<<<<<<< HEAD
def cancel_invoice_for_compensation(appointment_id):
    """Cancel an invoice that may have been committed by a timed-out request.

    A 404 means Billing confirms that no invoice exists. A 409 is verified
    with GET so an already-cancelled invoice is accepted, but an issued
    invoice is not silently treated as compensated.
    """
    invoice_url = f"{BILLING_SERVICE_URL}/api/billing/invoices/{appointment_id}"
    cancel_url = f"{invoice_url}/cancel"

    try:
        result = call_service("PUT", cancel_url)
        if (result.get("appointment_id") != appointment_id
                or result.get("status") != "CANCELLED"):
            raise BookingError(
                "SERVICE_UNAVAILABLE",
                "Billing did not confirm invoice cancellation",
                503,
                may_have_committed=True,
            )
        return

    except BookingError as error:
        if error.status == 404 and error.code == "NOT_FOUND":
            # The invoice was not created; there is nothing to cancel.
            return

        if error.status == 409 or error.may_have_committed:
            # The PUT response may have been lost after Billing committed.
            try:
                invoice = call_service("GET", invoice_url)
            except BookingError as verification_error:
                if (verification_error.status == 404
                        and verification_error.code == "NOT_FOUND"):
                    # No invoice exists, so there is no remote invoice state
                    # left to compensate.
                    return
                raise

            if (invoice.get("appointment_id") == appointment_id
                    and invoice.get("status") == "CANCELLED"):
                return

        raise


# Compensation: Undo Failed Booking
def compensate_booking(
    slot_id,
    appointment_id=None,
    invoice_may_exist=False,
):
    """Best-effort saga compensation; attempt every independent reversal.

    Invoice cleanup is only attempted when the create request may have
    committed. This preserves the normal Billing-down flow (connection
    refused before a request reached Billing) while handling ambiguous
    timeouts/5xx responses more safely.
    """
    errors = []

    if appointment_id is not None and invoice_may_exist:
        try:
            cancel_invoice_for_compensation(appointment_id)
        except BookingError:
            logger.exception(
                "Failed to verify/cancel possible invoice for appointment %s",
                appointment_id,
            )
            errors.append("invoice cancellation/verification")

    try:
        release_slot(slot_id)
=======
# Compensation: Undo Failed Booking
def compensate_booking(slot_id, appointment_id=None):

    errors = []

    try:
        release_slot(slot_id)

>>>>>>> d63aace9cbbec977fdaad977a38112f3aafbaeea
    except BookingError:
        logger.exception("Failed to release slot %s", slot_id)
        errors.append("slot release")

    if appointment_id is not None:
<<<<<<< HEAD
        try:
            cancel_saved_appointment(appointment_id)
        except mysql.connector.Error:
            logger.exception(
                "Failed to cancel appointment %s",
                appointment_id,
=======

        try:
            cancel_saved_appointment(appointment_id)

        except mysql.connector.Error:
            logger.exception(
                "Failed to cancel appointment %s",
                appointment_id
>>>>>>> d63aace9cbbec977fdaad977a38112f3aafbaeea
            )
            errors.append("appointment cancellation")

    if errors:
        logger.error(
<<<<<<< HEAD
            "Incomplete booking compensation for appointment %s: %s",
            appointment_id,
            ", ".join(errors),
        )
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "Booking failed and compensation could not finish; manual reconciliation is required",
            503,
=======
            "Incomplete booking compensation: %s",
            ", ".join(errors)
        )

        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "Booking failed and compensation could not finish",
            503
>>>>>>> d63aace9cbbec977fdaad977a38112f3aafbaeea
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

<<<<<<< HEAD
    except BookingError as invoice_error:

        compensate_booking(
            slot_id,
            appointment_id,
            invoice_may_exist=invoice_error.may_have_committed,
=======
    except BookingError:

        compensate_booking(
            slot_id,
            appointment_id
>>>>>>> d63aace9cbbec977fdaad977a38112f3aafbaeea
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
<<<<<<< HEAD
        logger.warning(
            "Booking %s succeeded, but confirmation notification failed",
            appointment_id,
            exc_info=True,
        )
=======
>>>>>>> d63aace9cbbec977fdaad977a38112f3aafbaeea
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
