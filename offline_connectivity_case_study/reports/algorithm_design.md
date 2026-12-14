# Algorithm Design & Special Scenario Analysis
**Case Study 64: Offline Connectivity After Edge Removals** | **Name:** Pratik Swain (`150096725184`) | **College:** ITM Skills University, Kharghar | **Course:** BTech (CSE), Batch `2025-2029` | **Subject:** DSA-II | **PDF:** [`algorithm_design.pdf`](./algorithm_design.pdf)

## 1. Problem Formulation and Timeline Definition

We model a computer network as an undirected graph $G = (V, E)$ with $N$ vertices indexed from $0$ to $N - 1$, $M$ initial edges, and $Q$ sequential operations. Each operation $i$ ($0 \le i < Q$) consists of:

1. An edge removal `removals[i] = (u, v)`.
2. A connectivity query `queries[i] = (a, b)`, asking whether vertices `a` and `b` remain connected **immediately after** `removals[i]` is removed.

### Graph State Timeline

- **Initial Graph (State $0$):** Contains all $M$ initial edges before any removal occurs.
- **Intermediate Graphs (State $1$ to State $Q - 1$):** State $i + 1$ is obtained by removing `removals[i]` from State $i$. Query `queries[i]` is always evaluated on **State $i + 1$**.
- **Final Graph (State $Q$):** Contains only the edges that remain after all $Q$ removals have been processed.

### Manual Trace of the Specification Example

Given:
- $N = 5$
- Initial edges: `[(0, 1), (1, 2), (2, 3), (3, 4)]`
- Removals: `[(1, 2), (3, 4), (0, 1)]`
- Queries: `[(0, 4), (0, 4), (0, 4)]`

Trace:
1. **State 0 (Initial):** `0 - 1 - 2 - 3 - 4` (single component `{0, 1, 2, 3, 4}`).
2. **Removal 0 `(1, 2)` -> State 1:** Edges remaining: `(0, 1), (2, 3), (3, 4)`. Components: `{0, 1}` and `{2, 3, 4}`. Query `(0, 4)` -> **`False`**.
3. **Removal 1 `(3, 4)` -> State 2:** Edges remaining: `(0, 1), (2, 3)`. Components: `{0, 1}`, `{2, 3}`, `{4}`. Query `(0, 4)` -> **`False`**.
4. **Removal 2 `(0, 1)` -> State 3 (Final):** Edge remaining: `(2, 3)`. Components: `{0}`, `{1}`, `{2, 3}`, `{4}`. Query `(0, 4)` -> **`False`**.

Result: `[False, False, False]`.

| State | Forward Removal Event | Remaining Active Edges | Reverse DSU Order | Query Evaluated | Output |
| :--- | :--- | :--- | :--- | :--- | :---: |
| State 0 | None (Initial) | `(0,1), (1,2), (2,3), (3,4)` | End of reverse pass | — | — |
| State 1 | `i=0`: `(1, 2)` | `(0,1), (2,3), (3,4)` | 3rd: Query `i=0`, union `(1,2)` | `(0, 4)` | `False` |
| State 2 | `i=1`: `(3, 4)` | `(0,1), (2,3)` | 2nd: Query `i=1`, union `(3,4)` | `(0, 4)` | `False` |
| State 3 | `i=2`: `(0, 1)` | `(2,3)` (Final) | 1st: Query `i=2`, union `(0,1)` | `(0, 4)` | `False` |

---

## 2. Approach A: Reverse Processing + Disjoint Set Union (DSU)

### DSU Data Structure (`dsu.py`)

Our DSU maintains two integer lists of length $N$:
- `parent[x]`: stores the parent of vertex $x$ (initially `parent[x] = x`).
- `size[x]`: stores the number of vertices in the tree rooted at $x$ (initially `1`).

Two optimizations keep the tree nearly flat:
1. **Path Compression (`find`):** After finding the root of $x$ in a first pass, a second iterative pass updates `parent[curr] = root` for every node along the path. Using an iterative two-pass loop avoids Python's recursion limit on graphs with $N = 10{,}000$.
2. **Union by Size (`union`):** Always attaches the root of the smaller component under the root of the larger component and updates `size[larger_root] += size[smaller_root]`.

