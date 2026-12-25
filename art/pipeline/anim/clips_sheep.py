"""The sheep: the approved round 3 cloud of curls, posed. Faces left.

Body, head and legs move as groups. The legs are short stubs that swing.
The named sheep (a bug that comes back) wears one red bow on its topknot.
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path

from PIL import Image

import characters
import fx
import gaits as g
from clips_moss import breath, clip

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sketch"))
import moss_sketch as ms  # noqa: E402
from moss_sketch import Ell, Paint, Rig  # noqa: E402

import mossrig as mr  # noqa: E402
from palette import RED  # noqa: E402

FRAME = (56, 48, 0, -4)   # w, h, x offset, y offset: ground at y = 45
LEGS = ("legFF", "legFB", "legNF", "legNB")
HEADS = ("earF", "face", "earN", "topknot")
_SRC = ms.sheep("cream")
BOW_AT = (14, 21)  # model space, top-left of the bow on the topknot


@dataclass
class SheepPose:
    dx: float = 0.0
    dy: float = 0.0
    head: tuple = (0, 0)
    legs: dict = field(default_factory=dict)  # leg -> (dx, lift)
    blink: bool = False
    chew: int = 0          # 0 closed, 1 open
    bow: bool = False
    flip: bool = False
    fxs: list = field(default_factory=list)


def build(p: SheepPose) -> Rig:
    r = Rig()
    hx, hy = round(p.head[0] + p.dx), round(p.head[1] + p.dy)
    for q in _SRC.parts:
        if q.name in LEGS:
            ldx, lift = p.legs.get(q.name, (0.0, 0.0))
            r.parts.append(Ell(q.name, q.cx + p.dx + 0.6 * ldx, q.cy - lift, q.rx, q.ry - 0.25 * lift, q.zone,
                               q.group, q.rz, q.cz, -10.0 * ldx, q.fluff, q.far, q.blend))
        elif q.name in HEADS:
            r.parts.append(Ell(q.name, q.cx + hx, q.cy + hy, q.rx, q.ry, q.zone, q.group, q.rz, q.cz, q.ang,
                               q.fluff, q.far, q.blend))
        else:
            bl = q.blend
            if bl:
                bl = (bl[0] + p.dx, bl[1] + p.dy, bl[2], bl[3], bl[4])
            r.parts.append(Ell(q.name, q.cx + p.dx, q.cy + p.dy, q.rx, q.ry, q.zone, q.group, q.rz, q.cz, q.ang,
                               q.fluff, q.far, bl))
    for pt in _SRC.paints:
        cx, cy, rx, ry, ang = pt.ell
        r.paints.append(Paint(pt.zone, pt.onto, ell=(cx + hx, cy + hy, rx, ry, ang)))
    d = {}
    for (x, y), k in _SRC.decals.items():
        if p.blink and k in ("eye", "shine", "iris"):
            if y == 31:
                d[(x + hx, y + hy)] = "mouth"
            continue
        d[(x + hx, y + hy)] = k
    if p.chew:
        d[(15 + hx, 35 + hy)] = "tongue"
    r.decals = d
    return r


def render(p: SheepPose, pal, accent=RED) -> Image.Image:
    w, h, ox, oy = FRAME
    img = mr.raster(mr.shift_rig(build(p), ox, oy), w, h, pal, accent)
    if p.bow:
        hx, hy = round(p.head[0] + p.dx), round(p.head[1] + p.dy)
        fx.stamp(img, "bow", BOW_AT[0] + hx + ox, BOW_AT[1] + hy + oy)
    for name, x, y in p.fxs:
        fx.stamp(img, name, round(x), round(y))
    if p.flip:
        img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return img


# sheep walk: lateral 4-beat like Moss, but the sheep faces left, so "forward" is -x
WALK = {"legNB": 0.0, "legNF": 0.25, "legFB": 0.5, "legFF": 0.75}
RUN = {"legNF": 0.0, "legFB": 0.0, "legFF": 0.5, "legNB": 0.5}


def _feet(n, offs, duty, stride, lift):
    out = []
    for i in range(n):
        fr = {}
        for leg, o in offs.items():
            x, l = g.foot(i / n + o, duty, stride, lift)
            fr[leg] = (-x, l)
        out.append(fr)
    return out


def idle(bow=False):
    n = 24
    fr = [SheepPose(dy=0.6 * breath(i, n), blink=i in (6, 7), head=(0, 1 if 10 <= i <= 15 else 0), bow=bow)
          for i in range(n)]
    return clip(fr, notes="Breathing and a blink.", use="Sheep waiting in the field or the pen.")


def graze(bow=False):
    n = 16
    fr = []
    for i in range(n):
        fr.append(SheepPose(head=(-2, 9), chew=1 if i % 4 in (1, 2) else 0, dy=0.3 * breath(i, n),
                            blink=i in (11, 12), bow=bow))
    return clip(fr, notes="Head down in the grass, chewing.", use="Idle sheep. A file read in the background.")


def walk(bow=False):
    n, stride, lift = 8, 3.0, 1.6
    feet = _feet(n, WALK, 0.7, stride, lift)
    fr = [SheepPose(legs=feet[i], dy=0.5 * (0.5 + 0.5 * math.cos(4 * math.pi * i / n)),
                    head=(0, 1 if i % 4 == 0 else 0), bow=bow) for i in range(n)]
    return clip(fr, speed=-round(stride / (0.7 * n), 3), notes="A slow waddle on stubby legs. Moves left.",
                use="Sheep that wander; sheep that walk into the pen.")


def run(bow=False):
    n, stride, lift = 6, 4.5, 2.5
    feet = _feet(n, RUN, 0.5, stride, lift)
    fr = []
    for i in range(n):
        up = math.sin(2 * math.pi * (2 * i / n)) * 0.5 + 0.5
        fr.append(SheepPose(legs=feet[i], dy=-2.0 * up + 0.5, head=(-1, -1 if up > 0.5 else 0), bow=bow))
    return clip(fr, speed=-round(stride / (0.5 * n), 3), notes="A bouncy run. Moves left.",
                use="Sheep herded by Moss; the named sheep running off.")


def scatter(bow=False):
    seq = [(0, 0, 0, False), (0, -1, 0, True), (0, -5, 3, True), (-1, -6, 3, True), (-2, -4, 2, True),
           (-3, 0, 0, False), (-4, -1, 1, False), (-5, 0, 0, False)]
    fr = []
    for i, (dx, dy, lift, startled) in enumerate(seq):
        legs = {k: ((-1.5 if k[4] == "F" else 1.5) if lift else 0.0, lift) for k in LEGS}
        p = SheepPose(dx=dx, dy=dy, legs=legs, head=(0, -1) if startled else (0, 0), bow=bow)
        if startled:
            p.fxs = [("sweat", 21 + dx, 17 + dy)]
        fr.append(p)
    return clip(fr, loop=False, notes="Startled: a boing in the air, then a dash. Then play run.",
                use="A sheep gets away: an error or a new bug.")


def escape():
    """The named sheep's loop: hop, look back, run."""
    c = run(bow=True)
    hop = scatter(bow=True)["frames"]
    return clip(hop[:5] + c["frames"] * 2, loop=True, speed=c["speed"],
                notes="The named sheep (red bow) hops and runs off.", use="A bug that comes back.")


