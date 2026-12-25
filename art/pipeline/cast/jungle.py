"""The jungle canopy of the bird: a thick branch high over the trees, a nest for the fruit, and a hollow trunk."""
from __future__ import annotations

import numpy as np
from PIL import Image

from critter import Drawing, rgb
from places import H, W, bands, over, ridge, tinted, wave

SKY = {"day": ["#8fd8c8", "#bfeccb", "#eefbc8"], "morning": ["#9cc0d8", "#f2cdbc", "#ffeeb8"], "golden": ["#6a78b0", "#e89a7c", "#ffd37c"], "night": ["#0e1a38", "#162c4a", "#22485c"]}
DEEP = ("#1c4a40", "#296454", "#3a7f66", "#57a07c")
LEAF = ("#1f5a34", "#318046", "#4fa858", "#8ad47a")
LIME = ("#4a7a24", "#6fa534", "#9ccb4a", "#d2ee86")
BARK = ("#4a2e24", "#6f4836", "#93644a", "#b88a66")
MOSS = ("#3f6a2a", "#5c9038", "#86b84c", "#bade78")


def palm(d, x, y, long, turns, ramp, wide=2.8):
    """Broad leaves from one point."""
    for t in turns:
        a = np.radians(t)
        ex, ey = x + np.cos(a) * long, y + np.sin(a) * long
        mx, my = x + np.cos(a) * long * .5, y + np.sin(a) * long * .5 - long * .14
        d.part(d.shape().limb([(x, y), (mx, my), (ex, ey + long * .1)], [wide * .4, wide, .5]), ramp)
        d.part(d.shape().limb([(x, y), (mx, my), (ex * .8 + x * .2, ey * .8 + y * .2)], [.3, .4, .3]), (ramp[1],) * 4, line=False)


def bloom(d, x, y, colour):
    d.dots([".pp.pp.", "pPPpPPp", "pPpypPp", ".ppypp.", "..p.p.."], int(x - 3), int(y - 2), {"p": colour[1], "P": colour[2], "y": "#ffd05a"})


PINKS, ORANGE = ("#8a2a58", "#e0588e", "#ff9cc0"), ("#9a4a12", "#f0883a", "#ffc07a")


def jungle(time="day"):
    """The layers in the light of this hour. All hours have the same shapes."""
    lit = lambda im: tinted(im, time)  # noqa: E731
    sky = bands(SKY[time], [16, 34])
    far = ridge(lambda x: 26 + wave(x, (4, 2, .1), (2.4, 5, .4), (1.6, 13, .2)), "#9ad2b8", None, "#b8e4c6")
    mid = ridge(lambda x: 35 + wave(x, (3, 3, .5), (2, 7, .1), (1.4, 17, .6)), "#6cb498", None, "#86c8a6")
    far.alpha_composite(mid)
    near = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for x, w in ((18, 11), (96, 8), (150, 13), (226, 9)):  # trunks that go down into the green
        d = Drawing(26, 72)
        d.part(d.shape().poly([(13 - w * .4, 0), (13 + w * .4, 0), (13 + w * .55, 72), (13 - w * .55, 72)]), ("#3f6a5e", "#4c7c6c", "#5e907c", "#74a68c"), depth=.6)
        over(near, d.image(), x - 13, 0)
    d = Drawing(150, 40)  # leaves at the top, like a curtain
    r = np.random.default_rng(7)
    for k in range(13):
        x = 6 + k * 11.5
        palm(d, x, 0, r.uniform(12, 19), (60, 90, 122), DEEP if k % 2 else ("#235444", "#33705a", "#468c6c", "#62aa80"), 3.2)
    over(near, d.image(), -8, -3)
    over(near, d.image(), 128, -4)
    for x, n in ((44, 22), (122, 29), (196, 20), (244, 26)):  # lianas
        v = Drawing(12, 44)
        v.part(v.shape().limb([(6, 0), (4.6, n * .5), (6.4, n)], [.8, .8, .8]), (DEEP[1],) * 4, line=False)
        for q in range(4, n, 5):
            v.dots(["gg."] if q % 2 else [".gg"], 4, q, {"g": DEEP[3]})
        over(near, v.image(), x, 0)
    low = Drawing(270, 40)  # bushes far below the branch
    for k in range(20):
        palm(low, 6 + k * 13.4, 38, r.uniform(15, 22), (-140, -108, -72, -40), DEEP, 3.4)
    over(near, low.image(), -6, 27)
    f = np.zeros((H, W, 4), np.uint8)
    for x in range(W):  # the branch: moss above, bark below
        top = 54 + int(round(.7 * np.sin(2 * np.pi * x * 3 / W)))
        end = 66 + int(round(1.4 * np.sin(2 * np.pi * x * 2 / W + 1) + .8 * np.sin(2 * np.pi * x * 7 / W)))
        f[top:end, x] = (*rgb(BARK[2]), 255)
        f[end - 4:end, x] = (*rgb(BARK[1]), 255)
        f[end - 1, x] = (*rgb(BARK[0]), 255)
        drip = 4 + int(2.6 * abs(np.sin(x * .7)) + 1.6 * abs(np.sin(x * .23)))
        f[top:top + drip, x] = (*rgb(MOSS[2]), 255)
        f[top + drip - 1:top + drip + 1, x] = (*rgb(MOSS[1]), 255)
        f[top, x] = (*rgb(MOSS[0]), 255)
        f[top + 1, x] = (*rgb(MOSS[3]), 255)
    k = np.random.default_rng(5)
    for _ in range(22):
        x, y, n = int(k.integers(0, 246)), int(k.integers(61, 64)), int(k.integers(4, 11))
        f[y, x:x + n] = (*rgb(BARK[3] if _ % 3 else BARK[1]), 255)
    fr = Drawing(272, 20)
    for q in range(17):
        palm(fr, 8 + q * 16, 20, r.uniform(10, 14), (-158, -122, -90, -58, -22), LEAF if q % 3 else LIME, 2.4)
    front = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    over(front, fr.image(), -8, 53)
    return [sky, lit(far), lit(near), lit(Image.fromarray(f)), lit(front)]


