"""
Automated correctness validation for Reverse Processing + DSU and BFS Recomputation.

Contains 12 structured test cases (plus the Section 3 specification example)
that verify both algorithms against analytical expected outputs and each other.
"""

import json
import os
import sys
import unittest

from bfs import solve_bfs
from reverse_processing import solve_reverse_dsu


def make_case(name, num_vertices, initial_edges, removals, queries, expected):
    """Build one structured test case dictionary."""
    return {
        "name": name,
        "num_vertices": num_vertices,
        "initial_edges": initial_edges,
        "removals": removals,
        "queries": queries,
        "expected": expected,
    }


def get_test_cases():
    """Return all deterministic test cases with inputs and expected outputs."""
    cases = []

    # Test 1: Empty or minimal graph
    cases.append(make_case("Test 1A: Empty graph (N=0, no operations)", 0, [], [], [], []))
    cases.append(make_case("Test 1B: Minimal graph with no initial edges (N=2)", 2, [], [(0, 1)], [(0, 1)], [False]))

    # Test 2: Single vertex
    cases.append(make_case("Test 2: Single vertex graph (N=1)", 1, [(0, 0)], [(0, 0)], [(0, 0)], [True]))

    # Test 3: Two connected vertices
    cases.append(make_case("Test 3: Two connected vertices", 2, [(0, 1)], [(0, 1)], [(0, 1)], [False]))

    # Test 4: Fully connected chain (including exact Section 3 sample)
    cases.append(make_case(
        "Test 4A: Specification chain example (N=5)",
        5, [(0, 1), (1, 2), (2, 3), (3, 4)], [(1, 2), (3, 4), (0, 1)], [(0, 4), (0, 4), (0, 4)],
        [False, False, False],
    ))
    cases.append(make_case(
        "Test 4B: Chain graph with True-to-False transition",
        5, [(0, 1), (1, 2), (2, 3), (3, 4)], [(3, 4), (1, 2), (0, 1)], [(0, 3), (0, 3), (0, 1)],
        [True, False, False],
    ))

    # Test 5: Disconnected graph
    cases.append(make_case(
        "Test 5: Disconnected graph with two components",
        6, [(0, 1), (1, 2), (3, 4), (4, 5)], [(0, 1), (4, 5)], [(0, 3), (1, 2)],
        [False, True],
    ))

    # Test 6: Removing a bridge edge
    # Two triangles (0-1-2) and (3-4-5) connected only by bridge (2, 3)
    cases.append(make_case(
        "Test 6: Removing a bridge edge",
        6,
        [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3), (2, 3)],
        [(0, 1), (2, 3), (4, 5)],
        [(0, 5), (0, 5), (3, 4)],
        [True, False, True],
    ))

    # Test 7: Removing an edge that does not disconnect the graph (cycle)
    cases.append(make_case(
        "Test 7: Removing non-bridge cycle edge",
        4, [(0, 1), (1, 2), (2, 3), (3, 0)], [(0, 1), (2, 3)], [(0, 1), (0, 1)],
        [True, False],
    ))

    # Test 8: Multiple edge removals on a small mesh
    cases.append(make_case(
        "Test 8: Multiple progressive edge removals",
        6,
        [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (0, 2), (2, 4), (1, 3)],
        [(0, 1), (0, 2), (1, 3), (2, 4), (3, 4)],
        [(0, 5), (0, 5), (1, 5), (1, 5), (1, 4)],
        [True, False, True, True, False],
    ))

    # Test 9: Repeated removals and parallel edges
    # Removing (0, 1) once leaves 1 copy; removing twice disconnects; third removal is ignored.
    cases.append(make_case(
        "Test 9: Parallel edges and repeated absent removals",
        3, [(0, 1), (1, 0), (1, 2)], [(0, 1), (1, 0), (0, 1), (1, 2)], [(0, 2), (0, 2), (0, 1), (1, 2)],
        [True, False, False, False],
    ))

    # Test 10: Removing all edges
    cases.append(make_case(
        "Test 10: Removing all edges from graph",
        4, [(0, 1), (1, 2), (2, 3), (0, 3)], [(0, 1), (1, 2), (2, 3), (0, 3)], [(0, 3), (0, 2), (2, 3), (0, 3)],
        [True, True, False, False],
    ))

    # Test 11: Large deterministic graph (N=500)
    # Two cycles [0..249] and [250..499] joined by a single bridge (249, 250).
    large_edges = []
    for i in range(250):
        large_edges.append((i, (i + 1) % 250))
    for i in range(250):
        large_edges.append((250 + i, 250 + ((i + 1) % 250)))
    large_edges.append((249, 250))

    cases.append(make_case(
        "Test 11: Large deterministic graph (N=500, M=501)",
        500, large_edges, [(0, 1), (249, 250), (250, 251)], [(0, 499), (0, 499), (250, 499)],
        [True, False, True],
    ))

    # Test 12: Boundary cases involving first (0) and last (N-1) vertices
    cases.append(make_case(
        "Test 12: Boundary vertices (0 and N-1)",
        10, [(0, 9), (0, 1), (1, 9)], [(0, 9), (1, 9)], [(0, 9), (0, 9)],
        [True, False],
    ))

    return cases


