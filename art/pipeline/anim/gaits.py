"""Gait and timing helpers. Facts used (our own notes, from the Muybridge plates
and dog-gait studies): walk is a 4-beat lateral sequence (hind, fore, other hind,
other fore), the trot moves diagonal pairs together, the gallop is rotary (hind
pair, then the fore pair in the opposite order) with one gathered suspension.
"""
from __future__ import annotations

import math


def ease(u: float) -> float:
    """Smooth step 0..1."""
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def foot(phase: float, duty: float, stride: float, lift: float):
    """Foot (dx, lift) for a phase in [0, 1). Stance first: the paw is planted
    and slides back as the body moves on; then the swing carries it forward."""
    ph = phase % 1.0
    if ph < duty:
        u = ph / duty
        return stride / 2 - stride * u, 0.0
    u = (ph - duty) / (1 - duty)
    return -stride / 2 + stride * ease(u), lift * math.sin(math.pi * u)


def gait(n: int, offsets: dict, duty: float, stride: float, lift: float, lift_scale=None):
    """Per-frame feet dicts for an n-frame cycle."""
    out = []
    for i in range(n):
        t = i / n
        fr = {}
        for leg, off in offsets.items():
            k = (lift_scale or {}).get(leg, 1.0)
            fr[leg] = foot(t + off, duty, stride * k, lift * k)
        out.append(fr)
    return out


def wave(i: int, n: int, amp: float, phase: float = 0.0, cycles: float = 1.0) -> float:
    return amp * math.sin(2 * math.pi * (cycles * i / n + phase))


# lateral-sequence walk: near hind, near fore, far hind, far fore
WALK = {"NB": 0.0, "NF": 0.25, "FB": 0.5, "FF": 0.75}
# diagonal trot: near fore with far hind, far fore with near hind
TROT = {"NF": 0.0, "FB": 0.0, "FF": 0.5, "NB": 0.5}
# rotary gallop: hind pair then fore pair, the lead legs a beat later
GALLOP = {"FB": 0.0, "NB": 0.1, "NF": 0.42, "FF": 0.52}
