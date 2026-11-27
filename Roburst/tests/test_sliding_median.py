import random
import pytest
from src.algorithms.sliding_median import SlidingWindowMedian, compute_sliding_medians


def _naive_sliding_median(data: list[float], w: int) -> list[float]:
    """Independent reference implementation using window slicing and sorting."""
    medians = []
    for i in range(len(data) - w + 1):
        window = sorted(data[i : i + w])
        if w % 2 == 1:
            med = float(window[w // 2])
        else:
            med = float((window[w // 2 - 1] + window[w // 2]) / 2.0)
        medians.append(med)
    return medians


def test_invalid_window_size():
    with pytest.raises(ValueError):
        SlidingWindowMedian(0)
    with pytest.raises(ValueError):
        SlidingWindowMedian(-5)


def test_odd_window_size():
    data = [1.0, 3.0, -1.0, -3.0, 5.0, 3.0, 6.0, 7.0]
    w = 3
    result = compute_sliding_medians(data, w)
    expected = _naive_sliding_median(data, w)
    assert len(result) == len(expected)
    for r, e in zip(result, expected):
        assert abs(r - e) < 1e-9


def test_even_window_size():
    data = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]
    w = 4
    result = compute_sliding_medians(data, w)
    expected = _naive_sliding_median(data, w)
    assert len(result) == len(expected)
    for r, e in zip(result, expected):
        assert abs(r - e) < 1e-9


def test_duplicate_elements_in_window():
    data = [2.0, 2.0, 2.0, 2.0, 5.0, 2.0, 2.0, 7.0, 2.0]
    w = 3
    result = compute_sliding_medians(data, w)
    expected = _naive_sliding_median(data, w)
    assert result == expected


def test_window_size_one():
    data = [10.0, -5.0, 3.14, 2.71]
    result = compute_sliding_medians(data, 1)
    assert result == data


def test_partial_window_mode():
    swm = SlidingWindowMedian(window_size=3, partial_window=True)
    # [5] -> median 5
    swm.add(5.0)
    assert swm.median() == 5.0
    # [5, 1] -> median 3.0 (even length 2)
    swm.add(1.0)
    assert swm.median() == 3.0
    # [5, 1, 9] -> median 5.0
    swm.add(9.0)
    assert swm.median() == 5.0
    # Window slides: [1, 9, 2] -> median 2.0
    swm.add(2.0)
    assert swm.median() == 2.0


def test_random_stream_against_naive():
    rng = random.Random(999)
    stream = [rng.uniform(-500.0, 500.0) for _ in range(1000)]

    for w in [2, 3, 5, 10, 11, 25, 30]:
        actual = compute_sliding_medians(stream, w)
        expected = _naive_sliding_median(stream, w)
        assert len(actual) == len(expected)
        for act, exp in zip(actual, expected):
            assert abs(act - exp) < 1e-9


def test_compaction_memory_bounded():
    """Verify that heaps do not grow unbounded when processing 5000 items with w=10."""
    swm = SlidingWindowMedian(window_size=10)
    for i in range(5000):
        swm.add(float(i % 100))

    state = swm.current_state()
    # Heap sizes should remain tightly bounded around 2*w
    assert state["lower_heap_total"] + state["upper_heap_total"] <= 30
    assert state["active_elements"] == 10
