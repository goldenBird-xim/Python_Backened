"""Application entry point. Run with: python app.py"""

import os
import secrets
from pathlib import Path

from flask import Flask, abort, request, session

from auth import auth_bp
from database import close_db, init_db
from tasks import tasks_bp


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    instance_dir = Path(app.instance_path)
    instance_dir.mkdir(parents=True, exist_ok=True)

    # Keep the local development key stable across restarts. Set SECRET_KEY in
    # the environment when deploying this application.
    key_file = instance_dir / "secret_key"
    if os.environ.get("SECRET_KEY"):
        secret_key = os.environ["SECRET_KEY"]
    elif key_file.exists():
        secret_key = key_file.read_text(encoding="utf-8")
    else:
        secret_key = secrets.token_hex(32)
        key_file.write_text(secret_key, encoding="utf-8")

    app.config.update(
        SECRET_KEY=secret_key,
        DATABASE=str(instance_dir / "task_tracker.sqlite3"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    app.teardown_appcontext(close_db)

    @app.context_processor
    def inject_csrf_token():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(32)
        return {"csrf_token": session["csrf_token"]}

    @app.before_request
    def check_csrf_token():
        if request.method == "POST":
            expected = session.get("csrf_token", "")
            received = request.form.get("csrf_token", "")
            if not expected or not secrets.compare_digest(expected, received):
                abort(400, description="Invalid form token. Refresh the page and try again.")

    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)

    with app.app_context():
        init_db()

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
