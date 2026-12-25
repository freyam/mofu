"""The pup's clips. The pup is Moss's rig with pup proportions, shrunk to 0.68.
Pose numbers are in pre-scale model pixels (1 px here = 0.68 px in the frame).
The pup is clumsier: bigger bounces, shorter strides, more head bob.
"""
from __future__ import annotations

import math
from dataclasses import replace

import characters
import gaits as g
import mossrig as mr
from clips_moss import breath, clip
from mossrig import PUP, Pose
from palette import RED

RUMP = (PUP.bx - PUP.brx + 4.0, PUP.by + 6.0)


def stand(**kw):
    return Pose(**kw)


def sit(**kw):
    base = dict(pitch=24, pivot=RUMP, dy=3.5, dx=-1.0,
                feet={"NB": (8.0, 0.0), "FB": (7.0, 0.0), "NF": (-1.5, 0.0), "FF": (-1.5, 0.0)},
                hips={"NB": (2.0, 3.0), "FB": (2.0, 3.0)}, head=(-1, 1), tail="level", wag=-10)
    base.update(kw)
    return Pose(**base)


def lie(**kw):
    base = dict(dy=4.5, feet={"NF": (5.0, 0.0), "FF": (3.5, 0.0), "NB": (4.0, 0.0), "FB": (4.0, 0.0)},
                head=(0, 2), wag=-12, hide={"legFB", "pawFB"})
    base.update(kw)
    return Pose(**base)


def idle():
    n = 24
    fr = [Pose(dy=0.9 * breath(i, n), squash=1 - 0.015 * breath(i, n), wag=g.wave(i, n, 6.0),
               blink=i in (9, 10), head=(0, 1 if 8 <= i <= 16 else 0)) for i in range(n)]
    return clip(fr, notes="The pup breathes, sways and blinks.", use="Rest, beside Moss.")


def trot():
    n, stride, lift = 6, 6.0, 3.0
    feet = g.gait(n, g.TROT, 0.5, stride, lift)
    fr = []
    for i in range(n):
        up = math.sin(2 * math.pi * (2 * i / n + 0.15)) * 0.5 + 0.5
        fr.append(Pose(dy=-2.2 * up + 0.5, feet=feet[i], head=(0, -2 if up > 0.6 else 0),
                       wag=12 + g.wave(i, n, 14.0, 0.3, 2), expr="pant"))
    return clip(fr, speed=round(stride * mr.PUP_SCALE / (0.5 * n), 3), notes="A bouncy puppy trot.",
                use="Follows Moss. Herds (the plugin moves the sprite on the arc).")


def sit_clip():
    n = 24
    s = sit()
    fr = [replace(s, dy=s.dy + 0.6 * breath(i, n), blink=i in (14, 15), wag=s.wag + (5 if i % 8 in (2, 3) else 0))
          for i in range(n)]
    return clip(fr, notes="Sits, a tail tap, a blink.", use="Waits with Moss.")


def sleep():
    n = 16
    s = lie(expr="asleep", head=(1, 5))
    fr = [replace(s, dy=s.dy + 0.8 * breath(i, n), squash=1 - 0.02 * breath(i, n)) for i in range(n)]
    return clip(fr, fps=8, notes="Asleep, slow breathing. 8 fps ambient.", use="Night and long idle.")


def tumble():
    seq = [
        Pose(dy=-1, feet={"NF": (2.0, 2.0), "FB": (-2.0, 1.0)}, expr="pant", wag=15),
        Pose(dy=-1.5, pitch=-10, feet={"NF": (3.0, 1.0), "NB": (-3.0, 2.0)}, expr="pant", wag=20),
        Pose(dy=1.0, pitch=-22, head=(2, 4), feet={"NF": (5.0, 0.0), "FF": (4.0, 0.0), "NB": (-2.0, 3.0)},
             expr="squint", wag=35),
        Pose(dy=3.5, pitch=-12, head=(2, 5), feet={"NF": (6.0, 0.0), "FF": (5.0, 0.0), "NB": (1.0, 0.0)},
             expr="squint", wag=25, squash=0.9),
        lie(expr="squint", head=(1, 3), squash=0.92),
        lie(expr="neutral", head=(0, 1)),
        lie(expr="neutral", head=(0, 0), blink=True),
        lie(expr="happy", head=(0, 0), wag=10),
        Pose(dy=2.0, expr="happy", wag=20, squash=0.95),
        Pose(dy=-1.0, expr="happy", wag=25, feet={k: (0.0, 1.0) for k in ("NF", "FF", "NB", "FB")}),
        Pose(expr="pant", wag=20),
        Pose(expr="pant", wag=10),
    ]
    return clip(seq, loop=False, notes="Trips over its own paws, flops, bounces up happy.",
                use="An error, but cute: a failed build that is easy to fix.")


def walk():
    n, stride, lift, duty = 10, 4.5, 1.8, 0.7
    feet = g.gait(n, g.WALK, duty, stride, lift)
    fr = [Pose(dy=0.6 * (0.5 + 0.5 * math.cos(4 * math.pi * i / n)), feet=feet[i], wag=g.wave(i, n, 8.0))
          for i in range(n)]
    return clip(fr, speed=round(stride * mr.PUP_SCALE / (duty * n), 3), notes="A short-legged puppy walk.")


def herd():
    """The pup tries the eye: low and keen, a trot with its head down, and a yip."""
    n, stride, lift = 12, 5.0, 2.2
    feet = g.gait(6, g.TROT, 0.5, stride, lift)
    fr = []
    for i in range(n):
        up = math.sin(2 * math.pi * (2 * (i % 6) / 6 + 0.15)) * 0.5 + 0.5
        yip = i in (8, 9)
        p = Pose(dy=1.8 - 1.4 * up, pitch=-5, feet=feet[i % 6], head=(1, 0 if yip else 3 - (1 if up > 0.6 else 0)),
                 wag=(25 if yip else 6) + g.wave(i, 6, 10.0, 0.3), expr="pant" if yip else "neutral")
        if i == 8:
            p.fx = [("bark", 47, 9)]
        fr.append(p)
    return clip(fr, speed=round(stride * mr.PUP_SCALE / (0.5 * 6), 3),
                notes="A low, keen trot with the head down, and a yip on frame 8.", events={8: "yip"},
                use="Helps Moss herd: follows the sheep on the arc. The plugin moves the sprite.")

CLIPS = {"herd": herd, "idle": idle, "walk": walk, "trot": trot, "sit": sit_clip, "sleep": sleep, "tumble": tumble}
characters.register("pup", CLIPS, lambda p, pal: mr.render(p, pal, RED, PUP))
