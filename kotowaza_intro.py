"""Kotowaza's lotus intro. Run with Python 3.10+ (standard library only). Made with AI"""

from __future__ import annotations

import argparse
from array import array
from contextlib import contextmanager
from dataclasses import dataclass
from functools import lru_cache
import math
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from typing import Callable, Iterable, Iterator, TextIO
import wave


WIDTH, HEIGHT = 128, 56
FPS = 30
DURATION = 7.6
WIND_START = 0.98
EROSION_END = 4.85
CENTER_X = (WIDTH - 1) / 2
RESOLUTION_SCALE = WIDTH / 112

JAPANESE_TITLE = "諺"
TITLE = "KOTOWAZA"
TITLE_CENTER_ROW = 23.0
TITLE_ROW = 35
MENU_START = 4.25
MENU_ROW = 43
MENU_OPTIONS = ("Continue", "Settings", "Quit")
PLUCK_TIME = 3.95

CAMERA_ELEVATION = math.radians(34)
CAMERA_SIN, CAMERA_COS = math.sin(CAMERA_ELEVATION), math.cos(CAMERA_ELEVATION)

RGB = tuple[int, int, int]
SHADES = ".:;i+oxO#%"
PETAL_COLORS = (
    # Deep shadow, saturated face, and illuminated edge for each row.
    ((56, 14, 61), (255, 64, 121), (255, 225, 194)),
    ((52, 17, 88), (234, 70, 197), (255, 212, 241)),
    ((44, 25, 101), (151, 111, 255), (233, 216, 255)),
)
CORAL_COLORS = ((77, 19, 48), (255, 119, 90), (255, 230, 176))
GOLD = (255, 217, 153)

