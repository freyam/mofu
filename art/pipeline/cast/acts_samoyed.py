"""What Mochi does. He is big and calm: long steps, a quiet body, and a lantern that swings a moment later."""
import math

from PIL import Image, ImageOps

import samoyed
from critter import Drawing
from motion import arc, bits, gait, keys, mirror, soft, wave

SNOW = ("#8fa1cc", "#c3d1ec", "#e8eefa", "#ffffff")
FLAKE = {"w": "#ffffff", "s": "#c3d1ec"}
M = dict(hip=(25, 41), chest=(45, 40), nh=(21.6, 60), fh=(30, 60), nf=(45.6, 60), ff=(52.6, 60), head=(0, 0, 0), tail=0.0, ears=0.0, light=(0, 0), x=0, y=0, eyes="open", mouth="smile")
SIT = dict(hip=(28, 50.6), chest=(44, 41), nh=(34, 60), fh=(38, 60), nf=(45.6, 60), ff=(52, 60))
LIE = dict(hip=(27, 51), chest=(45, 51), nh=(34, 60), fh=(38, 60), nf=(59, 60), ff=(64, 60), light=(4, -2))
CRYSTAL = ([["..w..", "w.s.w", ".sWs.", "w.s.w", "..w.."], [".w.", "wWw", ".w."], ["w"]], {"w": "#ffffff", "s": "#c3d1ec", "W": "#8fa1cc"})


def fog(d, x, y, age):
    """His breath in the cold."""
    if 0 <= age < 8:
        r = 1.2 + .3 * age if age < 5 else 2.4 - .6 * (age - 5)
        d.part(d.shape().oval(min(75, x + age * .8), y - age * .8, r + .8, r), ("#dfe7f6", "#e8eefa", "#f4f7fd", "#ffffff"), line=False)
P_AT = dict(nh=(17, 40), fh=(23, 40), nf=(31, 40), ff=(35, 40))

g = lambda pose=M, **k: samoyed.draw(**{**M, **pose, **k})  # noqa: E731


def flake(d, x, y, big=True):
    d.dots([".w.", "wsw", ".w."] if big else ["w"], int(round(x)), int(round(y)), FLAKE)


def heap(d, x, y, rx, ry):
    """Snow in a heap; y is its foot."""
    d.part(d.shape().oval(x, y, rx, ry).oval(x - rx * .5, y, rx * .62, ry * .66).oval(x + rx * .52, y, rx * .56, ry * .6), SNOW)


def powder(d, i, n, x, y, count, wide, high):
    """Snow that flies up from one place, again and again."""
    for k in range(count):
        t = ((i + k * n / count) % n) / n
        side = math.cos(k * 2.4) * wide
        flake(d, x + side * t, y - 4 * high * t * (1 - t) * (.6 + .4 * ((k * 7) % 5) / 4), k % 3 == 0)


def steps(i, n, speed, fore, hind, about=M, order=(0, .5, .5, 0), stance=.5):
    """His feet: the front ones go up high, as if the snow were deep."""
    out = {}
    for k, (name, lift) in enumerate((("nh", hind), ("fh", hind), ("nf", fore), ("ff", fore))):
        dx, dy = gait(i, n, speed, lift, order[k], stance)
        out[name] = (about[name][0] + dx, about[name][1] + dy)
    return out


def trot(i, n, **k):
    up = [0, 0, -1, 0][i % 4]
    return g({**steps(i, n, 2.25, 6, 2.6), "y": up, "head": (1, 0, -3), "tail": wave(i, n, 2.4, 1), "light": (round(wave(i, n, 1.6, 2, 1)), 1 if i % 4 == 3 else 0), **k})


def run(i, n):
    """As in front of a sled: low, long, and he could do this all day."""
    a = wave(i, n, 1, 1, 2)
    f = steps(i, n, 5, 3.6, 3.6, order=(.5, .62, 0, .14), stance=.42)
    f["nf"], f["ff"] = (f["nf"][0] + 5, f["nf"][1]), (f["ff"][0] + 5, f["ff"][1])
    return g(f, hip=(24.4 - .8 * a, 43.4), chest=(47 + .8 * a, 43.6 + .6 * a), y=[0, 0, -1, -1, -1, 0, 0, 0][i], head=(5, 5 + round(.6 * a), 10), tail=-22 + wave(i, n, 3), ears=.9, mouth="pant", light=(-3, 1 if i in (4, 5) else 0), before=lambda d: powder(d, i, n, 14, 60, 5, -13, 4))


