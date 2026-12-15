"""Acceptance tests for the core JustDo journeys."""

from __future__ import annotations

import os
import tempfile
import unittest

from justdo_app import create_app
from justdo_app.db import query

PROFILE = {
    "first_name": "Test",
    "last_name": "Person",
    "background": "A marketer moving into product management.",
    "skills": "Research, Facilitation, Writing",
    "learning_goal": "Learn product discovery on a real project.",
    "project_intention": "both",
    "linkedin_url": "https://www.linkedin.com/in/justdo-test-person",
}

PROJECT = {
    "name": "A Test Project",
    "category": "Education",
    "short_description": "A small project to test the JustDo flows.",
    "description": "This description is long enough to pass the project validation rules.",
    "skills_sought": "UX research, Frontend development",
    "context": "A few hours each week.",
    "status": "open",
}


class JustDoTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database = os.path.join(self.temp_dir.name, "justdo-test.sqlite")
        self.app = create_app(
            {
                "TESTING": True,
                "DATABASE": self.database,
                "SECRET_KEY": "test-secret",
                "SEED_DEMO": False,
                "CSRF_ENABLED": False,
            }
        )
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def signup(
        self,
        email: str = "owner@example.com",
        first_name: str = "Test",
        linkedin_url: str | None = None,
    ):
        response = self.client.post(
            "/signup",
            data={
                "first_name": first_name,
                "last_name": "Person",
                "email": email,
                "password": "password123",
                "confirm_password": "password123",
            },
            follow_redirects=False,
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn("/onboarding", response.headers["Location"])

        profile = dict(PROFILE)
        profile["first_name"] = first_name
        if linkedin_url is not None:
            profile["linkedin_url"] = linkedin_url
        response = self.client.post("/onboarding", data=profile, follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/")

        with self.app.app_context():
            return query("SELECT * FROM users WHERE email = ?", (email,), one=True)

    def logout(self) -> None:
        response = self.client.post("/logout", follow_redirects=False)
        self.assertEqual(response.status_code, 302)

    def create_project(self, name: str = "A Test Project"):
        data = dict(PROJECT)
        data["name"] = name
        return self.client.post("/projects/new", data=data, follow_redirects=False)

    def test_signup_and_onboarding_reach_home(self):
        landing = self.client.get("/")
        self.assertEqual(landing.status_code, 200)
        self.assertIn(b"JustDo helps people build practical product skills", landing.data)

        self.signup()
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn(b"Welcome back, Test", home.data)

    def test_onboarding_url_field_starts_empty(self):
        response = self.client.post(
            "/signup",
            data={
                "first_name": "New",
                "last_name": "User",
                "email": "new@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
            follow_redirects=False,
        )
        self.assertEqual(response.status_code, 302)

        page = self.client.get("/onboarding")
        self.assertEqual(page.status_code, 200)
        self.assertIn(b'id="linkedin_url"', page.data)
        self.assertNotIn(b'value="None"', page.data)

    def test_empty_linkedin_is_rendered_as_blank_on_profile_edit(self):
        self.signup(linkedin_url="")
        page = self.client.get("/profile/edit")
        self.assertEqual(page.status_code, 200)
        self.assertNotIn(b'value="None"', page.data)

    def test_project_can_be_created_with_owner(self):
        user = self.signup()
        response = self.create_project("A Test Project")
        self.assertEqual(response.status_code, 302)

        with self.app.app_context():
            project = query(
                "SELECT * FROM projects WHERE name = ?", ("A Test Project",), one=True
            )
        self.assertIsNotNone(project)
        self.assertEqual(project["owner_user_id"], user["id"])

        owner_detail = self.client.get(f"/projects/{project['id']}")
        self.assertEqual(owner_detail.status_code, 200)
        self.assertIn(b"Edit project", owner_detail.data)

        self.logout()
        self.signup("seeker@example.com", "Seeker")
        detail = self.client.get(f"/projects/{project['id']}")
        self.assertEqual(detail.status_code, 200)
        self.assertIn(b"Show interest", detail.data)
        self.assertIn(b'href="#interest"', detail.data)

    def test_duplicate_project_names_are_rejected_case_insensitively(self):
        self.signup()
        first = self.create_project("Study Circle Finder")
        self.assertEqual(first.status_code, 302)

        duplicate = self.create_project("study circle finder")
        self.assertEqual(duplicate.status_code, 200)
        self.assertIn(b"A project with that name already exists", duplicate.data)

        with self.app.app_context():
            count = query(
                "SELECT COUNT(*) AS n FROM projects WHERE name = ? COLLATE NOCASE",
                ("Study Circle Finder",),
                one=True,
            )["n"]
        self.assertEqual(count, 1)

    def test_only_the_owner_can_edit_or_delete_a_project(self):
        owner = self.signup("owner@example.com", "Owner")
        response = self.create_project()
        self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            project = query("SELECT * FROM projects WHERE owner_user_id = ?", (owner["id"],), one=True)

        self.logout()
        self.signup("other@example.com", "Other")

        edit = self.client.post(
            f"/projects/{project['id']}/edit",
            data={**PROJECT, "name": "Hijacked Project"},
        )
        self.assertEqual(edit.status_code, 403)

        delete = self.client.post(f"/projects/{project['id']}/delete")
        self.assertEqual(delete.status_code, 403)

        with self.app.app_context():
            unchanged = query("SELECT name FROM projects WHERE id = ?", (project["id"],), one=True)
        self.assertEqual(unchanged["name"], "A Test Project")

    def test_project_comments_and_global_chat_stay_separate(self):
        self.signup()
        self.create_project()
        with self.app.app_context():
            project = query("SELECT id FROM projects LIMIT 1", one=True)

        comment = self.client.post(
            f"/projects/{project['id']}/comments",
            data={"message": "Project-specific interest message"},
            follow_redirects=False,
        )
        self.assertEqual(comment.status_code, 302)

        chat = self.client.post(
            "/chat",
            data={"message": "Shared community chat message"},
            follow_redirects=False,
        )
        self.assertEqual(chat.status_code, 302)

        detail = self.client.get(f"/projects/{project['id']}")
        self.assertIn(b"Project-specific interest message", detail.data)
        self.assertNotIn(b"Shared community chat message", detail.data)

        community = self.client.get("/chat")
        self.assertIn(b"Shared community chat message", community.data)
        self.assertNotIn(b"Project-specific interest message", community.data)

        with self.app.app_context():
            rows = query("SELECT topic_type, project_id, message FROM messages ORDER BY id")
        self.assertEqual(rows[0]["topic_type"], "project")
        self.assertEqual(rows[0]["project_id"], project["id"])
        self.assertEqual(rows[1]["topic_type"], "global")
        self.assertIsNone(rows[1]["project_id"])

    def test_public_profiles_never_expose_email(self):
        user = self.signup("private@example.com", "Private")
        people = self.client.get("/people")
        profile = self.client.get(f"/people/{user['id']}")
        self.assertNotIn(b"private@example.com", people.data)
        self.assertNotIn(b"private@example.com", profile.data)

        detail = self.client.get("/profile/edit")
        self.assertIn(b"private@example.com", detail.data)

    def test_feedback_is_stored_with_author_and_date(self):
        user = self.signup()
        response = self.client.post(
            "/feedback",
            data={
                "lost_product_reaction": "very_disappointed",
                "who_benefits": "Career switchers who need project experience.",
                "main_benefit": "A low-pressure place to practise product work.",
                "improvement_suggestion": "Make project comments easier to find.",
            },
            follow_redirects=False,
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn("submitted=1", response.headers["Location"])

        confirmation = self.client.get("/feedback?submitted=1")
        self.assertIn(b"your feedback is saved", confirmation.data.lower())

        with self.app.app_context():
            feedback = query("SELECT * FROM feedback", one=True)
        self.assertEqual(feedback["user_id"], user["id"])
        self.assertEqual(feedback["lost_product_reaction"], "very_disappointed")
        self.assertTrue(feedback["created_at"])

    def test_first_real_user_is_admin_and_can_remove_chat_messages(self):
        user = self.signup()
        self.assertEqual(user["is_admin"], 1)

        self.client.post("/chat", data={"message": "A message to remove"}, follow_redirects=False)
        with self.app.app_context():
            message = query("SELECT id FROM messages WHERE topic_type = 'global'", one=True)

        response = self.client.post(f"/chat/{message['id']}/delete", follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            remaining = query("SELECT COUNT(*) AS n FROM messages WHERE topic_type = 'global'", one=True)
        self.assertEqual(remaining["n"], 0)

    def test_non_admin_cannot_remove_chat_messages(self):
        self.signup("admin@example.com", "Admin")
        self.logout()
        self.signup("member@example.com", "Member")

        self.client.post("/chat", data={"message": "Member message"}, follow_redirects=False)
        with self.app.app_context():
            message = query("SELECT id FROM messages WHERE topic_type = 'global'", one=True)

        response = self.client.post(f"/chat/{message['id']}/delete")
        self.assertEqual(response.status_code, 403)
        with self.app.app_context():
            still_there = query("SELECT id FROM messages WHERE id = ?", (message["id"],), one=True)
        self.assertIsNotNone(still_there)


if __name__ == "__main__":
    unittest.main()
