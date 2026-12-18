import logging
from datetime import date

import mysql.connector

from booking import BookingError, call_service, release_slot, reserve_slot
from config import (
    BILLING_SERVICE_URL,
    DOCTOR_SERVICE_URL,
    PATIENT_SERVICE_URL,
    NOTIFICATION_SERVICE_URL,
)
from db import get_db_connection

logger = logging.getLogger(__name__)


def get_confirmed_appointment(appointment_id):
    """Read and validate before any downstream call or database write."""
    try:
        with get_db_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(
                    """
                    SELECT appointment_id, patient_id, doctor_id, slot_id, status
                    FROM appointments
                    WHERE appointment_id = %s
                    """,
                    (appointment_id,),
                )
                appointment = cursor.fetchone()
    except mysql.connector.Error:
        logger.exception("Appointment database error")
        raise BookingError(
            "SERVICE_UNAVAILABLE", "Appointment database is unavailable", 503
        )

    if appointment is None:
        raise BookingError("NOT_FOUND", "Appointment not found", 404)
    if appointment["status"] != "CONFIRMED":
        raise BookingError(
            "INVALID_STATUS",
            "Only CONFIRMED appointments can be cancelled or completed",
            409,
        )
    return appointment


def check_dependency(url, description, is_valid):
    """Read real dependency data before mutating the appointment.

    A health endpoint alone does not prove that the database is reachable.
    This check avoids partial writes for existing outages, not failures
    that occur after the check has succeeded.
    """
    try:
        data = call_service("GET", url)
    except BookingError as error:
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            f"{description} unavailable or could not be verified. "
            "No changes were made by this request.",
            503,
        ) from error
    if not is_valid(data):
        raise BookingError(
            "SERVICE_UNAVAILABLE",
            f"{description} is not in the expected state. "
            "No changes were made by this request.",
            503,
        )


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
    # Read-only checks first; keep the Section 6.2 mutation order.
    appointment = get_confirmed_appointment(appointment_id)
    check_dependency(
        f"{BILLING_SERVICE_URL}/api/billing/invoices/{appointment_id}",
        "Billing invoice",
        lambda data: data.get("appointment_id") == appointment_id
        and data.get("patient_id") == appointment["patient_id"]
        and data.get("status") == "ISSUED",
    )
    check_dependency(
        f"{DOCTOR_SERVICE_URL}/api/slots/{appointment['slot_id']}",
        "Doctor slot",
        lambda data: data.get("slot_id") == appointment["slot_id"]
        and data.get("doctor_id") == appointment["doctor_id"]
        and data.get("status") == "BOOKED",
    )
    # Conditional UPDATE still prevents simultaneous Cancel/Complete.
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
    # Read-only check first; keep the Section 6.3 mutation order.
    appointment = get_confirmed_appointment(appointment_id)
    check_dependency(
        f"{PATIENT_SERVICE_URL}/api/patients/{appointment['patient_id']}",
        "Patient profile",
        lambda data: data.get("patient_id") == appointment["patient_id"]
        and type(data.get("completed_visits")) is int
        and data["completed_visits"] >= 0,
    )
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


# ---------------------------------------------------------------------------
# F2 bonus: reschedule (PUT /api/appointments/<id>/reschedule)
# ---------------------------------------------------------------------------

