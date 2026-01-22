# # import os

# # class Config:
# #     SECRET_KEY = os.urandom(24)
# #     WTF_CSRF_ENABLED = True  # Make sure CSRF is enabled
# #     SQLALCHEMY_DATABASE_URI = 'sqlite:///annotations.db'
# #     SQLALCHEMY_TRACK_MODIFICATIONS = False

# #     # Email settings for Flask-Mail
# #     MAIL_SERVER = 'smtp.gmail.com'  # Use your SMTP provider (e.g., Gmail, SendGrid)
# #     MAIL_PORT = 465
# #     MAIL_USE_SSL = True
# #     MAIL_USERNAME = 'labibafarah2998@gmail.com'  # Replace with your email
# #     MAIL_PASSWORD = 'REDACTED_SECRET'  # Replace with your email password or app-specific password
# #     MAIL_DEFAULT_SENDER = 'labibafarah2998@gmail.com'
    
# # config.py
# # config.py
# import os
# from dotenv import load_dotenv

# # --- Load .env file automatically if present ---
# load_dotenv()

# class Config:
#     """Base configuration for Flask app."""

#     # --- Security ---
#     SECRET_KEY = os.environ.get("SECRET_KEY", os.urandom(24))
#     WTF_CSRF_ENABLED = True

#     # --- Database ---
#     SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///annotations.db")
#     SQLALCHEMY_TRACK_MODIFICATIONS = False

#     # --- Mail settings (Gmail or another SMTP provider) ---
#     MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
#     MAIL_PORT = int(os.environ.get("MAIL_PORT", "465"))  # default SSL port

#     # Default: SSL ON (since Gmail prefers 465 for app passwords)
#     MAIL_USE_SSL = os.environ.get("MAIL_USE_SSL", "true").lower() == "true"
#     MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "false").lower() == "true"

#     MAIL_USERNAME = os.environ.get("MAIL_USERNAME")  # e.g. your Gmail address
#     MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD")  # 16-char App Password
#     MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER", MAIL_USERNAME)

#     # --- Optional debug settings ---
#     DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
# config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration for Flask app."""

    # --- Security ---
    SECRET_KEY = os.environ.get("SECRET_KEY", os.urandom(24))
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

    # --- Replication mode (disable OTP email locally) ---
    REPLICATION_MODE = os.environ.get("REPLICATION_MODE", "false").lower() == "true"

    DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
