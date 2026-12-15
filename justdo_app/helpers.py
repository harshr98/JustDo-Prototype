"""Shared validation, presentation, and access-control helpers."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from functools import wraps
from urllib.parse import urlparse

from flask import abort, flash, g, redirect, request, url_for

INTENTIONS = {
    "owner": {
        "label": "Start a project",
        "short": "Wants to start",
        "description": "I have an idea and want to find collaborators.",
    },
    "seeker": {
        "label": "Join a project",
        "short": "Wants to join",
        "description": "I want to explore projects, learn skills, and pitch in.",
    },
    "both": {
        "label": "Both",
        "short": "Start + join",
        "description": "I might start something or join someone else's idea.",
    },
}

PROJECT_CATEGORIES = [
    "Education",
    "Community",
    "Software",
    "Product & Design",
    "Civic Tech",
    "Health & Wellness",
    "Climate",
    "Media & Writing",
    "Small Business",
    "Fintech",
    "Other",
]

STATUSES = {
    "open": {"label": "Open to collaborators", "short": "Open"},
    "closed": {"label": "No longer recruiting", "short": "Closed"},
}

FEEDBACK_REACTIONS = {
    "very_disappointed": "Very disappointed",
    "somewhat_disappointed": "Somewhat disappointed",
    "not_disappointed": "Not disappointed",
}

PROFILE_REQUIRED_FIELDS = (
    "first_name",
    "last_name",
    "background",
    "skills",
    "learning_goal",
    "project_intention",
)


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def profile_is_complete(user) -> bool:
    if not user:
        return False
    return bool(
        all(str(user[field] or "").strip() for field in PROFILE_REQUIRED_FIELDS)
        and user["project_intention"] in INTENTIONS
    )


def clean_text(value: str | None, limit: int) -> str:
    return (value or "").strip()[:limit]


def normalise_linkedin(value: str) -> tuple[str | None, str | None]:
    """Return a safe LinkedIn URL and an optional error message."""
    raw = (value or "").strip()
    if not raw:
        return None, None
    if len(raw) > 300:
        return None, "Keep the LinkedIn URL under 300 characters."
    if not re.match(r"^https?://", raw, re.IGNORECASE):
        raw = "https://" + raw
    parsed = urlparse(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return None, "Enter a valid LinkedIn profile URL."
    if not (parsed.netloc.lower() == "linkedin.com" or parsed.netloc.lower().endswith(".linkedin.com")):
        return None, "Use a linkedin.com profile URL, or leave this blank."
    return raw, None


def validate_profile(form) -> tuple[dict, dict[str, str]]:
    data = {
        "first_name": clean_text(form.get("first_name"), 60),
        "last_name": clean_text(form.get("last_name"), 60),
        "background": clean_text(form.get("background"), 600),
        "skills": clean_text(form.get("skills"), 400),
        "learning_goal": clean_text(form.get("learning_goal"), 400),
        "project_intention": (form.get("project_intention") or "").strip(),
        "linkedin_url": clean_text(form.get("linkedin_url"), 300),
    }
    errors: dict[str, str] = {}

    if not data["first_name"]:
        errors["first_name"] = "Add your first name."
    if not data["last_name"]:
        errors["last_name"] = "Add your last name."
    if not data["background"]:
        errors["background"] = "Tell people a little about your background."
    if not data["skills"]:
        errors["skills"] = "Add at least one skill or interest."
    if not data["learning_goal"]:
        errors["learning_goal"] = "Share what you want to learn."
    if data["project_intention"] not in INTENTIONS:
        errors["project_intention"] = "Choose how you want to take part."

    linkedin_url, linkedin_error = normalise_linkedin(data["linkedin_url"])
    if linkedin_error:
        errors["linkedin_url"] = linkedin_error
    data["linkedin_url"] = linkedin_url or ""

    return data, errors


def validate_project(form) -> tuple[dict, dict[str, str]]:
    data = {
        "name": clean_text(form.get("name"), 90),
        "category": clean_text(form.get("category"), 60),
        "short_description": clean_text(form.get("short_description"), 180),
        "description": clean_text(form.get("description"), 8000),
        "context": clean_text(form.get("context"), 800),
        "skills_sought": clean_text(form.get("skills_sought"), 400),
        "status": (form.get("status") or "open").strip(),
    }
    errors: dict[str, str] = {}

    if len(data["name"]) < 3:
        errors["name"] = "Give the project a name of at least 3 characters."
    if not data["category"]:
        errors["category"] = "Choose a category."
    if not data["short_description"]:
        errors["short_description"] = "Add a short description for the project card."
    if len(data["description"]) < 20:
        errors["description"] = "Describe the idea in at least 20 characters."
    if not data["skills_sought"]:
        errors["skills_sought"] = "List the skills or perspectives you're looking for."
    if data["status"] not in STATUSES:
        errors["status"] = "Choose a valid project status."

    return data, errors


def validate_feedback(form) -> tuple[dict, dict[str, str]]:
    data = {
        "lost_product_reaction": (form.get("lost_product_reaction") or "").strip(),
        "who_benefits": clean_text(form.get("who_benefits"), 1200),
        "main_benefit": clean_text(form.get("main_benefit"), 1200),
        "improvement_suggestion": clean_text(form.get("improvement_suggestion"), 1200),
    }
    errors: dict[str, str] = {}

    if data["lost_product_reaction"] not in FEEDBACK_REACTIONS:
        errors["lost_product_reaction"] = "Choose one of the three reactions."
    if not data["who_benefits"]:
        errors["who_benefits"] = "Add a short answer."
    if not data["main_benefit"]:
        errors["main_benefit"] = "Add a short answer."
    if not data["improvement_suggestion"]:
        errors["improvement_suggestion"] = "Add a short answer."

    return data, errors


def safe_next_url(target: str | None) -> str | None:
    if not target:
        return None
    parsed = urlparse(target)
    if parsed.scheme or parsed.netloc:
        return None
    if target.startswith("/") and not target.startswith("//"):
        return target
    return None


def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            flash("Sign in to continue.", "info")
            return redirect(url_for("auth.signin", next=request.path))
        return view(**kwargs)

    return wrapped_view


def admin_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            flash("Sign in to continue.", "info")
            return redirect(url_for("auth.signin", next=request.path))
        if not g.user["is_admin"]:
            abort(403, "Only the JustDo community admin can do that.")
        return view(**kwargs)

    return wrapped_view


def parse_timestamp(value: str) -> datetime:
    moment = datetime.fromisoformat(value)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc)


def time_ago(value: str) -> str:
    try:
        moment = parse_timestamp(value)
    except (TypeError, ValueError):
        return ""
    seconds = max(0, int((datetime.now(timezone.utc) - moment).total_seconds()))
    if seconds < 60:
        return "just now"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes} min ago"
    hours = minutes // 60
    if hours < 24:
        return f"{hours} hr ago" if hours == 1 else f"{hours} hrs ago"
    days = hours // 24
    if days < 7:
        return f"{days} day ago" if days == 1 else f"{days} days ago"
    if days < 30:
        weeks = days // 7
        return f"{weeks} week ago" if weeks == 1 else f"{weeks} weeks ago"
    return date_short(value)


def date_short(value: str) -> str:
    try:
        moment = parse_timestamp(value)
    except (TypeError, ValueError):
        return ""
    return f"{moment:%b} {moment.day}, {moment.year}"


def split_skills(value: str | None) -> list[str]:
    return [part.strip() for part in (value or "").split(",") if part.strip()]


def intention_label(value: str) -> str:
    return INTENTIONS.get(value, {}).get("label", "Taking part")


def intention_short(value: str) -> str:
    return INTENTIONS.get(value, {}).get("short", "Taking part")


def status_label(value: str) -> str:
    return STATUSES.get(value, {}).get("short", value.title())
