"""The small planet for the side bar and for /mofu choose: the ground as a picture, and everything that stands on it in one sheet.

It is the planet of the launch film (pipeline/video/planet.py), but smaller, so that who lives there is large.
Run: uv run python pipeline/export/panel_planet.py     into vscode-panel/media (planet-ground.png, planet-things.png, planet.json)
     and plugin/packs/planet.json, where all of it is one file
"""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline" / "video"))
import planet as p  # noqa: E402

OUT = ROOT.parent / "vscode-panel" / "media"
S = p.STEP


def standing():
    """(land, lon from its middle, lat, picture, anchor, size). Less than in the film: every land has one house and a few trees."""
    out = []

    def put(k, d, lat, got, size=1.0):
        out.append(((k * S + d) % 360, lat, *got, size))
    t, w = p.thing, p.wood
    put(0, 15, 61, t("farm", "barn", "day"), .95), put(0, -17, 63, t("farm", "windmill_far", "day"), 1.5), put(0, -19, 44, t("farm", "pen_corner", "day"), .9), put(0, -3, 70, w("farm", 1, 28, 36, "day"))
    put(1, 15, 62, t("park", "hedge", "morning"), .8), put(1, -16, 62, w("park", 0, 32, 42, "morning")), put(1, -3, 70, w("park", 1, 34, 44, "morning")), put(1, -20, 43, t("park", "basket", "morning"), .7)
    for (x0, x1), d, lat in (((62, 99), -13, 63), ((128, 161), 3, 70), ((192, 228), 17, 62)):
        put(2, d, lat, p.foot(p.cut("roofs", "day", (x0, 0, x1, 68))), 1.05)
    put(3, 16, 61, t("village", "post", "night"), .8)
    for d, lat, s in ((-18, 60, 1.4), (-9, 68, 1.6), (3, 72, 1.4), (-22, 40, 1)):
        put(3, d, lat, t("village", "pine", "night"), s)
    put(4, 16, 60, t("sea", "lighthouse", "day"), 1.05), put(4, -18, 62, p.foot(p.cut("sea", "day", (142, 10, 166, 38))), 1.3)
    for d, lat, k, a, b in ((-17, 62, 0, 34, 50), (-5, 70, 1, 38, 56), (8, 68, 2, 36, 52), (18, 60, 3, 32, 46)):
        put(5, d, lat, w("jungle", k, a, b, "morning"))
    put(6, 16, 60, t("cove", "pier", "day"), .85), put(6, -9, 66, p.foot(p.cut("cove", "day", (138, 0, 226, 52))), .85), put(6, -21, 48, t("cove", "reeds", "day"))
    r = np.random.default_rng(4)
    small = {0: ("farm", ("grass_tuft_1", "flower_white", "flower_pink", "flower_yellow"), "day"), 1: ("park", ("mushroom", "tuft"), "morning"), 2: ("roofs", ("pot", "plant"), "day"), 5: ("jungle", ("plant_0", "plant_1"), "morning")}
    for k, (scene, names, light) in small.items():
        for i in range(7):
            put(k, r.uniform(-20, 20), r.uniform(10, 29), t(scene, names[i % len(names)], light))
    for d, lat in ((-14, 22), (12, 16), (2, 26)):
        put(3, d, lat, t("village", "small_pine", "night"))
    for d, lat in ((-8, 28), (9, 24)):
        put(6, d, lat, t("cove", "lily", "day"))
    kind = p.ground()[2]
    n = 0
    while n < 26:  # islands in the south
        lon, lat = r.uniform(0, 360), r.uniform(-50, -4)
        if kind[int((90 - lat) * 4), int(lon * 4)] == 8:
            put(0, lon, lat, w(("farm", "cove", "park")[n % 3], n % 6, 18, 24, "day"))
            n += 1
    return out


