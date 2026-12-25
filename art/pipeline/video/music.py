"""The sound of the launch film: one song from the first blink to the star. 108 bpm, C major, all synthesised but for three barks and a baa.

One tune. It grows from four notes, E D C G, that the cursor has to itself at the start and that everybody plays at the star.
One band. Everybody has an instrument, and who has come in stays in: at the end they are all there.
On the planet the beat goes on under all of them, three, three and two, and every land has the tune in its own hands.
It breathes: it gets small before it gets big, it stops when somebody hangs in the air, and at the star it goes up a tone.

Run: uv run python pipeline/video/music.py <out.wav>
"""
from __future__ import annotations

import sys
import wave
from pathlib import Path

import numpy as np
from scipy import ndimage, signal

from beats import ASK, BAR, BEAT, LENGTH, MOSS, PLANET, SESSION, SPACE, STOPS

SR = 44100
AUDIO = Path(__file__).resolve().parents[2] / "export" / "gysa-assets" / "audio"
N = int(SR * LENGTH)
NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
SWING = .06  # how much later the off-beat comes, in beats
luck = np.random.default_rng(24)
# the band, what the band gives to the room, and the same for what happens in the picture
lift = 0  # half tones: at the star everything goes up
bus = {k: np.zeros((N, 2)) for k in ("band", "band_room", "life", "life_room")}


def hz(n):
    return 440 * 2 ** ((NAMES[n[0]] + n.count("#") - n[1:].count("b") + 12 * (int(n[-1]) + 1) - 69 + lift) / 12)


def when(beat):
    """Beats from the start of the film, with a light swing, to seconds."""
    whole, part = divmod(beat, 1)
    return (whole + part + SWING * max(0, 1 - abs(2 * part - 1))) * BEAT


def put(s, at, gain, pan=0.0, room=.3, to="band"):
    i = int(at * SR)
    if i < 0 or i >= N:
        return
    s = s[:N - i]
    a = (pan + 1) * np.pi / 4
    st = np.stack([s * np.cos(a), s * np.sin(a)], 1) * gain * 1.41
    bus[to][i:i + len(s)] += st
    bus[to + "_room"][i:i + len(s)] += st * room


# ---- the instruments ------------------------------------------------------------------------

def axis(dur):
    return np.arange(int(dur * SR)) / SR


def shape(n, attack, release):
    e = np.ones(n)
    a, r = min(n, int(attack * SR)), min(n, int(release * SR))
    e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    e[n - r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return e


def air(dur, lo, hi):
    """Noise between two pitches."""
    n = max(64, int(dur * SR) + 2)
    sos = signal.butter(2, (lo, min(hi, SR / 2.1)), "band", fs=SR, output="sos")
    s = signal.sosfilt(sos, luck.normal(size=n + 2000))[2000:]
    return s / (np.abs(s).max() + 1e-9)


def piano(f, dur, v=1.0):
    """With felt on the hammers."""
    t = axis(dur + 1.2)
    s = np.zeros(len(t))
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + .0004 * k * k)
        if fk < 9000:
            s += np.exp(-.62 * (k - 1)) * (np.sin(2 * np.pi * fk * t) + .6 * np.sin(2 * np.pi * fk * 1.0009 * t + k)) * (.7 * np.exp(-t * (1.6 + 1.1 * k)) + .3 * np.exp(-t * (.5 + .35 * k)))
    n = int(.03 * SR)
    s[:n] += air(.03, 200, 1600)[:n] * np.linspace(1, 0, n) ** 2 * .16
    return s * shape(len(t), .004, 1.0) * v * .5


def keys(f, dur, v=1.0):
    """An electric piano, warm."""
    t = axis(dur + .35)
    s = np.sin(2 * np.pi * f * t + 1.1 * v * np.exp(-t * 3.5) * np.sin(2 * np.pi * f * t)) + .12 * np.sin(2 * np.pi * f * 7 * t) * np.exp(-t * 26)
    return s * np.exp(-t * 1.5) * shape(len(t), .004, .3) * v * .55


def bass(f, dur, v=1.0):
    t = axis(dur + .08)
    s = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 1.7), (2, .55, 3.2), (3, .26, 6), (4, .12, 9), (5, .06, 12)))
    n = int(.02 * SR)
    s[:n] += air(.02, 300, 1800)[:n] * np.linspace(1, 0, n) * .12
    return s * shape(len(t), .006, .07) * v * .62


def clarinet(f, dur, v=1.0):
    t = axis(dur + .07)
    ph = 2 * np.pi * f * t + .1 * np.sin(2 * np.pi * 4.9 * t) * np.clip(t / .5 - .5, 0, 1)
    s = sum(a * np.sin(k * ph) for k, a in ((1, 1), (2, .05), (3, .36), (4, .04), (5, .16), (7, .06)) if k * f < 8000)
    return (s + .012 * air(len(t) / SR, 800, 3500)[:len(t)]) * shape(len(t), .035, .09) * v * .5


def whistle(f, dur, v=1.0):
    t = axis(dur + .06)
    bend = 1 - .035 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f * bend * (1 + .006 * np.sin(2 * np.pi * 5.4 * t) * np.clip(t / .3 - .4, 0, 1))) / SR
    return (np.sin(ph) + .06 * np.sin(2 * ph) + .035 * air(len(t) / SR, f * .8, f * 1.4)[:len(t)]) * shape(len(t), .025, .08) * v * .55


def pluck(f, dur, v=1.0):
    """A string that is pulled with a finger."""
    t = axis(max(dur, .5) + .2)
    s = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.25 * np.sin(k * .7) * np.exp(-t * (5 + 2.6 * k)) for k in range(1, 12) if f * k < 9000)
    return s * shape(len(t), .002, .15) * v


