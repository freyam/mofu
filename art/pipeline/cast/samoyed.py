"""The samoyed: snow-white, warm, and always smiling. Carries a small lantern, so that nobody is cold or lost."""
import math

from critter import Drawing
from joins import tracked

COAT = ("#7480a8", "#b9c8e6", "#e6edf9", "#ffffff")
SOFT = ("#a3aecf", "#c6cfe6", "#f3f3f6", "#ffffff")
FAR = ("#8c98c0", "#a5b1d2", "#bfc9e2", "#ccd5ea")
HONEY = ("#a3aecf", "#e2cdb4", "#f4e6d2", "#fbf2e4")
CREAM = ("#a08f94", "#e6d3c4", "#f8ebdd", "#fffaf2")
STRAP = ("#1f5a46", "#2f8062", "#46a57f", "#86d3b0")
IRON = ("#33283c", "#4c3d57", "#6a5876", "#8f7d9b")
GLOW = ("#b5601a", "#f09a2e", "#ffc652", "#fff0a8")
P = {"K": "#231a2a", "b": "#6a4a3a", "W": "#ffffff", "h": "#75697e", "p": "#ff86ab", "d": "#cc5476", "m": "#5a4560", "k": "#7c2436", "c": "#ffb9c6", "i": "#f3b4c0",
     "o": "#33283c", "g": "#ffc652", "G": "#fff0a8", "s": "#f09a2e"}


def fluff(s, cx, cy, rx, ry, n, r, start=0.0, end=360.0):
    """A cloud's edge: round tufts on an oval."""
    for k in range(n):
        a = math.radians(start + (end - start) * k / n)
        s.oval(cx + math.cos(a) * rx, cy + math.sin(a) * ry, r, r)
    return s


def lantern(d, x, y):
    s = d.shape
    d.part(s().poly([(x - 3, y - 2), (x + 3, y - 2), (x + 3.6, y + 5), (x - 3.6, y + 5)], .6), GLOW, depth=.7)
    d.dots(["..ooo..", ".o...o.", ".ooooo.", "ooooooo"], int(x - 3.5), int(y - 5), P)
    d.dots(["o.....o"] * 5 + ["ooooooo"], int(x - 3.5), int(y - 1), P)
    d.dots([".G.", "GGG", "GGG"], int(x - 1.5), int(y), P)


def rim(d, soft, hard, own):
    """Inside the fur the lines are soft; only the edge against the world is dark. So he is one cloud, not many."""
    import numpy as np
    from critter import rgb
    solid = d.px[..., 3] > 0
    pad = np.pad(solid, 1)
    edge = solid & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    fur = np.zeros_like(solid)
    for c in own:
        fur |= (d.px[..., :3] == rgb(c)).all(-1)
    d.px[edge & fur, :3] = rgb(hard)


def puffs(s, spots):
    for x, y, r in spots:
        s.oval(x, y, r, r)
    return s


