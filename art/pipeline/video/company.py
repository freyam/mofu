"""The launch film "Who keeps you company?": 1920 x 1080, 30 fps, 108 bpm. beats.py has the times.

A cursor has always waited alone. Somebody moves in upstairs: Moss, on a flat farm. The farm bends, and it is a small planet
with seven lands (planet.py). It turns once, and is flat again, above a prompt. There a real session runs, drawn by session.py
with the plugin's own code. Then somebody asks for three more with /mofu draw: they were drawn that way, and are in drawn/.
The last of them takes the cursor along, back to the planet, where all seven sit round it.

Run: uv run --with playwright python pipeline/video/session.py
     uv run python pipeline/video/company.py <out.mp4> <sound.wav>
     uv run python pipeline/video/company.py --sheet <out.png> --at <seconds ...>
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "brand"))
import doodle
import planet
from planet import HERO, STAND, STEP, Eye, globe
from beats import ASK, BAR, BEAT, DRAWN_IN, LENGTH, MOSS, PLANET, SESSION, SPACE, STOPS, WISHES
from planet import LANDS
from worlds import (CHUNKY, CREAM, INK, LINE, MINI, SOFT, World, act, cel, dither, ease, hop, lerp, pack, play, put,
                    rgb, text, top_of)

FPS = 30
W, H, BY, G = 240, 135, 30, 86
COLD, WARM = np.array(rgb("#f2eeff")), np.array(rgb("#ffd35c"))


@lru_cache(None)
def world(scene, light, w=W, h=H, by=BY, **k):
    return World(scene, light, w, h, by, **k)


# ---- the cursor -----------------------------------------------------------------------------

def cursor(img, x, y, warm=0.0, sq=1.0, lean=0.0, tall=14, wide=5, edge=INK):
    """It stands on (x, y). sq under 1: pressed flat. lean: how far its head is off to the side."""
    h, w = max(2, round(tall * sq)), max(2, round(wide / math.sqrt(sq)))
    c = (COLD + (WARM - COLD) * min(1, max(0, warm))).astype(np.uint8)
    x, y = int(round(x)), int(round(y))
    rows = [(j, int(round(lean * (h - 1 - j) / max(1, h - 1)))) for j in range(h)]
    for grow, colour in ((1, edge), (0, c)):
        if colour is None:
            continue
        for j, dx in rows:
            y0, y1 = max(0, y - h + j - grow), min(img.shape[0], y - h + j + 1 + grow)
            x0, x1 = max(0, x - w // 2 + dx - grow), min(img.shape[1], x - w // 2 + dx + w + grow)
            if y0 < y1 and x0 < x1:
                img[y0:y1, x0:x1] = colour
    lit = np.minimum(255, c.astype(int) + 60).astype(np.uint8)
    for j, dx in rows[:-1]:
        yy, xx = y - h + j, x - w // 2 + dx
        if 0 <= yy < img.shape[0] and 0 <= xx < img.shape[1]:
            img[yy, xx] = lit


def fallen(u, x, y, at=.35, high=70):
    """It drops in from the hop that took it out of the last world. Answers (y, squash)."""
    if u < at:
        k = u / at
        return y - high * (1 - k * k), 1.18
    k = (u - at) / .3
    return y - (5 * math.sin(math.pi * min(1, k * 1.3)) if k < .77 else 0), (.55 + .45 * min(1, k * 2)) if k < .5 else 1


def beat_hop(u, high=5):
    """A small jump on every beat."""
    k = (u / BEAT) % 1
    return -high * 4 * k * (1 - k) if k < 1 else 0, .82 if k < .12 else 1


def off(u, at, y):
    """And out again, up, on the last half beat of a scene."""
    if u < at:
        return y, 1
    k = (u - at) / .4
    return (y + 1, .6) if k < .22 else (y - 150 * (k - .22), 1.3)


# ---- light and weather ----------------------------------------------------------------------

def glow(img, x, y, r, k, tint=(58, 30, -6)):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    m = k * np.clip(1 - np.hypot(xx - x, (yy - y) * 1.15) / r, 0, 1)
    m = np.floor(m * 6 + dither(h, w)) / 6
    a = img.astype(float)
    return np.clip(a * (1 + m[..., None] * [.7, .45, .05]) + m[..., None] * tint, 0, 255).astype(np.uint8)


def snow(img, t, n=70, wind=5):
    h, w = img.shape[:2]
    rng = np.random.default_rng(11)
    for i in range(n):
        z = i % 3
        x = (rng.uniform(0, w) + math.sin(t * (.6 + z * .2) + i) * (2 + z) - t * (wind + z * 2)) % w
        y = (rng.uniform(0, h) + t * (11, 16, 24)[z]) % h
        s = 2 if z == 2 and i % 2 else 1
        img[int(y):int(y) + s, int(x):int(x) + s] = rgb(("#8fa8d6", "#c4d5ef", "#ffffff")[z])


def bits(img, u, x, y, colours, n=16, wide=26, high=22, last=.9, seed=1):
    """Small things fly up from one point: snow, water, confetti."""
    if not 0 <= u < last:
        return
    rng = np.random.default_rng(seed)
    k = u / last
    for i in range(n):
        a, b = rng.uniform(-1, 1), rng.uniform(.4, 1)
        px, py = int(x + a * wide * k), int(y - 4 * high * b * k * (1 - k))
        if 0 <= px < img.shape[1] - 1 and 0 <= py < img.shape[0] - 1:
            s = 2 if i % 3 == 0 else 1
            img[py:py + s, px:px + s] = rgb(colours[i % len(colours)])


SNOW = ("#ffffff", "#e8eefa", "#c3d1ec")
WATER = ("#ffffff", "#bfeef2", "#e9fbff")
PARTY = ("#d9473b", "#ff6da8", "#fffaf2", "#fbca1f", "#8fc3e6")


def dissolve(a, b, k):
    return np.where((dither(*a.shape[:2]) < k)[..., None], b, a)


# ---- words ----------------------------------------------------------------------------------

GOLD, SHADE = rgb("#ffd35c"), rgb("#141328")
SPEED = 38  # letters a second: somebody types


def letters(img, s, x, y, colour, font=None):
    """Words in the picture itself, without a box: a thin dark edge keeps them clear on every ground."""
    font = font or CHUNKY
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (1, -1), (-1, 1), (0, 2), (1, 2), (-1, 2)):
        text(img, font, s, x + dx, y + dy, SHADE)
    text(img, font, s, x, y, colour)


def caption(img, u, lines, name=None, start=.2, end=99.0, y=9, left=0, beat=1.0):
    """What the film says. It is typed, and what counts is gold. Who it is about stands over it. beat: how long one u is, in seconds."""
    if not start <= u < end:
        return
    w_ = img.shape[1]
    lines = [[(p, False)] if isinstance(p, str) else p for p in lines]
    n = int((u - start) * beat * SPEED) + 1
    keep = img.copy()
    if name:
        letters(img, name, (w_ - CHUNKY.text_width(name)) // 2 - left, y, GOLD)
        y += 13
    for ps in lines:
        x = (w_ - sum(CHUNKY.text_width(s) for s, _ in ps)) // 2 - left
        for s, is_gold in ps:
            if n > 0:
                letters(img, s[:n], x, y, GOLD if is_gold else CREAM)
            n -= len(s)
            x += CHUNKY.text_width(s)
        y += 13
    gone = (end - u) * beat / .16
    if gone < 1:  # and it goes as softly as a star
        out = dither(*img.shape[:2]) > gone
        img[out] = keep[out]


def soft_text(img, s, u, start, end, y=62, colour=CREAM):
    """Words on the dark, typed."""
    if start <= u < end:
        text(img, CHUNKY, s[:int((u - start) * 34) + 1], (img.shape[1] - CHUNKY.text_width(s)) // 2, y, colour)


# ---- the window -------------------------------------------------------------------------------

PANEL = rgb("#1e1e1e")
STILLS = Path(__file__).resolve().parents[2] / "build" / "session"
STRIP = 39  # the row of the film where the strip begins, once the camera is near


def window(name):
    """The real window, from session.py, and where the strip and the caret are in it."""
    return np.array(Image.open(STILLS / f"{name}.png").convert("RGB")), places()[name]


@lru_cache(None)
def places():
    return json.loads((STILLS / "places.json").read_text())


def into_strip(big, land, where, k=1.0):
    """The land comes up out of the prompt, with a soft edge, until it fills the strip. k from 0 to 1."""
    x, y, w, h = where
    rows, cols = land.shape[:2]
    y0, y1, x1 = round(y), round(y + h), min(W * 8, round(x + w))
    ys = ((np.arange(y0, y1) + .5 - y) * rows / h).astype(int).clip(0, rows - 1)
    xs = ((np.arange(0, x1) + .5 - x) * cols / w).astype(int).clip(0, cols - 1)
    come = k * (rows / 12 + 1) - np.arange(rows, 0, -1)[:, None] / 12 > dither(rows, cols)
    big[y0:y1, :x1] = np.where(come[ys][:, xs, None], land[ys][:, xs], big[y0:y1, :x1])


def still(u):
    return window(f"{round(u * FPS):04}")[0]


# ---- bars 0 to 3: alone ---------------------------------------------------------------------

def blink(t):
    return (t / BEAT) % 1 < .55


def bored(img, b):
    """Two bars of waiting: it looks left and right, taps, sighs, and falls over. b: beats."""
    x, y, tall, wide, lean = W // 2, 72, 36, 12, 0
    if b < 1.5:
        if b % 1 >= .55:
            return
    elif b < 2.4:
        lean = -9 * ease((b - 1.5) / .25)
    elif b < 3.3:
        lean = -9 + 18 * ease((b - 2.4) / .25)
    elif b < 5:  # it taps: three times
        k = (b - 3.5) % .5 / .5 if b >= 3.5 and b < 5 else 1
        lean = 9 * (1 - ease((b - 3.3) / .2))
        y -= round(7 * 4 * k * (1 - k)) if b >= 3.5 else 0
        tall = 30 if k < .16 else 36
    elif b < 6.2:  # a sigh, all the way down
        k = ease((b - 5) / .9)
        tall, wide = round(36 - 12 * k), round(12 + 5 * k)
    elif b < 6.5:
        k = ease((b - 6.2) / .3)
        tall, wide = round(24 + 12 * k), round(17 - 5 * k)
    elif b < 6.95:  # it leans, and leans
        lean = 30 * ((b - 6.5) / .45) ** 2
        tall = round(36 - 10 * ((b - 6.5) / .45) ** 3)
    else:
        x, tall, wide = W // 2 + 12, 12, 36
        y -= round(4 * math.sin(math.pi * min(1, (b - 6.95) / .2)))
        for i in range(2):  # and sleeps
            v = b - 7.15 - i * .4
            if 0 < v < .7:
                text(img, MINI, "z", x + 20 + i * 6 + round(4 * v), 52 - i * 6 - round(9 * v), SOFT)
    cursor(img, x, y, 0, tall=tall, wide=wide, lean=lean, edge=None)


def intro(t):
    if t < 2 * BAR:
        img = np.empty((H, W, 3), np.uint8)
        img[:] = PANEL
        soft_text(img, "This is your cursor.", t, .12, BAR - .1, 92)
        soft_text(img, "It blinks all day.", t, BAR, 2 * BAR, 88)
        soft_text(img, "All alone.", t, BAR + 1.0, 2 * BAR, 102, WARM.astype(np.uint8))
        bored(img, t / BEAT)
        return img
    # the window opens, somebody writes, and it waits. Then the farm opens above the prompt, and somebody moves in
    u, b = t - 2 * BAR, t / BEAT
    big, where = window(f"alone-{round(u * FPS):04}")
    k = ease(u / .4)
    if k < 1:
        big = np.where((dither(H, W) < k).repeat(8, 0).repeat(8, 1)[..., None], big, np.array(PANEL, np.uint8))
    COME, SIT, HOP, GONE = 12.6, 14, 14.7, 15.55  # beats: it runs in, it barks, the cursor goes up to it, and away
    if b > 11:
        w = world("farm", "night", 320, 72, 0)
        land = w.back(t, 0)
        if b < SIT:
            act(land, *cel("collie", "sprint", b * BEAT, "night", speed=1.1), lerp(b, COME, SIT, 276, 142), LINE, True)
        else:
            c, v = play("collie", (b - SIT) * BEAT, "call", "glad")
            act(land, *cel("collie", c, v, "night"), 142, LINE, True)
        into_strip(big, w.front(land, t, 0), where["strip"], ease((b - 11) / 1.6))
    x, y, wide, tall = where["caret"]
    if k < 1:  # up at once, and into the prompt: somebody is there
        cx, w_, h_ = lerp(k, 0, 1, 960, x + wide / 2), lerp(k, 0, 1, 96, wide), lerp(k, 0, 1, 288, tall)
        foot = lerp(k, 0, 1, 576, y + tall) - 128 * math.sin(math.pi * k)
        big[round(foot - h_):round(foot), round(cx - w_ / 2):round(cx + w_ / 2)] = COLD

    def life(o):
        cx, cy = round((x + wide / 2) / 8), round((y + tall) / 8)
        if SIT <= b < HOP:  # it hears the bark
            cursor(o, cx, cy - 3 * (b < SIT + .35), 0, 1.3 if b < SIT + .35 else 1, tall=8, wide=2, edge=None)
        elif b >= HOP:
            q = (b - HOP) / .7
            px, py = hop(q, (cx, cy), (94, STRIP + LINE), 24)
            grown = min(1, max(0, q))
            cursor(o, px, py - max(0, b - GONE) * 130, .1, 1.2 if b > GONE else 1, 2 if q < 1 else 0, tall=round(8 + 6 * grown), wide=round(2 + 3 * grown))
        soft_text(o, "When you wait, it waits.", u, .12, 11.2 * BEAT - 2 * BAR, 52)
        caption(o, u, [[("Somebody moved in ", False), ("upstairs.", True)]], start=12.9 * BEAT - 2 * BAR, y=99)
    return on_top(big, life)


# ---- a farm, and it is flat -------------------------------------------------------------------

def farm(u):
    """Moss brings the last one home. Answers the picture, and where the cursor is: x, y and squash."""
    w = world("farm", "day")
    img = w.back(u, 0, home=False)
    for x in (12, 21, 30, 39, 47):
        act(img, *cel("farm", "home", 9, "day", "item"), x, G)
    lx = lerp(u, 0, 1.94, 214, 92)
    if u < 1.94:
        s = act(img, *cel("farm", "go", u, "day", "item", speed=1.5), lx, G)
    elif u < 2.45:
        x, y = hop((u - 1.94) / .5, (92, G), (56, G), 20)
        act(img, *cel("farm", "go", u, "day", "item"), x, y)
    else:
        act(img, *cel("farm", "home", u - 2.45, "day", "item"), 56, G)
    w.decor(img, "home", u, 0, ())
    w.front(img, u, 0)
    mx = lerp(u, .25, 2.2, 276, 158)
    if u < 2.2:
        act(img, *cel("collie", "go", u, "day", speed=2), mx, G, True)
    else:
        c, v = play("collie", u - 2.2, "cheer", "glad")
        act(img, *cel("collie", c, v, "day"), 158, G, True)
    bits(img, u - 2.24, 60, G - 26, PARTY, 22, 34, 26, 1.1)
    if u < 1.94:
        y, sq = fallen(u, 0, 0)
        return img, lx + 3, top_of(s, lx + 3) + 1 + y, sq
    k = (u - 1.94) / .45
    x, y = hop(k, (95, G - 26), (104, G), 14) if k < 1 else (104, G + beat_hop(u)[0])
    return img, x, y, beat_hop(u)[1] if k > 1 else 1


# ---- the farm is on a planet ---------------------------------------------------------------------

LEAVE, HOME = (-2.7, -2.0, -.7), (16.6, 18.1, 18.5, 19.7)  # beats: the flat farm goes over into the ball, and the ball into the window
FEET, NEAR = (960, 742), 6.2
SWAT = 4.35  # Miso has seen enough


def lon_at(b):
    """Which land is on top. It never quite stands still."""
    if b < STOPS[0] - .5:
        return 0.0
    if b >= STOPS[-2] + .55:  # the last one stays
        return 6 * STEP - lerp(b, STOPS[-2] + .55, STOPS[-2] + 3, 1.6, 0, ease)
    for i, at in enumerate(STOPS[:-1]):
        until = STOPS[i + 1] - .5
        if b < until:
            a, z = at - .5, at + .55
            stay = 1.6
            start = i * STEP + (1.6 if i else 0.0)
            if b < z:
                return start + ((i + 1) * STEP - stay - start) * ease((b - a) / (z - a))
            return (i + 1) * STEP + lerp(b, z, min(until, z + 3), -stay, stay)
    return 6 * STEP


@lru_cache(None)
def paw(k, eyes):
    """Miso with a paw out. k: how far."""
    from acts_cat import g
    im = g(paw=(54 + 13 * k, 56 - 6 * math.sin(k * 2.2)), head=(round(2 * k), round(2 * k), 4 * k), eyes=eyes, tip=5 * k)
    return np.array(im), (40, 61)


def camera(b):
    """Near Moss, away, round, and down to Nori."""
    q, z = ease((b - LEAVE[1]) / (LEAVE[2] - LEAVE[1])), ease((b - HOME[0]) / (HOME[1] - HOME[0]))
    if b < 8:
        return Eye(HERO * (1 - q) + lon_at(b), (1264 + (FEET[0] - 1264) * q, 688 + (FEET[1] - 688) * q), 8 + (NEAR - 8) * q)
    return Eye(lon_at(b) - HERO * z, (FEET[0] + (736 - FEET[0]) * z, FEET[1] + (760 - FEET[1]) * z), NEAR + (8 - NEAR) * z)


def turning(t):
    """t: seconds of the film, from the farm to the session."""
    b, u = (t - PLANET) / BEAT, t - MOSS
    flat, cx, cy, sq = farm(u)
    ball = (b - LEAVE[0]) / (LEAVE[1] - LEAVE[0])
    eye = camera(b)
    if ball <= 0:
        big = flat.repeat(8, 0).repeat(8, 1)
    else:
        actors = planet.animals(t, lambda k: (b - STOPS[k - 1] + (1.9 if k == 6 else .3)) * BEAT, but=(0, 2) if abs(b - SWAT) < .8 else (0,))
        c, v = play("collie", u - 2.2, "cheer", "glad")
        actors.append((HERO, STAND, *cel("collie", c, v, "day"), 1.0, True, 0.0))
        for k in range(3):
            actors.append((-19 + 3.4 * k, STAND + 4.5, *cel("farm", "home", 9, "day", "item"), 1.0, False, 0.0))
        if abs(b - SWAT) < .8:
            v = (b - SWAT) * BEAT
            k = ease((v + .2) / .2) if v < 0 else 1 - ease((v - .1) / .28)
            actors.append((2 * STEP + HERO, STAND, *paw(round(k, 1), "half" if k > .2 else "open"), 1.0, True, 0.0))
        big = globe(planet.space(), eye, t, actors)
        if ball < 1:
            big = np.where((dither(H, W) < ball).repeat(8, 0).repeat(8, 1)[..., None], big, flat.repeat(8, 0).repeat(8, 1))

    def life(o):
        over = ease((b - 13.7) / 1.0)  # and over Nori, to the side that he looks at
        x, y, s, lean, _ = eye.see(eye.lon + planet.CURSOR * (1 - 2 * over), STAND - 1)
        x, y = x / 8, y / 8
        k = ease((b - LEAVE[0]) / (LEAVE[2] - LEAVE[0]))
        z = ease((b - HOME[0]) / (HOME[1] - HOME[0]))
        x, y = cx + (x - cx) * k, cy + (y - cy) * k
        x, y = x + (144 - x) * z, y + (95 - y) * z
        near = min(abs(b - at) for at in STOPS)
        up, squash = beat_hop(b * BEAT, 4 + 10 * max(0, 1 - near / .6)) if b > LEAVE[1] else (0, sq)
        up -= 34 * 4 * over * (1 - over)
        up, squash = up * (1 - z), squash if z < .5 else 1
        warm = .2 + .15 * ease(b / 6) + .4 * ease((b - 6.3) / 1.2) + .25 * ease((b - 14) / 1.5)
        lean = 7 * lean
        if SWAT < b < 6.5:  # a paw, and off it goes, to where it snows
            q = (b - SWAT) / (6.5 - SWAT)
            x, up, squash, lean = x + 30 * math.sin(math.pi * q), -300 * q * (1 - q), 1.1, 6 * math.sin(q * 26)
        cursor(o, x, y + up, warm, squash, lean)
        caption(o, u, ["Herds six agents at once."], "Moss", start=.2, end=2 * BAR - 2.0 * BEAT)
        for (*_, said, name), at, to in zip(LANDS[1:], STOPS, STOPS[1:]):
            caption(o, b, [said], name, start=at - .1, end=to + (.2 if to == STOPS[-1] else -.22), beat=BEAT)
        caption(o, b, [[("Pick one, and he ", False), ("moves in.", True)]], start=16.5, end=19, beat=BEAT)
    big = on_top(big, life)
    k = (b - HOME[2]) / (HOME[3] - HOME[2])
    # what is round the strip goes over into the window
    return big if k <= 0 else np.where((dither(H, W) < k).repeat(8, 0).repeat(8, 1)[..., None], still(0), big)


KEY = rgb("#ff00ff")


def on_top(big, draw):
    """Draws with the film's own large pixels, 240 x 135, on a picture of 1920 x 1080."""
    o = np.empty((H, W, 3), np.uint8)
    o[:] = KEY
    draw(o)
    m = (o != np.array(KEY)).any(-1).repeat(8, 0).repeat(8, 1)
    big[m] = o.repeat(8, 0).repeat(8, 1)[m]
    return big


