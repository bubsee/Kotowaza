import pygame
from Settings import *

def load(directory:str, dimensions):
    name = pygame.image.load(directory)
    name = pygame.transform.scale(name, (dimensions[0], dimensions[1]))
    return name

def create(directory: str, dimensions:tuple):
    thing = pygame.image.load(f'img/{directory}.png')
    thing = pygame.transform.scale(thing, dimensions)
    return thing


#tiles
grass_sheet = pygame.image.load('img/tiles/grass.png')
grass1_tile = grass_sheet.subsurface((0, 60, TILE_WIDTH, TILE_WIDTH))
grass1_tile = pygame.transform.scale(grass1_tile, (TILE_WIDTH,TILE_WIDTH))
grass2_tile = grass_sheet.subsurface((0, 0, TILE_WIDTH, TILE_WIDTH))
grass2_tile = pygame.transform.scale(grass2_tile, (TILE_WIDTH,TILE_WIDTH))
lake_tile = pygame.image.load('img/tiles/lake.png')
lake_tile = pygame.transform.scale(lake_tile, (TILE_WIDTH,TILE_WIDTH))
path_tile = pygame.image.load('img/tiles/cobble.png')
path_tile = pygame.transform.scale(path_tile, (TILE_WIDTH, TILE_WIDTH))
house_floor_tile = load('img/tiles/tatami_floor.png', (75,75))

#---------------------------------BUILDINGS-------------------------------------
big_house = create('buildings/big_house',(200,180))
main_palace = create('buildings/big_grey_palace',(300,300))
food_shop = create('buildings/food_shop',(80,80))
shop = create('buildings/shop',(80,95))
tall_palace = create('buildings/tall_blue_palace',(180,240))
tall_building = create('buildings/tall_building',(70,160))
wide_house = create('buildings/wide_house', (100,100))
tall_house = create('buildings/tall_house', (70,120))
regular_house = create('buildings/regular_house', (90,100))
dojo = create('buildings/dojo',(150,105))

#---------------------------------DETAILS---------------------------------------
sakura = create('details/sakura', (40,50))
big_sakura = create('details/sakura', (60,70))
tree = create('details/small_tree',(20,40))
statue = create('details/statue',(20,36))
pond = create('details/pond',(70,70))
gate = create('details/gate',(130,80))
fish_box = create('details/fish_box',(65,30))
bottom_bridge_railing = create('details/bottom_bridge_railing',(100,35))
top_bridge_railing = create('details/top_bridge_railing',(100,35))
bridge_floor = create('tiles/bridge_tile',(33,50))
side_hedge = create('details/sideways_hedge',(40,23))
up_hedge = create('details/up_hedge',(23,40))
single_hedge = create('details/single_hedge',(23,23))
big_tree = create('details/tree',(100,90))
big_tree_bottom_half = big_tree.subsurface(0,45,100,45)
big_tree_top_half = big_tree.subsurface(0,0,100,45)
lake_right_edge = create('details/lake_edge',(4,40))
lake_left_edge = pygame.transform.flip(lake_right_edge, True, False)
lake_top_edge = create('details/lake_top_edge',(40,4))
lake_bottom_edge = pygame.transform.flip(lake_top_edge, False, True)
lake_short_bottom_edge = pygame.transform.scale(lake_bottom_edge, (27,4))
lake_short_top_edge = pygame.transform.scale(lake_top_edge, (27,4))
left_flag = create('details/flag',(20,60))
right_flag = pygame.transform.flip(left_flag, True, False)
lantern_fronts =  create('details/lantern_side', (20,110))
lantern_back =  lantern_fronts.subsurface(0,0,20,55)
lantern_front =  lantern_fronts.subsurface(0,55,20,55)
lantern_left =  create('details/lantern_front', (35,55))
lantern_right =  pygame.transform.flip(lantern_left, True,False)
lantern_right_left_half = lantern_right.subsurface(35/2,0,35/2,55)
lantern_right_right_half = lantern_right.subsurface(0,0,35/2,55)

#--------------icons-----------------
icon = pygame.image.load('img/icons/red_fan.png')
#fast_forward = pygame.image.load('img/icons/fast_forward.png')
notebook_sheet = pygame.image.load('img/icons/notebook_sheet.png')

#--------------home decor-----------------------
home_back_wall = create('decor/home_back_wall',(485,150))
home_open_shoji_frame_1 = create('decor/home_open_shoji_frame_1',(200,150))
home_open_shoji_frame_2 = create('decor/home_open_shoji_frame_2',(200,150))
home_open_shoji_frame_3 = create('decor/home_open_shoji_frame_3',(200,150))
home_open_shoji_frame_4 = create('decor/home_open_shoji_frame_4',(200,150))
home_open_shoji_frame_5 = create('decor/home_open_shoji_frame_5',(200,150))
home_plant_vase = create('decor/home_vase_pedestal',(40,80))
#home_bonsai = create('decor/home_bonsai',(65,65))
home_rug = create('decor/home_rug',(200,125))