def celesta(f, dur, v=1.0):
    t = axis(max(dur, .6) + 1.2)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.6) + .3 * np.sin(2 * np.pi * f * 2.003 * t) * np.exp(-t * 4) + .16 * np.sin(2 * np.pi * f * 4.02 * t) * np.exp(-t * 11)
    return s * shape(len(t), .002, .5) * v * .55


def marimba(f, dur, v=1.0):
    t = axis(max(dur, .35) + .25)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 6.5) + .26 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 26) + .08 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 55)
    return s * shape(len(t), .002, .15) * v * .8


def flute(f, dur, v=1.0):
    t = axis(dur + .08)
    ph = 2 * np.pi * f * t + .14 * np.sin(2 * np.pi * 5.1 * t) * np.clip(t / .35 - .4, 0, 1)
    return (np.sin(ph) + .2 * np.sin(2 * ph) + .07 * np.sin(3 * ph) + .05 * air(len(t) / SR, f * .9, f * 2.4)[:len(t)]) * shape(len(t), .045, .1) * v * .5


def kazoo(f, dur, v=1.0):
    """A comb and a piece of paper: the voice of the one that the cursor has drawn. It never quite hits the note at once."""
    t = axis(dur + .05)
    ph = 2 * np.pi * np.cumsum(f * (1 - .06 * np.exp(-t * 18) + .012 * np.sin(2 * np.pi * 6.2 * t))) / SR
    s = sum(np.sin(k * ph) * a for k, a in ((1, .6), (2, .55), (3, .5), (4, .3), (5, .25), (6, .12), (7, .1)) if k * f < 6000)
    return s * shape(len(t), .015, .05) * v * .3


def strings(f, dur, v=1.0, attack=.12, dark=1.0):
    """Five of them, and no two quite the same."""
    t = axis(dur + .35)
    s = np.zeros(len(t))
    for j in range(5):
        ff = f * 2 ** (luck.normal(0, 5) / 1200)
        ph = 2 * np.pi * ff * t + .09 * np.sin(2 * np.pi * (4.7 + .3 * j) * t + j * 1.7) + j * 2.1
        for k in range(1, 15):
            if k * f > 6500:
                break
            s += np.sin(k * ph + j * k) / k / (1 + (k * f / (1900 / dark)) ** 2)
    return s * shape(len(t), attack, .33) * v * .13


VOICE = {"piano": piano, "keys": keys, "clarinet": clarinet, "whistle": whistle, "pluck": pluck, "celesta": celesta, "marimba": marimba, "flute": flute, "strings": strings, "kazoo": kazoo}
SEAT = {"piano": 0, "keys": -.25, "clarinet": -.15, "whistle": .3, "pluck": -.4, "celesta": .4, "marimba": .35, "flute": .2, "strings": -.3, "kazoo": -.1}
LOUD = {"piano": .3, "keys": .14, "clarinet": .2, "whistle": .15, "pluck": .3, "celesta": .22, "marimba": .24, "flute": .19, "strings": .26, "kazoo": .19}


def play(voice, notes, beat, v=1.0, octave=0, long_=1.0, room=.35, pan=None, to="band"):
    """notes: "E5:1 D5:.5 -:1", with lengths in beats. Nobody plays like a clock: a few milliseconds, a little louder, a little softer."""
    for w in notes.split():
        n, ln = w.split(":")
        ln = float(ln)
        if n != "-":
            s = VOICE[voice](hz(n) * 2 ** octave, ln * BEAT * long_, 1)
            put(s, max(0, when(beat) + luck.normal(0, .004)), LOUD[voice] * v * luck.uniform(.9, 1.06), SEAT[voice] if pan is None else pan, room, to)
        beat += ln


# ---- the song -------------------------------------------------------------------------------

# the root, and four notes that leave the place above them free for the tune: nothing is half a step away from it
CHORD = {"C": ("C2", "E3 A3 D4 G4"), "Am": ("A2", "E3 G3 C4 D4"), "F": ("F2", "A3 C4 D4 G4"), "G": ("G2", "F3 B3 D4 A4"), "Em": ("E2", "G3 B3 D4 G4"), "Dm": ("D2", "F3 A3 C4 G4"), "Fm": ("F2", "Ab3 C4 D4 F4"), "A7": ("A2", "G3 C#4 E4 A4"), "E7": ("E2", "G#3 B3 D4 E4"), "Bb": ("Bb1", "F3 Bb3 C4 D4"), "Cend": ("C2", "E3 G3 C4 E4")}
MOTIF = "E5:1 D5:1 C5:1 G4:1"  # what the cursor hums, and what everybody plays in the end

# how the bass walks: (beat, how high over the root, how long)
STEPS = {"song": ((0, 1, 1.4), (1.5, 1, .5), (2, 1.5, 1.3), (3.5, 1, .5)), "two": ((0, 1, .8), (2, 1.5, .8)), "walk": ((0, 1, .9), (1, 1.5, .9), (2, 2, .9), (3, 1.5, .9)), "tiptoe": ((0, 2, .22), (1.5, 2, .2), (2, 3, .22)),
         "long": ((0, 1, 3.9),), "dance": ((0, 1, .7), (1.5, 1.5, .5), (2.5, 2, .5), (3, 1.5, .9)), "push": tuple((k / 2, 1, .4) for k in range(8))}


def low(ch, beat, beats=4, v=1.0, walk=True, how="song"):
    root = hz(CHORD[ch][0])
    for b, o, d in STEPS[how] if walk else ((0, 1, beats),):
        if b < beats:
            put(bass(root * o, min(d, beats - b) * BEAT, 1), when(beat + b) + luck.normal(0, .003), .42 * v * luck.uniform(.92, 1.04), 0, .06)


def chords(ch, beat, beats=4, v=1.0, hits=(0, 1.5, 3)):
    for h in hits:
        if h < beats:
            for i, n in enumerate(CHORD[ch][1].split()):
                put(keys(hz(n), min(1.2, beats - h) * BEAT, .8), when(beat + h) + i * .006, .1 * v * luck.uniform(.85, 1.05), -.35 + .2 * i, .35)


