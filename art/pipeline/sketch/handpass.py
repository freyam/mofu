"""Round 2 hand pass: pixel grids edited by hand on top of the round 1 render.

The grid letters map to the Golden meadow palette plus collar red. The edits are
plain text, so every pixel decision is visible and reviewable.

Run: uv run python pipeline/sketch/handpass.py
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]

PAL = {
    "K": "#231c22", "k": "#2e2630", "b": "#3b3340", "B": "#5a5060",   # coat black: outline, shadow, base, light
    "C": "#b89f86", "c": "#e4d2bd", "w": "#fbf1e2", "W": "#fffaf2",   # coat cream
    "P": "#c94f7c", "p": "#ff6da8", "q": "#ffb3cf",                   # tongue, inner ear
    "e": "#1a1418", "n": "#241c20", "s": "#ffffff", "i": "#96673f",   # eye, nose, shine, iris
    "R": "#9e2f2b", "r": "#d9473b", "o": "#ff8c6e",                   # collar red
}
INV = {v: k for k, v in PAL.items()}


def load_grid(path):
    im = Image.open(path).convert("RGBA")
    px = im.load()
    g = []
    for y in range(im.height):
        row = []
        for x in range(im.width):
            c = px[x, y]
            row.append("." if c[3] == 0 else INV["#%02x%02x%02x" % c[:3]])
        g.append(row)
    return g


def put(g, x0, y0, rows):
    for j, r in enumerate(rows):
        assert len(r) == len(rows[0]), (j, len(r), r)
        for i, ch in enumerate(r):
            if ch != "_":  # "_" keeps the pixel underneath
                g[y0 + j][x0 + i] = ch


def save(g, path):
    h, w = len(g), len(g[0])
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y in range(h):
        for x in range(w):
            ch = g[y][x]
            if ch != ".":
                hx = PAL[ch].lstrip("#")
                px[x, y] = tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    im.save(path)


# Head, x 31..58, y 0..21. Light from the upper left.
HEAD = [
    "............................",
    ".......KK.........KKK.......",
    "......KbkK.......KBbkK......",
    ".....KBbbkK.....KBbbkkK.....",
    "....KBbqbkK.....KBqqbkK.....",
    "....KBqqbbkK...KBqqbbkK.....",
    "...KBbqqbbbkKKKbBqqbbkK.....",
    "...KBbbbbbbbBBbbbbbbbkK.....",
    "...KBBBBbbbbbbbbbbbbbkK.....",
    "..KBBbbbbbbbbbbWwbbbbkK.....",
    "..KBbbbbbbbbbbbWwbbbbkkK....",
    ".KBbbbbbbbbbbbwWwbbbbbkK....",
    ".KBbbbbbbbbbbbwWwbbbbbkkK...",
    ".KbbbbbbbbbbbwWWwbbbbbkkK...",
    ".KbbbbbbbbseebwWWwbsebkkK...",
    ".KbbbbbbbbeeebwWWWweebkkK...",
    ".KbbbbbbbbiiibwWWWWiiWWwC...",
    ".KbbbbbbbbbbbbwWWWWWWwBnnC..",
    ".KkbbbbbbbbbbkwwWWWWWwnnnC..",
    "KkbbbbbbbbbbkkcwwWWwwcCnCC..",
    "KkkbbbbbbbbkkccwwwwwcCppC...",
    ".KkKkbbkbbkkkcccwwwccCpPC...",
]


def apply(src, dst):
    """Put the hand-drawn head on a generated standing render."""
    g = load_grid(src)
    put(g, 31, 0, HEAD)
    # tidy the old muzzle remains under the new jaw
    put(g, 51, 22, [
        "__CC....",
        "_C......",
        "C.......",
    ])
    save(g, dst)
