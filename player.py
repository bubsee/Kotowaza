import pygame
import hitboxes
import interiors
import sprites
from settings import *

# whether idling or not
idling = True
can_move = True

#set where player starts
building = STARTER_BUILDING
if building == None:
    player_x, player_y = MAIN_GAME_X, MAIN_GAME_Y
    direction = MAIN_INITIAL_DIRECTION
else:
    player_x, player_y = interiors.buildings[building]["inside spawn"]
    direction = HOME_INITIAL_DIRECTION

frame = 0
frame_counter = 0

def move(keys, collision_check, speed_multiplier=1):       #decides how the sprite will move based on key inputs
    global player_x, player_y, direction, idling

    new_x, new_y = player_x, player_y

    if can_move == True:
        # -------- Movement input --------
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction = "left"
            new_x -= PLAYER_SPEED * speed_multiplier

        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction = "right"
            new_x += PLAYER_SPEED * speed_multiplier

        elif keys[pygame.K_UP] or keys[pygame.K_w]:
            direction = "up"
            new_y -= PLAYER_SPEED * speed_multiplier

        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            direction = "down"
            new_y += PLAYER_SPEED * speed_multiplier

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
    if not idling:    #i.e walking
        if direction == "left":
            current_image = sprites.take_row(2,'player_walk',(311,601))[frame]
        elif direction == "right":
            current_image = sprites.take_row(3,'player_walk',(311,601))[frame]
        elif direction == "up":
            current_image = sprites.take_row(1,'player_walk',(311,601))[frame]
        elif direction == "down":
            current_image = sprites.take_row(0,'player_walk',(311,601))[frame]
    else:            #i.e idling
        if direction == "left":
            current_image = sprites.take_row(2,'player_idle',(316,643))[frame]
        elif direction == "right":
            current_image = sprites.take_row(3,'player_idle',(316,643))[frame]
        elif direction == "up":
            current_image = sprites.take_row(1,'player_idle',(316,643))[frame]
        elif direction == "down":
            current_image = sprites.take_row(0,'player_idle',(316,643))[frame]

    #shadow
    '''shadow = pygame.Surface((20*scale, 8*scale), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow,(0,0,0,120),shadow.get_rect())
    surface.blit(shadow,(player_x+4*scale,player_y+30*scale))'''

    current_image = pygame.transform.scale_by(current_image, scale)    #scale up the sprite
    surface.blit(current_image, (player_x, player_y)) #