def carry(i, n):
    return trot(i, n, mouth="shut", eyes="happy", head=(1, -1, -3), after=lambda d: gift(d, 60, 34 + (1 if i % 4 == 3 else 0)))


def gift(d, x, y, colour="blue", loops=0):
    import village
    c, ribbon = village.PAPERS[colour]
    x, y = int(round(x)), int(round(y))
    d.part(d.shape().poly([(x, y), (x + 14, y), (x + 14, y + 11), (x, y + 11)], .4), c, depth=.4)
    d.dots(["rr"] * 9, x + 6, y + 1, {"r": ribbon})
    d.dots(["r" * 12], x + 1, y + 5, {"r": ribbon})
    d.dots([["r....r", ".r..r.", "..rr.."], ["rr..rr", "r.rr.r", ".rrrr."]][loops], x + 4, y - 3, {"r": ribbon})


def delivers(i, n):
    """He does not throw a gift. He puts it down in the snow and gives it a push, and it slides onto the sled."""
    m = keys(M, [(0, dict(mouth="shut", eyes="happy", head=(1, -1, -3))), (4, dict(head=(1, 13, 14), chest=(46, 44), light=(2, -3))), (5, dict(mouth="smile")), (7, dict(head=(-3, 11, 12), chest=(44, 43), eyes="low")), (9, dict(head=(5, 12, 10), chest=(48.4, 43.6), eyes="happy")), (11, {}), (15, {**M})], n)[i]
    if i < 5:
        at = (60 + .5 * i, 34 + 15 * soft(i / 4))
    elif i < 9:
        at = (62, 49)
    elif i < 14:
        at = (62 + 5 * (i - 8), 49)
    else:
        at = arc((87, 49), (95, 38), (i - 13) / 3, 5)

    def after(d):
        if i < 16:
            gift(d, *at)
        bits(i, 9, [(64, 58, -1, 0), (70, 59, 1, 1), (76, 58, -1, 2), (84, 58, 1, 4)], [[".w.", "www"], ["w"]], FLAKE, fall=-.3, last=6)(d)
    return g(m, w=136, after=after)


def turn(i, n):
    """He walks round, all four feet on the ground, and the lantern flies out."""
    q = [dict(hip=(26, 41), chest=(45, 40.4), head=(-1, 1, 1)), dict(hip=(28, 41), chest=(44.4, 40.4), nh=(25, 59), fh=(32, 60), nf=(45, 60), ff=(50, 59), head=(-2, 1, 2), tail=2), dict(hip=(30.6, 41), chest=(43, 40), nh=(30, 60), fh=(34, 58.6), nf=(43, 58.6), ff=(47, 60), head=(-3, 0, 2), tail=5),
         dict(hip=(32.6, 41), chest=(41.4, 40), nh=(33, 60), fh=(36, 60), nf=(41, 60), ff=(45, 60), head=(-4, 0, 3), tail=8)]
    k = q[i] if i < 4 else q[7 - i]
    k = {**k, "light": ([0, 1, 2, 3, -3, -3, -2, 1][i], [0, 0, -1, -2, -2, -1, 0, 0][i])}
    return g(k) if i < 4 else mirror(g(k))


def ties(i, n):
    """The last knot. It has to hold until somebody opens it."""
    m = keys(M, [(0, dict(chest=(45, 43), head=(0, 9, 22), eyes="low", mouth="shut", light=(-3, -3))), (3, dict(head=(1, 10, 24))), (6, dict(chest=(43, 41.6), head=(-3, 4, 4), eyes="tight")), (9, dict(chest=(43.6, 42), head=(-2, 5, 6))), (12, dict(chest=(42.6, 41.4), head=(-4, 3, 1))), (15, {}), (18, dict(chest=(45, 43), head=(0, 8, 20), eyes="low")), (23, dict(head=(0, 9, 22)))], n)[i]

    def after(d):
        gift(d, 63, 50, "plum", 1 if i < 5 or i > 17 else 0)
        if 5 <= i < 17:  # the ribbon, tight between the box and his teeth
            x = 62 + m["head"][0] + (m["chest"][0] - 45)
            y = 30 + m["head"][1] + (m["chest"][1] - 40)
            d.part(d.shape().limb([(70, 48), ((70 + x) / 2 + 1, (48 + y) / 2 + 1), (x, y)], [.6, .6, .6]), ("#ffd166",) * 4, line=False)
    return g(m, tail=wave(i, 12, 4), after=after)


