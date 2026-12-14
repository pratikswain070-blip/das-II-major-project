"""
Approach A: Offline Connectivity using Reverse Processing + Disjoint Set Union (DSU).

Steps:
1. Count all initial edges.
2. Subtract valid removals in forward order to find the final graph.
3. Add all surviving final-graph edges into DSU.
4. Walk backward through the removals (from last to first):
   - First answer the query at step i.
   - Then add the removed edge at step i back into DSU.
"""

from bfs import make_undirected_edge, validate_inputs
from dsu import DSU


def solve_reverse_dsu(num_vertices, initial_edges, removals, queries):
    """
    Solve offline connectivity after edge removals using Reverse Processing + DSU.
    Returns a list of True/False answers in original chronological order.
    """
    validate_inputs(num_vertices, initial_edges, removals, queries)

    num_operations = len(removals)
    if num_operations == 0:
        return []

    # Step 1: Count how many copies of each edge exist in the initial graph
    remaining_counts = {}
    for pair in initial_edges:
        u = pair[0]
        v = pair[1]
        edge = make_undirected_edge(u, v)

        if edge in remaining_counts:
            remaining_counts[edge] = remaining_counts[edge] + 1
        else:
            remaining_counts[edge] = 1

    # Step 2: Find which removals actually delete an existing edge
    # Store None if the edge is already absent so we do not add it back later
    actual_removed = []
    answers = []
    for i in range(num_operations):
        actual_removed.append(None)
        answers.append(False)

    for i in range(num_operations):
        u = removals[i][0]
        v = removals[i][1]
        edge = make_undirected_edge(u, v)

        # Only record removal if at least 1 copy of this edge actually exists right now
        if edge in remaining_counts:
            if remaining_counts[edge] > 0:
                remaining_counts[edge] = remaining_counts[edge] - 1
                actual_removed[i] = edge

    # Step 3 & 4: Initialize DSU with edges that survive in the final graph
    dsu = DSU(num_vertices)
    for edge in remaining_counts:
        if remaining_counts[edge] > 0:
            u = edge[0]
            v = edge[1]
            if u != v:
                dsu.union(u, v)

    # Step 5: Process removals in reverse order (from last index down to 0)
    i = num_operations - 1
    while i >= 0:
        # IMPORTANT: Answer query i BEFORE adding actual_removed[i] back
        # At this moment, DSU matches the graph state right AFTER removal i
        q_u = queries[i][0]
        q_v = queries[i][1]
        answers[i] = dsu.connected(q_u, q_v)

        # Now undo removal i by uniting its two vertices back together
        edge = actual_removed[i]
        if edge is not None:
            u = edge[0]
            v = edge[1]
            if u != v:
                dsu.union(u, v)

        i = i - 1

    return answers
