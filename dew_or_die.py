"""Dew or Die: a Flappy-style game where you play a water molecule.

CHE 120 Project, Fall 2026 - Group 31. Based on Flappy from Free Python
Games by Grant Jenks: https://grantjenks.com/docs/freegames/flappy.html

Group members (full name, initials, GitHub username). Every comment is
initialled by the member who wrote it.
    Abdullah [last name] ([initials]), abdullahsfz - the molecule (player)
    Jayden [last name] ([initials]), [username]   - pillars (obstacles)
    Raahim Arain (RA), RaahimArain                - tunnels, game flow, reactants, balancing
    Ammar [last name] ([initials]), ammaruw       - visuals and rules sheet

Repository: https://github.com/ammaruw/CHE120-Project

How to play: hold SPACE to rise and release it to fall. Survive four
tunnels (Normal, Cold, Hot, Gas) without hitting a pillar or the tunnel
walls. Your molecule grows over time; fly through reactants to use up
water and shrink. Your score is how long you survive.
"""

import os
from random import choices, randrange
from turtle import *

from freegames import vector

# ---------------------------------------------------------------------------
# Settings and balancing numbers (RA)
# RA: Every number that changes how the game feels lives here, so the group
# RA: can tune difficulty during playtesting without hunting through code.
# ---------------------------------------------------------------------------

WIDTH = 800    # RA: play area width in pixels; backgrounds must match this size
HEIGHT = 450   # RA: play area height in pixels
WALL = 58      # RA: thickness of the pipes at the top and bottom of Ammar's backgrounds (measured at 800 x 450)
FRAME_MS = 50  # RA: same frame time as the original: 50 ms = 20 frames a second
FPS = 1000 // FRAME_MS
BANNER_SECONDS = 2  # RA: breather at the start of each tunnel with no new obstacles

START_RADIUS = 8   # RA: hitbox radius at the start of every tunnel
MIN_RADIUS = 6     # RA: reactions can never shrink you below this
MAX_RADIUS = 30    # RA: growth stops here so the game stays winnable

REACTANT_SIZE = 18     # RA: diameter of a reactant on screen, in pixels
SHRINK_PER_WATER = 3   # RA: pixels of radius lost per water molecule used up
MESSAGE_SECONDS = 2    # RA: how long a reaction equation stays on screen

# RA: The four tunnels, in order. Each tunnel puts the molecule in a state
# RA: (Abdullah's physics reads `state`) and sets how hard the tunnel is.
# RA:   growth         - hitbox growth in pixels per second
# RA:   pillar_speed   - pixels per frame that pillars and reactants move left
# RA:   pillar_spawn   - on average, one new pillar every this many frames
# RA:   reactant_spawn - on average, one new reactant every this many frames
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

# RA: Reactants are real compounds that react with water. `water` is how many
# RA: water molecules the balanced equation uses up, so it sets how much you
# RA: shrink. `weight` sets how common each one is: CuSO4 shrinks you the most,
# RA: so it is the rarest.
REACTANTS = [
    {'formula': 'CaO', 'equation': 'CaO + H₂O → Ca(OH)₂',
     'water': 1, 'colour': '#e8e1d0', 'weight': 3},
    {'formula': 'Na', 'equation': '2Na + 2H₂O → 2NaOH + H₂',
     'water': 2, 'colour': '#b8c4cc', 'weight': 2},
    {'formula': 'CuSO₄', 'equation': 'CuSO₄ + 5H₂O → CuSO₄·5H₂O',
     'water': 5, 'colour': '#ffffff', 'weight': 1},
]

HERE = os.path.dirname(os.path.abspath(__file__))  # RA: folder this file is in

# ---------------------------------------------------------------------------
# Shared game variables (RA)
# RA: These names were agreed by the group so everyone's code connects: do not rename.
# ---------------------------------------------------------------------------

