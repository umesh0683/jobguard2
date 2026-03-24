"""
app.py - Main Flask application entry point for JobGuard.

Initialises Flask, extensions, blueprints, and seeds demo users.
All intelligence is Gemini-powered. Only User model uses the database.
"""

import logging
import os

from flask import Flask, jsonify, render_template
from flask_cors import CORS
from flask_login import LoginManager
from flask_session import Session
from flask_socketio import SocketIO
from flask_wtf.csrf import CSRFProtect

from config import config_map
from models import db
from models.user import User

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)

# Keep werkzeug at WARNING so the "Running on http://..." line still prints
# but the "WARNING: This is a development server" line is suppressed.
logging.getLogger("werkzeug").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

# Extension instances (uninitialised)
login_manager = LoginManager()
csrf = CSRFProtect()
socketio = SocketIO()
sess = Session()


# Application factory

def create_app(config_name: str = "default") -> Flask:
    """
    Create and configure the Flask application.

    Args:
        config_name: Key from config_map ('development' | 'production' | 'default').

    Returns:
        Configured Flask app instance.
    """
    app = Flask(__name__)
    app.config.from_object(config_map[config_name])

    # Ensure session directory exists before Flask-Session initialises
    session_dir = app.config.get("SESSION_FILE_DIR", "./flask_sessions")
    os.makedirs(session_dir, exist_ok=True)

    # Extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    sess.init_app(app)
    CORS(app, supports_credentials=True)
    socketio.init_app(
        app,
        async_mode="threading",  # explicit: eventlet is broken on Python 3.12+
        cors_allowed_origins="*",
        logger=False,
        engineio_logger=False,
        manage_session=False,  # let Flask-Session manage sessions
    )

    # Flask-Login config
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id: str):
        return User.query.get(int(user_id))

    # Rate limiter
    from flask_limiter import Limiter  # noqa: PLC0415
    from flask_limiter.util import get_remote_address  # noqa: PLC0415

    limiter = Limiter(
        key_func=get_remote_address,
        default_limits=[app.config.get("RATELIMIT_DEFAULT", "200 per day;50 per hour")],
        storage_uri=app.config.get("RATELIMIT_STORAGE_URL", "memory://"),
        app=app,
    )

    # Import blueprints
    from routes.api import api_bp  # noqa: PLC0415
    from routes.scanner import scanner_bp  # noqa: PLC0415
    from routes.auth import auth_bp  # noqa: PLC0415
    from routes.main import main_bp  # noqa: PLC0415
    from routes.admin import admin_bp  # noqa: PLC0415

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(scanner_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)

    # Exempt REST API from CSRF - it is protected by X-API-Key header instead
    csrf.exempt(api_bp)

    # Apply rate limits after registration
    limiter.limit("10 per minute")(api_bp)
    limiter.limit("5 per minute")(scanner_bp)

    # Security headers
    @app.after_request
    def set_security_headers(response):
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net "
            "https://cdnjs.cloudflare.com https://d3js.org; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net "
            "https://cdnjs.cloudflare.com; "
            "font-src 'self' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
            "img-src 'self' data:; "
            "connect-src 'self' ws: wss:;"
        )
        return response

    # Error handlers
    @app.errorhandler(403)
    def forbidden(e):
        return render_template("error.html", code=403,
                               message="Access denied. Admin privileges required."), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("error.html", code=404,
                               message="Page not found."), 404

    @app.errorhandler(429)
    def rate_limited(e):
        return jsonify({"error": "Rate limit exceeded. Please wait before retrying."}), 429

    @app.errorhandler(500)
    def server_error(e):
        logger.error("Internal server error: %s", e)
        return render_template("error.html", code=500,
                               message="An internal error occurred."), 500

    # Database init + seed
    with app.app_context():
        db.create_all()
        _seed_users()

    return app


def _seed_users() -> None:
    """
    Seed two demo users on first run if the users table is empty.
    - student / student123 (role: student)
    - admin   / admin123   (role: admin)
    """
    if User.query.count() == 0:
        student = User(username="student", role="student")
        student.set_password("student123")

        admin_user = User(username="admin", role="admin")
        admin_user.set_password("admin123")

        db.session.add_all([student, admin_user])
        db.session.commit()
        logger.info("Demo users seeded: student / admin.")


# Entry point

app = create_app(os.environ.get("FLASK_ENV", "development"))

if __name__ == "__main__":
    is_debug = app.config.get("DEBUG", True)
    port = int(os.environ.get("PORT", 5000))
    print(f"\n  JobGuard is running!")
    print(f"  Open in browser: http://127.0.0.1:{port}\n")
    socketio.run(
        app,
        host="0.0.0.0",
        port=port,
        debug=is_debug,
        use_reloader=False,
        allow_unsafe_werkzeug=True,
    )
