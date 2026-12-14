# OFFLINE CONNECTIVITY AFTER EDGE REMOVALS
## Case Study 64: Project Report (Markdown Edition)

---

### Cover & Submission Details

- **Project Title:** Offline Connectivity After Edge Removals
- **Case Study:** Case Study 64
- **Topic:** Reverse Processing & Disjoint Set Union (DSU)
- **Name:** Pratik Swain
- **Roll Number:** `150096725184`
- **College:** ITM Skills University, Kharghar
- **Batch:** `2025-2029`
- **Course:** BTech (CSE)
- **Subject:** DSA-II
- **Submission Date:** December 6, 2026
- **Formatted PDF Version:** [`case_study_report.pdf`](./case_study_report.pdf) (20 pages)

---

## 1. Project Title

### Offline Connectivity After Edge Removals

An algorithmic investigation implemented in Python 3 to evaluate how Disjoint Set Union (DSU) combined with Reverse Processing solves offline graph connectivity queries after sequential edge-removal events, compared against an independent Breadth-First Search (BFS) recomputation baseline across correctness, runtime, auxiliary memory, scalability, and edge-case handling.

---

## 2. Problem Statement

### Introduction
Modern computer networks consist of interconnected routers, switches, and servers modeled as an undirected graph where vertices represent network devices and edges represent communication links. Over time, links may fail or be taken offline for maintenance, and network operators need to know whether pairs of devices remain connected after each failure event.

When links are only added to a network, the Disjoint Set Union (DSU) data structure maintains connected components in nearly constant $O(\alpha(V))$ amortized time. However, standard DSU cannot directly undo a union operation when an edge is deleted because Path Compression flattens parent pointers irreversibly.

### Objective
The primary goal is to investigate processing the offline sequence of edge removals in reverse order after identifying the final surviving graph, validate every answer against a slow BFS reference implementation, benchmark both approaches across increasing graph scales, and defend a practical recommendation using measured experimental evidence.

### Network Context
In post-incident network log analysis, all link-failure timestamps and diagnostic connectivity queries are already recorded in a log file (offline setting). Rather than recomputing graph reachability from scratch after every link failure, offline reverse processing turns deletions back into insertions.

### Approach A: Reverse Processing + DSU
Count initial edges, apply valid removals in forward order to construct the final graph (State $Q$), initialize DSU with surviving edges, and step backward from operation $Q - 1$ down to $0$—answering each query before adding the removed edge back into DSU.

### Approach B: Repeated BFS Recomputation
Maintain the active graph in adjacency sets, delete each removed edge in forward chronological order, and run Breadth-First Search from the first query vertex after every removal to check reachability.

### Deliverables
The project delivers an algorithm design specification ([`algorithm_design.pdf`](./algorithm_design.pdf) / [`algorithm_design.md`](./algorithm_design.md)), modular Python 3 source code ([`dsu.py`](../dsu.py), [`bfs.py`](../bfs.py), [`reverse_processing.py`](../reverse_processing.py)), automated deterministic and seeded random validation suites, reproducible benchmarks with Matplotlib visualizations, a 4-slide classroom presentation ([`Offline_Connectivity_Case_Study_64.pptx`](../presentation/Offline_Connectivity_Case_Study_64.pptx)), and this analytical report ([`case_study_report.pdf`](./case_study_report.pdf)).

### Conclusion Summary
Experimental evidence confirms that Reverse Processing + DSU matches BFS with 100% accuracy while achieving up to a **278.66x speedup** and **~2.3x lower peak traced memory** on graphs of `10,000` vertices and `5,000` removals.

---

## 3. Objectives

