# db/queue.py
import sqlite3
import json
import os
from datetime import datetime

MAX_RETRIES = 3

class TaskQueue:
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = os.path.join(os.path.dirname(__file__), "queue.db")
        self.db_path = db_path
        self._init_db()

    def _conn(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self._conn() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    agent TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    retries INTEGER DEFAULT 0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def enqueue(self, agent: str, payload: dict):
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO tasks (agent, payload) VALUES (?, ?)",
                (agent, json.dumps(payload))
            )

    def dequeue(self, agent: str) -> dict | None:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT id, agent, payload, retries FROM tasks "
                "WHERE agent=? AND status='pending' "
                "ORDER BY id LIMIT 1",
                (agent,)
            ).fetchone()
            if not row:
                return None
            task_id, agent, payload, retries = row
            conn.execute("UPDATE tasks SET status='running' WHERE id=?", (task_id,))
        return {"id": task_id, "agent": agent,
                "payload": json.loads(payload), "retries": retries}

    def complete(self, task_id: int):
        with self._conn() as conn:
            conn.execute("UPDATE tasks SET status='done' WHERE id=?", (task_id,))

    def retry(self, task_id: int):
        with self._conn() as conn:
            row = conn.execute(
                "SELECT retries FROM tasks WHERE id=?", (task_id,)
            ).fetchone()
            if row is None:
                return
            retries = row[0] + 1
            if retries >= MAX_RETRIES:
                conn.execute("UPDATE tasks SET status='failed' WHERE id=?", (task_id,))
            else:
                conn.execute(
                    "UPDATE tasks SET status='pending', retries=? WHERE id=?",
                    (retries, task_id)
                )
