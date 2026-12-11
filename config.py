"""Central configuration for the Road Accident Detection & Emergency Response System."""

import logging
import os
import secrets
from logging.handlers import RotatingFileHandler
from pathlib import Path

# Root directory of the project
BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"


def load_env_file(env_path: Path = ENV_FILE, override: bool = False) -> dict[str, str]:
    """Load KEY=VALUE pairs from a local .env file into os.environ."""
    loaded: dict[str, str] = {}
    if not env_path.is_file():
        return loaded
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
            val = val[1:-1]
        if key:
            loaded[key] = val
            if override or key not in os.environ:
                os.environ[key] = val
    return loaded


load_env_file()

# Dataset folders (configurable via ACCIDENT_DATASET_DIR, e.g., D:\accident_datasets)
DATASET_DIR = Path(os.environ.get("ACCIDENT_DATASET_DIR", str(BASE_DIR / "dataset")))
TRAIN_DIR = DATASET_DIR / "train"
VAL_DIR = DATASET_DIR / "val"
TEST_DIR = DATASET_DIR / "test"
DATASET_MANIFEST_PATH = DATASET_DIR / "dataset_manifest.json"
DATASET_STATS_PATH = DATASET_DIR / "dataset_stats_report.json"

WEATHER_CONDITIONS = ("Sunny", "Foggy", "Rainy", "Cloudy", "Snowy")
LIGHTING_CONDITIONS = ("Daylight", "Low-light", "Night")

# Model storage paths
MODEL_DIR = BASE_DIR / "model" / "saved_models"
MODEL_PATH = MODEL_DIR / "accident_cnn_lstm.keras"
METRICS_PATH = MODEL_DIR / "training_metrics.json"
EVALUATION_REPORT_PATH = MODEL_DIR / "evaluation_report.json"

# Static media, organized evidence, logs, and runtime database paths
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = STATIC_DIR / "uploads"
KEYFRAME_DIR = STATIC_DIR / "keyframes"
EVIDENCE_DIR = STATIC_DIR / "evidence"
INSTANCE_DIR = BASE_DIR / "instance"
DB_PATH = INSTANCE_DIR / "history.db"
LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "system.log"

# Video upload settings
ALLOWED_EXTENSIONS = {"mp4", "avi", "mov", "mkv"}
MAX_CONTENT_LENGTH = 150 * 1024 * 1024  # 150 MB upload limit

# Frame preprocessing settings (preserved for MobileNetV2 + LSTM compatibility)
IMG_HEIGHT = 128
IMG_WIDTH = 128
IMG_CHANNELS = 3

# Temporal sequence settings
# Sampling at 5 FPS means 16 frames cover ~3.2 seconds of traffic motion.
TARGET_FPS = 5.0
SEQUENCE_LENGTH = 16
WINDOW_STRIDE = 4

# Model training and inference settings
BATCH_SIZE = 8
EPOCHS = 15
LEARNING_RATE = 1e-4
ACCIDENT_THRESHOLD = 0.50
TEMPORAL_VERIFY_WINDOWS = int(os.environ.get("TEMPORAL_VERIFY_WINDOWS", "2"))
ALERT_COOLDOWN_SECONDS = int(os.environ.get("ALERT_COOLDOWN_SECONDS", "60"))
CLASS_NAMES = ("Normal Traffic", "Accident Detected")

# YOLO + ByteTrack settings (CPU-compatible defaults)
YOLO_MODEL_NAME = os.environ.get("YOLO_MODEL_NAME", "yolov8n.pt")
YOLO_CONFIDENCE = float(os.environ.get("YOLO_CONFIDENCE", "0.35"))
VEHICLE_CLASS_IDS = (1, 2, 3, 5, 7)  # COCO: bicycle, car, motorcycle, bus, truck

# Evidence clip recording window (seconds before and after detected event)
PRE_ACCIDENT_SECONDS = float(os.environ.get("PRE_ACCIDENT_SECONDS", "4.0"))
POST_ACCIDENT_SECONDS = float(os.environ.get("POST_ACCIDENT_SECONDS", "5.0"))

# Severity classification levels
SEVERITY_LEVELS = ("Low", "Medium", "High", "Critical")

