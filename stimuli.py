import random
import math
from expyriment import stimuli

# objects --> two lines or rectangle
object_length = 240
object_width = 50 # euqls the distance between two lines
object_off = object_length / 2 # how far the objects are from the middle of the screen - we want same distance between objects as length of objects

# probe --> lighter part of the lines
probe_length = 45

# for both the objects and the probes
line_thickness = 6

# colours
probe_col = (255,255,255)
object_col = (0,0,0)
background_col = (128,128,128) # grey
fixation_col = (0,0,0)
mask_col = (0,0,0)

# fixation cross
fixation_size = (20,20)
fixation_thickness = 3

# mask
mask_n_lines = 150
mask_min_length = 10
mask_max_length = 30
mask_half_size = 170 # half the area of the objects


# LINES
def coordinates(p, orientation):
    '''
    Function to swap the orientations for the horizontal objects and returns the right coordinates of the point
    Orientation can take in "vertical" or "horizontal"
    '''
    x,y = p
    if orientation == 'vertical':
        return (x,y)
    else:
        return (y,x)

def make_line(p1, p2, colour, orientation):
    '''
    The function makes a line connecting two points using the coordinates function
    Function returns one line
    '''
    return stimuli.Line(coordinates(p1, orientation), coordinates(p2, orientation), line_thickness, colour)

# OBJECTS
def make_object(center_x, closed, orientation):
    '''
    Function that puts lines together to an object to either create an open or closed object
    Center_x is the x-coordinate of an object's center
    Closed takes True or False depending on what object will be created
    Function returns one object
    '''
    half_width, half_length = object_width / 2 , object_length / 2
    lines = [make_line((center_x - half_width, -half_length), (center_x - half_width, half_length), object_col, orientation),
        make_line((center_x + half_width, -half_length), (center_x + half_width, half_length), object_col, orientation),
    ]
    # adding lines at top and bottom if we want a closed object
    if closed:
        for end in (-half_length, half_length):
            lines.append(make_line((center_x - half_width, end), (center_x + half_width, end), object_col, orientation))
    return lines

def make_objects(closed, orientation):
    '''
    Function that creates two objects together on opposite sides of the screen
    '''
    lines = []
    for center_x in (-object_off, object_off):
        lines += make_object(center_x, closed, orientation)
    return lines

# PROBES
def make_probe(center_x, end, n_seg, orientation):
    '''
    Function that returns a probe of 1 or 2 segments and info on what side the probe was on
    end can be +1 for top (or right if horizontal) or -1 for bottom (or left) (direction multipliers)
    n_seg is the number of brightened segments in this probe: 1 (one of the two lines) or 2 (both lines)
    '''
    half_width, half_length = object_width / 2, object_length / 2
    if n_seg == 2:
        # both lines of the object will have a probe segment at the same end
        sides = [-1,1]
    else:
        # a single segment is randomly placed on one of the two lines
        sides = [random.choice([-1,1])]
    lines = []
    for s in sides:
        x = center_x + s * half_width
        lines.append(make_line((x, end * half_length), (x, end * (half_length - probe_length)), probe_col, orientation))
    return lines, sides

def probe_counts(identity):
    '''
    Function that returns segment counts for the two probes: equal for 'match' (1,1 or 2,2), different for 'nonmatch' (1,2 or 2,1)
    '''
    if identity == 'match':
        # randomly chooses the number of segments both probes have
        n = random.choice([1,2])
        return (n,n)
    # if the number of probe segments doesn't match it randomly picks one of the two options
    return random.choice([(1,2), (2,1)])

def probe_positions(location):
    '''
    Function that returns positions for the probes on the objects - on which object (same or different) and at which end of that object
    Location takes "same" or "different" as input
    '''
    # probes are on the same object at opposite ends
    if location == "same":
        # picks one of the two objects at random
        center_x = random.choice([-object_off, object_off])
        return [(center_x, +1), (center_x, -1)]
    # probes are on different objects at neigbouring ends
    else:
        # picks on end at random (-1: bottom/left; +1: top/right)
        end = random.choice([-1, +1])
        return [(-object_off, end), (object_off, end)]

def make_probes(location, identity, orientation):
    '''
    Function that draws the probes according to the decisions about number of segments, on same or differnet object, and on same or different lines
    It also records the characteristics of the probes for the datafile
    '''
    lines = []
    objects = []
    ends = []
    probe_sides = []

    # generate positions and  segment counts
    positions = probe_positions(location)
    counts = probe_counts(identity)

    for (center_x, end), n in zip(positions, counts)):
        probe_lines, sides = make_probe(center_x, n, orientation)
        lines += make_probe(center_x, end, n, orientation)

        # recording the actual stimulus characetristics
        objects.append(-1 if center_x < 0 else 1)
        ends.append(end)
        probe_sides.append(sides)

        metadata = {
        "probe1_nseg": counts[0],
        "probe2_nseg": counts[1],
        "probe_object": "|".join(map(str, objects)),
        "probe_end": "|".join(map(str, ends)),
        "probe_lines": "|".join(
            "+".join(map(str, sides))
            for sides in probe_sides
        )
    }

    return lines, metadata

# FIXATION CROSS
def make_fixation():
    return stimuli.FixCross(size = fixation_size, line_width = fixation_thickness, colour = fixation_col)

# MASK
def make_mask():
    '''
    Many short randomly placed and angled lines
    '''
    lines = []
    for _ in range(mask_n_lines):
        # random location on screen
        x = random.uniform(-mask_half_size, mask_half_size)
        y = random.uniform(-mask_half_size, mask_half_size)
        # random angle
        angle = random.uniform(0, math.pi)
        # random length
        length = random.uniform(mask_min_length, mask_max_length)
        dx = math.cos(angle) * length / 2
        dy = math.sin(angle) * length / 2
        lines.append(stimuli.Line((x - dx, y - dy), (x + dx, y + dy), line_thickness, mask_col))
    return lines

# CANVASES
def make_canvas(screen_size, *stimulus_lists):
    canvas = stimuli.Canvas(screen_size, colour = background_col)
    for group in stimulus_lists:
        for s in group:
            s.plot(canvas)
    return canvas

# screen with objects and fixation cross
def objects_screen(screen_size, closed, orientation):
    return make_canvas(screen_size, make_objects(closed, orientation), [make_fixation()])

# screen with fixation, objects, and probes
def probe_screen(screen_size, closed, orientation, location, identity):
    probes, metadata = make_probes(location, identity, orientation)
    canvas = make_canvas(screen_size, make_objects(closed, orientation), probes, [make_fixation()])
    return canvas, metadata

# screen with mask
def mask_screen(screen_size):
    return make_canvas(screen_size, make_mask(), [make_fixation()])
