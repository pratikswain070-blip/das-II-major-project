# Case Study No. 64: Offline Connectivity After Edge Removals
### Four-Slide Classroom Presentation

- **Presenter:** Pratik Swain (`150096725184`) | **College:** ITM Skills University, Kharghar | **Course:** BTech (CSE), Batch `2025-2029` | **Subject:** DSA-II | **Deck:** [`Offline_Connectivity_Case_Study_64.pptx`](./Offline_Connectivity_Case_Study_64.pptx)

---

## Slide 1: Problem and Scenario

- **Network Connectivity Problem:**
  - Given an undirected network of $N$ devices (vertices) and $M$ links (edges), links fail/get removed one by one over $Q$ steps.
  - After each removal, we must answer whether two target devices `(u, v)` remain connected.
- **Simple Graph Example ($N = 5$):**
  - Initial chain: `0 - 1 - 2 - 3 - 4` (all connected).
  - Removals: `(1, 2)`, `(3, 4)`, `(0, 1)`.
  - Queries: `(0, 4)` after each step $\rightarrow$ `[False, False, False]`.
- **Why Edge Removals Are Challenging:**
  - Standard **Disjoint Set Union (DSU)** merges sets fast in $O(\alpha(V))$ time, **but cannot undo a merge** when an edge is deleted because path compression flattens the tree.

---

## Slide 2: Algorithms

- **Approach A: Reverse Processing + DSU (Offline)**
  - Fast-forward to the **final graph** (edges remaining after all $Q$ removals) and initialize `DSU(N)`.
  - Walk **backward** from step `Q - 1` down to `0`:
    1. Answer `queries[i]` using `dsu.connected(u, v)` (State `i + 1`).
    2. Add `actual_removed[i]` back using `dsu.union(u, v)` (if not `None`, ignoring already-absent edges).
  - Store answers at index `i` to preserve chronological order.
- **Approach B: Repeated BFS Recomputation (Reference)**
  - Remove each edge in forward order from adjacency sets (with edge-frequency counting for parallel edges).
  - Run a full `collections.deque` BFS after every removal.

```text
[Initial Graph] --(forward count)--> [Final Graph + DSU]
                                            |
[Chronological Answers] <--(store at i)-- [Reverse Loop i = Q-1 .. 0: Query -> Union]
```

---

## Slide 3: Experimental Evidence

- **Validation:** 15/15 deterministic checks + 100/100 seeded random differential trials (`seed=42`) passed with 100% agreement.
- **Measured Benchmark Results (5 repetitions, `time.perf_counter()`, `tracemalloc`):**

| Dataset | $V$ | $E$ | $Q$ | Reverse DSU (s) | Repeated BFS (s) | Speedup |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Small | 100 | 200 | 50 | 0.000086 | 0.000194 | 2.26x |
| Medium | 500 | 1000 | 250 | 0.000477 | 0.005491 | 11.51x |
| Large | 1000 | 3000 | 500 | 0.001298 | 0.023392 | 18.02x |
| Very Large | 5000 | 10000 | 2000 | 0.004541 | 0.515706 | 113.57x |
| Extra Large | 10000 | 20000 | 5000 | 0.009501 | 2.647513 | 278.66x |

- **Runtime Comparison Graph:**

![Dataset Size vs Execution Time](../graphs/runtime_comparison.png)

- **Observed Trend:** Repeated BFS climbs steeply to `2.647513 s` at $V=10{,}000$, while Reverse DSU stays nearly flat at `0.009501 s` (`278.66x` speedup).

---

## Slide 4: Conclusion and Recommendation

- **Comparison & Recommendation:**
  - **Reverse DSU** ($O((V + E + Q)\,\alpha(V))$) outperforms **Repeated BFS** ($O(Q(V + E))$) by **278.66x** in runtime and uses **2.3x less peak memory** (`2,520.38 KB` vs `5,764.09 KB`) on $V = 10{,}000$.
  - **Use Reverse DSU** whenever all removals and queries are known in advance (offline batch analysis).
  - **Use BFS** only on very small graphs ($V \le 100$), when shortest paths are needed, or when queries arrive online without future knowledge.
- **Key Limitation:** Offline only—cannot handle arbitrary interleaved online insertions and deletions without dynamic connectivity trees (Euler Tour / Link-Cut Trees).
- **Complete Deliverables:**
  - [Analytical Report (PDF, 20 pages)](../reports/case_study_report.pdf) | [Markdown Report](../reports/case_study_report.md)
  - [Algorithm Design Document (PDF)](../reports/algorithm_design.pdf) | [Markdown Design](../reports/algorithm_design.md)
  - [Experimental Analysis](../reports/experimental_analysis.md)
  - [Viva Preparation (30 Q&As)](../reports/viva_preparation.md)
  - [Benchmark CSV](../data/benchmark_results.csv)
  - Graphs: [Runtime](../graphs/runtime_comparison.png) | [Removals](../graphs/removals_comparison.png) | [Memory](../graphs/memory_comparison.png)
  - [Project README & Source Code](../README.md)
