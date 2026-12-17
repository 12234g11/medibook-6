
"""MediBook Notification Service (Team 6)

Owns the notification_log table.
Handles appointment notifications and notification history.
"""

from flask import Flask, jsonify, request

import requests
import mysql.connector
from werkzeug.exceptions import HTTPException

import config


app = Flask(__name__)

VALID_TYPES = {
    "CONFIRMED",
    "CANCELLED",
    "COMPLETED",
    "RESCHEDULED"
}


# --------------------------------------------------
# Standard error response
# --------------------------------------------------

def error_response(code, message, status):

    return jsonify({
        "error": {
            "code": code,
            "message": message
        }
    }), status


class ServiceCallError(Exception):

    def __init__(self, status, code, message):

        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


# --------------------------------------------------
# Database connection
# --------------------------------------------------

def get_db_connection():

    return mysql.connector.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        database=config.DB_NAME,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        connection_timeout=3
    )


# --------------------------------------------------
# Call another microservice
# --------------------------------------------------

def call_service(url, service_name):

    try:

        response = requests.get(
            url,
            timeout=config.REQUEST_TIMEOUT
        )

    except requests.RequestException:

        raise ServiceCallError(
            503,
            "SERVICE_UNAVAILABLE",
            f"{service_name} Service is unavailable"
        )

    if response.status_code == 404:

        raise ServiceCallError(
            404,
            "NOT_FOUND",
            f"{service_name} record not found"
        )

    if response.status_code != 200:

        raise ServiceCallError(
            503,
            "SERVICE_UNAVAILABLE",
            f"Could not retrieve information from "
            f"{service_name} Service"
        )

    try:

        result = response.json()

        if not isinstance(result, dict):
            raise ValueError("Expected a JSON object")

        return result

    except ValueError:

        raise ServiceCallError(
            503,
            "SERVICE_UNAVAILABLE",
            f"Invalid response from {service_name} Service"
        )


# --------------------------------------------------
# Retrieve notification data from other services
# --------------------------------------------------

def get_notification_data(appointment_id, notification_type):

    # 1. Get appointment information

    appointment = call_service(
        f"{config.APPOINTMENT_SERVICE_URL}"
        f"/api/appointments/{appointment_id}",
        "Appointment"
    )

    patient_id = appointment["patient_id"]
    doctor_id = appointment["doctor_id"]
    slot_id = appointment["slot_id"]

    # 2. Get patient information

    patient = call_service(
        f"{config.PATIENT_SERVICE_URL}"
        f"/api/patients/{patient_id}",
        "Patient"
    )

    # 3. Get doctor information

    doctor = call_service(
        f"{config.DOCTOR_SERVICE_URL}"
        f"/api/doctors/{doctor_id}",
        "Doctor"
    )

    # 4. Get slot information

    slot = call_service(
        f"{config.DOCTOR_SERVICE_URL}"
        f"/api/slots/{slot_id}",
        "Schedule"
    )

    # 5. Get invoice only for confirmed appointments

    invoice = None

    if notification_type == "CONFIRMED":

        invoice = call_service(
            f"{config.BILLING_SERVICE_URL}"
            f"/api/billing/invoices/{appointment_id}",
            "Billing"
        )

    # 6. Return all collected information

    return patient, doctor, slot, invoice

# --------------------------------------------------
# Build EMAIL and SMS messages
# --------------------------------------------------

def build_messages(
    appointment_id,
    notification_type,
    patient,
    doctor,
    slot,
    invoice
):

    clinic = config.CLINIC_NAME
    name = patient["name"]
    doctor_name = doctor["name"]
    date = slot["slot_date"]
    time = slot["start_time"]

    if notification_type == "CONFIRMED":

        total = float(invoice["total"])

        message = (
            f"Your appointment with {doctor_name} "
            f"is confirmed for {date} at {time}, "
            f"room {doctor['room']}. "
            f"Amount due: {total:.2f} EGP."
        )

    elif notification_type == "CANCELLED":

        message = (
            f"Your appointment with {doctor_name} "
            f"on {date} at {time} has been cancelled."
        )

    elif notification_type == "COMPLETED":

        message = (
            f"Your visit with {doctor_name} "
            f"has been completed. "
            f"Thank you for visiting {clinic}."
        )

    elif notification_type == "RESCHEDULED":

        message = (
            f"Your appointment with {doctor_name} "
            f"has been rescheduled to {date} at {time}."
        )

    else:
        raise ValueError("Invalid notification type")

    email = f"Dear {name}, {message}"

    sms = (
        f"{clinic}: Appointment #{appointment_id}. "
        f"{message}"
    )

    return email, sms

