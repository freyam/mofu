# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=2", "pillow>=11", "scipy>=1.14"]
# ///
"""Makes a character for Mofu, and the world they live in, from two Python files that draw them. GUIDE.md says how to write them.

    uv run --script draw.py new fox        a folder to work in: ~/.claude/mofu/drawings/fox
    uv run --script draw.py build fox      draws all there is, checks it, and puts it on the stage above the prompt
    uv run --script draw.py build fox world   the same, but looks only at the world, and that is quick
    uv run --script draw.py build fox go   only looks at some clips: big pictures, no checks, nothing on the stage
    uv run --script draw.py drop fox       takes it off again; the drawings stay
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import re
import sys
import warnings

sys.dont_write_bytecode = True  # the kit belongs to the plugin: nothing is written there
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

warnings.filterwarnings("ignore", "Mean of empty slice")
KIT = Path(__file__).resolve().parent
sys.path.insert(0, str(KIT))
import joins  # noqa: E402
import land  # noqa: E402
import stage  # noqa: E402
from motion import mirror  # noqa: E402
from packfile import Colours, Pack  # noqa: E402

HOME = Path(os.environ.get("MOFU_HOME") or Path.home() / ".claude" / "mofu")
DRAWINGS, OWN, SETTINGS = HOME / "drawings", HOME / "characters", HOME / "settings.json"
SEVEN = ("collie", "golden", "cat", "samoyed", "otter", "dolphin", "bird")
NAMES = ("Moss", "Biscuit", "Miso", "Mochi", "Nori", "Yuzu", "Mango", "Mofu")
SCENES = {"farm": "ground", "park": "ground", "roofs": "ground", "village": "ground", "jungle": "ground", "cove": "water", "sea": "water"}
LIGHTS = {"morning": .5, "golden": .45, "night": .46}  # the hero stays easy to see
SIZE = {"hero": ((80, 64), {"ground": (40, 61), "water": (40, 46)}), "helper": ((56, 44), {"ground": (28, 41), "water": (28, 29)})}
NEEDS = {"hero": ("idle", "go", "turn", "look", "work", "wait", "call", "cheer", "oops", "sleep"), "helper": ("go", "work")}
MORE = ("care", "greet", "ready", "search", "read", "worry", "watch", "glad", "proud", "celebrate", "fidget", "drink", "sprint", "fetch", "stay", "depart", "turn")
ONCE = ("turn", "call", "cheer", "oops", "greet", "celebrate", "fidget", "care")
TRAVEL = {"go", "sprint", "fetch", "depart"}
WAYS = ("enter_", "leave_", "out_", "into_")
SAME = .1  # less than this is no jump: a breath, a blink
ROOM = (300, 130), (130, 90)  # a canvas for comparing, and where the anchor is on it


class Stop(Exception):
    """Something to put right."""


# ---- the file with the drawings

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Animal:
    def __init__(self, path):
        self.path, self.id = Path(path), Path(path).stem
        m = module(self.path, "animal")
        # the land behind them: their own, or for as long as there is none, a borrowed one
        self.world = self.path.parent / "world.py"
        self.home = str(self.path.with_suffix(".scene")) if self.world.exists() else m.SCENE if hasattr(m, "SCENE") else ""
        for k in ("NAME", "ABOUT", "SCENE", "MOVES", "WORDS"):
            if not hasattr(m, k):
                raise Stop(f"{self.path.name} needs {k}.")
        if m.SCENE not in SCENES:
            raise Stop(f"There is no scene {m.SCENE}. The scenes are: {', '.join(SCENES)}.")
        if m.MOVES not in ("walks", "swims", "flies"):
            raise Stop("MOVES is walks, swims or flies.")
        self.m, self.line = m, "water" if m.MOVES == "swims" else "ground"
        joins.MANNER[self.id] = getattr(m, "MANNER", ({}, 0, 0))
        self.roles = {"hero": m.clips()}
        if hasattr(m, "small_clips"):
            self.roles["helper"] = m.small_clips()
        if "idle" not in self.roles["hero"]:
            raise Stop("clips() needs idle. It is the one clip you cannot do without.")

    def body(self, role):
        frame, anchors = SIZE[role]
        return self.roles[role], frame, anchors[self.line]


A: Animal


def load(path):
    global A
    A = Animal(path)


# ---- drawing, and the ways between the clips. The same rules as for the seven

def placed(c, im, anchor):
    return np.array(joins.on(Image.fromarray(im) if isinstance(im, np.ndarray) else im, ROOM[0], ROOM[1], c.get("anchor", anchor)))


def differ(a, b):
    return joins.differ(a, b, ROOM[1][1] if A.line == "water" else None)


def draw(job):
    role, name, i = job
    c = A.roles[role][name]
    try:
        return np.array(c["draw"](i, c["n"]))
    except Exception as e:
        import traceback
        at = [f for f in traceback.extract_tb(e.__traceback__) if Path(f.filename) == A.path]
        raise Stop(f"{role} {name}, picture {i}{f', line {at[-1].lineno}' if at else ''}: {type(e).__name__}: {e}") from None


def rest_of(clips, pose):
    """The clip and picture that show how the body is held when nothing happens in this pose."""
    if pose != "stand" and f"enter_{pose}" in clips:
        return f"enter_{pose}", -1
    base = "idle" if "idle" in clips else "stay" if "stay" in clips else "work"
    if pose == "stand" and clips[base].get("pose", "stand") != "stand":
        return next(((n, 0) for n in clips if n.startswith("enter_")), (base, 0))
    return base, 0


def way(job):
    """The pictures between a rest and one end of a clip: (name, pictures, facts, what is wrong)."""
    role, name, end = job
    clips, _, anchor = A.body(role)
    c = clips[name]
    key, n = "into" if end == 0 else "out", c["n"]
    own = c.get(key)
    rest_name, k = rest_of(clips, c.get("pose", "stand"))
    rc = clips[rest_name]
    rest = rc["draw"](k % rc["n"], rc["n"])
    edge = c["draw"](0 if end == 0 else n - 1, n)
    if name in TRAVEL:  # they start and stop where the legs are together
        edge = min((c["draw"](i, n) for i in range(n)), key=lambda f: differ(placed(c, f, anchor), placed(rc, rest, anchor)))
    a, b = placed(rc, rest, anchor), placed(c, edge, anchor)
    gap, label = differ(a, b), f"{key}_{name}"
    if own:
        fs = [own[1](i, own[0]) for i in range(own[0])]
    elif gap < (.2 if name in TRAVEL else SAME):
        return label, None, None, ""
    else:
        p, q = (rest, edge) if end == 0 else (edge, rest)
        fs = joins.between(p, q, max(1, min(6, math.ceil(gap / .11) - 1)), c.get("anchor", anchor)[1], A.id)
        if fs is None:
            return label, None, None, f"{role} {label}: there is a jump of {gap:.2f} between {rest_name} and {name}, and no way between them can be drawn. Draw both with the same @tracked function, or give {name} its own `{key}`." if gap > .2 else ""
    chain = [placed(c, f, anchor) for f in fs]
    chain = [a, *chain, b] if end == 0 else [b, *chain, a]
    worst = max(differ(p, q) for p, q in zip(chain, chain[1:]))
    facts = {k: c[k] for k in ("pose", "frame", "anchor") if k in c}
    return label, [np.array(f) for f in fs], {**facts, "n": len(fs), "fps": 12, "loop": False}, f"{role} {label}: one step in it is {worst:.2f} wide, more than .30. It looks like a jump. Give {name} its own `{key}` with more pictures." if worst > .3 else ""


def soften(job):
    """A clip that plays once, with a picture more wherever a step in it was too wide."""
    role, name = job
    clips, frame, anchor = A.body(role)
    c = clips[name]
    fs = [c["draw"](i, c["n"]) for i in range(c["n"])]
    r, k = rest_of(clips, "stand")
    rest = clips[r]["draw"](k % clips[r]["n"], clips[r]["n"])
    before = rest if name == "turn" or name.startswith("enter_") else None
    after = mirror(rest) if name == "turn" else rest if name.startswith("leave_") else None
    chain, out = [before, *fs, after], []
    show = lambda f: placed(clips[r] if f is before or f is after else c, f, anchor)  # noqa: E731
    for a, b in zip(chain, chain[1:]):
        if a is not None and b is not None:
            gap, side = differ(show(a), show(b)), getattr(a, "mirrored", False)
            if gap > (.4 if "ease" in c else .27) and side == getattr(b, "mirrored", False):
                more = joins.between(a, b, 1 if "ease" in c else min(3, math.ceil(gap / .2) - 1), c.get("anchor", anchor)[1], A.id, keep="ease" in c) or []
                out += [mirror(f) if side else f for f in more]
        if b is not None and b is not after:
            out.append(b)
    size = c.get("frame", frame)
    return [np.array(f if f.size == tuple(size) else joins.on(f, size, c.get("anchor", anchor), anchor)) for f in out]


def outs(c, name, fs, rest, anchor):
    """Where a loop can be left."""
    all_ = [placed(c, f, anchor) for f in fs]
    if name in TRAVEL:
        if c.pop("brakes", False):
            return [i for i, f in enumerate(all_) if i == 0 or differ(f, all_[0]) < .12]
        gaps = [differ(f, rest) for f in all_]
        return [i for i, q in enumerate(gaps) if q <= min(gaps) + .035]
    return [i for i, f in enumerate(all_) if i == 0 or differ(f, all_[0]) < SAME]


def perform(pool):
    """All clips of everybody: strips[(role, clip)] is a list of pictures, facts[role][clip] says how they play."""
    jobs = [(r, n, i) for r, cl in A.roles.items() for n, c in cl.items() for i in range(c["n"])]
    pool.map(draw, [j for j in jobs if j[2] == 0], chunksize=1)  # a mistake shows at once
    ways = [(r, n, end) for r, cl in A.roles.items() for n, c in cl.items() for end in (0, 1)
            if (n not in TRAVEL or n == "sprint") and n != "turn" and not n.startswith(WAYS) and "guest" not in c and (end == 0 or not c["loop"] or n in TRAVEL) and f"{('into', 'out')[end]}_{n}" not in cl]
    soft = [(r, n) for r, cl in A.roles.items() for n, c in cl.items() if n == "turn" or n.startswith(("enter_", "leave_")) or "ease" in c]
    done, softer = pool.map_async(way, ways, chunksize=1), pool.map_async(soften, soft, chunksize=1)
    strips = {}
    for (r, n, _), f in zip(jobs, pool.map(draw, jobs, chunksize=2)):
        strips.setdefault((r, n), []).append(f)
    facts = {r: {n: {k: v for k, v in c.items() if k not in ("draw", "into", "out", "ease")} for n, c in cl.items()} for r, cl in A.roles.items()}
    for (r, n), fs in zip(soft, softer.get()):
        strips[(r, n)], facts[r][n]["n"] = fs, len(fs)
    wrong = []
    for (r, _, _), (label, fs, about, said) in zip(ways, done.get()):
        if said:
            wrong.append(said)
        if fs:
            strips[(r, label)], facts[r][label] = fs, about
            if label.startswith("out_") and label[4:] in TRAVEL:
                facts[r][label[4:]]["brakes"] = True
    for r, cl in A.roles.items():
        anchor = A.body(r)[2]
        name, k = rest_of(cl, "stand")
        rest = placed(cl[name], strips[(r, name)][k], anchor)
        for n, c in facts[r].items():
            if not c["loop"]:
                continue
            fs = strips[(r, n)]
            if n in TRAVEL:  # they start with the legs together
                first = min(range(len(fs)), key=lambda i: differ(placed(c, fs[i], anchor), rest))
                fs = strips[(r, n)] = fs[first:] + fs[:first]
            found = outs(c, n, fs, rest, anchor)
            if found != [0]:
                c["outs"] = found
    return strips, facts, wrong


# ---- the checks

def solid(a):
    return a[..., 3] > 0


def idle_of(who):
    """The outline of one of the seven at rest."""
    im, anchor = stage.cel(who, "idle", 0)
    return np.array(joins.on(Image.fromarray(im), ROOM[0], ROOM[1], anchor)), anchor


def check(strips, facts):
    """(what has to be put right, what is worth a look)."""
    must, look, m = [], [], A.m
    for role, needs in NEEDS.items():
        gone = [n for n in needs if (role, n) not in strips]
        if gone:
            must.append(f"{role}: still to draw: {', '.join(gone)}")
    words = {"NAME": (m.NAME, 12), "ABOUT": (m.ABOUT, 60), **{f'WORDS["{k}"]': (m.WORDS.get(k, ""), 24) for k in ("pass", "merged", "compact")}}
    for k, (text, most) in words.items():
        if not text or len(text) > most:
            must.append(f"{k} has {len(text)} letters. It must have 1 to {most}.")
    if m.NAME.lower() in [n.lower() for n in NAMES]:
        must.append(f"{m.NAME} is the name of somebody who comes with Mofu. Take another one.")
    if len(m.WORDS.get("helper", ())) != 2:
        must.append('WORDS["helper"] needs two words: one and many, like ["cub", "cubs"].')
    if SCENES[m.SCENE] != A.line:
        must.append(f"SCENE: somebody who {m.MOVES} cannot live in {m.SCENE}. Take: {', '.join(s for s, on in SCENES.items() if on == A.line)}.")
    if not A.world.exists() and not getattr(m, "BORROWS", False):
        must.append("They have no world of their own yet. Draw it in world.py, beside this file.")
    colours = set()
    for (role, name), fs in strips.items():
        c, (_, frame, anchor) = facts[role][name], A.body(role)
        size, who = tuple(c.get("frame", frame)), f"{role} {name}"
        a = np.array(fs) if len({f.shape for f in fs}) == 1 else None
        if a is None or a.shape[1:3] != size[::-1]:
            must.append(f"{who}: a picture is {fs[0].shape[1]} x {fs[0].shape[0]}. It must be {size[0]} x {size[1]}.")
            continue
        if ((a[..., 3] > 0) & (a[..., 3] < 255)).any():
            must.append(f"{who}: pixels you can half see through. A pixel is there or not.")
        if not solid(a).any((1, 2)).all():
            must.append(f"{who}: an empty picture.")
            continue
        strip = {tuple(p) for p in np.unique(a[solid(a)][:, :3], axis=0).tolist()}
        colours |= strip
        if len(strip) > 48:
            (must if len(strip) > 60 else look).append(f"{who}: {len(strip)} colours. At most 48.")
        s = solid(a)
        cuts = [side for side, on in (("top", s[:, 0].sum(1).max() > 3), ("left", s[:, :, 0].sum(1).max() > 3), ("right", s[:, :, -1].sum(1).max() > 3)) if on]
        if cuts:
            must.append(f"{who}: cut off at the {' and the '.join(cuts)} of the picture. Make the move smaller, or give the clip a wider `frame` and `anchor`.")
        if name.startswith(WAYS):
            continue
        if name in ONCE and c["loop"]:
            must.append(f"{who} plays once: loop=False.")
        room = [placed(c, f, anchor) for f in fs]
        steps = [differ(p, q) for p, q in zip(room, room[1:])]
        if c["loop"] and len(fs) > 2 and differ(room[-1], room[0]) > max(steps) + .06:
            must.append(f"{who}: it jumps from the last picture back to the first ({differ(room[-1], room[0]):.2f}; the widest step inside is {max(steps):.2f}).")
        if steps and max(steps) > .42 and name != "turn":
            look.append(f"{who}: a wide step of {max(steps):.2f} from picture {steps.index(max(steps))} to the next.")
        if len(fs) > 1:
            alive = max((np.array(f) != np.array(fs[0])).any(-1).sum() for f in fs) / max(1, s[0].sum())
            if alive < .04:
                must.append(f"{who}: nearly nothing moves in it.")
        secs = len(fs) / c["fps"]
        if c["loop"] and not .5 <= secs <= 4:
            look.append(f"{who}: a loop of {secs:.1f} seconds. 0.6 to 3.5 is good.")
        if A.m.MOVES == "walks" and "frame" not in c and name in ("idle", "look", "work", "wait", "go", "sleep", "stay"):
            low = [int(np.flatnonzero(f.any(1))[-1]) for f in s]
            if not -1 <= max(low) - anchor[1] <= 2:  # a tail or a cushion may lie a little lower
                must.append(f"{who}: the feet are in row {max(low)}. The ground is row {anchor[1]}.")
        parts, n = ndimage.label(s[0], np.ones((3, 3)))
        dust = sum(int(q) for q in np.bincount(parts.ravel())[1:] if q <= 2)
        if dust > .01 * s[0].sum():
            look.append(f"{who}: {dust} loose pixels.")
        if name == "go" and not c.get("speed"):
            must.append(f"{who} needs a speed: how many pixels it travels in each picture.")
        if name == "go" and A.m.MOVES == "walks" and role == "hero" and c.get("speed"):
            slide = slides(s, anchor[1], c["speed"])
            if slide is not None and abs(slide - c["speed"]) > 1.1:
                look.append(f"{who}: the feet go back {slide:.1f} px in each picture, and speed is {c['speed']}. They slide.")
    if len(colours) > 72:
        look.append(f"{len(colours)} colours in all. 30 to 60 is what the seven have.")
    rest = placed(facts["hero"]["idle"], strips[("hero", "idle")][0], A.body("hero")[2])
    ys = np.flatnonzero(solid(rest).any(1))
    if A.line == "ground" and not 40 <= ys[-1] - ys[0] + 1 <= 62:
        must.append(f"hero idle is {ys[-1] - ys[0] + 1} pixels high. The seven are 46 to 60.")
    for who, name in zip(SEVEN, NAMES):
        like = 1 - joins.differ(rest, idle_of(who)[0])
        if like > .86:
            look.append(f"The outline is {like:.0%} the outline of {name}. Change the shape: ears, tail, build, the way they stand.")
    must += pale(strips)
    return must, look


def slides(s, ground, speed):
    """How far the feet on the ground go back in each picture."""
    found = []
    for a, b in zip(s, np.roll(s, -1, 0)):
        p, q = a[ground - 2:ground + 1], b[ground - 2:ground + 1]
        score = {k: (p[:, k:] & q[:, :q.shape[1] - k]).sum() / max(1, (p[:, k:] | q[:, :q.shape[1] - k]).sum()) for k in range(0, int(speed) + 5)}
        best = max(score, key=score.get)
        if score[best] > .3:
            found.append(best)
    return float(np.median(found)) if found else None


def pale(strips):
    """Can you see them at every hour, in the land where they live?"""
    said, (_, _, anchor) = [], A.body("hero")
    im = strips[("hero", "idle")][0]
    for light in stage.TIMES:
        img = stage.World(A.home, light, 240, 72, 0).back(0)
        a = im.copy()
        if light != "day":
            for c in np.unique(a[solid(a)][:, :3], axis=0):
                a[(im[..., :3] == c).all(-1) & solid(im), :3] = stage.tint(tuple(int(v) for v in c), light, LIGHTS[light])
        x, y = 104 - anchor[0], stage.LINE - anchor[1]
        on = np.zeros(img.shape[:2], bool)
        h = min(a.shape[0], 72 - max(0, y))
        top = max(0, -y)
        on[max(0, y):max(0, y) + h - top, x:x + 80] = solid(a)[top:h]
        out = ndimage.binary_dilation(on, iterations=2) & ~on
        shown = img.copy()
        shown[max(0, y):max(0, y) + h - top, x:x + 80][solid(a)[top:h]] = a[top:h][solid(a)[top:h]][:, :3]
        edge = on & ~ndimage.binary_erosion(on, iterations=2)
        near = np.abs(shown[edge].astype(float).mean(0) - img[out].astype(float).mean(0)).sum()
        if near < 34:
            said.append(f"In the light of {light} they are hard to see in {'their world' if A.world.exists() else A.m.SCENE} ({near:.0f}; 34 is the least). Change the outline or the coat, or make the land behind them another colour.")
    return said


# ---- the world

SEVEN_WORLDS = ("farm", "park", "roofs", "village", "jungle", "cove", "sea")


def look_of(scene, light="day"):
    """How much there is of each colour behind the hero: for comparing two worlds."""
    img = stage.World(str(scene), light, 256, 72, 0).back(0)
    n = np.bincount((img.astype(int) // 43 * (36, 6, 1)).sum(-1).ravel(), minlength=216).astype(float)
    return n / n.sum()


def world(to):
    """Draws world.py into a file. Answers (what has to be put right, what is worth a look)."""
    try:
        m = module(A.world, "world")
        s = land.Scene()
        s.glows = {land.rgb(c) for c in getattr(m, "GLOWS", ())}
        for k in ("NAME", "LINE", "ITEM", "layers", "items", "things"):
            if not hasattr(m, k):
                raise Stop(f"world.py needs {k}.")
        by = {t: m.layers(t) for t in land.TIMES}
        must, look = land_checks(by)
        if must:
            raise Stop("\nPUT RIGHT: ".join(must))
        names = s.layers(lambda t: by[t])
        decor = m.things(s)
        looks = m.items()
        item = s.actor(looks[0], (32, 48), (16, 45), looks[1:])
    except Stop:
        raise
    except Exception as e:
        import traceback
        at = [f for f in traceback.extract_tb(e.__traceback__) if Path(f.filename) == A.world]
        raise Stop(f"world.py{f', line {at[-1].lineno}' if at else ''}: {type(e).__name__}: {e}") from None
    for d in decor:
        for n in (d["pic"], *d.get("mix", ())):
            if n not in s.pics:
                must.append(f"world: there is no picture {n}. s.pic() makes one.")
    if must:
        raise Stop("\nPUT RIGHT: ".join(must))
    s.write(to, id=A.id, name=m.NAME, line=m.LINE, layers=names, decor=decor, item=item, words={"item": m.ITEM}, by=getattr(A.m, "BY", "You and Claude"))
    must += home_checks(m, s, decor, looks)
    size = to.stat().st_size
    if size > 32 * 1024:
        must.append(f"world: the file is {size / 1024:.0f} KB. The seven are 16 to 20, and 32 is the most: the chat has to draw all of it. Use fewer and larger shapes, and fewer single pixels.")
    if m.LINE != A.line:
        must.append(f"world: LINE is {m.LINE}, but somebody who {A.m.MOVES} needs {A.line}.")
    if not any(s.pics[d["pic"]].get("frames", 1) > 1 and d["pic"] != "star" for d in decor):
        look.append("world: nothing lives in it. One small thing should move: leaves, smoke, a bird, water.")
    mine = look_of(to)
    for name in SEVEN_WORLDS:
        same = np.minimum(mine, look_of(name)).sum()
        if same > .6:
            look.append(f"world: {same:.0%} of its colours are those of {name}. Give it a light and a colour of its own.")
    return must, look


def land_checks(by):
    must, look = [], []
    names = ("sky", "far", "near", "field", "front")
    if not 4 <= len(by["day"]) <= 5:
        return [f"world: layers() gives {len(by['day'])} pictures. It must give sky, far, near, field and front (front may be left out)."], look
    for i, im in enumerate(by["day"]):
        n, a = names[i], np.array(im.convert("RGBA"))
        if im.size != (256, 72):
            must.append(f"world, {n}: {im.width} x {im.height}. It must be 256 x 72.")
            continue
        if ((a[..., 3] > 0) & (a[..., 3] < 255)).any():
            must.append(f"world, {n}: pixels you can half see through. A pixel is there or not.")
        for t in land.TIMES[1:]:
            if not (solid(np.array(by[t][i].convert("RGBA"))) == solid(a)).all():
                must.append(f"world, {n}: another shape at {t}. Only the colours may change with the hour.")
        colours = len(np.unique(a[solid(a)][:, :3], axis=0))
        if colours > 40:
            must.append(f"world, {n}: {colours} colours. At most 40, and 12 is plenty.")
        # it repeats: the last column has to lead to the first one like any column to the next
        step = [(a[:, x] != a[:, (x + 1) % 256]).any(-1).sum() for x in range(256)]
        if step[255] > max(np.percentile(step[:255], 99), 6):
            must.append(f"world, {n}: a seam. The right side does not lead to the left side. Use over() for things that cross it, and wave() for lines.")
        if n == "sky" and not solid(a).all():
            must.append("world, sky: it has holes. It must fill the whole picture.")
        if n == "field":
            top = np.argmax(solid(a), 0)
            if not solid(a)[56:].all() or top.max() > 56 or top.min() < 50:
                must.append("world, field: the ground begins between row 52 and row 56 everywhere, and is solid below. Feet stand on row 56.")
        if n == "front" and solid(a)[:62].any():
            must.append("world, front: it is higher than row 62 and hides the feet.")
    return must, look


def home_checks(m, s, decor, looks):
    must = []
    home = [d for d in decor if d["on"] == "home" and "x" in d]
    if not home:
        must.append('world: there is no home. One picture has {"on": "home", "x": 46}: the near side of the place where finished things go.')
    for d in home:
        p = s.pics[d["pic"]]
        if not 38 <= d["x"] <= 54 or not 46 <= p["w"] <= 78 or not 14 <= p["ay"] <= 48:
            must.append(f"world, home: {d['pic']} is {p['w']} wide and {p['ay']} high at x = {d['x']}. It must be about 50 to 74 wide and 16 to 46 high, at x = 46.")
    door = [d for d in decor if d["on"] == "front" and 296 <= d.get("x", 0) <= 314]
    if not any(s.pics[d["pic"]]["w"] >= 56 and s.pics[d["pic"]]["ay"] >= 46 for d in door):
        must.append('world: there is no door. One picture has {"on": "front", "x": 306}, at least 56 wide and 46 high: things come out from behind it.')
    if len(m.ITEM) != 2:
        must.append('world: ITEM needs two words, one and many: ["berry", "berries"].')
    if len(looks) < 3:
        must.append(f"world: items() gives {len(looks)} colours of the thing. Give 3 or 4, so that a row of them is not dull.")
    for n in ("go", "stay", "home"):
        c = looks[0].get(n)
        if not c:
            must.append(f"world, item: there is no clip `{n}`.")
            continue
        fs = [np.array(f.convert("RGBA")) for f in c["frames"]]
        if {f.shape[:2] for f in fs} != {(48, 32)}:
            must.append(f"world, item {n}: a picture is not 32 x 48.")
            continue
        if any({f.size for f in o[n]["frames"]} != {(32, 48)} or len(o[n]["frames"]) != len(fs) or any((solid(np.array(p.convert("RGBA"))) != solid(q)).any() for p, q in zip(o[n]["frames"], fs)) for o in looks[1:]):
            must.append(f"world, item {n}: the other colours have another shape. Only the colours may change.")
        low = max(int(np.flatnonzero(solid(f).any(1))[-1]) for f in fs)
        if m.LINE == "ground" and n != "home" and not 43 <= low <= 46:
            must.append(f"world, item {n}: it stands in row {low}. The ground is row 45.")
        high = np.median([solid(f).any(1).sum() for f in fs])
        if not 9 <= high <= 34:
            must.append(f"world, item {n}: it is {high:.0f} pixels high. 11 to 30 is good.")
        if n == "go" and not c.get("speed"):
            must.append("world, item go: it needs a speed, how many pixels it travels in each picture.")
        if n == "home" and not 4 <= c.get("rise", 0) <= 30:
            must.append("world, item home: it needs `rise`, how many pixels over the ground it comes to rest in the home, about 9 to 15, and the pictures show it that much higher.")
    return must


def spread(step, x0, x1):
    """Where the plugin puts things that repeat in the land outside the stage."""
    for k in range(math.ceil(x0 / step), math.ceil(x1 / step)):
        x = k * step + k * k * 13 % 23
        if x < -12 or x > 268:
            yield abs(k), x


def world_sheet(scene, made, to):
    """The world in its four lights, as wide as a chat, with somebody in it, things in a row, and things at home."""
    k, w, x0 = 3, 460, 90
    sheet = Image.new("RGB", (w * k, 72 * k * 4))
    for row, light in enumerate(stage.TIMES):
        v = stage.World(str(scene), light, w, 72, 0, x0=x0)
        img = v.back(0, home=False)
        info = v.p.info
        for d in info["decor"]:
            if "every" in d and (not d.get("times") or light in d["times"]):
                mix, (low, times, most) = d.get("mix", [d["pic"]]), d.get("rise", (0, 0, 1))
                for n, x in spread(d["every"], -x0, w - x0):
                    a, p = v.pic(mix[n % len(mix)])
                    stage.put(img, a[:, :p["w"]], x0 + x, low + n * times % most if "rise" in d else stage.LINE - p["ay"])
        paper = [None, *range(len(info["item"].get("looks", ())))]
        for n, x in enumerate((30, 41, 52)):
            stage.act(img, *stage.cel(str(scene), "home", 9, light, role="item", look=paper[n % len(paper)]), x0 + x, stage.LINE)
        v.decor(img, "home", 0, 0, ())
        if made and made.exists():
            stage.act(img, *stage.cel(str(made), "idle", 0, light), x0 + 104, stage.LINE)
            stage.act(img, *stage.cel(str(made), "go", 0, light, role="helper"), x0 + 160, stage.LINE)
        for n in range(4):
            stage.act(img, *stage.cel(str(scene), "stay", 0, light, role="item", look=paper[n % len(paper)]), x0 + 252 - 19 * n, stage.LINE)
        v.front(img, 0, low=0)
        sheet.paste(big(img, k), (0, row * 72 * k))
    sheet.save(to)


# ---- what is not drawn yet

def fill(strips, facts):
    """Until a clip is drawn, they only stand there; a small copy plays the helper. Answers what was missing."""
    gone = []
    (w, h), anchor = SIZE["hero"][0], A.body("hero")[2]
    for n in NEEDS["hero"]:
        if ("hero", n) not in strips:
            gone.append(n)
            once = n in ONCE
            strips[("hero", n)] = strips[("hero", "idle")][:1] if once else strips[("hero", "idle")]
            facts["hero"][n] = {"n": 1, "fps": 2, "loop": False} if once else {**facts["hero"]["idle"], **({"speed": 2.25} if n == "go" else {})}
    if any(("helper", n) not in strips for n in NEEDS["helper"]):
        gone.append("the helper")
        (sw, sh), small = SIZE["helper"][0], SIZE["helper"][1][A.line]
        im = Image.new("RGBA", (sw, sh))
        im.paste(Image.fromarray(strips[("hero", "idle")][0]).resize((w // 2, h // 2), 0), (small[0] - anchor[0] // 2, small[1] - anchor[1] // 2))
        facts.setdefault("helper", {})
        for n in NEEDS["helper"]:
            if ("helper", n) not in strips:
                strips[("helper", n)], facts["helper"][n] = [np.array(im)], {"n": 1, "fps": 12, "loop": True, **({"speed": 2.25} if n == "go" else {})}
    return gone


# ---- the files

def letters(im):
    """A face as rows of letters, one for each colour."""
    im = im.convert("RGBA")
    im = im.crop(im.getbbox())
    a, colours, rows = np.array(im), [], []
    for line in a:
        row = ""
        for r, g, b, on in line.tolist():
            c = r << 16 | g << 8 | b
            if on and c not in colours:
                colours.append(c)
            row += chr(65 + colours.index(c)) if on else "."
        rows.append(row)
    return {"w": im.width, "h": im.height, "colours": colours, "rows": rows}


def faces():
    must, out = [], {}
    if not hasattr(A.m, "faces"):
        return ["There is no faces(). The tile to pick from needs `neutral` and `happy`."], out
    for n, im in A.m.faces().items():
        f = letters(im)
        if f["w"] > 40 or f["h"] > 36:
            must.append(f"face {n} is {f['w']} x {f['h']}. The most is 40 x 36: crop to the head.")
        elif len(f["colours"]) > 57:
            must.append(f"face {n} has {len(f['colours'])} colours. The most is 57.")
        else:
            out[n] = f
    must += [f"There is no face `{n}`. The tile to pick from needs it." for n in ("neutral", "happy") if n not in A.m.faces()]
    return must, out


def write(strips, facts, heads, draft):
    pack, col = Pack("character"), Colours(LIGHTS)
    keep = {tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in getattr(A.m, "GLOWS", ())}
    want = lambda time, c: c if c in keep else stage.tint(c, time, LIGHTS[time])  # noqa: E731

    def actor(role):
        frame, anchors = SIZE[role]
        clips = {}
        for (r, n), fs in strips.items():
            if r == role:
                c = facts[role][n]
                clips[n] = {**pack.add(col.fit(Image.fromarray(np.concatenate(fs, 1)), want)), "frames": len(fs), "fps": c["fps"], "loop": c["loop"],
                            **{k: c[k] for k in ("speed", "pose", "frame", "anchor", "outs", "guest") if c.get(k)}}
        return {"frame": list(frame), "anchor": list(anchors[A.line]), "clips": clips}
    hero, helper = actor("hero"), actor("helper")
    if getattr(A.m, "HELPER_AT", None):
        helper["at"] = A.m.HELPER_AT
    made = A.path.with_suffix(".char")
    try:
        pack.write(made, {"id": A.id, "name": A.m.NAME, "about": A.m.ABOUT, "by": getattr(A.m, "BY", "You and Claude"), "licence": "MIT", "moves": A.m.MOVES, "scene": A.id if A.world.exists() else A.m.SCENE, "near": A.m.SCENE,
                          "words": A.m.WORDS, **({"draft": True} if draft else {}), **({"habits": A.m.HABITS} if hasattr(A.m, "HABITS") else {}), "colours": col.table(), "hero": hero, "helper": helper, "faces": heads})
    except AssertionError as e:
        raise Stop(f"The file does not fit: {e}. Use fewer pictures or fewer colours.") from None
    return made


# ---- pictures to look at

def label(img, text, x, y, colour=(60, 52, 64)):
    ImageDraw.Draw(img).text((x, y), text, fill=colour)


def big(im, k):
    im = im if isinstance(im, Image.Image) else Image.fromarray(im)
    return im.resize((im.width * k, im.height * k), 0)


def design_sheet(made, to):
    """The one picture to judge: at home by day and by night, the outline alone, and between two of the seven."""
    who, k = str(made), 4
    sheet = Image.new("RGB", (240 * k, 72 * k * 3 + 96), (250, 246, 238))
    for row, light in enumerate(("day", "night")):
        w = stage.World(A.home, light, 240, 72, 0)
        img = w.back(0)
        stage.act(img, *stage.cel(who, "idle", 0, light), 100, stage.LINE)
        stage.act(img, *stage.cel(who, "go", 0, light, role="helper"), 150, stage.LINE)
        w.front(img, 0, low=0)
        sheet.paste(big(img, k), (0, row * 72 * k))
    img = np.full((72, 240, 3), (226, 234, 240), np.uint8)
    for other, x in (("collie", 36), (who, 112), ("cat", 190)):
        im, anchor = stage.cel(other, "idle", 0)
        stage.act(img, im, anchor, x, stage.LINE + 4 if anchor[1] > 50 else stage.LINE - 10)
    sheet.paste(big(img, k), (0, 144 * k))
    im, _ = stage.cel(who, "idle", 0)
    shape = np.where(solid(im)[..., None], np.uint8(40), np.uint8(250)).repeat(3, -1)
    y = 216 * k + 14
    label(sheet, "the outline alone, and at 16 pixels:", 10, y)
    sheet.paste(Image.fromarray(shape), (230, y))
    sheet.paste(Image.fromarray(shape).resize((20, 16), Image.BOX), (330, y + 40))
    label(sheet, "above: between Moss and Miso, for the size and the style", 400, y)
    sheet.save(to)


def clip_sheet(strips, facts, to, only=None):
    """Every clip in a row, up to twelve pictures of it."""
    rows = [(k, fs) for k, fs in strips.items() if (not only or k[1] in only) and (only or not k[1].startswith(WAYS))]
    k = 3 if only else 2
    wide = max(min(12, len(fs)) * fs[0].shape[1] for _, fs in rows) * k + 10
    img = Image.new("RGB", (min(wide, 4000), sum(fs[0].shape[0] * k + 18 for _, fs in rows)), (214, 224, 232))
    y = 0
    for (role, name), fs in rows:
        pick = [fs[i] for i in sorted({round(j * (len(fs) - 1) / max(1, min(12, len(fs)) - 1)) for j in range(min(12, len(fs)))})]
        label(img, f"{role} {name}: {len(fs)} pictures at {facts[role][name]['fps']} a second{', shown: ' + str(len(pick)) if len(pick) < len(fs) else ''}", 6, y + 3)
        for i, f in enumerate(pick):
            b = big(f, k)
            img.paste(b, (i * f.shape[1] * k, y + 18), b)
        y += fs[0].shape[0] * k + 18
    img.save(to)


def film(made, to):
    """For the side bar: at home, 320 x 164. They stand, say hello, and do the one thing only they do."""
    who, frames = str(made), []
    w = stage.World(A.home, "day", 160, 82, 10, x0=-24)
    steps = [("idle", 2.0), "into_greet", "greet", "out_greet", ("idle", 1.0), "into_wait", ("wait", 3.0), ("idle", .1)]
    clips = stage.pack(who).info["hero"]["clips"]
    long = sum((s[1] if isinstance(s, tuple) else stage.clip_len(who, s)) for s in steps if (s[0] if isinstance(s, tuple) else s) in clips)
    for i in range(round(long * 12)):
        t = i / 12
        img = w.back(t)
        stage.act(img, *stage.cel(who, *stage.play(who, t, *steps)), 80, stage.LINE + 10)
        w.front(img, t, low=10)
        frames.append(big(img, 2))
    colours = np.unique(np.concatenate([np.unique(np.array(f.resize((160, 82), 0)).reshape(-1, 3), axis=0) for f in frames]), axis=0)
    if len(colours) <= 256:
        table = Image.new("P", (1, 1))
        table.putpalette(colours.astype(np.uint8).tobytes().ljust(768, b"\0"))
        frames = [f.quantize(palette=table, dither=Image.Dither.NONE) for f in frames]
    frames[0].save(to, save_all=True, append_images=frames[1:], duration=[80, 80, 90] * (len(frames) // 3) + [80] * (len(frames) % 3), loop=0, optimize=False)


# ---- on the stage

def settings(**change):
    now = {}
    try:
        now = json.loads(SETTINGS.read_text())
    except (OSError, json.JSONDecodeError):
        pass
    HOME.mkdir(parents=True, exist_ok=True)
    half = SETTINGS.with_suffix(f".{os.getpid()}")
    half.write_text(json.dumps({**now, **change}, indent=2) + "\n")
    half.replace(SETTINGS)
    return now


def install(made):
    """The plugin and the side bar look into this folder. By a second file and a rename, so nobody reads half of it."""
    OWN.mkdir(parents=True, exist_ok=True)
    own = [made.with_suffix(".scene")] if A.world.exists() else []
    for f in (*own, made.with_suffix(".gif"), made):
        half = OWN / f"{f.name}.new"
        half.write_bytes(f.read_bytes())
        half.replace(OWN / f.name)
    before = settings(character=A.id, isHidden=False).get("character")
    if before and before != A.id:
        (A.path.parent / "before.txt").write_text(before)


def new(who):
    home = DRAWINGS / who
    if (home / f"{who}.py").exists():
        raise Stop(f"{home}/{who}.py is there already. Change that file, and build it again.")
    home.mkdir(parents=True, exist_ok=True)
    print(f"Write {home}/{who}.py. {KIT}/GUIDE.md says what goes into it, and {KIT}/example/miso.py is a whole one.")


def drop(who):
    for f in (OWN / f"{who}.char", OWN / f"{who}.gif", OWN / f"{who}.scene"):
        f.unlink(missing_ok=True)
    kept = DRAWINGS / who / "before.txt"
    settings(character=kept.read_text() if kept.exists() else "collie")
    print(f"{who} is off the stage. The drawings are still in {DRAWINGS / who}.")


def only_world(home, stay):
    scene, made = home / f"{A.id}.scene", home / f"{A.id}.char"
    if not A.world.exists():
        raise Stop(f"There is no {A.world}.")
    must, look = world(scene)
    stage.pack.cache_clear()
    world_sheet(scene, made, home / "world.png")
    print(f"Look at {home / 'world.png'}")
    for s in look:
        print("worth a look:", s)
    for s in must:
        print("PUT RIGHT:", s)
    if made.exists() and not stay:
        # the same drawings, and from now on at home
        p = stage.pack(str(made))
        if p.info["scene"] != A.id:
            pack = Pack("character")
            pack.blob = p.blob[:-4]
            pack.write(made, {**p.info, "scene": A.id})
            stage.pack.cache_clear()
        film(made, made.with_suffix(".gif"))
        install(made)
        print("It is on the stage above the prompt.")
    return not must


def build(who, only, stay=False):
    path = Path(who) if who.endswith(".py") else DRAWINGS / who / f"{who}.py"
    if not path.exists():
        raise Stop(f"There is no {path}. Start with: draw.py new {who}")
    load(path)
    home = path.parent
    if only == ["world"]:
        return only_world(home, stay)
    if only:
        for r in list(A.roles):
            A.roles[r] = {n: c for n, c in A.roles[r].items() if n in only}
        if not any(A.roles.values()):
            raise Stop(f"There is no clip {', '.join(only)}.")
        strips = {(r, n): [draw((r, n, i)) for i in range(c["n"])] for r, cl in A.roles.items() for n, c in cl.items()}
        clip_sheet(strips, {r: dict(cl) for r, cl in A.roles.items()}, home / "look.png", only)
        print(f"Look at {home / 'look.png'}")
        return True
    first = world(path.with_suffix(".scene")) if A.world.exists() else ([], [])
    with Pool(initializer=load, initargs=(path,)) as pool:
        strips, facts, wrong = perform(pool)
    must, look = check(strips, facts)
    must, look = must + first[0], look + first[1]
    bad, heads = faces()
    must += bad + wrong
    drawn = dict(strips)
    gone = fill(strips, facts)
    made = write(strips, facts, heads, bool(must))
    design_sheet(made, home / "design.png")
    if A.world.exists():
        world_sheet(made.with_suffix(".scene"), made, home / "world.png")
    clip_sheet(drawn, facts, home / "clips.png")
    film(made, made.with_suffix(".gif"))
    if not stay:
        install(made)
    print(f"Look at {home / 'design.png'} and {home / 'clips.png'}")
    for s in look:
        print("worth a look:", s)
    for s in must:
        print("PUT RIGHT:", s)
    if gone:
        print(f"Not drawn yet, so they only stand there: {', '.join(gone)}")
    print(f"{A.m.NAME} is {'a draft' if must else 'finished'}{'' if stay else ', and on the stage above the prompt'}.")
    return not must


def main(args):
    what, who, only = (args + ["", ""])[0], (args + ["", ""])[1], [a for a in args[2:] if not a.startswith("--")]
    ok = re.fullmatch(r"[a-z0-9-]{1,40}", who)
    if what not in ("new", "build", "drop") or not (ok or what == "build" and who.endswith(".py")):
        sys.exit(__doc__)
    if who in SEVEN:
        sys.exit(f"{who} comes with Mofu. Take another name for the file.")
    try:
        if what == "build":
            sys.exit(0 if build(who, only, "--stay" in args) else 1)
        {"new": new, "drop": drop}[what](who)
    except Stop as e:
        sys.exit(f"PUT RIGHT: {e}")


if __name__ == "__main__":
    main(sys.argv[1:])
