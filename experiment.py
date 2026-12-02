#importing random to let us shuffle the trials
import random

#product automatically generates all possible combinations of experimental conditions
from itertools import product

from expyriment import design, control, stimuli

#importing keyboard constants (Expyriment's built-in identifiers for F and J keys)
from expyriment.misc.constants import K_f, K_j, K_SPACE

# Import Flo's stimulus functions
from stimuli import (
    objects_screen,
    probe_screen,
    mask_screen,
    make_canvas,
    background_col
)

# Import data-saving functions (Nisan)
from data import setup_data_file, save_trial

# Response key mapping, uses dictionary to translate keyboard response into meaningful response
RESPONSE_KEYS = {
    K_f: "match",
    K_j: "nonmatch"
}

# Number of repetitions per condition in each block
#easy to find if we want to change number of trials
REPETITIONS = 2

#function to reuse for showing instructions, breaks and the completion screen
def show_message(exp, heading, text):

    # Create a screen displaying a heading and instructions
    message = stimuli.TextScreen(
        heading=heading,
        text=text,
        heading_colour=(0, 0, 0),
        text_colour=(0, 0, 0),
        background_colour=background_col,
        heading_size=32,
        text_size=24
    )

    message.present()

    # Wait until participant presses space
    exp.keyboard.wait(keys=[K_SPACE])

#instructions function that participants see at beginning of experiment
def show_instructions(exp):

    show_message(
        exp,
        "Divided Attention Experiment",
        "Two objects will appear on the screen.\n\n"
        "Keep your eyes on the central fixation cross.\n\n"
        "Two probes containing one or two white segments "
        "will briefly appear.\n\n"
        "Each probe appears at one end of an object.\n"
        "The two probes may appear on the same object "
        "or on different objects.\n\n"
        "Compare the number of white segments in the two probes, "
        "not the two objects.\n\n"
        "Once the pattern mask appears:\n"
        "Press F if the probes have the same number of segments.\n"
        "Press J if they have different numbers of segments.\n\n"
        "Respond as accurately and quickly as possible.\n\n"
        "Press SPACE to begin practice."
    )

#displays feedback for 1 second (only during practice trials)
def show_feedback(exp, correct):

    if correct == 1:
        text = "Correct!"
        colour = (0, 128, 0)
    else:
        text = "Incorrect"
        colour = (200, 0, 0)

    feedback = stimuli.TextLine(
        text=text,
        text_colour=colour,
        text_size=32,
        background_colour=background_col
    )

    feedback.present()
    exp.clock.wait(1000)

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

    # Generate the probe screen and retrieve stimulus metadata
    probe_output = probe_screen(
        screen_size, closed, orientation, location, identity
    )

    # Support both the old and updated stimuli.py
    if isinstance(probe_output, tuple):
        probes, probe_metadata = probe_output
    else:
        probes = probe_output
        probe_metadata = {}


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

    
    # Return trial information for data collection
    return {
        "closure": "closed" if closed else "open",
        "orientation": orientation,
        "location": location,
        "identity": identity,
        "response": response,
        "correct": correct,
        "rt_ms": rt,
        "response_key": "f" if key == K_f else "j",
        "probe_duration_ms": probe_duration,
        **probe_metadata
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


        # Save this trial to the data file immediately (Nisan)
        #at this point the experiment has all the data we need, so the save_trial function goes here
        save_trial(exp, result)

        # Store the trial results
        block_results.append(result)

    return block_results

#function to run practice trials
#results not added to all_results bc final analysis shouldn't include practice results
def run_practice(exp):

    # Two practice phases with different probe durations
    practice_durations = [3000, 300]

    for duration in practice_durations:

        if duration == 3000:
            heading = "Practice - Slow"
            text = (
                "The probes will remain visible for 3 seconds.\n\n"
                "Press F for matching or J for nonmatching.\n\n"
                "Press SPACE to continue."
            )
        else:
            heading = "Practice - Normal Speed"
            text = (
                "The probes will now appear for only 300 ms.\n\n"
                "Press SPACE to continue."
            )

        show_message(exp, heading, text)

        # Generate balanced practice trials
        trials = generate_trials(closed=True, repetitions=1)

        # Run the practice trials
        for trial in trials:

            result = run_trial(
                exp,
                closed=trial["closed"],
                orientation=trial["orientation"],
                location=trial["location"],
                identity=trial["identity"],
                probe_duration=duration
            )

            # Give feedback during practice only
            show_feedback(exp, result["correct"])

    show_message(
        exp,
        "Practice Complete",
        "You will now begin the actual experiment.\n\n"
        "You will no longer receive feedback.\n\n"
        "Press SPACE to begin."
    )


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

    # Determine counterbalanced block order
    participant_id = exp.subject
    block_order = get_block_order(participant_id)


    # Create the data file header (column names, block order, screen size)
    # I wrote this here because the block order has to be known first (it's written into the header)
    setup_data_file(exp, block_order)

    print("Participant:", participant_id)
    print("Block order:", block_order)

    # Show instructions and run practice trials
    show_instructions(exp)
    run_practice(exp)

    # Store experimental results
    all_results = []

    # Run both closure blocks
    for block_number, closed in enumerate(block_order, start=1):

        print("Starting block:", block_number)
        print("Closed objects:", closed)

        block_results = run_block(
            exp,
            closed=closed,
            block_number=block_number,
            repetitions=REPETITIONS
        )

        all_results.extend(block_results)

        # Display a break between the two blocks
        if block_number < len(block_order):
            show_message(
                exp,
                "Break",
                "You have completed the first block.\n\n"
                "Take a short break if needed.\n\n"
                "Press SPACE when you are ready to continue."
            )

    # Verify the total number of experimental trials
    print("Total completed trials:", len(all_results))

    # Display completion screen
    show_message(
        exp,
        "Experiment Complete",
        "Thank you for participating!\n\n"
        "Press SPACE to exit."
    )

    control.end()

    # Return all experimental results for data saving 
    # (so Nisan can retrieve results from another file)
    return all_results

if __name__ == "__main__":
    main()

