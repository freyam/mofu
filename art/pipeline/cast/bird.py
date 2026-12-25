"""The bird: small, loud and not afraid. Wears flying goggles."""
import math

from critter import Drawing
from joins import tracked
from samoyed import rim

PINK = ("#8a2a58", "#cc4c84", "#f277a6", "#ffb3cc")
SUN = ("#b06a1a", "#f0a836", "#ffd05a", "#ffec9e")
SEA = ("#125f74", "#1f94a4", "#3cc4c4", "#92ecdc")
BLUE = ("#27408a", "#3a62bc", "#5b8ee4", "#9cc2fa")
VIOLET = ("#4c2c84", "#7348b4", "#9a72dc", "#c8aaf6")
BEAK = ("#8f4412", "#e07c1e", "#ffa63c", "#ffd28a")
LEG = BEAK
BRASS = ("#5c4020", "#a87a34", "#dcae54", "#ffe4a0")
STRAP = ("#3a2620", "#5c4020", "#7a5642", "#7a5642")
SKY = ("#6fc0e4", "#6fc0e4", "#a8e4f8", "#ffffff")
FUR = ("#c2497f", *PINK[1:])
FACE = ("#d98a9c", "#ffd9d0", "#fff0e6", "#ffffff")
P = {"K": "#2a1422", "W": "#ffffff", "b": "#8a3c5c", "c": "#ff9a86", "k": "#7c2436", "p": "#ff8fa6", "n": "#fff6d8", "N": "#ffd05a"}


def feather(s, x, y, long, deg, wide=3.4, bend=0.0):
    """A broad soft feather with a round end."""
    a, b = math.radians(deg), math.radians(deg + bend)
    mid = (x + math.cos(a) * long * .5, y + math.sin(a) * long * .5)
    tip = (mid[0] + math.cos(b) * long * .5, mid[1] + math.sin(b) * long * .5)
    return s.limb([(x, y), mid, tip], [wide * .55, wide, wide * .8])


def tail(d, x, y, deg, spread=1.0, long_=1.0):
    for ramp, a, long in ((VIOLET, 17, 21), (SEA, -17, 19), (BLUE, 0, 24)):
        d.part(feather(d.shape(), x, y, long * long_, deg + a * spread, 4, 6), ramp)


def wing(d, x, y, deg=0.0, open_=0.0, far=False):
    """At her side when it is shut, three rows of broad feathers when it is open. (x, y) is the shoulder."""
    keep = d.dx, d.dy
    dim = lambda r: (r[0], r[0], r[1], r[2]) if far else r  # noqa: E731
    d.move(keep[0] + x, keep[1] + y, deg, (0, 0))
    if open_ < .3:
        d.part(d.shape().limb([(0, 0), (-8, 5), (-17, 9)], [5, 6.4, 2.4]).oval(-6, 4, 9, 7, 24), dim(VIOLET))
        d.part(d.shape().limb([(0, 0), (-7, 3), (-13.6, 5.6)], [5, 6, 2.6]).oval(-5, 2.4, 8, 6.2, 20), dim(BLUE))
    else:
        for ramp, n, r, wide in ((VIOLET, 5, 24 * open_, 3.9), (BLUE, 4, 17.6 * open_, 4)):
            for k in range(n):
                a = 180 + (k - (n - 1) / 2) * 15
                d.part(feather(d.shape(), -2, 0, r + 1.6 * k * (1 if n == 5 else .6), a, wide, -8), dim(ramp))
    d.part(d.shape().oval(-3.6, 1, 7.6, 6).poly([(-7, -3), (-12, -2), (-9.6, .6), (-13, 3), (-9.4, 4), (-10.6, 7.4), (-6, 6.4), (-4, 9), (0, 5)], .5), dim(SEA))
    d.move(*keep)


