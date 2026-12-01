from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException
from config import SERVICE_NAME, PORT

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
    app.run(port=PORT)