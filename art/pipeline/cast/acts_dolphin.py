"""What Yuzu does, clip by clip, and the calf. She is at the surface, or up on her tail ("up"), or in the air."""
import math

from PIL import Image, ImageOps

import dolphin
import sea
from acts_otter import burst, splash
from critter import Drawing
from dolphin import calf, saved, stands, swims
from motion import arc, bits, keys, mirror, put, soft, wave

SPRAY = ([["l", "w"], ["w"], ["l"]], {"l": "#bfeef2", "w": "#ffffff"})
BOW = ("#ff8f8f", "#ffc27a", "#fff0a0", "#a8e6b0", "#9fd0ff")
TOP = 10  # rows of sky above the usual frame, for a leap
BIG = dict(frame=(96, 74), anchor=(48, 56))
late = lambda i, n: 1 if i % n >= n // 2 else 0  # noqa: E731


def swim(i, n, **k):
    return swims(**{**dict(i=i, fluke=wave(i, n, 13), turn=wave(i, n, 3, 1, 2), fin=wave(i, n, 10), bob=[0, 0, 1, 2, 2, 2, 1, 0][i % 8]), **k})


def fast(i, n):
    """She runs over the water in small leaps."""
    high = [0, 6, 10, 11, 9, 4, -2, -4][i]
    deg = [-14, -14, -7, 2, 11, 18, 10, -4][i]
    return swims(i=i, leap=(deg, 0, high), fluke=wave(i, n, 12), eyes="happy", mouth="open", fin=wave(i, n, 12), after=lambda d: (burst(i, 0, 20, 7, 10, 7, 5)(d), burst(i, 5, 66, 8, 12, 8, 3)(d)))


def bottle(d, x, y, turn=0.0, colour="green", k=.8):
    """A bottle on its side, with (x, y) in its middle."""
    keep = d.dx, d.dy
    d.move(keep[0] + x, keep[1] + y, 90 + turn, (0, 0), k, k)
    s = d.shape
    c = sea.GLASS[colour]
    d.part(s().poly([(-2, -12), (2, -12), (2, -5), (4.4, -2), (4.4, 12), (-4.4, 12), (-4.4, -2), (-2, -5)], .8), c, depth=.7)
    d.part(s().poly([(-2.2, 1), (2.2, 1), (2.2, 10), (-2.2, 10)], .4), ("#a08a68", "#e6d8b8", "#fbf3dc", "#ffffff"), depth=.3)
    d.part(s().poly([(-2, -14.6), (2, -14.6), (2, -10), (-2, -10)], .3), sea.WOOD, depth=.6)
    d.move(*keep)


def carry(i, n):
    y = [0, 0, 1, 2, 2, 2, 1, 0][i]
    return swim(i, n, turn=-3, eyes="happy", after=lambda d: bottle(d, 68, 30 + y, wave(i, n, 6)))


def turning(i, n):
    k = i if i < 5 else 9 - i
    im = [lambda: swims(i=i, leap=(-14, -1, -4), fluke=6, turn=4), lambda: swims(i=i, leap=(-40, -3, -9), fluke=16, turn=12), lambda: swims(i=i, leap=(-56, -4, -10), fluke=20, turn=16), lambda: stands(bob=13, x=-5, lean=5, i=i), lambda: stands(bob=11, x=-1, lean=3, i=i)][k]()
    return im if i < 5 else mirror(im)


