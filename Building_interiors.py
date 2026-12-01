import Building_maps
import objects
import pygame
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
    # shoji door animation
    increment = 11        #how long in between animations (how quickly animation plays)
    wait = 300     #how long before animation starts
    if i <= wait:
        x = increment
    elif i <= wait + 5*increment:
        x = i - (wait-increment)
    shoji = getattr(objects, f"home_open_shoji_frame_{(x)//increment}")

    if i > wait + 5 * increment:
        shoji.set_alpha(255 - 4*(i - (wait + 5 * increment)))       #range is (0,255)
    screen.blit(shoji, (526, 489))

    if i <= wait + 4 * increment:
        i += increment