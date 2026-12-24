"""Stop hook: before Claude ends a turn, check that experiments are recorded in notebooks.

The rule is in CLAUDE.md, "Experiments". If something is missing, Claude is sent back once to fix
it or say why not. Standard library only, so any Python 3 can run it.
"""

from __future__ import annotations  # so older Pythons accept the type hints

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NEEDED = ["Question", "Short answer", "Design choices", "Limits"]  # what an outsider needs


def _section(text: str, title: str) -> list[str]:
    """Lines under one '## title' heading."""
    match = re.search(rf"^## {re.escape(title)}\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return match.group(1).splitlines() if match else []


def _new_lines(old: str, new: str, title: str, start: str) -> list[str]:
    """Entries in a section that were not there before. Matched on how they begin, so fixing the
    end of an old entry does not make it new."""
    before = {line[:60] for line in _section(old, title)}
    return [x for x in _section(new, title) if re.match(start, x) and x[:60] not in before]


def check_progress(old: str, new: str) -> list[str]:
    problems = []
    for row in _new_lines(old, new, "Decisions", r"\| \d{4}-\d\d-\d\d \|"):
        if not re.search(r"Evidence: *(none|.*notebooks/)", row):
            problems.append(
                f'PROGRESS.md decision "{row[15:75]}..." must end with "Evidence:" and a notebook '
                'link, or "Evidence: none" and why (for example, a judgement call).'
            )
    for entry in _new_lines(old, new, "Evidence so far", r"\*\*\d{4}-\d\d-\d\d"):
        if "notebooks/" not in entry:
            problems.append(f'PROGRESS.md evidence "{entry[2:62]}..." has no notebook link.')
    return problems


def check_notebook(name: str, notebook: dict, index: str) -> list[str]:
    problems = []
    cells = notebook["cells"]
    text = "".join("".join(c["source"]) for c in cells if c["cell_type"] == "markdown")
    code = [c for c in cells if c["cell_type"] == "code" and "".join(c["source"]).strip()]
    missing = [part for part in NEEDED if part.lower() not in text.lower()]
    if missing:
        problems.append(f"{name} is missing: {', '.join(missing)}.")
    if any(c.get("execution_count") is None for c in code):
        problems.append(f"{name} has code cells that were never run.")
    if any(o["output_type"] == "error" for c in code for o in c["outputs"]):
        problems.append(f"{name} has a cell that crashed.")
    if name not in index:
        problems.append(f"{name} has no row in notebooks/README.md.")
    return problems


def is_experiment(command: str) -> bool:
    """A run of our code that can produce a number. A guess from the text, so it can be wrong."""
    if re.search(r"(python\S*|\$\{?PY\}?\"?)\s+-m\s+aether\.\w+", command):
        return True
    imports_ours = re.search(r"(from|import)\s+aether", command)
    return bool(imports_ours and re.search(r"\s-\s*<<|\s-c\s", command))


def check_runs(entries: list[dict], newest_notebook: datetime | None) -> list[str]:
    """Experiments run since the user's last message, with no notebook saved after them."""
    last_run = None
    for entry in entries:
        if entry.get("type") == "user" and (entry.get("origin") or {}).get("kind") == "human":
            last_run = None  # a new turn starts
        if entry.get("type") != "assistant":
            continue
        for block in entry["message"].get("content", []):
            if isinstance(block, dict) and block.get("name") == "Bash":
                if is_experiment(block["input"].get("command", "")):
                    last_run = entry["timestamp"]
    if last_run is None:
        return []
    ran_at = datetime.fromisoformat(last_run.replace("Z", "+00:00"))
    if newest_notebook and newest_notebook > ran_at:
        return []
    return ["Our code was run this turn, but no notebook was saved after it."]


def main() -> None:
    payload = json.load(sys.stdin)
    if payload.get("stop_hook_active"):
        return  # already sent back once; never loop

    folder = ROOT / "notebooks"
    notebooks = sorted(folder.glob("*.ipynb"))
    index_file = folder / "README.md"
    index = index_file.read_text() if index_file.exists() else ""

    git = ["git", "-C", str(ROOT), "show", "HEAD:docs/PROGRESS.md"]
    old = subprocess.run(git, capture_output=True, text=True).stdout
    problems = check_progress(old, (ROOT / "docs" / "PROGRESS.md").read_text())

    sources = {n.name: n.read_text() for n in notebooks}
    for name, source in sources.items():
        problems += check_notebook(name, json.loads(source), index)
    for result in sorted((folder / "results").glob("*")):
        if not any(result.name in source for source in sources.values()):
            problems.append(f"notebooks/results/{result.name} is not used by any notebook.")

    transcript = Path(payload.get("transcript_path") or "")
    if transcript.is_file():
        entries = [json.loads(x) for x in transcript.read_text().splitlines() if x.strip()]
        times = [datetime.fromtimestamp(n.stat().st_mtime, timezone.utc) for n in notebooks]  # noqa: UP017 (older Pythons)
        problems += check_runs(entries, max(times, default=None))

    if problems:
        reason = (
            "Experiment records are incomplete (CLAUDE.md, Experiments):\n- "
            + "\n- ".join(problems)
            + "\nFix these now. If a run was not an experiment or is still going, say so in one "
            "line and finish."
        )
        print(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    main()
