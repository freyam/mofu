"""Mofu: a dandelion that decided to stay. A ball of soft fluff with a leaf for a hat.

In the launch film the cursor draws it: a crooked circle, a leaf, two feet and a face. Then it shakes itself, and is fluffy.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

import worlds  # noqa: F401  (it knows where the drawing tools are)
from critter import Drawing
from worlds import rgb

FLUFF = ("#a48fb4", "#ead9ea", "#fff6f4", "#ffffff")
LEAF = ("#4f8a56", "#7cc47a", "#a4de98", "#d4f6c4")
PEN, INK = rgb("#ffd35c"), rgb("#a48fb4")
P = {"K": "#2b2030", "W": "#ffffff", "p": "#ffa3b8", "n": "#e0788e"}
W, H, FOOT, AX, R = 44, 42, 38, 22, 11.4  # the picture, the row of its feet, its middle, and how large it is
CY = FOOT - 2 - R


def ball(d, cx, cy, r, soft=1.0):
    """The fluff: tufts of different lengths that lie a little to one side, and none where the feet are."""
    s, n, k = d.shape().oval(cx, cy, r, r * .97), 17, r / 15
    for i in range(n):
        a = 2 * math.pi * (i + .3) / n
        if .3 < a / math.pi < .7:
            continue
        t, out = a + (.16 if not 0 < a < math.pi else -.1 if a < math.pi / 2 else .1), (2.8 + (1.1 if i % 3 == 0 and not 0 < a < math.pi else 0)) * k * soft
        s.limb([(cx + math.cos(a) * r * .84, cy + math.sin(a) * r * .82), (cx + math.cos(t) * (r + out), cy + math.sin(t) * (r + out) * .97)], [4.2 * k, 1.3 * k])
    q = d.part(s, FLUFF, dark=-.3)
    for x, y, side in ((-12, -8, -1), (11.6, -9, 1), (-13, 7, -1), (12.6, 7, 1)):
        x, y = cx + x * k, cy + y * k
        d.part(d.shape().limb([(x, y), (x + side * 1.4 * k, y + 1.4 * k), (x + side * k, y + 3.6 * k)], [.4, .8 * k, .4]), (FLUFF[1],) * 4, line=False, on=[q])


def leaf(d, cx, top, k, tilt=0.0):
    d.move(0, 0, tilt, (cx, top))
    d.part(d.shape().limb([(cx, top + 1), (cx - k, top - 4.6 * k)], [1.1 * k + .2, .9 * k + .2]), LEAF)
    d.part(d.shape().oval(cx + 3.6 * k, top - 5 * k, 4.2 * k, 2.4 * k, -16), LEAF)
    d.part(d.shape().oval(cx - 4.4 * k, top - 4.4 * k, 3 * k, 1.9 * k, 20), LEAF)
    d.move()


def look(d, cx, y, eyes="open", face=3):
    if eyes == "open":
        rows = [".KK.", "KWKK", "KKKK", "KKWK", ".KK."]
        spots = ((cx - 7, y), (cx + 3, y))
    else:
        rows = [".KK.", "K..K"] if eyes == "glad" else ["K..K", ".KK."]
        spots = ((cx - 7, y + 2), (cx + 3, y + 2))
    for at in spots[:face]:
        d.dots(rows, *at, P)
    if face >= 3:
        d.dots(["nn", ".."], cx - 1, y + 4, P)
        d.dots(["K..K", ".KK."], cx - 2, y + 5, P)
        d.dots(["pp"], cx - 9, y + 6, P)
        d.dots(["pp"], cx + 7, y + 6, P)


@lru_cache(None)
def order():
    """The lines as a hand draws them: a circle that is not quite round, a leaf, and two feet."""
    out = []

    def go(pts):
        for (a, b), (c, e) in zip(pts, pts[1:]):
            n = int(max(abs(c - a), abs(e - b)) * 2) + 1
            for i in range(n + 1):
                p = int(round(a + (c - a) * i / n)), int(round(b + (e - b) * i / n))
                if p not in out:
                    out.append(p)
    turn = [-math.pi / 2 + 2 * math.pi * i / 40 for i in range(42)]
    go([(AX + math.cos(a) * (R + .7 * math.sin(3 * a)), CY + math.sin(a) * (R + .6 * math.sin(2 * a + 1))) for a in turn])
    top = CY - R
    go([(AX, top), (AX - 1, top - 4), (AX + 1, top - 6), (AX + 5, top - 6), (AX + 4, top - 3), (AX, top - 3)])
    go([(AX - 1, top - 3), (AX - 5, top - 3), (AX - 4, top - 5), (AX - 1, top - 4)])
    for x in (AX - 4, AX + 4):
        go([(x - 2, FOOT - 1), (x + 2, FOOT - 1), (x + 2, FOOT), (x - 2, FOOT)])
    return out


LINES = len(order())


@lru_cache(None)
def sketch(line, fill, face, shut=False):
    """Still on the paper: only lines, then the colour from below, then the face."""
    d = Drawing(W, H)
    yy, xx = np.mgrid[0:H, 0:W]
    if fill > 0:
        d.px[((xx - AX) ** 2 + (yy - CY) ** 2 < (R - .4) ** 2) & (yy > CY + R - fill * 2 * R)] = (*rgb(FLUFF[2]), 255)
    for x, y in order()[:line]:
        d.px[y, x] = (*(PEN if fill < 1 else rgb(LEAF[0]) if y < CY - R or y >= FOOT - 1 else INK), 255)
    if face:
        look(d, AX, round(CY) - 3, "shut" if shut else "open", face)
    return d.px


@lru_cache(None)
def whole(eyes, step, down, up, wag, soft):
    d = Drawing(W, H)
    for k, x in enumerate((AX - 4.2, AX + 4.2)):
        lift = 1.6 if step == k + 1 else 0
        d.part(d.shape().oval(x, FOOT - .2 - lift + up, 2.9, 1.9), LEAF)
    y = CY + down
    ball(d, AX, y, R + (.4 if down else 0), soft)
    leaf(d, AX, y - R + 1, .8, wag)
    look(d, AX, round(y) - 3, eyes)
    return d.px


def picture(eyes="open", step=0, down=0, up=0, wag=0.0, soft=1.0, line=None, fill=1.0, face=3, shut=False):
    """Answers a picture with alpha, and its anchor. down: into its knees. up: the feet hang, because it is in the air."""
    a = sketch(line, round(fill, 2), face, shut) if line is not None else whole(eyes, step, down, up, round(wag), soft)
    return a, (AX, FOOT)


def pen(line):
    """Where the pen is, seen from the anchor."""
    x, y = order()[min(line, LINES - 1)]
    return x - AX, y - FOOT


def seeds(img, x, y, u, n=14, seed=1, wide=60, wind=10):
    """When it is glad, a few of its seeds fly. u: seconds since then."""
    if not 0 <= u < 4:
        return
    g = np.random.default_rng(seed)
    for k in range(n):
        a, b, late = g.uniform(-1, 1), g.uniform(.4, 1), g.uniform(0, .35)
        t = u - late
        if t < 0 or t > 2.4 + b:
            continue
        s = 1 - math.exp(-t * 1.7)
        px, py = x + a * wide * s + wind * t + 2 * math.sin(t * 3 + k), y - 40 * b * s + 5 * t * t * .5
        for j, row in enumerate(("w.w", ".w.", ".s.")):
            for i, c in enumerate(row):
                q, r = int(px) + i, int(py) + j
                if c != "." and 0 <= q < img.shape[1] and 0 <= r < img.shape[0]:
                    img[r, q] = rgb("#ffffff" if c == "w" else "#cdb98e")
