
import mysql.connector

from flask import Flask, jsonify, request
from db import get_db_connection
from werkzeug.exceptions import HTTPException

from config import SERVICE_NAME, PORT
from booking import book_appointment, BookingError


app = Flask(__name__)


# Standard Error Response
def error_response(code, message, status):

    return jsonify({
        "error": {
            "code": code,
            "message": message
        }
    }), status


# Health Check Endpoint
@app.route("/health", methods=["GET"])
def health():

    return jsonify({
        "service": SERVICE_NAME,
        "status": "UP"
    }), 200


# Phase 2: Book Appointment Endpoint
@app.route("/api/appointments/book", methods=["POST"])
def book():

    data = request.get_json(silent=True)

    result = book_appointment(data)

    return jsonify(result), 201


# Phase 2: appointment lookup and patient history.
def appointment_json(row):
    return {
        key: value.isoformat() if hasattr(value, "isoformat") else value
        for key, value in row.items()
    }


def positive_id(value):
    return isinstance(value, str) and value.isascii() and value.isdigit() and 0 < int(value) <= 2147483647


@app.get("/api/appointments/<appointment_id>")
def get_appointment(appointment_id):
    if not positive_id(appointment_id):
        return error_response("VALIDATION_ERROR", "appointment_id must be a positive integer", 400)
    with get_db_connection() as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                "SELECT appointment_id, patient_id, doctor_id, slot_id, reason, status, "
                "created_at, updated_at FROM appointments WHERE appointment_id = %s",
                (int(appointment_id),)
            )
            row = cursor.fetchone()
    if row is None:
        return error_response("NOT_FOUND", "Appointment not found", 404)
    return jsonify(appointment_json(row)), 200


@app.get("/api/appointments")
def list_appointments():
    patient_id = request.args.get("patient_id")
    if not positive_id(patient_id):
        return error_response("VALIDATION_ERROR", "patient_id must be a positive integer", 400)
    with get_db_connection() as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                "SELECT appointment_id, patient_id, doctor_id, slot_id, reason, status, "
                "created_at, updated_at FROM appointments WHERE patient_id = %s "
                "ORDER BY created_at DESC, appointment_id DESC",
                (int(patient_id),)
            )
            rows = cursor.fetchall()
    return jsonify([appointment_json(row) for row in rows]), 200


@app.errorhandler(mysql.connector.Error)
def handle_database_error(error):
    app.logger.exception("Appointment database error")
    return error_response("SERVICE_UNAVAILABLE", "Appointment database is unavailable", 503)


# Booking Error Handler
@app.errorhandler(BookingError)
def handle_booking_error(error):

    return error_response(
        error.code,
        error.message,
        error.status
    )


# HTTP Error Handler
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


# Unexpected Error Handler
@app.errorhandler(Exception)
def handle_unexpected_error(error):

    app.logger.exception(error)

    return error_response(
        "INTERNAL_SERVER_ERROR",
        "An unexpected error occurred",
        500
    )


# Run the Service
if __name__ == "__main__":

    app.run(
        port=PORT,
        debug=False,
        threaded=True
    )
