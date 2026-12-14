"""Phase 2 simulated EMAIL/SMS notifications; owns notification_log only."""
from decimal import Decimal, InvalidOperation
import mysql.connector
import requests
from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException
import config

app = Flask(__name__)


class ServiceError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


def error_response(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status


def get_db_connection():
    return mysql.connector.connect(
        host=config.DB_HOST, port=config.DB_PORT, database=config.DB_NAME,
        user=config.DB_USER, password=config.DB_PASSWORD, connection_timeout=3
    )


def get_object(url, service):
    try:
        response = requests.get(url, timeout=config.REQUEST_TIMEOUT)
        if response.status_code == 404:
            raise ServiceError(404, "NOT_FOUND", f"{service} record not found")
        if response.status_code != 200:
            raise ServiceError(503, "SERVICE_UNAVAILABLE", f"{service} Service is unavailable")
        data = response.json()
        if not isinstance(data, dict):
            raise ValueError("Expected an object")
        return data
    except (requests.RequestException, ValueError):
        raise ServiceError(503, "SERVICE_UNAVAILABLE", f"Invalid or unavailable {service} Service")


def positive_id(value):
    return isinstance(value, str) and value.isascii() and value.isdigit() and 0 < int(value) <= 2147483647


@app.get("/health")
def health_check():
    return jsonify({"service": config.SERVICE_NAME, "status": "UP"}), 200


@app.post("/api/notifications/send")
def send_notification():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or type(data.get("appointment_id")) is not int or not 0 < data["appointment_id"] <= 2147483647:
        return error_response("VALIDATION_ERROR", "appointment_id must be a positive integer", 400)
    if data.get("type") != "CONFIRMED":
        return error_response("VALIDATION_ERROR", "Phase 2 supports type CONFIRMED", 400)

    appointment_id = data["appointment_id"]
    appointment = get_object(f"{config.APPOINTMENT_SERVICE_URL}/api/appointments/{appointment_id}", "Appointment")
    try:
        patient_id, doctor_id, slot_id = (appointment[key] for key in ("patient_id", "doctor_id", "slot_id"))
        if any(type(value) is not int or value <= 0 for value in (patient_id, doctor_id, slot_id)):
            raise ValueError("Invalid identifiers")
        if appointment["status"] != "CONFIRMED":
            raise ServiceError(409, "INVALID_STATUS", "Only confirmed appointments can send a confirmation")
        patient = get_object(f"{config.PATIENT_SERVICE_URL}/api/patients/{patient_id}", "Patient")
        doctor = get_object(f"{config.DOCTOR_SERVICE_URL}/api/doctors/{doctor_id}", "Doctor")
        slot = get_object(f"{config.DOCTOR_SERVICE_URL}/api/slots/{slot_id}", "Doctor")
        invoice = get_object(f"{config.BILLING_SERVICE_URL}/api/billing/invoices/{appointment_id}", "Billing")
        total = Decimal(str(invoice["total"]))
        if not total.is_finite() or total < 0:
            raise ValueError("Invalid amount")
        if slot["doctor_id"] != doctor_id:
            raise ValueError("Mismatched slot")
        message = (
            f"{config.CLINIC_NAME}: appointment #{appointment_id} CONFIRMED for {patient['name']} "
            f"with {doctor['name']}, room {doctor['room']}, on {slot['slot_date']} "
            f"at {slot['start_time']}. Total: {total:.2f} EGP."
        )
        messages = [("EMAIL", f"To: {patient['email']}. {message}"),
                    ("SMS", f"To: {patient['phone']}. {message}")]
    except (KeyError, TypeError, ValueError, InvalidOperation):
        raise ServiceError(503, "SERVICE_UNAVAILABLE", "Invalid notification data from a required service")

    # Save both channels in one transaction; no cross-service SQL or real delivery.
    with get_db_connection() as connection:
        with connection.cursor() as cursor:
            cursor.executemany(
                "INSERT INTO notification_log (appointment_id, patient_id, channel, type, message) "
                "VALUES (%s, %s, %s, %s, %s)",
                [(appointment_id, patient_id, channel, "CONFIRMED", text) for channel, text in messages]
            )
            connection.commit()
    for channel, text in messages:
        print(f"[{channel}] {text}", flush=True)
    return jsonify({"logged": 2}), 201


@app.get("/api/notifications")
def list_notifications():
    patient_id = request.args.get("patient_id")
    if not positive_id(patient_id):
        return error_response("VALIDATION_ERROR", "patient_id must be a positive integer", 400)
    with get_db_connection() as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                "SELECT notification_id, appointment_id, patient_id, channel, type, message, sent_at "
                "FROM notification_log WHERE patient_id = %s ORDER BY sent_at DESC, notification_id DESC",
                (int(patient_id),)
            )
            rows = cursor.fetchall()
    for row in rows:
        row["sent_at"] = row["sent_at"].isoformat()
    return jsonify(rows), 200


@app.errorhandler(ServiceError)
def handle_service_error(error):
    return error_response(error.code, error.message, error.status)


@app.errorhandler(mysql.connector.Error)
def handle_database_error(error):
    app.logger.exception("Notification database error")
    return error_response("SERVICE_UNAVAILABLE", "Notification database is unavailable", 503)


@app.errorhandler(HTTPException)
def handle_http_error(error):
    codes = {400: "VALIDATION_ERROR", 404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}
    return error_response(codes.get(error.code, "HTTP_ERROR"), error.description, error.code)


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    app.logger.exception("Unexpected Notification Service error")
    return error_response("INTERNAL_SERVER_ERROR", "An unexpected error occurred", 500)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=config.PORT, debug=False, threaded=True)
