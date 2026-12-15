"""The four-question product feedback form and an admin-only response view."""

from __future__ import annotations

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from .db import execute, query
from .helpers import admin_required, login_required, now_iso, validate_feedback

bp = Blueprint("feedback", __name__)


@bp.route("/feedback", methods=("GET", "POST"))
@login_required
def feedback():
    form_data = {
        "lost_product_reaction": "",
        "who_benefits": "",
        "main_benefit": "",
        "improvement_suggestion": "",
    }
    errors: dict[str, str] = {}

    if request.method == "POST":
        form_data = {
            "lost_product_reaction": request.form.get("lost_product_reaction", ""),
            "who_benefits": request.form.get("who_benefits", ""),
            "main_benefit": request.form.get("main_benefit", ""),
            "improvement_suggestion": request.form.get("improvement_suggestion", ""),
        }
        data, errors = validate_feedback(request.form)
        if not errors:
            execute(
                """
                INSERT INTO feedback (
                    user_id, lost_product_reaction, who_benefits,
                    main_benefit, improvement_suggestion, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    g.user["id"],
                    data["lost_product_reaction"],
                    data["who_benefits"],
                    data["main_benefit"],
                    data["improvement_suggestion"],
                    now_iso(),
                ),
            )
            flash("Thank you — your feedback is saved.", "success")
            return redirect(url_for("feedback.feedback", submitted=1))

    submitted = request.args.get("submitted") == "1" and not errors
    previous_count = query(
        "SELECT COUNT(*) AS n FROM feedback WHERE user_id = ?",
        (g.user["id"],),
        one=True,
    )["n"]
    return render_template(
        "feedback.html",
        form_data=form_data,
        errors=errors,
        submitted=submitted,
        previous_count=previous_count,
    )


@bp.get("/feedback/responses")
@admin_required
def responses():
    rows = query(
        """
        SELECT
            f.id,
            f.lost_product_reaction,
            f.who_benefits,
            f.main_benefit,
            f.improvement_suggestion,
            f.created_at,
            u.first_name,
            u.last_name,
            u.background
        FROM feedback f
        JOIN users u ON u.id = f.user_id
        ORDER BY f.created_at DESC
        """
    )
    return render_template("feedback_responses.html", responses=rows)
