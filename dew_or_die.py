# Dew or Die - CHE 120 Project, Group 31
# Based on Flappy from Free Python Games by Grant Jenks
# https://grantjenks.com/docs/freegames/flappy.html
#
# Abdullah Sarfraz, AS (abdullahsfz) - the molecule
# Jayden Jang, JJ (JaydenUWaterloo) - pillars
# Raahim Arain, RA (RaahimArain) - tunnels, game flow, reactants, balancing
# Ammar Rao, AR (ammaruw) - visuals and rules sheet

# RA: os finds the images folder, PhotoImage resizes the droplet and turtle draws everything
import os
from random import choice, choices, randrange
from tkinter import PhotoImage
from turtle import *

from freegames import vector

# RA: only the music needs pygame, so without it (or without speakers) the game still runs, just silently
try:
    import pygame
    pygame.mixer.init()
    music_on = True
except (ImportError, RuntimeError):
    music_on = False


# SETTINGS (RA)
# RA: all the numbers that change difficulty are here so they're easy to tune

# RA: size of the game in pixels, the backgrounds are drawn to fit it exactly
WIDTH = 800
HEIGHT = 450
WALL = 58      # RA: thickness of the pipes at the top and bottom of the backgrounds
FRAME_MS = 50  # RA: same as the original, 20 frames a second
FPS = 1000 // FRAME_MS  # RA: lets times be written in seconds and turned into frames
BANNER_SECONDS = 2  # RA: no new obstacles for the first 2 s of each tunnel
SPEED_UP = 0.003    # RA: everything gets 0.3% faster every second you survive, about 1.36x by the end

# RA: the molecule's hitbox is a circle, these are its radius in pixels
START_RADIUS = 8
MIN_RADIUS = 6     # RA: reactants can't shrink you past this, or you'd be too small to see
MAX_RADIUS = 30    # RA: growth stops here so the game stays winnable

# AS: how each state moves, in pixels per frame. lift and gravity are how quickly it speeds up
# AS: when you hold or let go of SPACE, rise and fall are its top speeds
PHYSICS = {
    'liquid': {'lift': 1.5, 'gravity': 1.5, 'rise': 8, 'fall': 8},
    'ice': {'lift': 1.0, 'gravity': 1.8, 'rise': 5, 'fall': 9},    # AS: heavy, so it climbs slowly and sinks fast
    'steam': {'lift': 1.2, 'gravity': 0.9, 'rise': 8, 'fall': 6},  # AS: light, so it takes a while to come back down
}

# RA: size of Ammar's reactant picture on screen
REACTANT_WIDTH = 36
REACTANT_HEIGHT = 15
SHRINK_PER_WATER = 3   # RA: radius lost per water molecule used up
MESSAGE_SECONDS = 2    # RA: how long the equation stays up after a reaction

# AS: music fade times, in milliseconds
FADE_IN_MS = 500
FADE_OUT_MS = 1000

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
     'song': 'normal_tunnel.mp3', 'song_start': 58.5,
     'image': 'images/normal.gif', 'colour': '#3e4c6b', 'text': 'white',
     'intro': 'Liquid water. Dodge the pillars.',
     'growth': 0.5, 'pillar_speed': 6, 'pillar_spawn': 64, 'reactant_spawn': 70},
    {'name': 'Cold', 'state': 'ice', 'pillar': 'ice', 'seconds': 30,
     'song': 'ice_tunnel.mp3', 'song_start': 205,
     'image': 'images/cold.gif', 'colour': '#6f9cc4', 'text': 'white',
     'intro': 'You froze into ice: slow to rise and quick to sink.',
     'growth': 0.60, 'pillar_speed': 7, 'pillar_spawn': 60, 'reactant_spawn': 60},
    {'name': 'Hot', 'state': 'liquid', 'pillar': 'fire', 'seconds': 30,
     'song': 'fire_tunnel.mp3', 'song_start': 140,
     'image': 'images/hot.gif', 'colour': '#6b2a2a', 'text': 'white',
     'intro': 'You melted back into liquid, and everything moves faster.',
     'growth': 0.80, 'pillar_speed': 8, 'pillar_spawn': 44, 'reactant_spawn': 55},
    {'name': 'Gas', 'state': 'steam', 'pillar': 'steam', 'seconds': 30,
     'song': 'toxicgas_tunnel.mp3', 'song_start': 25.9,
     'image': 'images/gas.gif', 'colour': '#5f6570', 'text': 'white',
     'intro': 'You boiled into steam: light, floaty and slow to fall.',
     'growth': 1, 'pillar_speed': 10, 'pillar_spawn': 38, 'reactant_spawn': 50},
]

