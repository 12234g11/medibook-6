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
| 2 | Name | ID | Doctor & Schedule Service |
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

## 8. API Testing

Import the following collection into Postman:

`postman/medibook-6.postman_collection.json`

Initial Appointment Service tests:

| Method | Endpoint | Expected Status |
|---|---|---|
| GET | /health | 200 |
| GET | /test | 404 |
| POST | /health | 405 |

Other service requests will be added during Phase 1 development.

## 9. Development Rules

- Each member works on a separate Git branch.
- Each service accesses only its own database tables.
- Services communicate through REST APIs using JSON.
- All services follow the standard JSON error format.
- Service URLs and database settings are stored in config.py.
- Never commit passwords, .env files, or virtual environments.
- Test changes before creating a pull request.
- Every team member must commit their own work.

## 10. Project Status

Phase 1 – Foundations – In Progress.
