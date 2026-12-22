"""Tests for scenario recipes, written before the code (test-first)."""

import dataclasses
import math
import random

import pytest
import torch

from aether.scenarios import (
    LEAK_RANGE,
    STRENGTH_RANGE,
    WIND_SPEED_RANGE,
    make_scenario,
)
from aether.seed import SEED


def test_same_seed_gives_same_scenario():
    assert make_scenario(SEED + 7) == make_scenario(SEED + 7)


def test_different_seeds_give_different_scenarios():
    assert make_scenario(SEED + 7) != make_scenario(SEED + 8)


def test_scenario_ignores_other_random_draws():
    first = make_scenario(SEED + 7)
    random.random()
    torch.rand(3)
    make_scenario(SEED + 100)
    assert make_scenario(SEED + 7) == first  # its own generator, not the global one


def test_values_stay_in_their_ranges():
    scenarios = [make_scenario(SEED + k) for k in range(1000)]
    for s in scenarios:
        assert LEAK_RANGE[0] <= s.leak_x <= LEAK_RANGE[1]
        assert LEAK_RANGE[0] <= s.leak_y <= LEAK_RANGE[1]
        assert STRENGTH_RANGE[0] <= s.strength <= STRENGTH_RANGE[1]
        assert WIND_SPEED_RANGE[0] <= s.wind_speed <= WIND_SPEED_RANGE[1]
        assert 0 <= s.wind_dir < 2 * math.pi
    dirs = [s.wind_dir for s in scenarios]
    assert min(dirs) < 0.1 and max(dirs) > 2 * math.pi - 0.1  # wind from any direction


def test_scenario_cannot_be_changed():
    s = make_scenario(SEED + 7)
    with pytest.raises(dataclasses.FrozenInstanceError):
        s.leak_x = 0.5
