"""Miso, the orange cat: pretends not to care, and is always there. This is the example: one whole character in one file.

It has five parts: who he is, the drawing, the small one, the moves, and the faces. GUIDE.md says what each must have.
Do not copy a move, a shape or a worn thing from here. Look at how it is done, and find what only your animal would do.
"""

from PIL import Image, ImageOps

from critter import Drawing, turned
from joins import tracked
from motion import arc, bits, bowl, gait, keys, mirror, paws, soft, wave

# ---- who he is
NAME = "Miso"
ABOUT = "I'm only here because it's warm."
SCENE = "roofs"
MOVES = "walks"
WORDS = {"pass": "Fine. I'm impressed.", "merged": "I knew it.", "compact": "A short milk break", "helper": ["kitten", "kittens"]}
# who moves how between two poses: the eyes go first, the tail goes last (joins.py says what the numbers are)
MANNER = (dict(head=.34, tail=-.3, tip=-.35, hip=-.12), 0, 0)

# ---- the drawing: one function, and every pose is a set of numbers for it
COAT = ("#8f3d16", "#d8702a", "#f2963f", "#ffbd6e")
FAR = ("#813614", "#b95a22", "#d67830", "#e58a3c")
WHITE = ("#b07a56", "#f3d9bd", "#fff3e2", "#fffdf8")
STRIPE = ("#c4571d",) * 4
FARSTRIPE = ("#a84a1a",) * 4
BAND = ("#12696b", "#1c8f8d", "#2fb8b0", "#8be6da")
PINK = ("#c0506a", "#f08a9c", "#ffb0bb", "#ffc9d0")
P = {"K": "#2b1712", "a": "#b5651f", "W": "#ffffff", "n": "#e8667e", "m": "#8f4a30", "o": "#8a5a12", "y": "#f7c02f", "Y": "#fff0a0",
     "c": "#ffa98a", "w": "#fffdf8", "t": "#ff8fa6", "d": "#8f2f46"}

# the tail, from its root: six points, so that any shape can become any other
TAILS = {
    "ask": [(0, 0), (-10.4, -.6), (-16.4, -8), (-15, -17.6), (-9, -21), (-5.4, -17.2)],
    "low": [(0, 0), (-5, 1.6), (-10, 2), (-13, -.4), (-14, -4.4), (-12, -7.6)],
    "up": [(0, 0), (-6, -6), (-9, -13), (-10, -20), (-9, -27), (-5, -31)],
    "out": [(0, 0), (-4, -1.4), (-7.6, -3.4), (-9.6, -7), (-10, -11), (-8, -15)],
    "wrap": [(0, 0), (-4, 2.4), (4, 3.4), (12, 3), (20, 2.6), (27, 1.4)],
}


def mix(a, b, k):
    return [tuple(p + (q - p) * k for p, q in zip(u, v)) for u, v in zip(a, b)]