def bed(ch, beat, beats, v=1.0, dark=1.0, attack=.5):
    """Strings that go from one chord into the next."""
    for i, n in enumerate([CHORD[ch][0][:-1] + "3", *CHORD[ch][1].split()]):
        put(strings(hz(n), beats * BEAT + .25, 1, attack, dark), beat * BEAT - .12, .1 * v, -.6 + .3 * i, .7)


def kick(beat, v=1.0):
    t = axis(.24)
    put(np.sin(2 * np.pi * (46 * t + 30 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 15) * shape(len(t), .002, .05), when(beat), .5 * v, 0, .04)


def brush(beat, v=1.0):
    s = air(.2, 900, 7000)
    put(s * np.exp(-np.arange(len(s)) / SR * 17) * shape(len(s), .006, .05), when(beat), .27 * v, .12, .3)


def shaker(beat, v=1.0):
    s = air(.07, 5000, 12000)
    put(s * shape(len(s), .018, .045), when(beat) - .008, .105 * v * luck.uniform(.75, 1.1), -.3, .2)


def snaps(beat, v=1.0):
    s = air(.09, 1400, 4200)
    put(s * np.exp(-np.arange(len(s)) / SR * 60), when(beat), .3 * v, .35, .5)


def bells(beat, v=1.0):
    """Sleigh bells."""
    t = axis(.2)
    s = sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((4870, 5630, 6410, 7390, 8210))) * np.exp(-t * 22) * shape(len(t), .004, .05)
    put(s, when(beat), .034 * v * luck.uniform(.7, 1.05), .45, .5)


def drums(beat, beats=4, v=1.0, has=("kick", "brush", "shaker")):
    for h in np.arange(0, beats, .5):
        on = h % 1 == 0
        if "kick" in has and (h % 2 == 0 or h % 4 == 2.5):
            kick(beat + h, v if on else .5 * v)
        if "brush" in has and h % 2 == 1:
            brush(beat + h, v)
        if "snaps" in has and h % 2 == 1:
            snaps(beat + h, v)
        if "shaker" in has:
            shaker(beat + h, v * (.7 if on else 1))
        if "bells" in has:
            bells(beat + h, v * (1 if on else .6))


GROOVE = {  # sixteenth by sixteenth: loud, soft, ghost
    "train": dict(kick="X.......X.......", brush="x.xxX.xxx.xxX.xx"),
    "bounce": dict(kick="X.....x.X.......", snaps="....X.......X..x", shaker="..X...X...X...X."),
    "tiptoe": dict(snaps="....x.......x..."),
    "snow": dict(kick="X...............", brush="........X.......", bells="X...x...X...x..."),
    "dance": dict(kick="X..x..X.X..x..X.", shaker="XxxXxxXxXxxXxxXx", snaps="...X..X....X..X."),
    "march": dict(kick="X...X...X...X...", brush="..xxX.xx..xxX.xx", shaker="X.x.X.x.X.x.X.x."),
    "all": dict(kick="X.....x.X..x....", brush="....X..x....X...", snaps="....X.......X...", shaker="x.X.x.X.x.X.x.Xx", bells="X...X...X...X..."),
}


def groove(name, beat, beats=4, v=1.0, start=0.0):
    hit = {"kick": kick, "brush": brush, "snaps": snaps, "shaker": shaker, "bells": bells}
    for who, line in GROOVE[name].items():
        for i in range(int(start * 4), int(beats * 4)):
            c = line[i % 16]
            if c != ".":
                hit[who](beat + i / 4, v * (1 if c == "X" else .45))


def roll(beat, beats, v=1.0):
    """Louder and louder, into what comes next."""
    n = int(beats * 6)
    for i in range(n):
        brush(beat + i * beats / n, v * (.15 + .75 * (i / n) ** 1.6))


def shine(beat, v=1.0, grow=2.0):
    """A cymbal that swells up to this beat, and rings."""
    n = int(grow * BEAT * SR)
    up = air(grow * BEAT, 3000, 11000)[:n] * np.linspace(0, 1, n) ** 3
    put(up, beat * BEAT - n / SR, .055 * v, -.2, .5)
    t = axis(1.8)
    put(air(1.8, 3500, 11000)[:len(t)] * np.exp(-t * 3) * shape(len(t), .003, .5), beat * BEAT, .055 * v, -.2, .5)


# ---- what happens in the picture. Everything soft, and on a note of the song. ------------------

def blip(at, n, v=1.0, up=1.0, pan=0.0):
    """The cursor: a small round sound, and it slides up when it hops."""
    f = hz(n)
    t = axis(.16)
    ph = 2 * np.pi * np.cumsum(f * (1 + (up - 1) * np.clip(t / .09, 0, 1))) / SR
    put((np.sin(ph) + .15 * np.sin(2 * ph)) * np.exp(-t * 20) * shape(len(t), .003, .04), at, .13 * v, pan, .4, "life")


def step(at, v=1.0, pan=0.0):
    """Lands: on snow, on wood, on grass. Soft."""
    s = air(.09, 180, 1300)
    put(s * np.exp(-np.arange(len(s)) / SR * 48), at, .13 * v, pan, .25, "life")


def click(at, v=1.0, tone=1150):
    t = axis(.05)
    put(np.sin(2 * np.pi * tone * t) * np.exp(-t * 120) + .25 * np.sin(2 * np.pi * tone * 2.7 * t) * np.exp(-t * 200), at, .13 * v, 0, .35, "life")


