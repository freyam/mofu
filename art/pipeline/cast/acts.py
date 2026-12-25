"""Draws every clip of every character, and the ways between them (docs/characters.md, section 5).

Run: uv run python pipeline/cast/acts.py [name ...]    into build/cast; then pipeline/export/pack_cast.py

A clip may bring its own way in and out (`into`, `out`: how many frames, and how to draw them). Where it does not,
the way is drawn from the two poses. What cannot be joined is printed: nothing may jump.
"""
from __future__ import annotations

import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

from acts_bird import bird_clips
from acts_bird import small_clips as small_bird_clips
from acts_cat import cat_clips, kitten_clips
from acts_dolphin import dolphin_clips
from acts_dolphin import small_clips as small_dolphin_clips
from acts_golden import golden_clips, pup_clips
from acts_otter import otter_clips
from acts_otter import small_clips as small_otter_clips
from acts_samoyed import samoyed_clips
from acts_samoyed import small_clips as small_samoyed_clips
from joins import between, on
from joins import differ as apart
from motion import mirror

BUILD = Path(__file__).resolve().parents[2] / "build" / "cast"
WALKER, SWIMMER = ((80, 64), (40, 61)), ((80, 64), (40, 46))
SMALL, SMALL_SWIMMER = ((56, 44), (28, 41)), ((56, 44), (28, 29))
ALL = {"golden": (golden_clips, *WALKER), "pup": (pup_clips, *SMALL), "cat": (cat_clips, *WALKER), "kitten": (kitten_clips, *SMALL),
       "samoyed": (samoyed_clips, *WALKER), "samoyed_pup": (small_samoyed_clips, *SMALL),
       # swimmers: the anchor is where the water is
       "otter": (otter_clips, *SWIMMER), "otter_pup": (small_otter_clips, *SMALL_SWIMMER), "dolphin": (dolphin_clips, *SWIMMER), "calf": (small_dolphin_clips, *SMALL_SWIMMER),
       "bird": (bird_clips, *WALKER), "chick": (small_bird_clips, *SMALL)}
TRAVEL = {"go", "sprint", "fetch", "depart"}
SAME = .1  # less than this is no jump: a breath, a blink
ROOM = (300, 130), (130, 90)  # a canvas for comparing, and where the anchor is on it


def differ(a, b, who=None):
    return apart(a, b, ROOM[1][1] if who and ALL[who][2][1] in (SWIMMER[1][1], SMALL_SWIMMER[1][1]) else None)


def draw(job):
    who, name, i = job
    c = ALL[who][0]()[name]
    im = c["draw"](i, c["n"])
    pose = getattr(im, "pose", None)
    return np.array(im), pose is not None


def placed(who, c, im):
    _, frame, anchor = ALL[who]
    return np.array(on(Image.fromarray(im) if isinstance(im, np.ndarray) else im, ROOM[0], ROOM[1], c.get("anchor", anchor)))


def rest_of(who, clips, pose):
    """The clip and frame that show how the body is held when nothing happens in this pose."""
    if pose == "stand":
        if clips.get("idle", clips.get("stay", {})).get("pose", "stand") == "stand":
            return ("idle" if "idle" in clips else "stay"), 0
        return next((n, 0) for n in clips if n.startswith("enter_"))
    return f"enter_{pose}", -1


def way(job):
    """The pictures between a rest and one end of a clip. Answers (name, frames, info, what is wrong)."""
    who, name, end = job
    clips, frame, anchor = ALL[who][0](), *ALL[who][1:]
    c = clips[name]
    key = "into" if end == 0 else "out"
    n = c["n"]
    own = c.get(key)
    rest_name, k = rest_of(who, clips, c.get("pose", "stand"))
    rc = clips[rest_name]
    rest = rc["draw"](k % rc["n"], rc["n"])
    edge = c["draw"](0 if end == 0 else n - 1, n)
    if name in TRAVEL:  # he starts and stops where his legs are together
        edge = min((c["draw"](i, n) for i in range(n)), key=lambda f: differ(placed(who, c, f), placed(who, rc, rest), who))
    gap = differ(placed(who, rc, rest), placed(who, c, edge), who)
    label = f"{key}_{name}"
    if own:
        fs = [own[1](i, own[0]) for i in range(own[0])]
    elif gap < (.2 if name in TRAVEL else SAME):
        return label, None, None, ""
    else:
        a, b = (rest, edge) if end == 0 else (edge, rest)
        count = max(1, min(6, int(np.ceil(gap / .11)) - 1))
        fs = between(a, b, count, c.get("anchor", anchor)[1], who)
        if fs is None:
            return label, None, None, f"{who}.{label}: {gap:.2f}, and it cannot be drawn" if gap > .2 else ""
    chain = [placed(who, c, f) for f in fs]
    chain = [placed(who, rc, rest), *chain, placed(who, c, edge)] if end == 0 else [placed(who, c, edge), *chain, placed(who, rc, rest)]
    worst = max(differ(p, q, who) for p, q in zip(chain, chain[1:]))
    info = {k: c[k] for k in ("pose", "frame", "anchor") if k in c}
    return label, [np.array(f) for f in fs], {**info, "n": len(fs), "fps": 12, "loop": False}, f"{who}.{label}: step {worst:.2f}" if worst > .3 else ""


