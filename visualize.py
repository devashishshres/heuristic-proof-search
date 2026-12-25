# Runs the experiment and saves three charts of the results as PNG images.
# The numbers always come from a fresh run, so none of them are typed in here.

from pathlib import Path

import matplotlib.pyplot as plt

from experiments import STRATEGIES, run_experiments, summarize_results

# Save the charts next to this file, wherever the script is run from.
RESULTS_FOLDER = Path(__file__).parent / "results"

# Readable names for the charts, in the same order as STRATEGIES.
STRATEGY_NAMES = ["Basic", "Unknown-condition", "Probability-based"]

# Blue and orange stay distinguishable for colorblind readers.
BLUE = "#257de0"
ORANGE = "#f47230"
GRAY = "#666666"


# Create an empty chart with the style that all three charts share.
def create_chart(title, y_label):
    figure, axes = plt.subplots(figsize=(7, 4.5), layout="constrained")

    axes.set_title(title, loc="left", pad=16, fontsize=13)
    axes.set_ylabel(y_label, color=GRAY)
    axes.set_xticks(range(len(STRATEGY_NAMES)), STRATEGY_NAMES)

    # Every bar shows its own value, so gridlines and a full frame are not needed.
    axes.spines[["top", "right", "left"]].set_visible(False)
    axes.spines["bottom"].set_color(GRAY)
    axes.tick_params(length=0, colors=GRAY)

    return figure, axes


# Save a finished chart and release the memory it used.
def save_chart(figure, filename):
    # Leave out the software name that Matplotlib normally hides in the file.
    figure.savefig(RESULTS_FOLDER / filename, dpi=200, metadata={"Software": None})
    plt.close(figure)
    print(f"Saved results/{filename}")


# Draw one bar per strategy for a single measurement.
def plot_metric(summary, metric, title, y_label, filename):
    values = [summary[strategy][metric] for strategy in STRATEGIES]

    figure, axes = create_chart(title, y_label)
    bars = axes.bar(range(len(values)), values, width=0.4, color=BLUE)
    axes.bar_label(bars, fmt="%.2f", padding=3)

    save_chart(figure, filename)


# Draw two bars per strategy, to compare searches that proved the goal with
# searches that could not.
def plot_search_outcomes(summary, filename):
    successful = [summary[strategy]["Avg. checks, successful"] for strategy in STRATEGIES]
    unsuccessful = [summary[strategy]["Avg. checks, unsuccessful"] for strategy in STRATEGIES]

    figure, axes = create_chart("Average rules checked by search outcome", "Rules checked per search")

    # Shift the bars left and right of each strategy's position so that the
    # pair sits side by side.
    positions = range(len(STRATEGIES))
    left = [position - 0.16 for position in positions]
    right = [position + 0.16 for position in positions]

    successful_bars = axes.bar(left, successful, width=0.3, color=BLUE, label="Successful")
    unsuccessful_bars = axes.bar(right, unsuccessful, width=0.3, color=ORANGE, label="Unsuccessful")
    axes.bar_label(successful_bars, fmt="%.2f", padding=3)
    axes.bar_label(unsuccessful_bars, fmt="%.2f", padding=3)

    # Place the legend below the chart so that it never covers a bar.
    figure.legend(loc="outside lower center", ncols=2, frameon=False)

    save_chart(figure, filename)


# Run the experiment once and use the same results for all three charts.
if __name__ == "__main__":
    RESULTS_FOLDER.mkdir(exist_ok=True)
    summary = summarize_results(run_experiments())

    plot_metric(
        summary,
        "Avg. rules checked",
        "Average rules checked by strategy",
        "Rules checked per search",
        "average_rules_checked.png"
    )

    plot_search_outcomes(summary, "search_outcome_comparison.png")

    plot_metric(
        summary,
        "Avg. time (us)",
        "Average execution time by strategy",
        "Microseconds per search",
        "execution_time.png"
    )
