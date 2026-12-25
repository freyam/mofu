"""Time: poses between poses, steps that do not slide, and the small effects."""
from __future__ import annotations

import math

from PIL import Image, ImageOps


def wave(i, n, much, times=1, late=0.0):
    """A swing that closes after n frames. `late` is in frames: loose parts come after the body."""
    return much * math.sin(2 * math.pi * times * (i - late) / n)


def gait(i, n, speed, lift, late, stance=.5):
    """One foot: (forward, up) from its resting place. On the ground it goes back at the speed of the body."""
    t = (i / n + late) % 1
    reach = speed * n * stance
    if t < stance:
        return reach * (.5 - t / stance), 0.0
    u = (t - stance) / (1 - stance)
    return reach * (u - .5), -lift * math.sin(math.pi * u)


def blend(a, b, k):
    if a is b or (type(a) is type(b) and a == b):
        return a
    if isinstance(a, bool) or isinstance(a, str) or a is None or isinstance(b, str) or b is None:
        return a if k < .5 else b
    if isinstance(a, (tuple, list)):
        return tuple(blend(p, q, k) for p, q in zip(a, b))
    if callable(a):
        return a if k < .5 else b
    return a + (b - a) * k


def keys(base, marks, n):
    """marks: [(frame, changes)]. Each mark holds what the one before it set. Moves start and end softly."""
    full, now = [], dict(base)
    for f, change in marks:
        now = {**now, **change}
        full.append((f, now))
    out = []
    for i in range(n):
        a = max((m for m in full if m[0] <= i), key=lambda m: m[0])
        later = [m for m in full if m[0] > i]
        if not later:
            out.append(dict(a[1]))
            continue
        b = min(later, key=lambda m: m[0])
        k = (i - a[0]) / (b[0] - a[0])
        k = k * k * (3 - 2 * k)
        out.append({q: blend(a[1][q], b[1][q], k) if q in a[1] and q in b[1] else a[1].get(q, b[1].get(q)) for q in {**a[1], **b[1]}})
    return out


FX = {"r": "#ff6f9c", "R": "#ffc0d2", "q": "#b83a66", "z": "#7f86b8", "s": "#ff8a4a", "u": "#8cc8ff", "v": "#d8efff"}


def heart(d, x, y, size=2):
    rows = {0: ["r.r", "rrr", ".r."], 1: [".r.r.", "rRrrr", ".rrr.", "..r.."], 2: [".qq.qq.", "qRrqrrq", "qrrrrrq", ".qrrrq.", "..qrq..", "...q..."]}[size]
    d.dots(rows, x, y, FX)


def hearts(i, start, spots):
    """Small hearts that rise and fade: for `after`."""
    def go(d):
        for x, y, late in spots:
            t = i - start - late
            if 0 <= t < 9:
                heart(d, x + (t // 3) % 2, y - t, 1 if t < 1 else 2 if t < 7 else 0)
    return go


def shout(d, x, y):
    """A bark: short and warm."""
    d.dots(["..s", ".s.", "...", "sss", "...", ".s.", "..s"], x, y, FX)


def bits(i, start, spots, rows, colours, fall=1.0, drift=1.0, last=14):
    """Small things in the air, each kind for one character: leaves, stars, snow crystals. spots: (x, y, side, late)."""
    def go(d):
        for k, (x, y, side, late) in enumerate(spots):
            t = i - start - late
            if 0 <= t < last:
                r = rows[(t // 2 + k) % len(rows)]
                d.dots(r, int(x + side * t * .8 + drift * math.sin(t * .8 + k)), int(y - 5 * min(t, 3) / 3 + fall * max(0, t - 2)), colours)
    return go


def put(under, im, at):
    """Lays a picture on another, and what is empty in it hides nothing."""
    under.paste(im, at, im.convert("RGBA"))


def arc(a, b, t, high):
    """A point on a throw from a to b."""
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 4 * high * t * (1 - t)


def soft(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def snooze(d, i, n, x, y):
    for late, big in ((0, 0), (n // 2, 1)):
        t = ((i + late) % n) / n
        if t < .8:
            d.dots(["zzz", ".z.", "zzz"] if t < .35 else ["zzzz", "..z.", ".z..", "zzzz"], int(x + t * 7), int(y - t * 13), FX)


def mirror(im, by=1):
    """The same frame, facing left, with the anchor in its place."""
    out = Image.new("RGBA", im.size)
    out.paste(ImageOps.mirror(im), (by, 0))
    if getattr(im, "pose", None):
        out.pose, out.mirrored = im.pose, not getattr(im, "mirrored", False)
    return out


def paws(i, n, speed, lift, about, ahead=0.0, order=(0, .5, .5, 0), stance=.5):
    """The four feet at frame i: near hind, far hind, near front, far front."""
    out = {}
    for k, name in enumerate(("nh", "fh", "nf", "ff")):
        dx, dy = gait(i, n, speed, lift, order[k], stance)
        out[name] = (about[name][0] + dx + ahead, about[name][1] + dy)
    return out


def bowl(d, x, i, milk=False):
    s = d.shape
    d.part(s().poly([(x, 56), (x + 16, 56), (x + 14, 62), (x + 2, 62)], .8), ("#1f3f7a", "#2f62ad", "#4a86d8", "#86b8f4") if not milk else ("#12696b", "#1c8f8d", "#2fb8b0", "#8be6da"))
    d.part(s().oval(x + 8, 56, 7, 1.6), ("#fff3e2",) * 4 if milk else ("#8cc8ff",) * 4, line=False)
    if i % 4 in (1, 2):
        d.dots([".v.", "v.v"], int(x + 3 + i % 3), 52, {"v": "#fffdf8" if milk else "#d8efff"})
