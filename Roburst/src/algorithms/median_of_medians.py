"""
Median-of-Medians (BFPRT / CLRS SELECT) Algorithm.
Guaranteed Worst-Case Time: O(n), Space: O(n) for copies / recursion stack.
"""
from typing import Sequence, Union

Number = Union[int, float]


def _median_of_five(arr: list[float], left: int, right: int) -> float:
    """Find the median of a small slice arr[left..right] (at most 5 elements)."""
    sub = sorted(arr[left : right + 1])
    return sub[(len(sub) - 1) // 2]


def _select(arr: list[float], left: int, right: int, target_idx: int) -> float:
    """
    Recursive core of Median-of-Medians selection on arr[left..right].
    target_idx is 0-indexed within the global arr.
    """
    length = right - left + 1
    if length <= 5:
        # Base case: sort small sub-array directly
        sub = sorted(arr[left : right + 1])
        return sub[target_idx - left]

    # Divide arr[left..right] into groups of 5 and collect medians
    medians: list[float] = []
    for i in range(left, right + 1, 5):
        group_right = min(i + 4, right)
        medians.append(_median_of_five(arr, i, group_right))

    # Recursively find median of medians
    median_of_medians_pivot = _select(medians, 0, len(medians) - 1, (len(medians) - 1) // 2)

    # 3-way partition arr[left..right] around median_of_medians_pivot
    lt = left
    gt = right
    i = left
    while i <= gt:
        if arr[i] < median_of_medians_pivot:
            arr[lt], arr[i] = arr[i], arr[lt]
            lt += 1
            i += 1
        elif arr[i] > median_of_medians_pivot:
            arr[gt], arr[i] = arr[i], arr[gt]
            gt -= 1
        else:
            i += 1

    # Check partition boundaries against target_idx
    if target_idx < lt:
        return _select(arr, left, lt - 1, target_idx)
    elif target_idx > gt:
        return _select(arr, gt + 1, right, target_idx)
    else:
        return arr[target_idx]


def median_of_medians_select(data: Sequence[Number], k: int) -> float:
    """
    Select the k-th smallest element using deterministic Median-of-Medians (1-indexed k).

    Args:
        data: Sequence of numerical values.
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

    arr = [float(x) for x in data]
    return _select(arr, 0, n - 1, k - 1)
