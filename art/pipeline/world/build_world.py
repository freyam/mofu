"""Build Moss's meadow: props, background layers, time-of-day palettes, previews.

Run from the studio root:  uv run python pipeline/world/build_world.py
Everything is drawn here from our own geometry. Deterministic (seeded only).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))

import layers as L  # noqa: E402
import palettes as PT  # noqa: E402
import props as P  # noqa: E402
from pix import ADDED, PAL, R, fix_orphans, isolated, trim, zoom  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build" / "world"
BOARD_IMG = ROOT / "build" / "img"
CHAR_FRAME_Y = L.GROUND_Y - 49  # a 64x52 character frame sits at band y=7
# Ground row for the far props (barn_far, windmill_far) on the near-hills ridge. The near-hill crest runs at
# y 43..50 between its trees, so a foot on y=49 drawn behind near_hills is hidden by 0..6 rows of hill
# (never a gap: the crest never dips below y=50).
RIDGE_Y = 49
NEAR_PARALLAX = 0.35
FAR_XY = {"windmill": 40, "barn": 220}  # anchor x of the far props in the preview scenes


def jdump(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


# --- build ------------------------------------------------------------------
def build_props():
    """Returns {name: (trimmed canvas, meta)}."""
    items = {}

    def add(name, c, **meta):
        if not name.startswith(("flower", "star")):
            fix_orphans(c)
        anchor = c.anchor
        t, (ox, oy) = trim(c)
        if anchor is not None:
            t.anchor = (anchor[0] - ox, anchor[1] - oy)
        if hasattr(c, "text_area"):
            x, y, w, h = c.text_area
            meta["text_area"] = [x - ox, y - oy, w, h]
        items[name] = (t, meta, (ox, oy))
        return t

    add("fence_post", P.fence_post(), note="Place one at every fence_segment seam (x=0, 32, 64 ...), drawn in front of the rails.")
    add("fence_segment", P.fence_segment(), tile_x=32,
        note="Two rails, tileable left-right with no seam. Anchor x=0 is where a post centre goes; anchor y is the ground row (below the rails).")
    add("gate_closed", P.gate(False), note="Anchor = left (hinge) post foot.")
    add("gate_open", P.gate(True), note="Panel swung toward the viewer. Same anchor as gate_closed, swap in place.")
    add("pen_corner", P.pen_corner(), note="Anchor = the corner post foot; the front post stands 5 px nearer (lower).")
    add("pen_sign", P.pen_sign())
    add("barn", P.barn(), note="Close-up version (about Moss's height): use it for close-up scenes, standing on the "
        "field ground line. For the meadow band use barn_far. Windows and the windmill window use the two "
        "window-glass colours, which the night palette turns into warm lamp light.")
    add("barn_far", P.barn_far(), parallax=NEAR_PARALLAX, ground_y=RIDGE_Y,
        note=f"The barn across the meadow, for the band. It stands on the near-hills ridge: put its anchor on "
             f"band y = {RIDGE_Y} (the ridge, not the field line y = {L.GROUND_Y}), move it with the near_hills layer (parallax {NEAR_PARALLAX}) and draw "
             f"it after far_hills and before near_hills, so the near-hill crest (y 43..50) hides the bottom rows. "
             f"Keep it clear of the crest trees (x 6..36, 103..116, 144..170, 228..243 of near_hills). "
             f"Window glass glows at night like the close-up barn.")
    for name, body, hub, blade_fn, size, extra in (
            ("windmill", P.windmill(), P.HUB, P.blades, 31, {}),
            ("windmill_far", P.windmill_far(), P.HUB_FAR, P.blades_far, 19,
             {"parallax": NEAR_PARALLAX, "ground_y": RIDGE_Y})):
        add(name, body, **extra)
        ox, oy = items[name][2]
        items[name][1]["blade_pivot"] = [hub[0] - ox, hub[1] - oy]
        for i, ang in enumerate((0, 22.5, 45, 67.5)):
            b = blade_fn(ang)
            fix_orphans(b)
            # keep the full square frame so the pivot stays fixed: do not trim blades
            items[f"{name}_blades_{i}"] = (b, {"angle": ang}, (0, 0))
    items["windmill"][1]["note"] = ("Close-up version: stands on the field ground line and its sails reach the band top, "
                                    "so use it for close-up scenes. For the meadow band use windmill_far. "
                                    "Draw windmill_blades on top with its pivot on blade_pivot.")
    items["windmill_far"][1]["note"] = (
        f"The windmill across the meadow, for the band. It stands on the near-hills ridge: put its anchor on band "
        f"y = {RIDGE_Y} (the ridge, not the field line y = {L.GROUND_Y}), move it with the near_hills layer (parallax {NEAR_PARALLAX}) and draw it after "
        f"far_hills and before near_hills, so the near-hill crest hides its foot. Draw windmill_far_blades on top "
        f"with its pivot ([9, 9]) on blade_pivot; the sail tips reach 9 px above the hub. Keep it clear of the crest "
        f"trees (x 6..36, 103..116, 144..170, 228..243 of near_hills).")
    add("stick", P.stick())
    add("ball", P.ball())
    add("water_bowl", P.water_bowl())
    add("food_bowl", P.food_bowl())
    add("sign_board", P.sign_board(), note="Blank face for GIF cutaway text; text_area is the clean cream face [x, y, w, h].")
    for v in range(3):
        add(f"grass_tuft_{v}", P.tuft(v))
    for k in ("white", "pink", "yellow"):
        add(f"flower_{k}", P.flower(k))
    add("pebble", P.pebble())
    add("dirt_mound", P.dirt_mound())
    add("dug_hole", P.dug_hole(), note="Pair with dirt_mound for the dig animation: hole where Moss digs, mound behind his back paws.")
    for s in ("s", "m", "l"):
        add(f"cloud_{s}", P.cloud(s), sky=True)
    add("sun", P.sun(), sky=True)
    add("moon", P.moon(), sky=True, tod_exempt=True)
    for i, f in enumerate(P.stars()):
        items[f"star_{i}"] = (f, {"sky": True, "tod_exempt": True}, (0, 0))
    return items


def build_layers():
    fld, top = L.field()
    nh = L.near_hills(fill_to=int(top.min()) + 3)
    near_top = np.array([int(np.argmax(nh.a[:, x] > 0)) for x in range(L.W)])
    fh = L.far_hills(fill_to=int(near_top.max()) + 3)
    fg = L.foreground()
    for c in (nh, fld, fg):
        fix_orphans(c)
    return {
        "sky": (L.sky(), 0.0),
        "far_hills": (fh, 0.15),
        "near_hills": (nh, NEAR_PARALLAX),
        "field": (fld, 1.0),
        "foreground": (fg, 1.25),
    }


# --- scenes -----------------------------------------------------------------
def remap_rgba(img: Image.Image, m: dict) -> Image.Image:
    a = np.array(img.convert("RGBA"))
    out = a.copy()
    key = {}
    for src, dst in m.items():
        s = tuple(int(src[i:i + 2], 16) for i in (1, 3, 5))
        d = tuple(int(dst[i:i + 2], 16) for i in (1, 3, 5))
        key[s] = d
    rgbk = a[..., :3]
    for s, d in key.items():
        hit = np.all(rgbk == s, axis=-1) & (a[..., 3] > 0)
        out[hit, :3] = d
    return Image.fromarray(out, "RGBA")


def char_colours(imgs):
    cols = set()
    for im in imgs:
        a = np.array(im.convert("RGBA"))
        for p in a[a[..., 3] > 0][:, :3]:
            cols.add("#%02x%02x%02x" % tuple(int(v) for v in p))
    return sorted(cols)


def scene(tod, props, lay, maps, chars, cmap_night, edge=False):
    m = maps[tod]
    img = Image.new("RGBA", (L.W, L.H), (0, 0, 0, 0))

    def put(canvas, x, y, exempt=False):
        im = canvas.image(None if exempt else m)
        img.alpha_composite(im, (int(x), int(y))) if 0 <= x and 0 <= y else _paste_clip(img, im, x, y)

    def put_anchor(name, ax, gy=L.GROUND_Y):
        c, meta, _ = props[name]
        put(c, ax - c.anchor[0], gy - c.anchor[1])

    put(lay["sky"][0], 0, 0)
    if tod == "night":
        stars = [(14, 6, 2), (40, 15, 0), (63, 4, 1), (96, 11, 0), (122, 3, 2), (148, 17, 1), (171, 7, 0),
                 (236, 21, 1), (250, 5, 0), (84, 24, 1), (20, 24, 0), (112, 22, 0)]
        for x, y, f in stars:
            put(props[f"star_{f}"][0], x - 2, y - 2, exempt=True)
        put(props["moon"][0], 196, 5, exempt=True)
    else:
        # low suns sit just right of the far windmill's sails (x 31..49), not behind them
        sun_xy = {"day": (44, 3), "morning": (53, 22), "golden": (52, 26)}[tod]
        put(props["sun"][0], *sun_xy)
    clouds = {"day": [("cloud_l", 70, 6), ("cloud_s", 150, 3), ("cloud_m", 214, 12)],
              "morning": [("cloud_m", 96, 9), ("cloud_s", 176, 4)],
              "golden": [("cloud_l", 120, 8), ("cloud_s", 200, 4)],
              "night": [("cloud_m", 140, 12)]}[tod]
    for n, x, y in clouds:
        put(props[n][0], x, y)
    put(lay["far_hills"][0], 0, 0)
    # the far windmill and barn stand on the near-hills ridge; the crest hides their feet
    wm, wmeta, _ = props["windmill_far"]
    wx, wy = FAR_XY["windmill"] - wm.anchor[0], RIDGE_Y - wm.anchor[1]
    put(wm, wx, wy)
    bl = props["windmill_far_blades_0"][0]
    put(bl, wx + wmeta["blade_pivot"][0] - 9, wy + wmeta["blade_pivot"][1] - 9)
    put_anchor("barn_far", FAR_XY["barn"], RIDGE_Y)
    put(lay["near_hills"][0], 0, 0)
    put(lay["field"][0], 0, 0)
    # props behind the characters
    for px in (48, 80, 112):
        seg = props["fence_segment"][0]
        put(seg, px, L.GROUND_Y - seg.anchor[1])
    for px in (48, 80, 112, 144):
        put_anchor("fence_post", px)
    put_anchor("grass_tuft_0", 196)
    put_anchor("grass_tuft_2", 240)
    put_anchor("flower_white", 44)
    put_anchor("flower_pink", 160)
    put_anchor("flower_yellow", 166)
    put_anchor("water_bowl", 186, L.GROUND_Y + 4)
    put_anchor("pebble", 60, L.GROUND_Y + 6)
    put_anchor("grass_tuft_1", 10, L.GROUND_Y + 2)
    put_anchor("ball", 132, L.GROUND_Y + 3)
    # characters, standing on the field
    moss, sheep = chars
    if tod == "night":
        moss, sheep = remap_rgba(moss, cmap_night), remap_rgba(sheep, cmap_night)
    img.alpha_composite(sheep, (118, CHAR_FRAME_Y))
    img.alpha_composite(moss, (62, CHAR_FRAME_Y))
    put(lay["foreground"][0], 0, 0)
    return img


def _paste_clip(dst, im, x, y):
    x0, y0 = max(0, -x), max(0, -y)
    crop = im.crop((x0, y0, im.width, im.height))
    dst.alpha_composite(crop, (max(0, x), max(0, y)))


def theme_sheet(day_img, maps):
    s = 3
    pad = 8 * s
    bgs = [("light", (255, 255, 255)), ("dark", (31, 31, 31)), ("high contrast", (0, 0, 0))]
    top_col = tuple(int(maps["day"]["#8fc3e6"][i:i + 2], 16) for i in (1, 3, 5))
    band = zoom(day_img, s)
    W_ = band.width + 2 * pad
    H_ = len(bgs) * (band.height + 2 * pad)
    sheet = Image.new("RGBA", (W_, H_), (0, 0, 0, 255))
    for i, (_, bg) in enumerate(bgs):
        y0 = i * (band.height + 2 * pad)
        panel = Image.new("RGBA", (W_, band.height + 2 * pad), bg + (255,))
        # 1 px soft edge row above the band, a checker of the sky top colour
        edge = Image.new("RGBA", (day_img.width, 1), (0, 0, 0, 0))
        for x in range(0, day_img.width, 2):
            edge.putpixel((x, 0), top_col + (255,))
        panel.alpha_composite(zoom(edge, s), (pad, pad - s))
        panel.alpha_composite(band, (pad, pad))
        sheet.alpha_composite(panel, (0, y0))
    return sheet


def props_sheet(props):
    s = 3
    gap = 6
    rows = [
        ["barn", "windmill+", "windmill_blades_0", "windmill_blades_1", "windmill_blades_2", "windmill_blades_3",
         "sign_board"],
        ["barn_far", "windmill_far+", "windmill_far_blades_0", "windmill_far_blades_1", "windmill_far_blades_2",
         "windmill_far_blades_3"],
        ["fence+", "gate_closed", "gate_open", "pen_corner", "pen_sign", "fence_post", "fence_segment"],
        ["stick", "ball", "water_bowl", "food_bowl", "grass_tuft_0", "grass_tuft_1", "grass_tuft_2", "flower_white",
         "flower_pink", "flower_yellow", "pebble", "dirt_mound", "dug_hole"],
        ["cloud_l", "cloud_m", "cloud_s", "sun", "moon", "star_0", "star_1", "star_2"],
    ]

    def img_of(name):
        if name in ("windmill+", "windmill_far+"):
            base = name[:-1]
            wm, meta, _ = props[base]
            bl = props[f"{base}_blades_0"][0]
            r = bl.anchor[0]
            px, py = meta["blade_pivot"]
            ox, oy = max(0, r - px), max(0, r - py)
            c = Image.new("RGBA", (max(wm.w + ox, ox + px + r + 1), wm.h + oy), (0, 0, 0, 0))
            c.alpha_composite(wm.image(), (ox, oy))
            c.alpha_composite(bl.image(), (ox + px - r, oy + py - r))
            return c
        if name == "fence+":
            seg = props["fence_segment"][0]
            post = props["fence_post"][0]
            c = Image.new("RGBA", (32 * 3 + 5, 18), (0, 0, 0, 0))
            for k in range(3):
                c.alpha_composite(seg.image(), (2 + 32 * k, 17 - seg.anchor[1]))
            for k in range(4):
                c.alpha_composite(post.image(), (32 * k, 0))
            return c
        return props[name][0].image()

    ims = [[img_of(n) for n in r] for r in rows]
    W_ = max(sum(i.width for i in r) + gap * (len(r) + 1) for r in ims)
    H_ = sum(max(i.height for i in r) for r in ims) + gap * (len(ims) + 1)
    sheet = Image.new("RGBA", (W_, H_), (0xfb, 0xf1, 0xe2, 255))
    y = gap
    for r in ims:
        rh = max(i.height for i in r)
        x = gap
        for i in r:
            sheet.alpha_composite(i, (x, y + rh - i.height))
            x += i.width + gap
        y += rh + gap
    return zoom(sheet, s)


# --- main -------------------------------------------------------------------
def main():
    (OUT / "props").mkdir(parents=True, exist_ok=True)
    (OUT / "layers").mkdir(parents=True, exist_ok=True)
    BOARD_IMG.mkdir(parents=True, exist_ok=True)

    props = build_props()
    lay = build_layers()

    world = {
        "about": "Moss's meadow. Pixel coordinates; anchor = the ground-contact pixel [x, y] inside the PNG "
                 "(y = the lowest row that stands on the ground; it may lie below a trimmed sprite, e.g. rails). "
                 "Place a prop so its anchor lands on band y = ground_y.",
        "band": {"width": L.W, "height": L.H, "ground_y": L.GROUND_Y,
                 "character_frame": {"w": 64, "h": 52, "ground_row": 49, "place_y": CHAR_FRAME_Y}},
        "light": "upper left",
        "props": {},
        "animations": {
            "windmill_blades": {"frames": [f"props/windmill_blades_{i}.png" for i in range(4)], "fps": 8,
                                "loop": True, "pivot": [15, 15], "angles_deg": [0, 22.5, 45, 67.5],
                                "note": "Four sails, so 4 frames make a seamless quarter-turn loop."},
            "windmill_far_blades": {"frames": [f"props/windmill_far_blades_{i}.png" for i in range(4)], "fps": 8,
                                    "loop": True, "pivot": [9, 9], "angles_deg": [0, 22.5, 45, 67.5],
                                    "note": "Sails for windmill_far (19x19 frames). Four sails, so 4 frames make a "
                                            "seamless quarter-turn loop."},
            "star_twinkle": {"frames": [f"props/star_{i}.png" for i in range(3)], "sequence": [0, 1, 2, 1],
                             "fps": 6, "loop": True, "pivot": [2, 2],
                             "note": "Night only. Offset each star's start frame so they do not blink together."},
        },
        "layers": {},
        "time_of_day": {"file": "palettes.json", "times": ["morning", "day", "golden", "night"],
                        "exempt": ["moon", "star_0", "star_1", "star_2"],
                        "celestial": {"day": "sun", "morning": "sun (low, left)", "golden": "sun (low, left)",
                                      "night": "moon + stars"}},
        "themes": {"edge_row": {"colour_key": "#8fc3e6", "pattern": "checker (every other px)", "rows": 1,
                                "where": "one row above the band top", "note": "Optional; the band is opaque."}},
    }
    orphan_log = {}
    for name, (c, meta, _) in props.items():
        img = c.image()
        img.save(OUT / "props" / f"{name}.png", optimize=False)
        e = {"file": f"props/{name}.png", "size": [c.w, c.h]}
        if c.anchor is not None and not meta.get("sky"):
            e["anchor"] = list(c.anchor)
        for k, v in meta.items():
            e[k] = v
        world["props"][name] = e
        iso = isolated(img)
        if iso and not name.startswith("star"):
            orphan_log[name] = iso
    for name, (c, par) in lay.items():
        img = c.image()
        img.save(OUT / "layers" / f"{name}.png", optimize=False)
        a = np.array(img)[..., 3]
        rows = np.nonzero(a.any(axis=1))[0]
        e = {"file": f"layers/{name}.png", "size": [c.w, c.h], "parallax": par, "tile_x": True,
             "opaque_rows": [int(rows.min()), int(rows.max())]}
        if name == "field":
            e["ground_y"] = L.GROUND_Y
        if name == "foreground":
            e["note"] = "Drawn in front of the characters."
        world["layers"][name] = e
        if name not in ("sky", "far_hills"):
            iso = isolated(img)
            if iso:
                orphan_log[f"layer:{name}"] = iso
    jdump(OUT / "world.json", world)

    # palettes
    used = set()
    for c, _, _ in props.values():
        used |= {PAL[i] for i in np.unique(c.a) if i}
    for c, _ in lay.values():
        used |= {PAL[i] for i in np.unique(c.a) if i}
    world_cols = [h for h in PAL if h in used]
    maps = PT.world_maps(world_cols)
    moss = Image.open(ROOT / "pipeline" / "anim" / "ref" / "r2-moss-stand.png").convert("RGBA")
    sheep = Image.open(ROOT / "pipeline" / "anim" / "ref" / "r3-sheep-cream.png").convert("RGBA")
    ccols = char_colours([moss, sheep])
    cmap = {h: PT.char_night(h) for h in ccols}
    ramps_ = {k: v for k, v in R.items()}
    clash = PT.check_distinct({k: v for k, v in maps.items()}, {k: [h for h in v if h in used] for k, v in ramps_.items()})
    jdump(OUT / "palettes.json", {
        "about": "Colour swaps per time of day: replace every key colour with its value. day = identity. "
                 "Moon and stars are exempt. Window glass (#55698a, #a8bfd6) lights up warm at night.",
        "world_colours": world_cols,
        "maps": maps,
        "character_night_suggested": {
            "about": "Gentle: a little cooler and darker. Cream still reads clearly; the black coat's light tone "
                     "becomes a lighter cool rim so Moss separates from the night sky.",
            "map": cmap,
        },
    })

    # previews
    for tod in ("day", "morning", "golden", "night"):
        im = scene(tod, props, lay, maps, (moss, sheep), cmap)
        zoom(im, 3).save(BOARD_IMG / f"p-world-{tod}.png")
        if tod == "day":
            day_img = im
    theme_sheet(day_img, maps).save(BOARD_IMG / "p-world-themes.png")
    props_sheet(props).save(BOARD_IMG / "p-world-props.png")

    report = {
        "files": sorted(str(p.relative_to(ROOT)).replace("\\", "/") for p in OUT.rglob("*.png")) +
                 ["build/world/world.json", "build/world/palettes.json"] +
                 [f"build/img/p-world-{n}.png" for n in ("props", "day", "morning", "golden", "night", "themes")],
        "added_colours": ADDED,
        "orphans": {k: v for k, v in orphan_log.items()},
        "ramp_clashes": clash,
        "known_weak_spots": WEAK,
    }
    jdump(OUT / "report.json", report)
    print("props", len(props), "layers", len(lay), "orphans", {k: len(v) for k, v in orphan_log.items()},
          "clash", clash)


WEAK = [
    "The band scenes use barn_far and windmill_far: smaller, simpler buildings on the near-hills ridge "
    "(anchor on y=49, drawn behind near_hills, parallax 0.35), so they read as far away next to Moss. "
    "barn and windmill stay as the close-up versions (about Moss's height; the windmill's sails reach the band top).",
    "Flowers keep a deliberate single-pixel centre and leaf (the only orphans, by design).",
    "Sail spars at 22.5 and 67.5 degrees have slightly uneven steps (lighter spar tone keeps it quiet at 1x).",
    "Pen sign doodle (a tiny sheep) is abstract at 1x; replace with text or an icon later if needed.",
    "Night palette is a grade plus overrides; hay in the barn loft stays dim (not lamp-lit).",
    "Morning differs from day mostly in the sky; ground colours shift only a little.",
    "Far-hill light edge uses a one-row checker dither; at 1x it reads as a soft edge, at 3x it is visible.",
]

if __name__ == "__main__":
    main()
