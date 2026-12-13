import time


def validate_input(numbers, target):
    if not isinstance(numbers, list):
        return False, "Input 'numbers' must be a Python list."

    if isinstance(target, bool) or not isinstance(target, int):
        return False, "Target must be an integer."

    if target < 0:
        return False, "Target must be a non-negative integer (0 or greater)."

    for item in numbers:
        if isinstance(item, bool) or not isinstance(item, int):
            return False, "Every element in 'numbers' must be an integer."
        if item <= 0:
            return False, "Every element in 'numbers' must be a positive integer (> 0)."

    return True, "Valid input."


def solve_exhaustive(numbers, target):
    is_valid, error_message = validate_input(numbers, target)
    if not is_valid:
        raise ValueError(error_message)

    start_time = time.perf_counter()

    n = len(numbers)
    total_subsets = 2 ** n
    states_visited = 0
    found = False
    valid_subset = []

    for subset_code in range(total_subsets):
        states_visited = states_visited + 1
        current_subset = []
        current_sum = 0
        temp = subset_code

        for i in range(n):
            if temp % 2 == 1:
                current_subset.append(numbers[i])
                current_sum = current_sum + numbers[i]
            temp = temp // 2

        if current_sum == target and not found:
            found = True
            valid_subset = current_subset

    end_time = time.perf_counter()

    return {
        "approach": "Baseline Exhaustive Search",
        "found": found,
        "subset": valid_subset,
        "states_visited": states_visited,
        "pruned_states": 0,
        "execution_time": end_time - start_time,
    }

