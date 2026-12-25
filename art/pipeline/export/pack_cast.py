"""Biscuit in the park, Miso on the roofs, Mochi in the village, Nori in the cove, Yuzu in the open sea and Mango in the jungle, as files for the plugin.

Run: uv run python pipeline/cast/acts.py && uv run python pipeline/export/pack_cast.py    (add names to build only those)
"""
from __future__ import annotations

import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline" / "cast"))
import bird  # noqa: E402
import cat  # noqa: E402
import cove as river  # noqa: E402
import dolphin  # noqa: E402
import golden  # noqa: E402
import jungle as canopy  # noqa: E402
import otter  # noqa: E402
import places  # noqa: E402
import samoyed  # noqa: E402
import sea as ocean  # noqa: E402
import things  # noqa: E402
import village as snow  # noqa: E402
from acts import BUILD  # noqa: E402
from acts_cat import SIT  # noqa: E402
from acts_samoyed import M  # noqa: E402
from packfile import Colours, Pack, hx  # noqa: E402

PROPS = ROOT / "export" / "gysa-assets" / "props"
OUT = ROOT.parent / "plugin" / "packs"
LIGHTS = ("morning", "golden", "night")
HERO = {"morning": .5, "golden": .45, "night": .46}  # the hero stays easy to see
THING = {"morning": .8, "golden": .7, "night": .78}


def side_by_side(ims):
    return Image.fromarray(np.concatenate([np.array(i.convert("RGBA")) for i in ims], 1))


def as_clip(pack, im, n, c):
    d = {**pack.add(im), "frames": n, "fps": c["fps"], "loop": c["loop"]}
    for k in ("speed", "pose", "frame", "anchor", "outs", "guest", "rise"):
        if c.get(k):
            d[k] = c[k]
    return d


def light(much, keep=()):
    return lambda time, c: c if c in keep else places.tint(c, time, much[time])


def face(im):
    box = im.getbbox()
    im = im.crop(box)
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


GOLDEN_FACES = {"neutral": {}, "stare": dict(mouth="shut"), "alert": dict(mouth="shut", ear=-8), "tilt": dict(mouth="shut", brow=1, head=(0, 0, -8)), "happy": dict(eyes="happy", mouth="pant"),
                "bark": dict(mouth="open", head=(0, 0, -6)), "asleep": dict(eyes="shut", mouth="shut"), "squint": dict(eyes="low", mouth="shut"), "blep": dict(eyes="happy")}
CAT_FACES = {"neutral": {}, "stare": dict(eyes="wide"), "alert": dict(eyes="wide", ears=.3), "tilt": dict(eyes="wide", head=(0, 0, -7)), "happy": dict(eyes="happy"), "bark": dict(eyes="shut", mouth="open", head=(0, 0, -6)),
             "asleep": dict(eyes="shut"), "squint": dict(eyes="half"), "blep": dict(eyes="half", mouth="tongue")}
SAMOYED_FACES = {"neutral": {}, "stare": dict(mouth="shut"), "alert": dict(mouth="shut", head=(0, 0, -3)), "tilt": dict(mouth="shut", ears=.5, head=(0, 0, -8)), "happy": dict(eyes="happy", mouth="pant"),
                 "bark": dict(eyes="shut", mouth="open", head=(0, 0, -10)), "asleep": dict(eyes="shut", mouth="shut"), "squint": dict(eyes="low", mouth="shut"), "blep": dict(eyes="happy", mouth="tongue")}
OTTER_FACES = {"neutral": {}, "stare": dict(mouth="shut"), "alert": dict(mouth="shut", eyes="up"), "tilt": dict(mouth="shut", turn=-8), "happy": dict(eyes="happy", mouth="open"),
               "bark": dict(eyes="happy", mouth="open", turn=-5), "asleep": dict(eyes="shut", mouth="shut", lift=-5), "squint": dict(eyes="low", mouth="shut"), "blep": dict(eyes="happy")}