1. Translate a network link-failure log into a precise formal graph model with 0-based indexing.
2. Define clear input/output specifications, assumptions, constraints, and success criteria before coding.
3. Implement Disjoint Set Union (DSU) from scratch using iterative Path Compression and Union by Size.
4. Transform an offline edge-removal sequence into a reverse sequence of edge additions starting from State $Q$.
5. Handle edge cases carefully, including parallel edges, repeated removals of absent edges, bridges, and cycles.
6. Maintain an explicit timeline table to guarantee chronological alignment and eliminate off-by-one errors.
7. Implement an independent BFS connectivity recomputation solver as a ground-truth reference.
8. Validate correctness across 12 structured test scenarios (15 checks) and 100 random differential trials.
9. Benchmark runtime and peak memory across 5 graph scales (100 to 10,000 vertices) with 5 repetitions.
10. Interpret plotted trends, analyze theoretical vs. measured complexity, and state real-world limitations.

---

## 4. Input / Output Specification & Timeline

### Explicit Input Format
- **Vertices:** `N` (`num_vertices >= 0`): Total number of network devices indexed from `0` to `N - 1`.
- **Initial Edges:** List of $M$ undirected pairs `(u, v)` representing initial active network links.
- **Removals:** List of $Q$ edge pairs `(u, v)` removed one at a time in chronological order.
- **Queries:** List of $Q$ vertex pairs `(a, b)`, where `queries[i]` asks whether `a` and `b` are connected immediately after `removals[i]`.

### Expected Output Format
A Python list of $Q$ boolean values `[ans_0, ans_1, ..., ans_{Q-1}]` in original chronological order, where `True` means a valid path exists between the queried pair after that removal and `False` means they are disconnected.

### Assumptions, Constraints & Success Criteria
1. **Input Validation:** Every vertex ID satisfies $0 \le v < N$, and `len(removals) == len(queries)`. Invalid inputs raise `ValueError`.
2. **Undirected Normalization:** Edges are undirected: `(u, v)` and `(v, u)` represent the same link, normalized via `make_undirected_edge` to `(min(u, v), max(u, v))`.
3. **Parallel Edges:** Multiple copies of an edge are tracked by a frequency dictionary. Removing one copy decrements the count; the edge disappears from the graph only when its count drops to `0`.
4. **Repeated / Absent Removals:** Removing an edge whose active count is already `0` is safely ignored (stored as `None` in `actual_removed`) so reverse processing never restores a phantom edge.
5. **Self-Queries:** Every vertex is always connected to itself (query `(u, u)` returns `True`). Self-loops do not affect connectivity between distinct vertices.
6. **Offline Assumption:** All initial edges, removals, and queries are available upfront before processing begins.
7. **Success Criteria:** 100% output agreement with BFS on all deterministic and random tests, zero off-by-one shifts, and consistent runtime scaling.

### Manual Walkthrough & Timeline Table (Off-by-One Prevention)
Consider the specification example ([`data/sample_input.json`](../data/sample_input.json)): `N = 5`, `initial_edges = [(0, 1), (1, 2), (2, 3), (3, 4)]`, `removals = [(1, 2), (3, 4), (0, 1)]`, `queries = [(0, 4), (0, 4), (0, 4)]`.

- **State 0 (Initial Graph):** `0 - 1 - 2 - 3 - 4` forms a single component `{0, 1, 2, 3, 4}`.
- **State 1 (After Removal 0):** Edge `(1, 2)` is deleted. Components become `{0, 1}` and `{2, 3, 4}`. Query `(0, 4)` -> `False`.
- **State 2 (After Removal 1):** Edge `(3, 4)` is deleted. Components become `{0, 1}`, `{2, 3}`, and `{4}`. Query `(0, 4)` -> `False`.
- **State 3 (Final Graph):** Edge `(0, 1)` is deleted. Only edge `(2, 3)` survives. Query `(0, 4)` -> `False`.

| Timeline State | Forward Event | Remaining Active Edges | Reverse DSU Action Order | Query | Output |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **State 0 (Initial)** | None | `(0,1), (1,2), (2,3), (3,4)` | End of reverse pass (after `i=0`) | — | — |
| **State 1** | `i=0`: Remove `(1,2)` | `(0,1), (2,3), (3,4)` | 3rd: Answer `queries[0]`, union `(1,2)` | `(0, 4)` | `False` |
| **State 2** | `i=1`: Remove `(3,4)` | `(0,1), (2,3)` | 2nd: Answer `queries[1]`, union `(3,4)` | `(0, 4)` | `False` |
| **State 3 (Final)** | `i=2`: Remove `(0,1)` | `(2,3)` | 1st: Answer `queries[2]`, union `(0,1)` | `(0, 4)` | `False` |