def snowflake(i, n):
    """The gesture: he waits with his tongue out until a snowflake lands on it."""
    m = keys(M, [(0, dict(**SIT, mouth="shut", eyes="open")), (6, dict(eyes="up", head=(0, 2, -6))), (10, dict(mouth="tongue", head=(0, 2, -12))), (25, dict(head=(0, 2, -12))), (27, dict(mouth="shut", eyes="happy", head=(0, 3, 0))), (36, dict(eyes="happy")), (38, dict(eyes="open", head=(0, 0, 0))), (43, {})], n)[i]
    if i == 0:
        m["head"] = (0, 0, 0)

    def fall(d):
        if i < 26:
            flake(d, 67 + 3 * math.sin(i * .5) * (1 - i / 26), -3 + i * 1.12)
    return g(m, tail=wave(i, 22, 4), after=fall)


def dive(i, n):
    """A merge: he jumps into deep snow, and is gone. Then he is back, with a hat of snow."""
    m = keys(M, [(0, dict(eyes="happy")), (2, dict(hip=(25, 44), chest=(45, 44), head=(0, 3, 4))), (4, dict(y=-3, hip=(25, 40), chest=(46, 41), head=(1, 3, 4), nh=(19, 57), fh=(27, 57), nf=(53, 53), ff=(58, 52))), (6, dict(y=5, head=(2, 6, 18))), (8, dict(y=22)), (12, dict(y=22, head=(0, 3, 0))), (15, dict(y=1, nh=(21.6, 60), fh=(30, 60), nf=(45.6, 60), ff=(52.6, 60), mouth="pant")), (17, dict(y=0, hip=(25, 41), chest=(45, 40), head=(0, 2, 0))), (25, {})], n)[i]
    deep = keys(dict(h=2.0), [(0, {}), (4, dict(h=4.0)), (6, dict(h=11.0)), (13, dict(h=12.0)), (15, dict(h=9.0)), (18, dict(h=5.0)), (25, dict(h=4.0))], n)[i]["h"]

    def snow(d):
        if i >= 3:
            heap(d, 40, 63.6, 33, deep)
        if 6 <= i < 12:
            powder(d, i - 6, 9, 42, 54, 12, 34, 12)
        if 14 <= i < 20:
            powder(d, i - 14, 8, 42, 46, 10, 30, 10)
        if i >= 15:
            y = 14 if i >= 17 else 13
            d.part(d.shape().oval(51.6, y, 6.6, 3).oval(50, y - 1.6, 4, 2.6), SNOW)
            bits(i, 16, [(72, 24, 1, 0), (14, 26, -1, 1), (62, 14, 1, 3)], *CRYSTAL, fall=.5, last=9)(d)
    im = g(m, tail=m["tail"] + wave(i, 4, 6), after=snow)
    if i in range(8, 13):  # only the tail looks out
        def tip(d):
            x = 24 + round(wave(i, 4, 2))
            d.part(d.shape().poly([(x - 5, 56), (x - 7, 48), (x - 4, 47), (x - 3, 42), (x + 1, 45), (x + 5, 43), (x + 5, 49), (x + 8, 51), (x + 5, 56)], .6), samoyed.COAT)
        d = Drawing()
        tip(d)
        snow(d)
        im = d.image()
    return im