DOLPHIN_FACES = {"neutral": {}, "stare": dict(eyes="open", turn=2), "alert": dict(eyes="up"), "tilt": dict(turn=-8), "happy": dict(eyes="happy", mouth="open"),
                 "bark": dict(eyes="happy", mouth="open", turn=-7), "asleep": dict(eyes="shut", turn=4), "squint": dict(eyes="low"), "blep": dict(eyes="happy")}
BIRD_FACES = {"neutral": {}, "stare": dict(head_at=(0, 0, 4)), "alert": dict(eyes="up", crest=12), "tilt": dict(head_at=(0, 1, 24)), "happy": dict(eyes="happy", beak="open"),
              "bark": dict(eyes="shut", beak="open", head_at=(0, 0, -10)), "asleep": dict(eyes="shut", crest=-14), "squint": dict(eyes="low"), "blep": dict(eyes="shut", slip=8)}

CAST = {
    "golden": dict(helper="pup", name="Biscuit", about="I never come with empty paws.", scene="park", words={"pass": "Best day ever.", "merged": "This one is for you.", "compact": "A short water break", "helper": ["puppy", "puppies"]},
                   faces=lambda: {n: face(golden.draw(**k).crop((35, 6, 72, 37))) for n, k in GOLDEN_FACES.items()}),
    "cat": dict(helper="kitten", name="Miso", about="I'm only here because it's warm.", scene="roofs", words={"pass": "Fine. I'm impressed.", "merged": "I knew it.", "compact": "A short milk break", "helper": ["kitten", "kittens"]},
                faces=lambda: {n: face(cat.draw(**{**SIT, **k}).crop((33, 3, 67, 36))) for n, k in CAT_FACES.items()}),
    # the lantern is as bright at night as by day
    "samoyed": dict(helper="samoyed_pup", name="Mochi", about="Nobody gets cold while I'm around.", scene="village", words={"pass": "All wrapped up.", "merged": "Special delivery.", "compact": "A short snow break", "helper": ["puppy", "puppies"]},
                    keep={places.rgb(c) for c in (*samoyed.GLOW, "#ffc652", "#fff0a8")}, faces=lambda: {n: face(samoyed.draw(**{**M, **k}, lamp=False).crop((35, 4, 70, 36))) for n, k in SAMOYED_FACES.items()}),
    "otter": dict(at=164, helper="otter_pup", name="Nori", about="I never let go of my shell. Almost never.", scene="cove", moves="swims", words={"pass": "Held it together.", "merged": "Paw in paw.", "compact": "A short snack break", "helper": ["pup", "pups"]},
                  faces=lambda: {n: face(otter.upright(**k, has_shell=False).crop((25, 4, 60, 34))) for n, k in OTTER_FACES.items()}),
    "dolphin": dict(at=164, helper="calf", name="Yuzu", about="Nobody gets left behind.", scene="sea", moves="swims", words={"pass": "Nobody left behind.", "merged": "In with the tide.", "compact": "A deep breath", "helper": ["calf", "calves"]},
                    faces=lambda: {n: face(dolphin.swims(**k, wet=False).crop((36, 18, 76, 48))) for n, k in DOLPHIN_FACES.items()}),
    "bird": dict(helper="chick", name="Mango", about="I sing first, even when it's dark.", scene="jungle", moves="flies", words={"pass": "Sing it out loud.", "merged": "Up we go.", "compact": "A short sip of nectar", "helper": ["chick", "chicks"]},
                 faces=lambda: {n: face(bird.perch(**k).crop((28, 6, 68, 40))) for n, k in BIRD_FACES.items()}),
}


