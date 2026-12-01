import pygame
import Building_maps

# Each building has its own furniture hitboxes
interior_hitboxes = {
    "Home": [
        pygame.Rect(450, 250, 80, 40),  # flower pot
    ],

    "dojo": [
    ],

    "bell_tower": [
    ],

    "big_palace": [
    ],

    "small_palace": [
    ],
}


def movement_allowed(Building, new_x, new_y):
    future_hitbox = pygame.Rect(new_x-1, new_y+34, 50,8)

    corners = [[future_hitbox.left, future_hitbox.top],
               [future_hitbox.right, future_hitbox.top],
               [future_hitbox.left, future_hitbox.bottom],
               [future_hitbox.right, future_hitbox.bottom]
               ]

    #check that none of the sprites hitbox corners would be off the path
    for vertice in corners:
        col, row = vertice[0] // 75, vertice[1] // 75
        map = getattr(Building_maps, Building)
        if map[row][col] != 1:
            return False

    for item in interior_hitboxes[f'{Building}']:
        if future_hitbox.colliderect(item):
            return False
    return True