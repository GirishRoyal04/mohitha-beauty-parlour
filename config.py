import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
BASE = Path(__file__).parent
DATA_DIR = Path(os.getenv("DATA_DIR") or BASE / "instance").expanduser().resolve()
PRODUCTION = os.getenv("PRODUCTION") == "1"


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY") or (None if PRODUCTION else "dev-only-key")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATA_DIR / 'app.db'}"
    SQLALCHEMY_ENGINE_OPTIONS = {
        "connect_args": {"timeout": 15, "check_same_thread": False}
    }
    UPLOAD_FOLDER = DATA_DIR / "uploads"
    MAX_CONTENT_LENGTH = 4 * 1024 * 1024
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = PRODUCTION
    PREFERRED_URL_SCHEME = "https" if PRODUCTION else "http"
    WTF_CSRF_SSL_STRICT = PRODUCTION
    BUSINESS_PHONE = "+919885085322"
    WHATSAPP_URL = "https://wa.me/919885085322"
