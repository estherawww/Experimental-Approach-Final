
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

#function for code reusability across 100s of trials with different arguments
#exp = experimental instance created in main(); closed = object closure (T/F)
#orientation = vertical or horizontal; location = relationship btwn probe locations (same/diff)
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


def main():
    # Initialize the experiment
    exp = design.Experiment(
        name="Experiment 2 - Divided Attention",
        background_colour=background_col
    )

    control.initialize(exp)
    control.start(skip_ready_screen=True)

    # Run one test trial and store its results
    result = run_trial(
        exp,
        closed=True,
        orientation="vertical",
        location="same",
        identity="nonmatch", 
        probe_duration=300
    )

    #Display trial results for testing
    print(result)

    control.end()


if __name__ == "__main__":
    main()