def hop_in(bow=False):
    """Enters the pen: two steps, a little hop over the gate sill, lands, a happy blink."""
    w = walk(bow)["frames"]
    seq = [  # (dx, dy, lift, squash-like crouch)
        (-1, 1, 0), (-1, -2, 2), (-2, -5, 3), (-3, -6, 3), (-3, -4, 2), (-4, 0, 0), (-4, 1, 0), (-4, 0, 0),
    ]
    fr = [replace(w[0]), replace(w[1], dx=-0.5)]
    for i, (dx, dy, lift) in enumerate(seq):
        legs = {k: ((-1.5 if k[4] == "F" else 1.5) if lift else 0.0, lift) for k in LEGS}
        p = SheepPose(dx=dx, dy=dy, legs=legs, head=(0, -1) if dy < 0 else (0, 0), bow=bow)
        fr.append(p)
    fr += [SheepPose(dx=-4, blink=True, bow=bow), SheepPose(dx=-4, blink=True, bow=bow),
           SheepPose(dx=-4, bow=bow, fxs=[("sparkle_small", 15, 10)]), SheepPose(dx=-4, bow=bow)]
    return clip(fr, loop=False, notes="Two steps, a hop over the gate sill (moves 4 px left inside the frame), "
                                      "lands, a happy blink.",
                use="A sheep enters the pen: a task is done. Put the frame so the hop crosses the gate sill.")

CLIPS = {"hop_in": hop_in, "idle": idle, "graze": graze, "walk": walk, "run": run, "scatter": scatter}
NAMED = {"named_idle": lambda: idle(True), "named_graze": lambda: graze(True), "named_run": lambda: run(True),
         "escape": escape}
characters.register("sheep", {**CLIPS, **NAMED}, lambda p, pal: render(p, pal))
