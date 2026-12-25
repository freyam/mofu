"""The drawing kit that comes with the plugin (plugin/draw), from the scripts that drew the seven: /mofu draw uses it.

Run after a change to critter.py, motion.py, joins.py, packfile.py or worlds.py: uv run python pipeline/export/kit.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT.parent / "plugin" / "draw"
P = ROOT / "pipeline"


def cut(text, start, end):
    return text[text.index(start):text.index(end)]


for f in ("cast/critter.py", "cast/motion.py", "cast/joins.py", "export/packfile.py"):
    (OUT / Path(f).name).write_text((P / f).read_text())

worlds, places = (P / "video/worlds.py").read_text(), (P / "cast/places.py").read_text()
(OUT / "stage.py").write_text('''"""Reads characters and scenes, and draws a world around somebody."""
from __future__ import annotations

import io
import json
import struct
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

PACKS = Path(__file__).resolve().parents[1] / "packs"
''' + cut(worlds, "LINE = 56", "INK, CREAM") + "\n" + cut(worlds, "def dither(", "# ---- words") + cut(places, "TIMES = (", "def tinted("))
(OUT / "stage.py").write_text((OUT / "stage.py").read_text().rstrip() + "\n")
cast = (P / "export/pack_cast.py").read_text()
scene = cut(cast, "class Scene:", "def park():")
for a, b in (("""                f = PROPS / t / f"{n}.png"
                return Image.open(f if f.exists() else PROPS / f"{n}.png").convert("RGBA")
""", """                return prop(n, t)
"""), ("""        load = lambda n: Image.open(PROPS / f"{n}.png").convert("RGBA")  # noqa: E731
""", """        load = prop
"""), ("load(f\"star_{i}\") for i in (0, 1, 2, 1)", "prop(\"star\", frame=i) for i in range(4)"), ("places.", ""), ("""self.pack.write(OUT / f"{info['id']}.scene", {"by": "GYSA", "licence": "MIT", "line": "ground", **info,""", """self.pack.write(path, {"licence": "MIT", **info,"""), ("def write(self, **info)", "def write(self, path, **info)"), ("""They are the ones of the farm: it is one world.""", "")):
    assert a in scene or not a.startswith((" ", "load", "places", "self", "def write")), a
    scene = scene.replace(a, b)
(OUT / "land.py").write_text('''"""A world: five layers of land that repeat, the sky with its lights, and the things that stand in it."""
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


''' + cut(places, "W, H, LINE = 256", "MAPLE = (") + cut(cast, "def side_by_side(", "def light(") + scene.rstrip() + "\n")
print("plugin/draw is up to date")
