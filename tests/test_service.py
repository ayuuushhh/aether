"""Tests for the baseline service, written before the code (test-first)."""

from functools import cache, partial

import pytest
from fastapi.testclient import TestClient

from aether.finder import BayesFinder
from aether.service import create_app

WIND = {"speed": 0.45, "direction": 0.0}
READINGS = [
    {"x": 0.7, "y": 0.5, "gas": 9.0},
    {"x": 0.7, "y": 0.2, "gas": 0.1},
    {"x": 0.3, "y": 0.5, "gas": None},  # a failed reading
]
# quick to solve, and solved once per wind for the whole file
small_finder = cache(partial(BayesFinder, n_side=6, device="cpu"))


@pytest.fixture(scope="module")
def shared_app(tmp_path_factory):
    return create_app(tmp_path_factory.mktemp("db") / "test.db", make_finder=small_finder)


@pytest.fixture
def client(shared_app):
    return TestClient(shared_app)


def ask(client, wind=WIND, readings=READINGS, **extra):
    return client.post("/investigations", json={"wind": wind, "readings": readings, **extra})


def direct_answer(readings):
    finder = small_finder((WIND["speed"], WIND["direction"])).fresh()
    for r in readings:
        finder.update(r["x"], r["y"], r["gas"])
    return finder.estimate()


def test_same_answer_as_calling_the_finder(client):
    reply = ask(client)
    assert reply.status_code == 201
    got, expected = reply.json()["estimate"], direct_answer(READINGS)
    for name in ("x", "y", "strength", "spread_x", "spread_y"):
        assert got[name] == getattr(expected, name)
    assert tuple(got["x_range"]) == expected.x_range
    assert tuple(got["y_range"]) == expected.y_range


def test_one_request_never_leaks_into_the_next(client):
    first = ask(client).json()["estimate"]
    ask(client, readings=[{"x": 0.2, "y": 0.8, "gas": 30.0}])
    assert ask(client).json()["estimate"] == first


def test_same_wind_builds_the_maps_once(tmp_path):
    built = []

    def counting(wind):
        built.append(wind)
        return small_finder(wind)

    client = TestClient(create_app(tmp_path / "test.db", make_finder=counting))
    ask(client)
    ask(client)
    assert len(built) == 1
    ask(client, wind={"speed": 0.45, "direction": 1.0})
    assert len(built) == 2


def test_record_survives_a_restart(tmp_path):
    db = tmp_path / "test.db"
    saved = ask(TestClient(create_app(db, make_finder=small_finder))).json()

    restarted = TestClient(create_app(db, make_finder=small_finder))
    found = restarted.get(f"/investigations/{saved['id']}")
    assert found.status_code == 200
    assert found.json() == saved
    assert found.json()["wind"] == WIND
    assert found.json()["readings"] == READINGS


def test_evidence_is_the_readings_that_worked(client):
    saved = ask(client).json()
    reply = client.get(f"/investigations/{saved['id']}/evidence")
    assert reply.status_code == 200
    evidence = reply.json()
    assert evidence["model"] == saved["model"]
    found = [{name: r[name] for name in ("x", "y", "gas")} for r in evidence["readings"]]
    assert found == READINGS[:2]  # the third one failed


def test_unknown_record_is_a_404(client):
    assert client.get("/investigations/999999").status_code == 404
    assert client.get("/investigations/999999/evidence").status_code == 404


@pytest.mark.parametrize(
    "bad",
    [
        {"readings": [{"x": 7, "y": 0.5, "gas": 1.0}]},  # off the site
        {"readings": [{"x": 0.5, "y": 0.5}]},  # a failed reading must say so with null
        {"readings": []},
        {"readings": [{"x": 0.5, "y": 0.5, "gas": None}]},  # nothing worked, so nothing learned
        {"wind": {"speed": 0.0, "direction": 0.0}},  # plume never settles
        {"wind": {"speed": 5.0, "direction": 0.0}},
        {"leak_x": 0.4},  # unknown fields are refused, hidden truth included
    ],
)
def test_bad_requests_are_refused(client, bad):
    assert ask(client, **bad).status_code == 422


def test_warns_when_the_ranges_are_known_to_be_too_narrow(client):
    # notebook 02: overconfident from 25 readings
    assert ask(client, readings=READINGS[:1] * 24).json()["warnings"] == []
    assert len(ask(client, readings=READINGS[:1] * 25).json()["warnings"]) == 1


def test_the_example_request_works(client):
    from aether.service import EXAMPLE

    assert client.post("/investigations", json=EXAMPLE).status_code == 201
