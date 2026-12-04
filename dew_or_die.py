# Dew or Die - CHE 120 Project, Group 31
# Based on Flappy from Free Python Games by Grant Jenks
# https://grantjenks.com/docs/freegames/flappy.html
#
# Abdullah Sarfraz, AS (abdullahsfz) - the molecule
# Jayden Jang, JJ (JaydenUWaterloo) - pillars
# Raahim Arain, RA (RaahimArain) - tunnels, game flow, reactants, balancing
# Ammar Rao, AR (ammaruw) - visuals and rules sheet

import os
from random import choice, choices, randrange
from turtle import *

from freegames import vector


# SETTINGS (RA)
# RA: all the numbers that change difficulty are here so they're easy to tune

WIDTH = 800
HEIGHT = 450
WALL = 58      # RA: thickness of the pipes at the top and bottom of the backgrounds
FRAME_MS = 50  # RA: same as the original, 20 frames a second
FPS = 1000 // FRAME_MS
BANNER_SECONDS = 2  # RA: no new obstacles for the first 2 s of each tunnel
SPEED_UP = 0.003    # RA: everything gets 0.3% faster every second you survive, about 1.36x by the end

START_RADIUS = 8
MIN_RADIUS = 6
MAX_RADIUS = 30    # RA: growth stops here so the game stays winnable

REACTANT_SIZE = 18
SHRINK_PER_WATER = 3   # RA: radius lost per water molecule used up
MESSAGE_SECONDS = 2

# JJ: Ammar's pillar art comes in three sizes, these are their sizes on screen in pixels
# JJ: bands are the hitbox, strips of (width, height) going from the tip of the pillar
# JJ: to the wall, so the wide base counts but the empty corners beside it don't
PILLAR_SIZES = {
    'short': {'width': 116, 'height': 76, 'bands': [(100, 52), (116, 24)]},
    'tall': {'width': 124, 'height': 160, 'bands': [(84, 116), (92, 16), (124, 28)]},
    'wide': {'width': 188, 'height': 132, 'bands': [(120, 92), (144, 16), (188, 24)]},
}
MIN_GAP = 96   # JJ: smallest opening between pillars, the biggest molecule is 60 across

# RA: growth is pixels per second, pillar_speed is pixels per frame,
# RA: pillar_spawn is frames between pillars and reactant_spawn is a 1 in that many chance each frame
TUNNELS = [
    {'name': 'Normal', 'state': 'liquid', 'pillar': 'normal', 'seconds': 30,
     'image': 'images/normal.gif', 'colour': '#3e4c6b', 'text': 'white',
     'intro': 'Liquid water. Dodge the pillars.',
     'growth': 0.25, 'pillar_speed': 5, 'pillar_spawn': 64, 'reactant_spawn': 70},
    {'name': 'Cold', 'state': 'ice', 'pillar': 'ice', 'seconds': 30,
     'image': 'images/cold.gif', 'colour': '#6f9cc4', 'text': 'white',
     'intro': 'You froze into ice: heavy and slow to rise.',
     'growth': 0.30, 'pillar_speed': 5, 'pillar_spawn': 60, 'reactant_spawn': 60},
    {'name': 'Hot', 'state': 'liquid', 'pillar': 'fire', 'seconds': 30,
     'image': 'images/hot.gif', 'colour': '#6b2a2a', 'text': 'white',
     'intro': 'You melted back into liquid, and everything moves faster.',
     'growth': 0.40, 'pillar_speed': 7, 'pillar_spawn': 44, 'reactant_spawn': 55},
    {'name': 'Gas', 'state': 'steam', 'pillar': 'steam', 'seconds': 30,
     'image': 'images/gas.gif', 'colour': '#5f6570', 'text': 'white',
     'intro': 'You boiled into steam: light and floaty.',
     'growth': 0.50, 'pillar_speed': 8, 'pillar_spawn': 38, 'reactant_spawn': 50},
]

# RA: water is how many H2O the balanced equation uses, so it sets how much you shrink
# RA: CuSO4 shrinks you the most so it is the rarest
REACTANTS = [
    {'formula': 'CaO', 'equation': 'CaO + H₂O → Ca(OH)₂',
     'water': 1, 'colour': '#e8e1d0', 'weight': 3},
    {'formula': 'Na', 'equation': '2Na + 2H₂O → 2NaOH + H₂',
     'water': 2, 'colour': '#b8c4cc', 'weight': 2},
    {'formula': 'CuSO₄', 'equation': 'CuSO₄ + 5H₂O → CuSO₄·5H₂O',
     'water': 5, 'colour': '#ffffff', 'weight': 1},
]

