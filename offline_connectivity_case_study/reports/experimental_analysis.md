# Experimental Analysis
**Case Study 64: Offline Connectivity After Edge Removals** | **Name:** Pratik Swain (`150096725184`) | **College:** ITM Skills University, Kharghar | **Course:** BTech (CSE), Batch `2025-2029` | **Subject:** DSA-II | **Report:** [`case_study_report.pdf`](./case_study_report.pdf)

## 1. Correctness Validation Results

Before running any performance measurements, both `solve_reverse_dsu` and `solve_bfs` were validated across:

1. **12 Structured Deterministic Test Cases** (plus sub-cases and JSON verification, 15 checks total in [`test_cases.py`](../test_cases.py)):
   - Empty graph (`N=0`) and minimal no-edge graph (`N=2`)
   - Single vertex (`N=1`)
   - Two connected vertices
   - Fully connected chain (including the exact Section 3 specification input)
   - Disconnected multi-component graph
   - Bridge edge removal
   - Non-bridge cycle edge removal
   - Multiple progressive removals
   - Parallel edges and repeated removals of already-absent edges
   - Removing all edges
   - Large deterministic 500-vertex dual-cycle bridge graph
   - Boundary vertices (`0` and `N-1`)
   - **Result:** All 15/15 checks printed `PASS`.

2. **Random Differential Testing** ([`random_testing.py`](../random_testing.py)):
   - **Parameters:** 100 random graphs (`N` in `[1, 40]`, `M` in `[0, 120]`, `Q` in `[0, M+5]`, fixed `seed = 42`), including parallel edges, reversed endpoint pairs, and absent-edge removals.
   - **Result:** `100/100` random trials produced identical outputs between Reverse DSU and BFS (`PASS`).

### Deterministic & Differential Test Summary Table

| Test ID & Scenario | $N$ | $Q$ | Expected Output | DSU == BFS | Status |
| :--- | :---: | :---: | :--- | :---: | :---: |
| Test 1A: Empty graph (no ops) | 0 | 0 | `[]` | True | PASS |
| Test 1B: Minimal graph (no edges) | 2 | 1 | `[False]` | True | PASS |
| Test 2: Single vertex self-query | 1 | 1 | `[True]` | True | PASS |
| Test 3: Two connected vertices | 2 | 1 | `[False]` | True | PASS |
| Test 4A: Specification chain (`N=5`) | 5 | 3 | `[False, False, False]` | True | PASS |
| Test 4B: Chain True-to-False | 5 | 3 | `[True, False, False]` | True | PASS |
| Test 5: Disconnected components | 6 | 2 | `[False, True]` | True | PASS |
| Test 6: Bridge edge removal | 6 | 3 | `[True, False, True]` | True | PASS |
| Test 7: Non-bridge cycle removal | 4 | 2 | `[True, False]` | True | PASS |
| Test 8: Progressive mesh removals | 6 | 5 | `[True, False, True, True, False]` | True | PASS |
| Test 9: Parallel & absent edges | 3 | 4 | `[True, False, False, False]` | True | PASS |
| Test 10: Removing all edges | 4 | 4 | `[True, True, False, False]` | True | PASS |
| Test 11: Large dual-cycle bridge | 500 | 3 | `[True, False, True]` | True | PASS |
| Test 12: Boundary vertices `(0, N-1)` | 10 | 2 | `[True, False]` | True | PASS |
| Sample JSON Verification | 5 | 3 | `[False, False, False]` | True | PASS |
| Random Differential (`seed=42`) | 1..40 | 100 trials | `100% Match` | True | PASS |

---

## 2. Benchmark Methodology

Benchmarks were executed using [`benchmark.py`](../benchmark.py) on macOS with Python 3.14.7 under the following controls:

- **Datasets:** 5 scales (`Small`, `Medium`, `Large`, `Very Large`, `Extra Large`) generated deterministically with `base_seed = 2026`. Each graph includes a spanning backbone plus random edges, with $Q$ valid edges sampled for removal and $Q$ random vertex-pair queries.
- **Timing Isolation:** Dataset generation occurs outside the timed loop. Each algorithm receives 1 warm-up run followed by **5 timed repetitions** using `time.perf_counter()`.
- **Memory Profiling Isolation:** Because `tracemalloc` adds runtime overhead, peak traced memory (`tracemalloc.get_traced_memory()`) is measured in a separate dedicated pass after the timing loop.
- **Correctness Verification:** Outputs from both algorithms are compared on every dataset scale (`PASS` required).

