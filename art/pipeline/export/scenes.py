"""Scenes from the world + characters: time-of-day layer and prop sets, night
sprites, the title card and the animated README banner.

Needs build/world (from pipeline/world/build_world.py) and the sprites export.
Out: export/gysa-assets/backgrounds/<time>/, props/<time>/ (night etc.),
     sprites/<char>/night/, scenes/ (title card, banner, scene stills)
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
for p in ("sketch", "anim", "brand", "font"):
    sys.path.insert(0, str(ROOT / "pipeline" / p))
import characters  # noqa: E402
from gysa_fonts import CHUNKY, MINI  # noqa: E402
from palette import rgb  # noqa: E402

WORLD = ROOT / "build" / "world"
PACK = ROOT / "export" / "gysa-assets"
OUT = PACK / "scenes"
W, H, GROUND = 256, 72, 56
FRAME_GROUND = {"moss": 61, "pup": 41, "sheep": 45}
LAYERS = ["sky", "far_hills", "near_hills", "field", "foreground"]
NIGHT_CLIPS = {"moss": ["idle", "lie", "sleep", "sit", "walk", "trot", "nap", "wake_up", "look_back"],
               "pup": ["idle", "sleep", "sit", "walk"], "sheep": ["idle", "graze", "walk", "named_idle"]}


def load(rel):
    return Image.open(WORLD / rel).convert("RGBA")


def remap(im: Image.Image, m: dict) -> Image.Image:
    lut = {rgb(k): rgb(v) for k, v in m.items()}
    out = im.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            p = px[x, y]
            if p[3] and p[:3] in lut:
                px[x, y] = lut[p[:3]] + (255,)
    return out


def tod_sets(world, pals):
    exempt = {k for k, v in world["props"].items() if v.get("tod_exempt")}
    for tod, m in pals["maps"].items():
        if tod == "day":
            continue
        dst = PACK / "backgrounds" / tod
        dst.mkdir(parents=True, exist_ok=True)
        for name in LAYERS:
            remap(load(f"layers/{name}.png"), m).save(dst / f"{name}.png", optimize=True)
        pdst = PACK / "props" / tod
        pdst.mkdir(parents=True, exist_ok=True)
        for f in sorted((WORLD / "props").glob("*.png")):
            if f.stem in exempt or f.stem.startswith("star"):
                continue
            remap(Image.open(f).convert("RGBA"), m).save(pdst / f.name, optimize=True)


def night_sprites(cmap):
    sys.path.insert(0, str(ROOT / "pipeline" / "export"))
    import sprites as sp
    for char, clips in NIGHT_CLIPS.items():
        cj = PACK / "sprites" / char / "clips.json"
        data = json.loads(cj.read_text(encoding="utf-8"))
        (PACK / "sprites" / char / "night").mkdir(exist_ok=True)
        for name in clips:
            strip = Image.open(PACK / data[name]["file"]).convert("RGBA")
            night = remap(strip, cmap)
            night.save(PACK / "sprites" / char / "night" / f"{name}.png", optimize=True)
            data[name]["file_night"] = f"sprites/{char}/night/{name}.png"
        cj.write_text(json.dumps(data, indent=2), encoding="utf-8")


class Stage:
    """A 256 x 72 band scene for stills and the banner."""

    def __init__(self, world, tod_map=None, night=False, sun=(186, 4), bowl=178):
        self.bowl = bowl
        self.world, self.m, self.night, self.sun = world, tod_map, night, sun

    def prop(self, name, frame=None):
        im = load(frame or self.world["props"][name]["file"])
        exempt = self.world["props"].get(name, {}).get("tod_exempt")
        return remap(im, self.m) if self.m and not exempt else im

    def layer(self, name):
        im = load(f"layers/{name}.png")
        return remap(im, self.m) if self.m else im

    def put(self, img, name, x, frame=None, y=None):
        im = self.prop(name, frame)
        ax, ay = self.world["props"][name].get("anchor", [0, im.height - 1])
        img.alpha_composite(im, (x - ax, (GROUND - ay) if y is None else y))

    def compose(self, f, actors):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for n in ("sky", "far_hills"):
            img.alpha_composite(self.layer(n))
        if self.night:
            img.alpha_composite(self.prop("moon"), (196, 6))
            for i, (sx, sy) in enumerate(((30, 8), (88, 4), (150, 12), (226, 18), (120, 20))):
                seq = [0, 1, 2, 1]
                k = seq[(f // 2 + i) % 4]
                img.alpha_composite(self.prop("star_0", f"props/star_{k}.png"), (sx, sy))
        else:
            img.alpha_composite(self.prop("sun"), self.sun)
            img.alpha_composite(self.prop("cloud_l"), ((40 + f // 6) % (W + 40) - 40, 6))
            img.alpha_composite(self.prop("cloud_m"), ((150 + f // 8) % (W + 40) - 40, 14))
        # the far windmill on the left, the far barn on the right: they stand on the near-hills
        # ridge (ground_y), behind the near hills, whose crest hides their feet
        wx = 40
        wm = self.world["props"]["windmill_far"]
        top = wm["ground_y"] - wm["anchor"][1]
        self.put(img, "windmill_far", wx, y=top)
        bl = self.world["animations"]["windmill_far_blades"]
        blade = self.prop("windmill_far", bl["frames"][(f // 2) % 4])
        px_, py_ = wm["blade_pivot"]
        img.alpha_composite(blade, (wx - wm["anchor"][0] + px_ - bl["pivot"][0], top + py_ - bl["pivot"][1]))
        bf = self.world["props"]["barn_far"]
        self.put(img, "barn_far", 220, y=bf["ground_y"] - bf["anchor"][1])
        img.alpha_composite(self.layer("near_hills"))
        img.alpha_composite(self.layer("field"))
        for fx in range(48, 176, 32):
            self.put(img, "fence_segment", fx)
        for fx in range(48, 177, 32):
            self.put(img, "fence_post", fx)
        self.put(img, "flower_pink", 186)
        self.put(img, "grass_tuft_1", 200)
        self.put(img, "water_bowl", self.bowl)
        for im, x, gy in actors:
            img.alpha_composite(im, (x, GROUND - gy))
        img.alpha_composite(self.layer("foreground"))
        return img


def clip_frames(char, name, night_map=None):
    c, frames = characters.render_clip(char, name)
    if night_map:
        frames = [remap(f, night_map) for f in frames]
    return c, frames


def banner(world, frames_out: Path):
    """Moss plays in the meadow: idle, a play bow, a fast wag, a hop and a spin;
    a sheep grazes, the windmill turns. 12 fps, loops."""
    st = Stage(world, bowl=22)  # clear of the sheep's legs
    seq = []
    for name, reps in (("idle", 1), ("play_bow", 1), ("wag_fast", 3), ("happy_hop", 1), ("spin", 1), ("idle", 1)):
        _, fr = clip_frames("moss", name)
        seq += fr * reps
    _, sheep = clip_frames("sheep", "graze")
    _, pup = clip_frames("pup", "idle")
    # each has its own ground, so no one hides a face, and the pup looks at the sheep
    out = []
    for f, mf in enumerate(seq):
        actors = [(sheep[f % len(sheep)], 162, FRAME_GROUND["sheep"]), (pup[f % len(pup)], 110, FRAME_GROUND["pup"]),
                  (mf, 42, FRAME_GROUND["moss"])]
        out.append(st.compose(f, actors))
    return out


def gif(frames, fps, path, scale=3):
    with tempfile.TemporaryDirectory() as td:
        files = []
        for i, f in enumerate(frames):
            p = Path(td) / f"{i:04d}.png"
            f.resize((f.width * scale, f.height * scale), Image.NEAREST).save(p)
            files.append(str(p))
        subprocess.run(["gifski", "-q", "--fps", str(fps), "--quality", "100", "-o", str(path)] + files,
                       check=True, capture_output=True)


def title_card(world, tod_map=None, night=False):
    # the sun moves right, clear of the title plate; the sheep stands on the left, clear of it too
    st = Stage(world, tod_map, night, sun=(230, 3))
    _, sheep = clip_frames("sheep", "idle")
    _, moss = clip_frames("moss", "wag")
    img = st.compose(0, [(sheep[0], 6, FRAME_GROUND["sheep"]), (moss[2], 58, FRAME_GROUND["moss"])])
    # the title on a soft cream sign plate in the sky
    text, by = "moss", "by gysa"
    tw = CHUNKY.text_width(text) * 2
    from components import THEMES, pill
    plate = pill(tw + 16, 37, THEMES["light"], r=6)
    t = Image.new("RGBA", (CHUNKY.text_width(text), CHUNKY.rows), (0, 0, 0, 0))
    CHUNKY.draw(t, 0, 0, text, rgb("#3b3340") + (255,))
    t = t.resize((t.width * 2, t.height * 2), Image.NEAREST)
    plate.alpha_composite(t, (8, 3))
    MINI.draw(plate, (plate.width - MINI.text_width(by)) // 2, 25, by, rgb("#d9473b") + (255,))
    img.alpha_composite(plate, (142, 3))
    return img


def main():
    world = json.loads((WORLD / "world.json").read_text(encoding="utf-8"))
    pals = json.loads((WORLD / "palettes.json").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    tod_sets(world, pals)
    night_sprites(pals["character_night_suggested"]["map"])
    meta = {}
    for tod in ("day", "morning", "golden", "night"):
        key = tod if tod in pals["maps"] else next(k for k in pals["maps"] if k.startswith(tod[:4]))
        m = None if tod == "day" else pals["maps"][key]
        st = Stage(world, m, tod == "night")
        cm = pals["character_night_suggested"]["map"] if tod == "night" else None
        _, mf = clip_frames("moss", "sleep" if tod == "night" else "idle", cm)
        _, sf = clip_frames("sheep", "graze", cm)
        im = st.compose(0, [(sf[0], 150, FRAME_GROUND["sheep"]), (mf[0], 60, FRAME_GROUND["moss"])])
        im.save(OUT / f"scene-{tod}.png")
        im.resize((W * 3, H * 3), Image.NEAREST).save(OUT / f"scene-{tod}-3x.png")
        meta[f"scene-{tod}.png"] = {"w": W, "h": H, "note": f"the band scene, {tod}"}
    tc = title_card(world)
    tc.save(OUT / "title-card.png")
    tc.resize((W * 3, H * 3), Image.NEAREST).save(OUT / "title-card-3x.png")
    meta["title-card.png"] = {"w": W, "h": H, "note": "title card: Moss from the side, happy, looks at the moss by gysa plate"}
    fr = banner(world, OUT)
    gif(fr, 12, OUT / "readme-banner.gif", 3)
    gif(fr, 12, OUT / "readme-banner-1x.gif", 1)
    meta["readme-banner.gif"] = {"w": W * 3, "h": H * 3, "frames": len(fr), "fps": 12, "note": "animated README banner"}
    (OUT / "scenes.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("scenes:", len(meta), "banner frames:", len(fr))


if __name__ == "__main__":
    main()
