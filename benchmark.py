import csv
import os
import platform
import sys
import tracemalloc

os.environ["MPLCONFIGDIR"] = "/tmp/mpl_config"
import matplotlib.pyplot as plt

from exhaustive_search import solve_exhaustive
from backtracking import solve_backtracking
from backtracking_pruning import solve_backtracking_pruning


def measure_peak_memory_kb(solver_fn, numbers, target):
    tracemalloc.start()
    solver_fn(numbers, target)
    _, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return round(peak_mem / 1024.0, 3)


def solve_pruning_rule1_only(numbers, target):
    return solve_backtracking_pruning(numbers, target, use_rule1=True, use_rule2=False)


def solve_pruning_both_rules(numbers, target):
    return solve_backtracking_pruning(numbers, target, use_rule1=True, use_rule2=True)


def run_single_experiment(suite_name, case_label, numbers, target, repeats=3):
    solver_list = [
        ("Baseline Exhaustive", solve_exhaustive),
        ("Backtracking (No Pruning)", solve_backtracking),
        ("Pruning (Rule 1 Only)", solve_pruning_rule1_only),
        ("Pruning (Rule 1 + Rule 2)", solve_pruning_both_rules),
    ]

    rows = []
    baseline_found = None

    for approach_name, solver_fn in solver_list:
        times_ms = []
        last_result = None

        for _ in range(repeats):
            res = solver_fn(numbers, target)
            times_ms.append(res["execution_time"] * 1000.0)
            last_result = res

        avg_ms = sum(times_ms) / len(times_ms)
        min_ms = min(times_ms)
        max_ms = max(times_ms)
        peak_kb = measure_peak_memory_kb(solver_fn, numbers, target)

        if baseline_found is None:
            baseline_found = last_result["found"]

        is_correct = last_result["found"] == baseline_found
        if last_result["found"]:
            if sum(last_result["subset"]) != target:
                is_correct = False

        row = {
            "suite": suite_name,
            "case_label": case_label,
            "input_size": len(numbers),
            "target": target,
            "approach": approach_name,
            "found": last_result["found"],
            "states_visited": last_result["states_visited"],
            "pruned_states": last_result["pruned_states"],
            "run1_ms": round(times_ms[0], 4),
            "run2_ms": round(times_ms[1], 4) if len(times_ms) > 1 else 0.0,
            "run3_ms": round(times_ms[2], 4) if len(times_ms) > 2 else 0.0,
            "avg_time_ms": round(avg_ms, 4),
            "min_time_ms": round(min_ms, 4),
            "max_time_ms": round(max_ms, 4),
            "peak_memory_kb": peak_kb,
            "correctness": "PASS" if is_correct else "FAIL",
        }
        rows.append(row)

    return rows


