"""
Application Configuration Module
Handles all application settings and constants
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = DATA_DIR / "logs"
FACES_DIR = DATA_DIR / "faces"
EXPORTS_DIR = DATA_DIR / "exports"
CACHE_DIR = DATA_DIR / "cache"

# Ensure directories exist
for directory in [DATA_DIR, LOGS_DIR, FACES_DIR, EXPORTS_DIR, CACHE_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# ============================================
# Database Configuration
# ============================================
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "face_attend_db"),
    "port": int(os.getenv("DB_PORT", 3306)),
}

# ============================================
# Application Settings
# ============================================
APP_NAME = "FaceAttend Pro"
APP_VERSION = "1.0.0"
APP_DEBUG = os.getenv("APP_DEBUG", "False").lower() == "true"
LOG_LEVEL = os.getenv("APP_LOG_LEVEL", "INFO")
THEME = os.getenv("APP_THEME", "dark")

# ============================================
# Camera Settings
# ============================================
CAMERA_ID = int(os.getenv("CAMERA_ID", 0))
CAMERA_WIDTH = int(os.getenv("CAMERA_WIDTH", 640))
CAMERA_HEIGHT = int(os.getenv("CAMERA_HEIGHT", 480))
CAMERA_FPS = 30

# ============================================
# Face Recognition Settings
# ============================================
FACE_RECOGNITION_TOLERANCE = float(os.getenv("FACE_TOLERANCE", 0.6))
LIVENESS_THRESHOLD = float(os.getenv("LIVENESS_THRESHOLD", 0.7))
FACE_ENCODING_DIMENSION = 128
MAX_FACE_ATTEMPTS = 3

# ============================================
# UI/UX Settings
# ============================================
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900
WINDOW_TITLE = f"{APP_NAME} v{APP_VERSION}"

# Color Scheme
COLORS = {
    "primary": "#2E86AB",
    "secondary": "#A23B72",
    "success": "#06A77D",
    "danger": "#E63946",
    "warning": "#F77F00",
    "info": "#457B9D",
    "dark": "#1F2937",
    "light": "#F3F4F6",
    "white": "#FFFFFF",
}

# ============================================
# Feature Flags
# ============================================
FEATURES = {
    "face_registration": True,
    "attendance_tracking": True,
    "liveness_detection": True,
    "admin_panel": True,
    "reporting": True,
    "settings_panel": True,
}

# ============================================
# Time Settings
# ============================================
TARDY_TIME = "08:00:00"
NORMAL_WORK_HOURS = "08:00:00"

# ============================================
# Export Settings
# ============================================
EXPORT_FORMAT = ["xlsx", "csv", "pdf"]

# ============================================
# Security Settings
# ============================================
PASSWORD_MIN_LENGTH = 8
SESSION_TIMEOUT = 3600  # 1 hour in seconds
MAX_LOGIN_ATTEMPTS = 5

# ============================================
# API/System Settings
# ============================================
TIMEZONE = "Asia/Jakarta"
DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M:%S"
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