# ---- a session --------------------------------------------------------------------------------

# First what happens, then what he does. Somebody who has never seen it understands it.
SAID = ((.7, 2.45, "Nori lives ", "right above your prompt."), (2.8, 4.4, "You ask. ", "Nori looks up."), (4.6, 6.6, "Claude searches. ", "Nori dives."),
        (6.85, 9.9, "Claude edits. ", "Nori cracks a clam."), (10.1, 12.2, "Claude runs the tests. ", "Nori waits."), (12.7, 15.9, "2 tests fail. ", "Nori worries with you."),
        (16.1, 17.7, "Claude fixes it.", ""), (17.9, 20.65, "All tests pass. ", "Nori cheers."))


def session(u):
    """The real window, from session.py, with the words of the film on it."""
    def words(o):
        for start, end, said, red in SAID:
            caption(o, u, [[(said, False), (red, True)]], start=start, end=end, y=3 if start < 1 else 43)
    return on_top(still(u), words)


# ---- ask for somebody --------------------------------------------------------------------------

DRAWN = Path(__file__).resolve().parent / "drawn"  # three that were drawn with /mofu draw
LINE_, PAINT = 1.0, DRAWN_IN - 1.0  # beats for the line, and for the colour
AWAY = 14.9  # the superhero takes the cursor along


