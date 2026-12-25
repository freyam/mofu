"""Moss was drawn first, with a tool of his own (pipeline/anim). This adds what lies between his clips, and three new ones:
what he does with the stick, his spin without a jump in it, and his moment with the pup."""
from __future__ import annotations

import math
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "anim"))
import characters  # noqa: E402
import clips_moss as cm  # noqa: E402
import clips_pup as cp  # noqa: E402
import gaits  # noqa: E402
import poses as P  # noqa: E402
from palette import GOLDEN  # noqa: E402
from views import View  # noqa: E402

from joins import differ, on, rising  # noqa: E402
from motion import arc, keys, mirror, put  # noqa: E402

SAME, ROOM = .1, ((300, 130), (130, 90))
REST = {"stand": lambda: cm.idle()["frames"][0], "sit": P.sit, "crouch": P.crouch, "lie": P.lie}


def render(who, p):
    return p.draw(GOLDEN) if hasattr(p, "draw") else characters.CHARS[who][1](p, GOLDEN)


moss = lambda p: render("moss", p)  # noqa: E731
pup = lambda p: render("pup", p)  # noqa: E731


def placed(im, anchor=(40, 61)):
    return np.array(on(im, *ROOM, anchor))


def bare(p):
    return replace(p, props=[], fx=[])


def way(a, b, n):
    """n poses from a to b, both not included. A bowl comes up out of the ground."""
    out = []
    for i in range(1, n + 1):
        t = i / (n + 1)
        t = t * t * (3 - 2 * t)
        q = P.tween(bare(a), bare(b), t)
        im = moss(q)
        if b.props or a.props:
            full = moss(replace(q, props=b.props or a.props))
            im = rising(im, full, t if b.props else 1 - t, 61)
        out.append(im)
    return out


def ways(hero):
    """hero: our name -> (clip, pose, loop). Answers the ways in and out that a clip needs, and what still jumps."""
    extra, said = {}, []
    for name, (src, pose, loop) in hero.items():
        if name in ("go", "sprint", "fetch", "turn", "celebrate") or name.startswith(("enter_", "leave_")):
            continue
        frames = cm.CLIPS[src]()["frames"] if isinstance(src, str) else src
        rest = REST[pose]()
        for key, edge in (("into", frames[0]), ("out", frames[-1])):
            if key == "out" and loop:
                continue
            gap = differ(placed(moss(rest)), placed(moss(edge)))
            if gap < SAME:
                continue
            n = max(1, min(6, math.ceil(gap / .11) - 1))
            fs = way(rest, edge, n) if key == "into" else way(edge, rest, n)
            chain = [placed(moss(rest)), *map(placed, fs), placed(moss(edge))]
            chain = chain if key == "into" else [placed(moss(edge)), *map(placed, fs), placed(moss(rest))]
            worst = max(differ(p, q) for p, q in zip(chain, chain[1:]))
            if worst > .3:
                said.append(f"moss.{key}_{name}: step {worst:.2f}")
            extra[f"{key}_{name}"] = (fs, {"pose": pose} if pose != "stand" else {})
    return extra, said


def outs(frames, anchor, rest=None):
    a = [placed(f, anchor) for f in frames]
    if rest is None:
        return [i for i, f in enumerate(a) if i == 0 or differ(f, a[0]) < SAME]
    gaps = [differ(f, placed(rest, anchor)) for f in a]
    return [i for i, g in enumerate(gaps) if g <= min(gaps) + .035]


def spin():
    """Two hop-turns. In the air he goes round: you see him from the side, then half from the front."""
    up = lambda dy, sq=1.0, flip=False: cm.Pose(squash=sq, dy=dy, expr="happy", wag=25, feet={k: (0.0, max(0.0, -dy) + (1.5 if dy < -2 else 0)) for k in ("NF", "FF", "NB", "FB")}, flip=flip)  # noqa: E731
    fr = [cm.Pose(expr="happy", wag=10), up(1.2, .93)]
    for flip in (False, True):
        fr += [up(-3, 1.03, flip), View("front34", flip=flip, bob=-5, wag=10), View("front34", flip=not flip, bob=-5, wag=10), up(-2, 1.0, not flip), up(1.2, .93, not flip), up(.4, .97, not flip)]
    fr += [cm.Pose(expr="happy", wag=20), cm.Pose(expr="happy", wag=10), cm.idle()["frames"][0]]
    return [moss(p) for p in fr]


