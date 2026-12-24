"""Check that documents follow the maths rules in docs/BRAND.md and that every link works."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DOCS = [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md"))]
PAGES = sorted((ROOT / "docs/journal").glob("[01]*.md"))
FENCE = re.compile(r"^```(\w*)\n(.*?)^```", re.M | re.S)
CODE = re.compile(r"`[^`\n]+`")
each_doc = pytest.mark.parametrize("path", DOCS, ids=lambda p: str(p.relative_to(ROOT)))


def prose(path: Path) -> str:
    """The page without its code."""
    return CODE.sub("", FENCE.sub("", path.read_text()))


def anchors(path: Path) -> set[str]:
    """The anchors GitHub gives a page's headings."""
    headings = re.findall(r"^#+ (.+)$", FENCE.sub("", path.read_text()), re.M)
    return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in headings}


@each_doc
def test_display_maths_uses_what_github_can_show(path):
    for kind, body in FENCE.findall(path.read_text()):
        if kind == "math":
            assert body.startswith("\\LARGE\n"), body
            assert not re.search(r"\\left|\\right|\\mathbf|\\dfrac|\\tfrac", body), body


@each_doc
def test_inline_maths_survives_github(path):
    text = prose(path)
    assert "$$" not in text, "use a math block"
    assert text.count("$") % 2 == 0, "an inline equation is not closed"
    for maths in re.findall(r"\$([^$\n]+)\$", text):
        assert not re.search(r"\\[^A-Za-z]|\\mathbf", maths), f"GitHub would break {maths}"


@each_doc
def test_links_and_pictures_exist(path):
    text = prose(path)
    links = re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'(?:src|srcset)="([^"]+)"', text)
    for link in links:
        if link.startswith("http"):
            continue
        target, _, anchor = link.partition("#")
        file = (path.parent / target).resolve() if target else path
        assert file.exists(), link
        if anchor and file.suffix == ".md":
            assert anchor in anchors(file), link


@pytest.mark.parametrize("path", PAGES, ids=lambda p: p.stem)
def test_journal_keeps_maths_out_of_code_ticks(path):
    for code in CODE.findall(FENCE.sub("", path.read_text())):
        assert not re.search(r"[∂∇Δ√²×÷−·≈≤σ]", code), code
