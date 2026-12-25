# Fictional stock screening system used to test the reasoning engine.
# It holds example stocks, the screening rules, and the code that turns a
# stock's numbers into facts the engine can reason about.

from engine import backward_chaining

# Example stock where all six initial facts are true.
# ma_50 and ma_200 are the average closing prices over 50 and 200 trading days.
# volume is the number of shares traded.
# Growth values are fractions, so 0.15 means 15 percent.
# debt_to_equity compares the company's debt with its shareholders' equity.
stock_data = {
    "price": 120,
    "ma_50": 110,
    "ma_200": 100,
    "volume": 2_000_000,
    "avg_volume": 1_500_000,
    "revenue_growth": 0.15,
    "earnings_growth": 0.12,
    "debt_to_equity": 0.4
}

# Example stock with a falling price and weak earnings growth.
# It can only pass the screening through rule F2.
stock_data_2 = {
    "price": 95,
    "ma_50": 110,
    "ma_200": 120,
    "volume": 2_000_000,
    "avg_volume": 1_500_000,
    "revenue_growth": 0.15,
    "earnings_growth": 0.05,
    "debt_to_equity": 0.4
}

# Each rule says that if all of its conditions are true, its conclusion is true.
# F1, F2 and F3 are three different ways to pass the screening.
# F4, F5 and F6 establish the intermediate facts that F1, F3 and F6 depend on.
financial_rules = [
    {
        "id": "F1",
        "conditions": {"positive_trend", "strong_business"},
        "conclusion": "passes_screening"
    },
    {
        "id": "F2",
        "conditions": {"high_volume", "strong_revenue_growth", "low_debt"},
        "conclusion": "passes_screening"
    },
    {
        "id": "F3",
        "conditions": {"strong_momentum", "low_debt"},
        "conclusion": "passes_screening"
    },
    {
        "id": "F4",
        "conditions": {"price_above_ma50", "ma50_above_ma200"},
        "conclusion": "positive_trend"
    },
    {
        "id": "F5",
        "conditions": {"strong_revenue_growth", "strong_earnings_growth"},
        "conclusion": "strong_business"
    },
    {
        "id": "F6",
        "conditions": {"positive_trend", "high_volume"},
        "conclusion": "strong_momentum"
    },
]


# Made-up weights that the probability strategy uses to decide which rule to
# try first. They are not real financial predictions.
financial_probabilities = {
    "price_above_ma50": 0.85,
    "ma50_above_ma200": 0.80,
    "high_volume": 0.80,
    "strong_revenue_growth": 0.75,
    "strong_earnings_growth": 0.70,
    "low_debt": 0.90,
    "positive_trend": 0.80,
    "strong_business": 0.75,
    "strong_momentum": 0.95
}


# Turn a stock's numbers into the set of initial facts that are true for it.
# A fact that is not in the set is treated as false.
def generate_financial_facts(stock_data):
    facts = set()

    if stock_data["price"] > stock_data["ma_50"]:
        facts.add("price_above_ma50")

    if stock_data["ma_50"] > stock_data["ma_200"]:
        facts.add("ma50_above_ma200")

    if stock_data["volume"] > stock_data["avg_volume"]:
        facts.add("high_volume")

    # Growth above 10 percent counts as strong.
    if stock_data["revenue_growth"] > 0.1:
        facts.add("strong_revenue_growth")

    if stock_data["earnings_growth"] > 0.1:
        facts.add("strong_earnings_growth")

    # Debt below half of the shareholders' equity counts as low.
    if stock_data["debt_to_equity"] < 0.5:
        facts.add("low_debt")

    return facts


# Quick demonstration that runs all three strategies on the second stock.
if __name__ == "__main__":
    facts = generate_financial_facts(stock_data_2)
    goal = "passes_screening"

    for strategy in ["basic", "unknown", "probability"]:
        result = backward_chaining(
            financial_rules,
            facts,
            goal,
            strategy=strategy,
            probabilities=financial_probabilities
        )

        print(strategy, result)
