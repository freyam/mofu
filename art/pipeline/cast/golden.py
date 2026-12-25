"""The golden retriever: never comes with empty paws. Carries a bag of things to give away."""
from critter import Drawing
from joins import tracked

COAT = ("#8c4a1e", "#c9812f", "#e8a548", "#f8ca7c")
FAR = ("#7d411b", "#b06c28", "#c98636", "#d99a48")
EAR = ("#6e3416", "#9c5522", "#b96b2c", "#d0853f")
CREAM = ("#b07c48", "#eccb96", "#fce6c0", "#fff6e2")
BAG = ("#1f3f7a", "#2f62ad", "#4a86d8", "#86b8f4")
STRAP = ("#1f3f7a", "#2f62ad", "#3f77c6", "#5f98e2")
BALL = ("#7f8f1c", "#aebf2a", "#d3e34a", "#eef79a")
P = {"K": "#2a1712", "k": "#7c2436", "b": "#8a5226", "W": "#ffffff", "n": "#2c1c1a", "h": "#7a5f58", "p": "#ff7fa6", "d": "#c94f6c", "m": "#6e3416",
     "l": "#fce6c0", "y": "#f8ca7c", "o": "#1f3f7a", "f": "#dcebff", "r": "#ff8fab", "c": "#f7a888"}

STAND = dict(hip=(25, 44), chest=(45, 43), nh=(22, 60), fh=(31, 60), nf=(46.4, 60), ff=(53.4, 60))


