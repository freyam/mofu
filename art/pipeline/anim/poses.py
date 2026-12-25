"""Key poses for Moss. Clips blend between these (see clips_moss)."""
from __future__ import annotations

from dataclasses import replace

from mossrig import MOSS, Pose

RUMP = (MOSS.bx - MOSS.brx + 4.0, MOSS.by + 7.0)   # the sitting point under the rump
CHEST = (MOSS.bx + 9.5, MOSS.by + 4.0)


def stand(**kw):
    return Pose(**kw)


def sit(**kw):
    base = dict(pitch=26, pivot=RUMP, dy=4.5, dx=-1.0,
                feet={"NB": (10.0, 0.0), "FB": (9.0, 0.0), "NF": (-1.5, 0.0), "FF": (-1.5, 0.0)},
                hips={"NB": (3.0, 4.0), "FB": (3.0, 4.0)},
                head=(-1, 1), tail="level", wag=-10)
    base.update(kw)
    return Pose(**base)


def lie(**kw):
    base = dict(dy=6.5, feet={"NF": (6.0, 0.0), "FF": (4.0, 0.0), "NB": (5.0, 0.0), "FB": (5.0, 0.0)},
                hips={"NB": (2.0, -1.0)}, head=(0, 1), wag=-12, hide={"legFB", "pawFB"})
    base.update(kw)
    return Pose(**base)


def sleep(**kw):
    base = dict(head=(2, 9), expr="asleep", wag=-18)
    base.update(kw)
    return lie(**base)


def crouch(**kw):
    """The eye: low, front down, a fixed stare. The herding crouch."""
    base = dict(dy=3.5, pitch=-5, feet={"NF": (2.0, 0.0), "FF": (1.5, 0.0), "NB": (-1.0, 0.0), "FB": (-1.0, 0.0)},
                head=(1, 3), expr="stare", wag=-14)
    base.update(kw)
    return Pose(**base)


def bow(**kw):
    """The play bow: front down on the elbows, rump up, tail up."""
    base = dict(pitch=-20, pivot=(MOSS.bx - 6, MOSS.by + 2), dy=1.0,
                feet={"NF": (7.0, 0.0), "FF": (6.0, 0.0), "NB": (-1.0, 0.0), "FB": (-1.0, 0.0)},
                head=(1, 2), expr="happy", wag=40)
    base.update(kw)
    return Pose(**base)


def tween(a: Pose, b: Pose, u: float) -> Pose:
    """Blend two poses (numbers blend; the rest switches at the half-way point)."""
    def mix(x, y):
        return x + (y - x) * u

    def mixd(da, db):
        keys = set(da) | set(db)
        return {k: tuple(mix(p, q) for p, q in zip(da.get(k, (0.0, 0.0)), db.get(k, (0.0, 0.0)))) for k in keys}

    pa = a.pivot or (MOSS.bx, MOSS.by)
    pb = b.pivot or (MOSS.bx, MOSS.by)
    near = b if u >= 0.5 else a
    return replace(near, dx=mix(a.dx, b.dx), dy=mix(a.dy, b.dy), pitch=mix(a.pitch, b.pitch),
                   pivot=(mix(pa[0], pb[0]), mix(pa[1], pb[1])), squash=mix(a.squash, b.squash),
                   head=(round(mix(a.head[0], b.head[0])), round(mix(a.head[1], b.head[1]))),
                   feet=mixd(a.feet, b.feet), hips=mixd(a.hips, b.hips), wag=mix(a.wag, b.wag))


POSES = {"stand": stand, "sit": sit, "lie": lie, "sleep": sleep, "crouch": crouch, "bow": bow}
