"""What Biscuit does. He is loose and bouncy, his ears come late, and there is always one more ball in the bag."""
import math

from PIL import Image, ImageOps

import golden
import small
from critter import Drawing
from motion import arc, bits, bowl, gait, heart, keys, mirror, paws, shout, soft, wave

G = dict(hip=(25, 44), chest=(45, 43), nh=(22, 60), fh=(31, 60), nf=(46.4, 60), ff=(53.4, 60), head=(0, 0, 0), tail=0.0, ear=0.0, bag=(0, 0), x=0, y=0, eyes="open", mouth="smile", brow=0)
SIT = dict(hip=(27, 51), chest=(44, 42), nh=(33, 60), fh=(37, 60), nf=(46, 60), ff=(52, 60), mouth="shut")
LIE = dict(hip=(26, 53.4), chest=(45, 52.4), nh=(33, 60), fh=(37, 60), nf=(60, 60), ff=(65, 60), mouth="shut", tail=-14.0)
BOW = dict(hip=(25, 43), chest=(46, 51), nf=(60, 60), ff=(65, 60))
LOW = dict(hip=(25, 47.4), chest=(46, 47.4), head=(3, 5, 0), mouth="shut", tail=-22.0)
BAG, MOUTH = (36.4, 39), (66.6, 34.6)
LEAF = ([[".s.", "sss", ".q."], ["s..", ".ss", "s.q"], [".q.", "sss", ".s."], ["..s", "ss.", "q.s"]], {"s": "#e2552c", "q": "#8f2f1c"})
GOLD = (LEAF[0], {"s": "#efb53a", "q": "#9a5f1a"})

g = lambda pose=G, **k: golden.draw(**{**G, **pose, **k})  # noqa: E731


def tennis(d, x, y, r=5.2):
    d.part(d.shape().oval(x, y, r, r), golden.BALL)
    d.dots(["..w", ".w.", "w..", ".w."], int(x) - 4, int(y) - 3, {"w": "#fbffe0"})


def maple(d, x, y, turned=0):
    d.dots([["..s..", "sssss", ".sSs.", "ss.ss", "..q.."], [".s.s.", "sssS.", ".Ssss", "sss..", "q.s.."], ["..q..", "ss.ss", ".sSs.", "sssss", "..s.."], ["..s.q", "..sss", "ssssS", ".Ssss", ".s.s."]][turned % 4], x, y,
           {"s": "#e2552c", "S": "#f79a55", "q": "#8f2f1c"})


def takes(base=G, end=None, n=7):
    """A ball hops out of the bag and into his mouth. Backwards it goes home again."""
    end = {**base, **(end or {})}

    def draw(i, _):
        t = (i + 1) / (n + 1)
        p = keys({**G, **base}, [(0, {}), (3, dict(head=(0, -1, -8), eyes="up")), (n, {**end, "mouth": "ball"})], n + 1)[i]
        if t < .8:
            p.update(mouth="open" if i > 1 else base.get("mouth", "smile"))
        dx, dy = (p["chest"][0] - 45) * .7 + (p["hip"][0] - 25) * .3, (p["chest"][1] - 43) * .7 + (p["hip"][1] - 44) * .3
        a, b = (BAG[0] + dx, BAG[1] + dy), (MOUTH[0] + p["chest"][0] - 45, MOUTH[1] + p["chest"][1] - 43)
        at = arc(a, b, t, 15)
        return g(p, bag=(0, 1 if i == 0 else 0), after=(lambda d: tennis(d, *at)) if t < .8 else None)
    return n, draw


def trot(i, n, **k):
    """Loose and bouncy: more up and down than he needs."""
    b = [0, -2, -2, 0, 0, -2, -2, 0][i % 8]
    return g({**paws(i, n, 2.25, 4.6, G), "y": b, "tail": wave(i, n, 13, 2), "ear": wave(i, n, 15, 2, 1), "bag": (0, [1, 0, -1, 0][i % 4]), "head": (1, [1, 0, 0, 1][i % 4], wave(i, n, 3, 2)), **k})