@lru_cache(None)
def outline(who, clip, light):
    """The edge of somebody's first picture, in the order in which a pen goes round it."""
    im, anchor = cel(f"{DRAWN / who}.char", clip, 0, light)
    on = np.pad(im[..., 3] > 0, 1)
    inner = np.roll(on, 1, 0) & np.roll(on, -1, 0) & np.roll(on, 1, 1) & np.roll(on, -1, 1)
    edge = (on & ~inner)[1:-1, 1:-1]
    ys, xs = np.where(edge)
    order = np.argsort(np.arctan2(xs - xs.mean(), ys - ys.mean()))
    return im, anchor, ys[order], xs[order]


def moves_in(img, who, clip, light, b, x, y, flip=False):
    """First a line, then the colour from the feet up, and then they live. b: beats since the return key."""
    char = f"{DRAWN / who}.char"
    if b < LINE_ + PAINT:
        im, (ax, ay), ys, xs = outline(who, clip, light)
        n = int(len(ys) * min(1, max(0, b / LINE_)))
        q = max(0, (b - LINE_) / PAINT)
        rows = np.flatnonzero((im[..., 3] > 0).any(1))
        full = im.copy()
        full[:int(rows[-1] + 1 - q * (rows[-1] + 1 - rows[0])), :, 3] = 0
        put(img, full, x - ax, y - ay)
        for j, i in zip(ys[:n], xs[:n]):
            if full[j, i, 3] == 0:
                img[int(y) - ay + j, int(x) - ax + i] = WARM
        return
    c, v = play(char, (b - LINE_ - PAINT) * BEAT, clip, "glad") if clip != "go" else ("go", b * BEAT)
    act(img, *cel(char, c, v, light), x, y, flip)


