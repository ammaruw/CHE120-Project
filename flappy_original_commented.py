# CHE 120 Project, Group 31
# Original game: Flappy, from Free Python Games by Grant Jenks
# https://grantjenks.com/docs/freegames/flappy.html
#
# Abdullah Sarfraz, AS (abdullahsfz)
# Jayden Jang, JJ (JaydenUWaterloo)
# Raahim Arain, RA (RaahimArain)
# Ammar Rao, AR (ammaruw)

"""Flappy, game inspired by Flappy Bird.

Exercises

1. Keep score.
2. Vary the speed.
3. Vary the size of the balls.
4. Allow the bird to move forward and back.
"""
# RA: the docstring above is Grant Jenks' description, the exercises are his ideas for changing the game

# RA: random is for where new balls show up, turtle draws everything and runs the window
from random import *
from turtle import *

# RA: vector is a 2D point from freegames, it can be moved, subtracted and measured
from freegames import vector

# RA: the bird starts in the middle of the screen
bird = vector(0, 0)
# RA: every ball on screen, new ones go on the end so the oldest one is always first
balls = []


def tap(x, y):
    """Move bird up in response to screen tap."""
    # RA: x and y are where you clicked, they aren't used since a click anywhere makes it jump
    up = vector(0, 30)
    # RA: jump 30 pixels up, gravity in move() pulls the bird back down after
    bird.move(up)


def inside(point):
    """Return True if point on screen."""
    # RA: the play area is 400 x 400 with (0, 0) in the middle
    return -200 < point.x < 200 and -200 < point.y < 200


def draw(alive):
    """Draw screen objects."""
    # RA: erase the last frame, the whole screen gets redrawn every frame
    clear()

    # RA: go to the bird, the pen is up so this doesn't draw a line
    goto(bird.x, bird.y)

    # RA: green while alive, red when it crashes so you can see where you lost
    if alive:
        dot(10, 'green')
    else:
        dot(10, 'red')

    # RA: obstacles are black dots twice the bird's size so they're harder to get past
    for ball in balls:
        goto(ball.x, ball.y)
        dot(20, 'black')

    # RA: show the whole frame at once so the screen doesn't flicker
    update()


def move():
    """Update object positions."""
    # JJ: gravity, the bird falls 5 pixels every frame
    bird.y -= 5

    # JJ: every ball slides 3 pixels left, that's what makes it look like the bird is flying forward
    for ball in balls:
        ball.x -= 3

    # JJ: about a 1 in 10 chance each frame to add a ball on the right edge at a random height
    if randrange(10) == 0:
        y = randrange(-199, 199)
        ball = vector(199, y)
        balls.append(ball)

    # JJ: get rid of balls that went off the left side, only the front of the list needs
    # JJ: checking because the oldest balls are the furthest left
    while len(balls) > 0 and not inside(balls[0]):
        balls.pop(0)

    # JJ: falling off the screen ends the game, draw once more with a red bird and stop looping
    if not inside(bird):
        draw(False)
        return

    # JJ: 15 is the bird's radius (5) plus a ball's radius (10), any closer and they're touching
    for ball in balls:
        if abs(ball - bird) < 15:
            draw(False)
            return

    # JJ: still alive, so draw the frame and run move() again in 50 ms
    draw(True)
    ontimer(move, 50)


# RA: 420 x 420 window, the play area in inside() is 400 x 400 so there's a small border
setup(420, 420, 370, 0)

# RA: hide the turtle arrow so only the dots show
hideturtle()

# RA: lift the pen so moving around doesn't draw lines
up()

# RA: turn off animation so frames draw instantly, draw() calls update() instead
tracer(False)

# RA: clicking anywhere calls tap(), which makes the bird jump
onscreenclick(tap)

# RA: start the game loop, move() calls itself every 50 ms
move()

# RA: keeps the window open and listening for clicks, otherwise the program ends
done()
