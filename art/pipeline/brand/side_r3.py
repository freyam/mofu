"""Brand round 3: a simple side head for the logo. Few colours, big shapes, one clear silhouette.

Each head is a stack of smooth shapes, sampled to whole pixels, then finished with hand-placed pixels.
Run: uv run python pipeline/brand/side_r3.py <out folder>
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

INK, COAT, SHEEN = "#231c22", "#3b3340", "#5a5060"
CREAM, SHADE, WHITE = "#fbf1e2", "#e4d2bd", "#fffaf2"
RED, RED_D, RED_L = "#d9473b", "#9e2f2b", "#ff8c6e"
PINK, PINK_D = "#ff6da8", "#c94f7c"
EAR = "#ffb3cf"
SS = 16


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


class Pix:
    def __init__(self, w=32, h=32):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def _stamp(self, draw, colour, clip=None):
        m = Image.new("L", (self.w * SS, self.h * SS), 0)
        draw(ImageDraw.Draw(m))
        m = m.resize((self.w, self.h), Image.BOX)
        px, mp = self.im.load(), m.load()
        for y in range(self.h):
            for x in range(self.w):
                if mp[x, y] >= 128 and (clip is None or px[x, y] in clip):
                    px[x, y] = rgb(colour)

    def oval(self, cx, cy, rx, ry, colour, on=None):
        self._stamp(lambda d: d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill=255),
                    colour, on and {rgb(c) for c in on})

    def poly(self, pts, colour, on=None):
        self._stamp(lambda d: d.polygon([(x * SS, y * SS) for x, y in pts], fill=255), colour, on and {rgb(c) for c in on})

    def dots(self, pts, colour):
        for x, y in pts:
            self.im.putpixel((x, y), rgb(colour))


def eye(p, x, y, kind):
    if kind == "happy":  # a smile of the eye
        p.dots([(x, y + 1), (x + 1, y), (x + 2, y), (x + 3, y + 1)], WHITE)
    else:  # a big glossy eye on a soft brow patch
        p.oval(x + 1.5, y + 1.5, 2.1, 2.6, WHITE)
        p.oval(x + 1.9, y + 1.8, 1.5, 2.1, INK)
        p.dots([(x + 1, y + 0)], WHITE)


def head(eye_kind="happy", ear="fold", tongue=True, scarf=True, dy=0):
    """Profile, looks right. Without the scarf it sits lower and fills the square."""
    p = Pix()
    o = lambda cx, cy, *a, **k: p.oval(cx, cy + dy, *a, **k)  # noqa: E731
    g = lambda pts, *a, **k: p.poly([(x, y + dy) for x, y in pts], *a, **k)  # noqa: E731
    d = lambda pts, c: p.dots([(x, y + dy) for x, y in pts], c)  # noqa: E731
    if scarf:
        g([(4, 24), (21, 24), (20, 28), (13, 32), (11, 32), (4, 27.6)], RED)
        g([(13, 32), (20, 28), (21, 25.4), (17, 27), (11.6, 32)], RED_D)
        g([(4, 23), (21, 23), (21, 25), (4, 25)], RED_L)
    # far ear
    if ear == "fold":
        g([(16.6, 8), (17.6, 1.4), (20, 0.6), (23.4, 8)], INK)
        g([(17.6, 1), (20.4, 0.6), (23.4, 3.4), (23, 5), (20.4, 5)], INK)
    elif ear == "up":
        g([(17, 8), (20.6, 0.6), (23, 8)], INK)
    # skull, the dark far side of the face, then the blaze and the snout
    o(13, 14.6, 10.3, 10, COAT)
    g([(14, 4.6), (20.6, 5.2), (24.6, 9), (26, 15), (18, 16)], COAT)
    g([(17, 4.4), (19, 4.4), (20.4, 10), (22.6, 14.4), (24, 18), (17, 18), (17, 11)], CREAM)
    o(22.3, 18.4, 6, 4.5, CREAM)
    o(17.8, 19.7, 5.4, 4.9, CREAM)
    o(20, 23.2, 5.6, 1.5, SHADE, on=[CREAM])
    # a fluffy cheek at the back
    g([(3.4, 16), (3, 21), (5.6, 20.6), (5.6, 23), (10, 23.4), (9, 16)], COAT)
    # nose, mouth, tongue
    o(27.4, 16.4, 2, 1.6, INK)
    d([(26, 15)], SHEEN)
    if tongue:
        o(24, 22.6, 1.5, 2.2, PINK)
        d([(23, 21), (23, 22)], PINK_D)
    d([(26, 19), (25, 20), (24, 20), (23, 20), (22, 19)], INK)
    # near ear
    if ear == "fold":
        g([(4.4, 10), (5, 1.6), (8, 0.8), (13.6, 7)], COAT)
        g([(7, 8), (7, 4), (9, 4), (11, 6.6)], EAR)
        g([(4.8, 1), (8, 0.4), (12.6, 4.6), (8, 5.2), (6, 4)], INK)
    elif ear == "up":
        g([(4.6, 9), (7, 0.6), (13.4, 6)], COAT)
        g([(6.8, 7.4), (7.8, 3), (11, 6)], EAR)
    elif ear == "floppy":
        o(7, 12.2, 3.7, 6, INK)
        o(8.6, 7.6, 3.2, 2.2, INK)
    if eye_kind == "happy":
        d([(12, 14), (13, 13), (14, 13), (15, 14)], WHITE)
    elif eye_kind == "dot":
        o(14, 13.6, 1.6, 2.1, WHITE)
        o(14.5, 13.9, 1.1, 1.7, INK)
    return p.im


def tile(fill, dark, light, r=7):
    from icons_r2 import rounded
    return rounded(32, r, rgb(fill), rgb(dark), rgb(light))


def sticker(im, colour=WHITE):
    """The head with a cream rim, so it stands free on any background."""
    out = Image.new("RGBA", (im.width + 2, im.height + 2), (0, 0, 0, 0))
    a = im.getchannel("A")
    solid = Image.new("RGBA", im.size, rgb(colour))
    for dx in (0, 1, 2):
        for dy in (0, 1, 2):
            if (dx, dy) != (1, 1):
                out.paste(solid, (dx, dy), a)
    out.alpha_composite(im, (1, 1))
    return out


def mark(size=24):
    """One colour: the dark coat is solid, the cream face is open with a line round it, the eye is cut out."""
    k = size / 32
    big = head(tongue=False, scarf=False)
    p = Pix(size, size)
    P = lambda pts, c: p.poly([(x * k, y * k) for x, y in pts], c)  # noqa: E731
    O = lambda cx, cy, rx, ry, c: p.oval(cx * k, cy * k, rx * k, ry * k, c)  # noqa: E731
    line = 1 / k
    # the whole head, then the open face inside it, one pixel smaller
    O(13, 14.6, 10.4, 10.2, INK)
    P([(14, 4.6), (20.6, 5.2), (24.6, 9), (26, 15), (18, 16)], INK)
    O(22.3, 18.4, 6 + line * .3, 4.6 + line * .3, INK)
    O(17.8, 19.7, 5.6 + line * .4, 5 + line * .4, INK)
    P([(4.4, 10), (5, 0.8), (8, 0.4), (13.6, 7)], INK)
    P([(16.6, 8), (17.6, 0.8), (20.6, 0.6), (24.4, 4.4), (22, 8)], INK)
    P([(16.8, 3.6), (19.4, 3.6), (20.4, 10), (22.6, 14.4), (23, 18), (16.6, 18), (16.6, 11)], WHITE)
    O(22.3, 18.4, 6 - line * .7, 4.6 - line * .7, WHITE)
    O(17.8, 19.7, 5.6 - line * .6, 5 - line * .7, WHITE)
    O(27.2, 16.4, 2.1, 1.9, INK)
    if size == 24:
        p.dots([(9, 11), (10, 10), (11, 11)], WHITE)
    else:
        p.dots([(6, 7), (7, 7)], WHITE)
    # the scarf
    P([(4, 26), (20.4, 26), (12.4, 32.4)], INK)
    px = p.im.load()
    for y in range(size):
        for x in range(size):
            if px[x, y] == rgb(WHITE):
                px[x, y] = (0, 0, 0, 0)
    return p.im


def icon(kind):
    if kind == "sky":
        t = tile("#8fc3e6", "#5a8fc0", "#b9dcf0")
        im = head(dy=3)
    elif kind == "cream":
        t = tile("#fbf1e2", "#e4d2bd", "#fffaf2")
        im = head(dy=3)
    elif kind == "red":
        t = tile(RED, RED_D, RED_L)
        im = head(scarf=False, dy=4)
    elif kind == "green":
        t = tile("#8bb85a", "#5c8f45", "#c4dd84")
        im = head(dy=3)
    mask = t.getchannel("A")
    body = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    body.alpha_composite(im)
    body.putalpha(Image.composite(body.getchannel("A"), Image.new("L", (32, 32), 0), mask))
    t.alpha_composite(body)
    return t


def tint(im, colour):
    out = Image.new("RGBA", im.size, rgb(colour))
    out.putalpha(im.getchannel("A"))
    return out


def show(sheet, im, x, y, k):
    b = im.resize((im.width * k, im.height * k), 0)
    sheet.paste(b, (x, y), b)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    sheet = Image.new("RGB", (1100, 640), "#1e1e24")
    ImageDraw.Draw(sheet).rectangle([0, 320, 1100, 640], fill="#fbf1e2")
    for r, y in enumerate((10, 330)):
        for i, im in enumerate((icon("sky"), icon("red"), sticker(head()))):
            show(sheet, im, 10 + i * 270, y, 6)
            show(sheet, im, 10 + i * 270, y + 215, 2)
            show(sheet, im, 90 + i * 270, y + 215, 1)
        ink = "#d7d3da" if r == 0 else "#3b3340"
        show(sheet, tint(mark(24), ink), 830, y, 8)
        show(sheet, tint(mark(24), ink), 830, y + 215, 1)
        show(sheet, tint(mark(16), ink), 1025, y, 4)
        show(sheet, tint(mark(16), ink), 870, y + 215, 1)
        show(sheet, tint(mark(24), ink), 910, y + 215, 2)
    sheet.save(out / "options.png")
