"""
Visualization module for benchmark results using Matplotlib.

Reads data/benchmark_results.csv and creates three PNG graphs in graphs/:
1. runtime_comparison.png
2. removals_comparison.png
3. memory_comparison.png
"""

import csv
import os
import tempfile

# Use a writable temp folder for Matplotlib cache on macOS
os.environ.setdefault(
    "MPLCONFIGDIR", os.path.join(tempfile.gettempdir(), "matplotlib_cache")
)

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def load_benchmark_csv(csv_path):
    """Read benchmark_results.csv and separate rows for Reverse DSU and BFS."""
    dsu_rows = []
    bfs_rows = []

    with open(csv_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            record = {
                "dataset": row["dataset"],
                "vertices": int(row["vertices"]),
                "initial_edges": int(row["initial_edges"]),
                "removals": int(row["removals"]),
                "algorithm": row["algorithm"],
                "avg_time_sec": float(row["avg_time_sec"]),
                "peak_memory_kb": float(row["peak_memory_kb"]),
                "correctness": row["correctness"],
            }
            if record["algorithm"] == "Reverse DSU":
                dsu_rows.append(record)
            elif record["algorithm"] == "BFS Recomputation":
                bfs_rows.append(record)

    return dsu_rows, bfs_rows


def format_chart(ax, title, xlabel, ylabel):
    """Apply clean titles, labels, grid lines, and legend to a plot."""
    ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel(xlabel, fontsize=11)
    ax.set_ylabel(ylabel, fontsize=11)
    ax.tick_params(axis="both", labelsize=10)
    ax.grid(True, linestyle="--", alpha=0.55)
    ax.legend(fontsize=10, frameon=True)


def plot_line_chart(dsu_rows, bfs_rows, x_key, dsu_color, bfs_color, bfs_marker, title, xlabel, ylabel, output_path):
    """Helper to plot a 2-line comparison chart (Reverse DSU vs Repeated BFS)."""
    dsu_x = []
    dsu_y = []
    for row in dsu_rows:
        dsu_x.append(row[x_key])
        dsu_y.append(row["avg_time_sec"])

    bfs_x = []
    bfs_y = []
    for row in bfs_rows:
        bfs_x.append(row[x_key])
        bfs_y.append(row["avg_time_sec"])

    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.plot(dsu_x, dsu_y, marker="o", linewidth=2.2, color=dsu_color, label="Reverse Processing + DSU")
    ax.plot(bfs_x, bfs_y, marker=bfs_marker, linewidth=2.2, color=bfs_color, label="Repeated BFS Recomputation")

    format_chart(ax, title, xlabel, ylabel)
    fig.tight_layout()
    fig.savefig(output_path, dpi=200)
    plt.close(fig)


def plot_runtime_vs_vertices(dsu_rows, bfs_rows, output_path):
    """Graph 1: Number of Vertices vs Execution Time."""
    plot_line_chart(
        dsu_rows,
        bfs_rows,
        "vertices",
        "#1f77b4",
        "#d62728",
        "s",
        "Dataset Size (Vertices) vs Average Execution Time",
        "Number of Vertices (V)",
        "Average Execution Time (seconds)",
        output_path,
    )


def plot_runtime_vs_removals(dsu_rows, bfs_rows, output_path):
    """Graph 2: Number of Edge Removals vs Execution Time."""
    plot_line_chart(
        dsu_rows,
        bfs_rows,
        "removals",
        "#2ca02c",
        "#ff7f0e",
        "^",
        "Number of Edge Removals vs Average Execution Time",
        "Number of Edge Removals (Q)",
        "Average Execution Time (seconds)",
        output_path,
    )


def plot_memory_comparison(dsu_rows, bfs_rows, output_path):
    """Graph 3: Peak Memory Usage Comparison across dataset scales."""
    labels = []
    dsu_mem = []
    bfs_mem = []
    for i in range(len(dsu_rows)):
        dsu_row = dsu_rows[i]
        bfs_row = bfs_rows[i]
        label = dsu_row["dataset"] + "\n(V=" + str(dsu_row["vertices"]) + ")"
        labels.append(label)
        dsu_mem.append(dsu_row["peak_memory_kb"])
        bfs_mem.append(bfs_row["peak_memory_kb"])

    bar_width = 0.36
    dsu_positions = []
    bfs_positions = []
    tick_positions = []
    for i in range(len(labels)):
        tick_positions.append(i)
        dsu_positions.append(i - bar_width / 2)
        bfs_positions.append(i + bar_width / 2)

    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    ax.bar(dsu_positions, dsu_mem, width=bar_width, color="#1f77b4", label="Reverse Processing + DSU")
    ax.bar(bfs_positions, bfs_mem, width=bar_width, color="#d62728", label="Repeated BFS Recomputation")

    ax.set_xticks(tick_positions)
    ax.set_xticklabels(labels, fontsize=9.5)
    format_chart(
        ax,
        "Peak Memory Usage Comparison (tracemalloc)",
        "Dataset Scale",
        "Peak Traced Memory (KB)",
    )
    fig.tight_layout()
    fig.savefig(output_path, dpi=200)
    plt.close(fig)


def generate_all_graphs(csv_path=None, graphs_dir=None):
    """Generate all three PNG graphs from benchmark_results.csv."""
    base_dir = os.path.dirname(__file__)
    if csv_path is None:
        csv_path = os.path.join(base_dir, "data", "benchmark_results.csv")
    if graphs_dir is None:
        graphs_dir = os.path.join(base_dir, "graphs")

    if not os.path.exists(graphs_dir):
        os.makedirs(graphs_dir)
    dsu_rows, bfs_rows = load_benchmark_csv(csv_path)

    if len(dsu_rows) == 0 or len(bfs_rows) == 0:
        raise RuntimeError(f"Incomplete benchmark data in {csv_path}.")

    runtime_path = os.path.join(graphs_dir, "runtime_comparison.png")
    removals_path = os.path.join(graphs_dir, "removals_comparison.png")
    memory_path = os.path.join(graphs_dir, "memory_comparison.png")

    plot_runtime_vs_vertices(dsu_rows, bfs_rows, runtime_path)
    plot_runtime_vs_removals(dsu_rows, bfs_rows, removals_path)
    plot_memory_comparison(dsu_rows, bfs_rows, memory_path)

    print("Generated graphs:")
    print(f"  - {runtime_path}")
    print(f"  - {removals_path}")
    print(f"  - {memory_path}")
    return [runtime_path, removals_path, memory_path]


if __name__ == "__main__":
    generate_all_graphs()
