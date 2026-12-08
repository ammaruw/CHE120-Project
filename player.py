# Dew or Die - CHE 120 Project, Group 31
# Abdullah's first version of the molecule and music, kept to show how it was built
# The finished game is dew_or_die.py, which doesn't need this file
#
# Abdullah Sarfraz, AS (abdullahsfz)
# Jayden Jang, JJ (JaydenUWaterloo)
# Raahim Arain, RA (RaahimArain)
# Ammar Rao, AR (ammaruw)

from math import *
from random import *
from turtle import *
from freegames import vector
import pygame
import time
pygame.mixer.init()

# AS: Starting variables
player = vector(0, 0)
holding_space = False
state = "ice"
initial_radius = 5
hitbox_radius = initial_radius
tunnel_time = 0
game_over = False


screen = Screen()
screen.setup(420, 420)
screen.tracer(0)

hideturtle()


def press_space():
    """Detect when the spacebar is pressed."""
    global holding_space
    holding_space = True





def release_space():
    """Detect when the spacebar is released."""
    global holding_space
    holding_space = False





def move_player():
    """Move the molecule based on its state and keyboard input."""

    if state == "ice":
        rise_speed = 3
        fall_speed = 7


    elif state == "steam":
        rise_speed = 7
        fall_speed = 3


    else:
        rise_speed = 5
        fall_speed = 5


    if holding_space:
        player.y += rise_speed
    else:
        player.y -= fall_speed

def play_state_music():
    if state == "ice":
        pygame.mixer.music.load("ice_tunnel.mp3")
        pygame.mixer.music.play(start=205)

    elif state == "liquid":
        pygame.mixer.music.load("normal_tunnel.mp3")
        pygame.mixer.music.play(start=58.5)

    elif state == "steam":
        pygame.mixer.music.load("toxicgas_tunnel.mp3")
        pygame.mixer.music.play(start=25.9)


def change_state(new_state):
    global state

    if game_over:
        return

    if new_state != state:
        state = new_state
        play_state_music()



def end_game():
    global game_over

    if game_over:
        return

    game_over = True

    # AS: Fade music out over 2 seconds (2000 milliseconds)
    pygame.mixer.music.fadeout(2000)

    player_drawer.clear()
    hitbox_drawer.clear()

    player_drawer.goto(0, 0)
    player_drawer.color("red")
    player_drawer.write("GAME OVER", align="center",
                        font=("Arial", 24, "bold"))

    screen.update()
    
def check_boundaries():
    if (player.y + hitbox_radius >= 240 or
        player.y - hitbox_radius <= -240):
        end_game()

    screen.update()

def grow_hitbox():
    global hitbox_radius, tunnel_time


    if state == "ice":
        growth_constant = 3
    elif state == "steam":
        growth_constant = 9
    else:
        growth_constant = 6


    growth_rate = growth_constant / (tunnel_time + 1)


    hitbox_radius += growth_rate * 0.05
    tunnel_time += 0.05




def reset_hitbox():
    global hitbox_radius, tunnel_time
    hitbox_radius = initial_radius
    tunnel_time = 0



def shrink_hitbox(amount):
    global hitbox_radius

    hitbox_radius -= amount

    if hitbox_radius <= 0:
        end_game()

def random_state_change():
    """Randomly change the molecule's state every 10-30 seconds."""
    global state

    states = ["ice", "liquid", "steam"]
    new_state = choice(states)

    change_state(new_state)
    reset_hitbox()  # AS: Reset hitbox when state changes
    # AS: Schedule the next state change (2-10 seconds)
    next_change = randint(2000, 10000)
    screen.ontimer(random_state_change, next_change)
    
player_drawer = Turtle()
player_drawer.hideturtle()
player_drawer.penup()

hitbox_drawer = Turtle()
hitbox_drawer.hideturtle()
hitbox_drawer.penup()

def draw_player():
    # AS: Clear previous drawings
    player_drawer.clear()
    hitbox_drawer.clear()

    # AS: Draw player
    player_drawer.goto(player.x, player.y)
    if state == "ice":
        player_drawer.dot(10, "cyan")
    elif state == "steam":
        player_drawer.dot(10, "lightgray")
    else:
        player_drawer.dot(10, "blue")

    # AS: Draw hitbox
    hitbox_drawer.goto(player.x, player.y - hitbox_radius)
    hitbox_drawer.setheading(0)
    hitbox_drawer.pendown()
    hitbox_drawer.pencolor("red")
    hitbox_drawer.circle(hitbox_radius)
    hitbox_drawer.penup()

    screen.update()

def game_loop():
    if game_over:
        return

    move_player()
    grow_hitbox()

    if hitbox_radius <= 0:
        end_game()
        return

    draw_player()
    check_boundaries()
    screen.ontimer(game_loop, 50)


screen.listen()

screen.onkeypress(press_space, "space")
screen.onkeyrelease(release_space, "space")

play_state_music()  # AS: Start music for initial ice state

screen.ontimer(random_state_change, randint(10000, 30000))

game_loop()

screen.mainloop()

'''songs to add:
control: crowd by waterflame - ice tunnel
sky fortress by waterflame - normal tunnel
radioactive by waterflame - toxic gas tunnel
'''