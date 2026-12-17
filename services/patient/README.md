# MediBook Patient Service (Team 6)

Flask service for patient registration, login, profile retrieval, completed visits, and (Phase 3) appointment history.

- Base URL: `http://localhost:5004`
- Database: `clinic_system`
- Owned table: `patients`
- Billing Service: `http://localhost:5003`
- Appointment Service: `http://localhost:5001`

## Files

- `app.py` – Flask routes and business logic.
- `config.py` – service, database, and other-service configuration.
- `.env.example` – example local settings. Copy it to `.env` and set your own MySQL password.
- `requirements.txt` – Python dependencies.

## Run on Windows PowerShell

From this directory (`medibook-6/services/patient`):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and enter the password for the existing `clinic_user` MySQL account, then run:

```powershell
python app.py
```

The service listens on `http://localhost:5004`.

## Endpoints

| Method | Path | Phase |
|---|---|---|
| GET | `/health` | 1 |
| POST | `/api/patients/register` | 1 |
| POST | `/api/patients/login` | 1 |
| GET | `/api/patients/{patient_id}` | 1 |
| PUT | `/api/patients/{patient_id}/visits` | 1 |
| GET | `/api/patients/{patient_id}/appointments` | 3 |

Registration JSON example:

```json
{
  "name": "Sara Ahmed",
  "email": "sara@example.com",
  "phone": "01012345678",
  "password": "sara12345",
  "insurance_plan_code": "GOLD"
}
```

Login JSON example:

```json
{
  "email": "sara@example.com",
  "password": "sara12345"
}
```

## Important

- Do not commit `.env` or share your database password.
- Passwords are stored as Werkzeug hashes, never as plain text.
- This service accesses only the `patients` table. Appointment history is retrieved through the Appointment Service API.


## Phase 3: My Appointments

The Servlet reads patient_id from the login session and calls Patient history.
Patient gets the appointments from Appointment Service, then adds doctor names,
rooms and slot dates/times through Doctor Service. It returns the profile under
`patient` and the enriched list under `appointments`, keeping newest-first order.
Repeated doctor/slot details are fetched once per request. SQL reads only patients.

Set `APPOINTMENT_SERVICE_URL` and `DOCTOR_SERVICE_URL` in the local environment;
their defaults are localhost ports 5001 and 5002. Open My Appointments from Browse
Doctors after login. The page and Servlets build on the existing Frontend work.
They display the profile and appointment details, escape displayed text and show
Cancel only for confirmed bookings. CancelServlet checks ownership before calling
Appointment cancel; that workflow remains a separate team task. Optional F2
rescheduling and Doctor Dashboard are outside this part.

### Testing

Import [the Postman collection](postman/phase3-history.postman_collection.json).
On a disposable database with all five services running, run Setup then History.
Setup creates two patients and books for patient A. Patient B must have no bookings.
Run the manual outage folders separately after stopping the named test service.
Unknown patients return 404; a failed dependency returns 503, not an empty history.

Verified: WAR build, 44 integration checks on isolated MySQL and Tomcat, 19 Newman
assertions and 15 additional invalid-response checks. This covers profile fields,
ordering, patient isolation, escaping, login/logout and service/database outages.
Cancelled/completed rows were test fixtures; the full cancellation/completion
workflows were not tested. Page verification used HTTP/JSP, not visual browser review.
