"""Unit tests for Person 5 backend reliability changes.

Run from the project root:
    python -m unittest discover -s services/appointment/tests -v

Or from services/appointment:
    python -m unittest discover -s tests -v

These tests mock network/database boundaries. They do not replace the live
Postman tests against MySQL and the five Flask services.
"""

import unittest
from pathlib import Path
import sys
from unittest.mock import patch

# Make imports work both from the repository root and from this service folder.
SERVICE_DIR = str(Path(__file__).resolve().parents[1])
if SERVICE_DIR not in sys.path:
    sys.path.insert(0, SERVICE_DIR)

import requests

# The tested booking paths are network/DB mocked. Keep the unit tests runnable
# even when mysql-connector-python has not yet been installed locally.
try:
    import mysql.connector  # noqa: F401
except ModuleNotFoundError:
    import sys
    import types

    mysql_module = types.ModuleType("mysql")
    connector_module = types.ModuleType("mysql.connector")
    connector_module.Error = type("MySQLConnectorError", (Exception,), {})
    mysql_module.connector = connector_module
    sys.modules["mysql"] = mysql_module
    sys.modules["mysql.connector"] = connector_module

import booking
import lifecycle

try:
    from app import app as appointment_app
except ModuleNotFoundError:
    # Flask is part of the service requirements; skip only HTTP-client tests
    # when the developer has not installed those requirements yet.
    appointment_app = None


class ServiceCallReliabilityTests(unittest.TestCase):
    @patch("booking.requests.request")
    def test_timeout_marks_remote_write_as_possibly_committed(self, request_mock):
        request_mock.side_effect = requests.Timeout("read timed out")

        with self.assertRaises(booking.BookingError) as raised:
            booking.call_service("POST", "http://billing/api/billing/invoices")

        self.assertEqual(raised.exception.status, 503)
        self.assertEqual(raised.exception.code, "SERVICE_UNAVAILABLE")
        self.assertTrue(raised.exception.may_have_committed)

    @patch("booking.requests.request")
    def test_connection_reset_is_treated_as_ambiguous(self, request_mock):
        request_mock.side_effect = requests.ConnectionError("connection reset by peer")

        with self.assertRaises(booking.BookingError) as raised:
            booking.call_service("POST", "http://billing/api/billing/invoices")

        self.assertTrue(raised.exception.may_have_committed)

    @patch("booking.requests.request")
    def test_connection_refused_is_not_marked_as_committed(self, request_mock):
        request_mock.side_effect = requests.ConnectionError("connection refused")

        with self.assertRaises(booking.BookingError) as raised:
            booking.call_service("POST", "http://billing/api/billing/invoices")

        self.assertEqual(raised.exception.status, 503)
        self.assertFalse(raised.exception.may_have_committed)


