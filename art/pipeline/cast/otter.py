"""The otter: never lets go. Floats on his back with his shell, in a yellow rain hat."""
import numpy as np

from critter import Drawing, rgb
from joins import tracked

COAT = ("#46291f", "#7a4b34", "#9c6646", "#bd8860")
FAR = ("#3f251c", "#63402e", "#80533a", "#94644a")
CREAM = ("#a37c5c", "#dcc2a2", "#f4e3ca", "#fff6e6")
HAT = ("#94620e", "#dd9f1c", "#f8ca3e", "#ffe88f")
SHELL = ("#a5505c", "#e58a86", "#ffb9a2", "#ffe2cf")
PAW = ("#3a221b", "#573628", "#6f4734", "#875a43")
FOOT = ("#46291f", "#86543c", "#a87052", "#c08a68")
P = {"K": "#20130f", "W": "#ffffff", "n": "#2b1a18", "h": "#7c625a", "m": "#5a3626", "p": "#ff8fa6", "c": "#f7a58c", "w": "#fff6e6", "b": "#8a5a3a", "k": "#7c2436", "r": "#e58a86", "o": "#a5505c", "f": "#e9fbff"}
WATER = {"body": ("#2d6480", "#3f7a94", "#5a93a8", "#86bccb"), "line": "#bfeef2"}
LINE = 46  # where the water is, in the frame


def shell(d, x, y, turn=0.0):
    keep = d.dx, d.dy
    d.move(keep[0] + x, keep[1] + y, turn, (0, 0))
    s = d.shape
    d.part(s().poly([(-1.6, 5), (-6.6, -.6), (-5.4, -4.4), (-2, -6), (2, -6), (5.4, -4.4), (6.6, -.6), (1.6, 5)], 1), SHELL, depth=.6)
    for a, b in ((-3.6, -4), (0, -5), (3.6, -4)):
        d.part(s().limb([(a * .3, 3.4), (a, b)], [.4, .5]), (SHELL[1],) * 4, line=False)
    d.part(s().poly([(-2.6, 4), (2.6, 4), (2, 6.4), (-2, 6.4)], .4), SHELL)
    d.move(*keep)


def head(d, X, Y, turn=0.0, eyes="open", mouth="smile", hat=True, lift=0, tip=0.0):
    """Drawn about (50, 24); X and Y move it."""
    s = d.shape
    J = (48, 32)
    d.move(X, Y, turn, J)
    d.part(s().oval(39.6, 22.4, 2.9, 2.9), COAT)
    d.part(s().oval(61, 20.8, 2.2, 2.6), COAT)
    hd = d.part(s().oval(50.4, 23.6, 11.8, 9.4).oval(46.4, 26.6, 8.6, 6.8), COAT, dark=-.3)
    d.part(s().oval(39.4, 22.8, 1.3, 1.4), PAW, line=False)
    # the pale lower face and the thick whisker pads
    d.part(s().oval(53, 30, 9.4, 5.6), CREAM, line=False, on=[hd], dark=-.5)
    d.part(s().oval(53.4, 28.4, 4.6, 3.9).oval(60, 28, 3.7, 3.6), CREAM, seam=False, line=True, dark=-.4)
    d.dots([".nnnn.", "nhhnnn", "nnnnnn", ".nnnn."], 54, 22, P)
    d.dots(["m"], 57, 26, P)
    if mouth == "open":
        d.dots(["m.....m", ".mkkkm.", "..kpk..", "...p..."], 54, 29, P)
    elif mouth == "shut":
        d.dots(["mm.mm", "..m.."], 55, 29, P)
    else:
        d.dots(["m..m..m", ".mm.mm.", "..ppp.."], 54, 29, P)
    for x, y in ((50, 28), (52, 30), (51, 26)):
        d.dots(["b"], x, y, P)
    for pts in ([(47, 28), (42.6, 27)], [(47, 30), (43, 31)]):  # whiskers
        d.part(s().limb(pts, [.32, .32]), (CREAM[3],) * 4, line=False)
    if eyes == "open":
        d.dots([".KK.", "KWKK", "KKKK", ".KK."], 48, 20, P)
        d.dots([".K", "WK", "KK", ".K"], 60, 20, P)
    elif eyes == "up":
        d.dots([".KK.", "KWWK", "KKKK", ".KK."], 48, 19, P)
        d.dots([".K", "WK", "KK", ".K"], 60, 19, P)
    elif eyes == "low":
        d.dots(["KKKK", "KKWK", ".KK."], 48, 21, P)
        d.dots(["KKK", "KWK", ".K."], 60, 21, P)
    elif eyes == "happy":
        d.dots([".KK.", "K..K"], 48, 21, P)
        d.dots([".K.", "K.K"], 60, 21, P)
    elif eyes == "tight":
        d.dots(["KK..", "..KK", "KK.."], 48, 20, P)
        d.dots([".KK", "K..", ".KK"], 60, 20, P)
    else:
        d.dots(["K..K", ".KK."], 48, 22, P)
        d.dots(["K.K", ".K."], 60, 22, P)
    d.dots(["cc"], 47, 25, P)
    if hat:  # a fishing hat: a soft crown, a band, and the same brim all the way round
        if tip:
            d.move(X, Y - lift, turn - tip, BACK)
        else:
            d.move(X, Y - lift, turn, J)
        crown = d.part(s().poly([(40.6, 17), (42.2, 10), (45.6, 7.2), (56, 7), (59.8, 9.4), (61.4, 15.6)], 2.6), HAT, light=.66)
        d.part(s().limb([(41, 15.4), (50, 14.8), (61.4, 13.4)], [1.3, 1.3, 1.3]), ("#2c6f8a", "#2c6f8a", "#3f93ad", "#5fb4c8"), line=False, on=[crown])
        d.part(s().poly([(35.4, 22.4), (40, 17.4), (50, 16), (61, 14.6), (66.6, 17.4), (67.4, 20), (62, 18.8), (51, 19.8), (41.6, 21.8), (36.4, 24.4)], 1.5), HAT, light=.4)


