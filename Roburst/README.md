# Robust Statistics on Sensor Streams: Efficient Median Computation and Fault-Resilient Filtering

An academically rigorous, full-stack Algorithm Design and Analysis web application for evaluating order-statistic selection algorithms and stream-processing median filters on real-world IoT sensor networks.

---

## 1. Project Overview & Research Questions

Sensor networks deployed in environmental monitoring and industrial IoT often experience transmission dropouts, ADC spikes, electromagnetic interference, and transducer freezes. While classical linear filters (such as moving averages) possess a **0% breakdown point**—where a single aberrant reading can skew the output arbitrarily—robust estimators such as the **median filter** possess a **50% breakdown point**, discarding up to $\lfloor (w-1)/2 \rfloor$ outliers in a window of size $w$.

This system investigates three core algorithmic research questions:
1. **RQ1 (Performance Crossover)**: At what data sizes $n$ does guaranteed worst-case linear selection (Median-of-Medians / BFPRT) outperform simpler methods like Randomized Quickselect or optimized library sorting ($\Theta(n \log n)$)?
2. **RQ2 (Fault Resilience)**: Quantitatively, how much more resilient is sliding-window median filtering compared to mean filtering under varying rates of synthetic sensor faults (impulse noise, stuck-at freezes, and additive spikes)?
3. **RQ3 (Window Size Trade-offs)**: How does sliding-window scale $w$ influence per-update latency ($O(\log w)$ via balanced dual heaps) versus fault suppression and sensitivity to genuine signal shifts?

---

## 2. Core Modules & Algorithmic Specifications

### Module A — Selection Algorithm Laboratory
Implements and benchmarks three independent selection algorithms to find the $k$-th smallest element ($1 \le k \le n$) without library shortcuts:
- **Sort-then-Pick (`sort_select.py`)**: Copies input and sorts ascending using Timsort. Time: $\Theta(n \log n)$, Space: $O(n)$ copy. Highly optimized C routines make it competitive for $n < 10^4$.
- **Randomized Quickselect (`randomized_select.py`)**: Iterative 3-way partition (Dutch National Flag) around a uniformly chosen random pivot. Time: Expected $\Theta(n)$ ($E[T(n)] \le 4n$), Worst-case: $O(n^2)$. Space: $O(1)$ auxiliary.
- **Median-of-Medians Deterministic Selection (`median_of_medians.py`)**: CLRS SELECT / BFPRT algorithm. Partitions into groups of 5, recursively computes the median of medians as a guaranteed balanced pivot, and performs 3-way partition. Recurrence:
  $$T(n) \le T(\lceil n/5 \rceil) + T(7n/10 + 6) + O(n) \implies T(n) = \Theta(n)$$
  Guarantees worst-case linear time, though constant factor overhead is higher.

### Module B — Sliding-Window Sensor Stream Processing
Implements a continuous running median over a sliding window of size $w$ using two heaps:
- **Max-Heap $L$**: Maintains $\lceil w/2 \rceil$ smallest active elements.
- **Min-Heap $R$**: Maintains $\lfloor w/2 \rfloor$ largest active elements.
- **Unique Entry Identifiers & Lazy Deletion**: Every reading receives a unique integer ID, resolving duplicate value ambiguities. Expired items leaving the window are marked as stale and lazily popped when reaching heap roots.
- **Periodic Heap Compaction**: Whenever stale entries exceed window size $w$, heaps are rebuilt from active history in $O(w)$ time, strictly bounding memory to $O(w)$.
- **Time Complexity**: $O(\log w)$ per insertion, $O(\log w)$ per deletion amortized, $O(1)$ median query.
- **Filter Baselines**: Compared directly against an $O(1)$ running sum moving average filter across identical windows.

---

## 3. Visual Design System

The web application strictly adheres to the **Adcker Editorial Brutalist** design specification in `DESIGN.md`:
- **Strict Monochrome Palette**:
  - Bone Canvas: `#efedea` (warm museum paper background)
  - Ink Black: `#191919` (high-contrast typography and structural borders)
  - Stone Veil: `#e3e1de` (subtle secondary surface variation and gridlines)
  - Zero chromatic accents (no blues, reds, greens, or purples).
- **Brutalist Geometry**: 0px border-radius, zero drop shadows, zero glows, completely flat surfaces.
- **Editorial Typography**: Large headline scale, high line spacing, underlined interactive text links.
- **Monochrome Matplotlib Visualizations**: High-contrast vector SVG and PNG plots using distinct line patterns (`solid`, `dashed`, `dotted`, `dashdot`) and markers (`o`, `s`, `^`, `x`).

---

## 4. Repository Structure

