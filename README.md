# MediBook-6 – Clinic Appointment System

SOA Project – IS434

## 1. Project Overview

MediBook-6 is a clinic appointment and billing system built using Service-Oriented Architecture (SOA). The system consists of five independent Flask services, a MySQL database, and a Java JSP web application.

## 2. Team Parameters

| Parameter | Value |
|---|---|
| Team Number | 6 |
| Clinic Name | MediBook-6 |
| Booking Fee | 26 EGP |
| Loyalty Threshold | 3 completed visits |
| Loyalty Discount | 10% |

## 3. Team Members


| Member | Name | Student ID | Responsibility |
|---|---|---|---|
| 1 | Yasser Khaled Fath Elbab | 20231203 | Database, Project Setup & Appointment Service |
| 2 | Ahmed Sheref Sayed | 20230542 | Doctor & Schedule Service; Phase 3 patient history and My Appointments |
| 3 | Mohamed Sherif Mohamed Ibrahim | 20230340 | Patient Service |
| 4 | Mohamed Abdallah Galal Hefnawy | 20231144 | Billing Service |
| 5 | Omar Betawy | 20230263 | Notification Service, Testing & Integration |
| 6 | Mohamed Sheref Abdelazeem | 20231142 | JSP Frontend |


## 4. Technology Stack

- Python and Flask
- MySQL 8.0
- mysql-connector-python
- Java JSP and Jakarta Servlets
- Apache Tomcat 10.x
- REST APIs and JSON
- Postman
- Git and GitHub

## 5. Service Ports

| Service | Port |
|---|---|
| Appointment | 5001 |
| Doctor & Schedule | 5002 |
| Billing | 5003 |
| Patient | 5004 |
| Notification | 5005 |
| JSP Web Application | 8080 |
| MySQL | 3306 |

## 6. Database Setup

The project uses mysql-connector-python and parameterized SQL.

1. Install MySQL Server 8.0 and MySQL Workbench.
2. Connect to MySQL using the root account.
3. Execute database/schema.sql.
4. Execute database/sample_data.sql.
5. Open database/create_user.sql.
6. Replace `your_local_password` with your local database password before execution. Do not save the actual password in the shared SQL file.
7. Execute the user creation script.

Run these scripts once on a fresh local database.

Database configuration:

- Host: 127.0.0.1
- Port: 3306
- Database: clinic_system
- Username: clinic_user

## 7. Appointment Service Setup

Navigate to the service directory:

`cd services/appointment`

Create a virtual environment:

`python -m venv .venv`

Activate the virtual environment on Windows PowerShell:

`.\.venv\Scripts\Activate.ps1`

Install dependencies:

`python -m pip install -r requirements.txt`

Create a local .env file containing:

`DB_PASSWORD=YOUR_LOCAL_PASSWORD`

Start the service:

`python app.py`

Health Check:

`GET http://localhost:5001/health`

Expected response:

`{"service": "appointment", "status": "UP"}`

## 8. Doctor & Schedule Service Setup

| Detail | Value |
|---|---|
| Developer | Ahmed Sheref Sayed |
| Student ID | 20230542 |
| Team role | Member 2 |
| Directory | `services/doctor/` |
| Base URL | `http://127.0.0.1:5002` |
| Owned tables | `doctors`, `slots` |

The service lists doctors, filters by specialty, returns available schedules, and reserves or releases slots using atomic conditional updates.

### Install and configure

Run these commands from the repository root on a new local setup:

```powershell
python -m venv services/doctor/.venv
services/doctor/.venv/Scripts/python.exe -m pip install -r services/doctor/requirements.txt
Copy-Item services/doctor/.env.example services/doctor/.env
```

Copy the example only if a local `.env` does not already exist. Set `DB_PASSWORD` locally to the password for `clinic_user`. Never commit this file. MySQL must be running, with the database and sample data prepared as described in section 6.

### Start the service

```powershell
services/doctor/.venv/Scripts/python.exe services/doctor/app.py
```

Health check: `GET http://127.0.0.1:5002/health`.

```json
{"service": "doctor", "status": "UP"}
```

See the [Doctor Service guide](services/doctor/README.md) for endpoint details, error responses, booking behavior, and Postman instructions.

## 9. Billing, Patient and Notification Service Setup

