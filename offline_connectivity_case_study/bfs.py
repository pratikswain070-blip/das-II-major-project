"""
Approach B: Connectivity recomputation using Breadth-First Search (BFS).

After each edge removal in forward order, we run BFS from the first
query vertex to check whether we can reach the second query vertex.
"""

from collections import deque


def make_undirected_edge(u, v):
    """Put the smaller vertex first so (u, v) and (v, u) match."""
    if u <= v:
        return (u, v)
    else:
        return (v, u)


def validate_pair_list(pairs, num_vertices, list_name):
    """Check that every pair in the list has 2 valid integer vertex numbers."""
    for pair in pairs:
        if len(pair) != 2:
            raise ValueError("Each entry in " + list_name + " must have 2 vertices.")

        u = pair[0]
        v = pair[1]

        if type(u) != int or type(v) != int:
            raise ValueError("Vertex IDs in " + list_name + " must be integers.")

        if u < 0 or u >= num_vertices:
            raise ValueError("First vertex out of bounds in " + list_name + ".")
        if v < 0 or v >= num_vertices:
            raise ValueError("Second vertex out of bounds in " + list_name + ".")


def validate_inputs(num_vertices, initial_edges, removals, queries):
    """Check that all inputs are valid before running any algorithm."""
    if type(num_vertices) != int or num_vertices < 0:
        raise ValueError("num_vertices must be a non-negative integer.")

    if len(removals) != len(queries):
        raise ValueError("Number of removals must equal number of queries.")

    validate_pair_list(initial_edges, num_vertices, "initial_edges")
    validate_pair_list(removals, num_vertices, "removals")
    validate_pair_list(queries, num_vertices, "queries")


def build_initial_graph(num_vertices, initial_edges):
    """
    Create:
    1. adj: adjacency list where adj[u] stores neighbors of u.
    2. edge_counts: dictionary counting copies of each edge (for parallel edges).
    """
    # adj[u] uses a set so adding and removing a neighbor takes O(1) average time
    adj = []
    for i in range(num_vertices):
        adj.append(set())

    edge_counts = {}
    for pair in initial_edges:
        u = pair[0]
        v = pair[1]
        edge = make_undirected_edge(u, v)

        if edge in edge_counts:
            edge_counts[edge] = edge_counts[edge] + 1
        else:
            edge_counts[edge] = 1

        if u != v:
            adj[u].add(v)
            adj[v].add(u)

    return adj, edge_counts


def is_connected_bfs(adj, start, target):
    """Return True if `target` can be reached from `start` using BFS."""
    if start == target:
        return True

    # Mark all vertices as unvisited initially
    visited = [False] * len(adj)
    queue = deque()

    visited[start] = True
    queue.append(start)

    while len(queue) > 0:
        current = queue.popleft()

        for neighbor in adj[current]:
            if neighbor == target:
                return True

            if visited[neighbor] == False:
                visited[neighbor] = True
                queue.append(neighbor)

    return False


def solve_bfs(num_vertices, initial_edges, removals, queries):
    """
    Remove edges one by one in forward order and run BFS after each removal.
    """
    validate_inputs(num_vertices, initial_edges, removals, queries)

    adj, edge_counts = build_initial_graph(num_vertices, initial_edges)
    answers = []

    for i in range(len(removals)):
        rem_u = removals[i][0]
        rem_v = removals[i][1]
        edge = make_undirected_edge(rem_u, rem_v)

        # Delete 1 copy of this edge if it exists in the graph
        if edge in edge_counts:
            if edge_counts[edge] > 0:
                edge_counts[edge] = edge_counts[edge] - 1

                # Only remove from adj when the last parallel copy is gone
                if edge_counts[edge] == 0:
                    if rem_u != rem_v:
                        if rem_v in adj[rem_u]:
                            adj[rem_u].remove(rem_v)
                        if rem_u in adj[rem_v]:
                            adj[rem_v].remove(rem_u)

        q_u = queries[i][0]
        q_v = queries[i][1]
        connected = is_connected_bfs(adj, q_u, q_v)
        answers.append(connected)

    return answers
