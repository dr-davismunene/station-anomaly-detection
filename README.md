# Station Anomaly Detection

[![tests](https://github.com/dr-davismunene/station-anomaly-detection/actions/workflows/tests.yml/badge.svg)](https://github.com/dr-davismunene/station-anomaly-detection/actions/workflows/tests.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24863517.svg)](https://doi.org/10.5281/zenodo.24863517)
![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Lint: ruff](https://img.shields.io/badge/lint-ruff-informational)

Quality-control checks for station time series (physical range, robust spike detection and stuck-sensor detection) with an evaluation harness that injects known errors and reports how many are found and how many good values are wrongly flagged.

**Origin.** This is an open reference implementation of data-cleaning methods from my graduate internship at the Kenya Meteorological Department (August–December 2017), where I cleaned historical station records before analysis. It was written in 2026 and uses **synthetic data only**; it contains no Department data.

![Flagged station series and detection trade-off](docs/qc_demo.png)

## What it does

- `range_check`: values outside physically possible limits.
- `robust_anomaly_score`, `spike_check`: departure from a rolling median in units of the robust spread (1.4826 × MAD), so the seasonal cycle and real weather changes are not flagged but isolated errors are.
- `persistence_check`: runs of identical values from a stuck sensor or a carelessly filled gap.
- `inject_anomalies`, `detection_scores`, `roc_curve`: insert spikes and stuck runs of known size, then measure detection and false-alarm rates across thresholds.

## What the tests check

| Test | Expectation |
|---|---|
| Range | Flags values outside the limits |
| Seasonal cycle | A clean series with a strong seasonal cycle gives fewer than 1 % false alarms |
| Spikes | At least 90 % of 8σ spikes detected with under 1 % false alarms |
| Stuck sensor | All stuck runs found, with no false alarms; short repeats are not flagged |
| Threshold trade-off | Detection and false-alarm rates fall together as the threshold rises |

## Installation

```bash
git clone https://github.com/dr-davismunene/station-anomaly-detection.git
cd station-anomaly-detection
pip install -e ".[dev]"      # package plus test and plotting tools
```

## Run it

```bash
pytest -q                     # run the test suite
ruff check .                  # lint
python examples/demo.py       # regenerate the figure in docs/
```

## Example

```python
from stationqc import range_check, spike_check, persistence_check

suspect = range_check(t, -10, 45) | spike_check(t, threshold=6) | persistence_check(t, min_run=5)
print(f"{suspect.mean():.2%} of values flagged for review")
```

## Project structure

```
station-anomaly-detection/
├── src/stationqc/checks.py      range, spike and persistence checks
├── src/stationqc/evaluate.py    error injection, detection and false-alarm rates
├── src/stationqc/synthetic.py   clean synthetic station data
├── tests/                       detection and false-alarm tests
├── examples/demo.py             regenerates docs/qc_demo.png
└── .github/workflows/           lint and tests on every push
```

## Scope and limitations

- Flags are for review, not automatic deletion; a real extreme event can look like a spike.
- Spikes smaller than about four times the day-to-day spread are hard to separate from weather (see the 3× curve in the figure).
- Single-station checks only; spatial consistency against neighbouring stations, the strongest real-world check, is not included.
- Persistence checks suit continuous variables such as temperature, not rainfall, where repeated zeros are normal.

## Citation

If this code helps your work, please cite it using the metadata in [`CITATION.cff`](CITATION.cff), or use GitHub's **Cite this repository** button.

## Author

Dr. Davis Munene, PhD Physicist and Computational Researcher
[Portfolio](https://dr-davismunene.github.io) · [LinkedIn](https://www.linkedin.com/in/dr-davis-munene-449544447/)

Licence: MIT
