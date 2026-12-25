"""Round 1 Moss sketches: a tiny 2.5D renderer for pixel sketches.

Volumes are ellipsoids drawn in screen space with a depth and a normal, so
cel light reads as round and soft. Markings are paint masks. Face details are
hand-placed decals. Everything here is our own geometry.

Run: uv run python pipeline/sketch/moss_sketch.py
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build" / "img"
SHEETS = ROOT / "sheets"

W, H = 64, 52
GROUND = 49
LIGHT = (-0.35, -0.8, 0.5)
_l = math.sqrt(sum(c * c for c in LIGHT))
LIGHT = tuple(c / _l for c in LIGHT)


@dataclass
class Ell:
    name: str
    cx: float
    cy: float
    rx: float
    ry: float
    zone: str
    group: str
    rz: float = 6.0
    cz: float = 0.0
    ang: float = 0.0  # degrees, rotates the ellipse in screen space
    fluff: tuple | None = None  # (amp, k, phase_deg, from_deg, to_deg)
    far: bool = False  # far-side part: one light step darker
    blend: tuple | None = None  # (cx, cy, rx, ry, weight): mix with a parent body's normal

    def hit(self, x: float, y: float):
        dx, dy = x - self.cx, y - self.cy
        a = math.radians(self.ang)
        lx = dx * math.cos(a) + dy * math.sin(a)
        ly = -dx * math.sin(a) + dy * math.cos(a)
        u, v = lx / self.rx, ly / self.ry
        d2 = u * u + v * v
        lim = 1.0
        if self.fluff:
            amp, k, ph, t0, t1 = self.fluff
            th = math.degrees(math.atan2(dy, dx)) % 360
            inside = (t0 <= th <= t1) if t0 <= t1 else (th >= t0 or th <= t1)
            if inside:
                bump = (0.5 + 0.5 * math.cos(math.radians(k * th + ph))) ** 3
                lim = (1.0 + amp * bump) ** 2
        if d2 > lim:
            return None
        w = math.sqrt(max(0.0, 1.0 - min(d2, 1.0)))
        z = self.cz + self.rz * w
        nx, ny, nz = u / self.rx, v / self.ry, max(w, 0.15) / self.rz
        # back to screen space
        sx = nx * math.cos(a) - ny * math.sin(a)
        sy = nx * math.sin(a) + ny * math.cos(a)
        n = math.sqrt(sx * sx + sy * sy + nz * nz)
        sx, sy, nz = sx / n, sy / n, nz / n
        if self.blend:
            # a curl on a round body: mix the curl's normal with the body's,
            # so each curl has its own highlight but the whole cloud stays round
            bcx, bcy, brx, bry, wgt = self.blend
            bu, bv = (x - bcx) / brx, (y - bcy) / bry
            bw = math.sqrt(max(0.05, 1.0 - min(bu * bu + bv * bv, 0.95)))
            bn = (bu / brx, bv / bry, bw / ((brx + bry) / 2))
            bl = math.sqrt(sum(c * c for c in bn))
            sx, sy, nz = (sx * (1 - wgt) + bn[0] / bl * wgt, sy * (1 - wgt) + bn[1] / bl * wgt,
                          nz * (1 - wgt) + bn[2] / bl * wgt)
            n = math.sqrt(sx * sx + sy * sy + nz * nz)
            sx, sy, nz = sx / n, sy / n, nz / n
        return z, (sx, sy, nz)


@dataclass
class Paint:
    zone: str
    onto: tuple
    ell: tuple | None = None  # (cx, cy, rx, ry, ang)
    poly: list | None = None

    def covers(self, x, y):
        if self.ell:
            cx, cy, rx, ry, ang = self.ell
            a = math.radians(ang)
            dx, dy = x - cx, y - cy
            lx = dx * math.cos(a) + dy * math.sin(a)
            ly = -dx * math.sin(a) + dy * math.cos(a)
            return (lx / rx) ** 2 + (ly / ry) ** 2 <= 1.0
        inside = False
        pts = self.poly
        j = len(pts) - 1
        for i in range(len(pts)):
            xi, yi = pts[i]
            xj, yj = pts[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                inside = not inside
            j = i
        return inside


@dataclass
class Rig:
    parts: list = field(default_factory=list)
    paints: list = field(default_factory=list)
    decals: dict = field(default_factory=dict)  # (x, y) -> colour key


TAILS = {
    # Three big fluffy clumps: root, middle, white tip. Each is
    # (dx, dy, rx, ry, angle) from (bx - brx, by). "fall" is there for its fluff,
    # and asked for it raised a little, with a curve.
    "fall":  [(-1.5, -3.0, 4.6, 3.4, -15), (-5.8, -0.2, 4.6, 3.9, -45), (-8.4, 3.6, 3.5, 3.3, -80)],
    "level": [(-1.5, -3.4, 4.6, 3.4, -5), (-6.2, -2.6, 4.7, 3.9, 0), (-10.4, -3.6, 3.6, 3.3, 30)],
    "swoop": [(-1.5, -3.0, 4.6, 3.4, -20), (-6.6, -0.6, 4.7, 3.9, 10), (-10.2, -6.0, 3.6, 3.3, 65)],
    "hook":  [(-1.5, -3.6, 4.6, 3.4, -8), (-6.6, -3.6, 4.7, 3.9, 15), (-9.6, -8.6, 3.6, 3.3, 70)],
    "lift":  [(-1.2, -4.0, 4.6, 3.4, 20), (-5.6, -6.6, 4.6, 3.9, 35), (-8.8, -10.6, 3.6, 3.3, 70)],
}


def tail_parts(bx, brx, by, kind):
    """Fluffy clumps behind the rump. The last clump is the white tip."""
    spec = TAILS[kind]
    parts = []
    for i, (dx, dy, rx, ry, ang) in enumerate(spec):
        tip = i == len(spec) - 1
        fluff = (0.35, 6, 30, 0, 360) if tip else ((0.3, 6, 0, 120, 300) if i == 0 else (0.3, 6, 0, 0, 360))
        parts.append(Ell(f"tail{i}", bx - brx + dx, by + dy, rx, ry, "cream" if tip else "black", "tail",
                         rz=3, cz=-4, ang=ang, fluff=fluff))
    return parts


def moss(variant: str, tail: str = "fall") -> Rig:
    """variant 'A' = Moss (head ~40%), 'B' = chibi (head ~50%), 'P' = the pup
    (build at Moss's size, then shrink with scale_rig)."""
    r = Rig()
    P, Pa = r.parts.append, r.paints.append
    pup = variant == "P"
    chibi = variant == "B" or pup
    # Body side-on, head turned three-quarters toward the viewer.
    hs = 1.4 if pup else 1.2 if chibi else 1.0
    hx, hy = (42.0, 20.5) if pup else (43.0, 19.0) if chibi else (44.0, 18.0)
    hrx, hry = 9.6 * hs, 8.6 * hs
    bx, by = (28.5, 37.0) if pup else (28.0, 35.0) if chibi else (27.5, 33.5)
    brx, bry = (9.6, 6.6) if pup else (10.5, 7.2) if chibi else (11.5, 7.8)
    leg_len = 3.4 if pup else 4.6 if chibi else 5.6
    foot = GROUND - 1.6

    # --- tail (behind body), drawn along a curve
    r.parts.extend(tail_parts(bx, brx, by, tail))

    # --- far legs (behind body), one light step darker
    lc = foot - leg_len / 2 - 1.0
    # Staggered from the near legs, so all four legs read at 1x.
    # Legs stand in pairs: each far leg peeks out from behind its near leg, in shadow.
    P(Ell("legFB", bx - 4.4, lc, 2.3, leg_len, "cream", "legFB", rz=2.5, cz=-3, far=True))
    P(Ell("pawFB", bx - 3.5, foot, 2.8, 1.9, "cream", "legFB", rz=2.5, cz=-2.5, far=True))
    P(Ell("legFF", bx + 7.0, lc, 2.3, leg_len, "cream", "legFF", rz=2.5, cz=-3, far=True))
    P(Ell("pawFF", bx + 7.8, foot, 2.8, 1.9, "cream", "legFF", rz=2.5, cz=-2.5, far=True))

    # --- body: short and round
    P(Ell("body", bx, by, brx, bry, "black", "body", rz=9, cz=0))
    P(Ell("rump", bx - brx + 4.0, by + 1.0, 5.8, 6.4, "black", "body", rz=7, cz=0.5, fluff=(0.3, 6, 0, 100, 230)))
    Pa(Paint("cream", ("rump",), ell=(bx - brx + 2.5, by + 6.5, 3.5, 2.2, 0)))  # white rump feathering

    # --- near legs: chunky, white socks, big paws
    P(Ell("legNB", bx - 8.2, lc, 2.6, leg_len, "cream", "legNB", rz=3, cz=3.5))
    P(Ell("pawNB", bx - 7.3, foot, 3.2, 2.0, "cream", "legNB", rz=3, cz=4))
    # near thigh: black "trousers" with a fluffy back edge, part of the body
    P(Ell("thighN", bx - 8.0, by + 3.2, 4.6, 5.2, "black", "body", rz=6, cz=2.5, fluff=(0.3, 6, 0, 90, 230)))
    P(Ell("legNF", bx + 10.6, lc, 2.6, leg_len, "cream", "legNF", rz=3, cz=4, fluff=(0.35, 6, 0, 150, 210)))
    P(Ell("pawNF", bx + 11.6, foot, 3.2, 2.0, "cream", "legNF", rz=3, cz=4.5))

    # --- chest ruff: the big white fluffy bib
    P(Ell("chest", bx + 9.5, by - 3.0, 6.6, 7.4, "cream", "chest", rz=9, cz=2.5, fluff=(0.28, 6, 15, 0, 190)))

    # --- bandana (accent), a soft triangle under the chin
    if not pup:  # the bandana is Moss's; the pup has a plain fluffy bib
        Pa(Paint("accent", ("chest",), poly=[(bx + 3.5, by - 8.5), (bx + 15.5, by - 7.0), (bx + 12.0, by - 3.5), (bx + 9.5, by + 1.0)]))

    # --- ears: soft, semi-erect, tips folding forward
    eL = (hx - hrx * 0.52, hy - hry * 0.78)
    eR = (hx + hrx * 0.38, hy - hry * 0.86)
    P(Ell("earL", eL[0], eL[1] - 3.0, 3.2, 4.6, "black", "earL", rz=2, cz=-1, ang=-22, far=True))
    P(Ell("earLtip", eL[0] - 2.0, eL[1] - 6.8, 2.2, 1.7, "black", "earL", rz=2, cz=-0.5, ang=-50, far=True))
    P(Ell("earR", eR[0], eR[1] - 3.0, 3.2, 4.6, "black", "earR", rz=2, cz=-1, ang=20))
    P(Ell("earRtip", eR[0] + 2.4, eR[1] - 6.6, 2.3, 1.7, "black", "earR", rz=2, cz=-0.5, ang=45))
    Pa(Paint("pink", ("earR",), ell=(eR[0] + 0.2, eR[1] - 2.2, 1.2, 2.6, 20)))

    # --- head: round skull, fluffy cheeks, short muzzle toward the viewer
    P(Ell("head", hx, hy, hrx, hry, "black", "head", rz=9, cz=2))
    P(Ell("cheek", hx - 2.0, hy + 4.2 * hs, 8.6 * hs, 4.6 * hs, "black", "head", rz=7, cz=2.5, fluff=(0.25, 6, 0, 30, 170)))
    mx, my = hx + 6.8 * hs, hy + 3.6 * hs
    mrx, mry = 5.2 * hs, 3.2 * hs
    P(Ell("muzzle", mx, my, mrx, mry, "cream", "head", rz=5, cz=9))
    # blaze: a white stripe from the muzzle up between the eyes
    Pa(Paint("cream", ("head",), ell=(hx + 2.9 * hs, hy - 3.2 * hs, 1.5 * hs, 6.6 * hs, 8)))
    # white bridge of the nose, so the nose reads on cream
    Pa(Paint("cream", ("head",), ell=(mx - 0.5, my - 2.6 * hs, 4.8 * hs, 2.6 * hs, 0)))
    # white chin and lower cheeks into the bib
    Pa(Paint("cream", ("cheek", "head"), ell=(hx + 3.0 * hs, hy + 6.6 * hs, 6.0 * hs, 2.8 * hs, 0)))

    # --- face decals: two eyes for the three-quarter face
    d = r.decals
    big = chibi
    def eye(x, y, w, h, rim):
        # warm brown iris at the bottom, dark pupil, one white shine
        for yy in range(h):
            for xx in range(w):
                d[(x + xx, y + yy)] = "iris" if yy == h - 1 else "eye"
        d[(x, y)] = "shine"
        if rim:  # a soft lighter lid line so the eye reads on the black coat
            for xx in range(-1, w + 1):
                d.setdefault((x + xx, y - 1), "lid")
    nlx, nly = round(hx - 1.6 * hs), round(hy - 1.2 * hs)
    eye(nlx, nly, 3 if big else 2, 4 if big else 3, rim=True)
    frx, fry = round(hx + 4.4 * hs), round(hy - 1.2 * hs)
    eye(frx, fry, 2, 3 if big else 2, rim=False)
    # nose: a soft dark button that sits on the tip of the muzzle
    ny_ = round(my - mry) + 1
    v = (ny_ + 1.5 - my) / mry
    tip = math.floor(mx + mrx * math.sqrt(max(0.0, 1 - v * v)) - 0.5)
    for (x, y) in [(tip - 3, ny_), (tip - 2, ny_), (tip - 1, ny_), (tip, ny_),
                   (tip - 2, ny_ + 1), (tip - 1, ny_ + 1), (tip, ny_ + 1), (tip - 1, ny_ + 2)]:
        d[(x, y)] = "nose"
    d[(tip - 3, ny_)] = "noseshine"
    # a small "w" smile and a pink tongue blep
    sy = ny_ + 4
    for (x, y) in [(tip - 1, sy - 1), (tip - 2, sy), (tip - 3, sy - 1), (tip - 4, sy), (tip - 5, sy - 1)]:
        d[(x, y)] = "mouth"
    d[(tip - 3, sy)] = "tongue"
    d[(tip - 3, sy + 1)] = "tongue"
    d[(tip - 2, sy + 1)] = "tonguedk"
    return r


def scale_rig(r: Rig, s: float, ax: float = 32.0, ay: float = GROUND) -> Rig:
    """Shrink a rig toward a point on the ground (for the pup). Decals snap to the
    nearest pixel; shines win over the pixels they share a cell with."""
    def tx(x):
        return ax + (x - ax) * s

    def ty(y):
        return ay + (y - ay) * s

    out = Rig()
    for p in r.parts:
        out.parts.append(Ell(p.name, tx(p.cx), ty(p.cy), p.rx * s, p.ry * s, p.zone, p.group, p.rz * s, p.cz * s,
                             p.ang, p.fluff, p.far))
    for pt in r.paints:
        if pt.ell:
            cx, cy, rx, ry, ang = pt.ell
            out.paints.append(Paint(pt.zone, pt.onto, ell=(tx(cx), ty(cy), rx * s, ry * s, ang)))
        else:
            out.paints.append(Paint(pt.zone, pt.onto, poly=[(tx(x), ty(y)) for x, y in pt.poly]))
    late = ("shine", "noseshine", "tongue")
    for (x, y), k in sorted(r.decals.items(), key=lambda kv: kv[1] in late):
        out.decals[(math.floor(tx(x + 0.5)), math.floor(ty(y + 0.5)))] = k
    return out


def sheep(face: str = "cream") -> Rig:
    """A round cloud of curls on short stubby legs, a small face peeking out.
    face: 'cream' or 'black' (the classic Borders sheep). Faces left."""
    r = Rig()
    P, Pa = r.parts.append, r.paints.append
    bcx, bcy, brx, bry = 33.0, 32.0, 13.0, 9.6
    # short stubby legs, mostly under the wool
    P(Ell("legFF", 24.0, 46.0, 1.2, 2.6, "black", "legFF", rz=1.5, cz=-4, far=True))
    P(Ell("legFB", 40.5, 46.0, 1.2, 2.6, "black", "legFB", rz=1.5, cz=-4, far=True))
    P(Ell("legNF", 27.5, 46.4, 1.3, 2.5, "black", "legNF", rz=1.5, cz=2))
    P(Ell("legNB", 37.5, 46.4, 1.3, 2.5, "black", "legNB", rz=1.5, cz=2))
    # the wool body, a ring of curls that makes the outline bumpy, then curls on the surface
    P(Ell("wool", bcx, bcy, brx, bry, "wool", "body", rz=10, cz=0))
    k = 0
    for i in range(14):
        t = 2 * math.pi * i / 14
        cx, cy = bcx + brx * 0.9 * math.cos(t), bcy + bry * 0.9 * math.sin(t)
        P(Ell(f"curl{k}", cx, cy, 3.6, 3.3, "wool", "body", rz=2.4, cz=1.0,
              fluff=(0.14, 7, k * 37, 0, 360), blend=(bcx, bcy, brx, bry, 0.3)))
        k += 1
    for row, cy in enumerate((26.0, 30.5, 35.0)):
        off = 0 if row % 2 == 0 else 2.7
        for cx in [23.5 + off + i * 5.4 for i in range(4)]:
            u, v = (cx - bcx) / brx, (cy - bcy) / bry
            surf = 10 * math.sqrt(max(0.0, 1 - min(u * u + v * v, 1)))
            P(Ell(f"curl{k}", cx, cy, 3.4, 3.1, "wool", "body", rz=2.2, cz=surf - 0.5,
                  fluff=(0.14, 7, k * 37, 0, 360), blend=(bcx, bcy, brx, bry, 0.3)))
            k += 1
    # head: a small face peeking out of the wool, with a woolly topknot
    zone = "black" if face == "black" else "cream"
    P(Ell("earF", 21.5, 27.0, 2.8, 1.5, "black" if face == "black" else "cream", "earF", rz=1, cz=10, ang=-20, far=True))
    P(Ell("face", 15.5, 31.5, 4.6, 5.4, zone, "head", rz=6, cz=13, ang=10))
    P(Ell("earN", 10.0, 28.5, 3.0, 1.6, "black" if face == "black" else "cream", "earN", rz=1, cz=14, ang=25))
    Pa(Paint("pink", ("earN",), ell=(9.6, 28.6, 1.6, 0.7, 25)))
    P(Ell("topknot", 16.5, 26.0, 4.0, 2.8, "wool", "head", rz=3, cz=16, fluff=(0.22, 8, 0, 0, 360)))
    d = r.decals
    # big eyes with a shine (an iris ring on the black face so they read)
    for (x, y) in [(13, 30), (14, 30), (13, 31), (14, 31), (13, 32), (14, 32)]:
        d[(x, y)] = "eye"
    for (x, y) in [(17, 30), (18, 30), (17, 31), (18, 31)]:
        d[(x, y)] = "eye"
    if face == "black":
        d[(13, 32)] = d[(14, 32)] = "iris"
        d[(17, 31)] = d[(18, 31)] = "iris"
    d[(13, 30)] = "shine"
    d[(17, 30)] = "shine"
    # a tiny nose and a soft "w" mouth
    d[(15, 34)] = "mouth" if face == "cream" else "lid"
    d[(14, 35)] = "mouth" if face == "cream" else "lid"
    d[(16, 35)] = "mouth" if face == "cream" else "lid"
    return r


def render(rig: Rig, pal: dict, accent: list, silhouette=False) -> Image.Image:
    zone_of = [[None] * W for _ in range(H)]
    part_of = [[None] * W for _ in range(H)]
    z_of = [[-1e9] * W for _ in range(H)]
    n_of = [[None] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            px, py = x + 0.5, y + 0.5
            for p in rig.parts:
                h = p.hit(px, py)
                if h and h[0] > z_of[y][x]:
                    z_of[y][x], n_of[y][x], part_of[y][x], zone_of[y][x] = h[0], h[1], p, p.zone
            p = part_of[y][x]
            if p:
                for pt in rig.paints:
                    if p.name in pt.onto and pt.covers(px, py):
                        zone_of[y][x] = pt.zone

    ramps = {
        "black": pal["coat black"],          # outline, shadow, base, light
        "cream": pal["coat cream"],
        "pink": [pal["tongue"][0], pal["tongue"][1], pal["tongue"][2], pal["tongue"][2]],
        "accent": [accent[0], accent[0], accent[1], accent[2]],
        "wool": [pal["coat cream"][0], pal["wool"][0], pal["wool"][1], pal["wool"][2]],
    }
    idx = [[None] * W for _ in range(H)]  # (zone, step)
    for y in range(H):
        for x in range(W):
            p = part_of[y][x]
            if not p:
                continue
            n = n_of[y][x]
            i = n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2]
            step = 3 if i > 0.72 else 2 if i > 0.18 else 1
            if p.far:
                # far legs sit in shadow; far ears one step darker
                step = 1 if p.zone == "cream" else max(1, step - 1)
            idx[y][x] = (zone_of[y][x], step)

    # selective inner lines: where a part sits clearly behind a different group
    lines = set()
    for y in range(H):
        for x in range(W):
            p = part_of[y][x]
            if not p:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and part_of[yy][xx]:
                    q = part_of[yy][xx]
                    behind = q.group != p.group and z_of[yy][xx] - z_of[y][x] > 3.5
                    tail_edge = p.group == "tail" and q.group != "tail"  # keep the tail readable against the body
                    if behind or tail_edge:
                        lines.add((x, y))
    for (x, y) in lines:
        zn, _ = idx[y][x]
        idx[y][x] = (zn, 0)

    # cleanup: a lone pixel that differs from all 4 neighbours takes the majority colour
    for _ in range(2):
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                c = idx[y][x]
                if not c:
                    continue
                nb = [idx[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                if all(v != c for v in nb):
                    best = max(set(v for v in nb if v), key=lambda v: nb.count(v), default=None)
                    if best and nb.count(best) >= 3:
                        idx[y][x] = best

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()

    def hexrgb(h):
        h = h.lstrip("#")
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)

    for y in range(H):
        for x in range(W):
            if idx[y][x]:
                zn, st = idx[y][x]
                px[x, y] = hexrgb(ramps[zn][st])
    if not silhouette:
        face = {
            "eye": pal["eye, nose"][0], "shine": pal["eye, nose"][2], "nose": pal["eye, nose"][1],
            "noseshine": pal["coat black"][3], "mouth": pal["coat cream"][0],
            "tongue": pal["tongue"][1], "tonguedk": pal["tongue"][0],
            "iris": pal["wood"][1], "lid": pal["coat black"][3],
        }
        for (x, y), k in rig.decals.items():
            if 0 <= x < W and 0 <= y < H:
                px[x, y] = hexrgb(face[k])

    # external coloured outline (4-neighbour, so corners stay soft)
    out = img.copy()
    op = out.load()
    for y in range(H):
        for x in range(W):
            if idx[y][x]:
                continue
            nbz = [idx[y + dy][x + dx][0] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                   if 0 <= x + dx < W and 0 <= y + dy < H and idx[y + dy][x + dx]]
            if nbz:
                zn = "black" if "black" in nbz else nbz[0]
                op[x, y] = hexrgb(ramps[zn][0])
    if silhouette:
        sp = out.load()
        for y in range(H):
            for x in range(W):
                if sp[x, y][3]:
                    sp[x, y] = hexrgb("#2a2326")
    return out


def zoom(img, s):
    return img.resize((img.width * s, img.height * s), Image.NEAREST)
