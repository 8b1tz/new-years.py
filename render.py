"""Terminal rendering helpers."""

import os
import sys
from typing import Dict, Tuple

CLEAR = "cls" if os.name == "nt" else "clear"


def enable_vt_mode() -> bool:
    if os.name != "nt":
        return True
    if not sys.stdout.isatty():
        return False
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)) == 0:
            return False
        new_mode = mode.value | 0x0004
        if kernel32.SetConsoleMode(handle, new_mode) == 0:
            return False
        return True
    except Exception:
        return False


USE_ANSI = enable_vt_mode()


def hide_cursor() -> None:
    if USE_ANSI:
        sys.stdout.write("\x1b[?25l")


def show_cursor() -> None:
    if USE_ANSI:
        sys.stdout.write("\x1b[?25h")
        sys.stdout.flush()


def clear_screen() -> None:
    if USE_ANSI:
        sys.stdout.write("\x1b[2J\x1b[H")
        sys.stdout.flush()
    else:
        os.system(CLEAR)


def move_cursor_home() -> None:
    if USE_ANSI:
        sys.stdout.write("\x1b[H")
    else:
        os.system(CLEAR)


def render_frame(
    width: int, height: int, points: Dict[Tuple[int, int], str]
) -> str:
    canvas = [[" "] * width for _ in range(height)]
    for (x, y), ch in points.items():
        if 0 <= x < width and 0 <= y < height:
            canvas[y][x] = ch
    return "\n".join("".join(row) for row in canvas)
