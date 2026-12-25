"""One entry point for every character's clips."""
from __future__ import annotations

import clips_moss
import mossrig as mr
from palette import GOLDEN, RED

CHARS = {
    "moss": (clips_moss.CLIPS, lambda p, pal: mr.render(p, pal, RED, mr.MOSS)),
}


def register(name, clips, render_fn):
    CHARS[name] = (clips, render_fn)


def render_clip(char: str, name: str, pal=None):
    clips, fn = CHARS[char]
    c = clips[name]()
    return c, [p.draw(pal or GOLDEN) if hasattr(p, "draw") else fn(p, pal or GOLDEN) for p in c["frames"]]


import clips_pup  # noqa: E402,F401  (registers "pup")
import clips_sheep  # noqa: E402,F401  (registers "sheep")
