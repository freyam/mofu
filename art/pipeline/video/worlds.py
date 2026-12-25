"""Reads the characters and scenes of the plugin for the film, and draws a world of any size around the 72 px band."""
from __future__ import annotations

import io
import json
import struct
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
for d in ("font", "cast"):
    sys.path.insert(0, str(ROOT / "pipeline" / d))
from gysa_fonts import CHUNKY, MINI  # noqa: E402

PACKS = ROOT.parent / "plugin" / "packs"
LINE = 56  # where feet and water are, in the band
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


INK, CREAM, RED, SOFT = rgb("#3b3340"), rgb("#fffaf2"), rgb("#d9473b"), rgb("#9a90a4")


def dither(h, w):
    return np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]


class Pack:
    def __init__(self, path):
        b = path.read_bytes()
        n = struct.unpack(">I", b[8:12])[0]
        self.info, self.blob = json.loads(b[12:12 + n]), b[12 + n:]
        self.seen = {}

    def picture(self, p, light="day", look=None):
        key = (p["at"], light, look)
        if key not in self.seen:
            a = np.array(Image.open(io.BytesIO(self.blob[p["at"]:p["at"] + p["size"]])).convert("RGBA"))
            hour = {} if light == "day" or p.get("fixed") else self.info["colours"].get(light, {})
            paper = {} if look is None else self.info["item"]["looks"][look]
            paint = {**hour, **{k: hour.get(v, v) for k, v in paper.items()}}
            code = a[..., 0].astype(int) << 16 | a[..., 1].astype(int) << 8 | a[..., 2]
            out = a.copy()
            for k, v in paint.items():
                out[(code == int(k[1:], 16)) & (a[..., 3] > 0), :3] = rgb(v)
            self.seen[key] = out
        return self.seen[key]


@lru_cache(None)
def pack(name):
    if name.endswith((".char", ".scene")):
        return Pack(Path(name))
    f = PACKS / f"{name}.char"
    return Pack(f if f.exists() else PACKS / f"{name}.scene")


def put(img, im, x, y):
    x, y = int(round(x)), int(round(y))
    h, w = im.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(img.shape[1], x + w), min(img.shape[0], y + h)
    if x0 < x1 and y0 < y1:
        s = im[y0 - y:y1 - y, x0 - x:x1 - x]
        m = s[..., 3] > 0
        img[y0:y1, x0:x1][m] = s[..., :3][m]


def clip_len(who, clip, role="hero"):
    c = pack(who).info[role]["clips"][clip]
    return c["frames"] / c["fps"]


def cel(who, clip, t, light="day", role="hero", speed=1.0, back=False, look=None):
    """The picture of a clip at t seconds, and its anchor."""
    body = pack(who).info[role]
    c = body["clips"][clip]
    i = int(max(0, t) * c["fps"] * speed + 1e-6)
    i = i % c["frames"] if c["loop"] else min(i, c["frames"] - 1)
    i = c["frames"] - 1 - i if back else i
    w, _ = c.get("frame", body["frame"])
    return pack(who).picture(c, light, look)[:, i * w:(i + 1) * w], c.get("anchor", body["anchor"])


def play(who, t, *steps):
    """steps: names, or (name, seconds). A name plays once; the last one goes on. What somebody does not have is left out.
    Answers the clip that is on, and how long it has been on."""
    clips = pack(who).info["hero"]["clips"]
    steps = [s if isinstance(s, tuple) else (s, None) for s in steps]
    steps = [s for s in steps if s[0] in clips]
    for name, dur in steps[:-1]:
        dur = clip_len(who, name) if dur is None else dur
        if t < dur:
            return name, t
        t -= dur
    return steps[-1][0], t


def act(img, im, anchor, x, y, flip=False):
    """Stands the picture with its anchor on (x, y). Answers the top of its outline for each screen column."""
    ax = im.shape[1] - 1 - anchor[0] if flip else anchor[0]
    im = im[:, ::-1] if flip else im
    put(img, im, x - ax, y - anchor[1])
    return im, int(round(x - ax)), int(round(y - anchor[1]))


def top_of(stood, x):
    """How high somebody's back is at the screen column x."""
    im, x0, y0 = stood
    c = np.flatnonzero(im[:, int(np.clip(round(x) - x0, 0, im.shape[1] - 1)), 3])
    if not len(c):
        return y0 + im.shape[0]
    runs = np.split(c, np.flatnonzero(np.diff(c) > 1) + 1)  # his body is the longest one; the rest is spray or a rainbow
    return y0 + int(max(runs, key=len)[0])


