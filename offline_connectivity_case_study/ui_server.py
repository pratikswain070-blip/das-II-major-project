"""
Simple web UI server for Offline Connectivity After Edge Removals.

Uses Python's built-in http.server (no extra libraries needed) to serve a clean,
visual single-page UI (ui/index.html), PNG graphs, trace data, and benchmark CSV rows.
"""

import csv
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import webbrowser

from benchmark import run_benchmarks
from bfs import build_initial_graph, is_connected_bfs, make_undirected_edge, validate_inputs
from dsu import DSU
from reverse_processing import solve_reverse_dsu
from visualization import generate_all_graphs


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def get_active_edge_list(edge_counts):
    """Expand edge_counts dictionary into a sorted list of [u, v] pairs."""
    edges = []
    for edge in sorted(edge_counts):
        count = edge_counts[edge]
        for step in range(count):
            edges.append([edge[0], edge[1]])
    return edges


def build_trace(num_vertices, initial_edges, removals, queries):
    """Build Forward BFS and Reverse DSU step snapshots for visual display."""
    validate_inputs(num_vertices, initial_edges, removals, queries)

    # 1. Forward BFS timeline (State 0 -> State Q)
    adj, edge_counts = build_initial_graph(num_vertices, initial_edges)
    forward_steps = [
        {
            "step": 0,
            "label": "State 0 (Initial Graph)",
            "removed_edge": None,
            "query": None,
            "answer": None,
            "active_edges": get_active_edge_list(edge_counts),
        }
    ]

    for i in range(len(removals)):
        rem_u = removals[i][0]
        rem_v = removals[i][1]
        edge = make_undirected_edge(rem_u, rem_v)

        if edge in edge_counts and edge_counts[edge] > 0:
            edge_counts[edge] = edge_counts[edge] - 1
            if edge_counts[edge] == 0 and rem_u != rem_v:
                adj[rem_u].discard(rem_v)
                adj[rem_v].discard(rem_u)

        q_u = queries[i][0]
        q_v = queries[i][1]
        ans = is_connected_bfs(adj, q_u, q_v)
        forward_steps.append(
            {
                "step": i + 1,
                "label": f"State {i + 1}: Removed ({rem_u}, {rem_v})",
                "removed_edge": [rem_u, rem_v],
                "query": [q_u, q_v],
                "answer": ans,
                "active_edges": get_active_edge_list(edge_counts),
            }
        )

    # 2. Reverse DSU timeline answers aligned to each step
    dsu_answers = solve_reverse_dsu(num_vertices, initial_edges, removals, queries)

    return {
        "num_vertices": num_vertices,
        "forward_steps": forward_steps,
        "dsu_answers": dsu_answers,
    }


def read_benchmark_csv():
    """Read benchmark rows from data/benchmark_results.csv."""
    csv_path = os.path.join(BASE_DIR, "data", "benchmark_results.csv")
    if not os.path.exists(csv_path):
        return []
    rows = []
    with open(csv_path, "r", newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            rows.append(row)
    return rows


class CaseStudyUIHandler(BaseHTTPRequestHandler):
    """HTTP handler serving the simple visual UI and JSON endpoints."""

    def _send_json(self, payload, status_code=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, file_path, content_type):
        if not os.path.exists(file_path):
            self.send_error(404, "File not found")
            return
        with open(file_path, "rb") as file:
            data = file.read()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self._send_file(os.path.join(BASE_DIR, "ui", "index.html"), "text/html; charset=utf-8")
        elif self.path == "/api/benchmarks":
            self._send_json({"rows": read_benchmark_csv()})
        elif self.path.startswith("/graphs/") and self.path.endswith(".png"):
            filename = os.path.basename(self.path)
            self._send_file(os.path.join(BASE_DIR, "graphs", filename), "image/png")
        else:
            self.send_error(404, "Not found")

    def do_POST(self):
        if self.path == "/api/run-benchmarks":
            try:
                run_benchmarks(repetitions=5)
                generate_all_graphs()
                self._send_json({"rows": read_benchmark_csv()})
            except Exception as exc:
                self._send_json({"error": str(exc)}, status_code=500)
            return

        if self.path != "/api/trace":
            self.send_error(404, "Not found")
            return

        content_len = int(self.headers.get("Content-Length", "0"))
        if content_len > 0:
            raw_body = self.rfile.read(content_len)
        else:
            raw_body = b"{}"

        try:
            body = json.loads(raw_body.decode("utf-8"))
            num_vertices = int(body["num_vertices"])
            initial_edges = [(p[0], p[1]) for p in body["initial_edges"]]
            removals = [(p[0], p[1]) for p in body["removals"]]
            queries = [(p[0], p[1]) for p in body["queries"]]
            trace = build_trace(num_vertices, initial_edges, removals, queries)
            self._send_json(trace)
        except (KeyError, ValueError, json.JSONDecodeError) as exc:
            self._send_json({"error": str(exc)}, status_code=400)

    def log_message(self, format, *args):
        # Keep terminal output clean while server runs
        pass


def start_ui_server(host="127.0.0.1", port=8050, open_browser=True):
    """Start the local UI web server."""
    server = ThreadingHTTPServer((host, port), CaseStudyUIHandler)
    url = f"http://{host}:{port}"
    print(f"Case Study UI is running at: {url}")
    print("Press Ctrl+C to stop the server.")
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping UI server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    start_ui_server(port=8050, open_browser=False)
