"""Tests for scoring and the evenly spread readings, written before the code (test-first)."""

from dataclasses import replace

import pytest

from aether.evaluate import evenly_spread, highest_reading, score
from aether.finder import Estimate
from aether.scenarios import make_scenario
from aether.seed import SEED


def test_score_is_the_distance_to_the_true_leak():
    s = replace(make_scenario(SEED), leak_x=0.30, leak_y=0.40)
    e = Estimate(0.33, 0.44, 1.0, 0.01, 0.01, (0.29, 0.37), (0.41, 0.47))
    result = score(s, e)
    assert result.error == pytest.approx(0.05)  # a 3-4-5 triangle
    assert result.x_covered and not result.y_covered


def test_evenly_spread_is_a_5_by_4_grid_on_the_site():
    spots = evenly_spread()
    assert len(set(spots)) == 20
    assert spots[0] == (pytest.approx(0.1), pytest.approx(0.125))
    assert spots[-1] == (pytest.approx(0.9), pytest.approx(0.875))


def test_highest_reading_skips_failed_ones():
    class Fake:
        def gas(self, x, y):
            return {0.1: 3.0, 0.5: 9.0, 0.9: None}[x]

        def mast_wind(self):
            return 0.5, 0.0

    assert highest_reading(Fake(), [(0.1, 0.2), (0.5, 0.6), (0.9, 0.2)]) == (0.5, 0.6)
