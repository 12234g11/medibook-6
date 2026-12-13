# Phase 2 booking confirmation

BookServlet accepts POST /confirm-booking, /book and /BookServlet. It uses only
the logged-in session patient_id; request patient_id and supplied prices are
ignored. It sends IDs/reason to Appointment and renders the returned doctor,
slot, invoice and notification state in confirmation.jsp. Output is escaped.
Service JSON errors use the existing shared error page.

Set appointment.service.url in config.properties (default localhost:5001).
Build webapp/medibook-webapp with Maven and deploy medibook-webapp.war on Tomcat
10.1 with Java 17. The Patient branch supplies the quotation form handoff.

HTTP/browser checklist on a disposable database:
1. Anonymous booking redirects to login.
2. Log in, select slot, review quote, confirm, check appointment ID and totals.
3. Try a different patient_id in the form: the saved patient must remain the
   session patient. Double-booking the slot shows 409.
4. Stop Billing: show 503, release slot, cancel saved appointment.
5. Stop Notification after Billing is ready: show confirmed booking and FAILED
   notification notice, with the invoice still saved.
6. Check displayed values containing <, >, quotes and ampersands are escaped.

Billing is intentionally unchanged. Full successful booking remains blocked
until its invoice POST/GET endpoints are provided. No integration merge is
performed by these changes.

Verification boundary: MySQL integration was deferred at the user's request.
Contract checks use controlled database/service responses; successful
end-to-end booking requires the pending Billing invoice APIs and a MySQL run.
