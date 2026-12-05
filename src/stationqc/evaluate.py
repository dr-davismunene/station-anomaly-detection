"""Measure how well a check finds known problems without raising false alarms."""
from __future__ import annotations

import numpy as np


def inject_anomalies(x, n_spikes=30, spike_size=6.0, n_stuck=3, stuck_length=8, seed=0):
    """Insert spikes (in units of the series' day-to-day spread) and stuck-sensor runs at random places.

    Returns (corrupted series, truth mask of spikes, truth mask of stuck runs).
    """
    rng = np.random.default_rng(seed)
    y = np.asarray(x, float).copy()
    spread = np.std(np.diff(y)) / np.sqrt(2)
    spikes = np.zeros(y.size, bool)
    idx = rng.choice(np.arange(5, y.size - 5), n_spikes, replace=False)
    y[idx] += rng.choice([-1, 1], n_spikes) * spike_size * spread
    spikes[idx] = True
    stuck = np.zeros(y.size, bool)
    for start in rng.choice(np.arange(10, y.size - stuck_length - 10), n_stuck, replace=False):
        y[start:start + stuck_length] = y[start]
        stuck[start:start + stuck_length] = True
    spikes &= ~stuck
    return y, spikes, stuck


def detection_scores(flags, truth):
    """Probability of detection (hit rate) and false-alarm rate over clean values."""
    flags, truth = np.asarray(flags, bool), np.asarray(truth, bool)
    pod = flags[truth].mean() if truth.any() else float("nan")
    far = flags[~truth].mean() if (~truth).any() else float("nan")
    return {"pod": float(pod), "false_alarm_rate": float(far), "flagged": int(flags.sum())}


def roc_curve(score, truth, thresholds):
    """Detection and false-alarm rates of |score| > t for each threshold t."""
    score = np.abs(np.asarray(score, float))
    rows = [detection_scores(score > t, truth) for t in thresholds]
    return np.array([r["false_alarm_rate"] for r in rows]), np.array([r["pod"] for r in rows])