bird = vector(-WIDTH // 4, 0)  # RA: player position (Abdullah's part)
radius = START_RADIUS          # RA: player hitbox radius in pixels (Abdullah's part)
holding = False                # RA: True while SPACE is held down (Abdullah's part)
pillars = []                   # RA: obstacles on screen (Jayden's part)
reactants = []                 # RA: reactants on screen
tunnel = 0                     # RA: index of the current tunnel in TUNNELS
state = 'liquid'               # RA: 'liquid', 'ice' or 'steam' (set by the tunnel, read by Abdullah's physics)
score = 0.0                    # RA: seconds survived
alive = True                   # RA: False once the molecule crashes

game_state = 'start'   # RA: 'start', 'playing', 'over' or 'win'
tunnel_frames = 0      # RA: frames spent in the current tunnel
banner_frames = 0      # RA: frames left in the tunnel's opening breather
message = ''           # RA: reaction equation currently shown on screen
message_frames = 0     # RA: frames left to show it


# ---------------------------------------------------------------------------
# RA: The molecule (Abdullah's part)
# RA: PLACEHOLDERS: these keep the original game's behaviour so the rest of
# RA: the game can be tested now. Abdullah replaces this section.
# ---------------------------------------------------------------------------

def press():
    """Called when SPACE is pressed. PLACEHOLDER by RA, Abdullah replaces it.

    For now this is the original tap(): jump up 30 pixels. Note that holding
    a key repeats key-press events, so hold-to-rise should set `holding`
    here rather than move the molecule directly.
    """
    bird.move(vector(0, 30))


def release():
    """Called when SPACE is released. PLACEHOLDER by RA, Abdullah replaces it."""


def update_player():
    """Move the molecule one frame. PLACEHOLDER by RA, Abdullah replaces it.

    For now this is the original gravity. Abdullah: use `holding` and `state`
    here (ice heavy, liquid normal, steam floaty).
    """
    bird.y -= 5


def grow_hitbox(amount):
    """Grow the hitbox by amount pixels, up to MAX_RADIUS. PLACEHOLDER by RA, Abdullah replaces it."""
    global radius
    radius = min(MAX_RADIUS, radius + amount)


def reset_hitbox():
    """Shrink the hitbox back to its starting size. PLACEHOLDER by RA, Abdullah replaces it."""
    global radius
    radius = START_RADIUS


def draw_player():
    """Draw the molecule. PLACEHOLDER by RA, Ammar's art goes here."""
    goto(bird.x, bird.y)
    dot(radius * 2, {'liquid': '#3fa9f5', 'ice': '#e6f6ff', 'steam': '#d9d9d9'}[state])


# ---------------------------------------------------------------------------
# RA: Pillars (Jayden's part)
# RA: PLACEHOLDERS: these are the original game's black dots, moved into
# RA: functions. Jayden replaces them with pillars; keep the same function
# RA: names and arguments so the game flow code still works.
# ---------------------------------------------------------------------------

def update_obstacles(speed, spawn_every, can_spawn):
    """Move, spawn and remove obstacles. PLACEHOLDER by RA, Jayden replaces it.

    speed and spawn_every come from the current tunnel in TUNNELS. Don't
    spawn new obstacles when can_spawn is False (the tunnel's opening breather).
    Pillar type for this tunnel: TUNNELS[tunnel]['pillar'].
    """
    for ball in pillars:
        ball.x -= speed
    if can_spawn and randrange(spawn_every) == 0:
        pillars.append(vector(WIDTH // 2 - 1, randrange(-HEIGHT // 2 + WALL, HEIGHT // 2 - WALL)))
    while len(pillars) > 0 and not inside(pillars[0]):
        pillars.pop(0)


def hit_obstacle():
    """Return True if the molecule touches an obstacle. PLACEHOLDER by RA, Jayden replaces it."""
    return any(abs(ball - bird) < radius + 10 for ball in pillars)


def clear_obstacles():
    """Remove every obstacle, used when a new tunnel starts. PLACEHOLDER by RA, Jayden replaces it."""
    pillars.clear()


def draw_obstacles():
    """Draw every obstacle. PLACEHOLDER by RA, Jayden / Ammar's art replaces it."""
    for ball in pillars:
        goto(ball.x, ball.y)
        dot(20, 'black')


# ---------------------------------------------------------------------------
# Reactants (RA)
# ---------------------------------------------------------------------------

def spawn_reactant():
    """Add a random reactant at the right edge at a random height. (RA)"""
    # RA: choices() picks using the weights, so common reactants appear more.
    kind = choices(REACTANTS, weights=[r['weight'] for r in REACTANTS])[0]
    # RA: Keep reactants inside the tunnel walls so they can always be reached.
    limit = HEIGHT // 2 - WALL - REACTANT_SIZE
    reactants.append({'pos': vector(WIDTH // 2 - 1, randrange(-limit, limit)), 'kind': kind})


def move_reactants(speed):
    """Move reactants left at the pillar speed and remove off-screen ones. (RA)"""
    for r in reactants:
        r['pos'].x -= speed
    # RA: Reactants are added at the right edge, so the oldest is always first;
    # RA: the same trick the original uses to remove its dots.
    while len(reactants) > 0 and not inside(reactants[0]['pos']):
        reactants.pop(0)


def check_reactions():
    """React with any reactant the molecule is touching. (RA)"""
    # RA: Loop over a copy, because we remove items from the real list.
    for r in reactants[:]:
        if abs(r['pos'] - bird) < radius + REACTANT_SIZE / 2:
            reactants.remove(r)
            react(r['kind'])


def react(kind):
    """Use up water to shrink the molecule and show the equation. (RA)"""
    global radius, message, message_frames
    # RA: Shrink by the water the balanced equation uses up, but never below
    # RA: MIN_RADIUS so the molecule never disappears.
    radius = max(MIN_RADIUS, radius - kind['water'] * SHRINK_PER_WATER)
    message = kind['equation'] + '   (-' + str(kind['water']) + ' H₂O)'
    message_frames = MESSAGE_SECONDS * FPS


def draw_reactants():
    """Draw each reactant as a labelled dot. (RA; Ammar can swap in icons.)"""
    for r in reactants:
        goto(r['pos'].x, r['pos'].y)
        dot(REACTANT_SIZE + 4, 'black')  # RA: dark ring so it shows on any background
        dot(REACTANT_SIZE, r['kind']['colour'])
        text(r['pos'].x, r['pos'].y - REACTANT_SIZE - 6, r['kind']['formula'], 11,
             TUNNELS[tunnel]['text'])


# ---------------------------------------------------------------------------
# Tunnels and game flow (RA)
# ---------------------------------------------------------------------------

def inside(point):
    """Return True if point is on screen. (Original, resized to the new window by RA.)"""
    return -WIDTH / 2 < point.x < WIDTH / 2 and -HEIGHT / 2 < point.y < HEIGHT / 2


def in_tunnel():
    """Return True if the whole molecule is between the tunnel walls. (RA)"""
    # RA: Uses the hitbox radius, so a bigger molecule hits the walls sooner,
    # RA: just like it hits pillars sooner.
    return abs(bird.y) + radius < HEIGHT / 2 - WALL


def set_background(current):
    """Show the tunnel's background image, or its colour if the image is missing. (RA)"""
    path = os.path.join(HERE, current['image'])
    if os.path.exists(path):
        bgpic(path)
    else:
        # RA: Lets the game run before Ammar's art is finished.
        bgpic('nopic')
        bgcolor(current['colour'])


def start_tunnel(index):
    """Switch to tunnel number index: new state, reset hitbox, new background. (RA)"""
    global tunnel, state, tunnel_frames, banner_frames
    tunnel = index
    current = TUNNELS[index]
    state = current['state']
    tunnel_frames = 0
    banner_frames = BANNER_SECONDS * FPS
    # RA: Clear the old tunnel's obstacles and reactants so each tunnel starts fresh.
    clear_obstacles()
    reactants.clear()
    reset_hitbox()
    set_background(current)


def start_game():
    """Reset everything and start the first tunnel. (RA)"""
    global score, alive, game_state, message_frames
    bird.x = -WIDTH // 4  # RA: start a quarter of the way in, to see what's coming
    bird.y = 0
    score = 0.0
    alive = True
    message_frames = 0
    start_tunnel(0)
    game_state = 'playing'


def update_game():
    """Advance the game by one frame. (RA)"""
    global score, tunnel_frames, banner_frames, message_frames, alive, game_state
    current = TUNNELS[tunnel]

    # RA: Score is survival time, so it goes up a little every frame.
    score += FRAME_MS / 1000
    tunnel_frames += 1

    update_player()
    grow_hitbox(current['growth'] / FPS)  # RA: growth is per second, so split it across frames

    # RA: No new obstacles or reactants during the opening breather.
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

    # RA: Move to the next tunnel when time is up, or win after the last one.
    if tunnel_frames >= current['seconds'] * FPS:
        if tunnel == len(TUNNELS) - 1:
            game_state = 'win'
        else:
            start_tunnel(tunnel + 1)


def text(x, y, words, size=16, colour='white', align='center', bold=False):
    """Write words with their centre (or left/right edge) at x, y. (RA)"""
    goto(x, y)
    color(colour)
    write(words, align=align, font=('Arial', size, 'bold' if bold else 'normal'))


def panel(width, height, cx=0, cy=0):
    """Draw a dark box centred at cx, cy: menus, and the backing for the top bar. (RA)"""
    goto(cx - width / 2, cy - height / 2)
    color('#15181e')
    begin_fill()
    for x, y in [(cx + width / 2, cy - height / 2), (cx + width / 2, cy + height / 2),
                 (cx - width / 2, cy + height / 2)]:
        goto(x, y)
    end_fill()


def draw_hud():
    """Show time, tunnel and size along the top wall. (RA)"""
    current = TUNNELS[tunnel]
    y = HEIGHT / 2 - 32
    # RA: Dark boxes behind the text so it stays readable over the pipes in the art.
    panel(132, 28, -WIDTH / 2 + 74, y + 10)
    panel(210, 28, 0, y + 10)
    panel(80, 28, WIDTH / 2 - 48, y + 10)
    text(-WIDTH / 2 + 15, y, 'Time ' + format(score, '.1f') + ' s', 15, current['text'], 'left', True)
    text(0, y, 'Tunnel ' + str(tunnel + 1) + '/' + str(len(TUNNELS)) + ': ' + current['name'],
         15, current['text'], 'center', True)
    text(WIDTH / 2 - 15, y, 'Size ' + str(round(radius)), 15, current['text'], 'right', True)


def draw():
    """Redraw the whole screen for the current game state. (RA)"""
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


def tick():
    """Run one frame, then schedule the next one. (RA)"""
    # RA: Unlike the original, this loop never stops: it keeps drawing the
    # RA: start and end screens so the player can start or restart.
    if game_state == 'playing':
        update_game()
    draw()
    ontimer(tick, FRAME_MS)


def space_down():
    """SPACE starts the game from the start screen, otherwise it is a press. (RA)"""
    if game_state == 'start':
        start_game()
    elif game_state == 'playing':
        press()


def space_up():
    """Pass SPACE releases on to the molecule while playing. (RA)"""
    if game_state == 'playing':
        release()


def restart():
    """R restarts after a crash or a win. (RA)"""
    if game_state in ('over', 'win'):
        start_game()


if __name__ == '__main__':
    # RA: Window is 20 pixels bigger than the play area, like the original (420 for 400).
    setup(WIDTH + 20, HEIGHT + 20, 370, 0)
    title('Dew or Die')
    hideturtle()
    up()
    tracer(False)
    # RA: listen() gives the window keyboard focus so key presses reach the game.
    listen()
    onkeypress(space_down, 'space')
    onkeyrelease(space_up, 'space')
    onkey(restart, 'r')
    set_background(TUNNELS[0])
    tick()
    done()
