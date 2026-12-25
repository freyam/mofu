"""The river cove of the otter: green hills, a waterfall, reeds, and a flat rock for the clams."""
from __future__ import annotations

import numpy as np
from PIL import Image

from critter import Drawing, rgb
from places import H, W, bands, haze, over, ridge, tinted, tree, wave
from village import snowy

SKY = {"day": ["#7cc4e6", "#aee0ea", "#e4f4e2"], "morning": ["#a4c0e6", "#f0ccd0", "#ffeccb"], "golden": ["#6c78bc", "#e2938e", "#ffc98c"], "night": ["#101a40", "#1c2c5c", "#30467a"]}
LEAF = ("#245a48", "#357a5a", "#4f9c6a", "#83c484")
OLIVE = ("#3f6338", "#5c8544", "#7fa652", "#b0cc74")
ROCK = ("#4c5568", "#6f7a8c", "#96a1ae", "#c2cad0")
REED = ("#3a6a3c", "#569048", "#7cb258", "#a9d27c")


def cove(time="day"):
    """The layers in the light of this hour. All hours have the same shapes."""
    lit = lambda im: tinted(im, time)  # noqa: E731
    sky = bands(SKY[time], [18, 34])
    far = ridge(lambda x: 27 + wave(x, (5, 1, .2), (3, 3, .5), (1, 9, 0)), "#a5cfc4", None, "#c0e0d2")
    mid = ridge(lambda x: 35 + wave(x, (3.4, 2, .6), (1.6, 5, .1)), "#74b09a", None, "#90c6a8")
    far.alpha_composite(mid)
    near = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i, (x, w, h, leaf) in enumerate(((-8, 34, 40, LEAF), (22, 26, 32, OLIVE), (44, 30, 37, LEAF), (84, 26, 30, OLIVE), (104, 32, 38, LEAF), (216, 28, 36, OLIVE), (236, 26, 33, LEAF))):
        over(near, haze(tree(w, h, leaf, seed=i + 40), "#a5cfc4", .2), x, 50 - h)
    # the cliff and the waterfall
    d = Drawing(96, 50)
    s = d.shape
    stone = ("#5d7a7c", "#7d9a98", "#a1b9b2", "#c6d6cb")
    d.part(s().poly([(0, 50), (4, 40), (12, 38), (15, 27), (24, 25), (28, 12), (44, 9), (58, 10), (64, 19), (76, 21), (80, 33), (90, 36), (96, 50)], 1.6), stone, depth=.45)
    for pts in ([(16, 34), (23, 35)], [(30, 20), (36, 21)], [(29, 31), (36, 30)], [(20, 43), (30, 44)], [(60, 28), (69, 29)], [(63, 40), (74, 41)], [(76, 43), (84, 44)]):
        d.part(s().limb(pts, [.7, .4]), (stone[1],) * 4, line=False)
    for pts, k in (([(26, 13), (34, 9), (44, 7.6), (58, 8.6), (62, 13)], 2.6), ([(12, 28), (18, 25.6), (25, 25.4)], 2.2), ([(63, 20.6), (70, 19.6), (78, 23)], 2.2), ([(1, 41), (7, 38.6), (13, 38.6)], 1.9), ([(80, 34.6), (86, 34.6), (92, 38)], 1.9)):
        d.part(s().limb(pts, [k * .8] + [k] * (len(pts) - 2) + [k * .8]), LEAF, depth=.8)
    a = d.px
    for y in range(8, 50):  # the water falls in two steps
        x0, x1 = (41, 53) if y < 30 else (38, 57)
        for x in range(x0, x1):
            v = (x * 7 + (x // 3) * 5) % 9
            a[y, x] = (*rgb("#ffffff" if (y + v * 5) % 13 < 3 or y in (30, 31) else "#bfe9f2" if v < 5 else "#94d3e6"), 255)
    near.alpha_composite(d.image(), (134, 2))
    over(near, haze(tree(22, 26, OLIVE, seed=61), "#a5cfc4", .15), 196, 4)
    over(near, haze(tree(18, 20, LEAF, seed=62), "#a5cfc4", .15), 146, 9)
    shore = ridge(lambda x: 48 + wave(x, (1, 3, .2), (.7, 7, 0)), "#6f9c58", "#3f6338", "#9cc074")
    near.alpha_composite(shore)
    f = np.zeros((H, W, 4), np.uint8)
    f[50:] = (*rgb("#6cc4d8"), 255)
    f[50] = (*rgb("#3b6a5c"), 255)
    f[51:53] = (*rgb("#a6e2ea"), 255)
    f[57:] = (*rgb("#46a8c8"), 255)
    f[64:] = (*rgb("#3492b6"), 255)
    k = np.random.default_rng(3)
    for lo, hi, n, c in ((53, 57, 16, "#a6e2ea"), (57, 64, 26, "#6cc4d8"), (57, 64, 12, "#c4f0f2"), (64, 72, 20, "#46a8c8"), (55, 60, 10, "#46a8c8")):
        for _ in range(n):
            x, y, m = int(k.integers(0, 244)), int(k.integers(lo, hi)), int(k.integers(4, 12))
            f[y, x:x + m] = (*rgb(c), 255)
    for x in range(176, 200):  # foam at the foot of the fall
        f[50 + (x % 3), (x - 6) % W] = (*rgb("#ffffff"), 255)
    front = np.zeros((H, W, 4), np.uint8)
    for x in range(W):
        h = 1 + int(round(2.2 + 1.4 * np.sin(2 * np.pi * x * 5 / W) + .8 * np.sin(2 * np.pi * x * 11 / W)))
        front[H - h:, x] = (*rgb("#2a7ea4"), 255)
        front[H - h, x] = (*rgb("#7ccfe0"), 255)
    wet = lambda im: snowy(im, time)  # noqa: E731  in the evening the water is rose, like the sky
    return [sky, lit(far), lit(near), wet(Image.fromarray(f)), wet(Image.fromarray(front))]


def reeds(w=30, h=40, seed=0, cattails=3):
    d = Drawing(w, h)
    s = d.shape
    r = np.random.default_rng(seed)
    for k in range(9):
        x = 3 + k * (w - 6) / 8
        top = r.uniform(4, h * .5)
        d.part(s().poly([(x - 1.3, h), (x + r.uniform(-3, 3), top), (x + 1.3, h)], .2), REED, depth=.8)
    for k in range(cattails):
        x, top = 7 + k * (w - 14) / max(1, cattails - 1), 5 + (k * 7) % 9
        d.part(s().limb([(x, h), (x + .6, top)], [.6, .5]), (REED[1],) * 4, line=False)
        d.part(s().limb([(x + .6, top + 1), (x + .5, top + 7)], [1.6, 1.6]), ("#5a3422", "#7f4c30", "#a06a44", "#bd8a60"))
    return d.image()


def rock_back():
    d = Drawing(70, 26)
    d.part(d.shape().oval(35, 13, 30, 5), ROCK, light=.3)
    return d.image()


def rock():
    d = Drawing(70, 26)
    d.part(d.shape().poly([(3, 13), (12, 10.6), (35, 12.6), (58, 10.6), (67, 13), (63, 22), (54, 25), (14, 25), (7, 22)], 2.4), ROCK, depth=.6)
    d.dots(["ggg.gg", ".gggg."], 8, 12, {"g": "#7fa652"})
    d.dots(["gg.ggg.g", "..ggg..."], 48, 12, {"g": "#7fa652"})
    return d.image()


PLUM, PINK, SAND, MINT = ("#5a5080", "#8478b0", "#b0a4d6", "#dcd4f2"), ("#8f3f5c", "#cc6a88", "#f09cae", "#ffd0d6"), ("#8a6238", "#c69a62", "#ecc88e", "#fff0cc"), ("#2c6a5c", "#4a9a84", "#7cc8ac", "#bcecd6")


def clam_top(d, x, y, colour=PLUM, size=1.0, gap=0.0, peek=False):
    """A clam that stands on (x, y)."""
    s, k = d.shape, size
    d.part(s().oval(x, y - 3 * k, 7.4 * k, 3 * k), colour)
    if gap:
        d.part(s().oval(x, y - 4.6 * k, 6.4 * k, 1.6 + gap / 2), ("#46291f",) * 4, line=False)
        if peek:
            d.dots(["W..W"], int(x - 2), int(y - 5.4 * k), {"W": "#ffffff"})
    t = y - gap
    d.part(s().poly([(x - 7.6 * k, t - 4 * k), (x - 6 * k, t - 9.4 * k), (x, t - 12 * k), (x + 6 * k, t - 9.4 * k), (x + 7.6 * k, t - 4 * k)], 1.6 * k), colour)
    for a in (-3.6, 0, 3.6):
        d.part(s().limb([(x + a * .4 * k, t - 5 * k), (x + a * k, t - 9.6 * k)], [.4, .4]), (colour[1],) * 4, line=False)
    if not gap:
        n = int(10 * k) + 1
        d.dots(["w" * n], int(round(x - n / 2)), int(y - 4 * k), {"w": "#fff6e6"})


def clam(colour=PLUM, pad=True, y=0, gap=0.0, peek=False, slide=0):
    """A clam on a lily pad: it floats. In a frame of 32 x 48, on the line at 45."""
    d = Drawing(32, 48)
    s = d.shape
    if pad:
        d.move(0, y)
        d.part(s().oval(16, 45, 10.6, 2.9).cut(s().poly([(16, 45), (26, 41), (28, 45)])), ("#2c6a48", "#3f8c58", "#5eb06e", "#92d490"))
        d.move()
        for x in (3 - slide % 3, 26 + slide % 3):
            d.dots(["lll"], x, 47, {"l": "#bfeef2"})
    clam_top(d, 16, 44 + y, colour, 1.0, gap, peek)
    return d.image()


def clam_clips(colour=PLUM):
    land = [(0, 2.4), (-2, 1), (-3, 0), (-2, 0), (0, 1), (0, 0), (0, 0)]
    bob = [0, 0, 1, 1, 1, 0, 0, 0]
    return {
        "go": dict(frames=[clam(colour, True, bob[i], slide=i) for i in range(8)], fps=12, loop=True, speed=2.6),
        # now and then it opens a little, and looks
        "stay": dict(frames=[clam(colour, True, 1 if 6 <= i % 16 < 12 else 0, {19: 1.0, 20: 2.0, 21: 2.4, 22: 2.4, 23: 2.4, 24: 2.4, 25: 2.0, 26: 1.0}.get(i, 0), 21 <= i < 25, i // 4) for i in range(32)], fps=12, loop=True),
        "home": dict(frames=[clam(colour, False, y - 9, gap) for y, gap in land], fps=12, loop=False, rise=9),
        # the pad stays in the water
        "leap": dict(frames=[clam(colour, False, 0, .8)], fps=12, loop=True),
    }


def pier(time="day"):
    """The door of the cove: a boat house on posts, with reeds at its foot."""
    d = Drawing(84, 66)
    s = d.shape
    wood = ("#5a3a2c", "#8a5e44", "#b0805c", "#d2a67c")
    for x in (12, 30, 54, 72):
        d.part(s().limb([(x, 48), (x, 65)], [2, 2]), wood)
    b = d.part(s().poly([(14, 22), (70, 22), (70, 50), (14, 50)]), ("#3c5a6c", "#5a8296", "#7ca6b4", "#a4c8d0"), depth=.15)
    for x in range(18, 70, 6):
        for y in range(24, 50):
            if d.owner[y, x] == b:
                d.px[y, x, :3] = rgb("#5a8296")
    d.part(s().poly([(6, 25), (42, 3), (78, 25), (74, 29), (42, 10), (10, 29)], .8), ("#6e3a34", "#a05848", "#c67a5e", "#e49e7e"))
    d.part(s().poly([(16, 24), (42, 9), (68, 24)], .4), ("#3c5a6c", "#6a92a4", "#8cb4c0", "#a4c8d0"), depth=.2)
    d.part(s().poly([(32, 30), (52, 30), (52, 50), (32, 50)], 3), ("#26323e", "#2e3e4c", "#3a4e5e", "#3a4e5e"), depth=.2)
    d.part(s().oval(42, 19, 4, 4), ("#5a3a2c", "#e8f6f8", "#ffffff", "#ffffff") if time in ("day", "morning") else ("#5a3a2c", "#ffc85e", "#ffdf90", "#fff3c0"), depth=.2)
    d.part(s().poly([(4, 47), (80, 47), (80, 52), (4, 52)], .5), wood, depth=.5)
    glass = {rgb(c) for c in ("#ffc85e", "#ffdf90", "#fff3c0")} if time in ("golden", "night") else ()
    im = d.image()
    im.alpha_composite(reeds(26, 34, 5, 2), (0, 32))
    im.alpha_composite(reeds(24, 30, 8, 2), (60, 36))
    return tinted(im, time, glass)


def waterfall(n=13):
    """The same water as in the picture, on its way down."""
    out = []
    for i in range(n):
        a = np.zeros((42, 19, 4), np.uint8)
        for y in range(8, 50):
            x0, x1 = (41, 53) if y < 30 else (38, 57)
            for x in range(x0, x1):
                v = (x * 7 + (x // 3) * 5) % 9
                a[y - 8, x - 38] = (*rgb("#ffffff" if (y - i * 2 + v * 5) % 13 < 3 or y in (30, 31) else "#bfe9f2" if v < 5 else "#94d3e6"), 255)
        out.append(Image.fromarray(a))
    return out


def lily():
    d = Drawing(22, 12)
    s = d.shape
    d.part(s().oval(11, 8, 9, 2.7).cut(s().poly([(11, 8), (20, 4), (22, 8)])), ("#2c6a48", "#3f8c58", "#5eb06e", "#92d490"))
    d.dots([".p.p.", "pPpPp", ".pyp."], 7, 3, {"p": "#ffb3c8", "P": "#ffe0ea", "y": "#ffd166"})
    return d.image()


def dragonfly(n=16):
    out = []
    for i in range(n):
        d = Drawing(26, 16)
        x, y = int(round(7 + 4 * np.sin(2 * np.pi * i / n))), int(round(6 + 2 * np.sin(4 * np.pi * i / n)))
        d.dots(["bbbbbbB"], x, y, {"b": "#2f7fb0", "B": "#174a6a"})
        d.dots(["w.w.", ".ww."] if i % 2 else ["....", "wwww"], x + 2, y - 2, {"w": "#e9fbff"})
        out.append(d.image())
    return out
