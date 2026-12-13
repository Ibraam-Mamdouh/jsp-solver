from jsp.parser import load_instance
from jsp.backtracking import solve_backtracking

def test_solve_backtracking():

    print("Testing Backtracking Algorithm")

    file_path = "Data/jobshop1.txt"
    instance_name = "abz5"
    max_states = 100000

    try:
        print(f"Loading instance '{instance_name}'...")

        instance = load_instance(file_path, instance_name)

        print(
            f"Instance loaded successfully! "
            f"Jobs: {instance.n_jobs}, "
            f"Machines: {instance.n_machines}"
        )

        print(
            f"Running Backtracking solver "
            f"with {max_states} states..."
        )

        result = solve_backtracking(
            instance,
            max_states=max_states
        )

        print("\n--- Backtracking Results ---")
        print(f"States Explored: {result.states_explored}")
        print(f"Pruned Branches: {result.pruned_branches}")
        print(f"Execution Time: {result.execution_time_sec} sec")

        if result.best_schedule is not None:

            print("\n[SUCCESS] Schedule found!")

            print(f"Best Makespan: {result.best_makespan}")

            print(
                f"Resource Utilization: "
                f"{result.best_utilization}%"
            )

            print(
                f"Total Scheduled Operations: "
                f"{len(result.best_schedule.operations)}"
            )

            print(f"Optimal Solution: {result.is_optimal}")

            if result.limit_reached:
                print("[WARNING] State limit reached. "
                      "Optimality is not guaranteed.")

            print("\nSample of scheduled operations:")

            for op in result.best_schedule.operations[:5]:
                print(
                    f"Job {op.job_id}, "
                    f"Op {op.op_index} -> "
                    f"Machine {op.machine}: "
                    f"Start={op.start}, End={op.end}"
                )

        elif result.limit_reached:
            print(
                "\n[SEARCH LIMIT] No solution found "
                "within the state limit."
            )

        else:
            print(
                "\n[NO SOLUTION] Search completed "
                "without finding a valid schedule."
            )

    except Exception as e:
        print(f"\n[ERROR] An error occurred during testing: {e}")


if __name__ == "__main__":
    test_solve_backtracking()
