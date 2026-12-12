import tempfile
import unittest
from pathlib import Path

from app import create_app


class TaskTrackerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database_path = str(Path(self.temp_dir.name) / "test.sqlite3")
        self.app = create_app({"TESTING": True, "DATABASE": database_path, "SECRET_KEY": "test-only-key"})
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def token(self):
        self.client.get("/login")
        with self.client.session_transaction() as session:
            return session["csrf_token"]

    def register(self, username):
        return self.client.post(
            "/register",
            data={"username": username, "password": "password123", "csrf_token": self.token()},
            follow_redirects=True,
        )

    def login(self, username):
        return self.client.post(
            "/login",
            data={"username": username, "password": "password123", "csrf_token": self.token()},
            follow_redirects=True,
        )

    def test_registration_login_crud_and_logout(self):
        self.assertEqual(self.client.get("/").status_code, 302)
        self.assertIn(b"Account created", self.register("alice").data)
        self.assertIn(b"My tasks", self.login("alice").data)

        response = self.client.post(
            "/tasks",
            data={"title": "Prepare interview", "description": "Explain CRUD", "csrf_token": self.token()},
            follow_redirects=True,
        )
        self.assertIn(b"Prepare interview", response.data)

        response = self.client.post(
            "/tasks/1/edit",
            data={"title": "Practice interview", "description": "Explain sessions", "is_done": "on", "csrf_token": self.token()},
            follow_redirects=True,
        )
        self.assertIn(b"Practice interview", response.data)
        self.assertIn(b"Done", response.data)

        response = self.client.post(
            "/tasks/1/delete", data={"csrf_token": self.token()}, follow_redirects=True
        )
        self.assertNotIn(b"Practice interview", response.data)

        self.client.post("/logout", data={"csrf_token": self.token()})
        self.assertEqual(self.client.get("/").status_code, 302)

    def test_user_cannot_read_or_change_another_users_task(self):
        self.register("alice")
        self.login("alice")
        self.client.post("/tasks", data={"title": "Alice private task", "csrf_token": self.token()})
        self.client.post("/logout", data={"csrf_token": self.token()})

        self.register("bob")
        response = self.login("bob")
        self.assertNotIn(b"Alice private task", response.data)
        self.assertEqual(self.client.get("/tasks/1/edit").status_code, 404)
        self.assertEqual(
            self.client.post("/tasks/1/delete", data={"csrf_token": self.token()}).status_code,
            404,
        )

    def test_post_requires_csrf_token(self):
        self.register("alice")
        self.login("alice")
        self.assertEqual(self.client.post("/tasks", data={"title": "No token"}).status_code, 400)


if __name__ == "__main__":
    unittest.main()
