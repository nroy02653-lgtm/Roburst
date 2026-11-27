"""
Sliding-Window Running Mean (Moving Average) Filter.
Time Complexity: O(1) per update using a running sum.
"""
import collections
from typing import List, Sequence, Union

Number = Union[int, float]


def apply_mean_filter(
    stream: Sequence[Number],
    window_size: int,
    partial_window: bool = False,
) -> List[float]:
    """
    Apply a sliding-window mean filter to a sensor stream.

    Args:
        stream: Sequence of numerical readings.
        window_size: Size of sliding window w.
        partial_window: If True, produces outputs for initial partial windows.
                        If False, produces output once w readings are collected.

    Returns:
        List of mean-filtered values.
    """
    if window_size <= 0:
        raise ValueError(f"Window size w must be a positive integer, got {window_size}.")

    means: List[float] = []
    window = collections.deque()
    running_sum = 0.0

    for item in stream:
        val = float(item)
        if len(window) == window_size:
            old_val = window.popleft()
            running_sum -= old_val

        window.append(val)
        running_sum += val

        if len(window) == window_size or partial_window:
            means.append(running_sum / len(window))

    return means
