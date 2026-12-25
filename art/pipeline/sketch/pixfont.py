"""GYSA pixel font (chunky), compatibility shim for the sketch scripts.

The glyphs now live in pipeline/font/chunky.glyphs (full ASCII + symbols),
loaded by pipeline/font/gysa_fonts.py. The first-draft lowercase glyphs are
unchanged there. Same API as the draft: ROWS, G, WIDTH, text_width, draw.

Rows 0-2 ascender, rows 3-8 x-height, rows 9-10 descender. Baseline under row 8.
"""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "font"))
from gysa_fonts import CHUNKY  # noqa: E402

ROWS = CHUNKY.rows
G = {c: {r: row for r, row in enumerate(rows) if "#" in row} for c, rows in CHUNKY.glyphs.items()}
WIDTH = dict(CHUNKY.width)


def text_width(s: str) -> int:
    return CHUNKY.text_width(s)


def draw(img: Image.Image, x: int, y: int, s: str, rgba) -> int:
    return CHUNKY.draw(img, x, y, s, rgba)
