"""Reusable project queries so card and detail screens agree on shape."""

PROJECT_SELECT = """
    SELECT
        p.*,
        u.id AS owner_id,
        u.first_name AS owner_first_name,
        u.last_name AS owner_last_name,
        u.background AS owner_background,
        u.skills AS owner_skills,
        u.learning_goal AS owner_learning_goal,
        u.project_intention AS owner_intention,
        u.linkedin_url AS owner_linkedin_url,
        u.is_demo AS owner_is_demo,
        COALESCE((
            SELECT COUNT(*)
            FROM messages m
            WHERE m.topic_type = 'project' AND m.project_id = p.id
        ), 0) AS comment_count
    FROM projects p
    JOIN users u ON u.id = p.owner_user_id
"""


def get_project(project_id: int):
    from .db import query

    return query(PROJECT_SELECT + " WHERE p.id = ?", (project_id,), one=True)
