"""Moss's clips as lists of poses. 12 fps unless a clip says otherwise.

Each clip: dict(frames=[Pose], fps, loop, speed, notes, events, hold).
- speed: px per frame the plugin should move the sprite (in-place gaits), 0 = stays put
- events: {frame index: name}, e.g. "bark" for the sound
- hold: [first, last] frames the plugin may hold or repeat while it waits
Frame space: Moss's model sits at +8, +12 in the 80x64 frame (see mossrig.FRAMES).
"""
from __future__ import annotations

import math
from dataclasses import replace

import gaits as g
import poses as P
from mossrig import FRAMES, HEAD_X0, MOSS, Pose, head_offset

FPS = 12
FX0, FY0 = FRAMES["moss"][2], FRAMES["moss"][3]


def clip(frames, fps=FPS, loop=True, speed=0.0, notes="", events=None, hold=None, use=""):
    return {"frames": frames, "fps": fps, "loop": loop, "speed": speed, "notes": notes,
            "events": events or {}, "hold": hold, "use": use}


def mouth(p: Pose):
    """The tip of the muzzle in frame space."""
    ox, oy = head_offset(p, MOSS)
    return FX0 + HEAD_X0 + ox + 25, FY0 + oy + 19


def crown(p: Pose):
    ox, oy = head_offset(p, MOSS)
    return FX0 + HEAD_X0 + ox + 12, FY0 + oy


def breath(i, n):
    return 0.5 - 0.5 * math.cos(2 * math.pi * i / n)


# --- travel ------------------------------------------------------------------
def idle():
    n = 24
    fr = [Pose(dy=0.7 * breath(i, n), squash=1.0 - 0.012 * breath(i, n), wag=g.wave(i, n, 4.0),
               blink=i in (19, 20)) for i in range(n)]
    return clip(fr, notes="Breathing, a slow tail sway and a blink.", use="Default rest. Between turns.")


def walk():
    n, stride, lift, duty = 12, 7.0, 2.2, 0.72
    feet = g.gait(n, g.WALK, duty, stride, lift)
    fr = []
    for i in range(n):
        bob = 0.5 + 0.5 * math.cos(4 * math.pi * i / n)
        fr.append(Pose(dy=0.6 * bob, feet=feet[i], pitch=g.wave(i, n, 0.8, 0.25, 2),
                       head=(0, 1 if bob > 0.75 else 0), wag=g.wave(i, n, 6.0, 0.1)))
    return clip(fr, speed=round(stride / (duty * n), 3), notes="4-beat walk: near hind, near fore, far hind, far fore.",
                use="Slow moves: going to the pen, coming back.")


def trot():
    n, stride, lift = 8, 9.0, 3.0
    feet = g.gait(n, g.TROT, 0.5, stride, lift)
    fr = []
    for i in range(n):
        up = math.sin(2 * math.pi * (2 * i / n + 0.15)) * 0.5 + 0.5
        fr.append(Pose(dy=-1.4 * up + 0.4, feet=feet[i], head=(0, -1 if up > 0.6 else 0),
                       wag=8 + g.wave(i, n, 10.0, 0.3, 2), expr="pant"))
    return clip(fr, speed=round(stride / (0.5 * n), 3), notes="Diagonal trot with a happy bounce.",
                use="Everyday travel while Claude works. Herding arcs (the plugin moves the sprite on the arc).")


def gallop():
    n, stride, lift, duty = 8, 16.0, 4.0, 0.38
    feet = g.gait(n, g.GALLOP, duty, stride, lift)
    fr = []
    for i in range(n):
        t = i / n
        ext = math.cos(2 * math.pi * (t - 0.25))
        fr.append(Pose(dy=-2.5 * max(0.0, -ext) + 0.5, pitch=6 * math.sin(2 * math.pi * (t - 0.05)), feet=feet[i],
                       hips={"NF": (1.5 * ext, 0), "FF": (1.5 * ext, 0), "NB": (-1.5 * ext, 0), "FB": (-1.5 * ext, 0)},
                       head=(1 if ext > 0.5 else 0, 0), tail="level", wag=g.wave(i, n, 8.0, 0.4), expr="zoom"))
    return clip(fr, speed=round(stride / (duty * n), 3), notes="Rotary gallop with one gathered suspension.",
                use="Zoomies, fast runs, run off for the stick.")