def sheet(pictures, wide=512):
    """All pictures in one, in rows. Answers it, and where each of them is."""
    x = y = high = 0
    at, order = {}, sorted(pictures, key=lambda i: -pictures[i].shape[0])
    for i in order:
        h, w = pictures[i].shape[:2]
        if x + w > wide:
            x, y, high = 0, y + high + 1, 0
        at[i] = (x, y, w, h)
        x, high = x + w + 1, max(high, h)
    a = np.zeros((y + high, wide, 4), np.uint8)
    for i, (x, y, w, h) in at.items():
        a[y:y + h, x:x + w] = pictures[i]
    return a, at


def save(a, to):
    """As small as a PNG gets: a table of colours, the first one empty."""
    im = Image.fromarray(a)
    if a.shape[2] == 4:
        a[a[..., 3] == 0] = 0
        im = Image.fromarray(a).quantize(255, Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    else:
        im = im.quantize(256, dither=Image.Dither.NONE)
    im.save(to, optimize=True)
    print(to.name, f"{to.stat().st_size / 1024:.0f} KB", im.size)


def main():
    things, pictures, names = [], {}, {}
    for lon, lat, im, (ax, ay), size in standing():
        key = im.tobytes()
        i = names.setdefault(key, len(names))
        pictures[i] = im
        things.append([round(lon, 1), round(lat, 1), i, ax, ay, size])
    for i, n in enumerate(("cloud_s", "cloud_m", "cloud_l")):
        pictures[f"cloud{i}"] = p.thing("park", n, "day")[0]
    a, at = sheet(pictures)
    save(a, OUT / "planet-things.png")
    pic, wet, _ = p.ground()
    # half as fine as in the film, and what is water has an even red, everything else an odd one: that saves a second picture
    pic, wet = pic[::2, ::2].copy(), wet[::2, ::2]
    im = Image.fromarray(pic).quantize(120, dither=Image.Dither.NONE).convert("RGB")
    pic = np.array(im)
    pic[..., 0] = (pic[..., 0] & 254) | ~wet
    Image.fromarray(pic).quantize(256, dither=Image.Dither.NONE).save(OUT / "planet-ground.png", optimize=True)
    back = np.array(Image.open(OUT / "planet-ground.png").convert("RGB"))
    assert ((back[..., 0] & 1) == ~wet).all() and (back == pic).all()
    print("planet-ground.png", f"{(OUT / 'planet-ground.png').stat().st_size / 1024:.0f} KB", pic.shape)
    lands = [who for who, *_ in p.LANDS]
    (OUT / "planet.json").write_text(json.dumps({"lands": lands, "things": things, "at": [at[i] for i in range(len(names))], "clouds": [at[f"cloud{i}"] for i in range(3)]}, separators=(",", ":")))
    # In the chat the plugin makes the picture of the ground itself, so it gets the plain
    # colours: rows from the north down, each as pairs of (how many, which colour).
    top = Image.fromarray(p.ground()[0][::2, ::2]).quantize(63, dither=Image.Dither.NONE)
    px, runs = np.array(top), bytearray()
    for row in px:
        cuts = [0, *(np.flatnonzero(np.diff(row.astype(int))) + 1), len(row)]
        for a_, b_ in zip(cuts, cuts[1:]):
            for q in range(a_, b_, 255):
                runs += bytes([min(255, b_ - q), int(row[a_])])
    table = [int.from_bytes(bytes(c), "big") for c in np.array(top.getpalette()[:63 * 3]).reshape(-1, 3).astype(np.uint8).tolist()]
    b64 = lambda b: base64.b64encode(bytes(b)).decode()  # noqa: E731
    pack = ROOT.parent / "plugin" / "packs" / "planet.json"
    pack.write_text(json.dumps({"lands": lands, "w": 720, "h": 360, "colours": table, "runs": b64(runs), "sheet": b64((OUT / "planet-things.png").read_bytes()), "size": [a.shape[1], a.shape[0]],
                                "at": [at[i] for i in range(len(names))], "things": [q for q in things if q[1] > 0], "clouds": [at[f"cloud{i}"] for i in range(3)]}, separators=(",", ":")))
    print("plugin/packs/planet.json", f"{pack.stat().st_size / 1024:.0f} KB")
    print(len(things), "things from", len(names), "pictures")


if __name__ == "__main__":
    main()
