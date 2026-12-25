# Compares how much work three backward chaining strategies do on the same
# stocks. The strategies differ only in which matching rule they try first.

from itertools import permutations
from time import perf_counter_ns
from statistics import mean, median

from engine import backward_chaining
from finance import financial_rules, financial_probabilities, generate_financial_facts
from financial_cases import generate_financial_cases, validate_cases

STRATEGIES = ["basic", "unknown", "probability"]

# The conclusion every search tries to prove.
GOAL = "passes_screening"

# How many times each search is timed.
REPETITIONS = 30


# Run every strategy on every stock with every ordering of the top-level rules.
# This gives 64 stocks x 6 orderings x 3 strategies = 1152 results.
# Each result stores the median time of 30 repeated searches.
def run_experiments():
    results = []

    # Only the rules that prove the goal compete with each other, so only their
    # order is varied. Each supporting rule is the only way to prove its fact.
    top_level_rules = [rule for rule in financial_rules if rule["conclusion"] == GOAL]
    supporting_rules = [rule for rule in financial_rules if rule["conclusion"] != GOAL]

    cases = generate_financial_cases()
    validate_cases(cases)

    for case in cases:
        facts = generate_financial_facts(case["stock_data"])

        # Testing every ordering keeps the original rule order from giving one
        # strategy an unfair advantage.
        for order in permutations(top_level_rules):
            ordered_rules = list(order) + supporting_rules

            for strategy in STRATEGIES:
                # Run once without timing, because the first call can be slower.
                # The search always gives the same answer and counts for the
                # same input, so they only need to be saved once.
                result, checked, attempted, applied = backward_chaining(
                    ordered_rules, facts, GOAL, strategy, financial_probabilities
                )

                # Stop if the answer is wrong, because the speed of a wrong
                # answer is meaningless.
                assert result == case["expected_result"], f"{case['case_id']} {strategy}: wrong result"

                # Time only the search itself. The timer counts nanoseconds, so
                # divide by 1000 to get microseconds.
                execution_times = []
                for _ in range(REPETITIONS):
                    start = perf_counter_ns()
                    backward_chaining(
                        ordered_rules, facts, GOAL, strategy, financial_probabilities
                    )
                    end = perf_counter_ns()
                    execution_times.append((end - start) / 1000)

                # The median ignores the occasional repetition that was slowed
                # down by other programs on the computer.
                results.append({
                    "case_id": case["case_id"],
                    "strategy": strategy,
                    "rule_order": tuple(rule["id"] for rule in order),
                    "goal_reached": result,
                    "rules_checked": checked,
                    "rules_attempted": attempted,
                    "rules_applied": len(applied),
                    "execution_time_us": median(execution_times)
                })

    return results


# Return the average of one measurement, such as rules_checked, over many runs.
def average(runs, field):
    return mean(run[field] for run in runs)


# Calculate the statistics used to compare the strategies.
def summarize_results(results):
    summary = {}

    for strategy in STRATEGIES:
        runs = [run for run in results if run["strategy"] == strategy]

        # Successful searches can stop early, but unsuccessful ones must try
        # F1, F2 and F3 before giving up, so they are also averaged separately.
        successful = [run for run in runs if run["goal_reached"]]
        unsuccessful = [run for run in runs if not run["goal_reached"]]

        # Each run's time is already the median of its repetitions. The two time
        # rows below are the average and median of those values.
        summary[strategy] = {
            "Total runs": len(runs),
            "Avg. rules checked": average(runs, "rules_checked"),
            "Avg. rules attempted": average(runs, "rules_attempted"),
            "Avg. rules applied": average(runs, "rules_applied"),
            "Avg. time (us)": average(runs, "execution_time_us"),
            "Median time (us)": median(run["execution_time_us"] for run in runs),
            "Avg. checks, successful": average(successful, "rules_checked"),
            "Avg. checks, unsuccessful": average(unsuccessful, "rules_checked"),
        }

    return summary


# Run the full experiment and print the results for each strategy.
if __name__ == "__main__":
    results = run_experiments()
    established = sum(run["goal_reached"] for run in results)

    print(f"Total experimental runs: {len(results)}")
    print(f"Goal established: {established}")
    print(f"Goal unreachable: {len(results) - established}")
    print("All correctness checks passed.")

    for strategy, metrics in summarize_results(results).items():
        print(f"\n{strategy}")
        for name, value in metrics.items():
            print(f"  {name:<26} {round(value, 2):>8}")
