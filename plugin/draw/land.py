"""A world: five layers of land that repeat, the sky with its lights, and the things that stand in it."""
from __future__ import annotations

from functools import lru_cache

import numpy as np
from PIL import Image

import stage
from critter import Drawing, rgb
from packfile import Colours, Pack, hx

LIGHTS = ("morning", "golden", "night")
THING = {"morning": .8, "golden": .7, "night": .78}


def prop(name, time="day", frame=0):
    """Clouds, sun, moon and stars are the same in every world: it is one sky."""
    p = stage.pack("park").info["pics"][name]
    return Image.fromarray(stage.pack("park").picture(p, time)[:, frame * p["w"]:(frame + 1) * p["w"]])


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


def side_by_side(ims):
    return Image.fromarray(np.concatenate([np.array(i.convert("RGBA")) for i in ims], 1))


def as_clip(pack, im, n, c):
    d = {**pack.add(im), "frames": n, "fps": c["fps"], "loop": c["loop"]}
    for k in ("speed", "pose", "frame", "anchor", "outs", "guest", "rise"):
        if c.get(k):
            d[k] = c[k]
    return d


class Scene:
    def __init__(self):
        self.pack, self.col, self.pics = Pack("scene"), Colours(LIGHTS), {}
        self.glows = ()  # colours that stay as bright at night

    def fit(self, ims):
        """One picture in four lights: each pixel of the day gets a colour that knows its other three."""
        a = {t: np.array(im.convert("RGBA")) for t, im in ims.items()}
        day, seen, taken, want = a["day"].copy(), {}, {}, {t: {} for t in LIGHTS}
        solid = day[..., 3] > 0
        rows = np.concatenate([a[t][solid][:, :3] for t in TIMES], 1)
        kinds, at = np.unique(rows, axis=0, return_inverse=True)
        for k in map(tuple, kinds.tolist()):
            c, others = k[:3], k[3:]
            while taken.get(c, others) != others:  # one step of blue, which no eye can see
                c = (c[0], c[1], c[2] + (1 if k[2] < 200 else -1))
            taken[c], seen[k] = others, c
            for n, t in enumerate(LIGHTS):
                want[t][c] = others[n * 3:n * 3 + 3]
        day[solid, :3] = np.array([seen[tuple(k)] for k in kinds.tolist()], np.uint8)[at.reshape(-1)]
        return self.col.fit(Image.fromarray(day), lambda t, c: want[t][c])

    def pic(self, name, ims, ax=0, ay=0, fps=None, times=None, fixed=False):
        """ims: the frames. times(im, time) gives a frame in another light; without it the light is tinted."""
        ims = ims if isinstance(ims, list) else [ims]
        im = side_by_side(ims)
        if not fixed:
            im = self.fit({t: times(t) if times else tinted(im, t, self.glows, THING.get(t, 1)) for t in TIMES})
        d = {**self.pack.add(im), "w": ims[0].width, "h": ims[0].height, "ax": ax, "ay": ay}
        if len(ims) > 1:
            d.update(frames=len(ims), fps=fps)
        if fixed:
            d["fixed"] = True
        self.pics[name] = d

    def layers(self, make):
        """The five layers; they have the same shapes at every hour."""
        by = {t: make(t) for t in TIMES}
        names = ["sky", "far", "near", "field", "front"][:len(by["day"])]
        for i, n in enumerate(names):
            self.pic(n, by["day"][i], times=lambda t, i=i: by[t][i])
        return names

    def sky(self, sun=178, moon=196):
        """Clouds, sun, moon and stars are the ones of the farm: it is one world."""
        for n in ("cloud_s", "cloud_m", "cloud_l", "sun"):
            def times(t, n=n):
                return prop(n, t)
            self.pic(n, times("day"), *((7, 14) if n == "sun" else (0, 0)), times=times)
        load = prop
        self.pic("moon", load("moon"), 6, 12, fixed=True)
        for n in ("star_0", "star_1"):
            self.pic(n, load(n), fixed=True)
        self.pic("star", [prop("star", frame=i) for i in range(4)], fps=6, fixed=True)
        day = ["morning", "day", "golden"]
        return [
            {"pic": "moon", "on": "sky", "x": moon, "y": 17, "times": ["night"]},
            *({"pic": "star", "on": "sky", "x": x, "y": y, "delay": i * 230, "times": ["night"]} for i, (x, y) in enumerate(((14, 5), (60, 12), (92, 3), (134, 9), (170, 5), (232, 16), (248, 4)))),
            {"pic": "star_0", "on": "sky", "every": 37, "mix": ["star_1", "star_0", "star_0"], "rise": [3, 7, 15], "times": ["night"]},
            {"pic": "sun", "on": "sky", "x": sun, "y": 18, "times": ["day"]},
            {"pic": "sun", "on": "sky", "x": sun, "y": 26, "times": ["morning", "golden"]},
            {"pic": "cloud_m", "on": "sky", "x": 44, "y": 6, "times": day},
            {"pic": "cloud_s", "on": "sky", "x": 150, "y": 10, "times": day},
            {"pic": "cloud_s", "on": "sky", "every": 118, "mix": ["cloud_s", "cloud_l", "cloud_m"], "rise": [4, 5, 10], "times": day},
        ]

    def actor(self, clips, frame, anchor, looks=()):
        """looks: the same clips in other colours. Only the colour changes go into the file."""
        fitted = lambda c: self.fit({t: tinted(side_by_side(c["frames"]), t, self.glows, THING.get(t, 1)) for t in TIMES})  # noqa: E731
        base = {n: fitted(c) for n, c in clips.items()}
        d = {"frame": list(frame), "anchor": list(anchor), "clips": {n: as_clip(self.pack, base[n], len(c["frames"]), c) for n, c in clips.items()}}
        for other in looks:
            swap = {}
            for n, c in other.items():
                a, b = np.array(base[n]), np.array(fitted(c))
                on = a[..., 3] > 0
                for p, q in {(tuple(p), tuple(q)) for p, q in zip(a[on][:, :3].tolist(), b[on][:, :3].tolist())}:
                    assert swap.setdefault(hx(p), hx(q)) == hx(q), (n, p, q)
            d.setdefault("looks", []).append({p: q for p, q in sorted(swap.items()) if p != q})
        return d

    def write(self, path, **info):
        self.pack.write(path, {"licence": "MIT", **info, "colours": self.col.table(), "pics": self.pics})