class World:
    """A scene of the plugin, W x H, with its band at `by`. Above it there is more sky, below it more ground."""

    def __init__(self, scene, light, w, h, by, low=(58, 70), shift=0, x0=0):
        self.p, self.light, self.w, self.h, self.by = pack(scene), light, w, h, by
        self.scene, self.low, self.shift, self.x0 = scene, low, shift, x0  # x0: where the stage starts in the picture
        self.layers = dict(zip(("sky", "far", "near", "field", "front"), self.p.info["layers"]))

    def pic(self, name):
        p = self.p.info["pics"][self.layers.get(name, name)]
        return self.p.picture(p, self.light), p

    @lru_cache(None)
    def base(self):
        """What never moves: the sky up to the top, and the ground down to the bottom, 256 px wide."""
        sky, field = self.pic("sky")[0], self.pic("field")[0]
        out = np.zeros((self.h, 256, 3), np.uint8)
        top = sky[:4, :, :3].reshape(-1, 3)
        cols, n = np.unique(top, axis=0, return_counts=True)
        c = cols[n.argmax()].astype(float)
        up = np.arange(self.by)[:, None] / max(1, self.by)
        dark = dither(self.by, 256) > (.25 + .75 * up)
        out[:self.by] = c
        out[:self.by][dark] = np.clip(c * [.93, .95, .98], 0, 255).astype(np.uint8)
        if self.scene == "jungle":  # leaves above the leaves, and mist below the branch
            near = self.pic("near")[0]
            leaf, mist = near[0, near[0, :, 3] > 0, :3], near[50:56][near[50:56, :, 3] > 0][:, :3]
            leaf, mist = (np.unique(q, axis=0)[np.unique(q, axis=0, return_counts=True)[1].argmax()] for q in (leaf, mist))
            out[:self.by] = leaf
            out[:self.by][dither(self.by, 256) > (.35 + .65 * up)] = (leaf * .82).astype(np.uint8)
            field = np.full((72, 256, 4), 255, np.uint8)
            field[..., :3] = (mist * .8).astype(np.uint8)
        a, b = self.low
        strip = field[a:b]
        y, k = self.by + 72, 0
        while y < self.h:
            s = np.roll(strip, (k + 1) * self.shift, 1)[:self.h - y]
            out[y:y + len(s)] = s[..., :3]
            d = (y - self.by - 72) / max(1, self.h - self.by - 72)
            m = dither(len(s), 256) < d * .5
            out[y:y + len(s)][m] = (out[y:y + len(s)][m] * [.9, .92, .95]).astype(np.uint8)
            y, k = y + len(strip), k + 1
        return out

    def tile(self, img, im, off, y):
        x = -(int(round(off - self.x0)) % im.shape[1])
        while x < self.w:
            put(img, im, x, y)
            x += im.shape[1]

    def show(self, img, name, x, y, t=0.0):
        a, p = self.pic(name)
        n = p.get("frames", 1)
        i = int(t * p.get("fps", 6)) % n
        put(img, a[:, i * p["w"]:(i + 1) * p["w"]], self.x0 + x - p["ax"], self.by + y - p["ay"])

    def decor(self, img, on, t, cam, skip):
        for k, d in enumerate(self.p.info["decor"]):
            if d["on"] != on or "every" in d or d["pic"] in skip or (d.get("times") and self.light not in d["times"]) or d.get("shots"):
                continue
            v = {"sky": .1, "ridge": .45}.get(on, 1)
            self.show(img, d["pic"], d.get("x", 0) - cam * v, d.get("y", LINE), t + k * .31)

    def back(self, t, cam=0.0, skip=(), home=True):
        """All that is behind the players. home=False: something goes into the pen first, and then comes decor(img, "home", ...)."""
        img = np.empty((self.h, self.w, 3), np.uint8)
        xs = (np.arange(self.w) + int(round(cam)) - self.x0) % 256
        img[:] = self.base()[:, xs]
        self.tile(img, self.pic("sky")[0], cam * .05, self.by)
        self.decor(img, "sky", t, cam, skip)
        self.tile(img, self.pic("far")[0], cam * .2, self.by)
        self.decor(img, "ridge", t, cam, skip)
        self.tile(img, self.pic("near")[0], cam * .45, self.by)
        self.tile(img, self.pic("field")[0], cam, self.by)
        self.decor(img, "ground", t, cam, skip)
        if home:
            self.decor(img, "home", t, cam, skip)
        return img

    def front(self, img, t, cam=0.0, skip=(), low=None):
        self.decor(img, "front", t, cam, skip)
        if self.scene == "jungle" and low is None:  # the wood goes on below, darker the deeper it is
            f = self.pic("front")[0]
            for up, k in ((20, .5), (10, .7)):
                g = f.copy()
                g[..., :3] = (g[..., :3] * k).astype(np.uint8)
                self.tile(img, g, cam + up * 7, self.h - 72 - up)
        if "front" in self.layers:
            self.tile(img, self.pic("front")[0], cam * 1.2, self.h - 72 if low is None else low)
        return img


# ---- words ----------------------------------------------------------------------------------

def middle(font, box, lines=1, step=12):
    """How far down in a box the first line starts, so that its capitals stand in the middle. What hangs below does not count."""
    tall = 9 if font is CHUNKY else 7
    return (box - tall - step * (lines - 1)) // 2


def text(img, font, s, x, y, colour, k=1):
    im = Image.new("RGBA", (font.text_width(s) + 2, font.rows + 2), (0, 0, 0, 0))
    font.draw(im, 0, 0, s, tuple(colour) + (255,))
    put(img, np.array(im).repeat(k, 0).repeat(k, 1), x, y)


def plate(img, x, y, w, h, fill=CREAM, edge=rgb("#b89f86"), r=3):
    a = np.zeros((h, w, 4), np.uint8)
    for j in range(h):
        d = max(0, r - j, r - (h - 1 - j))
        cut = (0, 1, 2, 4)[min(d, 3)]
        a[j, cut:w - cut] = (*edge, 255)
        if 0 < j < h - 1:
            a[j, cut + 1:w - cut - 1] = (*fill, 255)
    put(img, a, x, y)


def ease(k):
    k = min(1, max(0, k))
    return k * k * (3 - 2 * k)


def lerp(t, t0, t1, a, b, f=lambda k: min(1, max(0, k))):
    return a + (b - a) * f((t - t0) / (t1 - t0))


def hop(k, a, b, high):
    k = min(1, max(0, k))
    return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k - 4 * high * k * (1 - k)
