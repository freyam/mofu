"""Posable Moss and the pup: the approved round 2 / 3 models as rigs.

The body, legs and tail are 2.5D volumes (moss_sketch.Ell) that move with a pose.
Moss's head is the hand-drawn pixel grid (handpass.HEAD) with the approved
expression edits, placed at an integer offset, so the face stays exactly on model.
The pup keeps its generated head (approved as rendered) and shrinks to 0.68.

Pose units are model pixels (the 64x52 design frame, ground y=49). The output
frame is bigger, so hops and stretches have room: see FRAMES. Both face right.
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sketch"))
import expressions as ex  # noqa: E402
import handpass as hp  # noqa: E402
import moss_sketch as ms  # noqa: E402
from moss_sketch import Ell, Paint, Rig  # noqa: E402

GROUND = ms.GROUND
FOOT = GROUND - 1.6


@dataclass(frozen=True)
class Model:
    name: str
    bx: float
    by: float
    brx: float
    bry: float
    leg: float
    bandana: bool
    variant: str  # moss_sketch.moss variant for the head volumes

    @property
    def hip_y(self):
        return FOOT - self.leg / 2 - 1.0 - self.leg

    @property
    def neck(self):
        return (self.bx + 9.5, self.by - 6.0)

    def legs(self):
        # leg: (hip x, paw x, leg rx, paw rx, paw ry, far, cz)
        b = self.bx
        return {
            "FB": (b - 4.4, b - 3.5, 2.3, 2.8, 1.9, True, -3.0),
            "FF": (b + 7.0, b + 7.8, 2.3, 2.8, 1.9, True, -3.0),
            "NB": (b - 8.2, b - 7.3, 2.6, 3.2, 2.0, False, 3.5),
            "NF": (b + 10.6, b + 11.6, 2.6, 3.2, 2.0, False, 4.0),
        }


MOSS = Model("moss", 27.5, 33.5, 11.5, 7.8, 5.6, True, "A")
PUP = Model("pup", 28.5, 37.0, 9.6, 6.6, 3.4, False, "P")
PUP_SCALE = 0.68

# Output frames: (width, height, model x offset, model y offset). The ground line
# in the frame is GROUND + oy. Moss gets 12 px of head room for hops.
FRAMES = {"moss": (80, 64, 8, 12), "pup": (56, 44, -4, -8)}

HEAD_X0, HEAD_Y0 = 31, 0  # the hand head grid origin, model space


@dataclass
class Pose:
    dx: float = 0.0            # whole body offset
    dy: float = 0.0
    pitch: float = 0.0         # degrees, + = nose up
    pivot: tuple | None = None  # rotation centre (default: body centre)
    squash: float = 1.0        # < 1 squashes the body toward the ground
    head: tuple = (0, 0)       # extra head offset on top of the neck motion (px)
    expr: str = "neutral"
    blink: bool = False
    feet: dict = field(default_factory=dict)   # leg -> (dx, lift)
    hips: dict = field(default_factory=dict)   # leg -> (dx, dy) extra hip motion
    tail: str = "fall"
    wag: float = 0.0           # degrees, + = tail up
    hide: set = field(default_factory=set)     # part names to leave out
    extra: list = field(default_factory=list)  # extra Ell parts (model space)
    paints: list = field(default_factory=list)
    props: list = field(default_factory=list)  # (image, x, y, "front"|"back") in frame space
    flip: bool = False         # mirror the finished frame (turns, spins)
    fx: list = field(default_factory=list)     # (fx name, x, y) small effect sprites, frame space


def _xf(p: Pose, m: Model):
    """Body transform: squash toward the ground, rotate about the pivot, translate."""
    cx, cy = p.pivot or (m.bx, m.by)
    t = math.radians(-p.pitch)
    c, s = math.cos(t), math.sin(t)

    def f(x, y):
        y = GROUND - (GROUND - y) * p.squash
        x = m.bx + (x - m.bx) / math.sqrt(p.squash)
        x, y = cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c
        return x + p.dx, y + p.dy
    return f, -p.pitch


def _ell(name, x, y, rx, ry, zone, group, f, rot, sq=1.0, **kw):
    X, Y = f(x, y)
    return Ell(name, X, Y, rx / math.sqrt(sq), ry * sq, zone, group, ang=kw.pop("ang", 0.0) + rot, **kw)


def leg_parts(name, hip, paw, spec, lift=0.0):
    """A leg as one volume from the hip to just below the paw, plus the paw."""
    hx0, px0, lrx, prx, pry, far, cz = spec
    hx, hy = hip
    px, py = paw
    bxp, byp = px - (px0 - hx0), py + 1.8
    vx, vy = bxp - hx, byp - hy
    ln = max(1.0, math.hypot(vx, vy))
    ang = math.degrees(math.atan2(-vx / ln, vy / ln))
    # a lifted paw tips its toes down a little
    pang = max(-25.0, min(25.0, -lift * 4.0)) if lift > 0.3 else 0.0
    group = "leg" + name
    fl = (0.35, 6, 0, 150, 210) if name == "NF" else None
    return [
        Ell("leg" + name, (hx + bxp) / 2, (hy + byp) / 2, lrx, ln / 2, "cream", group,
            rz=2.5 if far else 3, cz=cz, ang=ang, far=far, fluff=fl),
        Ell("paw" + name, px, py, prx, pry, "cream", group, rz=2.5 if far else 3, cz=cz + 0.5, ang=pang, far=far),
    ]


def tail_parts(p: Pose, m: Model, f, rot):
    root = f(m.bx - m.brx, m.by)
    out = []
    for i, (dx, dy, rx, ry, ang) in enumerate(ms.TAILS[p.tail]):
        tip = i == 2
        # + wag lifts the tail: the clumps sit left of the root, so a clockwise
        # screen rotation swings them up. The tip swings most (follow-through).
        adeg = rot + p.wag * (0.55 + 0.45 * i)
        a = math.radians(adeg)
        ox, oy = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
        fluff = (0.35, 6, 30, 0, 360) if tip else ((0.3, 6, 0, 120, 300) if i == 0 else (0.3, 6, 0, 0, 360))
        out.append(Ell(f"tail{i}", root[0] + ox, root[1] + oy, rx, ry, "cream" if tip else "black", "tail",
                       rz=3, cz=-4, ang=ang + adeg, fluff=fluff))
    return out


def build(p: Pose, m: Model = MOSS) -> Rig:
    f, rot = _xf(p, m)
    r = Rig()
    sq = p.squash
    parts = tail_parts(p, m, f, rot)
    for name, spec in m.legs().items():
        hx0, px0 = spec[0], spec[1]
        hdx, hdy = p.hips.get(name, (0.0, 0.0))
        hip = f(hx0 + hdx, m.hip_y + hdy)
        fdx, lift = p.feet.get(name, (0.0, 0.0))
        paw = (px0 + fdx + p.dx, FOOT - lift)
        parts.extend(leg_parts(name, hip, paw, spec, lift))
    bx, by, brx, bry = m.bx, m.by, m.brx, m.bry
    parts.append(_ell("body", bx, by, brx, bry, "black", "body", f, rot, sq, rz=9, cz=0))
    parts.append(_ell("rump", bx - brx + 4.0, by + 1.0, 5.8, 6.4, "black", "body", f, rot, sq, rz=7, cz=0.5,
                      fluff=(0.3, 6, 0, 100, 230)))
    X, Y = f(bx - brx + 2.5, by + 6.5)
    r.paints.append(Paint("cream", ("rump",), ell=(X, Y, 3.5, 2.2, rot)))
    nb = p.hips.get("NB", (0, 0))
    parts.append(_ell("thighN", bx - 8.0 + nb[0], by + 3.2 + nb[1], 4.6, 5.2, "black", "body", f, rot, sq, rz=6,
                      cz=2.5, fluff=(0.3, 6, 0, 90, 230)))
    parts.append(_ell("chest", bx + 9.5, by - 3.0, 6.6, 7.4, "cream", "chest", f, rot, sq, rz=9, cz=2.5,
                      fluff=(0.28, 6, 15, 0, 190)))
    if m.bandana:
        r.paints.append(Paint("accent", ("chest",), poly=[f(bx + 3.5, by - 8.5), f(bx + 15.5, by - 7.0),
                                                          f(bx + 12.0, by - 3.5), f(bx + 9.5, by + 1.0)]))
    parts.extend(p.extra)
    r.paints.extend(p.paints)
    r.parts = [q for q in parts if q.name not in p.hide]
    return r


HEAD_PARTS = ("earL", "earLtip", "earR", "earRtip", "head", "cheek", "muzzle")
_SRC = {"A": ms.moss("A"), "P": ms.moss("P")}


def head_rig(m: Model, off, decals=None) -> Rig:
    """The generated head volumes of a model, shifted by an integer offset."""
    ox, oy = off
    src = _SRC[m.variant]
    r = Rig()
    for q in src.parts:
        if q.name in HEAD_PARTS:
            r.parts.append(Ell(q.name, q.cx + ox, q.cy + oy, q.rx, q.ry, q.zone, q.group, q.rz, q.cz, q.ang,
                               q.fluff, q.far))
    for pt in src.paints:
        if any(n in HEAD_PARTS for n in pt.onto):
            cx, cy, rx, ry, ang = pt.ell
            r.paints.append(Paint(pt.zone, pt.onto, ell=(cx + ox, cy + oy, rx, ry, ang)))
    r.decals = {(x + ox, y + oy): k for (x, y), k in (decals or src.decals).items()}
    return r


# cells under the hand head that it owns (relative to the grid origin): rows 0..21,
# plus the tidy cells right of the jaw on rows 22..24
_TIDY = ["__CC....", "_C......", "C......."]
HEAD_OWNS = {(i, j) for j in range(22) for i in range(28)}
HEAD_OWNS |= {(20 + i, 22 + j) for j, row in enumerate(_TIDY) for i, ch in enumerate(row) if ch != "_"}


def head_offset(p: Pose, m: Model = MOSS):
    f, _ = _xf(p, m)
    nx, ny = f(*m.neck)
    return round(nx - m.neck[0] + p.head[0]), round(ny - m.neck[1] + p.head[1])


# --- the hand head with expressions ---------------------------------------------
def asleep(g):
    """Eyes fully closed: soft light arcs, ears down. For sleep and naps."""
    ex.ears(g, ex.EARS_DROOP)
    ex.flap_left(g)
    ex.flap_right(g)
    ex.clear_eyes(g)
    ex.eyes(g, ["cbc"], ["cb"], near_y=15, far_y=15)
    ex.mouth_closed(g)


def blink(g):
    ex.clear_eyes(g)
    ex.eyes(g, ["ccc"], ["cc"], near_y=15, far_y=15)


def pant(g):
    """Happy pant: eyes open, mouth open, tongue out. For runs and play."""
    ex.mouth_open(g)
    ex.put(g, 23, 22, "pC")


def zoom(g):
    """Zoomies: ears blown back, eyes open, tongue out."""
    ex.ears(g, ex.EARS_BACK)
    pant(g)


def bark(g):
    """Mouth wide open, ears up."""
    ex.ears(g, ex.EARS_TALL)
    ex.put(g, 19, 21, "CCC")
    ex.put(g, 20, 20, "CPPPC")
    ex.put(g, 21, 20, "CPpPC")
    ex.put(g, 22, 20, "CpppC")
    ex.put(g, 23, 21, "CCC")


def sniff(g):
    """Eyes looking down at the ground, mouth closed."""
    ex.clear_eyes(g)
    ex.eyes(g, ["bbb", "eee", "iii"], ["bb", "ee", "ii"], near_y=15, far_y=15)
    ex.mouth_closed(g)


def stare(g):
    """The eye: a fixed, intent stare. Ears forward, brows low."""
    ex.ears(g, ex.EARS_TALL)
    ex.clear_eyes(g)
    ex.put(g, 13, 10, "kkk")
    ex.put(g, 13, 19, "kk")
    ex.eyes(g, ["see", "eee", "iii"], ["se", "ee", "ii"], near_y=14, far_y=14)
    ex.mouth_closed(g)


def squint(g):
    """A sneeze or a shake: eyes squeezed shut, ears out."""
    ex.ears(g, ex.EARS_BACK)
    ex.clear_eyes(g)
    ex.eyes(g, ["kbk", "bkb"], ["kb", "bk"], near_y=15, far_y=15)
    ex.mouth_closed(g)


def lick(g):
    """Drinking: eyes down, tongue out and down."""
    sniff(g)
    ex.mouth_blep(g)


def carry(g):
    """Something held in the mouth: happy eyes open, mouth closed round it."""
    ex.ears(g, ex.EARS_BACK)
    ex.mouth_closed(g)


EXPR_FNS = {"neutral": ex.neutral, "happy": ex.happy, "alert": ex.alert, "tilt": ex.tilt,
            "sleepy": ex.sleepy, "blep": ex.blep, "asleep": asleep, "pant": pant, "zoom": zoom,
            "bark": bark, "sniff": sniff, "stare": stare, "squint": squint, "lick": lick, "carry": carry}
HEAD_ROWS = 25
_head_cache: dict = {}


def head_sprite(expr: str, blinking: bool = False):
    """The head as a grid of palette letters, 28 x 25, '.' = empty."""
    key = (expr, blinking)
    if key not in _head_cache:
        g = [["."] * ms.W for _ in range(ms.H)]
        hp.put(g, HEAD_X0, HEAD_Y0, hp.HEAD)
        hp.put(g, 51, 22, ["..CC....", ".C......", "C......."])
        EXPR_FNS[expr](g)
        if blinking:
            blink(g)
        _head_cache[key] = [row[HEAD_X0:HEAD_X0 + 28] for row in g[:HEAD_ROWS]]
    return _head_cache[key]


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


PAL_RGBA = {k: _hex(v) for k, v in hp.PAL.items()}


def paste_head(img: Image.Image, expr: str, x0: int, y0: int, blinking=False):
    px = img.load()
    g = head_sprite(expr, blinking)
    for j, row in enumerate(g):
        for i, ch in enumerate(row):
            if ch != ".":
                x, y = x0 + i, y0 + j
                if 0 <= x < img.width and 0 <= y < img.height:
                    px[x, y] = PAL_RGBA[ch]


def shift_rig(r: Rig, ox: float, oy: float, s: float = 1.0, ax: float = 32.0, ay: float = GROUND) -> Rig:
    """Scale toward (ax, ay) by s, then move by (ox, oy)."""
    if s != 1.0:
        r = ms.scale_rig(r, s, ax, ay)
    out = Rig()
    for q in r.parts:
        out.parts.append(Ell(q.name, q.cx + ox, q.cy + oy, q.rx, q.ry, q.zone, q.group, q.rz, q.cz, q.ang,
                             q.fluff, q.far, q.blend))
    for pt in r.paints:
        if pt.ell:
            cx, cy, rx, ry, ang = pt.ell
            out.paints.append(Paint(pt.zone, pt.onto, ell=(cx + ox, cy + oy, rx, ry, ang)))
        else:
            out.paints.append(Paint(pt.zone, pt.onto, poly=[(x + ox, y + oy) for x, y in pt.poly]))
    out.decals = {(x + round(ox), y + round(oy)): k for (x, y), k in r.decals.items()}
    return out


def raster(rig: Rig, w: int, h: int, pal, accent) -> Image.Image:
    """moss_sketch.render at any frame size."""
    W0, H0 = ms.W, ms.H
    ms.W, ms.H = w, h
    try:
        return ms.render(rig, pal, accent)
    finally:
        ms.W, ms.H = W0, H0


def _compose_props(img, props, layer):
    for im, x, y, lay in props:
        if lay == layer:
            if layer == "back":
                base = Image.new("RGBA", img.size, (0, 0, 0, 0))
                base.alpha_composite(im, (x, y))
                base.alpha_composite(img)
                img = base
            else:
                img.alpha_composite(im, (x, y))
    return img


def render(p: Pose, pal: dict, accent: list, m: Model = MOSS) -> Image.Image:
    w, h, fx, fy = FRAMES[m.name]
    body = build(p, m)
    off = head_offset(p, m)
    if m is MOSS:
        hr = head_rig(m, off)
        full = raster(shift_rig(Rig(body.parts + hr.parts, body.paints + hr.paints, hr.decals), fx, fy), w, h, pal,
                      accent)
        nohead = raster(shift_rig(body, fx, fy), w, h, pal, accent)
        honly = raster(shift_rig(hr, fx, fy), w, h, pal, accent)
        fp, npx, hpx = full.load(), nohead.load(), honly.load()
        hx0, hy0 = HEAD_X0 + off[0] + fx, HEAD_Y0 + off[1] + fy
        for i, j in HEAD_OWNS:
            x, y = hx0 + i, hy0 + j
            if 0 <= x < w and 0 <= y < h and hpx[x, y][3]:
                fp[x, y] = npx[x, y]
        img = _compose_props(full, p.props, "back")
        paste_head(img, p.expr, hx0, hy0, p.blink)
    else:
        decals = pup_face(p.expr, p.blink)
        hr = head_rig(m, off, decals)
        rig = Rig(body.parts + hr.parts, body.paints + hr.paints, hr.decals)
        img = raster(shift_rig(rig, fx, fy, PUP_SCALE), w, h, pal, accent)
        img = _compose_props(img, p.props, "back")
    img = _compose_props(img, p.props, "front")
    if p.fx:
        import fx as _fx
        for name, x, y in p.fx:
            _fx.stamp(img, name, round(x), round(y))
    if p.flip:
        img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return img


def pup_face(expr: str, blinking: bool):
    """The pup's face decals, with simple expression swaps (model space, pre-scale)."""
    d = dict(_SRC["P"].decals)
    if blinking or expr in ("asleep", "happy"):
        eyes = [k for k, v in d.items() if v in ("eye", "shine", "iris")]
        ys = sorted({y for _, y in eyes})
        for k in eyes:
            del d[k]
        # a closed eye: one light line on the middle row of each eye
        mid = ys[len(ys) // 2]
        for x in sorted({x for x, _ in eyes}):
            d[(x, mid)] = "lid"
    return d
