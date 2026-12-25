"""Moss and the farm as files: collie.char and farm.scene, from the asset pack.

Run: uv run python pipeline/export/pack_day_one.py    (the golden and the cat: pack_cast.py)
"""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

from PIL import Image

from packfile import Colours, Pack

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cast"))
import acts_moss as am  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "export" / "gysa-assets"
OUT = ROOT.parent / "plugin" / "packs"
load = lambda f: Image.open(P / f).convert("RGBA")  # noqa: E731
CLIPS = {c: json.loads((P / "sprites" / c / "clips.json").read_text()) for c in ("moss", "pup", "sheep")}

# system name: (clip of the asset pack, how the body is held)
HERO = {
    "idle": "idle", "go": "trot", "turn": "turn", "look": ("the_eye", "crouch"), "work": "dig", "wait": ("sit_wait", "sit"), "call": "bark",
    "cheer": "happy_hop", "oops": "shake", "sleep": ("sleep", "lie"), "greet": "jump", "ready": "play_bow", "search": "sniff",
    "read": ("stalk", "crouch"), "worry": "tilt", "watch": ("sit", "sit"), "glad": "wag", "proud": "wag_fast", "celebrate": "spin", "fidget": "blep",
    "drink": "drink", "sprint": "gallop", "fetch": "carry", "enter_sit": "sit_down", "leave_sit": "stand_up", "enter_crouch": "crouch_down",
    "enter_lie": ("lie_down", "nap"), "leave_lie": "wake_up",
}
FACES = ["neutral", "stare", "alert", "tilt", "happy", "bark", "asleep", "squint", "blep"]
RIM = {"idle", "go"}  # with a light edge for dark themes


def pairs(a, b, into):
    for p, q in zip(a.getdata(), b.getdata()):
        if p[3]:
            assert into.setdefault(p[:3], q[:3]) == q[:3], (p, q)


def night_of(char):
    m = {}
    for c in CLIPS[char].values():
        if c.get("file_night"):
            pairs(load(c["file"]), load(c["file_night"]), m)
    return m


def strip(char, name, drop=()):
    c = CLIPS[char][name]
    im, (w, h) = load(c["file"]), (c["frame"]["w"], c["frame"]["h"])
    keep = [i for i in range(c["frames"]) if i not in drop]
    out = Image.new("RGBA", (w * len(keep), h))
    for n, i in enumerate(keep):
        out.paste(im.crop((i * w, 0, (i + 1) * w, h)), (n * w, 0))
    return out, c


def join(*ims):
    out = Image.new("RGBA", (sum(i.width for i in ims), ims[0].height))
    x = 0
    for i in ims:
        out.paste(i, (x, 0))
        x += i.width
    return out


