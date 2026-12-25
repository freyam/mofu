"""The pictures for the launch: the planet of the film, with the name of Mofu over it.

Run: uv run python pipeline/brand/poster.py     into launch/ (wide, square, tall), assets/social.png for GitHub, and assets/title.webp
     uv run python pipeline/brand/poster.py --still     the same without the turning planet (it needs about three minutes and 8 GB of memory)
"""
from __future__ import annotations

import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

ART = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ART / "pipeline" / "video"), str(ART / "pipeline" / "brand")]
import planet  # noqa: E402
from company import GOLD, letters  # noqa: E402
from mofu import wordmark  # noqa: E402
from worlds import CHUNKY, CREAM, put  # noqa: E402

LAUNCH, ASSETS = ART.parent / "launch", ART.parent / "assets"
FRAMES, FPS = 126, 15  # once round


def sky(w, h):
    """Stars for a picture of any size."""
    a = planet.space()
    a = np.concatenate([a, a[::-1]])  # no edge where it begins again
    return np.tile(a, (h // a.shape[0] + 1, w // a.shape[1] + 1, 1))[:h, :w].copy()


def picture(w, h, lon, t, zoom, feet, k, top, tag=True):
    """w x h, with somebody of the seven in front. k: how large the pixels of the name are, top: how far down it stands."""
    planet.W, planet.H = w, h
    planet.space.cache_clear()
    back = sky(w, h)
    big = planet.globe(back, planet.Eye(lon, (w / 2, feet), zoom), t, planet.animals(t, lambda n: -1))
    o = np.zeros((h // k, w // k, 3), np.uint8)
    key = np.array((255, 0, 255), np.uint8)
    o[:] = key
    mark = wordmark(CREAM)
    put(o, mark, (o.shape[1] - mark.shape[1]) // 2, top)
    if tag:
        s = "Never wait alone."
        letters(o, s, (o.shape[1] - CHUNKY.text_width(s)) // 2, top + mark.shape[0] + 3, GOLD)
    m = (o != key).any(-1).repeat(k, 0).repeat(k, 1)
    big[:m.shape[0], :m.shape[1]][m] = o.repeat(k, 0).repeat(k, 1)[m]
    return big


def turn(i):
    """Twice as large as it is kept, and it is kept twice as large as the README shows it: sharp on every screen."""
    a = picture(2880, 1620, 360 * i / FRAMES, i / FPS, 7.8, 1200, 8, 5)
    return Image.fromarray(a).resize((1440, 810), Image.BOX)


def main():
    LAUNCH.mkdir(exist_ok=True)
    nori = 6 * planet.STEP
    for to, *how in ((LAUNCH / "poster.png", 1920, 1080, nori, 1.0, 5.4, 830, 6, 6), (LAUNCH / "poster-square.png", 1080, 1080, nori, 1.0, 4.2, 720, 5, 10), (LAUNCH / "poster-tall.png", 1080, 1920, nori, 1.0, 4.6, 1240, 6, 44)):
        Image.fromarray(picture(*how)).save(to, optimize=True)
        print(to.name)
    Image.fromarray(picture(1920, 960, nori, 1.0, 4.9, 752, 6, 0)).resize((1280, 640), Image.LANCZOS).save(ASSETS / "social.png", optimize=True)
    if "--still" in sys.argv:
        return
    with Pool(3) as pool:  # one frame needs 2 GB of memory
        first, *rest = pool.imap(turn, range(FRAMES), chunksize=3)
    to = ASSETS / "title.webp"  # a GIF has 256 colours, and was as large at half the size
    first.save(to, save_all=True, append_images=rest, duration=round(1000 / FPS), loop=0, quality=62, method=6)
    print(to.name, f"{to.stat().st_size / 1024 / 1024:.1f} MB")


if __name__ == "__main__":
    main()
