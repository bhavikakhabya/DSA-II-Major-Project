from exhaustive_search import solve_exhaustive, validate_input
from backtracking import solve_backtracking
from backtracking_pruning import solve_backtracking_pruning


def print_result(result):
    print("------------------------------------------------------------")
    print("Approach       :", result["approach"])
    print("Subset Found?  :", result["found"])
    if result["found"]:
        print("Valid Subset   :", result["subset"], "(Sum =", sum(result["subset"]), ")")
    else:
        print("Valid Subset   : None")
    print("States Visited :", result["states_visited"])
    print("Pruned States  :", result["pruned_states"])
    print("Execution Time :", round(result["execution_time"] * 1000, 4), "ms")


def run_comparison(numbers, target):
    print("============================================================")
    print("  CASE STUDY NO. 125: BACKTRACKING SEARCH WITH PRUNING AUDIT")
    print("============================================================")
    print("Input Numbers :", numbers)
    print("Target Sum    :", target)

    is_valid, message = validate_input(numbers, target)
    if not is_valid:
        print("Input Error   :", message)
        return

    res_exhaustive = solve_exhaustive(numbers, target)
    res_backtracking = solve_backtracking(numbers, target)
    res_rule1 = solve_backtracking_pruning(numbers, target, use_rule1=True, use_rule2=False)
    res_pruned = solve_backtracking_pruning(numbers, target, use_rule1=True, use_rule2=True)

    print_result(res_exhaustive)
    print_result(res_backtracking)
    print_result(res_rule1)
    print_result(res_pruned)
    print("------------------------------------------------------------")

    all_agree = (
        res_exhaustive["found"]
        == res_backtracking["found"]
        == res_rule1["found"]
        == res_pruned["found"]
    )
    print("Consistency Check (All Approaches Agree):", all_agree)
    print("============================================================")


def get_user_input():
    print("Choose an option:")
    print("1. Run default example: Numbers = [2, 3, 5, 7], Target = 10")
    print("2. Enter custom numbers and target")
    choice = input("Enter 1 or 2 (press Enter for default): ").strip()

    if choice == "2":
        raw_numbers = input("Enter positive integers separated by spaces: ").strip()
        raw_target = input("Enter non-negative target integer: ").strip()
        try:
            numbers = []
            if raw_numbers != "":
                parts = raw_numbers.split()
                for part in parts:
                    numbers.append(int(part))
            target = int(raw_target)
            return numbers, target
        except ValueError:
            print("Invalid number format entered. Using default example instead.")

    return [2, 3, 5, 7], 10


if __name__ == "__main__":
    nums, tgt = get_user_input()
    run_comparison(nums, tgt)

