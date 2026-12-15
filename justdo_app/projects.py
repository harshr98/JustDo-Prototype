"""Project browsing, detail, creation, editing, and project comments."""

from __future__ import annotations

import sqlite3

from flask import (
    Blueprint,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    url_for,
)

from .db import execute, query
from .helpers import (
    PROJECT_CATEGORIES,
    login_required,
    now_iso,
    validate_project,
)
from .queries import PROJECT_SELECT, get_project

bp = Blueprint("projects", __name__)


def _project_name_exists(name: str, exclude_id: int | None = None) -> bool:
    if exclude_id is None:
        row = query(
            "SELECT id FROM projects WHERE name = ? COLLATE NOCASE LIMIT 1",
            (name,),
            one=True,
        )
    else:
        row = query(
            "SELECT id FROM projects WHERE name = ? COLLATE NOCASE AND id != ? LIMIT 1",
            (name, exclude_id),
            one=True,
        )
    return row is not None


def _categories() -> list[str]:
    rows = query("SELECT DISTINCT category FROM projects ORDER BY category")
    present = {row["category"] for row in rows}
    ordered = [category for category in PROJECT_CATEGORIES if category in present]
    extra = sorted(present - set(PROJECT_CATEGORIES))
    return ordered + extra


@bp.get("/projects")
def index():
    search = (request.args.get("q") or "").strip()
    category = (request.args.get("category") or "").strip()
    status = (request.args.get("status") or "").strip()

    conditions = []
    args: list[str] = []

    if search:
        needle = f"%{search.lower()}%"
        conditions.append(
            "("
            "LOWER(p.name) LIKE ? OR LOWER(p.short_description) LIKE ? OR "
            "LOWER(p.description) LIKE ? OR LOWER(p.skills_sought) LIKE ? OR "
            "LOWER(u.first_name || ' ' || u.last_name) LIKE ?"
            ")"
        )
        args.extend([needle] * 5)

    if category:
        conditions.append("p.category = ?")
        args.append(category)

    if status in {"open", "closed"}:
        conditions.append("p.status = ?")
        args.append(status)

    where_sql = (" WHERE " + " AND ".join(conditions)) if conditions else ""
    projects = query(
        PROJECT_SELECT
        + where_sql
        + """
        ORDER BY
            CASE p.status WHEN 'open' THEN 0 ELSE 1 END,
            p.created_at DESC
        """,
        tuple(args),
    )

    return render_template(
        "projects/index.html",
        projects=projects,
        categories=_categories(),
        search=search,
        selected_category=category,
        selected_status=status,
        filters_active=bool(search or category or status),
    )


@bp.get("/projects/<int:project_id>")
def detail(project_id: int):
    project = get_project(project_id)
    if project is None:
        abort(404)
    comments = query(
        """
        SELECT
            c.id AS comment_id,
            c.message,
            c.created_at,
            u.id,
            u.first_name,
            u.last_name,
            u.background,
            u.is_demo
        FROM messages c
        JOIN users u ON u.id = c.user_id
        WHERE c.topic_type = 'project' AND c.project_id = ?
        ORDER BY c.created_at ASC
        """,
        (project_id,),
    )
    owner_other_projects = query(
        PROJECT_SELECT
        + """
        WHERE p.owner_user_id = ? AND p.id != ?
        ORDER BY p.created_at DESC
        LIMIT 2
        """,
        (project["owner_id"], project_id),
    )
    return render_template(
        "projects/detail.html",
        project=project,
        comments=comments,
        owner_other_projects=owner_other_projects,
    )


