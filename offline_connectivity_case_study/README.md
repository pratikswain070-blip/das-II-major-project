# Offline Connectivity After Edge Removals
**Case Study No. 64: Reverse Processing & Disjoint Set Union (DSU)**

- **Name:** Pratik Swain | **Roll Number:** `150096725184` | **College:** ITM Skills University, Kharghar
- **Batch:** `2025-2029` | **Course:** BTech (CSE) | **Subject:** DSA-II | **Submission Date:** December 6, 2026

An academic Data Structures and Algorithms (DSA-II) case study investigating **Reverse Processing + Disjoint Set Union (DSU)** versus **Repeated Breadth-First Search (BFS)** for answering connectivity queries across edge removals in an undirected graph.

## Project Structure

```text
offline_connectivity_case_study/
├── main.py                     # Unified CLI runner (demo, test, benchmark, visualize, ui, all)
├── ui_server.py                # Built-in Python HTTP server for the interactive web UI
├── ui/
│   └── index.html              # Beginner-friendly interactive visualizer, tests, and charts UI
├── dsu.py                      # DSU from scratch (iterative Path Compression + Union by Size)
├── bfs.py                      # Reference BFS connectivity recomputation solver
├── reverse_processing.py       # Offline Reverse Processing + DSU solver
├── test_cases.py               # 12 structured deterministic test cases + unittest suite
├── random_testing.py           # Fixed-seed (seed=42) random differential testing
├── benchmark.py                # 5-repetition runtime & tracemalloc memory benchmarking
├── visualization.py            # Matplotlib PNG graph generator
├── requirements.txt            # Python dependencies (matplotlib)
├── data/
│   ├── sample_input.json       # Specification 5-vertex sample input
│   └── benchmark_results.csv   # Measured benchmark results
├── graphs/
│   ├── runtime_comparison.png  # Vertices vs Average Execution Time
│   ├── removals_comparison.png # Removals vs Average Execution Time
│   └── memory_comparison.png   # Peak Traced Memory Comparison
├── reports/
│   ├── case_study_report.pdf   # Formatted 20-page B&W university project report with logo (PDF)
│   ├── case_study_report.md    # Complete 12-section academic report matching the PDF (Markdown)
│   ├── algorithm_design.pdf    # Algorithm design & 12 scenario answers in matching B&W + logo (PDF)
│   ├── algorithm_design.md     # Design, complexity, and 12 special scenario answers
│   ├── experimental_analysis.md# Validation table and measured benchmark interpretation
│   └── viva_preparation.md     # 25 core + 5 challenging viva questions and answers
└── presentation/
    ├── Offline_Connectivity_Case_Study_64.pptx # 4-slide PowerPoint deck (PPTX)
    └── presentation_content.md                 # 4-slide classroom presentation (Markdown)
```

## Setup (macOS)

Requires Python 3 and `matplotlib`:

```bash
cd offline_connectivity_case_study
python3 -m pip install -r requirements.txt
```

## Exact Commands to Run

Run individual modules or use `main.py`:

```bash
# 1. Run the sample timeline walkthrough (data/sample_input.json)
python3 main.py --mode demo

# 2. Run deterministic tests and 100 random differential tests
python3 main.py --mode test
# Or run directly:
python3 test_cases.py
python3 random_testing.py
python3 -m unittest test_cases.py

# 3. Run benchmarks (validates correctness first, then writes data/benchmark_results.csv)
python3 main.py --mode benchmark

# 4. Generate Matplotlib PNG charts in graphs/
python3 main.py --mode visualize

# 5. Launch the simple interactive web UI (opens http://127.0.0.1:8050 in browser)
python3 main.py --mode ui
# Or run directly:
python3 ui_server.py

# 6. Run the complete pipeline end-to-end (demo -> tests -> benchmarks -> graphs)
python3 main.py --mode all
```

## Key Deliverables

- [Case Study Report (PDF, 20 pages)](reports/case_study_report.pdf) | [Markdown](reports/case_study_report.md)
- [Algorithm Design Document (PDF)](reports/algorithm_design.pdf) | [Markdown](reports/algorithm_design.md)
- [Experimental Analysis](reports/experimental_analysis.md)
- [Viva Preparation Guide](reports/viva_preparation.md)
- [4-Slide Presentation (PPTX)](presentation/Offline_Connectivity_Case_Study_64.pptx) | [Markdown](presentation/presentation_content.md)
- [Benchmark CSV](data/benchmark_results.csv)
- Graphs: [Runtime](graphs/runtime_comparison.png) | [Removals](graphs/removals_comparison.png) | [Memory](graphs/memory_comparison.png)