---

## 3. Measured Benchmark Results

Source file: [`data/benchmark_results.csv`](../data/benchmark_results.csv)

| Dataset | Vertices ($V$) | Initial Edges ($E$) | Removals ($Q$) | Reverse DSU Avg Time (s) | BFS Avg Time (s) | Speedup (BFS / DSU) | Reverse DSU Peak Mem (KB) | BFS Peak Mem (KB) | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Small | 100 | 200 | 50 | 0.000086 | 0.000194 | 2.26x | 13.54 | 52.42 | PASS |
| Medium | 500 | 1000 | 250 | 0.000477 | 0.005491 | 11.51x | 54.04 | 248.86 | PASS |
| Large | 1000 | 3000 | 500 | 0.001298 | 0.023392 | 18.02x | 278.91 | 801.56 | PASS |
| Very Large | 5000 | 10000 | 2000 | 0.004541 | 0.515706 | 113.57x | 1155.50 | 2794.76 | PASS |
| Extra Large | 10000 | 20000 | 5000 | 0.009501 | 2.647513 | 278.66x | 2520.38 | 5764.09 | PASS |

---

## 4. Performance Visualizations and Interpretation

### Graph 1: Dataset Size (Vertices) vs Execution Time

![Dataset Size vs Execution Time](../graphs/runtime_comparison.png)

- **Observation:** The Reverse DSU curve stays nearly flat along the x-axis, rising gently from `0.000086 s` at $V=100$ to `0.009501 s` at $V=10{,}000$. In contrast, Repeated BFS climbs steeply once $V \ge 1{,}000$, reaching `2.647513 s` at $V=10{,}000$.
- **Why:** Increasing $V$ and $E$ also increases $Q$ in realistic workloads, causing BFS cost $O(Q(V+E))$ to grow roughly quadratically with overall graph scale, while Reverse DSU grows nearly linearly in $(V + E + Q)$.

### Graph 2: Number of Edge Removals vs Execution Time

![Number of Edge Removals vs Execution Time](../graphs/removals_comparison.png)

- **Observation:** Moving from $Q = 500$ to $Q = 5{,}000$ (a 10x increase in removals/queries) increases Reverse DSU runtime from `0.001298 s` to `0.009501 s` (~7.3x), whereas BFS jumps from `0.023392 s` to `2.647513 s` (~113.2x) because both $Q$ and $V+E$ increased together.
- **Why:** Each additional query in Reverse DSU costs only $O(\alpha(V))$—a single `find` check—whereas each query in BFS triggers another full-graph search when components are disconnected or distant.

### Graph 3: Peak Memory Usage Comparison

![Peak Memory Usage Comparison](../graphs/memory_comparison.png)

- **Observation:** Reverse DSU uses less peak traced memory across all five scales (`13.54 KB` vs `52.42 KB` on Small; `2,520.38 KB` vs `5,764.09 KB` on Extra Large).
- **Why:** Reverse DSU stores compact integer arrays (`parent` and `size`) plus an edge frequency dictionary and a list of effective removals. BFS maintains $V$ Python `set` objects for the adjacency list (`adj`), each with hash-table overhead, alongside the edge frequency map, `visited` array, and `deque`.

---

## 5. Notes on Experimental Variance

Measured ratios do not strictly equal theoretical big-$O$ ratios for two reasons:
1. **Early Termination in BFS:** When two queried vertices happen to lie close together in the same component, BFS returns `True` early without scanning all $V + E$ elements. When disconnected, BFS must exhaust the entire reachable component.
2. **Interpreter Overhead:** At `Small` ($V=100$), Python function call and dictionary setup overhead reduces the gap to `2.26x`. At `Extra Large` ($V=10{,}000$), asymptotic scaling dominates completely (`278.66x` speedup).
