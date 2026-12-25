"""GYSA pixel fonts: loader and bitmap text renderer.

Two fonts, both our own design (sources: chunky.glyphs, mini.glyphs):
  CHUNKY  headlines, titles, wordmark. 11 rows, 2 px stems.
  MINI    small captions. 9 rows, 1 px strokes.

Symbols live at private-use code points (U+E000 upward); use font.sym("paw")
to get the character. A few common Unicode characters are aliased to symbols
(for example U+2713 check mark), see ALIASES.

    from gysa_fonts import CHUNKY, MINI
    w = CHUNKY.text_width("good boy, moss!")
    CHUNKY.draw(img, x, y, "tests passed " + CHUNKY.sym("check"), (59, 51, 64, 255))

(x, y) is the top-left of the line box (row 0); the baseline is at y + font.baseline.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent

SYMBOLS = [
    "paw", "heart", "bone", "star", "check", "cross", "sheep", "clock",
    "arrow_right", "arrow_left", "dot", "lightning", "drop", "zzz",
]
PUA_BASE = 0xE000
SYMBOL_CP = {name: PUA_BASE + i for i, name in enumerate(SYMBOLS)}
NAMED = {"space": " ", "middot": "·"}
# Unicode characters that map onto a symbol glyph.
ALIASES = {
    "✓": "check",        # check mark
    "✔": "check",        # heavy check mark
    "✗": "cross",        # ballot x
    "✕": "cross",        # multiplication x
    "♥": "heart",        # black heart suit
    "❤": "heart",        # heavy black heart
    "★": "star",         # black star
    "→": "arrow_right",  # rightwards arrow
    "←": "arrow_left",   # leftwards arrow
    "•": "dot",          # bullet
    "⚡": "lightning",    # high voltage
    "⏱": "clock",        # stopwatch
}
ASCII = [chr(c) for c in range(0x20, 0x7F)]


def _name_to_char(name: str) -> str:
    if name in NAMED:
        return NAMED[name]
    if name in SYMBOL_CP:
        return chr(SYMBOL_CP[name])
    if len(name) == 1:
        return name
    raise ValueError(f"unknown glyph name {name!r}")


def parse_glyphs(path: Path, rows: int) -> dict[str, list[str]]:
    """Parse a .glyphs source into {char: [row strings]}. Validates the grid."""
    glyphs: dict[str, list[str]] = {}
    names: list[str] | None = None
    block: list[list[str]] = []

    def flush(lineno: int) -> None:
        nonlocal names, block
        if names is None:
            return
        if len(block) != rows:
            raise ValueError(f"{path.name}:{lineno}: block {names} has {len(block)} rows, want {rows}")
        for gi, name in enumerate(names):
            col = [r[gi] for r in block]
            if len({len(t) for t in col}) != 1:
                raise ValueError(f"{path.name}: glyph {name!r} has uneven row widths {[len(t) for t in col]}")
            if any(set(t) - {"#", "."} for t in col):
                raise ValueError(f"{path.name}: glyph {name!r} has bad characters")
            ch = _name_to_char(name)
            if ch in glyphs:
                raise ValueError(f"{path.name}: glyph {name!r} defined twice")
            glyphs[ch] = col
        names, block = None, []

    lines = path.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith("@"):
            flush(i)
            names = s[1:].split()
            continue
        if not s or s.startswith("#") and names is None:
            continue
        if not s:
            continue
        toks = s.split()
        if names is None:
            raise ValueError(f"{path.name}:{i}: row outside a block")
        if len(toks) != len(names):
            raise ValueError(f"{path.name}:{i}: {len(toks)} tokens, want {len(names)} ({names})")
        block.append(toks)
    flush(len(lines))
    return glyphs


@dataclass
class PixelFont:
    name: str            # "GYSA Chunky"
    slug: str            # "gysa-chunky"
    source: str          # file name of the .glyphs source
    rows: int            # rows per glyph cell
    baseline: int        # px from top of row 0 to the baseline
    cap_height: int
    x_height: int
    spacing: int = 1     # letter gap in px
    line_gap: int = 2    # extra px between lines
    glyphs: dict[str, list[str]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.glyphs = parse_glyphs(HERE / self.source, self.rows)
        missing = [c for c in ASCII if c not in self.glyphs]
        missing += [n for n in SYMBOLS if chr(SYMBOL_CP[n]) not in self.glyphs]
        if missing:
            raise ValueError(f"{self.name}: missing glyphs {missing}")
        self.width = {c: len(rows[0]) for c, rows in self.glyphs.items()}

    @property
    def line_height(self) -> int:
        return self.rows + self.line_gap

    @property
    def descender(self) -> int:
        return self.rows - self.baseline

    def sym(self, name: str) -> str:
        return chr(SYMBOL_CP[name])

    def resolve(self, c: str) -> str:
        if c in self.glyphs:
            return c
        if c in ALIASES:
            return chr(SYMBOL_CP[ALIASES[c]])
        raise KeyError(f"{self.name} has no glyph for {c!r} (U+{ord(c):04X})")

    def advance(self, c: str) -> int:
        return self.width[self.resolve(c)] + self.spacing

    def text_width(self, s: str) -> int:
        if not s:
            return 0
        return sum(self.width[self.resolve(c)] for c in s) + self.spacing * (len(s) - 1)

    def draw(self, img: Image.Image, x: int, y: int, s: str, rgba) -> int:
        """Draw s with row 0 at y. Returns the x after the last glyph's advance."""
        px = img.load()
        W, H = img.size
        for c in s:
            c = self.resolve(c)
            for r, row in enumerate(self.glyphs[c]):
                for i, ch in enumerate(row):
                    if ch == "#" and 0 <= x + i < W and 0 <= y + r < H:
                        px[x + i, y + r] = rgba
            x += self.width[c] + self.spacing
        return x

    def render(self, s: str, rgba=(255, 255, 255, 255), pad: int = 0) -> Image.Image:
        im = Image.new("RGBA", (self.text_width(s) + 2 * pad, self.rows + 2 * pad), (0, 0, 0, 0))
        self.draw(im, pad, pad, s, rgba)
        return im

    def ink_box(self, c: str) -> tuple[int, int, int, int] | None:
        """(x0, y0, x1, y1) of the inked pixels, exclusive end, or None if empty."""
        rows = self.glyphs[c]
        ys = [r for r, row in enumerate(rows) if "#" in row]
        if not ys:
            return None
        xs = [i for row in rows for i, ch in enumerate(row) if ch == "#"]
        return min(xs), ys[0], max(xs) + 1, ys[-1] + 1


CHUNKY = PixelFont("GYSA Chunky", "gysa-chunky", "chunky.glyphs", rows=11, baseline=9, cap_height=9, x_height=6)
MINI = PixelFont("GYSA Mini", "gysa-mini", "mini.glyphs", rows=9, baseline=7, cap_height=7, x_height=5)
FONTS = [CHUNKY, MINI]