class BookingCompensationTests(unittest.TestCase):
    @patch("booking.call_service")
    def test_existing_invoice_conflict_marks_invoice_for_compensation(self, call_service_mock):
        call_service_mock.side_effect = booking.BookingError(
            "INVOICE_EXISTS", "An invoice already exists", 409
        )

        with self.assertRaises(booking.BookingError) as raised:
            booking.create_invoice(81, 7, 3)

        self.assertEqual(raised.exception.code, "INVOICE_EXISTS")
        self.assertTrue(raised.exception.may_have_committed)

    @patch("booking.cancel_saved_appointment")
    @patch("booking.release_slot")
    @patch("booking.call_service")
    def test_possible_invoice_is_cancelled_before_slot_and_appointment(
        self, call_service_mock, release_mock, cancel_appointment_mock
    ):
        call_service_mock.return_value = {
            "appointment_id": 81,
            "status": "CANCELLED",
        }
        order = []
        call_service_mock.side_effect = lambda *a, **k: (
            order.append("invoice"),
            {"appointment_id": 81, "status": "CANCELLED"},
        )[1]
        release_mock.side_effect = lambda _slot_id: order.append("slot")
        cancel_appointment_mock.side_effect = lambda _appointment_id: order.append("appointment")

        booking.compensate_booking(12, 81, invoice_may_exist=True)

        self.assertEqual(order, ["invoice", "slot", "appointment"])
        call_service_mock.assert_called_once_with(
            "PUT", f"{booking.BILLING_SERVICE_URL}/api/billing/invoices/81/cancel"
        )

    @patch("booking.cancel_saved_appointment")
    @patch("booking.release_slot")
    @patch("booking.call_service")
    def test_timed_out_invoice_cancel_is_verified_with_get(
        self, call_service_mock, release_mock, cancel_appointment_mock
    ):
        call_service_mock.side_effect = [
            booking.BookingError(
                "SERVICE_UNAVAILABLE", "Billing response timed out", 503,
                may_have_committed=True,
            ),
            {"appointment_id": 81, "status": "CANCELLED"},
        ]

        booking.compensate_booking(12, 81, invoice_may_exist=True)

        self.assertEqual(call_service_mock.call_count, 2)
        self.assertEqual(call_service_mock.call_args_list[1].args, (
            "GET", f"{booking.BILLING_SERVICE_URL}/api/billing/invoices/81"
        ))
        release_mock.assert_called_once_with(12)
        cancel_appointment_mock.assert_called_once_with(81)

    @patch("booking.cancel_saved_appointment")
    @patch("booking.release_slot")
    @patch("booking.call_service")
    def test_missing_invoice_is_acceptable_during_compensation(
        self, call_service_mock, release_mock, cancel_appointment_mock
    ):
        call_service_mock.side_effect = booking.BookingError(
            "NOT_FOUND", "Invoice not found", 404
        )

        booking.compensate_booking(12, 81, invoice_may_exist=True)

        release_mock.assert_called_once_with(12)
        cancel_appointment_mock.assert_called_once_with(81)

    @patch("booking.cancel_saved_appointment")
    @patch("booking.release_slot")
    @patch("booking.call_service")
    def test_ambiguous_invoice_response_followed_by_404_is_acceptable(
        self, call_service_mock, release_mock, cancel_appointment_mock
    ):
        call_service_mock.side_effect = [
            booking.BookingError(
                "SERVICE_UNAVAILABLE", "Billing returned 500", 503,
                may_have_committed=True,
            ),
            booking.BookingError("NOT_FOUND", "Invoice not found", 404),
        ]

        booking.compensate_booking(12, 81, invoice_may_exist=True)

        self.assertEqual(call_service_mock.call_count, 2)
        release_mock.assert_called_once_with(12)
        cancel_appointment_mock.assert_called_once_with(81)

    @patch("booking.cancel_saved_appointment")
    @patch("booking.release_slot")
    @patch("booking.call_service")
    def test_already_cancelled_invoice_is_verified_and_accepted(
        self, call_service_mock, release_mock, cancel_appointment_mock
    ):
        call_service_mock.side_effect = [
            booking.BookingError("INVALID_STATUS", "Already cancelled", 409),
            {"appointment_id": 81, "status": "CANCELLED"},
        ]

        booking.compensate_booking(12, 81, invoice_may_exist=True)

        self.assertEqual(call_service_mock.call_count, 2)
        release_mock.assert_called_once_with(12)
        cancel_appointment_mock.assert_called_once_with(81)

    @patch("booking.cancel_saved_appointment")
    @patch("booking.release_slot")
    @patch("booking.call_service")
    def test_all_compensation_actions_are_attempted_even_if_invoice_cleanup_fails(
        self, call_service_mock, release_mock, cancel_appointment_mock
    ):
        call_service_mock.side_effect = booking.BookingError(
            "SERVICE_UNAVAILABLE", "Billing is unavailable", 503
        )

        with patch.object(booking.logger, "exception"), patch.object(booking.logger, "error"):
            with self.assertRaises(booking.BookingError) as raised:
                booking.compensate_booking(12, 81, invoice_may_exist=True)

        self.assertEqual(raised.exception.status, 503)
        release_mock.assert_called_once_with(12)
        cancel_appointment_mock.assert_called_once_with(81)

    @patch("booking.send_notification")
    @patch("booking.create_invoice")
    @patch("booking.save_appointment", return_value=81)
    @patch("booking.reserve_slot")
    @patch("booking.get_doctor")
    @patch("booking.verify_slot")
    @patch("booking.verify_patient")
    def test_notification_failure_does_not_fail_successful_booking(
        self,
        verify_patient_mock,
        verify_slot_mock,
        get_doctor_mock,
        reserve_mock,
        save_mock,
        invoice_mock,
        notification_mock,
    ):
        verify_slot_mock.return_value = {
            "slot_id": 12,
            "slot_date": "2026-12-27",
            "start_time": "10:00",
        }
        get_doctor_mock.return_value = {
            "doctor_id": 3,
            "name": "Dr. Test",
            "room": "A-101",
        }
        invoice_mock.return_value = {
            "total": 100.0,
            "insurance_covered": 0.0,
            "booking_fee": 26.0,
        }
        notification_mock.side_effect = booking.BookingError(
            "SERVICE_UNAVAILABLE", "Notification is down", 503
        )

        with patch.object(booking.logger, "warning"):
            result = booking.book_appointment({
                "patient_id": 7,
                "doctor_id": 3,
                "slot_id": 12,
                "reason": "Checkup",
            })

        self.assertEqual(result["appointment_id"], 81)
        self.assertEqual(result["status"], "CONFIRMED")
        self.assertEqual(result["notification"], "FAILED")

    @patch("booking.compensate_booking")
    @patch("booking.create_invoice")
    @patch("booking.save_appointment", return_value=81)
    @patch("booking.reserve_slot")
    @patch("booking.get_doctor")
    @patch("booking.verify_slot")
    @patch("booking.verify_patient")
    def test_invoice_timeout_requests_invoice_cleanup(
        self,
        verify_patient_mock,
        verify_slot_mock,
        get_doctor_mock,
        reserve_mock,
        save_mock,
        invoice_mock,
        compensate_mock,
    ):
        verify_slot_mock.return_value = {
            "slot_id": 12,
            "slot_date": "2026-12-27",
            "start_time": "10:00",
        }
        get_doctor_mock.return_value = {
            "doctor_id": 3,
            "name": "Dr. Test",
            "room": "A-101",
        }
        invoice_mock.side_effect = booking.BookingError(
            "SERVICE_UNAVAILABLE", "Billing timed out", 503,
            may_have_committed=True,
        )

        with self.assertRaises(booking.BookingError):
            booking.book_appointment({
                "patient_id": 7,
                "doctor_id": 3,
                "slot_id": 12,
                "reason": "Checkup",
            })

        compensate_mock.assert_called_once_with(
            12, 81, invoice_may_exist=True
        )


