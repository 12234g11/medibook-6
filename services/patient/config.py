"""Configuration for MediBook Patient Service (Team 6)."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load the .env file located beside this config.py, regardless of the
# directory from which app.py is started.
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# Team configuration
TEAM_NUMBER = 6
CLINIC_NAME = f"MediBook-{TEAM_NUMBER}"
BOOKING_FEE = 20 + TEAM_NUMBER
LOYALTY_THRESHOLD = 3 + (TEAM_NUMBER % 3)
LOYALTY_DISCOUNT_PERCENT = 10

# Service configuration
SERVICE_NAME = "patient"
PORT = 5004

# Database configuration
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "clinic_system")
DB_USER = os.getenv("DB_USER", "clinic_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

# Other microservices (communicate through REST APIs only)
BILLING_SERVICE_URL = os.getenv(
    "BILLING_SERVICE_URL",
    "http://localhost:5003"
)
APPOINTMENT_SERVICE_URL = os.getenv(
    "APPOINTMENT_SERVICE_URL",
    "http://localhost:5001"
)
DOCTOR_SERVICE_URL = os.getenv("DOCTOR_SERVICE_URL", "http://localhost:5002")
REQUEST_TIMEOUT = 3
