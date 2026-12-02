
from expyriment import design, control

# Imports Flo's existing code (stimuli)
from stimuli import objects_screen, background_col


def main():
    # Initialize the experiment
    exp = design.Experiment(
        name="Experiment 2 - Divided Attention",
        background_colour=background_col
    )

    control.initialize(exp)
    control.start(skip_ready_screen=True)

    # Get the screen dimensions
    screen_size = exp.screen.size

    # Create two closed, vertical objects
    objects = objects_screen(
        screen_size,
        closed=True,
        orientation="vertical"
    )

    # Display the objects for 1 second
    objects.present()
    exp.clock.wait(1000)

    control.end()


if __name__ == "__main__":
    main()

