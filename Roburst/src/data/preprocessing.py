"""
Sensor series cleaning and preprocessing.
Supports drop, linear interpolation, and forward fill for missing/sentinel values.
"""
from typing import Any, List, Literal, Optional, Sequence, Tuple, Union
import numpy as np
import pandas as pd

MissingStrategy = Literal["drop", "interpolate", "ffill"]


def clean_sensor_series(
    series: Union[pd.Series, Sequence[Any]],
    timestamps: Optional[Union[pd.Series, Sequence[Any]]] = None,
    sentinel: Optional[float] = -200.0,
    strategy: MissingStrategy = "drop",
) -> Tuple[np.ndarray, List[str], dict]:
    """
    Clean a sensor data series by handling sentinel values (-200) and NaNs.

    Args:
        series: Raw sensor values.
        timestamps: Optional associated timestamps.
        sentinel: Sentinel value representing missing readings (e.g. -200).
        strategy: 'drop', 'interpolate', or 'ffill'.

    Returns:
        (clean_values, clean_timestamps, metadata_dict)
    """
    s = pd.Series(pd.to_numeric(series, errors="coerce")).copy()
    if sentinel is not None:
        s[s == sentinel] = np.nan

    total_count = len(s)
    missing_count = int(s.isna().sum())

    if timestamps is not None:
        ts = pd.Series(timestamps).copy()
    else:
        ts = pd.Series([f"t_{i}" for i in range(total_count)])

    df = pd.DataFrame({"value": s, "timestamp": ts})

    if strategy == "drop":
        df_clean = df.dropna(subset=["value"]).reset_index(drop=True)
    elif strategy == "interpolate":
        df_clean = df.copy()
        df_clean["value"] = df_clean["value"].interpolate(method="linear").bfill().ffill()
    elif strategy == "ffill":
        df_clean = df.copy()
        df_clean["value"] = df_clean["value"].ffill().bfill()
    else:
        raise ValueError(f"Unknown missing value strategy: {strategy}")

    clean_values = df_clean["value"].to_numpy(dtype=float)
    clean_timestamps = [str(x) for x in df_clean["timestamp"].tolist()]

    metadata = {
        "total_records": total_count,
        "missing_records": missing_count,
        "usable_records": len(clean_values),
        "strategy_applied": strategy,
        "sentinel_value": sentinel,
    }

    return clean_values, clean_timestamps, metadata
