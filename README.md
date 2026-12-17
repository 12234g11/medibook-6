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

Import the [shared Postman collection](postman/medibook-6.postman_collection.json) and use the `Phase 2 - Quotes and Invoices` folder for patient setup, expected Team 6 calculations, and ordered Billing tests.

## 10. Web Application Setup

Requirements: JDK 11 or newer, Maven and Apache Tomcat 10.x.

1. Build the WAR file from the repository root: `mvn -f webapp/medibook-webapp/pom.xml clean package`
2. Copy `webapp/medibook-webapp/target/medibook-webapp.war` into Tomcat's `webapps` folder.
3. Start Tomcat and open `http://localhost:8080/medibook-webapp/`.

From NetBeans, open `webapp/medibook-webapp` and run it on Tomcat. Service URLs and the team number are in `webapp/medibook-webapp/src/main/resources/config.properties`.

The Patient, Billing and Doctor services must be running to register, sign in, and browse doctors and slots.

## 11. Testing

Start MySQL and all five services, then import `postman/medibook-6.postman_collection.json` into Postman and run the whole collection in order. It can also be run from the command line:

```
npx newman run postman/medibook-6.postman_collection.json
```

The run registers test patients (no insurance, `BASIC`, `GOLD`; password `secret123`) and one new patient on every run. It reserves test slots and releases them again, so use a local development database and let the run finish.

The browser checklist and the "service is down" checks are in [Phase 1 testing](postman/PHASE1_TESTING.md).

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
- Phase 3: patient appointment history and My Appointments are implemented on this branch. Cancellation/completion, the doctor dashboard and optional rescheduling are separate team tasks.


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

Ahmed Sheref Sayed (20230542) implements Phase 3 task 3 on
`feature/patient-history-phase3`, based on `feature/phase2-final-integration`.
The Patient history API returns the profile and appointments enriched with
doctor/slot details through REST. The authenticated JSP page displays the correct
profile, history, statuses and cancellation controls, with session ownership
validation before forwarding cancellation to Appointment.

See [the Phase 3 guide](services/patient/PHASE3.md) and import
[the Postman collection](services/patient/postman/phase3-history.postman_collection.json).
The setup folder creates two test patients and books one appointment, so use a
disposable database. Run Setup and History with the services available; use the
manual outage folders separately.

Verification: 44 real-stack integration checks, 19 Newman assertions and 15
controlled-response checks passed; the WAR built successfully. Successful
cancellation still requires the team's separate Appointment cancellation route.
No integration branch merge is included in this work.
