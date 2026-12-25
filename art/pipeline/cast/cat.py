"""The orange cat: pretends not to care, and is always there."""
from critter import Drawing
from joins import tracked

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
