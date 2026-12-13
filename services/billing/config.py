
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# Team configuration
TEAM_NUMBER = 6
CLINIC_NAME = f"MediBook-{TEAM_NUMBER}"

SERVICE_NAME = "billing"
PORT = 5003

# Team pricing rules
BOOKING_FEE = 20 + TEAM_NUMBER
LOYALTY_THRESHOLD = 3 + (TEAM_NUMBER % 3)
LOYALTY_DISCOUNT_PERCENT = 10

# Database configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "clinic_system")
DB_USER = os.getenv("DB_USER", "clinic_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

# Other microservices
DOCTOR_SERVICE_URL = os.getenv(
    "DOCTOR_SERVICE_URL",
    "http://localhost:5002"
).rstrip("/")

PATIENT_SERVICE_URL = os.getenv(
    "PATIENT_SERVICE_URL",
    "http://localhost:5004"
).rstrip("/")

REQUEST_TIMEOUT = 3
