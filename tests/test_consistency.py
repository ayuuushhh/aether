"""Check that code, documents, diagrams and quoted results agree with each other.

The rules are in CLAUDE.md, "Consistency". test_brand.py covers colours and pictures,
test_docs.py covers maths and links.
"""

import csv
import re
import subprocess
import sys

import pytest
from test_docs import CODE, DOCS, FENCE, ROOT, prose

ENGINEERING = [
    ROOT / "docs" / f"{name}.md" for name in ("ARCHITECTURE", "PRODUCT", "EVALUATION", "LLM_LAYER")
]
OUTWARD = [ROOT / "README.md", *ENGINEERING]
AMERICAN = re.compile(
    r"\b(colors?|gray|behaviors?|cent(?:er|ers|ered)|neighbors?|model(?:ing|ed)|label(?:ing|ed)"
    r"|(?:local|normal|optim|discret|initial|visual|summar|standard|general|minim|maxim|organ|quant)"
    r"iz(?:e|es|ed|er|ing|ation))\b",
    re.I,
)
HYPE = re.compile(
    r"\b(revolutionary|cutting-edge|seamless\w*|unlock\w*|AI-powered|game-changing)\b", re.I
)
each_engineering = pytest.mark.parametrize("path", ENGINEERING, ids=lambda p: p.stem)


@pytest.mark.parametrize("command", [("check",), ("format", "--check")], ids=lambda c: c[0])
def test_code_follows_one_style(command):
    places = ["src", "scripts", "tests", "notebooks", ".claude/hooks"]
    done = subprocess.run(
        [sys.executable, "-m", "ruff", *command, *places], cwd=ROOT, capture_output=True, text=True
    )
    assert done.returncode == 0, done.stdout + done.stderr


@pytest.mark.parametrize("path", DOCS, ids=lambda p: str(p.relative_to(ROOT)))
def test_british_spelling(path):
    words = re.sub(r"<[^>]+>", "", prose(path))  # HTML has its own spelling of colour
    assert not AMERICAN.findall(words)


@pytest.mark.parametrize("path", OUTWARD, ids=lambda p: p.stem)
def test_no_advertising_words(path):
    assert not HYPE.findall(prose(path))


@each_engineering
def test_engineering_documents_share_one_structure(path):
    text = FENCE.sub("", path.read_text())
    for field in ("Scope", "Status", "Related"):
        assert f"| **{field}** |" in text.split("\n## ")[0], f"status block lacks {field}"
    sections = re.findall(r"^## (.+)$", text, re.M)
    assert [s.split(".")[0] for s in sections] == [str(k + 1) for k in range(len(sections))]
    figures = re.findall(r"^\*\*Figure (\d+)\.\*\*", text, re.M)
    assert figures == [str(k + 1) for k in range(text.count("<picture>"))]


@pytest.mark.parametrize("path", OUTWARD, ids=lambda p: p.stem)
def test_files_and_tests_named_in_documents_exist(path):
    files = {f.name for d in ("src", "scripts", "tests") for f in (ROOT / d).rglob("*.py")}
    tests = "".join(f.read_text() for f in (ROOT / "tests").glob("*.py"))
    for name in (c.strip("`") for c in CODE.findall(FENCE.sub("", path.read_text()))):
        if re.fullmatch(r"[\w/]+\.py", name):
            assert name.split("/")[-1] in files, name
        if re.fullmatch(r"test_\w+", name):
            assert f"def {name}(" in tests, name


@pytest.fixture(scope="module")
def results() -> dict[int, tuple[str, str]]:
    """Readings -> (share of sources localised, coverage), as whole percentages."""
    rows: dict[int, list[dict[str, str]]] = {}
    with open(ROOT / "notebooks/results/02-300-sites.csv") as file:
        for row in csv.DictReader(file):
            rows.setdefault(int(row["readings"]), []).append(row)
    return {
        n: (
            f"{100 * sum(float(r['error']) <= 0.05 for r in rs) / len(rs):.0f}%",
            f"{50 * sum(int(r['x_covered']) + int(r['y_covered']) for r in rs) / len(rs):.0f}%",
        )
        for n, rs in rows.items()
    }


def test_quoted_results_match_the_saved_data(results):
    found, held = ({n: pair[k] for n, pair in results.items()} for k in (0, 1))
    quotes = {
        "README.md": [
            f"from {found[9]} at 9 readings to {found[25]} at 25 and {found[49]} at 49",
            f"from {held[9]} at 9 readings to {held[49]} at 49",
        ],
        "docs/ARCHITECTURE.md": [f"falls to {held[49]} at 49 readings"],
        "docs/PRODUCT.md": [f"{held[49]} to {held[9]}"],
        "docs/EVALUATION.md": [f"$R(20)$ is {found[20]}"],
    }
    for name, sentences in quotes.items():
        for sentence in sentences:
            assert sentence in (ROOT / name).read_text(), f"{name} should say: {sentence}"
    # "about 36 to 42 readings" to localise 80%
    assert float(found[36][:-1]) < 80 <= float(found[42][:-1])