BACK = (38, 20)  # where the hat sits when its front goes up


def brim(tip=0.0, at=(0, 0)):
    """Where the front of the brim is, for a paw that holds it. `at`: how far the head has moved from (50, 24)."""
    import math
    a = math.radians(-tip)
    x, y = 65 - BACK[0], 17.6 - BACK[1]
    return BACK[0] + x * math.cos(a) - y * math.sin(a) + at[0], BACK[1] + x * math.sin(a) + y * math.cos(a) + at[1]


def water(d, i=0, x0=0, x1=80, line=LINE):
    """What is under the line gets the colour of the water; the line itself is light, and it moves."""
    tones = np.array([rgb(c) for c in WATER["body"]], np.uint8)
    a = d.px
    under = a[line + 1:, :, 3] > 0
    c = a[line + 1:, :, :3].astype(float)
    bright = c @ (.3, .59, .11)
    a[line + 1:, :, :3] = np.where(under[..., None], tones[np.digitize(bright, (52, 100, 190))], c).astype(np.uint8)
    at = a[line, :, 3] > 0
    if at.any():
        xs = np.where(at)[0]
        for x in range(max(x0, xs[0] - 3), min(x1, xs[-1] + 4)):
            if (x + i) % 8 != 0:
                a[line, x] = (*rgb(WATER["line"]), 255)
        for x in (*range(max(0, xs[0] - 7), xs[0] - 3), *range(xs[-1] + 5, min(d.w, xs[-1] + 9))):
            if line + 1 < d.h:
                a[line + 1, x] = (*rgb(WATER["line"]), 255)


FLUFF = ("#6b4632", "#a87a5a", "#c99a76", "#e2bd9a")
MILK = ("#b08c70", "#ecd6ba", "#fbeedb", "#fffaf0")


