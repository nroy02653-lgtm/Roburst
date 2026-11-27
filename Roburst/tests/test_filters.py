import pytest
from src.filters.median_filter import apply_median_filter
from src.filters.mean_filter import apply_mean_filter
from src.experiments.accuracy_metrics import compute_accuracy_metrics


def test_filters_alignment():
    stream = [10.0, 20.0, 30.0, 40.0, 50.0, 60.0]
    w = 3
    med = apply_median_filter(stream, window_size=w)
    avg = apply_mean_filter(stream, window_size=w)

    # Both must produce len(stream) - w + 1 items
    assert len(med) == 4
    assert len(avg) == 4

    # Window 0: [10, 20, 30] -> med=20, mean=20
    assert med[0] == 20.0
    assert avg[0] == 20.0

    # Window 1: [20, 30, 40] -> med=30, mean=30
    assert med[1] == 30.0
    assert avg[1] == 30.0


def test_outlier_resilience():
    # Stream with a single massive impulse spike at index 2
    clean_stream = [10.0, 10.2, 10.1, 10.3, 10.0, 9.9, 10.1]
    corrupted_stream = [10.0, 10.2, 5000.0, 10.3, 10.0, 9.9, 10.1]
    w = 3

    clean_med = apply_median_filter(clean_stream, w)
    corrupt_med = apply_median_filter(corrupted_stream, w)
    corrupt_mean = apply_mean_filter(corrupted_stream, w)

    med_metrics = compute_accuracy_metrics(corrupt_med, clean_med)
    mean_metrics = compute_accuracy_metrics(corrupt_mean, clean_med)

    # Median filter should completely reject the single impulse outlier in odd window of size 3!
    assert med_metrics["mae"] < 0.2
    # Mean filter should be heavily skewed
    assert mean_metrics["mae"] > 500.0