@tracked
def draw(sit=1.0, hip=None, chest=None, nh=None, fh=None, nf=None, ff=None, head=(0, 0, 0), tail="ask", tip=0, ears=0, eyes="open", mouth="shut",
         x=0, y=0, w=80, left=0, puff=0, before=None, after=None, paw=None, bell=0, front=True):
    """sit: 1 on his seat, 0 on four feet. paw: where the near front paw is when it does something."""
    k = sit
    lerp = lambda a, b: tuple(p + (q - p) * k for p, q in zip(a, b))  # noqa: E731
    hip = hip or lerp((25, 45.4), (33.4, 50.4))
    chest = chest or lerp((47, 45), (47, 44))
    nh = nh or lerp((22.6, 60), (37, 60))
    fh = fh or lerp((31, 60), (41, 60))
    nf = nf or lerp((47, 60), (49, 60))
    ff = ff or lerp((54, 60), (54.6, 60))
    hx, hy = hip
    cx, cy = chest
    d = Drawing(w, 64)
    s = d.shape
    X, Y = left + x, y
    if before:
        d.move(left)
        before(d)
    d.move(X, Y)

    # the tail
    pts = mix(TAILS[tail[0]], TAILS[tail[1]], tail[2]) if isinstance(tail, tuple) else TAILS[tail]
    root = (hx - 7.4 + (1 - k) * .6, hy + 7.2 * k - 3 * (1 - k))
    pts = [(root[0] + a, root[1] + b) for a, b in pts]
    pts = [(a + tip * (i / 5) ** 2 * .9, b - abs(tip) * (i / 5) ** 2 * .3) for i, (a, b) in enumerate(pts)]

    def draw_tail():
        r = [3.2 + puff, 3.2 + puff, 3.1 + puff * 1.2, 3 + puff * 1.2, 2.8 + puff, 1.8 + puff * .5]
        t = d.part(s().limb(pts, r), COAT)
        for i in (1, 2, 3, 4):
            (ax, ay), (bx, by) = pts[i], pts[min(5, i + 1)]
            n = max(1e-6, ((bx - ax) ** 2 + (by - ay) ** 2) ** .5)
            ux, uy = (by - ay) / n * 3.4, -(bx - ax) / n * 3.4
            mx, my = ax + (bx - ax) * .4, ay + (by - ay) * .4
            d.part(s().limb([(mx - ux, my - uy), (mx + ux, my + uy)], [.9, .9]), STRIPE, line=False, on=[t])
    wraps = tail == "wrap" or (isinstance(tail, tuple) and tail[1] == "wrap" and tail[2] > .5)
    if not wraps:
        draw_tail()

    def leg(top, foot, r0, r1, ramp, white=True):
        (ax, ay), (bx, by) = top, foot
        d.part(s().limb([(ax, ay), ((ax + bx) / 2, (ay + by) / 2), (bx - .8, by - 1.6)], [r0, (r0 + r1) / 2, r1]), ramp)
        d.part(s().oval(bx + .6, by - .3, 3.8, 2.4), WHITE if white else ramp, seam=True)

    # far legs
    if k < .6:
        leg((hx + 6, hy + 5), fh, 3.6, 2.6, FAR, False)
    leg((cx + 5, cy + 2), ff, 3.5, 2.7, FAR, False)
    # body
    rx, ry = 8.4 + 4.6 * k, 8.2 + 2.4 * k
    body = d.part(s().oval(hx, hy, rx, ry).limb([(hx + 2.6 * k, hy - 3.4 * k), ((hx + cx) / 2, (hy + cy) / 2 - 1.4 * k + .6 * (1 - k)), (cx - 1 * k, cy - 8 * k)], [7.8 + 2.8 * k, 7.6 + 1.8 * k, 8 + .4 * k]).oval(cx, cy, 7.6, 8.4 + 1.6 * k), COAT)
    top = lambda t: (hx + (cx - hx) * t - 6.6 * k + 1, hy + (cy - hy) * t - (ry - .4) * (1 - .1 * k) - 3 * k * t)  # noqa: E731
    for t in (.02, .3, .58):
        a = top(t)
        d.part(s().limb([(a[0] - .6, a[1] - 1), (a[0] + 1.6 + 1.6 * k, a[1] + 5.8)], [1.2, .8]), STRIPE, line=False, on=[body])
    # white bib
    d.part(s().poly([(cx + 2, cy - 9), (cx + 8.6, cy - 8), (cx + 9.6, cy - 1), (cx + 7, cy + 7 - 3 * (1 - k)), (cx + 3, cy + 6 - 3 * (1 - k)), (cx + 1, cy - 2)], 1.4), WHITE, seam=False)
    # near hind leg
    if k >= .5:
        h = d.part(s().oval(hx - 2.4, hy + 2.6, 9.6, 8.2).oval(hx + 3.6, 59.6, 5.4, 2.4), COAT)
        d.part(s().limb([(hx - 9, hy - .4), (hx - 4.4, hy + 1.6)], [1.1, .8]), STRIPE, line=False, on=[h])
        d.part(s().oval(nh[0] + 2.4, 59.8, 4, 2.2), WHITE)
    else:
        h = d.part(s().oval(hx - 1, hy + 3.4, 6.8, 7).limb([(hx - 2, hy + 7), (nh[0] - 1.2, nh[1] - 1.8)], [4, 2.8]), COAT)
        d.part(s().limb([(hx - 7, hy + 3), (hx - 3, hy + 4.4)], [1, .7]), STRIPE, line=False, on=[h])
        d.part(s().oval(nh[0] + .6, nh[1] - .3, 4, 2.4), WHITE)
    if wraps:
        draw_tail()
    if front and paw is None:
        leg((cx + .4, cy + 1), nf, 3.9, 2.9, COAT)

    kx, ky, turn = head
    HX, HY = X + cx - 47 + kx + 5 * (1 - k), Y + cy - 44 + ky + 4 * (1 - k)
    J = (47, 34)
    # collar
    d.move(X + cx - 47 + (kx + 5 * (1 - k)) * .7, Y + cy - 44 + (ky + 4 * (1 - k)) * .7, turn * .6, J)
    d.part(s().limb([(38.6, 34.4), (47, 37.6), (57, 35.8)], [1.6, 1.7, 1.5]), BAND)
    d.dots([".oo.", "oYyo", "oyyo", ".oo."], 48 + bell, 39, P)
    # ears: 0 up, 1 back and flat
    d.move(HX, HY, turn, J)
    e = ears
    d.part(s().poly([(52, 15), (61 - 5 * e, 6.4 + 4 * e), (64, 20)], .9), COAT)
    d.part(s().poly([(37, 20), (37.4 - 4 * e, 6.6 + 5.4 * e), (49.6, 13.6)], .9), COAT)
    d.part(s().poly([(39.6 - e, 16.4), (39.8 - 3 * e, 10.8 + 3.6 * e), (45, 14)], .4), PINK, line=False)
    if e < .5:
        d.part(s().poly([(57, 14), (60.6, 9.8), (61.8, 14.6)], .3), PINK, line=False)
    # head
    if mouth == "open":
        d.part(s().oval(57.4, 33.6, 4.2, 3.4), WHITE)
    hd = d.part(s().oval(50.4, 24.4, 13.4, 10.8).oval(45, 27.4, 8.4, 7.6), COAT, dark=-.3)
    for a, b, r in (((50.4, 13.2), (50.8, 17.4), 1.1), ((46, 13.8), (47.2, 17.2), 1), ((54.8, 13.8), (54.6, 17), 1), ((37, 25), (41, 25.8), .9), ((37.6, 29), (41.6, 28.8), .9)):
        d.part(s().limb([a, b], [r, .7]), STRIPE, line=False, on=[hd])
    d.part(s().oval(59.6, 29.6, 5.4, 4.4).oval(54.6, 30.4, 4.6, 4.2), WHITE, seam=False, dark=-.4)
    d.dots(["nnn", ".n."], 61, 26, P)
    if mouth == "open":
        d.dots(["m....m", ".dddd.", ".dttd.", "..tt.."], 57, 30, P)
    elif mouth == "tongue":
        d.dots(["...m", "m..m", ".mtt", "..tt"], 59, 28, P)
    elif mouth == "sad":
        d.dots(["...m", ".mm.", "m..m"], 59, 28, P)
    else:
        d.dots(["...m", "m..m", ".mm."], 59, 28, P)
    if eyes == "open":  # round and dark, with the lid a little down: calm, and not impressed
        d.dots([".KKKK", "KWWKK", "KWKKK", "KKKaK", ".KKK."], 48, 19, P)
        d.dots([".KK.", "KWKK", "KKKK", "KKaK", ".KK."], 58, 19, P)
    elif eyes == "wide":  # now he is
        d.dots([".KKKK.", "KWWKKK", "KWWKKK", "KKKKKK", "KKKKaK", ".KKKK."], 47, 18, P)
        d.dots([".KK.", "KWWK", "KWKK", "KKKK", "KKaK", ".KK."], 58, 18, P)
    elif eyes == "half":
        d.dots(["KKKKKK", ".KWKKK", "..KKK."], 47, 21, P)
        d.dots(["KKKK", "KWKK", ".KK."], 58, 21, P)
    elif eyes == "low":
        d.dots(["KKKKKK", ".KKWKK", ".KKKKK", "..KaK."], 47, 21, P)
        d.dots(["KKKK", "KKWK", "KKKK", ".KK."], 58, 21, P)
    elif eyes == "happy":
        d.dots([".KKK.", "K...K"], 48, 21, P)
        d.dots([".KK.", "K..K"], 58, 21, P)
    elif eyes == "tight":
        d.dots(["KK..", "..KK", "KK.."], 49, 20, P)
        d.dots(["..KK", "KK..", "..KK"], 58, 20, P)
    else:
        d.dots(["K....K", ".KKKK."], 48, 22, P)
        d.dots(["K..K", ".KK."], 58, 22, P)
    d.dots(["ccc"], 48, 26, P)

    if paw is not None:  # over everything: he licks it, bats with it, or keeps it on the wool
        d.move(X, Y)
        px, py = paw
        d.part(s().limb([(cx + .4, cy + 1), ((cx + px) / 2 + 1.6, max(cy, py) + 1.6), (px, py)], [3.9, 3.2, 2.7]), COAT)
        d.part(s().oval(px + .6, py - .2, 3.6, 2.9), WHITE)
    if after:
        d.move(left)
        after(d)
    return d.image()


