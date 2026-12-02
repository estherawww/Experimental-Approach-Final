"""Data saving for Experiment 2 of Scholl et al.

Each experimental trial is written immediately as one row in Expyriment's
data file (data/*.xpd), so nothing is lost if the experiment stops early.
Expyriment adds the participant ID as the first column automatically.
"""

# Column order of the data file. Values missing from a trial's result are saved as "NA".
VARIABLE_NAMES = [
    "block_number", "trial_number",
    "closure", "orientation", "location", "identity",
    # stimulus details: filled once stimuli.py returns what it chose
    "probe1_nseg", "probe2_nseg", "probe_object", "probe_end", "probe_lines",
    "response_key", "response", "correct", "rt_ms", "probe_duration_ms",
]


def setup_data_file(exp, block_order):
    """Write the column names and session info into the data file header."""
    exp.data.add_variable_names(VARIABLE_NAMES)
    order = "closed-open" if block_order[0] else "open-closed"
    exp.data.add_subject_info(f"block_order: {order}")
    exp.data.add_subject_info(f"screen_size_px: {exp.screen.size}")
    exp.data.save()


def save_trial(exp, result):
    """Add one trial (the dictionary returned by run_trial) as a row and save to disk."""
    exp.data.add([result.get(name, "NA") for name in VARIABLE_NAMES])
    exp.data.save()
