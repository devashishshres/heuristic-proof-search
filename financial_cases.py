# Generates 64 synthetic stocks that cover every possible combination of the
# six initial facts. Each stock comes with its correct screening result, so the
# reasoning engine can be checked against a known answer.

from itertools import product

from finance import generate_financial_facts

# The six initial facts, named exactly as in finance.py.
# Every combination of True and False values below follows this order.
FACT_NAMES = (
    "price_above_ma50",
    "ma50_above_ma200",
    "high_volume",
    "strong_revenue_growth",
    "strong_earnings_growth",
    "low_debt",
)

# The numbers every synthetic stock must contain.
REQUIRED_FIELDS = {
    "price",
    "ma_50",
    "ma_200",
    "volume",
    "avg_volume",
    "revenue_growth",
    "earnings_growth",
    "debt_to_equity",
}


# Choose stock numbers that make each fact true or false as requested.
# The values are fixed rather than random, so every run gives the same dataset.
def build_stock_data(price_above_ma50, ma50_above_ma200, high_volume,
                     strong_revenue_growth, strong_earnings_growth, low_debt):
    # The price is set relative to ma_50, so ma_50 has to be chosen first.
    ma_50 = 110 if ma50_above_ma200 else 90

    return {
        "price": ma_50 + 10 if price_above_ma50 else ma_50 - 10,
        "ma_50": ma_50,
        "ma_200": 100,
        "volume": 1_500_000 if high_volume else 500_000,
        "avg_volume": 1_000_000,
        "revenue_growth": 0.15 if strong_revenue_growth else 0.05,
        "earnings_growth": 0.15 if strong_earnings_growth else 0.05,
        "debt_to_equity": 0.30 if low_debt else 0.80,
    }


# Work out which of F1, F2 and F3 succeed for one combination of facts.
# This uses plain Boolean logic instead of engine.py, so a mistake in the
# engine cannot affect the expected answers.
def find_successful_paths(price_above_ma50, ma50_above_ma200, high_volume,
                          strong_revenue_growth, strong_earnings_growth, low_debt):
    # These are the intermediate facts from rules F4, F5 and F6.
    positive_trend = price_above_ma50 and ma50_above_ma200
    strong_business = strong_revenue_growth and strong_earnings_growth
    strong_momentum = positive_trend and high_volume

    successful_paths = []

    if positive_trend and strong_business:
        successful_paths.append("F1")

    if high_volume and strong_revenue_growth and low_debt:
        successful_paths.append("F2")

    if strong_momentum and low_debt:
        successful_paths.append("F3")

    return successful_paths


# Build one test case for each of the 2 x 2 x 2 x 2 x 2 x 2 = 64 combinations.
def generate_financial_cases():
    cases = []
    combinations = product([False, True], repeat=len(FACT_NAMES))

    for number, values in enumerate(combinations, start=1):
        successful_paths = find_successful_paths(*values)

        # A stock passes the screening if at least one path succeeds.
        cases.append({
            "case_id": f"case_{number:03d}",
            "stock_data": build_stock_data(*values),
            "expected_facts": {name for name, is_true in zip(FACT_NAMES, values) if is_true},
            "expected_result": len(successful_paths) > 0,
            "successful_paths": successful_paths,
        })

    return cases


# Count the passing combinations a second way, to cross-check the results of
# find_successful_paths. Here F1, F2 and F3 are written using only the six
# initial facts, without any intermediate facts.
def count_expected_passing():
    passing = 0

    for price, trend, volume, revenue, earnings, debt in product([False, True], repeat=6):
        f1 = price and trend and revenue and earnings
        f2 = volume and revenue and debt
        f3 = price and trend and volume and debt

        if f1 or f2 or f3:
            passing += 1

    return passing


# Check that the dataset is complete and correct before it is used.
# Raises an AssertionError that describes the first problem found.
def validate_cases(cases):
    assert len(cases) == 64, f"Expected 64 cases, found {len(cases)}"

    case_ids = {case["case_id"] for case in cases}
    assert len(case_ids) == 64, "Case IDs are not unique"

    for case in cases:
        case_id = case["case_id"]
        stock = case["stock_data"]
        expected_facts = case["expected_facts"]

        missing = REQUIRED_FIELDS - stock.keys()
        assert not missing, f"{case_id}: missing fields {sorted(missing)}"

        # Compare the numbers with the thresholds directly. This does not rely
        # on finance.py, so it can catch a mistake there too.
        conditions = {
            "price_above_ma50": stock["price"] > stock["ma_50"],
            "ma50_above_ma200": stock["ma_50"] > stock["ma_200"],
            "high_volume": stock["volume"] > stock["avg_volume"],
            "strong_revenue_growth": stock["revenue_growth"] > 0.10,
            "strong_earnings_growth": stock["earnings_growth"] > 0.10,
            "low_debt": stock["debt_to_equity"] < 0.50,
        }
        facts_from_numbers = {name for name, is_true in conditions.items() if is_true}
        assert facts_from_numbers == expected_facts, (
            f"{case_id}: numbers give {sorted(facts_from_numbers)}, "
            f"expected {sorted(expected_facts)}"
        )

        # Check that finance.py derives the same facts from the same numbers.
        facts_from_finance = generate_financial_facts(stock)
        assert facts_from_finance == expected_facts, (
            f"{case_id}: finance.py derived {sorted(facts_from_finance)}, "
            f"expected {sorted(expected_facts)}"
        )

    # Six facts allow only 64 different combinations, so 64 different sets of
    # facts means that every combination appears exactly once.
    # A frozenset is a set that can be stored inside another set.
    combinations = {frozenset(case["expected_facts"]) for case in cases}
    assert len(combinations) == 64, f"Only {len(combinations)} of 64 combinations are covered"

    expected_results = [case["expected_result"] for case in cases]
    passing = expected_results.count(True)
    failing = expected_results.count(False)

    assert passing > 0 and failing > 0, "Need both passing and failing cases"
    assert passing + failing == 64, "Passing and failing cases do not add up to 64"
    assert passing == count_expected_passing(), (
        f"{passing} passing cases, but the Boolean expression gives {count_expected_passing()}"
    )


# Print how many cases pass, fail, and satisfy each screening path.
def print_summary(cases):
    combinations = {frozenset(case["expected_facts"]) for case in cases}
    passing = sum(case["expected_result"] for case in cases)

    print(f"Total test cases: {len(cases)}")
    print(f"Unique Boolean combinations: {len(combinations)}")
    print(f"Passing screening cases: {passing}")
    print(f"Failing screening cases: {len(cases) - passing}")

    for rule_id in ["F1", "F2", "F3"]:
        count = sum(rule_id in case["successful_paths"] for case in cases)
        print(f"Cases satisfying {rule_id}: {count}")

    multiple = sum(len(case["successful_paths"]) > 1 for case in cases)
    print(f"Cases satisfying multiple screening paths: {multiple}")


# Generate, check and summarize the dataset when this file is run directly.
if __name__ == "__main__":
    cases = generate_financial_cases()
    validate_cases(cases)

    print_summary(cases)
    print("Dataset validation: PASSED")

    # Show the last case, where all six facts are true.
    print("\nExample test case:")
    for key, value in cases[-1].items():
        # Sets have no fixed order, so sort them to keep the output repeatable.
        if isinstance(value, set):
            value = sorted(value)
        print(f"  {key}: {value}")