@tracked
def rolled(breath=0, eyes="shut", ear=0.0, up=0.0, flick=0.0, after=None):
    """Asleep, all in one round piece, nose on the tail."""
    d = Drawing()
    d.move(0, 0)
    s = d.shape
    b = breath * .5 + up * 2.6
    body = d.part(s().oval(37, 50.4 - b, 21, 11 + b).oval(24, 52, 10, 9), COAT)
    for a, e in (((26, 40.6), (29, 48)), ((33.6, 38.6), (35.6, 46)), ((19.6, 44), (23.6, 50)), ((41, 38.8), (41.6, 44))):
        d.part(s().limb([(a[0], a[1] - b), (e[0], e[1] - b)], [1.3, .9]), STRIPE, line=False, on=[body])
    d.move(-3 * up, -9 * up)
    d.part(s().poly([(40, 42), (39.4 - ear, 30.4 + ear), (49, 36)], .8), COAT)
    d.part(s().poly([(54, 35.6), (61, 30.4), (62.6, 42)], .8), COAT)
    d.part(s().poly([(42, 38.6), (42, 34.4), (46.4, 37)], .3), PINK, line=False)
    d.part(s().poly([(57.4, 35.8), (60, 33.4), (60.6, 37.4)], .2), PINK, line=False)
    hd = d.part(s().oval(51.4, 45.6, 12.4, 9.8).oval(47, 48, 8.4, 7), COAT, dark=-.3)
    for a, e in (((51.4, 35.4), (51.6, 39.4)), ((47.4, 36), (48.4, 39.2)), ((55.4, 36), (55.2, 39)), ((39.4, 46), (43, 46.6))):
        d.part(s().limb([a, e], [1, .7]), STRIPE, line=False, on=[hd])
    d.part(s().oval(59, 50.4, 5, 3.8).oval(54.6, 51, 4.4, 3.8), WHITE, seam=False, dark=-.4)
    d.move(-2 * up, -5 * up)
    d.part(s().limb([(38, 36.4 + 11), (40, 53.6), (48, 55.4)], [1.4, 1.5, 1.4]), BAND)
    d.move()
    t = d.part(s().limb([(14.6, 54), (22, 59.4), (36, 60), (50, 59 - flick * .3), (58, 57 - flick)], [3, 3, 3, 2.9, 2]), COAT)
    for x in (24, 32, 40, 48):
        d.part(s().limb([(x, 56), (x - 1.4, 63)], [.9, .9]), STRIPE, line=False, on=[t])
    d.move(-3 * up, -9 * up)
    d.dots(["nnn", ".n."], 60, 47, P)
    if eyes == "low":
        d.dots(["KKKKK", ".KWK."], 48, 44, P)
        d.dots(["KKKK", ".KK."], 57, 44, P)
    else:
        d.dots(["K....K", ".KKKK."], 48, 44, P)
        d.dots(["K..K", ".KK."], 57, 44, P)
    d.dots(["ccc"], 48, 48, P)
    d.move()
    if after:
        after(d)
    return d.image()


# ---- the small one
W, H, AX, AY = 56, 44, 28, 41
KCOAT = ("#a86a3c", "#e9b37a", "#f9d3a0", "#ffe8c4")
KFAR = ("#99603a", "#cf9a66", "#e3b684", "#eec89a")
KSTRIPE = ("#dd9a5c",) * 4
Q = {**P, "b": "#8a5226", "x": "#a86a3c"}
TUFT = {"up": [(0, 0), (-3, -3), (-4.6, -7), (-4, -11), (-2, -13)], "low": [(0, 0), (-4, 1), (-7.6, .4), (-9.4, -2.4), (-8.6, -5)]}


def base(d, X, Y, hip, chest, nh, fh, nf, ff, tail, paw):
    s = d.shape
    hx, hy = hip
    cx, cy = chest
    d.move(X + hx - 19, Y + hy - 31, tail, (14, 29))
    t = d.part(s().limb([(14 + a, 29.4 + b) for a, b in TUFT["up"]], [2.1, 2.1, 2.1, 2, 1.3]), KCOAT)
    for a, b in (((8, 23), (12.6, 24.4)), ((7.4, 19), (12, 19.4))):
        d.part(s().limb([a, b], [.7, .7]), KSTRIPE, line=False, on=[t])
    d.move(X, Y)

    def leg(top, foot, r0, r1, ramp, toe=None):
        (ax, ay), (bx, by) = top, foot
        d.part(s().limb([(ax, ay), (bx - .4, by - 1)], [r0, r1]).oval(bx + .8, by - .3, 2.9, 1.9), ramp)
        if toe:
            d.part(s().oval(bx + .8, by - .3, 2.9, 1.9), toe)
    leg((hx + 4, hy + 3), fh, 2.6, 2, KFAR)
    leg((cx + 4, cy + 3), ff, 2.6, 2, KFAR)
    b = d.part(s().oval(hx, hy, 6.6, 6.6).limb([(hx, hy), (cx, cy)], [6, 6.2]).oval(cx, cy, 6.6, 7), KCOAT)
    for k in (.05, .4, .75):
        x, y = hx + (cx - hx) * k, hy + (cy - hy) * k - 6
        d.part(s().limb([(x - .4, y - 1), (x + .8, y + 3.4)], [.8, .5]), KSTRIPE, line=False, on=[b])
    d.part(s().poly([(cx + 1, cy - 6), (cx + 8, cy - 4), (cx + 8, cy + 1), (cx + 5.6, cy + 1.6), (cx + 5, cy + 5), (cx + 2.4, cy + 3), (cx, cy + 5), (cx - .6, cy)], .5), WHITE, seam=False)
    d.part(s().oval(hx - .6, hy + 2.4, 5, 5).limb([(hx - 1, hy + 4), (nh[0] - .8, nh[1] - 1)], [3, 2.1]).oval(nh[0] + .6, nh[1] - .3, 3.1, 1.9), KCOAT)
    d.part(s().oval(nh[0] + .8, nh[1] - .3, 2.9, 1.9), WHITE)
    if paw is None:
        leg((cx + .4, cy + 2), nf, 2.9, 2.1, KCOAT, WHITE)
    return KCOAT, WHITE


