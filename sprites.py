import pygame
from settings import *

def take_row(row:int,file:str,pixel_file_dimensions:tuple):   #cuts the sheet into a row, which isolates one direction of movement
    frame_height, frame_width = pixel_file_dimensions[1] // 4, pixel_file_dimensions[0] // 4
    sprite_sheet = pygame.image.load(f'img/sprites/{file}.png')

    array = []
    x = float(0.0)
    y = float(row * frame_height)

    for i in range(4):
        frame = sprite_sheet.subsurface(x,y,frame_width,frame_height)
        frame = pygame.transform.scale(frame, (SPRITE_WIDTH, SPRITE_HEIGHT))
        array.append(frame)
        x += frame_width
    return array