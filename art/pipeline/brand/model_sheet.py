"""The model sheet: Moss side and back, the logo, the expressions, the key poses, the pup and
the sheep, with the palette. One PNG at 1x (and 3x for review).

Out: export/gysa-assets/design/model-sheet.png, model-sheet-3x.png
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
for p in ("sketch", "anim", "brand"):
    sys.path.insert(0, str(ROOT / "pipeline" / p))
import side_r3 as logo  # noqa: E402
import views  # noqa: E402
import mossrig as mr  # noqa: E402
import pixfont  # noqa: E402
import poses  # noqa: E402
from clips_sheep import SheepPose  # noqa: E402
from clips_sheep import render as sheep_render  # noqa: E402
from palette import GOLDEN, RED, RIM, WATER, rgb  # noqa: E402

OUT = ROOT / "export" / "gysa-assets" / "design"
PAPER = rgb("#fbf1e2") + (255,)
INK = rgb("#3b3340") + (255,)
SOFT = rgb("#b89f86") + (255,)


def trim(im):
    return im.crop(im.getbbox())


def label(img, x, y, text, col=INK):
    pixfont.draw(img, x, y, text, col)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    W, H = 420, 384
    sh = Image.new("RGBA", (W, H), PAPER)
    label(sh, 8, 6, "moss · model sheet")
    pixfont.draw(sh, 8 + pixfont.text_width("moss · model sheet") + 10, 6, "gysa", rgb(RED[1]) + (255,))

    # row 1: side, logo head, back, pup, sheep, on one ground line
    y0, ground = 24, 86
    side = trim(mr.render(mr.Pose(), GOLDEN, RED))
    lg = trim(logo.head())
    bk = trim(views.render_back_sit())
    pup = trim(mr.render(mr.Pose(), GOLDEN, RED, mr.PUP))
    sheep = trim(sheep_render(SheepPose(), GOLDEN))
    x = 8
    for im, name in ((side, "side"), (lg, "logo"), (bk, "back"), (pup, "pup"), (sheep, "sheep")):
        sh.alpha_composite(im, (x, ground - im.height))
        label(sh, x, ground + 4, name, SOFT)
        x += im.width + 18
    for gx in range(8, x - 10):
        sh.putpixel((gx, ground), SOFT)

    # row 2: expressions (busts)
    y = 118
    label(sh, 8, y, "expressions")
    x = 8
    for e in ("neutral", "happy", "alert", "tilt", "sleepy", "blep", "stare", "pant", "bark", "asleep"):
        im = mr.render(mr.Pose(expr=e), GOLDEN, RED).crop((8 + 28, 12, 8 + 60, 12 + 27))
        sh.alpha_composite(im, (x, y + 14))
        x += im.width + 4

    # row 3: key poses
    y = 168
    label(sh, 8, y, "poses")
    x = 8
    for name in ("sit", "lie", "sleep", "crouch", "bow"):
        im = trim(mr.render(poses.POSES[name](), GOLDEN, RED))
        sh.alpha_composite(im, (x, y + 64 - im.height))
        label(sh, x, y + 68, name, SOFT)
        x += im.width + 10

    # row 4: the standing turnaround
    y = 254
    label(sh, 8, y, "turnaround")
    x, ground = 8, y + 14 + 52
    for im, name in ((mr.render(mr.Pose(), GOLDEN, RED), "side"), (views.render_front34(), "3/4"),
                     (views.render_front(), "front"), (views.render_back34(), "3/4 back"),
                     (views.render_back(), "back")):
        im = trim(im)
        sh.alpha_composite(im, (x, ground - im.height))
        label(sh, x, ground + 4, name, SOFT)
        x += max(im.width, pixfont.text_width(name)) + 18
    for gx in range(8, x - 10):
        sh.putpixel((gx, ground), SOFT)

    # palette
    y = 342
    label(sh, 8, y, "palette")
    x, yy = 8, y + 14
    ramps = list(GOLDEN.items()) + [("collar red", RED), ("rim", [RIM]), ("water", WATER)]
    for name, ramp in ramps:
        for c in ramp:
            for dy in range(8):
                for dx in range(8):
                    sh.putpixel((x + dx, yy + dy), rgb(c) + (255,))
            x += 9
        x += 5
    sh.save(OUT / "model-sheet.png")
    sh.resize((W * 3, H * 3), Image.NEAREST).save(OUT / "model-sheet-3x.png")
    print("model sheet", sh.size)


if __name__ == "__main__":
    main()
