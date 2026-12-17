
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

    def __init__(self, code, message, status):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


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

    try:
        response = requests.request(
            method,
            url,
            timeout=REQUEST_TIMEOUT,
            **kwargs
        )

    except requests.exceptions.RequestException:
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "A required service is unavailable",
            503
        )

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
                503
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
        503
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

    required_fields = [
        "total",
        "insurance_covered",
        "booking_fee"
    ]

    if not all(type(invoice.get(field)) in (int, float) for field in required_fields):
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "Invalid invoice response",
            503
        )

    return invoice


# Compensation: Undo Failed Booking
def compensate_booking(slot_id, appointment_id=None):

    errors = []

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

    except BookingError:

        compensate_booking(
            slot_id,
            appointment_id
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
