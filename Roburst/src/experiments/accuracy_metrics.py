"""
Accuracy and deviation metrics for evaluating sensor filter performance.
"""
from typing import Dict, Sequence, Union
import numpy as np

Number = Union[int, float]


def compute_accuracy_metrics(
    filtered_series: Sequence[Number],
    baseline_series: Sequence[Number],
) -> Dict[str, float]:
    """
    Compute MAE, RMSE, and Max Absolute Deviation between filtered and baseline series.

    Args:
        filtered_series: Series produced by filter on (clean or corrupted) data.
        baseline_series: Reference series (e.g. clean fault-free filter baseline).

    Returns:
        dict with 'mae', 'rmse', 'max_dev', 'count'.
    """
    filt = np.array(filtered_series, dtype=float)
    base = np.array(baseline_series, dtype=float)

    if len(filt) != len(base):
        min_len = min(len(filt), len(base))
        filt = filt[:min_len]
        base = base[:min_len]

    if len(filt) == 0:
        return {"mae": 0.0, "rmse": 0.0, "max_dev": 0.0, "count": 0}

    errors = np.abs(filt - base)
    mae = float(np.mean(errors))
    rmse = float(np.sqrt(np.mean((filt - base) ** 2)))
    max_dev = float(np.max(errors))

    return {
        "mae": round(mae, 4),
        "rmse": round(rmse, 4),
        "max_dev": round(max_dev, 4),
        "count": len(filt),
    }