def stalk():
    """The herding creep: low, slow, eyes locked."""
    n, stride, lift, duty = 16, 5.0, 1.4, 0.8
    feet = g.gait(n, g.WALK, duty, stride, lift)
    base = P.crouch()
    fr = []
    for i in range(n):
        fr.append(replace(base, feet={k: (base.feet.get(k, (0, 0))[0] + v[0], v[1]) for k, v in feet[i].items()},
                          dy=base.dy + 0.3 * math.cos(4 * math.pi * i / n)))
    return clip(fr, speed=round(stride / (duty * n), 3), notes="Low, slow creep with a fixed stare.",
                use="Long tool runs; stalking the sheep before a gather.")


# --- rest --------------------------------------------------------------------
def _seq(a, b, n, ease=True):
    return [P.tween(a, b, g.ease((i + 1) / n) if ease else (i + 1) / n) for i in range(n)]


def sit_down():
    fr = _seq(P.stand(), P.sit(), 6)
    return clip(fr, loop=False, notes="Stand to sit.", use="Before a wait.")


def sit():
    n = 24
    s = P.sit()
    fr = [replace(s, dy=s.dy + 0.5 * breath(i, n), wag=s.wag + (4 if i % 12 in (3, 4) else 0),
                  blink=i in (15, 16)) for i in range(n)]
    return clip(fr, notes="Sitting, breathing, a tail tap and a blink.", use="Waiting for you: a permission prompt.")


def sit_wait():
    n = 32
    s = P.sit()
    fr = []
    for i in range(n):
        expr = "tilt" if 12 <= i < 26 else "alert"
        fr.append(replace(s, dy=s.dy + 0.5 * breath(i, n), expr=expr, head=(s.head[0], s.head[1] + (1 if expr == "tilt" else 0)),
                          wag=s.wag + 3 * math.sin(2 * math.pi * i / 8), blink=i in (8, 9)))
    return clip(fr, notes="Sits and looks up, then tilts the head: \"well?\"",
                use="A question or an answer that waits for you.", hold=[12, 25])


def stand_up():
    fr = _seq(P.sit(), P.stand(), 5)
    return clip(fr, loop=False, notes="Sit to stand.")


def lie_down():
    fr = _seq(P.stand(), P.lie(), 8)
    return clip(fr, loop=False, notes="Stand to lie down.")


def lie():
    n = 24
    s = P.lie()
    fr = [replace(s, dy=s.dy + 0.5 * breath(i, n), squash=1 - 0.012 * breath(i, n), blink=i in (17, 18),
                  wag=s.wag + g.wave(i, n, 3.0)) for i in range(n)]
    return clip(fr, notes="Lying down, head up, breathing.", use="Idle for a while.")


def nap():
    fr = _seq(P.lie(), P.lie(expr="sleepy"), 4) + [P.lie(expr="sleepy")] * 4 + _seq(P.lie(expr="sleepy"), P.sleep(), 6)
    return clip(fr, loop=False, notes="Lie to sleep: the eyes get heavy, the head goes down.")


def sleep():
    n = 16
    s = P.sleep()
    fr = []
    for i in range(n):
        b = breath(i, n)
        hx, hy = crown(s)
        z = []
        k = i / n
        z.append(("z_small", hx + 17 + 3 * k, hy + 4 - 8 * k))
        if k > 0.4:
            z.append(("z_big", hx + 21 + 3 * (k - 0.4), hy - 10 * (k - 0.4)))
        fr.append(replace(s, dy=s.dy + 0.6 * b, squash=1 - 0.015 * b, fx=z))
    return clip(fr, fps=8, notes="Curled asleep, slow breathing, z's float up. 8 fps ambient.",
                use="Long idle, night, after the session ends.")