### DSU Algorithms (`find` and `union`)

```text
DSU.find(vertex):
    root <- vertex
    while parent[root] != root:
        root <- parent[root]
    current <- vertex
    while current != root:
        next_vertex <- parent[current]
        parent[current] <- root
        current <- next_vertex
    return root

DSU.union(u, v):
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

### Reverse Processing Workflow (`reverse_processing.py`)

```text
1. Validate N, edge bounds, and len(removals) == len(queries) via validate_inputs().
2. Count initial edges in remaining_counts[make_undirected_edge(u, v)].
3. Scan removals forward (i = 0 .. Q-1):
     if edge in remaining_counts and remaining_counts[edge] > 0:
         decrement remaining_counts[edge]
         actual_removed[i] = edge
     else:
         actual_removed[i] = None   # already absent edge -> no-op
4. Initialize DSU(N) and union every edge with remaining_counts[edge] > 0 (State Q).
5. Create answers = [False] * Q.
6. Set i = Q - 1; loop while i >= 0:
     # DSU currently represents State (i + 1)
     answers[i] = dsu.connected(queries[i][0], queries[i][1])
     # Undo removal i to move from State (i + 1) back to State i
     if actual_removed[i] is not None and actual_removed[i][0] != actual_removed[i][1]:
         dsu.union(actual_removed[i][0], actual_removed[i][1])
     i = i - 1
7. Return answers (already aligned in chronological order 0 .. Q-1).
```

---

## 3. Approach B: BFS Connectivity Recomputation (`bfs.py`)

Approach B acts as our independent reference implementation:

```text
1. adj, edge_counts = build_initial_graph(N, initial_edges)
2. For i = 0 .. Q-1:
     if removals[i] in edge_counts and edge_counts[removals[i]] > 0:
         decrement edge_counts[removals[i]]
         if edge_counts[removals[i]] == 0 and u != v:
             remove edge from adj[u] and adj[v]
     answers.append(is_connected_bfs(adj, queries[i][0], queries[i][1]))
