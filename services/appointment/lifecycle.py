import logging

import mysql.connector

from booking import BookingError, call_service, release_slot
from config import (
    BILLING_SERVICE_URL,
    PATIENT_SERVICE_URL,
    NOTIFICATION_SERVICE_URL,
)
from db import get_db_connection

logger = logging.getLogger(__name__)


def change_status(appointment_id, new_status):
    """Change a CONFIRMED appointment exactly once and return its data."""
    try:
        with get_db_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(
                    """
                    UPDATE appointments
                    SET status = %s
                    WHERE appointment_id = %s
                      AND status = 'CONFIRMED'
                    """,
                    (new_status, appointment_id),
                )
                changed = cursor.rowcount

                cursor.execute(
                    """
                    SELECT appointment_id, patient_id, doctor_id,
                           slot_id, reason, status, created_at, updated_at
                    FROM appointments
                    WHERE appointment_id = %s
                    """,
                    (appointment_id,),
                )
                appointment = cursor.fetchone()

                if appointment is None:
                    conn.rollback()
                    raise BookingError(
                        "NOT_FOUND", "Appointment not found", 404
                    )

                if changed != 1:
                    conn.rollback()
                    raise BookingError(
                        "INVALID_STATUS",
                        "Only CONFIRMED appointments can be cancelled or completed",
                        409,
                    )

                conn.commit()

                for field in ("created_at", "updated_at"):
                    if appointment[field] is not None:
                        appointment[field] = appointment[field].isoformat()

                return appointment

    except mysql.connector.Error:
        logger.exception("Appointment database error")
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            "Appointment database is unavailable",
            503,
        )


def required_step(appointment_id, description, action):
    """Report a failed downstream step without hiding partial progress."""
    try:
        return action()
    except BookingError as error:
        logger.exception(
            "Appointment %s: failed step: %s",
            appointment_id, description,
        )
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            f"Appointment status was updated, but {description} failed. "
            "The operation requires reconciliation.",
            503,
        ) from error


def notify_patient(appointment_id, notification_type):
    """Notification is best-effort after the required steps succeed."""
    try:
        call_service(
            "POST",
            f"{NOTIFICATION_SERVICE_URL}/api/notifications/send",
            expected_status=201,
            json={
                "appointment_id": appointment_id,
                "type": notification_type,
            },
        )
    except BookingError:
        logger.exception(
            "Could not send %s notification for appointment %s",
            notification_type, appointment_id,
        )


def cancel_appointment(appointment_id):
    # Section 6.2: cancel, release slot, cancel invoice, notify.
    appointment = change_status(appointment_id, "CANCELLED")

    required_step(
        appointment_id,
        "slot release",
        lambda: release_slot(appointment["slot_id"]),
    )

    required_step(
        appointment_id,
        "invoice cancellation",
        lambda: call_service(
            "PUT",
            f"{BILLING_SERVICE_URL}/api/billing/invoices/{appointment_id}/cancel",
        ),
    )

    notify_patient(appointment_id, "CANCELLED")
    return appointment


def complete_appointment(appointment_id):
    # Section 6.3: complete, increment visits, notify.
    appointment = change_status(appointment_id, "COMPLETED")
    patient_id = appointment["patient_id"]

    required_step(
        appointment_id,
        "completed visits update",
        lambda: call_service(
            "PUT",
            f"{PATIENT_SERVICE_URL}/api/patients/{patient_id}/visits",
        ),
    )

    notify_patient(appointment_id, "COMPLETED")
    return appointment
