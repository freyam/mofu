"""The helpers: a golden puppy and a kitten. A head too big, legs too short, all heart."""
import cat
import golden
from critter import Drawing
from joins import tracked

W, H, AX, AY = 56, 44, 28, 41
KCOAT = ("#a86a3c", "#e9b37a", "#f9d3a0", "#ffe8c4")
KFAR = ("#99603a", "#cf9a66", "#e3b684", "#eec89a")
KSTRIPE = ("#dd9a5c",) * 4
Q = {**golden.P, **{k: v for k, v in cat.P.items() if k not in golden.P}, "x": "#a86a3c"}
WOOL = ("#8f3558", "#c2527c", "#e57ba0", "#ffb3c8")
TUFT = {"up": [(0, 0), (-3, -3), (-4.6, -7), (-4, -11), (-2, -13)], "low": [(0, 0), (-4, 1), (-7.6, .4), (-9.4, -2.4), (-8.6, -5)]}


def base(kind, d, X, Y, hip, chest, nh, fh, nf, ff, tail, paw):
    s = d.shape
    pup = kind == "pup"
    coat, far, white = (golden.COAT, golden.FAR, golden.CREAM) if pup else (KCOAT, KFAR, cat.WHITE)
    hx, hy = hip
    cx, cy = chest
    if pup:
        d.move(X + hx - 19, Y + hy - 31, tail, (14, 29))
        t = d.part(s().limb([(15, 30), (10, 26.6), (7.4, 21), (9, 15.6)], [2.3, 3.2, 3.2, .9]), coat)
        d.part(s().limb([(12, 30), (7.4, 26), (5.4, 20)], [1.4, 1.6, 1]), white, line=False, on=[t])
        d.move(X, Y)
    else:
        d.move(X + hx - 19, Y + hy - 31, tail, (14, 29))
        t = d.part(s().limb([(14 + a, 29.4 + b) for a, b in TUFT["up"]], [2.1, 2.1, 2.1, 2, 1.3]), coat)
        for a, b in (((8, 23), (12.6, 24.4)), ((7.4, 19), (12, 19.4))):
            d.part(s().limb([a, b], [.7, .7]), KSTRIPE, line=False, on=[t])
        d.move(X, Y)

    def leg(top, foot, r0, r1, ramp, toe=None):
        (ax, ay), (bx, by) = top, foot
        d.part(s().limb([(ax, ay), (bx - .4, by - 1)], [r0, r1]).oval(bx + .8, by - .3, 2.9, 1.9), ramp)
        if toe:
            d.part(s().oval(bx + .8, by - .3, 2.9, 1.9), toe)
    leg((hx + 4, hy + 3), fh, 2.6, 2, far)
    leg((cx + 4, cy + 3), ff, 2.6, 2, far)
    b = d.part(s().oval(hx, hy, 6.6, 6.6).limb([(hx, hy), (cx, cy)], [6, 6.2]).oval(cx, cy, 6.6, 7), coat)
    if not pup:
        for k in (.05, .4, .75):
            x, y = hx + (cx - hx) * k, hy + (cy - hy) * k - 6
            d.part(s().limb([(x - .4, y - 1), (x + .8, y + 3.4)], [.8, .5]), KSTRIPE, line=False, on=[b])
    d.part(s().poly([(cx + 1, cy - 6), (cx + 8, cy - 4), (cx + 8, cy + 1), (cx + 5.6, cy + 1.6), (cx + 5, cy + 5), (cx + 2.4, cy + 3), (cx, cy + 5), (cx - .6, cy)], .5), white, seam=False)
    d.part(s().oval(hx - .6, hy + 2.4, 5, 5).limb([(hx - 1, hy + 4), (nh[0] - .8, nh[1] - 1)], [3, 2.1]).oval(nh[0] + .6, nh[1] - .3, 3.1, 1.9), coat)
    if not pup:
        d.part(s().oval(nh[0] + .8, nh[1] - .3, 2.9, 1.9), white)
    if paw is None:
        leg((cx + .4, cy + 2), nf, 2.9, 2.1, coat, None if pup else white)
    return coat, white