class LifecycleAndHttpErrorTests(unittest.TestCase):
    def test_notification_failure_is_best_effort_for_lifecycle(self):
        with patch.object(
            lifecycle,
            "call_service",
            side_effect=booking.BookingError(
                "SERVICE_UNAVAILABLE", "Notification is down", 503
            ),
        ):
            # The function must log the notification failure and return rather
            # than propagating it to a successful cancel/complete operation.
            with patch.object(lifecycle.logger, "exception"):
                lifecycle.notify_patient(81, "CANCELLED")

    def test_cancel_dependency_failure_happens_before_status_change(self):
        appointment = {
            "appointment_id": 81,
            "patient_id": 7,
            "doctor_id": 3,
            "slot_id": 12,
            "status": "CONFIRMED",
        }
        with patch.object(lifecycle, "get_confirmed_appointment", return_value=appointment), \
             patch.object(
                 lifecycle,
                 "check_dependency",
                 side_effect=booking.BookingError(
                     "SERVICE_UNAVAILABLE", "Billing is down", 503
                 ),
             ), \
             patch.object(lifecycle, "change_status") as change_status_mock:
            with self.assertRaises(booking.BookingError) as raised:
                lifecycle.cancel_appointment(81)

        self.assertEqual(raised.exception.status, 503)
        change_status_mock.assert_not_called()

    def test_complete_dependency_failure_happens_before_status_change(self):
        appointment = {
            "appointment_id": 81,
            "patient_id": 7,
            "doctor_id": 3,
            "slot_id": 12,
            "status": "CONFIRMED",
        }
        with patch.object(lifecycle, "get_confirmed_appointment", return_value=appointment), \
             patch.object(
                 lifecycle,
                 "check_dependency",
                 side_effect=booking.BookingError(
                     "SERVICE_UNAVAILABLE", "Patient is down", 503
                 ),
             ), \
             patch.object(lifecycle, "change_status") as change_status_mock:
            with self.assertRaises(booking.BookingError) as raised:
                lifecycle.complete_appointment(81)

        self.assertEqual(raised.exception.status, 503)
        change_status_mock.assert_not_called()

    @unittest.skipIf(appointment_app is None, "Install services/appointment/requirements.txt to run Flask endpoint tests")
    def test_cancel_endpoint_returns_standard_503_json(self):
        client = appointment_app.test_client()
        with patch("app.cancel_appointment", side_effect=booking.BookingError(
            "SERVICE_UNAVAILABLE", "Billing Service is unavailable", 503
        )):
            response = client.put("/api/appointments/81/cancel")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.get_json(), {
            "error": {
                "code": "SERVICE_UNAVAILABLE",
                "message": "Billing Service is unavailable",
            }
        })

    @unittest.skipIf(appointment_app is None, "Install services/appointment/requirements.txt to run Flask endpoint tests")
    def test_complete_endpoint_returns_standard_503_json(self):
        client = appointment_app.test_client()
        with patch("app.complete_appointment", side_effect=booking.BookingError(
            "SERVICE_UNAVAILABLE", "Patient Service is unavailable", 503
        )):
            response = client.put("/api/appointments/81/complete")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.get_json(), {
            "error": {
                "code": "SERVICE_UNAVAILABLE",
                "message": "Patient Service is unavailable",
            }
        })


if __name__ == "__main__":
    unittest.main()