def tapping(beat, n, step_=.25, v=1.0):
    """Keys of a keyboard, in time: it could be a shaker."""
    for i in range(n):
        s = air(.028, 1500 + 250 * (i * 5 % 4), 6000)
        put(s * np.exp(-np.arange(len(s)) / SR * 150), when(beat + i * step_) + luck.normal(0, .003), .085 * v * luck.uniform(.7, 1), -.08 + .04 * (i % 5), .2, "life")


def water(at, v=1.0, pan=0.0):
    s = air(.7, 500, 4200)
    t = np.arange(len(s)) / SR
    put(s * np.exp(-t * 7) * shape(len(s), .015, .2), at, .1 * v, pan, .5, "life")
    for i in range(4):
        blip(at + .06 + .07 * i + luck.uniform(0, .02), ("G5", "C6", "E5", "D6")[i], .22 * v, 1.25, pan + .1 * i)


def breath(at, dur, v=1.0, bright=2200):
    """The camera moves. More felt than heard."""
    s = air(dur, 250, bright)
    put(s * np.sin(np.linspace(0, np.pi, len(s))) ** 2, at, .055 * v, 0, .6, "life")


def ticks(beat, beats, v=1.0):
    """The cursor blinks: that is the clock of the whole film."""
    for b in range(beats):
        click(when(beat + b), .75 * v, 1046.5 if b % 2 == 0 else 784)


def sample(name, at, v=.3, pan=0.0, rate=1.0):
    with wave.open(str(AUDIO / f"{name}.wav")) as w:
        s = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
        s, src = s.reshape(-1, w.getnchannels()).mean(1), w.getframerate()
    put(np.interp(np.arange(0, len(s) - 1, rate * src / SR), np.arange(len(s)), s), at, v, pan, .6, "life")


def birds(at, v=1.0):
    for i, (a, b) in enumerate((("G6", "C7"), ("E7", "D7"), ("C7", "E7"))):
        t = axis(.1)
        ph = 2 * np.pi * np.cumsum(np.linspace(hz(a), hz(b), len(t))) / SR
        put(np.sin(ph) * np.sin(np.linspace(0, np.pi, len(t))) ** 2, at + i * .12, .045 * v, .4, .7, "life")


# ---- bars 0 to 3: alone ---------------------------------------------------------------------

def alone():
    # It is bored. Hardly any music: a room, a clock, and what it does
    ticks(0, 2, 1.2)
    blip(1.55 * BEAT, "C5", .6, .8, -.3), blip(2.5 * BEAT, "D5", .6, 1.2, .3)  # looks left, looks right
    for k in (3.5, 4, 4.5):  # taps
        click(k * BEAT, 1.1, 784), step(k * BEAT, .5)
    play("clarinet", "E5:.4 D5:.4 C5:1", 5, .5, room=.8)  # sighs
    blip(6.5 * BEAT, "G4", .8, .5), step(6.95 * BEAT, 1.3), step(7.12 * BEAT, .6)  # and falls over
    bed("Am", 2, 5.8, .22, 1.8, 2)
    # up again: somebody writes
    blip(7.85 * BEAT, "G4", .9, 2)
    bed("F", 8, 4.2, .6, 1.4, .3), tapping(8.7, 14, 1 / 12, .9), click(10.2 * BEAT, 1.1, 660)
    play("piano", MOTIF, 8, .95, long_=1.5, room=.7), play("piano", "F3:2 C3:2", 8, .55, long_=1.4, room=.6)
    # the night comes up, star by star, and somebody moves in: the band tunes up under the bark
    bed("G", 11, 5.1, .8, 1.3, 1.2), breath(11 * BEAT, 1.2, 1.1)
    for i, n in enumerate(("D5", "G5", "B5", "D6", "G6")):
        play("celesta", f"{n}:.6", 11.2 + .3 * i, .55, room=.9)
    play("piano", "G4:.5 B4:.5 D5:.5 G5:2.5", 12, .8, room=.6), play("clarinet", "-:2 D5:1 F5:1", 12, .6)
    for i in range(5):
        step(12.7 * BEAT + i * .15, .55, .6 - i * .1)
    sample("bark-double", 14 * BEAT, .34, .1), blip(14.7 * BEAT, "G4", 1, 1.5)
    roll(14, 2, .7), kick(15, .5), kick(15.5, .6), shine(16, .6, 1.5)


# ---- a farm, and a planet -----------------------------------------------------------------------

def offbeats(ch, beat, beats=4, v=1.0, voice="pluck"):
    """Short chords between the beats."""
    for h in np.arange(.5, beats, 1):
        for n in CHORD[ch][1].split()[1:]:
            play(voice, f"{n}:.25", beat + h, .28 * v, 1, room=.25)


def farm():
    """A two-step over the field. Everybody can walk to it. Then the ground bends, and the band goes up with it."""
    m = MOSS / BEAT
    for k, ch in ((0, "C"), (4, "A7")):
        low(ch, m + k, how="two"), offbeats(ch, m + k), groove("train", m + k, 4, .8)
    play("clarinet", "E5:1 D5:.5 E5:.5 C5:1 G4:1 A4:1 C#5:.5 E5:.5 G5:1.5 E5:.5", m, 1.15)
    step(MOSS + .35, .8), blip(MOSS + .35, "C5", .55, .8)
    sample("baa", MOSS + .5, .13, .5), blip(MOSS + 1.94, "D5", .7, 1.4), sample("baa", MOSS + 2.6, .11, -.6, 1.15), sample("bark", MOSS + 2.75, .2, .3)
    at = PLANET - 2.3 * BEAT  # it bends
    breath(at, 1.4, 2.2, 5000), bed("A7", at / BEAT, 2.4, .9, 1.1, .8), roll(PLANET / BEAT - 1.6, 1.4, .8)
    for i, n in enumerate("A4 C#5 E5 G5 A5 C#6 E6 A6".split()):
        play("celesta", f"{n}:.4", at / BEAT + .2 * i, .5 + .05 * i, room=.9)


