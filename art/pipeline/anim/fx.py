"""Small effect sprites, drawn by hand as pixel grids: hearts, sleep z's, water
drops, dirt, a sneeze puff, sparkles, a sweat drop and a bark burst.
(x, y) in stamp() is the top-left corner.
"""
from PIL import Image

C = {
    "K": "#231c22", "P": "#c94f7c", "p": "#ff6da8", "q": "#ffb3cf", "s": "#ffffff",
    "D": "#5a8fc0", "d": "#8fc3e6", "l": "#b9dcf0",          # water: outline, base, light
    "U": "#6b4630", "u": "#96673f", "v": "#c0905a",          # dirt (wood ramp)
    "C": "#b89f86", "c": "#e4d2bd", "w": "#fbf1e2", "W": "#fffaf2",
    "b": "#3b3340", "B": "#5a5060",
    "R": "#9e2f2b", "r": "#d9473b", "o": "#ff8c6e",
}

SPRITES = {
    "heart": [
        ".PP.PP.",
        "PppPqpP",
        "PpppppP",
        ".PpppP.",
        "..PpP..",
        "...P...",
    ],
    "heart_small": [
        "PP.PP",
        "PpPqP",
        ".PpP.",
        "..P..",
    ],
    "z_big": [
        "BBBBB",
        "...B.",
        "..B..",
        ".B...",
        "BBBBB",
    ],
    "z_small": [
        "BBB",
        ".B.",
        "BBB",
    ],
    "drop": [
        ".D.",
        "DlD",
        "DdD",
        ".D.",
    ],
    "drop_small": [
        "D",
        "d",
    ],
    "dirt": [
        "Uu",
        "uv",
    ],
    "dirt_small": [
        "u",
    ],
    "puff": [
        ".CCC..",
        "CwWwCC",
        "CwwwwC",
        ".CCcC.",
    ],
    "puff_small": [
        ".C.",
        "CwC",
        ".C.",
    ],
    "sparkle": [
        "..s..",
        "..s..",
        "ss.ss",
        "..s..",
        "..s..",
    ],
    "sparkle_small": [
        ".s.",
        "s.s",
        ".s.",
    ],
    "sweat": [
        ".D.",
        "DlD",
        ".D.",
    ],
    "bark": [  # three short lines bursting from the mouth
        "..r.",
        "r...",
        "....",
        "rro.",
        "....",
        "r...",
        "..r.",
    ],
    "bow": [  # the named sheep's red bow
        "RR.RR",
        "RrRoR",
        "RR.RR",
    ],
    "note": [
        "..BB",
        "..BB",
        "..B.",
        "BBB.",
        "BBB.",
    ],
}


def _rgba(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def sprite(name) -> Image.Image:
    rows = SPRITES[name]
    im = Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0))
    px = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".":
                px[x, y] = _rgba(C[ch])
    return im


def stamp(img: Image.Image, name: str, x: int, y: int):
    s = sprite(name)
    if -s.width < x < img.width and -s.height < y < img.height:
        img.alpha_composite(s, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
