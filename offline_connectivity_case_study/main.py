"""
Main entry point for the Offline Connectivity After Edge Removals case study.

Modes:
- demo:      Walk through data/sample_input.json step by step
- test:      Run deterministic and random correctness validation tests
- benchmark: Run 5-repetition runtime & memory benchmarks and save CSV
- visualize: Generate Matplotlib PNG charts from benchmark CSV
- ui:        Start the interactive local web UI in your browser
- all:       Run the full pipeline end-to-end
"""

import argparse
import json
import os
import sys

from benchmark import run_benchmarks
from bfs import solve_bfs
from random_testing import run_random_tests
from reverse_processing import solve_reverse_dsu
from test_cases import run_all_test_cases
from ui_server import start_ui_server
from visualization import generate_all_graphs


def to_tuple_list(pair_list):
    """Convert a JSON list of [a, b] lists into a list of (a, b) tuples."""
    result = []
    for pair in pair_list:
        result.append((pair[0], pair[1]))
    return result


def run_sample_demo():
    """Load data/sample_input.json and display step-by-step graph transitions."""
    sample_path = os.path.join(os.path.dirname(__file__), "data", "sample_input.json")
    with open(sample_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    num_vertices = data["num_vertices"]
    initial_edges = to_tuple_list(data["initial_edges"])
    removals = to_tuple_list(data["removals"])
    queries = to_tuple_list(data["queries"])
    expected = data["expected_results"]

    dsu_answers = solve_reverse_dsu(num_vertices, initial_edges, removals, queries)
    bfs_answers = solve_bfs(num_vertices, initial_edges, removals, queries)

    print("=" * 72)
    print("SAMPLE WORKFLOW DEMONSTRATION")
    print("=" * 72)
    print(f"Vertices (N): {num_vertices}")
    print(f"Initial Graph (State 0) Edges: {initial_edges}")
    print("-" * 72)

    active_edges = list(initial_edges)
    for i in range(len(removals)):
        rem = removals[i]
        qry = queries[i]

        if rem in active_edges:
            active_edges.remove(rem)
        elif (rem[1], rem[0]) in active_edges:
            active_edges.remove((rem[1], rem[0]))

        print(f"Step {i + 1} (State {i + 1}): Removed {rem} -> Remaining Edges: {active_edges}")
        print(f"   Query {qry}: DSU={dsu_answers[i]}, BFS={bfs_answers[i]}, Expected={expected[i]}")

    outputs_match = (dsu_answers == expected) and (bfs_answers == expected)

    print("-" * 72)
    print(f"Final Graph (State {len(removals)}) Edges: {active_edges}")
    print(f"Reverse DSU Final Output: {dsu_answers}")
    print(f"BFS Final Output        : {bfs_answers}")
    print(f"Outputs Match Expected  : {outputs_match}")
    print("=" * 72)


def run_all_validations(verbose=True):
    """Run deterministic and random correctness tests."""
    ok_det = run_all_test_cases(verbose=verbose)
    ok_rand = run_random_tests(num_trials=100, seed=42, verbose=verbose)
    return ok_det and ok_rand


def main():
    parser = argparse.ArgumentParser(
        description="Offline Connectivity After Edge Removals - Case Study Runner"
    )
    parser.add_argument(
        "--mode",
        choices=["demo", "test", "benchmark", "visualize", "ui", "all"],
        default="demo",
        help="Execution mode (default: demo)",
    )
    parser.add_argument(
        "--repetitions",
        type=int,
        default=5,
        help="Benchmark repetitions per dataset (default: 5)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8050,
        help="Port for --mode ui (default: 8050)",
    )
    args = parser.parse_args()

    if args.mode == "demo":
        run_sample_demo()
    elif args.mode == "test":
        if not run_all_validations(verbose=True):
            sys.exit(1)
    elif args.mode == "benchmark":
        if not run_all_validations(verbose=False):
            print("Error: Correctness validation failed; aborting benchmarks.")
            sys.exit(1)
        run_benchmarks(repetitions=args.repetitions)
    elif args.mode == "visualize":
        generate_all_graphs()
    elif args.mode == "ui":
        start_ui_server(port=args.port, open_browser=True)
    elif args.mode == "all":
        run_sample_demo()
        if not run_all_validations(verbose=True):
            sys.exit(1)
        run_benchmarks(repetitions=args.repetitions)
        generate_all_graphs()


if __name__ == "__main__":
    main()
