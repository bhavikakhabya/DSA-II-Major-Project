from exhaustive_search import solve_exhaustive
from backtracking import solve_backtracking
from backtracking_pruning import solve_backtracking_pruning, unsafe_pruning_demo


def count_frequencies(items):
    freq = {}
    for x in items:
        if x in freq:
            freq[x] = freq[x] + 1
        else:
            freq[x] = 1
    return freq


def is_valid_subset_of(subset, numbers, target):
    if sum(subset) != target:
        return False, "Subset sum does not equal target."

    available = count_frequencies(numbers)
    used = count_frequencies(subset)

    for value in used:
        if value not in available:
            return False, "Subset contains an element not in input list."
        if used[value] > available[value]:
            return False, "Subset uses an element more times than available."

    return True, "Valid subset."


def independent_oracle_exists(numbers, target):
    def check(idx, current_sum):
        if current_sum == target:
            return True
        if idx == len(numbers):
            return False
        if check(idx + 1, current_sum + numbers[idx]):
            return True
        return check(idx + 1, current_sum)

    return check(0, 0)


def run_valid_tests():
    test_suite = [
        {
            "id": "N1",
            "category": "Normal",
            "name": "Standard example (subset exists)",
            "numbers": [2, 3, 5, 7],
            "target": 10,
            "expected_found": True,
        },
        {
            "id": "N2",
            "category": "Normal",
            "name": "Multiple elements needed",
            "numbers": [4, 8, 12, 5, 1],
            "target": 13,
            "expected_found": True,
        },
        {
            "id": "N3",
            "category": "Normal",
            "name": "No valid subset exists",
            "numbers": [2, 4, 6, 8],
            "target": 7,
            "expected_found": False,
        },
        {
            "id": "B1",
            "category": "Boundary",
            "name": "Target is zero (non-empty list)",
            "numbers": [2, 3, 5],
            "target": 0,
            "expected_found": True,
        },
        {
            "id": "B2",
            "category": "Boundary",
            "name": "Empty list with target zero",
            "numbers": [],
            "target": 0,
            "expected_found": True,
        },
        {
            "id": "B3",
            "category": "Boundary",
            "name": "Empty list with positive target",
            "numbers": [],
            "target": 5,
            "expected_found": False,
        },
        {
            "id": "B4",
            "category": "Boundary",
            "name": "Single-element match",
            "numbers": [9],
            "target": 9,
            "expected_found": True,
        },
        {
            "id": "B5",
            "category": "Boundary",
            "name": "Single-element no match",
            "numbers": [9],
            "target": 4,
            "expected_found": False,
        },
        {
            "id": "B6",
            "category": "Boundary",
            "name": "Target larger than total sum",
            "numbers": [1, 2, 3, 4],
            "target": 50,
            "expected_found": False,
        },
        {
            "id": "B7",
            "category": "Boundary",
            "name": "Target equals total sum",
            "numbers": [1, 2, 3, 4],
            "target": 10,
            "expected_found": True,
        },
        {
            "id": "B8",
            "category": "Boundary",
            "name": "Repeated numbers in input",
            "numbers": [3, 3, 3, 5],
            "target": 6,
            "expected_found": True,
        },

        {
            "id": "A1",
            "category": "Adversarial",
            "name": "All even numbers with odd target (n=16)",
            "numbers": [2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32],
            "target": 15,
            "expected_found": False,
        },
        {
            "id": "A2",
            "category": "Adversarial",
            "name": "All elements larger than target (n=16)",
            "numbers": [50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50],
            "target": 25,
            "expected_found": False,
        },
        {
            "id": "A3",
            "category": "Adversarial",
            "name": "Valid element at the very end (n=15)",
            "numbers": [20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 5],
            "target": 5,
            "expected_found": True,
        },
        {
            "id": "A4",
            "category": "Adversarial",
            "name": "Minimal pruning benefit (many small equal values)",
            "numbers": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 100],
            "target": 13,
            "expected_found": False,
        },
    ]

    passed = 0
    total = len(test_suite)

    print("=========================================================================")
    print("  TEST SUITE: NORMAL, BOUNDARY, AND ADVERSARIAL CASES")
    print("=========================================================================")

    for tc in test_suite:
        numbers = tc["numbers"]
        target = tc["target"]
        expected = tc["expected_found"]

        oracle_ok = True
        if len(numbers) <= 15:
            oracle_ans = independent_oracle_exists(numbers, target)
            if oracle_ans != expected:
                oracle_ok = False

        res1 = solve_exhaustive(numbers, target)
        res2 = solve_backtracking(numbers, target)
        res3 = solve_backtracking_pruning(numbers, target, use_rule1=True, use_rule2=False)
        res4 = solve_backtracking_pruning(numbers, target, use_rule1=True, use_rule2=True)

        results = [res1, res2, res3, res4]
        all_correct = oracle_ok

        for res in results:
            if res["found"] != expected:
                all_correct = False
            if res["found"]:
                ok, _ = is_valid_subset_of(res["subset"], numbers, target)
                if not ok:
                    all_correct = False

        status = "PASS" if all_correct else "FAIL"
        if all_correct:
            passed = passed + 1

        print(f"[{tc['id']}] ({tc['category']}) {tc['name']}")
        print(f"    Input          : numbers={numbers}, target={target}")
        print(f"    Expected Found : {expected}")
        print(
            f"    Actual Found   : Exhaustive={res1['found']} (states={res1['states_visited']}), "
            f"BT={res2['found']} (states={res2['states_visited']}), "
            f"Rule1={res3['found']} (states={res3['states_visited']}, pruned={res3['pruned_states']}), "
            f"Rule1+2={res4['found']} (states={res4['states_visited']}, pruned={res4['pruned_states']})"
        )
        if res4["found"]:
            print(f"    Sample Output  : {res4['subset']} (sum={sum(res4['subset'])})")
        print(f"    Status         : {status}")

    return passed, total


