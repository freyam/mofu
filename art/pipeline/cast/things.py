"""What the items do: tennis balls and balls of wool."""
from critter import Drawing, turned
from motion import wave
from places import WOOL

FRAME, ANCHOR = (32, 48), (16, 45)
TENNIS = ("#7f8f1c", "#aebf2a", "#d3e34a", "#eef79a")


def tennis(x=16.0, y=40.4, roll=0.0, flat=0.0):
    d = Drawing(*FRAME)
    r = 5.6
    b = d.part(d.shape().oval(x, y + flat * 1.2, r + flat, r - flat), TENNIS)
    for side in (-1, 1):
        pts = [(side * 4.6, -4), (side * 2.4, 0), (side * 4.6, 4)]
        d.part(d.shape().limb([(x + a, y + flat * 1.2 + e) for a, e in turned(pts, (0, 0), roll + 30)], [.55] * 3), ("#fbffe0",) * 4, line=False, on=[b])
    return d.image()


def yarn(x=16.0, y=39.2, roll=0.0, flat=0.0, thread=None, colour="rose"):
    d = Drawing(*FRAME)
    c = WOOL[colour]
    r = 6.6
    if thread is not None:
        d.part(d.shape().limb([(x + 3, 44.6), (x + 8, 45 - abs(thread)), (x + 12, 44.6 + thread * .3), (x + 15, 44 - thread)], [.7, .7, .7, .6]), (c[2],) * 4, line=False)
    b = d.part(d.shape().oval(x, y + flat, r + flat, r - flat), c)
    k = r / 7
    for pts in ([(-5.4, -2.4), (-1, -5), (5, -3.8)], [(-6, 1.2), (-.6, -1.8), (6.4, -.4)], [(-4.4, 4.2), (.6, 1.6), (6, 3.2)], [(-2, -6.4), (-3.6, -1.4), (-1.4, 6.2)]):
        d.part(d.shape().limb([(x + a * k, y + flat + e * k) for a, e in turned(pts, (0, 0), roll)], [.5] * 3), (c[1],) * 4, line=False, on=[b])
    return d.image()


# it lands on the others in the basket: two small bounces, and it lies there. (up from its place, flat)
LAND = [(0, .9), (-2, .2), (-4, 0), (-4, 0), (-2, 0), (0, .5), (-1, 0), (0, .2), (0, 0)]


def ball_clips():
    bounce = [0, 5, 8.4, 10, 10, 8.4, 5, 1]
    hop = {17: 2, 18: 3.4, 19: 3.4, 20: 2, 22: .8}
    return {
        "go": dict(frames=[tennis(y=40.4 - bounce[i], roll=-i * 45, flat=.9 if i == 0 else 0) for i in range(8)], fps=12, loop=True, speed=3.5),
        "stay": dict(frames=[tennis(y=40.4 - hop.get(i, 0), flat=.6 if i in (16, 21) else 0, roll=wave(i, 24, 6) if i > 15 else 0) for i in range(24)], fps=12, loop=True),
        "home": dict(frames=[tennis(y=26.4 + up, flat=flat, roll=min(i, 6) * 8) for i, (up, flat) in enumerate(LAND)], fps=12, loop=False, rise=14),
    }


def wool_clips(colour="rose"):
    return {
        "go": dict(frames=[yarn(colour=colour, y=39.4 - (1 if i in (2, 3, 6) else 0), roll=-i * 45, thread=wave(i, 8, 2)) for i in range(8)], fps=12, loop=True, speed=3),
        "stay": dict(frames=[yarn(colour=colour, x=16 + (wave(i - 12, 12, 1.2) if i >= 12 else 0), roll=wave(i - 12, 12, 10) if i >= 12 else 0, thread=wave(i, 24, .8)) for i in range(24)], fps=12, loop=True),
        "home": dict(frames=[yarn(colour=colour, y=25.4 + up, flat=flat, roll=min(i, 6) * 8) for i, (up, flat) in enumerate(LAND)], fps=12, loop=False, rise=14),
    }