def character(who):
    c = CAST[who]
    info = json.loads((BUILD / "clips.json").read_text())
    pack, col = Pack("character"), Colours(LIGHTS)

    def actor(name):
        a = info[name]
        clips = {n: as_clip(pack, col.fit(Image.open(BUILD / f"{name}.{n}.png"), light(HERO, c.get("keep", ()))), k["n"], k) for n, k in a["clips"].items()}
        return {"frame": a["frame"], "anchor": a["anchor"], "clips": clips}
    hero, helper = actor(who), actor(c["helper"])
    if "at" in c:  # a swimmer is long: the first helper keeps its distance
        helper["at"] = c["at"]
    pack.write(OUT / f"{who}.char", {
        "id": who, "name": c["name"], "about": c["about"], "by": "GYSA", "licence": "MIT", "moves": c.get("moves", "walks"), "scene": c["scene"], "words": c["words"], "colours": col.table(), "hero": hero, "helper": helper, "faces": c["faces"](),
    })


class Scene:
    def __init__(self):
        self.pack, self.col, self.pics = Pack("scene"), Colours(LIGHTS), {}
        self.glows = ()  # colours that stay as bright at night

    def fit(self, ims):
        """One picture in four lights: each pixel of the day gets a colour that knows its other three."""
        a = {t: np.array(im.convert("RGBA")) for t, im in ims.items()}
        day, seen, taken, want = a["day"].copy(), {}, {}, {t: {} for t in LIGHTS}
        solid = day[..., 3] > 0
        rows = np.concatenate([a[t][solid][:, :3] for t in places.TIMES], 1)
        kinds, at = np.unique(rows, axis=0, return_inverse=True)
        for k in map(tuple, kinds.tolist()):
            c, others = k[:3], k[3:]
            while taken.get(c, others) != others:  # one step of blue, which no eye can see
                c = (c[0], c[1], c[2] + (1 if k[2] < 200 else -1))
            taken[c], seen[k] = others, c
            for n, t in enumerate(LIGHTS):
                want[t][c] = others[n * 3:n * 3 + 3]
        day[solid, :3] = np.array([seen[tuple(k)] for k in kinds.tolist()], np.uint8)[at.reshape(-1)]
        return self.col.fit(Image.fromarray(day), lambda t, c: want[t][c])

    def pic(self, name, ims, ax=0, ay=0, fps=None, times=None, fixed=False):
        """ims: the frames. times(im, time) gives a frame in another light; without it the light is tinted."""
        ims = ims if isinstance(ims, list) else [ims]
        im = side_by_side(ims)
        if not fixed:
            im = self.fit({t: times(t) if times else places.tinted(im, t, self.glows, THING.get(t, 1)) for t in places.TIMES})
        d = {**self.pack.add(im), "w": ims[0].width, "h": ims[0].height, "ax": ax, "ay": ay}
        if len(ims) > 1:
            d.update(frames=len(ims), fps=fps)
        if fixed:
            d["fixed"] = True
        self.pics[name] = d

    def layers(self, make):
        """The five layers; they have the same shapes at every hour."""
        by = {t: make(t) for t in places.TIMES}
        names = ["sky", "far", "near", "field", "front"][:len(by["day"])]
        for i, n in enumerate(names):
            self.pic(n, by["day"][i], times=lambda t, i=i: by[t][i])
        return names

    def sky(self, sun=178, moon=196):
        """Clouds, sun, moon and stars are the ones of the farm: it is one world."""
        for n in ("cloud_s", "cloud_m", "cloud_l", "sun"):
            def times(t, n=n):
                f = PROPS / t / f"{n}.png"
                return Image.open(f if f.exists() else PROPS / f"{n}.png").convert("RGBA")
            self.pic(n, times("day"), *((7, 14) if n == "sun" else (0, 0)), times=times)
        load = lambda n: Image.open(PROPS / f"{n}.png").convert("RGBA")  # noqa: E731
        self.pic("moon", load("moon"), 6, 12, fixed=True)
        for n in ("star_0", "star_1"):
            self.pic(n, load(n), fixed=True)
        self.pic("star", [load(f"star_{i}") for i in (0, 1, 2, 1)], fps=6, fixed=True)
        day = ["morning", "day", "golden"]
        return [
            {"pic": "moon", "on": "sky", "x": moon, "y": 17, "times": ["night"]},
            *({"pic": "star", "on": "sky", "x": x, "y": y, "delay": i * 230, "times": ["night"]} for i, (x, y) in enumerate(((14, 5), (60, 12), (92, 3), (134, 9), (170, 5), (232, 16), (248, 4)))),
            {"pic": "star_0", "on": "sky", "every": 37, "mix": ["star_1", "star_0", "star_0"], "rise": [3, 7, 15], "times": ["night"]},
            {"pic": "sun", "on": "sky", "x": sun, "y": 18, "times": ["day"]},
            {"pic": "sun", "on": "sky", "x": sun, "y": 26, "times": ["morning", "golden"]},
            {"pic": "cloud_m", "on": "sky", "x": 44, "y": 6, "times": day},
            {"pic": "cloud_s", "on": "sky", "x": 150, "y": 10, "times": day},
            {"pic": "cloud_s", "on": "sky", "every": 118, "mix": ["cloud_s", "cloud_l", "cloud_m"], "rise": [4, 5, 10], "times": day},
        ]

    def actor(self, clips, frame, anchor, looks=()):
        """looks: the same clips in other colours. Only the colour changes go into the file."""
        fitted = lambda c: self.fit({t: places.tinted(side_by_side(c["frames"]), t, self.glows, THING.get(t, 1)) for t in places.TIMES})  # noqa: E731
        base = {n: fitted(c) for n, c in clips.items()}
        d = {"frame": list(frame), "anchor": list(anchor), "clips": {n: as_clip(self.pack, base[n], len(c["frames"]), c) for n, c in clips.items()}}
        for other in looks:
            swap = {}
            for n, c in other.items():
                a, b = np.array(base[n]), np.array(fitted(c))
                on = a[..., 3] > 0
                for p, q in {(tuple(p), tuple(q)) for p, q in zip(a[on][:, :3].tolist(), b[on][:, :3].tolist())}:
                    assert swap.setdefault(hx(p), hx(q)) == hx(q), (n, p, q)
            d.setdefault("looks", []).append({p: q for p, q in sorted(swap.items()) if p != q})
        return d

    def write(self, **info):
        self.pack.write(OUT / f"{info['id']}.scene", {"by": "GYSA", "licence": "MIT", "line": "ground", **info, "colours": self.col.table(), "pics": self.pics})