def sonar(i, n):
    """She does not look for things. She calls, and listens."""
    def after(d):
        for late_ in (0, 8):
            t = (i + late_) % 16
            if t < 10:
                r = 3 + t * 1.5
                for a in range(-46, 47, 5):
                    x, y = 60 + math.cos(math.radians(a - 8)) * (r + 6), 32 + math.sin(math.radians(a - 8)) * (r + 6)
                    if 0 <= y < 45 and x < 80 and (t < 6 or (a // 5) % 2):
                        d.dots(["l"], int(x), int(y), {"l": "#e9fbff" if t < 5 else "#bfeef2"})
    return swims(i=i, turn=[4, 4, 3, 2, 2, 3, 4, 4][i % 8], eyes="low" if i < 22 else "shut", bob=late(i, 16), fluke=wave(i, 16, 5), after=after)


def juggle(i, n):
    """A letter in a bottle goes up from her beak and comes back."""
    t = i / n
    up = 4 * t * (1 - t)
    hit = i in (0, 1, n - 1)
    return swims(i=i, turn=-9 if i in (1, 2) else -3 if not hit else 1, eyes="up", mouth="smile", bob=1 if hit else 0, fluke=wave(i, 8, 7), fin=wave(i, 8, 9),
                 after=lambda d: bottle(d, 67 - 1.5 * up, 30 - 23 * up + (1 if hit else 0), 360 * t, "rose", .72))


def waits(i, n):
    """The gesture: she stands on her tail and looks at you. Then she waves."""
    wave_on = 16 <= i < 30
    return stands(i=i, bob=late(i, 10) + (1 if i % 10 in (3, 4) else 0), lean=wave(i, 20, 2.4), wave=(82 + 16 * (1 if i % 4 < 2 else -1)) if wave_on else 0, eyes="shut" if i in (8, 9) else "happy" if wave_on else "open", mouth="smile")


def rainbow(d, x, y, r, part, gone=0.0):
    """Where there is spray and sun. It goes the way it came."""
    for k, c in enumerate(BOW):
        q = r - k
        for a in range(0, 361):
            if gone <= a / 360 < part:
                px, py = int(x - q * math.cos(math.radians(a / 2))), int(y - q * math.sin(math.radians(a / 2)))
                if py > 0 and (px + py) % 2:  # you can see through it
                    d.dots(["c"], px, py, {"c": c})


def over(t, first, last, high, reach):
    """Her path through the air: the turn, how far, how high. t from 0 to 1; both ends are under the water."""
    deg = first + (last - first) * t
    edge = min(1.0, min(t, 1 - t) * 6)
    return deg * (.25 + .75 * soft(edge)), -reach + 2 * reach * t, -11 + high * 4 * t * (1 - t)


def leap(i, n):
    """The tests pass: over the water in one great curve, and a rainbow stays behind."""
    big = dict(w=96, left=8, top=TOP, i=i)

    def after(d):
        burst(i, 4, 22, 12, 16, 11, 6)(d)
        burst(i, 15, 60, 14, 24, 13, 7)(d)
        if 9 <= i < 25:
            rainbow(d, 40, 48, 34, soft((i - 8) / 7), soft((i - 18) / 7))
    if i < 4:
        return swims(**big, bob=[0, 3, 7, 11][i], turn=-3 * i, eyes="open" if i == 0 else "happy", fluke=6 * i, before=after)
    if i < 17:
        t = (i - 3.5) / 13
        return swims(**big, leap=over(t, -46, 48, 27, 6), eyes="happy", mouth="open", fluke=wave(i, 8, 14), fin=20, turn=6 * t, before=after)
    k = min(9, i - 17)
    return swims(**big, bob=[12, 9, 5, 2, 0, -1, 0, 0, 0, 0][k], turn=[-8, -8, -6, -3, -1, 0, 0, 0, 0, 0][k], eyes="happy" if i < n - 2 else "open", mouth="open" if 1 < k < 8 else "smile", fluke=wave(k, 9, 8), before=after)


def flip(i, n):
    """A merge: a full turn in the air."""
    big = dict(w=96, left=8, top=TOP, i=i)
    after = lambda d: (burst(i, 4, 24, 14, 18, 13, 7)(d), burst(i, 20, 50, 18, 30, 15, 8)(d), bits(i, 8, [(70, 12, 1, 0), (18, 10, -1, 1), (48, 4, 1, 2), (30, 6, -1, 4), (62, 8, 1, 5)], *SPRAY, fall=1.4, last=9)(d))  # noqa: E731
    if i < 4:
        return swims(**big, bob=[0, 4, 8, 12][i], turn=-5 * i, eyes="open" if i == 0 else "happy", fluke=9 * i, after=after)
    if i < 22:
        t = (i - 3.5) / 18
        q = soft(t)
        return swims(**big, leap=(-360 * q, -2 + 4 * t, -12 + 128 * t * (1 - t)), eyes="happy" if i > 7 else "tight", mouth="open", fluke=10, fin=24, after=after)
    k = min(9, i - 22)
    return swims(**big, bob=[13, 9, 5, 2, 0, -1, 0, 0, 0, 0][k], turn=[-6, -8, -6, -3, 0, 0, 0, 0, 0, 0][k], eyes="happy" if i < n - 2 else "open", mouth="open" if 1 < k < 8 else "smile", fluke=wave(k, 9, 9), fin=wave(k, 9, 12), after=after)


def hello(i, n):
    """Down, and up again right in front of you, with a puff. Then she tells you all about it."""
    if i < 5:
        return swims(i=i, bob=[0, 4, 9, 14, 18][i], turn=[0, 6, 10, 12, 10][i], eyes="open" if i < 2 else "shut", fluke=-3 * i)
    if i < 10:
        k = i - 5
        return swims(i=i, bob=[16, 9, 3, -1, 0][k], turn=[4, -6, -12, -10, -6][k], eyes="happy", mouth="open" if k > 1 else "smile", fluke=10, after=lambda d: (burst(i, 6, 52, 10, 18, 9, 6)(d), bits(i, 7, [(50, 20, 1, 0), (48, 16, -1, 0), (52, 14, 1, 1), (50, 10, -1, 1)], *SPRAY, fall=1.2, last=8)(d)))
    k = i - 10
    nod = [-6, 0, 6, 2, -5, 0, 6, 2, -5, 0, 4, 2, 0, 0][min(13, k)]
    return swims(i=i, turn=nod, bob=1 if nod > 3 else 0, eyes="happy" if k < 11 else "open", mouth="open" if k < 10 and nod < 3 else "smile", fluke=wave(k, 14, 10), fin=wave(k, 7, 16) if k < 13 else 0)


def flops(i, n):
    """That went flat. She goes under for a moment, and looks if anybody saw it."""
    if i < 8:
        return swims(i=i, bob=[0, -2, -3, 2, 8, 13, 17, 19][i], turn=[0, -6, -8, 4, 8, 8, 6, 4][i], x=0, eyes="open" if i < 2 else "tight", mouth="open" if 1 <= i < 4 else "smile", fin=[0, 20, 40, 30, 10, 0, 0, 0][i], after=burst(i, 3, 40, 16, 30, 7, 6))

    def bubbles(d):
        for k in range(5):
            t = ((i + k * 3) % 9) / 9
            y = int(61 - 14 * t)
            if y > 46 and i < 17:
                d.dots([".l.", "l.l", ".l."] if t > .5 else ["l"], 46 + k * 6 % 22, y, {"l": "#bfeef2"})
    if i < 15:
        return swims(i=i, bob=19 - (1 if i > 12 else 0), turn=2, eyes="low", after=bubbles)
    k = i - 15
    return swims(i=i, bob=[16, 14, 13, 13, 13, 9, 5, 2, 0, 0][min(9, k)], turn=[-4, -6, -8, -2, 4, 2, 0, 0, 0, 0][min(9, k)], eyes="low" if k < 5 else "open", after=bubbles)


def ticks(i, n):
    """She does not bark or sing. She clicks, very fast."""
    m = keys(dict(turn=0.0, bob=0), [(0, {}), (2, dict(turn=5.0, bob=2)), (4, dict(turn=-10.0, bob=-1)), (11, {}), (14, dict(turn=0.0, bob=0)), (16, {})], n)[i]
    on = 4 <= i < 12

    def after(d):
        for k in range(3):
            t = (i - 4 + k * 1.3) % 4
            for a in (-24, -8, 8, 24):
                r_ = 5 + t * 2.4
                d.dots(["o"], int(70 + r_ * math.cos(math.radians(a - 12))), int(29 + r_ * math.sin(math.radians(a - 12))), {"o": "#ffc27a" if k % 2 else "#ffffff"})
    return swims(i=i, **m, mouth="open" if on and i % 2 == 0 else "smile", eyes="happy" if 3 <= i < 14 else "open", fin=wave(i, 8, 14) if i < 16 else 0, after=after if on else None)


def delivers(i, n):
    """One throw with the beak, and the letter is in the boat."""
    y = [0, 3, -1, -3, -2, 0, 1, 1, 0, 0, 0, 0][i]
    t = (i - 2) / 8
    return swims(i=i, w=136, bob=y, turn=[-3, 8, -8, -14, -12, -8, -4, -2, 0, 0, 0, 0][i], eyes="happy" if i < 9 else "open", fluke=wave(i, 8, 8), after=(lambda d: bottle(d, *(arc((68, 30), (102, 40), t, 18) if i > 2 else (68, 30 + y)), 200 * max(0, t))) if t < 1 else None)


def from_sea(i, n):
    """A bottle comes up beside her. Up on the beak with it."""
    t = (i + 1) / (n + 1)
    return swims(i=i, turn=8 - 12 * t if t < .6 else 1, eyes="low" if t < .4 else "up", bob=2 if .3 < t < .6 else 0, after=lambda d: (bottle(d, *arc((78, 58), (67, 30), t, 10), 0 if t > .7 else -60 * (1 - t), "rose", .72), burst(i, 1, 76, 5, 6, 5, 4)(d)))


def gull(i, n):
    """A gull rests on her fin. She keeps still for it."""
    def after(d):
        G = {"w": "#ffffff", "g": "#aebfd2", "o": "#5a6b86", "y": "#f7b53c", "K": "#16202e"}
        sit = [".www...", "wwKwy..", "wwwww..", "ogggww.", ".oggwww", "..y.y.."]
        fly = (["o.....o.", "gg.w.gg.", ".ggwwKy.", "..www..."], ["........", "...wwKy.", "gggwww..", "o..o...."])
        if i < 7:
            d.dots(fly[i % 2], 2 + i * 4, 3 + i * 2, G)
        elif i < 18:
            d.dots(sit, 27, 19 + (1 if i in (11, 14) else 0), G)
        else:
            k = i - 17
            d.dots(fly[i % 2], 28 + k * 5, 17 - k * 3, G)
    return swims(i=0 if 7 <= i < 18 else i, eyes="up" if 4 <= i < 9 else "happy" if 11 <= i < 17 else "shut" if i in (9, 10) else "open", turn=-3 if 5 <= i < 18 else 0, fluke=0 if 6 <= i < 19 else wave(i, 8, 5), bob=1 if i in (7, 8) else 0, after=after)


def breath(i, n):
    """A deep breath: the water goes up in a fountain."""
    def after(d):
        for k in range(16):
            t = ((i + k * 3) % 16) / 16
            if i % n < 13:
                side = math.sin(k * 2.3) * 9 * t
                y = 22 - 78 * t * (1 - t) * (.7 + .3 * ((k * 5) % 4) / 3) + 10 * t * t
                if 0 <= y < 30:
                    d.dots(["w", "l"] if k % 2 else ["l"], int(51 + side), int(y), {"w": "#ffffff", "l": "#bfeef2"})
    return swims(i=i, eyes="shut" if i < 9 else "happy", bob=1 if i < 8 else 0, fluke=wave(i, 16, 5), after=after)


def gives(i, n):
    """The value moment: the calf is tired. It gets her lifebuoy, and she pushes it home. Then she gets it back."""
    W = 176
    m = keys(dict(turn=0.0, x=0), [(0, {}), (8, dict(turn=4.0)), (14, dict(turn=10.0)), (18, dict(turn=-8.0)), (24, dict(turn=2.0)), (34, dict(turn=3.0, x=0)), (42, dict(x=4)), (50, dict(x=0)), (58, dict(x=4)), (66, dict(x=0)), (76, dict(turn=0.0)), (82, dict(turn=8.0)), (86, dict(turn=-6.0)), (94, dict(turn=0.0)), (103, {})], n)[i]
    eyes = "open" if i < 10 else "low" if i < 16 else "up" if i < 22 else "happy" if 27 <= i < 46 else "low" if i < 70 else "open" if i < 80 else "up" if i < 90 else "happy" if i < 100 else "open"
    im = swims(w=W, i=i, turn=m["turn"], x=round(m["x"]), fluke=wave(i, 16, 7) if 3 < i < 100 else 0, eyes=eyes, buoy=i < 16 or i >= 90, bob=late(i, 16) if 8 <= i < 96 else 0)
    top = Image.new("RGBA", im.size)
    push = round(m["x"])

    def ring(t):
        """0 on her, 1 on the water in front of her."""
        d = Drawing(W, 64)
        cx, cy = 50 + 48 * t, 38 - 74 * t * (1 - t) + 8 * t
        for half in ("back", "front"):
            dolphin.ring(d, cx, cy, 14.4 + 4 * t, 14 + 76 * t, half, 4.4, 2.7)
        top.alpha_composite(d.image())
    if i < 24:  # it is tired: slow, and low in the water
        tired = soft((i - 3) / 12)
        small = ImageOps.mirror(calf(eyes="open" if i < 6 or i >= 18 else "shut", bob=round(5 * tired), fluke=wave(i, 12, 5) if i > 3 else 0, i=i))
        put(top, small, (round(79 - 9 * soft((i - 3) / 16)), 17))
    if 16 <= i < 24:
        ring((i - 15) / 9)
    if 24 <= i < 80:
        put(top, saved(eyes="open" if i < 34 or i >= 72 else "happy" if i < 44 else "shut", bob=1 if i in (24, 25) else 0, i=i), (71 + push, 17 + late(i, 16)))
    if i >= 80:
        ring(1 - (i - 79) / 10) if i < 89 else None
        put(top, calf(i=i, bob=[5, 3, 1][i - 80] if i < 83 else 0, eyes="happy" if 82 <= i < 98 else "open", fluke=wave(i, 12, 8) if i < 100 else 0), (71, 17))
    im.alpha_composite(top)
    d = Drawing(W, 64)
    burst(i, 24, 98, 12, 18, 10, 6)(d)
    burst(i, 80, 98, 8, 14, 7, 6)(d)
    bits(i, 32, [(92, 30, 1, 0), (84, 26, -1, 2), (100, 28, 1, 4)], [["cc"], ["c"]], {"c": "#ffc27a"}, fall=-.5, last=9)(d)
    im.alpha_composite(d.image())
    return im


def calf_turn(i, n, back=False):
    """It jumps to turn. It could turn without, but why."""
    k = min(i, n - 1 - i)
    im = calf(i=i, bob=[2, -4, -9][k], turn=[4, -8, -14][k], X=[0, -1, -3][k], fluke=[4, 14, 22][k], after=lambda d: (burst_at(i, 1, 26, 6, 9, 5, 4)(d), burst_at(i, 5, 30, 7, 12, 6, 4)(d)))
    return im if (i < n / 2) != back else mirror(im)


def dolphin_clips():
    c = {}

    def add(name, n, draw, fps=12, loop=True, **more):
        c[name] = dict(n=n, draw=draw, fps=fps, loop=loop, **more)
    add("idle", 24, lambda i, n: swims(i=i, bob=late(i, 24), fluke=wave(i, 24, 6), fin=wave(i, 24, 6), eyes="shut" if i in (18, 19) else "open"))
    add("go", 8, swim, speed=2.25)
    add("sprint", 8, fast, speed=5)
    add("fetch", 8, carry, speed=2.25)
    add("turn", 10, turning, loop=False)
    add("out_fetch", 12, delivers, loop=False, frame=(136, 64))
    # only her head is out: she looks over the waves
    add("look", 32, lambda i, n: stands(i=i, bob=11 + late(i, 32), lean=2, turn=-3 if i < 16 else 4, x=1 if i < 16 else 0, eyes="shut" if i in (15, 16) else "open"), pose="up")
    add("search", 32, sonar)
    add("read", 24, lambda i, n: swims(i=i, bob=3 + late(i, 24), turn=3, fluke=wave(i, 24, 5), eyes="shut" if i in (17, 18) else "low" if (i // 6) % 2 else "open"), speed=.4)
    add("work", 16, juggle, into=(7, from_sea))
    add("wait", 40, waits, pose="up")
    add("call", 18, ticks, loop=False)
    add("cheer", 28, leap, loop=False, ease=True, **BIG)

    add("oops", 25, flops, loop=False)
    # half of her sleeps, the other half keeps watch: one eye stays open, and she breathes
    add("sleep", 24, lambda i, n: swims(i=i // 3 * 3, bob=5 + late(i, 24), turn=4, eyes="half" if i < 9 or i > 19 else "shut", fluke=-6 + wave(i, 24, 3), after=bits(i, 4, [(50, 26, 1, 0), (50, 22, -1, 0), (51, 20, 1, 1)], *SPRAY, fall=.9, last=6)), fps=8)
    add("greet", 24, hello, loop=False, ease=True)
    add("ready", 8, lambda i, n: swims(i=i, bob=[0, 1, 2, 1, 0, -1, -2, -1][i], fluke=wave(i, 8, 15), turn=wave(i, 8, 4), fin=wave(i, 4, 14), eyes="happy", mouth="open", after=lambda d: splash(d, i, 8, 12, 5, 12, 8)))
    add("worry", 24, lambda i, n: swims(i=i, bob=3 + late(i, 24), turn=7 if 5 <= i < 19 else 4, fluke=-5 + wave(i, 24, 3), eyes="shut" if i in (12, 13) else "low"))
    add("watch", 24, lambda i, n: swims(i=i, bob=late(i, 24), turn=5, fluke=wave(i, 12, 6), eyes="shut" if i in (18, 19) else "low" if i < 10 else "open"))
    add("glad", 16, lambda i, n: swims(i=i, bob=late(i, 8), fluke=wave(i, 8, 13), turn=wave(i, 16, 4), fin=wave(i, 8, 16), eyes="happy", mouth="open" if i < 8 else "smile"))
    add("proud", 16, lambda i, n: stands(i=i, bob=[0, -1, -2, -1][i % 4], lean=-5 + wave(i, 16, 2), fins=24 + wave(i, 8, 16), eyes="happy", mouth="open" if i < 8 else "smile", after=lambda d: splash(d, i, 8, 36, 6, 18, 6)), pose="up")
    add("celebrate", 34, flip, loop=False, ease=True, **BIG)
    add("fidget", 24, gull, loop=False)
    add("drink", 16, breath)
    add("care", 104, gives, loop=False, frame=(176, 64), guest=(66, 59))
    up = [lambda i: swims(i=i, leap=(-12, -1, -4), fluke=6, turn=2), lambda i: swims(i=i, leap=(-32, -2, -9), fluke=14, turn=8), lambda i: swims(i=i, leap=(-54, -4, -10), fluke=22, turn=16), lambda i: stands(i=i, bob=13, x=-5, lean=5), lambda i: stands(i=i, bob=8, x=-2, lean=7), lambda i: stands(i=i, bob=4, x=1, lean=3), lambda i: stands(i=i, bob=1), lambda i: stands(i=i)]
    add("enter_up", 8, lambda i, n: up[i](i), loop=False)
    add("leave_up", 8, lambda i, n: up[7 - i](i), loop=False)
    return c


def small_clips():
    def jump(i, n):
        """It practises. It is not very high yet."""
        i = (i + 12) % n  # the round starts while it rests
        d = Drawing(56, 44)
        if i < 10:
            t = i / 9
            d.whole(-26 + 56 * t, (28, 27), 0, 4 - 60 * t * (1 - t))
        else:
            d.whole(0, (28, 27), 0, [4, 3, 1, 0, 0, 0][i - 10])
        d.move()
        calf(d=d, eyes="happy" if i < 10 else "shut" if i == 10 else "open", fluke=wave(i, 8, 14))
        d.world = None
        d.move()
        dolphin.water(d, i, 0, 56, 29)
        k = lambda f: f(d)  # noqa: E731
        k(burst_at(i, 0, 16, 6, 8, 6, 4))
        k(burst_at(i, 9, 38, 9, 12, 8, 5))
        return d.image()
    return {
        "go": dict(n=8, fps=12, loop=True, speed=2.25, draw=lambda i, n: calf(i=i, bob=[0, 0, 1, 2, 2, 1, 0, 0][i], fluke=wave(i, 8, 14), turn=wave(i, 8, 4, 1, 2))),
        "turn": dict(n=6, fps=12, loop=False, draw=lambda i, n: calf_turn(i, n)),
        "stay": dict(n=16, fps=12, loop=True, draw=lambda i, n: calf(i=i, bob=1 if i >= 8 else 0, fluke=wave(i, 16, 5), eyes="shut" if i == 5 else "open")),
        "work": dict(n=16, fps=12, loop=True, draw=jump),
    }


def burst_at(i, start, x, count, wide, high, last, y=29):
    def go(d):
        if start <= i < start + last:
            t = (i - start + .6) / last
            for k in range(count):
                side = math.cos(k * 2.1) * wide
                d.dots([".l", "ll"] if k % 2 else ["l", "w"], int(x + side * t), int(y - 4 * high * t * (1 - t) * (.5 + .5 * ((k * 7) % 5) / 4)), {"l": "#bfeef2", "w": "#ffffff"})
    return go