def goggles(d, up=0):
    """On her brow, where the brave keep them."""
    s = d.shape
    d.part(s().limb([(34.6, 23), (39, 17), (47, 14), (57, 14)], [1.3, 1.5, 1.4, 1.1]), STRAP)
    for x, y, rx, ry in ((50, 14, 4.8, 4.2), (58.6, 14.4, 3, 3.7)):
        d.part(s().oval(x, y - up, rx, ry), BRASS)
        d.part(s().oval(x, y - up, rx - 1.7, ry - 1.7), SKY, line=False, depth=.4)
    d.dots(["W.", ".W"], 48, int(12 - up), P)
    d.dots(["W"], 58, int(13 - up), P)


def head(d, X, Y, turn, eyes, beak, crest=0.0, wears=True, slip=0):
    s = d.shape
    J = (45, 32)
    d.move(X, Y, turn, J)
    # the crest: a wild tuft, swept back
    d.move(X, Y, turn - crest, (45, 20))
    for ramp, pts in ((VIOLET, [(35, 22), (28, 16.6), (33.4, 16.6), (29, 9), (36, 11.4), (37, 6), (43, 14), (42, 22)]), (SEA, [(38, 19), (34.4, 9.6), (39.4, 10.6), (39.6, 3), (44.6, 8), (47.4, 14), (46, 20)]), (SUN, [(42, 17), (42.6, 7), (46, 8.4), (49.6, 2.4), (51, 9), (54.6, 7.6), (54, 14), (50, 19)])):
        d.part(s().poly(pts, .7), ramp)
    d.move(X, Y, turn, J)
    d.part(s().oval(47, 25, 13.8, 12).poly([(37, 17), (32.4, 20.6), (35, 22.4), (30.4, 27), (34, 28), (30.8, 33), (35.4, 33), (35.4, 38), (39.6, 35.6), (43, 39), (45.6, 35)], .6), FUR, dark=-.3)
    d.part(s().oval(52.4, 27.4, 8.6, 7).poly([(45, 29), (43.4, 34), (47, 33.4), (48.6, 37.4), (52, 34.6), (55, 37), (57, 33.6), (60, 33), (60, 28)], .5), FACE, seam=False, line=False, dark=-.5)
    if beak == "open":
        d.part(s().poly([(55, 29.6), (62, 31.4), (60, 35), (55.6, 33.6)], .8), BEAK)
        d.dots(["kkkk", "kpp."], 57, 28, P)
        d.part(s().poly([(54.6, 23.4), (59, 21), (64.4, 22.6), (66, 26.6), (63.6, 27), (56, 27.6)], 1.2), BEAK)
    else:
        d.part(s().poly([(55.4, 28), (61, 28), (59.6, 31.4), (56.4, 31)], .9), (BEAK[0], BEAK[1], BEAK[1], BEAK[2]))
        d.part(s().poly([(54.6, 24.4), (58, 22.6), (62.6, 23.6), (65, 27), (64.4, 31.4), (61.6, 29), (56, 29)], 1.1), BEAK)
    if eyes == "open":
        d.dots([".KKK.", "KWWKK", "KWKKK", "KKKbK", ".KKK."], 47, 20, P)
        d.dots([".KK", "KWK", "KKK", "KbK", ".K."], 58, 18, P)
    elif eyes == "up":
        d.dots([".KWK.", "KWWKK", "KKKKK", "KKKbK", ".KKK."], 47, 19, P)
        d.dots([".WK", "KWK", "KKK", "KbK", ".K."], 58, 17, P)
    elif eyes == "low":
        d.dots(["KKKKK", "KWKKK", "KKKbK", ".KKK."], 47, 21, P)
        d.dots(["KKK", "WKK", "KbK", ".K."], 58, 19, P)
    elif eyes == "happy":
        d.dots([".KKK.", "K...K"], 47, 22, P)
        d.dots([".K.", "K.K"], 58, 20, P)
    elif eyes == "tight":
        d.dots(["KK..", "..KK", "KK.."], 48, 21, P)
        d.dots([".KK", "K..", ".KK"], 58, 19, P)
    else:
        d.dots(["K...K", ".KKK."], 47, 23, P)
        d.dots(["K.K", ".K."], 58, 21, P)
    d.dots(["ccc", ".c."], 45, 27, P)
    if wears:
        goggles(d, -slip)


