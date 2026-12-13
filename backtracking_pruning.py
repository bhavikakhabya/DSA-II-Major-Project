import time
from exhaustive_search import validate_input


def _compute_remaining_sums(numbers):
    n = len(numbers)
    remaining_sums = [0] * (n + 1)
    running_total = 0

    for i in range(n - 1, -1, -1):
        running_total = running_total + numbers[i]
        remaining_sums[i] = running_total

    return remaining_sums


def _backtrack_pruned_recursive(
    numbers,
    target,
    index,
    current_subset,
    current_sum,
    remaining_sums,
    stats,
    use_rule1,
    use_rule2,
):
    stats["visited"] = stats["visited"] + 1

    if current_sum == target:
        return True, list(current_subset)

    if use_rule1 and current_sum > target:
        stats["pruned"] = stats["pruned"] + 1
        return False, []

    if index == len(numbers):
        return False, []

    if use_rule2 and (current_sum + remaining_sums[index] < target):
        stats["pruned"] = stats["pruned"] + 1
        return False, []

    current_subset.append(numbers[index])
    found, result = _backtrack_pruned_recursive(
        numbers,
        target,
        index + 1,
        current_subset,
        current_sum + numbers[index],
        remaining_sums,
        stats,
        use_rule1,
        use_rule2,
    )
    if found:
        return True, result

    current_subset.pop()

    found, result = _backtrack_pruned_recursive(
        numbers,
        target,
        index + 1,
        current_subset,
        current_sum,
        remaining_sums,
        stats,
        use_rule1,
        use_rule2,
    )
    if found:
        return True, result

    return False, []


def solve_backtracking_pruning(
    numbers, target, use_rule1=True, use_rule2=True
):
    is_valid, error_message = validate_input(numbers, target)
    if not is_valid:
        raise ValueError(error_message)

    start_time = time.perf_counter()

    remaining_sums = _compute_remaining_sums(numbers)
    stats = {"visited": 0, "pruned": 0}
    current_subset = []

    found, valid_subset = _backtrack_pruned_recursive(
        numbers,
        target,
        0,
        current_subset,
        0,
        remaining_sums,
        stats,
        use_rule1,
        use_rule2,
    )

    end_time = time.perf_counter()

    if use_rule1 and use_rule2:
        label = "Backtracking with Pruning (Rule 1 + Rule 2)"
    elif use_rule1:
        label = "Backtracking with Pruning (Rule 1 Only)"
    elif use_rule2:
        label = "Backtracking with Pruning (Rule 2 Only)"
    else:
        label = "Backtracking with Pruning (No Rules Active)"

    return {
        "approach": label,
        "found": found,
        "subset": valid_subset,
        "states_visited": stats["visited"],
        "pruned_states": stats["pruned"],
        "execution_time": end_time - start_time,
    }


def unsafe_pruning_demo(numbers, target):
    def _unsafe_helper(index, current_subset, current_sum):
        if current_sum == target:
            return True, list(current_subset)
        if index == len(numbers):
            return False, []

        if current_sum + numbers[index] > target:
            return False, []

        current_subset.append(numbers[index])
        found, res = _unsafe_helper(index + 1, current_subset, current_sum + numbers[index])
        if found:
            return True, res
        current_subset.pop()

        return _unsafe_helper(index + 1, current_subset, current_sum)

    return _unsafe_helper(0, [], 0)

