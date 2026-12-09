import player
import pygame
import sys
import menu

def run_controls(screen):
    for event in pygame.event.get():
        if event.type == pygame.KEYDOWN:
            # bind tab to notebook open
            if event.key == pygame.K_TAB:
                notebook_open = not notebook_open
                menu.frame_pointer = 0
                if notebook_open:
                    screenshot = screen.copy()
            # bind escape to close
            elif event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            # bind h to toggle hitboxes
            elif event.key == pygame.K_h:
                HITBOXES_SHOWING = not HITBOXES_SHOWING
            # bind n to toggle nodes
            elif event.key == pygame.K_n:
                PATHFINDING_SHOWING = not PATHFINDING_SHOWING

            elif event.key == pygame.K_e:
                player.building = None