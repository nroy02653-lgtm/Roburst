# Robust Statistics on Sensor Streams: Project Report
## Median Filtering and Efficient Selection Algorithms

### Abstract
This project investigates efficient algorithms for selecting order statistics (particularly the median) from sensor data streams, and examines the robustness of median filtering against sensor faults. We implement three selection methods (sort-then-pick, randomized Quickselect, and the deterministic median-of-medians) and a two-heap sliding-window median filter. Using real-world datasets (UCI Air Quality and Intel Berkeley sensor data) and controlled fault injection, we compare performance (runtime) and robustness (accuracy under outliers) between methods and against a mean filter baseline. We analyze algorithmic complexity (expected and worst-case), conduct experiments to observe runtime crossovers, and study how window size and fault level affect filtering. A reproducible Python implementation with runtime plots, accuracy tables, and a minimalistic monochrome web UI (guided by the provided DESIGN.md) are delivered. Preliminary hypotheses: randomized select will outperform median-of-medians for moderate $n$ due to overhead; sliding-window median achieves amortized $O(n \log w)$ time; and the median filter should markedly reduce outlier impact compared to the mean (median has 50% breakdown, mean 0%).

**Keywords:** median, selection algorithm, Quickselect, median-of-medians, sliding window, running median, two heaps, robust statistics, sensor data, outliers, fault injection, performance analysis, data visualization, web UI design.

---

### 1. Introduction and Motivation
Sensor networks generate continuous streams of data (e.g. temperature, pollutant levels) in applications like IoT monitoring. Because sensors often experience noise, drift, or sporadic faults, robust statistics such as the median are favored over averages. The median filter is widely used to mitigate impulse noise: taking the median over a window of recent readings tends to ignore occasional extreme values that would skew a mean filter. In addition to filtering, one often needs the $k$-th smallest (e.g. median) of a finite dataset. Naively sorting takes $O(n \log n)$, but specialized selection algorithms can find the median in linear time on average (randomized Quickselect) or even worst-case (deterministic "median-of-medians").

This project has two intertwined parts:
1. **Algorithm Analysis**: implementing and comparing three selection algorithms (sort-and-pick, randomized Quickselect, and median-of-medians) for static data.
2. **Stream Processing**: computing the running median over a sliding window using a two-heap data structure, and comparing median-based filtering against mean filtering under injected sensor faults.

We use real datasets (UCI Air Quality and Intel Lab) and create injected-fault versions to simulate outliers. We ask: When do worst-case linear-time methods pay off? How well does a median filter suppress faults compared to a mean filter?

---

### 2. Problem Statement
- **Static selection problem**: Given $n$ sensor readings $x_1, \dots, x_n$, compute the $k$-th smallest (e.g. the median when $k = \lceil n/2 \rceil$).
- **Streaming median**: Given a (potentially infinite) sensor stream, maintain the median of the most recent $w$ values (sliding window of size $w$) as new readings arrive.

---

### 3. Objectives and Scope
1. Implement selection methods:
   - Sort-then-pick: Sort readings in non-decreasing order and index $A[k-1]$.
   - Randomized Quickselect: Randomized pivot partition with expected $O(n)$ time.
   - Median-of-Medians: Deterministic selection (CLRS SELECT) with guaranteed worst-case $O(n)$ time.
2. Implement running median: Two-heap structure (max-heap $L$, min-heap $R$) supporting updates in amortized $O(\log w)$ time with lazy deletion and heap compaction.
3. Accuracy checks: Cross-check computed medians against sorted-array ground truth.
4. Performance benchmarking: Runtime vs $n$ plots and empirical crossover identification.
5. Fault robustness: Injected-fault evaluation (impulse outliers, stuck-at, noise spikes) comparing median filter vs mean filter.
6. Monochrome UI: Adcker editorial brutalist design conforming strictly to `DESIGN.md`.

---

### 4. Research Questions
- **RQ1 (Performance Crossover)**: At what data sizes does the guaranteed worst-case linear-time SELECT (median-of-medians) outperform simpler methods like Quickselect or library sort?
- **RQ2 (Robustness of Median Filter)**: How resilient is median filtering to sensor faults compared to mean filtering under varying rates of injected faults?
- **RQ3 (Window Size Effects)**: How does sliding window size $w$ affect median filter performance, runtime per update, and fault tolerance?

---

### 5. Theoretical Background & Complexity
| Algorithm | Expected Time | Worst-Case Time | Space Complexity | Notes |
|:---|:---:|:---:|:---:|:---|
| **Sort-then-Pick** | $\Theta(n \log n)$ | $\Theta(n \log n)$ | $O(n)$ | Highly optimized library routines; fast on small $n$. |
| **Randomized Quickselect** | $\Theta(n)$ | $O(n^2)$ | $O(1)$ aux (iterative) | Extremely fast in practice ($E[T(n)] \le 4n$). |
| **Median-of-Medians** | $\Theta(n)$ | $\Theta(n)$ | $O(n)$ recursion stack | $T(n) \le T(n/5) + T(7n/10) + O(n)$; higher constant factor. |
| **Two-Heap Running Median** | $O(n \log w)$ | $O(n \log w)$ | $O(w)$ bounded | $O(\log w)$ per insertion/deletion amortized, $O(1)$ query. |
| **Running Mean Filter** | $O(n)$ | $O(n)$ | $O(w)$ | $O(1)$ per update via running sum; 0% breakdown point. |

---

### 6. Fault Injection Models
- **Impulse Outliers**: Randomly replaces sensor readings with probability $p$ with extreme spikes.
- **Stuck-at Faults**: Simulates sensor hardware freeze over a duration $D$.
- **Additive Noise Spikes**: Gaussian pulse disturbance added to selected measurements.

### 7. Evaluation Metrics
$$\text{MAE} = \frac{1}{N} \sum_{i=1}^N |\hat{m}_i - m_i^*|$$
$$\text{RMSE} = \sqrt{\frac{1}{N} \sum_{i=1}^N (\hat{m}_i - m_i^*)^2}$$
$$\text{MaxDev} = \max_{1 \le i \le N} |\hat{m}_i - m_i^*|$$
where $\hat{m}_i$ is the filtered value and $m_i^*$ is the clean baseline median of the same window.