def clip(pack, im, w, fps, loop, speed=0, pose=None, **more):
    d = {**pack.add(im), "frames": im.width // w, "fps": fps, "loop": loop}
    if speed:
        d["speed"] = abs(speed)
    if pose and pose != "stand":
        d["pose"] = pose
    return {**d, **more}


def actor(char, clips):
    f = next(iter(CLIPS[char].values()))
    return {"frame": [f["frame"]["w"], f["frame"]["h"]], "anchor": [f["anchor"]["x"], f["anchor"]["y"]], "clips": clips}


def portrait(clip, frame=0):
    """His head and scarf from the drawing itself, for the row of faces to pick from."""
    im, _ = strip("moss", clip)
    im = im.crop((frame * 80 + 33, 6, frame * 80 + 70, 43))
    return face(im.crop(im.getbbox()))


def face(im):
    px, colours, rows = im.load(), [], []
    for y in range(im.height):
        row = ""
        for x in range(im.width):
            r, g, b, a = px[x, y]
            c = r << 16 | g << 8 | b
            if a and c not in colours:
                colours.append(c)
            row += chr(65 + colours.index(c)) if a else "."
        rows.append(row)
    return {"w": im.width, "h": im.height, "colours": colours, "rows": rows}


def collie():
    pack, col = Pack("character"), Colours(["morning", "golden", "night", "dark"])
    night = {"moss": night_of("moss"), "pup": night_of("pup")}
    world = json.loads((P / "backgrounds" / "world.json").read_text())

    def light(char, rim=None):
        return lambda n, c: rim.get(c, c) if n == "dark" and rim else night[char].get(c, c) if n == "night" else c

    def fitted(char, name, rim=False):
        im, c = strip(char, name, (3, 4) if name == "turn" else ())  # no full front face
        if not rim:
            return col.fit(im, light(char)), c
        # the pixels that get the rim are a colour of their own
        dark, px, out = load(c["file_dark"]).load(), im.load(), im.copy()
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y][3] and dark[x, y][:3] != px[x, y][:3]:
                    r, g, b = px[x, y][:3]
                    key = (r + 1, g, b)
                    edge[key] = dark[x, y][:3]
                    night[char][key] = night[char].get((r, g, b), (r, g, b))
                    out.putpixel((x, y), key + (255,))
        return col.fit(out, light(char, edge)), c

    edge, hero = {}, {}
    for name, src in HERO.items():
        if name == "enter_lie":
            a, c = fitted("moss", src[0])
            b, _ = fitted("moss", src[1])
            hero[name] = clip(pack, join(a, b), 80, c["fps"], False)
            continue
        src, pose = src if isinstance(src, tuple) else (src, None)
        im, c = fitted("moss", src, name in RIM)
        more = {"with": [{"pic": "hole", "dx": 28}, {"pic": "mound", "dx": -28}]} if name == "work" else {}
        hero[name] = clip(pack, im, 80, c["fps"], c["loop"], c["speed_px_per_frame"] if c["loop"] else 0, pose, **more)
    # what lies between his clips, and what he did not have
    new = lambda frames, w, loop=False, **more: clip(pack, col.fit(am.join(frames), light("moss")), w, 12, loop, 0, more.pop("pose", None), **more)  # noqa: E731
    sources = {n: (v if isinstance(v, tuple) else (v, "stand")) for n, v in HERO.items() if n not in ("enter_lie", "leave_lie")}
    extra, said = am.ways({n: (src, pose, hero[n]["loop"]) for n, (src, pose) in sources.items()})
    for name, (frames, more) in extra.items():
        hero[name] = new(frames, 80, **more)
    print("\n".join("  " + x for x in said) or "  Moss: nothing jumps")
    hero["celebrate"] = new(am.spin(), 80)
    hero["greet"], hero["cheer"] = new(am.smooth("jump", high=7), 80), new(am.smooth("happy_hop"), 80)
    hero["out_fetch"] = new(am.stick_home(), 150, frame=[150, 64])
    hero["care"] = new(am.example(), 170, frame=[170, 64], guest=[65, 66])
    hero["leave_crouch"] = new([am.moss(p) for p in reversed(am.cm.crouch_down()["frames"][:-1])], 80)
    stand = am.moss(am.REST["stand"]())
    for name, c in hero.items():
        if c["loop"]:
            frames = [am.moss(p) for p in am.cm.CLIPS[sources[name][0]]()["frames"]]
            found = am.outs(frames, (40, 61), stand if name in ("go", "sprint", "fetch") else None)
            if found != [0]:
                c["outs"] = found
    helper = {}
    for name, src in (("go", "trot"), ("work", "herd"), ("stay", "idle")):
        im, c = fitted("pup", src)
        helper[name] = clip(pack, im, 56, c["fps"], c["loop"], c["speed_px_per_frame"])
        found = am.outs([am.pup(p) for p in am.cp.CLIPS[src]()["frames"]], (28, 41), am.pup(am.cp.idle()["frames"][0]) if name == "go" else None)
        if found != [0]:
            helper[name]["outs"] = found
    helper["turn"] = clip(pack, col.fit(am.join([am.pup_turn(i) for i in range(6)]), light("pup")), 56, 12, False)
    pics = {}
    for name, src in (("hole", "dug_hole"), ("mound", "dirt_mound")):
        im, info, n = load(f"props/{src}.png"), world["props"][src], {"dark": {}}
        for t in ("morning", "golden", "night"):
            pairs(im, load(f"props/{t}/{src}.png"), n.setdefault(t, {}))
        im = col.fit(im, lambda l, c, n=n: n[l].get(c, c))
        pics[name] = {**pack.add(im), "w": im.width, "h": im.height, "ax": info["anchor"][0], "ay": info["anchor"][1]}
    pack.write(OUT / "collie.char", {
        "id": "collie", "name": "Moss", "about": "I rest when the last sheep is in.", "by": "GYSA", "licence": "MIT", "moves": "walks", "scene": "farm",
        "words": {"pass": "That'll do.", "merged": "Good dog.", "compact": "A short water break", "helper": ["pup", "pups"]},
        "colours": col.table(), "hero": actor("moss", hero), "helper": actor("pup", helper), "pics": pics,
        "faces": {**{n: face(load(f"ui/reactions/{n}.png")) for n in FACES}, "portrait": portrait("idle"), "smile": portrait("happy_hop", 9)},
    })


