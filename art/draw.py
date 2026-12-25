"""Makes a character for Mofu out of pictures. docs/draw-your-own.md explains it.

    cd art
    uv run draw.py new fox       a folder to start from: characters/fox
    uv run draw.py build fox     checks the pictures, makes fox.char, installs it, and draws preview.gif
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ART = Path(__file__).resolve().parent
for d in ("cast", "export", "video"):
    sys.path.insert(0, str(ART / "pipeline" / d))

CHARACTERS = ART.parent / "characters"
INSTALLED = Path.home() / ".claude" / "mofu" / "characters"
SCENES = {"farm": "ground", "park": "ground", "roofs": "ground", "village": "ground", "jungle": "ground", "cove": "water", "sea": "water"}
LIGHTS = {"morning": .5, "golden": .45, "night": .46}
# frame, and where the feet (or the water) are in it
SIZE = {"hero": ((80, 64), {"ground": (40, 61), "water": (40, 46)}), "helper": ((56, 44), {"ground": (28, 41), "water": (28, 29)})}
# clip: does it repeat, and what it shows
HERO = {
    "idle": (True, "breathes, and is content"), "go": (True, "walks, swims or flies to the right"), "turn": (False, "turns from right to left"), "look": (True, "looks closely: Claude thinks or reads"),
    "work": (True, "is busy: Claude edits files"), "wait": (True, "the gesture only this animal has: Claude needs you"), "call": (False, "makes one sound: the turn is done"),
    "cheer": (False, "is happy: the tests pass"), "oops": (False, "shakes it off: something failed"), "sleep": (True, "sleeps: four quiet minutes"),
}
HELPER = {"go": (True, "comes along, to the right"), "work": (True, "is busy: a subagent works")}
ONCE = {"turn", "call", "cheer", "oops", "greet", "celebrate", "fidget"}  # every other clip repeats
EXTRA = {"greet", "ready", "search", "read", "worry", "watch", "glad", "proud", "celebrate", "fidget", "drink", "sprint", "fetch"}


class Stop(Exception):
    """Something a person can put right."""


def start(who):
    home = CHARACTERS / who
    if home.exists():
        raise Stop(f"characters/{who} is there already.")
    home.mkdir(parents=True)
    (home / "character.json").write_text(json.dumps({
        "name": who.replace("-", " ").title(), "about": "One line they say about themselves.", "by": "Your name", "licence": "MIT",
        "moves": "walks", "scene": "farm",
        "words": {"pass": "What they say when all tests pass.", "merged": "What they say after a merge.", "compact": "A short break", "helper": ["little one", "little ones"]},
        "clips": {"go": {"speed": 2.25}},
    }, indent=2) + "\n")
    blank(0).save(home / "hero.idle.png")
    guide().save(home / "guide.png")
    print(f"characters/{who} is ready. Draw over hero.idle.png, then run: uv run draw.py build {who}")


def blank(down):
    """Nobody yet: a lump with two eyes, in the right place and about the right size."""
    a = np.zeros((64, 80, 4), np.uint8)
    yy, xx = np.mgrid[0:64, 0:80]
    top = 24 + down
    body = ((xx - 40) / 17) ** 2 + ((yy - 44 - down / 2) / (20 - down / 2)) ** 2 <= 1
    body = (body | (abs(xx - 40) <= 15) & (yy >= 46)) & (yy <= 61)
    inner = body & np.roll(body, 1, 0) & np.roll(body, -1, 0) & np.roll(body, 1, 1) & np.roll(body, -1, 1)
    a[body] = (59, 51, 64, 255)
    a[inner] = (200, 196, 208, 255)
    for x in (45, 51):
        a[top + 12:top + 16, x:x + 2] = (59, 51, 64, 255)
    return Image.fromarray(a)


def guide():
    """The frame, the line the feet stand on, the middle, and how high a hero is."""
    im = Image.new("RGBA", (80, 64), (255, 255, 255, 255))
    a = np.array(im)
    a[18:29] = (223, 240, 220, 255)  # the top of the head belongs in here
    a[61:] = (190, 170, 140, 255)
    a[46] = (120, 180, 230, 255)  # swimmers: the water
    a[:, 40] = (230, 150, 150, 255)
    return Image.fromarray(a)


def strips(home, role, needs, line, more):
    """Reads role.clip.png files. Answers clip -> (picture, facts)."""
    (w, h), anchors = SIZE[role]
    out = {}
    for f in sorted(home.glob(f"{role}.*.png")):
        clip = f.name.split(".")[1]
        if clip not in needs and clip not in EXTRA:
            raise Stop(f"{f.name}: there is no clip called {clip}. The names are: {', '.join([*needs, *sorted(EXTRA)] if role == 'hero' else needs)}.")
        im = Image.open(f).convert("RGBA")
        a = np.array(im)
        if im.height != h or im.width % w:
            raise Stop(f"{f.name} is {im.width} x {im.height}. It must be {h} high, and a whole number of frames of {w} wide.")
        if ((a[..., 3] > 0) & (a[..., 3] < 255)).any():
            raise Stop(f"{f.name} has pixels you can half see through. Turn off soft edges in your drawing tool: a pixel is there or not.")
        colours = len(np.unique(a[a[..., 3] > 0][:, :3], axis=0))
        if colours > 64:
            raise Stop(f"{f.name} has {colours} colours. The most is 64, and 16 is plenty.")
        n = im.width // w
        for i in range(n):
            if not a[:, i * w:(i + 1) * w, 3].any():
                raise Stop(f"{f.name}: frame {i + 1} is empty.")
        loop = clip not in ONCE
        facts = {"frames": n, "fps": 12, "loop": loop, **({"speed": 2.25} if clip in ("go", "fetch") else {"speed": 5} if clip == "sprint" else {}), **more.get(clip if role == "hero" else f"{role}.{clip}", {})}
        out[clip] = (im, facts)
    return out, anchors[line], (w, h)


def advice(role, clips, anchor, frame, line):
    """What a person may want to change. Nothing of this stops the file."""
    said = []
    solid = lambda im, i: np.array(im)[:, i * frame[0]:(i + 1) * frame[0], 3] > 0  # noqa: E731
    for clip, (im, c) in clips.items():
        low = [int(np.flatnonzero(solid(im, i).any(1))[-1]) for i in range(c["frames"])]
        if line == "ground" and clip in ("idle", "go", "look", "work", "wait") and max(low) != anchor[1] and max(low) != anchor[1] - 1:
            said.append(f"{role}.{clip}: the feet are in row {max(low)}, counted from 0. The ground is row {anchor[1]}.")
        if c["loop"] and c["frames"] > 2:
            step = lambda i, j: 1 - (solid(im, i) & solid(im, j)).sum() / max(1, (solid(im, i) | solid(im, j)).sum())  # noqa: E731
            inside = max(step(i, i + 1) for i in range(c["frames"] - 1))
            if step(c["frames"] - 1, 0) > inside + .05:
                said.append(f"{role}.{clip}: it jumps from the last frame back to the first.")
    return said


def build(who):
    from packfile import Colours, Pack
    from places import tint
    home = CHARACTERS / who
    if not (home / "character.json").exists():
        raise Stop(f"There is no characters/{who}/character.json. Start with: uv run draw.py new {who}")
    try:
        info = json.loads((home / "character.json").read_text())
    except json.JSONDecodeError as e:
        raise Stop(f"character.json, line {e.lineno}: {e.msg}.") from None
    for k in ("name", "by", "licence", "scene", "words"):
        if not info.get(k):
            raise Stop(f'character.json needs "{k}".')
    if info["scene"] not in SCENES:
        raise Stop(f"There is no scene called {info['scene']}. The scenes are: {', '.join(SCENES)}.")
    moves = info.get("moves", "walks")
    line = "water" if moves == "swims" else "ground"
    if line != SCENES[info["scene"]]:
        print(f"note: somebody who {moves} looks lost in {info['scene']}. Try: {', '.join(s for s, on in SCENES.items() if on == line)}.")
    more = info.pop("clips", {})
    hero, anchor, frame = strips(home, "hero", HERO, line, more)
    if "idle" not in hero:
        raise Stop("hero.idle.png is missing. It is the one picture you cannot do without.")
    helper, small_anchor, small_frame = strips(home, "helper", HELPER, line, more)

    open_ = [n for n in HERO if n not in hero]
    first = hero["idle"][0].crop((0, 0, *frame))
    for n in open_:  # until it is drawn, he only stands there
        im, c = hero["idle"]
        if HERO[n][0]:
            hero[n] = im, {**c, **({"speed": 2.25} if n == "go" else {})}
        else:
            hero[n] = first, {"frames": 1, "fps": 2 if n != "turn" else 12, "loop": False}
    small = Image.new("RGBA", small_frame)
    half = first.resize((frame[0] // 2, frame[1] // 2), 0)
    small.paste(half, (small_anchor[0] - anchor[0] // 2, small_anchor[1] - anchor[1] // 2))
    for n in HELPER:
        if n not in helper:
            helper[n] = small, {"frames": 1, "fps": 12, "loop": True, **({"speed": 2.25} if n == "go" else {})}

    pack, col = Pack("character"), Colours(LIGHTS)
    fit = lambda im: col.fit(im, lambda time, c: tint(c, time, LIGHTS[time]))  # noqa: E731
    actor = lambda clips, f, a: {"frame": list(f), "anchor": list(a), "clips": {n: {**pack.add(fit(im)), **c} for n, (im, c) in clips.items()}}  # noqa: E731
    out = {"id": who, "moves": moves, **info, "hero": actor(hero, frame, anchor), "helper": actor(helper, small_frame, small_anchor)}
    faces = {}
    for name in ("neutral", "happy"):
        f = home / f"face.{name}.png"
        if f.exists():
            im = Image.open(f).convert("RGBA")
            if im.width > 40 or im.height > 36:
                raise Stop(f"{f.name} is {im.width} x {im.height}. The most is 40 x 36.")
            faces[name] = letters(im)
    out.update(colours=col.table(), faces=faces)
    made = home / f"{who}.char"
    try:
        pack.write(made, out)
    except AssertionError:
        raise Stop("The file is larger than 256 KB. Use fewer frames or fewer colours.") from None
    INSTALLED.mkdir(parents=True, exist_ok=True)
    (INSTALLED / made.name).write_bytes(made.read_bytes())
    preview(made, info["scene"], home / "preview.gif")

    for s in advice("hero", {n: c for n, c in hero.items() if n not in open_}, anchor, frame, line) + advice("helper", {n: c for n, c in helper.items() if (home / f"helper.{n}.png").exists()}, small_anchor, small_frame, line):
        print("look at", s)
    if open_:
        print("still to draw:")
        for n in open_:
            print(f"  hero.{n}.png   {HERO[n][1]}")
    for n in HELPER:
        if not (home / f"helper.{n}.png").exists():
            print(f"  helper.{n}.png   the small one {HELPER[n][1]}")
    print(f"Installed. Start a new Claude Code session and type: /mofu {who}")


def letters(im):
    """A face as rows of letters, one for each colour."""
    a, colours, rows = np.array(im), [], []
    for line in a:
        row = ""
        for r, g, b, on in line.tolist():
            c = r << 16 | g << 8 | b
            if on and c not in colours:
                colours.append(c)
            row += chr(65 + colours.index(c)) if on else "."
        rows.append(row)
    if len(colours) > 26:
        raise Stop(f"A face has {len(colours)} colours. The most is 26.")
    return {"w": im.width, "h": im.height, "colours": colours, "rows": rows}


def preview(made, scene, to):
    """He arrives, works, is glad, and the night comes."""
    import worlds as w
    who, frames = str(made), []
    clips = w.pack(who).info["hero"]["clips"]
    lands = {t: w.World(scene, t, 240, 72, 0) for t in ("day", "night")}
    pace = clips["go"].get("speed", 2.25) * clips["go"]["fps"]
    walk = 150 / pace
    acts = [("go", walk, "day"), ("idle", 1.5, "day"), ("work", 2, "day"), ("cheer", 1.5, "day"), ("wait", 2, "day"), ("sleep", 2, "night")]
    t0 = 0.0
    for clip, long, light in acts:
        for i in range(round(long * 12)):
            t = i / 12
            img = lands[light].back(t0 + t)
            x = -30 + 150 * t / walk if clip == "go" else 120
            w.act(img, *w.cel(who, clip, t, light), x, w.LINE)
            lands[light].front(img, t0 + t, low=0)
            frames.append(Image.fromarray(img).resize((720, 216), 0))
        t0 += long
    frames[0].save(to, save_all=True, append_images=frames[1:], duration=83, loop=0)


if __name__ == "__main__":
    what, who = (sys.argv[1:] + ["", ""])[:2]
    if what not in ("new", "build") or not re.fullmatch(r"[a-z0-9-]{1,40}", who):
        sys.exit("uv run draw.py new <name>, or uv run draw.py build <name>. A name has small letters, numbers and dashes, like red-fox.")
    if (ART.parent / "plugin" / "packs" / f"{who}.char").exists():
        sys.exit(f"{who} is the name of a character that comes with Mofu. Please take another one.")
    try:
        {"new": start, "build": build}[what](who)
    except Stop as e:
        sys.exit(str(e))