def run(i, n):
    a = wave(i, n, 1)
    feet = {}
    for name, late, reach in (("nh", .5, -2), ("fh", .58, 0), ("nf", 0, 3), ("ff", .08, 3)):
        dx, dy = gait(i, n, 5, 6, late, .36)
        feet[name] = (G[name][0] + dx + reach, G[name][1] + dy)
    return g(feet, hip=(25 - 1.4 * a, 44 + 1.6 * a), chest=(46 + 1.4 * a, 43 - 1.6 * a), y=[-1, 0, -1, -3, -3, -1, 0, -1][i], head=(3, 1, 6 - 5 * a), ear=18 + wave(i, n, 14, 1, 1), tail=-20 + wave(i, n, 12), bag=(-1, 1 if i in (4, 5) else -1 if i in (0, 1) else 0), mouth="pant", eyes="happy")


def turning(i, n):
    """One hop, and he faces the other way. The ears arrive later."""
    steps = [dict(hip=(25, 46), chest=(45, 46), head=(-1, 2, 3)), dict(hip=(28, 44), chest=(44, 43), y=-2, nh=(26, 59), fh=(32, 59), nf=(45, 58), ff=(50, 58), head=(-2, 1, 4), tail=8, ear=-10),
             dict(hip=(31, 44), chest=(42, 43), nh=(31, 58), fh=(35, 58), nf=(43, 57), ff=(47, 57), y=-3, head=(-3, 0, 5), tail=14, ear=-16), dict(hip=(33, 44), chest=(41, 43), nh=(33, 58), fh=(36, 58), nf=(41, 57), ff=(45, 57), y=-3, head=(-5, 0, 5), tail=18, ear=-8)]
    k = steps[i] if i < 4 else {**steps[7 - i], "ear": [12, 18, 12, 4][i - 4]}
    return g(k) if i < 4 else mirror(g(k))


def packs(i, n):
    """He packs his bag. For every ball that goes in, one falls out, and he does not see it."""
    m = keys(G, [(0, {}), (3, dict(head=(4, 15, 26), chest=(46, 46), eyes="low", mouth="shut")), (5, {}), (7, dict(head=(-1, -1, -16), chest=(44, 42), eyes="up")), (12, dict(head=(0, 0, -4), chest=(45, 43))), (14, dict(eyes="happy", mouth="smile", head=(0, 0, 0))), (20, dict(eyes="open")), (23, {})], n)[i]

    def after(d):
        if i < 6:
            tennis(d, 70 - (1 if i == 5 else 0), 56.4)
        elif i < 14:
            tennis(d, *arc((69, 54), BAG, (i - 5) / 9, 24))
        elif i >= 15:
            t = (i - 14) / 10
            x = 43 + 27 * t
            tennis(d, x, 46 + 10.4 * min(1, t * 3) ** 2 - (3 * abs(math.sin(t * 9)) * (1 - t) if t > .33 else 0))
    return g(m, tail=wave(i, 8, 9), ear=wave(i, 12, 5), bag=(0, 1 if i in (14, 15) else 0), after=after)


def begs(i, n):
    """The tests pass: he sits up and dances with his paws."""
    up = dict(hip=(28, 51), chest=(39, 40), nh=(34, 60), fh=(38, 60), head=(1, 3, -8), mouth="pant", eyes="happy")
    m = keys(G, [(0, {}), (2, dict(hip=(25, 46.4), chest=(45, 45), head=(0, 2, 4), eyes="happy")), (6, dict(**up, nf=(51, 44), ff=(55, 42))), (17, {}), (20, dict(hip=(26, 47), chest=(44, 45), nf=(46.4, 60), ff=(53.4, 60), nh=(24, 60), fh=(32, 60), head=(0, 2, 2))), (23, {**G, "eyes": "happy"})], n)[i]
    if 6 <= i < 18:
        k = wave(i, 4, 3)
        m.update(nf=(51, 43 + k), ff=(55, 42 - k), head=(1 + round(wave(i, 8, 1)), 3, -8 + wave(i, 8, 6)))
    if i == n - 1:
        m["eyes"] = "open"
    spots = [(66, 18, 1, 0), (18, 22, -1, 2), (74, 26, 1, 4), (10, 30, -1, 5)]
    return g(m, tail=wave(i, 4, 14), ear=wave(i, 8, 9) if 5 < i < 19 else 0, after=lambda d: (bits(i, 6, spots[::2], *LEAF)(d), bits(i, 6, spots[1::2], *GOLD)(d)))


