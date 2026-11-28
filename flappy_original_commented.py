# CHE 120 Project, Group 31
# Original game: Flappy, from Free Python Games by Grant Jenks
# https://grantjenks.com/docs/freegames/flappy.html
#
# Abdullah (abdullahsfz)
# Jayden
# Raahim Arain, RA (RaahimArain)
# Ammar (ammaruw)

"""Flappy, game inspired by Flappy Bird.

Exercises

1. Keep score.
2. Vary the speed.
3. Vary the size of the balls.
4. Allow the bird to move forward and back.
"""

from random import *
from turtle import *

from freegames import vector

bird = vector(0, 0)
balls = []


def tap(x, y):
    """Move bird up in response to screen tap."""
    up = vector(0, 30)
    bird.move(up)


def inside(point):
    """Return True if point on screen."""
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
    bird.y -= 5

    for ball in balls:
        ball.x -= 3

    if randrange(10) == 0:
        y = randrange(-199, 199)
        ball = vector(199, y)
        balls.append(ball)

    while len(balls) > 0 and not inside(balls[0]):
        balls.pop(0)

    if not inside(bird):
        draw(False)
        return

    for ball in balls:
        if abs(ball - bird) < 15:
            draw(False)
            return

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
