"""Analysis for Experiment 2 Scholl et al. (2005)

Reads all participants' data files from data/, checks the design,
and summarizes accuracy by closure (open/closed) and location (same/different object).
"""
import glob
import os

import pandas as pd

DATA_DIR = "data"
RESULTS_DIR = "results"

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

if __name__ == "__main__":
    data = load_data()
    check_design(data)
    acc = accuracy_table(data)
    save_results(acc)