def cub(d, eyes="shut"):
    """The small one on his belly, cheek down."""
    s = d.shape
    d.part(s().oval(46, 36.6, 7, 5.6).limb([(41, 38), (37, 37)], [2.4, 1.2]), FLUFF)
    d.part(s().oval(48, 30.4, 1.8, 1.8), FLUFF)
    hd = d.part(s().oval(54.6, 32.6, 7.8, 6.6), FLUFF, dark=-.3)
    d.part(s().poly([(51, 27.6), (52, 23.8), (54, 25.8), (56.4, 23.8), (57, 27.4)], .3), FLUFF, seam=False)
    d.part(s().oval(56.4, 36.2, 6, 3.4), MILK, line=False, on=[hd], dark=-.5)
    d.part(s().oval(57, 35, 3, 2.5).oval(60.6, 34.8, 2.3, 2.3), MILK, seam=False, dark=-.4)
    d.dots(["nnn", "nnn"], 57, 31, P)
    d.dots(["m.m", ".m."], 57, 35, P)
    if eyes == "open":
        d.dots(["KK", "WK", "KK"], 53, 29, P)
        d.dots(["K", "K", "K"], 61, 29, P)
    else:
        d.dots(["K.K", ".K."], 52, 31, P)
        d.dots(["KK"], 61, 31, P)
    d.dots(["c"], 52, 34, P)


def limb_far(d, paw):
    """The far arm: from the shoulder behind his chest to wherever the paw is."""
    x, y = paw
    d.part(d.shape().limb([(37, 39.6), ((37 + x) / 2, (39.6 + y) / 2 + (1.6 if y > 34 else 0)), (x - 1, y + .4)], [2.8, 2.6, 2.1]), FAR)


@tracked
def floats(turn=0.0, eyes="open", mouth="smile", bob=0, feet=0.0, shell_at=(48, 37), turn_shell=0.0, has_shell=True, w=80, left=0, i=0, after=None, hat=True, x=0, holds=False, small_eyes="shut", belly=None, arm=None, lift=0, arms=True, paws=None):
    """On his back: head on the left, toes out on the right, the shell on his belly."""
    d = Drawing(w, 64)
    s = d.shape
    X = left + x
    d.move(X, bob)
    # tail and body under the water, belly above
    d.part(s().limb([(58, 48), (68, 50), (76, 48.6)], [4.6, 3.4, 1.6]), FAR)
    body = d.part(s().limb([(26, 44), (38, 45.4), (52, 45.8), (62, 46)], [9, 9.6, 8.6, 6]), COAT)
    d.part(s().limb([(30, 40.4), (40, 41), (52, 41.6), (60, 42.6)], [5, 5.6, 5, 3.2]), CREAM, line=False, on=[body], dark=-.4)
    # hind feet: they stick out
    for fx, fy, a in ((66, 41, -10 + feet), (71.6, 42.4, 10 - feet)):
        d.move(X, bob, a, (fx, 46))
        d.part(s().limb([(fx - .4, 47), (fx, 42)], [2.4, 2.6]).oval(fx - 2.4, 38.4, 1.7, 2.4, -20).oval(fx + .2, 37, 1.7, 2.6).oval(fx + 2.8, 38.4, 1.7, 2.4, 20).oval(fx, 40.6, 3.4, 2.4), FOOT)
        d.dots(["b.b", "b.b"], int(fx - 1), 38, P)
    d.move(X, bob)
    head(d, X - 27, bob + 9, turn, eyes, mouth, hat, lift)
    d.move(X, bob)
    if paws:  # (near paw, far paw), when they do something else than hold the shell
        limb_far(d, paws[1])
    elif arms and not holds:
        limb_far(d, arm or (shell_at[0] + 5, shell_at[1] + 2))
    if belly:
        belly(d)
    sx, sy = shell_at
    if has_shell and not holds:
        shell(d, sx, sy, turn_shell)
    if holds:  # the small one sleeps on his belly, in both arms, and the shell has to wait
        cub(d, small_eyes)
        d.part(s().limb([(31, 43), (37, 43.4), (43, 40.4)], [3.4, 3, 2.3]), COAT)
        d.part(s().oval(44.4, 39.6, 2.8, 2.4), PAW)
        d.part(s().oval(61, 38.6, 2.5, 2.4), PAW)
    elif paws:
        (nx, ny), far = paws
        d.part(s().limb([(31, 43), ((31 + nx) / 2, max(42, (43 + ny) / 2 + 2)), (nx - 1, ny + .6)], [3.4, 2.9, 2.3]), COAT)
        d.part(s().oval(nx, ny, 2.7, 2.3), PAW)
        d.part(s().oval(*far, 2.7, 2.3), PAW)
    elif arms:
        # paws round the shell
        d.part(s().limb([(31, 43), (37, 42), (sx - 5.4, sy + 1.6)], [3.4, 2.9, 2.3]), COAT)
        d.part(s().oval(sx - 4.4, sy + 1, 2.7, 2.3), PAW)
        d.part(s().oval(*(arm or (sx + 5, sy + 2)), 2.7, 2.3), PAW)
    d.move()
    water(d, i)
    if after:
        after(d)
    return d.image()


