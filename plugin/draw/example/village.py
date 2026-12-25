"""The snowy village, where Mochi lives. This is the example: one whole world in one file, `world.py` beside the animal.

It has five parts: what it is called, the land in five layers, the things that are collected, the home and the door,
and what else stands and moves there. GUIDE.md says what each must have. Do not copy a thing from here: a new world is new.
"""
from functools import lru_cache

import numpy as np
from PIL import Image

from critter import Drawing, rgb
from land import H, W, bands, haze, over, ridge, tinted, wave

# ---- what it is called
NAME = "The snowy village"
LINE = "ground"  # or "water": there the animal swims
ITEM = ["parcel", "parcels"]  # one for each file that Claude changes

# ---- the land
SNOW = ("#7f93c0", "#c3d1ec", "#e8eefa", "#ffffff")
WOOD = ("#4c2f2c", "#744a3e", "#966450", "#b98468")
SKY = {"day": ["#6fa3d8", "#9cc4e8", "#cfe3f2"], "morning": ["#8fa8dc", "#e3bfd6", "#ffdcc8"], "golden": ["#54609f", "#b483b4", "#ffb79a"], "night": ["#0f1534", "#1b2550", "#2f3d74"]}
LIT = {"day": ("#ffe09a", "#fff4cf"), "morning": ("#ffd98a", "#fff1c4"), "golden": ("#ffc85e", "#ffefb0"), "night": ("#ffc65a", "#fff0b0")}


@lru_cache(None)
def pine(w, h, green=("#1f4350", "#2c5d66", "#3b7a7c", "#579a94"), snow=1.0):
    d = Drawing(w, h)
    s = d.shape
    cx = w / 2
    d.part(s().poly([(cx - 1.6, h - 7), (cx + 1.6, h - 7), (cx + 1.8, h), (cx - 1.8, h)]), WOOD)
    for k in range(3):
        top, low, half = h * (.02 + .22 * k), h * (.44 + .23 * k), w * (.24 + .11 * k)
        zig = [(cx, top), (cx + half, low), (cx + half * .55, low - 1.6), (cx + half * .2, low + 1), (cx - half * .2, low - 1), (cx - half * .6, low + .6), (cx - half, low)]
        d.part(s().poly(zig, .4), green)
        if snow:
            d.part(s().poly([(cx, top), (cx + half * .5, top + (low - top) * .52), (cx + half * .16, top + (low - top) * .42), (cx - half * .12, top + (low - top) * .66), (cx - half * .34, top + (low - top) * .5), (cx - half * .66, top + (low - top) * .72)], .3), SNOW, line=False)
    return d.image()


