import Building_maps
import objects
import pygame
from Settings import *

def render(screen, building):

    chosen_map = getattr(Building_maps, building)

    #-------------floor-------------
    for row_index, row in enumerate(chosen_map):
        for column_index, item in enumerate(row):
            if item == 1:
                x = column_index * 75 + 25   #needs to be slightly offset to be central
                y = row_index * 75
                screen.blit(objects.house_floor_tile,(x,y))
    #---------------decor------------
    screen.blit(objects.home_back_wall, (382,80))
    screen.blit(objects.home_open_shoji, (452,470))