@tracked
def upright(turn=0.0, eyes="open", mouth="smile", bob=0, turn_shell=0.0, has_shell=True, w=80, left=0, i=0, after=None, head_at=(0, 0), hat=True, x=0, paws=None, arm=None, lift=0, tip=0.0):
    """He treads water and looks, with his shell at his chest."""
    d = Drawing(w, 64)
    s = d.shape
    X = left + x
    d.move(X, bob)
    d.part(s().limb([(36, 52), (26, 55), (17, 52.6)], [5, 3.6, 1.6]), FAR)
    body = d.part(s().limb([(42, 30), (41, 40), (39.6, 52)], [7.4, 9.6, 10.4]), COAT)
    d.part(s().limb([(46.4, 31), (46.6, 40), (45, 52)], [4.6, 6, 6]), CREAM, line=False, on=[body], dark=-.4)
    px, py = paws or (48, 41.6)
    ax, ay = arm or (px + 4.6, py + .8)
    out = max(0.0, min(1.0, (38 - ay) / 14))  # the elbow goes out when the paw goes up
    d.part(s().limb([(47.4, 34), (51 + 7 * out, 38 - 5 * out), (ax, ay + 1.6 * out)], [3.3, 2.9, 2.4]), FAR)
    head(d, X - 6 + head_at[0], bob + head_at[1], turn, eyes, mouth, hat, lift, tip)
    d.move(X, bob)
    if has_shell:
        shell(d, px, py - 1, turn_shell)
    d.part(s().limb([(37, 34), (38.4, 40), (px - 4.6, py + 1)], [3.6, 3.2, 2.4]), COAT)
    d.part(s().oval(px - 3.8, py + 1, 2.7, 2.4), PAW)
    d.part(s().oval(ax, ay, 2.6, 2.4), PAW)
    d.move()
    water(d, i)
    if after:
        after(d)
    return d.image()


@tracked
def small(pose="float", eyes="open", bob=0, w=56, h=44, hold=None, i=0, line=29, kick=0.0, after=None, nod=0, x=0):
    """The small one: mostly fluff. It floats like a cork."""
    d = Drawing(w, h)
    s = d.shape
    F = ("#6b4632", "#a87a5a", "#c99a76", "#e2bd9a")
    C = ("#b08c70", "#ecd6ba", "#fbeedb", "#fffaf0")
    d.move(x, bob)
    if pose == "float":
        d.part(s().limb([(39, 30.6), (45, 31), (50, 29.6)], [2.8, 2, 1]), F)
        b = d.part(s().limb([(20, 28), (30, 29.4), (39, 29.8)], [6.6, 6.8, 4.6]), F)
        d.part(s().limb([(22, 25.4), (30, 26.4), (38, 27.4)], [3.4, 3.8, 2.4]), C, line=False, on=[b], dark=-.4)
        for n, fx in enumerate((42, 45.6)):
            d.part(s().oval(fx, 25.6 + (kick if n else -kick), 1.8, 2.9), PAW)
        at = (6, 8)
    else:
        b = d.part(s().limb([(18, 30), (30, 29)], [5, 6]), F)
        d.part(s().limb([(18, 30), (10, 31)], [3, 1.4]), F)
        at = (17, 12 + nod)
    ax, ay = at
    d.part(s().oval(ax + 4, ay + 8, 1.9, 1.9), F)
    hd = d.part(s().oval(ax + 12, ay + 9, 8.6, 7.2), F, dark=-.3)
    d.part(s().poly([(ax + 9, ay + 3), (ax + 10, ay - 1), (ax + 12, ay + 1), (ax + 14.4, ay - 1), (ax + 15, ay + 3)], .3), F, seam=False)
    d.part(s().oval(ax + 14, ay + 13, 6.6, 4), C, line=False, on=[hd], dark=-.5)
    d.part(s().oval(ax + 14.6, ay + 11.8, 3.2, 2.7).oval(ax + 18.8, ay + 11.6, 2.5, 2.5), C, seam=False, dark=-.4)
    d.dots(["nnn", "nnn"], ax + 15, ay + 8, P)
    d.dots(["m.m", ".m."], ax + 15, ay + 12, P)
    if eyes == "open":
        d.dots(["KK", "WK", "KK"], ax + 11, ay + 6, P)
        d.dots(["K", "K", "K"], ax + 19, ay + 6, P)
    else:
        d.dots(["K.K", ".K."], ax + 10, ay + 7, P)
        d.dots(["KK"], ax + 19, ay + 8, P)
    d.dots(["c"], ax + 10, ay + 10, P)
    if hold:
        d.part(s().limb([(ax + 9, ay + 17), hold], [2.1, 1.8]), F)
        d.part(s().oval(*hold, 2, 1.8), PAW)
    d.move()
    water(d, i, 0, w, line)
    if after:
        after(d)
    return d.image()