def soften(job):
    """A clip that plays once, with a picture more wherever a step in it was too wide."""
    who, name = job
    clips, _, anchor = ALL[who][0](), *ALL[who][1:]
    c = clips[name]
    fs = [c["draw"](i, c["n"]) for i in range(c["n"])]
    r, k = rest_of(who, clips, "stand")
    rest = clips[r]["draw"](k % clips[r]["n"], clips[r]["n"])
    before = rest if name == "turn" or name.startswith("enter_") else None
    after = mirror(rest) if name == "turn" else rest if name.startswith("leave_") else None
    chain, out = [before, *fs, after], []
    show = lambda f: placed(who, clips[r] if f is before or f is after else c, f)  # noqa: E731
    for a, b in zip(chain, chain[1:]):
        if a is not None and b is not None:
            gap = differ(show(a), show(b), who)
            side = getattr(a, "mirrored", False)
            if gap > (.4 if "ease" in c else .27) and side == getattr(b, "mirrored", False):
                more = between(a, b, 1 if "ease" in c else min(3, int(np.ceil(gap / .2)) - 1), c.get("anchor", anchor)[1], who, keep="ease" in c) or []
                out += [mirror(f) if side else f for f in more]
        if b is not None and b is not after:
            out.append(b)
    size = c.get("frame", ALL[who][1])
    return [np.array(f if f.size == tuple(size) else on(f, size, c.get("anchor", anchor), anchor)) for f in out]


def outs(who, c, name, fs, rest):
    """Where a loop can be left."""
    all_ = [placed(who, c, f) for f in fs]
    if name in TRAVEL:
        if c.pop("brakes", False):
            return [i for i, f in enumerate(all_) if i == 0 or differ(f, all_[0], who) < .12]
        gaps = [differ(f, rest, who) for f in all_]
        best = min(gaps)
        return [i for i, q in enumerate(gaps) if q <= best + .035]
    return [i for i, f in enumerate(all_) if i == 0 or differ(f, all_[0], who) < SAME]


def main(only):
    BUILD.mkdir(parents=True, exist_ok=True)
    who_ = [w for w in ALL if not only or w in only]
    clips = {w: ALL[w][0]() for w in who_}
    jobs = [(w, name, i) for w in who_ for name, c in clips[w].items() for i in range(c["n"])]
    ways = [(w, name, end) for w in who_ for name, c in clips[w].items() for end in (0, 1)
            if (name not in TRAVEL or name == "sprint") and name != "turn" and not name.startswith(("enter_", "leave_", "out_", "into_")) and "guest" not in c and (end == 0 or not c["loop"] or name in TRAVEL) and f"{('into', 'out')[end]}_{name}" not in clips[w]]
    soft = [(w, name) for w in who_ for name, c in clips[w].items() if name == "turn" or name.startswith(("enter_", "leave_")) or "ease" in c]
    with Pool() as pool:
        pool.map(draw, [j for j in jobs if j[2] == 0], chunksize=1)  # a mistake shows at once
        done = pool.map_async(way, ways, chunksize=1)
        softer = pool.map_async(soften, soft, chunksize=1)
        drawn = pool.map(draw, jobs, chunksize=2)
        softer = softer.get()
        done = done.get()
    strips = {}
    for (w, name, _), (f, _) in zip(jobs, drawn):
        strips.setdefault((w, name), []).append(f)
    info = {w: {"frame": ALL[w][1], "anchor": ALL[w][2], "clips": {n: {k: v for k, v in c.items() if k not in ("draw", "into", "out", "ease")} for n, c in clips[w].items()}} for w in who_}
    for (w, name), fs in zip(soft, softer):
        strips[(w, name)] = fs
        info[w]["clips"][name]["n"] = len(fs)
    said = []
    for (w, _, _), (label, fs, about, wrong) in zip(ways, done):
        said.append(wrong)
        if fs:
            strips[(w, label)] = fs
            info[w]["clips"][label] = about
            if label.startswith("out_") and label[4:] in TRAVEL:
                info[w]["clips"][label[4:]]["brakes"] = True
    for w in who_:
        name, k = rest_of(w, clips[w], "stand")
        rest = placed(w, clips[w][name], strips[(w, name)][k])
        for n, c in info[w]["clips"].items():
            if not c["loop"]:
                continue
            fs = strips[(w, n)]
            if n in TRAVEL:  # he starts with his legs together
                first = min(range(len(fs)), key=lambda i: differ(placed(w, c, fs[i]), rest, w))
                fs = strips[(w, n)] = fs[first:] + fs[:first]
            found = outs(w, c, n, fs, rest)
            if found != [0]:
                c["outs"] = found
    for (w, name), fs in strips.items():
        Image.fromarray(np.concatenate(fs, 1)).save(BUILD / f"{w}.{name}.png")
    old = json.loads((BUILD / "clips.json").read_text()) if (BUILD / "clips.json").exists() else {}
    (BUILD / "clips.json").write_text(json.dumps({**old, **info}, indent=1))
    print(len(drawn), "frames,", sum(len(f) for _, f, _, _ in done if f), "between them")
    for line in filter(None, said):
        print("  ", line)


if __name__ == "__main__":
    main(set(sys.argv[1:]))
