# Viva Preparation Guide: Offline Connectivity After Edge Removals
**Case Study 64** | **Name:** Pratik Swain (`150096725184`) | **College:** ITM Skills University, Kharghar | **Course:** BTech (CSE), Batch `2025-2029` | **Subject:** DSA-II | **Report:** [`case_study_report.pdf`](./case_study_report.pdf)

## Part A: 25 Core Viva Questions and Answers

### 1. Graphs, Vertices, Edges, and Components
1. **Q: What is an undirected graph in the context of this case study?**
   **A:** A collection of vertices $V$ (network devices/computers) and edges $E$ (bidirectional connections between pairs of devices) where edge $(u, v)$ is identical to $(v, u)$.

2. **Q: What does 0-based vertex indexing mean?**
   **A:** Vertices are numbered $0, 1, \dots, N-1$, allowing direct indexing into Python lists without subtracting 1 at every lookup.

3. **Q: What is a connected component?**
   **A:** A maximal group of vertices in which every vertex can reach every other vertex through some path of active edges.

4. **Q: When are two vertices $u$ and $v$ considered connected?**
   **A:** When there is at least one path of active edges between $u$ and $v$ (or when $u = v$).

### 2. Breadth-First Search (BFS) and Queue
5. **Q: How does BFS check connectivity between two vertices?**
   **A:** It starts at the source vertex, explores all immediate neighbors before moving to distance-2 neighbors, and returns `True` if it reaches the target vertex, or `False` if all reachable vertices are visited without finding the target.

6. **Q: Why do we use `collections.deque` instead of a Python `list` for the BFS queue?**
   **A:** `deque.popleft()` runs in $O(1)$ time, whereas `list.pop(0)` shifts all remaining elements and takes $O(V)$ time.

7. **Q: Why is a `visited` array needed in BFS?**
   **A:** Without `visited`, cycles in the graph would cause BFS to revisit the same vertices endlessly in an infinite loop.

### 3. Disjoint Set Union (DSU)
8. **Q: What is a Disjoint Set Union (DSU) data structure?**
   **A:** Also called Union-Find, it maintains a partition of elements into non-overlapping sets and supports two main operations: `find` (which set an element belongs to) and `union` (merging two sets).

9. **Q: What are the `parent` and `size` arrays in DSU?**
   **A:** `parent[x]` points to the parent of node $x$ in its component tree (roots point to themselves), and `size[r]` stores the number of nodes in the tree rooted at $r$.

10. **Q: What does `find(x)` do?**
    **A:** It follows `parent` pointers upward until it reaches the root representative of $x$'s component.

11. **Q: What does `union(u, v)` do?**
    **A:** It finds the roots of $u$ and $v$; if they differ, it attaches one root under the other so both components merge into one.

12. **Q: How does Path Compression optimize `find`?**
    **A:** After locating the root, it updates the `parent` of every node along the lookup path to point directly to the root, flattening the tree for future queries.

13. **Q: Why did our implementation use iterative two-pass Path Compression instead of recursion?**
    **A:** Iterative compression avoids hitting Python's recursion depth limit on large graphs ($N = 10{,}000$) while achieving the exact same flattened structure.

14. **Q: How does Union by Size optimize `union`?**
    **A:** It always attaches the root of the smaller component under the root of the larger component, keeping tree height logarithmic even without path compression.

### 4. Reverse Processing & Offline Algorithms
15. **Q: What is the difference between an online algorithm and an offline algorithm?**
    **A:** An online algorithm must answer each query immediately as updates arrive without seeing future updates. An offline algorithm receives the entire sequence of updates and queries upfront before computing answers.

16. **Q: Why can't standard DSU handle edge deletions directly?**
    **A:** Path compression discards the original tree structure of how edges were merged, so DSU cannot easily split a component back apart when an edge is removed.

17. **Q: What is the core idea of Reverse Processing?**
    **A:** Start from the final graph after all deletions, initialize DSU with the surviving edges, and step backward through the removal list—answering each query and then adding the removed edge back with `union`.

