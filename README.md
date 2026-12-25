# Heuristic-Guided Proof Search

A Python project exploring how the order in which an AI system
checks logical rules affects the amount of work and time needed
to reach a conclusion.

## Motivation

A few months ago, I started investing in stocks and became
curious about how people evaluate whether a stock is worth
investing in. I wanted to understand which financial indicators
they consider and how those indicators influence their decisions.

While revisiting search algorithms and logical reasoning from
my Introduction to Artificial Intelligence course (CSE 471)
at Arizona State University, I wondered whether I could apply
those concepts to stock screening.

I built a small reasoning engine that checks whether a stock
meets a set of predefined financial criteria. I then experimented
with different ways of deciding which rules the engine should
investigate first.

## Research Question

Can choosing which logical rules to check first reduce the
work and time needed to determine whether a stock meets
screening criteria?

## How It Works

The engine receives financial observations about a fictional
stock and converts them into facts.

For example:

| Observation | Value |
|---|---:|
| Current price | $120 |
| 50-day moving average | $110 |
| 200-day moving average | $100 |
| Daily trading volume | 2,000,000 |
| Average trading volume | 1,500,000 |
| Revenue growth | 15% |
| Earnings growth | 12% |
| Debt-to-equity ratio | 0.40 |

The engine can establish facts such as:

- The stock price is above its 50-day moving average.
- The 50-day moving average is above the 200-day moving average.
- Trading volume is above average.
- Revenue growth exceeds 10%.

It then applies logical rules to discover additional facts
and determine whether the stock passes the screening.

For example, one rule states that if the stock price is above
its 50-day moving average and the 50-day moving average is
above its 200-day moving average, the stock satisfies the
positive trend criterion.

A sequence of these deductions forms a proof.

The financial rules are fictional and were created for this
experiment. They have not been evaluated as investment
recommendations.

## Search Strategies

The engine implements forward chaining and backward chaining.

Forward chaining starts with known facts and applies rules to
discover new facts.

Backward chaining starts with a conclusion and works backward
to identify the facts needed to establish it.

This experiment compares three versions of backward chaining.

### 1. Basic Backward Chaining

Checks matching rules in their original order until a valid
proof is found or all possible alternatives have been exhausted.

### 2. Unknown-Condition Heuristic

Prioritizes rules with the fewest unknown conditions.

The idea is that a rule requiring fewer additional facts might
be easier to establish.

### 3. Probability-Based Heuristic

Assigns a fixed probability score to each condition and
multiplies the scores of the conditions within a rule.

Rules with higher combined scores are investigated first.

These scores are synthetic estimates used to guide the search.
The engine still verifies every required condition before
accepting a conclusion.

## Experimental Setup

I generated synthetic stock data covering every possible
combination of six initial financial facts.

Since each fact can be either true or false, there are
2⁶ = 64 possible combinations.

I also tested every ordering of the three rules that can
directly establish the screening goal. This reduces the
influence of the original rule order on the comparison.

| Component | Count |
|---|---:|
| Initial financial facts | 6 |
| Logical rules | 6 |
| Unique financial scenarios | 64 |
| Rule orderings | 6 |
| Search strategies | 3 |
| Experimental configurations | 1,152 |

Each result was checked against an expected answer calculated
independently using Boolean expressions.

I measured:

- The number of rules examined.
- The number of rules attempted.
- The number of rules successfully applied.
- The execution time of each search.

## Results

All three strategies produced the correct conclusion across
all 1,152 experimental configurations.

| Metric | Basic | Unknown-condition | Probability-based |
|---|---:|---:|---:|
| Searches | 384 | 384 | 384 |
| Correct results | 100% | 100% | 100% |
| Average rules checked | 31.75 | 30.05 | 33.00 |
| Average rules attempted | 4.49 | 4.21 | 4.70 |
| Average rules applied | 0.54 | 0.50 | 0.56 |
| Average execution time (µs) | 3.16 | 4.46 | 5.10 |

### Average Rules Checked

![Average rules checked](results/average_rules_checked.png)

The unknown-condition heuristic examined 5.35% fewer rules
on average than basic backward chaining.

### Successful and Unsuccessful Searches

![Search outcome comparison](results/search_outcome_comparison.png)

When a valid proof existed, the unknown-condition heuristic
reduced the average number of rules checked from 22.00 to
13.62, a reduction of approximately 38%.

When the goal could not be established, all three strategies
examined an average of 34.24 rules.

### Execution Time

![Execution time](results/execution_time.png)

Basic backward chaining had the lowest average execution
time, even though the unknown-condition heuristic examined
fewer rules.

Execution times vary between runs and computing environments.

## What I Learned

I initially expected both heuristics to outperform basic
backward chaining in every measure.

The results surprised me. Although prioritizing rules with
fewer unknown conditions reduced the amount of searching,
it also increased execution time.

One possible explanation is that calculating scores and
sorting rules takes additional time. With only six rules,
the benefit of reducing the search may be too small to
offset that cost.

I was particularly surprised by the probability-based
heuristic. I expected the additional information about
each condition to help the engine choose better reasoning
paths.

However, the probability scores remained the same across
all stock scenarios. This caused the engine to prioritize
the same rules even when the available facts changed.

The experiment helped me understand that a heuristic's
usefulness depends on the problem, the information available
and the cost of calculating it.

## Limitations

- The experiment uses synthetic financial data.
- The reasoning system contains only six logical rules.
- Probability scores are manually assigned and remain fixed.
- The engine uses probability scores to prioritize rules
  and does not calculate the probability of the final conclusion.
- The experiment does not evaluate whether the screening
  criteria predict future stock performance.
- The findings are limited to the rule system tested.

## In the Future

I would like to repeat the experiment using real-world
financial data and compare the results with those obtained
from synthetic data.

Real stocks may exhibit certain combinations of financial
indicators more frequently than others. This could affect
which search strategy performs best on average.

## Project Structure

| File | Purpose |
|---|---|
| `engine.py` | Reasoning algorithms and heuristic scoring |
| `finance.py` | Financial observations and screening rules |
| `financial_cases.py` | Synthetic test generation and validation |
| `experiments.py` | Comparative experiments and performance measurements |
| `visualize.py` | Result visualization |
| `results/` | Generated charts |

## Running the Project

The project uses Python 3 and Matplotlib.

Clone the repository:

```bash
git clone https://github.com/devashishshres/heuristic-proof-search.git
cd heuristic-proof-search
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install matplotlib
```

Validate the financial dataset:

```bash
python financial_cases.py
```

Run the experiments:

```bash
python experiments.py
```

Generate the visualizations:

```bash
python visualize.py
```

## Author
Devashish Shrestha  
