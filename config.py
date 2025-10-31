"""
Application Configuration
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# Database configuration
DATABASE_DIR = BASE_DIR / "data"
DATABASE_DIR.mkdir(exist_ok=True)
DATABASE_PATH = DATABASE_DIR / "import_export.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# Backup configuration
BACKUP_DIR = BASE_DIR / "backups"
BACKUP_DIR.mkdir(exist_ok=True)
BACKUP_INTERVAL_HOURS = 24

# Logging configuration
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "app.log"

# Application settings
APP_NAME = "Import-Export Manager"
APP_VERSION = "1.0.0"

# User roles
ROLE_ADMIN = "admin"
ROLE_OPERATOR = "operator"

# Currency settings
BASE_CURRENCY = "EUR"
TARGET_CURRENCY = "TMN"  # Toman
TOMAN_TO_RIAL_RATIO = 10

# Inventory settings
LOW_STOCK_THRESHOLD = 10

# Date format
DATE_FORMAT = "YYYY-MM-DD"

# Export formats
EXPORT_FORMATS = ["PDF", "Excel", "CSV"]

# Expense categories
EXPENSE_CATEGORIES = [
    "Shipping",
    "Customs",
    "Insurance",
    "Storage",
    "Transportation",
    "Administrative",
    "Marketing",
    "Other"
]