def farm():
    pack, col = Pack("scene"), Colours(["morning", "golden", "night"])
    world = json.loads((P / "backgrounds" / "world.json").read_text())
    pics = {}

    def other(rel, im):
        maps = {}
        for t in ("morning", "golden", "night"):
            f = P / rel.parent / t / rel.name
            maps[t] = {}
            if f.exists():
                pairs(im, Image.open(f).convert("RGBA"), maps[t])
        return lambda n, c: maps[n].get(c, c)

    def pic(name, srcs, ax=0, ay=0, fps=None, fixed=False):
        """One picture, or frames side by side."""
        ims = []
        for s in srcs:
            rel = Path(s + ".png")
            im = load(rel)
            ims.append(im if fixed else col.fit(im, other(rel, im)))
        d = {**pack.add(join(*ims)), "w": ims[0].width, "h": ims[0].height, "ax": ax, "ay": ay}
        if len(ims) > 1:
            d.update(frames=len(ims), fps=fps)
        if fixed:
            d["fixed"] = True
        pics[name] = d

    layers = ["sky", "far_hills", "near_hills", "field", "foreground"]
    for n in layers:
        pic(n, [f"backgrounds/{n}"])
    for n in ("barn", "pen_corner", "pen_sign", "gate_closed", "grass_tuft_0", "grass_tuft_1", "flower_white", "flower_pink", "flower_yellow", "windmill_far"):
        pic(n, [f"props/{n}"], *world["props"][n]["anchor"])
    for n in ("cloud_s", "cloud_m", "cloud_l", "sun"):
        pic(n, [f"props/{n}"], *((7, 14) if n == "sun" else (0, 0)))
    pic("moon", ["props/moon"], 6, 12, fixed=True)
    for n in ("star_0", "star_1"):
        pic(n, [f"props/{n}"], fixed=True)
    pic("star", [f"props/star_{i}" for i in (0, 1, 2, 1)], fps=6, fixed=True)
    pic("sails", [f"props/windmill_far_blades_{i}" for i in range(4)], 9, 9, 8)

    night = {}
    for c in CLIPS["sheep"].values():
        if c.get("file_night"):
            pairs(load(c["file"]), load(c["file_night"]), night)
    sheep = {}
    for name in ("run", "graze", "hop_in"):
        im, c = strip("sheep", name)
        sheep[name] = clip(pack, col.fit(im, lambda n, k: night.get(k, k) if n == "night" else k), 56, c["fps"], c["loop"], c["speed_px_per_frame"])
    light = ["morning", "day", "golden"]
    decor = [
        {"pic": "moon", "on": "sky", "x": 206, "y": 16, "times": ["night"]},
        *({"pic": "star", "on": "sky", "x": x, "y": y, "delay": i * 230, "times": ["night"]}
          for i, (x, y) in enumerate(((18, 6), (52, 14), (88, 4), (131, 11), (166, 5), (232, 18), (246, 3)))),
        {"pic": "star_0", "on": "sky", "every": 37, "mix": ["star_1", "star_0", "star_0"], "rise": [3, 7, 19], "times": ["night"]},
        {"pic": "sun", "on": "sky", "x": 214, "y": 20, "times": ["day"]},
        {"pic": "sun", "on": "sky", "x": 34, "y": 38, "times": ["morning", "golden"]},
        {"pic": "cloud_m", "on": "sky", "x": 40, "y": 8, "times": light},
        {"pic": "cloud_s", "on": "sky", "x": 150, "y": 14, "times": light},
        {"pic": "cloud_s", "on": "sky", "every": 118, "mix": ["cloud_s", "cloud_l", "cloud_m"], "rise": [5, 5, 13], "times": light},
        {"pic": "windmill_far", "on": "ridge", "x": 196, "y": 49},
        {"pic": "sails", "on": "ridge", "x": 196, "y": 27},
        {"pic": "grass_tuft_0", "on": "ground", "every": 47,
         "mix": ["grass_tuft_0", "flower_yellow", "grass_tuft_1", "flower_white", "grass_tuft_0", "flower_pink"]},
        {"pic": "pen_sign", "on": "ground", "x": 66},
        {"pic": "gate_closed", "on": "ground", "x": 142, "shots": ["ask"]},
        {"pic": "pen_corner", "on": "home", "x": 42},
        {"pic": "barn", "on": "front", "x": 300},
    ]
    pack.write(OUT / "farm.scene", {
        "id": "farm", "name": "The farm", "by": "GYSA", "licence": "MIT", "line": "ground", "words": {"item": ["sheep", "sheep"]},
        "colours": col.table(), "layers": layers, "decor": decor, "pics": pics,
        "item": actor("sheep", {"go": sheep["run"], "stay": sheep["graze"], "home": sheep["hop_in"]}),
    })


def for_tests():
    """The tests have no disk, so they get the files as text. One file for each pack: Claude Code reads no file over 1 MB."""
    note, folder = "// Made by art/pipeline/export from plugin/packs. Do not edit.\n", OUT.parent / "tests" / "packs"
    folder.mkdir(exist_ok=True)
    names = [f.stem for f in sorted(OUT.iterdir())]
    for f in OUT.iterdir():
        (folder / f"{f.stem}.ts").write_text(note + "export default " + json.dumps(base64.b64encode(f.read_bytes()).decode()) + "\n")
    lines = [f"import {n} from './packs/{n}'" for n in names]
    (OUT.parent / "tests" / "packs.ts").write_text(note + "\n".join(lines) + "\n\nexport const PACKS: Record<string, string> = { " + ", ".join(names) + " }\n")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    collie()
    farm()
    for_tests()