def wake_up():
    fr = ([replace(P.sleep(), expr="sleepy")] * 3 + _seq(replace(P.sleep(), expr="sleepy"), P.lie(), 4)
          + [P.lie(blink=True), P.lie()] + _seq(P.lie(), P.stand(), 6))
    return clip(fr, loop=False, notes="Sleep to stand: eyes open, head up, gets up.", use="A new prompt after a long idle.")


# --- herding -----------------------------------------------------------------
def the_eye():
    n = 16
    c = P.crouch()
    fr = [replace(c, dy=c.dy + 0.3 * breath(i, n), wag=c.wag + (3 if i in (6, 7) else 0)) for i in range(n)]
    return clip(fr, notes="The eye: the herding crouch and stare. Only the breath and the tail tip move.",
                use="Focus: Claude reads files or thinks. Also before a gather.")


def crouch_down():
    return clip(_seq(P.stand(), P.crouch(), 5), loop=False, notes="Stand into the eye.")


def play_bow():
    n = 16
    fr = _seq(P.stand(expr="happy"), P.bow(), 4)
    b = P.bow()
    for i in range(n - 4):
        fr.append(replace(b, wag=b.wag + 18 * math.sin(2 * math.pi * i / 4), dx=0.4 * math.sin(2 * math.pi * i / 4),
                          expr="happy" if i < 6 else "pant"))
    return clip(fr, notes="Front down, rump up, tail going. \"Let's play!\"", use="A task done fast; the start of a session.",
                hold=[4, 15])


# --- acting ------------------------------------------------------------------
def _wag(n, amp, mid, expr, wiggle=0.0, note="", use=""):
    fr = []
    for i in range(n):
        s = math.sin(2 * math.pi * i / n)
        fr.append(Pose(wag=mid + amp * s, dx=wiggle * s, pitch=0.6 * wiggle * s, expr=expr, blink=False))
    return clip(fr, notes=note, use=use)


def wag_slow():
    return _wag(12, 12, 4, "neutral", note="A slow, content tail wag.", use="Calm good news.")


def wag():
    return _wag(8, 18, 10, "happy", 0.3, note="A happy wag.", use="A tool call works.")


def wag_fast():
    return _wag(4, 22, 16, "pant", 0.6, note="A very fast wag with a rump wiggle.", use="Tests pass; a big win.")


def tilt():
    n = 18
    fr = []
    for i in range(n):
        tilted = 4 <= i < 15
        fr.append(Pose(expr="tilt" if tilted else "alert", head=(0, 1 if tilted else 0), blink=i == 11,
                       wag=g.wave(i, n, 4.0)))
    return clip(fr, notes="Alert, then a head tilt: \"hm?\"", use="Claude asks a question. An error that needs a look.",
                hold=[4, 14])


def bark():
    seq = [("alert", (0, 0), 1.0), ("alert", (0, -1), 1.02), ("bark", (1, 0), 0.96), ("bark", (1, 0), 0.97),
           ("alert", (0, 0), 1.0), ("alert", (0, 0), 1.0), ("alert", (0, 0), 1.0), ("alert", (0, 0), 1.0)]
    fr = []
    for i, (e, h, sq) in enumerate(seq):
        p = Pose(expr=e, head=h, squash=sq, wag=14 if e == "bark" else 6)
        if e == "bark":
            mx, my = mouth(p)
            p.fx = [("bark", mx + 2, my - 4)]
        fr.append(p)
    return clip(fr, notes="One bark with a small recoil. The sound event is on frame 2.",
                events={2: "bark"}, use="Done: the turn ends. A sheep gets away.")


