"""The single shared community chat room."""

from __future__ import annotations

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
from .helpers import admin_required, login_required, now_iso

bp = Blueprint("chat", __name__)


def _global_messages(limit: int = 200):
    rows = query(
        """
        SELECT
            m.id AS message_id,
            m.message,
            m.created_at,
            u.id,
            u.first_name,
            u.last_name,
            u.background,
            u.is_demo,
            u.is_admin
        FROM messages m
        JOIN users u ON u.id = m.user_id
        WHERE m.topic_type = 'global'
        ORDER BY m.created_at DESC
        LIMIT ?
        """,
        (limit,),
    )
    return list(reversed(rows))


@bp.get("/chat")
@login_required
def chat():
    return render_template("chat.html", messages=_global_messages())


@bp.post("/chat")
@login_required
def post_message():
    message = (request.form.get("message") or "").strip()
    if not message:
        flash("Write a message before sending.", "error")
        return redirect(url_for("chat.chat"))
    if len(message) > 2000:
        flash("Keep messages under 2,000 characters.", "error")
        return redirect(url_for("chat.chat"))

    cursor = execute(
        """
        INSERT INTO messages (user_id, message, topic_type, project_id, created_at)
        VALUES (?, ?, 'global', NULL, ?)
        """,
        (g.user["id"], message, now_iso()),
    )
    return redirect(url_for("chat.chat") + f"#message-{cursor.lastrowid}")


@bp.post("/chat/<int:message_id>/delete")
@admin_required
def delete_message(message_id: int):
    message = query(
        "SELECT id FROM messages WHERE id = ? AND topic_type = 'global'",
        (message_id,),
        one=True,
    )
    if message is None:
        abort(404)
    execute("DELETE FROM messages WHERE id = ?", (message_id,))
    flash("Message removed from community chat.", "info")
    return redirect(url_for("chat.chat"))
