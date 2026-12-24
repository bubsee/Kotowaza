import pygame
from settings import *

def take_row(row:int,file:str,pixel_file_dimensions:tuple):
    frame_height, frame_width = pixel_file_dimensions[1] // 4, pixel_file_dimensions[0] // 4
    if file == 'walking':
        file_name = 'player_walk.png'
    elif file == 'idle':
        file_name = 'player_idle.png'
    sprite_sheet = pygame.image.load(f'img/sprites/{file_name}')

    array = []
    x = float(0.0)
    y = float(row * frame_height)

    for i in range(4):
        frame = sprite_sheet.subsurface(x,y,frame_width,frame_height)
        frame = pygame.transform.scale(frame, (SPRITE_WIDTH, SPRITE_HEIGHT))
        array.append(frame)
        x += frame_width
    return array

#------------------VARIABLES------------------------
SPRITE_WIDTH, SPRITE_HEIGHT = (27,48)

#-----------------DEFINITIONS--------------------------
down_run = take_row(0,'walking',(311,601))
up_run = take_row(1,'walking',(311,601))
left_run = take_row(2,'walking',(311,601))
right_run = take_row(3,'walking',(311,601))

down_idle = take_row(0,'idle',(316,643))
up_idle = take_row(1,'idle',(316,643))
left_idle = take_row(2,'idle',(316,643))
right_idle = take_row(3,'idle',(316,643))