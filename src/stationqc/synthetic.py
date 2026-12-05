"""Clean synthetic station temperature with a seasonal cycle and day-to-day weather."""
from __future__ import annotations

import numpy as np


def daily_temperature(years=5, seed=0):
    rng = np.random.default_rng(seed)
    n = int(365.25 * years)
    t = np.arange(n) / 365.25
    weather = np.zeros(n)
    for i in range(1, n):
        weather[i] = 0.7 * weather[i - 1] + rng.normal(0, 0.9)
    return 18.5 + 1.8 * np.cos(2 * np.pi * (t - 0.15)) + 0.6 * np.cos(4 * np.pi * t) + weather
