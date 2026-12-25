"""Palette files: the locked master palette as JSON, a GIMP/Krita/Inkscape .gpl,
a plain hex list, and a swatch PNG. Time-of-day swaps come from the world build.

Out: export/gysa-assets/palettes/
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline" / "anim"))
from palette import GOLDEN, RED, RIM, WATER, WORLD_EXTRA, rgb  # noqa: E402

OUT = ROOT / "export" / "gysa-assets" / "palettes"
WORLD = ROOT / "build" / "world" / "palettes.json"
ROLES = {
    "coat black": ["outline", "shadow", "base", "light"],
    "coat cream": ["outline", "shadow", "base", "light"],
    "tongue": ["dark", "base", "light"],
    "eye, nose": ["eye", "nose", "shine"],
    "field": ["dark", "shadow", "base", "light"],
    "sky": ["blue", "pale blue", "peach", "cream"],
    "wool": ["shadow", "base", "light"],
    "wood": ["dark", "base", "light"],
    "collar red": ["dark", "base", "light"],
    "rim": ["dark-theme rim light"],
    "water": ["outline", "base", "light"],
}
for _k, _v in WORLD_EXTRA.items():
    ROLES[_k] = [f"{_k} {i}" for i in range(len(_v))]


def ramps():
    r = dict(GOLDEN)
    r["collar red"] = RED
    r["rim"] = [RIM]
    r["water"] = WATER
    r.update(WORLD_EXTRA)
    return r


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rs = ramps()
    data = {"name": "Golden meadow", "accent": RED[1], "ramps": {}}
    for name, cols in rs.items():
        data["ramps"][name] = [{"hex": c, "role": ROLES[name][i]} for i, c in enumerate(cols)]
    flat = []
    for cols in rs.values():
        for c in cols:
            if c not in flat:
                flat.append(c)
    data["colours"] = flat
    data["count"] = len(flat)
    extra_world = []
    if WORLD.exists():
        w = json.loads(WORLD.read_text(encoding="utf-8"))
        data["time_of_day"] = w
        (OUT / "time-of-day.json").write_text(json.dumps(w, indent=2), encoding="utf-8")
    (OUT / "golden-meadow.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    lines = ["GIMP Palette", "Name: GYSA Golden meadow", "Columns: 8", "#"]
    for name, cols in rs.items():
        for i, c in enumerate(cols):
            r, g, b = rgb(c)
            lines.append(f"{r:3d} {g:3d} {b:3d}\t{name} {ROLES[name][i]}")
    (OUT / "golden-meadow.gpl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "golden-meadow.hex").write_text("\n".join(c.lstrip("#") for c in flat) + "\n", encoding="utf-8")
    sw = Image.new("RGBA", (8 * len(flat), 8), (0, 0, 0, 0))
    for i, c in enumerate(flat):
        for y in range(8):
            for x in range(8):
                sw.putpixel((i * 8 + x, y), rgb(c) + (255,))
    sw.save(OUT / "golden-meadow-swatches.png")
    print("palette colours:", len(flat), "+ world:", len(extra_world))


if __name__ == "__main__":
    main()
