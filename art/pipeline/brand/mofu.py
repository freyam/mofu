"""The logo of Mofu: the dandelion is the o, and alone it is the icon.

Run: uv run python pipeline/brand/mofu.py     into assets/, and the icon of the plugin
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

ART = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ART / "pipeline" / "video"))
import doodle  # noqa: E402
from critter import Drawing  # noqa: E402
from worlds import CHUNKY, CREAM, INK, put, rgb, text  # noqa: E402

OUT = ART.parent / "assets"
YELLOW = rgb("#ffc94a")  # of the cursor
EYE = [".KKK.", "KWWKK", "KWWKK", "KKKKK", "KKKWK", ".KKK."]


def portrait(shut=False):
    """Mofu from near: 15 pixels from the middle to the edge."""
    d = Drawing(52, 46)
    for x in (20.4, 31.6):
        d.part(d.shape().oval(x, 41, 3.8, 2.4), doodle.LEAF)
    doodle.ball(d, 26, 25, 15)
    doodle.leaf(d, 26, 11, 1)
    for x in (17, 30):
        d.dots(["K...K", ".KKK."] if shut else EYE, x, 25 if shut else 22, doodle.P)
    d.dots([".nn.", "K..K", ".KK."], 24, 26, doodle.P)
    for x in (14, 35):
        d.dots(["ppp", "ppp"], x, 28, doodle.P)
    ys, xs = np.where(d.px[..., 3] > 0)
    return d.px[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def icon(n=48, small=False):
    """On a rounded square. small: for 16 to 32 pixels, only the face, and larger."""
    a, r = np.zeros((n, n, 4), np.uint8), n * 3 // 16
    yy, xx = np.mgrid[0:n, 0:n]
    dx, dy = np.maximum(np.maximum(r - xx, xx - (n - 1 - r)), 0), np.maximum(np.maximum(r - yy, yy - (n - 1 - r)), 0)
    inside = dx * dx + dy * dy <= r * r + 2
    a[inside] = (*YELLOW, 255)
    p = portrait()
    img = a[..., :3].copy()
    put(img, p, (n - p.shape[1]) // 2, (n - p.shape[0]) // 2 + (2 if small else 0))
    a[..., :3] = np.where(inside[..., None], img, 0)
    return a


def wordmark(ink, bg=None):
    """mofu, with Mofu as the o."""
    k, p = 5, portrait()
    wide = lambda s: CHUNKY.text_width(s) * k  # noqa: E731
    w, h, foot = wide("m") + p.shape[1] + wide("fu") + 10, 58, 50
    key = (1, 2, 3)
    img = np.empty((h, w, 3), np.uint8)
    img[:] = key
    x = 4
    text(img, CHUNKY, "m", x, foot - 9 * k, ink, k)
    x += wide("m") + 2
    put(img, p, x, foot - p.shape[0] + 2)
    text(img, CHUNKY, "fu", x + p.shape[1] + 2, foot - 9 * k, ink, k)
    a = np.dstack([img, np.where((img == np.array(key)).all(-1), 0, 255).astype(np.uint8)])
    if bg:
        a[a[..., 3] == 0] = (*bg, 255)
    return a


def main():
    save = lambda a, name, k: (Image.fromarray(a.repeat(k, 0).repeat(k, 1)).save(OUT / name), print(name, a.shape[1] * k, "x", a.shape[0] * k))  # noqa: E731
    save(icon(), "icon.png", 10)
    save(icon(40, True), "icon-small.png", 8)
    save(icon(), "../plugin/.claude-plugin/icon.png", 10)
    save(wordmark(CREAM), "logo-on-dark.png", 6)
    save(wordmark(INK), "logo-on-light.png", 6)


if __name__ == "__main__":
    main()
