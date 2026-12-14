# Phase 2 Notification Service

- `POST /api/notifications/send`: JSON appointment_id (positive integer) and
  type CONFIRMED. Reads Appointment, Patient, Doctor, slot and Billing invoice
  through REST (three-second timeout). Saves EMAIL and SMS together in
  notification_log, prints simulated delivery, and returns 201 {"logged":2}.
- `GET /api/notifications?patient_id=...`: array ordered newest first. Missing
  or invalid filter returns 400. Dependency/DB failures return JSON errors.

Use the service .env.example and requirements.txt. No real email/SMS provider
is used. This implementation covers Phase 2; cancellation/completion belong to
Phase 3. SQL accesses notification_log only.

Import `postman/phase2.postman_collection.json` from this service directory.
Read-only checks need database SELECT access. Mutation checks need the new
Appointment lookup and Billing invoice lookup, a CONFIRMED appointment and a
disposable database. Each explicit send writes two new rows; do not resend
automatically after an ambiguous timeout.

Billing implementation is intentionally excluded from this work at the user's
request. Successful integrated delivery awaits its invoice endpoints.

Verification boundary: MySQL integration was deferred at the user's request.
Contract checks use controlled database/service responses; successful
end-to-end booking requires the pending Billing invoice APIs and a MySQL run.
