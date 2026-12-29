import building_maps
import objects
import pygame
import player
import interiors
import labels
import settings
i = 4

def reset_door_animation():
    global i
    i = 4

def render(screen, building, hitboxes_showing):
    global i
    chosen_map = getattr(building_maps, building)

    #-------------floor-------------
    for row_index, row in enumerate(chosen_map):
        for column_index, item in enumerate(row):
            if item == 1:
                x = column_index * 75 + 25   #needs to be slightly offset to be central
                y = row_index * 75
                screen.blit(objects.house_floor_tile,(x,y))

    #back wall
    screen.blit(objects.home_back_wall, (382, 80))
    # plant vase
    screen.blit(objects.home_plant_vase, (608, 150))
    #rug
    screen.blit(objects.home_rug, (525, 350))

    #player animation
    keys = pygame.key.get_pressed()
    player.move(keys, interiors.movement_allowed,1.5)
    player.draw(screen, (i // settings.FRAME_DELAY) % 4, 1.9)


    # ---------------decor-----------------
    # shoji door animation
    increment = 3        #how long in between animations (how quickly animation plays)
    wait = 20          #how long before animation starts

    if not settings.INITIAL_ENTRY:
        if i <= wait:
            shoji = getattr(objects, f"home_open_shoji_frame_{1}")
        elif i <= wait + 4*increment:
            x = (i - (wait-increment))//increment
            shoji = getattr(objects, f"home_open_shoji_frame_{x}")
        else:
            shoji = getattr(objects, f"home_open_shoji_frame_{5}")
            shoji.set_alpha(255 - 4*(i - (wait + 5 * increment)))       #range is (0,255)
        screen.blit(shoji, (526, 489))
        #screen.blit(objects.home_bonsai, (400,500))

    i = i + 1

    if interiors.exit_allowed() and i > 130:
        labels.Label(screen,(player.player_x+50,player.player_y+50),'[E] Exit')


    # hitboxes
    if hitboxes_showing:
        room_boxes = interiors.buildings[building]
        for wall in room_boxes["hitboxes"]:
            pygame.draw.rect(screen, (255, 0, 0), wall, 2)

        pygame.draw.rect(screen, (255, 0, 0), pygame.Rect(player.player_x - 1, player.player_y + 65, 50, 15), 2)     #hitboxes

        for action_box in room_boxes.get("action boxes", ()):
            pygame.draw.rect(screen, (0, 255, 0), action_box, 2)