def nudge(i, n):
    """He looks after his lantern."""
    m = keys(M, [(0, {}), (4, dict(eyes="low", head=(-2, 6, 26), chest=(44, 39.4), mouth="shut")), (7, dict(head=(-2, 7, 30))), (9, dict(head=(-1, 5, 22))), (13, dict(head=(0, 2, 8), eyes="low")), (17, dict(head=(0, 0, 0), chest=(45, 40), eyes="happy", mouth="smile")), (23, dict(eyes="open"))], n)[i]
    swing = round(3 * math.sin((i - 7) * 1.1) * max(0, 1 - (i - 7) / 14)) if i >= 7 else 0
    return g(m, light=(swing, -abs(swing) // 3), tail=wave(i, 12, 4))


def shakes_hat(i, n):
    """The hat of snow comes off, and the heap sinks."""
    t = (i + 1) / (n + 1)
    a = (1 if i % 2 else -1) if 1 < i < 7 else 0

    def snow(d):
        if t < .8:
            heap(d, 40, 63.6, 33 * (1 - .3 * t), 4 - 3.6 * t)
        if i < 3:
            d.part(d.shape().oval(51.6, 14, 6.6, 3 - i * .6).oval(50, 12.4, 4, 2.6 - i * .6), SNOW)
        if 2 <= i < 9:
            powder(d, i - 2, 8, 52, 18, 9, 30, 6)
    return g(head=(a, 1 if a else 0, 10 * a), ears=.6 if a else 0, tail=8 * a, light=(-2 * a, 0), eyes="tight" if a else "happy" if i < n - 2 else "open", after=snow)


def lump(i, n):
    """Something failed: a heap of snow from a branch, right on his head."""
    m = keys(M, [(0, {}), (2, dict(eyes="up")), (4, dict(head=(0, 5, 8), chest=(45, 42), hip=(25, 42), ears=1.0, eyes="tight", mouth="shut", light=(0, 1))), (6, dict(head=(0, 3, 4), chest=(45, 40.6), hip=(25, 41))), (9, dict(eyes="low")), (11, dict(head=(0, 2, 2))), (12, dict(eyes="tight"))], n)[i]
    on = 12 <= i < 19
    if i >= 12:
        a = (1 if i % 2 else -1) * (1 if i < 16 else .5) if on else 0
        m.update(head=(a, 1 if on else 0, 11 * a), tail=10 * a, light=(round(-2 * a), 0), ears=.8 if on else 0.0, eyes="tight" if on else "low" if i < n - 1 else "open", chest=(45, 40), mouth="shut" if i < n - 1 else "smile", x=round(a * .6))

    def snow(d):
        if i < 4:
            y = -4 + i * 6
            d.part(d.shape().oval(51, y, 6, 3.4).oval(48, y + 1.6, 4, 2.4), SNOW)
        elif i < 12:
            y = 12 + m["head"][1] + (2 if i == 4 else 0)
            d.part(d.shape().oval(51, y, 8, 3.4).oval(48, y - 2, 5, 3), SNOW)
            powder(d, i - 4, 7, 51, 14, 6, 14, 3) if i < 9 else None
        elif i < 20:
            powder(d, i - 12, 7, 52, 16, 10, 32, 7)
    return g(m, after=snow)


def whirls(i, n):
    """The tests pass: round and round, and the snow with him."""
    if i < 2 or i >= n - 3:
        q = {0: {}, 1: dict(hip=(25, 43), chest=(45, 43), head=(0, 2, 3), eyes="happy"), n - 3: dict(hip=(25, 42.6), chest=(45, 42), head=(0, 1, 2), eyes="happy", mouth="pant"), n - 2: dict(eyes="happy", mouth="pant"), n - 1: {}}[i]
        im = g(q)
    else:
        k = (i - 2) % 8
        narrow = [0, 1, 2, 3, 3, 2, 1, 0]
        q = [dict(hip=(27, 41), chest=(45, 40.4)), dict(hip=(29.6, 41), chest=(44, 40)), dict(hip=(32, 41), chest=(42, 40), head=(-3, 0, 2)), dict(hip=(33, 41), chest=(41.4, 40), head=(-4, 0, 3))][narrow[k]]
        j = narrow[k]
        q.update(nh=(23 + 3 * j, 60 - 2 * (i % 2)), fh=(31 + 1.6 * j, 60 - 2 * ((i + 1) % 2)), nf=(46 - 1.4 * j, 60 - 2 * ((i + 1) % 2)), ff=(52 - 2 * j, 60 - 2 * (i % 2)), eyes="happy", mouth="pant", tail=j * 2, light=(3, -2), ears=.3)
        im = g(q) if (k < 4) == ((i - 2) // 8 % 2 == 0) else mirror(g(q))
    d = Drawing(80, 64)
    if 3 <= i < n - 2:
        for k in range(12):
            a = i * .8 + k * 6.28 / 12
            r = 26 + 5 * math.sin(k * 2)
            flake(d, 40 + r * math.cos(a), 56 - 1.4 * (i - 3) * ((k % 4) / 3) + 4 * math.sin(a), k % 3 == 0)
    bits(i, 12, [(70, 20, 1, 0), (14, 22, -1, 1), (60, 10, 1, 3), (26, 10, -1, 4)], *CRYSTAL, fall=.5, last=9)(d)
    im.alpha_composite(d.image())
    return im


def paw_please(i, n):
    """He gives you his paw. It is a big paw."""
    m = keys(M, [(0, {}), (4, dict(head=(0, 1, -5), eyes="happy", nf=(48, 57), chest=(44.6, 40.4))), (8, dict(nf=(70, 42), head=(-2, 1, -8), chest=(43, 40.6), light=(-3, 1))), (10, dict(nf=(70, 46))), (12, dict(nf=(70, 41))), (14, dict(nf=(70, 46))), (16, dict(nf=(70, 41))), (19, {}), (24, dict(nf=(45.6, 60), head=(0, 0, 0), chest=(45, 40), light=(0, 0))), (27, dict(eyes="open"))], n)[i]
    return g(m, tail=wave(i, 9, 5) if i < n - 1 else 0, light=(round(m["light"][0]), 0), after=lambda d: fog(d, 66, 26, i - 8))


def pulls(i, n):
    """The sled is ready. So is he."""
    a = wave(i, n, 1, 2)
    return g(hip=(23.6 + .5 * a, 43), chest=(47 + .7 * a, 42.6), nh=(17 + 1.6 * max(0, a), 60 - 1.6 * max(0, a)), fh=(26 + 1.6 * max(0, -a), 60 - 1.6 * max(0, -a)), nf=(49 - 2.4 * max(0, -a), 60), ff=(56 - 2.4 * max(0, a), 60), head=(3, 3, 6), ears=.5, tail=-8 + wave(i, n, 3), mouth="pant", eyes="open", light=(2 + round(a), 0),
             after=lambda d: (powder(d, i, n, 20, 60, 4, -14, 4), fog(d, 70, 32, i % 12)))


def snow_beard(i, n):
    """He looks for it under the snow. All of the nose has to go in."""
    m = keys(M, [(0, dict(chest=(46, 44), head=(2, 10, 30), eyes="low", mouth="shut", light=(-3, -4))), (4, dict(chest=(47, 46), head=(3, 15, 40), eyes="shut")), (10, {}), (14, dict(chest=(45, 41), head=(0, 3, 4), eyes="open", light=(0, 0))), (19, {}), (23, dict(chest=(46, 44), head=(2, 10, 30), eyes="low", light=(-3, -4)))], n)[i]

    def after(d):
        heap(d, 68, 62, 11, 5)
        if 3 <= i < 13:
            powder(d, i, 7, 66, 57, 6, 12, 5)
        if 12 <= i < 22:
            hx, hy = m["head"][0] + m["chest"][0] - 45, m["head"][1] + m["chest"][1] - 40
            d.part(d.shape().oval(64 + hx, 30 + hy, 4.6, 2.6).oval(66 + hx, 27.6 + hy, 2.6, 1.6), SNOW)
    return g(m, tail=wave(i, 12, 5), after=after)


def eats_snow(i, n):
    """Water, but better."""
    down = [1, 1, .8, .3, 0, 0, 0, 0, 0, .2, .6, .9][i % 12]

    def after(d):
        heap(d, 69, 62, 10, 6)
        if down == 0:
            d.dots([".w.", "www"], 66 + i % 2, 22, FLAKE)
    return g(chest=(45, 40 + 4 * down), head=(-1 + down, 10 * down, 30 * down), eyes="low" if down > .5 else "happy", mouth="shut" if i % 2 else "smile", light=(0, round(-4 * down)), tail=wave(i, 12, 4), after=after)


def lies(i, n):
    """First the back, then the front paws slide away, slowly."""
    m = keys(M, [(0, {}), (5, dict(hip=(28, 50), chest=(44, 41), nh=(34, 60), fh=(38, 60), mouth="shut", head=(0, 1, 2))), (6, {}), (12, dict(**LIE))], 13)[i]
    return g(m)


def shelter(i, n):
    """The value moment: the small one is cold. He lies down in the wind, and it is warm behind him."""
    W = 170
    m = keys(M, [(0, {}), (4, dict(head=(0, 1, 4))), (10, dict(eyes="low")), (17, dict(hip=(28, 50), chest=(44, 41.6), nh=(34, 60), fh=(38, 60), mouth="shut", head=(0, 2, 4))), (24, dict(**LIE, head=(1, 1, 2))), (34, dict(eyes="low")), (38, dict(eyes="happy")), (48, dict(eyes="shut", head=(2, 2, 6))), (70, {}), (76, dict(eyes="low", head=(1, 1, 2))), (84, dict(hip=(28, 50), chest=(44, 41.6), nf=(45.6, 60), ff=(52, 60), light=(0, 0), head=(0, 1, 3), eyes="open")), (92, dict(**{k: M[k] for k in ("hip", "chest", "nh", "fh", "nf", "ff", "head")}, mouth="smile")), (95, {})], n)[i]
    im = samoyed.draw(**{**M, **m, "tail": wave(i, 13, 2) * (1 if 2 < i < 90 else 0)}, w=W)
    come = 15 - 15 * soft((i - 10) / 14)
    cold = (i % 2) if 2 < i < 26 else 0
    q = keys(dict(hip=(19, 30), chest=(30, 30), head=(0, 0, 0)), [(0, {}), (4, dict(head=(0, 2, 4))), (26, {}), (32, dict(hip=(19, 34.6), chest=(29, 35), head=(0, 2, 0))), (42, {}), (48, dict(head=(0, 2, 4))), (72, {}), (76, dict(head=(0, 0, -2))), (82, dict(hip=(19, 30), chest=(30, 30), head=(0, 0, 0))), (95, {})], n)[i]
    if i < 86:
        feet = P_AT if not 10 <= i < 24 else {k: v for k, v in zip(P_AT, [(a + gait(i, 8, 1.1, 2.4, o)[0], b + gait(i, 8, 1.1, 2.4, o)[1]) for (a, b), o in zip(P_AT.values(), (0, .5, .5, 0))])}
        down = 30 <= i < 78
        pup = samoyed.pup(**q, **feet, asleep=down, eyes="open" if i < 34 or i >= 74 else "happy" if i < 44 else "shut", mouth="shut" if i < 78 else "smile")
        im.alpha_composite(ImageOps.mirror(pup), (round(64 + come) + cold, 20))
    else:
        im.alpha_composite(pup_turn(min(5, i - 86), 6, back=True) if i < 92 else samoyed.pup(), (63, 20))
    h = Drawing(W, 64)
    glow = [(70, 40, 1, 0), (60, 34, -1, 3), (78, 36, 1, 6), (66, 30, -1, 9)]
    bits(i, 40, glow, [["g"], ["gG", "Gg"], ["G"]], {"g": "#ffc652", "G": "#fff0a8"}, fall=-.7, last=16)(h)
    if 50 <= i < 70:
        fog(h, 70, 40, (i - 50) % 10)
    im.alpha_composite(h.image())
    return im


def pup_turn(i, n, back=False):
    """It turns the way it does everything: with a lot of snow."""
    k = min(i, n - 1 - i)
    q = [dict(hip=(20, 31), chest=(29.6, 31), head=(-1, 1, 0)), dict(hip=(23, 31), chest=(29, 31), nh=(21, 40), fh=(25, 39), nf=(30, 39), ff=(33, 40), head=(-2, 1, 2)), dict(hip=(26, 31), chest=(28, 30.6), nh=(25, 39), fh=(28, 40), nf=(28, 40), ff=(30, 39), head=(-4, 1, 2))][k]
    im = samoyed.pup(**q, tail=6 * k)
    return im if (i < n / 2) != back else mirror(im)


def samoyed_clips():
    c = {}

    def add(name, n, draw, fps=12, loop=True, **more):
        c[name] = dict(n=n, draw=draw, fps=fps, loop=loop, **more)
    late = lambda i, n: 1 if i % n >= n // 2 else 0  # noqa: E731
    add("idle", 24, lambda i, n: g(chest=(45, 40 + .6 * late(i, 24)), head=(0, late(i - 1, 24), 0), tail=wave(i, 24, 4), light=(round(wave(i, 24, 1)), 0), eyes="shut" if i in (19, 20) else "open", ears=.3 if i in (8, 9) else 0))
    add("go", 8, trot, speed=2.25)
    add("sprint", 8, run, speed=5)
    add("fetch", 8, carry, speed=2.25)
    add("out_fetch", 16, delivers, loop=False, frame=(136, 64))
    add("turn", 8, turn, loop=False)
    # the wind tells him who is coming
    add("look", 32, lambda i, n: g(chest=(45, 39.6), head=(0, 1 - (1 if i % 8 in (2, 3) else 0), -12 if i < 16 else -9), tail=wave(i, 16, 3), ears=[0, .3, .5, .3][i % 4] if 18 <= i < 26 else 0, mouth="shut", eyes="shut" if i < 5 or i > 28 else "open", light=(round(wave(i, 16, 1)), 0), after=lambda d: fog(d, 69, 24, i % 16)))
    add("search", 24, snow_beard)
    # the lantern close to the ground, so that he can read what is written there
    add("read", 24, lambda i, n: g(steps(i, n, .4, 3, 2, order=(0, .5, .75, .25), stance=.74), chest=(45.6, 42), head=(3, 8 + (i // 6) % 2, 16), light=(3 + round(wave(i, 24, 1)), -3), tail=-4 + wave(i, 24, 2), mouth="shut", eyes="shut" if i in (17, 18) else "low"), speed=.4)
    add("work", 24, ties)
    add("wait", 44, snowflake, pose="sit")
    # his kind talks: a long "woo", with the nose up
    woo = [(0, {}), (2, dict(head=(0, 2, 6), eyes="shut", mouth="shut")), (5, dict(head=(-1, 2, -22), mouth="open", ears=.6, chest=(44, 39.6))), (12, dict(head=(-1, 2, -26))), (16, dict(head=(0, 0, 0), ears=0.0, mouth="smile", eyes="happy", chest=(45, 40))), (19, dict(eyes="open"))]
    add("call", 20, lambda i, n: g(keys(M, woo, n)[i], tail=wave(i, 10, 5) if i < 19 else 0, after=lambda d: (fog(d, 68, 17, i - 5), fog(d, 68, 16, i - 9))), loop=False)
    add("cheer", 21, whirls, loop=False)
    add("oops", 23, lump, loop=False)
    # the lantern burns lower, and higher, as he breathes
    add("sleep", 16, lambda i, n: g(LIE, hip=(27, 51 - (.7 if 4 <= i < 12 else 0)), head=(3, 5 - (1 if 5 <= i < 12 else 0), 12), eyes="shut", mouth="shut", after=lambda d: (fog(d, 71, 44, i - 5), d.dots(["G"], 60, 48, {"G": "#fff0a8"}) if i < 8 else None)), fps=8, pose="lie")
    add("greet", 28, paw_please, loop=False)
    add("ready", 12, pulls)
    # from one paw to the other: he does not like it when you are not well
    add("worry", 24, lambda i, n: g(chest=(45 + wave(i, 24, 1.2), 40.6), hip=(25 + wave(i, 24, .8), 41), nf=(45.6, 60 - (2.4 if 2 <= i < 8 else 0)), ff=(52.6, 60 - (2.4 if 14 <= i < 20 else 0)), head=(1, 4, 5), ears=.8, tail=-14, mouth="shut", eyes="shut" if i in (10, 11) else "low", light=(round(wave(i, 24, 1.4)), 0)))
    # he lies down for it: this can take a while
    add("watch", 24, lambda i, n: g(LIE, hip=(27, 51 - .5 * late(i, 24)), head=(0, late(i - 1, 24), 0 if i < 13 else 5 if i < 22 else 2), tail=wave(i, 24, 3), mouth="shut", eyes="shut" if i in (11, 12) else "open"), pose="down")
    add("enter_down", 13, lies, loop=False)
    add("leave_down", 9, lambda i, n: lies([12, 10, 9, 8, 6, 4, 3, 1, 0][i], 13), loop=False)
    # side to side, and the lantern too: there is a song in it
    add("glad", 24, lambda i, n: g(chest=(45 + wave(i, 24, 1.6), 40), hip=(25 + wave(i, 24, 1), 41), tail=wave(i, 24, 7, 1, 2), eyes="happy", mouth="pant" if i % 12 < 6 else "smile", head=(round(wave(i, 24, 1)), 1 if i % 12 < 6 else 0, wave(i, 24, 7)), light=(round(wave(i, 24, 2.4, 1, 3)), 0)))
    # he stands in the wind, and lets it blow
    add("proud", 16, lambda i, n: g(chest=(45, 39.4), head=(0, 1, -7), tail=10 + wave(i, 8, 5) + wave(i, 4, 2), ears=.2 + .2 * (i % 4 < 2), eyes="happy", light=(-2 + round(wave(i, 8, 1)), 0), after=lambda d: [flake(d, 78 - ((i * 5 + k * 23) % 80), 10 + (k * 13) % 44 + (i + k) % 3, k % 2 == 0) for k in range(5)]))
    add("celebrate", 26, dive, loop=False, out=(10, shakes_hat))
    add("fidget", 24, nudge, loop=False)
    add("drink", 12, eats_snow)
    add("care", 96, shelter, loop=False, frame=(170, 64), guest=(66, 51))
    sit = [(0, {}), (4, dict(hip=(27, 48), chest=(44.6, 41), nh=(30, 60), fh=(35, 60), head=(0, 1, 2), mouth="shut")), (7, dict(**SIT, head=(0, 0, 0)))]
    add("enter_sit", 8, lambda i, n: g(keys(M, sit, n)[i]), loop=False)
    add("leave_sit", 7, lambda i, n: g(keys(M, sit, 8)[[7, 6, 5, 3, 2, 1, 0][i]]), loop=False)

    def beds(i):
        if i < 13:
            return lies(i, 13)
        t = soft((i - 12) / 6)
        return g(LIE, mouth="shut", head=(3 * t, 5 * t, 12 * t), eyes="open" if i < 15 else "low" if i < 18 else "shut")
    add("enter_lie", 19, lambda i, n: beds(i), loop=False)
    add("leave_lie", 13, lambda i, n: beds([18, 16, 15, 13, 12, 10, 9, 8, 6, 4, 3, 1, 0][i]), loop=False)
    return c


def small_clips():
    def snowball(i, n):
        """It pushes a ball of snow that does not want to go."""
        a = wave(i, n, 1)

        def ball(d):
            d.part(d.shape().oval(46.6 + a, 36, 5.4, 5.4), SNOW)
            t = i / n * 6.28
            d.dots(["s"], int(46.6 + a + 2.6 * math.cos(t)), int(36 + 2.6 * math.sin(t)), FLAKE)
        return samoyed.pup(hip=(19 + a * .6, 30), chest=(30 + a, 31), nf=(34, 40), ff=(37, 40), head=(1 + round(a), 3, 10), tail=wave(i, 4, 8), eyes="happy" if 5 <= i < 9 else "open", mouth="shut", after=ball)

    def plough(i, n):
        """The snow is as high as its belly. It goes through."""
        f = {}
        for k, name in enumerate(("nh", "fh", "nf", "ff")):
            dx, dy = gait(i, n, 2.25, 2, (0, .5, .5, 0)[k])
            f[name] = (P_AT[name][0] + dx, P_AT[name][1] + dy)
        return samoyed.pup(**f, chest=(30, 30.6 + (i % 4 < 2) * .8), hip=(19, 30 + (i % 4 >= 2) * .8), head=(0, 1 if i % 4 < 2 else 0, wave(i, n, 5, 2)), tail=wave(i, 8, 8), after=lambda d: powder(d, i, 8, 42, 40, 4, 8, 3))
    return {
        "go": dict(n=8, fps=12, loop=True, speed=2.25, draw=plough),
        "turn": dict(n=6, fps=12, loop=False, draw=lambda i, n: pup_turn(i, n)),
        "stay": dict(n=16, fps=12, loop=True, draw=lambda i, n: samoyed.pup(tail=wave(i, 8, 5), eyes="shut" if i == 10 else "open")),
        "work": dict(n=12, fps=12, loop=True, draw=snowball),
    }