@tracked
def kitten(hip=(19, 31), chest=(30, 31), nh=(17, 40), fh=(23, 40), nf=(31, 40), ff=(35, 40), head=(0, 0, 0), tail=0.0, ear=0.0, eyes="open", mouth="shut",
           x=0, y=0, w=W, h=H, after=None, paw=None, d=None):
    own = d is None
    d = d or Drawing(w, h)
    s = d.shape
    X, Y = x, y
    coat, white = base(d, X, Y, hip, chest, nh, fh, nf, ff, tail, paw)
    kx, ky, turn = head
    HX, HY, J = X + chest[0] - 30 + kx + 3, Y + chest[1] - 31 + ky + 1, (29, 24)
    d.move(HX, HY, turn, J)
    d.part(s().poly([(20.4, 13), (20, 3.4), (28.6, 9)], .6), coat)
    d.part(s().poly([(32, 9), (39, 3.6), (40.4, 14)], .6), coat)
    d.part(s().poly([(22, 10.4), (22, 6.4), (25.6, 9)], .2), PINK, line=False)
    hd = d.part(s().oval(30.4, 16.8, 10.6, 8.8).oval(27, 19.4, 7.2, 6.2), coat, dark=-.3)
    for a, b in (((30, 7.8), (30.2, 11)), ((26.8, 8.6), (27.4, 11)), ((33.2, 8.4), (33, 11))):
        d.part(s().limb([a, b], [.8, .5]), KSTRIPE, line=False, on=[hd])
    d.part(s().oval(37.4, 21, 3.8, 3.1).oval(34, 21.4, 3.4, 3), white, seam=False, dark=-.4)
    d.dots(["tt"], 38, 18, Q)
    d.dots(["m..m", ".tt."] if mouth == "open" else ["x.x", ".x."], 36, 21, Q)
    face(d, eyes)
    if paw:
        d.move(X, Y)
        d.part(s().limb([(chest[0] + 1, chest[1] + 2), paw], [2.7, 2]), coat)
        d.part(s().oval(paw[0] + .4, paw[1], 2.7, 2.2), white)
    if after:
        d.move()
        after(d)
    return d.image() if own else None


def face(d, eyes):
    if eyes == "open":
        d.dots([".KK.", "KWKK", "KKKK", "KKbK", ".KK."], 30, 13, Q)
        d.dots([".K.", "WKK", "KKK", "KbK", ".K."], 37, 13, Q)
    elif eyes == "up":
        d.dots([".WK.", "KWKK", "KKKK", "KbbK", ".KK."], 30, 12, Q)
        d.dots(["WK.", "WKK", "KKK", "bbK", ".K."], 37, 12, Q)
    elif eyes == "happy":
        d.dots([".KK.", "K..K"], 30, 15, Q)
        d.dots([".K.", "K.K"], 37, 15, Q)
    else:
        d.dots(["K..K", ".KK."], 30, 16, Q)
        d.dots(["K.K", ".K."], 37, 16, Q)
    d.dots(["cc"], 29, 19, Q)


def asleep(d, x, y, breath=0):
    """The kitten rolled up, with (x, y) its upper left corner. `breath` 0 to 2."""
    d.move(x, y)
    s = d.shape
    b = d.part(s().oval(19, 26.6 - breath * .4, 13.6, 8.4 + breath * .4), KCOAT)
    for a, e in (((14, 18), (15.6, 23)), ((19, 17.4), (20, 22.6)), ((9, 20.6), (11.6, 24.6))):
        d.part(s().limb([a, e], [1, .7]), KSTRIPE, line=False, on=[b])
    d.part(s().poly([(20.6, 21), (20.4, 13.6), (26.6, 17.6)], .5), KCOAT)
    d.part(s().poly([(30, 17), (34.6, 13.4), (35.4, 21)], .5), KCOAT)
    d.part(s().poly([(22, 19), (22, 16), (25, 18)], .2), PINK, line=False)
    h = d.part(s().oval(28, 24, 8.6, 7), KCOAT, dark=-.3)
    for a, e in (((27.6, 16.6), (27.8, 19.4)), ((24.6, 17.4), (25.4, 19.8)), ((30.6, 17.2), (30.4, 19.6))):
        d.part(s().limb([a, e], [.9, .6]), KSTRIPE, line=False, on=[h])
    d.part(s().oval(32, 27.4, 3.8, 2.9).oval(29, 27.8, 3.2, 2.7), WHITE, seam=False, dark=-.4)
    d.dots(["K..K", ".KK."], 24, 23, Q)
    d.dots(["K.K", ".K."], 31, 23, Q)
    d.dots(["tt"], 32, 26, Q)
    d.dots(["cc"], 24, 26, Q)


def kitten_turn(i, n, back=False):
    """The kitten turns round its own tail, low and quick."""
    k = min(i, n - 1 - i)
    q = [dict(hip=(20, 31), chest=(30, 32), head=(0, 2, 6)), dict(hip=(23, 32), chest=(29, 32.4), nh=(22, 40), fh=(26, 40), nf=(31, 40), ff=(34, 40), head=(-2, 3, 8)), dict(hip=(26, 32), chest=(28, 32), nh=(25, 40), fh=(28, 40), nf=(29, 40), ff=(31, 40), head=(-4, 2, 4))][k]
    im = kitten(**q, tail=-14 * k)
    return im if (i < n / 2) != back else mirror(im)


WOOL = {"blue": ("#2c4f86", "#4474b4", "#6b9edb", "#a6cbf4"), "rose": ("#8f3558", "#c2527c", "#e57ba0", "#ffb3c8"), "mint": ("#25705f", "#3b9a82", "#66c4a6", "#a8ecd2"),
        "cream": ("#a07e58", "#d6b98c", "#f2deb6", "#fff6de")}


def wind(d, x, y, r, c):
    b = d.part(d.shape().oval(x, y, r, r), c)
    k = r / 7
    for pts in ([(-5.4, -2.4), (-1, -5), (5, -3.8)], [(-6, 1.2), (-.6, -1.8), (6.4, -.4)], [(-4.4, 4.2), (.6, 1.6), (6, 3.2)], [(-2, -6.4), (-3.6, -1.4), (-1.4, 6.2)]):
        d.part(d.shape().limb([(x + a * k, y + e * k) for a, e in pts], [.5] * 3), (c[1],) * 4, line=False, on=[b])


