import pygame

def coordinate_to_matrix(x,y):
    row = y//25
    column = x//25
    return (row,column)

#format: [coords: tuple, mapping connections: tuple
nodes = {
    'A': [(1040, 187), ('X', '1')],
    'B': [(137.5, 415), ('F', '3', 'Q')],
    'C': [(610, 470), ('H','Q','P')],
    'D': [(899.5, 415), ('W', 'E','V')],
    'E': [(1040, 415), ('X', 'D', 'I', 'Z')],
    'F': [(137.5, 580), ('B', 'G')],
    'G': [(188.5, 640), ('F', '4')],
    'H': [(610, 640), ('C', '5', 'O')],
    'I': [(1040, 500), ('E','2')],
    #'J': [(851,640),('O')],    #one near my house
    'K': [(623.5,310),('S', 'T')],
    'L': [(899.5,305),('W')],
    'M': [(1175.5,500),('2')],
    'N': [(137.5,259),('3')],
    'O': [(640,640),('P','H')],
    'P': [(640,470),('O','C','V')],
    'Q': [(550,415), ('B','C','R')],
    'R': [(550,385),('Q', 'S', '6')],
    'S': [(610,330),('R', 'T', 'K')],
    'T': [(640,330),('S','U', 'K')],
    'U': [(700,385),('T','W','V')],
    'V': [(700,415),('U','P', 'D')],
    'W': [(899.5, 385),('D','L', 'U','X')],
    'X': [(1040,385),('E','Y', 'A','W')],
    'Y': [(1085,385), ('X', 'Z', '1')],
    'Z': [(1085,415), ('Y','E', '2')],
    '1': [(1085, 187), ('Y', 'A')],
    '2': [(1085, 500), ('I', 'Z', 'M')],
    '3': [(137.5, 385), ('N', 'B', '6')],
    '4': [(383.5, 640), ('7','5')],
    '5': [(443.5,640), ('4','H')],
    '6': [(335.5, 385), ('3', 'R')],
    '7': [(287.5,640), ('4','G')]
}


# Each edge holds the start and end coordinates of a stretch of road.
taken_edges = []


def villager_hitbox(point):
    x, y = point
    return pygame.Rect(x - 10, y, 20, 12)


def segment_bounds(start, end):
    start_hitbox = villager_hitbox(start)
    end_hitbox = villager_hitbox(end)
    return start_hitbox.union(end_hitbox)


def segment_is_clear(start, end, blocked_hitboxes):
    if start == end:
        return True

    road_hitbox = segment_bounds(start, end)
    for hitbox in blocked_hitboxes:
        if road_hitbox.colliderect(hitbox):
            return False
    return True


def display_nodes(screen):
    for node in nodes:
        pygame.draw.circle(screen, (50, 0, 0), nodes[node][0], 12, 12)
        for item in nodes[node][1]:
            edge(screen,node,item)

        font = pygame.font.SysFont(None, 24)
        text = font.render(node, True, (255, 255, 255))
        coords = (nodes[node][0][0] - 5, nodes[node][0][1] - 7)
        screen.blit(text, coords)


def edge(screen,node_1,node_2):
    pygame.draw.line(screen, (50, 0, 0), nodes[node_1][0], nodes[node_2][0], width=3)



def squared_distance(start, end):
    x_difference = end[0] - start[0]
    y_difference = end[1] - start[1]
    return x_difference ** 2 + y_difference ** 2


def nearest_node(point):
    closest_node = None
    closest_distance = float('inf')
    for node in nodes:
        node_position = nodes[node][0]
        distance = squared_distance(point, node_position)
        if distance < closest_distance:
            closest_distance = distance
            closest_node = node
    return closest_node


def find_route(start: tuple, end: tuple, start_node=None, end_node=None, blockers=()):
    if not start_node:
        start_node = nearest_node(start)
    if not end_node:
        end_node = nearest_node(end)
    first_waypoint = nodes[start_node][0]
    last_waypoint = nodes[end_node][0]

    # Check both villagers standing in the way and roads they have claimed.
    blocked_hitboxes = list(blockers)
    for edge_start, edge_end in taken_edges:
        blocked_hitboxes.append(segment_bounds(edge_start, edge_end))

    if not segment_is_clear(start, first_waypoint, blocked_hitboxes):
        return None
    if not segment_is_clear(last_waypoint, end, blocked_hitboxes):
        return None

    came_from = {}
    open_nodes = [start_node]
    g_score = {start_node: 0}
    visited = []

    while open_nodes:
        # Pick the next node using distance so far plus distance to the end.
        smallest_score = float('inf')
        for node in open_nodes:
            node_position = nodes[node][0]
            distance_to_end = squared_distance(node_position, last_waypoint) ** 0.5
            f_score = g_score[node] + distance_to_end
            if f_score < smallest_score:
                smallest_score = f_score
                current_node = node

        if current_node == end_node:
            route = [end_node]
            while route[-1] in came_from:
                route.append(came_from[route[-1]])
            route.reverse()

            waypoints = []
            for node in route:
                waypoints.append(nodes[node][0])

            # Walk all the way to the stop after reaching its road waypoint.
            if last_waypoint != end:
                waypoints.append(end)
            if first_waypoint == start:
                waypoints.pop(0)
            return waypoints

        open_nodes.remove(current_node)
        visited.append(current_node)

        current_position = nodes[current_node][0]
        for neighbour in nodes[current_node][1]:
            if neighbour in visited:
                continue

            neighbour_position = nodes[neighbour][0]
            if not segment_is_clear(current_position, neighbour_position, blocked_hitboxes):
                continue

            road_length = squared_distance(current_position, neighbour_position) ** 0.5
            new_score = g_score[current_node] + road_length
            if neighbour not in g_score or new_score < g_score[neighbour]:
                came_from[neighbour] = current_node
                g_score[neighbour] = new_score
                if neighbour not in open_nodes:
                    open_nodes.append(neighbour)

    return None


def display_route(screen,route:list, NPC_coords:tuple):
    for i in range(len(route)):
        pygame.draw.circle(screen, (255, 0, 0), route[i], 12, 12)
        if i < len(route)-1:
            pygame.draw.line(screen, (255, 0, 0), route[i], route[i+1], width=3)
    if route:
        pygame.draw.line(screen, (255, 0, 0), route[0],NPC_coords, width=3)

    font = pygame.font.SysFont(None, 24)
    for node in nodes:
        text = font.render(node, True, (255, 255, 255))
        coords = (nodes[node][0][0] - 5, nodes[node][0][1] - 7)
        screen.blit(text, coords)
