import pytest
from src.experiments.benchmarking import benchmark_selection_algorithms
from src.experiments.experiment_runner import (
    run_static_selection_experiment,
    run_streaming_filter_pipeline,
    run_window_size_study,
)
from src.visualization.plot_generator import plot_runtime_vs_n


def test_selection_benchmark_fast():
    # Fast test with small sizes
    res = benchmark_selection_algorithms(
        sizes=[50, 100],
        distributions=["random", "sorted"],
        repetitions=2,
    )
    assert "random" in res["data"]
    assert "Sort-Select" in res["data"]["random"]
    assert len(res["data"]["random"]["Sort-Select"]) == 2
    assert res["crossovers"] is not None


def test_static_selection_experiment():
    data = [5.0, 1.0, 9.0, 2.0, 7.0]
    res = run_static_selection_experiment(data, k=3)
    assert res["agreement"] is True
    assert res["selected_value"] == 5.0
    assert len(res["results"]) == 3


def test_streaming_filter_pipeline():
    clean = [20.0 + i * 0.1 for i in range(100)]
    ts = [f"2026-01-01 {i:02d}:00:00" for i in range(100)]
    res = run_streaming_filter_pipeline(
        clean_series=clean,
        timestamps=ts,
        window_size=5,
        fault_type="impulse",
        fault_params={"fault_rate": 0.05, "magnitude_factor": 10.0, "seed": 42},
    )
    assert res["median_filter"]["metrics"]["mae"] is not None
    assert "plot_svg" in res
    assert "<svg" in res["plot_svg"]


def test_window_size_study():
    clean = [20.0 + i * 0.1 for i in range(80)]
    res = run_window_size_study(clean, window_sizes=[3, 5, 11])
    assert len(res["results"]) == 3
    assert "<svg" in res["plot_svg"]
