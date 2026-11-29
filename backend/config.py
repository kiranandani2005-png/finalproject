"""
Smart Agriculture - Central Configuration
==========================================
Loads secrets/settings from the backend `.env` file (never hardcoded,
never sent to the frontend). Other modules import these values instead
of reading os.environ directly, so there is a single source of truth.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)


def _get(name: str, default: str = "") -> str:
    return (os.getenv(name) or default).strip()


def _get_float(name: str, default: float) -> float:
    try:
        return float(_get(name) or default)
    except ValueError:
        return default


def _get_int(name: str, default: int) -> int:
    try:
        return int(_get(name) or default)
    except ValueError:
        return default


# ---------- Data / model locations ----------
DISEASE_DIR = BASE_DIR / "disease"
DATA_DIR = DISEASE_DIR / "data"                    # extracted PlantVillage dataset
MODELS_DIR = DISEASE_DIR / "models"                # trained MobileNetV2 artifacts
MODEL_PATH = MODELS_DIR / "disease_mobilenetv2.keras"
CLASS_NAMES_PATH = MODELS_DIR / "class_names.json"  # dynamic label mapping
TRAINING_META_PATH = MODELS_DIR / "training_metadata.json"
REFERENCE_PATH = DISEASE_DIR / "disease_reference.json"

KAGGLE_DATASET = "abdallahalidev/plantvillage-dataset"

# ---------- Vision providers ----------
GEMINI_API_KEY = _get("GEMINI_API_KEY")
GEMINI_MODEL = _get("GEMINI_MODEL", "gemini-1.5-flash")
OPENAI_API_KEY = _get("OPENAI_API_KEY")
OPENAI_MODEL = _get("OPENAI_MODEL", "gpt-4o-mini")

# ---------- Detection tuning ----------
CONFIDENCE_THRESHOLD = _get_float("DISEASE_CONFIDENCE_THRESHOLD", 0.60)
AGREEMENT_THRESHOLD = _get_float("DISEASE_AGREEMENT_THRESHOLD", 0.66)
MAX_UPLOAD_MB = _get_int("DISEASE_MAX_UPLOAD_MB", 8)
IMAGE_SIZE = _get_int("DISEASE_IMAGE_SIZE", 224)

# ---------- Payment Gateway (Razorpay) ----------
RAZORPAY_KEY_ID = _get("RAZORPAY_KEY_ID")
RAZORPAY_KEY_SECRET = _get("RAZORPAY_KEY_SECRET")
RAZORPAY_WEBHOOK_SECRET = _get("RAZORPAY_WEBHOOK_SECRET")
RAZORPAY_CURRENCY = _get("RAZORPAY_CURRENCY", "INR")
RAZORPAY_MERCHANT_NAME = _get("RAZORPAY_MERCHANT_NAME", "Smart Agriculture Marketplace")

# ---------- Communications & Support Channels ----------
SUPPORT_PHONE = _get("SUPPORT_PHONE", "+91 93804 48143")
WHATSAPP_SUPPORT_NUMBER = _get("WHATSAPP_SUPPORT_NUMBER", "919380448143")
SUPPORT_EMAIL = _get("SUPPORT_EMAIL", "support@smartagriculture.in")
GRIEVANCE_EMAIL = _get("GRIEVANCE_EMAIL", "grievance@smartagriculture.in")
PRIVACY_EMAIL = _get("PRIVACY_EMAIL", "privacy@smartagriculture.in")

# ---------- Analytics ----------
GA_MEASUREMENT_ID = _get("GA_MEASUREMENT_ID", "")

# ---------- Environment & Deployment ----------
FLASK_DEBUG = _get("FLASK_DEBUG", "false").lower() in ("true", "1", "yes")
FLASK_ENV = _get("FLASK_ENV", "production")

# ---------- SMTP Email Delivery ----------
SMTP_HOST = _get("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = _get_int("SMTP_PORT", 587)
SMTP_USER = _get("SMTP_USER", "")
SMTP_PASSWORD = _get("SMTP_PASSWORD", "")
SMTP_USE_TLS = _get("SMTP_USE_TLS", "true").lower() in ("true", "1", "yes")
SMTP_SENDER_EMAIL = _get("SMTP_SENDER_EMAIL", "kiranandani2005@gmail.com")
SMTP_SENDER_NAME = _get("SMTP_SENDER_NAME", "Smart Agriculture")

# ---------- Public Domain / Deployment Base URL ----------
PUBLIC_BASE_URL = _get("PUBLIC_BASE_URL", "").rstrip("/")

# ---------- Marketplace Image Provider API ----------
GOOGLE_IMAGE_SEARCH_API_KEY = _get("GOOGLE_IMAGE_SEARCH_API_KEY", _get("GOOGLE_SEARCH_API_KEY"))
GOOGLE_IMAGE_SEARCH_CX = _get("GOOGLE_IMAGE_SEARCH_CX", _get("GOOGLE_SEARCH_CX"))

# ---------- Security ----------
# Never expose these env var names through any API response.
SECRET_ENV_KEYS = (
    "GEMINI_API_KEY", "OPENAI_API_KEY", "KAGGLE_KEY", "KAGGLE_USERNAME",
    "RAZORPAY_KEY_SECRET", "RAZORPAY_WEBHOOK_SECRET", "SMTP_PASSWORD",
    "GOOGLE_IMAGE_SEARCH_API_KEY", "GOOGLE_SEARCH_API_KEY"
)


def provider_status() -> dict:
    """Which analysis engines are actually available (no secret values)."""
    mobilenet_ready = MODEL_PATH.exists() and CLASS_NAMES_PATH.exists()
    gemini_ready = bool(GEMINI_API_KEY)
    openai_ready = bool(OPENAI_API_KEY)
    return {
        "mobilenetv2_status": "Ready" if mobilenet_ready else "Unavailable (Model untrained)",
        "gemini_status": "Ready" if gemini_ready else "Misconfigured (Missing API key)",
        "openai_status": "Ready" if openai_ready else "Misconfigured (Missing API key)",
        "opencv_status": "Ready",
        "mobilenetv2_trained": mobilenet_ready,
        "gemini_configured": gemini_ready,
        "gemini_model": GEMINI_MODEL if gemini_ready else None,
        "openai_configured": openai_ready,
        "openai_model": OPENAI_MODEL if openai_ready else None,
        "confidence_threshold": CONFIDENCE_THRESHOLD,
        "agreement_threshold": AGREEMENT_THRESHOLD,
        "max_upload_mb": MAX_UPLOAD_MB,
        "image_size": IMAGE_SIZE,
    }
