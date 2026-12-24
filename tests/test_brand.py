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
GRADIENT = {"#E0301E", "#FF6A2B", "#FFC23A", "#FFA01F"}


def allowed(theme: str) -> set[str]:
    ramp = {brand.heat(i / 5000, theme) for i in range(5001)}
    return set(brand.THEMES[theme].values()) | ramp | GRADIENT | {brand.INK}


@pytest.mark.parametrize("path", PICTURES, ids=lambda p: p.stem)
def test_picture_uses_only_brand_colours_and_fonts(path):
    svg = path.read_text()
    theme = path.stem.split("-")[-1]
    colours = {c.upper() for c in re.findall(r"#[0-9A-Fa-f]{6}\b", svg)}
    assert colours <= {c.upper() for c in allowed(theme)}
    assert set(re.findall(r'font-family="([^"]+)"', svg)) <= {brand.SANS}
    assert all(int(s) >= 15 for s in re.findall(r'font-size="(\d+)"', svg))
    assert f'width="{brand.W}"' in svg


def test_every_picture_has_light_and_dark():
    names = {p.stem.rsplit("-", 1)[0] for p in PICTURES}
    assert {p.name for p in PICTURES} == {f"{n}-{t}.svg" for n in names for t in brand.THEMES}


def test_hex_codes_live_only_in_the_kit():
    for script in (ROOT / "scripts").glob("make_*.py"):
        strays = set(re.findall(r"#[0-9A-Fa-f]{6}\b", script.read_text()))
        assert not strays, f"{script.name}: move {strays} to brand.py"


@pytest.mark.parametrize("theme", brand.THEMES)
def test_fast_pictures_are_up_to_date(theme):
    """The slow ones need the solver; scripts/make_all.py redraws them."""
    drawn = {
        "architecture": make_architecture.svg(theme),
        "results": make_results.svg(theme, make_results.load()),
        **{key: draw(theme) for key, draw in make_blueprints.BLUEPRINTS.items()},
    }
    for name, svg in drawn.items():
        assert (brand.OUT / f"{name}-{theme}.svg").read_text() == svg, "run scripts/make_all.py"


@pytest.mark.parametrize("key", [*make_blueprints.BLUEPRINTS, "architecture"])
def test_every_diagram_has_a_key(key):
    svg = (brand.OUT / f"{key}-light.svg").read_text()
    body, _, legend = svg.partition('<g id="key">')
    assert "Built" in legend
    assert ("stroke-dasharray" in body) == ("Planned" in legend)
    assert (brand.THEMES["light"]["accent"] in body) == ("What AETHER concludes" in legend)


@pytest.mark.parametrize("key", ["context", "components", "deployment"])
def test_c4_boxes_state_their_type(key):
    svg = (brand.OUT / f"{key}-light.svg").read_text().partition('<g id="key">')[0]
    boxes = svg.count(f'fill="{brand.THEMES["light"]["bg"]}" stroke-width="1.5"')
    assert boxes == len(re.findall(r">\[[^\]]+\]</text>", svg)) > 0


def test_modules_named_in_diagrams_exist():
    modules = {f.name for f in (ROOT / "src/aether").glob("*.py")}
    for path in PICTURES:
        assert set(re.findall(r"\b\w+\.py\b", path.read_text())) <= modules, path.name