# Authority alert defaults & .env environment variable credentials (never hardcode secrets)
DEFAULT_AUTHORITY_NAME = os.environ.get("AUTHORITY_NAME", "Traffic Control & Emergency Dispatch")
DEFAULT_LOCATION_LABEL = os.environ.get("ALERT_LOCATION", "Highway Traffic Camera #1")
AUTHORITY_EMAIL = os.environ.get("AUTHORITY_EMAIL", os.environ.get("ALERT_TO_EMAIL", ""))
DEFAULT_SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
DEFAULT_SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "")
# InfiniReach Android SIM SMS Gateway (https://api.infinireach.io)
INFINIREACH_API_KEY = os.environ.get("INFINIREACH_API_KEY", "").strip()
INFINIREACH_BASE_URL = os.environ.get("INFINIREACH_BASE_URL", "https://api.infinireach.io").strip().rstrip("/")
INFINIREACH_FROM_NUMBER = os.environ.get("INFINIREACH_FROM_NUMBER", "").strip()
INFINIREACH_WEBHOOK_SECRET = os.environ.get("INFINIREACH_WEBHOOK_SECRET", "").strip()

# ntfy Android Urgent Push Alarm Settings
NTFY_SERVER_URL = os.environ.get("NTFY_SERVER_URL", "https://ntfy.sh").strip().rstrip("/")
NTFY_TOPIC = os.environ.get("NTFY_TOPIC", "").strip()
NTFY_TOKEN = os.environ.get("NTFY_TOKEN", "").strip()
NTFY_ALARM_REPEAT_SECONDS = int(os.environ.get("NTFY_ALARM_REPEAT_SECONDS", "20"))
NTFY_ALARM_MAX_REPEATS = int(os.environ.get("NTFY_ALARM_MAX_REPEATS", "6"))

# HTTP Timeout Controls for External Alert Requests
HTTP_CONNECT_TIMEOUT = float(os.environ.get("HTTP_CONNECT_TIMEOUT", "5.0"))
HTTP_READ_TIMEOUT = float(os.environ.get("HTTP_READ_TIMEOUT", "15.0"))

ALERT_TO_NUMBER = os.environ.get("ALERT_TO_NUMBER", "")
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
SIMULATION_MODE_DEFAULT = os.environ.get("ALERT_SIMULATION_MODE", "false").lower() in (
    "1",
    "true",
    "yes",
)
ALERT_MAX_RETRIES = int(os.environ.get("ALERT_MAX_RETRIES", "3"))

# 24/7 CCTV Monitoring Settings
MONITORING_AUTO_START = os.environ.get("MONITORING_AUTO_START", "true").lower() in (
    "1",
    "true",
    "yes",
)
WATCHDOG_INTERVAL_SECONDS = float(os.environ.get("WATCHDOG_INTERVAL_SECONDS", "5.0"))
PUBLIC_BASE_URL = os.environ.get("PUBLIC_BASE_URL", "")
DEFAULT_COUNTRY_CODE = os.environ.get("DEFAULT_COUNTRY_CODE", "+91")
# Keep legacy blocked emergency numbers list & remove Twilio/Voice calls per restriction
BLOCKED_EMERGENCY_NUMBERS = {"911", "100", "101", "102", "108", "112", "999"}


def get_secret_key() -> str:
    """Load Flask session secret from environment or persist a generated local key."""
    env_key = os.environ.get("FLASK_SECRET_KEY")
    if env_key:
        return env_key
    INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
    key_file = INSTANCE_DIR / ".flask_secret"
    if key_file.is_file():
        existing = key_file.read_text(encoding="utf-8").strip()
        if existing:
            return existing
    generated = secrets.token_hex(32)
    key_file.write_text(generated, encoding="utf-8")
    return generated


def ensure_directories() -> None:
    """Create required project directories if they do not exist."""
    directories = [
        TRAIN_DIR / "accident",
        TRAIN_DIR / "normal",
        VAL_DIR / "accident",
        VAL_DIR / "normal",
        MODEL_DIR,
        UPLOAD_DIR,
        KEYFRAME_DIR,
        EVIDENCE_DIR,
        INSTANCE_DIR,
        LOG_DIR,
    ]
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


def configure_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure rotating file + console logging for the application."""
    ensure_directories()
    logger = logging.getLogger("accident_system")
    if logger.handlers:
        return logger

    logger.setLevel(level)
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=2 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    return logger


if __name__ == "__main__":
    ensure_directories()
    log = configure_logging()
    log.info("Configuration & logging check completed.")
    print("Project configuration loaded successfully.")
    print(f"Base directory   : {BASE_DIR}")
    print(f"Model path       : {MODEL_PATH}")
    print(f"Evidence dir     : {EVIDENCE_DIR}")
    print(f"Database path    : {DB_PATH}")
    print(f"Log file         : {LOG_FILE}")
    print(f"Frame size       : {IMG_WIDTH}x{IMG_HEIGHT}x{IMG_CHANNELS}")
    print(f"Target FPS       : {TARGET_FPS}")
    print(f"Sequence length  : {SEQUENCE_LENGTH} frames (stride {WINDOW_STRIDE})")
    print(f"YOLO model       : {YOLO_MODEL_NAME} (conf >= {YOLO_CONFIDENCE})")