```text
moosamin/
├── app.py                         # Flask application factory and entry point
├── config.py                      # Application configuration, paths, constants
├── requirements.txt               # Pinned Python package dependencies
├── README.md                      # Academic documentation and execution guide
├── DESIGN.md                      # Adcker editorial brutalist style reference
├── pytest.ini                     # Pytest configuration
│
├── docs/
│   ├── PROJECT_REPORT.md          # Full academic project report (18 pages)
│   ├── methodology.md             # Algorithmic recurrences and fault models
│   └── implementation_notes.md    # Two-heap analysis and team responsibilities
│
├── scripts/
│   ├── generate_samples.py        # Generates authentic sample sensor datasets
│   └── download_datasets.py       # Downloads full UCI and Intel Lab archives
│
├── src/
│   ├── algorithms/
│   │   ├── sort_select.py         # Sort-then-Pick (O(n log n))
│   │   ├── randomized_select.py   # Randomized Quickselect (Expected O(n))
│   │   ├── median_of_medians.py   # Deterministic SELECT (Worst O(n))
│   │   └── sliding_median.py      # Dual-heap sliding window median with compaction
│   │
│   ├── filters/
│   │   ├── median_filter.py       # Sliding-window median filter
│   │   └── mean_filter.py         # Running mean filter (O(1) update)
│   │
│   ├── data/
│   │   ├── loaders.py             # UCI Air Quality & Intel Lab parsers
│   │   ├── preprocessing.py       # -200 sentinel handling, strategies, alignment
│   │   ├── validation.py          # Upload validation and schema checking
│   │   └── dataset_registry.py    # Dataset discovery and registry
│   │
│   ├── experiments/
│   │   ├── fault_injection.py     # Impulse, Stuck-at, and Noise Spike injectors
│   │   ├── benchmarking.py        # Micro-benchmarks with nanosecond timing
│   │   ├── accuracy_metrics.py    # MAE, RMSE, Max Deviation calculations
│   │   └── experiment_runner.py   # Pipeline runner and experiment coordinator
│   │
│   └── visualization/
│       └── plot_generator.py      # Monochrome Matplotlib generator (SVG & PNG)
│
├── routes/
│   ├── main_routes.py             # Web page render routes (5 pages)
│   ├── dataset_routes.py          # /api/datasets, /api/datasets/preview, /upload
│   ├── selection_routes.py        # /api/selection/run, /api/selection/export
│   ├── streaming_routes.py        # /api/stream/run, /api/stream/export
│   └── experiment_routes.py       # /api/benchmark/run, /window-study, /export
│
├── templates/
│   ├── base.html                  # Base brutalist template and navigation
│   ├── index.html                 # Page 1: Project Overview & Research Questions
│   ├── selection.html             # Page 2: Selection Algorithm Laboratory
│   ├── filtering.html             # Page 3: Sliding-Window Sensor Analysis
│   ├── experiments.html           # Page 4: Benchmark Dashboard & Parameter Sweeps
│   └── methodology.html           # Page 5: Formal Theory, Heaps, and References
│
├── static/
│   ├── css/style.css              # Adcker editorial brutalist styling
│   └── js/
│       ├── main.js                # Common AJAX, alerts, download triggers
│       ├── selection.js           # Selection laboratory interactive controller
│       ├── filtering.js           # Streaming filter interactive controller
│       └── experiments.js         # Benchmark and window study controller
│
├── data/
│   ├── raw/                       # Raw sensor datasets (UCI & Intel Lab samples)
│   ├── processed/                 # Cached cleaned series
│   └── results/                   # Benchmark CSV and JSON export files
│
└── tests/
    ├── test_selection.py          # Unit tests for selection algorithms
    ├── test_sliding_median.py     # Unit tests for two-heap sliding median
    ├── test_filters.py            # Unit tests for filters and outlier resilience
    ├── test_fault_injection.py    # Unit tests for synthetic fault models
    ├── test_datasets.py           # Unit tests for data loaders and sentinels
    ├── test_experiments.py       # Unit tests for benchmarking harness
    └── test_integration.py        # End-to-end integration tests for web APIs
```

---

## 5. Installation and Execution

### Prerequisites
- Python 3.11 or newer (Python 3.12+ recommended).
- `uv` (recommended) or standard `python3 -m venv`.

### Step 1: Environment Setup
Using `uv`:
```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt
```
Or using standard `pip`:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Step 2: Sample Datasets Generation
The repository bundles representative sample subsets out-of-the-box (`uci_air_quality_sample.csv` and `intel_lab_sample.txt`). To re-generate them at any time:
```bash
python scripts/generate_samples.py
```

To download the full official UCI and Intel Lab archives (optional, network access required):
```bash
python scripts/download_datasets.py
```

### Step 3: Launch Web Application
```bash
python app.py
```
Open your browser and navigate to:
```
http://localhost:5000
```

---

## 6. Automated Testing

Run the full automated test suite (56 tests covering algorithms, heaps, loaders, filters, benchmarks, and HTTP routes):
```bash
pytest tests/ -v
```

---

## 7. Team Organization & Functional Roles

This project was developed for a three-member team:
- **Member A (Algorithm Engineering & Data Structures)**:
  - Implemented `sort_select`, `randomized_select`, and `median_of_medians_select`.
  - Implemented `SlidingWindowMedian` two-heap structure with lazy deletion, unique IDs, and periodic compaction.
  - Authored unit test suites `test_selection.py` and `test_sliding_median.py`.
- **Member B (Data Ingestion & Empirical Experiments)**:
  - Implemented UCI Air Quality and Intel Berkeley Lab loaders with `-200` sentinel handling.
  - Developed synthetic fault injection models (impulse outliers, stuck-at faults, noise spikes).
  - Developed micro-benchmarking harness with nanosecond timing and accuracy metrics (MAE, RMSE, Max Deviation).
  - Authored `test_datasets.py`, `test_filters.py`, and `test_fault_injection.py`.
- **Member C (Web Architecture & Visual Design)**:
  - Designed the 5-page editorial brutalist web interface conforming to `DESIGN.md`.
  - Implemented Flask blueprints, REST API endpoints, and CSV/JSON export handlers.
  - Implemented monochromatic Matplotlib SVG and PNG plot generator.
  - Authored `test_integration.py` and project documentation.

---

## 8. Reproducibility

- **Fixed Random Seeds**: All stochastic processes (Randomized Quickselect pivot selection, synthetic fault injections) utilize explicit random seeds (`seed=42` default) to guarantee bit-level reproducible results.
- **High-Resolution Microbenchmarking**: Benchmarks utilize `time.perf_counter_ns()` with multiple warmup runs, strictly isolating algorithmic execution from dataset loading and disk I/O.
- **Exportable Artifacts**: Every experiment output (selection table, streaming comparison, runtime benchmarks) can be downloaded directly as CSV or JSON for independent verification.
