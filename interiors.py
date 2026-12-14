import pygame
import building_maps
import player

# Each building has its own furniture hitboxes
interior_hitboxes = {
    "Home": {
        "entry coordinates": (838,567),
        "exit box": (pygame.Rect(550, 550, 150, 50)),
        "hitboxes": [
            pygame.Rect(610,222,32,10),  # flower pot
            #pygame.Rect(),  # bonsai
        ],
    },

    "Dojo": {
        "entry coordinates": ...,
        "exit box": ...,
        "hitboxes": []
    }
}


def movement_allowed(hitbox, new_x, new_y):
    Building = player.building
    chosen_map = getattr(building_maps, Building)
    future_hitbox = pygame.Rect(new_x-1.9, new_y+34*1.9, 50,8)

    corners = [[future_hitbox.left, future_hitbox.top],
               [future_hitbox.right - 1, future_hitbox.top],
               [future_hitbox.left, future_hitbox.bottom - 1],
               [future_hitbox.right - 1, future_hitbox.bottom - 1]
               ]

    #check that none of the sprites hitbox corners would be off the path
    for vertice in corners:
        col, row = (vertice[0] - 25) // 75, vertice[1] // 75
        if not (0 <= row < len(chosen_map) and 0 <= col < len(chosen_map[row])):
            return False
        if chosen_map[row][col] != 1:
            return False

    for item in interior_hitboxes[Building]["hitboxes"]:
        if future_hitbox.colliderect(item):
            return False
    return True

def exit_allowed(hitbox, new_x, new_y):
    Building = player.building
    chosen_map = getattr(building_maps, Building)
    future_hitbox = pygame.Rect(new_x-1.9, new_y+34*1.9, 50,8)

    corners = [[future_hitbox.left, future_hitbox.top],
               [future_hitbox.right - 1, future_hitbox.top],
               [future_hitbox.left, future_hitbox.bottom - 1],
               [future_hitbox.right - 1, future_hitbox.bottom - 1]
               ]

    #check that none of the sprites hitbox corners would be off the path
    for vertice in corners:
        col, row = (vertice[0] - 25) // 75, vertice[1] // 75
        if not (0 <= row < len(chosen_map) and 0 <= col < len(chosen_map[row])):
            return False
        if chosen_map[row][col] != 1:
            return False

    for item in interior_hitboxes[Building]["hitboxes"]:
        if future_hitbox.colliderect(item):
            return False
    return True