---

## 5. Design / Architecture

### System Overview
The project is organized into clean, single-responsibility Python modules so each DSA concept can be studied, tested, and benchmarked independently. Input validation and edge normalization ensure both algorithms operate on identical graph semantics, while the testing and benchmarking layers verify correctness before measuring runtime and memory performance.

### Architectural Components

1. **Input Validation & Edge Normalization Module ([`bfs.py`](../bfs.py))**
   - **Responsibilities:** Reject negative or non-integer vertex indices early; ensure `(u, v)` and `(v, u)` map to the same dictionary key; guarantee both DSU and BFS validate inputs identically via `validate_inputs` and `make_undirected_edge`.
   - **Data Structure / Technique:** Tuple canonicalization `(min(u, v), max(u, v))` + bound checks.
   - **Reason for Selection:** Prevents subtle bugs where removing `(v, u)` fails to match initial edge `(u, v)`.

2. **Disjoint Set Union (DSU) Module ([`dsu.py`](../dsu.py))**
   - **Responsibilities:** Maintain disjoint connected components dynamically; keep tree depth flat via two-pass iterative Path Compression (`find`); attach smaller trees under larger trees via Union by Size (`union`).
   - **Data Structure / Technique:** Disjoint Set Union (`parent[]` and `size[]` integer arrays).
   - **Reason for Selection:** Provides $O(\alpha(V))$ amortized merge and connectivity queries while avoiding recursion limits on $N = 10{,}000$.

3. **Reverse Timeline Processing Module ([`reverse_processing.py`](../reverse_processing.py))**
   - **Responsibilities:** Identify the exact Final Graph (State $Q$) after all deletions; track absent removals as `None` in `actual_removed` to avoid phantom edges; place answers at `answers[i]` to preserve chronological order.
   - **Data Structure / Technique:** Edge-frequency dictionary (`remaining_counts`) + reverse `while i >= 0` array traversal.
   - **Reason for Selection:** Eliminates the need for edge deletion in DSU by reversing the timeline into pure edge additions.

4. **Reference BFS Recomputation Module ([`bfs.py`](../bfs.py))**
   - **Responsibilities:** Simulate network removals in direct forward chronological order; run BFS (`is_connected_bfs`) with early exit when target vertex is discovered; serve as slow ground-truth reference oracle for validation.
   - **Data Structure / Technique:** Adjacency sets (`list[set[int]]`) + `collections.deque` + boolean `visited` list.
   - **Reason for Selection:** Simple, textbook-clear baseline with $O(1)$ average edge removal and straightforward reachability verification.

5. **Correctness Validation & Random Testing ([`test_cases.py`](../test_cases.py), [`random_testing.py`](../random_testing.py))**
   - **Responsibilities:** Verify empty, single-vertex, disconnected, bridge, and cycle cases; stress-test parallel edges and repeated absent removals; block benchmarking automatically if any correctness check fails.
   - **Data Structure / Technique:** Differential testing (`seed=42`, 100 trials) + 12 deterministic test cases (15 checks) + Python `unittest`.
   - **Reason for Selection:** Guarantees bug-free alignment before any performance metrics are collected.

6. **Benchmarking & Visualization Modules ([`benchmark.py`](../benchmark.py), [`visualization.py`](../visualization.py))**
   - **Responsibilities:** Exclude dataset generation time from algorithm execution timing; isolate `tracemalloc` into a separate pass to avoid timing bias; produce clear, labelled runtime and memory comparison plots.
   - **Data Structure / Technique:** `time.perf_counter()`, `tracemalloc`, `csv`, Matplotlib.
   - **Reason for Selection:** Provides unbiased, reproducible empirical evidence comparing scalability of both approaches.

### Complete System Architecture Diagram