def cabin(w, h, glass, wood=WOOD, smoke=True):
    d = Drawing(w, h)
    s = d.shape
    roof = h * .5
    if smoke:
        d.part(s().poly([(w * .68, 4), (w * .68 + 5, 4), (w * .68 + 5, roof), (w * .68, roof)]), ("#4a4058", "#6b5f7c", "#8a7e9a", "#a89cb6"), depth=.4)
        d.part(s().poly([(w * .68 - 1, 2), (w * .68 + 6, 2), (w * .68 + 6, 5), (w * .68 - 1, 5)], .6), SNOW, depth=.6)
    b = d.part(s().poly([(4, roof - 4), (w - 4, roof - 4), (w - 4, h), (4, h)]), wood, depth=.15)
    for y in range(int(roof), h, 4):
        for x in range(5, w - 5):
            if d.owner[y, x] == b:
                d.px[y, x, :3] = rgb(wood[1])
    d.part(s().poly([(0, roof + 1), (w * .24, 5), (w * .76, 5), (w, roof + 1), (w - 3, roof + 3), (3, roof + 3)], 1.6), SNOW, depth=.7)
    for x in range(4, w - 4, 5):  # icicles
        d.px[int(roof) + 3:int(roof) + 5 + (x // 5) % 2, x, :] = (*rgb(SNOW[1]), 255)
    n = max(1, (w - 12) // 12)
    for k in range(n):
        x = int(8 + k * (w - 16) / n + ((w - 16) / n - 7) / 2)
        y = int(roof) + 6
        if y + 7 < h:
            d.px[y - 1:y + 7, x - 1:x + 8] = (*rgb(wood[0]), 255)
            d.px[y:y + 6, x:x + 7] = (*rgb(glass[0]), 255)
            d.px[y:y + 2, x:x + 3] = (*rgb(glass[1]), 255)
            d.px[y:y + 6, x + 3] = (*rgb(wood[1]), 255)
    return d.image()


def snowy(im, time, keep=()):
    """Snow takes the colour of the sky: rose in the evening, where a warm tint would turn it to sand."""
    if time != "golden":
        return tinted(im, time, keep)
    a = np.array(im.convert("RGBA"))
    c = a[..., :3].astype(float)
    new = np.clip(np.round(c * (.92, .76, .86) + (12, 14, 20)), 0, 255).astype(np.uint8)
    same = np.zeros(a.shape[:2], bool)
    for k in keep:
        same |= (a[..., :3] == k).all(-1)
    a[..., :3] = np.where((a[..., 3:] > 0) & ~same[..., None], new, a[..., :3])
    return Image.fromarray(a)


def layers(time):
    """The layers in the light of this hour. All hours have the same shapes."""
    glass = LIT[time]
    warm = {rgb(c) for c in glass}
    lit = lambda im: snowy(im, time, warm)  # noqa: E731
    sky = bands(SKY[time], [20, 38])
    far = ridge(lambda x: 24 + wave(x, (6, 2, .1), (3, 5, .4), (1.4, 11, 0)), "#9fb6dc")
    a = np.array(far)
    for x in range(W):  # white tops
        y = int(np.argmax(a[:, x, 3] > 0))
        deep = 3 + int(2.4 * abs(np.sin(x * .8)) + 2 * abs(np.sin(x * .31)))
        a[y:y + deep, x, :3] = rgb("#dfe9f8")
    far = Image.fromarray(a)
    r = np.random.default_rng(5)
    for x in range(0, W, 7):  # a dark wood: the white dog stands out before it
        h = int(r.integers(26, 38))
        over(far, pine(15, h, ("#2c5470", "#386481", "#447390", "#5686a2"), .0), x + int(r.integers(-2, 3)), 53 - h)
    near = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hill = ridge(lambda x: 50 + wave(x, (1.6, 1, .3), (1, 3, .1)), "#b9caea", None, "#dfe8f8")
    for i, (x, w, h) in enumerate(((-6, 24, 44), (12, 20, 36), (30, 24, 43), (52, 22, 38), (74, 24, 42), (94, 26, 48), (114, 20, 37), (131, 24, 44), (172, 22, 38), (188, 26, 47), (238, 20, 38))):
        over(near, pine(w, h), x, 55 - h)
    near.alpha_composite(hill)
    for x, w, h in ((148, 30, 25), (206, 38, 30)):
        over(near, haze(cabin(w, h, glass), "#8fa8d6", .0), x, 56 - h)
    field = np.zeros((H, W, 4), np.uint8)
    field[54:] = (*rgb("#dbe5f7"), 255)
    field[54] = (*rgb("#9fb2da"), 255)
    field[55:57] = (*rgb("#f4f8ff"), 255)
    k = np.random.default_rng(9)
    for _ in range(26):
        x, y, n = int(k.integers(0, 246)), int(k.integers(58, 66)), int(k.integers(3, 9))
        field[y, x:x + n] = (*rgb("#bccbea"), 255)
    for _ in range(24):
        x, y = int(k.integers(0, 254)), int(k.integers(58, 67))
        field[y, x:x + 2] = (*rgb("#ffffff"), 255)
    front = np.zeros((H, W, 4), np.uint8)
    for x in range(W):
        h = 4 + int(round(1.8 * np.sin(2 * np.pi * x * 3 / W) + 1.2 * np.sin(2 * np.pi * x * 7 / W + 1)))
        front[H - h:, x] = (*rgb("#f7faff"), 255)
        front[H - h, x] = (*rgb("#a9bbe0"), 255)
    return [sky, lit(far), lit(near), lit(Image.fromarray(field)), lit(Image.fromarray(front))]


PAPERS = {"blue": (("#27407a", "#3a5fae", "#5a86d8", "#8fb4f2"), "#ffd166"), "green": (("#1f5a46", "#2f8062", "#49a883", "#86d3b0"), "#fff3e2"), "kraft": (("#6b4a30", "#a47a50", "#cba070", "#e6c49a"), "#3a8f74"), "plum": (("#542f5e", "#7c4a88", "#a86cb4", "#d09cd8"), "#ffd166")}


def parcel(colour="kraft", y=0.0, flat=0.0, lean=0.0, bow_up=0, w=15, h=13):
    """In a frame of 32 x 48, on the line at 45."""
    d = Drawing(32, 48)
    c, ribbon = PAPERS[colour]
    w, h = w + flat, h - flat
    x, top = 16 - w / 2, 45 - h
    d.move(0, y, lean, (16, 45))
    d.part(d.shape().poly([(x, top), (x + w, top), (x + w, top + h), (x, top + h)], .4), c, depth=.4)
    b = d.part(d.shape().poly([(15, top + 1), (17, top + 1), (17, 44), (15, 44)]), (ribbon,) * 4, line=False, on=[1])
    d.part(d.shape().poly([(x + 1, top + h / 2 - 1), (x + w - 1, top + h / 2 - 1), (x + w - 1, top + h / 2 + .4), (x + 1, top + h / 2 + .4)]), (ribbon,) * 4, line=False, on=[1, b])
    d.dots(["rr..rr", "r.rr.r", ".rrrr."], 13, int(round(top)) - 3 - bow_up, {"r": ribbon})
    return d.image()


def sled_back():
    d = Drawing(66, 34)
    d.part(d.shape().poly([(8, 18), (58, 18), (56, 24), (10, 24)], .6), WOOD, depth=.5)
    return d.image()


def sled():
    d = Drawing(66, 34)
    s = d.shape
    I = ("#1f5a46", "#2f8062", "#49a883", "#86d3b0")
    d.part(s().limb([(4, 31.6), (30, 32), (56, 31.6), (62, 27), (60, 21.6)], [1.3] * 5), I)
    for x in (14, 32, 48):
        d.part(s().limb([(x, 24), (x, 31)], [1.4, 1.4]), WOOD)
    b = d.part(s().poly([(6, 17), (58, 17), (55, 26), (9, 26)], .8), WOOD, depth=.5)
    for x in range(8, 57):
        if d.owner[21, x] == b:
            d.px[21, x, :3] = rgb(WOOD[0])
    d.part(s().limb([(6, 17), (4, 9), (2.6, 5)], [1.4, 1.3, 1.3]), WOOD)
    return d.image()


def parcel_clips(colour="kraft"):
    """It slides and hops over the snow on its own."""
    land = [(0, 1.8), (-2, 0), (-3, 0), (-2, 0), (0, 1), (0, 0), (0, .4), (0, 0)]
    return {
        "go": dict(frames=[parcel(colour, -[0, 2, 4, 4, 2, 0, 0, 0][i], [1, 0, 0, 0, 0, 1.4, .6, 0][i], [0, -6, -5, 0, 5, 3, 0, 0][i], 1 if i in (4, 5) else 0) for i in range(8)], fps=12, loop=True, speed=3),
        "stay": dict(frames=[parcel(colour, 0, [0, .8, 0, .5, 0, 0][i - 18] if i >= 18 else 0, 0, 1 if i in (20, 22) else 0) for i in range(24)], fps=12, loop=True),
        "home": dict(frames=[parcel(colour, y - 15, flat, 0, 1 if n in (1, 2, 3) else 0) for n, (y, flat) in enumerate(land)], fps=12, loop=False, rise=15),
    }


def flakes(n=24, w=64):
    """A curtain of snow that repeats to both sides and in time."""
    out = []
    r = np.random.default_rng(6)
    seeds = [(int(r.integers(0, w)), int(r.integers(0, H)), 1 if k % 3 else 2, k) for k in range(9)]
    for i in range(n):
        a = np.zeros((H, w, 4), np.uint8)
        for x0, y0, times, k in seeds:
            y = int(y0 + i * H * times / n) % H
            x = int(round(x0 + 2.4 * np.sin(2 * np.pi * (i / n + k / 7)))) % w
            a[y, x] = (255, 255, 255, 255)
            if times == 2:
                a[y, (x + 1) % w] = a[(y + 1) % H, x] = a[(y + 1) % H, (x + 1) % w] = (255, 255, 255, 255)
        out.append(Image.fromarray(a))
    return out


def post(time="day"):
    """The door of the village: the cabin where the parcels come from."""
    glass = LIT[time]
    im = Image.new("RGBA", (74, 60))
    im.alpha_composite(cabin(74, 58, glass, ("#472a2e", "#7a4844", "#a0645a", "#c48874")), (0, 2))
    d = Drawing(74, 60)
    s = d.shape
    d.part(s().poly([(28, 38), (46, 38), (46, 60), (28, 60)], 1.6), ("#1f4a44", "#2c6a5c", "#3f8a74", "#6ab59a"), depth=.3)
    d.part(s().oval(37, 45, 4.4, 4.4).cut(s().oval(37, 45, 2, 2)), ("#1f4a34", "#2f7a4c", "#46a064", "#7ccc8c"))
    d.dots(["y"], 43, 50, {"y": "#ffd166"})
    im.alpha_composite(d.image())
    return snowy(im, time, {rgb(c) for c in glass})

# ---- what is collected: the same three clips in every paper. The first one is drawn, the others only change its colours
def items():
    return [parcel_clips(c) for c in ("kraft", "blue", "green", "plum")]


# ---- the home, the door, and what else stands and moves there
def things(s):
    """s.pic(name, picture or pictures, ax, ay): (ax, ay) is the point of the picture that stands at (x, y)."""
    sky = s.sky(sun=178, moon=196)
    s.pic("sled_back", sled_back(), 33, 33)
    s.pic("sled", sled(), 33, 33)
    s.pic("post", post("day"), 37, 58, times=post)
    s.pic("flakes", flakes(), 0, 0, 8, fixed=True)
    s.pic("pine", pine(20, 34), 10, 33)
    s.pic("small_pine", pine(14, 22), 7, 21)
    return sky + [
        # the snow falls behind the hero, so that his face stays clear
        *({"pic": "flakes", "on": "ridge", "x": x, "y": 0, "delay": (x // 64 % 3) * -700} for x in range(-192, 512, 64)),
        {"pic": "pine", "on": "ground", "every": 57, "mix": ["pine", "small_pine", "small_pine"]},
        {"pic": "sled_back", "on": "ground", "x": 44}, {"pic": "sled", "on": "home", "x": 44}, {"pic": "post", "on": "front", "x": 308},
    ]
