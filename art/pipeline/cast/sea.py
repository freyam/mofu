"""The open sea of the dolphin: a big sky, small islands, a boat for the bottles, and a lighthouse."""
from __future__ import annotations

import numpy as np
from PIL import Image

from critter import Drawing, rgb
from places import BAYER, H, W, bands, over, ridge, tinted, wave
from village import snowy

SKY = {"day": ["#4fa6e0", "#8accf0", "#c9ecf8", "#fdf6e0"], "morning": ["#8cb0e4", "#d8c2e2", "#ffcfc6", "#ffeccc"], "golden": ["#4d58a4", "#a878b4", "#f2937e", "#ffd08c"], "night": ["#0c1436", "#152150", "#24376e", "#38508a"]}
ROCK = ("#4a4f66", "#6d738c", "#959bb0", "#c0c6d4")
CLOUD = ("#c4d8ea", "#dfecf6", "#f6fbff", "#ffffff")
WOOD = ("#5a3528", "#8f5a3e", "#bb8056", "#dfaa7c")


def cloud(w, h, seed):
    d = Drawing(w, h)
    s = d.shape()
    r = np.random.default_rng(seed)
    n = max(4, w // 9)
    for k in range(n):
        x = 6 + k * (w - 12) / (n - 1)
        q = (h - 5) * (.34 + .3 * np.sin(np.pi * (k + .6) / n) + r.uniform(-.1, .1))
        s.oval(x, h - 3 - q * .8, q + .8, q)
    d.part(s, CLOUD, line=False, light=.5, dark=-.05)
    a = d.px
    a[h - 3:] = 0
    return d.image()


def sea(time="day"):
    """The layers in the light of this hour. All hours have the same shapes."""
    lit, wet = (lambda im: tinted(im, time)), (lambda im: snowy(im, time))
    sky = bands(SKY[time], [14, 28, 40])
    far = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for x, y, w, h, k in ((6, 22, 50, 18, 1), (84, 26, 38, 16, 8), (140, 18, 62, 21, 3), (214, 25, 42, 17, 11)):
        over(far, cloud(w, h, k), x, y)
    isles = ridge(lambda x: 47 - max(0, 9 - abs(x - 60) * .42) - max(0, 5.4 - abs(x - 84) * .4) - max(0, 6.4 - abs(x - 226) * .34), "#7fb0c8", None, "#a4cbd8")
    far.alpha_composite(isles)
    near = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = np.zeros((H, W, 4), np.uint8)
    a[44:] = (*rgb("#5fb4dc"), 255)
    a[44] = (*rgb("#d6f2fa"), 255)
    k = np.random.default_rng(4)
    for _ in range(34):
        x, y, n = int(k.integers(0, 246)), int(k.integers(46, 54)), int(k.integers(3, 9))
        a[y, x:x + n] = (*rgb("#8fd2ec" if _ % 3 else "#d6f2fa"), 255)
    near.alpha_composite(Image.fromarray(a))
    d = Drawing(26, 26)  # a small sail, far away
    s = d.shape
    d.part(s().poly([(12, 3), (12, 19), (3, 19)], .4), CLOUD, depth=.4)
    d.part(s().poly([(14, 6), (14, 19), (21, 19)], .4), ("#b8584a", "#d8786a", "#f09a88", "#ffc0b0"), depth=.4)
    d.part(s().poly([(4, 20), (22, 20), (19, 24), (7, 24)], .5), WOOD, depth=.5)
    over(near, d.image(), 142, 24)
    f = np.zeros((H, W, 4), np.uint8)
    for x in range(W):
        y = 53 + int(round(1.1 * np.sin(2 * np.pi * x * 6 / W) + .7 * np.sin(2 * np.pi * x * 13 / W + 1)))
        f[y:, x] = (*rgb("#3590c4"), 255)
        f[y, x] = (*rgb("#bfe8f6"), 255)
        f[y + 1, x] = (*rgb("#66b8de"), 255)
        y = 62 + int(round(1.2 * np.sin(2 * np.pi * x * 5 / W + 2) + .8 * np.sin(2 * np.pi * x * 9 / W)))
        f[y:, x] = (*rgb("#2878ae"), 255)
        f[y, x] = (*rgb("#66b8de"), 255)
    for _ in range(26):
        x, y, n = int(k.integers(0, 244)), int(k.integers(56, 71)), int(k.integers(4, 11))
        f[y, x:x + n] = (*rgb("#4ea6d4" if y < 62 else "#3590c4"), 255)
    front = np.zeros((H, W, 4), np.uint8)
    for x in range(W):
        h = 1 + int(round(2.6 + 1.6 * np.sin(2 * np.pi * x * 4 / W + .6) + .8 * np.sin(2 * np.pi * x * 9 / W)))
        front[H - h:, x] = (*rgb("#1f6296"), 255)
        front[H - h, x] = (*rgb("#7cc6e6"), 255)
    return [sky, wet(far), wet(near), wet(Image.fromarray(f)), wet(Image.fromarray(front))]


GLASS = {"green": ("#2f6a58", "#55a088", "#8fd0b4", "#d2f4e2"), "blue": ("#2f568c", "#5a88c4", "#93bcec", "#d6eafc"), "amber": ("#8a5418", "#c98a30", "#f0b858", "#ffe6aa"), "rose": ("#8f4058", "#cc7088", "#f2a4b4", "#ffd8e0")}


def bottle(colour="green", y=0, lean=0.0, wet=True):
    """A letter in a bottle. In a frame of 32 x 48, the water at 41."""
    d = Drawing(32, 48)
    s = d.shape
    c = GLASS["green"]
    d.move(0, y, -24 + lean, (16, 39))
    d.part(s().poly([(18, 23), (22, 23), (22, 30), (24.4, 33), (24.4, 47), (15.6, 47), (15.6, 33), (18, 30)], .8), c, depth=.7)
    d.part(s().poly([(17.8, 35), (22.2, 35), (22.2, 45), (17.8, 45)], .4), ("#a08a68", "#e6d8b8", "#fbf3dc", "#ffffff"), depth=.3)
    d.dots(["l.l", ".l."], 19, 38, {"l": "#a08a68"})
    d.part(s().poly([(18, 20.4), (22, 20.4), (22, 25), (18, 25)], .3), WOOD, depth=.6)
    d.dots(["w", "w", "w", "w"], 17, 35, {"w": c[3]})
    d.move()
    if wet:
        from otter import water
        water(d, 0, 0, 32, 41)
    # the other glasses last: under the water they all look the same
    was = d.px[..., :3].copy()
    for p, q in zip(c, GLASS[colour]):
        d.px[(was == rgb(p)).all(-1) & (d.px[..., 3] > 0), :3] = rgb(q)
    return d.image()


def boat_back():
    d = Drawing(72, 46)
    s = d.shape
    d.part(s().limb([(16, 2), (16, 34)], [1.3, 1.5]), WOOD)
    d.part(s().poly([(17.6, 3), (31, 8), (17.6, 13)], .5), ("#1f5f6a", "#2f8a92", "#4fb4b8", "#94e0de"), depth=.5)
    d.part(s().oval(37, 28, 29, 4), WOOD, light=.9)
    return d.image()


def boat():
    d = Drawing(72, 46)
    s = d.shape
    p = d.part(s().poly([(4, 26), (20, 29), (54, 29), (70, 23), (63, 40), (56, 44), (16, 44), (9, 39)], 1.8), ("#1f4f62", "#2f7a8c", "#4fa6b2", "#8fd8d8"), depth=.6)
    d.part(s().limb([(4, 26.4), (20, 29.6), (54, 29.6), (69.4, 23.6)], [1.7] * 4), ("#a89a94", "#e4dcd4", "#fbf7f2", "#ffffff"))
    d.part(s().poly([(8, 37), (64, 37), (62, 39.6), (10, 39.6)]), ("#fbf7f2",) * 4, line=False, on=[p])
    d.dots([".r.r.", "rrrrr", ".rrr.", "..r.."], 52, 32, {"r": "#ffd166"})
    return d.image()


def lighthouse(time="day"):
    """The door of the sea: whoever is out there finds the way by it."""
    d = Drawing(78, 70)
    s = d.shape
    lamp = {"day": ("#a88a4a", "#f2dc98", "#fff2c4", "#ffffff"), "morning": ("#a88a4a", "#f2dc98", "#fff2c4", "#ffffff")}.get(time, ("#c07a1e", "#ffc64e", "#ffe28a", "#fffbe0"))
    d.part(s().poly([(4, 66), (8, 56), (17, 53), (24, 47), (52, 47), (60, 52), (70, 55), (75, 66)], 2), ROCK, depth=.6)
    for pts in ([(14, 59), (22, 60)], [(54, 57), (64, 59)], [(33, 62), (44, 62)]):
        d.part(s().limb(pts, [.7, .4]), (ROCK[1],) * 4, line=False)
    t = d.part(s().poly([(29, 50), (32, 24), (46, 24), (49, 50)], .6), ("#8f8a94", "#d6d2d8", "#f7f5f4", "#ffffff"), depth=.5)
    for y0, y1 in ((28, 33), (38, 43)):
        q = s().poly([(20, y0), (60, y0), (60, y1), (20, y1)])
        d.part(q, ("#a8452e", "#d85c3e", "#f07c58", "#ffa888"), line=False, on=[t], depth=.01, light=2, dark=-2)
    a = d.px
    own = d.owner == t
    edge = own & ~(np.roll(own, 1, 1) & np.roll(own, -1, 1))
    a[edge, :3] = rgb("#8f8a94")
    d.part(s().poly([(27.6, 22), (50.4, 22), (49, 25.4), (29, 25.4)], .6), ("#2f3f56", "#47607e", "#6484a4", "#8cacc8"), depth=.6)
    d.part(s().poly([(33, 13.4), (45, 13.4), (45, 22.4), (33, 22.4)], .4), lamp, depth=.4)
    for x in (36, 41):
        d.dots(["o"] * 8, x, 14, {"o": "#47607e"})
    d.part(s().poly([(31, 14.6), (39, 7.6), (47, 14.6)], .8), ("#a8452e", "#d85c3e", "#f07c58", "#ffa888"))
    d.part(s().poly([(35, 50), (35, 43.6), (39, 41), (43, 43.6), (43, 50)], 1), ("#2f3f56", "#47607e", "#5c7c9c", "#7c9cb8"), depth=.3)
    keep = {rgb(c) for c in lamp} if time in ("golden", "night") else ()
    return tinted(d.image(), time, keep)


def gull(up=0):
    d = Drawing(18, 10)
    d.dots([["w.......w", ".ww...ww.", "...wgw..."], ["..........", "www...www", "...wgw..."]][up], 4, 3, {"w": "#ffffff", "g": "#9fb4c8"})
    return d.image()


def bottle_clips(colour="green"):
    bob = [0, 0, 1, 1, 1, 1, 0, 0]
    land = [(0, -6), (-2, 2), (-3, 9), (-2, 14), (0, 18), (0, 15), (0, 12), (0, 14), (0, 14)]
    return {
        "go": dict(frames=[bottle(colour, bob[i], [0, 5, 9, 11, 9, 5, 0, -3][i]) for i in range(8)], fps=12, loop=True, speed=2.6),
        "stay": dict(frames=[bottle(colour, bob[(i // 2) % 8], [0, 3, 6, 8, 9, 8, 6, 3, 0, -2, -3, -2, 0, 0, 0, 0][i // 2]) for i in range(32)], fps=12, loop=True),
        "home": dict(frames=[bottle(colour, y - 13, 10 + lean, False) for y, lean in land], fps=12, loop=False, rise=13),
        "leap": dict(frames=[bottle(colour, 0, -30 + 26 * i, False) for i in range(6)], fps=12, loop=True),
    }


def beam(n=12, w=150, h=26):
    """The light of the lighthouse goes round. A few bright points in the dark, no more."""
    out = []
    for i in range(n):
        a = np.zeros((h, w, 4), np.uint8)
        far = w * abs(np.cos(np.pi * i / n)) ** 1.5 if i < n else 0
        for x in range(w):
            back = w - x
            if back < far:
                half = 1 + back * .075
                for y in range(h):
                    if abs(y - h / 2) < half and BAYER[y % 4, x % 4] < .5 - .44 * back / w - .12 * abs(y - h / 2) / half:
                        a[y, x] = (*rgb("#ffe9a0" if back < 50 else "#c9bd94"), 255)
        out.append(Image.fromarray(a))
    return out


def marker():
    """A small buoy that shows the way."""
    d = Drawing(18, 30)
    s = d.shape
    d.part(s().poly([(5, 24), (6.6, 10), (11.4, 10), (13, 24)], .5), ("#1f5f6a", "#2f8a92", "#4fb4b8", "#94e0de"))
    d.part(s().poly([(5.8, 15), (12.2, 15), (12.6, 19), (5.4, 19)]), ("#fbf7f2",) * 4, line=False)
    d.part(s().oval(9, 24, 7, 3), ("#1f4f62", "#2f7a8c", "#4fa6b2", "#8fd8d8"))
    d.part(s().oval(9, 6.6, 2.4, 2.8), ("#a87a1e", "#e6b03a", "#ffd166", "#fff0b0"))
    from otter import water
    water(d, 0, 0, 18, 24)
    return d.image()


def far_gulls(n=8):
    return [gull(1 if i in (2, 3, 6) else 0) for i in range(n)]