SHIFT, HERE = 32, 110  # which part of the land is in the strip, and where they stand in it


def ask(u):
    """The same window. Now somebody writes a wish, and it moves in above the prompt."""
    b = u / BEAT
    big, where = window(f"{round((ASK - SESSION + u) * FPS):04}")
    fly = max(0, b - AWAY)
    hx, hy = HERE + 130 * fly ** 2, LINE - 2 + 1.6 * math.sin(u * 5) - 26 * min(1.2, fly) ** 2
    for i, (who, _, light, _, at, clip) in enumerate(WISHES):
        if b < at:
            break
        w = world(f"{DRAWN / who}.scene", light, W, 72, 0)
        land = w.front(w.back(u, SHIFT), u, SHIFT, low=0)
        come = ease((b - at - .35) / .9)
        until = WISHES[i + 1][4] + .5 if i + 1 < len(WISHES) else 99
        # the strip as it is, the new land over it, and somebody in front of both
        seen = big[STRIP * 8 + 4:(STRIP + 72) * 8:8, 4::8].copy()
        into = come * (72 / 26 + 1) - np.arange(72, 0, -1)[:, None] / 26 > dither(72, W)
        seen[into] = land[into]
        if b < until:
            x, y = (hx, hy) if clip == "go" else (HERE, LINE)
            moves_in(seen, who, clip, light, b - at, x, y)
            doodle.seeds(seen, x, y - 24, (b - at - LINE_ - PAINT) * BEAT, 14, 3 + i, 40, 5)
        big[STRIP * 8:(STRIP + 72) * 8] = seen.repeat(8, 0).repeat(8, 1)

    def life(o):
        if b >= AWAY - .7:  # up, and away on a cape
            x, y, wide, tall = where["caret"]
            q = (b - AWAY + .7) / .65
            px, py = hop(q, (round((x + wide / 2) / 8), round((y + tall) / 8)), (hx - 6, STRIP + hy - 22), 26)
            grown = min(1, max(0, q))
            cursor(o, px, py, 1, 1.15 if 0 < q < 1 else 1, -3 * min(1, fly * 2), tall=round(8 + 4 * grown), wide=round(2 + 2 * grown))
        caption(o, u, [[("Or say ", False), ("who you want.", True)]], start=1.4 * BEAT, end=3.3 * BEAT, y=99)
        caption(o, u, [[("Claude ", False), ("draws them.", True)]], start=4.6 * BEAT, end=8.2 * BEAT, y=99)
        caption(o, u, [[("With a world ", False), ("of their own.", True)]], start=9.6 * BEAT, end=12.2 * BEAT, y=99)
        caption(o, u, [[("Anybody ", False), ("you like.", True)]], start=13.4 * BEAT, end=15 * BEAT, y=99)
    big = on_top(big, life)
    k = (b - 15.55) / .45
    return big if k <= 0 else np.where((dither(H, W) < k).repeat(8, 0).repeat(8, 1)[..., None], finale(0), big)


