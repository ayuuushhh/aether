"""Check that README pictures follow docs/BRAND.md and match the code that draws them."""

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import brand  # noqa: E402
import make_architecture  # noqa: E402
import make_blueprints  # noqa: E402
import make_results  # noqa: E402

PICTURES = sorted(brand.OUT.glob("*.svg"))
THEMED = [(p, t) for p in PICTURES for t in brand.THEMES]
GRADIENT = {"#E0301E", "#FF6A2B", "#FFC23A", "#FFA01F"}


def allowed(theme: str) -> set[str]:
    ramp = {brand.heat(i / 5000, theme) for i in range(5001)}
    return set(brand.THEMES[theme].values()) | ramp | GRADIENT | {brand.INK}


def part(path: Path, theme: str) -> str:
    """The light or the dark drawing inside a picture."""
    light, _, dark = path.read_text().partition('<g class="dark">')
    return {"light": light, "dark": dark}[theme]


@pytest.mark.parametrize(("path", "theme"), THEMED, ids=lambda v: getattr(v, "stem", v))
def test_picture_uses_only_brand_colours_and_fonts(path, theme):
    svg = part(path, theme)
    colours = {c.upper() for c in re.findall(r"#[0-9A-Fa-f]{6}\b", svg)}
    assert colours <= {c.upper() for c in allowed(theme)}
    assert set(re.findall(r'font-family="([^"]+)"', svg)) <= {brand.SANS}
    assert all(int(s) >= 15 for s in re.findall(r'font-size="(\d+)"', svg))
    assert f'width="{brand.W}"' in path.read_text().partition("\n")[0]


@pytest.mark.parametrize("path", PICTURES, ids=lambda p: p.stem)
def test_every_picture_follows_the_page_theme(path):
    svg = path.read_text()
    assert svg.count('<g class="light">') == svg.count('<g class="dark">') == 1
    assert "@media (prefers-color-scheme:dark){.light{display:none}.dark{display:inline}}" in svg
    ids = re.findall(r'\bid="([^"]+)"', svg)
    assert len(ids) == len(set(ids)), "light and dark must not share an id"
    assert set(re.findall(r"url\(#([^)]+)\)", svg)) <= set(ids)


PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md"))]


@pytest.mark.parametrize("path", PAGES, ids=lambda p: p.stem)
def test_pages_leave_the_theme_to_the_picture(path):
    """<picture> can follow the computer's setting instead of the page's."""
    assert "<source" not in path.read_text()


def test_hex_codes_live_only_in_the_kit():
    for script in (ROOT / "scripts").glob("make_*.py"):
        strays = set(re.findall(r"#[0-9A-Fa-f]{6}\b", script.read_text()))
        assert not strays, f"{script.name}: move {strays} to brand.py"


def test_fast_pictures_are_up_to_date():
    """The slow ones need the solver; scripts/make_all.py redraws them."""
    drawn = {
        "architecture": make_architecture.svg,
        "results": lambda name: make_results.svg(name, make_results.load()),
        **make_blueprints.BLUEPRINTS,
    }
    for key, draw in drawn.items():
        saved = (brand.OUT / f"{key}.svg").read_text()
        assert saved == brand.themed(draw), "run scripts/make_all.py"


@pytest.mark.parametrize("key", [*make_blueprints.BLUEPRINTS, "architecture"])
def test_every_diagram_has_a_key(key):
    svg = part(brand.OUT / f"{key}.svg", "light")
    body, _, legend = svg.partition('<g id="light-key">')
    assert "Built" in legend
    assert ("stroke-dasharray" in body) == ("Planned" in legend)
    assert (brand.THEMES["light"]["accent"] in body) == ("What AETHER concludes" in legend)


@pytest.mark.parametrize("key", ["context", "components", "deployment"])
def test_c4_boxes_state_their_type(key):
    svg = part(brand.OUT / f"{key}.svg", "light").partition('<g id="light-key">')[0]
    boxes = svg.count(f'fill="{brand.THEMES["light"]["bg"]}" stroke-width="1.5"')
    assert boxes == len(re.findall(r">\[[^\]]+\]</text>", svg)) > 0


def test_modules_named_in_diagrams_exist():
    modules = {f.name for f in (ROOT / "src/aether").glob("*.py")}
    for path in PICTURES:
        assert set(re.findall(r"\b\w+\.py\b", path.read_text())) <= modules, path.name
