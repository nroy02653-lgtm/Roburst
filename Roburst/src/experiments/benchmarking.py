"""
Benchmarking harness for selection algorithms.
Executes high-resolution timing trials across input sizes and distributions.
"""
import math
import platform
import random
import statistics
import time
from typing import Any, Callable, Dict, List, Optional, Sequence
import numpy as np

from src.algorithms.sort_select import sort_select
from src.algorithms.randomized_select import randomized_select
from src.algorithms.median_of_medians import median_of_medians_select


def generate_input_distribution(n: int, dist_type: str, seed: int = 42) -> List[float]:
    """Generate synthetic array for a requested distribution."""
    rng = random.Random(seed)
    if dist_type == "random":
        return [rng.uniform(-1000.0, 1000.0) for _ in range(n)]
    elif dist_type == "sorted":
        return [float(i) for i in range(n)]
    elif dist_type == "reverse_sorted":
        return [float(n - i) for i in range(n)]
    elif dist_type == "duplicate_heavy":
        # Only 5 distinct values
        palette = [10.0, 25.0, 50.0, 75.0, 100.0]
        return [rng.choice(palette) for _ in range(n)]
    elif dist_type == "all_equal":
        return [42.0] * n
    else:
        raise ValueError(f"Unknown distribution type: {dist_type}")


def benchmark_selection_algorithms(
    sizes: Optional[List[int]] = None,
    distributions: Optional[List[str]] = None,
    algorithms: Optional[List[str]] = None,
    repetitions: int = 5,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Run micro-benchmarking comparing Sort-Select, Randomized Quickselect, and Median-of-Medians.
    Strictly separates data generation from timing.
    """
    if sizes is None:
        sizes = [100, 500, 1000, 5000, 10000, 25000]
    if distributions is None:
        distributions = ["random", "sorted", "reverse_sorted", "duplicate_heavy"]

    algo_map: Dict[str, Callable[[Sequence[float], int], float]] = {
        "Sort-Select": lambda d, k: sort_select(d, k),
        "Randomized-Select": lambda d, k: randomized_select(d, k, seed=seed),
        "Median-of-Medians": lambda d, k: median_of_medians_select(d, k),
    }

    if algorithms is not None:
        algo_map = {k: v for k, v in algo_map.items() if k in algorithms}

    results: Dict[str, Any] = {
        "environment": {
            "python_version": platform.python_version(),
            "system": platform.system(),
            "machine": platform.machine(),
            "timer": "time.perf_counter_ns",
        },
        "sizes": sizes,
        "distributions": distributions,
        "repetitions": repetitions,
        "data": {},
        "crossovers": {},
    }

    for dist in distributions:
        results["data"][dist] = {}
        for algo_name in algo_map.keys():
            results["data"][dist][algo_name] = []

        for n in sizes:
            # Generate dataset outside the timing loop
            test_data = generate_input_distribution(n, dist, seed=seed)
            k = (n + 1) // 2  # Median

            # Track ground truth to assert correctness across all algorithms
            expected_median = sorted(test_data)[k - 1]

            for algo_name, fn in algo_map.items():
                durations_ns: List[int] = []
                # Warmup run
                fn(test_data, k)

                for rep in range(repetitions):
                    t0 = time.perf_counter_ns()
                    val = fn(test_data, k)
                    t1 = time.perf_counter_ns()

                    # Correctness check
                    if abs(val - expected_median) > 1e-7:
                        raise RuntimeError(
                            f"Correctness failure in {algo_name}: expected {expected_median}, got {val}"
                        )
                    durations_ns.append(t1 - t0)

                # Convert to milliseconds
                durations_ms = [d / 1_000_000.0 for d in durations_ns]
                results["data"][dist][algo_name].append({
                    "n": n,
                    "mean_ms": round(statistics.mean(durations_ms), 5),
                    "median_ms": round(statistics.median(durations_ms), 5),
                    "min_ms": round(min(durations_ms), 5),
                    "max_ms": round(max(durations_ms), 5),
                    "stdev_ms": round(statistics.stdev(durations_ms), 5) if len(durations_ms) > 1 else 0.0,
                })

        # Calculate crossover observations for this distribution
        # e.g. Where does Randomized-Select or Sort-Select beat Median-of-Medians?
        crossover_notes = []
        if "Sort-Select" in algo_map and "Randomized-Select" in algo_map:
            sort_times = [r["mean_ms"] for r in results["data"][dist]["Sort-Select"]]
            rand_times = [r["mean_ms"] for r in results["data"][dist]["Randomized-Select"]]
            crossover_found = False
            for idx, n in enumerate(sizes):
                if rand_times[idx] < sort_times[idx]:
                    crossover_notes.append(
                        f"Randomized-Select outpaces Sort-Select at n >= {n} ({rand_times[idx]:.3f}ms vs {sort_times[idx]:.3f}ms)."
                    )
                    crossover_found = True
                    break
            if not crossover_found:
                crossover_notes.append("Sort-Select maintained superior or comparable performance across tested n.")

        if "Median-of-Medians" in algo_map and "Randomized-Select" in algo_map:
            mom_times = [r["mean_ms"] for r in results["data"][dist]["Median-of-Medians"]]
            rand_times = [r["mean_ms"] for r in results["data"][dist]["Randomized-Select"]]
            ratio_mean = statistics.mean([m / max(1e-9, r) for m, r in zip(mom_times, rand_times)])
            crossover_notes.append(
                f"Median-of-Medians constant factor overhead is approximately {ratio_mean:.1f}x higher than Randomized-Select."
            )

        results["crossovers"][dist] = crossover_notes

    return results
