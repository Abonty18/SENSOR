# config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration for Flask app."""

    # --- Security ---
    SECRET_KEY = os.environ.get("SECRET_KEY")  # required; checked in app.py
    WTF_CSRF_ENABLED = True

    # --- Database ---
    raw_db_url = os.environ.get("DATABASE_URL")

    # Render often uses `postgres://`, but SQLAlchemy prefers `postgresql://`
    if raw_db_url and raw_db_url.startswith("postgres://"):
        raw_db_url = raw_db_url.replace("postgres://", "postgresql://", 1)

    SQLALCHEMY_DATABASE_URI = raw_db_url or "sqlite:///annotations.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # --- Mail settings (Gmail or another SMTP provider) ---
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", "465"))

    MAIL_USE_SSL = os.environ.get("MAIL_USE_SSL", "true").lower() == "true"
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "false").lower() == "true"

    MAIL_USERNAME = os.environ.get("MAIL_USERNAME")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER", MAIL_USERNAME)
    REPLICATION_MODE = os.environ.get("REPLICATION_MODE", "false").lower() == "true"


    DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