# ---- the planet, from far away -------------------------------------------------------------------

LANDING, DARK, ALONE, NAME = 5.6, 19.6, 21.3, 22.4  # beats
DOWN = 8  # the cursor is on the ground, and gives light
SPOT = (0.0, 39.5)
# who sits where, from which side they come, and how much later. Two of them stay in the water.
CIRCLE = (("samoyed", 3.5, 50, 1, .5), ("collie", -17, 43, -1, 0), ("golden", 19, 43, 1, .25), ("bird", -33, 42, -1, .9), ("cat", 34, 42, 1, 1.2), ("otter", -13, 27, 0, .2), ("dolphin", 15, 27, 0, .4))
RUN = 2.3  # beats


def typed(o, b, start, y, parts):
    """Words that stay until somebody takes them away."""
    n = int((b - start) * BEAT * SPEED)
    x = (W - sum(CHUNKY.text_width(s) for s, _ in parts)) // 2
    for s, c in parts:
        if n > 0:
            letters(o, s[:n], x, y, c)
        n -= len(s)
        x += CHUNKY.text_width(s)


def tall_cursor(big, x, y, k, lean=0.0, warm=1.0, sq=1.0):
    """The cursor in pixels of any size. It stands on (x, y)."""
    o = np.empty((24, 24, 3), np.uint8)
    o[:] = KEY
    cursor(o, 12, 20, warm, sq, lean)
    at = (np.arange(max(1, round(24 * k))) / k).astype(int).clip(0, 23)
    o = o[at][:, at]
    put(big, np.dstack([o, np.where((o == np.array(KEY)).all(-1), 0, 255).astype(np.uint8)]), x - 12 * k, y - 20 * k)


