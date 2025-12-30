"""5x5 ASCII font and helpers."""

from typing import List, Tuple

FONT = {
    "A": [
        " ### ",
        "#   #",
        "#####",
        "#   #",
        "#   #",
    ],
    "E": [
        "#####",
        "#    ",
        "#### ",
        "#    ",
        "#####",
    ],
    "H": [
        "#   #",
        "#   #",
        "#####",
        "#   #",
        "#   #",
    ],
    "N": [
        "#   #",
        "##  #",
        "# # #",
        "#  ##",
        "#   #",
    ],
    "P": [
        "#### ",
        "#   #",
        "#### ",
        "#    ",
        "#    ",
    ],
    "R": [
        "#### ",
        "#   #",
        "#### ",
        "#  # ",
        "#   #",
    ],
    "S": [
        " ####",
        "#    ",
        " ### ",
        "    #",
        "#### ",
    ],
    "W": [
        "#   #",
        "#   #",
        "# # #",
        "## ##",
        "#   #",
    ],
    "Y": [
        "#   #",
        "#   #",
        " ### ",
        "  #  ",
        "  #  ",
    ],
    "0": [
        " ### ",
        "#   #",
        "#   #",
        "#   #",
        " ### ",
    ],
    "2": [
        " ### ",
        "#   #",
        "   # ",
        "  #  ",
        "#####",
    ],
    "6": [
        " ### ",
        "#    ",
        "#### ",
        "#   #",
        " ### ",
    ],
    " ": [
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
    ],
}

FONT_W = 5
FONT_H = 5
CHAR_GAP = 1
LINE_GAP = 1


def line_width(text: str) -> int:
    if not text:
        return 0
    return len(text) * (FONT_W + CHAR_GAP) - CHAR_GAP


def build_text_points(lines: List[str], width: int, start_y: int) -> List[Tuple[int, int]]:
    points: List[Tuple[int, int]] = []
    y = start_y
    for line in lines:
        line = line.upper()
        start_x = max(0, (width - line_width(line)) // 2)
        x = start_x
        for ch in line:
            pattern = FONT.get(ch, FONT[" "])
            for row in range(FONT_H):
                row_str = pattern[row]
                for col in range(FONT_W):
                    if row_str[col] != " ":
                        points.append((x + col, y + row))
            x += FONT_W + CHAR_GAP
        y += FONT_H + LINE_GAP
    return points