def generate_scaling_graph(scaling_rows, output_path):
    approaches = [
        ("Baseline Exhaustive", "o-", "#111111"),
        ("Backtracking (No Pruning)", "s--", "#555555"),
        ("Pruning (Rule 1 Only)", "^-.", "#1f77b4"),
        ("Pruning (Rule 1 + Rule 2)", "D-", "#d62728"),
    ]

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    for name, style, color in approaches:
        sizes = []
        states = []
        times = []
        for row in scaling_rows:
            if row["approach"] == name:
                sizes.append(row["input_size"])
                states.append(row["states_visited"])
                times.append(row["avg_time_ms"])

        axes[0].plot(sizes, states, style, color=color, linewidth=2, markersize=6, label=name)
        axes[1].plot(sizes, times, style, color=color, linewidth=2, markersize=6, label=name)

    axes[0].set_title("States Visited vs Input Size (Log Scale)", fontsize=11, fontweight="bold")
    axes[0].set_xlabel("Input Size (n)", fontsize=10)
    axes[0].set_ylabel("Visited States (log10)", fontsize=10)
    axes[0].set_yscale("log")
    axes[0].grid(True, linestyle="--", alpha=0.5)
    axes[0].legend(fontsize=8)

    axes[1].set_title("Average Execution Time vs Input Size", fontsize=11, fontweight="bold")
    axes[1].set_xlabel("Input Size (n)", fontsize=10)
    axes[1].set_ylabel("Average Execution Time (ms)", fontsize=10)
    axes[1].grid(True, linestyle="--", alpha=0.5)
    axes[1].legend(fontsize=8)

    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def generate_scenario_graph(scenario_rows, output_path):
    case_labels = []
    for row in scenario_rows:
        if row["case_label"] not in case_labels:
            case_labels.append(row["case_label"])

    approaches = [
        ("Baseline Exhaustive", "#222222"),
        ("Backtracking (No Pruning)", "#777777"),
        ("Pruning (Rule 1 Only)", "#1f77b4"),
        ("Pruning (Rule 1 + Rule 2)", "#d62728"),
    ]

    x_positions = list(range(len(case_labels)))
    bar_width = 0.2

    fig, ax = plt.subplots(figsize=(11, 5))

    for idx, (app_name, color) in enumerate(approaches):
        values = []
        for label in case_labels:
            val = 1
            for row in scenario_rows:
                if row["case_label"] == label and row["approach"] == app_name:
                    val = max(1, row["states_visited"])
            values.append(val)

        offsets = []
        for x in x_positions:
            offsets.append(x + (idx - 1.5) * bar_width)

        ax.bar(offsets, values, width=bar_width, label=app_name, color=color)

    ax.set_yscale("log")
    ax.set_ylim(0.5, 5000000)
    ax.set_xticks(x_positions)
    ax.set_xticklabels(case_labels, fontsize=9)
    ax.set_ylabel("States Visited (Log Scale)", fontsize=10)
    ax.set_title("Pruning Audit Across Contrast Scenarios", fontsize=11, fontweight="bold", pad=28)
    ax.grid(True, axis="y", linestyle="--", alpha=0.5)
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, 1.11), ncol=4, frameon=True)

    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def main():
    os.makedirs("results", exist_ok=True)

    print("=========================================================================")
    print("  RUNNING BENCHMARK SUITE (CONTROLLED PRUNING AUDIT)")
    print("=========================================================================")
    print("Python Version :", sys.version.split()[0])
    print("Platform       :", platform.platform())
    print("Processor      :", platform.processor() or platform.machine())
    print("-------------------------------------------------------------------------")

    all_rows = []
    scaling_rows = []
    scenario_rows = []

    input_sizes = [4, 8, 12, 14, 16, 18, 20]
    for n in input_sizes:
        numbers = []
        for i in range(1, n + 1):
            numbers.append(i * 2)
        target = (n * 2) + 1
        label = f"EvenList_OddTarget_n{n}"
        rows = run_single_experiment("Scaling", label, numbers, target, repeats=3)
        for r in rows:
            all_rows.append(r)
            scaling_rows.append(r)

    contrast_cases = [
        (
            "High Overshoot\n(n=18, even/odd)",
            list(range(2, 37, 2)),
            19,
        ),
        (
            "Target > Total Sum\n(n=18, Rule 2 Rescue)",
            list(range(1, 19)),
            200,
        ),
        (
            "Minimal Pruning\n(n=16, ones+1000)",
            [1] * 15 + [1000],
            16,
        ),
        (
            "Late Valid Element\n(n=16, match at end)",
            [50] * 15 + [5],
            5,
        ),
    ]

    for label, numbers, target in contrast_cases:
        rows = run_single_experiment("Contrast", label.replace("\n", " "), numbers, target, repeats=3)
        for r in rows:
            all_rows.append(r)
            r_chart = dict(r)
            r_chart["case_label"] = label
            scenario_rows.append(r_chart)

    csv_path = os.path.join("results", "benchmark_results.csv")
    fieldnames = [
        "suite",
        "case_label",
        "input_size",
        "target",
        "approach",
        "found",
        "states_visited",
        "pruned_states",
        "run1_ms",
        "run2_ms",
        "run3_ms",
        "avg_time_ms",
        "min_time_ms",
        "max_time_ms",
        "peak_memory_kb",
        "correctness",
    ]
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in all_rows:
            writer.writerow(row)

    print(f"{'Suite':<9} {'Size':>4} {'Approach':<26} {'Visited':>9} {'Pruned':>7} {'Avg(ms)':>10} {'Mem(KB)':>8} {'Status':>6}")
    print("-" * 85)
    for r in all_rows:
        print(
            f"{r['suite']:<9} {r['input_size']:>4} {r['approach']:<26} "
            f"{r['states_visited']:>9} {r['pruned_states']:>7} "
            f"{r['avg_time_ms']:>10.4f} {r['peak_memory_kb']:>8.3f} {r['correctness']:>6}"
        )

    graph_path = os.path.join("results", "performance_graph.png")
    scenario_graph_path = os.path.join("results", "scenario_comparison.png")
    generate_scaling_graph(scaling_rows, graph_path)
    generate_scenario_graph(scenario_rows, scenario_graph_path)

    print("=========================================================================")
    print("Saved CSV   :", csv_path)
    print("Saved Graph :", graph_path)
    print("Saved Graph :", scenario_graph_path)
    print("=========================================================================")


if __name__ == "__main__":
    main()