@tracked
def pup(hip=(19, 31), chest=(30, 31), nh=(17, 40), fh=(23, 40), nf=(31, 40), ff=(35, 40), head=(0, 0, 0), tail=0.0, ear=0.0, eyes="open", mouth="smile",
        x=0, y=0, w=W, h=H, after=None, d=None):
    own = d is None
    d = d or Drawing(w, h)
    s = d.shape
    X, Y = x, y
    coat, white = base("pup", d, X, Y, hip, chest, nh, fh, nf, ff, tail, None)
    kx, ky, turn = head
    HX, HY, J = X + chest[0] - 30 + kx + 3, Y + chest[1] - 31 + ky + 1, (29, 24)
    d.move(HX, HY, turn, J)
    if mouth == "open":
        d.dots(["pppp", ".pp."], 36, 25, Q)
    d.part(s().oval(30.4, 16.6, 10.4, 9.4).oval(27, 20, 7, 6.4).poly([(28, 9), (28.6, 5.4), (30.4, 7.4), (32.4, 5), (33.6, 9)], .3), coat, dark=-.3)
    if mouth == "ball":
        d.part(s().oval(42.4, 24.4, 4.8, 4.8), golden.BALL)
        d.dots([".w", "w.", "w."], 43, 22, {"w": "#fbffe0"})
    d.part(s().limb([(34, 21.4), (40, 21)], [4.4, 3.5]), white, seam=False, dark=-.3)
    d.dots(["nnn", "nnn", ".n."], 41, 17, Q)
    d.dots({"smile": ["m..m", "mppm", ".pp."], "open": ["m..m"], "shut": ["m...", ".mmm"], "ball": ["mm"]}[mouth], 37, 22, Q)
    d.move(HX, HY, turn + ear, (24, 11))
    d.part(s().poly([(20.6, 10), (26, 9.4), (27, 15), (25.8, 21), (24, 24.6), (22.4, 22.6), (20, 23.4), (18.4, 18), (18.6, 13)], 1.1), golden.EAR)
    d.move(HX, HY, turn, J)
    face(d, eyes)
    if after:
        d.move()
        after(d)
    return d.image() if own else None


@tracked
def kitten(hip=(19, 31), chest=(30, 31), nh=(17, 40), fh=(23, 40), nf=(31, 40), ff=(35, 40), head=(0, 0, 0), tail=0.0, ear=0.0, eyes="open", mouth="shut",
           x=0, y=0, w=W, h=H, after=None, paw=None, d=None):
    own = d is None
    d = d or Drawing(w, h)
    s = d.shape
    X, Y = x, y
    coat, white = base("kitten", d, X, Y, hip, chest, nh, fh, nf, ff, tail, paw)
    kx, ky, turn = head
    HX, HY, J = X + chest[0] - 30 + kx + 3, Y + chest[1] - 31 + ky + 1, (29, 24)
    d.move(HX, HY, turn, J)
    d.part(s().poly([(20.4, 13), (20, 3.4), (28.6, 9)], .6), coat)
    d.part(s().poly([(32, 9), (39, 3.6), (40.4, 14)], .6), coat)
    d.part(s().poly([(22, 10.4), (22, 6.4), (25.6, 9)], .2), cat.PINK, line=False)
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
    d.part(s().poly([(22, 19), (22, 16), (25, 18)], .2), cat.PINK, line=False)
    h = d.part(s().oval(28, 24, 8.6, 7), KCOAT, dark=-.3)
    for a, e in (((27.6, 16.6), (27.8, 19.4)), ((24.6, 17.4), (25.4, 19.8)), ((30.6, 17.2), (30.4, 19.6))):
        d.part(s().limb([a, e], [.9, .6]), KSTRIPE, line=False, on=[h])
    d.part(s().oval(32, 27.4, 3.8, 2.9).oval(29, 27.8, 3.2, 2.7), cat.WHITE, seam=False, dark=-.4)
    d.dots(["K..K", ".KK."], 24, 23, Q)
    d.dots(["K.K", ".K."], 31, 23, Q)
    d.dots(["tt"], 32, 26, Q)
    d.dots(["cc"], 24, 26, Q)


def pup_turn(i, n, mouth="smile", back=False):
    """The puppy turns: a hop on the spot, narrow in the middle. It starts to the right; `back`: to the left."""
    from motion import mirror
    k = min(i, n - 1 - i)
    q = [dict(hip=(20, 31.6), chest=(29.6, 32), head=(-1, 1, 3)), dict(hip=(23, 31), chest=(29, 31), nh=(21, 39), fh=(25, 39), nf=(30, 39), ff=(33, 39), head=(-2, 0, 4), y=-1), dict(hip=(26, 31), chest=(28, 31), nh=(25, 38), fh=(28, 38), nf=(28, 38), ff=(30, 38), head=(-4, 0, 4), y=-3)][k]
    im = pup(**q, mouth=mouth, tail=6 * k, ear=-8 * k if i < n / 2 else 8 * k)
    return im if (i < n / 2) != back else mirror(im)


def kitten_turn(i, n, back=False):
    """The kitten turns round its own tail, low and quick."""
    from motion import mirror
    k = min(i, n - 1 - i)
    q = [dict(hip=(20, 31), chest=(30, 32), head=(0, 2, 6)), dict(hip=(23, 32), chest=(29, 32.4), nh=(22, 40), fh=(26, 40), nf=(31, 40), ff=(34, 40), head=(-2, 3, 8)), dict(hip=(26, 32), chest=(28, 32), nh=(25, 40), fh=(28, 40), nf=(29, 40), ff=(31, 40), head=(-4, 2, 4))][k]
    im = kitten(**q, tail=-14 * k)
    return im if (i < n / 2) != back else mirror(im)
