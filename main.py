#-----libraries------
import pygame
import sys
import objects
import menu
import player
import kotowaza_intro
import interiors
import game_loop
import controls
from settings import *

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
    controls.run_controls(screen)

    # -----gameloop picker------
    if RUN_INTRO:
        kotowaza_intro.run()
        screen = pygame.display.get_surface()
        RUN_INTRO = False
    elif notebook_open:
        player.idling = True
        menu.run_notebook_screen(screen, notebook_open, screenshot)
    elif player.building:
        screen.fill((0, 0, 0))
        interiors.render(screen, player.building, HITBOXES_SHOWING)
    else:
        game_loop.run(screen, background_surface, HITBOXES_SHOWING, PATHFINDING_SHOWING)

    # -----update screen------
    clock.tick(FPS_CAP)
    pygame.display.flip()