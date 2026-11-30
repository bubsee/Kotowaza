import pygame

import Building_interiors
import NPCs
import Player
import Settings
import Text_popups
import entries
import hitboxes
import map
import route_mapping
import village_objects


class Overworld:
    def __init__(self):
        self.background = pygame.Surface((Settings.SCREEN_WIDTH, Settings.SCREEN_HEIGHT))
        self.frame = 0
        self.frame_counter = 0
        self.interactable_villager = None
        self.show_hitboxes = Settings.HITBOXES_SHOWING
        self.show_pathfinding = Settings.PATHFINDING_SHOWING

    @staticmethod
    def player_hitbox():
        return pygame.Rect(Player.player_x + 1, Player.player_y + 34, Settings.SPRITE_WIDTH - 2, 8)

    def update(self, events):
        keys = pygame.key.get_pressed()
        self.move_player(keys)

        if keys[pygame.K_f] and self.interactable_villager:
            Player.direction = self.interactable_villager.turn_to_face(
                Player.player_x, Player.player_y
            )

        for event in events:
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_e:
                building = entries.check_entry(Player.player_x, Player.player_y)
                if Building_interiors.has_map(building):
                    Player.building = building
            elif event.key == pygame.K_h:
                self.show_hitboxes = not self.show_hitboxes
            elif event.key == pygame.K_n:
                self.show_pathfinding = not self.show_pathfinding

    def move_player(self, keys):
        x, y = Player.player_x, Player.player_y
        speed = Settings.PLAYER_SPEED

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            Player.direction = "left"
            x -= speed
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            Player.direction = "right"
            x += speed
        elif keys[pygame.K_UP] or keys[pygame.K_w]:
            Player.direction = "up"
            y -= speed
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            Player.direction = "down"
            y += speed
        else:
            Player.idling = True
            return

        if hitboxes.movement_allowed(self.player_hitbox(), x, y):
            Player.player_x, Player.player_y = x, y
            Player.idling = False

    def render(self, screen):
        sprite_hitbox = self.player_hitbox()
        map.display_floor(self.background)
        village_objects.show_everything_under_sprite(self.background)
        Player.draw(self.background, self.frame)
        NPCs.update(self.background, False, sprite_hitbox)
        village_objects.show_everything_over_sprite(self.background)

        screen.fill((0, 0, 0))
        screen.blit(self.background, (0, 0))

        building = entries.check_entry(Player.player_x, Player.player_y)
        if Building_interiors.has_map(building):
            Text_popups.Label(
                screen, (Player.player_x + 30, Player.player_y + 40), f"[E] Enter {building}"
            )

        if self.show_pathfinding:
            route_mapping.display_nodes(screen)
            route_mapping.display_route(screen, NPCs.Arthur.route, (NPCs.Arthur.x, NPCs.Arthur.y))

        if self.show_hitboxes:
            hitboxes.draw(screen)
            pygame.draw.rect(screen, (255, 0, 0), sprite_hitbox, 2)

        self.interactable_villager = None
        for villager in NPCs.NPCs:
            if villager.close_by((Player.player_x, Player.player_y)):
                self.interactable_villager = villager
                Text_popups.Label(screen, (villager.x, villager.y), "[F] interact")
        NPCs.update_villager_hitboxes(screen)

        self.frame_counter += 1
        if self.frame_counter >= Settings.FRAME_DELAY:
            self.frame = (self.frame + 1) % 4
            self.frame_counter = 0
