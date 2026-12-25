"""Moss from the front and from the back, standing and sitting.

The side view is the posable rig (mossrig). These views are for turns, the circle
and the model sheet. Heads are hand pixel grids (the front head from brand/front.py,
the back head below); bodies are 2.5D volumes from the same renderer as the clips.

Model space is the 64 x 52 design frame (ground y = 49, centre x = 32), like
mossrig. render_* functions return an 80 x 64 frame (Moss's clip frame, anchor
40, 61) unless a size is given.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sketch"))
sys.path.insert(0, str(HERE.parent / "brand"))
import front  # noqa: E402
import mossrig as mr  # noqa: E402
from moss_sketch import Ell, Paint, Rig  # noqa: E402
from palette import GOLDEN, RED  # noqa: E402

CX = 32.0
FOOT = mr.FOOT  # paw centre row (model space)

# left half of the back of the head, 13 columns; mirrored like the front head.
# No face: the backs of the ears, the skull lit from the upper left, the neck.
BACK_HALF = [
    "...KK........",
    "..KBbK.......",
    "..KBbbK......",
    ".KBbbbK......",
    ".KBbbkbK.....",
    ".KBbbkbbKKKKK",
    "KBbbkbbbBBBBB",
    "KBBBBBBBBBbbb",
    "KBBBBbbbbbbbb",
    "KBBbbbbbbbbbb",
    "KBbbbbbbbbbbb",
    "KBbbbbbbbbbbb",
    "Kbbbbbbbbbbbb",
    "Kkbbbbbbbbbbb",
    ".Kkbbbbbbbbbb",
    ".Kkkbbbbbbbbb",
    "..Kkkbbbbbbbb",
    "..KKkkbbbbbbb",
    "...KKkkbbbbbb",
]


def back_head():
    rows = []
    for r in BACK_HALF:
        right = ["k" if c == "B" else c for c in reversed(r)]
        rows.append(list(r) + right)
    # the far (right) ear: its lit edge becomes shadow, keep one soft light pixel on top
    return ["".join(r) for r in rows]


def _paste(img, grid, x0, y0):
    px = img.load()
    for j, row in enumerate(grid):
        for i, ch in enumerate(row):
            if ch != "." and 0 <= x0 + i < img.width and 0 <= y0 + j < img.height:
                px[x0 + i, y0 + j] = mr.PAL_RGBA[ch]


# --- front, standing ---------------------------------------------------------
def front_stand_rig(lift=(0.0, 0.0), bob=0.0, hlift=(0.0, 0.0)) -> Rig:
    """lift: (left fore, right fore) paw lift in px (screen left / right); hlift: the hind paws."""
    r = Rig()
    P = r.parts.append
    y = bob

    # hind legs, far behind, in shadow, between and outside the fore legs
    for k, s in enumerate((-1, 1)):
        hl = hlift[k]
        P(Ell(f"hleg{s}", CX + 7.0 * s, 42.0 + y / 2 - hl / 2, 2.2, 4.6 - hl / 3, "cream", f"hleg{s}", rz=2.5,
              cz=-4, far=True))
        P(Ell(f"hpaw{s}", CX + 7.4 * s, FOOT - hl, 2.6, 1.8, "cream", f"hleg{s}", rz=2.5, cz=-3.5, far=True))
    # the body behind the chest, and the shoulders
    P(Ell("body", CX, 33.5 + y, 10.0, 7.0, "black", "body", rz=7, cz=-2))
    P(Ell("shoulders", CX, 28.5 + y, 11.0, 6.6, "black", "body", rz=8, cz=0, fluff=(0.08, 6, 0, 180, 360)))
    # the white bib, fluffy at the bottom
    P(Ell("bib", CX, 31.0 + y, 7.4, 8.4, "cream", "bib", rz=9, cz=3, fluff=(0.25, 7, 0, 0, 180)))
    # fore legs and paws (white socks)
    for k, s in enumerate((-1, 1)):
        lf = lift[k]
        P(Ell(f"leg{s}", CX + 4.3 * s, 42.0 + y / 2 - lf / 2, 2.6, 5.0 - lf / 3, "cream", f"leg{s}", rz=3, cz=5))
        P(Ell(f"paw{s}", CX + 4.6 * s, FOOT - lf, 3.2, 2.0, "cream", f"leg{s}", rz=3, cz=6))
    r.paints.append(Paint("accent", ("bib",), poly=[(CX - 8.0, 23.0 + y), (CX + 8.0, 23.0 + y), (CX + 1.5, 31.5 + y),
                                                   (CX - 1.5, 31.5 + y)]))
    return r


def render_front(expr="neutral", lift=(0.0, 0.0), bob=0.0, wag=0.0, head_dy=0, size=(80, 64), off=(8, 12),
                 pal=GOLDEN, hlift=(0.0, 0.0)):
    w, h = size
    ox, oy = off
    img = mr.raster(mr.shift_rig(front_stand_rig(lift, bob, hlift), ox, oy), w, h, pal, RED)
    _paste(img, front.front_head(expr), round(CX - 13 + ox), round(1 + bob + head_dy + oy))
    return img


# --- back, standing ----------------------------------------------------------
def back_stand_rig(lift=(0.0, 0.0), bob=0.0, wag=0.0, flift=(0.0, 0.0)) -> Rig:
    """lift: (left hind, right hind) paw lift; flift: the fore paws. wag swings the tail sideways (+ = right)."""
    r = Rig()
    P = r.parts.append
    y = bob
    # fore legs, far, peeking out beside the hind legs
    for k, s in enumerate((-1, 1)):
        fl = flift[k]
        P(Ell(f"fleg{s}", CX + 3.0 * s, 42.0 + y / 2 - fl / 2, 2.1, 4.6 - fl / 3, "cream", f"fleg{s}", rz=2.5,
              cz=-5, far=True))
        P(Ell(f"fpaw{s}", CX + 3.2 * s, FOOT - fl, 2.5, 1.8, "cream", f"fleg{s}", rz=2.5, cz=-4.5, far=True))
    # shoulders and the white collar round the neck, behind the rump
    P(Ell("shoulders", CX, 25.5 + y, 9.6, 5.8, "black", "shoulders", rz=6, cz=-3))
    r.paints.append(Paint("cream", ("shoulders",), ell=(CX, 21.8 + y, 9.0, 3.0, 0)))
    # the bandana knot at the nape
    r.paints.append(Paint("accent", ("shoulders",), poly=[(CX - 2.0, 20.5 + y), (CX + 2.0, 20.5 + y),
                                                         (CX + 1.2, 24.6 + y), (CX - 1.2, 24.6 + y)]))
    # hind legs: black thighs with white feathering, white hocks and paws
    for k, s in enumerate((-1, 1)):
        lf = lift[k]
        P(Ell(f"hleg{s}", CX + 5.6 * s, 43.5 + y / 2 - lf / 2, 2.6, 4.2 - lf / 3, "cream", f"hleg{s}", rz=3, cz=3))
        P(Ell(f"hpaw{s}", CX + 5.8 * s, FOOT - lf, 3.1, 2.0, "cream", f"hleg{s}", rz=3, cz=3.5))
        P(Ell(f"thigh{s}", CX + 6.0 * s, 36.0 + y - lf / 3, 5.2, 5.8, "black", "body", rz=6, cz=2,
              fluff=(0.18, 6, 0, (20 if s > 0 else 100), (80 if s > 0 else 160))))
        r.paints.append(Paint("cream", (f"thigh{s}",), ell=(CX + 5.0 * s, 41.2 + y - lf / 3, 3.4, 2.6, 0)))
    # the rump: round, a little fluffy
    P(Ell("rump", CX, 32.0 + y, 10.2, 7.4, "black", "body", rz=8, cz=1))
    # the tail hangs down the middle, a little to one side: two clumps and the white tip
    sw = wag
    P(Ell("tail0", CX - 0.8 + 0.5 * sw, 34.0 + y, 3.0, 5.8, "black", "tail", rz=3, cz=9, ang=-4 * sw,
          fluff=(0.2, 6, 0, 0, 360)))
    P(Ell("tail2", CX - 1.2 + 1.1 * sw, 41.2 + y, 2.6, 2.8, "cream", "tail", rz=3, cz=10, fluff=(0.35, 6, 30, 0, 360)))
    return r


def render_back(lift=(0.0, 0.0), bob=0.0, wag=0.0, head_dy=0, size=(80, 64), off=(8, 12), pal=GOLDEN,
                flift=(0.0, 0.0)):
    w, h = size
    ox, oy = off
    head = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _paste(head, back_head(), round(CX - 13 + ox), round(1 + bob + head_dy + oy))
    body = mr.raster(mr.shift_rig(back_stand_rig(lift, bob, wag, flift), ox, oy), w, h, pal, RED)
    head.alpha_composite(body)  # the back is nearer than the head
    return head


# --- back, sitting (model sheet) ---------------------------------------------
def back_sit_rig() -> Rig:
    r = Rig()
    P = r.parts.append
    # fore paws peek out between the haunches
    for s in (-1, 1):
        P(Ell(f"fpaw{s}", CX + 3.0 * s, FOOT, 2.6, 1.8, "cream", f"fpaw{s}", rz=2.5, cz=-4, far=True))
    P(Ell("shoulders", CX, 32.0, 9.4, 6.0, "black", "shoulders", rz=6, cz=-3))
    r.paints.append(Paint("cream", ("shoulders",), ell=(CX, 28.0, 8.4, 2.6, 0)))
    r.paints.append(Paint("accent", ("shoulders",), poly=[(CX - 2.6, 27.0), (CX + 2.6, 27.0), (CX + 1.8, 32.0),
                                                         (CX - 1.8, 32.0)]))
    # a pear-shaped seated back: wide haunches on the ground, white feathering
    P(Ell("back", CX, 38.5, 9.6, 8.6, "black", "body", rz=8, cz=0, fluff=(0.1, 6, 0, 0, 360)))
    for s in (-1, 1):
        P(Ell(f"haunch{s}", CX + 7.2 * s, 43.5, 6.0, 5.4, "black", "body", rz=6, cz=1, fluff=(0.12, 6, 0, 0, 360)))
        r.paints.append(Paint("cream", (f"haunch{s}",), ell=(CX + 8.0 * s, 47.4, 4.0, 2.2, 0)))
    # the tail lies on the ground behind and curls out to the right, nearest to us
    P(Ell("tail0", CX + 7.0, 47.2, 3.6, 2.3, "black", "tail", rz=3, cz=9, fluff=(0.25, 6, 0, 0, 360)))
    P(Ell("tail1", CX + 12.4, 47.5, 3.2, 2.2, "black", "tail", rz=3, cz=9.5, ang=6, fluff=(0.25, 6, 0, 0, 360)))
    P(Ell("tail2", CX + 17.0, 46.9, 2.6, 2.1, "cream", "tail", rz=3, cz=10, fluff=(0.35, 6, 30, 0, 360)))
    return r


def render_back_sit(pal=GOLDEN):
    """64 x 52, like brand/front.render."""
    img = Image.new("RGBA", (64, 52), (0, 0, 0, 0))
    _paste(img, back_head(), round(CX - 13), 7)
    body = mr.raster(back_sit_rig(), 64, 52, pal, RED)
    img.alpha_composite(body)
    return img



# --- three-quarter views -------------------------------------------------------
# Front 3/4: Moss faces right and toward us. The side head is already drawn at
# three-quarter (both eyes show), so it is reused; the body is foreshortened:
# the rump goes back up-left, the chest comes forward, both fore legs show.
_TQ = mr.Model("moss34", CX - 2.0, 33.0, 8.6, 7.6, 5.6, True, "A")


def _ident(x, y):
    return x, y


def _legs(r, specs, lifts, bob):
    for name, (hx, px, lrx, prx, pry, far, cz) in specs.items():
        dx, lf = lifts.get(name, (0.0, 0.0))
        hip = (hx, mr.MOSS.hip_y + bob)
        paw = (px + dx, FOOT - lf)
        r.parts.extend(mr.leg_parts(name, hip, paw, (hx, px, lrx, prx, pry, far, cz), lf))


def front34_rig(lifts=None, bob=0.0, wag=0.0) -> Rig:
    """lifts: leg name (FB FF NB NF) -> (dx, lift), like Pose.feet."""
    r = Rig()
    P = r.parts.append
    y = bob
    p = mr.Pose(wag=wag, dy=y)
    r.parts.extend(mr.tail_parts(p, _TQ, lambda a, b: (a, b + y), 0.0))
    _legs(r, {
        "FB": (CX - 2.6, CX - 2.0, 2.2, 2.7, 1.8, True, -3.0),
        "NB": (CX - 8.6, CX - 8.0, 2.6, 3.1, 2.0, False, 3.0),
        "FF": (CX + 8.4, CX + 8.9, 2.3, 2.9, 1.9, True, -1.0),
        "NF": (CX + 2.6, CX + 2.9, 2.6, 3.2, 2.0, False, 4.5),
    }, lifts or {}, y)
    P(Ell("body", CX - 2.0, 33.0 + y, 8.6, 7.6, "black", "body", rz=9, cz=0))
    P(Ell("rump", CX - 7.0, 33.5 + y, 5.4, 6.2, "black", "body", rz=7, cz=0.5, fluff=(0.3, 6, 0, 100, 230)))
    r.paints.append(Paint("cream", ("rump",), ell=(CX - 9.0, 39.5 + y, 3.0, 2.0, 0)))
    P(Ell("thighN", CX - 6.8, 36.8 + y, 4.4, 5.0, "black", "body", rz=6, cz=2.5, fluff=(0.3, 6, 0, 90, 230)))
    P(Ell("chest", CX + 5.2, 29.6 + y, 7.0, 7.8, "cream", "chest", rz=9, cz=2.5, fluff=(0.28, 6, 15, 0, 190)))
    r.paints.append(Paint("accent", ("chest",), poly=[(CX - 1.0, 22.5 + y), (CX + 11.0, 23.0 + y),
                                                      (CX + 7.0, 27.0 + y), (CX + 4.6, 31.0 + y)]))
    return r


def render_front34(expr="neutral", lifts=None, bob=0.0, wag=0.0, head=(0, 0), blink=False, size=(80, 64),
                   off=(8, 12), pal=GOLDEN):
    w, h = size
    ox, oy = off
    img = mr.raster(mr.shift_rig(front34_rig(lifts, bob, wag), ox, oy), w, h, pal, RED)
    mr.paste_head(img, expr, round(CX - 11 + ox + head[0]), round(bob + oy + head[1]), blink)
    return img


# Back 3/4: Moss faces right and away. The back head turns right: the near ear
# is wide, the far ear narrow, and the cheek and the tip of the muzzle show on
# the right.
BACK34 = [
    "....KK..........KK.....",
    "...KBbK........KbkK....",
    "...KBbbK......KBbkK....",
    "..KBbbbK......KBbkkK...",
    "..KBbkbbK....KBbbkkK...",
    "..KBbkbbbKKKKBbbbkkK...",
    ".KBbbkbbbBBBBbbbbbkK...",
    ".KBBBBBBBBbbbbbbbbkK...",
    ".KBBBBbbbbbbbbbbbbbkK..",
    ".KBBbbbbbbbbbbbbbbbkK..",
    ".KBbbbbbbbbbbbbbbbbbkK.",
    ".KBbbbbbbbbbbbbbbbbbkKK",
    ".Kbbbbbbbbbbbbbbbbbbkcw",
    ".Kkbbbbbbbbbbbbbbbbkkcn",
    "..Kkbbbbbbbbbbbbbbbkcwn",
    "..Kkkbbbbbbbbbbbbbkkcw.",
    "...KKkkbbbbbbbbbbkkcC..",
    "....KKkkbbbbbbbbkkcC...",
    "......KKkkbbbbbbkcC....",
]


def back34_rig(lifts=None, bob=0.0, wag=0.0) -> Rig:
    r = Rig()
    P = r.parts.append
    y = bob
    _legs(r, {
        "FF": (CX + 8.4, CX + 9.0, 2.0, 2.5, 1.7, True, -5.0),
        "NF": (CX + 4.0, CX + 4.4, 2.2, 2.8, 1.8, True, -4.0),
        "FB": (CX - 0.4, CX + 0.2, 2.2, 2.8, 1.8, True, -2.0),
        "NB": (CX - 6.0, CX - 5.6, 2.6, 3.2, 2.0, False, 3.5),
    }, lifts or {}, y)
    P(Ell("shoulders", CX + 4.6, 27.5 + y, 7.6, 5.6, "black", "shoulders", rz=6, cz=-3))
    r.paints.append(Paint("cream", ("shoulders",), ell=(CX + 5.6, 23.8 + y, 7.0, 2.6, 0)))
    r.paints.append(Paint("accent", ("shoulders",), poly=[(CX + 3.8, 22.6 + y), (CX + 7.0, 22.6 + y),
                                                         (CX + 6.2, 26.4 + y), (CX + 4.4, 26.4 + y)]))
    P(Ell("body", CX + 1.5, 32.0 + y, 8.6, 6.6, "black", "body", rz=8, cz=0))
    P(Ell("thighF", CX + 0.6, 37.0 + y, 3.4, 4.4, "black", "body", rz=6, cz=0.5, far=True))
    P(Ell("thighN", CX - 4.8, 36.0 + y, 4.8, 5.6, "black", "body", rz=6, cz=2.5, fluff=(0.2, 6, 0, 90, 200)))
    r.paints.append(Paint("cream", ("thighN",), ell=(CX - 6.4, 41.0 + y, 2.0, 1.6, 0)))
    P(Ell("rump", CX - 2.6, 31.2 + y, 6.6, 6.2, "black", "body", rz=8, cz=1.5))
    # the tail hangs off the near side of the rump, so it breaks the silhouette
    sw = wag
    P(Ell("tail0", CX - 8.6 + 0.5 * sw, 33.4 + y, 2.8, 5.2, "black", "tail", rz=3, cz=9, ang=14 - 4 * sw,
          fluff=(0.25, 6, 0, 0, 360)))
    P(Ell("tail2", CX - 10.4 + 1.1 * sw, 39.8 + y, 2.6, 2.6, "cream", "tail", rz=3, cz=10,
          fluff=(0.35, 6, 30, 0, 360)))
    return r


def render_back34(lifts=None, bob=0.0, wag=0.0, head=(0, 0), size=(80, 64), off=(8, 12), pal=GOLDEN):
    w, h = size
    ox, oy = off
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _paste(img, BACK34, round(CX - 7 + ox + head[0]), round(2 + bob + oy + head[1]))
    img.alpha_composite(mr.raster(mr.shift_rig(back34_rig(lifts, bob, wag), ox, oy), w, h, pal, RED))
    return img


# --- frames for clips ----------------------------------------------------------
class View:
    """A clip frame that is not the side rig: kind 'front', 'front34', 'back' or
    'back34' (the 3/4 views face right), drawn by draw(pal)."""

    def __init__(self, kind, flip=False, **kw):
        self.kind, self.flip, self.kw = kind, flip, kw

    def draw(self, pal=GOLDEN):
        fn = {"front": render_front, "front34": render_front34, "back": render_back,
              "back34": render_back34}[self.kind]
        img = fn(pal=pal, **self.kw)
        if self.flip:
            img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        return img

if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    side = mr.render(mr.Pose(), GOLDEN, RED)
    ims = [side, render_front34(), render_front(), render_front("happy", lift=(3, 0), bob=-1), render_back34(),
           render_back(), render_back(lift=(0, 3), bob=-1, wag=4)]
    sheet = Image.new("RGBA", (80 * len(ims) + 64 * 2, 64), (251, 241, 226, 255))
    for i, im in enumerate(ims):
        sheet.alpha_composite(im, (80 * i, 0))
    sheet.alpha_composite(front.render(), (80 * len(ims), 12))
    sheet.alpha_composite(render_back_sit(), (80 * len(ims) + 64, 12))
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(out / "views.png")
    print("saved", out / "views.png")
