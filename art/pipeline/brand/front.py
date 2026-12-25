"""Moss from the front, sitting: for the model sheet, the icon and the logo.

The head is a hand-drawn pixel grid (left half drawn, mirrored, then the light
is fixed so it still comes from the upper left). The body is 2.5D volumes from
the same renderer as the clips.

Run: uv run python pipeline/brand/front.py <out dir>
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline" / "sketch"))
sys.path.insert(0, str(ROOT / "pipeline" / "anim"))
import handpass as hp  # noqa: E402
import mossrig as mr  # noqa: E402
from moss_sketch import Ell, Paint, Rig  # noqa: E402
from palette import GOLDEN, RED  # noqa: E402

# left half of the front head, 13 columns; the centre line is between col 12 and 13
HALF = [
    "...KK........",
    "..KBbK.......",
    "..KBqbK......",
    ".KBqqbK......",
    ".KBqqbbK.....",
    ".KBqqbbbKKKKK",
    "KBbqqbbbbbbbb",
    "KBbbbbbbbbbbW",
    "KBbbbbbbbbbbW",
    "KBbbbbbbbbbwW",
    "Kbbbbseebbbww",
    "Kbbbbeeebbwww",
    "Kbbbbeiebbwww",
    "KkbbbbbbbwwWW",
    ".KbbbbbbwwWWW",
    ".KkbbbbwwWWWn",
    "..KkbbwwWWWnn",
    "..KkkcwwWWWWn",
    "...KkcwwWWWWC",
    "....KCcwwWCCw",
    ".....KCcwwwww",
    "......KCCcccc",
    ".......KKCCCC",
]


def front_head(expr="neutral"):
    rows = []
    for r in HALF:
        right = list(reversed(r))
        # light from the upper left: the right side gets shadow tones, not highlights
        right = ["k" if c == "B" else c for c in right]
        rows.append(list(r) + right)
    # both eye shines on the upper left of each eye
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == "s" and x > 13:
                row[x] = "e"
    for y, row in enumerate(rows):
        if "e" in row[13:]:
            pass
    # right eye: put the shine on its upper-left pixel
    ey = next(y for y, row in enumerate(rows) if "e" in row[13:])
    ex = 13 + row_index(rows[ey][13:], "e")
    rows[ey][ex] = "s"
    if expr == "happy":
        for y in (10, 11, 12):  # eye rows
            for x in range(26):
                if rows[y][x] in "esi":
                    rows[y][x] = "b"
        for x0 in (5, 18):
            rows[11][x0] = rows[11][x0 + 2] = "c"
            rows[10][x0 + 1] = "c"
        rows[19][11:15] = list("CppC")
        rows[20][12:14] = list("pP")
    return ["".join(r) for r in rows]


def row_index(seq, ch):
    return list(seq).index(ch)


def body_rig() -> Rig:
    """A sitting body from the front, in a 64 x 52 frame. Head sits on top."""
    r = Rig()
    P = r.parts.append
    cx = 32.0
    # haunches and hind paws at the sides
    for s in (-1, 1):
        P(Ell(f"haunch{s}", cx + 9.0 * s, 42.5, 6.2, 6.0, "black", "body", rz=6, cz=-2,
              fluff=(0.14, 5, 0, 0, 360)))
        P(Ell(f"hpaw{s}", cx + 11.5 * s, 47.6, 3.2, 1.9, "cream", f"hpaw{s}", rz=2, cz=0))
    # shoulders and the white bib
    P(Ell("shoulders", cx, 34.0, 12.0, 8.5, "black", "body", rz=8, cz=0, fluff=(0.12, 6, 0, 180, 360)))
    P(Ell("bib", cx, 35.5, 8.6, 9.5, "cream", "bib", rz=9, cz=3, fluff=(0.25, 7, 0, 0, 180)))
    # front legs and paws
    for s in (-1, 1):
        P(Ell(f"leg{s}", cx + 4.2 * s, 43.0, 2.7, 5.2, "cream", f"leg{s}", rz=3, cz=5))
        P(Ell(f"paw{s}", cx + 4.6 * s, 47.6, 3.3, 2.0, "cream", f"leg{s}", rz=3, cz=6))
    # the tail curls round the right hind paw
    P(Ell("tail0", cx + 15.0, 45.0, 3.8, 3.0, "black", "tail", rz=3, cz=1, ang=-30, fluff=(0.3, 6, 0, 0, 360)))
    P(Ell("tail1", cx + 17.5, 47.2, 2.8, 2.2, "cream", "tail", rz=3, cz=2, fluff=(0.3, 6, 0, 0, 360)))
    r.paints.append(Paint("accent", ("bib",), poly=[(cx - 8.5, 27.5), (cx + 8.5, 27.5), (cx + 1.5, 36.5),
                                                   (cx - 1.5, 36.5)]))
    return r


def render(expr="neutral", pal=GOLDEN):
    img = mr.raster(body_rig(), 64, 52, pal, RED)
    px = img.load()
    head = front_head(expr)
    x0, y0 = 32 - 13, 7
    for j, row in enumerate(head):
        for i, ch in enumerate(row):
            if ch != ".":
                px[x0 + i, y0 + j] = mr.PAL_RGBA[ch]
    return img


def head_only(expr="neutral"):
    head = front_head(expr)
    img = Image.new("RGBA", (26, len(head)), (0, 0, 0, 0))
    px = img.load()
    for j, row in enumerate(head):
        for i, ch in enumerate(row):
            if ch != ".":
                px[i, j] = mr.PAL_RGBA[ch]
    return img


if __name__ == "__main__":
    out = Path(sys.argv[1])
    a, b = render(), render("happy")
    sheet = Image.new("RGBA", (64 * 2 + 4, 52), (251, 241, 226, 255))
    sheet.alpha_composite(a, (0, 0))
    sheet.alpha_composite(b, (68, 0))
    sheet.resize((sheet.width * 8, sheet.height * 8), Image.NEAREST).save(out / "front.png")
