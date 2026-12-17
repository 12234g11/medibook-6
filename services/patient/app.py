"""MediBook Patient Service (Team 6)

Owns the `patients` table and exposes patient registration, login, profile,
visit-count, and appointment-history endpoints.
"""

import re
from urllib.parse import quote

import mysql.connector
import requests
from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash, generate_password_hash

import config

app = Flask(__name__)


# ---------------------------------------------------------------------------
# Common helpers
# ---------------------------------------------------------------------------

def error_response(code, message, status):
    """Return the standard error format required by the project."""
    return jsonify({
        "error": {
            "code": code,
            "message": message
        }
    }), status


def get_db_connection():
    """Open a connection to the shared MySQL database."""
    return mysql.connector.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        database=config.DB_NAME,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        connection_timeout=3
    )


def patient_to_json(row):
    """Select only fields that are safe to return; never expose password_hash."""
    return {
        "patient_id": row["patient_id"],
        "name": row["name"],
        "email": row["email"],
        "phone": row["phone"],
        "insurance_plan_code": row["insurance_plan_code"],
        "completed_visits": row["completed_visits"]
    }


def get_patient_row(patient_id):
    """Fetch one patient from the table owned by this service."""
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT patient_id, name, email, phone,
                   insurance_plan_code, completed_visits
            FROM patients
            WHERE patient_id = %s
            """,
            (patient_id,)
        )
        return cursor.fetchone()
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


def read_json_body():
    """Return a JSON object, or None when the request body is invalid."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None
    return data


def validate_registration(data):
    """Validate registration fields according to section 5.2 of the brief."""
    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    password = data.get("password")
    plan_code = data.get("insurance_plan_code")

    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 100:
        return None, "Name is required and must not exceed 100 characters"

    if not isinstance(email, str):
        return None, "A valid email address is required"
    email = email.strip().lower()
    if len(email) > 100 or "@" not in email:
        return None, "A valid email address is required"

    if not isinstance(phone, str) or not re.fullmatch(r"01\d{9}", phone.strip()):
        return None, "Phone must be 11 digits and start with 01"
    phone = phone.strip()

    if not isinstance(password, str) or len(password) < 6:
        return None, "Password must be at least 6 characters long"

    if plan_code is not None:
        if not isinstance(plan_code, str):
            return None, "Insurance plan code must be a string"
        plan_code = plan_code.strip().upper() or None
        if plan_code is not None and len(plan_code) > 20:
            return None, "Insurance plan code must not exceed 20 characters"

    validated = {
        "name": name.strip(),
        "email": email,
        "phone": phone,
        "password": password,
        "insurance_plan_code": plan_code
    }
    return validated, None


def verify_insurance_plan(plan_code):
    """Ask Billing Service to validate a selected insurance plan.

    Returns (True, None) for a valid plan, (False, 400-response) for an
    unknown plan, or (False, 503-response) when Billing cannot be reached.
    """
    url = (
        config.BILLING_SERVICE_URL.rstrip("/")
        + "/api/billing/plans/"
        + quote(plan_code, safe="")
    )

    try:
        response = requests.get(url, timeout=config.REQUEST_TIMEOUT)
    except requests.exceptions.RequestException:
        app.logger.exception("Could not contact Billing Service")
        return False, error_response(
            "SERVICE_UNAVAILABLE",
            "Billing service is unavailable",
            503
        )

    if response.status_code == 404:
        return False, error_response(
            "VALIDATION_ERROR",
            "The selected insurance plan does not exist",
            400
        )

    if response.status_code != 200:
        return False, error_response(
            "SERVICE_UNAVAILABLE",
            "Could not verify the insurance plan with Billing service",
            503
        )

    try:
        plan_data = response.json()
    except ValueError:
        return False, error_response(
            "SERVICE_UNAVAILABLE",
            "Billing service returned an invalid response",
            503
        )

    if not isinstance(plan_data, dict) or plan_data.get("plan_code") != plan_code:
        return False, error_response(
            "SERVICE_UNAVAILABLE",
            "Billing service returned an unexpected response",
            503
        )

    return True, None


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({
        "service": config.SERVICE_NAME,
        "status": "UP"
    }), 200


