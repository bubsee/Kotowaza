import random
from math import hypot

import pygame
import list_of_hitboxes
import sprites
import entries
from settings import *
import pathfinding

ROUTE_RETRY_FRAMES = max(1, FPS_CAP // 4)

villagers = []
NPCs = []
when_blocked_phrases = [
    'Hey!',
    'Excuse me.',
    'Mind if I pass?',
    'Coming through!',
    'Oops, nearly bumped into you.',
    'A little room, please?',
    'Oi!',
    'Do you mind?',
    'Pardon me, just passing through.',
    'Could I squeeze past?',
    'I’m walking here!',
    'Too busy to chat right now…'
]

class Villager:
    def __init__(self, start_building: str, idle_spritesheet, walking_spritesheet, dimensions: tuple, name='Unnamed_villager'):
        NPCs.append(self)
        #animation stuff
        self.direction = 'down'
        self.interacting = False
        self.frame = 0    #frame counter (moves slower than the overall counter and only goes 1-4)
        self.frame_counter = 0     #overall counter
        self.current_image = None
        self.name = name

        self.start_building = start_building
        self.x, self.y = entries.building_entries[start_building]
        self.hitbox = pathfinding.villager_hitbox((self.x, self.y))
        list_of_hitboxes.all_hitboxes.append(self.hitbox)

        self.end_point = None
        self.route = []
        self.arrived = False
        self.is_tapping_foot = True
        self.wait_timer = 0
        self.segment_start = (self.x, self.y)

        self.make_sheets()
        self.name = name
        villagers.append(self)

    def __repr__(self):
        return self.name

    def choose_destination(self):
        taken_spots = []
        villager_hitboxes = []
        for villager in villagers:
            if villager is self:
                continue
            villager_hitboxes.append(villager.hitbox)
            if villager.end_point is not None:
                taken_spots.append(villager.end_point[0])

        free_spots = []
        for spot in stop_spots:
            if spot != self.end_point and spot[0] not in taken_spots:
                free_spots.append(spot)
        random.shuffle(free_spots)

        position = (self.x, self.y)
        start_node = None
        if self.arrived:
            start_node = self.end_point[3]

        # Try each free spot until we find a clear route.
        for spot in free_spots:
            end_position = spot[0]
            end_node = spot[3]
            route = pathfinding.find_route(
                position, end_position, start_node, end_node, villager_hitboxes
            )
            if route is None:
                continue

            self.end_point = spot
            self.route = route
            self.arrived = False
            self.segment_start = position

            # Save each stretch of road before this villager starts walking.
            previous_point = position
            for next_point in route:
                pathfinding.taken_edges.append((previous_point, next_point))
                previous_point = next_point
            return True

        return False

    def move_toward(self, target, sprite_hitbox):
        x_difference = target[0] - self.x
        y_difference = target[1] - self.y
        distance = hypot(x_difference, y_difference)
        if distance <= VILLAGER_SPEED:
            next_position = target
        else:
            step = VILLAGER_SPEED / distance
            next_x = self.x + x_difference * step
            next_y = self.y + y_difference * step
            next_position = (next_x, next_y)

        # Check the space between here and the next step.
        next_hitbox = pathfinding.villager_hitbox(next_position)
        step_hitbox = self.hitbox.union(next_hitbox)
        if step_hitbox.colliderect(sprite_hitbox):
            return False

        for villager in villagers:
            if villager is not self and step_hitbox.colliderect(villager.hitbox):
                return False

        if abs(x_difference) > abs(y_difference):
            if x_difference > 0:
                self.direction = 'right'
            else:
                self.direction = 'left'
        else:
            if y_difference > 0:
                self.direction = 'down'
            else:
                self.direction = 'up'

        self.x, self.y = next_position
        self.hitbox.topleft = next_hitbox.topleft

        if next_position == target:
            finished_edge = (self.segment_start, target)
            pathfinding.taken_edges.remove(finished_edge)
            self.route.pop(0)
            self.segment_start = target
        return True

    def update_movement(self, sprite_hitbox):
        if not self.interacting:
            self.is_tapping_foot = True
            if self.wait_timer:
                self.wait_timer -= 1
                return

            if not self.route:
                found_route = self.choose_destination()
                if not found_route:
                    self.wait_timer = ROUTE_RETRY_FRAMES
                    return

            if self.route:
                next_point = self.route[0]
                if self.move_toward(next_point, sprite_hitbox):
                    self.is_tapping_foot = False

            if not self.route:
                self.arrived = True
                self.is_tapping_foot = True
                self.wait_timer = VILLAGER_WAIT_LENGTH
                self.direction = self.end_point[1]

    def walk_to_destination(self, screen, notebook_open, sprite_hitbox):
        if notebook_open:
            return

        self.update_movement(sprite_hitbox)
        self.frame_counter = (self.frame_counter + 1) % (10 * 4)
        if self.frame_counter % 10 == 0:
            self.frame = (self.frame + 1) % 4

        self.choose_image()
        screen.blit(self.current_image, (self.x - 13, self.y - 30))

    def choose_image(self):
        if self.direction == 'down':
            idle_frames = self.down_idle
            walking_frames = self.down_run
        elif self.direction == 'up':
            idle_frames = self.up_idle
            walking_frames = self.up_run
        elif self.direction == 'left':
            idle_frames = self.left_idle
            walking_frames = self.left_run
        elif self.direction == 'right':
            idle_frames = self.right_idle
            walking_frames = self.right_run

        if self.is_tapping_foot:
            self.current_image = idle_frames[self.frame]
        else:
            self.current_image = walking_frames[self.frame]

    def make_sheets(self):
        self.down_run = sprites.take_row(0,f'{self.name}_walk', (311, 601))
        self.up_run = sprites.take_row(1,f'{self.name}_walk', (311, 601))
        self.left_run = sprites.take_row(2,f'{self.name}_walk', (311, 601))
        self.right_run = sprites.take_row(3,f'{self.name}_walk', (311, 601))

        self.down_idle = sprites.take_row(0, f'{self.name}_idle', (316, 643))
        self.up_idle = sprites.take_row(1, f'{self.name}_idle', (316, 643))
        self.left_idle = sprites.take_row(2, f'{self.name}_idle', (316, 643))
        self.right_idle = sprites.take_row(3, f'{self.name}_idle', (316, 643))

    def close_by(self, sprite_coords:tuple)->bool:   #checks if the player is near a villager
        if (self.x > sprite_coords[0] - 30 and self.x <sprite_coords[0] + 60) and (self.y > sprite_coords[1] - 30 and self.y < sprite_coords[1] + 60):
            return True
        return False

    def turn_to_face(self, player_x, player_y):  #called when a conversation is initiated   NEEDS FIXING
        self.interacting = True
        if player_x > (self.x):
            self.direction = 'right'
            return 'left'
        elif player_x < (self.x):
            self.direction = 'left'
            return 'right'


stop_spots = [   #(coords,direction to face, label, linking node)
    ((335.5, 372), 'up', 'bridge', '6'),
    ((116.5, 337), 'down', 'gate', '3'),
    ((890.5, 313), 'down', 'bell tower', 'L'),
    ((287.5, 613), 'up', 'fish box', '7'),
    ((383.5, 619), 'up', 'fish shop', '4'),
    ((443.5, 626), 'up', 'main shop', '5'),
    ((119.5, 610), 'left', 'bottom corner', 'F'),
    ((1208.5, 487), 'down', 'dojo', 'M'),
    ((638.5, 653), 'right', 'tree', 'O'),
]


def show_positions(screen, frame):
    for item in stop_spots:
        if item[1] == 'up':
            current_image = sprites.take_row(1,'player_idle',(316,643))[0]
        elif item[1] == 'down':
            current_image = sprites.take_row(0,'player_idle',(316,643))[0]
        elif item[1] == 'left':
            current_image = sprites.take_row(2,'player_idle',(316,643))[0]
        else: #item[1] == 'right':
            current_image = sprites.take_row(3,'player_idle',(316,643))[0]
            
        screen.blit(current_image, (item[0][0], item[0][1]))

def update(screen, notebook_open, sprite_hitbox):
    for character in villagers:
        character.walk_to_destination(screen, notebook_open, sprite_hitbox)


#villager instantiations  (needs tidying up)
Arthur = Villager('bell tower', 'sprite_idle_sheet','sprite_walking_sheet', (27,48), name='Arthur')
Dean = Villager('dojo', 'sprite_idle_sheet', 'sprite_walking_sheet', (27, 48))
James = Villager('tall palace', 'sprite_idle_sheet', 'sprite_walking_sheet', (27, 48), name='James')
Rowan = Villager('tall house', 'sprite_idle_sheet','sprite_walking_sheet', (27,48))
Villagerno5 = Villager('food shop', 'sprite_idle_sheet','sprite_walking_sheet', (27,48))
Villagerno6 = Villager('shop', 'sprite_idle_sheet','sprite_walking_sheet', (27,48))
Lemonie = Villager('big house', 'sprite_idle_sheet','sprite_walking_sheet', (27,48))
Olex = Villager('square house', 'sprite_idle_sheet','sprite_walking_sheet', (27,48))