def run_invalid_input_tests():
    invalid_cases = [
        ("I1", "Negative number in list", [2, -3, 5], 4),
        ("I2", "Zero in list", [0, 3, 5], 5),
        ("I3", "Negative target", [2, 3, 5], -1),
        ("I4", "Non-list numbers input", "123", 5),
        ("I5", "Non-integer element in list", [2, "a", 5], 7),
        ("I6", "Boolean element in list", [True, 2], 3),
    ]

    passed = 0
    total = len(invalid_cases)

    print("=========================================================================")
    print("  TEST SUITE: INVALID INPUT VALIDATION")
    print("=========================================================================")

    solvers = [
        ("Exhaustive", solve_exhaustive),
        ("Backtracking", solve_backtracking),
        ("Pruning", solve_backtracking_pruning),
    ]

    for tid, name, numbers, target in invalid_cases:
        rejected_by_all = True
        messages = []

        for solver_name, solver_fn in solvers:
            try:
                solver_fn(numbers, target)
                rejected_by_all = False
                messages.append(f"{solver_name}: DID NOT RAISE")
            except ValueError as err:
                messages.append(f"{solver_name}: ValueError({err})")

        status = "PASS" if rejected_by_all else "FAIL"
        if rejected_by_all:
            passed = passed + 1

        print(f"[{tid}] (Invalid) {name}")
        print(f"    Input    : numbers={numbers!r}, target={target!r}")
        print("    Expected : ValueError raised by all approaches")
        print(f"    Actual   : {messages[0]}")
        print(f"    Status   : {status}")

    return passed, total


def run_unsafe_pruning_counterexample():
    print("=========================================================================")
    print("  COUNTEREXAMPLE: UNSAFE PRUNING RULE")
    print("=========================================================================")
    numbers = [6, 3, 2]
    target = 8

    safe_res = solve_backtracking_pruning(numbers, target)
    unsafe_found, unsafe_subset = unsafe_pruning_demo(numbers, target)

    print(f"Input           : numbers={numbers}, target={target}")
    print(f"Safe Pruning    : found={safe_res['found']}, subset={safe_res['subset']}")
    print(f"Unsafe Pruning  : found={unsafe_found}, subset={unsafe_subset}")
    print("Explanation     : Unsafe pruning skipped the exclude branch for 3 when")
    print("                  6 + 3 = 9 > 8, missing the only valid subset [6, 2].")

    counterexample_demonstrated = (safe_res["found"] is True) and (unsafe_found is False)
    print("Counterexample Verified:", "PASS" if counterexample_demonstrated else "FAIL")
    return 1 if counterexample_demonstrated else 0, 1


if __name__ == "__main__":
    p1, t1 = run_valid_tests()
    p2, t2 = run_invalid_input_tests()
    p3, t3 = run_unsafe_pruning_counterexample()

    total_passed = p1 + p2 + p3
    total_tests = t1 + t2 + t3

    print("=========================================================================")
    print(f"SUMMARY: {total_passed} / {total_tests} test checks PASSED.")
    print("=========================================================================")
