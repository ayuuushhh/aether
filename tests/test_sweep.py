"""Check that the stress test changes one thing at a time."""

from aether.sweep import SETTINGS, Setting, drop_some


def test_a_higher_fail_rate_only_adds_failures():
    readings = [(0.1, 0.1, float(i)) for i in range(200)]
    kept = {rate: drop_some(readings, rate, seed=42) for rate in (0.0, 0.1, 0.2)}
    assert kept[0.0] == readings
    for few, many in zip(kept[0.1], kept[0.2], strict=True):
        assert many[2] is None or many == few
    assert 0 < sum(r is None for *_, r in kept[0.1]) < sum(r is None for *_, r in kept[0.2])


def test_each_setting_changes_at_most_one_thing():
    base = Setting()
    for s in SETTINGS:
        assert sum(getattr(s, f) != getattr(base, f) for f in vars(base)) <= 1
    assert len(set(SETTINGS)) == 10