@tracked
def draw(hip=(25, 44), chest=(45, 43), nh=(22, 60), fh=(31, 60), nf=(46.4, 60), ff=(53.4, 60), head=(0, 0, 0), tail=0.0, ear=0.0,
         mouth="smile", eyes="open", bag=(0, 0), y=0, x=0, peek=True, w=80, left=0, after=None, brow=0):
    d = Drawing(w, 64)
    s = d.shape
    X, Y = left + x, y
    hx, hy = hip
    cx, cy = chest
    low = max(0.0, min(1.0, (hy - 44) / 7))  # 0 standing, 1 on his seat
    flat = max(0.0, min(1.0, (cy - 45) / 6))  # 1 with the chest on the ground

    # the tail: a plume
    down = tail - 34 * low
    d.move(X + hx - 25 + min(5.0, max(0.0, -down) * .3), Y + hy - 44, down, (19, 41), sy=1 - .3 * min(1.0, max(0.0, -down) / 40))  # a low tail would leave the frame
    t = d.part(s().limb([(20, 42), (13, 37), (8.6, 29), (10.6, 19)], [3, 4.4, 5, 1.3])
               .poly([(5, 24), (1.8, 30), (4, 31.6), (2.4, 36.6), (6.4, 37.4), (6.4, 42.6), (11.4, 41.8), (14, 46), (19, 42), (12, 29)], .5), COAT)
    d.part(s().poly([(3.4, 30), (5.6, 32.4), (4.2, 36.4), (8, 37.6), (8, 41.4), (12, 40.8), (14.2, 44), (16.4, 41.4), (10.6, 36.6), (7.4, 29.6)], .4), CREAM, line=False, on=[t])

    # far legs
    def leg(top, foot, r0, r1, ramp, knee=0.0):
        (ax, ay), (bx, by) = top, foot
        d.part(s().limb([(ax, ay), ((ax + bx) / 2 + knee, (ay + by) / 2), (bx - .8, by - 1.2)], [r0, (r0 + r1) / 2, r1]).oval(bx + .8, by - .2, 4, 2.3), ramp)

    d.move(X, Y)
    leg((hx + 6, hy + 6), fh, 4, 2.9, FAR, -1)
    leg((cx + 7, cy + 6), ff, 3.8, 2.9, FAR)
    # body
    d.part(s().oval(hx, hy, 9.6, 9.6).limb([(hx, hy), ((hx + cx) / 2, (hy + cy) / 2 + .2), (cx, cy)], [9, 8.8, 9.8]).oval(cx + 1, cy, 9.6, 10.8), COAT)
    # the long hair under him
    if flat < .6:
        a, b = (hx + 3, hy + 6), (cx + 2, cy + 6)
        at = lambda k, down: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + down)  # noqa: E731
        d.part(s().poly([at(0, 0), at(1, 0), at(.98, 7), at(.84, 4.2), at(.68, 7.6), at(.52, 4), at(.36, 6.6), at(.2, 3), at(.08, 5)], .5), CREAM, seam=False)
    # near legs, with feathers behind them
    d.part(s().oval(hx - 1.4, hy + 4.4 - low * 1.6, 7 + low * 1.8, 7.4).limb([(hx - 3 + low * 5, hy + 8), (nh[0] - 1.4, nh[1] - 1.4)], [4.4, 3]).oval(nh[0] + .6, nh[1] - .2, 4.4, 2.4), COAT)
    if low < .5:
        bx, by = nh
        d.part(s().poly([(hx - 7.4, hy + 3), (hx - 9.8, hy + 8), (hx - 7.4, hy + 8.4), (bx - 6.6, by - 4.6), (bx - 2.6, by - 5), (hx - 3, hy + 7)], .4), CREAM, seam=False)
    leg((cx + .8, cy + 5), nf, 4.6, 3.2, COAT)
    # the ruff
    d.move(X + cx - 45, Y + cy - 43)
    d.part(s().poly([(41, 30), (57, 32), (62, 38), (59.6, 40), (61.6, 45), (57.6, 45.8), (57.4, 51), (53.4, 49), (51, 54), (48.4, 49), (44.8, 50.4), (44.6, 44), (41, 42)], .7), CREAM)
    # the strap goes over the back and under the ruff; the bag hangs at his side
    d.move(X + (cx - 45) * .7 + (hx - 25) * .3, Y + (cy - 43) * .7 + (hy - 44) * .3)
    d.part(s().limb([(39.6, 33.2), (38, 38), (36.6, 43)], [1.5, 1.5, 1.5]), STRAP)
    d.move(d.dx + bag[0], d.dy + bag[1])
    if peek:
        d.part(s().oval(36.4, 40.6, 4.6, 4.6), BALL)
        d.dots(["..w", ".w.", ".w."], 34, 37, {"w": "#fbffe0"})
    d.part(s().poly([(29.4, 42), (42.6, 42), (42, 52.6), (30, 52.6)], 2), BAG, depth=.5)
    d.part(s().poly([(29, 41), (43, 41), (42.8, 46), (36, 48.6), (29.2, 46)], 1), STRAP, depth=.5)
    d.dots([".f.f.", "fffff", ".fff.", "..f.."], 33, 42, P)

    d.move(X + cx - 45, Y + cy - 43)
    d.part(s().limb([(59.6, 35.4), (55, 41.4), (48, 44), (41.6, 43)], [1.5, 1.5, 1.5, 1.4]), STRAP)

    # the head
    kx, ky, turn = head
    HX, HY = X + cx - 45 + kx, Y + cy - 43 + ky
    J = (48, 32)
    d.move(HX, HY, turn, J)
    if mouth == "open":  # the jaw
        d.part(s().limb([(56, 35), (62.4, 39)], [3.6, 2.5]), CREAM)
    skull = d.part(s().oval(51.4, 22.6, 11.8, 10.4).oval(48, 28, 9.4, 8).poly([(47, 14), (48, 9.6), (50.4, 12), (52.6, 9), (54, 12.4), (57, 11.4), (56.6, 16)], .5), COAT, dark=-.3)
    # cheek hair falls into the ruff
    d.part(s().poly([(40, 29), (52, 31), (52.6, 35), (49.6, 34.6), (48.6, 38.4), (45.6, 35.6), (42.6, 38), (41.6, 34), (38.6, 34.4)], .5), COAT, seam=False)
    if mouth == "ball":
        d.part(s().oval(62, 35.4, 5, 2.6), CREAM)
        d.part(s().oval(66.6, 34.6, 5.2, 5.2), BALL)
        d.dots([".w", "w.", "w."], 68, 33, {"w": "#fbffe0"})
    # a long soft muzzle
    d.part(s().limb([(56, 29.6), (61, 29.8), (66.4, 29.4)], [6, 5.4, 4.3]).oval(56, 31, 5.6, 5), CREAM, seam=False, dark=-.3)
    d.part(s().poly([(55, 13.6), (57.6, 15.6), (60.4, 26), (57.4, 26), (54.6, 20)], .8), ("#fce6c0", "#f8ca7c", "#fbd896", "#fce6c0"), line=False, on=[skull])
    if mouth in ("smile", "pant"):
        d.dots(["mppppp.", ".dpppp.", "..ppp.."] if mouth == "smile" else ["mppppp.", ".dpppp.", "..pppp.", "...ppp.", "...pp.."], 59, 33, P)
        d.dots(["m.....m", ".mmmmm."], 59, 31, P)
    elif mouth == "open":
        d.dots(["mmmmmmm", "mkkkkk.", ".kpppp.", "..ppp.."], 58, 33, P)
    elif mouth == "shut":
        d.dots(["m......", ".mmmmmm"], 59, 31, P)
    elif mouth == "ball":
        d.dots(["m....", ".mmmm"], 58, 31, P)
    d.dots([".nnnn", "nhhnn", "nnnnn", ".nnn."], 66, 24, P)
    # the near ear
    d.move(HX, HY, turn + ear, (43, 17))
    d.part(s().poly([(40.4, 15.4), (46.6, 14.6), (48.4, 21), (47, 28), (44.6, 31.4), (43, 34.4), (41, 32), (38.4, 33), (36.8, 27), (37.4, 20)], 1.3), EAR)
    d.move(HX, HY, turn, J)
    # eyes
    if eyes == "open":
        d.dots([".KK.", "KWKK", "KKKK", "KKbK", ".KK."], 53, 20, P)
        d.dots(["KK.", "WKK", "KKK", "KbK", ".K."], 61, 20, P)
    elif eyes == "up":
        d.dots([".WK.", "KWKK", "KKKK", "KbbK", ".KK."], 53, 19, P)
        d.dots(["WK.", "WKK", "KKK", "bbK", ".K."], 61, 19, P)
    elif eyes == "low":
        d.dots(["KKKK", "KWKK", "KKbK", ".KK."], 53, 22, P)
        d.dots(["KKK", "WKK", "KbK", ".K."], 61, 22, P)
    elif eyes == "happy":
        d.dots([".KKK.", "K...K"], 52, 22, P)
        d.dots([".KK", "K..K"], 60, 22, P)
    elif eyes == "tight":
        d.dots(["KK..", "..KK", "KK.."], 53, 21, P)
        d.dots(["..KK", "KK..", "..KK"], 60, 21, P)
    else:
        d.dots(["K...K", ".KKK."], 52, 23, P)
        d.dots(["K..K", ".KK."], 60, 23, P)
    if brow:  # the inner ends of the brows go up
        d.dots(["..yy", "yy.."], 53, 16, P)
        d.dots(["yy.", "..y"], 60, 16, P)
    else:
        d.dots([".yyy"], 52, 17, P)
        d.dots(["yy"], 60, 17, P)
    if after:
        d.move(left)
        after(d)
    return d.image()