def flight(b):
    """How the superhero comes, and goes: x and y on the screen."""
    k = b / 7.6
    return -220 + 2420 * k, 420 - 210 * math.sin(math.pi * .9 * k) + 12 * math.sin(b * 2.2)


def around(b, light):
    """All seven, on their way to the light, and then round it."""
    out = []
    for who, lon, lat, side, late in CIRCLE:
        clips = pack(who).info["hero"]["clips"]
        v = (b - DOWN - .5 - late) * BEAT
        pose = clips["glad"].get("pose", "stand")
        if side == 0:  # in the water, asleep until it gets light
            c, q = ("sleep", b * BEAT) if v < 0 else play(who, v, f"leave_{clips['sleep'].get('pose', 'stand')}", f"enter_{pose}", "glad")
            flip = lon > 0
        else:
            n, flip = v / (RUN * BEAT), side > 0
            if n < 0:
                continue
            if n < 1:
                lon = lon + side * 62 * (1 - n) ** 1.25
                c, q = "sprint", v
            else:
                c, q = play(who, v - RUN * BEAT, "out_sprint", f"enter_{pose}", "glad")
        out.append((lon, lat, *cel(who, c, q, light), 1.0, flip, 0.0))
    return out


def finale(u):
    """Down to the planet at night. The cursor was cold and alone in the first picture. Now it gives light, and nobody stays away."""
    b, t = u / BEAT, u
    if b >= ALONE:
        return ending(b)
    k = ease((b - .3) / 7.4)
    zoom = math.exp(math.log(2.1) + (math.log(5.2) - math.log(2.1)) * k) * (1 + .05 * ease((b - 8) / 12))
    eye = Eye(-26 * (1 - k), (960, 430 + 270 * k), zoom)
    clear = lambda lon, lat: lat < 47 and lat > 5 and abs((lon + 180) % 360 - 180) < 47  # noqa: E731
    tx, ty, *_ = eye.see(*SPOT)
    hx, hy = flight(b)
    down = b >= DOWN
    if b < LANDING:
        px, py, size, lean, sq = hx - 40, hy - 40, 5, -3, 1
    elif not down:
        n = (b - LANDING) / (DOWN - LANDING)
        fx, fy = flight(LANDING)
        (px, py), size, lean, sq = hop(n ** 1.4, (fx - 40, fy - 40), (tx, ty), 60), 5 + 3 * n, 5 * math.sin(n * 11) * (1 - n), 1.12
    else:
        jump = [a for a in (0, 1) if 0 <= b - DOWN - a * .55 < .55]
        q = (b - DOWN - jump[0] * .55) / .55 if jump else 0
        px, py, size, lean, sq = tx, ty - (46, 16)[jump[0]] * 4 * q * (1 - q) if jump else ty, 8, 0, .7 if q < .12 and jump else 1
    night = globe(planet.space(), eye, t, around(b, "night"), "night", away=clear, pond=True, glow=.9, clouds=False)
    # where its light falls, everything has the colours of the evening
    glows = 150 if not down else 150 + 870 * ease((b - DOWN) / 1.3) + 14 * math.sin(t * 5)
    yy, xx = np.mgrid[0:H, 0:W]
    far = np.hypot(xx * 8 + 4 - px, (yy * 8 + 4 - py) * 1.25) / glows
    light = np.clip(1.25 - far * 1.15, 0, 1)
    if b < LANDING - .2 and k < .4:
        light = light * 0
    big = night
    if light.max() > 0:
        day = globe(planet.space(), eye, t, around(b, "golden"), "golden", away=clear, pond=True, glow=.9, clouds=False).astype(float)
        day = day * [1.06, 1.0, .9] + [14, 7, 0]
        m = (np.floor(light * 5 + dither(H, W)) / 5).clip(0, 1).repeat(8, 0).repeat(8, 1)[..., None]
        big = np.clip(night * (1 - m) + day * m, 0, 255).astype(np.uint8)
    if b < 8:
        im, _ = cel(f"{DRAWN / 'sherbet'}.char", "go", t, "day")
        im = im.repeat(4, 0).repeat(4, 1)
        put(big, im, hx - im.shape[1] / 2, hy - im.shape[0] / 2)
    if down:
        planet.shadow(big, tx + 6, ty + 2, 34, 9, .35)
    out = ease((b - DARK) / (ALONE - DARK - .15))
    if out > 0:  # everything goes, but not the cursor
        big = (big * (1 - out) + np.array(PANEL, float) * out).astype(np.uint8)
    tall_cursor(big, px, py, size, lean, 1, sq)

    def life(o):
        gold = tuple(int(c) for c in WARM)
        bits(o, (b - DOWN) * BEAT, tx / 8, ty / 8, ("#ffd35c", "#fff3c0", "#ffb04a"), 18, 34, 14, .8)
        if b < DARK + .6:
            typed(o, b, 11, 8, (("Nobody waits alone.", CREAM),))
            typed(o, b, 14, 22, (("Not even ", CREAM), ("your cursor.", gold)))
    return on_top(big, life)


