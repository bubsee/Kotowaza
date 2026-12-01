import pygame
import hitboxes
import sprites
from Settings import *

# whether idling or not
idling = True

#set where player starts
building = STARTER_BUILDING

frame = 0
frame_counter = 0

def initialise_direction(initial_direction):
    global direction
    direction = initial_direction
def move(keys, collision_check):       #decides how the sprite will mvoe based on key inputs
    global player_x, player_y, direction, idling

    new_x, new_y = player_x, player_y

    # -------- Movement input --------
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        direction = "left"
        new_x -= PLAYER_SPEED

    elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        direction = "right"
        new_x += PLAYER_SPEED

    elif keys[pygame.K_UP] or keys[pygame.K_w]:
        direction = "up"
        new_y -= PLAYER_SPEED

    elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
        direction = "down"
        new_y += PLAYER_SPEED

    # -------- Collision detection --------
    sprite_hitbox = pygame.Rect(
        player_x + 1, player_y + 34, SPRITE_WIDTH - 2, 8
    )

    idling = True

    if (new_x, new_y) != (player_x, player_y):
        if collision_check(sprite_hitbox, new_x, new_y):
            player_x, player_y = new_x, new_y
            idling = False

    return pygame.Rect(player_x + 1, player_y + 34, SPRITE_WIDTH - 2, 8)         #moves the player based on input
def draw(surface,frame, scale=1):     #chooses the image of the player based on frame, and key inputs for direction
    # CUT your sprite selection and blitting lines from main.py and PASTE them here:
    if not idling:
        if direction == "left":
            current_image = sprites.left_run[frame]
        elif direction == "right":
            current_image = sprites.right_run[frame]
        elif direction == "up":
            current_image = sprites.up_run[frame]
        elif direction == "down":
            current_image = sprites.down_run[frame]
    else:
        if direction == "left":
            current_image = sprites.left_idle[frame]
        elif direction == "right":
            current_image = sprites.right_idle[frame]
        elif direction == "up":
            current_image = sprites.up_idle[frame]
        elif direction == "down":
            current_image = sprites.down_idle[frame]

    current_image = pygame.transform.scale_by(current_image, scale)    #scale up the sprite
    surface.blit(current_image, (player_x, player_y)) #
