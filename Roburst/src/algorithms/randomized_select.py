"""
Randomized Quickselect Algorithm.
Expected Time: O(n), Worst-case: O(n^2), Space: O(n) for copy, O(1) auxiliary (iterative).
"""
import random
from typing import Optional, Sequence, Union

Number = Union[int, float]


def randomized_select(data: Sequence[Number], k: int, seed: Optional[int] = None) -> float:
    """
    Select the k-th smallest element from data using Randomized Quickselect (1-indexed k).

    Uses an iterative 3-way partition (Dutch National Flag) to handle duplicates
    cleanly and avoid Python recursion depth limits.

    Args:
        data: Sequence of numerical values.
        k: 1-indexed order statistic (1 <= k <= len(data)).
        seed: Optional integer seed for reproducibility.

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

    rng = random.Random(seed)
    # Work on a mutable copy to preserve the original array
    arr = [float(x) for x in data]

    # Convert to 0-indexed target
    target_idx = k - 1
    left = 0
    right = n - 1

    while left <= right:
        if left == right:
            return arr[left]

        # Choose random pivot index and swap with right
        pivot_idx = rng.randint(left, right)
        pivot_val = arr[pivot_idx]

        # 3-way partition around pivot_val:
        # arr[left..lt-1] < pivot_val
        # arr[lt..gt] == pivot_val
        # arr[gt+1..right] > pivot_val
        lt = left
        gt = right
        i = left
        while i <= gt:
            if arr[i] < pivot_val:
                arr[lt], arr[i] = arr[i], arr[lt]
                lt += 1
                i += 1
            elif arr[i] > pivot_val:
                arr[gt], arr[i] = arr[i], arr[gt]
                gt -= 1
            else:
                i += 1

        # Check where the target index falls
        if target_idx < lt:
            right = lt - 1
        elif target_idx > gt:
            left = gt + 1
        else:
            return arr[target_idx]

    return arr[target_idx]
