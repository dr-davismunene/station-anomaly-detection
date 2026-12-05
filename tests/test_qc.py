import numpy as np
import pytest

from stationqc import (
    daily_temperature,
    detection_scores,
    inject_anomalies,
    persistence_check,
    range_check,
    robust_anomaly_score,
    roc_curve,
    spike_check,
)


@pytest.fixture(scope="module")
def corrupted():
    clean = daily_temperature(years=5, seed=1)
    return clean, *inject_anomalies(clean, n_spikes=40, spike_size=8.0, seed=2)


def test_range_check():
    assert range_check([-50, 10, 70], -40, 60).tolist() == [True, False, True]


def test_clean_series_with_seasonal_cycle_raises_few_false_alarms():
    clean = daily_temperature(years=5, seed=3)
    assert spike_check(clean).mean() < 0.01
    assert not persistence_check(clean).any()


def test_large_spikes_are_found(corrupted):
    _, y, spikes, _ = corrupted
    s = detection_scores(spike_check(y), spikes)
    assert s["pod"] >= 0.9 and s["false_alarm_rate"] < 0.01


def test_stuck_sensor_runs_are_found(corrupted):
    _, y, _, stuck = corrupted
    s = detection_scores(persistence_check(y, min_run=5), stuck)
    assert s["pod"] == 1.0 and s["false_alarm_rate"] == 0.0


def test_persistence_needs_minimum_run():
    x = [1, 2, 2, 2, 3, 4, 4, 4, 4, 4, 5]
    assert persistence_check(x, min_run=5).tolist() == [False] * 5 + [True] * 5 + [False]


def test_roc_is_monotonic(corrupted):
    _, y, spikes, _ = corrupted
    far, pod = roc_curve(robust_anomaly_score(y), spikes, thresholds=np.linspace(1, 10, 19))
    assert np.all(np.diff(far) <= 1e-12) and np.all(np.diff(pod) <= 1e-12)
    assert pod[0] == 1.0
