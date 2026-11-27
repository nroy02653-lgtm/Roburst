# Implementation Notes: Team Organization & Reproducibility

## 1. Team Allocation & Responsibilities
This project was engineered for a three-member team:
- **Member A (Algorithms & Streaming Data Structures)**: Core selection engines (`sort_select`, `randomized_select`, `median_of_medians`) and dual-heap sliding window median with compaction.
- **Member B (Data Ingestion & Empirical Benchmarking)**: UCI Air Quality and Intel Lab dataset parsers, fault injection models, and benchmarking harness.
- **Member C (Visual Design & Full-Stack Web Architecture)**: Flask API routes, Adcker brutalist monochrome UI (`DESIGN.md`), and Matplotlib monochrome plot generation.

## 2. Environment & Reproducibility
- **Python Version**: 3.11+ (tested on Python 3.12 / 3.14).
- **Random Seeds**: Configured globally with default seed `42` to guarantee exact deterministic replication of benchmarks and fault simulations.
- **Microbenchmark Timing**: Timers utilize `time.perf_counter_ns()` with multiple warmup runs, measuring purely algorithm execution and strictly isolating dataset loading and I/O.