def round_the_planet():
    """One groove, and it does not stop. Every land takes the tune over from the one before."""
    p = PLANET / BEAT
    b = lambda k: p + k  # noqa: E731
    s = lambda k: (p + k) * BEAT  # noqa: E731
    lands = (("F", "walk", "bounce"), ("Am", "tiptoe", "tiptoe"), ("Dm", "long", "snow"), ("G", "push", "march"), ("F", "song", "all"), ("Bb", "dance", "dance"))
    for k, to, (ch, how, beat) in zip(STOPS, STOPS[1:], lands):
        n = to - k
        breath(s(k - .5), .6, 1.7, 4500), kick(b(k), 1.1), shine(b(k), .5, .5)
        low(ch, b(k), n, 1.05, how=how), chords(ch, b(k), n, .85, (0, .75, 1.5, 2.5) if n == 3 else (0, .5, 1.5)), bed(ch, b(k), n + .1, .5, 1, .08)
        groove(beat, b(k), n, .95)
        for h in range(int(n * 2)):  # what holds it together
            shaker(b(k + h / 2), .8 if h % 2 else .5)
    play("whistle", "C6:.5 C6:.25 A5:.25 F5:.5 A5:.5 C6:.8", b(0), .62), play("clarinet", "A4:.5 A4:.25 F4:.25 C5:.5 F5:1.2", b(0), .8), sample("bark", s(.5), .15, .3, .86)
    play("pluck", "A4:.25 -:.25 C5:.25 E5:.25 -:.35", b(3), 1.35), play("pluck", "D5:.25 C5:.25 A4:.5", b(5), 1.1)
    hit = s(4.35)  # a paw
    step(hit, 1.7, .1), click(hit, 1, 660), blip(hit, "B5", 1, 1.9, -.1), blip(s(5.4), "E6", .5, .6, .1), step(s(6.5), 1.2, -.2)
    play("celesta", "A5:.75 F5:.25 D5:.5 A5:.5", b(6), 1.3, room=.8), play("strings", "D5:2", b(6), .6, room=.7), bells(b(6), 1.2), bells(b(7), 1.2), sample("yip", s(6.7), .14, .5)
    play("strings", "D5:.5 G5:.5 B5:1.6", b(8), 1.15, room=.6), play("celesta", "G5:.25 B5:.25 D6:.25 G6:1.4", b(8.5), .7, room=.9), breath(s(8.2), 1.1, 1.4, 4000), water(s(10), 1.4, .2)
    play("flute", "C6:.5 A5:.5 F5:.25 A5:.25 C6:.5 A5:.45", b(11), 1.25), play("clarinet", "A4:1 C5:1.5", b(11), .7), birds(s(11)), birds(s(12.2), .8)
    play("marimba", "D5:.25 F5:.25 Bb5:.25 F5:.25 A5:.5 F5:.45", b(14), 1.35), water(s(14), .9), blip(s(13.8), "E5", .7, 1.5)
    # he stays. It gets near, and small
    shine(b(16), .7, .5), kick(b(16), 1), low("C", b(16), 4, .9, how="two"), bed("C", b(16), 4.1, .7), chords("C", b(16), 4, .7, (0, 1.5, 3)), groove("train", b(16), 4, .6)
    play("clarinet", MOTIF, b(16), 1), play("celesta", MOTIF, b(16), .5, 1, room=.8), breath(s(16.5), 1.3, 1.6, 3000)
    for k in range(20):  # the cursor runs along
        if not 4 <= k <= 6:
            step(s(k), .45, -.3), blip(s(k), ("C5", "D5", "E5", "G5")[k % 4], .22, 1.3, -.3)


# ---- the window -------------------------------------------------------------------------------

