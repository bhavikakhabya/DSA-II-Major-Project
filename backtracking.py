import time
from exhaustive_search import validate_input


def _backtrack_recursive(numbers, target, index, current_subset, current_sum, stats):
    stats["visited"] = stats["visited"] + 1

    if current_sum == target:
        return True, list(current_subset)

    if index == len(numbers):
        return False, []

    current_subset.append(numbers[index])
    found, result = _backtrack_recursive(
        numbers,
        target,
        index + 1,
        current_subset,
        current_sum + numbers[index],
        stats,
    )
    if found:
        return True, result

    current_subset.pop()

    found, result = _backtrack_recursive(
        numbers,
        target,
        index + 1,
        current_subset,
        current_sum,
        stats,
    )
    if found:
        return True, result

    return False, []


def solve_backtracking(numbers, target):
    is_valid, error_message = validate_input(numbers, target)
    if not is_valid:
        raise ValueError(error_message)

    start_time = time.perf_counter()

    stats = {"visited": 0}
    current_subset = []
    found, valid_subset = _backtrack_recursive(
        numbers, target, 0, current_subset, 0, stats
    )

    end_time = time.perf_counter()

    return {
        "approach": "Backtracking without Pruning",
        "found": found,
        "subset": valid_subset,
        "states_visited": stats["visited"],
        "pruned_states": 0,
        "execution_time": end_time - start_time,
    }