FRUIT = {"mango": ("#9a4412", "#ee7f2c", "#ffae46", "#ffe08a"), "plum": ("#4c2c84", "#7348b4", "#9a72dc", "#d2baf8"), "lime": ("#3f7a2c", "#68ac3a", "#a0d656", "#dcf4a0"), "berry": ("#1f4f94", "#3678cc", "#64a6f0", "#b4d8ff")}


def fruit(colour="mango", y=0, roll=0.0, flat=0.0):
    """In a frame of 32 x 48, on the line at 45."""
    d = Drawing(32, 48)
    s = d.shape
    d.move(0, y + flat, roll, (16, 38.6))
    b = d.part(s().oval(16, 38.6, 6.4 + flat, 6.4 - flat), FRUIT[colour])
    d.part(s().limb([(16, 33), (17, 29.6)], [.8, .7]), BARK)
    d.part(s().limb([(17, 31), (21, 28.4), (24.4, 29)], [.6, 2, .5]), LEAF)
    d.dots(["w", "w"], 13, 36, {"w": FRUIT[colour][3]})
    return d.image()


def nest_back():
    d = Drawing(70, 30)
    d.part(d.shape().oval(35, 14, 28, 5), ("#4a3018", "#5f4020", "#74502a", "#74502a"))
    return d.image()


def nest():
    d = Drawing(70, 30)
    s = d.shape
    N = ("#5a3a1a", "#94682e", "#c0904a", "#e6c07c")
    b = d.part(s().poly([(4, 13), (20, 16), (50, 16), (66, 13), (62, 22), (52, 28), (18, 28), (8, 22)], 3), N, depth=.7)
    r = np.random.default_rng(4)
    for k in range(34):  # twigs
        x, y = r.uniform(6, 60), r.uniform(15, 27)
        d.part(s().limb([(x, y), (x + r.uniform(5, 10), y + r.uniform(-2.4, 2.4))], [.5, .4]), (N[1 + 2 * (k % 2)],) * 4, line=False, on=[b])
    for pts in ([(4, 14), (-1, 9)], [(64, 14), (70, 8)], [(10, 16), (4, 18)]):
        d.part(s().limb(pts, [1, .6]), N)
    palm(d, 9, 25, 11, (-160, -120), LEAF, 2.4)
    return d.image()


