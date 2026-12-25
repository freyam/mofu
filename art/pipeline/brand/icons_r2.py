"""Brand round 2: colour icon options at 32 px, the new mark, and board images.

Run: uv run python pipeline/brand/icons_r2.py
Out: build/img/br2-*.png
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(ROOT / "pipeline" / "sketch"))
sys.path.insert(0, str(ROOT / "pipeline" / "anim"))
sys.path.insert(0, str(ROOT / "pipeline" / "font"))
import front  # noqa: E402
import marks_r2 as mk  # noqa: E402
import mossrig as mr  # noqa: E402
from gysa_fonts import CHUNKY  # noqa: E402
from palette import GOLDEN, RED, rgb  # noqa: E402

IMG = ROOT / "build" / "img"
PAPER = rgb("#fbf1e2") + (255,)
DARK = (30, 30, 36, 255)
INK = rgb("#3b3340") + (255,)
CREAM = rgb("#fffaf2") + (255,)


def rgba(h):
    return rgb(h) + (255,)


def rounded(size, r, fill, edge=None, light=None):
    """A rounded square tile: fill, a darker bottom-right edge, a lighter top-left edge."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = im.load()

    def inside(x, y):
        cx = min(max(x + 0.5, r), size - r)
        cy = min(max(y + 0.5, r), size - r)
        return (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r

    for y in range(size):
        for x in range(size):
            if inside(x, y):
                px[x, y] = fill
    if edge:
        for y in range(size):
            for x in range(size):
                if px[x, y][3] and (not inside(x, y + 1) or not inside(x + 1, y)) and y > size // 2:
                    px[x, y] = edge
    if light:
        for y in range(size):
            for x in range(size):
                if px[x, y][3] and not inside(x, y - 1) and y < size // 2:
                    px[x, y] = light
    return im


def paste_grid(img, grid, x0, y0):
    px = img.load()
    for j, row in enumerate(grid):
        for i, ch in enumerate(row):
            if ch != ".":
                px[x0 + i, y0 + j] = mr.PAL_RGBA[ch]


def icon_face_tile(expr="neutral"):
    """A: Moss's face on a collar-red tile."""
    im = rounded(32, 7, rgba(RED[1]), rgba(RED[0]), rgba(RED[2]))
    paste_grid(im, front.front_head(expr), 3, 6)
    return im


def icon_badge(expr="neutral"):
    """B: the meadow badge, refined: a smaller circle, the ears break out on top, the bib
    and the bandana show; a collar-red ring."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = im.load()
    cx, cy, R = 15.5, 18.5, 13.0
    sky, sky2 = rgba(GOLDEN["sky"][1]), rgba(GOLDEN["sky"][2])
    hill, hill2 = rgba(GOLDEN["field"][2]), rgba(GOLDEN["field"][1])
    ring = rgba(RED[1])
    for y in range(32):
        for x in range(32):
            d = ((x + 0.5 - cx - 0.5) ** 2 + (y + 0.5 - cy - 0.5) ** 2) ** 0.5
            if d <= R - 1:
                hy = 25 + 1.5 * ((x - 15.5) / 13) ** 2
                px[x, y] = (hill if y >= hy + 1 else hill2) if y >= hy else (sky2 if y < 12 else sky)
            elif d <= R + 0.6:
                px[x, y] = ring
    bust = front.render(expr).crop((16, 6, 48, 38))  # head at y 1, bib and bandana below
    body = bust.copy()
    bpx = body.load()
    # the body below the chin stays inside the circle; the head goes over the ring
    for y in range(32):
        for x in range(32):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if y >= 22 and d > R - 1:
                bpx[x, y] = (0, 0, 0, 0)
    im.alpha_composite(body)
    paste_grid(im, front.front_head(expr), 3, 1)
    return im


def icon_meadow_tile(expr="neutral"):
    """B: a meadow tile (sky, a green hill) with Moss's bust: the face, the bib and the bandana."""
    im = rounded(32, 7, rgba(GOLDEN["sky"][1]), None, rgba(GOLDEN["sky"][2]))
    px = im.load()
    for y in range(32):
        for x in range(32):
            if px[x, y][3] and y >= 24 + 2.0 * ((x - 15.5) / 16) ** 2:
                px[x, y] = rgba(GOLDEN["field"][2]) if y < 30 else rgba(GOLDEN["field"][1])
    bust = front.render(expr).crop((16, 4, 48, 36))
    mask = im.split()[3]
    layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    layer.paste(bust, (0, 0), mask)
    im.alpha_composite(layer)
    return im


def icon_mark_tile():
    """C: the sitting-Moss mark in cream on a collar-red tile; the bandana shows red."""
    im = rounded(32, 7, rgba(RED[1]), rgba(RED[0]), rgba(RED[2]))
    m = mk.grid_img(mk.SIT_BANDANA24B, CREAM)
    im.alpha_composite(m, (3, 5))
    return im


def wordmark(mark_rows, text="gysa", colour=INK, gap=5):
    mark = mk.grid_img(mark_rows, colour)
    tw = CHUNKY.text_width(text)
    h = max(mark.height, CHUNKY.rows)
    im = Image.new("RGBA", (mark.width + gap + tw, h), (0, 0, 0, 0))
    im.alpha_composite(mark, (0, h - mark.height))
    CHUNKY.draw(im, mark.width + gap, h - CHUNKY.rows - 1, text, colour)
    return im


def zoom(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def option_card(icon, w=300, h=190):
    """An icon on light and dark, at 1x, 2x and 4x."""
    c = Image.new("RGBA", (w, h), PAPER)
    c.alpha_composite(Image.new("RGBA", (w, h // 2 - 20), DARK), (0, h // 2 + 20))
    c.alpha_composite(zoom(icon, 4), (8, 8))
    c.alpha_composite(zoom(icon, 2), (8 + 128 + 14, 8))
    c.alpha_composite(icon, (8 + 128 + 14 + 64 + 14, 8))
    c.alpha_composite(zoom(icon, 2), (8 + 128 + 14, h // 2 + 30))
    c.alpha_composite(icon, (8 + 128 + 14 + 64 + 14, h // 2 + 30))
    return c


def mark_card():
    """The new one-colour mark at 24 and 16, ink and cream, at 1x and 6x, in an editor-like side bar."""
    w, h = 560, 200
    c = Image.new("RGBA", (w, h), PAPER)
    c.alpha_composite(Image.new("RGBA", (w // 2, h), DARK), (w // 2, 0))
    for half, col in ((0, INK), (1, CREAM)):
        x0 = half * (w // 2) + 12
        m24 = mk.grid_img(mk.SIT_BANDANA24B, col)
        m16 = mk.grid_img(mk.SIT_BANDANA16, col)
        c.alpha_composite(zoom(m24, 6), (x0, 12))
        c.alpha_composite(zoom(m16, 6), (x0 + 150, 12 + 48))
        # a side bar: three plain icons and the mark, all at real size
        bar_x = x0 + 4
        for k in range(4):
            y = 170 - 10
            if k == 2:
                c.alpha_composite(m24, (bar_x + k * 36, y - 12))
            else:
                g = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
                gp = g.load()
                for i in range(16):
                    for j in range(16):
                        if (i in (1, 14) or j in (1, 14)) and k != 1 or (k == 1 and (i - 7.5) ** 2 + (j - 7.5) ** 2 < 40 and (i - 7.5) ** 2 + (j - 7.5) ** 2 > 24):
                            gp[i, j] = col[:3] + (150,)
                c.alpha_composite(g, (bar_x + k * 36 + 4, y - 8))
        c.alpha_composite(m16, (x0 + 160, 172))
    return c


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    out = {
        "br2-now.png": None,
        "br2-icon-a.png": option_card(icon_face_tile()),
        "br2-icon-b.png": option_card(icon_meadow_tile()),
        "br2-icon-c.png": option_card(icon_mark_tile()),
        "br2-mark.png": mark_card(),
    }
    for name, im in out.items():
        if im is not None:
            im.save(IMG / name)
    wm = wordmark(mk.SIT_BANDANA16)
    wl = wordmark(mk.SIT_BANDANA16, colour=CREAM)
    card = Image.new("RGBA", (wm.width * 4 + 40, wm.height * 4 * 2 + 50), PAPER)
    card.alpha_composite(Image.new("RGBA", (card.width, wm.height * 4 + 25), DARK), (0, wm.height * 4 + 25))
    card.alpha_composite(zoom(wm, 4), (20, 12))
    card.alpha_composite(zoom(wl, 4), (20, wm.height * 4 + 37))
    card.save(IMG / "br2-wordmark.png")
    # the current set, for comparison
    B = ROOT / "export" / "gysa-assets" / "brand"
    now = Image.new("RGBA", (560, 150), PAPER)
    x = 10
    for n, k in (("mark-16-ink.png", 6), ("mark-24-ink.png", 4), ("icon-32.png", 3), ("wordmark-gysa.png", 3)):
        im = Image.open(B / n).convert("RGBA")
        now.alpha_composite(zoom(im, k), (x, 10))
        now.alpha_composite(im, (x, 124))
        x += im.width * k + 24
    now.save(IMG / "br2-now.png")
    print("saved", len(out) + 1, "images")


if __name__ == "__main__":
    main()