def reschedule_appointment(appointment_id, data):
    """Move a CONFIRMED appointment to another slot of the same doctor.

    Order from the brief: reserve the new slot, release the old one, update
    slot_id, then notify with RESCHEDULED. The invoice does not change.
    """
    if not isinstance(data, dict):
        raise BookingError(
            "VALIDATION_ERROR", "Request body must be a JSON object", 400
        )
    new_slot_id = data.get("new_slot_id")
    if type(new_slot_id) is not int or new_slot_id <= 0:
        raise BookingError(
            "VALIDATION_ERROR", "new_slot_id must be a positive integer", 400
        )

    appointment = get_confirmed_appointment(appointment_id)
    old_slot_id = appointment["slot_id"]
    if new_slot_id == old_slot_id:
        raise BookingError(
            "VALIDATION_ERROR", "new_slot_id is the current slot", 400
        )

    new_slot = call_service(
        "GET", f"{DOCTOR_SERVICE_URL}/api/slots/{new_slot_id}"
    )
    if new_slot.get("doctor_id") != appointment["doctor_id"]:
        raise BookingError(
            "VALIDATION_ERROR",
            "The new slot must belong to the same doctor",
            400,
        )

    # 1. Reserve the new slot first (409 SLOT_NOT_AVAILABLE if it is taken).
    reserve_slot(new_slot_id)

    # 2. Release the old slot. A 409 means it was already free, which is fine.
    try:
        release_slot(old_slot_id)
    except BookingError as error:
        if error.status != 409:
            _free_slot(new_slot_id)
            raise BookingError(
                "SERVICE_UNAVAILABLE",
                "Doctor & Schedule Service is unavailable. "
                "The appointment was not rescheduled.",
                503,
            ) from error

    # 3. Point the appointment at the new slot, only while it is CONFIRMED.
    changed = None
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE appointments
                    SET slot_id = %s
                    WHERE appointment_id = %s
                      AND slot_id = %s
                      AND status = 'CONFIRMED'
                    """,
                    (new_slot_id, appointment_id, old_slot_id),
                )
                changed = cursor.rowcount
                conn.commit()
    except mysql.connector.Error:
        logger.exception("Could not move appointment %s", appointment_id)

    if not changed:
        # Undo: take the old slot back and free the new one.
        try:
            reserve_slot(old_slot_id)
        except BookingError:
            logger.error(
                "Could not re-reserve slot %s after a failed reschedule",
                old_slot_id,
            )
        _free_slot(new_slot_id)
        if changed is None:
            raise BookingError(
                "SERVICE_UNAVAILABLE", "Appointment database is unavailable", 503
            )
        raise BookingError(
            "INVALID_STATUS", "Appointment status has just changed", 409
        )

    # 4. Notify. A failed notification never fails the reschedule.
    notify_patient(appointment_id, "RESCHEDULED")
    return get_appointment_row(appointment_id)


def _free_slot(slot_id):
    try:
        release_slot(slot_id)
    except BookingError:
        logger.error("Could not release slot %s while undoing", slot_id)


def get_appointment_row(appointment_id):
    try:
        with get_db_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(
                    """
                    SELECT appointment_id, patient_id, doctor_id,
                           slot_id, reason, status, created_at, updated_at
                    FROM appointments
                    WHERE appointment_id = %s
                    """,
                    (appointment_id,),
                )
                row = cursor.fetchone()
    except mysql.connector.Error:
        logger.exception("Appointment database error")
        raise BookingError(
            "SERVICE_UNAVAILABLE", "Appointment database is unavailable", 503
        )
    if row is None:
        raise BookingError("NOT_FOUND", "Appointment not found", 404)
    for field in ("created_at", "updated_at"):
        if row[field] is not None:
            row[field] = row[field].isoformat()
    return row


# ---------------------------------------------------------------------------
# F1 doctor dashboard: GET /api/appointments?doctor_id=1&date=2026-12-27
# ---------------------------------------------------------------------------

def list_for_doctor(doctor_id, day):
    """A doctor's appointments, optionally only those whose slot is on `day`.

    The appointments table has no date column, so each slot is read from the
    Doctor & Schedule Service and only the matching dates are kept.
    """
    if day is not None:
        try:
            if date.fromisoformat(day).isoformat() != day:
                raise ValueError
        except ValueError:
            raise BookingError(
                "VALIDATION_ERROR", "date must use YYYY-MM-DD", 400
            )

    try:
        with get_db_connection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(
                    """
                    SELECT appointment_id, patient_id, doctor_id,
                           slot_id, reason, status, created_at, updated_at
                    FROM appointments
                    WHERE doctor_id = %s
                    ORDER BY appointment_id
                    """,
                    (doctor_id,),
                )
                rows = cursor.fetchall()
    except mysql.connector.Error:
        logger.exception("Appointment database error")
        raise BookingError(
            "SERVICE_UNAVAILABLE", "Appointment database is unavailable", 503
        )

    slots = {}
    result = []
    for row in rows:
        slot_id = row["slot_id"]
        if slot_id not in slots:
            slots[slot_id] = call_service(
                "GET", f"{DOCTOR_SERVICE_URL}/api/slots/{slot_id}"
            )
        slot = slots[slot_id]
        if day is not None and slot.get("slot_date") != day:
            continue
        for field in ("created_at", "updated_at"):
            if row[field] is not None:
                row[field] = row[field].isoformat()
        row["slot_date"] = slot.get("slot_date")
        row["start_time"] = slot.get("start_time")
        result.append(row)

    result.sort(
        key=lambda item: (
            item["slot_date"] or "",
            item["start_time"] or "",
            item["appointment_id"],
        )
    )
    return result