def blep():
    n = 24
    fr = [Pose(expr="blep" if 6 <= i < 20 else "neutral", blink=i == 13, wag=g.wave(i, n, 4.0)) for i in range(n)]
    return clip(fr, notes="The tongue pops out and stays a moment.", use="Just because. Rare idle variety.")


def happy_hop():
    seq = [(1.0, 0, 0), (0.92, 1.5, 0), (1.05, -3, 3), (1.04, -5, 5), (1.0, -4, 4), (1.0, -1.5, 2), (0.92, 1.2, 0),
           (0.97, 0.4, 0), (1.0, 0, 0), (1.0, 0, 0)]
    fr = []
    for i, (sq, dy, lift) in enumerate(seq):
        p = Pose(squash=sq, dy=dy, feet={k: (0.0, max(0.0, -dy) + 0.5 * lift) for k in ("NF", "FF", "NB", "FB")}, expr="happy",
                 wag=20 + 15 * math.sin(i * 1.6))
        hx, hy = crown(p)
        if i >= 2:
            k = (i - 2) / 7
            p.fx = [("heart", hx + 17, hy + 4 - 6 * k)] if i < 9 else [("heart_small", hx + 18, hy - 2)]
        fr.append(p)
    return clip(fr, loop=False, notes="A little hop on the spot with a heart.", use="Tests pass. You say thanks.")


def shake():
    fr = [Pose(squash=0.97, dy=0.5, expr="squint")]
    for i in range(10):
        s = 1 if i % 2 == 0 else -1
        p = Pose(dx=0.8 * s, pitch=2.5 * s, head=(-s, 0), wag=10 + 30 * s, expr="squint", squash=0.99)
        if i in (1, 3, 5, 7):
            p.fx = [("drop", 10 + (i * 7) % 20, 26 - i), ("drop_small", 60 - (i * 5) % 14, 22 + i),
                    ("drop_small", 34 + (i * 3) % 9, 16 + (i % 3))]
        fr.append(p)
    fr += [Pose(expr="happy"), Pose(expr="happy")]
    return clip(fr, loop=False, notes="A full-body shake with flying drops.", use="Shakes off an error. After a drink or a dig.")


def sneeze():
    seq = [("neutral", (0, 0)), ("neutral", (0, -1)), ("squint", (0, -1)), ("squint", (0, -2)),
           ("squint", (1, 2)), ("squint", (1, 1)), ("neutral", (0, 0)), ("blep", (0, 0)), ("blep", (0, 0)), ("neutral", (0, 0))]
    fr = []
    for i, (e, h) in enumerate(seq):
        p = Pose(expr=e, head=h, squash=0.95 if i == 4 else 1.0)
        if i in (4, 5):
            mx, my = mouth(p)
            p.fx = [("puff" if i == 4 else "puff_small", mx + 1, my - 1)]
        fr.append(p)
    return clip(fr, loop=False, notes="Build-up, a tiny sneeze, then a blep.", use="Dust: a big search or a long log.")


def sniff():
    n = 12
    base = Pose(pitch=-10, dy=2.0, head=(6, 13), expr="sniff", feet={"NF": (0.5, 0.0), "FF": (0.5, 0.0)})
    fr = [replace(base, head=(6 + (1 if i % 6 in (2, 3) else 0), 13 + (1 if i % 4 in (1, 2) else 0)),
                  wag=g.wave(i, n, 8.0)) for i in range(n)]
    return clip(fr, notes="Nose to the ground, sniffing.", use="Search and grep.")


