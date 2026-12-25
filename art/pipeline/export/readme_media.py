"""The pictures of the README, drawn from the plugin's own characters and scenes. Copies the README to the plugin folder too.

Run: uv run python pipeline/export/readme_media.py      into assets/ (needs gifski)
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline" / "video"))
sys.path.insert(0, str(ROOT / "pipeline" / "brand"))
from company import DRAWN, cursor  # noqa: E402
from worlds import LINE, MINI, World, act, cel, clip_len, middle, pack, plate, play, put, rgb, text  # noqa: E402

OUT = ROOT.parent / "assets"
FPS = 12
CAST = [("collie", "farm"), ("golden", "park"), ("cat", "roofs"), ("samoyed", "village"), ("otter", "cove"), ("dolphin", "sea"), ("bird", "jungle")]


def gif(name, frames, k):
    with tempfile.TemporaryDirectory() as d:
        for i, f in enumerate(frames):
            Image.fromarray(f.repeat(k, 0).repeat(k, 1)).save(f"{d}/{i:04}.png")
        h, w = frames[0].shape[:2]
        subprocess.run(["gifski", "--quiet", "--fps", str(FPS), "--quality", "90", "--width", str(w * k), "--height", str(h * k), "-o", str(OUT / name), *sorted(str(p) for p in Path(d).glob("*.png"))], check=True)
    print(name, f"{(OUT / name).stat().st_size / 1024:.0f} KB,", len(frames), "frames")


def status(img, u, s, bad=False):
    """What Claude does at this moment."""
    if u < .1:
        return
    n = int((u - .1) * 60)
    w = MINI.text_width(s) + 20
    plate(img, 5, 5, w, 15, rgb("#26242b"), rgb("#17161a"))
    img[11:14, 11:14] = rgb("#e0574a" if bad else "#d9775a")
    text(img, MINI, s[:n], 18, 5 + middle(MINI, 15), rgb("#ffb3a8") if bad else rgb("#e6e1ea"))


def hello(job):
    """One of them at home: says hello, and stays a while."""
    who, scene = job
    w = World(scene, "day", 160, 82, 10)  # a little more sky than in the chat, for who jumps
    pose = pack(who).info["hero"]["clips"]["idle"].get("pose", "stand")
    greets = pack(who).info["hero"]["clips"]["greet"].get("pose", "stand")
    way = [] if pose == greets else [f"leave_{greets}", f"enter_{pose}"]
    back = [] if pose == greets else [f"leave_{pose}", f"enter_{greets}"]
    steps = [("idle", 2.0), *back, "into_greet", "greet", "out_greet", *way, "idle"]
    clips = pack(who).info["hero"]["clips"]
    long = sum(s[1] if isinstance(s, tuple) else clip_len(who, s) for s in steps[:-1] if (s if isinstance(s, str) else s[0]) in clips)
    frames = []
    for i in range(round(long * FPS)):
        t = i / FPS
        img = w.back(t, 34)
        act(img, *cel(who, *play(who, t, *steps)), 84, LINE + 10)
        frames.append(w.front(img, t, 34, low=10))
    gif(f"{who}.gif", frames, 2)


def free(_=None):
    """The eighth place. Only the cursor is there."""
    frames = []
    for i in range(12):
        img = np.empty((82, 160, 3), np.uint8)
        img[:] = rgb("#1c1b20")
        for k in range(4, 156, 6):
            img[4, k:k + 3] = img[77, k:k + 3] = rgb("#ffd35c")
        for k in range(4, 78, 6):
            img[k:k + 3, 4] = img[k:k + 3, 155] = rgb("#ffd35c")
        if i < 7:
            cursor(img, 80, 51, 1, tall=20, wide=6, edge=None)
        frames.append(img)
    gif("yours.gif", frames, 2)


def work(_=None):
    """What Claude does, and what they do. Every time somebody else."""
    acts = [("otter", "cove", "day", "Looking for the checkout code", "search", 4.0), ("collie", "farm", "day", "Working on checkout.ts", "work", 2.0), ("cat", "roofs", "day", "Waiting for you", "wait", 40 / 12),
            ("samoyed", "village", "day", "2 tests failed", "worry", 2.0), ("dolphin", "sea", "day", "48 tests passed", "cheer", 34 / 12), ("bird", "jungle", "night", "Asleep", "sleep", 2.0)]
    frames = []
    for who, scene, light, words, clip, long in acts:
        w = World(scene, light, 240, 72, 0)
        for i in range(round(long * FPS)):
            t = i / FPS
            img = w.back(t, 0)
            for thing in pack(who).info["hero"]["clips"][clip].get("with", []):
                p = pack(who).info["pics"][thing["pic"]]
                put(img, pack(who).picture(p, light), 124 + thing["dx"] - p["ax"], LINE - p["ay"])
            act(img, *cel(who, clip, t, light), 124, LINE)
            w.front(img, t, 0, low=0)
            status(img, 9, words, "failed" in words)
            frames.append(img)
    gif("work.gif", frames, 3)


def drawn(_=None):
    """Three that were drawn with /mofu draw, each in a world of their own."""
    frames = []
    for who, light, words, *steps in (("hedgehog", "morning", "a hedgehog", "greet"), ("red-fox", "day", "a red fox with a green scarf", "greet"), ("sherbet", "golden", "a superhero between planets", "cheer")):
        char = f"{DRAWN / who}.char"
        w = World(f"{DRAWN / who}.scene", light, 240, 72, 0)
        for i in range(round((clip_len(char, steps[0]) + .8) * FPS)):
            t = i / FPS
            img = w.back(t, 0)
            act(img, *cel(char, *play(char, t, ("idle", .4), *steps, "idle"), light), 124, LINE)
            w.front(img, t, 0, low=0)
            box = np.empty((23, 240, 3), np.uint8)  # the prompt, under the world
            box[:] = rgb("#1c1b20")
            plate(box, 0, 4, 240, 19, rgb("#26242b"), rgb("#d9775a"))
            text(box, MINI, f"/mofu draw {words}", 9, 4 + middle(MINI, 19), rgb("#e6e1ea"))
            frames.append(np.vstack([img, box]))
    gif("drawn.gif", frames, 3)


def run(job):
    f, arg = job
    f(arg)


def for_plugin():
    """The plugin folder has the same README: only the paths differ."""
    s = (ROOT.parent / "README.md").read_text()
    for there in ("assets/", "docs/", "art/", "vscode-panel/", "LICENSE"):
        s = s.replace(f'src="{there}', f'src="../{there}').replace(f'href="{there}', f'href="../{there}').replace(f"]({there}", f"](../{there}")
    (ROOT.parent / "plugin" / "README.md").write_text(s)


if __name__ == "__main__":
    for_plugin()
    with Pool(8) as pool:
        pool.map(run, [(work, None), (free, None), (drawn, None), *((hello, c) for c in CAST)], chunksize=1)
