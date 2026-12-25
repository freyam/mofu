"""Background layers, 256x72, tileable left-right. All shapes wrap around x."""
from __future__ import annotations

import math
import random

import numpy as np

from pix import IDX, R, Canvas, blob, dilate4, ell, ell_normal, light_steps, paint, rect

W, H = 256, 72
GROUND_Y = 56  # lowest pixel row of a standing sprite (character frame y=49)

BAYER2 = np.array([[0, 2], [3, 1]])


def sky():
    """Flat bands with a 3-step ordered dither between them."""
    c = Canvas(W, H, wrap=True)
    A, B, C = IDX["#8fc3e6"], IDX["#b9dcf0"], IDX["#fff4dc"]
    rows = [A] * 12 + [(A, B, 1)] * 2 + [(A, B, 2)] * 2 + [(A, B, 3)] * 2 + [B] * 10 + \
           [(B, C, 1)] * 2 + [(B, C, 2)] * 2 + [(B, C, 3)] * 2
    rows += [C] * (H - len(rows))
    for y, r in enumerate(rows):
        if isinstance(r, tuple):
            lo, hi, lvl = r
            for x in range(W):
                c.a[y, x] = hi if BAYER2[y % 2, x % 2] < lvl else lo
        else:
            c.a[y, :] = r
    return c


def _domes(c, domes, base_y, ramp, hi, lo, fill_to, rz=None):
    # centres sit below the base line, so neighbouring hills meet at a soft angle
    # instead of with vertical sides
    parts = [(cx, base_y + ry * 0.7, rx * 1.2, ry * 1.7, (rz or ry) * 1.4, 0) for cx, rx, ry in domes]
    m, st = blob(c, parts, hi, lo)
    m &= c.Y < base_y
    fill, _, _ = rect(c, 0, int(base_y) - 1, W - 1, fill_to)
    st = np.where(fill & ~m, 2, st)
    m |= fill
    return m, st


def far_hills(fill_to):
    c = Canvas(W, H, wrap=True)
    domes = [(10, 26, 13), (44, 22, 10), (80, 30, 15), (117, 20, 9), (150, 28, 14), (190, 24, 11),
             (226, 30, 16)]
    m, st = _domes(c, domes, 46.0, R["haze"], 0.62, -1.0, fill_to, rz=16)
    # soften the light edge with a one-row checker (dither is fine in the far distance)
    lit = (st == 3) & m
    edge = lit & ~np.roll(lit, 1, axis=0) | lit & ~np.roll(lit, -1, axis=0)
    st = np.where(edge & ((c.X.astype(int) + c.Y.astype(int)) % 2 == 0), 2, st)
    paint(c, m, R["haze"], st, clean=False)
    return c


def near_hills(fill_to):
    c = Canvas(W, H, wrap=True)
    domes = [(18, 30, 14), (64, 26, 10), (108, 34, 13), (156, 30, 16), (204, 28, 11), (242, 24, 12)]
    m, st = _domes(c, domes, 57.0, R["grass"], 0.66, 0.2, fill_to, rz=18)
    paint(c, m, R["grass"], st)
    # little round trees on some crowns
    for tx, small in ((12, False), (24, True), (150, False), (163, True), (108, True), (240, False)):
        top = int(np.argmax(m[:, tx % W]))
        _tree(c, tx, top + 2, small=small)
    # hedges: a few runs of bushes, each run one soft mass with a bumpy top
    rng = random.Random(7)
    for x0, x1 in ((36, 78), (124, 146), (186, 228)):
        parts = []
        x = x0
        while x < x1:
            r = rng.choice((3.0, 3.4, 3.8, 4.2))
            parts.append((x + r, 54.6 - (r - 3.0) * 0.5, r, r * 0.85, r, 0))
            x += int(r * 1.5)
        hm, hst = blob(c, parts, 0.6, 0.15)
        paint(c, hm, R["grass"], hst)
    return c