def session():
    """What Moss does, the band does too. The seconds are the ones of strip.ts."""
    at = SESSION / BEAT
    b = lambda k: at + k  # noqa: E731
    s = lambda sec: SESSION + sec  # noqa: E731
    # a wish is typed
    low("C", b(0), 4, .8, how="long"), bed("C", b(0), 4.1, .5), play("piano", "E5:2 G5:2", b(0), .7, long_=1.3, room=.7)
    blip(s(.4), "G5", .7, .6), step(s(1), .5), tapping(at + 1.05 / BEAT, 20, .09, 1), click(s(2.2), 1.3, 660)
    for sec, long_, v in ((.2, 1.2, 1.4), (2.4, .9, 1.7), (6.5, .6, 2.2), (12.65, .9, 1.7), (15.9, .4, 1.3), (17.75, .6, 1.8), (20.7, 1.6, 1.5)):  # the camera
        breath(s(sec), long_, v, 4200)
    # it thinks, and he listens
    low("Am", b(4), 4, .7, walk=False), bed("Am", b(4), 4.1, .5, 1.2), ticks(b(4), 4, .6), play("marimba", "E5:1 D5:1 C5:1 G4:.5 A4:.5", b(4), .8, room=.6), water(s(2.4), .9, -.1)
    # it searches, and he has his nose on the ground
    low("Dm", b(8), 4, .95, how="tiptoe"), groove("tiptoe", b(8), 4, 1), bed("Dm", b(8), 4.1, .35)
    play("pluck", "D5:.25 -:.25 F5:.25 -:.25 A5:.25 F5:.25 D5:.5 E5:.25 -:.25 F5:.25 D5:.25 A4:.5", b(8), 1.2)
    water(s(5.0), 1.6, -.1), water(s(6.3), .7, -.1)
    # it works, and he has a clam
    for k, ch in ((12, "F"), (15, "G")):
        low(ch, b(k), 3, 1, how="walk"), chords(ch, b(k), 3, .9, (0, .75, 1.5, 2.5)), bed(ch, b(k), 3.1, .5)
    groove("bounce", b(12), 6, .9)
    play("clarinet", "A4:.5 C5:.5 F5:.5 E5:.5 D5:.5 C5:.5 B4:.5 D5:.5 G5:1 F5:.5 D5:.5", b(12), 1.05), play("marimba", "F4:.25 A4:.25 C5:.25 A4:.25 " * 3 + "G4:.25 B4:.25 D5:.25 B4:.25 " * 3, b(12), .6)
    blip(s(7), "A5", .8, 1.4, .5), blip(s(7.7), "C6", .8, 1.4, .5), water(s(8.4), .8, .5)
    for sec in (9.15, 9.5, 9.85):  # stone on shell
        click(s(sec), 1.3, 1500), step(s(sec), .5)
    # the tests run: one note, a clock, and nobody can sit still
    for k in range(8):
        play("pluck", "E4:.25 E5:.25", b(18 + k / 2), .5 + .05 * k), click(s((18 + k / 2) * BEAT), .7, 1046 if k % 2 else 784)
    bed("Em", b(18), 4.1, .6, 1.2, .8), low("Em", b(18), 4, .8, how="push"), roll(b(20), 2, .7)
    # two fail. One note of the chord goes down by half a step. He runs over, and stays
    low("Fm", b(22), 5, .85, walk=False), bed("Fm", b(22), 5.1, 1, .8, .1), kick(b(22), .9), kick(b(24.5), .5)
    play("piano", "Ab4:1 G4:1 F4:1.5 C5:1.5", b(22), 1.15, long_=1.5, room=.8), play("strings", "C5:2.5 Ab4:2.5", b(22), .5, room=.8)
    water(s(12.8), 1.5, .3), water(s(13.3), 1.1, 0), water(s(14), .9, -.2)
    # once more
    low("Dm", b(27), 2, .9, how="push"), low("G", b(29), 3, 1, how="push"), bed("Dm", b(27), 2.1, .6), bed("G", b(29), 3.1, .9, 1, .5), roll(b(29), 3, 1.1), groove("march", b(27), 5, .6)
    play("clarinet", "D5:.5 F5:.5 A5:1", b(27), .8), play("strings", "B4:1 D5:1 G5:1", b(29), .9, room=.5), shine(b(32), 1.2, 1.6)
    # all of them pass, and all of them go home
    kick(b(32), 1.2)
    for k, ch, n in ((32, "C", 2), (34, "F", 1), (35, "G", 1)):
        low(ch, b(k), n, 1.1), chords(ch, b(k), n, 1.15, (0, .5, 1.5)), bed(ch, b(k), n + .1, 1.1, .8, .05)
    groove("all", b(32), 4, 1.1)
    play("clarinet", MOTIF, b(32), 1.1), play("marimba", "C5:.25 E5:.25 G5:.25 E5:.25 " * 2 + "F4:.25 A4:.25 C5:.25 F5:.25 G4:.25 B4:.25 D5:.25 G5:.25", b(32), .9), play("whistle", MOTIF, b(32), .5, 1), play("strings", "E5:1 D5:1 A5:1 B5:1", b(32), .7)
    water(s(18), 1, -.3), blip(s(18.5), "G5", .8, 1.4, -.4), blip(s(18.9), "C6", .8, 1.4, -.4), water(s(20.2), 1.5, 0)
    # and it is night
    low("Am", b(36), 2, .7, walk=False), low("G", b(38), 2, .6, walk=False), bed("Am", b(36), 2.1, .8, 1.2, .2), bed("G", b(38), 2.1, .7, 1.2, .3), bells(b(36), .8), bells(b(37), .5)
    play("celesta", "E6:.5 C6:.5 A5:1 D6:.5 B5:.5 G5:1", b(36), .8, room=.9), play("piano", "C5:2 B4:2", b(36), .7, long_=1.4, room=.8), water(s(21.6), .8)


# ---- ask for somebody ---------------------------------------------------------------------------

def ask():
    """Three wishes. Each is typed, then a line is drawn while nobody else plays, and then somebody is there and has an instrument."""
    at = ASK / BEAT
    b = lambda k: at + k  # noqa: E731
    s = lambda k: (at + k) * BEAT  # noqa: E731
    bed("C", b(0), 3.1, .5, 1.3, .3), play("piano", "E5:1 D5:1 C5:.9", b(0), .75, long_=1.4, room=.7)
    tapping(b(1), 11, 1 / 13, .9), tapping(b(6.1), 11, 1 / 13, .8), tapping(b(10.1), 11, 1 / 13, .8), tapping(b(2), 10, 1 / 15, 1), tapping(b(7.1), 9, 1 / 14, 1), tapping(b(11.1), 11, 1 / 17, 1)
    runs = ("C5 E5 G5 E5 A5 G5", "A4 C5 E5 D5 F5 E5", "F4 A4 C5 F5 G5 A5")
    for k, ch, notes in zip((3, 8, 12), ("Am", "F", "G"), runs):
        click(s(k), 1.2, 660), blip(s(k), "C5", .5, 1.4), bed(ch, b(k), 1.4, .55, 1.3, .15)
        for i, n in enumerate(notes.split()):  # the line
            play("pluck", f"{n}:.2", b(k + i / 6), .55 + .05 * i)
        for i in range(4):
            a = air(.12, 1800, 5200)
            put(a * np.sin(np.linspace(0, np.pi, len(a))) ** .7, s(k + i / 4), .036 * (1 + .4 * (i % 2)), -.2 + .05 * i, .2, "life")
        for i, n in enumerate(("G5", "B5", "D6")):  # the colour
            play("celesta", f"{n}:.5", b(k + 1 + .1 * i), .7, room=.7)
        shine(b(k + 1.33), .55, .6)
    # the hedgehog: small steps in the wood
    low("C", b(4.33), 2.6, .95, how="two"), bed("C", b(4.33), 2.8, .5), offbeats("C", b(4), 3, 1), groove("tiptoe", b(4), 4, .9), groove("snow", b(4), 4, .5)
    play("marimba", "E5:.5 D5:.25 E5:.25 C5:.5 G4:.5 A4:.5 C5:.5 E5:.6", b(4.5), 1.15)
    # the fox: she trots
    low("Dm", b(9.33), 1.7, 1, how="walk"), low("G", b(11), 1, 1, how="walk"), bed("Dm", b(9.33), 1.8, .6), bed("G", b(11), 1.1, .6), offbeats("Dm", b(9), 2, 1.1), groove("bounce", b(9), 3, .85, .5)
    play("clarinet", "F5:.5 A5:.25 F5:.25 D5:.5 F5:.25 E5:.25 D5:.5", b(9.5), 1.1)
    # and the hero: everybody, and up
    kick(b(13.33), 1.1), low("C", b(13.33), 1.7, 1.15, how="push"), low("G", b(15), 1, 1.1, how="push"), bed("C", b(13.33), 1.8, 1.15, .8, .05), bed("G", b(15), 1.3, 1, .9, .1), groove("march", b(13), 3, .95, .5), drums(b(13.5), 2, .6, ("bells",))
    play("strings", "G4:.25 C5:.25 E5:.5 G5:1.6", b(13.33), 1.25, room=.6), play("flute", "C5:.25 E5:.25 G5:.5 C6:.7 D6:.8", b(13.33), 1), play("whistle", "-:1 G5:.6 B5:.8", b(13.33), .5)
    blip(s(14.2), "E5", .9, 1.6), step(s(14.85), .7), breath(s(14.9), 1.0, 2.2, 5000)
    for i, n in enumerate(("G5", "B5", "D6", "G6")):
        play("celesta", f"{n}:.4", b(15.1 + .18 * i), .7, room=.9)