@lru_cache(None)
def name():
    """The logo, and where its four letters end."""
    from mofu import portrait, wordmark
    wide = lambda s: CHUNKY.text_width(s) * 5  # noqa: E731
    a, m, o = wordmark(CREAM), wide("m"), portrait().shape[1]
    return a, (4 + m, m + o + 7, m + o + 8 + wide("f"), a.shape[1])


def ending(b):
    """It writes a name, and that is all."""
    o = np.empty((H, W, 3), np.uint8)
    o[:] = PANEL
    gold = tuple(int(c) for c in WARM)
    a, ends = name()
    left, top = (W - a.shape[1]) // 2 - 2, 26
    n = sum(b >= 24 + i for i in range(4))
    go = ease((b - NAME) / 1.1)
    x0, y0, *_ = Eye(0, (960, 700), 5.2 * (1 + .05 * ease((ALONE - 8) / 12))).see(*SPOT)
    x = x0 / 8 + (left + 2 - x0 / 8) * go if n == 0 else left + ends[n - 1] + 4
    y = y0 / 8 + (top + 50 - y0 / 8) * go
    if n:
        put(o, a[:, :ends[n - 1]], left, top)
    if b < 28.4 or blink(b * BEAT):
        cursor(o, x, y, 1, tall=round(14 + 22 * go), wide=round(5 + go), edge=None)
    if b >= 28.5:
        text(o, CHUNKY, "Never wait alone.", (W - CHUNKY.text_width("Never wait alone.")) // 2, 90, gold)
    if b >= 29.6:
        s = "github.com/freyam/mofu"
        text(o, MINI, s, (W - MINI.text_width(s)) // 2, 109, SOFT)
    return o.repeat(8, 0).repeat(8, 1)


# ---- all of it ------------------------------------------------------------------------------

def shot(t):
    if t < MOSS:
        return intro(t)
    if t < SESSION:
        return turning(t)
    if t < ASK:
        return session(t - SESSION)
    if t < SPACE:
        return ask(t - ASK)
    return finale(t - SPACE)


def render(i):
    a = shot(i / FPS + 1e-4)
    k = 1920 // a.shape[1]
    return a.repeat(k, 0).repeat(k, 1).tobytes()


def main():
    args = sys.argv[1:]
    if args[0] == "--sheet":
        ts = [float(a) for a in args[args.index("--at") + 1:]]
        cols = 4
        s = Image.new("RGB", (cols * 484, -(-len(ts) // cols) * 274), "#000")
        with Pool(4) as pool:
            for i, a in enumerate(pool.map(shot, ts)):
                s.paste(Image.fromarray(a).resize((480, 270), 0), (i % cols * 484, i // cols * 274))
        s.save(args[1])
        return
    out, sound = args[:2]
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-", "-i", sound,
                          "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-tune", "animation",
                          "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
    with Pool(6) as pool:  # one of them needs up to 1.5 GB of memory
        for b in pool.imap(render, range(int(LENGTH * FPS)), chunksize=8):
            p.stdin.write(b)
    p.stdin.close()
    sys.exit(p.wait())


if __name__ == "__main__":
    main()
