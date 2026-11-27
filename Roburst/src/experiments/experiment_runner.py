"""
Experiment Runner Orchestrator.
Coordinates static selection benchmarks, streaming filter comparisons,
parameter sweeps, and plot generation.
"""
import time
from typing import Any, Dict, List, Optional, Sequence
import numpy as np

from src.algorithms.sort_select import sort_select
from src.algorithms.randomized_select import randomized_select
from src.algorithms.median_of_medians import median_of_medians_select
from src.algorithms.sliding_median import SlidingWindowMedian
from src.filters.median_filter import apply_median_filter
from src.filters.mean_filter import apply_mean_filter
from src.experiments.fault_injection import inject_faults
from src.experiments.accuracy_metrics import compute_accuracy_metrics
from src.visualization.plot_generator import (
    plot_sensor_stream_filtering,
    plot_window_size_study,
)


def run_static_selection_experiment(
    data: Sequence[float],
    k: int,
    algorithms: Optional[List[str]] = None,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Execute selected algorithms on a static dataset to find the k-th smallest element.
    Returns computed value, execution time, and cross-algorithm agreement.
    """
    if algorithms is None:
        algorithms = ["Sort-Select", "Randomized-Select", "Median-of-Medians"]

    results = []
    values_seen = []

    for algo in algorithms:
        t0 = time.perf_counter_ns()
        if algo == "Sort-Select":
            val = sort_select(data, k)
        elif algo == "Randomized-Select":
            val = randomized_select(data, k, seed=seed)
        elif algo == "Median-of-Medians":
            val = median_of_medians_select(data, k)
        else:
            continue
        t1 = time.perf_counter_ns()
        time_ms = (t1 - t0) / 1_000_000.0

        values_seen.append(val)
        results.append({
            "algorithm": algo,
            "value": round(val, 5),
            "time_ms": round(time_ms, 5),
            "k": k,
            "n": len(data),
        })

    # Check agreement
    all_match = len(set([round(v, 6) for v in values_seen])) <= 1 if values_seen else True

    return {
        "n": len(data),
        "k": k,
        "results": results,
        "agreement": all_match,
        "selected_value": results[0]["value"] if results else None,
    }


def run_streaming_filter_pipeline(
    clean_series: Sequence[float],
    timestamps: Sequence[str],
    window_size: int = 11,
    fault_type: str = "impulse",
    fault_params: Optional[Dict[str, Any]] = None,
    generate_plot: bool = True,
) -> Dict[str, Any]:
    """
    Run full streaming filter pipeline:
    1. Injects configured synthetic fault into clean_series.
    2. Runs Median Filter and Mean Filter on corrupted series.
    3. Runs Median Filter on clean_series to establish true robust baseline.
    4. Computes comparative error metrics (MAE, RMSE, Max Deviation).
    5. Optionally generates monochrome visualization SVG.
    """
    # 1. Fault injection
    corrupted, fault_mask, fault_meta = inject_faults(clean_series, fault_type, fault_params)

    # 2. Filtering
    t0_med = time.perf_counter_ns()
    med_filtered = apply_median_filter(corrupted, window_size=window_size)
    t1_med = time.perf_counter_ns()

    t0_mean = time.perf_counter_ns()
    mean_filtered = apply_mean_filter(corrupted, window_size=window_size)
    t1_mean = time.perf_counter_ns()

    # 3. Clean baseline
    clean_baseline_median = apply_median_filter(clean_series, window_size=window_size)

    # 4. Accuracy metrics against clean baseline
    median_metrics = compute_accuracy_metrics(med_filtered, clean_baseline_median)
    mean_metrics = compute_accuracy_metrics(mean_filtered, clean_baseline_median)

    # Processing times
    med_time_ms = round((t1_med - t0_med) / 1_000_000.0, 3)
    mean_time_ms = round((t1_mean - t0_mean) / 1_000_000.0, 3)

    response: Dict[str, Any] = {
        "window_size": window_size,
        "stream_length": len(clean_series),
        "filtered_length": len(med_filtered),
        "fault_metadata": fault_meta,
        "median_filter": {
            "time_ms": med_time_ms,
            "metrics": median_metrics,
            "last_output": round(med_filtered[-1], 4) if med_filtered else None,
        },
        "mean_filter": {
            "time_ms": mean_time_ms,
            "metrics": mean_metrics,
            "last_output": round(mean_filtered[-1], 4) if mean_filtered else None,
        },
    }

    if generate_plot and len(clean_series) > 0:
        svg = plot_sensor_stream_filtering(
            timestamps=timestamps,
            clean_series=clean_series,
            corrupted_series=corrupted,
            median_filtered=med_filtered,
            mean_filtered=mean_filtered,
            fault_mask=fault_mask,
            window_size=window_size,
        )
        response["plot_svg"] = svg

    return response


def run_window_size_study(
    clean_series: Sequence[float],
    window_sizes: Optional[List[int]] = None,
    fault_type: str = "impulse",
    fault_params: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Study the effect of varying sliding window sizes w on accuracy and runtime.
    """
    if window_sizes is None:
        window_sizes = [3, 5, 11, 21, 31, 51]

    corrupted, _, _ = inject_faults(clean_series, fault_type, fault_params)

    results = []
    med_maes = []
    mean_maes = []
    latencies = []

    for w in window_sizes:
        if w > len(clean_series):
            continue

        # Benchmark median updates
        swm = SlidingWindowMedian(window_size=w)
        t0 = time.perf_counter_ns()
        for x in corrupted:
            swm.add(x)
        t1 = time.perf_counter_ns()
        latency_us = ((t1 - t0) / 1_000.0) / len(corrupted)

        med_filt = apply_median_filter(corrupted, window_size=w)
        mean_filt = apply_mean_filter(corrupted, window_size=w)
        clean_med = apply_median_filter(clean_series, window_size=w)

        m_acc = compute_accuracy_metrics(med_filt, clean_med)
        a_acc = compute_accuracy_metrics(mean_filt, clean_med)

        results.append({
            "window_size": w,
            "median_mae": m_acc["mae"],
            "median_rmse": m_acc["rmse"],
            "mean_mae": a_acc["mae"],
            "mean_rmse": a_acc["rmse"],
            "latency_per_update_us": round(latency_us, 3),
        })
        med_maes.append(m_acc["mae"])
        mean_maes.append(a_acc["mae"])
        latencies.append(latency_us)

    svg = plot_window_size_study(window_sizes[:len(results)], med_maes, mean_maes, latencies)

    return {
        "study": "window_size",
        "results": results,
        "plot_svg": svg,
    }
