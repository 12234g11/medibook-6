from datetime import date, datetime, timedelta

from flask import Flask, g, jsonify, request
import mysql.connector
from werkzeug.exceptions import HTTPException

import config


app = Flask(__name__)


def error_response(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status


def get_db_connection():
    # Each request gets its own connection; concurrent requests never share one.
    if "db" not in g:
        g.db = mysql.connector.connect(
            host=config.DB_HOST,
            port=config.DB_PORT,
            database=config.DB_NAME,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            connection_timeout=5,
        )
    return g.db


@app.teardown_appcontext
def close_db_connection(error=None):
    connection = g.pop("db", None)
    if connection is not None:
        try:
            # Successful writes explicitly commit. Reads and failed writes end here.
            if connection.in_transaction:
                connection.rollback()
        except mysql.connector.Error:
            app.logger.error("Doctor database rollback failed")
        finally:
            try:
                connection.close()
            except mysql.connector.Error:
                app.logger.error("Doctor database close failed")


def fetch_one(sql, params):
    with get_db_connection().cursor(dictionary=True) as cursor:
        cursor.execute(sql, params)
        return cursor.fetchone()


def doctor_json(row):
    return {
        "doctor_id": row["doctor_id"],
        "name": row["name"],
        "specialty": row["specialty"],
        "consultation_fee": round(float(row["consultation_fee"]), 2),
        "room": row["room"],
    }


def slot_json(row):
    # MySQL Connector returns DATE as date and TIME as timedelta.
    start_time = row["start_time"]
    if isinstance(start_time, timedelta):
        start_time = datetime.min + start_time
    return {
        "slot_id": row["slot_id"],
        "doctor_id": row["doctor_id"],
        "slot_date": row["slot_date"].isoformat(),
        "start_time": start_time.strftime("%H:%M"),
        "status": row["status"],
    }


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"service": config.SERVICE_NAME, "status": "UP"}), 200


@app.route("/api/doctors", methods=["GET"])
def list_doctors():
    specialty = request.args.get("specialty")
    with get_db_connection().cursor(dictionary=True) as cursor:
        if specialty is None:
            cursor.execute(
                "SELECT doctor_id, name, specialty, consultation_fee, room "
                "FROM doctors ORDER BY doctor_id"
            )
        else:
            cursor.execute(
                "SELECT doctor_id, name, specialty, consultation_fee, room "
                "FROM doctors WHERE specialty = %s ORDER BY doctor_id",
                (specialty.strip(),),
            )
        doctors = cursor.fetchall()
    return jsonify([doctor_json(row) for row in doctors]), 200


@app.route("/api/doctors/<int:doctor_id>", methods=["GET"])
def get_doctor(doctor_id):
    row = fetch_one(
        "SELECT doctor_id, name, specialty, consultation_fee, room "
        "FROM doctors WHERE doctor_id = %s",
        (doctor_id,),
    )
    if row is None:
        return error_response("NOT_FOUND", "Doctor not found", 404)
    return jsonify(doctor_json(row)), 200


@app.route("/api/doctors/<int:doctor_id>/slots", methods=["GET"])
def list_available_slots(doctor_id):
    if fetch_one("SELECT doctor_id FROM doctors WHERE doctor_id = %s", (doctor_id,)) is None:
        return error_response("NOT_FOUND", "Doctor not found", 404)

    slot_date = request.args.get("date")
    if slot_date is not None:
        try:
            parsed_date = date.fromisoformat(slot_date)
            if parsed_date.isoformat() != slot_date:
                raise ValueError("Date must use YYYY-MM-DD")
        except ValueError:
            return error_response("VALIDATION_ERROR", "Date must use YYYY-MM-DD", 400)

    with get_db_connection().cursor(dictionary=True) as cursor:
        if slot_date is None:
            cursor.execute(
                "SELECT slot_id, doctor_id, slot_date, start_time, status "
                "FROM slots WHERE doctor_id = %s AND status = 'AVAILABLE' "
                "ORDER BY slot_date, start_time",
                (doctor_id,),
            )
        else:
            cursor.execute(
                "SELECT slot_id, doctor_id, slot_date, start_time, status "
                "FROM slots WHERE doctor_id = %s AND status = 'AVAILABLE' "
                "AND slot_date = %s ORDER BY slot_date, start_time",
                (doctor_id, parsed_date),
            )
        slots = cursor.fetchall()
    return jsonify([slot_json(row) for row in slots]), 200


@app.route("/api/slots/<int:slot_id>", methods=["GET"])
def get_slot(slot_id):
    row = fetch_one(
        "SELECT slot_id, doctor_id, slot_date, start_time, status "
        "FROM slots WHERE slot_id = %s",
        (slot_id,),
    )
    if row is None:
        return error_response("NOT_FOUND", "Slot not found", 404)
    return jsonify(slot_json(row)), 200


def change_slot_status(slot_id, reserve):
    connection = get_db_connection()
    with connection.cursor(dictionary=True) as cursor:
        # The status check belongs INSIDE the UPDATE, never in an earlier SELECT.
        if reserve:
            cursor.execute(
                "UPDATE slots SET status = 'BOOKED' "
                "WHERE slot_id = %s AND status = 'AVAILABLE'",
                (slot_id,),
            )
        else:
            cursor.execute(
                "UPDATE slots SET status = 'AVAILABLE' "
                "WHERE slot_id = %s AND status = 'BOOKED'",
                (slot_id,),
            )

        changed = cursor.rowcount
        cursor.execute(
            "SELECT slot_id, doctor_id, slot_date, start_time, status "
            "FROM slots WHERE slot_id = %s",
            (slot_id,),
        )
        row = cursor.fetchone()
        if changed == 0:
            connection.rollback()
            if row is None:
                return error_response("NOT_FOUND", "Slot not found", 404)
            if reserve:
                return error_response("SLOT_NOT_AVAILABLE", "Slot is already booked", 409)
            return error_response("INVALID_STATUS", "Slot is not currently booked", 409)

        result = slot_json(row)
        connection.commit()
    return jsonify(result), 200


@app.route("/api/slots/<int:slot_id>/reserve", methods=["PUT"])
def reserve_slot(slot_id):
    return change_slot_status(slot_id, reserve=True)


@app.route("/api/slots/<int:slot_id>/release", methods=["PUT"])
def release_slot(slot_id):
    return change_slot_status(slot_id, reserve=False)


@app.errorhandler(mysql.connector.Error)
def handle_database_error(error):
    app.logger.error("Doctor database operation failed (errno=%s)", error.errno)
    return error_response("SERVICE_UNAVAILABLE", "Doctor database is unavailable", 503)


@app.errorhandler(HTTPException)
def handle_http_error(error):
    codes = {400: "VALIDATION_ERROR", 404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}
    response, status = error_response(
        codes.get(error.code, "HTTP_ERROR"), error.description, error.code
    )
    if error.code == 405 and error.valid_methods:
        response.headers["Allow"] = ", ".join(sorted(error.valid_methods))
    return response, status


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    app.logger.error("Unexpected Doctor Service error (%s)", type(error).__name__)
    return error_response("INTERNAL_SERVER_ERROR", "An unexpected error occurred", 500)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=config.PORT, debug=False, threaded=True)