# ---- the moves
SIT = dict(sit=1.0, hip=(33.4, 50.4), chest=(47, 44), nh=(37, 60), fh=(41, 60), nf=(49, 60), ff=(54.6, 60), head=(0, 0, 0), tail="ask", tip=0.0, ears=0.0, eyes="open", mouth="shut", x=0, y=0, puff=0.0, bell=0)
UP = dict(sit=0.0, hip=(25, 45.4), chest=(47, 45), nh=(22.6, 60), fh=(31, 60), nf=(47, 60), ff=(54, 60), head=(0, 0, 0), tail="up")
DOWN = {**UP, "hip": (25, 49), "chest": (46, 50.6), "head": (3, 2, 0), "tail": "back", "eyes": "wide"}
TAILS["hug"] = [(0, 0), (-12, 1.8), (-24, 1.4), (-34, -1), (-40, -5), (-41, -10)]
TAILS["back"] = [(0, 0), (-3.6, 1.4), (-7.4, 1.6), (-10.6, .4), (-12.6, -2), (-12.4, -5.4)]
STAR = ([["..y..", "..Y..", "yYWYy", "..Y..", "..y.."], [".y.", "yWy", ".y."], ["y"]], {"y": "#f7c02f", "Y": "#ffe27a", "W": "#ffffff"})

g = lambda pose=SIT, **k: draw(**{**SIT, **pose, **k})  # noqa: E731


def yarn(d, x, y, r=6.4, roll=0.0, colour="blue"):
    c = WOOL[colour]
    b = d.part(d.shape().oval(x, y, r, r), c)
    k = r / 7
    for pts in ([(-5.4, -2.4), (-1, -5), (5, -3.8)], [(-6, 1.2), (-.6, -1.8), (6.4, -.4)], [(-4.4, 4.2), (.6, 1.6), (6, 3.2)], [(-2, -6.4), (-3.6, -1.4), (-1.4, 6.2)]):
        d.part(d.shape().limb([(x + a * k, y + e * k) for a, e in turned(pts, (0, 0), roll)], [.5] * 3), (c[1],) * 4, line=False, on=[b])


def walk(i, n, **k):
    """A cat walks: hind paw, front paw, the other hind, the other front. The head does not move at all."""
    b = [0, 0, -1, -1][i % 4]
    return g({**UP, **paws(i, n, 2, 3, UP, 0, (0, .5, .25, .75), .64), "y": b, "head": (0, -b, 0), "tip": wave(i, n, 5), "bell": round(wave(i, n, 1, 2)), **k})


def bound(i, n):
    """Not a gallop: both hind legs together, and the back is a spring."""
    a = wave(i, n, 1, 1, 1)
    feet = {}
    for name, late, reach in (("nh", .46, 3), ("fh", .5, 5), ("nf", 0, 1), ("ff", .05, 2)):
        dx, dy = gait(i, n, 5, 7, late, .3)
        feet[name] = (UP[name][0] + dx + reach, UP[name][1] + dy)
    return g(UP, **feet, hip=(26 - 3.4 * a, 45 + 1.4 * a), chest=(47 + 2.6 * a, 46 - 1.8 * a), y=[-2, -1, 0, -1, -3, -4, -4, -3][i], head=(2, 3 + round(a), 4), tail="out", tip=wave(i, n, 7, 1, 2), ears=.7, eyes="wide")


def turning(i, n):
    """The head goes first, low, and the tail comes last."""
    steps = [dict(head=(-2, 3, 8), chest=(46, 46.6)), dict(hip=(27, 46), chest=(45, 47), nh=(24, 60), fh=(32, 60), nf=(45, 60), ff=(51, 60), head=(-4, 4, 10)), dict(hip=(30, 46.4), chest=(43.6, 47), nh=(29, 60), fh=(34, 60), nf=(43, 60), ff=(48, 60), head=(-6, 4, 9)),
             dict(hip=(35.6, 46.4), chest=(41.4, 46.4), nh=(36, 60), fh=(38, 60), nf=(40.6, 60), ff=(44, 60), head=(-7.6, 3, 5))]
    k = {**UP, **(steps[i] if i < 4 else steps[7 - i]), "tip": -[0, 3, 6, 8, 9, 7, 4, 1][i]}
    return g(k) if i < 4 else mirror(g(k))


def bat(i, n):
    """The wool goes away and comes back."""
    t = i / n
    out = 9 * (4 * t * (1 - t))
    reach = [(63, 49), (66, 50), (63, 48), (59, 45), (57, 43), (56, 42), (56, 41), (56, 41), (57, 41), (58, 42), (59, 44), (61, 47)][i]
    return g(paw=reach, head=(1, 2, 5), eyes="wide", tip=wave(i, n, 6), chest=(47.6, 44 + (.8 if i < 3 or i == n - 1 else 0)), after=lambda d: yarn(d, 65.5 + out * .85, 55.8, 6.2, out * 14))


