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
    screen.blit(objects.home_back_wall, (382, 80))

    shoji = getattr(objects, f"home_open_shoji_frame_{i//4}")
    screen.blit(shoji, (452, 470))

    if i < 20:
        i += 1