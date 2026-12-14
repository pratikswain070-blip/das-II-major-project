"""
Benchmarking module for Offline Connectivity After Edge Removals.

Generates 5 datasets of increasing size, measures average runtime across 5 runs
using time.perf_counter(), measures peak memory separately using tracemalloc,
and saves the results to data/benchmark_results.csv.
"""

import csv
import os
import random
import time
import tracemalloc

from bfs import solve_bfs
from reverse_processing import solve_reverse_dsu


DATASET_SPECS = [
    {"name": "Small", "vertices": 100, "edges": 200, "removals": 50},
    {"name": "Medium", "vertices": 500, "edges": 1000, "removals": 250},
    {"name": "Large", "vertices": 1000, "edges": 3000, "removals": 500},
    {"name": "Very Large", "vertices": 5000, "edges": 10000, "removals": 2000},
    {"name": "Extra Large", "vertices": 10000, "edges": 20000, "removals": 5000},
]


def generate_benchmark_dataset(num_vertices, num_edges, num_removals, seed):
    """Create a reproducible graph dataset with valid edge removals and queries."""
    rng = random.Random(seed)
    initial_edges = []

    # Step 1: Build a connected backbone so queries start meaningfully connected
    for v in range(1, num_vertices):
        if len(initial_edges) >= num_edges:
            break
        u = rng.randrange(v)
        initial_edges.append((u, v))

    # Step 2: Add extra random edges until we reach num_edges
    while len(initial_edges) < num_edges:
        u = rng.randrange(num_vertices)
        v = rng.randrange(num_vertices)
        if u != v:
            initial_edges.append((u, v))

    # Step 3: Pick valid edges to remove and random pairs to query
    removals = rng.sample(initial_edges, num_removals)
    rng.shuffle(removals)

    queries = []
    for step in range(num_removals):
        q_u = rng.randrange(num_vertices)
        q_v = rng.randrange(num_vertices)
        queries.append((q_u, q_v))

    return {
        "edges": initial_edges,
        "removals": removals,
        "queries": queries,
    }


def run_solver(algorithm_name, num_vertices, initial_edges, removals, queries):
    """Run the selected algorithm using simple if/else branching."""
    if algorithm_name == "Reverse DSU":
        return solve_reverse_dsu(num_vertices, initial_edges, removals, queries)
    else:
        return solve_bfs(num_vertices, initial_edges, removals, queries)


def measure_algorithm(algorithm_name, num_vertices, initial_edges, removals, queries, repetitions=5):
    """
    Measure average runtime (in seconds) and peak memory (in KB)
    for either "Reverse DSU" or "BFS Recomputation".
    """
    # Warm-up run (also gives us output to check correctness)
    first_output = run_solver(algorithm_name, num_vertices, initial_edges, removals, queries)

    # Timed runs without tracemalloc overhead
    total_time = 0.0
    for run in range(repetitions):
        start_time = time.perf_counter()
        run_solver(algorithm_name, num_vertices, initial_edges, removals, queries)
        end_time = time.perf_counter()
        total_time = total_time + (end_time - start_time)

    avg_time_sec = total_time / repetitions

    # Separate pass for peak memory measurement so profiling does not slow down timing
    tracemalloc.start()
    run_solver(algorithm_name, num_vertices, initial_edges, removals, queries)
    memory_stats = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    peak_bytes = memory_stats[1]
    peak_memory_kb = peak_bytes / 1024.0
    return {
        "avg_time": avg_time_sec,
        "peak_memory_kb": peak_memory_kb,
        "output": first_output,
    }


def save_and_print_row(rows, dataset_name, vertices, initial_edges, removals, algorithm_name, stats, status):
    """Store one CSV row and print a formatted summary line."""
    avg_t = round(stats["avg_time"], 6)
    mem_kb = round(stats["peak_memory_kb"], 2)

    row_dict = {
        "dataset": dataset_name,
        "vertices": vertices,
        "initial_edges": initial_edges,
        "removals": removals,
        "algorithm": algorithm_name,
        "avg_time_sec": avg_t,
        "peak_memory_kb": mem_kb,
        "correctness": status,
    }
    rows.append(row_dict)

    print(
        dataset_name.ljust(12),
        str(vertices).rjust(6),
        str(initial_edges).rjust(7),
        str(removals).rjust(6),
        "|",
        algorithm_name.ljust(18),
        str(avg_t).rjust(12),
        str(mem_kb).rjust(14),
        status.rjust(8),
    )


def run_benchmarks(repetitions=5, base_seed=2026, output_csv_path=None):
    """Run benchmarks for all 5 datasets and save results to CSV."""
    if output_csv_path is None:
        output_csv_path = os.path.join(
            os.path.dirname(__file__), "data", "benchmark_results.csv"
        )

    output_folder = os.path.dirname(output_csv_path)
    if output_folder != "" and not os.path.exists(output_folder):
        os.makedirs(output_folder)

    rows = []

    print("=" * 84)
    print(f"BENCHMARK SUITE (repetitions={repetitions}, seed={base_seed})")
    print("=" * 84)
    print(
        "Dataset".ljust(12),
        "V".rjust(6),
        "E".rjust(7),
        "Q".rjust(6),
        "|",
        "Algorithm".ljust(18),
        "Avg Time (s)".rjust(12),
        "Peak Mem (KB)".rjust(14),
        "Status".rjust(8),
    )
    print("-" * 84)

    for i in range(len(DATASET_SPECS)):
        spec = DATASET_SPECS[i]
        name = spec["name"]
        v = spec["vertices"]
        e = spec["edges"]
        q = spec["removals"]

        # 1. Generate reproducible dataset (excluded from timing)
        dataset = generate_benchmark_dataset(v, e, q, seed=base_seed + i)

        # 2. Measure both algorithms on the exact same dataset
        dsu_stats = measure_algorithm(
            "Reverse DSU", v, dataset["edges"], dataset["removals"], dataset["queries"], repetitions=repetitions
        )
        bfs_stats = measure_algorithm(
            "BFS Recomputation", v, dataset["edges"], dataset["removals"], dataset["queries"], repetitions=repetitions
        )

        # 3. Verify outputs match identically
        if dsu_stats["output"] == bfs_stats["output"]:
            status = "PASS"
        else:
            status = "FAIL"

        # 4. Save and display results
        save_and_print_row(rows, name, v, e, q, "Reverse DSU", dsu_stats, status)
        save_and_print_row(rows, name, v, e, q, "BFS Recomputation", bfs_stats, status)

    # 5. Write results to CSV file using simple csv.writer
    with open(output_csv_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow([
            "dataset",
            "vertices",
            "initial_edges",
            "removals",
            "algorithm",
            "avg_time_sec",
            "peak_memory_kb",
            "correctness",
        ])
        for row in rows:
            writer.writerow([
                row["dataset"],
                row["vertices"],
                row["initial_edges"],
                row["removals"],
                row["algorithm"],
                row["avg_time_sec"],
                row["peak_memory_kb"],
                row["correctness"],
            ])

    print("-" * 84)
    print(f"Benchmark results saved to: {output_csv_path}")
    print("=" * 84)
    return rows


if __name__ == "__main__":
    run_benchmarks(repetitions=5)