18. **Q: Why do we record answers in reverse and place them at `answers[i]`?**
    **A:** Because we compute query `Q-1` first and query `0` last, storing each result at its original index `i` restores the exact chronological timeline expected by the user.

### 5. Complexity, Special Edges, and Validation
19. **Q: What is the inverse Ackermann function $\alpha(V)$?**
    **A:** An extremely slow-growing function representing the amortized cost per DSU operation with Path Compression and Union by Size; $\alpha(V) \le 4$ for all realistic graph sizes.

20. **Q: What is the time complexity of Reverse Processing + DSU?**
    **A:** $O((V + E + Q)\,\alpha(V))$, because initializing $V$ nodes, unioning $E$ edges, undoing at most $Q$ removals, and answering $Q$ queries each take nearly constant amortized time.

21. **Q: What is the time complexity of Repeated BFS Recomputation?**
    **A:** $O(Q(V + E))$, because each of the $Q$ removals triggers a BFS traversal that can inspect up to $V$ vertices and $E$ edges.

22. **Q: What is the space complexity of both approaches?**
    **A:** Both require $O(V + E + Q)$ auxiliary space in the offline setting, though DSU's integer lists use significantly less memory in practice than BFS's adjacency sets (`2,520.38 KB` vs `5,764.09 KB` at $V=10{,}000$, i.e. ~2.3x lower).

23. **Q: What is a bridge edge?**
    **A:** An edge whose removal increases the number of connected components in the graph (disconnects previously connected vertices).

24. **Q: How do we handle parallel edges?**
    **A:** By counting edge multiplicities in a dictionary keyed by `make_undirected_edge(u, v) = (min(u, v), max(u, v))`. An edge is only removed from the active graph when its count reaches $0$.

25. **Q: How do we validate correctness and benchmark reliably?**
    **A:** By comparing Reverse DSU against independent BFS on 12 structured test cases (15 checks total) and 100 seeded random graphs (`seed=42`), and by timing 5 repetitions with `time.perf_counter()` after a warm-up while measuring peak memory separately with `tracemalloc`.

---

## Part B: 5 Challenging Viva Questions (Correctness & Edge Cases)

26. **Q: In reverse iteration `i`, should we answer `queries[i]` *before* or *after* adding `removals[i]` back to the DSU? What happens if you flip the order?**
    **A:** You MUST answer `queries[i]` **before** adding `removals[i]` back. `queries[i]` asks about connectivity *after* `removals[i]` was deleted (State `i + 1`). If you add the edge back first, you evaluate State `i` (before the deletion), creating an off-by-one bug.

27. **Q: Suppose edge `(0, 1)` appears once in `initial_edges`, and `removals` lists `(0, 1)` twice. What bug occurs if you blindly add `(0, 1)` back twice in reverse without checking?**
    **A:** When processing the second (invalid/absent) removal in reverse, adding `(0, 1)` back would prematurely reconnect `0` and `1` at a timeline position where the edge had already been deleted earlier! Tracking `actual_removed[i] = None` when `remaining_counts[edge] == 0` prevents this phantom edge bug.

28. **Q: Suppose two parallel copies of `(0, 1)` exist initially, and one copy is removed. How does Reverse DSU still return `True`?**
    **A:** After decrementing the count from 2 to 1, one copy still has `count > 0` in `remaining_counts`, so `dsu.union(0, 1)` is called during the final-graph initialization. Thus `0` and `1` are already connected in State `Q`, and restoring the removed copy later is harmlessly idempotent.

29. **Q: Why does a graph with `N = 1` and self-loop removal `(0, 0)` return `True` for query `(0, 0)`?**
    **A:** Every vertex is trivially connected to itself by a path of length 0, regardless of whether self-loops exist or are deleted. Both `dsu.connected(0, 0)` (`find(0) == find(0)`) and `is_connected_bfs(adj, 0, 0)` (`start == target`) return `True`.

30. **Q: Why is `tracemalloc` measured in a separate pass from `time.perf_counter()` in `benchmark.py`?**
    **A:** Enabling `tracemalloc` hooks every Python memory allocation and noticeably slows down execution. Separating memory profiling from timing ensures the runtime measurements reflect true algorithm speed without instrumentation bias.