# ---------------------------------------------------------------------------
# Register a patient
# POST /api/patients/register
# ---------------------------------------------------------------------------

@app.route("/api/patients/register", methods=["POST"])
def register_patient():
    data = read_json_body()
    if data is None:
        return error_response(
            "VALIDATION_ERROR",
            "Request body must be valid JSON",
            400
        )

    patient_data, validation_error = validate_registration(data)
    if validation_error:
        return error_response("VALIDATION_ERROR", validation_error, 400)

    # Check the selected insurance plan through Billing Service, not its table.
    plan_code = patient_data["insurance_plan_code"]
    if plan_code:
        is_valid, failure_response = verify_insurance_plan(plan_code)
        if not is_valid:
            return failure_response

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # The database UNIQUE constraint is also retained as protection against
        # two registration requests arriving at almost the same time.
        cursor.execute(
            "SELECT patient_id FROM patients WHERE email = %s",
            (patient_data["email"],)
        )
        if cursor.fetchone() is not None:
            return error_response(
                "EMAIL_EXISTS",
                "An account with this email already exists",
                409
            )

        password_hash = generate_password_hash(patient_data["password"])

        cursor.execute(
            """
            INSERT INTO patients
                (name, email, phone, password_hash, insurance_plan_code)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                patient_data["name"],
                patient_data["email"],
                patient_data["phone"],
                password_hash,
                patient_data["insurance_plan_code"]
            )
        )
        connection.commit()
        patient_id = cursor.lastrowid

        cursor.execute(
            """
            SELECT patient_id, name, email, phone,
                   insurance_plan_code, completed_visits
            FROM patients
            WHERE patient_id = %s
            """,
            (patient_id,)
        )
        patient = cursor.fetchone()

        return jsonify(patient_to_json(patient)), 201

    except mysql.connector.IntegrityError as error:
        if error.errno == 1062:
            return error_response(
                "EMAIL_EXISTS",
                "An account with this email already exists",
                409
            )
        app.logger.exception("Patient registration integrity error")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Patient database is unavailable",
            503
        )

    except mysql.connector.Error:
        app.logger.exception("Patient registration database error")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Patient database is unavailable",
            503
        )

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


# ---------------------------------------------------------------------------
# Patient login
# POST /api/patients/login
# ---------------------------------------------------------------------------

@app.route("/api/patients/login", methods=["POST"])
def login_patient():
    data = read_json_body()
    if data is None:
        return error_response(
            "VALIDATION_ERROR",
            "Request body must be valid JSON",
            400
        )

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not email.strip() or "@" not in email:
        return error_response(
            "VALIDATION_ERROR",
            "A valid email address is required",
            400
        )

    if not isinstance(password, str) or not password:
        return error_response(
            "VALIDATION_ERROR",
            "Password is required",
            400
        )

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT patient_id, name, password_hash
            FROM patients
            WHERE email = %s
            """,
            (email.strip().lower(),)
        )
        patient = cursor.fetchone()

        if patient is None or not check_password_hash(
            patient["password_hash"], password
        ):
            return error_response(
                "INVALID_CREDENTIALS",
                "Email or password is incorrect",
                401
            )

        # The assignment specifies this small login response. Do not return
        # the stored password hash.
        return jsonify({
            "patient_id": patient["patient_id"],
            "name": patient["name"]
        }), 200

    except mysql.connector.Error:
        app.logger.exception("Patient login database error")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Patient database is unavailable",
            503
        )

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


# ---------------------------------------------------------------------------
# Get patient profile
# GET /api/patients/<patient_id>
# ---------------------------------------------------------------------------

