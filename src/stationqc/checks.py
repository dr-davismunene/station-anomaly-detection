"""Individual QC checks. Each returns a boolean array: True marks a suspect value."""
from __future__ import annotations

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def range_check(x, low, high):
    """Values outside physically possible limits."""
    x = np.asarray(x, float)
    return (x < low) | (x > high)


def _rolling_median(x, window):
    half = window // 2
    padded = np.pad(x, half, mode="reflect")
    return np.median(sliding_window_view(padded, window), axis=1)


def robust_anomaly_score(x, window=7):
    """Departure from a rolling median, in units of the series' robust spread (1.4826 * MAD).

    A rolling median follows the seasonal cycle and slow weather changes but is not pulled by a single
    spike, so isolated errors stand out while real gradual changes do not.
    """
    x = np.asarray(x, float)
    resid = x - _rolling_median(x, window)
    scale = 1.4826 * np.median(np.abs(resid - np.median(resid)))
    return resid / (scale if scale > 0 else 1.0)


def spike_check(x, threshold=6.0, window=7):
    """Isolated values whose robust anomaly score exceeds the threshold."""
    return np.abs(robust_anomaly_score(x, window)) > threshold


def persistence_check(x, min_run=5, tol=1e-9):
    """Runs of at least ``min_run`` identical consecutive values: a stuck sensor or a filled gap."""
    x = np.asarray(x, float)
    same = np.r_[False, np.abs(np.diff(x)) <= tol]
    flags = np.zeros(x.size, bool)
    start = None
    for i, s in enumerate(np.r_[same, False]):
        if s and start is None:
            start = i - 1
        elif not s and start is not None:
            if i - start >= min_run:
                flags[start:i] = True
            start = None
    return flags
