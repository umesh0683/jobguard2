"""Quick startup verification script."""
from app import app, socketio

print("Flask app:", app.name)
print("Debug mode:", app.debug)
print("DB URI:", app.config["SQLALCHEMY_DATABASE_URI"])
print("Gemini model:", app.config["GEMINI_MODEL"])
print("SocketIO async mode:", app.config["SOCKETIO_ASYNC_MODE"])
print("Registered blueprints:", list(app.blueprints.keys()))
print()
print("All checks passed - ready to run with: python app.py")
