# app.py

import os
from flask import Flask
from config import Config
from extensions import db, login_manager, mail
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)
app.config.from_object(Config)

# A fixed SECRET_KEY is required outside local replication: a random one
# would log everyone out on every restart and break with several workers.
if not os.environ.get("SECRET_KEY"):
    if app.config.get("REPLICATION_MODE") or app.config.get("DEBUG"):
        app.logger.warning("SECRET_KEY is not set; using a random key for this run only.")
        app.config["SECRET_KEY"] = os.urandom(32)
    else:
        raise RuntimeError("Set SECRET_KEY in the environment or in .env (see .env.example).")

app.config.setdefault("WTF_CSRF_ENABLED", True)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    # Send the session cookie only over HTTPS when deployed
    SESSION_COOKIE_SECURE=not (app.config.get("REPLICATION_MODE") or app.config.get("DEBUG")),
)

# ---- Init extensions with this app ----
csrf = CSRFProtect(app)

db.init_app(app)
login_manager.init_app(app)
mail.init_app(app)

migrate = Migrate(app, db)
login_manager.login_view = 'main.login'

# Temp folder
app.config.setdefault('TEMP_FOLDER', os.path.join(os.getcwd(), 'temp'))
os.makedirs(app.config['TEMP_FOLDER'], exist_ok=True)


# User loader
@login_manager.user_loader
def load_user(user_id):
    from models import User
    return db.session.get(User, int(user_id))


# Register blueprints
def register_blueprints():
    from routes import main    # now safe: routes imports only from extensions
    app.register_blueprint(main)


register_blueprints()

from demo import seed_demo_command  # noqa: E402  (needs the models above)
app.cli.add_command(seed_demo_command)


@app.get("/health")
def health():
    return {"status": "ok"}, 200

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", 8080)))