```text
                      +---------------------------------------+
                      |   Input Graph (N, Edges, Removals,    |
                      |   Queries) / sample_input.json        |
                      +-------------------+-------------------+
                                          |
                                          v
                      +---------------------------------------+
                      |   validate_inputs() & Edge Counting   |
                      |   (0-based bounds, parallel tracking) |
                      +---------+-------------------+---------+
                                |                   |
             Approach A         |                   |         Approach B
      +-------------------------v----+        +-----v--------------------------+
      |   reverse_processing.py      |        |            bfs.py              |
      | 1. Build Final Graph State Q |        | 1. Build Initial Adj Sets      |
      | 2. Initialize DSU(N)         |        | 2. Delete Edges Forward (0..Q) |
      | 3. Reverse Loop (i = Q-1..0) |        | 3. Run deque BFS per Query     |
      |    - Query BEFORE Union      |        |                                |
      +-------------------------+----+        +-----+--------------------------+
                                |                   |
                                +---------+---------+
                                          |
                                          v
                      +---------------------------------------+
                      |     Correctness Validation Gate       |
                      |  test_cases.py (15 checks) +          |
                      |  random_testing.py (100 trials, s=42) |
                      +-------------------+-------------------+
                                          |  PASS
                                          v
                      +---------------------------------------+
                      |     benchmark.py & visualization.py   |
                      |  5 Scales (V=100..10,000), 5 Runs,    |
                      |  perf_counter() + tracemalloc         |
                      +-------------------+-------------------+
                                          |
                                          v
                      +---------------------------------------+
                      |   benchmark_results.csv & 3 PNG Plots |
                      |   (runtime, removals, memory charts)  |
                      +---------------------------------------+
```

---

## 6. Algorithm Description

### Algorithm 1: DSU Find with Iterative Path Compression
**Objective:** Find the root representative of vertex `vertex` and flatten parent pointers along the path.

1. Validate that `0 <= vertex < num_vertices`.
2. Walk upward (`root = parent[root]`) until `parent[root] == root`.
3. Start a second pass from `vertex`: update `parent[current] = root` for every node along the path.
4. Return `root`.

```text
root <- vertex
while parent[root] != root:
    root <- parent[root]
current <- vertex
while current != root:
    next_vertex <- parent[current]
    parent[current] <- root
    current <- next_vertex
return root
```
*Complexity:* Time = $O(\alpha(V))$ amortized; Auxiliary Space = $O(1)$ (iterative, no recursion stack).

### Algorithm 2: DSU Union with Union by Size
**Objective:** Merge the connected components containing vertices `u` and `v` while keeping tree height minimal.

1. Compute `root_u = find(u)` and `root_v = find(v)`.
2. If `root_u == root_v`, both vertices are already connected; return `False`.
3. If `size[root_u] < size[root_v]`, swap `root_u` and `root_v` so `root_u` is always the larger tree.
4. Set `parent[root_v] = root_u` and update `size[root_u] = size[root_u] + size[root_v]`. Return `True`.

```text
root_u <- find(u)
root_v <- find(v)
if root_u == root_v:
    return False
if size[root_u] < size[root_v]:
    swap(root_u, root_v)
parent[root_v] <- root_u
size[root_u] <- size[root_u] + size[root_v]
return True
```
*Complexity:* Time = $O(\alpha(V))$ amortized; Auxiliary Space = $O(1)$.

### Algorithm 3: Reverse Processing + DSU (`solve_reverse_dsu`)
**Objective:** Answer all $Q$ connectivity queries after edge removals in $O((V + E + Q)\,\alpha(V))$ time.

1. Validate `N`, `initial_edges`, `removals`, and `queries`.
2. Count each initial edge in `remaining_counts[min(u, v), max(u, v)]`.
3. Scan removals forward (`0..Q-1`): if `count > 0`, decrement `count` and store edge in `actual_removed[i]`; else keep `None`.
4. Initialize `DSU(N)` and union all edges with `remaining_counts[edge] > 0` (State $Q$).
5. Loop backward using `i = Q - 1` down to `0`: evaluate `answers[i] = dsu.connected(q_u, q_v)` **FIRST**, then if `actual_removed[i]` is not `None`, call `dsu.union(u, v)`.
6. Return `answers` (already in chronological order `0..Q-1`).