def park():
    s = Scene()
    layers, decor = s.layers(places.park), s.sky()
    s.pic("basket_back", places.basket_back(), 31, 33)
    s.pic("basket", places.basket(), 31, 33)
    s.pic("hedge", places.hedge(), 46, 64)
    s.pic("leaf", places.leaf_fall(), 11, 46, 8)
    s.pic("mushroom", places.mushroom(), 4, 7)
    s.pic("tuft", places.tuft(), 6, 6)
    decor += [
        {"pic": "leaf", "on": "ridge", "x": 160, "y": 58}, {"pic": "leaf", "on": "front", "x": 28, "y": 62, "delay": 1300}, {"pic": "leaf", "on": "front", "x": 262, "y": 64, "delay": 700},
        {"pic": "tuft", "on": "ground", "every": 53, "mix": ["tuft", "mushroom", "tuft", "tuft"]},
        {"pic": "basket_back", "on": "ground", "x": 46}, {"pic": "basket", "on": "home", "x": 46}, {"pic": "hedge", "on": "front", "x": 306},
    ]
    s.write(id="park", name="The autumn park", layers=layers, decor=decor, words={"item": ["tennis ball", "tennis balls"]},
            item=s.actor(things.ball_clips(), things.FRAME, things.ANCHOR))


def roofs():
    s = Scene()
    layers, decor = s.layers(places.roofs), s.sky()
    s.pic("basket_back", places.basket_back(), 31, 33)
    s.pic("basket", places.basket(), 31, 33)
    s.pic("dormer", places.dormer("day"), 32, 55, times=lambda t: places.dormer(t))
    s.pic("smoke", places.smoke(), 6, 24, 8)
    s.pic("pot", places.pot(), 7, 13)
    s.pic("plant", places.plant(), 7, 15)
    decor += [
        {"pic": "smoke", "on": "ridge", "x": 89, "y": 18}, {"pic": "smoke", "on": "ridge", "x": 218, "y": 19, "delay": 900},
        {"pic": "pot", "on": "ground", "every": 61, "mix": ["pot", "plant", "plant"]},
        {"pic": "plant", "on": "ground", "x": 8}, {"pic": "basket_back", "on": "ground", "x": 46}, {"pic": "basket", "on": "home", "x": 46}, {"pic": "dormer", "on": "front", "x": 306},
    ]
    s.write(id="roofs", name="The rooftops", layers=layers, decor=decor, words={"item": ["ball of wool", "balls of wool"]},
            item=s.actor(things.wool_clips(), things.FRAME, things.ANCHOR, [things.wool_clips(c) for c in ("mint", "cream", "blue")]))


