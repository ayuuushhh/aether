"""Tests for the simulated sensors, written before the code (test-first)."""

import math
import statistics

import pytest
import torch

from aether.scenarios import GRID, make_scenario, simulate
from aether.seed import SEED
from aether.sensors import Sensors, SimSensors
from aether.solver import read_at

torch.set_default_dtype(torch.float64)


@pytest.fixture(scope="module")
def scenario():
    return make_scenario(SEED + 7)


@pytest.fixture(scope="module")
def truth(scenario):
    return simulate(scenario)  # (H, W); the test is on the scoring side, so it may look


def _true_gas(truth, x, y):
    return read_at(truth[None], torch.tensor([x]), torch.tensor([y]), dx=1 / GRID).item()


def test_simulate_gives_one_settled_map(truth):
    assert truth.shape == (GRID, GRID)
    assert truth.min() >= 0 and truth.max() > 1


def test_perfect_sensor_reads_the_true_gas(scenario, truth):
    sensors = SimSensors(scenario, noise_rel=0.0, noise_floor=0.0, fail_rate=0.0)
    for x, y in [(0.24, 0.45), (0.1, 0.5), (0.5, 0.5)]:
        assert sensors.gas(x, y) == pytest.approx(_true_gas(truth, x, y), abs=1e-12)


def test_noise_has_the_agreed_spread(scenario, truth):
    x, y = scenario.leak_x - 0.05, scenario.leak_y  # a spot with plenty of gas
    true = _true_gas(truth, x, y)
    sensors = SimSensors(scenario, fail_rate=0.0)
    readings = [sensors.gas(x, y) for _ in range(4000)]
    spread = 0.1 * true + 0.5
    assert abs(statistics.mean(readings) - true) < 4 * spread / math.sqrt(4000)
    assert statistics.stdev(readings) == pytest.approx(spread, rel=0.05)


def test_about_1_in_10_readings_fail(scenario):
    sensors = SimSensors(scenario)
    readings = [sensors.gas(0.5, 0.5) for _ in range(4000)]
    share_missing = sum(r is None for r in readings) / 4000
    assert 0.085 < share_missing < 0.115  # 0.1 give or take 3 standard errors


def test_same_scenario_gives_same_readings(scenario):
    a, b = SimSensors(scenario), SimSensors(scenario)
    assert [a.gas(0.3, 0.4) for _ in range(20)] == [b.gas(0.3, 0.4) for _ in range(20)]


def test_reading_off_site_is_refused(scenario):
    with pytest.raises(ValueError):
        SimSensors(scenario).gas(1.2, 0.5)


def test_perfect_mast_reads_the_true_wind(scenario):
    speed, direction = SimSensors(scenario, wind_noise=False).mast_wind()
    assert speed == scenario.wind_speed and direction == scenario.wind_dir


def test_mast_wind_is_close(scenario):
    speed, direction = SimSensors(scenario).mast_wind()
    assert abs(speed - scenario.wind_speed) < 0.2 * scenario.wind_speed  # 4 x the 5% spread
    turn = (direction - scenario.wind_dir + math.pi) % (2 * math.pi) - math.pi
    assert abs(turn) < math.radians(20)  # 4 x the 5 degree spread


def test_sim_sensors_follow_the_sensors_shape(scenario):
    assert isinstance(SimSensors(scenario), Sensors)


def test_wind_noise_setting_leaves_gas_readings_alone(scenario):
    # otherwise comparing exact and noisy wind also changes the gas noise
    with_noise, without = SimSensors(scenario), SimSensors(scenario, wind_noise=False)
    with_noise.mast_wind(), without.mast_wind()
    spots = [(0.1 * i, 0.5) for i in range(1, 10)]
    assert [with_noise.gas(*s) for s in spots] == [without.gas(*s) for s in spots]
