"""The hidden truth must be out of reach of everything that infers, serves or stores answers."""

import ast
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src/aether"
TRUTH = {"Scenario", "make_scenario", "simulate", "SimSensors"}
HOLDS_TRUTH = {"scenarios", "sensors", "evaluate", "sweep"}
SETTINGS = {"GRID", "LEAK_RANGE", "STRENGTH_RANGE", "T_END", "D"}  # public constants, not answers


def truth_imports(code: str) -> list[str]:
    """Imports that could give a module the answer. Only named public constants are let through."""
    found = []
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, ast.Import):
            found += [a.name for a in node.names if a.name.split(".")[0] == "aether"]
        elif isinstance(node, ast.ImportFrom):
            source = (node.module or "").split(".")[-1]
            names = {a.name for a in node.names}
            if source in HOLDS_TRUTH:
                found += sorted(names - SETTINGS)
            else:
                found += sorted(names & (TRUTH | HOLDS_TRUTH))
    return found


@pytest.mark.parametrize("module", ["finder", "solver", "service", "store", "ontology"])
def test_module_cannot_reach_the_truth(module):
    assert truth_imports((SRC / f"{module}.py").read_text()) == []


@pytest.mark.parametrize(
    "code",
    [
        "from aether.scenarios import GRID, make_scenario",
        "from aether.sensors import SimSensors",
        "from aether import scenarios",
        "import aether.scenarios",
        "from .scenarios import simulate",
    ],
)
def test_the_check_notices_a_leak(code):
    assert truth_imports(code)
