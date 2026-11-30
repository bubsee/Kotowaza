"""Kotowaza’s animated Pygame title screen."""

from __future__ import annotations

from array import array
from dataclasses import dataclass
from functools import lru_cache
from io import BytesIO
import math
from pathlib import Path
import random
import sys
import wave

import pygame

import Settings


WIDTH, HEIGHT = 128, 56
FPS = 30
DURATION = 7.6
WIND_START = 0.98
EROSION_END = 4.85
CENTER_X = (WIDTH - 1) / 2
RESOLUTION_SCALE = WIDTH / 112

MENU_START = 4.25
MENU_OPTIONS = ("Continue", "Exit")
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


def styled_frame(elapsed: float) -> tuple[Ink, ...]:
    pixels = ripples(elapsed)
    pixels.update(scatter(elapsed))
    fade = 0.52 + 0.48 * ease(elapsed / 0.45)
    for ink in flower(elapsed):
        key = (ink.x, ink.y)
        opacity = ink.opacity * fade
        if opacity >= 0.25 or key not in pixels:
            pixels[key] = Ink(ink.x, ink.y, ink.char, ink.rgb, opacity)
    return tuple(pixels.values())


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


def load_soundtrack() -> pygame.mixer.Sound | None:
    if pygame.mixer.get_init() is None:
        return None
    buffer = BytesIO()
    with wave.open(buffer, "wb") as output:
        output.setparams((2, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        output.writeframes(soundtrack_pcm())
    buffer.seek(0)
    try:
        return pygame.mixer.Sound(file=buffer)
    except pygame.error:
        return None


ASSET_DIR = Path(__file__).resolve().parent / "img" / "intro"
STAGE_SIZE = (1200, 1340)
GLYPHS = ".:;i+oxO#%-|/\\*,'"
MENU_COLOR = (168, 185, 198)
SELECTED_COLOR = (255, 238, 213)


@dataclass(frozen=True)
class Viewport:
    source: pygame.Rect
    destination: pygame.Rect

    @classmethod
    def fit(cls, screen: pygame.Surface) -> Viewport:
        width, height = screen.get_size()
        source = pygame.Rect((0, 0), STAGE_SIZE)
        if width * STAGE_SIZE[1] > height * STAGE_SIZE[0]:
            crop_height = max(940, round(STAGE_SIZE[0] * height / width))
            source.height = crop_height
            source.centery = STAGE_SIZE[1] // 2
        scale = min(width / source.width, height / source.height)
        destination = pygame.Rect(0, 0, max(1, round(source.width * scale)),
                                  max(1, round(source.height * scale)))
        destination.center = screen.get_rect().center
        return cls(source, destination)

    def stage_point(self, point: tuple[int, int]) -> tuple[float, float] | None:
        if not self.destination.collidepoint(point):
            return None
        return (
            self.source.x + (point[0] - self.destination.x) * self.source.width / self.destination.width,
            self.source.y + (point[1] - self.destination.y) * self.source.height / self.destination.height,
        )


class TitleScreen:
    def __init__(self) -> None:
        backgrounds = pygame.image.load(ASSET_DIR / "backgrounds.png").convert()
        self.backgrounds = tuple(
            pygame.transform.smoothscale(backgrounds.subsurface((0, row * 201, 180, 201)), STAGE_SIZE)
            for row in range(3)
        )
        atlas = pygame.image.load(ASSET_DIR / "type.png").convert_alpha()
        self.kanji = atlas.subsurface((0, 0, 280, 275)).copy()
        self.wordmark = atlas.subsurface((0, 275, 381, 49)).copy()
        labels = tuple(atlas.subsurface((col * 176, 325, 176, 48)) for col in range(2))
        self.marker = atlas.subsurface((352, 325, 24, 48)).copy()
        self.marker.fill((*GOLD, 255), special_flags=pygame.BLEND_RGBA_MULT)
        self.masks = {
            glyph: atlas.subsurface((col * 22, 388, 22, 30))
            for col, glyph in enumerate(GLYPHS)
        }
        self.tinted_glyph = lru_cache(maxsize=3072)(self._tint)
        self.stage = pygame.Surface(STAGE_SIZE).convert()
        self.ink = pygame.Surface(STAGE_SIZE, pygame.SRCALPHA)
        self.blur = pygame.Surface(STAGE_SIZE, pygame.SRCALPHA)
        self.glow = pygame.Surface((120, 134), pygame.SRCALPHA)
        self.menu_rects = tuple(
            pygame.Rect(459, 849 + 54 * row, 271, 52) for row in range(len(MENU_OPTIONS))
        )
        self.menu_labels = tuple(
            tuple(self._colored(label, color) for color in (MENU_COLOR, SELECTED_COLOR))
            for label in labels
        )

    @staticmethod
    def _colored(surface: pygame.Surface, color: RGB) -> pygame.Surface:
        result = surface.copy()
        result.fill((*color, 255), special_flags=pygame.BLEND_RGBA_MULT)
        return result

    def _tint(self, char: str, color: RGB) -> pygame.Surface:
        return self._colored(self.masks[char], color)

    @staticmethod
    def _blit_fade(layer, sprite, center, opacity):
        if opacity > 0:
            sprite.set_alpha(round(255 * opacity))
            layer.blit(sprite, sprite.get_rect(center=center))

    def item_at(self, point, viewport: Viewport, elapsed: float) -> int | None:
        stage_point = viewport.stage_point(point)
        if stage_point is not None:
            for index, rect in enumerate(self.menu_rects):
                if menu_progress(elapsed, index) >= 0.45 and rect.collidepoint(stage_point):
                    return index
        return None

    def draw(self, screen: pygame.Surface, viewport: Viewport, elapsed: float, selected: int) -> None:
        flower_bg, bloom_bg, title_bg = self.backgrounds
        flare = bloom_light(elapsed)
        title_blend = ease((elapsed - 2.5) / 2.4)
        if title_blend == 1:
            title_bg.set_alpha(None)
            self.stage.blit(title_bg, (0, 0))
        else:
            self.stage.blit(flower_bg, (0, 0))
            if flare > 0:
                bloom_bg.set_alpha(round(255 * flare))
                self.stage.blit(bloom_bg, (0, 0))
            if title_blend > 0:
                title_bg.set_alpha(round(255 * title_blend))
                self.stage.blit(title_bg, (0, 0))

        self.ink.fill((0, 0, 0, 0))
        for glyph in styled_frame(elapsed):
            color = tuple(min(255, (value + 4) // 8 * 8) for value in glyph.rgb)
            sprite = self.tinted_glyph(glyph.char, color)
            self._blit_fade(
                self.ink, sprite, (round(24 + (glyph.x + 0.5) * 9), 185 + glyph.y * 17),
                glyph.opacity,
            )

        title = title_progress(elapsed)
        self._blit_fade(self.ink, self.kanji, (600, round(576 + 9 * (1 - title))), title)
        self._blit_fade(self.ink, self.wordmark, (600, 770), wordmark_progress(elapsed))

        glow = 1 - ease((elapsed - 4.3) / 1.15)
        if glow > 0:
            pygame.transform.smoothscale(self.ink, self.glow.get_size(), self.glow)
            pygame.transform.smoothscale(self.glow, STAGE_SIZE, self.blur)
            self.blur.set_alpha(round((125 + 45 * flare) * glow))
            self.stage.blit(self.blur, (0, 0))
        self.stage.blit(self.ink, (0, 0))

        for index, rect in enumerate(self.menu_rects):
            opacity = menu_progress(elapsed, index)
            y = rect.centery + round(7 * (1 - opacity))
            active = index == selected
            self._blit_fade(self.stage, self.menu_labels[index][active], (604, y), opacity)
            if active:
                self._blit_fade(self.stage, self.marker, (478, y), opacity)

        screen.fill((7, 8, 17))
        frame = self.stage.subsurface(viewport.source)
        screen.blit(pygame.transform.smoothscale(frame, viewport.destination.size), viewport.destination)


def _play(screen: pygame.Surface, *, sound: bool) -> bool:
    """Run the intro on the existing display. Return True for Continue, False for Exit."""
    title = TitleScreen()
    soundtrack = load_soundtrack() if sound else None
    channel = soundtrack.play() if soundtrack is not None else None
    start = pygame.time.get_ticks()
    clock = pygame.time.Clock()
    selected = 0
    try:
        while True:
            # SDL updates the display surface when a resizable window changes size.
            screen = pygame.display.get_surface() or screen
            viewport = Viewport.fit(screen)
            elapsed = (pygame.time.get_ticks() - start) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_DOWN):
                        if menu_progress(elapsed, 1) >= 0.45:
                            selected = 1 - selected
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        if menu_progress(elapsed, selected) >= 0.45:
                            return selected == 0
                elif event.type == pygame.MOUSEMOTION:
                    hovered = title.item_at(event.pos, viewport, elapsed)
                    if hovered is not None:
                        selected = hovered
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    clicked = title.item_at(event.pos, viewport, elapsed)
                    if clicked is not None:
                        return clicked == 0

            title.draw(screen, viewport, elapsed, selected)
            pygame.display.flip()
            clock.tick(FPS)
    finally:
        if channel is not None:
            channel.fadeout(180)


def run(*, sound: bool = True) -> None:
    """Run once on the game's display. Continue returns to the caller, Exit closes the game."""
    screen = pygame.display.get_surface()
    if screen is None:
        raise RuntimeError("Open the Pygame display before starting the intro.")
    if _play(screen, sound=sound):
        Settings.Run_Intro = False
        return
    pygame.quit()
    raise SystemExit(0)


if __name__ == "__main__":
    pygame.init()
    try:
        pygame.display.set_caption("Kotowaza")
        pygame.display.set_mode((Settings.SCREEN_WIDTH, Settings.SCREEN_HEIGHT), pygame.RESIZABLE)
        run()
    finally:
        pygame.quit()

