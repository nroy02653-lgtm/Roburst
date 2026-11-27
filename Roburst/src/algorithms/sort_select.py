"""
Sort-then-Pick Selection Algorithm.
Complexity: O(n log n) time, O(n) space.
"""
from typing import Sequence, Union

Number = Union[int, float]


def sort_select(data: Sequence[Number], k: int) -> float:
    """
    Select the k-th smallest element from data using full sorting (1-indexed k).

    Args:
        data: Sequence of numerical values (integers or floats).
        k: 1-indexed order statistic (1 <= k <= len(data)).

    Returns:
        The k-th smallest numerical value.

    Raises:
        ValueError: If data is empty or k is outside [1, len(data)].
    """
    n = len(data)
    if n == 0:
        raise ValueError("Cannot select from an empty dataset.")
    if not 1 <= k <= n:
        raise ValueError(f"Order statistic k must be between 1 and {n}, got {k}.")

    # Create a copy to preserve the original sequence
    sorted_copy = sorted(data)
    return float(sorted_copy[k - 1])
