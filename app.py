"""Serveur Flask et API REST pour l'application de gestion de tâches."""

from __future__ import annotations

import os
import sqlite3
from datetime import datetime

from flask import Flask, g, jsonify, render_template, request

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "tasks.db")
PRIORITIES = ("low", "medium", "high")


def get_db() -> sqlite3.Connection:
    """Ouvre une connexion SQLite par requête (stockée dans le contexte Flask)."""
    if "db" not in g:
        connection = sqlite3.connect(DB_PATH)
        connection.row_factory = sqlite3.Row
        g.db = connection
    return g.db


@app.teardown_appcontext
def close_db(_error=None) -> None:
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db() -> None:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT    NOT NULL,
            description TEXT    NOT NULL DEFAULT '',
            completed   INTEGER NOT NULL DEFAULT 0 CHECK (completed IN (0, 1)),
            priority    TEXT    NOT NULL DEFAULT 'medium'
                        CHECK (priority IN ('low', 'medium', 'high')),
            due_date    TEXT,
            created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        )
        """
    )
    connection.commit()
    connection.close()


def task_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": bool(row["completed"]),
        "priority": row["priority"],
        "due_date": row["due_date"],
        "created_at": row["created_at"],
    }


def error_response(message: str, status: int = 400):
    return jsonify({"error": message}), status


def validate_task(data, partial: bool = False):
    """Valide un payload JSON et renvoie (valeurs, erreur)."""
    if not isinstance(data, dict):
        return None, "Le corps de la requête doit être un objet JSON."

    values = {}

    if not partial or "title" in data:
        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            return None, "Le titre est obligatoire."
        title = title.strip()
        if len(title) > 200:
            return None, "Le titre ne doit pas dépasser 200 caractères."
        values["title"] = title

    if not partial or "description" in data:
        description = data.get("description") or ""
        if not isinstance(description, str):
            return None, "La description doit être une chaîne de caractères."
        if len(description) > 1000:
            return None, "La description ne doit pas dépasser 1000 caractères."
        values["description"] = description.strip()

    if not partial or "priority" in data:
        priority = data.get("priority", "medium")
        if priority not in PRIORITIES:
            return None, "La priorité doit être 'low', 'medium' ou 'high'."
        values["priority"] = priority

    if not partial or "due_date" in data:
        due_date = data.get("due_date") or None
        if due_date:
            if not isinstance(due_date, str):
                return None, "La date d'échéance est invalide."
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                return None, "La date d'échéance doit être au format AAAA-MM-JJ."
        values["due_date"] = due_date

    if partial and "completed" in data:
        completed = data["completed"]
        if not isinstance(completed, bool):
            return None, "Le champ 'completed' doit être un booléen."
        values["completed"] = int(completed)

    return values, None


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/tasks")
def list_tasks():
    filter_name = request.args.get("filter", "all")
    query = request.args.get("q", "").strip()

    clauses, params = [], []
    if filter_name == "active":
        clauses.append("completed = 0")
    elif filter_name == "completed":
        clauses.append("completed = 1")

    if query:
        clauses.append("(title LIKE ? OR description LIKE ?)")
        params.extend([f"%{query}%", f"%{query}%"])

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    db = get_db()
    rows = db.execute(
        f"""
        SELECT * FROM tasks {where}
        ORDER BY completed ASC,
                 CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END ASC,
                 COALESCE(due_date, '9999-12-31') ASC,
                 id DESC
        """,
        params,
    ).fetchall()

    counts = db.execute(
        """
        SELECT COUNT(*) AS total, COALESCE(SUM(completed), 0) AS completed
        FROM tasks
        """
    ).fetchone()

    return jsonify(
        {
            "tasks": [task_to_dict(row) for row in rows],
            "stats": {
                "total": counts["total"],
                "completed": counts["completed"],
                "active": counts["total"] - counts["completed"],
            },
        }
    )


@app.post("/api/tasks")
def create_task():
    values, error = validate_task(request.get_json(silent=True))
    if error:
        return error_response(error)

    db = get_db()
    columns = ", ".join(values)
    placeholders = ", ".join("?" for _ in values)
    cursor = db.execute(
        f"INSERT INTO tasks ({columns}) VALUES ({placeholders})",
        tuple(values.values()),
    )
    db.commit()
    row = db.execute("SELECT * FROM tasks WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return jsonify(task_to_dict(row)), 201


@app.route("/api/tasks/<int:task_id>", methods=["PUT", "PATCH"])
def update_task(task_id: int):
    db = get_db()
    if db.execute("SELECT 1 FROM tasks WHERE id = ?", (task_id,)).fetchone() is None:
        return error_response("Tâche introuvable.", 404)

    values, error = validate_task(request.get_json(silent=True), partial=True)
    if error:
        return error_response(error)
    if not values:
        return error_response("Aucune donnée à mettre à jour.")

    assignments = ", ".join(f"{column} = ?" for column in values)
    db.execute(
        f"UPDATE tasks SET {assignments} WHERE id = ?",
        (*values.values(), task_id),
    )
    db.commit()
    row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return jsonify(task_to_dict(row))


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id: int):
    db = get_db()
    cursor = db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    if cursor.rowcount == 0:
        return error_response("Tâche introuvable.", 404)
    db.commit()
    return jsonify({"deleted": task_id, "success": True})


init_db()


if __name__ == "__main__":
    app.run(debug=True)