def wash(i, n):
    """The gesture: he licks a paw, then looks at you as if you had to wait for him."""
    if i < 16:
        return g(eyes="shut" if i in (11, 12) else "wide", tail="wrap", head=(0, 0, -3 if 5 <= i < 13 else -1 if i in (4, 13) else 0))
    if i in (16, 17, 38, 39):
        return g(tail="wrap", paw=(54 if i in (16, 39) else 57, 52 if i in (16, 39) else 42), eyes="half", head=(0, 1, 3))
    up = (i // 2) % 2
    return g(tail="wrap", paw=(59, 34 - up), eyes="shut", mouth="tongue" if up else "shut", head=(0, 2 - up, 6))


def stretches(i, n):
    """First the front, then one hind leg, all the way to the toe. No hurry."""
    front = dict(hip=(25, 43), chest=(47, 52), nf=(62, 60), ff=(66, 60), head=(3, 0, -6), eyes="shut", mouth="open")
    back = dict(hip=(28, 45), chest=(50, 44), nh=(8, 58), fh=(33, 60), nf=(51, 60), ff=(58, 60), head=(2, -1, -5), eyes="shut", mouth="shut", tail="up")
    m = keys({**SIT, **UP}, [(0, {}), (5, dict(**front)), (12, dict(tip=4.0)), (17, dict(hip=(26, 45), chest=(48, 45.6), nf=(49, 60), ff=(56, 60), head=(1, 0, 0), mouth="shut", eyes="half")), (22, dict(**back)), (28, dict(nh=(6, 56))), (33, dict(**{k: UP[k] for k in ("hip", "chest", "nh", "fh", "nf", "ff")}, head=(0, 0, 0), eyes="half", tip=0.0)), (35, dict(eyes="open"))], n)[i]
    return g(m, tip=m["tip"] + wave(i, n - 1, 3))


def pops(i, n):
    """The tests pass: straight up, on all four springs. And then it did not happen."""
    up = lambda k: ("up", "out", k)  # the tail comes after him, and it is late  # noqa: E731
    m = keys({**SIT, **UP, "tail": up(0.0)}, [(0, {}), (3, dict(hip=(26, 49), chest=(46, 49.6), head=(0, 3, 2), eyes="wide")), (5, dict(hip=(27, 43), chest=(45, 43), y=-3, nh=(24, 58), fh=(32, 58), nf=(45, 58), ff=(52, 58), head=(0, 1, 4), puff=1.0, ears=.2, tail=up(.3))), (7, dict(y=-5, tail=up(.5), nh=(25, 55), fh=(33, 55), nf=(44, 54), ff=(51, 54))), (9, dict(y=-3, tail=up(.3))), (11, dict(y=0, tail=up(0.0), hip=(25, 48), chest=(47, 48.6), nh=(22.6, 60), fh=(31, 60), nf=(47, 60), ff=(54, 60), head=(0, 2, 2), puff=.4, ears=0.0)),
                              (14, dict(hip=(25, 45.4), chest=(47, 45), head=(0, 0, 0), puff=0.0, eyes="half")), (18, dict(head=(-2, 3, 12), eyes="shut")), (24, {}), (27, dict(head=(0, 0, 0), eyes="open"))], n)[i]
    if 18 <= i < 25:
        m["mouth"] = "tongue" if i % 4 < 2 else "shut"
        m["head"] = (-2, 3 + (i % 4 < 2), 12)
    return g(m, after=bits(i, 5, [(72, 24, 1, 0), (22, 26, -1, 1), (60, 12, 1, 3), (34, 18, -1, 4)], *STAR, fall=.2, last=8))


def wool_on_head(i, n):
    """A merge: the wool goes up and lands on his head. He does not comment."""
    m = keys(SIT, [(0, dict(eyes="wide")), (3, dict(head=(1, 3, 6))), (5, dict(head=(0, 0, -12))), (12, dict(head=(0, 0, -4))), (13, dict(head=(0, 3, 0), eyes="shut", ears=.7)), (15, dict(head=(0, 1, 0), eyes="half", ears=.5)), (27, {})], n)[i]
    paw = (56, 54) if i == 0 else (62, 48) if i < 3 else (64, 34) if i < 6 else (58, 45) if i < 8 else (54, 54) if i == 8 else None

    def after(d):
        if i < 4:
            yarn(d, 70, 55.8, 6.2)
        elif i < 13:
            t = (i - 3) / 10
            yarn(d, 70 - 20 * t, 55.8 - 38 * t - 50 * t * (1 - t), 6.2, i * 40)
        else:
            yarn(d, 50, 12 + (2 if i == 13 else 0), 6.2, 400)
        bits(i, 15, [(66, 14, 1, 0), (34, 14, -1, 1)], *STAR, fall=.2, last=8)(d)
    return g(m, paw=paw, tip=wave(i, 12, 4), after=after)


def wool_off(i, n):
    """It rolls off behind him. He lets it."""
    t = (i + 1) / (n + 1)
    at = arc((50, 12), (32, 53), soft(t) if t < .4 else t, 5)
    return g(head=(0, 1 - round(t), 6 * t * (1 - t) * 4), eyes="half" if i < n - 2 else "open", ears=.5 * (1 - t), before=lambda d: yarn(d, *at, 6.2, 400 - 300 * t), after=(lambda d: yarn(d, *at, 6.2, 400 - 300 * t)) if t < .35 else None)


def dips(i, n):
    """Milk is eaten with the paw. Everything else is for dogs."""
    m = keys(dict(paw=(54, 55), head=(0, 1, 3)), [(0, {}), (5, dict(paw=(66, 55))), (8, dict(paw=(67, 56))), (12, dict(paw=(59, 34), head=(0, 2, 7))), (20, {}), (23, dict(paw=(54, 55), head=(0, 1, 3)))], n)[i]
    lick = 12 <= i < 21
    return g(paw=m["paw"], head=m["head"], eyes="shut" if lick else "low", mouth="tongue" if lick and i % 4 < 2 else "shut", tip=wave(i, n, 4),
             after=lambda d: (bowl(d, 61, 1 if i in (7, 8, 9) else 0, True), d.dots(["w"], int(m["paw"][0]), int(m["paw"][1]) + 3 + (i % 3), {"w": "#fffdf8"}) if 9 <= i < 13 else None))


def fright(i, n):
    m = keys({**SIT, **UP}, [(0, dict(eyes="wide")), (1, dict(y=-1, hip=(25, 44.6), chest=(46, 44.8), puff=1.0, ears=.5)), (2, dict(y=-2, hip=(25, 45), chest=(45, 45), nh=(22, 57), fh=(31, 57), nf=(47, 57), ff=(54, 57), puff=2.0, ears=1.0, x=2, tip=3.0)), (4, dict(y=0, x=1, nh=(24, 60), fh=(31, 60), nf=(46, 60), ff=(52, 60))), (8, dict(eyes="tight", puff=1.4)), (12, dict(x=0, hip=(25, 45.4), chest=(47, 45), puff=0.0, ears=.4, eyes="half", nh=(22.6, 60), nf=(47, 60), ff=(54, 60))), (15, dict(ears=0.0, tip=0.0)), (17, dict(eyes="open"))], n)[i]
    return g(m, x=m["x"] + (1 if 4 <= i < 9 and i % 2 else 0))


def bats_home(i, n):
    """Into the basket with it."""
    p = [(62, 46), (60, 42), (66, 40), (66, 40), (60, 46), (55, 54), None, None][min(7, i)]
    hit = i >= 2
    t = min(1, (i - 1) / 8)

    def after(d):
        if hit and t < 1:
            yarn(d, *arc((71, 45), (102, 50), t, 16), 5.6, 40 * i)
        elif not hit:
            yarn(d, 70, 44.6, 5.6)
            d.dots(["b"] * 5, 70, 35, {"b": "#4474b4"}) if i == 0 else None
    return g(UP, w=136, paw=p, eyes="low" if i < 6 else "open", head=(0, 0, 3 if i < 6 else 0), after=after)


def lies(i, n):
    """Round and round is for dogs. He folds up."""
    if i < 9:
        m = keys({**SIT, **UP}, [(0, {}), (4, dict(**{k: SIT[k] for k in ("sit", "hip", "chest", "nh", "fh", "nf", "ff")}, tail=("up", "back", 1.0), eyes="half")), (8, dict(hip=(34, 52.4), chest=(46, 51), head=(1, 3, 3), eyes="low", tail=("up", "back", 1.0)))], 9)[i]
        return g(m)
    return rolled(0, "low" if i < 13 else "shut", up=max(0.0, 1 - (i - 8) / 5))


def hugs(i, n):
    """The value moment: he does not care. The kitten sleeps, and his tail lies round it."""
    W, left = 176, 48
    HUG = ("ask", "hug", 0.0)
    m = keys({**SIT, "tail": HUG}, [(0, {}), (6, dict(eyes="low", head=(1, 1, 4))), (14, dict(eyes="low")), (18, dict(eyes="shut", head=(1, -1, -7))), (30, {}), (34, dict(eyes="half", head=(0, 0, 0), ears=.4)), (48, dict(eyes="low", ears=0.0, head=(0, 1, 3))), (52, {}), (62, dict(tail=("ask", "hug", 1.0))), (66, dict(eyes="happy", head=(0, 1, 2))), (84, {}), (88, dict(eyes="open", head=(0, 0, 0))), (96, dict(tail=HUG)), (103, {})], n)[i]
    kit, at, over = None, None, False
    if i < 36:  # it comes along in front of him
        dx = 52 - i * 86 / 35
        kit = ImageOps.mirror(kitten(**kit_feet(i, 8, 2.46), y=[0, -1, -1, 0][i % 4], tail=wave(i, 8, 8), eyes="open"))
        at, over = (round(61 + dx), 20), True
    elif i < 42:
        kit, at = kitten_turn(i - 36, 6, back=True), (26, 20)
    elif i < 48 or i >= 92:
        t = soft((i - 42) / 6) if i < 48 else 1 - soft((i - 92) / 6)
        kit = kitten(hip=(19 + t, 31 + 4 * t), chest=(30 - t, 31 + 4.4 * t), head=(-t, 5 * t, 6 * t), eyes="open" if t < .6 else "shut", tail=-20 * t)
        at = (26, 20)

    def before(d):
        if 48 <= i < 92:
            asleep(d, left - 13, 26, [0, 1, 2, 1][(i // 4) % 4])
            d.move(left)
    im = draw(**{**m, "tip": wave(i, 12, 2) if i < 52 or i > 64 else 0}, w=W, left=left, before=before)
    if kit is not None:
        layer = Image.new("RGBA", im.size)
        layer.paste(kit, at)
        if over:
            im.alpha_composite(layer)
        else:
            layer.alpha_composite(im)
            im = layer
    return im


AT = dict(nh=(17, 40), fh=(23, 40), nf=(31, 40), ff=(35, 40))


def kit_feet(i, n, speed):
    return paws(i, n, speed, 2.6, AT)


def clips():
    c = {}

    def add(name, n, draw, fps=12, loop=True, **more):
        c[name] = dict(n=n, draw=draw, fps=fps, loop=loop, **more)
    late = lambda i, n: 1 if i % n >= n // 2 else 0  # noqa: E731
    flick = [0, 0, 1, 3, 5, 6, 5, 3, 1, 0, 0, 0]
    add("idle", 24, lambda i, n: g(head=(0, late(i, 24), 0), tip=flick[i % 12] if i < 12 else -flick[i % 12] * .5, eyes="shut" if i in (18, 19, 20) else "open", ears=.25 if i in (8, 9) else 0), pose="sit")
    add("go", 8, walk, speed=2)
    add("sprint", 8, bound, speed=5)

    def carry(i, n):
        def after(d):
            d.dots(["b"] * 5, 70, 35, {"b": "#4474b4"})
            yarn(d, 70 + round(wave(i, n, 1.4)), 44.6, 5.6, wave(i, n, 20))
        return walk(i, n, eyes="half", head=(0, -1, -4), after=after)
    add("fetch", 8, carry, speed=2)
    add("out_fetch", 11, bats_home, loop=False, frame=(136, 64))
    add("turn", 8, turning, loop=False)
    # something moves over there: only the eyes and the ears follow it
    add("look", 32, lambda i, n: g(tail="wrap", eyes="shut" if i in (14, 15) else "wide", head=(2 if i < 15 else 1 if i < 17 else 0, late(i, 32), 5 if i < 15 else 2 if i < 17 else -2 if i < 31 else 2), ears=.3 if i in (5, 6, 22, 23) else 0), pose="sit")
    add("search", 16, lambda i, n: g({**UP, "chest": (47, 50)}, head=(4 + round(wave(i, 16, 1.6)), 9 + (1 if i % 8 < 4 else 0), 16), tip=wave(i, 16, 5), eyes="wide", ears=.3 if i in (6, 7) else 0))
    add("read", 24, lambda i, n: g({**DOWN, **paws(i, n, .4, 2.2, UP, 0, (0, .5, .25, .75), .74)}, tip=wave(i, 12, 3), ears=.15, eyes="shut" if i in (17, 18) else "wide"), speed=.4, pose="crouch")
    add("work", 12, bat, pose="sit")
    add("wait", 40, wash, pose="sit")
    meow = [(0, {}), (2, dict(head=(0, 1, 3), eyes="shut")), (4, dict(head=(1, -2, -9), mouth="open", ears=.3)), (9, dict(head=(1, -1, -6))), (12, dict(head=(0, 0, 0), mouth="shut", eyes="half", ears=0.0)), (15, dict(eyes="open"))]
    add("call", 16, lambda i, n: g(keys(SIT, meow, n)[i], tip=wave(i, n - 1, 5), after=(lambda d: d.dots(["..o", ".o.", "o.."] if i % 4 < 2 else [".o", "o.", ".o"], 73, 19 + i % 3, {"o": "#ff9fb4"})) if 4 <= i < 10 else None), loop=False, pose="sit")
    add("cheer", 28, pops, loop=False)
    add("oops", 18, fright, loop=False)
    # the end of the tail is still awake
    add("sleep", 24, lambda i, n: rolled([0, 0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0][i % 12], ear=1.4 if i in (9, 10) else 0, flick=[0, 1, 3, 4, 3, 1][i - 14] if 14 <= i < 20 else 0, after=lambda d: d.dots(["r.r.", ".r.r"] if i % 12 < 6 else [".r.r", "r.r."], 28, 34 - (i % 12 >= 6), {"r": "#c88a5c"})), fps=8, pose="lie")
    add("greet", 36, stretches, loop=False)
    # before a jump, the back end cannot keep still
    add("ready", 8, lambda i, n: g({**DOWN, "hip": (25 + wave(i, 4, 1.3), 46.6), "chest": (47, 52)}, tail="out", tip=wave(i, 8, 6)), pose="crouch")
    add("worry", 24, lambda i, n: g(tail="wrap", ears=.5, eyes="shut" if i in (12, 13) else "wide", mouth="sad", head=(2, 2 + late(i, 24), 4 if i < 13 else 2 if i < 15 else 0 if i < 23 else 2)), pose="sit")
    add("watch", 24, lambda i, n: g(eyes="shut" if i in (19, 20) else "low", head=(0, 1 + late(i, 24), 3), tip=flick[i % 12]), pose="sit")
    # he kneads the roof. It is a good roof.
    add("glad", 16, lambda i, n: g(eyes="happy", nf=(49, 60 - max(0, wave(i, 16, 3.4))), ff=(54.6, 60 - max(0, -wave(i, 16, 3.4))), tip=wave(i, 16, 5), head=(0, 1 if i % 8 in (2, 3, 4, 5) else 0, wave(i, 16, 2.4)), chest=(47, 44 + (.8 if i % 8 in (2, 3, 4, 5) else 0))), pose="sit")
    add("proud", 16, lambda i, n: g(UP, nf=(47, 60 - max(0, wave(i, 16, 3.4))), ff=(54, 60 - max(0, -wave(i, 16, 3.4))), tip=wave(i, 16, 5), eyes="shut", head=(0, -2 - late(i, 8), -8)))
    add("celebrate", 28, wool_on_head, loop=False, pose="sit", out=(9, wool_off))
    big = [(0, {}), (5, dict(head=(0, -2, -10), eyes="shut", mouth="open", ears=.7)), (12, dict(head=(0, -2, -12))), (15, dict(head=(0, 2, 5), mouth="shut", ears=0.0)), (18, dict(eyes="half", head=(0, 0, 0))), (23, dict(eyes="open"))]
    add("fidget", 24, lambda i, n: g(keys(SIT, big, n)[i], tip=wave(i, 12, 4) if i < 23 else 0), loop=False, pose="sit")
    add("drink", 24, dips, pose="sit")
    add("care", 104, hugs, loop=False, pose="sit", frame=(176, 64), anchor=(88, 61), guest=(52, -34))
    sit = [(0, dict(**{**UP, "tail": ("up", "ask", 0.0)})), (4, dict(**{k: SIT[k] for k in ("sit", "hip", "chest", "nh", "fh", "nf", "ff")})), (7, dict(tail=("up", "ask", 1.0)))]
    add("enter_sit", 8, lambda i, n: g(keys(SIT, sit, n)[i]), loop=False)
    add("leave_sit", 6, lambda i, n: g(keys(SIT, sit, 8)[[7, 5, 4, 3, 1, 0][i]]), loop=False)
    low = [(0, dict(**{**UP, "tail": ("up", "back", 0.0)})), (4, dict(**{**DOWN, "tail": ("up", "back", 1.0)}))]
    add("enter_crouch", 5, lambda i, n: g(keys(SIT, low, n)[i]), loop=False)
    add("leave_crouch", 4, lambda i, n: g(keys(SIT, low, n)[n - 1 - i]), loop=False)
    add("enter_lie", 15, lies, loop=False)
    add("leave_lie", 12, lambda i, n: lies([14, 12, 11, 10, 9, 8, 6, 5, 4, 3, 1, 0][i], 15), loop=False)
    return c


# ---- the kitten: it does not walk, it bounces
def small_clips():
    def hop(i, n):
        a = [0, -2, -4, -4, -2, 0, 0, 0][i]
        s = [0, -2, -1, 1, 3, 2, 1, 0][i]
        return kitten(nh=(17 - s, 40), fh=(22 - s, 40), nf=(31 + s, 40), ff=(35 + s, 40), hip=(19, 31 + (1 if i in (6, 7) else 0)), chest=(30, 31 + (1 if i in (5, 6) else 0)), y=a, tail=[0, -8, -14, -6, 6, 12, 8, 2][i], head=(0, 1 if i in (5, 6) else 0, [0, -4, -4, 0, 4, 5, 2, 0][i]))

    def bat_(i, n):
        t = i / n
        out = 5 * (4 * t * (1 - t))
        at = [(40, 33), (42, 34), (40, 33), (38, 30), (37, 28), (36, 27), (36, 27), (36, 27), (37, 27), (37, 28), (38, 29), (39, 31)][i]
        return kitten(paw=at, head=(0, 1, 6), hip=(19 + (wave(i, 4, .8) if i > 5 else 0), 31), tail=wave(i, n, 14), eyes="happy" if i in (0, 1, 2) else "open", after=lambda d: wind(d, 45.5 + out, 37, 4.2, WOOL["rose"]))
    return {
        "go": dict(n=8, fps=12, loop=True, speed=2.25, draw=hop),
        "turn": dict(n=6, fps=12, loop=False, draw=lambda i, n: kitten_turn(i, n)),
        "stay": dict(n=16, fps=12, loop=True, draw=lambda i, n: kitten(tail=wave(i, 16, 8), eyes="shut" if i in (10, 11) else "open")),
        "work": dict(n=12, fps=12, loop=True, draw=bat_),
    }


# ---- the faces: the head alone, at most 40 x 36. `neutral` and `happy` are the tile to pick from
HEAD = (33, 3, 67, 36)
FACES = {"neutral": {}, "stare": dict(eyes="wide"), "alert": dict(eyes="wide", ears=.3), "tilt": dict(eyes="wide", head=(0, 0, -7)), "happy": dict(eyes="happy"), "bark": dict(eyes="shut", mouth="open", head=(0, 0, -6)),
         "asleep": dict(eyes="shut"), "squint": dict(eyes="half"), "blep": dict(eyes="half", mouth="tongue")}


def faces():
    return {n: draw(**{**SIT, **k}).crop(HEAD) for n, k in FACES.items()}
