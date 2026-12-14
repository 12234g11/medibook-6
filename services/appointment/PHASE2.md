# Phase 2 Appointment integration

- `POST /api/appointments/book`: validates and orchestrates booking.
- `GET /api/appointments/{appointment_id}`: one record, 404 if absent.
- `GET /api/appointments?patient_id=...`: array, newest first; missing/invalid filter is 400.

IDs are positive integers. JSON timestamps use ISO 8601. SQL accesses only
appointments. DB/service failures use the team JSON error format and HTTP 503.
Configure DB_NAME/DB_HOST/DB_PORT/DB_USER/DB_PASSWORD and the four *_SERVICE_URL
environment variables; the default ports remain 5001-5005.

Import `postman/phase2.postman_collection.json` from this service directory.
Run Read-only checks first. Mutation checks need a registered patient, an
AVAILABLE slot for the selected doctor, and all dependencies ready.

Billing's POST/GET invoice endpoints are a pending external dependency. No
Billing changes are included here. With Billing unavailable or missing its
invoice endpoint, expect 503, a CANCELLED appointment and an AVAILABLE slot.
With Notification unavailable after a successful invoice, expect 201 CONFIRMED
and notification FAILED. Verify both cases using a disposable database only.

Verification boundary: MySQL integration was deferred at the user's request.
Contract checks use controlled database/service responses; successful
end-to-end booking requires the pending Billing invoice APIs and a MySQL run.
