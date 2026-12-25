"""What Miso does. The head stays level, the paws go one after the other, and nothing was ever an accident."""
import math

from PIL import Image, ImageOps

import cat
import places
import small
from critter import Drawing, turned
from motion import arc, bits, bowl, gait, keys, mirror, paws, soft, wave

SIT = dict(sit=1.0, hip=(33.4, 50.4), chest=(47, 44), nh=(37, 60), fh=(41, 60), nf=(49, 60), ff=(54.6, 60), head=(0, 0, 0), tail="ask", tip=0.0, ears=0.0, eyes="open", mouth="shut", x=0, y=0, puff=0.0, bell=0)
UP = dict(sit=0.0, hip=(25, 45.4), chest=(47, 45), nh=(22.6, 60), fh=(31, 60), nf=(47, 60), ff=(54, 60), head=(0, 0, 0), tail="up")
DOWN = {**UP, "hip": (25, 49), "chest": (46, 50.6), "head": (3, 2, 0), "tail": "back", "eyes": "wide"}
cat.TAILS["hug"] = [(0, 0), (-12, 1.8), (-24, 1.4), (-34, -1), (-40, -5), (-41, -10)]
cat.TAILS["back"] = [(0, 0), (-3.6, 1.4), (-7.4, 1.6), (-10.6, .4), (-12.6, -2), (-12.4, -5.4)]
STAR = ([["..y..", "..Y..", "yYWYy", "..Y..", "..y.."], [".y.", "yWy", ".y."], ["y"]], {"y": "#f7c02f", "Y": "#ffe27a", "W": "#ffffff"})

g = lambda pose=SIT, **k: cat.draw(**{**SIT, **pose, **k})  # noqa: E731


def yarn(d, x, y, r=6.4, roll=0.0, colour="blue"):
    c = places.WOOL[colour]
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
    return cat.rolled(0, "low" if i < 13 else "shut", up=max(0.0, 1 - (i - 8) / 5))


def hugs(i, n):
    """The value moment: he does not care. The kitten sleeps, and his tail lies round it."""
    W, left = 176, 48
    HUG = ("ask", "hug", 0.0)
    m = keys({**SIT, "tail": HUG}, [(0, {}), (6, dict(eyes="low", head=(1, 1, 4))), (14, dict(eyes="low")), (18, dict(eyes="shut", head=(1, -1, -7))), (30, {}), (34, dict(eyes="half", head=(0, 0, 0), ears=.4)), (48, dict(eyes="low", ears=0.0, head=(0, 1, 3))), (52, {}), (62, dict(tail=("ask", "hug", 1.0))), (66, dict(eyes="happy", head=(0, 1, 2))), (84, {}), (88, dict(eyes="open", head=(0, 0, 0))), (96, dict(tail=HUG)), (103, {})], n)[i]
    kit, at, over = None, None, False
    if i < 36:  # it comes along in front of him
        dx = 52 - i * 86 / 35
        kit = ImageOps.mirror(small.kitten(**kit_feet(i, 8, 2.46), y=[0, -1, -1, 0][i % 4], tail=wave(i, 8, 8), eyes="open"))
        at, over = (round(61 + dx), 20), True
    elif i < 42:
        kit, at = small.kitten_turn(i - 36, 6, back=True), (26, 20)
    elif i < 48 or i >= 92:
        t = soft((i - 42) / 6) if i < 48 else 1 - soft((i - 92) / 6)
        kit = small.kitten(hip=(19 + t, 31 + 4 * t), chest=(30 - t, 31 + 4.4 * t), head=(-t, 5 * t, 6 * t), eyes="open" if t < .6 else "shut", tail=-20 * t)
        at = (26, 20)

    def before(d):
        if 48 <= i < 92:
            small.asleep(d, left - 13, 26, [0, 1, 2, 1][(i // 4) % 4])
            d.move(left)
    im = cat.draw(**{**m, "tip": wave(i, 12, 2) if i < 52 or i > 64 else 0}, w=W, left=left, before=before)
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


def cat_clips():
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
    add("sleep", 24, lambda i, n: cat.rolled([0, 0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0][i % 12], ear=1.4 if i in (9, 10) else 0, flick=[0, 1, 3, 4, 3, 1][i - 14] if 14 <= i < 20 else 0, after=lambda d: d.dots(["r.r.", ".r.r"] if i % 12 < 6 else [".r.r", "r.r."], 28, 34 - (i % 12 >= 6), {"r": "#c88a5c"})), fps=8, pose="lie")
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
def kitten_clips():
    def hop(i, n):
        a = [0, -2, -4, -4, -2, 0, 0, 0][i]
        s = [0, -2, -1, 1, 3, 2, 1, 0][i]
        return small.kitten(nh=(17 - s, 40), fh=(22 - s, 40), nf=(31 + s, 40), ff=(35 + s, 40), hip=(19, 31 + (1 if i in (6, 7) else 0)), chest=(30, 31 + (1 if i in (5, 6) else 0)), y=a, tail=[0, -8, -14, -6, 6, 12, 8, 2][i], head=(0, 1 if i in (5, 6) else 0, [0, -4, -4, 0, 4, 5, 2, 0][i]))

    def bat_(i, n):
        t = i / n
        out = 5 * (4 * t * (1 - t))
        at = [(40, 33), (42, 34), (40, 33), (38, 30), (37, 28), (36, 27), (36, 27), (36, 27), (37, 27), (37, 28), (38, 29), (39, 31)][i]
        return small.kitten(paw=at, head=(0, 1, 6), hip=(19 + (wave(i, 4, .8) if i > 5 else 0), 31), tail=wave(i, n, 14), eyes="happy" if i in (0, 1, 2) else "open", after=lambda d: places.wind(d, 45.5 + out, 37, 4.2, places.WOOL["rose"]))
    return {
        "go": dict(n=8, fps=12, loop=True, speed=2.25, draw=hop),
        "turn": dict(n=6, fps=12, loop=False, draw=lambda i, n: small.kitten_turn(i, n)),
        "stay": dict(n=16, fps=12, loop=True, draw=lambda i, n: small.kitten(tail=wave(i, 16, 8), eyes="shut" if i in (10, 11) else "open")),
        "work": dict(n=12, fps=12, loop=True, draw=bat_),
    }
