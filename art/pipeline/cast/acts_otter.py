"""What Nori does, clip by clip, and the pup. He is on his back ("float"), upright ("up"), or he swims."""
import math

from PIL import Image, ImageOps

import otter
from cove import clam_top
from critter import Drawing
from motion import arc, bits, keys, mirror, put, soft, wave
from otter import WATER, brim, dives, floats, small, swims, upright

DROP = {"l": WATER["line"], "w": "#ffffff"}
BUBBLE = ([[".ll.", "l.wl", "l..l", ".ll."], [".l.", "l.l", ".l."], ["l"]], {"l": WATER["line"], "w": "#ffffff"})
CLAMS = {"plum": ("#5a5080", "#8478b0", "#b0a4d6", "#dcd4f2"), "pink": ("#8f3f5c", "#cc6a88", "#f09cae", "#ffd0d6"), "sand": ("#8a6238", "#c69a62", "#ecc88e", "#fff0cc")}


def splash(d, i, n, x, count, wide, high, y=46):
    """Water that flies up from one place."""
    for k in range(count):
        t = ((i + k * n / count) % n) / n
        px = x + math.cos(k * 2.4) * wide * t
        py = y - 4 * high * t * (1 - t) * (.55 + .45 * ((k * 7) % 5) / 4)
        d.dots([".l", "ll"] if k % 2 else ["l", "l"], int(px), int(py), DROP)


def burst(i, start, x, count=10, wide=24, high=16, last=7):
    def go(d):
        if start <= i < start + last:
            splash(d, 0, 1, x, 0, wide, high)
            t = (i - start + .6) / last
            for k in range(count):
                side = math.cos(k * 2.1) * wide
                y = 46 - 4 * high * t * (1 - t) * (.5 + .5 * ((k * 7) % 5) / 4)
                d.dots([".l", "ll"] if k % 2 else ["l", "w"], int(x + side * t), int(y), DROP)
    return go