3. Return answers.
```

---

## 4. Complexity Analysis

### Inverse Ackermann Function $\alpha(V)$

When Path Compression and Union by Size are combined, the amortized cost of each `find` or `union` operation is $O(\alpha(V))$, where $\alpha$ is the inverse Ackermann function. Because the Ackermann function grows astronomically fast, $\alpha(V) \le 4$ for every practical input size ($V \le 10^{80}$). In everyday programming, $O(\alpha(V))$ behaves practically like constant time $O(1)$.

### Reverse Processing + DSU
- **Time Complexity:** $O((V + E + Q)\,\alpha(V))$, where $V = N$, $E = M$, and $Q$ is the number of removal/query steps.
  - Counting edges and computing the final graph: $O(E + Q)$.
  - Initializing `DSU(V)`: $O(V)$.
  - Unioning remaining final edges and adding back at most $Q$ removed edges: $O((E + Q)\,\alpha(V))$.
  - Answering $Q$ queries: $O(Q\,\alpha(V))$.
- **Auxiliary Space Complexity:** $O(V + E + Q)$ for `parent`, `size`, edge frequency map (`remaining_counts`), `actual_removed`, and `answers`.

### Repeated BFS Recomputation
- **Time Complexity:** $O(Q(V + E))$.
  - Building initial adjacency sets takes $O(V + E)$.
  - Each of the $Q$ queries may scan up to $V$ vertices and $E$ edges in the worst case (for instance, when the vertices are disconnected or far apart).
- **Auxiliary Space Complexity:** $O(V + E + Q)$ for adjacency sets, edge counts, `visited` array, BFS `deque`, and `results`.

### Theoretical vs Measured Performance
Asymptotic notation ignores constant factors (such as Python dictionary hashing, `set` iteration, and `deque` allocation) and early exits (BFS stops immediately once the target is found if both query vertices are close). Consequently, measured timings do not follow an exact rigid constant multiple of $Q(V+E)$ vs $(V+E+Q)\alpha(V)$, though the super-linear growth gap between $O(Q(V+E))$ and $O((V+E+Q)\alpha(V))$ dominates clearly as $V, E, Q$ grow.

---

## 5. Special Scenario Analysis (12 Case-Study Questions)

1. **Why does reversing the timeline make the problem easier?**
   Because removing edges breaks components apart (which requires searching for alternative paths to confirm disconnection), whereas adding edges only merges components monotonically. Once all events are known upfront, reversing time converts every deletion into an insertion.

2. **Why can't standard DSU directly process edge removals?**
   Standard DSU with path compression irreversibly flattens parent pointers to achieve $O(\alpha(V))$ speed. It has no built-in way to know which subset of vertices lost connectivity when one edge is deleted.

3. **How does reverse processing convert edge removals into additions?**
   By fast-forwarding to the final graph (after all removals have happened) and playing the tape backward: each edge that was deleted at time $i$ is restored at step $i$ via `dsu.union(u, v)`.

4. **How do we ensure answers correspond to the correct original timeline?**
   At reverse iteration `i`, before restoring `actual_removed[i]`, the DSU represents State `i + 1` (after removals `0..i`). We record `answers[i]` directly at index `i`, guaranteeing chronological order `0..Q-1`.

5. **What operation-order mistakes can create off-by-one errors?**
   Adding `actual_removed[i]` back *before* answering `queries[i]` evaluates State `i` (before removal `i`) instead of State `i + 1` (after removal `i`). Similarly, initializing DSU with initial edges (State 0) instead of final edges (State $Q$), or forgetting that `queries[i]` corresponds to index `i` rather than `i - 1`, causes off-by-one mismatches.

6. **How should duplicate edges and parallel edges be handled?**
   Using an edge-frequency counter keyed by canonical `(min(u, v), max(u, v))` (`make_undirected_edge`). Removing one copy decrements the count by 1; the connection stays active in the graph as long as the count remains $> 0$. Removing an edge whose count is already $0$ is recorded as `None` (`actual_removed[i] = None`) so reverse processing never inserts a phantom edge.

7. **What happens when a removed edge is a bridge?**
   In the forward BFS view, removing a bridge splits one connected component into two, changing connectivity across the bridge from `True` to `False`. In the reverse DSU view, before the bridge is restored, its endpoints sit in separate DSU trees (`connected == False`); restoring the bridge merges those two trees (`union` returns `True`).

8. **What happens when a removed edge does not disconnect the graph?**
   An alternative path still connects the endpoints. In the reverse DSU view, either another path or parallel edge already exists in the final graph (or was restored earlier), so `dsu.connected(u, v)` is already `True` and restoring the edge leaves `union` returning `False`.

9. **Which approach performs poorly on large datasets?**
   Repeated BFS recomputation performs poorly because every query triggers a fresh graph traversal costing up to $O(V + E)$, leading to $O(Q(V + E))$ total work (`2.647513 s` for $V=10{,}000, E=20{,}000, Q=5{,}000$, compared to `0.009501 s` for Reverse DSU).

10. **What are the limitations of the proposed solution?**
    Reverse Processing + DSU is strictly an **offline** algorithm: the complete sequence of removals and queries must be known beforehand. It cannot answer live queries interactively when future removals are unknown, nor can it handle interleaved dynamic insertions and deletions in arbitrary online order without more complex data structures (such as Euler Tour Trees or Link-Cut Trees).

11. **What assumptions would matter in a real network?**
    Real networks may be directed (asymmetric routing), weighted (latency/bandwidth constraints), experience both link failures and link recoveries over time, and require real-time (online) decisions rather than batch offline replay.

12. **What experimental evidence most strongly supports the recommendation?**
    On the `Extra Large` dataset ($V=10{,}000, E=20{,}000, Q=5{,}000$), Reverse DSU completed in an average of **0.009501 s** using **2,520.38 KB** peak memory, whereas BFS Recomputation took **2.647513 s** using **5,764.09 KB** peak memory—demonstrating a **278.66x speedup** and **~2.3x lower peak memory** while producing 100% identical outputs (`PASS`).