@tracked
def draw(hip=(25, 41), chest=(45, 40), nh=(21.6, 60), fh=(30, 60), nf=(45.6, 60), ff=(52.6, 60), head=(0, 0, 0), tail=0.0, ears=0.0, mouth="smile", eyes="open",
         light=(0, 0), x=0, y=0, w=80, left=0, after=None, before=None, brow=0, lamp=True):
    d = Drawing(w, 64)
    s = d.shape
    X, Y = left + x, y
    hx, hy = hip
    cx, cy = chest
    low = max(0.0, min(1.0, (hy - 41) / 9))
    if before:
        d.move(left)
        before(d)

    def leg(top, foot, r0, r1, ramp):
        (ax, ay), (bx, by) = top, foot
        d.part(s().limb([(ax, ay), ((ax + bx) / 2, (ay + by) / 2), (bx - .6, by - 1.4)], [r0, (r0 + r1) / 2, r1]).oval(bx + .9, by - .3, 4, 2.4), ramp)
    d.move(X, Y)
    leg((hx + 6, hy + 7), fh, 4.4, 2.9, FAR)
    leg((cx + 6.4, cy + 8), ff, 4, 2.9, FAR)
    # the tail comes up from the rump, turns over and falls to the side of the back
    d.move(X + hx - 25, Y + hy - 41, tail, (16, 38))
    d.part(s().oval(20.6, 32, 7, 5), (SOFT[1],) * 4, line=False)
    t = d.part(s().limb([(17, 38), (12.4, 32), (13, 25), (19, 21.6), (25, 24.6)], [4, 5.4, 6.2, 6.4, 5])
               .poly([(12, 38), (7.4, 36.6), (9, 33.4), (4.6, 30.6), (7.6, 27.6), (4.6, 22.4), (9, 21.6), (8.4, 15), (13.4, 15.6), (17.4, 11.4), (20.6, 14.8), (27.4, 13.6), (27.4, 18), (32.6, 22), (30, 24.6), (34, 30), (30, 30), (30.6, 36), (26, 33), (22.4, 36), (20, 32), (17, 35)], .5), SOFT)
    for pts in ([(13.6, 35), (13.4, 29), (16, 25.4)], [(18, 33), (18.4, 28.6), (21.4, 26.6)], [(23.4, 33), (24, 30), (26, 28.4)]):
        d.part(s().limb(pts, [.4, .8, .4]), (SOFT[1],) * 4, line=False, on=[t])
    d.move(X, Y)
    # the body, with a level back and a cloud's edge below
    mid = ((hx + cx) / 2, (hy + cy) / 2)
    body = d.part(s().oval(hx, hy, 9.4, 9.6).limb([(hx, hy), (cx, cy)], [9.2, 9.8]).oval(cx, cy, 9, 10), SOFT, dark=-.02)
    if low < .7:
        at = lambda k, down: (hx + 4 + (cx - hx - 2) * k, mid[1] + 6 + down)  # noqa: E731
        d.part(s().poly([at(0, -1), at(1, -1), at(.96, 7), at(.8, 4), at(.62, 7.6), at(.44, 4), at(.26, 6.6), at(.12, 2.6)], .4), (SOFT[0], SOFT[1], SOFT[1], SOFT[2]), seam=False)
    # the near hind leg in its feathers
    d.part(s().oval(hx - 1.6, hy + 4.4 - low * 1.6, 6.6 + low * 2.4, 7.8).limb([(hx - 2.6 + low * 5, hy + 9), (nh[0] - .8, nh[1] - 1.6)], [4.2, 2.7]).oval(nh[0] + .9, nh[1] - .3, 4, 2.4), SOFT)
    if low < .5:
        d.part(s().poly([(hx - 7.6, hy - 1), (hx - 11.4, hy + 4), (hx - 8.8, hy + 5), (hx - 11.4, hy + 10), (hx - 8, hy + 10), (hx - 8.4, hy + 14.4), (nh[0] - 2.6, nh[1] - 4), (hx - 3.4, hy + 6)], .4), SOFT, seam=False)
    leg((cx + .4, cy + 7), nf, 4.2, 2.9, SOFT)
    # the mane: it frames the face and falls over the chest
    kx, ky, turn = head
    d.move(X + cx - 45 + kx * .4, Y + cy - 40 + ky * .4, turn * .4, (48, 36))
    d.part(s().poly([(40, 14), (35.6, 19.4), (38, 20), (32.6, 26), (36, 26.4), (30.6, 33), (34.6, 33), (31, 39.6), (35.6, 39), (33.6, 46), (38.4, 44), (39, 51), (43, 47.6), (46, 54), (49.4, 49), (53.4, 53.4), (56, 47.6), (61, 48.6), (60.6, 43), (65, 40), (61.4, 35), (60, 26), (50, 20)], .6), SOFT, dark=-.02)
    m = d.part(s().poly([(42, 20), (37.4, 26), (40, 27), (36.8, 33), (40.4, 33.4), (38.8, 39.6), (43, 38.4), (44.4, 45), (48, 41.4), (51, 46.6), (54, 41.6), (58.6, 43.4), (58.6, 37.6), (61.4, 35), (58, 28), (50, 22)], .5), SOFT, line=True)
    if lamp:
        d.part(s().limb([(48.4, 38), (54, 41), (61, 37.6)], [1.4, 1.5, 1.3]), STRAP)
        d.move(d.dx + light[0], d.dy + light[1])
        lantern(d, 56.5, 46)

    HX, HY, J = X + cx - 45 + kx, Y + cy - 40 + ky, (48, 30)
    d.move(HX, HY, turn, J)
    e = ears
    inner = ("#c98a9a", "#e0a0ac", "#efb9c0", "#f8d0d4")
    d.part(s().poly([(53.6, 15), (58.8 - 2 * e, 5.4 + 4 * e), (63, 17)], 1.9), HONEY)
    # the skull is broad, and the muzzle a clear wedge
    if mouth == "open":
        d.part(s().limb([(56, 31), (60.4, 33.6)], [3.6, 2.4]), SOFT)
    hd = d.part(s().oval(51.6, 21, 10.4, 9).oval(48.6, 24.6, 7.6, 6.6).poly([(41.6, 19), (39, 26.4), (41.6, 26.6), (41, 31.4), (44.6, 30.2), (46.4, 34.4), (49.4, 31.4), (53, 33), (54, 28)], .5).limb([(55.4, 25.6), (60, 26.6), (64, 26.2)], [6, 5, 3.8]), SOFT, dark=-.34)
    d.part(s().poly([(41, 21), (44, 20), (45, 26), (42.6, 29)], 1), (SOFT[1], SOFT[1], SOFT[2], SOFT[2]), line=False, on=[hd])
    d.part(s().poly([(40.4, 18), (43.6 - 3 * e, 5 + 5 * e), (52, 13.4)], 2.2), HONEY)
    d.part(s().poly([(43.2, 15.2), (44.6 - 2 * e, 10.4 + 3 * e), (48, 13.6)], .6), inner, line=False)
    if e < .5:
        d.part(s().poly([(57, 14), (58.8, 10), (60.8, 14.6)], .4), inner, line=False)
    d.dots([".KKK.", "KhhKK", "KKKKK", ".KKK."], 63, 21, P)
    # the black line of the lips, up at the end: the smile of his kind
    line = ["K........", "K.....KK.", ".K..KK...", "..KK....."]
    if mouth in ("smile", "pant"):
        d.dots(["dppp", "pppp", ".pp."] if mouth == "smile" else ["dppp", "pppp", "pppp", ".pp."], 57, 30, P)
        d.dots(line, 55, 26, P)
    elif mouth == "open":
        d.dots(["K........", "KK....KK.", ".KkkKK...", ".kkppp...", "..kppp...", "...pp...."], 55, 26, P)
    elif mouth == "tongue":  # out as far as it goes, for a snowflake
        d.dots(line, 55, 26, P)
        d.dots(["pppp.", ".dppp", "...pp"], 60, 29, P)
    else:
        d.dots(line, 55, 26, P)
    # dark almond eyes with a black rim
    if eyes == "open":
        d.dots([".KK.", "KWKK", "KKKK", "KKbK", ".KK."], 52, 18, P)
        d.dots(["KK", "WK", "KK", "Kb", ".K"], 60, 18, P)
    elif eyes == "up":
        d.dots([".KK.", "KWWK", "KKKK", "KKbK", ".KK."], 52, 17, P)
        d.dots([".K", "WK", "KK", "Kb", ".K"], 60, 17, P)
    elif eyes == "low":
        d.dots(["KKKK", "KWKK", "KKbK", ".KK."], 52, 20, P)
        d.dots(["KK", "WK", "Kb", ".K"], 60, 20, P)
    elif eyes == "happy":
        d.dots([".KKK.", "K...K"], 51, 20, P)
        d.dots([".KK", "K.."], 59, 20, P)
    elif eyes == "tight":
        d.dots(["KK..", "..KK", "KK.."], 52, 19, P)
        d.dots(["..K", "KK.", "..K"], 59, 19, P)
    else:
        d.dots(["K...K", ".KKK."], 51, 21, P)
        d.dots(["K..", ".KK"], 59, 21, P)
    d.dots(["cc"], 51, 25, P)
    d.move(0, 0)
    rim(d, SOFT[0], COAT[0], (*SOFT, *FAR, *HONEY))
    if after:
        d.move(left)
        after(d)
    return d.image()


