# RA: CHE 120 Project, Fall 2026 - Group 31
# RA: Original game: Flappy, from Free Python Games by Grant Jenks
# RA:   https://grantjenks.com/docs/freegames/flappy.html
# RA: The original code below is unchanged. Every comment is initialled by
# RA: the group member who wrote it.
#
# Group members (full name, initials, GitHub username):
#   Abdullah [last name] ([initials]) - GitHub: abdullahsfz
#   Jayden [last name] ([initials]) - GitHub: [username]
#   Raahim Arain (RA) - GitHub: RaahimArain
#   Ammar [last name] ([initials]) - GitHub: ammaruw
#
# Repository: https://github.com/ammaruw/CHE120-Project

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
    # RA: Erase everything drawn in the last frame. The game redraws the
    # RA: whole screen every frame instead of moving shapes around, which
    # RA: is the simplest way to animate with turtle.
    clear()

    # RA: Move to the bird's position. The pen is up (see up() at the
    # RA: bottom), so moving here does not draw a line.
    goto(bird.x, bird.y)

    # RA: Draw the bird as a 10-pixel dot. It is green while the bird is
    # RA: alive and turns red on the frame it crashes, so the player can
    # RA: see exactly where they lost.
    if alive:
        dot(10, 'green')
    else:
        dot(10, 'red')

    # RA: Draw every obstacle as a black 20-pixel dot at its current
    # RA: position. Obstacles are twice the bird's size, which makes them
    # RA: easy to see and harder to slip past.
    for ball in balls:
        goto(ball.x, ball.y)
        dot(20, 'black')

    # RA: tracer(False) turned off automatic screen refreshing, so nothing
    # RA: drawn above appears until update() shows the finished frame all
    # RA: at once. Without this the screen would flicker as each dot is drawn.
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


# RA: Open a 420 x 420 pixel window, 370 pixels from the left edge of the
# RA: screen and at the top. The play area checked by inside() is -200 to
# RA: 200, so this leaves a 10-pixel border on each side.
setup(420, 420, 370, 0)

# RA: Hide the turtle's arrow cursor; only the dots it stamps should show.
hideturtle()

# RA: Lift the pen so moving between the bird and the obstacles never draws
# RA: lines. Everything visible is drawn with dot().
up()

# RA: Turn off turtle's step-by-step animation so each frame is drawn
# RA: instantly. draw() then shows each finished frame with update().
tracer(False)

# RA: Call tap() whenever the player clicks anywhere on the screen. turtle
# RA: passes the click's x and y to tap(), which makes the bird jump.
onscreenclick(tap)

# RA: Start the game loop. move() updates and redraws everything, then uses
# RA: ontimer to call itself again 50 ms later (20 frames per second).
move()

# RA: Hand control to turtle's event loop. This keeps the window open and
# RA: listening for clicks and timer calls; without it the program would
# RA: end immediately.
done()