def trips(i, n):
    """Something failed: over his own paws. He is fine, and a little embarrassed."""
    m = keys(G, [(0, {}), (2, dict(chest=(47, 46), head=(2, 3, 8), nf=(43, 58), eyes="tight", mouth="shut")), (4, dict(chest=(49, 52), hip=(27, 41.6), nf=(61, 60), ff=(66, 60), head=(2, 6, 26), ear=-26, tail=28)), (8, dict(ear=6)), (10, dict(eyes="low", brow=1)), (14, dict(hip=(25, 44), chest=(45, 43), nf=(46.4, 60), ff=(53.4, 60), head=(0, 2, 6), tail=-20, ear=0)), (17, {}), (19, dict(head=(0, 0, 0), tail=0, brow=0, eyes="open", mouth="smile"))], n)[i]
    return g(m, bag=(0, -3 if i == 4 else 1 if i == 5 else 0), after=lambda d: bits(i, 4, [(60, 54, 1, 0), (54, 55, -1, 0), (68, 56, 1, 1)], *LEAF, last=7)(d))


def hello(i, n):
    """All of him is glad, not only the tail. Then he shows you what he has."""
    m = keys(G, [(0, {}), (2, dict(eyes="happy", mouth="pant")), (9, dict(head=(0, -1, -8), eyes="up")), (15, dict(head=(0, 0, 0), eyes="happy")), (20, dict(head=(0, 2, 6))), (22, dict(head=(0, -1, -12), eyes="up")), (28, dict(head=(0, 0, 0), eyes="open"))], n)[i]
    if 1 <= i < 10:
        k = wave(i, 4, 1)
        m.update(hip=(25 + 1.8 * k, 44), chest=(45 - k, 43), nf=(46.4, 60 - max(0, 2.4 * k)), ff=(53.4, 60 - max(0, -2.4 * k)))
    out, home = (i - 8) / 8, (i - 21) / 7
    m["mouth"] = "open" if 9 <= i < 15 else "ball" if 15 <= i < 22 else "open" if 22 <= i < 25 else "smile" if i >= 25 or i < 2 else "pant"

    def after(d):
        if 0 < out < .87:
            tennis(d, *arc(BAG, MOUTH, out, 17))
        if 0 < home < 1:
            tennis(d, *arc(MOUTH, BAG, home, 17))
    return g(m, tail=wave(i, 4, 20 if i < 20 else 12), ear=wave(i, 4, 8) if i < 10 else 0, bag=(0, 1 if i in (8, 28) else 0), after=after)


def dreams(i, n):
    """He runs in his sleep, after the best ball there is."""
    run_ = 6 <= i < 15
    k = wave(i, 3, 1.6) if run_ else 0

    def after(d):
        for x, y, q in ((66, 27, 0), (69, 22, 1)):
            d.dots(["o"] if q == 0 else ["oo", "oo"], x, y, {"o": "#ffffff"})
        y = 13 + round(.5 + wave(i, n, .5))
        d.part(d.shape().oval(72, y - 1, 7.4, 7), ("#b8c6de", "#e8eef8", "#f7faff", "#ffffff"))
        up = abs(wave(i, 12, 2.6))
        d.part(d.shape().oval(72, y + 1.4 - up, 3.7, 3.7), golden.BALL)
    return g(LIE, hip=(26, 53.4 - (.7 if i % 12 >= 6 else 0)), nf=(60 + k, 60), ff=(65 - k, 60 - max(0, k)), nh=(33 - k, 60), head=(4, 5 - (1 if i % 12 >= 6 else 0), 12), tail=-22 + (wave(i, 6, 4) if run_ else 0), ear=k * 3, eyes="shut", after=after)


