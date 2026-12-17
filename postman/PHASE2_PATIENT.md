# Phase 2 Patient and quotation handoff

QuoteServlet/book.jsp already retrieve doctor and slot details and request the
Billing quote. Patient identity comes from the login session. Patient development debug mode is disabled. The booking form
now posts to /confirm-booking, supplied by the Frontend branch's BookServlet.
The /book compatibility alias is also accepted by that servlet.

Browser/HTTP review checklist for a disposable database
1. Register and log in with NONE, BASIC and GOLD plans.
2. Select an available slot. Confirm doctor, room, date, time and quote totals.
3. A slot for another doctor returns 400; a reserved slot returns 409.
4. Check that the form sends doctor_id, slot_id and reason. BookServlet adds patient_id from the session.
5. Invalid selection and service failures open the shared error page.

Quote does not save invoices or reserve slots. Full booking depends on the
Appointment, Frontend, Notification and Billing invoice implementations.

Registration, login and patient appointment history were verified against the integrated stack with MySQL.