@tracked
def dives(i=0, sway=0.0, deep=0, w=80):
    """Head down: only the tail and the hind feet are left above."""
    d = Drawing(w, 64)
    s = d.shape
    d.move(0, deep)
    d.part(s().limb([(47, 62), (45, 54), (42, 46)], [7, 8.4, 7]), COAT)
    d.move(0, deep, sway, (40, 46))
    d.part(s().limb([(39, 46), (33, 38), (31, 28), (35, 20)], [5, 3.8, 3, 1.4]), COAT)
    for a, fx in ((14 - sway, 46), (34 + sway, 49)):
        d.move(0, deep, a, (fx, 46))
        d.part(s().limb([(fx - .4, 47), (fx, 40)], [2.4, 2.6]).oval(fx - 2.4, 35.4, 1.7, 2.4, -20).oval(fx + .2, 34, 1.7, 2.6).oval(fx + 2.8, 35.4, 1.7, 2.4, 20).oval(fx, 37.6, 3.4, 2.4), FOOT)
    d.move()
    water(d, i)
    for k in range(4):
        t = ((i + k * 4) % 16) / 16
        x, y = 56 + k * 4 % 11, int(60 - 14 * t)
        if y > LINE:
            d.dots([".l", "l."] if t < .5 else [".l.", "l.l", ".l."], x, y, {"l": WATER["line"]})
    return d.image()


@tracked
def swims(turn=0.0, eyes="open", mouth="smile", bob=0, kick=0.0, w=80, left=0, i=0, after=None, x=0, hat=True, nod=0, before=None, whole=None):
    """On his belly: the head and the back are out of the water, and a wave runs behind him."""
    d = Drawing(w, 64)
    s = d.shape
    X = left + x
    if whole:  # all of him turns: nose up to stand, nose down to dive
        d.whole(whole[0], (left + 40, 47), whole[1], whole[2])
    d.move(X, bob, kick, (24, 47))
    d.part(s().limb([(26, 47), (15, 48.6), (5, 47)], [5, 3.6, 1.6]), COAT)
    d.move(X, bob)
    d.part(s().limb([(22, 47.6), (33, 45.6), (46, 46), (54, 44)], [6.4, 8.4, 8.4, 7.4]), COAT)
    d.part(s().limb([(46, 50), (52, 53.6), (57 + kick * .3, 53)], [3, 2.4, 2]), PAW)
    head(d, X + 6, bob + 13 + nod, turn, eyes, mouth, hat)
    d.world = None
    d.move()
    water(d, i)
    a = d.px
    for k, (x0, y0, n) in enumerate(((3, 45, 6), (0, 48, 8), (12, 44, 4), (68, 45, 5), (70, 48, 7))):
        for q in range(n):
            if 0 <= x0 + q + (i % 4) < w and (q + i) % 4:
                a[y0, x0 + q + (i % 4)] = (*rgb(WATER["line"]), 255)
    if after:
        after(d)
    return d.image()


def adrift(tilt=-14.0, i=0):
    """The shell on its own, on the water."""
    d = Drawing(24, 22)
    d.move(12, 12)
    shell(d, 0, 0, tilt)
    d.move()
    water(d, i, 0, 24, 14)
    return d.image()
