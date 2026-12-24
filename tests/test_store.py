"""Tests for the saved records and their links, written before the code (test-first)."""

import sqlite3

import pytest

from aether.ontology import check_link
from aether.store import Store

ASKED = {
    "wind": {"speed": 0.45, "direction": 0.1},
    "readings": [
        {"x": 0.7, "y": 0.5, "gas": 9.0},
        {"x": 0.3, "y": 0.5, "gas": None},  # a failed reading
        {"x": 0.7, "y": 0.2, "gas": -0.1},
    ],
}
ANSWERED = {
    "model": "bayes-grid-v1",
    "estimate": {
        "x": 0.1 + 0.2,  # not a tidy decimal, so rounding would show
        "y": 0.5,
        "strength": 1.25,
        "spread_x": 0.02,
        "spread_y": 0.03,
        "x_range": [0.25, 0.35],
        "y_range": [0.45, 0.55],
    },
    "warnings": ["careful"],
}
USED = [0, 2]


@pytest.fixture
def path(tmp_path):
    return tmp_path / "test.db"


@pytest.fixture
def store(path):
    return Store(path)


def rows(path, sql):
    db = sqlite3.connect(path)
    try:
        return db.execute(sql).fetchall()
    finally:
        db.close()


def test_what_goes_in_comes_back(store, path):
    saved = store.save(ASKED, ANSWERED, USED)
    assert {name: saved[name] for name in (*ASKED, *ANSWERED)} == {**ASKED, **ANSWERED}
    assert Store(path).load(saved["id"]) == saved


def test_links_are_exactly_what_happened(store, path):
    store.save(ASKED, ANSWERED, USED)
    assert set(rows(path, "SELECT from_id, link, to_id FROM links")) == {
        ("reading:1", "part_of", "investigation:1"),
        ("reading:2", "part_of", "investigation:1"),
        ("reading:3", "part_of", "investigation:1"),
        ("estimate:1", "part_of", "investigation:1"),
        ("estimate:1", "uses", "reading:1"),
        ("estimate:1", "uses", "reading:3"),
        ("estimate:1", "made_by", "model:bayes-grid-v1"),
    }


def test_evidence_lists_only_the_readings_used(store):
    saved = store.save(ASKED, ANSWERED, USED)
    assert store.evidence(saved["id"]) == {
        "estimate": "estimate:1",
        "model": "bayes-grid-v1",
        "readings": [
            {"id": "reading:1", "x": 0.7, "y": 0.5, "gas": 9.0},
            {"id": "reading:3", "x": 0.7, "y": 0.2, "gas": -0.1},
        ],
    }


def test_two_investigations_never_mix(store):
    first = store.save(ASKED, ANSWERED, USED)
    second = store.save({**ASKED, "readings": ASKED["readings"][:1]}, ANSWERED, [0])
    assert store.load(first["id"]) == first
    assert store.load(second["id"]) == second
    assert [r["id"] for r in store.evidence(second["id"])["readings"]] == ["reading:4"]


def test_both_ends_of_every_link_exist(store, path):
    # SQLite does not check this for us
    store.save(ASKED, ANSWERED, USED)
    store.save(ASKED, ANSWERED, USED)
    known = {
        row[0]
        for table in ("investigations", "readings", "estimates", "models")
        for row in rows(path, f"SELECT id FROM {table}")
    }
    links = rows(path, "SELECT from_id, to_id FROM links")
    assert len(links) == 14
    assert {end for link in links for end in link} <= known


def test_a_failed_save_leaves_nothing_behind(store, path):
    with pytest.raises(IndexError):
        store.save(ASKED, ANSWERED, [0, 99])  # there is no reading 99
    for table in ("investigations", "readings", "estimates", "models", "links"):
        assert rows(path, f"SELECT * FROM {table}") == []


def test_saving_obeys_the_ontology(store, path, monkeypatch):
    monkeypatch.setattr("aether.ontology.LINKS", set())  # a rulebook that allows nothing
    with pytest.raises(ValueError):
        store.save(ASKED, ANSWERED, USED)
    assert rows(path, "SELECT * FROM links") == []


def test_unknown_investigation_is_none(store):
    assert store.load(7) is None
    assert store.evidence(7) is None


@pytest.mark.parametrize(
    "bad",
    [
        ("reading:1", "uses", "estimate:1"),  # wrong way round
        ("estimate:1", "likes", "reading:1"),
        ("estimate:1", "uses", "secret_leak:1"),
    ],
)
def test_links_outside_the_ontology_are_refused(bad):
    check_link("estimate:1", "uses", "reading:1")
    with pytest.raises(ValueError):
        check_link(*bad)


def test_a_file_in_the_old_layout_is_refused_untouched(path):
    db = sqlite3.connect(path)
    db.execute(
        "CREATE TABLE investigations (id INTEGER, created_at TEXT, asked TEXT, answered TEXT)"
    )
    db.commit()
    db.close()
    before = path.read_bytes()
    with pytest.raises(RuntimeError, match="upgrade_db"):
        Store(path)
    assert path.read_bytes() == before