For each of `services/billing`, `services/patient` and `services/notification`, run these commands inside the service folder (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Set `DB_PASSWORD` in each `.env` file before starting. Copy the example only if `.env` does not already exist.

### Billing Service – Phase 2 endpoints

Billing Service runs on port `5003` and owns `insurance_plans` and `invoices`. Its Phase 2 API includes:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/billing/quote` | Calculate the price without saving an invoice |
| POST | `/api/billing/invoices` | Calculate and save an invoice; returns HTTP 201 |
| GET | `/api/billing/invoices/{appointment_id}` | Retrieve the saved invoice |

The quote and invoice endpoints use the same `calculate_billing_breakdown()` helper. Billing retrieves doctor data from Doctor Service and patient data from Patient Service, then reads the insurance plan from its own table. It does not read another service's tables.

For Team 6, the booking fee is 26 EGP, loyalty threshold is 3 completed visits, and loyalty discount is 10%. The invoice creation response exposes `total`, `insurance_covered`, and `booking_fee` as top-level JSON properties for Appointment Service.

Import the [shared Postman collection](postman/medibook-6.postman_collection.json) and use the `Phase 2 - Quotes and Invoices` folder after creating test patients. Set the no-insurance, BASIC and GOLD patient IDs in the collection. The GOLD example assumes five completed visits.

## 10. Web Application Setup

Requirements: JDK 11 or newer, Maven and Apache Tomcat 10.x.

1. Build the WAR file from the repository root: `mvn -f webapp/medibook-webapp/pom.xml clean package`
2. Copy `webapp/medibook-webapp/target/medibook-webapp.war` into Tomcat's `webapps` folder.
3. Start Tomcat and open `http://localhost:8080/medibook-webapp/`.

From NetBeans, open `webapp/medibook-webapp` and run it on Tomcat. Service URLs and the team number are in `webapp/medibook-webapp/src/main/resources/config.properties`.

Start all five services for booking, notification and history tests.

## 11. Testing

Use an isolated test database. Start all five services and import `postman/medibook-6.postman_collection.json` into Postman. Run the setup and read-only folders before mutation tests. Select fresh slots and set the patient and appointment variables as described in each folder. Run outage and invoice cancellation cases separately with disposable fixtures. Running the entire collection in one pass mixes incompatible service states.

The browser checklist and the "service is down" checks are in [Phase 1 testing](postman/PHASE1_TESTING.md).

Use the [Patient history collection](services/patient/postman/phase3-history.postman_collection.json) for successful history retrieval and its outage cases.

The [Doctor Service guide](services/doctor/README.md) explains the Doctor endpoints and the safe reservation.

## 12. Development Rules

- Each member works on a separate Git branch.
- Each service accesses only its own database tables.
- Services communicate through REST APIs using JSON.
- All services follow the standard JSON error format.
- Service URLs and database settings are stored in config.py.
- Never commit passwords, .env files, or virtual environments.
- Test changes before creating a pull request.
- Every team member must commit their own work.

## 13. Project Status

- Phase 1 – Foundations: implemented in the current project snapshot.
- Phase 2: Billing quotes and invoices, Appointment booking and lookups, Notification confirmation and history, and the JSP quote-to-confirmation flow are integrated.
- Phase 3: the full system is integrated. Appointment `cancel` and `complete` (with the Billing, Doctor & Schedule and Patient steps), invoice cancellation, the four notification types, patient history and My Appointments, the error page, the F1 doctor dashboard and the bonus F2 reschedule are all implemented. See "Phase 3 - Final Integration" below.


## Phase 2 - Appointment Creation

### Implemented Endpoint

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | /api/appointments/book | Book a clinic appointment |

### Implementation

- Booking request validation.
- Patient existence verification.
- Doctor and slot verification.
- Atomic slot reservation through Doctor Service.
- Appointment persistence in MySQL.
- Invoice creation through Billing Service.
- Booking compensation when invoice creation fails.
- Confirmation through Notification Service.
- Successful booking is preserved if notification fails.
- Standard JSON error responses.

### Files

- `app.py`: API routing and error handling.
- `booking.py`: Booking business logic and orchestration.
- `db.py`: Reusable database connection.
- `config.py`: Database and service configuration.

### Required Services

| Service | Port |
| --- | --- |
| Appointment | 5001 |
| Doctor | 5002 |
| Billing | 5003 |
| Patient | 5004 |
| Notification | 5005 |
| MySQL | 3306 |

### Testing Status

- [x] Database connection
- [x] Patient verification
- [x] Doctor and slot verification
- [x] Appointment persistence
- [x] Compensation on billing failure
- [x] Slot release verification
- [x] Full successful booking integration with MySQL and Tomcat
- [x] Notification failure integration
- [x] Duplicate booking integration
- [x] Appointment GET routes integration

For a repeatable Phase 2 check, use a disposable MySQL database with the sample data and start all five services and Tomcat. Register a patient with GOLD insurance and zero completed visits. For Dr. Mona Khaled, the quote should show a consultation fee of 600 EGP, insurance coverage of 480 EGP, a booking fee of 26 EGP and a total of 146 EGP. Book a fresh available slot, confirm the same total on the confirmation page, and check the invoice, the two notification rows and the EMAIL/SMS output in the Notification console.

In Postman, set `bookingPatientId`, `bookingDoctorId` and `bookingSlotId`, run `Book - Success`, then run `Phase 2 - Booking and confirmation lookup`. Run the explicit resend only on a disposable database, as it adds another two log rows.


## Phase 3 - Patient History and My Appointments

Ahmed Sheref Sayed (20230542): patient history and My Appointments, on
`feature/patient-history-phase3` based on `feature/phase2-final-integration`.
See the [Patient Service guide](services/patient/README.md#phase-3-my-appointments)
for the request flow, configuration, Postman checks and testing limits.


## Phase 3 - Final Integration

Omar Betawy (20230263): Phase 3 integration, the F1 doctor dashboard backend and page, the bonus F2 reschedule backend, Postman tests and this README.

### Appointment Service additions

| Method | Endpoint | Description | Errors |
| --- | --- | --- | --- |
| GET | `/api/appointments?doctor_id=1&date=2026-12-27` | F1: a doctor's appointments, optionally for one date. Each row also has `slot_date` and `start_time`, sorted by time. The Appointment table has no date, so each slot is read from Doctor & Schedule. | 400 (bad `doctor_id` or `date`), 503 |
| PUT | `/api/appointments/{id}/reschedule` | F2 (bonus): body `{"new_slot_id": 6}`, same doctor only, `CONFIRMED` appointments only. | 400, 404, 409 `SLOT_NOT_AVAILABLE`, 409 `INVALID_STATUS`, 503 |

Reschedule order: reserve the new slot, release the old slot, update `slot_id`, then send a `RESCHEDULED` notification. If a later step fails, the earlier steps are undone, so the old slot stays booked and the new one is freed. The invoice does not change because the doctor and the fee stay the same. A failed notification never fails the reschedule.

### JSP pages

| Page | Servlet | What it does |
| --- | --- | --- |
| `my-appointments.jsp` | `MyAppointmentsServlet`, `CancelServlet`, `RescheduleServlet` | The patient's appointments, with Cancel and Reschedule on `CONFIRMED` ones. |
| `doctor.jsp` | `DoctorDashboardServlet`, `CompleteServlet` | Pick a doctor and a date, see that day's appointments with patient names, and press "Mark completed". |
| `error.jsp` | all servlets | Shows the service's `error.message`, or "This service is temporarily unavailable, please try again." when a service is down. |

### Failure behaviour

- Booking: if the invoice cannot be created, the slot is released and the appointment is set to `CANCELLED` (503).
- Cancel and complete check that Billing, Doctor & Schedule or Patient answer before they change anything, so a stopped service gives a clean 503 and leaves the appointment `CONFIRMED`.
- A failed notification never fails booking, cancel, complete or reschedule.
- A cancelled appointment frees its slot, and the slot can be booked again.

### Testing Phase 3

1. Start MySQL, the five services and Tomcat as in sections 6 to 10.
2. Import `postman/medibook-6.postman_collection.json` and run the folder `Phase 3 - Person 1 - Cancellation & Completion`, then `Phase 3 - F1 Doctor dashboard and F2 Reschedule (Omar)`. The second folder books one appointment, reschedules it, lists it on the dashboard and completes it. It needs a disposable database with two free slots for the booking doctor.
3. In the browser: sign in, book a slot, open My Appointments and cancel or reschedule it, then open Doctor Dashboard, choose the doctor and date `2026-12-27`, and press "Mark completed". After 3 completed visits the next quote shows the 10% loyalty discount.
4. Stop one service at a time (the manual outage folders in the collection) and check that the other services answer with a JSON 503 error and never an HTML page.
5. Unit tests that mock the network and database: `python -m unittest discover -s services/appointment/tests -v`.