def hollow(time="day"):
    """The door of the jungle: a hollow in a great trunk. It is warm in there."""
    d = Drawing(88, 72)
    s = d.shape
    light = ("#5a3a26", "#8a5a34", "#b07a44", "#cc9a5c") if time in ("day", "morning") else ("#b5601a", "#f09a2e", "#ffc652", "#ffe89a")
    t = d.part(s().poly([(20, 0), (66, 0), (64, 24), (68, 48), (80, 62), (82, 70), (6, 70), (10, 60), (20, 46), (24, 24)], 1), BARK, depth=.6)
    for pts in ([(29, 0), (30, 18), (27, 34)], [(57, 0), (58, 20), (62, 40)], [(24, 52), (18, 62)], [(66, 54), (72, 62)], [(50, 0), (49, 9)]):
        d.part(s().limb(pts, [.7] * len(pts)), (BARK[1],) * 4, line=False, on=[t])
    d.part(s().oval(43, 38, 14, 16.6), (BARK[0], BARK[1], BARK[3], BARK[3]))
    d.part(s().oval(43, 39, 11, 13.8), ("#24161a", "#2e1e22", "#3a282a", "#3a282a"), depth=.2)
    d.part(s().poly([(33, 46), (53, 46), (50, 53), (36, 53)], 2.4), light, depth=.3)
    d.part(s().oval(43, 54, 13, 2.6), MOSS)
    palm(d, 14, 66, 17, (-150, -110, -72, -36), LEAF, 3)
    palm(d, 74, 66, 17, (-144, -104, -66, -30), LIME, 3)
    palm(d, 64, 4, 17, (34, 70, 110), LIME, 3)
    bloom(d, 24, 58, PINKS)
    bloom(d, 66, 55, ORANGE)
    keep = {rgb(c) for c in light} if time in ("golden", "night") else ()
    return tinted(d.image(), time, keep)


def plant(seed=0):
    d = Drawing(26, 20)
    palm(d, 13, 19, 13, (-150, -115, -80, -45), LIME if seed % 2 else LEAF, 2.6)
    bloom(d, 13, 8, PINKS if seed % 2 else ORANGE)
    return d.image()


def fruit_clips(colour="mango"):
    land = [(0, .9), (-2, 0), (-4, 0), (-4, 0), (-2, 0), (0, .5), (-1, 0), (0, 0)]
    return {
        "go": dict(frames=[fruit(colour, 0, -45 * i) for i in range(8)], fps=12, loop=True, speed=3.4),
        "stay": dict(frames=[fruit(colour, 0, {16: 6, 17: 12, 18: 14, 19: 8, 20: -4, 21: -8, 22: -4}.get(i, 0)) for i in range(24)], fps=12, loop=True),
        "home": dict(frames=[fruit(colour, y - 13, -10 + 5 * min(n, 6), flat) for n, (y, flat) in enumerate(land)], fps=12, loop=False, rise=13),
    }


def butterfly(n=16):
    out = []
    for i in range(n):
        d = Drawing(28, 20)
        x, y = int(round(9 + 6 * np.sin(2 * np.pi * i / n))), int(round(8 + 4 * np.sin(4 * np.pi * i / n)))
        d.dots([["oo.oo", "obkbo", ".oko."], [".o.o.", ".bkb.", ".oko."], ["..k..", "..k..", "..k.."]][(0, 1, 2, 1)[i % 4]], x, y, {"o": "#e0588e", "b": "#ffd05a", "k": "#3a2030"})
        out.append(d.image())
    return out


def fireflies(n=24):
    """Small lights at night."""
    out = []
    for i in range(n):
        d = Drawing(90, 26)
        for k, (x, y) in enumerate(((8, 14), (30, 6), (47, 18), (66, 8), (82, 16))):
            glow = np.sin(2 * np.pi * (i / n + k * .23))
            if glow > -.2:
                px, py = int(x + 3 * np.sin(2 * np.pi * (i / n + k * .4))), int(y + 2 * np.sin(4 * np.pi * i / n + k))
                d.dots([".g.", "gGg", ".g."] if glow > .6 else ["G"], px - (1 if glow > .6 else 0), py - (1 if glow > .6 else 0), {"g": "#c8a83c", "G": "#fff0a0"})
        out.append(d.image())
    return out
