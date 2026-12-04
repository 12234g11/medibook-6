"""MediBook Notification Service (Team 6)

Owns the `notification_log` table. Phase 1 provides the health check and the
team error format; sending and listing notifications are added in Phase 2.
"""

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

import config

app = Flask(__name__)


def error_response(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status


@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"service": config.SERVICE_NAME, "status": "UP"}), 200


@app.errorhandler(HTTPException)
def handle_http_error(error):
    codes = {400: "VALIDATION_ERROR", 404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}
    return error_response(
        codes.get(error.code, "HTTP_ERROR"), error.description, error.code
    )


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    app.logger.exception("Unexpected Notification Service error")
    return error_response(
        "INTERNAL_SERVER_ERROR", "An unexpected error occurred", 500
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=config.PORT)
