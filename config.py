"""
config.py — JobGuard application configuration.
All environment-driven settings loaded here via python-dotenv.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# Resolve project root so relative paths always work regardless of cwd
_BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    """Base configuration for JobGuard."""

    # Flask
    SECRET_KEY: str = os.environ.get("SECRET_KEY", "dev-secret-change-in-prod")
    DEBUG: bool = False
    TESTING: bool = False

    # Database — users only, SQLite
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///" + os.path.join(_BASE_DIR, "jobguard_users.db")
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False

    # Flask-Session — filesystem backend avoids 4 KB cookie limit and
    # survives process restarts.  Scan results stay in _scan_store (RAM)
    # keyed by store_key; only the store_key is saved in the session file.
    SESSION_TYPE: str = "filesystem"
    SESSION_FILE_DIR: str = os.path.join(_BASE_DIR, "flask_sessions")
    SESSION_FILE_THRESHOLD: int = 500          # max session files on disk
    SESSION_PERMANENT: bool = False
    SESSION_USE_SIGNER: bool = True            # sign the session cookie
    PERMANENT_SESSION_LIFETIME: int = 3600     # seconds (1 hour)

    # Google Gemini
    GEMINI_API_KEY: str = os.environ.get("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.environ.get("GEMINI_MODEL", "gemini-1.5-flash")

    # VirusTotal (optional — graceful degradation if absent)
    VIRUSTOTAL_API_KEY: str = os.environ.get("VIRUSTOTAL_API_KEY", "")

    # JobGuard REST API key
    JOBGUARD_API_KEY: str = os.environ.get("JOBGUARD_API_KEY", "jg-api-key-change-me")

    # Upload / input limits
    MAX_CONTENT_LENGTH: int = 10 * 1024 * 1024  # 10 MB
    MAX_TEXT_LENGTH: int = 10_000               # characters
    MIN_TEXT_LENGTH: int = 50                   # minimum for meaningful analysis
    ALLOWED_EXTENSIONS: set = {"pdf", "png", "jpg", "jpeg", "txt"}

    # Scan history
    MAX_SCAN_HISTORY: int = 10              # max scans stored per session

    # Rate limiting
    RATELIMIT_DEFAULT: str = "200 per day;50 per hour"
    RATELIMIT_STORAGE_URL: str = "memory://"

    # SocketIO — use threading mode (eventlet broken on Python 3.12+)
    SOCKETIO_ASYNC_MODE: str = "threading"


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG: bool = True


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG: bool = False


# Map name → class
config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