def dig():
    n = 8
    base = Pose(pitch=-10, dy=2.0, head=(5, 11), expr="sniff", wag=15)
    fr = []
    for i in range(n):
        u = i / n
        nf = g.foot(u, 0.5, 6.0, 3.0)
        ff = g.foot(u + 0.5, 0.5, 6.0, 3.0)
        p = replace(base, feet={"NF": (2.0 + nf[0], nf[1]), "FF": (2.0 + ff[0], ff[1])},
                    wag=15 + 10 * math.sin(2 * math.pi * i / 4))
        p.fx = [("dirt", 18 - 4 * (i % 4), 52 - 3 * (i % 4)), ("dirt_small", 22 - 5 * ((i + 2) % 4), 50 - 4 * ((i + 2) % 4))]
        fr.append(p)
    return clip(fr, notes="Front paws dig in turn; dirt flies back.", use="Deep work: a long build or a refactor.")


def jump(high=12):
    """high: how far his body goes up. The band above the prompt has room for 7."""
    seq = [  # (squash, dy, pitch, front lift, hind lift, dx)
        (1.0, 0, 0, 0, 0, 0), (0.93, 1.5, -4, 0, 0, 0), (0.9, 2.0, -6, 0, 0, 0),
        (1.06, -3, 14, 6, 0, 1), (1.04, -8, 10, 7, 4, 2), (1.0, -11, 4, 6, 6, 3), (1.0, -12, -2, 5, 7, 4),
        (1.0, -10, -8, 4, 6, 5), (1.02, -6, -12, 2, 5, 6), (1.0, -2, -8, 0, 4, 7), (0.9, 1.5, -2, 0, 0, 8),
        (0.95, 0.5, 0, 0, 0, 8), (1.0, 0, 0, 0, 0, 8), (1.0, 0, 0, 0, 0, 8),
    ]
    fr = []
    for sq, dy, pitch, fl, hl, dx in seq:
        dy = dy * high / 12 if dy < 0 else dy
        air = max(0.0, -dy)  # airborne paws ride with the body, then tuck
        fl, hl = (air + 0.5 * fl if fl else 0.0), (air + 0.5 * hl if hl else 0.0)
        fr.append(Pose(squash=sq, dy=dy, pitch=pitch, expr="pant" if dy < -2 else "alert",
                       feet={"NF": (2.0 if fl else 0.0, fl), "FF": (1.5 if fl else 0.0, fl),
                             "NB": (-2.0 if hl else 0.0, hl), "FB": (-1.5 if hl else 0.0, hl)},
                       wag=10 + pitch, tail="level" if dy < -2 else "fall"))
    return clip(fr, loop=False, notes="A fence jump on the spot: crouch, take-off, arc, land.",
                use="Clears a blocker. Plays over a fence prop; the plugin moves the sprite about 2 px per airborne frame.")


def stretch():
    s = P.stand()
    front = Pose(pitch=-14, pivot=(MOSS.bx - 8, MOSS.by + 2), dy=1.5, head=(2, 2), expr="sleepy",
                 feet={"NF": (9.0, 0.0), "FF": (8.0, 0.0)}, wag=25)
    back = Pose(pitch=6, dx=2.0, head=(1, -1), expr="happy", feet={"NB": (-6.0, 0.0), "FB": (-5.0, 0.0),
                                                                        "NF": (-2.0, 0.0), "FF": (-2.0, 0.0)}, wag=5)
    fr = _seq(s, front, 5) + [front] * 4 + _seq(front, back, 5) + [back] * 3 + _seq(back, s, 4)
    return clip(fr, loop=False, notes="A big front stretch, then a back stretch.", use="The start of a session. Wake up.")


def spin():
    """A happy hop-turn: hop, turn in the air, land facing back, hop again."""
    hop = [(0.92, 1.2), (1.04, -4), (1.0, -6), (1.0, -5), (0.92, 1.0), (1.0, 0)]
    fr = []
    for k in range(2):
        for i, (sq, dy) in enumerate(hop):
            flip = (k == 0 and i >= 3) or (k == 1 and i < 3)
            fr.append(Pose(squash=sq, dy=dy, expr="happy", wag=25,
                           feet={l: (0.0, max(0.0, -dy) + (1.5 if dy < -2 else 0)) for l in ("NF", "FF", "NB", "FB")}, flip=flip))
    return clip(fr, loop=False, notes="Victory spin: two hop-turns, back to facing right.",
                use="A big success: a PR merged, all tests green.")


