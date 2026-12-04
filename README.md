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
| 2 | Ahmed Sheref Sayed | 20230542 | Doctor & Schedule Service |
| 3 | Mohamed Sherif Mohamed Ibrahim | 20230340 | Patient Service |
| 4 | Mohamed Abdallah Galal Hefnawy | 20231144 | Billing Service |
| 5 | Name | ID | Notification Service, Testing & Integration |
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
6. Replace YOUR_PASSWORD with your local database password before execution. Do not save the actual password in the shared SQL file.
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

## 9. API Testing

Import the following collection into Postman:

`postman/medibook-6.postman_collection.json`

Initial Appointment Service tests:

| Method | Endpoint | Expected Status |
|---|---|---|
| GET | /health | 200 |
| GET | /test | 404 |
| POST | /health | 405 |

Other service requests will be added during Phase 1 development.

### Doctor & Schedule Service

Import the standalone [Doctor Postman collection](services/doctor/doctor.postman_collection.json), start the service, then run all three folders in order with one iteration:

| Folder | Coverage |
|---|---|
| Read and error cases | Health, doctors, specialty and date filters, missing records, invalid input and methods |
| Reserve and release - run to completion | Successful booking, duplicate booking, release and invalid release |
| Concurrent reservation | Two booking attempts for one slot; one succeeds and one returns a conflict |

The collection contains 23 saved requests, including scripts that send additional requests for the concurrency check. A complete run executes 27 HTTP requests and 71 assertions. Booking checks temporarily change an available slot and release it afterward. Run on a local development database and let the collection finish; if interrupted, release the selected test slot manually.

The shared team collection remains unchanged. Merge the Doctor requests into its latest version when coordinated with the integration owner.

## 10. Development Rules

- Each member works on a separate Git branch.
- Each service accesses only its own database tables.
- Services communicate through REST APIs using JSON.
- All services follow the standard JSON error format.
- Service URLs and database settings are stored in config.py.
- Never commit passwords, .env files, or virtual environments.
- Test changes before creating a pull request.
- Every team member must commit their own work.

## 11. Project Status

Phase 1 – Foundations – In Progress.