@tracked
def pup(hip=(19, 30), chest=(30, 30), nh=(17, 40), fh=(23, 40), nf=(31, 40), ff=(35, 40), head=(0, 0, 0), tail=0.0, eyes="open", mouth="smile", x=0, y=0, w=56, h=44, after=None, asleep=False):
    """A small cloud on short legs."""
    d = Drawing(w, h)
    s = d.shape
    hx, hy = hip
    cx, cy = chest
    d.move(x, y)

    def leg(top, foot, r0, r1, ramp):
        d.part(s().limb([top, (foot[0] - .4, foot[1] - 1)], [r0, r1]).oval(foot[0] + .8, foot[1] - .3, 2.9, 1.9), ramp)
    if not asleep:
        leg((hx + 4, hy + 4), fh, 2.8, 2.1, FAR)
        leg((cx + 4, cy + 4), ff, 2.8, 2.1, FAR)
    d.move(x + hx - 19, y + hy - 30, tail, (13, 28))
    d.part(s().limb([(13, 28), (10, 23), (12, 17.6), (16.6, 17.6)], [2.4, 3, 3.4, 2.4]).poly([(9, 28), (5.6, 25), (7.6, 22.6), (5, 18), (8.6, 17), (10, 12.4), (13.4, 14.6), (18, 12.6), (18.4, 16), (22, 19.4), (19, 20), (20, 24), (16, 21), (13, 22)], .4), SOFT)
    d.move(x, y)
    d.part(s().oval(hx, hy, 6.2, 6.2).limb([(hx, hy), (cx, cy)], [5.8, 6.2]).oval(cx, cy, 6.4, 7).poly([(hx - 5.4, hy), (hx - 7.6, hy + 4), (hx - 5, hy + 4), (hx - 5.6, hy + 7.4), (hx, hy + 5)], .3), SOFT)
    if not asleep:
        leg((hx - 1, hy + 4), nh, 3.6, 2.3, SOFT)
        leg((cx + .4, cy + 4), nf, 3.2, 2.3, SOFT)
    kx, ky, turn = head
    d.move(x + cx - 30 + kx + 3, y + cy - 30 + ky + 1, turn, (29, 24))
    d.part(s().poly([(21, 12), (18.4, 19), (20.6, 19.4), (18, 24), (21.4, 24.6), (21.6, 29), (25, 27.4), (27.4, 31.6), (30, 28.4), (33, 31), (34.6, 27), (37.6, 26), (36, 20), (30, 14)], .4), SOFT)
    d.part(s().poly([(32, 10.4), (37, 3.6), (40.4, 13)], 1.2), HONEY)
    d.part(s().oval(30.6, 16, 9.4, 8).limb([(34, 19.6), (38.4, 20)], [4.8, 3.6]), SOFT, dark=-.34)
    d.part(s().poly([(21.4, 13.6), (23.4, 4.4), (30, 9.4)], 1.3), HONEY)
    d.part(s().poly([(23.4, 11), (24, 7), (27, 9.8)], .3), ("#efb9c0",) * 4, line=False)
    d.dots([".KK", "KKK", ".KK"], 39, 16, P)
    d.dots(["K....", ".KKK."] if mouth == "shut" else ["K....", ".KKK.", ".pp.."], 34, 20, P)
    if eyes == "open":
        d.dots([".KK.", "KWKK", "KKKK", ".Kb."], 30, 13, P)
        d.dots(["KK", "WK", "KK", ".K"], 36, 13, P)
    elif eyes == "happy":
        d.dots([".KK.", "K..K"], 30, 14, P)
        d.dots([".KK", "K.."], 36, 14, P)
    else:
        d.dots(["K..K", ".KK."], 30, 15, P)
        d.dots(["K..", ".KK"], 36, 15, P)
    d.dots(["cc"], 29, 18, P)
    d.move(0, 0)
    rim(d, SOFT[0], COAT[0], (*SOFT, *FAR, *HONEY))
    if after:
        after(d)
    return d.image()
