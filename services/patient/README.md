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

The appointment-history endpoint returns the profile and appointments, enriched with doctor/slot details over REST. See [Phase 3 history](PHASE3.md) for the response, frontend handoff and Postman checks. Configure `DOCTOR_SERVICE_URL` as well as `APPOINTMENT_SERVICE_URL`.

## Important

- Do not commit `.env` or share your database password.
- Passwords are stored as Werkzeug hashes, never as plain text.
- This service accesses only the `patients` table. Appointment history is retrieved through the Appointment Service API.
