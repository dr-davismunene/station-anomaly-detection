"""Quality-control checks for station time series, evaluated by detection and false-alarm rates."""
from .checks import persistence_check, range_check, robust_anomaly_score, spike_check
from .evaluate import detection_scores, inject_anomalies, roc_curve
from .synthetic import daily_temperature

__all__ = ["range_check", "spike_check", "persistence_check", "robust_anomaly_score",
           "inject_anomalies", "detection_scores", "roc_curve", "daily_temperature"]
