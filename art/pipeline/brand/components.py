"""UI art for the plugin: the caption chip, the toast, the debrief card, the paw
spinner, the reaction busts and the kennel (panel header) art. Visual designs as
pixel files; the plugin draws the live text with the GYSA fonts.

Out: export/gysa-assets/ui/
Run: uv run python pipeline/brand/components.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
for p in ("sketch", "anim", "brand", "font"):
    sys.path.insert(0, str(ROOT / "pipeline" / p))
import side_r3 as logo  # noqa: E402
import mossrig as mr  # noqa: E402
import poses  # noqa: E402
from gysa_fonts import CHUNKY, MINI, SYMBOL_CP  # noqa: E402
from palette import GOLDEN, RED, rgb  # noqa: E402

OUT = ROOT / "export" / "gysa-assets" / "ui"


def C(h):
    return rgb(h) + (255,)


SYM = {k: chr(v) for k, v in SYMBOL_CP.items()}
THEMES = {
    "light": {"fill": C("#fffaf2"), "edge": C("#b89f86"), "shade": C("#e4d2bd"), "text": C("#3b3340"),
              "icon": C(RED[1]), "soft": C("#96673f")},
    "dark": {"fill": C("#3b3340"), "edge": C("#231c22"), "shade": C("#2e2630"), "text": C("#fbf1e2"),
             "icon": C(RED[2]), "soft": C("#c0905a")},
}


def pill(w, h, t, r=None):
    """A soft pill: 1 px outline, a shade row at the bottom inside."""
    r = r if r is not None else h // 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=t["edge"])
    d.rounded_rectangle((1, 1, w - 2, h - 2), max(0, r - 1), fill=t["fill"])
    px = im.load()
    for x in range(w):
        y = h - 2
        if px[x, y] == t["fill"] and px[x, y + 1] == t["edge"]:
            px[x, y] = t["shade"]
    return binarise(im)


def binarise(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            px[x, y] = p[:3] + (255,) if p[3] >= 128 else (0, 0, 0, 0)
    return im


def chip(text, theme="light", icon="paw"):
    t = THEMES[theme]
    tw = MINI.text_width(SYM[icon] + " " + text)
    w, h = tw + 12, MINI.rows + 4
    im = pill(w, h, t)
    x = MINI.draw(im, 6, 2, SYM[icon], t["icon"])
    MINI.draw(im, x + MINI.text_width(" "), 2, text, t["text"])
    return im


def toast(title, line, theme="light", icon="sheep"):
    t = THEMES[theme]
    w = max(CHUNKY.text_width(title), MINI.text_width(line)) + 30
    h = CHUNKY.rows + MINI.rows + 10
    im = pill(w, h, t, r=4)
    MINI.draw(im, 7, 5, SYM[icon], t["icon"])
    CHUNKY.draw(im, 20, 3, title, t["text"])
    MINI.draw(im, 20, 4 + CHUNKY.rows + 1, line, t["soft"])
    return im


def debrief(title="that'll do!", lines=(("check", "12/12 tests passed"), ("clock", "4m 12s"),
                                        ("sheep", "3 sheep penned"), ("heart", "good dog")), theme="light"):
    t = THEMES[theme]
    W, H = 168, 78
    im = pill(W, H, t, r=5)
    d = ImageDraw.Draw(im)
    # a collar-red header band with the title
    d.rectangle((1, 1, W - 2, 15), fill=C(RED[1]))
    d.rectangle((1, 16, W - 2, 16), fill=C(RED[0]))
    binarise(im)
    px = im.load()
    for x, y in ((1, 1), (2, 1), (1, 2), (W - 2, 1), (W - 3, 1), (W - 2, 2)):  # keep the round corners
        px[x, y] = t["edge"] if (x in (1, W - 2) and y in (1, 2)) else px[x, y]
    CHUNKY.draw(im, 8, 3, title, C("#fffaf2"))
    bust = logo.head()
    im.alpha_composite(bust, (W - bust.width - 6, H - bust.height - 10))
    y = 21
    for sym, text in lines:
        MINI.draw(im, 8, y, SYM[sym], t["icon"])
        MINI.draw(im, 20, y, text, t["text"])
        y += MINI.rows + 3
    return im


PAW = [".#.#.", "#...#", ".###.", "#####", ".###."]


def spinner():
    """Four paw prints step in, then fade out, left to right. 8 frames, 8 fps."""
    ink = C("#5a5060")
    frames = []
    spots = [(0, 3), (7, 0), (14, 3), (21, 0)]
    for f in range(8):
        im = Image.new("RGBA", (26, 8), (0, 0, 0, 0))
        px = im.load()
        shown = [i for i in range(4) if (f < 4 and i <= f) or (f >= 4 and i > f - 4)]
        for i in shown:
            ox, oy = spots[i]
            for y, row in enumerate(PAW):
                for x, ch in enumerate(row):
                    if ch == "#":
                        px[ox + x, oy + y] = ink
        frames.append(im)
    return frames


def kennel_art():
    """Panel header art, 128 x 48: a little kennel with Moss asleep in front."""
    W, H = 128, 48
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    wood = [C(c) for c in GOLDEN["wood"]]
    red = [C(c) for c in RED]
    # ground
    d.rectangle((0, 42, W - 1, 47), fill=C(GOLDEN["field"][2]))
    d.rectangle((0, 42, W - 1, 42), fill=C(GOLDEN["field"][3]))
    d.rectangle((0, 47, W - 1, 47), fill=C(GOLDEN["field"][1]))
    # kennel body
    kx, ky = 82, 16
    d.rectangle((kx, ky + 8, kx + 34, 42), fill=wood[0])
    d.rectangle((kx + 1, ky + 9, kx + 33, 41), fill=wood[2])
    for yy in range(ky + 13, 42, 5):  # plank lines
        d.line((kx + 1, yy, kx + 33, yy), fill=wood[1])
    # round door
    d.ellipse((kx + 9, ky + 17, kx + 25, ky + 41), fill=wood[0])
    d.ellipse((kx + 10, ky + 18, kx + 24, ky + 40), fill=C("#2e2630"))
    d.rectangle((kx + 10, 41, kx + 24, 42), fill=C("#2e2630"))
    # roof
    d.polygon([(kx - 4, ky + 10), (kx + 17, ky - 6), (kx + 38, ky + 10)], fill=red[0])
    d.polygon([(kx - 2, ky + 9), (kx + 17, ky - 4), (kx + 36, ky + 9)], fill=red[1])
    d.line((kx - 1, ky + 8, kx + 16, ky - 4), fill=red[2])
    # name plate
    d.rectangle((kx + 10, ky + 9, kx + 24, ky + 15), fill=wood[0])
    d.rectangle((kx + 11, ky + 10, kx + 23, ky + 14), fill=C("#fbf1e2"))
    binarise(im)
    MINI.draw(im, kx + 12, ky + 8, "moss", C("#3b3340")) if MINI.text_width("moss") <= 12 else None
    # Moss asleep in front, a bowl beside
    moss = mr.render(poses.sleep(), GOLDEN, RED)
    box = moss.getbbox()
    moss = moss.crop(box)
    im.alpha_composite(moss, (20, 43 - moss.height))
    return im


def reactions():
    out = {}
    for e in ("neutral", "happy", "alert", "tilt", "sleepy", "blep", "stare", "pant", "bark", "squint", "asleep"):
        im = mr.render(mr.Pose(expr=e), GOLDEN, RED).crop((8 + 27, 12, 8 + 60, 12 + 27))
        out[e] = im
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {}

    def save(im, name, note, **kw):
        (OUT / name).parent.mkdir(parents=True, exist_ok=True)
        im.save(OUT / name, optimize=True)
        meta[name] = {"w": im.width, "h": im.height, "note": note, **kw}

    for th in THEMES:
        save(chip("come bye", th), f"chip-{th}-example.png", "caption chip example")
        save(chip("that'll do", th, "heart"), f"chip-{th}-example2.png", "caption chip example")
        base = pill(15, MINI.rows + 4, THEMES[th])
        save(base, f"chip-{th}-9slice.png", "9-slice source: caps 7 px each side, the middle column stretches",
             slice={"left": 7, "right": 7, "top": 0, "bottom": 0})
        save(toast("a sheep got out", "1 test failed in auth.test.ts", th), f"toast-{th}-example.png", "toast example")
        save(pill(30, CHUNKY.rows + MINI.rows + 10, THEMES[th], r=4), f"toast-{th}-9slice.png",
             "9-slice source: 5 px corners", slice={"left": 5, "right": 5, "top": 5, "bottom": 5})
        save(debrief(theme=th), f"debrief-{th}-example.png", "debrief card example, 168x78")
        save(debrief(title="", lines=(), theme=th), f"debrief-{th}-blank.png",
             "debrief card art without text: draw the title at (8, 3) in Chunky #fffaf2, lines from (8, 21) every 12 px in Mini")
    fr = spinner()
    strip = Image.new("RGBA", (26 * len(fr), 8), (0, 0, 0, 0))
    for i, f in enumerate(fr):
        strip.alpha_composite(f, (26 * i, 0))
    save(strip, "spinner-paws.png", "paw spinner strip", frame={"w": 26, "h": 8}, frames=8, fps=8, loop=True)
    for e, im in reactions().items():
        save(im, f"reactions/{e}.png", f"mid-reply reaction bust: {e}")
    save(kennel_art(), "kennel-header.png", "kennel pane header art, 128x48")
    (OUT / "ui.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("ui files:", len(meta))


if __name__ == "__main__":
    main()
