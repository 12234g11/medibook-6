
from flask import Flask, jsonify, request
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