def foot(d, x, y, up=0.0):
    s = d.shape
    d.part(s().limb([(x - .6, y - 8), (x, y - 1.6 - up)], [1.1, 1.1]), LEG)
    d.part(s().limb([(x - 3, y + .2 - up), (x, y - 1 - up), (x + 4, y + .2 - up)], [1, 1.2, 1]), LEG)


@tracked
def perch(head_at=(0, 0, 0), eyes="open", beak="shut", tail_deg=0.0, wing_deg=0.0, open_=0.0, far=None, bob=0, x=0, y=0, w=80, left=0, crest=0.0, fluff=0.0, feet=((36, 60), (44, 60)), before=None, after=None, wears=True, slip=0, tuck=False, far_open=1.2):
    """On her feet. fluff: 0 to 1, how much she puffs herself up. far: the other wing, when it shows."""
    d = Drawing(w, 64)
    s = d.shape
    X, Y = left + x, y + bob
    if before:
        d.move(left)
        before(d)
    if far is not None:
        d.move(X, Y)
        wing(d, 48, 34, far, far_open, True)
    d.move(X, Y)
    tail(d, 26, 46, 152 + tail_deg)
    d.move(X, y)
    for a, b in feet[:1] if tuck else feet:
        foot(d, a, b)
    d.move(X, Y)
    f = fluff * 2
    body = d.part(s().oval(38, 42.6, 16.4 + f, 13.8 + f * .6).oval(44, 41, 13 + f, 13.6 + f * .6)
                  .poly([(23.6, 36), (18.4 - f, 40), (22, 42), (17.6 - f, 47), (22.6, 47.4), (20.6 - f, 53), (26.4, 52), (27.6, 57 + f * .5), (32, 54.6), (35.6, 58.4), (39, 55), (43, 58.2), (46, 54.4), (51, 56), (52, 51), (57 + f, 50), (55, 45), (50, 40)], .6), FUR)
    d.part(s().oval(48.6, 44, 9.4 + f, 10.4).poly([(39, 42), (36, 47), (39.4, 47.6), (38, 52.6), (42, 51.6), (44, 55.4), (47, 52.4), (50.4, 54.4), (54, 48)], .5), SUN, line=False, on=[body], dark=-.35)
    hx, hy, turn = head_at
    head(d, X + hx - 1, Y + hy + 3, turn, eyes, beak, crest, wears, slip)
    d.move(X, Y)
    wing(d, 37, 38, wing_deg, open_)
    d.move()
    rim(d, FUR[0], PINK[0], (*PINK, *SUN, *FACE, *FUR))
    if after:
        d.move(left)
        after(d)
    return d.image()


@tracked
def flies(beat=0.0, eyes="open", beak="shut", turn=0.0, y=0, x=0, w=80, left=0, tilt=0.0, after=None, tail_deg=0.0, whole=0.0, holds=None, ball=0.0):
    """In the air. beat: 1 with the wings up, -1 with the wings down. ball: 1 when she is rolled up, to go round.
    The wind lays the crest flat, and she folds the wings a little on their way up: so she stays in the picture."""
    d = Drawing(w, 64)
    s = d.shape
    X = left + x + 4
    if whole:
        d.whole(whole, (X + 40, y + 37))
    d.move(X, y)
    fold = (1 - .26 * max(0, beat)) * (1 - .8 * ball)
    up = beat * (.86 if beat > 0 else 1)
    if ball < .5:
        wing(d, 47, 32, 64 * up + 12, .92 * fold, True)
    d.move(X, y)
    tail(d, 25 + 3 * ball, 42, 176 + tail_deg, .7, 1 - .5 * ball)
    d.move(X, y, tilt, (40, 40))
    for a in (33, 38):
        d.part(s().limb([(a, 47), (a - 5, 50.6), (a - 9, 50)], [1.1, 1, .9]), LEG)
    if holds:
        holds(d)
        d.move(X, y, tilt, (40, 40))
    body = d.part(s().oval(35, 40, 14, 11).oval(44, 38, 12, 11.6).poly([(24, 37), (18.6, 40), (22.6, 42), (19, 46), (25, 46.6), (25.6, 51), (30.6, 49), (34, 53), (37.6, 49.4), (42, 52), (46, 48)], .5), FUR)
    d.part(s().oval(47, 41.6, 8.6, 8).oval(38, 46, 9, 4.4), SUN, line=False, on=[body], dark=-.35)
    head(d, X + 3 - 6 * ball, y + 2 + 4 * ball, turn + 14 * ball, eyes, beak, 50)
    d.move(X, y)
    wing(d, 39, 34, 70 * up + 4, fold)
    d.world = None
    d.move()
    rim(d, FUR[0], PINK[0], (*PINK, *SUN, *FACE, *FUR))
    if after:
        d.move(left)
        after(d)
    return d.image()


