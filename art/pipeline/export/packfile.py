"""Writes character and scene files (docs/characters.md, section 6)."""
from __future__ import annotations

import io
import json
import struct
import zlib
from pathlib import Path

from PIL import Image

LIMIT = 256 * 1024


def hx(c):
    return "#%02x%02x%02x" % tuple(c[:3])


def png(im: Image.Image) -> bytes:
    """A small PNG with a colour table: entry 0 is empty."""
    im = im.convert("RGBA")
    data = list(im.getdata())
    colours = sorted({p[:3] for p in data if p[3]})
    assert len(colours) <= 64, len(colours)
    at = {c: i + 1 for i, c in enumerate(colours)}
    out = Image.new("P", im.size, 0)
    out.putdata([at[p[:3]] if p[3] else 0 for p in data])
    out.putpalette([0, 0, 0] + [v for c in colours for v in c])
    b = io.BytesIO()
    out.save(b, "PNG", optimize=True, transparency=0)
    raw, small, i = b.getvalue(), b"", 8
    small = raw[:8]
    while i < len(raw):  # keep only what a picture needs, and the colour table as long as it must be
        n, = struct.unpack(">I", raw[i:i + 4])
        kind, body = raw[i + 4:i + 8], raw[i + 8:i + 8 + n]
        if kind == b"PLTE":
            body = body[:3 * (len(colours) + 1)]
        if kind in (b"IHDR", b"PLTE", b"tRNS", b"IDAT", b"IEND"):
            small += struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
        i += 12 + n
    return small


class Colours:
    """One colour map per light for a whole file. When two pictures want one colour to become two different
    ones, the second picture gets a neighbour of the colour (one step of blue), which no eye can see."""

    def __init__(self, lights):
        self.maps = {n: {} for n in lights}

    def fit(self, im: Image.Image, want):
        """want(light, colour) -> the colour in that light. Returns the picture, with colours nudged where needed."""
        im = im.convert("RGBA")
        swap = {}
        for c in {p[:3] for p in im.getdata() if p[3]}:
            for step in range(8):
                k = (c[0], c[1], c[2] + (step if c[2] < 248 else -step))
                if all(m.get(hx(k), hx(want(n, c))) == hx(want(n, c)) for n, m in self.maps.items()):
                    break
            else:
                raise AssertionError(f"no free neighbour for {hx(c)}")
            for n, m in self.maps.items():
                m[hx(k)] = hx(want(n, c))
            if k != c:
                swap[c] = k
        if swap:
            px = im.load()
            for y in range(im.height):
                for x in range(im.width):
                    if px[x, y][3] and px[x, y][:3] in swap:
                        px[x, y] = swap[px[x, y][:3]] + (255,)
        return im

    def table(self):
        return {n: {k: v for k, v in sorted(m.items()) if k != v} for n, m in self.maps.items()}


class Pack:
    def __init__(self, kind):
        self.kind, self.blob, self.seen = kind, b"", {}

    def add(self, im):
        """Stores a picture once and says where."""
        b = png(im)
        if b not in self.seen:
            self.seen[b] = len(self.blob)
            self.blob += b
        return {"at": self.seen[b], "size": len(b)}

    def write(self, path, info):
        text = json.dumps(info, ensure_ascii=False, separators=(",", ":")).encode()
        out = b"MOFU" + bytes([{"character": 1, "scene": 2}[self.kind], 1, 0, 0]) + struct.pack(">I", len(text)) + text + self.blob
        out += struct.pack(">I", zlib.crc32(out))
        assert len(out) <= LIMIT, f"{path}: {len(out)} bytes"
        Path(path).write_bytes(out)
        print(f"{Path(path).name}: {len(out) / 1024:.1f} KB (text {len(text) / 1024:.1f} KB)")
