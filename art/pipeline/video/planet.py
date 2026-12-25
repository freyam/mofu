"""One small planet, a real ball: seven lands round it, and everything that stands on them stands up.

The ground is a picture on the ball (`ground`), found for each pixel of the screen with a ray. Animals, trees and houses are
flat drawings that stand on it, one behind the other, and lean out the more they are at the side. What is behind the horizon
only looks over it. One light, from the upper left, falls on all of it.

Places: `lon` in degrees round the ball, `lat` in degrees up from the middle. A pixel of the art is one unit; the ball has R.
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

import doodle  # noqa: F401  (it knows where the drawing tools are)
from places import tree
from worlds import BAYER, act, cel, pack, play, rgb

R, FAR, TILT = 200.0, 700.0, math.radians(20)  # the ball, how far the eye is from its middle, and how much the axis leans away
STAND = 40.0  # the latitude on which the heroes stand
STEP = 360 / 7
HERO, CURSOR = 7.5, -11.0  # in their land: the hero a little to the right, and the cursor opposite
W, H = 1920, 1080

# who, where, in which light, what they do on top, what people say about them
LANDS = (("collie", "farm", "day", ("glad",), "", "Moss"),
         ("golden", "park", "morning", ("cheer", "glad"), "\"You're absolutely right!\"", "Biscuit"),
         ("cat", "roofs", "day", ("watch",), "Skips all permissions.", "Miso"),
         ("samoyed", "village", "night", ("greet", "glad"), "Says please to Claude.", "Mochi"),
         ("dolphin", "sea", "day", ("cheer", "glad"), "+12,482 lines. LGTM.", "Yuzu"),
         ("bird", "jungle", "morning", ("call", "glad"), "Stochastic parrot.", "Mango"),
         ("otter", "cove", "day", ("celebrate", "out_celebrate", "idle"), "3% context left. It's fine.", "Nori"))  # the last one stays: the window opens on him
SKY = [("#e6f5fb", "#93cdef", "#4f8fd0"), ("#ffd9c9", "#c3bfe6", "#7f86c8"), ("#d3eefb", "#86c5ee", "#4a86cc"), ("#5a6bc0", "#34438f", "#1d2760"),
       ("#d8f2fb", "#79bfeb", "#3b7cc4"), ("#ffe0c2", "#9fd3b4", "#4a9a8c"), ("#d9f1f6", "#86c9e6", "#4a8ecb")]
SKY = np.array([[rgb(c) for c in row] for row in SKY], float)


# ---- the ground -------------------------------------------------------------------------------

@lru_cache(None)
def noise(seed, cells=(24, 12)):
    """Soft hills of numbers from -1 to 1 that close round the ball, 720 x 360."""
    g = np.random.default_rng(seed).uniform(-1, 1, (cells[1] + 1, cells[0]))
    g = np.concatenate([g, g[:, :1]], 1)
    y, x = np.mgrid[0:360, 0:720].astype(float)
    x, y = x * cells[0] / 720, y * cells[1] / 360
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (g[j, i] * (1 - u) + g[j, i + 1] * u) * (1 - v) + (g[j + 1, i] * (1 - u) + g[j + 1, i + 1] * u) * v


GROUND = {  # dark, base, light, and what lies about
    0: ("#6f9a48", "#8fb65a", "#a9cc6c", "#f6e08a"), 1: ("#a08a45", "#b8a552", "#ccbb66", "#e2683c"), 2: ("#b4513f", "#d9705a", "#ea8b70", "#8f3a34"), 3: ("#5e70b8", "#7587cf", "#93a6e4", "#c9d6fb"),
    4: ("#2c77b8", "#3f92d2", "#6cb6e8", "#e8fbff"), 5: ("#3c7a50", "#54975c", "#74b46a", "#ff8fb0"), 6: ("#3f8fb0", "#57a9c6", "#86cbdd", "#e8fbff"),
    7: ("#2f7fc0", "#3c93d6", "#62b0e6", "#e8fbff"), 8: ("#d9b878", "#8fb96a", "#b4d487", "#fff3b0"),  # the south: an ocean, and islands nobody comes from yet
}
BANK = tuple(rgb(c) for c in ("#5f8f4e", "#7aa860", "#97c276"))


@lru_cache(None)
def ground(pond=False):
    """The picture on the ball: 1440 x 720, a quarter of a degree each. Water has a mark, because it moves."""
    h, w = 720, 1440
    lat = 90 - (np.arange(h)[:, None] + .5) / 4
    lon = (np.arange(w)[None, :] + .5) / 4
    big = lambda a: a.repeat(2, 0).repeat(2, 1)  # noqa: E731
    edge = lon + 6 * big(noise(3)) + 2.2 * big(noise(4, (72, 36)))
    north = np.floor((edge + STEP / 2) / STEP).astype(int) % 7
    south = np.where(big(noise(21, (18, 9))) + .3 * big(noise(22, (72, 36))) > .42, 8, 7)
    split = lat > 2 + 11 * big(noise(8)) + 3 * big(noise(9, (72, 36)))
    kind = np.where(split, north, south)
    n = big(noise(12, (90, 45)))
    out, wet = np.zeros((h, w, 3), np.uint8), np.zeros((h, w), bool)
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.random.default_rng(6)
    spots = r.random((h // 3 + 1, w // 3 + 1)).repeat(3, 0).repeat(3, 1)[:h, :w]
    for k, cs in GROUND.items():
        d, b, l, s = (np.array(rgb(c)) for c in cs)
        m = kind == k
        tone = np.where((n > .34)[..., None], l, np.where((n < -.36)[..., None], d, b))
        if k == 2:  # tiles, in rows that shift
            row = yy // 10
            line = (yy % 10 < 2) | ((xx + row % 2 * 9) % 18 < 2)
            tone = np.where(line[..., None], d, np.where((((xx + row % 2 * 9) // 18 * 7 + row * 5) % 11 < 3)[..., None], l, b))
        elif k in (4, 6, 7):
            tone = np.broadcast_to(b, (h, w, 3)).copy()
            wet |= m
        else:
            tone = np.where(((spots > .985))[..., None], s, np.where(((spots < .03))[..., None], d, tone))
        out[m] = tone[m]
    # the cove has green banks, and every sea a pale edge
    c = kind == 6
    off = ((lon - 6 * STEP + 180) % 360) - 180
    bank = c & ((lat > 47 + 4 * n) | (np.abs(off) > 20 + 5 * n) | (lat < 14 + 5 * n))
    out[bank] = np.where((n > .2)[..., None], BANK[2], np.where((n < -.3)[..., None], BANK[0], BANK[1]))[bank]
    wet &= ~bank
    if pond:  # where the two who swim can come close
        far = ((lon + 180) % 360) - 180
        there = (far / (31 + 3 * n)) ** 2 + ((lat - 25.5) / (7.6 + 1.4 * n)) ** 2 < 1
        out[there], wet = rgb("#4ba3d4"), wet | there
        kind = np.where(there, 7, kind)
    shore = np.zeros_like(wet)
    for dy, dx in ((0, 5), (0, -5), (4, 0), (-4, 0)):
        shore |= wet & ~np.roll(np.roll(wet, dy, 0), dx, 1)
    out[shore] = rgb("#dff6fa")
    seam = (kind != np.roll(kind, 2, 1)) | (kind != np.roll(kind, 2, 0))
    out[seam & ~wet & ~shore] = (out[seam & ~wet & ~shore] * .8).astype(np.uint8)
    return out, wet & ~shore, kind


# ---- what stands on it ------------------------------------------------------------------------

LEAF = {"farm": [("#2f6b3a", "#4b9446", "#6cb352", "#94cf68")], "park": [("#8f3f2a", "#c9603c", "#ec8a4e", "#ffb878"), ("#96601f", "#cf9434", "#f0bd55", "#ffdf90"), ("#7e3340", "#ad5150", "#d07664", "#eda084")],
        "cove": [("#2d6650", "#458c66", "#65ad7c", "#93cc98"), ("#51703a", "#76984a", "#9dbb60", "#c3d886")], "jungle": [("#1d4f3e", "#2f7452", "#4b9a64", "#7cc07c")]}


def cut(scene, light, box, ground_=None):
    """A piece of a layer of the plugin: a house, a cabin. What has the colour of the ground is left out."""
    p = pack(scene)
    a = p.picture(p.info["pics"]["near"], light)[box[1]:box[3], box[0]:box[2]].copy()
    if ground_:
        for c in ground_:
            a[(np.abs(a[..., :3].astype(int) - np.array(c)).sum(-1) < 6), 3] = 0
    return a


def thing(scene, name, light, i=0):
    p = pack(scene)
    q = p.info["pics"][name]
    return p.picture(q, light)[:, i * q["w"]:(i + 1) * q["w"]], (q["ax"], q["ay"])


def foot(im):
    """Stands on the middle of its lowest row."""
    ys, xs = np.where(im[..., 3] > 0)
    im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return im, (im.shape[1] // 2, im.shape[0] - 1)


@lru_cache(None)
def wood(scene, k, w, h, light):
    from places import tinted
    from PIL import Image
    leaf = LEAF[scene][k % len(LEAF[scene])]
    return foot(np.array(tinted(Image.fromarray(np.array(tree(w, h, leaf, seed=k))), light, (), .8)))


@lru_cache(None)
def standing(mode="own"):
    """Everything that never moves: (lon, lat, picture, anchor, how large)."""
    out = []

    def put(k, dlon, lat, got, size=1.0):
        out.append((k * STEP + dlon, lat, *got, size))
    light = [(own if mode == "own" else mode) for _, _, own, *_ in LANDS]
    r = np.random.default_rng(11)
    # Moss: a barn, a windmill, a pen, trees
    f = light[0]
    put(0, 17, 56, thing("farm", "barn", f)), put(0, -21, 60, thing("farm", "windmill_far", f), 1.7), put(0, -16, STAND + 3, thing("farm", "pen_corner", f), 1.1)
    for d, la, k, w, h in ((-8, 63, 0, 26, 32), (0, 66, 1, 32, 40), (8, 64, 2, 24, 30), (24, 47, 3, 24, 30), (-23, 47, 4, 20, 26), (20, 18, 5, 18, 22), (-20, 14, 6, 22, 26)):
        put(0, d, la, wood("farm", k, w, h, f))
    for i in range(16):
        put(0, r.uniform(-22, 22), r.uniform(8, 34), thing("farm", ("grass_tuft_0", "grass_tuft_1", "flower_white", "flower_pink", "flower_yellow")[i % 5], f))
    # Biscuit: an autumn wood
    f = light[1]
    put(1, -17, STAND + 3, thing("park", "basket", f)), put(1, 20, 54, thing("park", "hedge", f), .9)
    for d, la, k, w, h in ((-20, 60, 0, 36, 46), (-10, 65, 1, 40, 52), (1, 67, 2, 34, 44), (10, 64, 3, 40, 50), (-23, 48, 4, 28, 36), (22, 20, 5, 24, 30), (-19, 13, 1, 26, 32), (4, 9, 3, 20, 26)):
        put(1, d, la, wood("park", k, w, h, f))
    for i in range(12):
        put(1, r.uniform(-22, 22), r.uniform(8, 33), thing("park", ("mushroom", "tuft", "tuft")[i % 3], f))
    # Miso: a town
    f = light[2]
    for (x0, x1), d, la in (((2, 33), -20, 58), ((62, 99), -9, 64), ((128, 161), 3, 66), ((192, 228), 14, 62), ((100, 127), 22, 53), ((33, 57), -23, 48)):
        put(2, d, la, foot(cut("roofs", f, (x0, 0, x1, 68))), 1.25)
    put(2, -16, STAND + 2, thing("roofs", "basket", f), .9)
    for i in range(7):
        put(2, r.uniform(-20, 20), r.uniform(10, 32), thing("roofs", ("pot", "plant")[i % 2], f))
    # Mochi: pines, and two cabins with a light
    f = light[3]
    put(3, 18, 55, thing("village", "post", f), .95), put(3, -20, 57, foot(cut("village", f, (209, 0, 241, 58))), 1.4)
    for d, la, s in ((-12, 62, 1.5), (-5, 66, 1.7), (3, 64, 1.4), (9, 67, 1.6), (-23, 50, 1.2), (24, 46, 1.2), (20, 20, 1.1), (-21, 17, 1.2), (-14, 11, 1), (6, 8, 1.1)):
        put(3, d, la, thing("village", "pine", f), s)
    put(3, -15, STAND + 2, thing("village", "sled", f), .8)
    # Nori: trees on the banks, reeds, a boat house
    f = light[6]
    put(6, 19, 52, thing("cove", "pier", f), .95), put(6, -8, 58, foot(cut("cove", f, (138, 0, 226, 52))), 1.15)
    for d, la, k, w, h in ((-22, 56, 0, 34, 42), (4, 63, 1, 30, 38), (11, 62, 2, 34, 42), (-23, 44, 3, 24, 30), (24, 30, 4, 24, 30), (-22, 22, 5, 26, 32)):
        put(6, d, la, wood("cove", k, w, h, f))
    for d, la in ((-19, 38), (22, 40), (-20, 28), (17, 14), (-10, 13)):
        put(6, d, la, thing("cove", "reeds", f))
    for d, la in ((-9, 27), (6, 22), (12, 29)):
        put(6, d, la, thing("cove", "lily", f))
    # Yuzu: open water, a lighthouse, sails
    f = light[4]
    put(4, 18, 55, thing("sea", "lighthouse", f), 1.1), put(4, -17, STAND + 6, thing("sea", "boat", f)), put(4, -20, 63, foot(cut("sea", f, (142, 10, 166, 38))), 1.5)
    put(4, 2, 66, foot(cut("sea", f, (142, 10, 166, 38))), 1.1), put(4, 19, 20, thing("sea", "marker", f)), put(4, -16, 14, foot(cut("sea", f, (142, 10, 166, 38))), 1.1)
    # Mango: a wood so high that one sees only trunks elsewhere
    f = light[5]
    put(5, -17, STAND + 2, thing("jungle", "nest", f), .9)
    for d, la, k, w, h in ((-21, 57, 0, 40, 60), (-11, 63, 1, 46, 68), (0, 66, 2, 42, 62), (9, 63, 3, 44, 66), (18, 58, 8, 42, 62), (-24, 46, 4, 30, 42), (23, 22, 5, 28, 36), (-20, 14, 6, 30, 38), (3, 10, 7, 26, 32)):
        put(5, d, la, wood("jungle", k, w, h, f))
    for i in range(12):
        put(5, r.uniform(-22, 22), r.uniform(8, 33), thing("jungle", ("plant_0", "plant_1")[i % 2], f))
    # the south
    kind = ground()[2]
    for i in range(400):
        lon, lat = r.uniform(0, 360), r.uniform(-55, -4)
        if kind[int((90 - lat) * 4), int(lon * 4)] != 8 or len(out) > 215:
            continue
        put(0, lon, lat, wood(("farm", "cove", "park", "jungle")[i % 4], i, 20 + i % 3 * 4, 26 + i % 3 * 4, "day" if mode == "own" else mode))
    return out


# ---- the eye ----------------------------------------------------------------------------------

class Eye:
    """Where the ball is on the screen. The place in front on the latitude of the heroes comes to `feet`, and a pixel of the art is `zoom` there."""

    def __init__(self, lon, feet, zoom, stand=STAND):
        self.lon, self.zoom = lon, zoom
        _, y, z = self.turn(lon, stand)
        self.f = zoom * (FAR - z)
        self.cx, self.cy = feet[0], feet[1] + self.f * y / (FAR - z)

    def turn(self, lon, lat, high=0.0):
        a, b = np.radians(np.asarray(lon, float) - self.lon), np.radians(lat)
        r = R + high
        x, y, z = r * np.cos(b) * np.sin(a), r * np.sin(b), r * np.cos(b) * np.cos(a)
        return x, y * math.cos(TILT) + z * math.sin(TILT), z * math.cos(TILT) - y * math.sin(TILT)

    def see(self, lon, lat, high=0.0):
        """x and y on the screen, the size there, how much it leans, and if it is this side of the horizon."""
        x, y, z = self.turn(lon, lat, high)
        s = self.f / (FAR - z)
        r = R + high
        return self.cx + x * s, self.cy - y * s, s, math.atan2(x, y + .55 * R), (z * FAR - r * r) / (r * math.hypot(math.hypot(x, y), FAR - z))


LIGHT = np.array([-.46, .62, .64]) / np.linalg.norm([-.46, .62, .64])


NIGHT, GOLDEN = np.array([[rgb(c) for c in row] for row in (("#5a6bc0", "#34438f", "#1d2760"), ("#ffd9a0", "#d98f6a", "#6a4a78"))], float)
TINT = {"night": ((.44, .5, .72), (6, 10, 34)), "golden": ((1.04, .9, .74), (14, 6, 0))}


def ball(big, eye, t, dim=1.0, glow=1.0, mode="own", pond=False):
    """The ball itself, with its air, on a picture of 1920 x 1080."""
    grain = np.tile(BAYER.repeat(3, 0).repeat(3, 1), (H // 12 + 1, W // 12 + 1))[:H, :W]
    u = (np.arange(W) + .5 - eye.cx)[None, :] / eye.f
    v = (eye.cy - np.arange(H) - .5)[:, None] / eye.f
    a = u * u + v * v + 1
    inside = FAR * FAR - a * (FAR * FAR - R * R)  # over 0 where a ray meets it
    hit = inside > 0
    s = (FAR - np.sqrt(np.maximum(0, inside))) / a
    x, y, z = np.broadcast_to(u, s.shape) * s, np.broadcast_to(v, s.shape) * s, FAR - s
    # where that is on the ball
    c, d = math.cos(TILT), math.sin(TILT)
    size = np.where(hit, R, np.sqrt(x * x + y * y + z * z))
    nx, ny, nz = x / size, y / size, z / size
    up, front = ny * c - nz * d, nz * c + ny * d
    lat = np.degrees(np.arcsin(np.clip(up, -1, 1)))
    lon = (np.degrees(np.arctan2(nx, front)) + eye.lon) % 360
    pic, wet, _ = ground(pond)
    i, j = np.clip(((90 - lat) * 4).astype(int), 0, 719), (lon * 4).astype(int) % 1440
    col = pic[i, j].astype(float)
    # water: slow lines, and a sparkle now and then
    w = wet[i, j]
    if w.any():
        wave = np.sin(lat[w] * 2.3 + 1.3 * np.sin(np.radians(lon[w]) * 22 + t * 1.3)) + .6 * np.sin(np.radians(lon[w]) * 61 - t * 1.7 + lat[w])
        more = np.where(wave > 1.12, 1.24, np.where(wave < -1.15, .87, 1.0))
        col[w] = np.minimum(255, col[w] * more[:, None] + (wave > 1.42)[:, None] * 26)
    if mode != "own":
        k, more = TINT[mode]
        col = col * k + more
    # the light, in flat steps that melt into each other
    lam = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
    q = lam + (grain - .5) * .13
    tone = np.select([q > .8, q > .5, q > .24, q > 0, q > -.25], [1.1, 1.0, .84, .67, .5], .38)
    col = col * tone[..., None] + np.where(q < .24, 1, 0)[..., None] * np.array([2, 5, 20])
    # towards the edge the air lies over it
    rim = 1 - (z * FAR - R * R) / (R * np.sqrt(x * x + y * y + (FAR - z) ** 2))
    k = ((lon + STEP / 2) / STEP)
    n = np.floor(k).astype(int) % 7
    part = np.clip((k % 1 - .9) / .1, 0, 1)[..., None, None]
    sky = SKY[n] * (1 - part) + SKY[(n + 1) % 7] * part
    if mode != "own":
        sky = np.broadcast_to(NIGHT if mode == "night" else GOLDEN, sky.shape)
    haze = np.clip((rim - .74 + (grain - .5) * .1) / .26, 0, 1)[..., None] * .62 * glow
    col = col * (1 - haze) + sky[..., 1, :] * haze
    # and outside there is a ring of air, in the colour of the sky of that land
    out = ~hit
    # the ray that passes nearest to the ball: how far away from it?
    near = np.sqrt(np.maximum(0, FAR * FAR * (1 - 1 / a))) - R
    q = near + (grain - .5) * 9
    band = np.select([q < 7, q < 26, q < 54], [0, 1, 2], 3)
    base = big.astype(float)
    airy = np.where((band == 0)[..., None], sky[..., 0, :], np.where((band == 1)[..., None], sky[..., 1, :], sky[..., 2, :]))
    thin = np.select([q < 7, q < 26, q < 54], [.95, .8, .5], 0.0) * np.clip(1 - (q - 30) / 26, 0, 1) * np.clip(lam + .75, .15, 1)
    base = base * (1 - (thin * glow)[..., None]) + airy * (thin * glow)[..., None]
    return np.clip(np.where(out[..., None], base, col * dim), 0, 255).astype(np.uint8)


def stamp(big, im, anchor, x, y, s, lean, shade=1.0, flip=False):
    """A flat drawing on the screen: s times as large, turned by `lean`, with its anchor on (x, y)."""
    if flip:
        im, anchor = im[:, ::-1], (im.shape[1] - 1 - anchor[0], anchor[1])
    h, w = im.shape[:2]
    c, d = math.cos(lean), math.sin(lean)
    px = np.array([(-anchor[0] - .5) * s, (w - anchor[0] - .5) * s] * 2)
    py = np.array([(-anchor[1] - 1) * s] * 2 + [(h - anchor[1] - 1) * s] * 2)
    qx, qy = x + px * c - py * d, y + px * d + py * c
    x0, x1, y0, y1 = max(0, int(qx.min())), min(W, int(qx.max()) + 2), max(0, int(qy.min())), min(H, int(qy.max()) + 2)
    if x0 >= x1 or y0 >= y1:
        return
    gx, gy = np.arange(x0, x1)[None, :] + .5 - x, np.arange(y0, y1)[:, None] + .5 - y
    i = np.floor((gx * c + gy * d) / s + anchor[0] + .5).astype(int)
    j = np.floor((-gx * d + gy * c) / s + anchor[1] + 1).astype(int)
    ok = (i >= 0) & (i < w) & (j >= 0) & (j < h)
    got = im[np.clip(j, 0, h - 1), np.clip(i, 0, w - 1)]
    ok &= got[..., 3] > 0
    big[y0:y1, x0:x1][ok] = np.minimum(255, got[ok][:, :3] * shade).astype(np.uint8)


def shadow(big, x, y, rx, ry, much=.3):
    x0, x1, y0, y1 = max(0, int(x - rx)), min(W, int(x + rx) + 1), max(0, int(y - ry)), min(H, int(y + ry) + 1)
    if x0 < x1 and y0 < y1:
        m = ((np.arange(x0, x1)[None, :] - x) / rx) ** 2 + ((np.arange(y0, y1)[:, None] - y) / ry) ** 2 < 1
        big[y0:y1, x0:x1][m] = (big[y0:y1, x0:x1][m] * (1 - much)).astype(np.uint8)


def shade_of(eye, lon, lat, dim=1.0):
    x, y, z = eye.turn(lon, lat)
    k = float(x * LIGHT[0] + y * LIGHT[1] + z * LIGHT[2]) / R
    return dim * (1.0 if k > .42 else .92 if k > .2 else .78 if k > 0 else .62 if k > -.25 else .5)


CLOUDS = [(12, 60, "cloud_l", 1.3), (62, 56, "cloud_m", 1.2), (98, 63, "cloud_l", 1.2), (131, 57, "cloud_s", 1.4), (205, 61, "cloud_l", 1.1), (246, 57, "cloud_m", 1.3), (282, 62, "cloud_l", 1.3), (327, 57, "cloud_s", 1.3)]
SOUTH = [(30, 2, "cloud_m", 1.2), (110, -8, "cloud_l", 1.1), (190, 4, "cloud_m", 1.2), (265, -5, "cloud_l", 1.2), (330, 6, "cloud_s", 1.3)]  # only from far away


def globe(back, eye, t, actors, mode="own", dim=1.0, extra=(), glow=1.0, clouds=True, away=lambda lon, lat: False, pond=False):
    """The whole of it. actors and extra: (lon, lat, picture, anchor, size, flip, how high over the ground)."""
    big = back.copy()
    all_ = [(lon, lat, im, an, size, False, 0.0, True) for lon, lat, im, an, size in standing(mode) if not away(lon, lat)]
    all_ += [(*a, True) for a in (*actors, *extra)]
    if clouds:
        for lon, lat, name, size in (*CLOUDS, *(SOUTH if eye.zoom < 3.5 else ())):
            im, (ax, ay) = thing("park", name, "day" if mode == "own" else mode)
            all_.append((lon + t * .9, lat, im, (im.shape[1] // 2, im.shape[0] // 2), size, False, 58.0 if lat > 20 else 34.0, False))
    seen = []
    for lon, lat, im, an, size, flip, high, solid in all_:
        x, y, s, lean, front = eye.see(lon, lat, high)
        reach = im.shape[0] * s * size + 60
        if not (-reach < x < W + reach and -reach < y < H + reach):
            continue
        _, _, z = eye.turn(lon, lat, high)
        hidden = eye.see(lon, lat)[4] <= .02
        if hidden and z < -.62 * R:
            continue
        seen.append((hidden, z, lon, lat, im, an, size, flip, x, y, s, lean, high, solid))
    seen.sort(key=lambda e: e[1])
    draw = lambda e: stamp(big, e[4], e[5], e[8], e[9], e[10] * e[6], e[11], shade_of(eye, e[2], e[3], dim), e[7])  # noqa: E731
    air = ball(big, eye, t, dim, glow, mode, pond)
    # what is behind the horizon stands in the air behind the ball
    empty = outside(eye)
    big = air.copy()
    for e in seen:
        if e[0]:
            draw(e)
    big = np.where(empty[..., None], big, air)
    for e in seen:
        if not e[0]:
            gx, gy, gs, _, _ = eye.see(e[2], e[3])
            wide = (e[4][..., 3] > 0).any(0).sum() * gs * e[6]
            flat = max(.12, .42 * abs(eye.see(e[2], e[3])[4]))
            shadow(big, gx + 3 * gs, gy + gs, wide * (.46 if e[13] else .4), wide * flat * (.5 if e[13] else .4), .26 if e[13] else .16)
    for e in seen:
        if not e[0]:
            draw(e)
    return big


def outside(eye):
    u = (np.arange(W) + .5 - eye.cx)[None, :] / eye.f
    v = (eye.cy - np.arange(H) - .5)[:, None] / eye.f
    return FAR * FAR - (u * u + v * v + 1) * (FAR * FAR - R * R) <= 0


def animals(t, since, mode="own", clip=None, but=()):
    """All seven, each on its land. since(k): seconds since that land came to the top."""
    out = []
    for k, (who, _, own, steps, *_) in enumerate(LANDS):
        light = own if mode == "own" else mode
        side = -1 if who == "otter" else 1  # he looks to the right, as he will in the window
        helper = pack(who).info["helper"]["clips"]
        if k not in but:
            v = since(k)
            c, q = play(who, v, *(clip or steps)) if v >= 0 else ("idle", t)
            out.append((k * STEP + side * HERO, STAND, *cel(who, c, q, light), 1.0, side > 0, 0.0))
        out.append((k * STEP + side * 19, STAND - 2, *cel(who, "stay" if "stay" in helper else "work", t + k, light, "helper"), 1.0, side > 0, 0.0))
    return out


@lru_cache(None)
def space():
    """Stars, in pixels of the film."""
    w, h = 240, 135
    yy = np.arange(h)[:, None] / h
    grain = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    img = np.array([rgb(c) for c in ("#0b1029", "#111839", "#1a2350")], np.uint8)[np.clip(yy * 2.4 + (grain - .5) * .7, 0, 2.99).astype(int)]
    r = np.random.default_rng(5)
    cols = [rgb(c) for c in ("#fff4dc", "#8fa2d8", "#4a5a94")]
    for x, y, c in zip(r.integers(1, w - 1, 90), r.integers(0, h, 90), r.integers(0, 3, 90)):
        img[y, x] = cols[c]
    for x, y in zip(r.integers(4, w - 4, 7), r.integers(3, h - 3, 7)):
        img[y - 1:y + 2, x] = img[y, x - 1:x + 2] = cols[0]
    return img.repeat(8, 0).repeat(8, 1)