# --------------------------------------------------
# Health check
# --------------------------------------------------

@app.route("/health", methods=["GET"])
def health_check():

    return jsonify({
        "service": config.SERVICE_NAME,
        "status": "UP"
    }), 200

# --------------------------------------------------
# Send notification
# POST /api/notifications/send
# --------------------------------------------------

@app.route("/api/notifications/send", methods=["POST"])
def send_notification():

    data = request.get_json(silent=True)

    # 1. Validate JSON body

    if not isinstance(data, dict):
        return error_response(
            "VALIDATION_ERROR",
            "A valid JSON body is required",
            400
        )

    appointment_id = data.get("appointment_id")
    notification_type = data.get("type")

    # 2. Validate appointment ID

    if (
        type(appointment_id) is not int
        or appointment_id <= 0
    ):
        return error_response(
            "VALIDATION_ERROR",
            "Valid appointment_id is required",
            400
        )

    # 3. Validate notification type

    if (
        not isinstance(notification_type, str)
        or notification_type not in VALID_TYPES
    ):
        return error_response(
            "VALIDATION_ERROR",
            "Invalid notification type",
            400
        )

    connection = None
    cursor = None

    try:

        # 4. Retrieve information from other services

        patient, doctor, slot, invoice = (
            get_notification_data(
                appointment_id,
                notification_type
            )
        )

        # 5. Build EMAIL and SMS messages

        email, sms = build_messages(
            appointment_id,
            notification_type,
            patient,
            doctor,
            slot,
            invoice
        )

        # 6. Connect to Notification database

        connection = get_db_connection()
        cursor = connection.cursor()

        # 7. Insert both notification records

        sql = """
            INSERT INTO notification_log (
                appointment_id,
                patient_id,
                channel,
                type,
                message
            )
            VALUES (%s, %s, %s, %s, %s)
        """

        cursor.executemany(sql, [
            (
                appointment_id,
                patient["patient_id"],
                "EMAIL",
                notification_type,
                email
            ),
            (
                appointment_id,
                patient["patient_id"],
                "SMS",
                notification_type,
                sms
            )
        ])

        connection.commit()

        # 8. Simulate sending EMAIL and SMS

        print(f"EMAIL TO: {patient['email']}")

        print(
            f"Subject: [{config.CLINIC_NAME}] "
            f"Appointment #{appointment_id} "
            f"{notification_type.lower()}"
        )

        print(f"Body: {email}")
        print(f"SMS TO: {patient['phone']} | {sms}")

        # 9. Return success response

        return jsonify({"logged": 2}), 201

    except ServiceCallError as e:

        return error_response(
            e.code,
            e.message,
            e.status
        )

    except mysql.connector.Error:

        app.logger.exception(
            "Notification database error"
        )

        return error_response(
            "SERVICE_UNAVAILABLE",
            "Notification database is unavailable",
            503
        )

    except (KeyError, TypeError, ValueError):

        app.logger.exception(
            "Invalid notification data"
        )

        return error_response(
            "SERVICE_UNAVAILABLE",
            "Invalid data from another service",
            503
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def positive_id(value):
    return isinstance(value, str) and value.isascii() and value.isdigit() and 0 < int(value) <= 2147483647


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


@app.errorhandler(mysql.connector.Error)
def handle_database_error(error):
    app.logger.exception("Notification database error")
    return error_response("SERVICE_UNAVAILABLE", "Notification database is unavailable", 503)


# --------------------------------------------------
# HTTP error handlers
# --------------------------------------------------

@app.errorhandler(HTTPException)
def handle_http_error(error):

    codes = {
        400: "VALIDATION_ERROR",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED"
    }

    return error_response(
        codes.get(error.code, "HTTP_ERROR"),
        error.description,
        error.code
    )


@app.errorhandler(Exception)
def handle_unexpected_error(error):

    app.logger.exception(
        "Unexpected Notification Service error"
    )

    return error_response(
        "INTERNAL_SERVER_ERROR",
        "An unexpected error occurred",
        500
    )


# --------------------------------------------------
# Run service
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=config.PORT,
        debug=False
    )
