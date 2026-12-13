import csv
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from exhaustive_search import solve_exhaustive, validate_input
from backtracking import solve_backtracking
from backtracking_pruning import solve_backtracking_pruning, unsafe_pruning_demo


def build_small_trace(numbers, target):
    if len(numbers) > 6:
        return []

    n = len(numbers)
    remaining = [0] * (n + 1)
    total = 0
    for i in range(n - 1, -1, -1):
        total = total + numbers[i]
        remaining[i] = total

    trace = []

    def walk(index, subset, current_sum):
        if len(trace) >= 60:
            return False

        if current_sum == target:
            trace.append({
                "index": index,
                "subset": list(subset),
                "current_sum": current_sum,
                "remaining_max": remaining[index],
                "status": "FOUND",
                "reason": "current_sum equals target",
            })
            return True

        if current_sum > target:
            trace.append({
                "index": index,
                "subset": list(subset),
                "current_sum": current_sum,
                "remaining_max": remaining[index],
                "status": "PRUNED_RULE_1",
                "reason": "current_sum > target (overshoot)",
            })
            return False

        if index == n:
            trace.append({
                "index": index,
                "subset": list(subset),
                "current_sum": current_sum,
                "remaining_max": 0,
                "status": "DEAD_END",
                "reason": "reached end of list without matching target",
            })
            return False

        if current_sum + remaining[index] < target:
            trace.append({
                "index": index,
                "subset": list(subset),
                "current_sum": current_sum,
                "remaining_max": remaining[index],
                "status": "PRUNED_RULE_2",
                "reason": "current_sum + remaining_sum < target (unreachable)",
            })
            return False

        trace.append({
            "index": index,
            "subset": list(subset),
            "current_sum": current_sum,
            "remaining_max": remaining[index],
            "status": "EXPLORE",
            "reason": f"branching on element {numbers[index]}",
        })

        subset.append(numbers[index])
        if walk(index + 1, subset, current_sum + numbers[index]):
            return True
        subset.pop()

        return walk(index + 1, subset, current_sum)

    walk(0, [], 0)
    return trace


class AuditRequestHandler(BaseHTTPRequestHandler):

    def _send_json(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, file_path, content_type):
        if not os.path.isfile(file_path):
            self.send_error(404, "File not found")
            return
        with open(file_path, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self._send_file(os.path.join(PROJECT_DIR, "web", "index.html"), "text/html; charset=utf-8")
        elif self.path == "/results/performance_graph.png":
            self._send_file(os.path.join(PROJECT_DIR, "results", "performance_graph.png"), "image/png")
        elif self.path == "/results/scenario_comparison.png":
            self._send_file(os.path.join(PROJECT_DIR, "results", "scenario_comparison.png"), "image/png")
        elif self.path == "/api/benchmarks":
            csv_path = os.path.join(PROJECT_DIR, "results", "benchmark_results.csv")
            rows = []
            if os.path.isfile(csv_path):
                with open(csv_path, "r", newline="") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        rows.append(row)
            self._send_json(200, {"rows": rows})
        else:
            self.send_error(404, "Not found")

    def do_POST(self):
        if self.path == "/api/solve":
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            try:
                data = json.loads(raw.decode("utf-8"))
                numbers = data.get("numbers", [])
                target = data.get("target", 0)
            except Exception:
                self._send_json(400, {"error": "Invalid JSON request."})
                return

            is_valid, err_msg = validate_input(numbers, target)
            if not is_valid:
                self._send_json(400, {"error": err_msg})
                return

            if len(numbers) > 20:
                self._send_json(400, {"error": "For live web demo responsiveness, please enter at most 20 numbers (Baseline checks 2^n subsets)."})
                return

            r1 = solve_exhaustive(numbers, target)
            r2 = solve_backtracking(numbers, target)
            r3 = solve_backtracking_pruning(numbers, target, use_rule1=True, use_rule2=False)
            r4 = solve_backtracking_pruning(numbers, target, use_rule1=True, use_rule2=True)
            unsafe_found, unsafe_subset = unsafe_pruning_demo(numbers, target)

            for r in [r1, r2, r3, r4]:
                r["time_ms"] = round(r["execution_time"] * 1000.0, 4)

            trace = build_small_trace(numbers, target)

            self._send_json(200, {
                "numbers": numbers,
                "target": target,
                "results": [r1, r2, r3, r4],
                "unsafe_demo": {
                    "found": unsafe_found,
                    "subset": unsafe_subset,
                    "missed_valid": (r1["found"] is True and unsafe_found is False),
                },
                "trace": trace,
            })
        else:
            self.send_error(404, "Not found")

    def log_message(self, format, *args):
        pass


def run_server(port=8050):
    server = HTTPServer(("127.0.0.1", port), AuditRequestHandler)
    print(f"Presentation website running at http://127.0.0.1:{port}")
    print("Press Ctrl+C to stop the server.")
    server.serve_forever()


if __name__ == "__main__":
    run_server()

