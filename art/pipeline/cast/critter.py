"""The drawing tool for every character after Moss: soft shapes in, clean pixels out.

A part is a few smooth shapes with one colour ramp. It is shaded as a round body with light from the upper
left, in flat steps, then sampled to whole pixels. The outline is a dark tone of the part's own colour.
Faces are not made of shapes: they are placed pixel by pixel.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image
from scipy import ndimage

SS = 8


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


class Shape:
    """A soft outline in pixel units. Each method adds to it; `cut` takes away.
    Each piece is worked out only in the window it covers: that makes a frame take a tenth of the time."""

    def __init__(self, w, h, back=(1.0, 0.0, 0.0, 0.0, 1.0, 0.0)):
        """back: from the picture to the part's own place, when the part is moved, turned or squashed."""
        self.w, self.h, self.back = w, h, back
        self.m = np.zeros((h * SS, w * SS), bool)

    def window(self, x0, y0, x1, y1):
        """The part of the picture that holds this box: (where, x, y), or None outside the picture."""
        a, b, c, d, e, f = self.back
        det = a * e - b * d
        xs, ys = [], []
        for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            u, v = x - c, y - f
            xs.append((e * u - b * v) / det)
            ys.append((a * v - d * u) / det)
        i0, i1 = max(0, int(min(xs) * SS) - 2), min(self.w * SS, int(max(xs) * SS) + 3)
        j0, j1 = max(0, int(min(ys) * SS) - 2), min(self.h * SS, int(max(ys) * SS) + 3)
        if i0 >= i1 or j0 >= j1:
            return None
        x = (np.arange(i0, i1)[None, :] + .5) / SS
        y = (np.arange(j0, j1)[:, None] + .5) / SS
        return (slice(j0, j1), slice(i0, i1)), a * x + b * y + c, d * x + e * y + f

    def oval(self, cx, cy, rx, ry, turn=0.0):
        r = max(rx, ry)
        win = self.window(cx - r, cy - r, cx + r, cy + r)
        if win:
            at, x, y = win
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            dx, dy = x - cx, y - cy
            self.m[at] |= ((dx * c + dy * s) / rx) ** 2 + ((-dx * s + dy * c) / ry) ** 2 <= 1
        return self

    def limb(self, pts, radii):
        """A soft tube through the points; the radius goes along."""
        pts, radii = smooth(pts, radii)
        for (ax, ay), (bx, by), ra, rb in zip(pts, pts[1:], radii, radii[1:]):
            r = max(ra, rb)
            win = self.window(min(ax, bx) - r, min(ay, by) - r, max(ax, bx) + r, max(ay, by) + r)
            if not win:
                continue
            at, x, y = win
            dx, dy = bx - ax, by - ay
            t = np.clip(((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)
            self.m[at] |= (x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2 <= (ra + (rb - ra) * t) ** 2
        return self

    def poly(self, pts, round_=0.0):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        win = self.window(min(xs) - 1, min(ys) - 1, max(xs) + 1, max(ys) + 1)
        if not win:
            return self
        at, x, y = win
        inside = np.zeros(np.broadcast_shapes(x.shape, y.shape), bool)
        n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            inside ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
        if round_:  # rounds the corners off
            r = round_
            inner = ndimage.distance_transform_edt(inside) > r * SS
            inside = ndimage.distance_transform_edt(~inner) <= r * SS if inner.any() else np.zeros_like(inside)
        self.m[at] |= inside
        return self

    def cut(self, other):
        self.m &= ~other.m
        return self

    def keep(self, other):
        self.m &= other.m
        return self


def smooth(pts, radii, steps=8):
    """Catmull-Rom through the points."""
    p = [np.array(q, float) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    r = [radii[0]] + list(radii) + [radii[-1]]
    out, rad = [], []
    for i in range(1, len(p) - 2):
        for k in range(steps):
            t = k / steps
            a, b, c, d = p[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
            rad.append(r[i] + (r[i + 1] - r[i]) * t)
    out.append(p[-2])
    rad.append(r[-2])
    return [tuple(q) for q in out], rad


def then(first, second):
    """One move after another, as one."""
    if second is None:
        return first
    a, b, c, d, e, f = second
    p, q, r, s, t, u = first
    return a * p + b * s, a * q + b * t, a * r + b * u + c, d * p + e * s, d * q + e * t, d * r + e * u + f


class Drawing:
    def __init__(self, w=80, h=64):
        self.w, self.h = w, h
        self.px = np.zeros((h, w, 4), np.uint8)
        self.owner = np.zeros((h, w), int)
        self.n = 0
        self.world = None
        self.move()

    def move(self, dx=0, dy=0, deg=0.0, about=(0, 0), sx=1.0, sy=1.0):
        """Everything drawn from now on is moved by whole pixels, and turned and squashed about a joint."""
        self.dx, self.dy = int(round(dx)), int(round(dy))
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        ax, ay = about
        # p' = about + turn(scale(p - about)) + d, and then the turn of the whole animal, if it is in the air
        a, b, d, e = c * sx, -s * sy, s * sx, c * sy
        self.there = then((a, b, ax + self.dx - a * ax - b * ay, d, e, ay + self.dy - d * ax - e * ay), self.world)
        a, b, x, d, e, y = self.there
        det = a * e - b * d
        self.back = (e / det, -b / det, (b * y - e * x) / det, -d / det, a / det, (d * x - a * y) / det)
        if self.world is None and (deg, sx, sy) == (0.0, 1.0, 1.0):
            self.back = (1, 0, -self.dx, 0, 1, -self.dy)

    def whole(self, deg, about, dx=0.0, dy=0.0):
        """Turns all that is drawn from now on about one point, and moves it: a leap."""
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        ax, ay = about
        self.world = (c, -s, ax + round(dx) - c * ax + s * ay, s, c, ay + round(dy) - s * ax - c * ay)

    def spot(self, x, y):
        """Where a point of the part is in the picture."""
        a, b, c, d, e, f = self.there
        return a * x + b * y + c, d * x + e * y + f

    def shape(self):
        return Shape(self.w, self.h, self.back)

    def part(self, shape, ramp, light=.62, dark=-.12, depth=1.0, line=True, seam=True, on=None):
        """ramp: (outline, shadow, base, light). `depth` is how round it is; `on` keeps it inside earlier parts."""
        full = shape.m
        cover = full.reshape(self.h, SS, self.w, SS).mean((1, 3))
        solid = cover >= .5
        if on is not None:
            solid &= np.isin(self.owner, on)
        if not solid.any():
            self.n += 1
            return self.n
        ys, xs = np.where(full.any(1))[0], np.where(full.any(0))[0]
        y0, y1 = max(0, ys[0] // SS - 3), min(self.h, ys[-1] // SS + 4)
        x0, x1 = max(0, xs[0] // SS - 3), min(self.w, xs[-1] // SS + 4)
        m = full[y0 * SS:y1 * SS, x0 * SS:x1 * SS]
        d = ndimage.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] / SS
        top = max(d.max(), 1e-6)
        z = np.sqrt(np.clip(1 - (1 - np.clip(d / top, 0, 1)) ** 2, 0, 1)) * top * depth
        z = ndimage.gaussian_filter(z, SS * .8)
        gy, gx = np.gradient(z, 1 / SS)
        n = np.sqrt(gx ** 2 + gy ** 2 + 1)
        lit = (gx * .5 + gy * .72 + .48) / n  # the light comes from the upper left, and a little from the front
        lit = np.where(m, lit, np.nan)
        with np.errstate(all="ignore"):
            lit = np.nanmean(np.nanmean(lit.reshape(y1 - y0, SS, x1 - x0, SS), 3), 1)
        whole = np.zeros((self.h, self.w))
        whole[y0:y1, x0:x1] = np.nan_to_num(lit)
        lit = whole
        o, s, b, l = (rgb(c) for c in ramp)
        self.n += 1
        # no single loose pixels between two tones
        key = np.where(lit > light, 2, np.where(lit < dark, 0, 1))
        for _ in range(2):
            for v in (0, 2):
                k = (key == v) & solid
                near = ndimage.convolve(k.astype(int), np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]]), mode="constant")
                key[k & (near <= 1)] = 1
        tone = np.array([s, b, l], np.uint8)[key]
        under = self.owner.copy()
        self.px[solid, :3], self.px[solid, 3] = tone[solid], 255
        self.owner[solid] = self.n
        if line:
            edge = solid & ~ndimage.binary_erosion(solid, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]), border_value=0)
            if not seam:  # only against the empty background
                empty = ndimage.binary_dilation(under == 0, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & (ndimage.binary_dilation(~solid & (self.owner == 0), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])))
                edge &= empty
            self.px[edge, :3] = o
        return self.n

    def dots(self, rows, x, y, colours):
        """Hand-placed pixels: rows of letters, '.' leaves what is there. They move with the part and stay upright."""
        w, h = max(map(len, rows)), len(rows)
        cx, cy = self.spot(x + w / 2, y + h / 2)
        x, y = int(math.floor(cx - w / 2 + .5)), int(math.floor(cy - h / 2 + .5))
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != "." and 0 <= y + j < self.h and 0 <= x + i < self.w:
                    self.px[y + j, x + i] = (*rgb(colours[ch]), 255)

    def image(self):
        return Image.fromarray(self.px)


def turned(pts, about, deg):
    """The points turned about a joint; positive is clockwise on the screen."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    ax, ay = about
    return [(ax + (x - ax) * c - (y - ay) * s, ay + (x - ax) * s + (y - ay) * c) for x, y in pts]


def zoom(im, k):
    return im.resize((im.width * k, im.height * k), 0)