```text
remaining_counts <- frequency map of normalized(initial_edges)
actual_removed <- list of Q None values
answers <- list of Q False values
for i = 0 to Q - 1:
    e <- make_undirected_edge(removals[i][0], removals[i][1])
    if e in remaining_counts and remaining_counts[e] > 0:
        remaining_counts[e] <- remaining_counts[e] - 1
        actual_removed[i] <- e
dsu <- DSU(N)
for each e in remaining_counts:
    if remaining_counts[e] > 0 and e[0] != e[1]:
        dsu.union(e[0], e[1])
i <- Q - 1
while i >= 0:
    answers[i] <- dsu.connected(queries[i][0], queries[i][1])
    if actual_removed[i] is not None and actual_removed[i][0] != actual_removed[i][1]:
        dsu.union(actual_removed[i][0], actual_removed[i][1])
    i <- i - 1
return answers
```

**Correctness Proof (Loop Invariant):** Before iteration `i` executes, DSU has processed every surviving edge in State $Q$ plus `actual_removed[i+1..Q-1]`. Therefore DSU contains exactly `initial_edges` minus `actual_removed[0..i]`, which is State $i + 1$. Evaluating `queries[i]` prior to restoring `actual_removed[i]` guarantees exact timeline equivalence with forward BFS after removal `i`.

### Algorithm 4: Repeated BFS Recomputation (`solve_bfs`)
**Objective:** Provide an independent forward-order reference solution using Breadth-First Search.

```text
adj, edge_counts <- build_initial_graph(N, initial_edges)
answers <- []
for i = 0 to Q - 1:
    e <- make_undirected_edge(removals[i][0], removals[i][1])
    if e in edge_counts and edge_counts[e] > 0:
        edge_counts[e] <- edge_counts[e] - 1
        if edge_counts[e] == 0 and e[0] != e[1]:
            remove e[1] from adj[e[0]] and e[0] from adj[e[1]]
    answers.append(is_connected_bfs(adj, queries[i][0], queries[i][1]))
return answers
```
*Complexity:* Time = $O(Q(V + E))$ worst case; Auxiliary Space = $O(V + E + Q)$.

---

## 7. Complexity Analysis & Evaluation

When Path Compression and Union by Size are combined, the amortized cost per DSU operation is $O(\alpha(V))$, where $\alpha(V)$ is the inverse Ackermann function ($\alpha(V) \le 4$ for every conceivable graph size up to $V = 10^{80}$). Thus $O(\alpha(V))$ behaves effectively like $O(1)$.

| Operation / Phase | Algorithm / Data Structure | Time Complexity | Space Complexity |
| :--- | :--- | :--- | :--- |
| DSU Initialization | Parent & Size Integer Lists | $O(V)$ | $O(V)$ |
| Edge Frequency & Final Graph | Dictionary Counting | $O(E + Q)$ | $O(E + Q)$ |
| Single DSU `find` / `union` | Iterative Path Compression + Union by Size | $O(\alpha(V))$ amortized | $O(1)$ |
| **Complete Reverse DSU Solver** | **Final Graph Union + Reverse Query Loop** | **$O((V + E + Q)\,\alpha(V))$** | **$O(V + E + Q)$** |
| Initial BFS Graph Setup | Adjacency Sets + Edge Counts | $O(V + E)$ | $O(V + E)$ |
| Single Edge Removal (BFS) | Hash Set Removal on `count == 0` | $O(1)$ average | $O(1)$ |
| Single BFS Connectivity Check | `collections.deque` + Visited Array | $O(V + E)$ worst case | $O(V)$ |
| **Complete Repeated BFS Solver** | **$Q$ Sequential Removals + $Q$ BFS Runs** | **$O(Q(V + E))$** | **$O(V + E + Q)$** |

### 7-Factor Comparison Matrix

