# Dew or Die - CHE 120 Project, Group 31
# Based on Flappy from Free Python Games by Grant Jenks
# https://grantjenks.com/docs/freegames/flappy.html
#
# Abdullah (abdullahsfz) - the molecule
# Jayden - pillars
# Raahim Arain, RA (RaahimArain) - tunnels, game flow, reactants, balancing
# Ammar (ammaruw) - visuals and rules sheet

import os
from random import choices, randrange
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

START_RADIUS = 8
MIN_RADIUS = 6
MAX_RADIUS = 30    # RA: growth stops here so the game stays winnable

REACTANT_SIZE = 18
SHRINK_PER_WATER = 3   # RA: radius lost per water molecule used up
MESSAGE_SECONDS = 2

# RA: growth is pixels per second, the rest are pixels or frames
TUNNELS = [
    {'name': 'Normal', 'state': 'liquid', 'pillar': 'normal', 'seconds': 30,
     'image': 'images/normal.gif', 'colour': '#3e4c6b', 'text': 'white',
     'intro': 'Liquid water. Dodge the pillars.',
     'growth': 0.25, 'pillar_speed': 4, 'pillar_spawn': 30, 'reactant_spawn': 70},
    {'name': 'Cold', 'state': 'ice', 'pillar': 'ice', 'seconds': 30,
     'image': 'images/cold.gif', 'colour': '#6f9cc4', 'text': 'white',
     'intro': 'You froze into ice: heavy and slow to rise.',
     'growth': 0.30, 'pillar_speed': 4, 'pillar_spawn': 26, 'reactant_spawn': 60},
    {'name': 'Hot', 'state': 'liquid', 'pillar': 'fire', 'seconds': 30,
     'image': 'images/hot.gif', 'colour': '#6b2a2a', 'text': 'white',
     'intro': 'You melted back into liquid, and everything moves faster.',
     'growth': 0.40, 'pillar_speed': 6, 'pillar_spawn': 22, 'reactant_spawn': 55},
    {'name': 'Gas', 'state': 'steam', 'pillar': 'steam', 'seconds': 30,
     'image': 'images/gas.gif', 'colour': '#5f6570', 'text': 'white',
     'intro': 'You boiled into steam: light and floaty.',
     'growth': 0.50, 'pillar_speed': 7, 'pillar_spawn': 18, 'reactant_spawn': 50},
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
# RA: placeholder so the game runs, Abdullah replaces this section

def press():
    """
    Called when SPACE is pressed. For now this is the original tap().
    """
    bird.move(vector(0, 30))


def release():
    """
    Called when SPACE is released.
    """


def update_player():
    """
    Moves the molecule one frame. For now this is the original gravity.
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


# PILLARS (Jayden)
# RA: placeholder using the original game's dots, Jayden replaces this section

def update_obstacles(speed, spawn_every, can_spawn):
    """
    Moves, spawns and removes obstacles.

    Parameters:
        speed (int): pixels moved left each frame.
        spawn_every (int): on average, one new obstacle every this many frames.
        can_spawn (bool): False during the start of a tunnel.
    """
    for ball in pillars:
        ball.x -= speed
    if can_spawn and randrange(spawn_every) == 0:
        pillars.append(vector(WIDTH // 2 - 1, randrange(-HEIGHT // 2 + WALL, HEIGHT // 2 - WALL)))
    while len(pillars) > 0 and not inside(pillars[0]):
        pillars.pop(0)


def hit_obstacle():
    """
    Checks if the molecule touches an obstacle.

    Returns:
        bool: True if it does, otherwise False.
    """
    return any(abs(ball - bird) < radius + 10 for ball in pillars)


def clear_obstacles():
    """
    Removes every obstacle.
    """
    pillars.clear()


def draw_obstacles():
    """
    Draws every obstacle.
    """
    for ball in pillars:
        goto(ball.x, ball.y)
        dot(20, 'black')


# REACTANTS (RA)

def spawn_reactant():
    """
    Adds a random reactant at the right edge at a random height.
    """
    # RA: weights make the common reactants show up more
    kind = choices(REACTANTS, weights=[r['weight'] for r in REACTANTS])[0]
    # RA: keep it between the walls so it can always be reached
    limit = HEIGHT // 2 - WALL - REACTANT_SIZE
    reactants.append({'pos': vector(WIDTH // 2 - 1, randrange(-limit, limit)), 'kind': kind})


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

    update_obstacles(current['pillar_speed'], current['pillar_spawn'], can_spawn)
    move_reactants(current['pillar_speed'])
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
        text(0, -36, 'You grow over time. Fly through reactants to shrink.', 15)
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
    set_background(TUNNELS[0])
    tick()
    done()
