# Phase 2 Doctor & Schedule integration

The required Doctor endpoints support booking and notification integration:
`GET /api/doctors`, `GET /api/doctors/{doctor_id}`, `GET /api/doctors/{doctor_id}/slots`,
`GET /api/slots/{slot_id}`, `PUT /api/slots/{slot_id}/reserve`, and `PUT /api/slots/{slot_id}/release`.

Import `postman/phase2.postman_collection.json` from this service directory. Run
**Read-only checks** first. The mutation folder requires an AVAILABLE slot in a
disposable database: reserve succeeds, another reserve returns 409, then release
makes it AVAILABLE again. Use a slot belonging to `doctor_id`.

Appointment owns booking orchestration and compensation. Notification reads
doctor/slot details over HTTP. Doctor reads/writes only doctors and slots.
SQL reservation remains conditional on AVAILABLE, so concurrent bookings cannot
both reserve one slot. Date/time contracts are YYYY-MM-DD and HH:MM.

Verification boundary: MySQL integration was deferred at the user's request.
Contract checks use controlled database/service responses; successful
end-to-end booking requires the pending Billing invoice APIs and a MySQL run.
