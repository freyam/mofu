"""Props for Moss's meadow. Each function returns a Canvas with .anchor set to the
ground contact pixel (x, lowest row). Frame y=49 of a character = band y=56."""
from __future__ import annotations

import math

import numpy as np

from pix import (IDX, R, Canvas, ascii_sprite, blob, dilate4, ell, ell_normal, light_steps, paint, poly,
                 pts_mask, rect, roll, stair)

WD = R["wood"]


# --- wood bits -------------------------------------------------------------
def _post(c: Canvas, x0, top, ground, inner=3, knob=False):
    """A round-cornered post: inner columns light | base | shadow, lit cap row."""
    m, _, _ = rect(c, x0 + 1, top + 1, x0 + inner, ground - 1)
    col = (c.X - 0.5).astype(int)
    row = (c.Y - 0.5).astype(int)
    st = np.where(col == x0 + 1, 3, np.where(col == x0 + inner, 1, 2))
    st = np.where(row == top + 1, 3, st)
    if knob:  # a round cap one pixel wider, like a fence-post finial
        km, _, _ = rect(c, x0, top, x0 + inner + 1, top + 1)
        m = m | km
        st = np.where(km, np.where(col <= x0 + 1, 3, np.where(col >= x0 + inner, 2, 3)), st)
    paint(c, m, WD, st)
    # a short grain dash in the middle, joined to the shadow column
    mid = x0 + 2
    for y in (top + 6, top + 7):
        if y < ground - 2:
            c.put(mid + (inner - 3), y, WD[1])
    return m


def _rail(c: Canvas, x0, x1, y, grain=()):
    """Two-row rail: lit top row, base row. Ends are left open (they go behind posts)."""
    m, _, _ = rect(c, x0, y, x1, y + 1)
    row = (c.Y - 0.5).astype(int)
    st = np.where(row == y, 3, 2)
    ring = dilate4(m, c.wrap) & ~m
    # outline only above and below, so the ends join seamlessly
    rows_ok = (row == y - 1) | (row == y + 2)
    c.a[ring & rows_ok] = IDX[WD[0]]
    for s in (2, 3):
        c.a[m & (st == s)] = IDX[WD[s]]
    for gx in grain:
        for k in range(3):
            c.put(gx + k, y + 1, WD[1])
    return m


def _slant_rail(c: Canvas, x0, y0, length, drop_every, direction=1, dx=1):
    """A rail going into depth: drops 1 px every `drop_every` columns (clean steps)."""
    top = stair(x0, y0, length, drop_every, direction, thick=1, dx=dx)
    bot = stair(x0, y0 + 1, length, drop_every, direction, thick=1, dx=dx)
    mt, mb = pts_mask(c, top), pts_mask(c, bot)
    m = mt | mb
    st = np.where(mt & ~mb, 3, 2)
    paint(c, m, WD, st)
    return m


def fence_post():
    c = Canvas(5, 18)
    _post(c, 0, 0, 17)
    c.anchor = (2, 17)
    return c


def fence_segment():
    """32 px of two rails, tileable left-right; posts sit on x=0 (and x=32)."""
    c = Canvas(32, 18)
    _rail(c, 0, 31, 4, grain=(6, 21))
    _rail(c, 0, 31, 10, grain=(13, 26))
    c.anchor = (0, 17)
    return c


def gate(open_: bool):
    c = Canvas(32, 24)
    G = 20
    if not open_:
        # diagonal brace first (rails and stiles cover its ends)
        pts = stair(8, 13, 16, 2, -1, thick=2)
        m = pts_mask(c, pts)
        top = pts_mask(c, stair(8, 13, 16, 2, -1, thick=1))
        paint(c, m, WD, np.where(top, 3, 2), clean=False)
        _rail(c, 5, 26, 4, grain=(11,))
        _rail(c, 5, 26, 14, grain=(16,))
        for sx in (6, 24):
            m, _, _ = rect(c, sx, 4, sx + 1, 15)
            col = (c.X - 0.5).astype(int)
            paint(c, m, WD, np.where(col == sx, 3, 2))
        _post(c, 0, 0, G)
        _post(c, 27, 0, G)
    else:
        _post(c, 27, 0, G)
        _post(c, 0, 0, G)
        # the panel swung toward us: rails drop 1 px every 2 columns
        _slant_rail(c, 5, 4, 12, 2)
        _slant_rail(c, 5, 14, 12, 2)
        for sx, dy in ((5, 0), (15, 5)):
            m, _, _ = rect(c, sx, 4 + dy, sx + 1, 15 + dy)
            col = (c.X - 0.5).astype(int)
            paint(c, m, WD, np.where(col == sx, 3, 2))
    c.anchor = (2, G)
    return c


