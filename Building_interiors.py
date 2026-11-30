import Building_maps
import objects
from Settings import *

def render(screen, building):
    chosen_map = getattr(Building_maps, building)

    for row_index, row in enumerate(chosen_map):
        for column_index, item in enumerate(row):
            if item == 1:
                x = column_index * TILE_WIDTH
                y = row_index * TILE_WIDTH
                screen.blit(objects.house_floor_tile, (x, y))
