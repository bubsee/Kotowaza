import pygame
import building_maps
import map
import hitboxes
import NPCs
import village_objects
import labels
import entries
import player
import route_mapping
from settings import *

frame = 0
frame_counter = 0

interactable_villager = None

def run(screen, background_surface, hitboxes_showing, pathfinding_showing):
    global frame, frame_counter, interactable_villager

    keys = pygame.key.get_pressed()
    sprite_hitbox = player.move(keys, hitboxes.movement_allowed)


    #villager interact
    if keys[pygame.K_f] and interactable_villager:
        print(f'interacted with {interactable_villager}')

        player.direction = interactable_villager.turn_to_face(player.player_x, player.player_y)
        print(player.direction)
        print(interactable_villager.direction)

    map.display_floor(background_surface)


    '''for tile in NPCs.Arthur.route:
        pygame.draw.circle(screen, (255, 0, 0), tile, 5)'''  # debug route being followed by Villager: Arthur

    village_objects.show_everything_under_sprite(background_surface)

    player.draw(background_surface, frame)

    #print(f'{Player.player_x+13.5},{Player.player_y+40}')  # debugging player coords
    #print(entries.check_entry(Player.player_x, Player.player_y))  # debugging entries of buildings
    #NPCs.show_positions(background_surface,frame)   #debugging villager Player.idling positions
    #print(NPCs.Arthur.end_point)     #debug NPCs endpoint
    #print(NPCs.Arthur.route)

    NPCs.update(background_surface, False, sprite_hitbox)
    interactable_villager = None


    #details to go OVER the sprite
    village_objects.show_everything_over_sprite(background_surface)


    screen.blit(background_surface, (0, 0))

    #frame (for animations) incrementation
    frame_counter += 1

    if frame_counter >= FRAME_DELAY:
        frame += 1
        frame_counter = 0

        frame = frame % 4



    building = entries.check_entry(player.player_x, player.player_y)
    if building and hasattr(building_maps, building):
        if keys[pygame.K_e]:
            player.building = building
            if building == 'Home':
                player.player_x, player.player_y = HOME_X, HOME_Y
                player.direction = HOME_INITIAL_DIRECTION
                player.idling = True
        labels.Label(screen, (player.player_x + 30, player.player_y + 40), f'[E] Enter {building}')

    #pygame.draw.circle(screen, (0, 0, 0), (Player.player_x+13.5, Player.player_y+40), 6, 6)

    ''''#shadow
    pygame.draw.ellipse(screen, (0, 0, 0), (Player.player_x + 13.5 - 10, Player.player_y + 40 - 2.5, 20, 5))'''

    if pathfinding_showing:
        route_mapping.display_nodes(screen)
        #print(NPCs.Arthur.route)
        route_mapping.display_route(screen, NPCs.Arthur.route, (NPCs.Arthur.x, NPCs.Arthur.y))

    #hitboxes
    if hitboxes_showing:
        hitboxes.draw(screen)
        pygame.draw.rect(screen, (255, 0, 0), sprite_hitbox, 2)

    for villager in NPCs.NPCs:
        if villager.close_by((player.player_x, player.player_y)):
            interactable_villager = villager
            labels.Label(screen, (villager.x, villager.y), '[F] interact')
    NPCs.update_villager_hitboxes(screen)
