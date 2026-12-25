"""Core pixel tools for the GYSA world: palette, shapes, cel shading, outlines.

Everything is our own geometry. A Canvas holds palette indices (0 = clear), so
time-of-day swaps are plain index remaps. Shapes are sampled at pixel centres,
never anti-aliased. Light comes from the upper left.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image

LIGHT = np.array([-0.35, -0.8, 0.5])
LIGHT = LIGHT / np.linalg.norm(LIGHT)

# --- palette ---------------------------------------------------------------
# Golden meadow ramps (dark to light), as approved.
GM = {
    "coat": ["#231c22", "#2e2630", "#3b3340", "#5a5060"],
    "cream": ["#b89f86", "#e4d2bd", "#fbf1e2", "#fffaf2"],
    "pink": ["#c94f7c", "#ff6da8", "#ffb3cf"],
    "eye": ["#1a1418", "#241c20", "#ffffff"],
    "field": ["#3e6b3a", "#5c8f45", "#8bb85a", "#c4dd84"],
    "sky": ["#8fc3e6", "#b9dcf0", "#ffe0b8", "#fff4dc"],
    "wool": ["#c9bfb4", "#ece6dd", "#fffdf8"],
    "wood": ["#6b4630", "#96673f", "#c0905a"],
    "red": ["#9e2f2b", "#d9473b", "#ff8c6e"],
}
# Colours added on purpose for the world, each one extends a ramp.
ADDED = {
    "wood outline": ["#4a3026"],
    "roof outline": ["#6e2228"],
    "grass outline": ["#2f5233"],
    "far haze": ["#7fa9a0", "#97c0b0", "#b0d6c0"],
    "sun yellow": ["#d98f2e", "#ffc94d", "#ffe89a"],
    "water outline": ["#5e94c4"],
    "window glass": ["#55698a", "#a8bfd6"],
    "cloud shade": ["#9fc0da", "#d4e5ef"],
}

PAL = [None]
for _ramp in list(GM.values()) + list(ADDED.values()):
    for _h in _ramp:
        if _h not in PAL:
            PAL.append(_h)
IDX = {h: i for i, h in enumerate(PAL) if h}


def rgb(h: str) -> tuple:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexc(c) -> str:
    return "#%02x%02x%02x" % tuple(int(max(0, min(255, round(v)))) for v in c[:3])


# Ramps used for drawing: [outline, shadow, base, light]
R = {
    "wood": ["#4a3026", "#6b4630", "#96673f", "#c0905a"],
    "red": ["#6e2228", "#9e2f2b", "#d9473b", "#ff8c6e"],
    "cream": ["#b89f86", "#e4d2bd", "#fbf1e2", "#fffaf2"],
    "wool": ["#b89f86", "#c9bfb4", "#ece6dd", "#fffdf8"],
    "grass": ["#2f5233", "#3e6b3a", "#5c8f45", "#8bb85a"],
    "meadow": ["#3e6b3a", "#5c8f45", "#8bb85a", "#c4dd84"],
    "haze": ["#7fa9a0", "#7fa9a0", "#97c0b0", "#b0d6c0"],
    "sun": ["#d98f2e", "#ffc94d", "#ffc94d", "#ffe89a"],
    "water": ["#5e94c4", "#8fc3e6", "#8fc3e6", "#b9dcf0"],
    "cloud": ["#9fc0da", "#d4e5ef", "#fffdf8", "#ffffff"],
    "pink": ["#c94f7c", "#ff6da8", "#ff6da8", "#ffb3cf"],
    "coat": ["#231c22", "#2e2630", "#3b3340", "#5a5060"],
    "moon": ["#e4d2bd", "#fbf1e2", "#fffaf2", "#ffffff"],
}


# --- canvas ----------------------------------------------------------------
class Canvas:
    def __init__(self, w: int, h: int, wrap: bool = False):
        self.w, self.h, self.wrap = w, h, wrap
        self.a = np.zeros((h, w), np.int16)
        ys, xs = np.mgrid[0:h, 0:w]
        self.X = xs + 0.5
        self.Y = ys + 0.5
        self.anchor = None

    def dx(self, cx):
        d = self.X - cx
        if self.wrap:
            d = (d + self.w / 2) % self.w - self.w / 2
        return d

    def put(self, x, y, col):
        if self.wrap:
            x %= self.w
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[y, x] = IDX[col] if col else 0

    def get(self, x, y):
        if self.wrap:
            x %= self.w
        if 0 <= x < self.w and 0 <= y < self.h:
            return PAL[self.a[y, x]]
        return None

    def mask_of(self, cols):
        ids = [IDX[c] for c in cols]
        return np.isin(self.a, ids)

    def image(self, remap: dict | None = None) -> Image.Image:
        lut = np.zeros((len(PAL), 4), np.uint8)
        for i, h in enumerate(PAL):
            if h:
                hh = remap.get(h, h) if remap else h
                lut[i] = rgb(hh) + (255,)
        return Image.fromarray(lut[self.a], "RGBA")


def roll(m, dx, dy, wrap):
    """Shift a mask; x wraps on tileable canvases, y never wraps."""
    out = np.zeros_like(m)
    h, w = m.shape
    if wrap:
        m = np.roll(m, dx, axis=1)
        dx = 0
    ys = slice(max(dy, 0), h + min(dy, 0))
    yd = slice(max(-dy, 0), h + min(-dy, 0))
    xs = slice(max(dx, 0), w + min(dx, 0))
    xd = slice(max(-dx, 0), w + min(-dx, 0))
    out[ys, xs] = m[yd, xd]
    return out


N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def dilate4(m, wrap=False):
    out = m.copy()
    for dx, dy in N4:
        out |= roll(m, dx, dy, wrap)
    return out


def clean_steps(mask, steps, wrap=False, passes=2):
    """A lone shading pixel that differs from all 4 neighbours takes the majority."""
    s = steps.copy()
    for _ in range(passes):
        nb = [np.where(roll(mask, dx, dy, wrap), roll(s, dx, dy, wrap), -9) for dx, dy in N4]
        nb = np.stack(nb)
        lone = mask & np.all(nb != s, axis=0)
        if not lone.any():
            break
        for v in range(4):
            cnt = (nb == v).sum(axis=0)
            fix = lone & (cnt >= 3)
            s[fix] = v
    return s


# --- shapes ----------------------------------------------------------------
def ell(c: Canvas, cx, cy, rx, ry, ang=0.0):
    dx, dy = c.dx(cx), c.Y - cy
    a = math.radians(ang)
    lx = dx * math.cos(a) + dy * math.sin(a)
    ly = -dx * math.sin(a) + dy * math.cos(a)
    u, v = lx / rx, ly / ry
    return (u * u + v * v) <= 1.0, u, v


def ell_normal(u, v, rx, ry, rz, ang=0.0):
    d2 = np.minimum(u * u + v * v, 1.0)
    w = np.sqrt(np.maximum(0.0, 1.0 - d2))
    nx, ny, nz = u / rx, v / ry, np.maximum(w, 0.15) / rz
    a = math.radians(ang)
    sx = nx * math.cos(a) - ny * math.sin(a)
    sy = nx * math.sin(a) + ny * math.cos(a)
    n = np.sqrt(sx * sx + sy * sy + nz * nz)
    return sx / n, sy / n, nz / n


def light_steps(nx, ny, nz, hi=0.72, lo=0.18):
    i = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
    return np.where(i > hi, 3, np.where(i > lo, 2, 1))


def rect(c: Canvas, x0, y0, x1, y1):
    """Pixel rect, x0..x1 and y0..y1 inclusive. Returns mask and u, v in -1..1."""
    xs = c.X - 0.5
    ys = c.Y - 0.5
    if c.wrap:
        xs = (xs - x0) % c.w + x0
    m = (xs >= x0) & (xs <= x1) & (ys >= y0) & (ys <= y1)
    u = (xs - (x0 + x1) / 2) / max(0.5, (x1 - x0) / 2 + 0.5)
    v = (ys - (y0 + y1) / 2) / max(0.5, (y1 - y0) / 2 + 0.5)
    return m, u, v


def poly(c: Canvas, pts):
    m = np.zeros((c.h, c.w), bool)
    X, Y = c.X, c.Y
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]
        xj, yj = pts[j]
        with np.errstate(divide="ignore", invalid="ignore"):
            cond = ((yi > Y) != (yj > Y)) & (X < (xj - xi) * (Y - yi) / (yj - yi + 1e-12) + xi)
        m ^= cond
        j = i
    return m


def blob(c: Canvas, parts, hi=0.72, lo=0.18):
    """Union of ellipsoids [(cx, cy, rx, ry, rz, cz)], shaded by the frontmost one."""
    zbest = np.full((c.h, c.w), -1e9)
    steps = np.zeros((c.h, c.w), np.int16)
    mask = np.zeros((c.h, c.w), bool)
    for p in parts:
        cx, cy, rx, ry, rz, cz = p[:6]
        m, u, v = ell(c, cx, cy, rx, ry)
        w = np.sqrt(np.maximum(0.0, 1 - np.minimum(u * u + v * v, 1)))
        z = cz + rz * w
        win = m & (z > zbest)
        nx, ny, nz = ell_normal(u, v, rx, ry, rz)
        st = light_steps(nx, ny, nz, hi, lo)
        steps[win] = st[win]
        zbest[win] = z[win]
        mask |= m
    return mask, steps


def paint(c: Canvas, mask, ramp, steps=2, outline=True, clean=True, only_clear=False):
    """Draw a mask in a ramp: sticker outline first (4-neighbour), then the cel tones."""
    if np.isscalar(steps):
        steps = np.full((c.h, c.w), steps, np.int16)
    if clean:
        steps = clean_steps(mask, steps, c.wrap)
    if outline:
        ring = dilate4(mask, c.wrap) & ~mask
        if only_clear:
            ring &= c.a == 0
        c.a[ring] = IDX[ramp[0]]
    for s in range(4):
        c.a[mask & (steps == s)] = IDX[ramp[s]]
    return mask


def stair(x0, y0, length, rise_every, direction=1, thick=1, dx=1):
    """A clean stair line: moves dx in x each step and +-1 in y every `rise_every` steps."""
    pts = []
    for i in range(length):
        x = x0 + i * dx
        y = y0 + direction * (i // rise_every)
        for t in range(thick):
            pts.append((x, y + t))
    return pts


def pts_mask(c: Canvas, pts):
    m = np.zeros((c.h, c.w), bool)
    for x, y in pts:
        if c.wrap:
            x %= c.w
        if 0 <= x < c.w and 0 <= y < c.h:
            m[y, x] = True
    return m


def ascii_sprite(rows, legend, wrap=False) -> Canvas:
    h, w = len(rows), max(len(r) for r in rows)
    c = Canvas(w, h, wrap)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in legend and legend[ch]:
                c.put(x, y, legend[ch])
    return c


def trim(c: Canvas):
    """Trim to opaque bounds. Returns (canvas, (ox, oy)) with the offset removed."""
    ys, xs = np.nonzero(c.a)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    t = Canvas(int(x1 - x0 + 1), int(y1 - y0 + 1))
    t.a = c.a[y0:y1 + 1, x0:x1 + 1].copy()
    if c.anchor is not None:
        t.anchor = (int(c.anchor[0] - x0), int(c.anchor[1] - y0))
    return t, (int(x0), int(y0))


def blit(dst: Canvas, src: Canvas, x, y):
    """Paste src at (x, y): opaque pixels win."""
    for yy in range(src.h):
        ty = y + yy
        if not 0 <= ty < dst.h:
            continue
        for xx in range(src.w):
            v = src.a[yy, xx]
            if v:
                tx = x + xx
                if dst.wrap:
                    tx %= dst.w
                if 0 <= tx < dst.w:
                    dst.a[ty, tx] = v


def isolated(img: Image.Image):
    """Opaque pixels whose colour differs from all 8 neighbours (orphans)."""
    a = np.array(img.convert("RGBA")).astype(np.int32)
    key = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
    key = np.where(a[..., 3] > 0, key, -1)
    h, w = key.shape
    pad = np.pad(key, 1, constant_values=-1)
    same = np.zeros((h, w), bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx or dy:
                same |= pad[1 + dy:1 + dy + h, 1 + dx:1 + dx + w] == key
    ys, xs = np.nonzero((key >= 0) & ~same)
    return list(zip(xs.tolist(), ys.tolist()))


def fix_orphans(c: Canvas, keep=(), passes=3):
    """Give each orphan pixel (unlike all 8 neighbours) the most common colour of
    its 4 neighbours. Pixels listed in `keep` (x, y) are deliberate details."""
    keep = set(keep)
    for _ in range(passes):
        a = c.a
        h, w = a.shape
        if c.wrap:
            pad = np.pad(a, ((1, 1), (0, 0)), constant_values=0)
            pad = np.concatenate([pad[:, -1:], pad, pad[:, :1]], axis=1)
        else:
            pad = np.pad(a, 1, constant_values=0)
        same = np.zeros((h, w), bool)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx or dy:
                    same |= pad[1 + dy:1 + dy + h, 1 + dx:1 + dx + w] == a
        ys, xs = np.nonzero((a > 0) & ~same)
        changed = False
        for x, y in zip(xs.tolist(), ys.tolist()):
            if (x, y) in keep:
                continue
            nb = [pad[1 + y + dy, 1 + x + dx] for dx, dy in N4]
            best = max(set(nb), key=lambda v: (nb.count(v), v))
            c.a[y, x] = best
            changed = True
        if not changed:
            break


def zoom(img: Image.Image, s: int) -> Image.Image:
    return img.resize((img.width * s, img.height * s), Image.NEAREST)
