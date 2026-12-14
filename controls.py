import player
import pygame
import sys
import menu
import settings
import entries

def run_controls(screen, notebook_screenshot):
    for event in pygame.event.get():
        if event.type == pygame.KEYDOWN:
            # bind tab to notebook open
            if event.key == pygame.K_TAB:
                settings.NOTEBOOK_OPEN = not settings.NOTEBOOK_OPEN
                menu.frame_pointer = 0
                if settings.NOTEBOOK_OPEN:
                    notebook_screenshot = screen.copy()
            # bind escape to close
            elif event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            # bind h to toggle hitboxes
            elif event.key == pygame.K_h:
                settings.HITBOXES_SHOWING = not settings.HITBOXES_SHOWING
            # bind n to toggle nodes
            elif event.key == pygame.K_n:
                settings.PATHFINDING_SHOWING = not settings.PATHFINDING_SHOWING

            elif event.key == pygame.K_e:
                if player.building:
                    player.building = None
                else:
                    if entries.check_entry(player.player_x, player.player_y):
                        player.building = entries.check_entry(player.player_x,player.player_y)

    return notebook_screenshot
