import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# Team configuration
TEAM_NUMBER = 6
CLINIC_NAME = f"MediBook-{TEAM_NUMBER}"

# Service configuration
SERVICE_NAME = "notification"
PORT = 5005

# Database configuration
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "clinic_system")
DB_USER = os.getenv("DB_USER", "clinic_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

# Other microservices (used in Phase 2)
APPOINTMENT_SERVICE_URL = os.getenv("APPOINTMENT_SERVICE_URL", "http://localhost:5001")
DOCTOR_SERVICE_URL = os.getenv("DOCTOR_SERVICE_URL", "http://localhost:5002")
BILLING_SERVICE_URL = os.getenv("BILLING_SERVICE_URL", "http://localhost:5003")
PATIENT_SERVICE_URL = os.getenv("PATIENT_SERVICE_URL", "http://localhost:5004")
REQUEST_TIMEOUT = 3