@bp.route("/projects/new", methods=("GET", "POST"))
@login_required
def create():
    form_data = {
        "name": "",
        "category": "",
        "short_description": "",
        "description": "",
        "context": "",
        "skills_sought": "",
        "status": "open",
    }
    errors: dict[str, str] = {}

    if request.method == "POST":
        form_data = dict(request.form)
        form_data["status"] = "open"
        data, errors = validate_project(request.form)
        if not errors and _project_name_exists(data["name"]):
            errors["name"] = "A project with that name already exists. Try a more specific name."

        if not errors:
            timestamp = now_iso()
            try:
                cursor = execute(
                    """
                    INSERT INTO projects (
                        name, category, short_description, description, context,
                        owner_user_id, skills_sought, status, is_demo, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, 'open', 0, ?, ?)
                    """,
                    (
                        data["name"],
                        data["category"],
                        data["short_description"],
                        data["description"],
                        data["context"],
                        g.user["id"],
                        data["skills_sought"],
                        timestamp,
                        timestamp,
                    ),
                )
            except sqlite3.IntegrityError:
                errors["name"] = (
                    "A project with that name already exists. Try a more specific name."
                )
            else:
                flash(f"“{data['name']}” is live. Invite people to take a look.", "success")
                return redirect(url_for("projects.detail", project_id=cursor.lastrowid))

    return render_template(
        "projects/form.html",
        form_data=form_data,
        errors=errors,
        mode="create",
        project=None,
    )


@bp.route("/projects/<int:project_id>/edit", methods=("GET", "POST"))
@login_required
def edit(project_id: int):
    project = get_project(project_id)
    if project is None:
        abort(404)
    if project["owner_id"] != g.user["id"]:
        abort(403, "Only the project owner can edit this project.")

    form_data = dict(project)
    errors: dict[str, str] = {}

    if request.method == "POST":
        form_data = dict(request.form)
        data, errors = validate_project(request.form)
        if not errors and _project_name_exists(data["name"], exclude_id=project_id):
            errors["name"] = "A project with that name already exists. Try a more specific name."

        if not errors:
            try:
                execute(
                    """
                    UPDATE projects
                    SET name = ?, category = ?, short_description = ?, description = ?,
                        context = ?, skills_sought = ?, status = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (
                        data["name"],
                        data["category"],
                        data["short_description"],
                        data["description"],
                        data["context"],
                        data["skills_sought"],
                        data["status"],
                        now_iso(),
                        project_id,
                    ),
                )
            except sqlite3.IntegrityError:
                errors["name"] = (
                    "A project with that name already exists. Try a more specific name."
                )
            else:
                flash("Project updated.", "success")
                return redirect(url_for("projects.detail", project_id=project_id))

    return render_template(
        "projects/form.html",
        form_data=form_data,
        errors=errors,
        mode="edit",
        project=project,
    )


@bp.post("/projects/<int:project_id>/delete")
@login_required
def delete(project_id: int):
    project = get_project(project_id)
    if project is None:
        abort(404)
    if project["owner_id"] != g.user["id"]:
        abort(403, "Only the project owner can remove this project.")
    execute("DELETE FROM projects WHERE id = ?", (project_id,))
    flash(f"“{project['name']}” was removed.", "info")
    return redirect(url_for("projects.index"))


@bp.post("/projects/<int:project_id>/comments")
@login_required
def comment(project_id: int):
    project = get_project(project_id)
    if project is None:
        abort(404)
    message = (request.form.get("message") or "").strip()
    if not message:
        flash("Write a short introduction before posting.", "error")
        return redirect(url_for("projects.detail", project_id=project_id) + "#interest")
    if len(message) > 2000:
        flash("Keep your comment under 2,000 characters.", "error")
        return redirect(url_for("projects.detail", project_id=project_id) + "#interest")

    cursor = execute(
        """
        INSERT INTO messages (user_id, message, topic_type, project_id, created_at)
        VALUES (?, ?, 'project', ?, ?)
        """,
        (g.user["id"], message, project_id, now_iso()),
    )
    flash("Your comment is posted. The owner can reply here or on LinkedIn.", "success")
    return redirect(
        url_for("projects.detail", project_id=project_id) + f"#comment-{cursor.lastrowid}"
    )
