"""
Synthetic Fault Injection Engine for Sensor Streams.
Supports:
1. Impulse Outliers (sporadic extreme values)
2. Stuck-at Faults (sensor freezing at constant high/low)
3. Additive Noise Spikes (large disturbances)
"""
import random
from typing import Any, Dict, List, Literal, Optional, Sequence, Tuple, Union
import numpy as np

Number = Union[int, float]
FaultType = Literal["impulse", "stuck_at", "noise_spike", "none"]


def inject_impulse_outliers(
    series: Sequence[Number],
    fault_rate: float = 0.05,
    magnitude_factor: float = 5.0,
    direction: Literal["positive", "negative", "both"] = "both",
    seed: Optional[int] = 42,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
    """
    Inject random impulse outliers into a sensor stream.
    Replaces values with probability `fault_rate` by extreme outliers.
    """
    rng = random.Random(seed)
    arr = np.array(series, dtype=float).copy()
    n = len(arr)
    mask = np.zeros(n, dtype=bool)

    if n == 0 or fault_rate <= 0:
        return arr, mask, {"fault_type": "impulse", "count": 0, "rate": 0.0}

    mean_val = float(np.mean(arr))
    std_val = float(np.std(arr))
    if std_val < 1e-6:
        std_val = abs(mean_val) if abs(mean_val) > 1e-6 else 1.0

    spike_delta = magnitude_factor * std_val

    fault_count = 0
    for i in range(n):
        if rng.random() < fault_rate:
            mask[i] = True
            fault_count += 1
            if direction == "positive":
                sign = 1.0
            elif direction == "negative":
                sign = -1.0
            else:
                sign = 1.0 if rng.random() < 0.5 else -1.0

            # Extreme outlier
            arr[i] = mean_val + sign * (spike_delta + abs(rng.gauss(0, std_val)))

    metadata = {
        "fault_type": "impulse",
        "fault_rate": fault_rate,
        "fault_count": fault_count,
        "magnitude_factor": magnitude_factor,
        "direction": direction,
        "seed": seed,
    }
    return arr, mask, metadata


def inject_stuck_at_fault(
    series: Sequence[Number],
    start_idx: Optional[int] = None,
    duration: int = 20,
    mode: Literal["high", "low", "constant"] = "high",
    stuck_value: Optional[float] = None,
    seed: Optional[int] = 42,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
    """
    Simulate a sensor freeze / stuck-at fault over a continuous interval.
    """
    rng = random.Random(seed)
    arr = np.array(series, dtype=float).copy()
    n = len(arr)
    mask = np.zeros(n, dtype=bool)

    if n == 0:
        return arr, mask, {"fault_type": "stuck_at", "count": 0}

    duration = max(1, min(duration, n))

    if start_idx is None:
        max_start = max(0, n - duration)
        start_idx = rng.randint(0, max_start) if max_start > 0 else 0
    else:
        start_idx = max(0, min(start_idx, n - 1))

    end_idx = min(n, start_idx + duration)

    if stuck_value is None:
        mean_val = float(np.mean(arr))
        std_val = float(np.std(arr)) if np.std(arr) > 1e-6 else 1.0
        if mode == "high":
            val = float(np.max(arr)) + 2.0 * std_val
        elif mode == "low":
            val = float(np.min(arr)) - 2.0 * std_val
        else:
            val = mean_val
    else:
        val = float(stuck_value)

    arr[start_idx:end_idx] = val
    mask[start_idx:end_idx] = True

    metadata = {
        "fault_type": "stuck_at",
        "start_idx": start_idx,
        "end_idx": end_idx,
        "duration": end_idx - start_idx,
        "stuck_value": val,
        "mode": mode,
        "seed": seed,
    }
    return arr, mask, metadata


def inject_noise_spikes(
    series: Sequence[Number],
    fault_rate: float = 0.05,
    spike_scale: float = 4.0,
    seed: Optional[int] = 42,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
    """
    Inject additive noise spikes (large disturbances added to readings).
    """
    rng = random.Random(seed)
    arr = np.array(series, dtype=float).copy()
    n = len(arr)
    mask = np.zeros(n, dtype=bool)

    if n == 0 or fault_rate <= 0:
        return arr, mask, {"fault_type": "noise_spike", "count": 0}

    std_val = float(np.std(arr)) if np.std(arr) > 1e-6 else 1.0

    fault_count = 0
    for i in range(n):
        if rng.random() < fault_rate:
            mask[i] = True
            fault_count += 1
            noise = rng.gauss(0, spike_scale * std_val)
            arr[i] += noise

    metadata = {
        "fault_type": "noise_spike",
        "fault_rate": fault_rate,
        "fault_count": fault_count,
        "spike_scale": spike_scale,
        "seed": seed,
    }
    return arr, mask, metadata


def inject_faults(
    series: Sequence[Number],
    fault_type: FaultType,
    params: Optional[Dict[str, Any]] = None,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
    """Dispatcher for configured fault injection."""
    params = params or {}
    if fault_type == "none" or fault_type is None:
        arr = np.array(series, dtype=float).copy()
        mask = np.zeros(len(arr), dtype=bool)
        return arr, mask, {"fault_type": "none", "count": 0}

    elif fault_type == "impulse":
        return inject_impulse_outliers(
            series=series,
            fault_rate=float(params.get("fault_rate", 0.05)),
            magnitude_factor=float(params.get("magnitude_factor", 5.0)),
            direction=params.get("direction", "both"),
            seed=params.get("seed", 42),
        )
    elif fault_type == "stuck_at":
        return inject_stuck_at_fault(
            series=series,
            start_idx=params.get("start_idx"),
            duration=int(params.get("duration", 20)),
            mode=params.get("mode", "high"),
            stuck_value=params.get("stuck_value"),
            seed=params.get("seed", 42),
        )
    elif fault_type == "noise_spike":
        return inject_noise_spikes(
            series=series,
            fault_rate=float(params.get("fault_rate", 0.05)),
            spike_scale=float(params.get("spike_scale", 4.0)),
            seed=params.get("seed", 42),
        )
    else:
        raise ValueError(f"Unknown fault type: {fault_type}")
