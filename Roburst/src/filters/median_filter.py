"""
Sliding-Window Median Filter using Two-Heap Engine.
"""
from typing import List, Sequence, Union
from src.algorithms.sliding_median import compute_sliding_medians

Number = Union[int, float]


def apply_median_filter(
    stream: Sequence[Number],
    window_size: int,
    partial_window: bool = False,
) -> List[float]:
    """
    Apply a sliding-window median filter to a sensor stream.

    Args:
        stream: Sequence of numerical readings.
        window_size: Size of sliding window w.
        partial_window: If True, produces outputs for initial partial windows.
                        If False, produces output once w readings are collected.

    Returns:
        List of median-filtered values.
    """
    return compute_sliding_medians(stream, window_size=window_size, partial_window=partial_window)
