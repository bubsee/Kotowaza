#-----libraries------
import pygame
import objects
import menu
import player
import kotowaza_intro
import home
import game_loop
import controls
import settings

#-----screen initialisation------
pygame.init()
pygame.display.set_caption('Kotowaza')
pygame.display.set_icon(objects.icon)
screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT), pygame.SCALED)
pygame.display.toggle_fullscreen()
background_surface = pygame.Surface(screen.get_size())
notebook_screenshot = screen.copy() if settings.NOTEBOOK_OPEN else None
run_intro = settings.RUN_INTRO
conversation_open = False
clock = pygame.time.Clock()

#-----event loop------
while True:
    notebook_screenshot = controls.run_controls(screen, notebook_screenshot)

    # -----gameloop picker------
    if run_intro:
        kotowaza_intro.run()
        screen = pygame.display.get_surface()
        run_intro = False
    elif settings.NOTEBOOK_OPEN:
        player.idling = True
        menu.run_notebook_screen(screen, settings.NOTEBOOK_OPEN, notebook_screenshot)
    elif player.building:
        screen.fill((0, 0, 0))
        home.render(screen, player.building, settings.HITBOXES_SHOWING)
    else:
        game_loop.run(
            screen, background_surface, settings.HITBOXES_SHOWING, settings.PATHFINDING_SHOWING
        )

    # -----update screen------
    clock.tick(settings.FPS_CAP)
    pygame.display.flip()