"""Home, landing, and About screens."""

from __future__ import annotations

from flask import Blueprint, g, render_template

from .db import query
from .queries import PROJECT_SELECT

bp = Blueprint("main", __name__)


def _stats() -> dict:
    return {
        "open_projects": query(
            "SELECT COUNT(*) AS n FROM projects WHERE status = 'open'", one=True
        )["n"],
        "people": query("SELECT COUNT(*) AS n FROM users", one=True)["n"],
        "project_comments": query(
            "SELECT COUNT(*) AS n FROM messages WHERE topic_type = 'project'", one=True
        )["n"],
    }


@bp.get("/")
def home():
    featured = query(
        PROJECT_SELECT
        + """
        WHERE p.status = 'open'
        ORDER BY
            CASE WHEN p.is_demo = 1 THEN 1 ELSE 0 END,
            p.created_at DESC
        LIMIT 3
        """
    )
    stats = _stats()

    if g.user is None:
        return render_template(
            "landing.html",
            featured=featured,
            stats=stats,
        )

    people = query(
        """
        SELECT id, first_name, last_name, background, skills, learning_goal,
               project_intention, linkedin_url, is_demo, is_admin, created_at
        FROM users
        ORDER BY is_demo ASC, created_at DESC
        LIMIT 4
        """
    )
    own_projects = query(
        PROJECT_SELECT
        + """
        WHERE p.owner_user_id = ?
        ORDER BY p.created_at DESC
        LIMIT 3
        """,
        (g.user["id"],),
    )
    return render_template(
        "home.html",
        featured=featured,
        people=people,
        own_projects=own_projects,
        stats=stats,
    )


@bp.get("/about")
def about():
    return render_template("about.html")
