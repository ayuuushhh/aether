"""Tests for the Bayesian leak finder, written before the code (test-first)."""

from dataclasses import replace
from statistics import NormalDist

import pytest
import torch

from aether.finder import BayesFinder, update_log_trust
from aether.scenarios import make_scenario
from aether.seed import SEED
from aether.sensors import SimSensors

torch.set_default_dtype(torch.float64)


@pytest.fixture(scope="module")
def scenario():
    # sits exactly on one guess of a 6 x 6 finder: spots 0.25, 0.35, ..., strengths 0.5, 0.6, ...
    return replace(make_scenario(SEED), leak_x=0.45, leak_y=0.55, strength=1.2)


@pytest.fixture(scope="module")
def solved(scenario):
    return BayesFinder((scenario.wind_speed, scenario.wind_dir), n_side=6, device="cpu")


@pytest.fixture
def finder(solved):
    return solved.fresh()


def test_two_updates_match_multiplying_the_bell_curves():
    # 2 spots x 1 strength; each reading comes with its own predictions
    readings = [(13.0, [10.0, 14.0]), (21.0, [20.0, 30.0])]
    log_trust = torch.zeros(2, 1)
    by_hand = [1.0, 1.0]
    for r, preds in readings:
        log_trust = update_log_trust(log_trust, torch.tensor(preds)[:, None], r)
        by_hand = [
            t * NormalDist(p, 0.1 * p + 0.5).pdf(r) for t, p in zip(by_hand, preds, strict=True)
        ]

    trust = torch.softmax(log_trust.flatten(), dim=0)
    expected = torch.tensor(by_hand) / sum(by_hand)
    torch.testing.assert_close(trust, expected)


def test_guess_at_the_true_leak_predicts_the_true_gas(finder, scenario):
    spot = int(((finder.xs - 0.45).abs() + (finder.ys - 0.55).abs()).argmin())
    strength = int((finder.strengths - 1.2).abs().argmin())
    clean = SimSensors(scenario, noise_rel=0, noise_floor=0, fail_rate=0)
    for x, y in [(0.3, 0.3), (0.5, 0.6), (0.9, 0.1)]:
        assert finder.predict(x, y)[spot, strength].item() == pytest.approx(clean.gas(x, y))


def test_clean_readings_find_the_leak(finder, scenario):
    clean = SimSensors(scenario, noise_rel=0, noise_floor=0, fail_rate=0)
    for i in range(5):
        for j in range(4):
            x, y = (i + 0.5) / 5, (j + 0.5) / 4
            finder.update(x, y, clean.gas(x, y))
    spot, strength = divmod(int(finder.log_trust.argmax()), len(finder.strengths))
    assert finder.xs[spot].item() == pytest.approx(0.45)
    assert finder.ys[spot].item() == pytest.approx(0.55)
    assert finder.strengths[strength].item() == pytest.approx(1.2)


def test_failed_reading_changes_nothing(finder):
    before = finder.log_trust.clone()
    finder.update(0.5, 0.5, None)
    assert torch.equal(finder.log_trust, before)


def test_fresh_forgets_the_readings_and_leaves_the_original_alone(finder):
    finder.update(0.5, 0.6, 9.0)
    learned = finder.log_trust.clone()
    new = finder.fresh()
    assert torch.equal(new.log_trust, torch.zeros_like(learned))
    new.update(0.2, 0.2, 5.0)
    assert torch.equal(finder.log_trust, learned)


def test_estimate_is_the_trust_weighted_mean_and_spread(finder):
    # trust 0.2, 0.6, 0.2 on x = 0.35, 0.45, 0.55 in one row (y = 0.25)
    finder.log_trust = torch.full_like(finder.log_trust, -torch.inf)
    for x, trust in [(0.35, 0.2), (0.45, 0.6), (0.55, 0.2)]:
        spot = int(((finder.xs - x).abs() + (finder.ys - 0.25).abs()).argmin())
        finder.log_trust[spot, 3] = torch.tensor(trust).log()
    e = finder.estimate()
    assert (e.x, e.y) == (pytest.approx(0.45), pytest.approx(0.25))
    assert e.strength == pytest.approx(0.8)
    assert e.spread_x == pytest.approx((0.4 * 0.1**2) ** 0.5)
    # each spot stands for its whole 0.1-wide cell: 5% and 95% fall a quarter in from the ends
    assert e.x_range == (pytest.approx(0.325), pytest.approx(0.575))


def test_no_readings_means_the_middle_of_the_box(finder):
    e = finder.estimate()
    assert (e.x, e.y) == (pytest.approx(0.5), pytest.approx(0.5))
    assert e.x_range == (pytest.approx(0.23), pytest.approx(0.77))