| Evaluation Focus | Approach A: Reverse Processing + DSU | Approach B: Repeated BFS Recomputation |
| :--- | :--- | :--- |
| **Correctness** | 100% agreement with BFS on all 15 deterministic checks & 100 random trials. | Direct forward simulation; serves as ground-truth reference oracle. |
| **Runtime** | $O((V + E + Q)\,\alpha(V))$; `0.009501 s` at $V=10{,}000$. | $O(Q(V + E))$; `2.647513 s` at $V=10{,}000$ (`278.66x` slower). |
| **Auxiliary Memory** | $O(V + E + Q)$; `2,520.38 KB` peak via compact integer arrays. | $O(V + E + Q)$; `5,764.09 KB` peak due to $V$ adjacency set hash tables. |
| **Edge-Case Behavior** | Requires frequency counting + `actual_removed[i] = None` guard. | Naturally handles absent removals without time reversal. |
| **Implementation Effort** | Moderate: DSU class + reverse timeline alignment. | Low: standard adjacency list + BFS queue. |
| **Scalability** | Near-linear scaling to 10,000+ vertices and 5,000+ removals. | Degrades sharply as $Q(V + E)$ grows. |
| **Workload Suitability** | Ideal for offline failure logs known in advance. | Suitable only for small graphs, online updates, or shortest paths. |

### Scenario-Specific Analysis
1. **Why does reversing the timeline make the problem easier?** Deletions split components and require searching for alternate paths, whereas additions monotonically merge components in $O(\alpha(V))$ time via DSU union.
2. **Which operation-order mistakes can shift answers by one event (off-by-one)?** Calling `dsu.union(actual_removed[i])` *before* answering `queries[i]` evaluates State $i$ instead of State $i + 1$. Initializing DSU with State $0$ instead of State $Q$ also breaks correctness.
3. **How are duplicate, parallel, and absent removals handled?** An edge-frequency map counts copies of `(min(u, v), max(u, v))`. Removing an already-absent edge (`count == 0`) records `None` in `actual_removed[i]`, preventing phantom edges during the reverse pass.
4. **What happens on bridge vs. non-bridge removals?** Removing a bridge disconnects two DSU trees (`connected == False` before `union` in reverse). Removing a cycle/non-bridge edge leaves endpoints connected via an alternate path (`union` returns `False`).
5. **Where does the preferred approach perform poorly or need safeguards?** Reverse DSU fails if updates arrive online (unknown future) or mix arbitrary insertions and deletions online. It also assumes unweighted, undirected links rather than directed or weighted paths.

*(All 12 detailed case-study Q&As appear in [`algorithm_design.md`](./algorithm_design.md) and [`algorithm_design.pdf`](./algorithm_design.pdf).)*

---

## 8. Testing Methodology & Execution Evidence

All 12 deterministic test categories (15 checks total) and 100 seeded random differential trials (`seed=42`) were executed and verified before running any timing benchmarks.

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

### Terminal Execution Log Summary
- `python3 main.py --mode demo` -> `Outputs Match Expected : True` (`[False, False, False]`).
- `python3 main.py --mode test` -> `Overall Deterministic Suite Result: ALL PASSED` + `All 100/100 random trials produced identical outputs`.
- `python3 -m unittest test_cases.py` -> `Ran 2 tests in 0.001s` (`OK`).
- `python3 main.py --mode all` -> Generated `data/benchmark_results.csv` and all 3 PNG charts in `graphs/`.

---

## 9. Results and Findings

Measured results from [`benchmark.py`](../benchmark.py) (`repetitions=5`, `base_seed=2026`, `time.perf_counter()`, separate `tracemalloc` pass), saved in [`data/benchmark_results.csv`](../data/benchmark_results.csv):