def pen_corner():
    """A fenced corner: a back run to the right and a side run coming toward us
    (down-left, 1 px nearer every 2 columns). Anchor = the corner post."""
    c = Canvas(46, 24)
    G = 17
    _rail(c, 21, 45, 4, grain=(27,))
    _rail(c, 21, 45, 10, grain=(35,))
    _post(c, 41, 0, G)
    _post(c, 16, 0, G)
    _slant_rail(c, 15, 4, 11, 2, 1, dx=-1)
    _slant_rail(c, 15, 10, 11, 2, 1, dx=-1)
    _post(c, 0, 5, G + 5)
    c.anchor = (18, G)
    return c


def pen_sign():
    c = Canvas(16, 18)
    G = 17
    _post(c, 5, 6, G)
    m, _, _ = rect(c, 1, 1, 14, 7)
    row = (c.Y - 0.5).astype(int)
    paint(c, m, WD, np.where(row == 7, 2, 3))
    # a little painted sheep: a wool cloud with a dark face
    for (x, y) in [(7, 3), (8, 3), (9, 3), (6, 4), (7, 4), (8, 4), (9, 4), (10, 4), (7, 5), (8, 5), (9, 5),
                   (6, 5), (10, 5)]:
        c.put(x, y, "#fffdf8")
    for (x, y) in [(5, 4), (5, 3), (4, 4)]:
        c.put(x, y, "#3b3340")
    c.anchor = (7, G)
    return c


# --- the barn --------------------------------------------------------------
def barn():
    W, H = 58, 50
    c = Canvas(W, H)
    G = 47
    gx, eave = 20.5, 25.0
    A, HH, P = 20.6, 23.6, 2.3
    T = 4.6

    def arch(dxs, ys, a, hh):
        t = np.clip(np.abs(dxs) / a, 0, 1)
        top = eave - hh * (1 - t ** P) ** (1 / P)
        return (np.abs(dxs) <= a) & (ys >= top) & (ys <= eave)

    X, Y = c.X, c.Y
    outer = arch(X - gx, Y, A, HH)
    inner = arch(X - gx, Y, A - T, HH - T)
    # the side of the barrel roof: the arch pushed back to the right
    side_roof = np.zeros_like(outer)
    seams = np.zeros_like(outer)
    for s in np.arange(0, 16.01, 0.25):
        side_roof |= arch(X - gx - s, Y, A, HH)
    for s in (8.0,):
        a_s = arch(X - gx - s, Y, A, HH)
        right, above = roll(a_s, -1, 0, False), roll(a_s, 0, 1, False)
        edge = a_s & ~(right & above)
        seams |= edge & (X > gx + s + 1) & (Y > 12)
    side_roof &= ~outer
    # side roof tones by height on the barrel: lit crown, base, shaded skirt
    tt = (eave - Y) / HH
    st = np.where(tt > 0.9, 3, np.where(tt > 0.42, 2, 1))
    paint(c, side_roof, R["red"], st)
    sm = seams & side_roof
    c.a[sm & (st >= 2)] = IDX["#9e2f2b"]
    c.a[sm & (st == 1)] = IDX["#6e2228"]

    # side wall in shade
    sw, _, _ = rect(c, 37, 25, 52, G - 1)
    col = (X - 0.5).astype(int)
    row = (Y - 0.5).astype(int)
    st = np.where(row <= 26, 0, 1)
    st = np.where((st == 1) & np.isin(col, (41, 45, 49)), 0, st)
    paint(c, sw, WD, st)
    # side window
    _window(c, 43, 30)

    # front wall + gable
    front, _, _ = rect(c, 4, 25, 36, G - 1)
    front |= inner
    st = np.full((H, W), 2, np.int16)
    planks = np.isin(col, (8, 12, 16, 24, 28, 32))
    st = np.where(planks, 1, st)
    # the roof casts a soft shadow down-right onto the gable
    band = outer & ~inner
    sh = np.zeros_like(band)
    sh[2:, 1:] = band[:-2, :-1]
    st = np.where(sh & front & ~band, np.where(planks, 0, 1), st)
    paint(c, front, WD, st)
    # cream corner boards
    for x0, tones in ((4, ("#fffaf2", "#fbf1e2")), (35, ("#fbf1e2", "#e4d2bd"))):
        for y in range(25, G):
            c.put(x0, y, tones[0])
            c.put(x0 + 1, y, tones[1])

    # roof band (the round gable edge)
    dxs = (X - gx) / A
    dys = (Y - eave) / HH
    n = np.sqrt(dxs ** 2 + dys ** 2) + 1e-9
    i = (dxs / n) * -0.35 + (dys / n) * -0.8
    st = np.where(i > 0.8, 3, np.where(i > -0.1, 2, 1))
    paint(c, band, R["red"], st)
    # cream trim on the inside of the band
    trim = band & (dilate4(inner) & ~inner)
    trim_lit = trim & (X < gx + 4)
    c.a[trim & ~trim_lit] = IDX["#e4d2bd"]
    c.a[trim_lit] = IDX["#fbf1e2"]

    # hay loft: a cream frame, a dark opening, hay spilling over the sill
    lm, _, _ = rect(c, 17, 10, 23, 16)
    paint(c, lm, R["cream"], 0, outline=False)
    om, _, _ = rect(c, 18, 11, 22, 15)
    c.a[om] = IDX["#3b3340"]
    hay = [(18, 14), (19, 14), (20, 14), (21, 14), (22, 14), (18, 15), (19, 15), (20, 15), (21, 15), (22, 15),
           (19, 13), (20, 13), (21, 13), (20, 12)]
    for (x, y) in hay:
        c.put(x, y, "#ffc94d")
    for (x, y) in [(19, 13), (20, 12), (18, 14)]:
        c.put(x, y, "#ffe89a")
    for (x, y) in [(22, 15), (21, 15)]:
        c.put(x, y, "#d98f2e")
    for x in range(17, 24):  # sill, lit
        c.put(x, 16, "#fffaf2")
    for y in range(10, 16):
        c.put(17, y, "#fffaf2")
        c.put(23, y, "#e4d2bd")
    for x in range(17, 24):
        c.put(x, 10, "#fbf1e2")

    # big double door with cream X bracing
    _door(c, 13, 32, G)
    _window(c, 7, 30)
    _window(c, 29, 30)
    c.anchor = (20, G)
    return c


