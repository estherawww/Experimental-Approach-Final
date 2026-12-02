#importing random to let us shuffle the trials
import random

#product automatically generates all possible combinations of experimental conditions
from itertools import product

from expyriment import design, control

#importing keyboard constants (Expyriment's built-in identifiers for F and J keys)
from expyriment.misc.constants import K_f, K_j

# Import Flo's stimulus functions
from stimuli import (
    objects_screen,
    probe_screen,
    mask_screen,
    make_canvas,
    background_col
)

# Response key mapping, uses dictionary to translate keyboard response into meaningful response
RESPONSE_KEYS = {
    K_f: "match",
    K_j: "nonmatch"
}

#counterbalances block order across participants (based on participant #)
#determines open-first or closed-first block
def get_block_order(participant_id):

    # Odd participant IDs: closed first
    if participant_id % 2 == 1:
        return [True, False]

    # Even participant IDs: open first
    else:
        return [False, True]

#creates 8 balanced trial combinations per block
def generate_trials(closed, repetitions=1):

    # Possible values for each experimental condition
    orientations = ["vertical", "horizontal"]
    locations = ["same", "different"]
    identities = ["match", "nonmatch"]

    trials = []

    # Generate every combination of conditions
    for orientation, location, identity in product(
        orientations, locations, identities
    ):
        #repetitions determines how many times each unique combo appears in a block
        for _ in range(repetitions):
            trials.append({
                "closed": closed,
                "orientation": orientation,
                "location": location,
                "identity": identity
            })

    # Randomize the trial order
    random.shuffle(trials)

    return trials


# Presents stimuli, records and scores response
# #exp = experimental instance created in main(); closed = object closure (T/F)
#orientation = vertical or horizontal; location = same object or diff object
#identity = whether segment counts match (match/nonmatch); probe_duration = probe presentation duration
def run_trial(exp, closed, orientation, location, identity,
              probe_duration=300):

    screen_size = exp.screen.size

    # Create all stimuli before the trial begins
    objects = objects_screen(
        screen_size, closed, orientation
    )

    probes = probe_screen(
        screen_size, closed, orientation, location, identity
    )

    mask = mask_screen(screen_size)
    blank = make_canvas(screen_size)

    # Preload stimuli to minimize presentation delays
    objects.preload()
    probes.preload()
    mask.preload()
    blank.preload()

    # 1. Present initial objects for 1000 ms
    objects.present()
    exp.clock.wait(1000)

    # 2. Present probes for 300 ms
    probes.present()
    exp.clock.wait(probe_duration)

    # 3. Present mask until participant responds
    mask.present()

    # Wait for one of the two valid response keys
    #stores key pressed and reaction time
    key, rt = exp.keyboard.wait(keys=[K_f, K_j])

    # Convert the key pressed into a response ("matched" or "nonmatched")
    response = RESPONSE_KEYS[key]

    # Determine whether the response is correct by comparing subject's anaswer to actual condition 
    #converts True to 1 and False to 0
    correct = int(response == identity)


    # 4. Present blank screen for 500 ms
    blank.present()
    exp.clock.wait(500)

    # Return trial information as a dictionary for Nisan's data-saving function to use
    return {
        "closure": "closed" if closed else "open",
        "orientation": orientation,
        "location": location,
        "identity": identity,
        "response": response,
        "correct": correct,
        "rt_ms": rt
    }

#reusable function including 3 pieces of info for Nisan's data analysis: participant_id, block_number, trial_number
def run_block(exp, closed, block_number, repetitions=1):

    # Generate balanced trials for this block
    trials = generate_trials(closed, repetitions)

    # Store results from all trials in the block
    block_results = []

    for trial_number, trial in enumerate(trials, start=1):

        result = run_trial(
            exp,
            closed=trial["closed"],
            orientation=trial["orientation"],
            location=trial["location"],
            identity=trial["identity"]
        )

        # Add participant and presentation information
        result["participant_id"] = exp.subject
        result["block_number"] = block_number
        result["trial_number"] = trial_number

        # Store the trial results
        block_results.append(result)

        # Display results for testing
        print(result)

    return block_results



def main():
    # Initialize the experiment
    exp = design.Experiment(
        name="Experiment 2 - Divided Attention",
        background_colour=background_col
    )

    control.initialize(exp)
    control.start(
        auto_create_subject_id=False,
        skip_ready_screen=True
    )

    # Determine block order using participant ID
    participant_id = exp.subject
    block_order = get_block_order(participant_id)

    print("Participant:", participant_id)
    print("Block order:", block_order)

    # Store results from the entire experiment
    all_results = []

    # Run both closure blocks
    for block_number, closed in enumerate(block_order, start=1):

        print("Starting block:", block_number)
        print("Closed objects:", closed)

        block_results = run_block(
            exp,
            closed=closed,
            block_number=block_number,
            repetitions=1
        )

        # Combine results from both blocks
        #using extend() instead of append() to combine list of dicts into one continuous list
        #instead of nested list -> easier for Nisan to save results into CSV later
        all_results.extend(block_results)

    # Verify the total number of completed trials
    print("Total completed trials:", len(all_results))

    control.end()


if __name__ == "__main__":
    main()
