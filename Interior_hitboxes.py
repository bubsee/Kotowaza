import pygame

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


def movement_allowed(hitbox, new_x, new_y, building):
    # Check the building's floor boundaries
    # Check its furniture hitboxes
    # Return True or False
    pass