def swim(i, n, **k):
    return swims(**{**dict(i=i, kick=wave(i, n, 7), bob=1 if i % n in (n // 4, n // 4 + 1, n // 2) else 0, turn=wave(i, n, 2)), **k})


def fast(i, n):
    return swims(i=i, kick=wave(i, n, 14), bob=[0, -2, -3, -2, 0, 2, 3, 2][i], turn=[-4, -6, -2, 4, 8, 6, 2, -2][i], eyes="happy", mouth="open", after=lambda d: (splash(d, i, n, 66, 5, 9, 9), splash(d, i + 3, n, 14, 4, -10, 7)))


def carry(i, n):
    """The clam rides on his back."""
    def on_back(d):
        clam_top(d, 32, 37 + (1 if i in (2, 3, 4) else 0), CLAMS["pink"])
    return swim(i, n, eyes="happy", after=on_back)


def turning(i, n):
    """He does not turn, he rolls: under, round, and up on the other side. Only the hat stays dry."""
    k = i if i < 4 else 7 - i
    im = swims(i=i, **[dict(turn=6, nod=2, bob=1), dict(turn=14, nod=3, bob=5, x=-3), dict(turn=20, nod=2, bob=9, x=-8), dict(turn=20, nod=0, bob=11, x=-13)][k])
    d = Drawing()
    burst(i, 2, 46, 8, 16, 6, 5)(d)
    im.alpha_composite(d.image())
    return im if i < 4 else mirror(im)


def search(i, n):
    """He looks under the water. That is where most answers are."""
    down = [dict(turn=4, nod=1), dict(turn=10, nod=3, bob=1), dict(turn=14, nod=4, whole=(16, 0, 3)), dict(turn=18, nod=5, whole=(38, 2, 6), kick=8), dict(turn=20, nod=5, whole=(62, 3, 10), kick=14)]
    if i < 5:
        return swims(i=i, eyes="low" if i < 3 else "shut", mouth="shut", **down[i])
    if i < 9:
        return dives(i=i, sway=16 - 4 * (i - 5), deep=[14, 9, 5, 2][i - 5])
    if i < 28:
        return dives(i=i, sway=wave(i - 8, 20, 12, 2), deep=0)
    if i < 32:
        return dives(i=i, sway=4 * (i - 28), deep=[2, 5, 9, 14][i - 28])
    k = i - 32
    up = [dict(turn=10, whole=(-46, 2, 16)), dict(turn=4, whole=(-24, 1, 8)), dict(turn=-6, bob=3, nod=-1), dict(turn=-6, bob=1), dict(turn=3), dict(turn=-3), dict(turn=0), dict(turn=0)][k]
    return swims(i=i, eyes="shut" if k < 5 else "open", mouth="smile" if k > 2 else "shut", after=burst(i, 33, 58, 8, 14, 8, 5), **up)


def crack(i, n):
    """A stone in one paw and a clam on his belly: he works."""
    up = [0, 6, 11, 13, 12, 6, 0, 0][i % 8]
    hit = i % 8 in (6, 7, 0)

    def after(d):
        d.part(d.shape().oval(59, 33 - up, 3.4, 2.8), ("#4c5568", "#6f7a8c", "#96a1ae", "#c2cad0"))
        if i % 8 in (6, 7):
            d.dots(["w...w", ".w.w."], 46, 27, DROP)
    return floats(i=i, eyes="tight" if hit and i % 8 != 0 else "low", mouth="shut", has_shell=False, belly=lambda d: clam_top(d, 50, 40, CLAMS["plum"], .8), arm=(57, 35.6 - up), shell_at=(49, 37), feet=wave(i, 8, 4), bob=1 if i % 8 == 6 else 0, after=after)


def from_water(places, n=8, **pose):
    """What he needs lies under the water. He puts it on his belly, one thing after the other. Backwards it goes back."""
    def draw_(i, _):
        t = (i + 1) / (n + 1)

        def after(d):
            for k, (x, y, thing) in enumerate(places):
                q = max(0.0, min(1.0, t * 1.5 - k * .2))
                if q > 0:
                    thing(d, *arc((64, 58), (x, y), q, 9))
            burst(i, 1, 64, 5, 7, 5, 4)(d)
        return floats(i=i, eyes="low", mouth="shut", has_shell=False, paws=((43, 39), (61, 45 - 7 * abs(2 * t - 1))), after=after, **pose)
    return n, draw_


def turns_shell(i, n):
    """The gesture: he turns his shell over and over, and looks at you."""
    a = 0 if i < 10 else min(360, (i - 10) * 15)
    toss = {28: -4, 29: -8, 30: -10, 31: -10, 32: -8, 33: -4}.get(i, 0)
    lift = -min(5, abs(toss)) if toss else 0
    return floats(i=i, eyes="shut" if i in (6, 7) else "up" if toss else "low" if 10 <= i < 26 else "open", turn_shell=a if i < 34 else 360, shell_at=(48, 37 + toss), feet=wave(i, 20, 6), turn=-3 if toss else 0, paws=((43.6, 38 + lift), (53, 39 + lift)) if toss else None)


def juggles(i, n):
    """A merge: three clams in the air, and the last one lands on his hat."""
    names = list(CLAMS)
    lie = ((44, 39.6), (50, 38.4), (56, 39.6))

    def after(d):
        for k in range(3):
            t = ((i - 2 + k * 4) % 12) / 12
            x = 42 + 18 * (t * 2 if t < .5 else 2 - t * 2)
            y = 36 - (100 * (t * 2) * (1 - t * 2) if t < .5 else 34 * (t * 2 - 1) * (2 - t * 2)) * .8
            if i < 5:  # up they go
                q = soft(i / 5)
                x, y = lie[k][0] + (x - lie[k][0]) * q, lie[k][1] + (y - lie[k][1]) * q
            if i >= 20 and k == 1:
                x, y = arc((x, y), (25, 18), soft((i - 19) / 3), 3) if i < 22 else (25, 18 + (1 if i == 22 else 0))
            elif i >= 20:
                q = soft((i - 19) / 3)
                x, y = x + (lie[k][0] - x) * q, y + (lie[k][1] - y) * q
            clam_top(d, x, y, CLAMS[names[k]], .75)
        bits(i, 23, [(38, 22, -1, 0), (62, 24, 1, 2), (14, 16, -1, 4), (72, 30, 1, 5)], *BUBBLE, fall=-.9, last=8)(d)
    left, right = (i // 2) % 2 if 2 < i < 21 else 0, (i // 2 + 1) % 2 if 2 < i < 21 else 0
    hands = ((43, 38 - 2 * left), (59, 38.4 - 2 * right))
    return floats(i=i, eyes="low" if i < 2 else "up" if i < 21 else "happy", mouth="open" if 2 < i < 21 else "smile", has_shell=False, paws=hands, feet=wave(i, 8, 8) if i > 2 else 0, after=after, turn=-4 if 2 < i < 21 else 0, bob=1 if i == 22 else 0)


def clams_off(i, n):
    """One after the other they slide back into the water. The one on the hat goes last."""
    names = list(CLAMS)
    spots = (((44, 39.6), (30, 58), 6), ((56, 39.6), (72, 58), 2), ((25, 18), (6, 56), 0))

    def after(d):
        for k, (a, b, late) in enumerate(spots):
            t = max(0.0, (i - [2, 0, 4][k]) / 5)
            if t < 1:
                clam_top(d, *arc(a, b, t, 5), CLAMS[names[(0, 2, 1)[k]]], .75)
        burst(i, 4, 72, 5, 6, 5, 4)(d)
        burst(i, 8, 8, 5, 6, 5, 4)(d)
    back = i >= n - 4
    return floats(i=i, eyes="happy" if i < 5 else "open", has_shell=back, shell_at=(48, 37 + max(0, 3 * (n - 2 - i))), paws=None if back else ((43, 39), (59, 39.4)), turn=-6 if 4 <= i < 7 else 0, after=after)


def fumbles(i, n):
    """The shell slips. He catches it. It slips again. He catches it again. Nobody saw that."""
    path = [(48, 40.6), (49, 37), (54, 30), (58, 27), (60, 30), (56, 36), (50, 34), (46, 27), (44, 25), (48, 30), (52, 37), (50, 41), (48, 41), (48, 40.6)]
    x, y = path[min(13, i)]
    free = 1 <= i < 11
    m = keys(dict(turn=0.0, head_at=(0, 0)), [(0, {}), (3, dict(turn=-6.0, head_at=(1, 0))), (6, dict(turn=6.0)), (9, dict(turn=-8.0, head_at=(-1, 0))), (12, dict(turn=5.0, head_at=(0, 2))), (15, {}), (18, dict(turn=0.0, head_at=(0, 0)))], n)[i]
    reach = (min(66, x + 6), min(42, y + 5)) if free else None

    def after(d):
        if free:
            otter.shell(d, x, y, i * 50)
        if i in (12, 13, 14):
            d.dots(["l", "l"], 60, 14 + (i - 12) * 2, DROP)
    return upright(i=i, eyes="up" if free else "tight" if i in (11, 12) else "low" if i < 17 and i else "open", mouth="open" if free else "shut" if i and i < 17 else "smile", has_shell=not free, turn_shell=0, arm=reach, bob=1 if 11 <= i < 14 else 0, after=after, **m)


def delivers(i, n):
    """It rolls off his back into the water. He gives it a wave to ride on, up to the rock."""
    t = 0 if i < 13 else 1 if i > 16 else .5
    at = (32, 37) if i < 2 else arc((32, 37), (66, 48), (i - 1) / 4, 30) if i < 6 else (66 + 3.6 * (i - 5), 48 + (1 if i % 4 < 2 else 0)) if i < 13 else arc((91, 48), (102, 40), (i - 12) / 4, 5)
    return swims(i=i, w=136, turn=[0, 5, 8, 6, 3, 6, 8, 4, 0, -4, -6, -6, -4, -2, 0, 0, 0, 0][i], bob=[0, 2, 3, 2, 1, 2, 3, 1, -1, -1, 0, 0, 0, 0, 0, 0, 0, 0][i], kick=wave(i, 8, 5), eyes="low" if 3 <= i < 7 else "happy" if i < 15 else "open", after=lambda d: (clam_top(d, *at, CLAMS["pink"]) if t < 1 else None, burst(i, 5, 66, 6, 9, 6, 5)(d), burst(i, 7, 60, 8, 14, 7, 6)(d)))


def fish(i, n):
    """A fish jumps over him. He looks after it."""
    def after(d):
        if 3 <= i < 15:
            t = (i - 3) / 12
            x, y = 76 - 74 * t, 44 - 130 * t * (1 - t)
            d.move(x - 8, y - 4, -50 + 100 * t if t else -50, (8, 4))
            d.part(d.shape().oval(7, 4, 5, 2.8).poly([(11, 4), (15.4, .6), (14.6, 7.4)], .3), ("#2f6f8a", "#5aa6bf", "#9fdbe2", "#e6fbf8"))
            d.dots(["K"], 4, 3, otter.P)
            d.move()
        burst(i, 2, 74, 6, 7, 8, 5)(d)
        burst(i, 15, 6, 8, 8, 9, 5)(d)
    eyes = "open" if i < 3 else "up" if i < 15 else "shut" if i in (17, 18) else "open"
    return floats(i=i, eyes=eyes, mouth="open" if 5 <= i < 14 else "smile", turn=-6 if 5 <= i < 12 else 0, feet=6 if 3 <= i < 8 else 0, after=after, lift=2 if 8 <= i < 11 else 0)


def holds(i, n):
    """The value moment: he never lets go of his shell. Except for this."""
    w = 170
    m = keys(dict(sx=48.0, sy=37.0), [(0, {}), (14, {}), (20, dict(sx=62.0, sy=36.0)), (90, {}), (96, dict(sx=48.0, sy=37.0)), (99, {})], n)[i]
    cub, own = 32 <= i < 78, i < 21 or i >= 90
    eyes = "open" if i < 6 else "low" if i < 21 else "happy" if i < 50 else "low" if i < 56 else "shut" if i < 70 else "open" if i < 80 else "low" if i < 96 else "open"
    im = floats(w=w, i=i, eyes=eyes, mouth="shut" if 8 <= i < 20 else "smile", has_shell=own, shell_at=(m["sx"], m["sy"]), holds=cub, small_eyes="open" if i < 46 or i >= 72 else "shut", paws=None if cub or own else ((44, 40), (58, 40)), feet=wave(i, 16, 5) if 4 < i < 52 else 0,
                bob=1 if i in (32, 33, 79, 80) or (50 < i < 72 and (i // 8) % 2) else 0)
    top = Image.new("RGBA", im.size)
    if not own:  # it waits beside him
        away = soft((i - 21) / 8) if i < 56 else 1 - soft((i - 82) / 8)
        put(top, otter.adrift(-14 + wave(i, 16, 6), i), (int(54 + 28 * away), 32 + ((i // 8) % 2)))
    if i < 26:
        dx = 66 - 26 * soft((i - 4) / 20)
        put(top, ImageOps.mirror(small("swim", i=i, bob=[0, 0, 1, 1][i % 4] if 4 < i < 24 else 0)), (round(13 + dx), 17))
    elif i < 32 or 78 <= i < 84:  # up it comes, and down again
        t = (i - 25) / 7 if i < 32 else 1 - (i - 77) / 7
        d = Drawing(w, 64)
        d.move(round(20 * (1 - t)), round(7 * (1 - t) - 40 * t * (1 - t)))
        otter.cub(d, "open")
        top.alpha_composite(d.image())
    elif i >= 84:
        k = i - 84
        if k < 6:
            put(top, pup_turn(k, 6, back=True), (53, 17))
        else:
            put(top, small("swim", i=i), (52 + round(14 * soft((k - 6) / 9)), 17))
    im.alpha_composite(top)
    d = Drawing(w, 64)
    burst(i, 25, 78, 8, 10, 8, 5)(d)
    burst(i, 83, 80, 8, 10, 7, 5)(d)
    bits(i, 40, [(66, 30, 1, 0), (72, 34, 1, 4), (60, 26, -1, 8)], *BUBBLE, fall=-.9, last=10)(d)
    im.alpha_composite(d.image())
    return im


def pup_turn(i, n, back=False):
    """A small head goes round, and the rest comes after."""
    k = min(i, n - 1 - i)
    im = small("swim", i=i, bob=[1, 3, 5][k], nod=[0, 1, 1][k], x=[-1, -5, -10][k])
    return im if (i < n / 2) != back else mirror(im)


def otter_clips():
    c = {}

    def add(name, n, draw, fps=12, loop=True, **more):
        c[name] = dict(n=n, draw=draw, fps=fps, loop=loop, **more)
    late = lambda i, n: 1 if i % n >= n // 2 else 0  # noqa: E731
    add("idle", 24, lambda i, n: floats(i=i, bob=late(i, 24), feet=[0, 3, 6, 6, 3, 0][i // 2] if i < 12 else 0, eyes="shut" if i in (18, 19, 20) else "open"), pose="float")
    add("go", 8, swim, speed=2.25)
    add("sprint", 8, fast, speed=5)
    add("fetch", 8, carry, speed=2.25)
    add("turn", 8, turning, loop=False)
    add("out_fetch", 18, delivers, loop=False, frame=(136, 64))
    add("look", 32, lambda i, n: upright(i=i, bob=late(i, 32), eyes="shut" if i in (15, 16) else "open", mouth="shut", turn=-2 if i < 16 else 3, head_at=(1 if i < 16 else -1, 0)), pose="up")
    add("search", 40, search, ease=True)
    add("read", 24, lambda i, n: swims(i=i, kick=wave(i, 24, 4), bob=late(i, 24), eyes="shut" if i in (17, 18) else "low" if (i // 6) % 2 else "open", mouth="shut", nod=1), speed=.4)
    stone = lambda d, x, y: d.part(d.shape().oval(x, y, 3.4, 2.8), ("#4c5568", "#6f7a8c", "#96a1ae", "#c2cad0"))  # noqa: E731
    clam = lambda c, k=.75: lambda d, x, y: clam_top(d, x, y, CLAMS[c], k)  # noqa: E731
    add("work", 16, crack, pose="float", into=from_water(((50, 40, clam("plum", .8)), (59, 33, stone))))
    add("wait", 40, turns_shell, pose="float")
    hello = [(0, {}), (2, dict(head_at=(0, 1), turn=3.0)), (4, dict(head_at=(0, -1), turn=-7.0)), (11, {}), (14, dict(head_at=(0, 0), turn=0.0)), (15, {})]
    add("call", 16, lambda i, n: upright(i=i, **keys(dict(head_at=(0, 0), turn=0.0), hello, n)[i], mouth="open" if 4 <= i < 11 else "smile", eyes="happy" if 4 <= i < 11 else "open", arm={1: (57, 40), 2: (62, 35), 3: (65, 29), 12: (64, 31), 13: (59, 38), 14: (54, 42)}.get(i, (66 + (i // 2) % 2 * 3, 23 + (i // 2) % 2)) if 1 <= i < 15 else None, after=(lambda d: d.dots(["t.t", "...", "t.t"] if i % 2 else [".t.", "t.t", ".t."], 70, 15, {"t": "#ffe88f"})) if 4 <= i < 11 else None), loop=False, pose="up")
    rise = [0, 3, 6, 1, -3, -5, -5, -3, 1, 5, 3, 1, 0, 0, 0, 0]
    hat = [0, 0, 0, 0, 0, 1, 3, 5, 6, 5, 2, 0, 0, 0, 0, 0]
    add("cheer", 16, lambda i, n: upright(i=i, bob=rise[i], lift=hat[i], eyes="happy", mouth="open", arm={1: (56, 40), 2: (62, 34), 9: (63, 32), 10: (57, 40)}.get(i, (66, 24)) if 1 <= i < 11 else None, after=lambda d: (burst(i, 3, 42, 12, 20, 12, 6)(d), burst(i, 8, 42, 12, 26, 12, 7)(d), bits(i, 5, [(66, 24, 1, 0), (18, 30, -1, 1), (72, 34, 1, 3), (10, 36, -1, 4)], *BUBBLE, fall=-1.1, last=9)(d))), loop=False, pose="up")

    add("oops", 20, fumbles, loop=False, pose="up")
    # the hat over his eyes
    add("sleep", 16, lambda i, n: floats(i=i // 2 * 2, bob=late(i, 16), eyes="shut", mouth="shut", lift=-5, shell_at=(48, 37), after=lambda d: nose_bubble(d, i, 16)), fps=8, pose="float")
    add("greet", 28, tips_hat, loop=False, pose="up")
    add("ready", 8, lambda i, n: upright(i=i, bob=[0, 1, 2, 1, 0, -1, -2, -1][i], eyes="happy", mouth="open", turn=wave(i, 8, 3), after=lambda d: splash(d, i, 8, 42, 4, 16, 5)), pose="up")
    add("worry", 24, lambda i, n: upright(i=i, bob=1 + late(i, 24), turn=-6 if 5 <= i < 19 else -3 if i in (4, 19) else 0, eyes="shut" if i in (12, 13) else "low", mouth="shut", paws=(47, 37)), pose="up")
    add("watch", 24, lambda i, n: floats(i=i, bob=late(i, 24), eyes="shut" if i in (18, 19) else "low", feet=wave(i, 12, 5)), pose="float")
    add("glad", 16, lambda i, n: floats(i=i, bob=late(i, 8), eyes="happy", mouth="open" if i < 8 else "smile", feet=wave(i, 8, 9), turn_shell=wave(i, 16, 10)), pose="float")
    add("proud", 16, lambda i, n: upright(i=i, bob=late(i, 8), eyes="happy", turn=-6, turn_shell=wave(i, 8, 12), paws=(49, 40 - late(i, 8))), pose="up")
    add("celebrate", 32, juggles, loop=False, pose="float", into=from_water(((44, 39.6, clam("plum")), (50, 38.4, clam("pink")), (56, 39.6, clam("sand")))), out=(13, clams_off))
    add("fidget", 24, fish, loop=False, pose="float")
    add("drink", 16, lambda i, n: floats(i=i, eyes="shut", mouth="shut" if i % 8 < 4 else "smile", shell_at=(38 + (i % 8 >= 4), 32 + (i % 8 >= 4)), turn_shell=-60 + (8 if i % 8 >= 4 else 0), feet=wave(i, 16, 5)), pose="float")
    add("care", 100, holds, loop=False, pose="float", frame=(170, 64), guest=(66, 54))
    back = [lambda i: swims(i=i, turn=6, whole=(-16, 0, 4)), lambda i: swims(i=i, turn=14, whole=(-38, 0, 8)), lambda i: upright(i=i, bob=12, x=1, turn=12), lambda i: upright(i=i, bob=12, x=0, turn=0), lambda i: upright(i=i, bob=13, x=-5, turn=-10), lambda i: upright(i=i, bob=14, x=-11, turn=-14), lambda i: floats(i=i, bob=6, turn=-6, x=-2), lambda i: floats(i=i, bob=3, turn=-2), lambda i: floats(i=i, bob=1), lambda i: floats(i=i)]
    add("enter_float", 10, lambda i, n: back[i](i), loop=False)
    add("leave_float", 10, lambda i, n: back[9 - i](i), loop=False)
    up = [lambda i: swims(i=i, turn=6, whole=(-16, 0, 3)), lambda i: swims(i=i, turn=16, whole=(-42, 0, 6)), lambda i: upright(i=i, bob=10, x=1, turn=12), lambda i: upright(i=i, bob=8, x=2, turn=5), lambda i: upright(i=i, bob=5, x=2), lambda i: upright(i=i, bob=2), lambda i: upright(i=i)]
    add("enter_up", 7, lambda i, n: up[i](i), loop=False)
    add("leave_up", 7, lambda i, n: up[6 - i](i), loop=False)
    return c


def tips_hat(i, n):
    """Good day. He takes the hat by its brim, and it goes up in front."""
    m = keys(dict(tip=0.0, k=0.0, head_at=(0, 0), turn=0.0), [(0, {}), (6, dict(k=1.0)), (7, {}), (11, dict(tip=26.0, head_at=(0, 1), turn=5.0)), (18, dict(tip=24.0)), (22, dict(tip=0.0, head_at=(0, 0), turn=0.0)), (23, {}), (27, dict(k=0.0))], n)[i]
    # from the shell to the brim, on a round way beside his face
    rest, hold = (52.6, 42.4), brim(m["tip"], (m["head_at"][0] - 6, m["head_at"][1]))
    k = m["k"]
    arm = (rest[0] + (hold[0] - rest[0]) * k + 9 * math.sin(math.pi * k), rest[1] + (hold[1] - rest[1]) * k) if k else None
    return upright(i=i, eyes="happy" if 9 <= i < 22 else "open", tip=m["tip"], head_at=m["head_at"], turn=m["turn"], arm=arm, bob=1 if 10 <= i < 19 else 0)


def nose_bubble(d, i, n):
    """It grows when he breathes out."""
    r = [.8, 1.4, 2.2, 3, 3.6, 4, 4.2, 4, 3.4, 2.6, 1.8, 1.2, .8, .8, .8, .8][i % 16]
    if r > 1:
        d.part(d.shape().oval(36 + r, 33 - r * .5, r, r), ("#a9dfea", "#d6f3f7", "#ecfbfd", "#ffffff"))


def small_clips():
    return {
        "go": dict(n=8, fps=12, loop=True, speed=2.25, draw=lambda i, n: small("swim", i=i, bob=1 if i in (2, 3, 4) else 0, nod=-1 if i in (5, 6) else 0)),
        "turn": dict(n=6, fps=12, loop=False, draw=lambda i, n: pup_turn(i, n)),
        "stay": dict(n=16, fps=12, loop=True, draw=lambda i, n: small("swim", i=i, bob=1 if i >= 8 else 0, eyes="shut" if i == 5 else "open")),
        # it kicks, and gets wet
        "work": dict(n=16, fps=12, loop=True, into=(5, lambda i, n: small("swim", bob=2 + 2 * i, x=-2 - 3 * i, w=56) if i < 3 else small(bob=6 - 3 * (i - 3))), draw=lambda i, n: small(i=i, kick=wave(i, 4, 2.4), bob=1 if i % 8 in (3, 4) else 0, eyes="shut" if i >= 12 else "open", after=lambda d: splash(d, i, 8, 44, 5, 8, 9, 29))),
    }
