import os
from pathlib import Path
from dotenv import load_dotenv

# Load local environment variables
load_dotenv(Path(__file__).with_name(".env"))

# Team Configuration
TEAM_NUMBER = 6
CLINIC_NAME = f"MediBook-{TEAM_NUMBER}"

BOOKING_FEE = 20 + TEAM_NUMBER
LOYALTY_THRESHOLD = 3 + (TEAM_NUMBER % 3)
LOYALTY_DISCOUNT = 0.10

# Service Configuration
SERVICE_NAME = "appointment"
PORT = 5001

# Database Configuration
DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_NAME = "clinic_system"
DB_USER = "clinic_user"
DB_PASSWORD = os.getenv("DB_PASSWORD")

# Microservices URLs
DOCTOR_SERVICE_URL = "http://localhost:5002"
BILLING_SERVICE_URL = "http://localhost:5003"
PATIENT_SERVICE_URL = "http://localhost:5004"
NOTIFICATION_SERVICE_URL = "http://localhost:5005"

REQUEST_TIMEOUT = 3