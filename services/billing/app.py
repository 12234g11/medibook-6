
from flask import Flask, jsonify
import mysql.connector
from werkzeug.exceptions import HTTPException
import config

app = Flask(__name__)


# Standard JSON error response
def error_response(code, message, status):
    return jsonify({
        "error": {
            "code": code,
            "message": message
        }
    }), status


# Database connection
def get_db_connection():
    return mysql.connector.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        database=config.DB_NAME,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        connection_timeout=3
    )


# Health Check
@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({
        "service": config.SERVICE_NAME,
        "status": "UP"
    }), 200


# Get one insurance plan
@app.route("/api/billing/plans/<string:plan_code>", methods=["GET"])
def get_insurance_plan(plan_code):

    plan_code = plan_code.strip().upper()

    if not plan_code:
        return error_response(
            "VALIDATION_ERROR",
            "Plan code is required",
            400
        )

    connection = None
    cursor = None

    try:
        # Connect to the Billing database
        connection = get_db_connection()

        # Return rows as dictionaries
        cursor = connection.cursor(dictionary=True)

        # Retrieve the requested insurance plan
        cursor.execute(
            """
            SELECT plan_code, plan_name,
                   coverage_percent, max_coverage
            FROM insurance_plans
            WHERE plan_code = %s
            """,
            (plan_code,)
        )

        row = cursor.fetchone()

        # Handle a plan that does not exist
        if row is None:
            return error_response(
                "NOT_FOUND",
                f"Insurance plan '{plan_code}' not found",
                404
            )

        # Convert MySQL Decimal values to JSON numbers
        plan = {
            "plan_code": row["plan_code"],
            "plan_name": row["plan_name"],
            "coverage_percent": round(
                float(row["coverage_percent"]), 2
            ),
            "max_coverage": round(
                float(row["max_coverage"]), 2
            )
        }

        return jsonify(plan), 200

    except mysql.connector.Error:
        app.logger.exception("Billing database connection/query failed")

        return error_response(
            "SERVICE_UNAVAILABLE",
            "Billing database is unavailable",
            503
        )

    finally:
        # Always release database resources
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# JSON error handlers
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
    app.logger.exception("Unexpected Billing Service error")
    return error_response(
        "INTERNAL_SERVER_ERROR",
        "An unexpected server error occurred",
        500
    )


# Run the service
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=config.PORT,
        debug=False
    )
