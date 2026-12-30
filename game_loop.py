import pygame
import map
import hitboxes
import NPCs
import village_objects
import labels
import interiors
import player
import pathfinding
import settings

frame = 0
frame_counter = 0
interacting = False
target_zoom = settings.ZOOM_FACTOR*2.5

interactable_villager = None

def map_to_screen(position, camera, screen):     #used to place labels correctly after zooms
    x, y = position
    scale_x = screen.get_width() / camera.width
    scale_y = screen.get_height() / camera.height
    screen_x = round((x - camera.x) * scale_x)
    screen_y = round((y - camera.y) * scale_y)
    return screen_x, screen_y

def run(screen, background_surface, hitboxes_showing, pathfinding_showing):
    global frame, frame_counter, interactable_villager, interacting, target_zoom

    settings.INITIAL_ENTRY = False
    keys = pygame.key.get_pressed()
    sprite_hitbox = player.move(keys, hitboxes.movement_allowed)


    #villager interact
    if keys[pygame.K_f] and interactable_villager:
        interacting = True

    if interacting:
        player.can_move = False
        player.direction = interactable_villager.turn_to_face(player.player_x,player.player_y)
        player.idling = True
        interactable_villager.idling = True

        # zoom in
        if settings.ZOOM_FACTOR < target_zoom:
            settings.ZOOM_FACTOR = settings.ZOOM_FACTOR + 0.1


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


    width, height = background_surface.get_size()

    zoom_camera = pygame.Rect(0, 0, width // settings.ZOOM_FACTOR, height // settings.ZOOM_FACTOR)
    zoom_camera.center = sprite_hitbox.center
    zoom_camera.clamp_ip(background_surface.get_rect())     #clamp_ip makes sure when the map hits the edge it doesnt move anymorer

    view = background_surface.subsurface(zoom_camera)
    zoomed_view = pygame.transform.scale(view, screen.get_size())
    screen.blit(zoomed_view, (0, 0))

    #frame (for animations) incrementation
    frame_counter += 1

    if frame_counter >= settings.FRAME_DELAY:
        frame += 1
        frame_counter = 0

        frame = frame % 4

    #pygame.draw.circle(screen, (0, 0, 0), (Player.player_x+13.5, Player.player_y+40), 6, 6)

    ''''#shadow
    pygame.draw.ellipse(screen, (0, 0, 0), (Player.player_x + 13.5 - 10, Player.player_y + 40 - 2.5, 20, 5))'''

    if pathfinding_showing:
        pathfinding.display_nodes(screen)
        #print(NPCs.Arthur.route)
        pathfinding.display_route(
            screen, NPCs.Arthur.route or [], (NPCs.Arthur.x, NPCs.Arthur.y)
        )

    #hitboxes
    if hitboxes_showing:
        hitboxes.draw(screen)
        pygame.draw.rect(screen, (255, 0, 0), sprite_hitbox, 2)

    for villager in NPCs.NPCs:
        if villager.close_by((player.player_x, player.player_y)):
            interactable_villager = villager
            label_position = map_to_screen((villager.x, villager.y), zoom_camera, screen)  #makes sure it looks good after zooms
            if not interacting:
                labels.Label(screen, label_position, '[F] interact')

    entrance = interiors.entrance_at(player.player_x, player.player_y)
    if entrance:
        entrance_position = (player.player_x + 30, player.player_y + 40)
        label_position = map_to_screen(entrance_position, zoom_camera, screen)
        labels.Label(screen, label_position, f'[E] Enter {entrance}')
