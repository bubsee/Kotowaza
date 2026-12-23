import pygame
import building_maps
import entries
import player

# Each building has its own furniture hitboxes
buildings = {
    "Home": {
        "outside spawn": (838,567),
        "inside spawn": (600,505),
        "exit box": (pygame.Rect(550, 550, 150, 50)),
        "hitboxes": [
            pygame.Rect(610,222,32,10),  # flower pot
        ],
    },

    "Dojo": {
    }
}


def entrance_at(player_x, player_y):
    building = entries.check_entry(player_x, player_y)
    room = buildings.get(building)
    required_fields = {'inside spawn', 'outside spawn', 'exit box', 'hitboxes'}
    if room and required_fields <= room.keys() and hasattr(building_maps, building):
        return building
    return None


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

    for item in buildings[Building]["hitboxes"]:
        if future_hitbox.colliderect(item):
            return False
    return True

def exit_allowed():
    x, y = player.player_x, player.player_y
    player_hitbox = pygame.Rect(x - 1.9, y + 34 * 1.9, 50, 8)
    exit_box = buildings[player.building]["exit box"]

    return player_hitbox.colliderect(exit_box)


