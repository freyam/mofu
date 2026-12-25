"""The autumn park and the rooftops: five layers each, 256 px that repeat, and the things in them."""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from PIL import Image

from critter import Drawing, rgb

W, H, LINE = 256, 72, 56
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32


def bands(colours, stops, soft=7):
    """Flat sky bands that melt into each other with a dither."""
    y = np.arange(H)[:, None] + (np.tile(BAYER, (H // 4, W // 4)) - .5) * soft
    out = np.zeros((H, W, 4), np.uint8)
    out[...] = (*rgb(colours[0]), 255)
    for c, s in zip(colours[1:], stops):
        out[np.broadcast_to(y > s, (H, W))] = (*rgb(c), 255)
    return Image.fromarray(out)


def ridge(f, fill, edge=None, top=None):
    """Land under the line f(x), which must repeat after 256."""
    out = np.zeros((H, W, 4), np.uint8)
    for x in range(W):
        y = int(round(f(x)))
        out[y:, x] = (*rgb(fill), 255)
        if top:
            out[y:y + 2, x] = (*rgb(top), 255)
        if edge:
            out[y, x] = (*rgb(edge), 255)
    return Image.fromarray(out)


def haze(im, colour, much):
    """Air between us and the thing: the hero must be the strongest colour on the stage."""
    a = np.array(im)
    a[..., :3] = np.round(a[..., :3] * (1 - much) + np.array(rgb(colour)) * much)
    return Image.fromarray(a)


TIMES = ("day", "morning", "golden", "night")


def tint(colour, time, much=1.0):
    """A colour at another hour. `much` is less for the hero, who must stay easy to see."""
    r, g, b = colour[:3]
    if time == "morning":
        to = (r * .9 + 26, g * .86 + 24, b * .86 + 26)
    elif time == "golden":
        to = (r * 1.0 + 8, g * .87 + 4, b * .74 + 10)
    elif time == "night":
        to = (r * .4 + 10, g * .44 + 14, b * .56 + 42)
    else:
        return r, g, b
    return tuple(int(max(0, min(255, round(p + (q - p) * much)))) for p, q in zip((r, g, b), to))


def tinted(im, time, keep=(), much=1.0):
    a = np.array(im.convert("RGBA"))
    colours, at = np.unique(a[..., :3].reshape(-1, 3), axis=0, return_inverse=True)
    new = np.array([c if tuple(c) in keep else tint(tuple(int(v) for v in c), time, much) for c in colours], np.uint8)
    a[..., :3] = np.where(a[..., 3:] > 0, new[at.reshape(-1)].reshape(a.shape[0], a.shape[1], 3), a[..., :3])
    return Image.fromarray(a)


def wave(x, *parts):
    return sum(a * np.sin(2 * np.pi * (k * x / W + p)) for a, k, p in parts)


def over(base, im, x, y):
    """Pastes with wrap-around, so the layer repeats."""
    for dx in (-W, 0, W):
        t = Image.new("RGBA", base.size, (0, 0, 0, 0))
        t.paste(im, (x + dx, y))
        base.alpha_composite(t)


@lru_cache(None)
def tree(w, h, leaf, trunk=("#5a3526", "#7a4a33", "#96603f", "#b07a50"), seed=0, stem=.36):
    d = Drawing(w, h)
    s = d.shape
    cx = w / 2
    d.part(s().poly([(cx - w * .07, h * .55), (cx + w * .07, h * .55), (cx + w * .1, h), (cx - w * .1, h)], .4), trunk)
    r = np.random.default_rng(seed)
    crown = s().oval(cx, h * .36, w * .36, h * .27)
    for k in range(6):
        a = k / 6 * 2 * np.pi + r.uniform(-.2, .2)
        crown.oval(cx + np.cos(a) * w * .26, h * .37 + np.sin(a) * h * .17, w * .19, h * .16)
    p = d.part(crown, leaf, light=.6, dark=-.02)
    for _ in range(int(w * .5)):  # a few leaves catch the light
        x, y = r.integers(3, w - 3), r.integers(2, int(h * .6))
        if d.owner[y, x] == p and d.owner[y, x + 1] == p and tuple(d.px[y, x, :3]) == rgb(leaf[2]):
            d.px[y, x:x + 2, :3] = rgb(leaf[3])
    return d.image()


MAPLE = ("#8f2f1c", "#c4482a", "#e36a35", "#f79a55")
GOLD = ("#9a5f1a", "#cf8c25", "#efb53a", "#ffd876")
BUSH = ("#59631f", "#7b8733", "#99a344", "#bac25f")
RUST = ("#7a2f22", "#a8432e", "#c95f3f", "#e08a5c")
FAINT = [("#b98a86", "#cfa196", "#deb3a2", "#e8c4b0"), ("#b99c7e", "#d2b48f", "#e2c69e", "#ecd6b2")]


PARK_SKY = {"day": ["#8cc0e4", "#b7d9ea", "#fdeed6"], "morning": ["#a9c4e8", "#f2cfd6", "#ffe9cc"], "golden": ["#8a8fc8", "#f0a68c", "#ffd796"], "night": ["#141a40", "#222b5c", "#3b4078"]}


def park(time="day"):
    """The layers in the light of this hour. All hours have the same shapes."""
    day = park_day(PARK_SKY[time])
    return [day[0]] + [tinted(im, time) for im in day[1:]]


def park_day(sky):
    sky = bands(sky, [18, 36])
    far = ridge(lambda x: 39 + wave(x, (3, 1, .1), (1.6, 3, .4)), "#c3b7c4", None)
    r = np.random.default_rng(8)
    for i, x in enumerate(range(6, 256, 17)):
        t = tree(18, 20, FAINT[i % 2], ("#a48a86",) * 4, i)
        over(far, t, int(x + r.integers(-3, 4)), 25 + int(r.integers(0, 4)))
    near = ridge(lambda x: 50 + wave(x, (2.4, 1, .55), (1.2, 2, .2)), "#b9a14a", "#7f6a2c", "#cdb95f")
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i, (x, w, h, leaf) in enumerate(((2, 34, 42, GOLD), (52, 26, 32, RUST), (136, 36, 42, MAPLE), (100, 24, 28, RUST), (184, 32, 40, RUST), (222, 26, 33, MAPLE))):
        over(base, tree(w, h, leaf, seed=i + 3), x, 52 - h + (i % 2))
    base = haze(base, "#e9dcd8", .26)
    base.alpha_composite(near)
    field = np.zeros((H, W, 4), np.uint8)
    field[54:] = (*rgb("#a3a848"), 255)
    field[54] = (*rgb("#6e7a2e"), 255)
    field[55:57] = (*rgb("#c2c566"), 255)
    k = np.random.default_rng(4)
    for _ in range(34):
        x, y = int(k.integers(0, 254)), int(k.integers(58, 64))
        field[y, x:x + 2] = (*rgb("#87903a"), 255)
    for _ in range(46):  # fallen leaves
        x, y, c = int(k.integers(0, 253)), int(k.integers(57, 66)), ["#e36a35", "#efb53a", "#c4482a"][k.integers(3)]
        field[y, x:x + 2] = (*rgb(c), 255)
        field[y - 1, x + 1] = (*rgb(c), 255)
    front = np.zeros((H, W, 4), np.uint8)
    for x in range(W):
        h = 3 + int(2.2 * abs(np.sin(x * .9)) + 1.6 * abs(np.sin(x * .37 + 1)))
        front[H - h:, x] = (*rgb("#76802f"), 255)
        front[H - h, x] = (*rgb("#59631f"), 255)
    for _ in range(40):
        x, c = int(k.integers(1, 252)), ["#e36a35", "#efb53a", "#c4482a", "#f79a55"][k.integers(4)]
        y = int(k.integers(66, 71))
        front[y, x:x + 3] = (*rgb(c), 255)
        front[y - 1, x + 1] = (*rgb(c), 255)
    return [sky, far, base, Image.fromarray(field), Image.fromarray(front)]


def ball():
    d = Drawing(16, 14)
    d.part(d.shape().oval(8, 8, 5.6, 5.6), ("#7f8f1c", "#aebf2a", "#d3e34a", "#eef79a"))
    d.dots(["..w", ".w.", "w..", "w..", ".w."], 4, 5, {"w": "#fbffe0"})
    d.dots([".w", "w.", "w.", ".w"], 10, 7, {"w": "#fbffe0"})
    return d.image()


def basket_back():
    d = Drawing(62, 34)
    d.part(d.shape().oval(31, 16.4, 24, 3.8), ("#5d3a22", "#5d3a22", "#6e4629", "#6e4629"))
    return d.image()


def basket():
    """The front of it: what lies inside shows over the rim."""
    d = Drawing(62, 34)
    s = d.shape
    b = d.part(s().poly([(7, 17), (55, 17), (51, 33.4), (11, 33.4)], 1.6), ("#6b4024", "#a9743f", "#cb9553", "#e6b873"))
    for y in range(20, 33, 3):
        for x in range(8, 55):
            if d.owner[y, x] == b and tuple(d.px[y, x, :3]) != rgb("#6b4024") and (x + y) % 6 < 3:
                d.px[y, x, :3] = rgb("#a9743f")
    d.part(s().limb([(6.6, 17), (31, 19.6), (55.4, 17)], [1.8, 1.8, 1.8]), ("#6b4024", "#b98148", "#dba863", "#f0ca8c"))
    return d.image()


def hedge():
    """The door of the park: a great tree with bushes at its foot. Someone always comes out of it."""
    d = Drawing(92, 66)
    d.px[:] = 0
    im = Image.new("RGBA", (92, 66))
    im.alpha_composite(tree(66, 64, MAPLE, seed=2), (13, 2))
    s = d.shape
    for x, w, c in ((18, 15, BUSH), (74, 15, BUSH), (45, 21, BUSH)):
        p = d.part(s().oval(x, 57, w, 12).oval(x - w * .5, 60, w * .6, 9).oval(x + w * .5, 60, w * .6, 9), c, light=.6)
        r = np.random.default_rng(x)
        for _ in range(60):
            a, b = int(r.integers(2, 89)), int(r.integers(46, 64))
            if d.owner[b, a] == p and d.owner[b, a + 1] == p and tuple(d.px[b, a, :3]) == rgb(c[2]):
                d.px[b, a:a + 2, :3] = rgb([c[3], c[1], "#e36a35"][_ % 3])
    im.alpha_composite(d.image())
    return im


def leaf_fall(n=24):
    """One leaf on its way down."""
    out = []
    for i in range(n):
        d = Drawing(22, 48)
        t = i / n
        if t < .9:
            x, y = int(9 + 6 * np.sin(t * 9.4)), int(2 + t * 44)
            d.dots([[".s.", "sss", ".q."], ["s..", ".ss", "s.q"], [".q.", "sss", ".s."], ["..s", "ss.", "q.s"]][(i // 2) % 4], x, y, {"s": "#e36a35", "q": "#8f2f1c"})
        out.append(d.image())
    return out


def mushroom():
    d = Drawing(9, 8)
    d.dots(["..ooo..", ".orrro.", "orwrrwo", "ooooooo", "..www..", "..www.."], 1, 2, {"o": "#7a4a2c", "r": "#c98a4a", "w": "#fbe9cd"})
    return d.image()


def tuft():
    d = Drawing(12, 7)
    d.dots(["..g....g...", ".gg.g..gg.g", ".gGgg.gGg.g", "gGGgGgGGgGg", "GGGGGGGGGGG"], 0, 2, {"g": "#c2c566", "G": "#87903a"})
    return d.image()


# ---- the rooftops ---------------------------------------------------------------------------

def house(w, h, wall, roof, lit, seed, chimney=True, glass=("#ffd97a", "#e79a4a", "#fff3bf")):
    """A small town house seen over the roofs."""
    r = np.random.default_rng(seed)
    a = np.zeros((h, w, 4), np.uint8)
    rh = int(w * .38)
    for y in range(rh):
        k = int((y + 1) / rh * (w / 2))
        a[y, w // 2 - k:w // 2 + k] = (*rgb(roof[1]), 255)
        a[y, w // 2 - k:w // 2 - k + 2] = (*rgb(roof[2]), 255)
        a[y, w // 2 + k - 2:w // 2 + k] = (*rgb(roof[0]), 255)
        if y % 4 == 3:
            a[y, w // 2 - k + 2:w // 2 + k - 2] = (*rgb(roof[0]), 255)
    a[rh:, 2:w - 2] = (*rgb(wall[1]), 255)
    a[rh:rh + 2, 2:w - 2] = (*rgb(wall[0]), 255)
    a[rh:, w - 5:w - 2] = (*rgb(wall[0]), 255)
    for yy in range(rh + 5, h - 7, 11):
        for xx in range(6, w - 9, 9):
            on = r.random() < lit
            a[yy:yy + 6, xx:xx + 5] = (*rgb(glass[0] if on else wall[2]), 255)
            a[yy:yy + 6, xx + 2] = (*rgb(glass[1] if on else wall[0]), 255)
            a[yy + 6, xx - 1:xx + 6] = (*rgb(wall[0]), 255)
            if on:
                a[yy, xx:xx + 2] = (*rgb(glass[2]), 255)
    if chimney:
        x = int(w * .7)
        y = max(0, int(rh * .3) - 3)
        b = Image.fromarray(a)
        c = np.array(b)
        c[y:y + int(rh * .4) + 3, x:x + 5] = (*rgb(roof[0]), 255)
        c[y:y + 2, x - 1:x + 6] = (*rgb(roof[2]), 255)
        return Image.fromarray(c)
    return Image.fromarray(a)


# Day and evening are chosen by hand. The morning comes from the day, and the night from the evening.
ROOFS = {
    "day": dict(sky=["#79b8ec", "#a8d6f4", "#d3ecf8", "#fff3dc"], far=(("#9fb4d2", "#b4c6de", "#93a9c9"), ("#a29fc2", "#b1aece", "#c1bfdb")),
                walls=[("#c9b0a4", "#e6d0bf", "#8fb0cc"), ("#cfa189", "#ecc4a4", "#8eafcb"), ("#b4bacb", "#d1d7e3", "#90b1cd"), ("#ccac7c", "#ebcf9c", "#8db0cc")],
                tops=[("#9c564e", "#c2705e", "#dc9076"), ("#6c7c9a", "#8899b6", "#a7b7cf"), ("#ab5c48", "#d07a5a", "#e89c78")], air="#cfe3f4",
                lit=("#cfe8f7", "#8db3cf", "#ffffff"), tiles=("#74332f", "#b45748", "#d8785f", "#f0a083")),
    "golden": dict(sky=["#3d4f8f", "#7a74b4", "#e6a3b0", "#ffd9b0"], far=(("#8d82b8", "#9d92c4", "#887db4"), ("#7d73ac", "#897fb6", "#978dc2")),
                   walls=[("#8c6a86", "#a9839a", "#6d5a80"), ("#a2796f", "#c39a84", "#6d5a81"), ("#7c7296", "#978db0", "#5d5680"), ("#a88468", "#caa583", "#6d5a82")],
                   tops=[("#74405a", "#96546a", "#b56e7c"), ("#5a4a78", "#6f5f90", "#8a7aaa"), ("#8a4a4c", "#ab6058", "#c97c6c")], air="#8d7fc0",
                   lit=("#ffd97a", "#e79a4a", "#fff3bf"), tiles=("#5c2a35", "#93434a", "#b65a57", "#d98074")),
}
NIGHT_SKY = ["#121737", "#1d2450", "#2d3468", "#454b80"]


def roofs(time="day"):
    """The layers in the light of this hour. All hours have the same shapes."""
    look = dict(ROOFS["golden" if time in ("golden", "night") else "day"])
    shade = (lambda im, keep=(): im) if time in ROOFS else (lambda im, keep=(): tinted(im, time, keep))
    if time == "night":
        look["sky"] = NIGHT_SKY
    if time == "morning":
        look["sky"] = ["#93b4e6", "#d3c4e4", "#fbd0cc", "#ffe9c8"]
    warm = {rgb(c) for c in look["lit"]} if time == "night" else set()
    sky = bands(look["sky"], [12, 27, 42], 8)
    far = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    r = np.random.default_rng(12)
    x = 0
    for i in range(14):
        w = int(r.integers(16, 24))
        over(far, house(w, 34, *look["far"], .25, i, i % 3 == 0, look["lit"]), x, 30 + int(r.integers(0, 7)))
        x += w - 1
        if x > W:
            break
    near = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i, (x, w, h) in enumerate(((0, 34, 40), (30, 28, 32), (60, 40, 44), (98, 30, 34), (126, 36, 40), (164, 28, 31), (190, 38, 43), (226, 32, 36))):
        over(near, house(w, h, look["walls"][i % 4], look["tops"][i % 3], .55, i + 30, True, look["lit"]), x, 60 - h)
    if time == "night":
        near = shade(near, warm)
        far = haze(shade(far, warm), "#2a3166", .35)
    else:
        near, far = shade(haze(near, look["air"], .2)), shade(far)
    # the roof the cat lives on: a ridge of round tiles, then rows of tiles
    field = np.zeros((H, W, 4), np.uint8)
    o, s, b, l = (rgb(c) for c in look["tiles"])
    field[56:] = (*b, 255)
    for x in range(W):
        k = x % 16
        top = 53 + (1 if k in (0, 15) else 0)
        field[top:58, x] = (*b, 255)
        field[top, x] = (*o, 255)
        field[top + 1, x] = (*(l if 2 <= k <= 12 else b), 255)
        field[57, x] = (*s, 255)
        field[58, x] = (*o, 255)
        if k == 0:
            field[top:59, x] = (*o, 255)
    for row, y in enumerate(range(59, 72, 5)):
        for x in range(W):
            k = (x + row * 4) % 8
            field[y:min(H, y + 5), x] = (*b, 255)
            field[min(H - 1, y + (4 if 1 < k < 7 else 3)), x] = (*o, 255)
            if k == 0:
                field[y:min(H, y + 4), x] = (*s, 255)
            if k in (2, 3) and y + 1 < H:
                field[y + 1, x] = (*l, 255)
    return [sky, far, near, shade(Image.fromarray(field))]


WOOL = {"blue": ("#2c4f86", "#4474b4", "#6b9edb", "#a6cbf4"), "rose": ("#8f3558", "#c2527c", "#e57ba0", "#ffb3c8"), "mint": ("#25705f", "#3b9a82", "#66c4a6", "#a8ecd2"),
        "cream": ("#a07e58", "#d6b98c", "#f2deb6", "#fff6de")}


def wind(d, x, y, r, c):
    b = d.part(d.shape().oval(x, y, r, r), c)
    k = r / 7
    for pts in ([(-5.4, -2.4), (-1, -5), (5, -3.8)], [(-6, 1.2), (-.6, -1.8), (6.4, -.4)], [(-4.4, 4.2), (.6, 1.6), (6, 3.2)], [(-2, -6.4), (-3.6, -1.4), (-1.4, 6.2)]):
        d.part(d.shape().limb([(x + a * k, y + e * k) for a, e in pts], [.5] * 3), (c[1],) * 4, line=False, on=[b])


def wool(colour="blue", thread=True):
    d = Drawing(26, 18)
    c = WOOL[colour]
    wind(d, 14, 10.4, 7, c)
    if thread:
        d.dots(["....cc", ".ccc..", "c....."], 2, 14, {"c": c[2]})
    return d.image()


def dormer(time="golden"):
    """The attic window: where the wool and the kittens come from."""
    glass = ("#cfe8f7", "#ffffff") if time in ("day", "morning") else ("#ffcf6e", "#fff0b8")
    d = Drawing(64, 56)
    s = d.shape
    d.part(s().poly([(10, 24), (54, 24), (54, 56), (10, 56)]), ("#6b4a5c", "#b08a86", "#d8b49a", "#ecd0b4"), depth=.15)
    d.part(s().poly([(9, 28), (32, 8), (55, 28)]), ("#6b4a5c", "#b08a86", "#c9a48f", "#d8b49a"), line=False)
    d.part(s().poly([(3, 27), (32, 3), (61, 27), (57, 31), (32, 11), (7, 31)], .6), ("#4f2438", "#7e3b4d", "#a2525c", "#c97c72"))
    d.part(s().poly([(19, 28), (45, 28), (45, 54), (19, 54)], 1), ("#5a3140", "#8a4a4c", "#a8615a", "#c07a6c"), depth=.1)
    a = d.px
    a[31:52, 22:42] = (*rgb(glass[0]), 255)
    a[31:38, 22:32] = (*rgb(glass[1]), 255)
    a[40:42, 22:42] = (*rgb("#a8615a"), 255)
    a[31:52, 31:33] = (*rgb("#a8615a"), 255)
    d.part(s().poly([(16, 51), (48, 51), (48, 56), (16, 56)], .5), ("#5a3140", "#8a4a4c", "#b06a5c", "#d08e78"))
    for x, c in ((18, "#e57ba0"), (23, "#ffd2dd"), (29, "#e57ba0"), (36, "#ffd2dd"), (42, "#e57ba0")):
        d.dots([".g.", "cgc", "ccc", ".c."], x, 47, {"g": "#4f8a5c", "c": c})
    return tinted(d.image(), time, {rgb(c) for c in glass} if time == "night" else ())


def smoke(n=16):
    """Someone is at home."""
    out = []
    for i in range(n):
        d = Drawing(20, 26)
        for late in (0, .5):
            t = (i / n + late) % 1
            r = 1.2 + 2.6 * t
            if t < .86:
                d.part(d.shape().oval(6 + 7 * t + np.sin(t * 7), 23 - 19 * t, r + .8, r), ("#d9d4e6", "#e6e2ef", "#f3f1f8", "#ffffff"), line=False)
        out.append(d.image())
    return out


def pot():
    d = Drawing(14, 14)
    d.part(d.shape().poly([(3, 5), (11, 5), (10, 14), (4, 14)], .4), ("#5c2a35", "#93434a", "#b65a57", "#d98074"), depth=.6)
    d.part(d.shape().poly([(2, 2), (12, 2), (12, 5.6), (2, 5.6)], .4), ("#5c2a35", "#a34e50", "#c76a60", "#e08e7c"), depth=.5)
    return d.image()


def plant():
    d = Drawing(14, 16)
    s = d.shape
    d.part(s().oval(7, 5.4, 5.4, 4.6), ("#2f5f45", "#437f59", "#5da36e", "#86c58c"))
    for x, y in ((4, 3), (8, 2), (6, 6), (10, 5)):
        d.dots(["f"], x, y, {"f": "#ffb3c8"})
    d.part(s().poly([(3, 9), (11, 9), (10, 16), (4, 16)], .4), ("#6b4024", "#a9643f", "#cb8453", "#e6a873"), depth=.6)
    return d.image()


def show(layers, things, left=0, width=W):
    """The stage with things on the line: (image, anchor x, anchor y, x)."""
    out = Image.new("RGBA", (width, H))
    for n, im in enumerate(layers):
        if n == 4:
            for t, ax, ay, x in things:
                out.alpha_composite(t, (left + x - ax, LINE - ay)) if left + x - ax >= 0 else out.paste(t, (left + x - ax, LINE - ay), t)
        for x in range(left % W - W, width, W):
            t = Image.new("RGBA", out.size, (0, 0, 0, 0))
            t.paste(im, (x, 0))
            out.alpha_composite(t)
    return out
