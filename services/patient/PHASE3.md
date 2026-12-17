# Phase 3: Patient appointment history and My Appointments

Owner: Ahmed Sheref Sayed, 20230542 (Phase 3 task 3).
Base: feature/phase2-final-integration at 889cb7c.

## Request flow

MyAppointmentsServlet takes patient_id from the login session and calls
GET /api/patients/{patient_id}/appointments. Patient checks its own patients
table, requests the patient's appointments from Appointment, and enriches each
with Doctor and slot details through Doctor Service. Repeated doctor/slot IDs
are cached for that request only. Records remain in Appointment's newest-first
order. SQL never accesses another service's tables.

Response retains {"patient": {...}, "appointments": [...]} and adds doctor and
slot objects to each appointment. The Servlet reads profile fields from patient,
then forwards to my-appointments.jsp. All displayed values are HTML escaped.
An empty list is a successful response; dependency failures are JSON 503, not an
empty list. Unknown patients return 404. Invalid/foreign dependency records are
rejected before returning the history.

## Frontend integration

The existing MyAppointmentsServlet, my-appointments.jsp and CancelServlet were
adapted from feature/frontend (1870af1). The Browse Doctors page links to history.
Only CONFIRMED records have a Cancel button. CancelServlet verifies the session
patient owns the appointment and its status before calling Appointment cancel.
It does not implement the cancellation workflow or write appointment data.
Cancellation/completion, Doctor Dashboard and optional F2 rescheduling remain
with their assigned owners; this branch does not show unimplemented F2 controls.

## Run and verify

Configure the normal Patient DB variables plus APPOINTMENT_SERVICE_URL and
DOCTOR_SERVICE_URL (ports 5001 and 5002 by default). Follow the main README for
starting services and building/deploying the WAR on Tomcat 10.1.

Import services/patient/postman/phase3-history.postman_collection.json.
The setup folder registers two unique patients, selects an available slot and
books for patient A through the real booking flow. Run Setup followed by History
on a disposable database. Patient B's history must remain empty. Only demonstration passwords are included; database secrets remain local.

In the browser: login, follow My Appointments, check name, insurance, visit count,
doctor, room, date/time, reason and all statuses. Only confirmed cards can cancel.
Check empty history, another session and a stopped Appointment/Doctor service.
Do not treat a failed dependency as a patient with no appointments.

The base includes Appointment list/detail endpoints and Phase 2 Billing and
Notification. Successful cancellation requires the team's separate Phase 3
Appointment cancel endpoint; unavailable/missing cancellation returns the shared
error page. No integration merge is part of this branch.


## Verification

- 44 integration checks passed using an isolated MySQL 8 instance, all five real
  Flask services and Tomcat 10.1. WAR build passed.
- Newman: 19 assertions passed across setup/history and the two dependency-outage
  folders. The setup makes a real booking with a persisted invoice and two logs.
- 15 additional controlled-response checks passed for malformed/foreign records,
  invalid dependency data, timeouts and per-request lookup caching.
- Verified patient isolation, an empty history, profile metadata, newest-first
  order, doctor/slot details, escaped reason text, session protection, cancellation
  ownership checks, and clean errors when Patient, Appointment, Doctor or MySQL
  was stopped. The test Patient DB user could not SELECT appointments.

Limits: cancelled/completed history records were seeded in the disposable
database, not produced by the separate cancellation/completion workflows. The
successful cancellation flow still requires its owner's Appointment endpoint.
Page checks exercised real Tomcat HTTP/JSP rendering; visual browser layout was
not reviewed. Existing development data was not used or reset.
