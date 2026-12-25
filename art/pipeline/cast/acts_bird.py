"""What Mango does, clip by clip, and the chick. She hops, and she flies when it is far or important."""
import math

from PIL import Image, ImageOps

import bird
import jungle
from bird import chick, flies, notes, perch
from critter import Drawing
from motion import arc, keys, mirror, soft, wave

late = lambda i, n: 1 if i % n >= n // 2 else 0  # noqa: E731
BEAT = [.9, .55, 0, -.5, -.75, -.45, .1, .6]
PLUME = ((bird.PINK[2], bird.PINK[0]), (bird.SEA[2], bird.SEA[0]), (bird.VIOLET[2], bird.VIOLET[0]), (bird.SUN[2], bird.SUN[0]))


def plumes(i, start, spots, last=12):
    """Small feathers that come off and sail down."""
    def go(d):
        for k, (x, y, dx) in enumerate(spots):
            t = i - start - k % 3
            if 0 <= t < last:
                c, o = PLUME[k % 4]
                px, py = x + dx * t * .5 + 2 * math.sin(t * .9 + k), y + t * 1.7 - 3 * min(t, 2)
                d.dots(["o..", "cc.", ".cc", "..o"] if (t // 3 + k) % 2 else ["..o", ".cc", "cc.", "o.."], int(px), int(py), {"c": c, "o": o})
    return go


def hop(i, n):
    """One long hop in each round: nothing slides, because she is in the air."""
    up = [0, -2, -4, -5, -4, -2, 0, 0][i]
    bend = [2, 0, 0, 0, 0, 0, 2, 3][i]
    legs = [0, -2, -1, 1, 2, 2, 0, 0][i]
    return perch(y=up, bob=bend, feet=((36 - legs, 60), (44 - legs, 60)), head_at=([-1, 0, 1, 1, 0, 0, -1, -1][i], [0, 1, 2, 3, 2, 1, 0, 0][i], 0), wing_deg=[0, 6, 14, 18, 14, 8, 0, 0][i], tail_deg=[0, -8, -10, -4, 4, 10, 6, 2][i], crest=[0, 22, 40, 48, 40, 18, -4, 0][i])


def fly(i, n, **k):
    b = BEAT[i % 8]
    return flies(**{**dict(beat=b, y=round(-.4 + 1.8 * b), eyes="open", tail_deg=wave(i, n, 5), tilt=-2), **k})


def fast(i, n):
    return fly(i, n, eyes="happy", beak="open", turn=6, tilt=4)


def carry(i, n):
    def fruit(d):
        x, y = d.dx, d.dy
        s = d.shape
        d.move(x, y)
        d.part(s().oval(33, 54, 6, 6), jungle.FRUIT["mango"])
        d.part(s().limb([(33, 49), (36, 47), (40, 48.4)], [.6, 1.7, .5]), jungle.LEAF)
    return fly(i, n, eyes="happy", holds=fruit)


def turning(i, n):
    """One beat of the wings, and she looks the other way."""
    big = dict(w=96, left=8)
    q = [dict(bob=3, head_at=(-1, 0, 4)), dict(bob=1, open_=.45, wing_deg=16, far=164, far_open=.5, head_at=(-2, 0, 2), crest=16), dict(y=-1, open_=.65, wing_deg=26, far=156, far_open=.75, head_at=(-4, 1, 0), crest=34), dict(y=-3, open_=.8, wing_deg=36, far=146, far_open=.85, head_at=(-7, 2, 0), crest=48, x=1)]
    im = perch(**big, **q[i if i < 4 else 7 - i])
    return im if i < 4 else mirror(im)


def pecks(i, n):
    """She looks under the moss."""
    down = [0, .3, .65, 1, .85, 1, .6, .25, 0, 0, 0, 0][i % 12]
    return perch(head_at=(7 * down, 12 * down, 44 * down), bob=round(2 * down), eyes="low" if down else "open", tail_deg=-16 * down, crest=10 * down,
                 after=(lambda d: d.dots(["g.g", ".g."], 66 + i % 3, 55 - i % 3, {"g": jungle.MOSS[3]})) if down == 1 else None)


def takes_off(i, n):
    if i < 2:
        return perch(bob=[2, 4][i], open_=[0, .5][i], wing_deg=[0, 30][i], head_at=(1, 1, 4), crest=6)
    return flies(beat=[.9, .5][i - 2], y=[2, 1][i - 2], tilt=[6, 2][i - 2], x=[-3, -1][i - 2])


def touches_down(i, n):
    """Feet first, and the wings hold her back."""
    if i < 2:
        return flies(beat=[-.35, .1][i], y=[1, 1][i], tilt=[-8, -14][i], x=[-1, -3][i])
    return perch(bob=[4, 5, 2][i - 2], open_=[.6, .4, 0][i - 2], wing_deg=[44, 20, 0][i - 2], head_at=[(2, 1, 6), (3, 2, 10), (0, 0, 2)][i - 2], crest=[14, 8, 3][i - 2], tail_deg=[-10, -4, 0][i - 2])


def drops_in(i, n):
    """She lets go over the nest, lands, and folds her wings."""
    t = i / 8
    at = arc((37, 54), (102, 48), t, 12)

    def fruit(d):
        if t < 1:
            x, y = at
            d.part(d.shape().oval(x, y, 6, 6), jungle.FRUIT["mango"])
            d.part(d.shape().limb([(x, y - 5), (x + 3, y - 7), (x + 7, y - 5.6)], [.6, 1.7, .5]), jungle.LEAF)
    if i < 4:
        return flies(w=136, beat=[.9, .2, -.6, .3][i], y=[1, 0, -1, 1][i], x=[0, -1, -2, -3][i], tilt=-4 * i, eyes="happy", after=fruit)
    k = i - 4
    return perch(w=136, bob=[5, 4, 2, 1, 0, 0, 0][k], open_=[.7, .5, .35, 0, 0, 0, 0][k], wing_deg=[44, 28, 12, 0, 0, 0, 0][k], eyes="happy" if k < 5 else "open", crest=[14, 10, 6, 2, 0, 0, 0][k], after=fruit)


def cracks(i, n):
    """A hard nut, and a harder beak."""
    down = [0, .4, 1, .6, .2, 1, .6, 0][i % 8]

    def after(d):
        s = d.shape
        d.part(s().oval(69, 56.6, 6, 5), ("#4a2a16", "#7c4a26", "#a86c3a", "#d29c5e"))
        d.part(s().limb([(64, 55), (69, 53.6), (74, 55)], [.5, .6, .5]), ("#7c4a26",) * 4, line=False)
        if i % 8 in (2, 3, 5, 6):
            for k, (x, y) in enumerate(((64, 46), (73, 45), (77, 49), (61, 50))):
                d.dots(["c"], x + (i % 4) * (1 if k % 2 else -1), y - i % 3, {"c": "#d29c5e"})
    return perch(head_at=(7 * down, 9 * down, 34 * down), bob=round(2 * down), eyes="tight" if down == 1 else "low", tail_deg=-12 * down, crest=14 * down, after=after)


def too_far(i, n):
    """The gesture: she turns her head, and turns it, and turns it."""
    m = keys(dict(h=(0, 0, 0), crest=0.0), [(0, {}), (4, {}), (8, dict(h=(-1, 1, 24), crest=-6.0)), (14, {}), (19, dict(h=(-3, 2, 56), crest=6.0)), (22, {}), (26, dict(h=(-6, 1, 88), crest=14.0)), (34, {}), (38, dict(h=(0, 0, 0), crest=0.0)), (41, {})], n)[i]
    return perch(head_at=m["h"], crest=m["crest"], eyes="shut" if i in (11, 30) else "open", tail_deg=wave(i, 21, 3), bob=0)


def sings(i, n):
    open_ = 3 <= i < 13
    return perch(head_at=(0, -1 if open_ else 0, -14 if open_ else 4 if i in (1, 2) else 0), beak="open" if open_ and i % 4 != 3 else "shut", eyes="shut" if 2 <= i < 13 else "open", crest=16 if open_ else 0, fluff=.6 if open_ else 0, wing_deg=14 if open_ else 0,
                 bob=1 if open_ and i % 4 == 0 else 0, after=(lambda d: notes(d, [(70 + (i % 3), 20 - (i - 3), 0)] + ([(73, 26 - (i - 7), 1)] if i >= 7 else []))) if open_ else None)


def cheers(i, n):
    m = keys(dict(y=0, bob=0, wing=0.0, far=100.0), [(0, {}), (2, dict(bob=4)), (4, dict(bob=0, y=-2, wing=24.0)), (6, dict(y=-3)), (9, dict(y=0, wing=20.0)), (10, dict(bob=3)), (12, dict(bob=0, y=-2, wing=24.0)), (14, dict(y=-3)), (16, dict(y=0, wing=0.0)), (17, dict(bob=2)), (19, dict(bob=0))], n)[i]
    air = 3 <= i < 9 or 11 <= i < 16
    flap = (i % 3) * 26
    return perch(w=96, left=8, y=m["y"], bob=m["bob"], open_=.75 if air else 0, wing_deg=m["wing"] + flap * .5 if air else 0, far=134 + flap * .7 if air else None, far_open=.6 if i in (3, 8, 11, 15) else .9, eyes="happy", beak="open" if air else "shut", crest=40 if air else 0, head_at=(0, 2 if air else 0, -4 if air else 0),
                 after=lambda d: plumes(i, 5, [(24, 20, -1), (62, 16, 1), (12, 30, -1), (70, 26, 1)], 14)(d))


def rolls(i, n):
    """A merge: over the branch and round in the air."""
    if i < 3:
        return perch(w=96, left=8, bob=[1, 4, 5][i], eyes="happy", open_=.6 if i == 2 else 0, wing_deg=30 if i == 2 else 0)
    if i < 19:
        t = (i - 3) / 15
        turn = 0 if i < 6 else min(360, (i - 6) * 36) if i < 16 else 0
        b = BEAT[(i * 2) % 8] if not 6 <= i < 16 else .1
        return flies(w=96, left=8, beat=b, y=round(2 - 4 * math.sin(math.pi * t) + (1.6 if b > .5 else 0)), whole=-turn, ball=[0, 0, 0, .3, .8, 1, 1, 1, 1, 1, 1, .8, .3, 0, 0, 0][i - 3], eyes="happy", beak="open", after=lambda d: plumes(i, 8, [(16, 15, -1), (72, 14, 1), (40, 13, 0), (24, 40, -1)], 14)(d))
    k = i - 19
    return perch(w=96, left=8, bob=[4, 2, 0][min(2, k)], open_=.6 if k < 2 else 0, wing_deg=30 if k < 2 else 0, eyes="happy", beak="open" if k < 6 else "shut", crest=14 if k < 6 else 0, fluff=.4 if k > 2 else 0,
                 after=lambda d: (notes(d, [(72, 26 - (i - 19), 0)] if 20 <= i < 28 else []), plumes(i, 8, [(16, 15, -1), (72, 14, 1), (40, 13, 0), (24, 40, -1)], 14)(d)))


def lands(i, n):
    """A round before your eyes, to have a good look, and then a bow."""
    if i < 3:
        return perch(bob=[0, 3, 4][i], open_=[0, 0, .55][i], wing_deg=[0, 0, 32][i], crest=4 * i)
    if i < 13:
        t = (i - 3) / 10
        b = BEAT[(i * 2 + 4) % 8]
        return flies(beat=b, x=round(-3 + 2 * math.sin(6.28 * t)), y=round(3 - 4 * math.sin(math.pi * t) + (2 if b > .5 else 0)), eyes="low" if .3 < t < .7 else "open", turn=16 * math.sin(math.pi * t), tilt=8 - 16 * t)
    k = i - 13
    m = keys(dict(head_at=(0, 0, 0), tail_deg=0.0), [(0, {}), (4, {}), (7, dict(head_at=(3, 6, 24), tail_deg=-14.0)), (10, {}), (13, dict(head_at=(0, 0, 0), tail_deg=0.0)), (15, {})], 16)[k]
    return perch(bob=[5, 3, 1, 0][min(3, k)], open_=[.6, .45, 0, 0][min(3, k)], wing_deg=[40, 20, 0, 0][min(3, k)], eyes="happy" if 3 <= k < 13 else "open", crest=[12, 8, 4][k] if k < 3 else 0, **m)


def ruffles(i, n):
    on = 2 <= i < 11
    a = 1 if i % 2 else -1
    return perch(fluff=1.0 if on else .4 if i in (1, 11, 12) else 0, x=a if on else 0, head_at=(a, 0, 8 * a) if on else (0, 1, 4) if i >= 11 else (0, 0, 0), eyes="tight" if on else "low" if i >= 11 else "open", crest=12 * a if on else -10 if i >= 11 else 0, wing_deg=8 * a if on else 0,
                 after=plumes(i, 3, [(14, 24, -1), (64, 26, 1), (18, 40, -1), (58, 40, 1), (40, 8, 0)], 9))


def goggles_slip(i, n):
    """The goggles come down over her eyes. She does not mind the view."""
    slip = [0, 0, 0, 0, 2, 5, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 5, 2, 0, 0, 0, 0, 0, 0][i]
    return perch(slip=slip, eyes="open" if slip < 2 and i < 5 else "shut" if slip else "happy" if i < 22 else "open", head_at=(0, 1, 8) if 4 <= i < 8 else (0, 0, -10) if 9 <= i < 12 else (0, 0, 10) if 12 <= i < 15 else (0, -1, -16) if 15 <= i < 18 else (0, 0, 0), crest=-10 if 5 <= i < 15 else 14 if 15 <= i < 19 else 0, beak="open" if 15 <= i < 18 else "shut", bob=1 if i in (6, 7) else 0)


def nectar(i, n):
    sip = i % 8 < 5

    def flower(d):
        s = d.shape
        d.part(s().limb([(72, 62), (73.4, 52), (71, 43)], [.9, .9, .9]), jungle.LEAF)
        d.part(s().limb([(73, 55), (77, 52), (79, 53)], [.6, 2, .5]), jungle.LEAF)
        for k in range(5):
            a = math.radians(-90 + (k - 2) * 40)
            d.part(s().limb([(70.6, 43), (70.6 + math.cos(a) * 6.6, 43 + math.sin(a) * 5.6)], [1.4, 2.4]), ("#9a4a12", "#f0883a", "#ffb060", "#ffdca0"))
        d.part(s().oval(70.6, 42, 2.6, 2), ("#b06a1a", "#f0a836", "#ffd05a", "#ffec9e"))
    return perch(before=flower, head_at=(5, 8 + (1 if sip and i % 2 else 0), 18), eyes="shut" if sip else "happy", bob=1, tail_deg=-6 + wave(i, 16, 3), crest=8)


def sings_first(i, n):
    """The value moment: it is dark, and the chick is afraid. She holds a wing over it, and sings."""
    W = 150
    m = keys(dict(h=(0, 0, 0), crest=0.0, far=104.0, fo=.32), [(0, {}), (8, dict(h=(2, 3, 14))), (22, {}), (32, dict(far=158.0, fo=1.2, h=(0, 1, 4))), (38, dict(h=(0, -1, -14), crest=10.0)), (68, {}), (72, dict(h=(1, 1, 6), crest=0.0)), (76, {}), (84, dict(far=120.0, fo=.32, h=(0, 0, 0))), (87, {})], n)[i]
    sing, joins = 38 <= i < 68, 52 <= i < 68
    cold = i % 2 if 3 < i < 30 else 0
    at = 66 - 38 * soft((i - 8) / 18) if i < 30 else 28 + 6 * soft((i - 78) / 8)  # from her, where its feet are

    def small(d):
        if 26 <= i < 32:
            im = chick_turn(i - 26, 6, back=True)
        else:
            hop_ = -abs(round(3 * math.sin((i - 8) / 18 * math.pi * 4))) if 8 <= i < 26 else 0
            im = chick(Y=hop_, eyes="shut" if 12 < i < 16 else "happy" if joins or 70 <= i < 84 else "open", beak="open" if joins and i % 4 < 2 else "shut", bob=(1 if i % 4 < 2 else 0) if joins else 1 if 3 < i < 30 else 0, flap=22 if joins and i % 4 < 2 else 0, turn=-8 if 34 <= i < 80 else 0)
            im = ImageOps.mirror(im) if i < 26 else im
        layer = Image.new("RGBA", (W, 64))
        layer.paste(im, (round(at) + (13 if i < 26 else 12) + cold, 20))
        return layer
    im = perch(w=W, head_at=m["h"], eyes="low" if 6 <= i < 32 else "shut" if sing else "happy" if 68 <= i < 84 else "open", beak="open" if sing and i % 4 != 3 else "shut", crest=m["crest"], far=m["far"] if 23 <= i < 84 else None, far_open=m["fo"], fluff=.5 if sing else 0)
    im.alpha_composite(small(None))
    d = Drawing(W, 64)
    if sing:
        t = (i - 38) % 14
        notes(d, [(72 + t // 3, 22 - t, 0)] + ([(82, 28 - (i - 52) % 14, 1)] if joins else []))
    im.alpha_composite(d.image())
    return im


def chick_turn(i, n, back=False):
    """A jump, wings out, and it has no idea how it did that."""
    k = min(i, n - 1 - i)
    im = chick(Y=[0, -2, -4][k], flap=[10, 34, 48][k], turn=[4, 6, 0][k], X=[-1, -2, -4][k], bob=1 if k == 0 else 0)
    return im if (i < n / 2) != back else mirror(im)


def bird_clips():
    c = {}

    def add(name, n, draw, fps=12, loop=True, held=False, **more):
        # held: each pose stays for two frames. It suits a bird, and the file is smaller.
        c[name] = dict(n=n, draw=(lambda i, n, f=draw: f(min(n - 1, i // 2 * 2 + (1 if i >= n - 2 and not loop else 0)), n)) if held else draw, fps=fps, loop=loop, **more)
    # a bird does not move her head slowly: it is here, and then it is there
    add("idle", 24, lambda i, n: perch(bob=0, fluff=.3 * late(i, 24), head_at=(0, 0, 0) if i < 9 else (1, 0, 9) if i < 16 else (0, 0, -3), eyes="shut" if i in (4, 20) else "open", tail_deg=[0, 0, -4, -6, -4, 0][(i - 16) % 6] if 16 <= i < 22 else 0, crest=6 if 9 <= i < 12 else 0))
    add("go", 8, hop, speed=2.25)
    add("sprint", 8, fast, speed=5)
    add("fetch", 8, carry, speed=2.25)
    wide = dict(frame=(96, 64), anchor=(48, 61))
    add("turn", 8, turning, loop=False, **wide)
    add("into_sprint", 4, takes_off, loop=False, ease=True)
    add("out_sprint", 5, touches_down, loop=False, ease=True)
    add("out_fetch", 11, drops_in, loop=False, ease=True, frame=(136, 64))
    add("look", 32, lambda i, n: perch(head_at=(3, 0, 4) if i < 10 else (2, -1, -8) if i < 18 else (3, 1, 14) if i < 27 else (3, 0, 4), eyes="shut" if i in (9, 17) else "open", crest=12, tail_deg=-5))
    add("search", 24, pecks, held=True)
    # one foot, then the other, sideways along the branch
    add("read", 24, lambda i, n: perch(bob=3, feet=((36 + 2 * (.5 - ((i % 24) / 24)) * 4.8 if i % 24 < 20 else 36, 60 - (2 if i % 24 >= 20 else 0)), (44 + 2 * (.5 - (((i + 12) % 24) / 24)) * 4.8 if (i + 12) % 24 < 20 else 44, 60 - (2 if (i + 12) % 24 >= 20 else 0))), head_at=(3, 2 + (i // 4) % 2, 10), eyes="shut" if i in (17, 18) else "low" if (i // 6) % 2 else "open", tail_deg=-6), speed=.4, pose="crouch")
    add("work", 16, cracks)
    add("wait", 42, too_far, held=True)
    add("call", 16, sings, loop=False, held=True)
    add("cheer", 20, cheers, loop=False, **wide)
    add("oops", 14, ruffles, loop=False)
    # a ball of feathers on one leg
    add("sleep", 16, lambda i, n: perch(bob=3, fluff=.7 + .3 * late(i, 16), head_at=(-3, 3, 10), eyes="shut", crest=-16, tuck=True, feet=((40, 60),), x=round(wave(i, 16, 1.2)), tail_deg=wave(i, 16, 4)), fps=8, pose="lie")
    add("greet", 29, lands, loop=False, ease=True)
    add("ready", 8, lambda i, n: perch(bob=[0, 2, 3, 2, 0, -1, -2, -1][i] + 1, open_=.55, wing_deg=26 + wave(i, 8, 16), eyes="happy", beak="open", crest=12, tail_deg=wave(i, 8, 8)), held=True)
    add("worry", 24, lambda i, n: perch(bob=1, crest=-18, head_at=(0, 2, 12) if 5 <= i < 19 else (0, 2, 5), eyes="shut" if i in (12, 13) else "low", tail_deg=6, wing_deg=-4), held=True)
    add("watch", 24, lambda i, n: perch(head_at=(2, 2, 12) if i < 10 else (1, 1, 5), eyes="shut" if i in (18, 19) else "low" if i < 10 else "open", fluff=.3 * late(i, 24)), held=True)
    # the parrot's dance: from one foot to the other
    add("glad", 16, lambda i, n: perch(x=round(wave(i, 16, 2)), bob=1 if i % 8 in (0, 1, 7) else 0, head_at=(round(wave(i, 16, 2, 1, 1)), [2, 1, 0, 0, 0, 0, 0, 1][i % 8], wave(i, 16, 10)), feet=((36, 60 - (2 if i in (3, 4, 5) else 0)), (44, 60 - (2 if i in (11, 12, 13) else 0))), eyes="happy", crest=wave(i, 8, 8), tail_deg=wave(i, 16, 6)), held=True)
    add("proud", 16, lambda i, n: perch(fluff=1.0, head_at=(0, -1, -10), open_=.5, wing_deg=16 + wave(i, 8, 4), eyes="happy", crest=16, tail_deg=8 + wave(i, 8, 5), feet=((36, 60 - (3 if i < 6 else 0)), (44, 60 - (3 if 8 <= i < 14 else 0)))), held=True)
    add("celebrate", 29, rolls, loop=False, ease=True, **wide)
    add("fidget", 24, goggles_slip, loop=False, held=True)
    add("drink", 16, nectar, held=True)
    add("care", 88, sings_first, loop=False, frame=(150, 64), guest=(66, 34))
    low = [dict(), dict(bob=1, head_at=(1, 1, 4)), dict(bob=3, head_at=(3, 2, 10), tail_deg=-6)]
    add("enter_crouch", 3, lambda i, n: perch(**low[i]), loop=False)
    add("leave_crouch", 3, lambda i, n: perch(**low[2 - i]), loop=False)
    bed = [dict(), dict(fluff=.5, eyes="low", head_at=(0, 1, 4)), dict(fluff=1.0, eyes="low", bob=1, head_at=(-1, 1, 4), crest=-8), dict(fluff=1.0, eyes="shut", bob=2, head_at=(-2, 2, 7), crest=-12), dict(fluff=1.0, eyes="low", bob=2, head_at=(-2, 2, 7), crest=-14), dict(fluff=.7, eyes="shut", bob=3, head_at=(-3, 3, 10), crest=-16, tuck=True, feet=((40, 60),))]
    add("enter_lie", 12, lambda i, n: perch(**bed[i // 2]), loop=False, held=True)
    add("leave_lie", 6, lambda i, n: perch(**bed[5 - i]), loop=False)
    return c


def small_clips():
    up = [0, -3, -5, -5, -3, 0, 1, 1]
    return {
        "go": dict(n=8, fps=12, loop=True, speed=2.25, draw=lambda i, n: chick(Y=up[i] if up[i] < 0 else 0, bob=max(0, up[i]), flap=[0, 20, 34, 34, 20, 0, 0, 0][i], eyes="open")),
        "turn": dict(n=6, fps=12, loop=False, draw=lambda i, n: chick_turn(i, n)),
        "stay": dict(n=16, fps=12, loop=True, draw=lambda i, n: chick(bob=1 if i in (6, 7, 8) else 0, eyes="shut" if i == 11 else "open")),
        # it practises to fly
        "work": dict(n=16, fps=12, loop=True, draw=lambda i, n: chick(Y=[0, -1, -2, -3, -3, -2, -1, 0][i] if i < 8 else 0, flap=(48 if i % 2 else 6) if i < 9 else 0, eyes="happy" if i < 8 else "shut" if i in (12, 13) else "open", beak="open" if i < 8 else "shut", bob=1 if i in (8, 9) else 0)),
    }