# The Mincho-style kanji is sampled into ASCII for text-mode renderers.
TITLE_MASK = (
    '          +%-             =&%%##*:',
    '  :------#@@@&=.          =@@@@%.   :#*.',
    '  =++++++*++=++..:::::::::+@@@@&...+@@@@#-',
    '            -=  .******+++***##*#&%#***##*.',
    '..........:*@@@*:    =+++=-:.  =%@&%+:',
    '+*********#####%*.   .-+#%@@@&&@@@@%*=.',
    '           .             -%@@@@@@@&=',
    '          +@&=.     .-+%&@&#+--*&@@@* :',
    '  +******#@@@@%: ++**+=-.        -**-#@#-',
    '  .:::::::.. ... #@@&%***********+++%@@@@#.',
    '          :#+.   #@@@@-:::::::::=&%=.....:',
    '  =======*@@@@*. #@@@&        :*&@@@%=.',
    '  -=========-==. #@@@&     .=%@@@@&#*+-',
    '                 #@@@&  :=#@@@%*=::-',
    ' .%*=:....-%&*:  #@@@& =**+-:.   =&@&#=.',
    ' .@@@@%###&@@@@#.#@@@%        .+&@@@@@%*:',
    ' .@@@@+ . *@@@&: %@@@*      :*&@@@&#=.',
    ' .@@@@=   *@@@%  &@@@-   -*&@@&#+-. =*-',
    ' .@@@@+   *@@@% :@@@& -*#%#+-:    :#@@@&#=.',
    ' .@@@@=   *@@@% +@@@- ::.       :*@@@@@@#+-',
    ' .@@@@%*#*%@@@% %@@+          -*@@@@@%+.',
    ' .@@@@+...#@@@*=@@+        :+&@@@&%+:',
    ' .@@@@=   :=-.:@%-    .-+#&@@&#+-.',
    ' .&&%+.      .%+   :+*###*=:.',
)
ROMAN_CAPITALS = {
    "K": ("#   #", "#  # ", "###  ", "#  # ", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", " ### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  "),
    "W": ("#     #", "#     #", "#  #  #", " # # # ", "  # #  "),
    "A": (" ### ", "#   #", "#####", "#   #", "#   #"),
    "Z": ("#####", "   # ", "  #  ", " #   ", "#####"),
}
WORDMARK = tuple("  ".join(ROMAN_CAPITALS[letter][row] for letter in TITLE) for row in range(5))


@dataclass(frozen=True)
class Ink:
    x: int
    y: int
    char: str
    rgb: RGB
    opacity: float = 1.0


@dataclass(frozen=True)
class Vertex:
    x: float
    y: float
    depth: float
    light: float
    release: float


@dataclass(frozen=True)
class Pose:
    time: float
    spin: float
    scale: float
    x: float
    y: float
    gust: float
    flare: float


@dataclass(frozen=True)
class Petal:
    angle: float
    reach: float
    height: float
    width: float
    twist: float
    delay: float
    color_row: int
    ring: int


def ease(value: float) -> float:
    value = min(1.0, max(0.0, value))
    return value * value * (3.0 - 2.0 * value)


def bloom_light(time: float) -> float:
    return ease((time - 0.34) / 0.65) * (1 - ease((time - 1.13) / 1.40))


def pose_at(time: float) -> Pose:
    pullback = 1.0 - math.exp(-max(0.0, time) / 0.82)
    gust = ease((time - WIND_START) / 1.42)
    return Pose(
        time,
        0.13 + 0.87 * time + 0.13 * math.sin(1.45 * time),
        (2.52 - 0.72 * pullback) * RESOLUTION_SCALE,
        CENTER_X + (-1.8 * pullback + 1.9 * gust) * RESOLUTION_SCALE,
        (32.0 - 3.5 * pullback + 0.46 * math.sin(2.1 * time)) * RESOLUTION_SCALE,
        gust,
        bloom_light(time),
    )


def mix(a: RGB, b: RGB, portion: float) -> RGB:
    return (
        round(a[0] + (b[0] - a[0]) * portion),
        round(a[1] + (b[1] - a[1]) * portion),
        round(a[2] + (b[2] - a[2]) * portion),
    )


def petal_shade(colors: tuple[RGB, RGB, RGB], light: float) -> RGB:
    shadow, face, edge = colors
    if light < 0.56:
        return mix(shadow, face, light / 0.56)
    return mix(face, edge, (light - 0.56) / 0.44)


def make_petals() -> tuple[Petal, ...]:
    rng = random.Random(137)
    petals = []
    # Outer, middle, and inner rows open in succession.
    for row, (count, offset, reach, height, width, delay) in enumerate((
        (8, 0.10, 22.0, 11.1, 4.6, 0.00),
        (7, 0.52, 15.8, 16.0, 3.9, 0.06),
        (5, 0.22, 9.4, 18.6, 2.9, 0.12),
    )):
        for index in range(count):
            petals.append(Petal(
                index * math.tau / count + offset + rng.uniform(-0.10, 0.10),
                reach * rng.uniform(0.87, 1.10),
                height * rng.uniform(0.83, 1.12),
                width * rng.uniform(0.88, 1.13),
                rng.uniform(-0.18, 0.18),
                delay + rng.uniform(0.0, 0.19),
                3 if row == 0 and index % 3 == 0 else row,
                row,
            ))
    return tuple(petals)


PETALS = make_petals()


def release_time(petal: Petal, length: float, side: float) -> float:
    # A gust peels each petal from its tip and edges towards the centre.
    windward = 0.44 * (1 - math.cos(petal.angle + 1.60))
    torn_edge = 0.15 * math.sin(24 * length + 5 * side + 4 * petal.angle)
    return (WIND_START + 0.15 + windward + 0.28 * petal.ring
            + 1.54 * (1 - length) + 0.24 * (1 - abs(side)) + torn_edge)


def petal_vertex(
    petal: Petal, pose: Pose, length: float, side: float, release: float,
) -> Vertex:
    # The hinge opens first and the tip follows through with a softer stretch.
    unfurl = (pose.time - petal.delay - 0.18 * length) / (1.07 + 0.18 * petal.ring)
    opening = ease(unfurl)
    spring = 0.10 * ease((unfurl - 0.57) / 0.48) * math.exp(-2.8 * max(0.0, unfurl - 0.9))
    spring *= math.cos((unfurl - 0.95) * 6 + petal.angle)
    angle = petal.angle + pose.spin + 0.23 * opening * length ** 2
    angle += 0.085 * pose.gust * length ** 2 * math.sin(pose.time * 6.0 + petal.angle)

    profile = math.sin(math.pi * length) ** 0.74
    radial = 1.05 + (2.5 + (opening + spring) * (petal.reach - 2.5)) * length
    radial += (2.7 - opening * petal.height * 0.04) * profile
    tangent = side * profile * petal.width * (0.37 + 0.63 * opening)
    tangent += petal.twist * petal.reach * length ** 2 * opening

    open_height = petal.height * (0.42 * length + 0.66 * length ** 4)
    closed_height = (13.0 + petal.height * 0.24) * length
    height = closed_height + (open_height - closed_height) * opening
    height += profile * (0.45 + 2.75 * side ** 2) * (0.55 + 0.45 * opening)
    height += (2.3 * (spring * 4 + pose.gust * math.sin(4.0 * pose.time + petal.angle))
               * length ** 2)

    cosine, sine = math.cos(angle), math.sin(angle)
    x = radial * cosine - tangent * sine
    y = radial * sine + tangent * cosine
    rim = abs(side) ** 5
    vein = math.exp(-30 * (side - 0.08 * profile) ** 2) * profile
    folds = math.cos(17 * side + 3 * length) * profile
    light = (
        0.24 + 0.34 * length + 0.23 * rim
        + 0.16 * math.cos(angle + 1.9)
        + 0.085 * side * sine + 0.14 * vein + 0.044 * folds
        + pose.flare * (0.09 + 0.10 * vein + 0.05 * rim)
    )
    return Vertex(
        pose.x + pose.scale * x,
        pose.y + pose.scale * (CAMERA_SIN * y - CAMERA_COS * height) / 1.90,
        CAMERA_COS * y + CAMERA_SIN * height,
        light,
        release,
    )


def surface_opacity(time: float, release: float) -> float:
    if time <= release - 0.13:
        return 1.0
    return 1.0 - ease((time - release + 0.13) / 0.31)


def draw_rim(
    a: Vertex, b: Vertex, time: float, colors: tuple[RGB, ...],
    pixels: dict[tuple[int, int], tuple[float, Ink]],
) -> None:
    if time >= max(a.release, b.release) + 0.18:
        return
    dx, dy = b.x - a.x, b.y - a.y
    steps = max(1, math.ceil(3 * max(abs(dx), abs(dy))))
    if abs(dy) < 0.24 * abs(dx):
        char = "-"
    elif abs(dy) > 1.2 * abs(dx):
        char = "|"
    else:
        char = "\\" if dx * dy > 0 else "/"
    for step in range(steps + 1):
        portion = step / steps
        x, y = round(a.x + dx * portion), round(a.y + dy * portion)
        if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
            continue
        opacity = surface_opacity(time, a.release + (b.release - a.release) * portion)
        if opacity < 0.025:
            continue
        depth = a.depth + (b.depth - a.depth) * portion + 0.31
        light = a.light + (b.light - a.light) * portion
        tone = min(len(colors) - 1, round((0.24 + 0.78 * light) * (len(colors) - 1)))
        previous = pixels.get((x, y))
        if previous is None or previous[0] < depth:
            pixels[x, y] = depth, Ink(x, y, char, colors[tone], opacity)


def draw_triangle(
    a: Vertex, b: Vertex, c: Vertex, time: float, colors: tuple[RGB, ...],
    pixels: dict[tuple[int, int], tuple[float, Ink]],
) -> None:
    if time >= max(a.release, b.release, c.release) + 0.18:
        return
    denominator = (b.y - c.y) * (a.x - c.x) + (c.x - b.x) * (a.y - c.y)
    if abs(denominator) < 1e-8:
        return

    left = max(0, math.ceil(min(a.x, b.x, c.x)))
    right = min(WIDTH - 1, math.floor(max(a.x, b.x, c.x)))
    top = max(0, math.ceil(min(a.y, b.y, c.y)))
    bottom = min(HEIGHT - 1, math.floor(max(a.y, b.y, c.y)))
    inverse = 1.0 / denominator
    for y in range(top, bottom + 1):
        for x in range(left, right + 1):
            u = ((b.y - c.y) * (x - c.x) + (c.x - b.x) * (y - c.y)) * inverse
            v = ((c.y - a.y) * (x - c.x) + (a.x - c.x) * (y - c.y)) * inverse
            w = 1.0 - u - v
            if min(u, v, w) < -1e-8:
                continue
            depth = u * a.depth + v * b.depth + w * c.depth
            previous = pixels.get((x, y))
            if previous and previous[0] >= depth:
                continue
            opacity = surface_opacity(time, u * a.release + v * b.release + w * c.release)
            if opacity < 0.025:
                continue
            light = u * a.light + v * b.light + w * c.light
            tone = max(0, min(len(colors) - 1, round(light * (len(colors) - 1))))
            # An ordered dither puts texture between the ASCII shade steps.
            dither = ((0.12, 0.61), (0.86, 0.36))[y % 2][x % 2]
            shade = min(len(SHADES) - 1, max(0, int(light * (len(SHADES) - 1) + dither)))
            pixels[x, y] = depth, Ink(x, y, SHADES[shade], colors[tone], opacity)


PALETTES = tuple(
    tuple(petal_shade(colors, level / 63) for level in range(64))
    for colors in (*PETAL_COLORS, CORAL_COLORS)
)


def draw_stamens(
    pose: Pose, pixels: dict[tuple[int, int], tuple[float, Ink]],
) -> None:
    opacity = ease((pose.time - 0.74) / 0.60) * (1 - ease((pose.time - 2.92) / 1.20))
    if opacity <= 0:
        return
    for index in range(18):
        radial = 1.0 + 1.9 * math.sqrt(index / 17)
        angle = 2.399963 * index + pose.spin
        x = radial * math.cos(angle)
        y = radial * math.sin(angle)
        z = 9.9 + 0.8 * math.sin(index * 2.2)
        col = round(pose.x + pose.scale * x)
        row = round(pose.y + pose.scale * (CAMERA_SIN * y - CAMERA_COS * z) / 1.9)
        depth = CAMERA_COS * y + CAMERA_SIN * z
        previous = pixels.get((col, row))
        if previous is None or depth > previous[0]:
            color = mix((185, 93, 61), GOLD, 0.45 + 0.5 * abs(math.cos(index)))
            pixels[col, row] = depth, Ink(col, row, "*" if index % 3 == 0 else "+", color, opacity)


MESH = tuple(
    tuple(
        tuple((row / 17, col / 4 - 1, release_time(petal, row / 17, col / 4 - 1))
              for col in range(9))
        for row in range(18)
    )
    for petal in PETALS
)


def flower(elapsed: float) -> tuple[Ink, ...]:
    if elapsed >= EROSION_END:
        return ()
    pose = pose_at(elapsed)
    pixels: dict[tuple[int, int], tuple[float, Ink]] = {}
    rims = []
    for petal, samples in zip(PETALS, MESH):
        colors = PALETTES[petal.color_row]
        mesh = [
            [petal_vertex(petal, pose, length, side, release) for length, side, release in row]
            for row in samples
        ]
        for upper, lower in zip(mesh, mesh[1:]):
            rims.extend(((upper[0], lower[0], colors), (upper[-1], lower[-1], colors)))
            for col in range(8):
                draw_triangle(upper[col], lower[col], upper[col + 1], elapsed, colors, pixels)
                draw_triangle(upper[col + 1], lower[col], lower[col + 1], elapsed, colors, pixels)
    for a, b, colors in rims:
        draw_rim(a, b, elapsed, colors, pixels)
    draw_stamens(pose, pixels)
    return tuple(ink for _, ink in pixels.values())


@dataclass(frozen=True)
class Particle:
    x: float
    y: float
    release: float
    vx: float
    vy: float
    wind: float
    lift: float
    phase: float
    lifetime: float
    color: RGB
    char: str


@lru_cache(maxsize=1)
def particles() -> tuple[Particle, ...]:
    rng = random.Random(2026)
    dust = []
    for petal in PETALS:
        for index in range(64 - 10 * petal.ring):
            length = rng.uniform(0.82 if index % 4 == 0 else 0.08, 1.0)
            side = rng.uniform(-1, 1)
            release = release_time(petal, length, side)
            point = petal_vertex(petal, pose_at(release), length, side, release)
            previous = petal_vertex(petal, pose_at(release - 0.012), length, side, release)
            color = petal_shade(
                (*PETAL_COLORS, CORAL_COLORS)[petal.color_row],
                min(1.0, max(0.35, point.light + 0.14)),
            )
            dust.append(Particle(
                point.x, point.y, release,
                (point.x - previous.x) / 0.012, (point.y - previous.y) / 0.012,
                rng.uniform(9, 19), rng.uniform(1.7, 5.2),
                petal.angle + side * 0.8 + rng.uniform(-0.18, 0.18),
                rng.uniform(1.60, 2.35), mix(color, GOLD, rng.uniform(0.07, 0.47)),
                "+:"[index % 2] if index % 11 == 0 else ".,'"[index % 3],
            ))
    return tuple(dust)


def scatter(elapsed: float) -> dict[tuple[int, int], Ink]:
    drifting = {}
    if elapsed < WIND_START or elapsed >= EROSION_END + 2.35:
        return drifting
    for particle in particles():
        age = elapsed - particle.release
        if not 0 < age < particle.lifetime:
            continue
        coast = 0.32 * (1 - math.exp(-age / 0.32))
        wind = age ** 1.55
        wave = math.sin(3.1 * age + particle.phase) - math.sin(particle.phase)
        x = round(particle.x + particle.vx * coast
                  + RESOLUTION_SCALE * (particle.wind * wind + age * wave))
        y = round(particle.y + particle.vy * coast
                  + RESOLUTION_SCALE * (-particle.lift * wind + 1.9 * age * wave))
        if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
            continue
        opacity = ease(age / 0.10) * (1 - ease((age / particle.lifetime - 0.30) / 0.70))
        opacity *= ease((WIDTH - x) / 8)
        previous = drifting.get((x, y))
        if previous is None or opacity > previous.opacity:
            char = particle.char if age < 0.46 * particle.lifetime else "."
            drifting[x, y] = Ink(x, y, char, particle.color, opacity)
    return drifting


def ripples(elapsed: float) -> dict[tuple[int, int], Ink]:
    intro = (0.55 + 0.45 * ease(elapsed)) * (1 - ease((elapsed - WIND_START) / 2.55))
    menu = 0.58 * ease((elapsed - MENU_START + 0.38) / 1.2)
    pixels = {}
    for row, radius, phase, opacity in (
        (38, 42, 1.2, intro), (40, 33, 3.4, intro * 0.82),
        (42, 26, 2.1, intro * 0.64), (47, 54, 1.90, menu), (51, 46, 3.76, menu * 0.8),
    ):
        if opacity < 0.035:
            continue
        for offset in range(-radius, radius + 1):
            water = math.sin(0.21 * offset + phase + 1.02 * elapsed)
            strength = water * (1.0 - abs(offset) / (radius + 1))
            if row >= 47:
                strength *= ease((abs(offset) - 15) / 15)
            if strength > 0.05:
                x = round(CENTER_X + offset + 3 * math.sin(phase))
                color = mix((41, 85, 112), (110, 220, 196), strength)
                pixels[x, row] = Ink(x, row, "-" if strength > 0.27 else ".", color, opacity)
    return pixels


def title_progress(elapsed: float) -> float:
    return ease((elapsed - 3.36) / 1.15)


def wordmark_progress(elapsed: float) -> float:
    return ease((elapsed - 3.68) / 1.02)


def menu_progress(elapsed: float, index: int) -> float:
    return ease((elapsed - MENU_START - 0.11 * index) / 0.64)


def menu_rows(elapsed: float, selected: int) -> Iterator[tuple[int, str, RGB, float]]:
    for index, label in enumerate(MENU_OPTIONS):
        opacity = menu_progress(elapsed, index)
        if opacity > 0:
            active = index == selected
            color = (255, 238, 213) if active else (153, 175, 191)
            yield index, label, color, opacity


def menu_ink(
    elapsed: float, selected: int, width: int = WIDTH, row: int = MENU_ROW, spacing: int = 3,
) -> Iterator[Ink]:
    start = (width - 10) // 2
    for index, label, color, opacity in menu_rows(elapsed, selected):
        y = row + spacing * index
        marker = ">" if index == selected else " "
        for offset, char in enumerate(f" {marker} {label:8} "):
            yield Ink(start + offset - 3, y, char, GOLD if char == ">" else color, opacity)


def title_ink(elapsed: float) -> Iterator[Ink]:
    reveal = title_progress(elapsed)
    if reveal > 0:
        ramp = " .:-=+*#%&@"
        x0 = round(CENTER_X - 21)
        y0 = round(TITLE_CENTER_ROW - len(TITLE_MASK) / 2)
        for row, line in enumerate(TITLE_MASK):
            for col, char in enumerate(line):
                if char != " ":
                    weight = ramp.index(char) / (len(ramp) - 1)
                    opacity = reveal * (0.34 + 0.66 * weight)
                    yield Ink(x0 + col, y0 + row, char, GOLD, opacity)
    wordmark = wordmark_progress(elapsed)
    if wordmark > 0:
        x0 = (WIDTH - len(WORDMARK[0])) // 2
        for row, line in enumerate(WORDMARK):
            for col, char in enumerate(line):
                if char != " ":
                    yield Ink(x0 + col, TITLE_ROW + row, char, (248, 229, 204), wordmark)


def styled_frame(
    elapsed: float, *, ascii_title: bool = True, menu: bool = True, selected: int = 0,
) -> tuple[Ink, ...]:
    """Return positioned ASCII glyphs with RGB colour and opacity."""
    pixels = ripples(elapsed)
    pixels.update(scatter(elapsed))
    fade = 0.52 + 0.48 * ease(elapsed / 0.45)
    for ink in flower(elapsed):
        key = (ink.x, ink.y)
        opacity = ink.opacity * fade
        if opacity >= 0.25 or key not in pixels:
            pixels[key] = Ink(ink.x, ink.y, ink.char, ink.rgb, opacity)
    if ascii_title:
        for ink in title_ink(elapsed):
            if ink.opacity > 0.06:
                pixels[ink.x, ink.y] = ink
    if menu:
        for ink in menu_ink(elapsed, selected):
            if ink.opacity > 0.06:
                pixels[ink.x, ink.y] = ink
    return tuple(pixels.values())


def _as_text(
    ink: tuple[Ink, ...], color: bool = False, *, width: int = WIDTH, height: int = HEIGHT,
    overlay: Iterable[Ink] = (),
) -> str:
    grid = [[" "] * width for _ in range(height)]
    scale = min(width / WIDTH, height / HEIGHT)
    offset_x = (width - scale * WIDTH) / 2
    offset_y = (height - scale * HEIGHT) / 2
    cells: dict[tuple[int, int], Ink] = {}
    for glyph in ink:
        x = int((glyph.x + 0.5) * scale + offset_x)
        y = int((glyph.y + 0.5) * scale + offset_y)
        previous = cells.get((x, y))
        if previous is None or glyph.opacity * max(glyph.rgb) >= previous.opacity * max(previous.rgb):
            cells[x, y] = glyph
    for glyph in overlay:
        if 0 <= glyph.x < width and 0 <= glyph.y < height:
            cells[glyph.x, glyph.y] = glyph
    for (x, y), glyph in cells.items():
        if glyph.opacity < 0.10:
            continue
        char = glyph.char
        if color:
            r, g, b = mix((9, 8, 17), glyph.rgb, glyph.opacity)
            char = f"\x1b[38;2;{r};{g};{b}m{char}\x1b[0m"
        grid[y][x] = char
    return "\n".join("".join(row) for row in grid)


def frame_at(elapsed: float, *, selected: int = 0) -> str:
    """Return one fixed-size ASCII frame for the game's draw loop."""
    return _as_text(styled_frame(elapsed, selected=selected))


def frames(fps: int = FPS) -> Iterator[str]:
    """Yield one complete intro as plain ASCII frames at the requested FPS."""
    if fps < 1:
        raise ValueError("fps must be positive")
    for index in range(math.ceil(DURATION * fps)):
        yield frame_at(index / fps)


SAMPLE_RATE = 44100


@lru_cache(maxsize=1)
def soundtrack_pcm() -> bytes:
    """Synthesize the stereo intro as little-endian 16-bit PCM."""
    rng = random.Random(214)
    sample_count = round(DURATION * SAMPLE_RATE)
    pluck = array("f", [0.0]) * sample_count
    for sample in range(round(PLUCK_TIME * SAMPLE_RATE), sample_count):
        age = sample / SAMPLE_RATE - PLUCK_TIME
        phase = math.tau * 293.665 * age
        # Slightly inharmonic upper partials decay quicker than the fundamental.
        pluck[sample] = ease(age / 0.012) * (
            0.19 * math.sin(phase) * math.exp(-2.5 * age)
            + 0.095 * math.sin(2.006 * phase) * math.exp(-6.8 * age)
            + 0.051 * math.sin(3.04 * phase) * math.exp(-12 * age)
            + 0.025 * math.sin(4.16 * phase) * math.exp(-23 * age)
        )

    pcm = array("h")
    low, mid = 0.0, 0.0
    reflection_l = round(0.086 * SAMPLE_RATE)
    reflection_r = round(0.131 * SAMPLE_RATE)
    reflection_tail = round(0.218 * SAMPLE_RATE)
    for sample in range(sample_count):
        time = sample / SAMPLE_RATE
        noise = 2 * rng.random() - 1
        low += 0.016 * (noise - low)
        mid += 0.10 * (noise - mid)
        opening = 1.05 * bloom_light(time)
        gust = 0.46 * ease((time - 1.24) / 0.88) * (1 - ease((time - 2.44) / 1.62))
        air = (0.70 * low + 0.32 * (mid - low)) * (opening + gust)
        pan = 0.44 * math.sin(1.7 * time - 0.85)
        note = pluck[sample]
        left_echo = 0.25 * pluck[sample - reflection_l] if sample >= reflection_l else 0.0
        right_echo = 0.27 * pluck[sample - reflection_r] if sample >= reflection_r else 0.0
        tail = 0.12 * pluck[sample - reflection_tail] if sample >= reflection_tail else 0.0
        left = 0.72 * note + left_echo + tail + (0.70 - pan) * air
        right = 0.72 * note + right_echo + tail + (0.70 + pan) * air
        pcm.append(round(32767 * max(-1.0, min(1.0, left))))
        pcm.append(round(32767 * max(-1.0, min(1.0, right))))
    if sys.byteorder != "little":
        pcm.byteswap()
    return pcm.tobytes()


def write_soundtrack(path: str | os.PathLike[str]) -> None:
    """Write the intro sound to a stereo WAV without third-party Python packages."""
    with wave.open(os.fspath(path), "wb") as output:
        output.setparams((2, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        output.writeframes(soundtrack_pcm())


@contextmanager
def _soundtrack(enabled: bool) -> Iterator[None]:
    players = (
        ("afplay",), ("paplay",), ("pw-play",), ("aplay", "-q"),
        ("ffplay", "-nodisp", "-autoexit", "-loglevel", "error"),
    )
    player = next((command for command in players if shutil.which(command[0])), None)
    if not enabled or (os.name != "nt" and player is None):
        yield
        return
    with TemporaryDirectory(prefix="kotowaza-") as directory:
        path = Path(directory) / "intro.wav"
        write_soundtrack(path)
        if os.name == "nt":
            import winsound

            try:
                winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC)
            except RuntimeError:
                yield
                return
            try:
                yield
            finally:
                winsound.PlaySound(None, 0)
        else:
            assert player is not None
            try:
                process = subprocess.Popen(
                    [*player, str(path)], stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
            except OSError:
                yield
                return
            try:
                yield
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=0.5)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()


KEYS = {"k": "up", "j": "down", "\r": "confirm", "\n": "confirm"}
ARROWS = {"\x1b[A": "up", "\x1b[B": "down", "\x1bOA": "up", "\x1bOB": "down"}


@contextmanager
def _menu_input(enabled: bool) -> Iterator[Callable[[], list[str]] | None]:
    if not enabled or not sys.stdin.isatty():
        yield None
        return
    if os.name == "nt":
        import msvcrt

        def read_windows() -> list[str]:
            events = []
            while msvcrt.kbhit():
                char = msvcrt.getwch()
                if char in ("\x00", "\xe0"):
                    event = {"H": "up", "P": "down"}.get(msvcrt.getwch())
                else:
                    event = KEYS.get(char)
                if event:
                    events.append(event)
            return events

        yield read_windows
        return

    import select
    import termios
    import tty

    descriptor = sys.stdin.fileno()
    saved = termios.tcgetattr(descriptor)
    pending = ""

    def read_terminal() -> list[str]:
        nonlocal pending
        if select.select([descriptor], [], [], 0)[0]:
            pending += os.read(descriptor, 64).decode("ascii", errors="ignore")
        events = []
        while pending:
            match = next((key for key in ARROWS if pending.startswith(key)), None)
            if match:
                events.append(ARROWS[match])
                pending = pending[len(match):]
            elif any(key.startswith(pending) for key in ARROWS):
                break
            else:
                event = KEYS.get(pending[0])
                if event:
                    events.append(event)
                pending = pending[1:]
        return events

    try:
        tty.setcbreak(descriptor)
        yield read_terminal
    finally:
        termios.tcsetattr(descriptor, termios.TCSADRAIN, saved)


def _terminal_frame(elapsed: float, selected: int, width: int, height: int, color: bool) -> str:
    scale = min(width / WIDTH, height / HEIGHT)
    spacing = max(1, round(3 * scale))
    row = min(round((height - HEIGHT * scale) / 2 + MENU_ROW * scale),
              height - 1 - (len(MENU_OPTIONS) - 1) * spacing)
    return _as_text(
        styled_frame(elapsed, menu=False), color, width=width, height=height,
        overlay=menu_ink(elapsed, selected, width, max(0, row), spacing),
    )


def play_intro(
    output: TextIO | None = None, *, fps: int = FPS, color: bool = True,
    sound: bool = False, interactive: bool = False,
) -> str | None:
    """Play the intro. In interactive mode, return the selected menu option."""
    if fps < 1:
        raise ValueError("fps must be positive")
    output = sys.stdout if output is None else output
    width, height = WIDTH, HEIGHT
    if output.isatty():
        columns, lines = shutil.get_terminal_size(fallback=(WIDTH + 1, HEIGHT))
        width = max(1, min(WIDTH, columns - 1))
        height = max(1, min(HEIGHT, lines))
    with _menu_input(interactive and output.isatty()) as read_keys, _soundtrack(sound):
        output.write("\x1b[?1049h\x1b[2J\x1b[?25l")
        start = monotonic()
        selected = 0
        index = 0
        try:
            while read_keys is not None or index < math.ceil(DURATION * fps):
                elapsed = index / fps
                delay = start + elapsed - monotonic()
                if delay > 0:
                    sleep(delay)
                if read_keys is not None:
                    events = read_keys()
                    if elapsed >= MENU_START + 0.46:
                        for event in events:
                            if event == "confirm":
                                return MENU_OPTIONS[selected]
                            step = -1 if event == "up" else 1
                            selected = (selected + step) % len(MENU_OPTIONS)
                index += 1
                if delay >= -1 / fps:
                    frame = _terminal_frame(elapsed, selected, width, height, color)
                    output.write("\x1b[H" + frame.replace("\n", "\r\n"))
                    output.flush()
            sleep(max(0.0, start + DURATION - monotonic()))
        finally:
            output.write("\x1b[0m\x1b[?25h\x1b[?1049l")
            output.flush()
    return None


def run_title_screen(*, sound: bool = True, color: bool = True) -> str | None:
    """Play the intro and wait for an Up/Down and Enter menu selection."""
    return play_intro(sound=sound, color=color, interactive=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Play the Kotowaza lotus intro.")
    parser.add_argument("--plain", action="store_true", help="disable ANSI colours")
    parser.add_argument("--mute", action="store_true", help="disable the synthesized soundtrack")
    parser.add_argument("--frame", type=float, metavar="SECONDS", help="print a single frame")
    parser.add_argument("--wav", type=Path, metavar="PATH", help="export the soundtrack as WAV")
    args = parser.parse_args()
    if args.wav is not None:
        write_soundtrack(args.wav)
    elif args.frame is not None:
        print(frame_at(args.frame))
    else:
        try:
            selection = run_title_screen(sound=not args.mute, color=not args.plain)
            if selection is not None:
                print(selection)
        except KeyboardInterrupt:
            pass
