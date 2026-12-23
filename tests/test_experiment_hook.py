"""Tests for the Stop hook that checks experiments are recorded, written before the code."""

import importlib.util
from datetime import UTC, datetime
from pathlib import Path

HOOK = Path(__file__).parents[1] / ".claude" / "hooks" / "check_experiments.py"
spec = importlib.util.spec_from_file_location("check_experiments", HOOK)
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)

PROGRESS = """## Decisions

| Date | Decision |
|---|---|
| 2026-12-21 | An old decision |
{decision}
## Evidence so far

{evidence}
## Session log

| 2026-12-22 | 3 | Built things | More |
"""
OLD = PROGRESS.format(decision="", evidence="")


def _notebook(
    text="**Question.** **Short answer.** ## Design choices ## Limits", count=1, outputs=()
):
    code = {"cell_type": "code", "source": ["x = 1"], "execution_count": count}
    return {
        "cells": [
            {"cell_type": "markdown", "source": [text]},
            {**code, "outputs": list(outputs)},
        ]
    }


def _human(time):
    return {"type": "user", "timestamp": time, "origin": {"kind": "human"}, "message": {}}


def _bash(command, time):
    use = {"type": "tool_use", "name": "Bash", "input": {"command": command}}
    return {"type": "assistant", "timestamp": time, "message": {"content": [use]}}


def test_new_decision_must_say_what_it_rests_on():
    bare = PROGRESS.format(decision="| 2026-12-22 | Use 576 spots |\n", evidence="")
    linked = bare.replace("spots", "spots. Evidence: [01](../notebooks/01-a.ipynb)")
    judged = bare.replace("spots", "spots. Evidence: none, a judgement call")
    assert len(hook.check_progress(OLD, bare)) == 1
    assert hook.check_progress(OLD, linked) == []
    assert hook.check_progress(OLD, judged) == []
    assert hook.check_progress(bare, bare) == []  # old rows are left alone


def test_new_evidence_must_link_a_notebook():
    bare = PROGRESS.format(decision="", evidence="**2026-12-22, speed.** 5 s.\n")
    linked = bare.replace("speed", "speed ([01](../notebooks/01-a.ipynb))")
    assert len(hook.check_progress(OLD, bare)) == 1
    assert hook.check_progress(OLD, linked) == []


def test_notebook_must_be_run_complete_and_listed():
    index = "| [01](01-a.ipynb) |"
    assert hook.check_notebook("01-a.ipynb", _notebook(), index) == []
    assert len(hook.check_notebook("01-a.ipynb", _notebook(), "")) == 1
    assert len(hook.check_notebook("01-a.ipynb", _notebook(count=None), index)) == 1
    assert len(hook.check_notebook("01-a.ipynb", _notebook(text="**Question.**"), index)) == 1
    crashed = _notebook(outputs=[{"output_type": "error"}])
    assert len(hook.check_notebook("01-a.ipynb", crashed, index)) == 1


def test_experiment_run_this_turn_needs_a_newer_notebook():
    run = _bash("python -m aether.evaluate --scenarios 5", "2026-12-22T10:05:00.000Z")
    turn = [_human("2026-12-22T10:00:00.000Z"), run]
    before = datetime(2026, 12, 22, 10, 1, tzinfo=UTC)
    after = datetime(2026, 12, 22, 10, 9, tzinfo=UTC)
    assert len(hook.check_runs(turn, before)) == 1
    assert hook.check_runs(turn, after) == []
    later = [*turn, _human("2026-12-22T11:00:00.000Z")]
    assert hook.check_runs(later, before) == []  # only the current turn counts


def test_which_commands_count_as_experiments():
    assert hook.is_experiment("$PY -m aether.evaluate --scenarios 3")
    assert hook.is_experiment("python - <<'E'\nfrom aether.solver import run\nE")
    assert not hook.is_experiment("python -m pytest -q")
    assert not hook.is_experiment("cat > src/aether/x.py <<'E'\nfrom aether.solver import run\nE")
    assert not hook.is_experiment("grep -rn 'aether.evaluate' docs")