def _prop(name):
    from pathlib import Path

    from PIL import Image
    p = Path(__file__).resolve().parents[2] / "build" / "world" / "props" / f"{name}.png"
    if not p.exists():  # the built pack has the same picture
        p = Path(__file__).resolve().parents[2] / "export" / "gysa-assets" / "props" / f"{name}.png"
    return Image.open(p).convert("RGBA")


def drink():
    """Laps water from the bowl: head down, tongue in and out."""
    n = 8
    bowl = _prop("water_bowl")
    fr = []
    for i in range(n):
        lap = i % 4 in (1, 2)
        p = Pose(pitch=-10, dy=2.0, head=(6, 13 + (1 if lap else 0)), expr="lick" if lap else "sniff",
                 feet={"NF": (0.5, 0.0), "FF": (0.5, 0.0)}, wag=g.wave(i, n, 6.0))
        mx, my = mouth(Pose(pitch=-10, dy=2.0, head=(6, 13)))
        p.props = [(bowl, mx - bowl.width // 2 - 4, FY0 + 49 - bowl.height + 1, "front")]
        fr.append(p)
    return clip(fr, notes="Drinks from the water bowl (the bowl is in the frame).", use="A pause; after a long run.")


def carry():
    """Trots back with the stick in the mouth: the trot with a stick prop."""
    c = trot()
    stick = _prop("stick")
    fr = []
    for p in c["frames"]:
        q = replace(p, expr="carry")
        mx, my = mouth(q)
        q.props = [(stick, mx - 9, my + 1, "front")]
        fr.append(q)
    return clip(fr, speed=c["speed"], notes="Trots with a stick in the mouth.",
                use="Comes back with the stick: the result of a long task arrives.")


# --- turning: the front and back views ------------------------------------------
def turn():
    """Right to left through the front view, with a small dip and bounce."""
    from views import View
    fr = [Pose(wag=6), Pose(squash=0.96, dy=0.5, head=(0, 1), wag=10),
          View("front34", bob=0.5, wag=6), View("front", bob=0.5), View("front", bob=-0.5),
          View("front34", flip=True, bob=-0.5, wag=6), Pose(wag=6, flip=True)]
    return clip(fr, loop=False, notes="Turns round through the 3/4 and front views. Starts facing right, ends "
                                      "facing left.",
                use="Any change of direction. Mirror the strip to turn from left to right. Then use the mirrored strips.")


def turn_away():
    """Right to left through the back view: turns away from us."""
    from views import View
    fr = [Pose(wag=6), Pose(squash=0.96, dy=0.5, wag=10),
          View("back34", bob=0.5, wag=1), View("back", bob=0.5, wag=1), View("back", bob=-0.5, wag=-1),
          View("back34", flip=True, bob=-0.5, wag=-1), Pose(wag=6, flip=True)]
    return clip(fr, loop=False, notes="Turns round through the 3/4 back and back views. Starts facing right, ends "
                                      "facing left.",
                use="A change of direction at the far side of a circle or an arc (the turn away from the viewer).")


def circle():
    """Trots a small circle: right, toward us, left, away. The plugin moves the
    sprite round a small ellipse; the clip itself stays in place."""
    from views import View
    t = trot()["frames"]
    a, b = {"NF": (0.0, 2.6), "FB": (0.0, 2.0)}, {"FF": (0.0, 2.6), "NB": (0.0, 2.0)}
    fr = [replace(p) for p in t[:4]]
    fr += [View("front34", expr="pant", lifts=a, bob=-1.0, wag=6)]
    fr += [View("front", expr="happy", lift=(3.0, 0.0), bob=-1.0), View("front", expr="happy", lift=(0.0, 3.0), bob=-1.0)]
    fr += [View("front34", flip=True, expr="pant", lifts=b, bob=-1.0, wag=6)]
    fr += [replace(p, flip=True) for p in t[4:]]
    fr += [View("back34", flip=True, lifts=a, bob=-1.0, wag=2)]
    fr += [View("back", lift=(0.0, 3.0), bob=-1.0, wag=2), View("back", lift=(3.0, 0.0), bob=-1.0, wag=-2)]
    fr += [View("back34", lifts=b, bob=-1.0, wag=-2)]
    return clip(fr, notes="A trot round a small circle: right, toward the viewer, left, away. Frames 0-3 move right, "
                          "4-7 come toward the viewer (3/4, front, front, 3/4), 8-11 move left, 12-15 go away.",
                use="Circle and gather: an error; gathering the sheep. The plugin moves the sprite round an ellipse "
                    "(about 3 px per frame).")


def _diag(i, n, fore=3.0, hind=2.2):
    """Front / back view walk: diagonal pairs (left fore with right hind) lift together."""
    s = math.sin(2 * math.pi * i / n)
    a, b = max(0.0, s), max(0.0, -s)
    return (fore * a, fore * b), (hind * b, hind * a), -0.6 * abs(s), s


def walk_toward():
    """Walks toward us: the front view, legs in diagonal pairs."""
    from views import View
    n = 8
    fr = []
    for i in range(n):
        fore, hind, bob, _ = _diag(i, n)
        fr.append(View("front", lift=fore, hlift=hind, bob=bob))
    return clip(fr, notes="Walks toward the viewer, in place. Legs move in diagonal pairs.",
                use="Comes forward to the user: an answer is ready, a question for the user. The plugin moves the "
                    "sprite down the band by about 0.5 px per frame, or keeps it still.")


def walk_away():
    """Walks away from us: the back view, the tail swings with the steps."""
    from views import View
    n = 8
    fr = []
    for i in range(n):
        fore, hind, bob, s = _diag(i, n)
        # from behind the hind paws are near (they lift high), the fore paws far
        fr.append(View("back", lift=fore, flift=hind, bob=bob, wag=1.5 * s))
    return clip(fr, notes="Walks away from the viewer, in place. The tail swings with the steps.",
                use="Goes back out into the field after a task. The plugin moves the sprite up the band by about "
                    "0.5 px per frame, or keeps it still.")


def look_back():
    """Stands with its back to us and looks out over the meadow."""
    from views import View
    n = 24
    fr = [View("back", bob=0.6 * breath(i, n), wag=(2 if i % 12 in (5, 6) else 0)) for i in range(n)]
    return clip(fr, notes="Seen from behind, breathing, a tail sway. Watches the field.",
                use="Watches over a long run in the background; the end of a session at dusk.")


CLIPS = {
    "turn": turn, "turn_away": turn_away, "circle": circle, "look_back": look_back,
    "walk_toward": walk_toward, "walk_away": walk_away,
    "drink": drink, "carry": carry,
    "idle": idle, "walk": walk, "trot": trot, "gallop": gallop, "stalk": stalk,
    "sit_down": sit_down, "sit": sit, "sit_wait": sit_wait, "stand_up": stand_up,
    "lie_down": lie_down, "lie": lie, "nap": nap, "sleep": sleep, "wake_up": wake_up,
    "crouch_down": crouch_down, "the_eye": the_eye, "play_bow": play_bow,
    "wag_slow": wag_slow, "wag": wag, "wag_fast": wag_fast, "tilt": tilt, "bark": bark, "blep": blep,
    "happy_hop": happy_hop, "shake": shake, "sneeze": sneeze, "sniff": sniff, "dig": dig, "jump": jump,
    "stretch": stretch, "spin": spin,
}
