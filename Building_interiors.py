import Building_maps
import objects
import pygame
import Player
import Interior_hitboxes
from Settings import *
i = 4

def render(screen, building):
    global i
    chosen_map = getattr(Building_maps, building)

    #-------------floor-------------
    for row_index, row in enumerate(chosen_map):
        for column_index, item in enumerate(row):
            if item == 1:
                x = column_index * 75 + 25   #needs to be slightly offset to be central
                y = row_index * 75
                screen.blit(objects.house_floor_tile,(x,y))
    # ---------------decor------------
    #back wall
    screen.blit(objects.home_back_wall, (382, 80))
    # plant vase
    screen.blit(objects.home_plant_vase, (608, 150))

    #player animation
    keys = pygame.key.get_pressed()
    '''    Player.player_x, Player.player_y = HOME_X, HOME_Y
    Player.initialise_direction(HOME_INITIAL_DIRECTION)'''
    Player.move(keys, lambda hitbox, x, y: Interior_hitboxes.movement_allowed(building, x, y))
    Player.draw(screen,(i//FRAME_DELAY)%4, 1.9)



    # shoji door animation
    increment = 3        #how long in between animations (how quickly animation plays)
    wait = 20          #how long before animation starts
    if i <= wait:
        shoji = getattr(objects, f"home_open_shoji_frame_{1}")
    elif i <= wait + 4*increment:
        x = (i - (wait-increment))//increment
        shoji = getattr(objects, f"home_open_shoji_frame_{x}")
    else:
        shoji = getattr(objects, f"home_open_shoji_frame_{5}")
        shoji.set_alpha(255 - 4*(i - (wait + 5 * increment)))       #range is (0,255)
    screen.blit(shoji, (526, 489))
    i = i + 1