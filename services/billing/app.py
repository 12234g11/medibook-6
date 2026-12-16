
from decimal import Decimal, ROUND_HALF_UP

import requests
import mysql.connector

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

import config


app = Flask(__name__)

CENT = Decimal("0.01")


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
# Money helper
# --------------------------------------------------

def money(value):
    return Decimal(str(value)).quantize(
        CENT,
        rounding=ROUND_HALF_UP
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
            f"{service_name} was not found"
        )

    if response.status_code != 200:
        raise ServiceCallError(
            503,
            "SERVICE_UNAVAILABLE",
            f"Could not retrieve information from {service_name} Service"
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
# Validate positive integer IDs
# --------------------------------------------------

def valid_id(value):

    if isinstance(value, bool):
        return False

    if isinstance(value, int):
        return value > 0

    if isinstance(value, str):
        return value.isdigit() and int(value) > 0

    return False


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
# Get one insurance plan
# --------------------------------------------------

@app.route("/api/billing/plans/<string:plan_code>",
           methods=["GET"])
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

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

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

        if row is None:
            return error_response(
                "NOT_FOUND",
                f"Insurance plan '{plan_code}' not found",
                404
            )

        plan = {
            "plan_code": row["plan_code"],
            "plan_name": row["plan_name"],
            "coverage_percent": float(row["coverage_percent"]),
            "max_coverage": float(row["max_coverage"])
        }

        return jsonify(plan), 200

    except mysql.connector.Error:

        app.logger.exception("Billing database error")

        return error_response(
            "SERVICE_UNAVAILABLE",
            "Billing database is unavailable",
            503
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


# --------------------------------------------------
# Calculate quotation
# POST /api/billing/quote
# --------------------------------------------------

@app.route("/api/billing/quote", methods=["POST"])
def calculate_quote():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "VALIDATION_ERROR",
            "A valid JSON body is required",
            400
        )

    patient_id = data.get("patient_id")
    doctor_id = data.get("doctor_id")

    if not valid_id(patient_id) or not valid_id(doctor_id):
        return error_response(
            "VALIDATION_ERROR",
            "Valid patient_id and doctor_id are required",
            400
        )

    patient_id = int(patient_id)
    doctor_id = int(doctor_id)

    connection = None
    cursor = None

    try:

        # 1. Get doctor information from Doctor Service

        doctor = call_service(
            f"{config.DOCTOR_SERVICE_URL}/api/doctors/{doctor_id}",
            "Doctor"
        )

        consultation_fee = money(
            doctor["consultation_fee"]
        )

        # 2. Get patient information from Patient Service

        patient = call_service(
            f"{config.PATIENT_SERVICE_URL}/api/patients/{patient_id}",
            "Patient"
        )

        completed_visits = int(
            patient["completed_visits"]
        )

        plan_code = patient.get("insurance_plan_code")

        # 3. Calculate loyalty discount

        if completed_visits >= config.LOYALTY_THRESHOLD:

            loyalty_discount = money(
                consultation_fee
                * Decimal(config.LOYALTY_DISCOUNT_PERCENT)
                / Decimal("100")
            )

        else:

            loyalty_discount = Decimal("0.00")

        after_discount = money(
            consultation_fee - loyalty_discount
        )

        # 4. Retrieve insurance plan from Billing's own database

        insurance_covered = Decimal("0.00")
        insurance_plan = None

        if plan_code:

            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                """
                SELECT plan_code, coverage_percent, max_coverage
                FROM insurance_plans
                WHERE plan_code = %s
                """,
                (plan_code.upper(),)
            )

            plan = cursor.fetchone()

            if plan is None:
                return error_response(
                    "NOT_FOUND",
                    "Patient insurance plan was not found",
                    404
                )

            insurance_plan = plan["plan_code"]

            coverage_percent = Decimal(
                str(plan["coverage_percent"])
            )

            max_coverage = money(
                plan["max_coverage"]
            )

            calculated_coverage = money(
                after_discount
                * coverage_percent
                / Decimal("100")
            )

            insurance_covered = min(
                calculated_coverage,
                max_coverage
            )

        # 5. Booking fee (never covered by insurance)

        booking_fee = money(config.BOOKING_FEE)

        # 6. Final amount

        total = money(
            after_discount
            - insurance_covered
            + booking_fee
        )

        # 7. Return quotation WITHOUT saving an invoice

        quotation = {
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "consultation_fee": float(consultation_fee),
            "loyalty_discount": float(loyalty_discount),
            "insurance_plan": insurance_plan,
            "insurance_covered": float(insurance_covered),
            "booking_fee": float(booking_fee),
            "total": float(total)
        }

        return jsonify(quotation), 200

    except ServiceCallError as e:

        return error_response(
            e.code,
            e.message,
            e.status
        )

    except mysql.connector.Error:

        app.logger.exception("Billing quotation database error")

        return error_response(
            "SERVICE_UNAVAILABLE",
            "Billing database is unavailable",
            503
        )

    except (KeyError, ValueError, TypeError):
        app.logger.exception("Invalid data received during quotation")

        return error_response(
            "SERVICE_UNAVAILABLE",
            "Could not process the quotation data",
            503
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()

# --------------------------------------------------
# Cancel invoice
# PUT /api/billing/invoices/{appointment_id}/cancel
# --------------------------------------------------

@app.route(
    "/api/billing/invoices/<int:appointment_id>/cancel",
    methods=["PUT"]
)
def cancel_invoice(appointment_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            UPDATE invoices
            SET status = 'CANCELLED'
            WHERE appointment_id = %s
            AND status = 'ISSUED'
            """,
            (appointment_id,)
        )

        if cursor.rowcount == 0:

            cursor.execute(
                """
                SELECT status FROM invoices
                WHERE appointment_id = %s
                """,
                (appointment_id,)
            )

            invoice = cursor.fetchone()

            if invoice is None:
                return error_response(
                    "NOT_FOUND",
                    "Invoice not found",
                    404
                )

            return error_response(
                "INVALID_STATUS",
                "Invoice is already cancelled",
                409
            )

        connection.commit()

        return jsonify({
            "appointment_id": appointment_id,
            "status": "CANCELLED"
        }), 200

    except mysql.connector.Error:

        app.logger.exception("Billing cancellation database error")
        
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Billing database is unavailable",
            503
        )

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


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

    app.logger.exception("Unexpected Billing Service error")

    return error_response(
        "INTERNAL_SERVER_ERROR",
        "An unexpected server error occurred",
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
