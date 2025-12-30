"""Run the ASCII firework animation."""

import sys
import time
from typing import List, Tuple

from config import TEXT_LINES
from frames import build_frames
from render import clear_screen, hide_cursor, move_cursor_home, show_cursor, USE_ANSI


def animate(frames: List[Tuple[str, float]]) -> None:
    clear_screen()
    hide_cursor()
    try:
        for frame, delay in frames:
            move_cursor_home()
            sys.stdout.write(frame)
            sys.stdout.flush()
            time.sleep(delay)
    finally:
        show_cursor()
        if USE_ANSI:
            sys.stdout.write("\n")
            sys.stdout.flush()


def main() -> None:
    animate(build_frames(TEXT_LINES))


if __name__ == "__main__":
    main()
