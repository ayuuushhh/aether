"""Move data/aether.db from the first layout (one row of JSON per answer) to separate, linked rows.

Run once: python scripts/upgrade_db.py. The old file is kept as data/aether-v0.db.
"""

import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from aether.service import DB_PATH
from aether.store import Store


def upgrade(path: Path) -> int:
    """Convert the file in place and return how many investigations it held."""
    backup, new = path.with_name(f"{path.stem}-v0.db"), path.with_name(f"{path.stem}-new.db")
    if backup.exists() or new.exists():
        raise SystemExit(f"{backup} or {new} already exists. Move it away first.")
    with closing(sqlite3.connect(path)) as db:
        old = db.execute(
            "SELECT id, created_at, asked, answered FROM investigations ORDER BY id"
        ).fetchall()

    store = Store(new)
    for num, created_at, asked, answered in old:
        asked, answered = json.loads(asked), json.loads(answered)
        used = [i for i, r in enumerate(asked["readings"]) if r["gas"] is not None]
        saved = store.save(asked, answered, used)
        with closing(sqlite3.connect(new)) as db, db:
            db.execute(
                "UPDATE investigations SET created_at = ? WHERE num = ?", (created_at, saved["id"])
            )
        expected = {"id": num, "created_at": created_at, **asked, **answered}
        if store.load(num) != expected:
            raise SystemExit(f"Investigation {num} changed on the way; {path} is untouched.")

    path.rename(backup)
    new.rename(path)
    return len(old)


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else DB_PATH
    print(f"Converted {upgrade(target)} investigation(s) in {target}")