def _tree(c, x, ground, small=False):
    s = 0.8 if small else 1.0
    trunk, _, _ = rect(c, x, ground - 4, x + 1, ground)
    paint(c, trunk, R["wood"], np.where(c.X - 0.5 < x + 0.5, 2, 1))
    parts = [(x + 1.0, ground - 9 * s, 5.2 * s, 5.0 * s, 5 * s, 2),
             (x - 1.6 * s, ground - 6.4 * s, 3.4 * s, 3.0 * s, 3 * s, 1),
             (x + 3.6 * s, ground - 6.0 * s, 3.2 * s, 2.8 * s, 3 * s, 1)]
    m, st = blob(c, parts, 0.55, 0.1)
    paint(c, m, R["grass"], st)


def _bush(c, x, y, r):
    m, st = blob(c, [(x, y, r, r * 0.85, r, 0)], 0.55, 0.12)
    paint(c, m, R["grass"], st)


def field():
    """The walkable strip: a soft grass line with its top at GROUND_Y."""
    c = Canvas(W, H, wrap=True)
    rng = random.Random(11)
    top = np.full(W, GROUND_Y, int)
    # soft scallops: little rounded tufts on the line, every 7..12 px
    x = 3
    while x < W - 4:
        w = rng.choice((4, 5, 6))
        hgt = rng.choice((1, 1, 2))
        for k in range(w):
            xx = (x + k) % W
            edge = k == 0 or k == w - 1
            top[xx] = GROUND_Y - (1 if (hgt == 2 and edge) else hgt)
        x += w + rng.choice((3, 5, 7, 9))
    for xx in range(W):
        c.a[top[xx]:, xx] = IDX["#8bb85a"]
        c.a[top[xx], xx] = IDX["#c4dd84"]
        if top[xx] < GROUND_Y:  # tuft bodies stay light, a soft rim
            c.a[top[xx]:GROUND_Y, xx] = IDX["#c4dd84"]
    # sparse grass flicks: 3 px "v" marks in a loose staggered grid
    marks = [(0, 0), (1, 1), (2, 0)]
    for row, y in enumerate((60, 64, 68)):
        x = 6 + row * 11
        while x < W:
            jx = rng.choice((-2, -1, 0, 1, 2))
            for dx, dy in marks:
                c.put(x + jx + dx, y + dy, "#5c8f45")
            x += rng.choice((19, 23, 27))
    # a few light glints under the line
    x = 9
    while x < W:
        c.put(x, 58, "#c4dd84")
        c.put(x + 1, 58, "#c4dd84")
        x += rng.choice((29, 37, 41))
    return c, top


def foreground():
    """Grass blades along the bottom 8 px, drawn in front of the characters."""
    c = Canvas(W, H, wrap=True)
    rng = random.Random(5)
    base = 72.6
    for layer, (ramp_st, hmin, hmax, gap) in enumerate(((1, 4.0, 7.5, (3, 4, 5)), (2, 2.5, 5.0, (4, 5, 6)))):
        m = np.zeros((H, W), bool)
        x = 1.0 + layer * 2
        while x < W:
            ln = rng.uniform(hmin, hmax)
            ang = rng.choice((-24, -14, -6, 6, 14, 24))
            a = math.radians(ang)
            cx = x + math.sin(a) * ln / 2
            cy = base - math.cos(a) * ln / 2
            bm, u, v = ell(c, cx, cy, 1.2, ln / 2 + 0.5, ang)
            m |= bm
            x += rng.choice(gap)
        solid, _, _ = rect(c, 0, H - 2, W - 1, H - 1)
        m |= solid
        m &= c.Y > 65
        tone = ramp_st
        st = np.full((H, W), tone, np.int16)
        paint(c, m, R["meadow"], st)
    # blades never rise above y=64: clip any outline that crept up
    c.a[:64, :] = 0
    return c