# ---- from far away ------------------------------------------------------------------------------

def space():
    at = SPACE / BEAT
    b = lambda k: at + k  # noqa: E731
    s = lambda k: (at + k) * BEAT  # noqa: E731
    # it is wide, and nearly quiet, and somebody flies
    for k, ch, n in ((0, "F", 2), (2, "Am", 2), (4, "Dm", 2), (6, "G", 2)):
        bed(ch, b(k), n + .2, .75 + .06 * k, 1.1, .5), low(ch, b(k), n, .55 + .05 * k, walk=False)
    play("flute", "C5:.5 F5:.5 A5:1 G5:.5 E5:.5 C5:1 D5:.5 F5:.5 A5:.9", b(0), .8, room=.9), play("strings", "A4:2 C5:2 D5:2 F5:2", b(0), .6, room=.9)
    for i, n in enumerate("F5 A5 C6 E6 C6 A5 E5 A5 C6 E6 D6 A5 F5 A5 D6 F6".split()):
        play("celesta", f"{n}:.3", b(i * .5), .32 + .015 * i, room=1)
    breath(s(.4), 2.4, 1.2, 2600)
    # the cursor lets go
    blip(s(5.6), "D6", .8, .4), breath(s(5.8), 1.1, 1.5, 4500), roll(b(6), 2, .9), shine(b(8), 1.3, 2), step(s(8), 1.6)
    # it is on the ground, and gives light: a whole tone up. And they come, all of them
    for k in range(5):
        for i in range(7):
            step(s(8.5 + .3 * k + i * .22), .4, (-.7 + .1 * i) if k % 2 else (.7 - .1 * i))
    global lift
    lift = 2
    kick(b(8), 1.2)
    for i, n in enumerate(("C5", "E5", "G5", "B5", "C6", "E6", "G6", "C7")):
        put(celesta(hz(n), 1.5), s(8) + i * .045, .14, -.6 + i * .17, .8)
    for k, ch, n, notes in ((8, "C", 4, MOTIF), (12, "F", 2, "A5:1 G5:1"), (14, "G", 2, "D5:.5 G5:.5 B5:1")):
        low(ch, b(k), n, 1.05), chords(ch, b(k), n, 1.1, (0, .5, 1.5, 2.5, 3)), groove("all", b(k), n, 1.1), bed(ch, b(k), n + .1, 1.1, .85, .1)
        for who, o, v in (("clarinet", 0, .95), ("whistle", 1, .55), ("flute", 0, .7), ("strings", 0, .95), ("celesta", 1, .75), ("marimba", 0, .7), ("kazoo", 0, .45)):
            play(who, notes, b(k), v, o, room=.5)
    play("marimba", "C5:.25 E5:.25 G5:.25 E5:.25 " * 4 + "F4:.25 A4:.25 C5:.25 F5:.25 " * 2 + "G4:.25 B4:.25 D5:.25 G5:.25 " * 2, b(8), .6), sample("bark", s(9.2), .15, -.3), sample("bark", s(10.4), .12, .3, .86), water(s(10), .8, -.3), water(s(10.6), .8, .3), birds(s(11.6), .8)
    # not even your cursor: the same four notes, slowly, and the chord is warm
    low("F", b(16), 2, .7, walk=False), bed("F", b(16), 2.1, .9, 1, .15), low("C", b(18), 5, .75, walk=False), bed("Cend", b(18), 5.6, .85, 1.2, .3)
    for who, v in (("clarinet", .6), ("strings", .6), ("celesta", .7), ("piano", .8)):
        play(who, "A5:1 G5:1 E5:3", b(16), v, 1 if who == "celesta" else 0, long_=1.1, room=.8)
    ticks(b(21), 3, .7), play("celesta", "G5:1 C6:1.5", b(20), .5, room=.9), blip(s(22.6), "G5", .5, .8)
    # the name has four letters, and the tune has four notes
    bed("F", b(24), 2.1, .7, 1.2, .2), bed("G", b(26), 2.1, .8, 1.1, .2), low("F", b(24), 2, .7, walk=False), low("G", b(26), 2, .8, walk=False)
    for i, n in enumerate(("E5", "D5", "C5", "G4")):
        click(s(24 + i), 1.1, 900), play("piano", f"{n}:1", b(24 + i), 1, long_=1.4, room=.7), play("celesta", f"{n}:1", b(24 + i), .7, 1, room=.7)
    # and home
    kick(b(28), .7), low("C", b(28), 4, 1, walk=False), bed("Cend", b(28), 4, 1.1, .9, .06), play("piano", "C4:3", b(28), .8, long_=1.4, room=.8), play("clarinet", "E5:3", b(28), .45, room=.9)
    for i, n in enumerate(("C5", "E5", "G5", "C6")):
        put(celesta(hz(n), 1.5), s(28.5) + i * .06, .11, -.4 + i * .25, .8)


