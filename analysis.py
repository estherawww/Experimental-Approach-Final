"""Analysis for Experiment 2 Scholl et al. (2005)

Reads all participants' data files from data/, checks the design,
and summarizes accuracy by closure (open/closed) and location (same/different object).
"""
import glob

import pandas as pd

DATA_DIR = "data"


def load_data(data_dir=DATA_DIR):
    """Read every .xpd file in data_dir and combine them into one table."""
    files = sorted(glob.glob(f"{data_dir}/*.xpd"))
    tables = [pd.read_csv(f, comment="#") for f in files]
    data = pd.concat(tables, ignore_index=True)
    print(f"Loaded {len(files)} files, {len(data)} trials")
    print("Participants:", sorted(data["subject_id"].unique()))
    return data


if __name__ == "__main__":
    data = load_data()
