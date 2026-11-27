# Experimental Methodology & Algorithmic Rigor

## 1. Selection Algorithm Design & Analysis

### 1.1 Sort-then-Pick
Sort-then-pick sorts a copy of array $A$ of size $n$ using Timsort ($O(n \log n)$ worst-case) and returns $A[k-1]$. Because Python's sort is implemented in optimized C with minimal per-element overhead, it serves as a formidable baseline for moderate input sizes ($n < 10^4$).

### 1.2 Randomized Quickselect
Randomized Quickselect operates by selecting a random pivot uniformly from $[left, right]$:
1. Swap pivot with $A[right]$.
2. Partition array using Dutch National Flag 3-way partitioning:
   - Elements $< p$
   - Elements $== p$
   - Elements $> p$
3. By grouping duplicates together, the partition avoids worst-case quadratic degradation on duplicate-dense streams (e.g. integer ADC readings).
4. An iterative loop eliminates deep recursion stacks, bounding space to $O(1)$ auxiliary.

### 1.3 Median-of-Medians (BFPRT / CLRS SELECT)
The deterministic algorithm partitions input into $\lceil n/5 \rceil$ blocks of 5 elements:
1. Each group of $\le 5$ is sorted directly.
2. The medians of all groups are gathered into array $M$.
3. The true median of $M$ is computed recursively: $p = \text{SELECT}(M, \lceil |M|/2 \rceil)$.
4. The array is partitioned around $p$. At least half of the group medians are $\ge p$, and each contributes 3 elements $\ge p$. Hence at least:
   $$3 \left( \lceil \frac{1}{2} \lceil \frac{n}{5} \rceil \rceil - 2 \right) \ge \frac{3n}{10} - 6$$
   elements are $\ge p$, and symmetrically at least $\frac{3n}{10} - 6$ elements are $\le p$.
5. The remaining partition has size at most $\frac{7n}{10} + 6$, yielding recurrence:
   $$T(n) \le T(\lceil n/5 \rceil) + T(7n/10 + 6) + \Theta(n) \implies T(n) = \Theta(n).$$

---

## 2. Sliding-Window Running Median

### 2.1 Invariants
- Max-heap $L$ stores the lower $\lceil w/2 \rceil$ active elements.
- Min-heap $R$ stores the upper $\lfloor w/2 \rfloor$ active elements.
- $\max(L) \le \min(R)$.
- $|L| - |R| \in \{0, 1\}$.

### 2.2 Lazy Deletion with Compaction
Direct element removal from a binary heap requires $O(w)$ search. Instead:
- When element $x$ slides out of window, record $x$ in a hash map `stale_counts[x] += 1`.
- Decrement the active counter of the corresponding heap.
- When an expired element appears at the top of either heap, pop it immediately.
- **Compaction**: When total elements in heaps exceed $2 \times w$, rebuild both heaps from active window items in $O(w)$ time. This guarantees amortized $O(\log w)$ per window update and strictly bounds space to $O(w)$.

---

## 3. Sensor Fault Models

1. **Impulse Outliers**: Simulates ADC transmission dropouts or EMI spikes. Readings are replaced with probability $p \in [0.01, 0.20]$ by $\mu \pm M \times \sigma$.
2. **Stuck-at Faults**: Simulates transducer sensor freezes. Sensor output remains locked at value $V_{stuck}$ for duration $D$.
3. **Additive Noise Spikes**: Pulse perturbations added to existing readings: $x_i' = x_i + \Delta_i$.