def _window(c: Canvas, x0, y0):
    """5x5: cream frame, 3x3 glass with a 2 px glint (glass colours glow at night)."""
    for x in range(x0, x0 + 5):
        c.put(x, y0, "#fbf1e2")
        c.put(x, y0 + 4, "#e4d2bd")
    for y in range(y0, y0 + 5):
        c.put(x0, y, "#fbf1e2")
        c.put(x0 + 4, y, "#e4d2bd")
    c.put(x0, y0 + 4, "#fbf1e2")
    for y in range(y0 + 1, y0 + 4):
        for x in range(x0 + 1, x0 + 4):
            c.put(x, y, "#55698a")
    c.put(x0 + 1, y0 + 1, "#a8bfd6")
    c.put(x0 + 2, y0 + 1, "#a8bfd6")
    c.put(x0 + 1, y0 + 2, "#a8bfd6")


def _door(c: Canvas, x0, y0, G):
    w = 15
    for y in range(y0, G):
        for x in range(x0, x0 + w):
            c.put(x, y, "#6b4630")
    # frame
    for x in range(x0, x0 + w):
        c.put(x, y0, "#fbf1e2")
    for y in range(y0, G):
        c.put(x0, y, "#fbf1e2")
        c.put(x0 + w - 1, y, "#e4d2bd")
        c.put(x0 + 7, y, "#fbf1e2")
    # X on each leaf: 6 wide, 12 tall, 2 rows per column
    for lx in (x0 + 1, x0 + 8):
        for i in range(12):
            y = y0 + 1 + i
            c.put(lx + i // 2, y, "#e4d2bd")
            c.put(lx + 5 - i // 2, y, "#e4d2bd")
        # leaf panels lit on the upper left
        for y in range(y0 + 1, G):
            if c.get(lx, y) == "#6b4630":
                c.put(lx, y, "#96673f")
    for x in range(x0, x0 + w):
        c.put(x, G - 1, "#96673f" if x not in (x0, x0 + 7, x0 + w - 1) else c.get(x, G - 1))


# --- windmill ----------------------------------------------------------------
HUB = (15, 19)  # pivot pixel in the windmill body sprite (before trim)


def windmill():
    c = Canvas(31, 58)
    G = 57
    cx = 15.5
    # tower: a soft taper, cream, lit on the left
    top, bot = 21.0, 57.0
    pts = [(cx - 5.2, top), (cx + 5.2, top), (cx + 9.2, bot), (cx - 9.2, bot)]
    m = poly(c, pts)
    hw = 5.2 + (c.Y - top) / (bot - top) * 4.0
    u = (c.X - cx) / hw
    st = np.where(u < -0.45, 3, np.where(u > 0.42, 1, 2))
    paint(c, m, R["cream"], st)
    # a wooden band under the cap
    bm, _, _ = rect(c, 10, 22, 20, 23)
    paint(c, bm & m, WD, np.where((c.X - 0.5) < 12, 3, np.where((c.X - 0.5) > 18, 1, 2)), outline=False)
    # round window below the sails (glass glows at night)
    wy = 37
    for (x, y) in [(15, 0), (16, 0), (14, 1), (15, 1), (16, 1), (17, 1), (14, 2), (15, 2), (16, 2),
                   (17, 2), (15, 3), (16, 3)]:
        c.put(x, wy + y, "#55698a")
    for (x, y) in [(15, 1), (15, 0), (14, 1)]:
        c.put(x, wy + y, "#a8bfd6")
    for (x, y) in [(14, 0), (17, 0), (13, 1), (18, 1), (13, 2), (18, 2), (14, 3), (17, 3), (15, -1),
                   (16, -1), (15, 4), (16, 4)]:
        c.put(x, wy + y, "#b89f86")
    # arched wooden door
    dm = (np.abs(c.X - cx) <= 3.0) & (c.Y > 48) & (c.Y < G + 0.5)
    arc, _, _ = ell(c, cx, 49.0, 3.0, 2.6)
    dm |= arc & (c.Y <= 49.5)
    col = (c.X - 0.5).astype(int)
    paint(c, dm, WD, np.where(col <= 13, 2, 1), outline=True, only_clear=False)
    for y in range(48, G):
        c.put(15, y, WD[0]) if y > 49 else None
    # cap: a round wooden dome
    cm, u, v = ell(c, cx, 21.0, 8.0, 6.4)
    cm &= c.Y <= 22.0
    nx, ny, nz = ell_normal(u, v, 8.0, 6.4, 6.0)
    paint(c, cm, WD, light_steps(nx, ny, nz, 0.62, 0.15))
    c.anchor = (15, G)
    return c


def blades(angle_deg):
    """Four round paddle sails on a hub. Pivot = pixel (15, 15)."""
    c = Canvas(31, 31)
    cx = cy = 15.5
    for k in range(4):
        th = math.radians(angle_deg + 90 * k)
        px, py = cx + 8.6 * math.cos(th), cy + 8.6 * math.sin(th)
        m, u, v = ell(c, px, py, 6.0, 2.9, angle_deg + 90 * k)
        nx, ny, nz = ell_normal(u, v, 6.0, 2.9, 2.2, angle_deg + 90 * k)
        st = light_steps(nx, ny, nz, 0.6, 0.05)
        # the wooden spar along the leading edge of each sail
        spar = m & (v > 0.35) & (v < 1.0) & (u > -0.95)
        paint(c, m, R["cream"], st)
        c.a[spar & (np.abs(v) > 0.55)] = IDX[WD[2]]
    hm, u, v = ell(c, cx, cy, 2.7, 2.7)
    nx, ny, nz = ell_normal(u, v, 2.7, 2.7, 2.7)
    paint(c, hm, WD, light_steps(nx, ny, nz, 0.6, 0.1))
    c.anchor = (15, 15)
    return c


# --- far versions: the barn and the windmill across the meadow ----------------
# Drawn for the near-hills ridge (parallax 0.35), about half the close-up size,
# with fewer details so they stay quiet behind a 49 px dog.
def barn_far():
    """The barrel-roof barn seen from far: front gable, shaded side, loft, door, three windows."""
    W, H = 33, 29
    c = Canvas(W, H)
    G = 27
    gx, eave = 12.5, 13.0
    A, HH, P, T = 11.6, 12.0, 2.3, 3.0

    def arch(dxs, ys, a, hh):
        t = np.clip(np.abs(dxs) / a, 0, 1)
        top = eave - hh * (1 - t ** P) ** (1 / P)
        return (np.abs(dxs) <= a) & (ys >= top) & (ys <= eave)

    X, Y = c.X, c.Y
    col = (X - 0.5).astype(int)
    row = (Y - 0.5).astype(int)
    outer = arch(X - gx, Y, A, HH)
    inner = arch(X - gx, Y, A - T, HH - T)
    # the side of the barrel roof: the arch pushed back to the right, one seam
    side_roof = np.zeros_like(outer)
    for s in np.arange(0, 7.01, 0.25):
        side_roof |= arch(X - gx - s, Y, A, HH)
    a_s = arch(X - gx - 4.0, Y, A, HH)
    seam = a_s & ~(roll(a_s, -1, 0, False) & roll(a_s, 0, 1, False)) & (X > gx + 5.0) & (Y > 4)
    side_roof &= ~outer
    tt = (eave - Y) / HH
    st = np.where(tt > 0.88, 3, np.where(tt > 0.4, 2, 1))
    paint(c, side_roof, R["red"], st)
    sm = seam & side_roof
    c.a[sm & (st >= 2)] = IDX["#9e2f2b"]
    c.a[sm & (st == 1)] = IDX["#6e2228"]

    # side wall in shade, a dark row under the eave
    sw, _, _ = rect(c, 23, 13, 29, G - 1)
    paint(c, sw, WD, np.where(row <= 13, 0, 1))
    _window_far(c, 24, 16)

    # front wall + gable, two plank lines
    front, _, _ = rect(c, 2, 13, 22, G - 1)
    front |= inner
    st = np.where(np.isin(col, (8, 16)), 1, 2)
    band = outer & ~inner
    sh = np.zeros_like(band)
    sh[2:, 1:] = band[:-2, :-1]
    st = np.where(sh & front & ~band, np.where(np.isin(col, (8, 16)), 0, 1), st)
    paint(c, front, WD, st)
    for y in range(13, G):  # cream corner boards
        c.put(2, y, "#fffaf2")
        c.put(22, y, "#e4d2bd")

    # roof band (the round gable edge) with its cream trim
    dxs = (X - gx) / A
    dys = (Y - eave) / HH
    n = np.sqrt(dxs ** 2 + dys ** 2) + 1e-9
    i = (dxs / n) * -0.35 + (dys / n) * -0.8
    st = np.where(i > 0.8, 3, np.where(i > -0.1, 2, 1))
    paint(c, band, R["red"], st)
    trim = band & (dilate4(inner) & ~inner)
    c.a[trim & (X >= gx + 3)] = IDX["#e4d2bd"]
    c.a[trim & (X < gx + 3)] = IDX["#fbf1e2"]

    # hay loft: cream frame, dark opening, a heap of hay
    for x in range(10, 15):
        c.put(x, 6, "#fbf1e2")
        c.put(x, 10, "#fffaf2")
    for y in range(6, 11):
        c.put(10, y, "#fffaf2")
        c.put(14, y, "#e4d2bd")
    for x in range(11, 14):
        c.put(x, 7, "#3b3340")
        c.put(x, 8, "#3b3340")
        c.put(x, 9, "#ffc94d")
    c.put(12, 8, "#ffc94d")

    # door: cream frame, dark leaves with the cream X brace of the close-up barn
    for x in range(9, 16):
        c.put(x, 20, "#fbf1e2")
    for y in range(20, G):
        c.put(9, y, "#fbf1e2")
        c.put(15, y, "#e4d2bd")
        for x in range(10, 15):
            if y > 20:
                c.put(x, y, "#6b4630")
    for (x, y) in [(10, 21), (14, 21), (11, 22), (13, 22), (12, 23), (12, 24), (11, 25), (13, 25), (10, 26),
                   (14, 26)]:
        c.put(x, y, "#e4d2bd")
    _window_far(c, 4, 16)
    _window_far(c, 17, 16)
    c.anchor = (12, G)
    return c


def _window_far(c: Canvas, x0, y0):
    """4x4: cream frame, 2x2 glass (glint row over dark row; glass glows at night)."""
    for k in range(4):
        c.put(x0 + k, y0, "#fbf1e2")
        c.put(x0, y0 + k, "#fbf1e2")
        c.put(x0 + 3, y0 + k, "#e4d2bd")
        c.put(x0 + k, y0 + 3, "#e4d2bd")
    c.put(x0, y0 + 3, "#fbf1e2")
    c.put(x0 + 1, y0 + 1, "#a8bfd6")
    c.put(x0 + 2, y0 + 1, "#a8bfd6")
    c.put(x0 + 1, y0 + 2, "#55698a")
    c.put(x0 + 2, y0 + 2, "#55698a")


HUB_FAR = (10, 6)  # pivot pixel in the windmill_far body sprite (before trim)


def windmill_far():
    """The windmill seen from far: tapered cream tower, round cap, porthole, arched door."""
    c = Canvas(21, 30)
    G = 28
    cx = 10.5
    top, bot = 8.0, float(G)
    m = poly(c, [(cx - 3.4, top), (cx + 3.4, top), (cx + 5.6, bot), (cx - 5.6, bot)])
    hw = 3.4 + (c.Y - top) / (bot - top) * 2.2
    u = (c.X - cx) / hw
    paint(c, m, R["cream"], np.where(u < -0.4, 3, np.where(u > 0.45, 1, 2)))
    # round window (glass glows at night)
    wy = 18  # below the reach of the sails
    for x in (9, 10, 11):
        c.put(x, wy - 1, "#b89f86")
        c.put(x, wy + 2, "#b89f86")
        c.put(x, wy + 1, "#55698a")
    for y in (wy, wy + 1):
        c.put(8, y, "#b89f86")
        c.put(12, y, "#b89f86")
    c.put(9, wy, "#a8bfd6")
    c.put(10, wy, "#a8bfd6")
    c.put(11, wy, "#55698a")
    # arched wooden door
    dm = pts_mask(c, [(10, 23)] + [(x, y) for x in (9, 10, 11) for y in range(24, G)])
    paint(c, dm, WD, np.where((c.X - 0.5).astype(int) == 9, 2, 1), clean=False)
    # cap: a round wooden dome
    cm, u, v = ell(c, cx, 8.6, 4.9, 4.4)
    cm &= c.Y <= 9.0
    nx, ny, nz = ell_normal(u, v, 4.9, 4.4, 4.0)
    paint(c, cm, WD, light_steps(nx, ny, nz, 0.62, 0.15))
    c.anchor = (10, G)
    return c


def blades_far(angle_deg):
    """Four small paddle sails on a hub, radius ~8.7. Pivot = pixel (9, 9) of a 19x19 frame."""
    c = Canvas(19, 19)
    cx = cy = 9.5
    m0 = None
    for k in range(4):
        a = angle_deg + 90 * k
        th = math.radians(a)
        px, py = cx + 5.0 * math.cos(th), cy + 5.0 * math.sin(th)
        m, u, v = ell(c, px, py, 3.7, 1.8, a)
        # every sail takes the pixel shape of the first one, turned by 90 degrees, so the
        # four are equal at odd angles too; the shading still comes from each sail's own normals
        if m0 is None:
            m0 = m
        else:
            m = max((np.rot90(m0, q) for q in (1, 2, 3)), key=lambda r: int((r & m).sum()))
        nx, ny, nz = ell_normal(u, v, 3.7, 1.8, 1.5, a)
        paint(c, m, R["cream"], light_steps(nx, ny, nz, 0.6, 0.05))
    hm, u, v = ell(c, cx, cy, 1.7, 1.7)
    nx, ny, nz = ell_normal(u, v, 1.7, 1.7, 1.7)
    paint(c, hm, WD, light_steps(nx, ny, nz, 0.6, 0.1))
    c.anchor = (9, 9)
    return c


# --- small things ------------------------------------------------------------
def stick():
    c = Canvas(14, 5)
    a, _, _ = rect(c, 1, 2, 6, 3)
    b, _, _ = rect(c, 6, 1, 12, 2)
    nub = pts_mask(c, [(4, 1)])
    m = a | b | nub
    row = (c.Y - 0.5).astype(int)
    col = (c.X - 0.5).astype(int)
    top = (row == 2) & (col <= 6) | (row == 1) & (col >= 6) | nub
    paint(c, m, WD, np.where(top, 3, 2))
    c.put(12, 1, WD[2])
    c.put(12, 2, WD[1])
    c.put(11, 2, WD[1])
    c.anchor = (6, 4)
    return c


def ball():
    rows = [".oooo.",
            "oLLBBo",
            "oLBBBo",
            "oBBBSo",
            "oBBSSo",
            ".oooo."]
    c = ascii_sprite(rows, {"o": "#6e2228", "L": "#ff8c6e", "B": "#d9473b", "S": "#9e2f2b"})
    c.anchor = (3, 5)
    return c


def water_bowl():
    rows = ["..oooooooo..",
            ".oRwwwwwwRo.",
            "oRwWWwwwwwSo",
            "oRRRRRRRRSSo",
            ".obbbbbbsso.",
            "..oooooooo.."]
    c = ascii_sprite(rows, {"o": "#b89f86", "R": "#fffdf8", "b": "#ece6dd", "s": "#c9bfb4", "S": "#ece6dd",
                            "w": "#8fc3e6", "W": "#b9dcf0", "d": "#5e94c4"})
    # back wall of the bowl inside, in shade: a row of the water outline tone
    for x in range(3, 9):
        c.put(x, 1, "#5e94c4")
    c.anchor = (6, 5)
    return c


def food_bowl():
    rows = ["....kkkk....",
            "..kKKkkkkk..",
            ".oKkkkkkddo.",
            "oRkddkkkkkSo",
            "oRRRRRRRRSSo",
            ".obbbbbbsso.",
            "..oooooooo.."]
    c = ascii_sprite(rows, {"o": "#c94f7c", "R": "#ffb3cf", "b": "#ff6da8", "s": "#c94f7c", "S": "#ff6da8",
                            "k": "#96673f", "K": "#c0905a", "d": "#6b4630"})
    # kibble heap outline on top
    for (x, y) in [(3, 0), (8, 0), (2, 1), (9, 1)]:
        c.put(x, y, "#6b4630")
    for (x, y) in [(4, 0), (5, 0), (6, 0), (7, 0)]:
        c.put(x, y, "#6b4630")
    c.put(5, 1, "#c0905a")
    c.put(4, 1, "#c0905a")
    c.put(3, 1, "#c0905a")
    c.anchor = (6, 6)
    return c


def sign_board():
    c = Canvas(28, 22)
    G = 21
    _post(c, 11, 12, G, inner=4)
    m, _, _ = rect(c, 1, 1, 26, 13)
    row = (c.Y - 0.5).astype(int)
    col = (c.X - 0.5).astype(int)
    st = np.where((row == 1) | (col == 1), 3, np.where((row == 13) | (col == 26), 1, 2))
    paint(c, m, WD, st)
    face, _, _ = rect(c, 3, 3, 24, 11)
    c.a[face] = IDX["#fbf1e2"]
    # inset shadow on the top and left inner edges
    for x in range(3, 25):
        c.put(x, 3, "#e4d2bd")
    for y in range(3, 12):
        c.put(3, y, "#e4d2bd")
    c.anchor = (13, G)
    c.text_area = (4, 4, 21, 8)  # x, y, w, h of the clean face
    return c


def tuft(variant):
    """Soft pointed blades from a shared base: (base x, half width, tip x, tip y)."""
    specs = {
        0: [(4.0, 1.6, 2.2, 2.6), (6.5, 1.8, 6.8, 0.6), (9.0, 1.6, 10.8, 2.8)],
        1: [(3.5, 1.5, 1.6, 3.6), (6.0, 1.7, 5.0, 1.0), (8.5, 1.7, 9.4, 0.8), (11.0, 1.5, 12.9, 3.4)],
        2: [(4.0, 1.6, 2.6, 2.2), (6.6, 1.6, 7.6, 1.4)],
    }[variant]
    G = 7
    c = Canvas(15, G + 1)
    m = np.zeros((c.h, c.w), bool)
    lit = np.zeros_like(m)
    for bx, hw, tx, ty in specs:
        tri = poly(c, [(bx - hw, G + 1.0), (bx + hw, G + 1.0), (tx, ty)])
        m |= tri
        # the left half of each blade catches the light
        t = np.clip((G + 1.0 - c.Y) / (G + 1.0 - ty), 0, 1)
        mid = bx + (tx - bx) * t
        lit |= tri & (c.X < mid)
    st = np.where(lit, 3, 2)
    paint(c, m, R["meadow"][:1] + R["grass"][1:], st)
    c.anchor = (int(round(sum(s[0] for s in specs) / len(specs))), G)
    return c


def flower(kind):
    pet = {"white": ("#b89f86", "#fffdf8", "#ece6dd", "#ffc94d"),
           "pink": ("#c94f7c", "#ffb3cf", "#ff6da8", "#ffc94d"),
           "yellow": ("#d98f2e", "#ffe89a", "#ffc94d", "#96673f")}[kind]
    o, lt, bs, ce = pet
    rows = ["..o..",
            ".oLo.",
            "oLCBo",
            ".oBo.",
            "..s..",
            ".ls..",
            "..s.."]
    c = ascii_sprite(rows, {"o": o, "L": lt, "B": bs, "C": ce, "s": "#3e6b3a", "l": "#5c8f45"})
    c.anchor = (2, 6)
    return c


def pebble():
    rows = [".oooo.",
            "oRRbbo",
            "obbsso",
            ".oooo."]
    c = ascii_sprite(rows, {"o": "#b89f86", "R": "#fffdf8", "b": "#ece6dd", "s": "#c9bfb4"})
    c.anchor = (3, 3)
    return c


def dirt_mound():
    c = Canvas(16, 8)
    G = 7
    m, st = blob(c, [(8.0, 8.0, 5.8, 4.6, 4.0, 0), (5.6, 5.4, 2.4, 2.2, 2.0, 2.5), (10.2, 5.8, 2.6, 2.2, 2.0, 2.0),
                     (3.0, 7.6, 2.6, 2.0, 2.0, 0.5), (13.0, 7.6, 2.4, 1.8, 2.0, 0.5)], 0.6, 0.05)
    m &= c.Y < G + 0.5
    paint(c, m, WD, st)
    c.a[c.Y > G + 0.5] = 0
    # two little clods that rolled off
    for (x, y) in [(0, 7), (15, 7)]:
        c.put(x, y, WD[0])
    c.anchor = (8, G)
    return c


def dug_hole():
    c = Canvas(16, 6)
    G = 4
    rim, u, v = ell(c, 8.0, 3.0, 7.4, 2.6)
    nx, ny, nz = ell_normal(u, v, 7.4, 2.6, 2.0)
    paint(c, rim, WD, np.where(v < 0, 3, 2))
    hole, u2, v2 = ell(c, 8.0, 3.2, 5.6, 1.7)
    c.a[hole] = IDX["#2e2630"]
    c.a[hole & (v2 < -0.15)] = IDX["#4a3026"]  # the far inner wall, in shade
    c.anchor = (8, G)
    return c


def cloud(size):
    # puffs: (x, y, r, z). Back puffs sit high, front puffs low and nearer,
    # so every puff gets its own shaded lower-right crescent.
    specs = {
        "s": (19, 10, [(9.6, 4.6, 3.9, 0), (5.4, 6.6, 3.2, 2), (13.6, 6.6, 3.0, 2)], 8.6),
        "m": (27, 13, [(10.4, 5.2, 4.6, 0), (16.6, 5.0, 4.2, 0), (5.6, 8.2, 3.6, 3), (12.6, 8.8, 3.8, 4),
                       (20.8, 8.4, 3.6, 3)], 11.6),
        "l": (39, 16, [(13.0, 6.6, 5.4, 0), (21.4, 5.4, 6.0, 0), (28.6, 7.4, 4.6, 0), (6.6, 10.2, 4.2, 4),
                       (14.6, 11.0, 4.6, 5), (23.0, 10.8, 4.6, 5), (31.4, 10.6, 4.0, 4)], 14.6),
    }[size]
    w, h, puffs, bottom = specs
    c = Canvas(w, h)
    parts = [(x, y, r, r, r, z) for x, y, r, z in puffs]
    m, st = blob(c, parts, 2.0, 0.28)  # two tones: white, and blue-grey shade
    m &= c.Y < bottom
    st = np.where(c.Y > bottom - 1.0, 1, st)
    paint(c, m, R["cloud"], st)
    c.anchor = None
    return c


def sun():
    c = Canvas(15, 15)
    m, u, v = ell(c, 7.5, 7.5, 6.3, 6.3)
    nx, ny, nz = ell_normal(u, v, 6.3, 6.3, 6.3)
    st = light_steps(nx, ny, nz, 0.66, -2)
    paint(c, m, R["sun"], st)
    return c


def moon():
    c = Canvas(13, 13)
    a, u, v = ell(c, 6.5, 6.5, 5.7, 5.7)
    b, _, _ = ell(c, 9.0, 5.0, 4.2, 4.2)
    m = a & ~b
    st = np.where(u < -0.35, 3, 2)
    paint(c, m, R["moon"], st)
    return c


def stars():
    W_, C_, D_ = "#ffffff", "#fff4dc", "#ffe89a"
    f0 = ascii_sprite([".....", ".....", "..C..", ".....", "....."], {"C": C_})
    f1 = ascii_sprite([".....", "..c..", ".cWc.", "..c..", "....."], {"c": D_, "W": W_})
    f2 = ascii_sprite(["..d..", "..c..", "dcWcd", "..c..", "..d.."], {"c": C_, "W": W_, "d": D_})
    return [f0, f1, f2]
