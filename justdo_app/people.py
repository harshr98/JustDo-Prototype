"""Public people directory and the signed-in user's own profile editing."""

from __future__ import annotations

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from .db import execute, query
from .helpers import INTENTIONS, login_required, now_iso, validate_profile
from .queries import PROJECT_SELECT

bp = Blueprint("people", __name__)

PUBLIC_USER_COLUMNS = """
    id, first_name, last_name, background, skills, learning_goal,
    project_intention, linkedin_url, is_demo, is_admin, created_at
"""


@bp.get("/people")
def index():
    search = (request.args.get("q") or "").strip()
    intention = (request.args.get("intention") or "").strip()

    conditions = []
    args: list[str] = []
    if search:
        needle = f"%{search.lower()}%"
        conditions.append(
            "("
            "LOWER(first_name || ' ' || last_name) LIKE ? OR "
            "LOWER(background) LIKE ? OR LOWER(skills) LIKE ? OR "
            "LOWER(learning_goal) LIKE ?"
            ")"
        )
        args.extend([needle] * 4)
    if intention in INTENTIONS:
        conditions.append("project_intention = ?")
        args.append(intention)

    where_sql = (" WHERE " + " AND ".join(conditions)) if conditions else ""
    people = query(
        f"""
        SELECT {PUBLIC_USER_COLUMNS}
        FROM users
        {where_sql}
        ORDER BY is_demo ASC, created_at DESC
        """,
        tuple(args),
    )
    return render_template(
        "people/index.html",
        people=people,
        search=search,
        selected_intention=intention,
        filters_active=bool(search or intention),
    )


@bp.get("/people/<int:user_id>")
def detail(user_id: int):
    person = query(
        f"SELECT {PUBLIC_USER_COLUMNS} FROM users WHERE id = ?", (user_id,), one=True
    )
    if person is None:
        abort(404)
    projects = query(
        PROJECT_SELECT
        + """
        WHERE p.owner_user_id = ?
        ORDER BY CASE p.status WHEN 'open' THEN 0 ELSE 1 END, p.created_at DESC
        """,
        (user_id,),
    )
    return render_template("people/detail.html", person=person, projects=projects)


@bp.route("/profile/edit", methods=("GET", "POST"))
@login_required
def edit_profile():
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
            flash("Profile saved.", "success")
            return redirect(url_for("people.detail", user_id=g.user["id"]))

    return render_template(
        "people/edit.html",
        form_data=form_data,
        errors=errors,
    )
