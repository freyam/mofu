"""The dolphin: the athlete of the sea, who leaves nobody behind. Wears a lifebuoy."""
import math

import numpy as np

from critter import Drawing, rgb
from joins import tracked
from otter import LINE, water
from samoyed import rim

COAT = ("#24476a", "#4376a6", "#66a2d0", "#a3d3f0")
FAR = ("#1f3f5f", "#35628e", "#4a80ae", "#6299c4")
BELLY = ("#7f9bb6", "#c9dcea", "#eef6fb", "#ffffff")
RING = ("#a8452e", "#e2673f", "#ff8d5c", "#ffc09a")
PALE = ("#a89a94", "#dcd5d0", "#fbf7f2", "#ffffff")
P = {"K": "#16202e", "W": "#ffffff", "b": "#2f5f92", "m": "#24476a", "c": "#ff9fae", "p": "#ff8fa6", "k": "#7c2436", "h": "#cfeaf8", "l": "#bfeef2"}


def at(cx, cy, rx, ry, deg, tilt):
    a, t = math.radians(deg), math.radians(tilt)
    x, y = rx * math.cos(a), ry * math.sin(a)
    return cx + x * math.cos(t) - y * math.sin(t), cy + x * math.sin(t) + y * math.cos(t)


def ring(d, cx, cy, ry, tilt, half, rx=4.6, thick=2.9):
    """A lifebuoy round the body. half: 'back' behind it, 'front' over it."""
    s = d.shape
    span = (95, 265) if half == "back" else (-95, 95)
    n = 12
    pts = [at(cx, cy, rx, ry, span[0] + (span[1] - span[0]) * k / n, tilt) for k in range(n + 1)]
    white = PALE if half == "front" else (PALE[0], PALE[1], PALE[1], PALE[2])
    r = d.part(s().limb(pts, [thick] * len(pts)), white)
    # every second eighth is coloured
    a, b, c, e, f, g = d.back
    red = RING if half == "front" else (RING[0], RING[1], RING[1], RING[2])
    for y, x in zip(*np.where(d.owner == r)):
        px, py = a * (x + .5) + b * (y + .5) + c - cx, e * (x + .5) + f * (y + .5) + g - cy
        t = math.radians(-tilt)
        lx, ly = (px * math.cos(t) - py * math.sin(t)) / rx, (px * math.sin(t) + py * math.cos(t)) / ry
        if int((math.degrees(math.atan2(ly, lx)) + 382) // 45) % 2:
            tone = tuple(int(q) for q in d.px[y, x, :3])
            for p, q in zip(white, red):
                if tone == rgb(p):
                    d.px[y, x, :3] = rgb(q)
                    break


def head(d, X, Y, turn, eyes, mouth, J):
    """Drawn about (54, 32): a high round brow, a short beak, and the smile that never stops."""
    s = d.shape
    d.move(X, Y, turn, J)
    if mouth == "open":
        d.part(s().limb([(60, 40), (66, 43.6)], [3.2, 2]), BELLY)
        d.dots(["kkkkk.", ".kppp."], 61, 38, P)
    beak = d.part(s().limb([(59, 36.4), (65, 37.2), (70, 37)], [5, 3.6, 2.5]), COAT)
    d.part(s().limb([(59, 40), (65, 39.8), (70, 38.8)], [2.6, 1.8, 1]), BELLY, line=False, on=[beak])
    return beak


def face(d, eyes, mouth):
    if eyes == "open":
        d.dots([".KKK.", "KWWKK", "KWKKK", "KKKbK", ".KKK."], 56, 29, P)
    elif eyes == "up":
        d.dots([".KWK.", "KWWKK", "KKKKK", "KKKbK", ".KKK."], 56, 28, P)
    elif eyes == "low":
        d.dots(["KKKKK", "KWKKK", "KKKbK", ".KKK."], 56, 30, P)
    elif eyes == "half":  # one side of her is awake
        d.dots(["KKKKK", ".KWK."], 56, 32, P)
    elif eyes == "happy":
        d.dots([".KKK.", "K...K"], 56, 31, P)
    elif eyes == "tight":
        d.dots(["KK..", "..KK", "KK.."], 57, 30, P)
    else:
        d.dots(["K...K", ".KKK."], 56, 32, P)
    d.dots(["ccc", ".c."], 53, 35, P)
    if mouth != "open":
        d.dots(["m............", "m..........mm", ".mm...mmmmm..", "...mmm......."], 58, 35, P)
    else:
        d.dots(["m........", ".mm......", "...mmmmm."], 58, 35, P)


@tracked
def swims(turn=0.0, eyes="open", mouth="smile", bob=0, fluke=0.0, fin=0.0, x=0, w=80, left=0, i=0, buoy=True, before=None, after=None, wet=True, top=0, leap=None):
    """At the surface: head and back in the air, the tail up behind. leap: (turn, how far, how high) for the whole of her.
    top: rows of sky above the frame."""
    d = Drawing(w, 64 + top)
    X, bob = left + x + 2, bob + top
    if leap:
        d.whole(leap[0], (left + 38, 42 + top), leap[1], -leap[2])
    s = d.shape
    if before:
        d.move(left)
        before(d)
    d.move(X, bob, fluke, (22, 46))
    # the fluke
    d.part(s().poly([(10, 41), (6, 34.6), (1.4, 31), (.8, 26.6), (7.4, 27.4), (12.6, 31.4), (17, 26.4), (23.6, 24.6), (23.4, 29), (19, 33.6), (16, 41)], 1.3), COAT)
    d.move(X, bob)
    if buoy:
        ring(d, 43.6, 41, 14.4, 14, "back")
    # one smooth line from tail to brow
    d.move(X, bob, fluke * .4, (30, 46))
    d.part(s().limb([(12.4, 38), (17, 44.6), (26, 47.6), (34, 46)], [2.6, 4.6, 7.6, 10]), COAT)
    d.move(X, bob)
    body = d.part(s().limb([(24, 47.4), (34, 45.6), (45, 41.6), (53, 34.6)], [7.4, 10.6, 12, 11.4]).oval(55, 32.4, 11, 10.2), COAT, dark=-.3, light=.7)
    d.part(s().limb([(24, 54), (36, 54.6), (48, 51), (56, 44), (63, 40.6)], [2.6, 5, 6.4, 5, 2.4]), BELLY, line=False, on=[body], dark=-.6)
    # the back fin
    d.part(s().poly([(28, 38), (27, 30), (23.4, 24.4), (31, 26), (37, 30), (40, 35.4)], 1.4), COAT)
    head(d, X, bob, turn, eyes, mouth, (50, 38))
    face(d, eyes, mouth)
    if buoy:
        d.move(X, bob)
        ring(d, 43.6, 41, 14.4, 14, "front")
    d.move(X, bob, fin, (47, 49))
    d.part(s().poly([(43, 48), (50, 47.6), (49, 53), (43, 59.6), (38, 61), (40, 54)], 1.4), COAT)
    d.move()
    rim(d, COAT[0], COAT[0], (*COAT, *BELLY))
    d.world = None
    if wet:
        water(d, i, 0, w, LINE + top)
    if after:
        d.move(left, top)
        after(d)
    return d.image()


@tracked
def stands(turn=0.0, eyes="open", mouth="smile", bob=0, lean=0.0, fins=0.0, x=0, w=80, left=0, i=0, buoy=True, after=None, wave=0.0):
    """On the tail: the whole athlete out of the water."""
    d = Drawing(w, 64)
    s = d.shape
    X = left + x
    J = (36, 50)
    d.move(X, bob, lean, J)
    d.part(s().poly([(34, 50), (26, 54), (20, 60), (30, 60), (36, 56), (43, 60), (51, 59), (44, 53), (38, 49)], 1.2), COAT)
    d.move(X, bob, lean - wave, (46, 36))
    d.part(s().poly([(45, 34), (52, 36), (57.6, 42), (56, 45), (49, 42), (44, 38)], 1.2), FAR)
    d.move(X, bob, lean, J)
    if buoy:
        ring(d, 39.6, 30.6, 12.6, 78, "back", 4)
    body = d.part(s().limb([(36, 52), (35.4, 44), (37.4, 34), (41, 24), (44, 17)], [3, 7, 10.4, 10.6, 9.6]), COAT, dark=-.3, light=.7)
    d.part(s().limb([(39.6, 50), (43, 42), (46.6, 32), (50, 22)], [2, 4.4, 5.6, 4]), BELLY, line=False, on=[body], dark=-.6)
    d.part(s().poly([(29, 40), (22, 38), (17.6, 33), (25, 31.4), (31, 32)], 1.3), COAT)
    # the same head, set on top
    keep = (X - 9, bob - 15)
    c, q = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    hx, hy = 41 - J[0], 25 - J[1]
    dx, dy = hx * c - hy * q - hx, hx * q + hy * c - hy
    d.move(keep[0] + dx, keep[1] + dy, turn + lean * .4, (50, 38))
    head(d, keep[0] + dx, keep[1] + dy, turn + lean * .4, eyes, mouth, (50, 38))
    d.part(s().oval(54.6, 32.4, 11, 10.2), COAT, seam=False, line=False, dark=-.4, light=.7)
    d.part(s().limb([(55, 43), (59, 41), (63, 40.4)], [3, 2.6, 2]), BELLY, line=False, dark=-.6)
    face(d, eyes, mouth)
    d.move(X, bob, lean, J)
    if buoy:
        ring(d, 39.6, 30.6, 12.6, 78, "front", 4)
    d.move(X, bob, lean - fins, (34, 37))
    d.part(s().poly([(31, 35), (36.6, 34), (38, 39), (35, 46), (30, 49), (29.6, 42)], 1.3), COAT)
    d.move()
    rim(d, COAT[0], COAT[0], (*COAT, *BELLY, *FAR))
    water(d, i)
    if after:
        d.move(left)
        after(d)
    return d.image()


@tracked
def calf(eyes="open", mouth="smile", turn=0.0, bob=0, fluke=0.0, w=56, h=44, i=0, line=29, d=None, X=0, after=None):
    """The small one: nearly all head."""
    own = d is None
    d = d or Drawing(w, h)
    s = d.shape
    C = ("#3b678f", "#6d9fc9", "#94c4e4", "#c6e6f7")
    d.move(X, bob, fluke, (18, 30))
    d.part(s().poly([(10.4, 27), (7.6, 23), (4, 19.6), (9.6, 19.6), (12.6, 21.8), (16, 18), (20, 17.6), (18, 21.6), (15, 27)], .9), C)
    d.move(X, bob)
    b = d.part(s().limb([(12, 26), (17, 29.6), (25, 29), (33, 24)], [1.8, 4.4, 7, 8.4]).oval(34, 22, 8.8, 7.8), C, dark=-.3, light=.7)
    d.part(s().limb([(20, 34), (28, 34), (35, 29)], [2, 3.6, 3.4]), BELLY, line=False, on=[b], dark=-.6)
    d.part(s().poly([(20, 24), (18.4, 17.6), (24, 18.6), (28, 22)], .9), C)
    d.move(X, bob, turn, (31, 26))
    k = d.part(s().limb([(38, 25.4), (44.6, 25.6)], [3.4, 2]), C)
    d.part(s().limb([(38, 27.8), (44.6, 27)], [1.6, .8]), BELLY, line=False, on=[k])
    if eyes == "open":
        d.dots([".KK.", "KWKK", "KKKK", ".KK."], 35, 19, P)
    elif eyes == "happy":
        d.dots([".KK.", "K..K"], 35, 21, P)
    else:
        d.dots(["K..K", ".KK."], 35, 21, P)
    d.dots(["cc"], 33, 24, P)
    d.dots(["m......", ".mm..mm", "...mm.."], 37, 24, P)
    d.move(X, bob)
    d.part(s().poly([(26, 31), (30.4, 31), (28, 36), (23.6, 37.4)], .8), C)
    d.move()
    rim(d, C[0], C[0], (*C, *BELLY))
    if own:
        water(d, i, 0, w, line)
        if after:
            after(d)
        return d.image()
    return None


@tracked
def saved(eyes="shut", bob=0, i=0, w=56, h=44, line=29, after=None):
    """The calf in the lifebuoy: it can rest now."""
    d = Drawing(w, h)
    d.move(0, bob)
    ring(d, 27, 29.6, 19, 90, "back", 4.4, 2.7)
    keep = Drawing(w, h)
    calf(eyes=eyes, d=keep, bob=bob - 1, turn=4)
    im = keep.px
    on = im[..., 3] > 0
    d.px[on] = im[on]
    d.owner[on] = 99
    d.n = 99
    # what hangs down inside the ring is not to be seen
    d.move(0, bob)
    ring(d, 27, 29.6, 19, 90, "front", 4.4, 2.7)
    d.px[line + bob + 6:, :, 3] = np.where(d.owner[line + bob + 6:] == 99, 0, d.px[line + bob + 6:, :, 3])
    d.move()
    water(d, i, 0, w, line + 4)
    if after:
        after(d)
    return d.image()