def run_all_test_cases(verbose=True):
    """Execute all deterministic test cases and verify both algorithms."""
    cases = get_test_cases()
    all_passed = True

    if verbose:
        print("=" * 72)
        print("DETERMINISTIC CORRECTNESS TEST SUITE")
        print("=" * 72)

    for case in cases:
        n = case["num_vertices"]
        edges = case["initial_edges"]
        removals = case["removals"]
        queries = case["queries"]
        expected = case["expected"]

        dsu_out = solve_reverse_dsu(n, edges, removals, queries)
        bfs_out = solve_bfs(n, edges, removals, queries)

        passed = True
        if dsu_out != expected:
            passed = False
        if bfs_out != expected:
            passed = False
        if dsu_out != bfs_out:
            passed = False

        if passed:
            status = "PASS"
        else:
            status = "FAIL"
            all_passed = False

        if verbose:
            print(f"[{status}] {case['name']}")
            if not passed:
                print(f"       Expected: {expected}")
                print(f"       DSU Out : {dsu_out}")
                print(f"       BFS Out : {bfs_out}")

    # Also verify data/sample_input.json matches both algorithms
    sample_path = os.path.join(os.path.dirname(__file__), "data", "sample_input.json")
    if os.path.exists(sample_path):
        with open(sample_path, "r", encoding="utf-8") as f:
            sample = json.load(f)
        dsu_sample = solve_reverse_dsu(
            sample["num_vertices"],
            sample["initial_edges"],
            sample["removals"],
            sample["queries"],
        )
        bfs_sample = solve_bfs(
            sample["num_vertices"],
            sample["initial_edges"],
            sample["removals"],
            sample["queries"],
        )

        sample_passed = True
        if dsu_sample != sample["expected_results"]:
            sample_passed = False
        if bfs_sample != sample["expected_results"]:
            sample_passed = False

        if sample_passed:
            label = "PASS"
        else:
            label = "FAIL"
            all_passed = False

        if verbose:
            print(f"[{label}] Sample JSON Input Verification")

    if verbose:
        print("-" * 72)
        if all_passed:
            print("Overall Deterministic Suite Result: ALL PASSED")
        else:
            print("Overall Deterministic Suite Result: FAILED")
        print("=" * 72)

    return all_passed


# Optional standard unittest class so `python3 -m unittest test_cases.py` also works
class TestOfflineConnectivity(unittest.TestCase):
    """Run all test cases and invalid-input checks using Python's built-in unittest."""

    def test_all_cases(self):
        for case in get_test_cases():
            dsu_out = solve_reverse_dsu(
                case["num_vertices"],
                case["initial_edges"],
                case["removals"],
                case["queries"],
            )
            bfs_out = solve_bfs(
                case["num_vertices"],
                case["initial_edges"],
                case["removals"],
                case["queries"],
            )
            self.assertEqual(dsu_out, case["expected"], case["name"])
            self.assertEqual(bfs_out, case["expected"], case["name"])
            self.assertEqual(dsu_out, bfs_out, case["name"])

    def test_invalid_inputs_raise_value_error(self):
        with self.assertRaises(ValueError):
            solve_reverse_dsu(-1, [], [], [])
        with self.assertRaises(ValueError):
            solve_bfs(3, [(0, 3)], [], [])
        with self.assertRaises(ValueError):
            solve_reverse_dsu(3, [(0, 1)], [(0, 1)], [])


if __name__ == "__main__":
    success = run_all_test_cases(verbose=True)
    if not success:
        sys.exit(1)
