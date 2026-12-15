from functools import lru_cache

import pygame

import entries
import map as village_map
from settings import TILE_WIDTH


SIZE = (440, 254)
FRAME = pygame.Rect(0, 0, 436, 250)
LIST = pygame.Rect(17, 59, 124, 153)
DETAIL = pygame.Rect(149, 59, 269, 153)
CLOSE = pygame.Rect(353, 222, 65, 16)

TABS = ("Sayings", "Village", "People")
SECTION_LABELS = ("Collected sayings", "Places", "Villagers")
TAB_RECTS = tuple(pygame.Rect(161 + index * 86, 16, 82, 24) for index in range(len(TABS)))
ROW_RECTS = tuple(pygame.Rect(23, 82 + index * 34, 112, 29) for index in range(3))
TAB_ICONS = (
    ("01111100", "01000110", "01000010", "01011010", "01000010", "01011010", "01000010", "01111110"),
    ("00000000", "01101110", "11011011", "10010001", "10110101", "10010001", "11101111", "00000000"),
    ("00000000", "00110110", "00110110", "00000000", "01111111", "11011101", "11011101", "00000000"),
)

SAYINGS = (
    ("Fall seven times", "七転び八起き", "Nanakorobi yaoki", "Fall seven times, get up eight.",
     "Getting back up matters more than how often you fall."),
    ("Even monkeys fall", "猿も木から落ちる", "Saru mo ki kara ochiru", "Even monkeys fall from trees.",
     "Everyone makes mistakes, even at things they know well."),
    ("A frog in a well", "井の中の蛙大海を知らず", "I no naka no kawazu taikai o shirazu",
     "A frog in a well knows nothing of the ocean.",
     "The world is bigger than what you can see from one place."),
)
PLACES = (("Home", "Home"), ("The dojo", "dojo"), ("Bell tower", "bell tower"))
PEOPLE = (
    ("Arthur", "Bell tower", "Arthur likes to hear the village before it wakes.", "#576158", "#b9ccc3"),
    ("Dean", "Dojo", "Dean tries to remember one good thing from every lesson.", "#81584b", "#e9bca0"),
    ("Rowan", "Tall house", "Rowan keeps sketches of the lanes around the village.", "#554360", "#d2bfd1"),
)
ROWS = (SAYINGS, PLACES, PEOPLE)

INK = "#412c23"
MUTED = "#76553e"
CEDAR = "#9f6241"
GOLD = "#e1b274"
PAPER = "#efd5a3"
LIGHT = "#faebca"
RULE = "#c59665"
INDIGO = "#3f505d"
INDIGO_LIGHT = "#617581"

active_tab = 0
selected_rows = [0] * len(TABS)
pressed = None


def reset_pointer():
    global pressed
    pressed = None