# ---- the room, and the last touch ----------------------------------------------------------------

def rooms(x, long_=1.7, seed=3):
    """The echo of one warm room, for everything. The high notes die first."""
    r = np.random.default_rng(seed)
    n = int(long_ * SR)
    t = np.arange(n) / SR
    out = np.zeros((len(x) + n - 1, 2))
    for lo, hi, d in ((150, 700, 1.0), (700, 2800, .8), (2800, 8000, .45)):
        sos = signal.butter(2, (lo, hi), "band", fs=SR, output="sos")
        for c in (0, 1):
            ir = signal.sosfilt(sos, r.normal(size=n)) * np.exp(-t * 6.9 / (long_ * d)) * np.clip(t / .012, 0, 1)
            ir /= np.sqrt((ir ** 2).sum())
            src = .75 * x[:, c] + .25 * x[:, 1 - c]
            out[:, c] += signal.fftconvolve(src, ir)
    d = int(.018 * SR)
    return np.vstack([np.zeros((d, 2)), out])[:len(x)] * .3


def distance():
    """How far the camera is from the band. 0: in the middle of it. 1: it plays in a small strip on a screen."""
    marks = [(-1.2, 0), (.3, .35), (2.5, .45), (4, .3), (20, .25), (22, .1), (30, .1), (32, 0)]
    t = np.arange(N) / SR
    return np.interp(t, [SESSION + b * BEAT for b, _ in marks], [v for _, v in marks])[:, None]


def breathe():
    """How loud the band is: it gets small before it gets big."""
    marks = [(0, -3), (8, -2), (12, -4), (15.9, 0), (16, -1.5), (21.5, -1.5), (23.9, .5), (24, .5), (27, 0), (30, 0), (32, 0), (39.9, 1), (40, -1), (43.5, -3.5),
             (44, -4), (48, -4.5), (52, -3), (56, -1.5), (61.9, -1), (62, -4), (65.9, .5), (66, -3), (70.9, -3), (71, -2), (75.9, .5), (76, 1.8), (79.9, 1), (80, -4), (84, -4),
             (87, -4), (88.3, -1), (91.9, -1.5), (92, -4), (93.3, -.5), (95.9, -1), (96, -4), (97.2, -2), (97.3, 1.5), (99, 1),
             (100, -4.5), (105, -3), (107.9, .5), (108, 2), (115, 1.5), (116, -.5), (119, -2.5), (123, -4), (124, -2.5), (127.9, -1.5), (128, 0), (130, -1), (132, -4)]
    return 10 ** (np.interp(np.arange(N) / SR / BEAT, *zip(*marks)) / 20)[:, None]


def level(x, wanted=-17.3, top=.84):
    """Even, and never too loud: first slowly by ear, then a limit that sees what is coming."""
    e = np.sqrt(ndimage.uniform_filter1d((x ** 2).mean(1), int(.35 * SR)))
    e = np.maximum(e, 10 ** (-45 / 20))
    x = x * ((10 ** (-17 / 20) / e) ** .06)[:, None]
    sos = signal.butter(2, 120, "high", fs=SR, output="sos")
    x = x * 10 ** ((wanted - 20 * np.log10(np.sqrt((signal.sosfilt(sos, x, axis=0) ** 2).mean()))) / 20)
    p = ndimage.maximum_filter1d(np.abs(x).max(1), int(.012 * SR))
    g = ndimage.uniform_filter1d(np.minimum(1, top / np.maximum(p, 1e-6)), int(.012 * SR))
    return np.clip(x * g[:, None], -top, top)


def main(out):
    alone(), farm(), round_the_planet(), session(), ask(), space()
    band = bus["band"] + rooms(bus["band_room"])
    band *= breathe()
    small = signal.sosfilt(signal.butter(2, (190, 2600), "band", fs=SR, output="sos"), band, axis=0)
    small = .9 * (.65 * small + .35 * small[:, ::-1])
    far = distance()
    life = bus["life"] + rooms(bus["life_room"], 1.3, 5)
    # the band makes a little room for what happens
    duck = 1 - .22 * np.clip(ndimage.uniform_filter1d(np.abs(life).max(1), int(.12 * SR)) / .06, 0, 1)
    mix = (band * (1 - far) + small * far) * duck[:, None] + 1.3 * life
    mix = signal.sosfilt(signal.butter(2, 32, "high", fs=SR, output="sos"), mix, axis=0)
    t = np.arange(N) / SR
    mix *= np.clip((LENGTH - .02 - t) / 1.1, 0, 1)[:, None] ** 1.2
    mix = level(mix)
    mix *= np.clip((LENGTH - .02 - t) / .5, 0, 1)[:, None]
    with wave.open(out, "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    print("bars, in dB:", " ".join(f"{b}:{20 * np.log10(np.sqrt((mix[int(b * BAR * SR):int((b + 1) * BAR * SR)] ** 2).mean()) + 1e-9):.0f}" for b in range(round(LENGTH / BAR))))


if __name__ == "__main__":
    main(sys.argv[1])