HERE = os.path.dirname(os.path.abspath(__file__))


# SHARED VARIABLES (RA)
# RA: the group agreed on these names, don't rename them

bird = vector(-WIDTH // 4, 0)
radius = START_RADIUS
holding = False
pillars = []
reactants = []
tunnel = 0
state = 'liquid'   # RA: 'liquid', 'ice' or 'steam'
score = 0.0
alive = True

game_state = 'start'   # RA: 'start', 'playing', 'over' or 'win'
tunnel_frames = 0
banner_frames = 0
message = ''
message_frames = 0


# MOLECULE (Abdullah)

def press():
    """
    Called when SPACE is pressed. Moves the molecule up, like tap() in the original.
    """
    bird.move(vector(0, 30))


def release():
    """
    Called when SPACE is released.
    """


def update_player():
    """
    Moves the molecule one frame. It falls 5 pixels, same gravity as the original.
    """
    bird.y -= 5


def grow_hitbox(amount):
    """
    Grows the hitbox, up to MAX_RADIUS.

    Parameters:
        amount (float): pixels to add to the radius.
    """
    global radius
    radius = min(MAX_RADIUS, radius + amount)


def reset_hitbox():
    """
    Sets the hitbox back to its starting size.
    """
    global radius
    radius = START_RADIUS


def draw_player():
    """
    Draws the molecule as a dot.
    """
    goto(bird.x, bird.y)
    dot(radius * 2, {'liquid': '#3fa9f5', 'ice': '#e6f6ff', 'steam': '#d9d9d9'}[state])


# PILLARS (JJ)
# JJ: pillar art by Ammar, each type has a short, tall and wide pillar plus a flipped
# JJ: copy of each for the ceiling, all in images/pillars

def pillar_image(kind, size, side):
    """
    Finds the picture for one pillar.

    Parameters:
        kind (str): 'normal', 'ice', 'fire' or 'steam'.
        size (str): 'short', 'tall' or 'wide'.
        side (str): 'top' if it hangs from the ceiling, 'bottom' if it stands on the floor.

    Returns:
        str: path to the gif.
    """
    name = kind + '_' + size + ('_top' if side == 'top' else '') + '.gif'
    return os.path.join(HERE, 'images', 'pillars', name)


def load_pillar_images():
    """
    Tells turtle about every pillar gif so they can be stamped on screen.
    """
    for current in TUNNELS:
        for size in PILLAR_SIZES:
            for side in ('top', 'bottom'):
                addshape(pillar_image(current['pillar'], size, side))


def pick_sizes():
    """
    Picks the pillar sizes for the next obstacle.

    Returns:
        tuple: (top size, bottom size), None means no pillar on that side.
    """
    options = [None] + list(PILLAR_SIZES)
    while True:
        top = choice(options)
        bottom = choice(options)
        used = sum(PILLAR_SIZES[size]['height'] for size in (top, bottom) if size)
        # JJ: try again if there's no pillar at all or the gap is too small to fit through
        if (top or bottom) and HEIGHT - 2 * WALL - used >= MIN_GAP:
            return top, bottom


def update_obstacles(speed, spawn_every, can_spawn):
    """
    Moves the pillars left, adds new ones and removes the ones that are gone.

    Parameters:
        speed (int): pixels moved left each frame.
        spawn_every (int): frames between new pillars.
        can_spawn (bool): False during the start of a tunnel.
    """
    for p in pillars:
        p['x'] -= speed

    # JJ: new pillars start just off the right edge, 100 is half the widest pillar plus a bit
    start = WIDTH / 2 + 100
    # JJ: wait until the last pillar has moved far enough, the original's random chance
    # JJ: would make pillars overlap
    if can_spawn and (len(pillars) == 0 or pillars[-1]['x'] <= start - speed * spawn_every):
        top, bottom = pick_sizes()
        pillars.append({'x': start, 'top': top, 'bottom': bottom,
                        'kind': TUNNELS[tunnel]['pillar']})

    # JJ: the oldest pillar is always first, same idea as removing the dots in the original
    while len(pillars) > 0 and pillars[0]['x'] < -WIDTH / 2 - 100:
        pillars.pop(0)


def pillar_boxes(p):
    """
    Gets the hitbox rectangles for one obstacle.

    Parameters:
        p (dict): the obstacle from pillars.

    Returns:
        list: a (left, right, bottom, top) tuple for each rectangle.
    """
    wall = HEIGHT / 2 - WALL
    boxes = []
    for side in ('top', 'bottom'):
        size = p[side]
        if size:
            # JJ: top pillars hang down from the ceiling so everything is flipped
            sign = 1 if side == 'top' else -1
            edge = sign * (wall - PILLAR_SIZES[size]['height'])  # JJ: where the tip is
            for width, height in PILLAR_SIZES[size]['bands']:
                end = edge + sign * height
                boxes.append((p['x'] - width / 2, p['x'] + width / 2, min(edge, end), max(edge, end)))
                edge = end
    return boxes


def touches(point, size, box):
    """
    Checks if a circle overlaps a rectangle.

    Parameters:
        point (vector): centre of the circle.
        size (float): radius of the circle.
        box (tuple): (left, right, bottom, top) of the rectangle.

    Returns:
        bool: True if they overlap, otherwise False.
    """
    left, right, bottom, top = box
    # JJ: find the closest spot on the rectangle to the circle, then it's the original's distance check
    closest = vector(min(max(point.x, left), right), min(max(point.y, bottom), top))
    return abs(point - closest) < size


def hit_obstacle():
    """
    Checks if the molecule touches a pillar.

    Returns:
        bool: True if it does, otherwise False.
    """
    # JJ: uses the current radius, so the bigger the molecule gets the easier it is to hit one
    return any(touches(bird, radius, box) for p in pillars for box in pillar_boxes(p))


def clear_obstacles():
    """
    Removes every pillar.
    """
    pillars.clear()


def draw_obstacles():
    """
    Stamps every pillar picture on the screen.
    """
    wall = HEIGHT / 2 - WALL
    for p in pillars:
        for side in ('top', 'bottom'):
            size = p[side]
            if size:
                height = PILLAR_SIZES[size]['height']
                shape(pillar_image(p['kind'], size, side))
                # JJ: stamps are centred, so move half the height away from the wall
                if side == 'top':
                    goto(p['x'], wall - height / 2)
                else:
                    goto(p['x'], -wall + height / 2)
                stamp()


# REACTANTS (RA)

def spawn_reactant():
    """
    Adds a random reactant at the right edge at a random height, unless that spot is inside a pillar.
    """
    # RA: weights make the common reactants show up more
    kind = choices(REACTANTS, weights=[r['weight'] for r in REACTANTS])[0]
    # RA: keep it between the walls so it can always be reached
    limit = HEIGHT // 2 - WALL - REACTANT_SIZE
    pos = vector(WIDTH // 2 - 1, randrange(-limit, limit))
    # RA: skip this one if it would show up inside a pillar
    if any(touches(pos, REACTANT_SIZE, box) for p in pillars for box in pillar_boxes(p)):
        return
    reactants.append({'pos': pos, 'kind': kind})


def move_reactants(speed):
    """
    Moves reactants left and removes the ones off screen.

    Parameters:
        speed (int): pixels moved left each frame.
    """
    for r in reactants:
        r['pos'].x -= speed
    # RA: the oldest one is always first, same as how the original removes dots
    while len(reactants) > 0 and not inside(reactants[0]['pos']):
        reactants.pop(0)


def check_reactions():
    """
    Reacts with any reactant the molecule is touching.
    """
    # RA: loop over a copy since items get removed from the list
    for r in reactants[:]:
        if abs(r['pos'] - bird) < radius + REACTANT_SIZE / 2:
            reactants.remove(r)
            react(r['kind'])


def react(kind):
    """
    Shrinks the molecule by the water used up and shows the equation.

    Parameters:
        kind (dict): the reactant from REACTANTS.
    """
    global radius, message, message_frames
    radius = max(MIN_RADIUS, radius - kind['water'] * SHRINK_PER_WATER)
    message = kind['equation'] + '   (-' + str(kind['water']) + ' H₂O)'
    message_frames = MESSAGE_SECONDS * FPS


def draw_reactants():
    """
    Draws each reactant as a dot with its formula above it.
    """
    for r in reactants:
        goto(r['pos'].x, r['pos'].y)
        dot(REACTANT_SIZE + 4, 'black')  # RA: dark outline so it shows on any background
        dot(REACTANT_SIZE, r['kind']['colour'])
        text(r['pos'].x, r['pos'].y - REACTANT_SIZE - 6, r['kind']['formula'], 11,
             TUNNELS[tunnel]['text'])


# TUNNELS AND GAME FLOW (RA)

def inside(point):
    """
    Checks if a point is on screen. Same as the original, resized.

    Parameters:
        point (vector): the point to check.

    Returns:
        bool: True if it is on screen, otherwise False.
    """
    return -WIDTH / 2 < point.x < WIDTH / 2 and -HEIGHT / 2 < point.y < HEIGHT / 2


def in_tunnel():
    """
    Checks if the whole molecule is between the tunnel walls.

    Returns:
        bool: True if it is, otherwise False.
    """
    # RA: uses the radius so a bigger molecule hits the walls sooner
    return abs(bird.y) + radius < HEIGHT / 2 - WALL


def set_background(current):
    """
    Shows the tunnel's background, or its colour if the image is missing.

    Parameters:
        current (dict): the tunnel from TUNNELS.
    """
    path = os.path.join(HERE, current['image'])
    if os.path.exists(path):
        bgpic(path)
    else:
        bgpic('nopic')
        bgcolor(current['colour'])


def start_tunnel(index):
    """
    Switches to a tunnel: new state, hitbox reset, new background.

    Parameters:
        index (int): the tunnel's position in TUNNELS.
    """
    global tunnel, state, tunnel_frames, banner_frames
    tunnel = index
    current = TUNNELS[index]
    state = current['state']
    tunnel_frames = 0
    banner_frames = BANNER_SECONDS * FPS
    clear_obstacles()
    reactants.clear()
    reset_hitbox()
    set_background(current)


def start_game():
    """
    Resets everything and starts the first tunnel.
    """
    global score, alive, game_state, message_frames
    bird.x = -WIDTH // 4
    bird.y = 0
    score = 0.0
    alive = True
    message_frames = 0
    start_tunnel(0)
    game_state = 'playing'


def update_game():
    """
    Runs one frame of the game.
    """
    global score, tunnel_frames, banner_frames, message_frames, alive, game_state
    current = TUNNELS[tunnel]

    # RA: score is survival time
    score += FRAME_MS / 1000
    tunnel_frames += 1

    update_player()
    grow_hitbox(current['growth'] / FPS)  # RA: growth is per second so divide by FPS

    can_spawn = banner_frames == 0
    if banner_frames > 0:
        banner_frames -= 1

    # RA: speed up the longer you survive, the spawn time shrinks by the same amount so
    # RA: pillars keep the same spacing but come at you more often
    pace = 1 + SPEED_UP * score
    speed = current['pillar_speed'] * pace
    update_obstacles(speed, current['pillar_spawn'] / pace, can_spawn)
    move_reactants(speed)
    if can_spawn and randrange(current['reactant_spawn']) == 0:
        spawn_reactant()
    check_reactions()

    if message_frames > 0:
        message_frames -= 1

    if not in_tunnel() or hit_obstacle():
        alive = False
        game_state = 'over'
        return

    # RA: next tunnel when time is up, win after the last one
    if tunnel_frames >= current['seconds'] * FPS:
        if tunnel == len(TUNNELS) - 1:
            game_state = 'win'
        else:
            start_tunnel(tunnel + 1)


# SCREENS (RA)

def text(x, y, words, size=16, colour='white', align='center', bold=False):
    """
    Writes text on the screen.

    Parameters:
        x (float): x position.
        y (float): y position.
        words (str): the text to write.
        size (int): font size.
        colour (str): text colour.
        align (str): 'left', 'center' or 'right'.
        bold (bool): True for bold text.
    """
    goto(x, y)
    color(colour)
    write(words, align=align, font=('Arial', size, 'bold' if bold else 'normal'))


def panel(width, height, cx=0, cy=0):
    """
    Draws a dark box, used behind menus and the top bar.

    Parameters:
        width (float): box width.
        height (float): box height.
        cx (float): x of the centre.
        cy (float): y of the centre.
    """
    goto(cx - width / 2, cy - height / 2)
    color('#15181e')
    begin_fill()
    for x, y in [(cx + width / 2, cy - height / 2), (cx + width / 2, cy + height / 2),
                 (cx - width / 2, cy + height / 2)]:
        goto(x, y)
    end_fill()


def draw_hud():
    """
    Shows the time, tunnel and size along the top.
    """
    current = TUNNELS[tunnel]
    y = HEIGHT / 2 - 32
    # RA: dark boxes so the text is readable over the pipes
    panel(132, 28, -WIDTH / 2 + 74, y + 10)
    panel(210, 28, 0, y + 10)
    panel(80, 28, WIDTH / 2 - 48, y + 10)
    text(-WIDTH / 2 + 15, y, 'Time ' + format(score, '.1f') + ' s', 15, current['text'], 'left', True)
    text(0, y, 'Tunnel ' + str(tunnel + 1) + '/' + str(len(TUNNELS)) + ': ' + current['name'],
         15, current['text'], 'center', True)
    text(WIDTH / 2 - 15, y, 'Size ' + str(round(radius)), 15, current['text'], 'right', True)


def draw():
    """
    Redraws the whole screen for the current game state.
    """
    clear()
    if game_state == 'start':
        panel(560, 250)
        text(0, 60, 'DEW OR DIE', 40, '#7fd3ff', bold=True)
        text(0, 20, 'You are a water molecule. Survive all four tunnels.', 15)
        text(0, -8, 'Hold SPACE to rise, release to fall.', 15)
        text(0, -36, 'You grow and everything speeds up. Fly through reactants to shrink.', 15)
        text(0, -85, 'Press SPACE to start', 18, '#ffd166', bold=True)
    else:
        draw_obstacles()
        draw_reactants()
        draw_player()
        draw_hud()
        current = TUNNELS[tunnel]
        if banner_frames > 0 and game_state == 'playing':
            text(0, 90, 'TUNNEL ' + str(tunnel + 1) + ': ' + current['name'].upper(), 28,
                 current['text'], bold=True)
            text(0, 60, current['intro'], 16, current['text'])
        if message_frames > 0:
            text(0, -HEIGHT / 2 + WALL + 12, message, 16, '#ffd166', bold=True)
        if game_state == 'over':
            panel(640, 200)
            text(0, 35, "YOUR MOLECULE DIDN'T MAKE IT", 26, '#ff6b6b', bold=True)
            text(0, -5, 'You survived ' + format(score, '.1f') + ' s and reached the '
                 + current['name'] + ' tunnel.', 15)
            text(0, -60, 'Press R to try again', 18, '#ffd166', bold=True)
        elif game_state == 'win':
            panel(640, 200)
            text(0, 35, 'YOU MADE IT THROUGH ALL 4 TUNNELS', 24, '#7fe3a0', bold=True)
            text(0, -5, 'Final time: ' + format(score, '.1f') + ' s', 16)
            text(0, -60, 'Press R to play again', 18, '#ffd166', bold=True)
    update()


# MAIN LOOP AND KEYS (RA)

def tick():
    """
    Runs one frame, then calls itself again.
    """
    # RA: unlike the original this never stops, so the start and end screens still work
    if game_state == 'playing':
        update_game()
    draw()
    ontimer(tick, FRAME_MS)


def space_down():
    """
    SPACE starts the game from the start screen, otherwise it's a press.
    """
    if game_state == 'start':
        start_game()
    elif game_state == 'playing':
        press()


def space_up():
    """
    Passes SPACE releases on to the molecule.
    """
    if game_state == 'playing':
        release()


def restart():
    """
    R restarts after a crash or a win.
    """
    if game_state in ('over', 'win'):
        start_game()


# Main program
if __name__ == '__main__':
    setup(WIDTH + 20, HEIGHT + 20, 370, 0)
    title('Dew or Die')
    hideturtle()
    up()
    tracer(False)
    listen()  # RA: so key presses reach the window
    onkeypress(space_down, 'space')
    onkeyrelease(space_up, 'space')
    onkey(restart, 'r')
    load_pillar_images()
    set_background(TUNNELS[0])
    tick()
    done()
