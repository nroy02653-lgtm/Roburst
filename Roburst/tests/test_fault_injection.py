import numpy as np
import pytest
from src.experiments.fault_injection import (
    inject_impulse_outliers,
    inject_stuck_at_fault,
    inject_noise_spikes,
    inject_faults,
)


def test_impulse_outliers_reproducibility():
    series = [20.0 + i * 0.1 for i in range(100)]
    corrupted_1, mask_1, meta_1 = inject_impulse_outliers(series, fault_rate=0.1, seed=42)
    corrupted_2, mask_2, meta_2 = inject_impulse_outliers(series, fault_rate=0.1, seed=42)

    assert np.array_equal(corrupted_1, corrupted_2)
    assert np.array_equal(mask_1, mask_2)
    assert meta_1["fault_count"] > 0
    # Original series must be unchanged
    assert series[0] == 20.0


def test_different_seeds_produce_different_faults():
    series = [20.0 + i * 0.1 for i in range(100)]
    _, mask_1, _ = inject_impulse_outliers(series, fault_rate=0.1, seed=42)
    _, mask_2, _ = inject_impulse_outliers(series, fault_rate=0.1, seed=99)

    assert not np.array_equal(mask_1, mask_2)


def test_stuck_at_fault():
    series = [10.0 + i for i in range(50)]
    corrupted, mask, meta = inject_stuck_at_fault(
        series, start_idx=10, duration=15, stuck_value=999.0
    )

    assert np.all(corrupted[10:25] == 999.0)
    assert np.all(mask[10:25])
    assert not np.any(mask[:10])
    assert not np.any(mask[25:])


def test_noise_spikes():
    series = [50.0] * 100
    corrupted, mask, meta = inject_noise_spikes(series, fault_rate=0.2, seed=42)
    assert meta["fault_count"] > 0
    for idx, is_fault in enumerate(mask):
        if is_fault:
            assert corrupted[idx] != 50.0
        else:
            assert corrupted[idx] == 50.0
