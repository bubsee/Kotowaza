#-----libraries------
import pygame
import sys
import objects
import Notebook
import Player
import kotowaza_intro
import Building_interiors
import Game_loop
from Settings import *

#-----screen initialisation------
pygame.init()
pygame.display.set_caption('Kotowaza')
pygame.display.set_icon(objects.icon)
screen = pygame.display.set_mode((SCREEN_WIDTH,SCREEN_HEIGHT), pygame.RESIZABLE)
background_surface = pygame.Surface(screen.get_size())
notebook_open = False
conversation_open = False
clock = pygame.time.Clock()

#-----event loop------
while True:
    for event in pygame.event.get():
        if event.type == pygame.KEYDOWN:
            #bind tab to notebook open
            if event.key == pygame.K_TAB:
                notebook_open = not notebook_open
                Notebook.frame_pointer = 0
                if notebook_open:
                    screenshot = screen.copy()
            #bind escape to close
            elif event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            # bind h to toggle hitboxes
            elif event.key == pygame.K_h:
                HITBOXES_SHOWING = not HITBOXES_SHOWING
            # bind n to toggle nodes
            elif event.key == pygame.K_n:
                PATHFINDING_SHOWING = not PATHFINDING_SHOWING

        elif event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    # -----gameloop picker------
    if RUN_INTRO:
        kotowaza_intro.run()
        screen = pygame.display.get_surface()
        RUN_INTRO = False
    elif notebook_open:
        Player.idling = True
        Notebook.run_notebook_screen(screen, notebook_open, screenshot)
    elif Player.building:
        screen.fill((0, 0, 0))
        Building_interiors.render(screen,Player.building, HITBOXES_SHOWING)
    else:
        Game_loop.run(screen, background_surface, HITBOXES_SHOWING, PATHFINDING_SHOWING)

    # -----update screen------
    clock.tick(FPS_CAP)
    pygame.display.flip()