| Dataset | $V$ | $E$ | $Q$ | DSU Time (s) | BFS Time (s) | Speedup | DSU Peak Mem (KB) | BFS Peak Mem (KB) | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| Small | 100 | 200 | 50 | 0.000086 | 0.000194 | 2.26x | 13.54 | 52.42 | PASS |
| Medium | 500 | 1000 | 250 | 0.000477 | 0.005491 | 11.51x | 54.04 | 248.86 | PASS |
| Large | 1000 | 3000 | 500 | 0.001298 | 0.023392 | 18.02x | 278.91 | 801.56 | PASS |
| Very Large | 5000 | 10000 | 2000 | 0.004541 | 0.515706 | 113.57x | 1155.50 | 2794.76 | PASS |
| Extra Large | 10000 | 20000 | 5000 | 0.009501 | 2.647513 | 278.66x | 2520.38 | 5764.09 | PASS |

### Performance Graphs
1. **Figure 1 — Dataset Size vs. Average Execution Time:** [`graphs/runtime_comparison.png`](../graphs/runtime_comparison.png)
   ![Dataset Size vs Execution Time](../graphs/runtime_comparison.png)
2. **Figure 2 — Number of Edge Removals vs. Average Execution Time:** [`graphs/removals_comparison.png`](../graphs/removals_comparison.png)
   ![Edge Removals vs Execution Time](../graphs/removals_comparison.png)
3. **Figure 3 — Peak Traced Memory Comparison:** [`graphs/memory_comparison.png`](../graphs/memory_comparison.png)
   ![Peak Memory Usage Comparison](../graphs/memory_comparison.png)

### Findings & Interpretation
- Reverse DSU scales nearly linearly: runtime grows gently from `0.000086 s` (Small) to `0.009501 s` (Extra Large).
- Repeated BFS degrades rapidly at scale, jumping from `0.023392 s` ($V=1{,}000$) to `2.647513 s` ($V=10{,}000$).
- On `Extra Large` ($V=10{,}000, E=20{,}000, Q=5{,}000$), Reverse DSU achieves a **278.66x speedup** over BFS.
- Reverse DSU consumes **~2.3x less peak traced memory** (`2,520.38 KB` vs. `5,764.09 KB`) because compact integer `parent`/`size` arrays avoid $V$ Python `set` hash tables.
- Early exit in BFS (when queried vertices are close) and Python interpreter overhead at Small ($V=100$) explain why empirical speedup widens from `2.26x` to `278.66x` rather than staying constant.

---

## 10. Limitations & Real-World Assumptions

1. **Offline Requirement:** Reverse DSU requires the complete log of edge removals and queries beforehand; it cannot answer live interactive queries if future deletions are unknown.
2. **No Mixed Online Updates:** Arbitrary interleaved online additions and deletions cannot be solved with standard reverse DSU and instead require dynamic connectivity trees (e.g., Euler Tour Trees or Link-Cut Trees).
3. **Static Undirected Model:** Real networks frequently require directed reachability, edge weights (latency/bandwidth), or dynamic link recoveries.

---

## 11. Conclusion & Recommendation

This investigation demonstrates that reversing the timeline of edge removals transforms a difficult deletion problem into efficient, monotonic Disjoint Set Union merges. Backed by 15/15 deterministic tests, 100/100 random differential checks, and 5-scale reproducible benchmarks, **Reverse Processing + DSU** is decisively recommended for offline connectivity analysis—delivering a **278.66x speedup** and **~2.3x memory reduction** over Repeated BFS at $V = 10{,}000$.

Repeated BFS remains appropriate only when graphs are very small ($V \le 100$), when queries arrive strictly online without future logs, or when shortest-path routing hops are needed instead of boolean connectivity.

---

## 12. Reproducibility Instructions (macOS)

```bash
cd /Users/pratikswain/Desktop/DSA-II/major_project/offline_connectivity_case_study
python3 -m pip install -r requirements.txt
python3 main.py --mode all
python3 -m unittest test_cases.py
```

Related documentation:
- [`algorithm_design.md`](./algorithm_design.md) | [`algorithm_design.pdf`](./algorithm_design.pdf)
- [`experimental_analysis.md`](./experimental_analysis.md)
- [`viva_preparation.md`](./viva_preparation.md)
- [`../presentation/presentation_content.md`](../presentation/presentation_content.md) | [`../presentation/Offline_Connectivity_Case_Study_64.pptx`](../presentation/Offline_Connectivity_Case_Study_64.pptx)