def sneeze(i, n):
    """A leaf lands on his nose."""
    m = keys(G, [(0, {}), (5, dict(eyes="up")), (9, dict(eyes="low", mouth="shut", head=(0, 1, 3))), (13, dict(eyes="tight", head=(-2, -1, -10))), (15, dict(head=(3, 4, 16), mouth="open", chest=(46, 44), ear=-14)), (17, dict(ear=10)), (20, dict(head=(0, 0, 0), eyes="happy", mouth="smile", chest=(45, 43), ear=0)), (25, dict(eyes="open"))], n)[i]

    def after(d):
        if i < 9:
            maple(d, 65 + round(wave(i, 9, 4, 1.5)), 1 + i * 2, i // 2)
        elif i < 15:
            maple(d, 65 - (2 if i == 14 else 0), 20 + (1 if i < 13 else -2), 0)
        elif i < 21:
            maple(d, 68 + (i - 14) * 2, 24 + (i - 15) ** 2, i)
    return g(m, after=after)


def tosses(i, n):
    """A merge: the ball goes up, and he catches it in the air."""
    m = keys({**G, "mouth": "ball"}, [(0, dict(eyes="up")), (3, dict(chest=(45, 46), head=(0, 4, 10))), (5, dict(chest=(45, 42), head=(0, -2, -22), mouth="open")), (10, dict(chest=(45, 45), hip=(25, 46), head=(0, 1, -16))), (12, dict(y=-3, chest=(45, 42), hip=(25, 44), head=(0, 0, -10), nh=(20, 57), fh=(29, 57), nf=(50, 53), ff=(56, 52))), (13, dict(mouth="ball", eyes="happy", y=-4, head=(0, 1, -4))),
                                      (16, dict(y=0, nh=(22, 60), fh=(31, 60), nf=(46.4, 60), ff=(53.4, 60), chest=(45, 45.6), hip=(25, 46), head=(0, 2, 2))), (18, dict(chest=(45, 43), hip=(25, 44), head=(0, 0, 0))), (25, {})], n)[i]

    def after(d):
        if 5 <= i < 13:
            t = (i - 5) / 8
            tennis(d, 68 - 2 * t, 24 - 48 * t * (1 - t) + 4 * t)
        bits(i, 14, [(74, 22, 1, 0), (30, 20, -1, 1), (12, 26, -1, 3), (60, 12, 1, 3)], *GOLD)(d)
    return g(m, tail=wave(i, 4, 14), after=after)


def lies(i, n):
    """Elbows first, then the rest, with a sigh."""
    m = keys(G, [(0, {}), (4, dict(chest=(46, 51.6), nf=(59, 60), ff=(64, 60), head=(1, 2, 4), mouth="shut", tail=10)), (5, {}), (9, dict(**LIE, head=(0, 0, 0))), (12, dict(eyes="low")), (16, dict(head=(4, 5, 12), eyes="shut", tail=-22))], 17)[i]
    return g(m)


def sits(i, n):
    """He does not sit down, he drops."""
    m = keys(G, [(0, {}), (3, dict(**SIT)), (4, dict(hip=(27, 52.4), chest=(44, 43.4), head=(0, 1, 2), tail=8)), (6, dict(**SIT, head=(0, 0, 0), tail=0.0))], 7)[i]
    return g(m)


def gives(i, n):
    """The value moment: he gives the pup the ball that he likes best."""
    W = 160
    m = keys(G, [(0, {}), (4, dict(head=(0, -1, -8), eyes="up")), (9, dict(mouth="ball", head=(0, 0, 0), eyes="open")), (13, dict(eyes="low", head=(0, 2, 6))), (19, dict(chest=(46, 48), head=(4, 14, 26), tail=14)), (22, dict(mouth="smile")), (25, dict(head=(6, 14, 24))), (30, dict(chest=(45, 43), head=(0, 1, 4), tail=6)), (36, dict(eyes="happy", tail=14, head=(0, 0, 0))), (62, dict(eyes="low", head=(0, 1, 5))), (78, dict(eyes="open", head=(0, 0, 0), tail=0.0)), (83, {})], n)[i]
    if i < 8:
        m["mouth"] = "open" if i > 2 else "smile"
    if i > 28:
        m["tail"] += wave(i, 6, 12) * soft((82 - i) / 10)
    im = golden.draw(**{**G, **m, "w": W})
    top = Drawing(W, 64)
    if 1 <= i < 9 and m["mouth"] != "ball":
        tennis(top, *arc(BAG, MOUTH, i / 9, 17))
    joy = 38 <= i < 58
    p = keys(dict(head=(0, 0, 0), chest=(30, 31), eyes="open", mouth="smile"), [(0, {}), (8, dict(head=(0, 0, -10), eyes="up")), (26, dict(head=(0, 2, 6), eyes="open")), (32, dict(head=(1, 7, 16), chest=(31, 33))), (34, dict(mouth="ball")), (38, dict(head=(0, 0, -6), chest=(30, 31), eyes="happy")), (60, dict(head=(0, 0, 0))), (83, dict(eyes="open"))], n)[i]
    if 14 < i < 36 and m["mouth"] != "ball" and p["mouth"] != "ball":
        tennis(top, 74 + 18 * soft((i - 24) / 8), 56.6)
    hop = -abs(round(wave(i - 38, 10, 4))) if joy else 0
    tail, ear = wave(i, 6 if i < 30 else 4, 14) * (1 if 3 < i < 78 else 0), wave(i, 10, 8) if joy else 0
    if i < 64:
        pup = ImageOps.mirror(small.pup(**{**p, "y": hop}, tail=tail, ear=ear))
        at = (79, 20)
    else:
        pup, at = small.pup_turn(i - 64, 6, mouth="ball", back=True) if i < 70 else small.pup(**{**p, "y": 0}, tail=tail), (78, 20)
    im.alpha_composite(pup, at)
    im.alpha_composite(top.image())
    if 44 <= i < 53:
        h = Drawing(W, 64)
        heart(h, 74, 30 - (i - 44), 1 if i < 45 else 2)
        im.alpha_composite(h.image())
    return im


def golden_clips():
    c = {}

    def add(name, n, draw, fps=12, loop=True, **more):
        c[name] = dict(n=n, draw=draw, fps=fps, loop=loop, **more)
    late = lambda i, n: 1 if i % n >= n // 2 else 0  # noqa: E731
    add("idle", 24, lambda i, n: g(chest=(45, 43 + .6 * late(i, 24)), head=(0, late(i - 1, 24), 0), tail=wave(i, 12, 8), ear=[0, 3, 5, 3, 0][i - 11] if 11 <= i < 16 else 0, eyes="shut" if i in (20, 21) else "open"))
    add("go", 8, trot, speed=2.25)
    add("sprint", 8, run, speed=5)
    add("fetch", 8, lambda i, n: trot(i, n, mouth="ball", eyes="happy", head=(1, -1, -4)), speed=2.25)
    # what he brings goes into the bag
    n, back = takes(end=dict(eyes="happy", head=(1, -1, -4)))
    add("out_fetch", n, lambda i, n: back(n - 1 - i, n), loop=False)
    add("turn", 8, turning, loop=False)
    # he points, as his family does: one paw up, nose ahead
    add("look", 24, lambda i, n: g(chest=(46, 43), hip=(25, 44.4), nf=(52, 53 + .8 * late(i, 24)), head=(3, 2 + late(i, 24), 2), tail=-14 + wave(i, 24, 3), ear=-5, mouth="shut", eyes="shut" if i in (15, 16) else "open"))
    # nose along the ground, and the leaves go up
    add("search", 16, lambda i, n: g(chest=(46, 46.6), head=(3 + round(wave(i, 16, 3)), 13 + (1 if i % 4 < 2 else 0), 36), tail=8 + wave(i, 8, 10), ear=wave(i, 8, 4), eyes="low", mouth="shut", after=bits(i % 8, 0, [(76, 54, 1, 0), (70, 55, -1, 2)], *LEAF, last=6)))
    add("read", 24, lambda i, n: g({**LOW, **paws(i, n, .4, 2.6, G, 0, (0, .5, .75, .25), .74)}, tail=-22 + wave(i, 24, 3), ear=-4, eyes="shut" if i in (17, 18) else "open"), speed=.4, pose="crouch")
    add("work", 24, packs)
    # the gesture: he offers you the ball
    offer = [(0, dict(**{**SIT, "mouth": "ball"}, eyes="up", head=(0, 0, -6), brow=1)), (10, {}), (13, dict(head=(1, 2, 8))), (22, {}), (25, dict(head=(0, 0, -6), nf=(46, 60))), (28, dict(nf=(56, 50), head=(0, 0, -8))), (32, dict(nf=(56, 51))), (35, dict(nf=(46, 60), head=(0, 0, -6))), (39, {})]
    add("wait", 40, lambda i, n: g(keys(G, offer, n)[i], tail=wave(i, 8, 9), eyes="shut" if i in (17, 18) else "up"), pose="sit", into=takes(SIT, dict(eyes="up", head=(0, 0, -6), brow=1)))
    bark = [(0, {}), (2, dict(chest=(44, 44), head=(-1, 1, 3), mouth="shut")), (3, dict(chest=(46, 42), head=(1, -1, -10), mouth="open", ear=10)), (5, dict(chest=(45, 43), head=(0, 0, -5), ear=4)), (6, dict(mouth="shut", head=(-1, 1, 2), chest=(44, 44))), (7, dict(chest=(46, 42), head=(1, -1, -10), mouth="open", ear=10)), (10, dict(head=(0, 0, 0), chest=(45, 43), ear=0, mouth="smile")), (13, {})]
    add("call", 14, lambda i, n: g(keys(G, bark, n)[i], tail=wave(i, 5, 12) if i < n - 1 else 0, after=(lambda d: shout(d, 74, 22)) if i in (3, 4, 7, 8) else None), loop=False)
    add("cheer", 24, begs, loop=False)
    add("oops", 20, trips, loop=False)
    add("sleep", 24, dreams, fps=8, pose="lie")
    add("greet", 30, hello, loop=False)
    # he cannot keep his front paws still
    add("ready", 8, lambda i, n: g(nf=(46.4, 60 - max(0, wave(i, 4, 3.4))), ff=(53.4, 60 - max(0, -wave(i, 4, 3.4))), hip=(25 + wave(i, 8, 1.6), 44), tail=12 + wave(i, 4, 18), ear=wave(i, 4, 7), head=(0, 1 if i % 4 < 2 else 0, -4), mouth="pant", eyes="up"))
    add("worry", 24, lambda i, n: g(head=(0, 2, -9 if 6 <= i < 18 else -6 if i in (5, 18) else 0), ear=6, tail=-26 + wave(i, 24, 3), brow=1, mouth="shut", eyes="shut" if i in (12, 13) else "open"))
    add("watch", 24, lambda i, n: g(SIT, chest=(44, 42 + .6 * late(i, 24)), head=(0, 1 + late(i - 1, 24), 5), tail=wave(i, 12, 9), eyes="shut" if i in (18, 19) else "low" if i < 9 else "open"), pose="sit")
    # the tail goes round like a wheel, and takes the rest of him along
    add("glad", 8, lambda i, n: g(tail=8 + wave(i, 4, 22), hip=(25 + wave(i, 4, 1.2), 44), eyes="happy", mouth="pant", head=(0, 1 if i % 4 < 2 else 0, 0), ear=wave(i, 8, 5)))
    add("proud", 16, lambda i, n: g(tail=16 + wave(i, 8, 8), eyes="happy", mouth="ball", head=(0, 0 - (i % 8 < 4), -10), chest=(45, 42), nf=(46.4 + (3 if i < 7 else 0), 60 - (6 if 1 <= i < 6 else 0)), ff=(53.4 + (3 if 8 <= i < 15 else 0), 60 - (6 if 9 <= i < 14 else 0)), ear=wave(i, 8, 6)), into=takes(end=dict(eyes="happy", head=(0, 0, -10), chest=(45, 42), tail=16)))
    add("celebrate", 26, tosses, loop=False, into=takes(end=dict(eyes="up")), out=(lambda t: (t[0], lambda i, n: t[1](t[0] - 1 - i, n)))(takes(end=dict(eyes="happy"))))
    add("fidget", 26, sneeze, loop=False)
    add("drink", 8, lambda i, n: g(chest=(45, 47), head=(0, 10 + (i % 4 < 2), 30), tail=wave(i, 8, 8), eyes="low", mouth="pant" if i % 4 < 2 else "shut", after=lambda d: (bowl(d, 62, i), d.dots([".v.", "v.v"], 58 + i, 49 + (i * 3) % 4, {"v": "#d8efff"}))))
    add("care", 84, gives, loop=False, frame=(160, 64), guest=(66, 66))
    add("enter_sit", 7, sits, loop=False)
    up = [(0, dict(**SIT)), (3, dict(hip=(26, 47), chest=(46, 44), nh=(27, 60), fh=(33, 60), nf=(46.4, 60), ff=(53.4, 60), head=(1, 1, 3))), (5, {**G})]
    add("leave_sit", 6, lambda i, n: g(keys(G, up, n)[i]), loop=False)
    low = [(0, {}), (4, dict(**LOW))]
    add("enter_crouch", 5, lambda i, n: g(keys(G, low, n)[i], ear=-2 * i * .5), loop=False)
    add("leave_crouch", 4, lambda i, n: g(keys(G, low, n)[n - 1 - i]), loop=False)
    add("enter_lie", 17, lies, loop=False)
    add("leave_lie", 11, lambda i, n: lies([16, 13, 11, 9, 8, 7, 5, 4, 2, 1, 0][i], 17), loop=False)
    return c


# ---- the pup: all ears and good intentions
AT = dict(nh=(17, 40), fh=(23, 40), nf=(31, 40), ff=(35, 40))


def pup_clips():
    def play(i, n):
        """Leaves are the best thing there is."""
        a = wave(i, n, 1, 2)
        return small.pup(hip=(19, 30), chest=(30, 34), nf=(38 + 2 * a, 39 - max(0, a)), ff=(41 - 2 * a, 39 - max(0, -a)), head=(0, 3 + (i % 4 < 2), 14), tail=10 + wave(i, 4, 14), ear=wave(i, 8, 8, 1, 1), eyes="happy" if 4 <= i % 16 < 10 else "open",
                         after=bits(i % 8, 0, [(46, 34, -1, 0), (42, 36, 1, 2), (49, 35, 1, 4)], *LEAF, last=6))
    trot_ = lambda i, n, **k: small.pup(**paws(i, n, 2.25, 3.6, AT), y=[0, -2, -2, 0][i % 4], tail=wave(i, 8, 14, 2), ear=wave(i, 8, 18, 2, 1), **k)  # noqa: E731
    return {
        "go": dict(n=8, fps=12, loop=True, speed=2.25, draw=trot_),
        "depart": dict(n=8, fps=12, loop=True, speed=2.25, draw=lambda i, n: trot_(i, n, mouth="ball", eyes="happy")),
        "turn": dict(n=6, fps=12, loop=False, draw=lambda i, n: small.pup_turn(i, n)),
        "stay": dict(n=16, fps=12, loop=True, draw=lambda i, n: small.pup(tail=wave(i, 8, 9), eyes="shut" if i == 11 else "open")),
        "work": dict(n=16, fps=12, loop=True, draw=play),
    }
