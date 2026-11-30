"""Tests rapides de l'API Flask (exécutables avec `python -m unittest discover -s tests`)."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app as app_module


class TaskApiTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        app_module.DB_PATH = os.path.join(self.temp_dir.name, "tasks.db")
        app_module.init_db()
        self.client = app_module.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_create_list_update_delete(self):
        response = self.client.post(
            "/api/tasks",
            json={
                "title": "Écrire les tests",
                "description": "Vérifier l'API",
                "priority": "high",
                "due_date": "2026-12-31",
            },
        )
        self.assertEqual(response.status_code, 201)
        task = response.get_json()
        self.assertEqual(task["title"], "Écrire les tests")
        self.assertFalse(task["completed"])
        task_id = task["id"]

        listing = self.client.get("/api/tasks").get_json()
        self.assertEqual(listing["stats"]["total"], 1)
        self.assertEqual(listing["stats"]["active"], 1)
        self.assertEqual(len(listing["tasks"]), 1)

        updated = self.client.put(
            f"/api/tasks/{task_id}", json={"completed": True}
        ).get_json()
        self.assertTrue(updated["completed"])

        filtered = self.client.get("/api/tasks?filter=completed").get_json()
        self.assertEqual(len(filtered["tasks"]), 1)
        self.assertEqual(filtered["stats"]["completed"], 1)

        search = self.client.get("/api/tasks?q=tests").get_json()
        self.assertEqual(len(search["tasks"]), 1)
        self.assertEqual(self.client.get("/api/tasks?q=introuvable").get_json()["tasks"], [])

        deleted = self.client.delete(f"/api/tasks/{task_id}")
        self.assertEqual(deleted.status_code, 200)
        self.assertEqual(self.client.get("/api/tasks").get_json()["stats"]["total"], 0)
        self.assertEqual(
            self.client.put(f"/api/tasks/{task_id}", json={"title": "Introuvable"}).status_code,
            404,
        )

    def test_validation(self):
        self.assertEqual(self.client.post("/api/tasks", json={}).status_code, 400)
        self.assertEqual(
            self.client.post("/api/tasks", json={"title": "Ok", "priority": "urgent"}).status_code,
            400,
        )
        self.assertEqual(
            self.client.post("/api/tasks", json={"title": "Ok", "due_date": "31/12/2026"}).status_code,
            400,
        )


if __name__ == "__main__":
    unittest.main()
