import player
import pygame
import sys
import menu
import settings
import interiors
import home

def run_controls(screen, notebook_screenshot):
    for event in pygame.event.get():
        if event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
            settings.NOTEBOOK_OPEN = not settings.NOTEBOOK_OPEN
            notebook_screenshot = screen.copy() if settings.NOTEBOOK_OPEN else None
            menu.reset_pointer()
            continue

        if settings.NOTEBOOK_OPEN:
            escape = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            if escape or menu.handle_event(event, screen.get_size()):
                settings.NOTEBOOK_OPEN = False
                notebook_screenshot = None
                menu.reset_pointer()
            continue

        if event.type == pygame.KEYDOWN:
            # bind escape to close
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            # bind h to toggle hitboxes
            elif event.key == pygame.K_h:
                settings.HITBOXES_SHOWING = not settings.HITBOXES_SHOWING
            # bind n to toggle nodes
            elif event.key == pygame.K_n:
                settings.PATHFINDING_SHOWING = not settings.PATHFINDING_SHOWING

            elif event.key == pygame.K_e:
                #exit
                if player.building and interiors.exit_allowed():
                    player.player_x, player.player_y = (
                    interiors.buildings[player.building]['outside spawn'])
                    player.building = None
                    player.direction = 'down'
                #entrance
                elif not player.building:
                    entrance = interiors.entrance_at(player.player_x, player.player_y)
                    if entrance:
                        player.building = entrance
                        player.player_x, player.player_y = interiors.buildings[entrance]['inside spawn']
                        player.direction = 'up'
                        if entrance == 'Home':
                            home.reset_door_animation()

            '''elif event.key == pygame.K_t and player.building == None and not settings.NOTEBOOK_OPEN:
                if settings.ZOOM_FACTOR == 1:
                    settings.ZOOM_FACTOR = 2
                else:
                    settings.ZOOM_FACTOR = 1'''


    return notebook_screenshot