def _panel_bounds(screen_size):
    width, height = screen_size
    scale = min(max(1, width - 24) / SIZE[0], max(1, height - 24) / SIZE[1], 3)
    # Prefer whole-pixel scaling when the window has room for the original design.
    if scale >= 2:
        scale = int(scale)
    bounds = pygame.Rect(0, 0, max(1, round(SIZE[0] * scale)), max(1, round(SIZE[1] * scale)))
    bounds.center = (width // 2, height // 2)
    return bounds


def _target_at(position, bounds):
    if not bounds.collidepoint(position):
        return None
    x = (position[0] - bounds.x) * SIZE[0] // bounds.width
    y = (position[1] - bounds.y) * SIZE[1] // bounds.height
    for index, rect in enumerate(TAB_RECTS):
        if rect.collidepoint(x, y):
            return ("tab", index)
    for index, rect in enumerate(ROW_RECTS):
        if rect.collidepoint(x, y):
            return ("row", index)
    if CLOSE.collidepoint(x, y):
        return ("close", 0)
    return None


def handle_event(event, screen_size):
    """Return True when a click activates the Close button."""
    global active_tab, pressed
    if event.type == pygame.KEYDOWN:
        if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
            step = 1 if event.key == pygame.K_RIGHT else -1
            active_tab = (active_tab + step) % len(TABS)
            reset_pointer()
        elif event.key in (pygame.K_UP, pygame.K_DOWN):
            step = 1 if event.key == pygame.K_DOWN else -1
            selected_rows[active_tab] = (selected_rows[active_tab] + step) % len(ROWS[active_tab])
            reset_pointer()

    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
        pressed = _target_at(event.pos, _panel_bounds(screen_size))
    elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
        target = _target_at(event.pos, _panel_bounds(screen_size))
        clicked = target if target == pressed else None
        reset_pointer()
        if clicked:
            kind, index = clicked
            if kind == "tab":
                active_tab = index
            elif kind == "row":
                selected_rows[active_tab] = index
            else:
                return True
    return False


@lru_cache(maxsize=None)
def _font(size, serif=False, bold=False):
    family = "georgia,dejavuserif" if serif else "verdana,dejavusans"
    return pygame.font.SysFont(family, size, bold=bold)


@lru_cache(maxsize=1)
def _japanese_font():
    path = pygame.font.match_font(
        "hiraginosans,hiraginosansgb,notosanscjkjp,meiryo,yugothic,msgothic"
    )
    return pygame.font.Font(path, 21) if path else None


def _text(surface, text, pos, color=INK, size=10, serif=False, bold=False):
    surface.blit(_font(size, serif, bold).render(text, True, color), pos)


def _paragraph(surface, text, pos, width, size=11, serif=False, color=INK):
    font = _font(size, serif)
    x, y = pos
    line = ""
    for word in text.split():
        next_line = f"{line} {word}".strip()
        if line and font.size(next_line)[0] > width:
            surface.blit(font.render(line, True, color), (x, y))
            y += font.get_linesize() + 1
            line = word
        else:
            line = next_line
    surface.blit(font.render(line, True, color), (x, y))


def _stepped_rect(surface, color, rect):
    pygame.draw.rect(surface, color, rect.inflate(-4, 0))
    pygame.draw.rect(surface, color, rect.inflate(0, -4))
    pygame.draw.rect(surface, color, rect.inflate(-2, -2))


def _icon(surface, index, pos, color):
    for y, row in enumerate(TAB_ICONS[index]):
        for x, pixel in enumerate(row):
            if pixel == "1":
                surface.set_at((pos[0] + x, pos[1] + y), color)


def _button(surface, rect, target, hover, selected=False):
    down = target == pressed and target == hover
    face = rect.move(0, 1) if down else rect
    _stepped_rect(surface, INK, rect.move(0, 1))
    if selected:
        fill = INDIGO_LIGHT if target == hover else INDIGO
    else:
        fill = "#f9e7c2" if target == hover else "#dfb47c"
    _stepped_rect(surface, fill, face.inflate(-2, -2))
    highlight = "#8b9ba0" if selected else "#ffe8ba"
    if not down:
        pygame.draw.line(surface, highlight, (face.x + 3, face.y + 1), (face.right - 4, face.y + 1))
    return face


def _draw_chrome(surface, hover):
    _stepped_rect(surface, (29, 17, 17, 175), FRAME.move(4, 4))
    _stepped_rect(surface, INK, FRAME)
    _stepped_rect(surface, CEDAR, FRAME.inflate(-4, -4))
    _stepped_rect(surface, GOLD, FRAME.inflate(-8, -8))
    _stepped_rect(surface, PAPER, FRAME.inflate(-12, -12))
    pygame.draw.rect(surface, "#f3deb4", (9, 9, 418, 41))
    pygame.draw.line(surface, CEDAR, (11, 50), (424, 50))
    _text(surface, "Notebook", (22, 16), size=20, serif=True, bold=True)

    for index, rect in enumerate(TAB_RECTS):
        selected = index == active_tab
        face = _button(surface, rect, ("tab", index), hover, selected)
        color = LIGHT if selected else INK
        _icon(surface, index, (face.x + 9, face.y + 8), color)
        _text(surface, TABS[index], (face.x + 22, face.y + 6), color, bold=True)

    pygame.draw.rect(surface, RULE, LIST, 1)
    pygame.draw.rect(surface, "#e8bf88", LIST.inflate(-2, -2))
    pygame.draw.rect(surface, RULE, DETAIL, 1)
    pygame.draw.rect(surface, LIGHT, DETAIL.inflate(-2, -2))
    _text(surface, SECTION_LABELS[active_tab], (24, 65), MUTED, 9, bold=True)

    for index, (rect, entry) in enumerate(zip(ROW_RECTS, ROWS[active_tab])):
        selected = index == selected_rows[active_tab]
        face = _button(surface, rect, ("row", index), hover, selected)
        color = LIGHT if selected else INK
        pygame.draw.rect(surface, GOLD if selected else CEDAR, (face.x + 7, face.y + 12, 4, 4))
        _text(surface, entry[0], (face.x + 15, face.y + 8), color, 9, bold=True)

    pygame.draw.line(surface, RULE, (17, 218), (417, 218))
    _text(surface, "Left / Right   Tabs", (19, 225), MUTED, 9)
    _text(surface, "Up / Down   Browse", (124, 225), MUTED, 9)
    face = _button(surface, CLOSE, ("close", 0), hover)
    _text(surface, "Tab  Close", (face.x + 8, face.y + 2), size=9, bold=True)


def _draw_saying(surface, row):
    _, japanese, reading, translation, meaning = SAYINGS[row]
    japanese_font = _japanese_font()
    if japanese_font and all(metric is not None for metric in japanese_font.metrics(japanese)):
        surface.blit(japanese_font.render(japanese, True, INK), (162, 74))
        _text(surface, reading, (163, 104), MUTED)
    else:
        _text(surface, reading, (163, 86), size=14, serif=True, bold=True)
    pygame.draw.line(surface, RULE, (162, 121), (405, 121))
    _paragraph(surface, translation, (162, 132), 244, size=15, serif=True)
    _paragraph(surface, meaning, (163, 177), 238, color=MUTED)


MAP_TILE = 4


@lru_cache(maxsize=1)
def _village_tiles():
    tiles = village_map.grid
    surface = pygame.Surface((len(tiles[0]) * MAP_TILE, len(tiles) * MAP_TILE))
    colors = ("#aeb184", "#f2d4a0", "#628f91")
    for row, line in enumerate(tiles):
        for col, tile in enumerate(line):
            pygame.draw.rect(surface, colors[tile], (col * MAP_TILE, row * MAP_TILE, MAP_TILE, MAP_TILE))
    return surface


def _draw_village(surface, row):
    village = _village_tiles()
    map_rect = village.get_rect(midtop=(DETAIL.centerx, 87))
    _text(surface, PLACES[row][0], (162, 66), size=14, serif=True, bold=True)
    pygame.draw.rect(surface, CEDAR, map_rect.inflate(6, 6))
    pygame.draw.rect(surface, "#f0c58c", map_rect.inflate(4, 4))
    surface.blit(village, map_rect)
    for index, (_, key) in enumerate(PLACES):
        x, y = entries.building_entries[key]
        pixel_x = map_rect.x + x * MAP_TILE // TILE_WIDTH
        pixel_y = map_rect.y + y * MAP_TILE // TILE_WIDTH
        marker = pygame.Rect(0, 0, 9 if index == row else 5, 9 if index == row else 5)
        marker.center = (pixel_x, pixel_y)
        pygame.draw.rect(surface, INK, marker)
        pygame.draw.rect(surface, "#ffebad" if index == row else CEDAR, marker.inflate(-2, -2))


def _draw_person(surface, row):
    name, place, note, dark, light = PEOPLE[row]
    pygame.draw.rect(surface, dark, (162, 75, 55, 55))
    pygame.draw.rect(surface, light, (164, 77, 51, 51))
    # A small silhouette marks the sample villager card.
    pygame.draw.rect(surface, dark, (181, 87, 17, 18))
    pygame.draw.rect(surface, dark, (176, 106, 27, 13))
    pygame.draw.rect(surface, dark, (173, 119, 33, 3))
    _text(surface, name, (230, 78), size=19, serif=True, bold=True)
    _text(surface, place, (231, 106), MUTED)
    pygame.draw.line(surface, RULE, (162, 142), (405, 142))
    _paragraph(surface, note, (162, 153), 237, color=MUTED)
    #_text(surface, "Sample villager note", (163, 190), MUTED, 9)


@lru_cache(maxsize=4)
def _shade(size):
    surface = pygame.Surface(size, pygame.SRCALPHA)
    surface.fill((25, 16, 18, 200))
    return surface


def run_notebook_screen(screen, book_open, screenshot):
    if not book_open:
        return
    screen_size = screen.get_size()
    if screenshot:
        background = screenshot
        if background.get_size() != screen_size:
            background = pygame.transform.scale(screenshot, screen_size)
        screen.blit(background, (0, 0))
    else:
        screen.fill(INK)
    screen.blit(_shade(screen_size), (0, 0))

    bounds = _panel_bounds(screen_size)
    hover = _target_at(pygame.mouse.get_pos(), bounds)
    panel = pygame.Surface(SIZE, pygame.SRCALPHA)
    _draw_chrome(panel, hover)
    draw_page = (_draw_saying, _draw_village, _draw_person)[active_tab]
    draw_page(panel, selected_rows[active_tab])
    screen.blit(pygame.transform.scale(panel, bounds.size), bounds)
