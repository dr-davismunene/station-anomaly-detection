"""Produce docs/qc_demo.png: flagged station series and the detection/false-alarm trade-off (synthetic data)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from stationqc import (
    daily_temperature,
    inject_anomalies,
    persistence_check,
    robust_anomaly_score,
    roc_curve,
    spike_check,
)

clean = daily_temperature(years=3, seed=1)
y, spikes, stuck = inject_anomalies(clean, n_spikes=25, spike_size=6.0, seed=4)
flag_spike, flag_stuck = spike_check(y), persistence_check(y)
t = np.arange(y.size) / 365.25
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.0), gridspec_kw={"width_ratios": [2, 1]})
ax1.plot(t, y, color="#9aa3b2", lw=0.6)
ax1.plot(t[flag_spike], y[flag_spike], "o", ms=5, mfc="none", color="#d1772e", label="flagged spike")
ax1.plot(t[flag_stuck], y[flag_stuck], ".", ms=4, color="#2f5fb3", label="flagged stuck sensor")
ax1.plot(t[spikes & ~flag_spike], y[spikes & ~flag_spike], "x", color="k", label="missed")
ax1.set(xlabel="years", ylabel="temperature (°C)", title="Synthetic station record with injected errors")
ax1.legend(fontsize=8)
thr = np.linspace(1, 12, 45)
for size, colour in ((3.0, "#9aa3b2"), (6.0, "#2f5fb3"), (9.0, "#1f3f80")):
    yy, sp, _ = inject_anomalies(clean, n_spikes=60, spike_size=size, n_stuck=0, seed=5)
    far, pod = roc_curve(robust_anomaly_score(yy), sp, thr)
    ax2.plot(far * 100, pod * 100, color=colour, label=f"spikes of {size:g}× daily spread")
ax2.set(xscale="symlog", xlim=(0, 60), xlabel="false alarms (% of good values)", ylabel="detected (%)",
        title="Threshold trade-off")
ax2.legend(fontsize=8)
fig.tight_layout()
out = Path(__file__).resolve().parents[1] / "docs" / "qc_demo.png"
fig.savefig(out, dpi=130)
print("saved", out)
