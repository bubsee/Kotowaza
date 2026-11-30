from pathlib import Path

import pygame

import Building_maps
import Player
from Settings import TILE_WIDTH


floor_path = Path(__file__).with_name("img") / "tiles" / "tatami_floor.png"
if floor_path.is_file():
    floor_tile = pygame.transform.scale(
        pygame.image.load(floor_path), (TILE_WIDTH, TILE_WIDTH)
    )
else:
    floor_tile = pygame.Surface((TILE_WIDTH, TILE_WIDTH))
    floor_tile.fill((184, 167, 119))
    pygame.draw.rect(floor_tile, (144, 128, 92), floor_tile.get_rect(), 1)


def has_map(building):
    return bool(building) and hasattr(Building_maps, building)


def update(events):
    if any(event.type == pygame.KEYDOWN and event.key == pygame.K_e for event in events):
        Player.building = None


def render(screen, building):
    chosen_map = getattr(Building_maps, building)
    screen.fill((0, 0, 0))
    for row_index, row in enumerate(chosen_map):
        for column_index, item in enumerate(row):
            if item == 1:
                screen.blit(floor_tile, (column_index * TILE_WIDTH, row_index * TILE_WIDTH))
