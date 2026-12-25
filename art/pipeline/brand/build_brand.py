"""Brand files: the one-colour mark, the app icon, the logo head, SVG versions and
the wordmark lockups (GYSA Chunky). All drawn by us. The logo is the side head in side_r3.py.

Out: export/gysa-assets/brand/
Run: uv run python pipeline/brand/build_brand.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(ROOT / "pipeline" / "sketch"))
sys.path.insert(0, str(ROOT / "pipeline" / "anim"))
sys.path.insert(0, str(ROOT / "pipeline" / "font"))
import side_r3 as logo  # noqa: E402
from gysa_fonts import CHUNKY  # noqa: E402
import mossrig as mr  # noqa: E402
import views  # noqa: E402
from palette import GOLDEN, RED, rgb  # noqa: E402

OUT = ROOT / "export" / "gysa-assets" / "brand"
SVG_LIMIT = 131072
INK = "#3b3340"

def svg_from_image(im: Image.Image, mono: str | None = None) -> str:
    """Pixel image to SVG: one <path> per colour, made of merged horizontal runs.
    shape-rendering crispEdges keeps the pixels sharp at any size."""
    w, h = im.size
    px = im.load()
    runs: dict = {}
    for y in range(h):
        x = 0
        while x < w:
            p = px[x, y]
            if p[3] == 0:
                x += 1
                continue
            col = mono or "#%02x%02x%02x" % p[:3]
            x1 = x
            while x1 + 1 < w and px[x1 + 1, y][3] and (mono or px[x1 + 1, y][:3] == p[:3]):
                x1 += 1
            runs.setdefault(col, []).append(f"M{x} {y}h{x1 - x + 1}v1h-{x1 - x + 1}z")
            x = x1 + 1
    paths = "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in runs.items())
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
           f'shape-rendering="crispEdges">{paths}</svg>')
    assert len(svg) < SVG_LIMIT, f"SVG too long: {len(svg)}"
    return svg


def wordmark(text="gysa", colour=INK, gap=5):
    """The 16 px mark and the text in GYSA Chunky, on one baseline."""
    mk = logo.tint(logo.mark(16), colour)
    tw = CHUNKY.text_width(text)
    h = max(mk.height, CHUNKY.rows)
    im = Image.new("RGBA", (mk.width + gap + tw, h), (0, 0, 0, 0))
    im.alpha_composite(mk, (0, h - mk.height))
    CHUNKY.draw(im, mk.width + gap, h - CHUNKY.rows - 1, text, rgb(colour) + (255,))
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.iterdir():  # a renamed file must not stay behind
        old.unlink()
    files = {}

    def save(im, name, note):
        im.save(OUT / name, optimize=True)
        files[name] = {"w": im.width, "h": im.height, "note": note}

    for size in (16, 24):
        name, mk = f"mark-{size}", logo.mark(size)
        for cname, col in (("ink", INK), ("white", "#fffaf2"), ("red", RED[1])):
            save(logo.tint(mk, col), f"{name}-{cname}.png", f"one-colour mark, {cname}")
        svg = svg_from_image(mk, mono="currentColor")
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        files[f"{name}.svg"] = {"w": size, "h": size, "chars": len(svg),
                                "note": "one-colour mark, fill=currentColor (activity bar)"}
    save(logo.tint(logo.mark(16), INK).resize((32, 32), Image.NEAREST), "mark-32-ink.png", "the 16 px mark at 2x")

    icon = logo.icon("sky")
    for s in (1, 2, 4, 8):
        save(icon.resize((32 * s, 32 * s), Image.NEAREST), f"icon-{32 * s}.png",
             "app icon: Moss from the side on a sky tile" + ("" if s == 1 else f", the 32 px icon at {s}x"))
    svg = svg_from_image(icon)
    (OUT / "icon.svg").write_text(svg, encoding="utf-8")
    files["icon.svg"] = {"w": 32, "h": 32, "chars": len(svg), "note": "app icon, pixel SVG"}

    head = logo.head()
    save(head, "moss-head.png", "the logo head without a tile, 32x32")
    save(head.resize((256, 256), Image.NEAREST), "moss-head-8x.png", "the logo head at 8x")
    save(logo.sticker(head), "moss-sticker.png", "the logo head with a cream rim, 34x34")
    svg = svg_from_image(head)
    (OUT / "moss.svg").write_text(svg, encoding="utf-8")
    files["moss.svg"] = {"w": 32, "h": 32, "chars": len(svg), "note": "the logo head, pixel SVG"}
    save(icon.resize((128, 128), Image.NEAREST), "logo128.png", "the app icon at 4x, for the VS Code extension")

    side = mr.render(mr.Pose(), GOLDEN, RED)
    save(side, "moss-side.png", "Moss standing, side view, 80x64 frame")
    save(views.render_back_sit(), "moss-back.png", "Moss sitting, back view, 64x52")
    save(views.render_front(), "moss-front-stand.png", "Moss standing, front view, 80x64 frame")
    save(views.render_back(), "moss-back-stand.png", "Moss standing, back view, 80x64 frame")
    save(views.render_front34(), "moss-front34-stand.png", "Moss standing, 3/4 front view (faces right), 80x64 frame")
    save(views.render_back34(), "moss-back34-stand.png", "Moss standing, 3/4 back view (faces right), 80x64 frame")

    for text in ("gysa", "moss"):
        wm = wordmark(text)
        save(wm, f"wordmark-{text}.png", f"mark + '{text}' lockup, ink")
        save(wm.resize((wm.width * 4, wm.height * 4), Image.NEAREST), f"wordmark-{text}-4x.png", "lockup at 4x")
        wl = wordmark(text, "#fffaf2")
        save(wl, f"wordmark-{text}-light.png", "lockup for dark backgrounds")
        svg = svg_from_image(wm, mono="currentColor")
        (OUT / f"wordmark-{text}.svg").write_text(svg, encoding="utf-8")
        files[f"wordmark-{text}.svg"] = {"w": wm.width, "h": wm.height, "chars": len(svg), "note": "lockup, currentColor"}
    (OUT / "brand.json").write_text(json.dumps(files, indent=2), encoding="utf-8")
    print("brand files:", len(files))


if __name__ == "__main__":
    main()
