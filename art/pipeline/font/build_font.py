"""Build the GYSA pixel fonts: atlases, metrics JSON, TTFs and specimen sheets.

Run from the studio root:  uv run python pipeline/font/build_font.py

Outputs (build/font/):
  gysa-chunky.png / .json / .ttf, gysa-mini.png / .json / .ttf
  specimen-chunky.png, specimen-chunky-4x.png, specimen-mini.png, specimen-mini-4x.png
  report.json
and copies the 4x specimens to build/img/p-font-chunky.png and p-font-mini.png.

Deterministic: same sources give byte-identical files.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from gysa_fonts import (  # noqa: E402
    ALIASES, ASCII, CHUNKY, MINI, SYMBOL_CP, SYMBOLS, PixelFont,
)

ROOT = HERE.parents[1]
OUT = ROOT / "build" / "font"
BOARD_IMG = ROOT / "build" / "img"

VERSION = "1.000"
COPYRIGHT = "Copyright 2026 Frey"
LICENCE = "MIT License. See LICENSE in the GYSA repository."
FIXED_TIME = 3880000000  # head.created/modified (seconds since 1904), fixed for reproducible builds
UNIT = 100               # font units per pixel

CREAM = (0xFB, 0xF1, 0xE2, 255)
INK = (0x3B, 0x33, 0x40, 255)
WHITE = (255, 255, 255, 255)
ATLAS_W = {"gysa-chunky": 256, "gysa-mini": 160}
SHORT = {"gysa-chunky": "chunky", "gysa-mini": "mini"}

# Found in review; kept here so the report stays in step with the build.
# Fixed in the weak-glyph pass: Chunky @ * zzz, Mini & $ N paw. v1.2: the Mini sheep is now
# the Chunky front-view sheep (11 x 7: wool, ears, eyes, face), one wool row shorter.
KNOWN_WEAK = {
    "gysa-chunky": [
        "0 : kept 6 px wide so digits stay tabular, which leaves a 2 px counter; the slash is a "
        "4-row 1 px stair, so at 1x it reads as a dark bar through the zero rather than a thin "
        "line. Clearly different from O now, but heavier than a classic slashed zero",
    ],
    "gysa-mini": [],
}


def glyph_order(font: PixelFont) -> list[str]:
    extra = sorted(c for c in font.glyphs if c not in ASCII and ord(c) < 0xE000)
    return ASCII + extra + [chr(SYMBOL_CP[n]) for n in SYMBOLS]


def symbol_name(c: str) -> str | None:
    for n, cp in SYMBOL_CP.items():
        if ord(c) == cp:
            return n
    return None


# ----------------------------------------------------------------------------- atlas + json

def build_atlas(font: PixelFont) -> tuple[Image.Image, list[dict]]:
    order = glyph_order(font)
    aw = ATLAS_W[font.slug]
    x, y, shelf = 1, 1, 0
    entries = []
    for c in order:
        w = font.width[c]
        box = font.ink_box(c)
        y0, y1 = (box[1], box[3]) if box else (0, 0)
        h = y1 - y0
        if x + w + 1 > aw:
            x, y, shelf = 1, y + shelf + 1, 0
        e = {"x": x, "y": y, "w": w, "h": h, "yoffset": y0, "c": c}
        entries.append(e)
        x += w + 1
        shelf = max(shelf, h)
    ah = y + shelf + 1
    im = Image.new("RGBA", (aw, ah), (0, 0, 0, 0))
    px = im.load()
    for e in entries:
        rows = font.glyphs[e["c"]]
        for r in range(e["h"]):
            for i, ch in enumerate(rows[e["yoffset"] + r]):
                if ch == "#":
                    px[e["x"] + i, e["y"] + r] = WHITE
    return im, entries


def build_json(font: PixelFont, atlas: Image.Image, entries: list[dict]) -> dict:
    glyphs = []
    for e in entries:
        c = e["c"]
        g = {}
        name = symbol_name(c)
        if name:
            g["symbol"] = name
        g["char"] = c
        g["code"] = ord(c)
        g["unicode"] = f"U+{ord(c):04X}"
        g.update({"x": e["x"], "y": e["y"], "w": e["w"], "h": e["h"],
                  "advance": font.width[c] + font.spacing, "xoffset": 0, "yoffset": e["yoffset"]})
        glyphs.append(g)
    return {
        "name": font.name,
        "version": VERSION,
        "copyright": COPYRIGHT,
        "image": f"{font.slug}.png",
        "atlas": {"w": atlas.width, "h": atlas.height, "ink": "white", "alpha": "0 or 255"},
        "metrics": {
            "rows": font.rows,
            "line_height": font.line_height,
            "baseline": font.baseline,
            "cap_height": font.cap_height,
            "ascender": font.cap_height,
            "x_height": font.x_height,
            "descender": font.descender,
            "letter_spacing": font.spacing,
            "space_advance": font.width[" "] + font.spacing,
            "notes": "All values in pixels. yoffset is from the top of the line box (row 0); "
                     "baseline is that many px below row 0. Draw a glyph at (pen_x + xoffset, "
                     "line_top + yoffset), then pen_x += advance.",
        },
        "symbols": {n: {"code": SYMBOL_CP[n], "unicode": f"U+{SYMBOL_CP[n]:04X}"} for n in SYMBOLS},
        "aliases": {f"U+{ord(k):04X}": v for k, v in sorted(ALIASES.items())},
        "glyphs": glyphs,
    }


# ----------------------------------------------------------------------------- ttf

def trace_contours(rows: list[str], baseline: int) -> list[list[tuple[int, int]]]:
    """Merge the ink pixels into closed polygons (y up, baseline at y=0).

    Outer contours run clockwise and holes counter-clockwise (TrueType rule);
    collinear points are dropped. At a diagonal pinch the trace turns right,
    so pixels touching only at a corner stay separate contours.
    """
    filled = {(i, baseline - 1 - r) for r, row in enumerate(rows) for i, ch in enumerate(row) if ch == "#"}
    edges: dict[tuple[int, int], list[tuple[int, int]]] = {}

    def add(a, b):
        edges.setdefault(a, []).append(b)

    for (x, y) in filled:
        if (x - 1, y) not in filled:
            add((x, y), (x, y + 1))          # left side, going up
        if (x, y + 1) not in filled:
            add((x, y + 1), (x + 1, y + 1))  # top, going right
        if (x + 1, y) not in filled:
            add((x + 1, y + 1), (x + 1, y))  # right side, going down
        if (x, y - 1) not in filled:
            add((x + 1, y), (x, y))          # bottom, going left

    def turn_rank(d_in, d_out):
        # right turn first, then straight, then left (y-up coordinates)
        cross = d_in[0] * d_out[1] - d_in[1] * d_out[0]
        return 0 if cross < 0 else (1 if cross == 0 else 2)

    contours = []
    while edges:
        start = min(edges)                   # deterministic start: lowest x, then y
        path = [start]
        cur = start
        prev_dir = None
        while True:
            outs = edges[cur]
            if prev_dir is None or len(outs) == 1:
                nxt = outs[0]
            else:
                nxt = min(outs, key=lambda p: turn_rank(prev_dir, (p[0] - cur[0], p[1] - cur[1])))
            outs.remove(nxt)
            if not outs:
                del edges[cur]
            prev_dir = (nxt[0] - cur[0], nxt[1] - cur[1])
            cur = nxt
            if cur == start:
                break
            path.append(cur)
        # drop collinear points
        pts = []
        n = len(path)
        for k in range(n):
            a, b, c = path[k - 1], path[k], path[(k + 1) % n]
            if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) != 0:
                pts.append(b)
        # rotate so the contour starts at its lowest-left point (stable output)
        k0 = pts.index(min(pts))
        contours.append(pts[k0:] + pts[:k0])
    return contours


def glyph_name(c: str) -> str:
    if c == " ":
        return "space"
    name = symbol_name(c)
    if name:
        return name.replace("_", "")
    return f"uni{ord(c):04X}"


def build_ttf(font: PixelFont, path: Path) -> None:
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    upm = font.rows * UNIT
    order = glyph_order(font)
    names = [".notdef"] + [glyph_name(c) for c in order]
    fb = FontBuilder(upm, isTTF=True)
    fb.setupGlyphOrder(names)
    cmap = {ord(c): glyph_name(c) for c in order}
    for alias, sym in ALIASES.items():
        cmap[ord(alias)] = glyph_name(chr(SYMBOL_CP[sym]))
    fb.setupCharacterMap(cmap)

    glyphs, metrics = {}, {}
    # .notdef: a hollow box, cap height tall
    pen = TTGlyphPen(None)
    w = 5
    for (x0, y0, x1, y1, cw) in ((0, 0, w, font.cap_height, True), (1, 1, w - 1, font.cap_height - 1, False)):
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
        if not cw:
            pts = pts[::-1]
        pen.moveTo((pts[0][0] * UNIT, pts[0][1] * UNIT))
        for p in pts[1:]:
            pen.lineTo((p[0] * UNIT, p[1] * UNIT))
        pen.closePath()
    glyphs[".notdef"] = pen.glyph()
    metrics[".notdef"] = ((w + font.spacing) * UNIT, 0)

    for c in order:
        pen = TTGlyphPen(None)
        for contour in trace_contours(font.glyphs[c], font.baseline):
            pen.moveTo((contour[0][0] * UNIT, contour[0][1] * UNIT))
            for p in contour[1:]:
                pen.lineTo((p[0] * UNIT, p[1] * UNIT))
            pen.closePath()
        gname = glyph_name(c)
        glyphs[gname] = pen.glyph()
        box = font.ink_box(c)
        lsb = box[0] * UNIT if box else 0
        metrics[gname] = ((font.width[c] + font.spacing) * UNIT, lsb)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)

    asc = font.baseline * UNIT
    desc = font.descender * UNIT
    gap = font.line_gap * UNIT
    fb.setupHorizontalHeader(ascent=asc, descent=-desc, lineGap=gap)
    family = font.name
    ps = family.replace(" ", "") + "-Regular"
    fb.setupNameTable({
        "copyright": COPYRIGHT,
        "familyName": family,
        "styleName": "Regular",
        "uniqueFontIdentifier": f"{VERSION};GYSA;{ps}",
        "fullName": f"{family} Regular",
        "version": f"Version {VERSION}",
        "psName": ps,
        "manufacturer": "GYSA",
        "designer": "GYSA",
        "description": f"{family}: pixel font, {font.rows} px line box ({UNIT} units per pixel). "
                       f"Render at multiples of {font.rows} px for crisp pixels.",
        "licenseDescription": LICENCE,
    })
    fb.setupOS2(
        version=4,
        sTypoAscender=asc, sTypoDescender=-desc, sTypoLineGap=gap,
        usWinAscent=asc, usWinDescent=desc,
        sxHeight=font.x_height * UNIT, sCapHeight=font.cap_height * UNIT,
        achVendID="GYSA", fsType=0x0008, fsSelection=0x0040 | 0x0080,
        usWeightClass=700 if font is CHUNKY else 400,
    )
    fb.setupPost(isFixedPitch=0)
    head = fb.font["head"]
    head.fontRevision = float(VERSION)
    head.created = FIXED_TIME
    head.modified = FIXED_TIME
    head.flags |= 0x0008  # integer ppem scaling
    fb.font["OS/2"].recalcAvgCharWidth(fb.font)
    fb.font.recalcTimestamp = False
    fb.save(str(path))


# ----------------------------------------------------------------------------- specimens

def specimen(font: PixelFont, label_font: PixelFont) -> Image.Image:
    check = font.sym("check")
    upper = "".join(chr(c) for c in range(0x41, 0x5B))
    lower = "".join(chr(c) for c in range(0x61, 0x7B))
    digits = "0123456789"
    punct = "".join(c for c in ASCII if not c.isalnum() and c != " ")
    syms = [font.sym(n) for n in SYMBOLS]
    samples = [
        "good boy, moss!",
        "come bye · away to me · that'll do",
        "the quick brown fox jumps over the lazy dog 0123456789",
        "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG",
        f"tests passed {check} 12/12",
    ]
    m = 8
    gap_spaced = 2  # extra px between glyphs in the character-set rows
    lh = font.line_height
    llh = label_font.line_height

    # (kind, payload) items; kinds: label, spaced, text, gap
    items: list[tuple[str, object]] = [
        ("label", f"{font.name.lower()} · {font.rows} px line · cap {font.cap_height} · x {font.x_height}"
                  f" · {'2 px stems' if font is CHUNKY else '1 px strokes'} · v{VERSION}"),
        ("gap", 4),
        ("spaced", upper), ("spaced", lower), ("spaced", digits), ("spaced", punct),
        ("gap", 4),
        ("label", "symbols  U+E000 → U+E00D"),
        ("gap", 2),
        ("symbols", syms),
        ("gap", 6),
        ("label", "samples"),
        ("gap", 2),
    ] + [("text", s) for s in samples] + [("gap", 6), ("dark", ["good boy, moss!", f"tests passed {check} 12/12",
                                                                 "".join(syms)])]

    def spaced_w(s):
        return sum(font.width[font.resolve(c)] for c in s) + (font.spacing + gap_spaced) * (len(s) - 1)

    def sym_w(ss):
        return sum(font.width[c] for c in ss) + 4 * (len(ss) - 1)

    widths, height = [], m
    for kind, p in items:
        if kind == "label":
            widths.append(label_font.text_width(p))
            height += llh
        elif kind == "gap":
            height += p
        elif kind == "spaced":
            widths.append(spaced_w(p))
            height += lh
        elif kind == "symbols":
            widths.append(sym_w(p))
            height += lh
        elif kind == "text":
            widths.append(font.text_width(p))
            height += lh
        elif kind == "dark":
            widths.extend(font.text_width(s) + 8 for s in p)
            height += 4 + len(p) * lh + 4
    height += m
    W = max(widths) + 2 * m
    im = Image.new("RGBA", (W, height), CREAM)
    y = m
    for kind, p in items:
        if kind == "label":
            label_font.draw(im, m, y, p, INK)
            y += llh
        elif kind == "gap":
            y += p
        elif kind == "spaced":
            x = m
            for c in p:
                x = font.draw(im, x, y, c, INK) + gap_spaced
            y += lh
        elif kind == "symbols":
            x = m
            for c in p:
                font.draw(im, x, y, c, INK)
                x += font.width[c] + 4
            y += lh
        elif kind == "text":
            font.draw(im, m, y, p, INK)
            y += lh
        elif kind == "dark":
            bh = 4 + len(p) * lh + 4
            im.paste(INK, (0, y, W, y + bh))
            yy = y + 4
            for s in p:
                font.draw(im, m, yy, s, CREAM)
                yy += lh
            y += bh
    return im


# ----------------------------------------------------------------------------- main

def check_binary_alpha(im: Image.Image) -> None:
    hist = im.getchannel("A").histogram()
    vals = [v for v, n in enumerate(hist) if n]
    assert set(vals) <= {0, 255}, f"atlas alpha has values {vals}"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files: list[str] = []
    skipped: list[str] = []
    counts = {}
    for font in (CHUNKY, MINI):
        atlas, entries = build_atlas(font)
        check_binary_alpha(atlas)
        atlas.save(OUT / f"{font.slug}.png", optimize=False)
        meta = build_json(font, atlas, entries)
        (OUT / f"{font.slug}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=True) + "\n", encoding="utf-8")
        files += [f"build/font/{font.slug}.png", f"build/font/{font.slug}.json"]
        try:
            build_ttf(font, OUT / f"{font.slug}.ttf")
            files.append(f"build/font/{font.slug}.ttf")
        except Exception as ex:  # report, keep going
            skipped.append(f"{font.slug}.ttf: {type(ex).__name__}: {ex}")
        short = SHORT[font.slug]
        spec = specimen(font, MINI)
        spec.save(OUT / f"specimen-{short}.png")
        big = spec.resize((spec.width * 4, spec.height * 4), Image.NEAREST)
        big.save(OUT / f"specimen-{short}-4x.png")
        BOARD_IMG.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(OUT / f"specimen-{short}-4x.png", BOARD_IMG / f"p-font-{short}.png")
        files += [f"build/font/specimen-{short}.png", f"build/font/specimen-{short}-4x.png",
                  f"build/img/p-font-{short}.png"]
        n_ascii = sum(1 for c in ASCII if c in font.glyphs)
        n_sym = sum(1 for n in SYMBOLS if chr(SYMBOL_CP[n]) in font.glyphs)
        counts[font.slug] = {"ascii": n_ascii, "extra": ["U+00B7 middle dot"], "symbols": n_sym,
                             "total": len(font.glyphs)}
    report = {
        "files": files + ["build/font/report.json"],
        "sources": ["pipeline/font/chunky.glyphs", "pipeline/font/mini.glyphs",
                    "pipeline/font/gysa_fonts.py", "pipeline/font/build_font.py"],
        "glyph_counts": counts,
        "symbols": [{"name": n, "code": SYMBOL_CP[n], "unicode": f"U+{SYMBOL_CP[n]:04X}"} for n in SYMBOLS],
        "unicode_aliases": {f"U+{ord(k):04X}": v for k, v in sorted(ALIASES.items())},
        "ttf": {"units_per_pixel": UNIT,
                "gysa-chunky": {"units_per_em": CHUNKY.rows * UNIT, "crisp_sizes_px": "11, 22, 33, 44 ..."},
                "gysa-mini": {"units_per_em": MINI.rows * UNIT, "crisp_sizes_px": "9, 18, 27, 36 ..."},
                "copyright": COPYRIGHT, "license": "MIT"},
        "skipped": skipped,
        "known_weak_glyphs": KNOWN_WEAK,
    }
    (OUT / "report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for f in report["files"]:
        print(f)
    if skipped:
        print("skipped:", *skipped, sep="\n  ")


if __name__ == "__main__":
    main()