# RA: water is how many H2O the balanced equation uses, so it sets how much you shrink
# RA: CuSO4 shrinks you the most so it is the rarest
REACTANTS = [
    {'formula': 'CaO', 'equation': 'CaO + H₂O → Ca(OH)₂',
     'water': 1, 'weight': 3},
    {'formula': 'Na', 'equation': '2Na + 2H₂O → 2NaOH + H₂',
     'water': 2, 'weight': 2},
    {'formula': 'CuSO₄', 'equation': 'CuSO₄ + 5H₂O → CuSO₄·5H₂O',
     'water': 5, 'weight': 1},
]

# RA: Ammar's title screen, the button is (left, right, bottom, top) of START in the picture
START_SCREEN = {'image': 'images/start.gif', 'colour': '#1e2f47'}
START_BUTTON = (-135, 127, -157, -83)

# RA: full path to this folder, so the images load no matter where the game is run from
HERE = os.path.dirname(os.path.abspath(__file__))
REACTANT_IMAGE = os.path.join(HERE, 'images', 'reactant.gif')


# SHARED VARIABLES (RA)
# RA: the group agreed on these names, don't rename them

# RA: the molecule only moves up and down, everything else moves left past it
bird = vector(-WIDTH // 4, 0)
radius = START_RADIUS
holding = False    # AS: True while SPACE is held down
velocity = 0       # AS: pixels moved per frame, positive is up
# RA: what's on screen right now, new ones go on the end so the oldest is first
pillars = []
reactants = []
tunnel = 0         # RA: which tunnel we're in, counting from 0 like the TUNNELS list
state = 'liquid'   # RA: 'liquid', 'ice' or 'steam'
score = 0.0        # RA: seconds survived
alive = True

game_state = 'start'   # RA: 'start', 'playing', 'over' or 'win'
tunnel_frames = 0      # RA: frames since this tunnel started
banner_frames = 0      # RA: frames left to show the tunnel's intro
message = ''           # RA: equation from the last reaction
message_frames = 0     # RA: frames left to show it


# MOLECULE (Abdullah)

def press():
    """
    Called when SPACE is pressed. The molecule rises until it's released.
    """
    global holding
    # AS: just remember it's held, update_player() does the moving so it's smooth
    holding = True


def release():
    """
    Called when SPACE is released. The molecule starts to fall.
    """
    global holding
    holding = False


def update_player():
    """
    Moves the molecule one frame, using the physics of its current state.
    """
    global velocity
    physics = PHYSICS[state]
    # AS: speed up a bit each frame instead of jumping like the original, so each state has its own weight
    # AS: min() and max() keep it under its top speed
    if holding:
        velocity = min(velocity + physics['lift'], physics['rise'])
    else:
        velocity = max(velocity - physics['gravity'], -physics['fall'])
    bird.y += velocity


def grow_hitbox(amount):
    """
    Grows the hitbox, up to MAX_RADIUS.

    Parameters:
        amount (float): pixels to add to the radius.
    """
    global radius
    # AS: min() stops it from growing past the biggest size
    radius = min(MAX_RADIUS, radius + amount)


def reset_hitbox():
    """
    Sets the hitbox back to its starting size.
    """
    global radius
    # AS: called at the start of each tunnel so a bad run in one doesn't ruin the next
    radius = START_RADIUS


def load_player_images():
    """
    Makes Ammar's droplet in every state and every size it can grow to.
    """
    for look in ('liquid', 'ice', 'steam'):
        picture = PhotoImage(file=os.path.join(HERE, 'images', 'drop_' + look + '.gif'))
        for size in range(MIN_RADIUS, MAX_RADIUS + 1):
            # AS: turtle can't resize pictures, so stretch the 10 x 11 pixel drawing here
            # AS: it's as wide as the hitbox, so what you see is what can get hit
            bigger = picture.zoom(size * 2, round(size * 2.2)).subsample(10, 11)
            addshape(look + str(size), Shape('image', bigger))


def draw_player():
    """
    Stamps the droplet for the current state and size.
    """
    # AS: the radius grows a tiny bit each frame but the pictures are whole sizes, so round it
    shape(state + str(round(radius)))
    goto(bird.x, bird.y)
    stamp()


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
    # JJ: files are named like ice_tall_top.gif, so the name can be built from the parts
    name = kind + '_' + size + ('_top' if side == 'top' else '') + '.gif'
    return os.path.join(HERE, 'images', 'pillars', name)


def load_pillar_images():
    """
    Tells turtle about every pillar gif so they can be stamped on screen.
    """
    # JJ: turtle can only stamp pictures it was given ahead of time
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
    # JJ: None is an option so some obstacles only have a top or only a bottom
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
        speed (float): pixels moved left each frame.
        spawn_every (float): frames between new pillars.
        can_spawn (bool): False during the start of a tunnel.
    """
    # JJ: sliding the pillars left is what makes it look like you're flying forward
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
    # JJ: how far the pipes are from the middle of the screen
    wall = HEIGHT / 2 - WALL
    boxes = []
    for side in ('top', 'bottom'):
        size = p[side]
        if size:
            # JJ: top pillars hang down from the ceiling so everything is flipped
            sign = 1 if side == 'top' else -1
            edge = sign * (wall - PILLAR_SIZES[size]['height'])  # JJ: where the tip is
            # JJ: stack the strips one after another from the tip back to the wall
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
    # JJ: used when the tunnel changes, so the old type of pillar doesn't carry over
    pillars.clear()


def draw_obstacles():
    """
    Stamps every pillar picture on the screen.
    """
    wall = HEIGHT / 2 - WALL
    for p in pillars:
        for side in ('top', 'bottom'):
            size = p[side]
            # JJ: None means there's no pillar on this side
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
    limit = HEIGHT // 2 - WALL - REACTANT_WIDTH // 2
    pos = vector(WIDTH // 2 - 1, randrange(-limit, limit))
    # RA: skip this one if it would show up inside a pillar
    if any(touches(pos, REACTANT_WIDTH / 2, box) for p in pillars for box in pillar_boxes(p)):
        return
    reactants.append({'pos': pos, 'kind': kind})


def move_reactants(speed):
    """
    Moves reactants left and removes the ones off screen.

    Parameters:
        speed (float): pixels moved left each frame.
    """
    # RA: same speed as the pillars so they never drift into each other
    for r in reactants:
        r['pos'].x -= speed
    # RA: the oldest one is always first, same as how the original removes dots
    while len(reactants) > 0 and not inside(reactants[0]['pos']):
        reactants.pop(0)


def reactant_box(r):
    """
    Gets the rectangle a reactant's picture covers.

    Parameters:
        r (dict): the reactant from reactants.

    Returns:
        tuple: (left, right, bottom, top) of the rectangle.
    """
    # RA: the position is the middle of the picture, so each side is half its size away
    x, y = r['pos'].x, r['pos'].y
    return (x - REACTANT_WIDTH / 2, x + REACTANT_WIDTH / 2, y - REACTANT_HEIGHT / 2, y + REACTANT_HEIGHT / 2)


def check_reactions():
    """
    Reacts with any reactant the molecule is touching.
    """
    # RA: loop over a copy since items get removed from the list
    for r in reactants[:]:
        # RA: same check as the pillars, so touching any part of the picture counts
        if touches(bird, radius, reactant_box(r)):
            reactants.remove(r)
            react(r['kind'])


def react(kind):
    """
    Shrinks the molecule by the water used up and shows the equation.

    Parameters:
        kind (dict): the reactant from REACTANTS.
    """
    global radius, message, message_frames
    # RA: the more water the equation uses, the more you shrink
    radius = max(MIN_RADIUS, radius - kind['water'] * SHRINK_PER_WATER)
    # RA: show the equation so you can see why you shrank
    message = kind['equation'] + '   (-' + str(kind['water']) + ' H₂O)'
    message_frames = MESSAGE_SECONDS * FPS


def draw_reactants():
    """
    Stamps each reactant with its formula under it.
    """
    for r in reactants:
        shape(REACTANT_IMAGE)
        goto(r['pos'].x, r['pos'].y)
        stamp()
        # RA: they all use the same picture, so the formula is how you tell them apart
        text(r['pos'].x, r['pos'].y - 26, r['kind']['formula'], 13, TUNNELS[tunnel]['text'], bold=True)


# MUSIC (AS)
# AS: songs by Waterflame

def play_music(current):
    """
    Fades in a tunnel's song, starting partway through it.

    Parameters:
        current (dict): a tunnel from TUNNELS.
    """
    if not music_on:
        return
    # AS: stop first, loading during a fade out would freeze the game until the fade ends
    pygame.mixer.music.stop()
    path = os.path.join(HERE, current['song'])
    # AS: like the backgrounds, a missing file shouldn't crash the game
    if os.path.exists(path):
        pygame.mixer.music.load(path)
        pygame.mixer.music.play(start=current['song_start'], fade_ms=FADE_IN_MS)


# TUNNELS AND GAME FLOW (RA)

def inside(point):
    """
    Checks if a point is on screen. Same as the original, resized.

    Parameters:
        point (vector): the point to check.

    Returns:
        bool: True if it is on screen, otherwise False.
    """
    # RA: (0, 0) is the middle, so each edge is half the width or height away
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
    Shows a background, or its colour if the image is missing.

    Parameters:
        current (dict): a tunnel from TUNNELS, or START_SCREEN.
    """
    # RA: a missing picture would crash the game, so fall back to a plain colour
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
    # RA: start with an empty tunnel so nothing from the last one can hit you
    clear_obstacles()
    reactants.clear()
    reset_hitbox()
    set_background(current)
    play_music(current)


def start_game():
    """
    Resets everything and starts the first tunnel.
    """
    global score, alive, game_state, message_frames, holding, velocity
    # RA: put everything back, this runs for the first game and for every restart
    bird.x = -WIDTH // 4
    bird.y = 0
    holding = False
    # RA: start with a small hop so there's time to get to the space bar after clicking START
    velocity = PHYSICS['liquid']['rise']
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
    # AS: the frame where the last second of this tunnel begins
    fade_frame = current['seconds'] * FPS - FADE_OUT_MS // FRAME_MS

    update_player()
    grow_hitbox(current['growth'] / FPS)  # RA: growth is per second so divide by FPS

    # RA: nothing spawns while the intro is up so you have time to read it
    can_spawn = banner_frames == 0
    if banner_frames > 0:
        banner_frames -= 1

    # RA: speed up the longer you survive, the spawn time shrinks by the same amount so
    # RA: pillars keep the same spacing but come at you more often
    pace = 1 + SPEED_UP * score
    speed = current['pillar_speed'] * pace
    update_obstacles(speed, current['pillar_spawn'] / pace, can_spawn)
    move_reactants(speed)
    # RA: random chance every frame, same way the original adds its dots
    if can_spawn and randrange(current['reactant_spawn']) == 0:
        spawn_reactant()
    check_reactions()

    # RA: count down until the equation goes away
    if message_frames > 0:
        message_frames -= 1

    # RA: hitting the pipes or a pillar ends the game
    if not in_tunnel() or hit_obstacle():
        alive = False
        game_state = 'over'
        # AS: if the tunnel was in its last second, the song is already fading out
        if music_on and tunnel_frames < fade_frame:
            pygame.mixer.music.fadeout(FADE_OUT_MS)
        return

    # AS: start fading early so the song is gone right as the tunnel ends
    if music_on and tunnel_frames == fade_frame:
        pygame.mixer.music.fadeout(FADE_OUT_MS)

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
    # RA: write() starts from wherever the turtle is, so move there first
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
    # RA: start at the bottom left corner, go around the other three and turtle fills it in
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
    # RA: wipe the last frame, everything gets drawn again every time
    clear()
    if game_state == 'start':
        # RA: the title and START button are already in the background, so only the controls are added
        panel(660, 28, 0, -193)
        text(0, -202, 'Press SPACE or click START. Hold SPACE to rise, let go to fall, hit reactants to shrink.', 14)
    else:
        # RA: back to front, so the molecule and the text end up on top of the pillars
        draw_obstacles()
        draw_reactants()
        draw_player()
        draw_hud()
        current = TUNNELS[tunnel]
        # RA: introduce the tunnel for the first couple of seconds
        if banner_frames > 0 and game_state == 'playing':
            text(0, 90, 'TUNNEL ' + str(tunnel + 1) + ': ' + current['name'].upper(), 28,
                 current['text'], bold=True)
            text(0, 60, current['intro'], 16, current['text'])
        # RA: equation from the last reaction, just above the bottom pipe
        if message_frames > 0:
            text(0, -HEIGHT / 2 + WALL + 12, message, 16, '#ffd166', bold=True)
        # RA: the end screens go on top of the last frame so you can see what you hit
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
    # RA: show the finished frame all at once so it doesn't flicker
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
    # RA: one key does two jobs, so it depends which screen we're on
    if game_state == 'start':
        start_game()
    elif game_state == 'playing':
        press()


def click_start(x, y):
    """
    Starts the game when the START button is clicked.

    Parameters:
        x (float): x position of the click.
        y (float): y position of the click.
    """
    left, right, bottom, top = START_BUTTON
    # RA: the button is only a picture, so check if the click landed on it
    if game_state == 'start' and left < x < right and bottom < y < top:
        start_game()


def space_up():
    """
    Passes SPACE releases on to the molecule.
    """
    # RA: ignore it on the menus, there's no molecule to control yet
    if game_state == 'playing':
        release()


def restart():
    """
    R restarts after a crash or a win.
    """
    # RA: only works once the game has ended, so you can't reset a good run by accident
    if game_state in ('over', 'win'):
        start_game()


# Main program
if __name__ == '__main__':
    # RA: a little bigger than the backgrounds so the edges don't get cut off
    setup(WIDTH + 20, HEIGHT + 20, 370, 0)
    title('Dew or Die')
    bgcolor('#15181e')  # RA: dark edge around the pictures instead of white
    # RA: same three lines as the original: no arrow, no pen lines, no slow animation
    hideturtle()
    up()
    tracer(False)
    listen()  # RA: so key presses reach the window
    onkeypress(space_down, 'space')
    onkeyrelease(space_up, 'space')
    onkey(restart, 'r')
    onscreenclick(click_start)
    # RA: load every picture once at the start so nothing lags in the middle of a game
    load_player_images()
    load_pillar_images()
    addshape(REACTANT_IMAGE)
    set_background(START_SCREEN)
    # RA: tick() keeps calling itself, and done() keeps the window open
    tick()
    done()
