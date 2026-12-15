"""JustDo application factory and shared request setup."""

from __future__ import annotations

import hmac
import os
import secrets
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, abort, g, redirect, render_template, request, session, url_for

from . import db
from .helpers import (
    FEEDBACK_REACTIONS,
    INTENTIONS,
    PROJECT_CATEGORIES,
    STATUSES,
    date_short,
    intention_label,
    intention_short,
    login_required,
    now_iso,
    profile_is_complete,
    split_skills,
    status_label,
    time_ago,
)


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("JUSTDO_SECRET_KEY", "dev-only-change-this-secret"),
        DATABASE=os.environ.get(
            "JUSTDO_DB", str(Path(app.instance_path) / "justdo.sqlite")
        ),
        SEED_DEMO=os.environ.get("JUSTDO_SEED_DEMO", "1") != "0",
        CSRF_ENABLED=True,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )

    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    database_path = Path(app.config["DATABASE"])
    database_path.parent.mkdir(parents=True, exist_ok=True)

    db.init_app(app)

    with app.app_context():
        db.init_db()
        if app.config["SEED_DEMO"]:
            from .seed import seed_if_empty

            seed_if_empty()

    from . import auth, chat, feedback, main, people, projects

    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(projects.bp)
    app.register_blueprint(people.bp)
    app.register_blueprint(chat.bp)
    app.register_blueprint(feedback.bp)

    @app.before_request
    def load_logged_in_user() -> None:
        user_id = session.get("user_id")
        g.user = None
        if user_id is not None:
            g.user = db.query(
                "SELECT * FROM users WHERE id = ?", (user_id,), one=True
            )
            if g.user is None:
                session.clear()
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)

    @app.before_request
    def require_completed_profile():
        if g.user is None or profile_is_complete(g.user):
            return None
        allowed = {
            "auth.onboarding",
            "auth.logout",
            "auth.signin",
            "auth.signup",
            "static",
        }
        if request.endpoint not in allowed:
            if request.method != "GET":
                flash("Finish your profile before continuing.", "info")
            return redirect(url_for("auth.onboarding"))
        return None

    @app.before_request
    def protect_against_csrf():
        if request.method != "POST":
            return None
        if not app.config.get("CSRF_ENABLED", True):
            return None
        expected = session.get("csrf_token")
        provided = request.form.get("csrf_token", "")
        if not expected or not provided or not hmac.compare_digest(expected, provided):
            abort(400, "Your session expired. Go back, refresh the page, and try again.")
        return None

    @app.context_processor
    def inject_shared_template_values():
        return {
            "current_user": g.get("user"),
            "csrf_token": lambda: session.get("csrf_token", ""),
            "intentions": INTENTIONS,
            "project_categories": PROJECT_CATEGORIES,
            "statuses": STATUSES,
            "feedback_reactions": FEEDBACK_REACTIONS,
            "current_year": datetime.now(timezone.utc).year,
        }

    app.jinja_env.filters["time_ago"] = time_ago
    app.jinja_env.filters["date_short"] = date_short
    app.jinja_env.filters["skills"] = split_skills
    app.jinja_env.filters["intention"] = intention_label
    app.jinja_env.filters["intention_short"] = intention_short
    app.jinja_env.filters["status_label"] = status_label

    @app.errorhandler(400)
    def bad_request(error):
        return (
            render_template(
                "errors/error.html",
                code=400,
                title="That request did not go through",
                message=getattr(error, "description", "Please refresh and try again."),
            ),
            400,
        )

    @app.errorhandler(403)
    def forbidden(error):
        return (
            render_template(
                "errors/error.html",
                code=403,
                title="This part is not yours to change",
                message=getattr(error, "description", "You do not have access to that page."),
            ),
            403,
        )

    @app.errorhandler(404)
    def not_found(_error):
        return (
            render_template(
                "errors/error.html",
                code=404,
                title="We could not find that page",
                message="The link may be old, or the project may have been removed.",
            ),
            404,
        )

    return app


# Imported here to keep the module list above tidy while still making the helper
# available to anyone importing create_app from the package.
__all__ = ["create_app", "login_required", "now_iso"]
