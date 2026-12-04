"""Analysis for Experiment 2 Scholl et al. (2005)

Reads all participants' data files from data/, checks the design,
and summarizes accuracy by closure (open/closed) and location (same/different object).
"""
import glob
import os

import matplotlib.pyplot as plt
import pandas as pd


DATA_DIR = "data"
RESULTS_DIR = "results"

# Published accuracy (% correct), Scholl et al. (2005), Experiment 2
PAPER = {"closed": {"same": 78.1, "different": 70.9},
         "open": {"same": 78.0, "different": 73.5}}


def load_data(data_dir=DATA_DIR):
    """Read every .xpd file in data_dir and combine them into one table."""
    files = sorted(glob.glob(f"{data_dir}/*.xpd"))
    tables = [pd.read_csv(f, comment="#") for f in files]
    data = pd.concat(tables, ignore_index=True)
    print(f"Loaded {len(files)} files, {len(data)} trials")
    print("Participants:", sorted(data["subject_id"].unique()))
    return data


#How we check the design and the data
def check_design(data):
    """Print trial counts per participant, block and condition, and warn if unbalanced."""
    print("\nTrials per participant and block (checks block order):")
    print(data.groupby(["subject_id", "block_number", "closure"]).size().to_string())

    # Count trials for every possible combination, including combinations with 0 trials
    factors = ["subject_id", "closure", "orientation", "location", "identity"]
    all_combinations = pd.MultiIndex.from_product(
        [sorted(data[f].unique()) for f in factors], names=factors)
    counts = data.groupby(factors).size().reindex(all_combinations, fill_value=0)

    print("\nTrials per condition cell:")
    print(counts.unstack(["location", "identity"]).to_string())

    if counts.nunique() == 1:
        print(f"\nOK: every condition cell has {counts.iloc[0]} trials")
    else:
        print("\nWARNING: condition cells have different numbers of trials")

def accuracy_table(data):
    """Percent correct per participant, closure and location, plus the same-object advantage."""
    acc = data.groupby(["subject_id", "closure", "location"])["correct"].mean() * 100
    acc = acc.unstack("location")
    acc["same_object_advantage"] = acc["same"] - acc["different"]

    print("\nAccuracy (% correct) per participant:")
    print(acc.round(1).to_string())
    return acc

def save_results(acc):
    """Save accuracy per participant and the group mean to the results folder."""
    os.makedirs(RESULTS_DIR, exist_ok=True)
    acc.round(1).to_csv(f"{RESULTS_DIR}/accuracy_by_participant.csv")

    group_mean = acc.groupby("closure").mean().round(1)
    group_mean.to_csv(f"{RESULTS_DIR}/accuracy_group_mean.csv")

    print("\nGroup mean accuracy (% correct):")
    print(group_mean.to_string())
    print("Paper (Scholl et al., 2005): closed 78.1 same vs 70.9 different; "
          "open 78.0 same vs 73.5 different")
    return group_mean

def plot_accuracy(acc):
    """Plot % correct for same vs different object, one panel per closure condition."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.5), sharey=True)
    x = [0, 1]
    for ax, closure in zip(axes, ["closed", "open"]):
        panel = acc.xs(closure, level="closure")

                # one thin gray line per participant, shifted slightly sideways
        # so that participants with identical scores stay visible
        n = len(panel)
        for i, (subject, row) in enumerate(panel.iterrows()):
            shift = (i - (n - 1) / 2) * 0.04
            ax.plot([x[0] + shift, x[1] + shift], [row["same"], row["different"]],
                    color="#9c9c9c", linewidth=1, marker="o", markersize=5)

        # one label per score: participants with the same score share it ("P2, P3")
        for value, group in panel.groupby("different"):
            names = ", ".join(f"P{subject}" for subject in group.index)
            ax.annotate(names, (1 + (n - 1) / 2 * 0.04, value), xytext=(6, 0),
                        textcoords="offset points", va="center", fontsize=8, color="#6b6b6b")
        # group mean (blue) and the paper's values (orange, dashed)
        mean = panel[["same", "different"]].mean()
        ax.plot(x, mean.values, color="#257de0", linewidth=2.5, marker="o",
                markersize=8, label="Our group mean")
        paper = PAPER[closure]
        ax.plot(x, [paper["same"], paper["different"]], color="#f47230", linewidth=2,
                linestyle="--", marker="s", markersize=7, label="Scholl et al., (2005)")

        # chance level, labels and styling
        ax.axhline(50, color="#c4c4c4", linewidth=1, linestyle=":")
        ax.set_title("Closed rectangles" if closure == "closed" else "Open lines (no closure)")
        ax.set_xticks(x, ["Same object", "Different object"])
        ax.set_xlim(-0.3, 1.45)
        ax.set_ylim(0, 105)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#ececec", linewidth=0.8)
        ax.set_axisbelow(True)

    axes[0].set_ylabel("Accuracy (% correct)")
    axes[0].text(1.42, 51, "chance", fontsize=8, color="#9c9c9c", ha="right", va="bottom")
    axes[1].plot([], [], color="#9c9c9c", linewidth=1, marker="o", markersize=5,
                 label="Individual participants")
    axes[1].legend(loc="lower left", frameon=False, fontsize=9)

    fig.tight_layout()
    fig.savefig(f"{RESULTS_DIR}/accuracy_plot.png", dpi=200)
    plt.close(fig)
    print(f"\nPlot saved to {RESULTS_DIR}/accuracy_plot.png")

if __name__ == "__main__":
    data = load_data()
    check_design(data)
    acc = accuracy_table(data)
    save_results(acc)
    plot_accuracy(acc)