SHELL = ("#a89a86", "#e6dccb", "#fbf6ea", "#ffffff")


@tracked
def chick(eyes="open", beak="shut", bob=0, flap=0.0, turn=0.0, w=56, h=44, d=None, X=0, Y=0, legs=True, hat=True, after=None, feet=(0, 0)):
    """It wears the egg it came from, just in case."""
    own = d is None
    d = d or Drawing(w, h)
    s = d.shape
    C = SUN
    d.move(X, Y)
    if legs:
        for x, up in ((26, feet[0]), (31, feet[1])):
            d.part(s().limb([(x, 36), (x, 39.6 - up)], [.8, .8]), LEG)
            d.part(s().limb([(x - 1.6, 40.6 - up), (x + 2.6, 40.6 - up)], [.8, .8]), LEG)
    d.move(X, Y + bob)
    d.part(s().poly([(18, 30), (12.4, 28), (14.4, 31.4), (12, 34), (18, 34.6)], .5), C)
    b = d.part(s().oval(28, 29, 10.6, 9.4).oval(30, 21, 9.4, 8.6).poly([(18.6, 26), (16.4, 30), (19, 30.6), (18.4, 35), (22.4, 34.6), (24.6, 38.6), (28, 36.4), (31.6, 38.8), (34, 35.6), (37.6, 35.6), (37.6, 30)], .4), C, dark=-.3)
    d.part(s().oval(33, 31, 5, 5.6), (SUN[3], SUN[3], "#fff6d8", "#fff6d8"), line=False, on=[b])
    d.move(X, Y + bob, turn, (29, 27))
    d.part(s().poly([(35, 21.6), (38.6, 20.8), (42.4, 23.2), (38.6, 25.8), (35.4, 25)], .7), BEAK)
    if beak == "open":
        d.part(s().poly([(35.4, 25.6), (40.6, 27), (38, 29), (35.6, 28)], .5), BEAK)
        d.dots(["kk"], 37, 25, P)
    if eyes == "open":
        d.dots([".KK.", "KWKK", "KKKK", ".KK."], 29, 18, P)
        d.dots(["KK", "WK", "KK"], 36, 17, P)
    elif eyes == "happy":
        d.dots([".KK.", "K..K"], 29, 20, P)
        d.dots(["KK"], 36, 18, P)
    else:
        d.dots(["K..K", ".KK."], 29, 20, P)
        d.dots(["KK"], 36, 20, P)
    d.dots(["cc"], 28, 23, P)
    if hat:
        d.part(s().poly([(20.6, 17), (21.6, 10.6), (26, 6.8), (31.6, 6.6), (36.4, 10), (38, 15.4), (35, 13.6), (32.6, 16.6), (29.6, 13.8), (26.6, 17.2), (24, 14.8)], .5), SHELL)
    d.move(X, Y + bob, -flap, (22, 27))
    d.part(s().poly([(24, 25.6), (17, 26.6), (14, 31), (17.4, 31), (17.4, 33.4), (24, 31.6)], .8), (C[0], C[1], C[1], C[2]))
    d.move()
    if after:
        after(d)
    return d.image() if own else None


def notes(d, spots):
    for x, y, k in spots:
        d.dots([["..Nn", "..N.", "..N.", "NNN.", "NNN."], [".Nnnn", ".N..N", ".N..N", "NN.NN", "NN.NN"]][k], x, y, P)