@app.route("/api/patients/<int:patient_id>", methods=["GET"])
def get_patient_profile(patient_id):
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT patient_id, name, email, phone,
                   insurance_plan_code, completed_visits
            FROM patients
            WHERE patient_id = %s
            """,
            (patient_id,)
        )
        patient = cursor.fetchone()

        if patient is None:
            return error_response(
                "NOT_FOUND",
                "Patient not found",
                404
            )

        return jsonify(patient_to_json(patient)), 200

    except mysql.connector.Error:
        app.logger.exception("Patient profile database error")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Patient database is unavailable",
            503
        )

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


# ---------------------------------------------------------------------------
# Add one completed visit
# PUT /api/patients/<patient_id>/visits
# ---------------------------------------------------------------------------

@app.route("/api/patients/<int:patient_id>/visits", methods=["PUT"])
def add_completed_visit(patient_id):
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Increment in one SQL statement to avoid a read-then-write race.
        cursor.execute(
            """
            UPDATE patients
            SET completed_visits = completed_visits + 1
            WHERE patient_id = %s
            """,
            (patient_id,)
        )

        if cursor.rowcount == 0:
            connection.rollback()
            return error_response(
                "NOT_FOUND",
                "Patient not found",
                404
            )

        connection.commit()

        cursor.execute(
            "SELECT patient_id, completed_visits FROM patients WHERE patient_id = %s",
            (patient_id,)
        )
        updated_patient = cursor.fetchone()

        return jsonify({
            "patient_id": updated_patient["patient_id"],
            "completed_visits": updated_patient["completed_visits"]
        }), 200

    except mysql.connector.Error:
        if connection is not None:
            connection.rollback()
        app.logger.exception("Updating completed visits failed")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Patient database is unavailable",
            503
        )

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()


# ---------------------------------------------------------------------------
# Patient appointment history (Phase 3)
# GET /api/patients/<patient_id>/appointments
# ---------------------------------------------------------------------------

@app.route("/api/patients/<int:patient_id>/appointments", methods=["GET"])
def get_patient_appointments(patient_id):
    # First confirm the patient exists using this service's own table.
    try:
        patient = get_patient_row(patient_id)
    except mysql.connector.Error:
        app.logger.exception("Could not load patient before appointment lookup")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Patient database is unavailable",
            503
        )

    if patient is None:
        return error_response(
            "NOT_FOUND",
            "Patient not found",
            404
        )

    # Appointment records belong to Appointment Service. Never query its table.
    url = config.APPOINTMENT_SERVICE_URL.rstrip("/") + "/api/appointments"

    try:
        response = requests.get(
            url,
            params={"patient_id": patient_id},
            timeout=config.REQUEST_TIMEOUT
        )
    except requests.exceptions.RequestException:
        app.logger.exception("Could not contact Appointment Service")
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Appointment service is unavailable",
            503
        )

    if response.status_code != 200:
        app.logger.error(
            "Appointment Service returned HTTP %s", response.status_code
        )
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Could not retrieve appointments from Appointment service",
            503
        )

    try:
        appointment_data = response.json()
    except ValueError:
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Appointment service returned an invalid response",
            503
        )

    # Accept either a direct list or an object containing an appointments list.
    if isinstance(appointment_data, list):
        appointments = appointment_data
    elif (
        isinstance(appointment_data, dict)
        and isinstance(appointment_data.get("appointments"), list)
    ):
        appointments = appointment_data["appointments"]
    else:
        return error_response(
            "SERVICE_UNAVAILABLE",
            "Appointment service returned an unexpected response",
            503
        )

    return jsonify({
        "patient": patient_to_json(patient),
        "appointments": appointments
    }), 200


# ---------------------------------------------------------------------------
# Standard JSON error handlers
# ---------------------------------------------------------------------------

@app.errorhandler(HTTPException)
def handle_http_exception(error):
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
    app.logger.exception("Unexpected Patient Service error")
    return error_response(
        "INTERNAL_SERVER_ERROR",
        "An unexpected error occurred",
        500
    )


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=config.PORT,
        debug=False
    )
