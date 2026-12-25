"""What lies between two actions: the drawings remember their pose, and this fills the way from one to the other."""
from __future__ import annotations

import inspect
import math
from functools import wraps

import numpy as np
from PIL import Image
from scipy import ndimage

from motion import blend

PROPS = ("after", "before", "belly", "holds", "paw")


def tracked(fn):
    """The picture carries the pose it was drawn from."""
    base = {k: p.default for k, p in inspect.signature(fn).parameters.items() if p.default is not inspect.Parameter.empty}

    names = list(inspect.signature(fn).parameters)

    @wraps(fn)
    def draw(*args, **k):
        k = {**dict(zip(names, args)), **k}
        im = fn(**k)
        if im is not None:  # None: drawn into somebody else's picture
            im.pose = (draw, {**base, **k})
        return im
    return draw


def differ(a, b, water=None):
    """0: the same outline. 1: nothing in common. Both are arrays of the same size. What is under water counts for less."""
    p, q = a[..., 3] > 0, b[..., 3] > 0
    both, all_ = (p & q).sum(1).astype(float), (p | q).sum(1).astype(float)
    if water is not None:
        both[water + 2:] *= .35
        all_[water + 2:] *= .35
    return 1 - both.sum() / max(1, all_.sum())


def on(im, size, anchor, frame_anchor):
    """The picture on a canvas of the wanted size, with its anchor in the right place."""
    out = Image.new("RGBA", size)
    out.paste(im, (anchor[0] - frame_anchor[0], anchor[1] - frame_anchor[1]))
    return out


def rising(bare, full, t, ground):
    """The things of a clip, like a bowl, come up out of the ground; what is in the air waits for the clip itself."""
    a, b = np.array(bare), np.array(full)
    own = (a != b).any(-1) & (b[..., 3] > 0)
    parts, n = ndimage.label(own, np.ones((3, 3)))
    out = a.copy()
    for k in range(1, n + 1):
        m = parts == k
        ys = np.where(m.any(1))[0]
        if ys[-1] < ground - 3 or m.sum() < 14:
            continue
        down = int(round((1 - t) * (ys[-1] - ys[0] + 1)))
        yy, xx = np.where(m)
        keep = yy + down <= max(ground + 2, ys[-1])
        out[yy[keep] + down, xx[keep]] = b[yy[keep], xx[keep]]
    return Image.fromarray(out)


def tail_name(t):
    return t if isinstance(t, str) else t[1] if t[2] > .5 else t[0]


# Who moves how. The body and the head do not go at the same time, and that is a character too:
# {pose value: how much earlier (+) or later (-) it goes}, how high he bounces on the way, how far he goes too far.
MANNER = {
    "golden": (dict(head=.12, ear=-.3, tail=-.2, bag=-.3), 1.6, .1),  # he bounces into everything, and the ears come later
    "cat": (dict(head=.34, tail=-.3, tip=-.35, hip=-.12), 0, 0),  # the eyes go first, the tail goes last
    "samoyed": (dict(head=-.28, hip=.14, chest=.2, light=-.35, tail=-.2), 0, 0),  # a heavy body first, then the head
    "otter": (dict(turn=.2, nod=.25, bob=-.1), 0, .08),
    "dolphin": (dict(turn=.3, fluke=-.3, bob=-.1), 0, .1),
    "bird": (dict(head_at=.4, crest=.4, tail_deg=-.3), 0, 0),  # the head is there at once
}


def between(first, last, n, ground, who=None, keep=False):
    """n pictures from one pose to the other, both not included. None when they are not poses of one drawing."""
    if getattr(first, "pose", None) is None or getattr(last, "pose", None) is None or first.pose[0] is not last.pose[0]:
        return None
    fn, a = first.pose
    b = last.pose[1]
    for q in ("leap", "whole"):  # none of it is a turn of nothing
        if q in a and (a[q] is None) != (b[q] is None):
            a, b = {**a, q: a[q] or (0, 0, 0)}, {**b, q: b[q] or (0, 0, 0)}
    size = {k: a.get(k) for k in ("w", "h", "left", "top") if k in a}
    out = []
    for i in range(1, n + 1):
        t = i / (n + 1)
        early, bounce, far = MANNER.get(who, ({}, 0, 0))

        def at(q, t=t):
            t = min(1, max(0, t + early.get(q, 0) * 4 * t * (1 - t)))
            t = t * t * (3 - 2 * t)
            return t + far * 4 * t * (1 - t) * t
        t = at(None)
        k = {q: blend(a[q], b[q], at(q)) for q in a if q not in PROPS and q not in size}
        if bounce and n > 1 and "y" in k:
            k["y"] = k["y"] - bounce * math.sin(math.pi * i / (n + 1))
        if isinstance(a.get("tail"), (str, tuple)):  # the cat's: from one shape to another
            p, q = tail_name(a["tail"]), tail_name(b["tail"])
            k["tail"] = p if p == q else (p, q, t)
        props = {q: (a if keep else b).get(q) for q in PROPS if q in b}
        paw = props.pop("paw", None)
        if "paw" in a and (paw is not None or a["paw"] is not None):
            home = a.get("nf") or (49, 60)
            p, q = a["paw"] or (home[0], home[1] - 2), paw or (home[0], home[1] - 2)
            k["paw"] = blend(p, q, t)
        k["i"] = (a.get("i") if keep else i) if "i" in a else None
        if k["i"] is None:
            del k["i"]
        bare = fn(**k, **size)
        if any(props.values()) and keep:
            bare = fn(**k, **size, **props)
        elif any(props.values()):
            bare = rising(bare, fn(**k, **size, **props), t, ground)
        out.append(bare)
    return out
