"""Frame builders for the firework animation."""

import math
import random
from dataclasses import dataclass
from typing import Dict, List, Tuple

from config import (
    BURST_DELAY,
    BURST_DUST_COUNT,
    BURST_RADIUS,
    BURST_RING_POINTS,
    BURST_Y,
    FORMATION_DELAY,
    FORMATION_DUST,
    FORMATION_STEPS,
    LAUNCH_DELAY,
    MIN_HEIGHT,
    MIN_WIDTH,
    SEED_FORMATION,
    SEED_SPARKLE,
    SPARKLE_COUNT,
    SPARKLE_DELAY,
    SPARKLE_FRAMES,
    SPARKLE_X_SPREAD,
    SPARKLE_Y_PAD_BOTTOM,
    SPARKLE_Y_PAD_TOP,
    TRAIL_LEN,
)
from font import FONT_H, LINE_GAP, build_text_points, line_width
from render import render_frame

Frame = Tuple[str, float]


@dataclass(frozen=True)
class Layout:
    width: int
    height: int
    center_x: int
    launch_y: int
    burst_y: int
    text_start_y: int
    text_height: int


def spawn_ring_points(
    count: int, center_x: int, center_y: int, radius: float, rng: random.Random
) -> List[Tuple[int, int]]:
    points: List[Tuple[int, int]] = []
    for _ in range(count):
        ang = rng.random() * math.pi * 2
        r = radius + rng.uniform(-1.5, 1.5)
        x = center_x + int(round(math.cos(ang) * r))
        y = center_y + int(round(math.sin(ang) * r))
        points.append((x, y))
    return points


def ease_out_quad(t: float) -> float:
    return 1 - (1 - t) * (1 - t)


def compute_layout(lines: List[str]) -> Layout:
    max_line = max((line_width(line) for line in lines), default=0)
    width = max(MIN_WIDTH, max_line + 6)

    text_height = len(lines) * FONT_H + (len(lines) - 1) * LINE_GAP
    height = max(MIN_HEIGHT, BURST_Y + 2 + text_height + 3)

    center_x = width // 2
    launch_y = height - 2
    text_start_y = BURST_Y + 2

    return Layout(
        width=width,
        height=height,
        center_x=center_x,
        launch_y=launch_y,
        burst_y=BURST_Y,
        text_start_y=text_start_y,
        text_height=text_height,
    )


def build_launch_frames(layout: Layout) -> List[Frame]:
    frames: List[Frame] = []
    for y in range(layout.launch_y, layout.burst_y, -1):
        points = {(layout.center_x, y): "o"}
        for t in range(1, TRAIL_LEN + 1):
            ty = y + t
            if ty < layout.height:
                points[(layout.center_x, ty)] = "." if t < TRAIL_LEN else "'"
        frames.append((render_frame(layout.width, layout.height, points), LAUNCH_DELAY))
    return frames


def build_burst_frames(layout: Layout, rng: random.Random) -> List[Frame]:
    frames: List[Frame] = []
    angles = [
        i * (math.pi * 2 / BURST_RING_POINTS) for i in range(BURST_RING_POINTS)
    ]
    for r in range(1, BURST_RADIUS + 1):
        points: Dict[Tuple[int, int], str] = {}
        for ang in angles:
            x = layout.center_x + round(math.cos(ang) * r)
            y = layout.burst_y + round(math.sin(ang) * r)
            points[(x, y)] = "*" if r % 2 else "+"
        for _ in range(BURST_DUST_COUNT):
            ang = rng.random() * math.pi * 2
            rr = rng.uniform(0.5, r)
            x = layout.center_x + round(math.cos(ang) * rr)
            y = layout.burst_y + round(math.sin(ang) * rr)
            points[(x, y)] = "."
        frames.append((render_frame(layout.width, layout.height, points), BURST_DELAY))
    return frames


def build_formation_frames(
    layout: Layout,
    target_points: List[Tuple[int, int]],
    start_points: List[Tuple[int, int]],
    rng: random.Random,
) -> List[Frame]:
    frames: List[Frame] = []
    for i in range(FORMATION_STEPS):
        t = ease_out_quad((i + 1) / FORMATION_STEPS)
        if t < 0.35:
            ch = "."
        elif t < 0.7:
            ch = "+"
        else:
            ch = "*"
        points: Dict[Tuple[int, int], str] = {}
        for (sx, sy), (tx, ty) in zip(start_points, target_points):
            x = round(sx + (tx - sx) * t)
            y = round(sy + (ty - sy) * t)
            points[(x, y)] = ch
        for _ in range(FORMATION_DUST):
            ang = rng.random() * math.pi * 2
            rr = rng.uniform(1, BURST_RADIUS + 3)
            x = layout.center_x + round(math.cos(ang) * rr)
            y = layout.burst_y + round(math.sin(ang) * rr)
            points[(x, y)] = "." if t < 0.6 else "+"
        frames.append(
            (render_frame(layout.width, layout.height, points), FORMATION_DELAY)
        )
    return frames


def build_sparkle_frames(
    layout: Layout, target_points: List[Tuple[int, int]], rng: random.Random
) -> List[Frame]:
    frames: List[Frame] = []
    text_points = {(x, y): "*" for x, y in target_points}
    for i in range(SPARKLE_FRAMES):
        points = dict(text_points)
        for _ in range(SPARKLE_COUNT):
            sx = rng.randint(
                layout.center_x - SPARKLE_X_SPREAD,
                layout.center_x + SPARKLE_X_SPREAD,
            )
            sy = rng.randint(
                layout.burst_y - SPARKLE_Y_PAD_TOP,
                layout.text_start_y + layout.text_height + SPARKLE_Y_PAD_BOTTOM,
            )
            if 0 <= sx < layout.width and 0 <= sy < layout.height:
                points[(sx, sy)] = "+" if i % 2 == 0 else "*"
        frames.append((render_frame(layout.width, layout.height, points), SPARKLE_DELAY))
    return frames


def build_frames(lines: List[str]) -> List[Frame]:
    layout = compute_layout(lines)
    frames: List[Frame] = []

    frames.extend(build_launch_frames(layout))

    formation_rng = random.Random(SEED_FORMATION)
    frames.extend(build_burst_frames(layout, formation_rng))

    target_points = build_text_points(lines, layout.width, layout.text_start_y)
    start_points = spawn_ring_points(
        len(target_points),
        layout.center_x,
        layout.burst_y,
        BURST_RADIUS + 1,
        formation_rng,
    )
    frames.extend(
        build_formation_frames(layout, target_points, start_points, formation_rng)
    )

    sparkle_rng = random.Random(SEED_SPARKLE)
    frames.extend(build_sparkle_frames(layout, target_points, sparkle_rng))

    return frames
