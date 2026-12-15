"""Signup, sign in, logout, and first-run onboarding."""

from __future__ import annotations

import re
import sqlite3

from flask import (
    Blueprint,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from .db import execute, query
from .helpers import (
    login_required,
    now_iso,
    profile_is_complete,
    safe_next_url,
    validate_profile,
)

bp = Blueprint("auth", __name__)
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _signup_values(form) -> dict:
    return {
        "first_name": (form.get("first_name") or "").strip()[:60],
        "last_name": (form.get("last_name") or "").strip()[:60],
        "email": (form.get("email") or "").strip().lower()[:254],
    }


@bp.route("/signup", methods=("GET", "POST"))
def signup():
    if g.user is not None:
        target = "auth.onboarding" if not profile_is_complete(g.user) else "main.home"
        return redirect(url_for(target))

    values = {"first_name": "", "last_name": "", "email": ""}
    errors: dict[str, str] = {}

    if request.method == "POST":
        values = _signup_values(request.form)
        password = request.form.get("password") or ""
        confirm = request.form.get("confirm_password") or ""

        if not values["first_name"]:
            errors["first_name"] = "Add your first name."
        if not values["last_name"]:
            errors["last_name"] = "Add your last name."
        if not EMAIL_PATTERN.match(values["email"]):
            errors["email"] = "Enter a valid email address."
        if len(password) < 8:
            errors["password"] = "Use at least 8 characters."
        if password != confirm:
            errors["confirm_password"] = "The passwords do not match."
        if not errors and query(
            "SELECT id FROM users WHERE email = ?", (values["email"],), one=True
        ):
            errors["email"] = "An account with that email already exists."

        if not errors:
            timestamp = now_iso()
            has_real_admin = query(
                "SELECT id FROM users WHERE is_admin = 1 AND is_demo = 0 LIMIT 1",
                one=True,
            )
            try:
                cursor = execute(
                    """
                    INSERT INTO users (
                        email, password_hash, first_name, last_name,
                        project_intention, is_admin, is_demo, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, 'both', ?, 0, ?, ?)
                    """,
                    (
                        values["email"],
                        generate_password_hash(password),
                        values["first_name"],
                        values["last_name"],
                        0 if has_real_admin else 1,
                        timestamp,
                        timestamp,
                    ),
                )
            except sqlite3.IntegrityError:
                errors["email"] = "An account with that email already exists."
            else:
                session.clear()
                session["user_id"] = cursor.lastrowid
                flash("Account created. Now set up your JustDo profile.", "success")
                return redirect(url_for("auth.onboarding"))

    return render_template("auth/signup.html", values=values, errors=errors)


@bp.route("/signin", methods=("GET", "POST"))
def signin():
    if g.user is not None:
        target = "auth.onboarding" if not profile_is_complete(g.user) else "main.home"
        return redirect(url_for(target))

    next_url = safe_next_url(
        request.form.get("next") if request.method == "POST" else request.args.get("next")
    )
    values = {"email": (request.form.get("email") or "").strip().lower()}
    error = None

    if request.method == "POST":
        password = request.form.get("password") or ""
        user = query("SELECT * FROM users WHERE email = ?", (values["email"],), one=True)
        if user is None or not check_password_hash(user["password_hash"], password):
            error = "Email or password is incorrect."
        else:
            session.clear()
            session["user_id"] = user["id"]
            flash(f"Welcome back, {user['first_name']}.", "success")
            if not profile_is_complete(user):
                return redirect(url_for("auth.onboarding"))
            return redirect(next_url or url_for("main.home"))

    if request.method == "GET":
        demo_mode = request.args.get("demo") == "1"
    else:
        demo_mode = False

    return render_template(
        "auth/signin.html",
        values=values,
        error=error,
        next_url=next_url or "",
        demo_mode=demo_mode,
    )


@bp.post("/logout")
def logout():
    session.clear()
    flash("You’re signed out. See you soon.", "info")
    return redirect(url_for("main.home"))


@bp.route("/onboarding", methods=("GET", "POST"))
@login_required
def onboarding():
    if profile_is_complete(g.user):
        return redirect(url_for("main.home"))

    form_data = dict(g.user)
    form_data["linkedin_url"] = g.user["linkedin_url"] or ""
    errors: dict[str, str] = {}

    if request.method == "POST":
        form_data = {
            "first_name": request.form.get("first_name", ""),
            "last_name": request.form.get("last_name", ""),
            "background": request.form.get("background", ""),
            "skills": request.form.get("skills", ""),
            "learning_goal": request.form.get("learning_goal", ""),
            "project_intention": request.form.get("project_intention", ""),
            "linkedin_url": request.form.get("linkedin_url", ""),
        }
        data, errors = validate_profile(request.form)
        if not errors:
            execute(
                """
                UPDATE users
                SET first_name = ?, last_name = ?, background = ?, skills = ?,
                    learning_goal = ?, project_intention = ?, linkedin_url = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (
                    data["first_name"],
                    data["last_name"],
                    data["background"],
                    data["skills"],
                    data["learning_goal"],
                    data["project_intention"],
                    data["linkedin_url"],
                    now_iso(),
                    g.user["id"],
                ),
            )
            flash(f"Welcome to JustDo, {data['first_name']}. Your profile is ready.", "success")
            return redirect(url_for("main.home"))

    return render_template(
        "auth/onboarding.html",
        form_data=form_data,
        errors=errors,
    )
