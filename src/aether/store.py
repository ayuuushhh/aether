"""Saved investigations: one SQLite file, one row each. Never holds hidden truth."""

import json
import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path


class Store:
    def __init__(self, path: Path) -> None:
        self._path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db, db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS investigations ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, asked TEXT, answered TEXT)"
            )

    def _connect(self) -> sqlite3.Connection:
        # one connection per call: SQLite connections can't be shared between threads
        return sqlite3.connect(self._path)

    def save(self, asked: dict, answered: dict) -> dict:
        """Save what was asked and answered together, and return the full record."""
        now = datetime.now(UTC).isoformat(timespec="seconds")
        with closing(self._connect()) as db, db:
            row = db.execute(
                "INSERT INTO investigations (created_at, asked, answered) VALUES (?, ?, ?)",
                (now, json.dumps(asked), json.dumps(answered)),
            )
            return {"id": row.lastrowid, "created_at": now, **asked, **answered}

    def load(self, investigation_id: int) -> dict | None:
        with closing(self._connect()) as db:
            row = db.execute(
                "SELECT created_at, asked, answered FROM investigations WHERE id = ?",
                (investigation_id,),
            ).fetchone()
        if row is None:
            return None
        created_at, asked, answered = row
        return {
            "id": investigation_id,
            "created_at": created_at,
            **json.loads(asked),
            **json.loads(answered),
        }
