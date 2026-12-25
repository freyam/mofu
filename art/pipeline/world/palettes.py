"""Time-of-day palettes: a colour -> colour mapping per time, for every world colour.

day is the identity. The other times are a small grade (a per-channel multiply
plus a lift) with hand-picked overrides for the sky bands and the barn windows.
Moon and stars are never remapped (they only appear at night).
"""
from __future__ import annotations

from pix import PAL, hexc, rgb

GRADES = {
    # mul (r, g, b), add (r, g, b)
    "morning": ((0.95, 0.96, 1.00), (12, 8, 16)),
    "golden": ((1.04, 0.90, 0.70), (16, 8, 0)),
    "night": ((0.27, 0.32, 0.46), (14, 18, 40)),
}

OVERRIDES = {
    "morning": {
        "#8fc3e6": "#a3c6ec", "#b9dcf0": "#dcd4ee", "#fff4dc": "#ffdcc8", "#ffe0b8": "#ffccb4",
    },
    "golden": {
        "#8fc3e6": "#eeb391", "#b9dcf0": "#ffcf9c", "#fff4dc": "#ffeec0", "#ffe0b8": "#ffd9a0",
    },
    "night": {
        "#8fc3e6": "#151b37", "#b9dcf0": "#1e2850", "#fff4dc": "#334070", "#ffe0b8": "#2b3662",
        # barn and windmill windows light up, warm
        "#55698a": "#ffc94d", "#a8bfd6": "#ffe89a",
        # the hay in the loft catches the lamp a little
    },
}


def grade(h: str, tod: str) -> str:
    if tod == "day":
        return h
    if h in OVERRIDES[tod]:
        return OVERRIDES[tod][h]
    (mr, mg, mb), (ar, ag, ab) = GRADES[tod]
    r, g, b = rgb(h)
    return hexc((r * mr + ar, g * mg + ag, b * mb + ab))


def world_maps(colours=None) -> dict:
    cols = colours or [h for h in PAL if h]
    out = {}
    for tod in ("morning", "day", "golden", "night"):
        m = {h: grade(h, tod) for h in cols}
        out[tod] = m
    return out


def check_distinct(maps: dict, ramps: dict) -> list:
    """Ramp tones must stay distinct after a swap (no two steps collapse)."""
    bad = []
    for tod, m in maps.items():
        for name, ramp in ramps.items():
            got = [m.get(h, h) for h in ramp]
            if len(set(got)) < len(set(ramp)):
                bad.append((tod, name, got))
    return bad


# --- characters at night: gentle, cooler, a little darker ------------------
CHAR_SPECIAL = {
    # the black coat's light tone becomes a cool moonlit rim, so the coat still
    # separates from the night sky
    "#5a5060": "#7a7aa6",
    "#3b3340": "#3c3a56",
    # cream stays clearly cream: only a small cool shift
    "#fffaf2": "#f2f0fa",
    "#fbf1e2": "#e3e0ee",
    "#e4d2bd": "#c4bfd6",
    "#b89f86": "#8f88a6",
    # eye shine stays white
    "#ffffff": "#ffffff",
}


def char_night(h: str) -> str:
    if h in CHAR_SPECIAL:
        return CHAR_SPECIAL[h]
    r, g, b = rgb(h)
    return hexc((r * 0.80 + 4, g * 0.82 + 8, b * 0.92 + 26))