def smooth(name, **k):
    """One of his clips with a picture more wherever a step was too wide."""
    ps, out = cm.CLIPS[name](**k)["frames"], []
    for a, b in zip(ps, [*ps[1:], None]):
        out.append(moss(a))
        if b is not None and differ(placed(moss(a)), placed(moss(b))) > .3:
            out.append(moss(replace(P.tween(a, b, .5), fx=b.fx)))
    return out


def stick_home(n=12):
    """Into the pen with it."""
    stick = cm._prop("stick")
    fr = keys(dict(dy=0.0, pitch=0.0, head=(0.0, 0.0)), [(0, {}), (2, dict(dy=1.4, pitch=-4.0, head=(1.0, 2.0))), (4, dict(dy=-1.0, pitch=6.0, head=(0.0, -2.0))), (8, dict(dy=0.0, pitch=0.0, head=(0.0, 0.0))), (11, {})], n)
    out = []
    for i, q in enumerate(fr):
        p = cm.Pose(dy=q["dy"], pitch=q["pitch"], head=(round(q["head"][0]), round(q["head"][1])), expr="carry" if i < 4 else "happy" if i < 10 else "neutral", wag=8 + gaits.wave(i, 6, 8))
        mx, my = cm.mouth(p)
        im = Image.new("RGBA", (150, 64))
        im.paste(moss(p), (0, 0))
        t = (i - 3) / 7
        if t < 1:
            x, y = (mx - 9, my + 1) if t <= 0 else arc((mx - 9, my + 1), (96, 46), t, 14)
            put(im, stick.rotate(round(-60 * max(0, t) / 30) * 30, expand=True) if t > 0 else stick, (round(x), round(y)))
        out.append(im)
    return out


def example(n=84):
    """The value moment: responsibility. He shows how it is done, and the small one does the same, a little later."""
    W = 170
    sit, stand = P.sit(), cm.idle()["frames"][0]
    psit, pstand = cp.sit(), cp.idle()["frames"][0]

    def at(i, a, b, marks):
        """0 at a, 1 at b, over the marks (start, end, back, home)."""
        s, e, k, h = marks
        t = 0 if i <= s else (i - s) / (e - s) if i < e else 1 if i <= k else 1 - (i - k) / (h - k) if i < h else 0
        t = t * t * (3 - 2 * t)
        return P.tween(a, b, t) if 0 < t < 1 else (b if t == 1 else a)
    out = []
    for i in range(n):
        p = at(i, stand, sit, (8, 14, 60, 66))
        q = at(i, pstand, psit, (16, 22, 64, 70))
        look = lambda k: "tilt" if 28 <= k < 40 else "alert" if 6 <= k < 60 else "neutral"  # noqa: E731
        p = replace(p, expr=look(i), blink=i in (22, 23, 50, 51), wag=p.wag + (gaits.wave(i, 8, 5) if 42 <= i < 58 else 0))
        q = replace(q, expr="happy" if 44 <= i < 62 else q.expr, head=(q.head[0] - (1 if 34 <= i < 46 else 0), q.head[1] + (2 if 34 <= i < 46 else 0)), blink=i in (28, 29), wag=q.wag + (gaits.wave(i, 6, 12) if 44 <= i < 64 else 0))
        im = Image.new("RGBA", (W, 64))
        im.paste(moss(p), (0, 0))
        if i < 74:
            put(im, mirror(pup(q)), (78, 20))
        else:
            put(im, pup_turn(min(5, i - 74), True) if i < 80 else pup(pstand), (78, 20))
        out.append(im)
    return out


def pup_turn(i, back=False):
    """Quick, on the spot: narrow in the middle."""
    k = min(i, 5 - i)
    p = [cp.Pose(dy=.8, head=(-1, 1), wag=8), cp.Pose(dy=-1.0, head=(-1, 0), wag=14, expr="pant"), cp.Pose(dy=-2.0, head=(-1, 0), wag=18, expr="pant")][k]
    im = pup(p)
    w = round(56 * [1, .84, .66][k])
    if w < 56:
        thin = im.resize((w, 44), 0)
        im = Image.new("RGBA", (56, 44))
        im.paste(thin, (28 - w // 2, 0))
    return im if (i < 3) != back else mirror(im)


def join(frames):
    return Image.fromarray(np.concatenate([np.array(f.convert("RGBA")) for f in frames], 1))
