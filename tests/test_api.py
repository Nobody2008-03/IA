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


    def test_titre_vide_ou_espaces_refuse(self):
        """Un titre absent, vide ou composé d'espaces doit être refusé (400)."""
        for payload in ({"title": ""}, {"title": "   "}, {"title": None}, {"title": 42}):
            with self.subTest(payload=payload):
                response = self.client.post("/api/tasks", json=payload)
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.get_json())

    def test_titre_et_description_trop_longs(self):
        too_long_title = self.client.post("/api/tasks", json={"title": "a" * 201})
        self.assertEqual(too_long_title.status_code, 400)
        too_long_desc = self.client.post(
            "/api/tasks", json={"title": "Ok", "description": "d" * 1001}
        )
        self.assertEqual(too_long_desc.status_code, 400)

    def test_corps_invalide(self):
        """Un corps qui n'est pas un objet JSON doit renvoyer une erreur claire."""
        response = self.client.post(
            "/api/tasks", data="pas du json", content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())

    def test_caracteres_speciaux_conserves(self):
        """Accents, HTML et guillemets sont stockés tels quels (l'échappement se fait au rendu)."""
        titre = "<script>alert('x')</script> é \"à\" ; DROP TABLE tasks;--"
        created = self.client.post("/api/tasks", json={"title": titre})
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.get_json()["title"], titre)
        # La table existe toujours : pas d'injection SQL
        self.assertEqual(self.client.get("/api/tasks").get_json()["stats"]["total"], 1)

    def test_tache_inexistante(self):
        self.assertEqual(self.client.put("/api/tasks/999", json={"title": "X"}).status_code, 404)
        self.assertEqual(self.client.patch("/api/tasks/999", json={"completed": True}).status_code, 404)
        self.assertEqual(self.client.delete("/api/tasks/999").status_code, 404)

    def test_patch_partiel_et_completed_invalide(self):
        task = self.client.post("/api/tasks", json={"title": "Base", "priority": "low"}).get_json()
        patched = self.client.patch(f"/api/tasks/{task['id']}", json={"completed": True})
        self.assertEqual(patched.status_code, 200)
        data = patched.get_json()
        self.assertTrue(data["completed"])
        # Les autres champs ne sont pas modifiés par un PATCH partiel
        self.assertEqual(data["title"], "Base")
        self.assertEqual(data["priority"], "low")

        bad = self.client.patch(f"/api/tasks/{task['id']}", json={"completed": "oui"})
        self.assertEqual(bad.status_code, 400)
        empty = self.client.patch(f"/api/tasks/{task['id']}", json={})
        self.assertEqual(empty.status_code, 400)

    def test_filtres(self):
        a = self.client.post("/api/tasks", json={"title": "À faire"}).get_json()
        b = self.client.post("/api/tasks", json={"title": "Terminée"}).get_json()
        self.client.put(f"/api/tasks/{b['id']}", json={"completed": True})

        active = self.client.get("/api/tasks?filter=active").get_json()["tasks"]
        done = self.client.get("/api/tasks?filter=completed").get_json()["tasks"]
        every = self.client.get("/api/tasks?filter=all").get_json()["tasks"]
        self.assertEqual([t["id"] for t in active], [a["id"]])
        self.assertEqual([t["id"] for t in done], [b["id"]])
        self.assertEqual(len(every), 2)


if __name__ == "__main__":
    unittest.main()
