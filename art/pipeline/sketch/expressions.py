"""Round 3 expression sheet: hand edits of Moss's head grid.

Each expression changes only the eyes, ears and mouth, so Moss stays on model.
Coordinates: x = 31 + pos, the same grid as handpass.HEAD.

Run: uv run python pipeline/sketch/expressions.py
"""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import handpass as hp  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
X0 = 31
BUST = (22, 0, 60, 31)


def put(g, y, pos, s):
    for i, ch in enumerate(s):
        g[y][X0 + pos + i] = ch


# --- building blocks -------------------------------------------------------
def mouth_closed(g):
    put(g, 20, 21, "cwwC")
    put(g, 21, 21, "cwwC")
    put(g, 22, 22, "CC")


def mouth_blep(g):
    put(g, 20, 21, "CppC")
    put(g, 21, 21, "CpPC")
    put(g, 22, 21, "CpPC")
    put(g, 23, 22, "pC")
    put(g, 24, 22, "C")


def mouth_open(g):
    put(g, 20, 20, "CPPPC")
    put(g, 21, 20, "CpppC")
    put(g, 22, 21, "CpqC")
    put(g, 23, 22, "C")


def eyes(g, near_rows, far_rows, near_y=14, far_y=14):
    for j, r in enumerate(near_rows):
        put(g, near_y + j, 10, r)
    for j, r in enumerate(far_rows):
        put(g, far_y + j, 19, r)


def clear_eyes(g):
    for y in range(13, 18):
        put(g, y, 10, "bbb")
        put(g, y, 19, "bb")
    put(g, 16, 19, "Ww")  # below the far eye is the cream of the muzzle
    put(g, 17, 19, "WW")


def ears(g, rows):
    """Replace the ear rows (y 0..6) with a hand-drawn set."""
    for y, r in enumerate(rows):
        assert len(r) == 28, (y, len(r))
        put(g, y, 0, r)


EARS_TALL = [  # alert: tall, upright, pricked forward
    "......KK..........KK........",
    ".....KBbK........KBbK.......",
    ".....KBbkK......KBbbK.......",
    ".....KBqbK......KBqqbK......",
    "....KBqqbkK.....KBqqbkK.....",
    "....KBqqbbkK...KBqqbbkK.....",
    "...KBbqqbbbkKKKbBqqbbkK.....",
]
EARS_BACK = [  # happy: ears relaxed back and out, the head looks rounder
    "............................",
    "............................",
    "............................",
    "..KKK................KKK....",
    "..KBbKK...........KKbbkK....",
    "...KBqbKK.......KKBqqbK.....",
    "...KBbqqbKKKKKKKbBqqbbK.....",
]
EARS_DROOP = [  # sleepy: both ears fold down and hang by the sides of the head
    "............................",
    "............................",
    "............................",
    "............................",
    "..KKKK..............KKKK....",
    ".KBbbbK...........KbbbBK....",
    "KBbbbbKKKKKKKKKKKKbbbbBK....",
]
EARS_TILT = [  # head tilt: the far ear up, the near ear folded down
    "..................KK........",
    ".................KBbK.......",
    "................KBbbK.......",
    "................KBqqbK......",
    "..KKKK..........KBqqbkK.....",
    ".KBbbbK........KBqqbbkK.....",
    "KBbbbbKKKKKKKKKbBqqbbkK.....",
]


def flap_left(g):
    """A folded near ear: a long soft flap hanging down the side of the head, tip down."""
    put(g, 7, 0, "KBbbbK")
    put(g, 8, 0, "KBbbkK")
    put(g, 9, 0, "KbbkK")
    put(g, 10, 0, "KbbkK")
    put(g, 11, 1, "KkK")
    put(g, 12, 1, "KK")


def flap_right(g):
    put(g, 7, 19, "KbbbBK")
    put(g, 8, 19, "KkbbBK")
    put(g, 9, 20, "KkbbK")
    put(g, 10, 20, "KkbbK")
    put(g, 11, 21, "KkK")
    put(g, 12, 22, "KK")


# --- expressions -----------------------------------------------------------
def neutral(g):
    mouth_closed(g)


def happy(g):
    ears(g, EARS_BACK)
    clear_eyes(g)
    # closed, smiling "^" eyes in a light line, so they read on the black coat
    eyes(g, ["bcb", "cbc"], ["bc", "cb"])
    mouth_open(g)


def alert(g):
    ears(g, EARS_TALL)
    clear_eyes(g)
    put(g, 11, 10, "BBB")  # brows up
    put(g, 11, 19, "BB")
    eyes(g, ["see", "eee", "eee", "iii"], ["se", "ee", "ee", "ii"], near_y=13, far_y=13)
    mouth_closed(g)


def tilt(g):
    ears(g, EARS_TILT)
    flap_left(g)
    clear_eyes(g)
    eyes(g, ["see", "eee", "iii"], ["se", "ee", "ii"], near_y=15, far_y=13)
    put(g, 12, 19, "BB")  # one brow raised: "hm?"
    mouth_closed(g)


def sleepy(g):
    ears(g, EARS_DROOP)
    flap_left(g)
    flap_right(g)
    clear_eyes(g)
    # heavy lids: a light lid line over a sliver of eye
    eyes(g, ["ccc", "eie"], ["cc", "ie"], near_y=15, far_y=15)
    mouth_closed(g)


def blep(g):
    mouth_blep(g)


EXPRESSIONS = [
    ("neutral", "Neutral", "Calm and ready."),
    ("happy", "Happy", "Eyes closed in a smile, mouth open. For passing tests and the end of a good turn."),
    ("alert", "Alert", "Ears tall, eyes wide. For a new prompt or a permission wait."),
    ("tilt", "Head tilt", "One ear up, one down, eyes on a slant. For a question or a waiting answer."),
    ("sleepy", "Sleepy", "Heavy lids, ears relaxed. For idle time and low energy."),
    ("blep", "Blep", "The tongue out. Just because."),
]
