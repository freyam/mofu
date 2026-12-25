"""Render every clip and export sprite strips, data and previews.

Out:
  export/gysa-assets/sprites/<char>/<clip>.png        indexed PNG strip, frames left to right
  export/gysa-assets/sprites/<char>/dark/<clip>.png   the same with the dark-theme rim light (moss, pup)
  export/gysa-assets/previews/<char>-<clip>.gif       4x preview on cream
  build/img/clips/<char>-<clip>.gif                   1x transparent GIF to look at
Returns the manifest entries. Checks: binary alpha, palette lock, frame size.

Run: uv run python pipeline/export/sprites.py [char ...]
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline" / "anim"))
import characters  # noqa: E402
import palette as P  # noqa: E402

PACK = ROOT / "export" / "gysa-assets"
BOARD_CLIPS = ROOT / "build" / "img" / "clips"
CREAM = (251, 241, 226, 255)
OUTLINE = P.rgb(P.OUTLINE)
RIM = P.rgb(P.RIM)
MASTER = [P.rgb(c) for c in P.all_colours()]
FX_EXTRA = [P.rgb(c) for c in ("#ffffff",)]
ANCHORS = {"moss": (40, 61), "pup": (28, 41), "sheep": (29, 45)}  # ground contact under the body centre
FACING = {"moss": "right", "pup": "right", "sheep": "left"}
RIM_CHARS = ("moss", "pup")


def rim(im: Image.Image) -> Image.Image:
    """Dark-theme variant: outer outline pixels that face up or left get the rim light."""
    out = im.copy()
    px, src = out.load(), im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            p = src[x, y]
            if p[3] and p[:3] == OUTLINE:
                up = y == 0 or src[x, y - 1][3] == 0
                left = x == 0 or src[x - 1, y][3] == 0
                if up or left:
                    px[x, y] = RIM + (255,)
    return out


def check(frames, name):
    problems = []
    size = frames[0].size
    allowed = set(MASTER) | set(FX_EXTRA)
    for i, f in enumerate(frames):
        if f.size != size:
            problems.append(f"{name}: frame {i} size {f.size} != {size}")
        for p in f.getdata():
            if p[3] not in (0, 255):
                problems.append(f"{name}: frame {i} has partial alpha")
                break
            if p[3] and p[:3] not in allowed:
                problems.append(f"{name}: frame {i} colour #{p[0]:02x}{p[1]:02x}{p[2]:02x} not in the palette")
                break
    return problems


def indexed(strip: Image.Image) -> Image.Image:
    """An indexed PNG with index 0 transparent and the master palette order."""
    cols = [(0, 0, 0)] + MASTER + FX_EXTRA
    lut = {c: i for i, c in enumerate(cols)}
    out = Image.new("P", strip.size, 0)
    flat = []
    for c in cols:
        flat += list(c)
    out.putpalette(flat + [0] * (768 - len(flat)))
    src, dst = strip.load(), out.load()
    for y in range(strip.height):
        for x in range(strip.width):
            p = src[x, y]
            dst[x, y] = lut[p[:3]] if p[3] else 0
    out.info["transparency"] = 0
    return out


def strip_of(frames):
    w, h = frames[0].size
    s = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        s.alpha_composite(f, (i * w, 0))
    return s


def gif(frames, fps, path: Path, scale=4, bg=CREAM):
    with tempfile.TemporaryDirectory() as td:
        files = []
        for i, f in enumerate(frames):
            if bg:
                cell = Image.new("RGBA", f.size, bg)
                cell.alpha_composite(f)
            else:
                cell = f
            p = Path(td) / f"{i:03d}.png"
            cell.resize((f.width * scale, f.height * scale), Image.NEAREST).save(p)
            files.append(str(p))
        if len(files) == 1:
            files.append(files[0])
        subprocess.run(["gifski", "-q", "--fps", str(fps), "--quality", "100", "-o", str(path)] + files,
                       check=True, capture_output=True)


def export_char(char: str, gifs=True):
    out = PACK / "sprites" / char
    if out.exists():
        shutil.rmtree(out)
    (out / "dark").mkdir(parents=True, exist_ok=True)
    (PACK / "previews").mkdir(parents=True, exist_ok=True)
    BOARD_CLIPS.mkdir(parents=True, exist_ok=True)
    entries, problems = {}, []
    for name in characters.CHARS[char][0]:
        c, frames = characters.render_clip(char, name)
        problems += check(frames, f"{char}/{name}")
        indexed(strip_of(frames)).save(out / f"{name}.png", optimize=True)
        e = {
            "file": f"sprites/{char}/{name}.png",
            "frame": {"w": frames[0].width, "h": frames[0].height},
            "frames": len(frames), "fps": c["fps"], "loop": c["loop"],
            "duration_ms": round(1000 * len(frames) / c["fps"]),
            "speed_px_per_frame": c["speed"], "facing": FACING[char],
            "anchor": {"x": ANCHORS[char][0], "y": ANCHORS[char][1]},
            "events": {str(k): v for k, v in c["events"].items()},
            "notes": c["notes"], "use": c.get("use", ""),
        }
        if c.get("hold"):
            e["hold"] = c["hold"]
        if char in RIM_CHARS:
            dark = [rim(f) for f in frames]
            indexed(strip_of(dark)).save(out / "dark" / f"{name}.png", optimize=True)
            e["file_dark"] = f"sprites/{char}/dark/{name}.png"
        if gifs:
            gif(frames, c["fps"], PACK / "previews" / f"{char}-{name}.gif")
            gif(frames, c["fps"], BOARD_CLIPS / f"{char}-{name}.gif", scale=1, bg=None)
        entries[name] = e
        print(f"{char}/{name}: {len(frames)} frames", flush=True)
    (out / "clips.json").write_text(json.dumps(entries, indent=2), encoding="utf-8")
    return entries, problems


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    gifs = "--no-gifs" not in sys.argv
    chars = args or list(characters.CHARS)
    allp = []
    for ch in chars:
        _, p = export_char(ch, gifs)
        allp += p
    print("problems:", len(allp))
    for p in allp[:40]:
        print(" ", p)


if __name__ == "__main__":
    main()