def village():
    s = Scene()
    layers, decor = s.layers(snow.village), s.sky()
    s.pic("sled_back", snow.sled_back(), 33, 33)
    s.pic("sled", snow.sled(), 33, 33)
    s.pic("post", snow.post("day"), 37, 58, times=lambda t: snow.post(t))
    s.pic("flakes", snow.flakes(), 0, 0, 8, fixed=True)
    s.pic("pine", snow.pine(20, 34), 10, 33)
    s.pic("small_pine", snow.pine(14, 22), 7, 21)
    # the snow falls behind the hero, so that his face stays clear
    decor += [
        *({"pic": "flakes", "on": "ridge", "x": x, "y": 0, "delay": (x // 64 % 3) * -700} for x in range(-192, 512, 64)),
        {"pic": "pine", "on": "ground", "every": 57, "mix": ["pine", "small_pine", "small_pine"]},
        {"pic": "sled_back", "on": "ground", "x": 44}, {"pic": "sled", "on": "home", "x": 44}, {"pic": "post", "on": "front", "x": 308},
    ]
    s.write(id="village", name="The snowy village", layers=layers, decor=decor, words={"item": ["parcel", "parcels"]},
            item=s.actor(snow.parcel_clips("kraft"), (32, 48), (16, 45), [snow.parcel_clips(c) for c in ("blue", "green", "plum")]))


def cove():
    s = Scene()
    layers, decor = s.layers(river.cove), s.sky(76, 80)
    s.pic("rock_back", river.rock_back(), 35, 20)
    s.pic("rock", river.rock(), 35, 20)
    s.pic("pier", river.pier("day"), 42, 58, times=lambda t: river.pier(t))
    s.pic("fall", river.waterfall(), 0, 0, 12)
    s.pic("dragonfly", river.dragonfly(), 0, 0, 12)
    s.pic("lily", river.lily(), 11, 8)
    s.pic("reeds", river.reeds(24, 32, 3), 12, 28)
    decor += [
        {"pic": "fall", "on": "ground", "x": 172, "y": 10},
        {"pic": "lily", "on": "ground", "every": 59, "mix": ["lily", "reeds", "lily"]},
        {"pic": "reeds", "on": "ground", "x": 0}, {"pic": "dragonfly", "on": "ground", "x": 144, "y": 26},
        {"pic": "rock_back", "on": "ground", "x": 46}, {"pic": "rock", "on": "home", "x": 46}, {"pic": "pier", "on": "front", "x": 306},
    ]
    s.write(id="cove", name="The river cove", line="water", layers=layers, decor=decor, words={"item": ["clam", "clams"]},
            item=s.actor(river.clam_clips(), (32, 48), (16, 45), [river.clam_clips(c) for c in (river.PINK, river.SAND, river.MINT)]))


def sea():
    s = Scene()
    layers, decor = s.layers(ocean.sea), s.sky(122, 122)
    decor = [d for d in decor if not d["pic"].startswith("cloud")]  # the sea has great clouds of its own
    for n in ("cloud_s", "cloud_m", "cloud_l"):
        del s.pics[n]
    s.pic("boat_back", ocean.boat_back(), 36, 38)
    s.pic("boat", ocean.boat(), 36, 38)
    s.pic("lighthouse", ocean.lighthouse("day"), 39, 62, times=lambda t: ocean.lighthouse(t))
    s.pic("beam", ocean.beam(), 150, 13, 6, fixed=True)
    s.pic("gull", ocean.far_gulls(), 9, 5, 6)
    s.pic("marker", ocean.marker(), 9, 24)
    decor += [
        {"pic": "beam", "on": "sky", "x": 298, "y": 13, "times": ["night"]},
        {"pic": "gull", "on": "sky", "x": 60, "y": 13, "times": ["morning", "day", "golden"]}, {"pic": "gull", "on": "sky", "x": 78, "y": 19, "delay": 500, "times": ["morning", "day", "golden"]},
        {"pic": "marker", "on": "ground", "every": 97}, {"pic": "boat_back", "on": "ground", "x": 46}, {"pic": "boat", "on": "home", "x": 46}, {"pic": "lighthouse", "on": "front", "x": 304},
    ]
    s.write(id="sea", name="The open sea", line="water", layers=layers, decor=decor, words={"item": ["letter in a bottle", "letters in bottles"]},
            item=s.actor(ocean.bottle_clips(), (32, 48), (16, 41), [ocean.bottle_clips(c) for c in ("amber", "blue", "rose")]))


def jungle():
    s = Scene()
    layers, decor = s.layers(canopy.jungle), s.sky(122, 122)
    # the leaves hide most of the sky: only the sun and the moon look through
    decor = [{**d, "y": 29} for d in decor if d["pic"] in ("sun", "moon")]
    for n in ("cloud_s", "cloud_m", "cloud_l", "star", "star_0", "star_1"):
        del s.pics[n]
    s.pic("nest_back", canopy.nest_back(), 35, 24)
    s.pic("nest", canopy.nest(), 35, 24)
    s.pic("hollow", canopy.hollow("day"), 43, 56, times=lambda t: canopy.hollow(t))
    s.pic("butterfly", canopy.butterfly(), 0, 0, 12)
    s.pic("fireflies", canopy.fireflies(), 0, 0, 8, fixed=True)
    s.pic("plant_0", canopy.plant(0), 13, 17)
    s.pic("plant_1", canopy.plant(1), 13, 17)
    decor += [
        {"pic": "butterfly", "on": "ridge", "x": 150, "y": 22, "times": ["morning", "day", "golden"]},
        {"pic": "fireflies", "on": "ridge", "x": 60, "y": 22, "times": ["night"]}, {"pic": "fireflies", "on": "ridge", "x": 168, "y": 26, "delay": 900, "times": ["night"]},
        {"pic": "plant_0", "on": "ground", "every": 67, "mix": ["plant_0", "plant_1"]}, {"pic": "plant_1", "on": "ground", "x": 2},
        {"pic": "nest_back", "on": "ground", "x": 46}, {"pic": "nest", "on": "home", "x": 46}, {"pic": "hollow", "on": "front", "x": 306},
    ]
    s.write(id="jungle", name="The jungle canopy", layers=layers, decor=decor, words={"item": ["fruit", "fruits"]},
            item=s.actor(canopy.fruit_clips(), (32, 48), (16, 45), [canopy.fruit_clips(c) for c in ("plum", "berry", "lime")]))


SCENES = {"park": park, "roofs": roofs, "village": village, "cove": cove, "sea": sea, "jungle": jungle}


def run(job):
    return SCENES[job]() if job in SCENES else character(job)


if __name__ == "__main__":
    with Pool(6) as pool:
        pool.map(run, [n for n in (*CAST, *SCENES) if n in sys.argv[1:] or not sys.argv[1:]], chunksize=1)
    from pack_day_one import for_tests
    for_tests()
