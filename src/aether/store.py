"""Saved investigations and the links between their parts, in one SQLite file.

Values sit in one table per kind of thing. Who belongs to what, and which readings an estimate
used, sits in `links`. Never holds hidden truth.
"""

import json
import sqlite3
from collections.abc import Iterable
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from aether.ontology import VERSION, check_link

# `num` counts up by itself; `id` is worked out from it ("reading:3") so links can name any row
SCHEMA = """
CREATE TABLE IF NOT EXISTS investigations (
    num INTEGER PRIMARY KEY, id TEXT AS ('investigation:' || num),
    created_at TEXT, ontology_version INTEGER, wind_speed REAL, wind_direction REAL);
CREATE TABLE IF NOT EXISTS readings (
    num INTEGER PRIMARY KEY, id TEXT AS ('reading:' || num), x REAL, y REAL, gas REAL);
CREATE TABLE IF NOT EXISTS estimates (
    num INTEGER PRIMARY KEY, id TEXT AS ('estimate:' || num), x REAL, y REAL, strength REAL,
    spread_x REAL, spread_y REAL, x_low REAL, x_high REAL, y_low REAL, y_high REAL, warnings TEXT);
CREATE TABLE IF NOT EXISTS models (name TEXT PRIMARY KEY, id TEXT AS ('model:' || name));
CREATE TABLE IF NOT EXISTS links (
    from_id TEXT, link TEXT, to_id TEXT, PRIMARY KEY (from_id, link, to_id));
CREATE INDEX IF NOT EXISTS links_by_target ON links (to_id, link);
"""


def _link(db: sqlite3.Connection, from_id: str, link: str, to_id: str) -> None:
    check_link(from_id, link, to_id)
    db.execute("INSERT INTO links VALUES (?, ?, ?)", (from_id, link, to_id))


class Store:
    def __init__(self, path: Path) -> None:
        self._path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db:
            columns = [row["name"] for row in db.execute("PRAGMA table_info(investigations)")]
            if "asked" in columns:
                raise RuntimeError(f"{path} has the old layout. Run: python scripts/upgrade_db.py")
            db.executescript(SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        # one connection per call: SQLite connections can't be shared between threads
        db = sqlite3.connect(self._path)
        db.row_factory = sqlite3.Row  # columns by name
        return db

    def save(self, asked: dict, answered: dict, used: Iterable[int]) -> dict:
        """Save one investigation with its links, all or nothing, and return the full record.

        Args:
            asked: the wind and the readings.
            answered: the model name, its estimate and any warnings.
            used: positions in asked["readings"] of the readings the estimate is based on.
        """
        now = datetime.now(UTC).isoformat(timespec="seconds")
        wind, estimate = asked["wind"], answered["estimate"]
        with closing(self._connect()) as db, db:
            num = db.execute(
                "INSERT INTO investigations (created_at, ontology_version, wind_speed,"
                " wind_direction) VALUES (?, ?, ?, ?)",
                (now, VERSION, wind["speed"], wind["direction"]),
            ).lastrowid
            investigation = f"investigation:{num}"

            readings = []
            for r in asked["readings"]:
                row = db.execute(
                    "INSERT INTO readings (x, y, gas) VALUES (?, ?, ?)", (r["x"], r["y"], r["gas"])
                )
                readings.append(f"reading:{row.lastrowid}")
                _link(db, readings[-1], "part_of", investigation)

            row = db.execute(
                "INSERT INTO estimates (x, y, strength, spread_x, spread_y, x_low, x_high,"
                " y_low, y_high, warnings) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    *(estimate[k] for k in ("x", "y", "strength", "spread_x", "spread_y")),
                    *estimate["x_range"],
                    *estimate["y_range"],
                    json.dumps(answered["warnings"]),
                ),
            )
            estimate_id = f"estimate:{row.lastrowid}"
            _link(db, estimate_id, "part_of", investigation)
            for i in used:
                _link(db, estimate_id, "uses", readings[i])

            db.execute("INSERT OR IGNORE INTO models (name) VALUES (?)", (answered["model"],))
            _link(db, estimate_id, "made_by", f"model:{answered['model']}")
        return {"id": num, "created_at": now, **asked, **answered}

    def load(self, num: int) -> dict | None:
        """The full record, in the same form `save` returned it."""
        with closing(self._connect()) as db:
            asked = db.execute("SELECT * FROM investigations WHERE num = ?", (num,)).fetchone()
            if asked is None:
                return None
            readings = db.execute(
                "SELECT x, y, gas FROM links JOIN readings ON readings.id = links.from_id"
                " WHERE links.to_id = ? AND links.link = 'part_of' ORDER BY readings.num",
                (asked["id"],),
            ).fetchall()
            e, model = self._estimate(db, asked["id"])
        return {
            "id": num,
            "created_at": asked["created_at"],
            "wind": {"speed": asked["wind_speed"], "direction": asked["wind_direction"]},
            "readings": [dict(r) for r in readings],
            "model": model,
            "estimate": {
                **{k: e[k] for k in ("x", "y", "strength", "spread_x", "spread_y")},
                "x_range": [e["x_low"], e["x_high"]],
                "y_range": [e["y_low"], e["y_high"]],
            },
            "warnings": json.loads(e["warnings"]),
        }

    def evidence(self, num: int) -> dict | None:
        """What the answer is based on: follow `uses` to its readings and `made_by` to its model."""
        with closing(self._connect()) as db:
            asked = db.execute("SELECT id FROM investigations WHERE num = ?", (num,)).fetchone()
            if asked is None:
                return None
            e, model = self._estimate(db, asked["id"])
            readings = db.execute(
                "SELECT id, x, y, gas FROM links JOIN readings ON readings.id = links.to_id"
                " WHERE links.from_id = ? AND links.link = 'uses' ORDER BY readings.num",
                (e["id"],),
            ).fetchall()
        return {"estimate": e["id"], "model": model, "readings": [dict(r) for r in readings]}

    @staticmethod
    def _estimate(db: sqlite3.Connection, investigation: str) -> tuple[sqlite3.Row, str]:
        """The investigation's estimate and the name of the model that made it."""
        e = db.execute(
            "SELECT estimates.* FROM links JOIN estimates ON estimates.id = links.from_id"
            " WHERE links.to_id = ? AND links.link = 'part_of'",
            (investigation,),
        ).fetchone()
        model = db.execute(
            "SELECT name FROM links JOIN models ON models.id = links.to_id"
            " WHERE links.from_id = ? AND links.link = 'made_by'",
            (e["id"],),
        ).fetchone()
        return e, model["name"]
