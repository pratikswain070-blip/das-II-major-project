"""
Automated random graph differential testing.

Generates random graphs (including sparse, dense, parallel edges, and repeated
removals) using a fixed random seed, and verifies that Reverse Processing + DSU
produces the exact same results as BFS recomputation on every test case.
"""

import random
import sys

from bfs import solve_bfs
from reverse_processing import solve_reverse_dsu


def generate_random_instance(rng, num_vertices, num_edges, num_removals, allow_absent_removals=True):
    """
    Generate a reproducible random connectivity test instance.
    Includes occasional parallel edges and optional removals of non-existent edges
    to stress-test edge counting and timeline alignment.
    """
    if num_vertices == 0:
        return {
            "num_vertices": 0,
            "edges": [],
            "removals": [],
            "queries": [],
        }

    # Step 1: Create random initial edges
    initial_edges = []
    for edge_index in range(num_edges):
        u = rng.randrange(num_vertices)
        v = rng.randrange(num_vertices)
        initial_edges.append((u, v))

    # Step 2: Create random edge removals
    removals = []
    for step in range(num_removals):
        # Pick an existing edge 80% of the time (when edges exist), or a random edge
        pick_existing = False
        if len(initial_edges) > 0:
            if allow_absent_removals == False:
                pick_existing = True
            elif rng.random() < 0.8:
                pick_existing = True

        if pick_existing:
            chosen_edge = rng.choice(initial_edges)
            u = chosen_edge[0]
            v = chosen_edge[1]
            # Sometimes reverse (u, v) to (v, u) to test undirected matching
            if rng.random() < 0.5:
                removals.append((v, u))
            else:
                removals.append((u, v))
        else:
            # Remove a random edge (may not exist in initial_edges)
            u = rng.randrange(num_vertices)
            v = rng.randrange(num_vertices)
            removals.append((u, v))

    # Step 3: Create random vertex pairs for connectivity queries
    queries = []
    for step in range(num_removals):
        q_u = rng.randrange(num_vertices)
        q_v = rng.randrange(num_vertices)
        queries.append((q_u, q_v))

    return {
        "num_vertices": num_vertices,
        "edges": initial_edges,
        "removals": removals,
        "queries": queries,
    }


def run_random_tests(num_trials=100, seed=42, verbose=True):
    """
    Run `num_trials` random differential tests with a fixed seed.
    Returns True if all trials match between Reverse DSU and BFS.
    """
    # Fixed seed ensures the exact same random graphs are generated every time
    rng = random.Random(seed)
    passed_count = 0

    if verbose:
        print("=" * 72)
        print(f"RANDOM DIFFERENTIAL TESTING (trials={num_trials}, seed={seed})")
        print("=" * 72)

    for trial in range(1, num_trials + 1):
        n = rng.randint(1, 40)

        max_edges = n * 3
        if max_edges > 120:
            max_edges = 120
        m = rng.randint(0, max_edges)

        max_queries = m + 5
        if max_queries < 1:
            max_queries = 1
        q = rng.randint(0, max_queries)

        instance = generate_random_instance(rng, n, m, q)
        n_val = instance["num_vertices"]
        edges = instance["edges"]
        removals = instance["removals"]
        queries = instance["queries"]

        dsu_out = solve_reverse_dsu(n_val, edges, removals, queries)
        bfs_out = solve_bfs(n_val, edges, removals, queries)

        if dsu_out != bfs_out:
            print(f"[FAIL] Mismatch found on random trial #{trial}!")
            print(f"num_vertices = {n_val}")
            print(f"initial_edges = {edges}")
            print(f"removals = {removals}")
            print(f"queries = {queries}")
            print(f"Reverse DSU output = {dsu_out}")
            print(f"BFS output         = {bfs_out}")
            return False

        passed_count = passed_count + 1

    if verbose:
        print(f"[PASS] All {passed_count}/{num_trials} random trials produced identical outputs.")
        print("=" * 72)

    return True


if __name__ == "__main__":
    ok = run_random_tests(num_trials=100, seed=42, verbose=True)
    if not ok:
        sys.exit(1)
