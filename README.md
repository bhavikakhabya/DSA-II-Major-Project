# Case Study No. 125 — Backtracking Search with Pruning Audit

**Course:** Data Structures and Algorithms II (B.Tech CSE — Semester III: Sprint II)  
**Institution:** ITM Skills University (School of Future Tech)  
**Submitted By:** Bhavika Khabya (Roll No. 150096725198)  
**Problem Domain:** Subset Sum Problem (Positive Integers)

---

## 1. Project Description

This project investigates how **safe pruning rules** reduce the exponential search space of backtracking algorithms without removing valid solutions. Using the **Subset Sum Problem** as the benchmark task, the project implements, validates, and audits three approaches in beginner-friendly Python:

1. **Approach 1 — Baseline Exhaustive Search (`exhaustive_search.py`):** Checks all $2^n$ subsets iteratively without pruning. Serves as the ground-truth correctness reference.
2. **Approach 2 — Backtracking without Pruning (`backtracking.py`):** Recursively explores the binary include/exclude decision tree.
3. **Approach 3 — Backtracking with Safe Pruning (`backtracking_pruning.py`):** Adds two provably safe pruning rules:
   - **Rule 1 (Overshoot Pruning):** Stop when `current_sum > target` (safe because all numbers are positive).
   - **Rule 2 (Remaining Sum Pruning):** Stop when `current_sum + remaining_sums[index] < target` (safe because adding all remaining numbers cannot reach `target`).

---

## 2. Objectives

- Formalize inputs, outputs, constraints, assumptions, and correctness invariants for Subset Sum.
- Implement simple, readable Python algorithms using only basic constructs (lists, loops, conditionals, functions, and basic recursion).
- Add pruning rules incrementally (Rule 1 alone, then Rule 1 + Rule 2) and demonstrate why unsafe pruning can silently miss valid answers.
- Measure visited states, pruned states, execution time (averaged over repeated runs), and peak memory across multiple input sizes (`n = 4` to `20`) and contrast scenarios.
- Present an interactive black-and-white localhost web demo for panelist evaluation alongside full academic documentation.

---

## 3. Technologies Used

- **Language:** Python 3.9+
- **Core Modules:** `time`, `tracemalloc`, `csv`, `platform`, `sys`, `json`, `http.server` (Python Standard Library)
- **Graphing:** `matplotlib` (used only in `benchmark.py` for performance charts)
- **Presentation Demo:** Monochrome HTML/CSS/JS frontend connected to Python backend (`web/server.py`)

---

## 4. Folder Structure

```text
Backtracking_Pruning_Audit/
│
├── main.py                     # CLI entry point comparing all approaches on an input
├── exhaustive_search.py        # Approach 1: Baseline exhaustive search + input validation
├── backtracking.py             # Approach 2: Recursive backtracking without pruning
├── backtracking_pruning.py     # Approach 3: Backtracking with Rule 1 & Rule 2 + unsafe demo
├── test_cases.py               # Normal, boundary, adversarial, invalid, and oracle tests
├── benchmark.py                # Controlled experiments, CSV output, and graph generation
├── README.md                   # Project guide and instructions
│
├── web/
│   ├── server.py               # Localhost HTTP server running the Python solvers
│   └── index.html              # Black-and-white interactive panelist demonstration UI
│
├── results/
│   ├── benchmark_results.csv   # Measured timing, state, memory, and status data
│   ├── performance_graph.png   # States visited and runtime vs input size
│   └── scenario_comparison.png # Visited states across contrast scenarios
│
│
└── documentation/
    ├── Algorithm_Design_Document.pdf
    ├── Analytical_Report.pdf
    └── Presentation.pdf
```

---

## 5. How to Install Dependencies

```bash
pip install -r requirements.txt
```

*(Only `matplotlib` is required for plotting graphs in `benchmark.py`. All solver modules, tests, and the localhost web server use Python's built-in standard library.)*

---

## 6. How to Run the Project

### Run Interactive Comparison (`main.py`)
```bash
python3 main.py
```
Press `Enter` to run the default example (`Numbers = [2, 3, 5, 7], Target = 10`), or choose `2` to enter custom positive integers and target sum.

### Run Test & Validation Suite (`test_cases.py`)
```bash
python3 test_cases.py
```
Runs 22 checks across Normal, Boundary, Adversarial, Invalid Input, Independent Oracle, and Unsafe Pruning Counterexample tests.

### Run Benchmarking & Generate Graphs (`benchmark.py`)
```bash
python3 benchmark.py
```
Executes repeated timing trials, measures peak memory with `tracemalloc`, and saves `results/benchmark_results.csv`, `results/performance_graph.png`, and `results/scenario_comparison.png`.

### Launch Panelist Presentation Website (Localhost)
```bash
python3 web/server.py
```
Then open `http://127.0.0.1:8050` in your browser.

---

## 7. Sample Input and Output

**Input:** `Numbers = [2, 3, 5, 7]`, `Target = 10`

```text
Approach       : Baseline Exhaustive Search
Subset Found?  : True
Valid Subset   : [2, 3, 5] (Sum = 10)
States Visited : 16
Pruned States  : 0
------------------------------------------------------------
Approach       : Backtracking without Pruning
Subset Found?  : True
Valid Subset   : [2, 3, 5] (Sum = 10)
States Visited : 4
Pruned States  : 0
------------------------------------------------------------
Approach       : Backtracking with Pruning (Rule 1 + Rule 2)
Subset Found?  : True
Valid Subset   : [2, 3, 5] (Sum = 10)
States Visited : 4
Pruned States  : 0
Consistency Check (All Approaches Agree): True
```

*(Note: Both `[2, 3, 5]` and `[3, 7]` are valid subsets summing to 10; our include-first recursion discovers `[2, 3, 5]` first.)*

