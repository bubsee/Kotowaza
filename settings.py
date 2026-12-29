RUN_INTRO = False
STARTER_BUILDING = None
INITIAL_ENTRY = bool(STARTER_BUILDING)

# Display Settings
SCREEN_WIDTH = 1250
SCREEN_HEIGHT = 700
FPS_CAP = 60

#DEBUG TOGGLES
PATHFINDING_SHOWING = False
HITBOXES_SHOWING = False

# World / Tile Settings
TILE_WIDTH = 25
TILE_ZOOM = 25

#Initial Player Positions
MAIN_GAME_X, MAIN_GAME_Y = 838 ,585

#Initial Player Directions
MAIN_INITIAL_DIRECTION = 'down'
HOME_INITIAL_DIRECTION = 'up'

# Player Settings
n=2   #speed modifier (player and villagers)
PLAYER_SPEED = 1.5*n
SPRITE_WIDTH = 27
SPRITE_HEIGHT = 48
FRAME_DELAY = 6

# NPC Settings
VILLAGER_SPEED = 1*n
VILLAGER_WAIT_LENGTH = 300/n

# UI Settings
NOTEBOOK_SIZE = (600, 600)
NOTEBOOK_OPEN = False
ZOOM_FACTOR = 2