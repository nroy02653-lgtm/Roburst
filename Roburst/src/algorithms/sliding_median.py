"""
Sliding-Window Running Median using Two Heaps with Unique Entry Identifiers,
Lazy Deletion, and Periodic Compaction.

Maintains:
- Max-heap (lower half) of size ceil(w/2)
- Min-heap (upper half) of size floor(w/2)

Time Complexity: O(log w) amortized per update, O(1) median query.
Space Complexity: O(w) bounded via periodic compaction.
"""
import collections
import heapq
from typing import Any, Iterable, List, Optional, Union

Number = Union[int, float]


class SlidingWindowMedian:
    """
    Maintains the running median over a sliding window of size w using two heaps.
    Uses unique entry IDs for robust lazy deletion with duplicate handling.
    """

    def __init__(self, window_size: int, partial_window: bool = False):
        if window_size <= 0:
            raise ValueError(f"Window size w must be a positive integer, got {window_size}.")
        self.w = window_size
        self.partial_window = partial_window

        # lower is a max-heap: elements stored as (-val, entry_id)
        self.lower: list[tuple[float, int]] = []
        # upper is a min-heap: elements stored as (val, entry_id)
        self.upper: list[tuple[float, int]] = []

        # Monotonic counter for assigning unique IDs
        self.next_id: int = 0

        # Exact location of each active entry: entry_id -> 'L' | 'R'
        self.heap_location: dict[int, str] = {}

        # Set of expired entry IDs awaiting lazy deletion
        self.deleted_ids: set[int] = set()

        # Active elements count in each heap
        self.size_lower: int = 0
        self.size_upper: int = 0

        # Sliding window history of recent active elements: deque of (val, entry_id)
        self.window_history: collections.deque[tuple[float, int]] = collections.deque()

    def _prune_lower(self) -> None:
        """Discard expired entries from the top of the lower heap."""
        while self.lower and self.lower[0][1] in self.deleted_ids:
            _, item_id = heapq.heappop(self.lower)
            self.deleted_ids.discard(item_id)

    def _prune_upper(self) -> None:
        """Discard expired entries from the top of the upper heap."""
        while self.upper and self.upper[0][1] in self.deleted_ids:
            _, item_id = heapq.heappop(self.upper)
            self.deleted_ids.discard(item_id)

    def _prune(self) -> None:
        """Discard expired entries from both heap roots."""
        self._prune_lower()
        self._prune_upper()

    def _rebalance(self) -> None:
        """Maintain invariants: size_lower == size_upper or size_lower == size_upper + 1."""
        while self.size_lower > self.size_upper + 1:
            self._prune_lower()
            neg_val, item_id = heapq.heappop(self.lower)
            val = -neg_val
            heapq.heappush(self.upper, (val, item_id))
            self.heap_location[item_id] = "R"
            self.size_lower -= 1
            self.size_upper += 1

        while self.size_lower < self.size_upper:
            self._prune_upper()
            val, item_id = heapq.heappop(self.upper)
            heapq.heappush(self.lower, (-val, item_id))
            self.heap_location[item_id] = "L"
            self.size_upper -= 1
            self.size_lower += 1

    def _compact(self) -> None:
        """
        Rebuild heaps directly from active window history when accumulated
        stale elements exceed w. Strictly bounds heap space to O(w).
        """
        active_items = list(self.window_history)
        active_items.sort(key=lambda x: x[0])  # sort by val

        n = len(active_items)
        mid = (n + 1) // 2

        self.lower = [(-val, item_id) for val, item_id in active_items[:mid]]
        self.upper = [(val, item_id) for val, item_id in active_items[mid:]]
        heapq.heapify(self.lower)
        heapq.heapify(self.upper)

        self.size_lower = len(self.lower)
        self.size_upper = len(self.upper)
        self.heap_location = {item_id: "L" for _, item_id in self.lower}
        self.heap_location.update({item_id: "R" for _, item_id in self.upper})
        self.deleted_ids.clear()

    def add(self, val: Number) -> None:
        """Insert a new reading into the sliding window."""
        val = float(val)
        entry_id = self.next_id
        self.next_id += 1

        # Expire oldest reading if window is full
        if len(self.window_history) == self.w:
            _, old_id = self.window_history.popleft()
            self.deleted_ids.add(old_id)
            loc = self.heap_location.pop(old_id, None)
            if loc == "L":
                self.size_lower -= 1
            elif loc == "R":
                self.size_upper -= 1

        self.window_history.append((val, entry_id))

        # Decide which heap to push into
        self._prune_lower()
        if not self.lower or val <= -self.lower[0][0]:
            heapq.heappush(self.lower, (-val, entry_id))
            self.heap_location[entry_id] = "L"
            self.size_lower += 1
        else:
            heapq.heappush(self.upper, (val, entry_id))
            self.heap_location[entry_id] = "R"
            self.size_upper += 1

        self._rebalance()

        # Compaction triggered if stale entries exceed window size w
        if len(self.deleted_ids) > self.w:
            self._compact()

    def median(self) -> Optional[float]:
        """
        Return the current median of active elements in the window.

        Returns None if window has fewer than w elements and partial_window is False.
        """
        active_count = self.size_lower + self.size_upper
        if active_count == 0:
            return None

        if not self.partial_window and active_count < self.w:
            return None

        self._prune()

        if active_count % 2 == 1:
            return float(-self.lower[0][0])
        else:
            return float((-self.lower[0][0] + self.upper[0][0]) / 2.0)

    def current_state(self) -> dict[str, Any]:
        """Diagnostic state inspection."""
        return {
            "window_size": self.w,
            "active_elements": self.size_lower + self.size_upper,
            "lower_heap_total": len(self.lower),
            "lower_heap_active": self.size_lower,
            "upper_heap_total": len(self.upper),
            "upper_heap_active": self.size_upper,
            "stale_entries": len(self.deleted_ids),
        }


def compute_sliding_medians(
    stream: Iterable[Number],
    window_size: int,
    partial_window: bool = False,
) -> list[float]:
    """
    Process an entire sequence and return the sliding-window medians.

    If partial_window is False, returns len(stream) - window_size + 1 elements
    (starting from index window_size - 1).
    """
    swm = SlidingWindowMedian(window_size=window_size, partial_window=partial_window)
    medians: list[float] = []

    for item in stream:
        swm.add(item)
        med = swm.median()
        if med is not None:
            medians.append(med)

    return medians
