"""What the staff wear that says whose they are: one small thing for each household, never the same shape twice, and the face of the
one who is made of linen. Everything lies on the outline measured in house_people.py; the neck was measured the same way, at the seam
where a head joins its body: 4.35 to each side, 8 from front to back, leaning forward."""
import math
import numpy as np
from house_people import worn, hang, HEAD, NECK, CHEST, BONE, skin
from fine import curve, along, rod, sheet, ring, drop, turned, unit
from place_props import spark
from wonders import card
from props import prop
from castle_props import tongue
OWN = set()
from house_people import neck, _C, _UP, _BACKWARD, _A, _B  # measured there


def pinned(x, z, off=1.5):
    "Where something pinned to her dress sits: the spot, and the three ways to go from it: to her right, up, and out."
    c = hang([x], [z], off, CHEST)[0]; n = unit(np.array([math.copysign(.35, x), .93, .12])); u = unit(np.cross(n, (0, 0, 1.))); return c, u * (1 if u[0] > 0 else -1), unit(np.cross(u, n)) * (1 if np.cross(u, n)[2] > 0 else -1), n


def light(m, k, c, d, size, tint):
    "A small light that is always on her, size across. All the lights of one piece have one color, that of her household."
    spark(m, k, c, d, size); m.extra['tint'] = tint
WHITE, RED, BLUE, GREEN = (1., 1., .93), (1., .12, .10), (.30, .55, 1.), (.62, 1., .42)


@worn(CHEST)
def mark_eira(m):
    "A pincushion the size of a walnut, sewn on in quarters, with three gold pins standing in it and one needle run through, still threaded."
    c, u, v, n = pinned(-5.7, 104.6); c = c + n * .25; at = lambda a, r, h: c + (u * math.cos(a) + v * math.sin(a)) * r + n * h
    sheet(m, 'black', [[at(a, r * (1 - .07 * abs(math.cos(2 * a)) ** 6), h - .16 * abs(math.cos(2 * a)) ** 8 * (r > .3)) for a in np.linspace(0, 2 * math.pi, 41)] for r, h in ((1.62, 0), (1.86, .28), (1.82, .66), (1.5, 1.02), (.95, 1.24), (.4, 1.31), (.02, 1.26))])
    rod(m, 'fgold', [at(a, 1.72, .06) for a in np.linspace(0, 2 * math.pi, 33)[:-1]], .13, 6, closed=True)  # a gold cord round the foot of it, and four seams
    for k in range(4): rod(m, 'fgold', [at(k * math.pi / 2, r, h) for r, h in ((1.74, .2), (1.72, .62), (1.42, .93), (.92, 1.12), (.42, 1.2), (.06, 1.24))], .05, 4)
    for a, r, L, b in ((.7, .55, 1.5, 'fpearl'), (2.1, .8, 1.25, 'fgold'), (5.4, .7, 1.7, 'fjet')):
        p = at(a, r, 1.1); d = unit(n * 1.5 + u * math.cos(a) * .5 + v * (.5 + .4 * math.sin(a))); rod(m, 'fgold', [p, p + d * L], .045, 5); drop(m, b, p + d * (L + .16), .2, 10, 8)
    a, b = c - u * 2.7 + v * .9 + n * .75, c + u * 2.6 - v * .7 + n * .85; rod(m, 'fgold', [a, (a + b) / 2 + n * .08, b - unit(b - a) * .5, b], [.02, .1, .1, .07], 6)  # the needle goes in at one side and out at the other
    t = np.linspace(0, 1, 30); rod(m, 'fgold', hang(-5.7 + 2.4 - 1.3 * t + .7 * np.sin(t * 7), 103.9 - 5.6 * t, 1.55, CHEST), .045, 4)


@worn(CHEST)
def mark_maud(m):
    "A sprig out of the drying rack: five gray-green stems and a few seed heads, tied with twine, and a round of brown wax pressed over the knot."
    c, u, v, n = pinned(-5.6, 104.2); tie = c + n * .35
    for k, (s, L, w) in enumerate(((-.62, 6.2, 0), (-.3, 7.4, 1), (0, 8.1, 0), (.28, 7.1, 1), (.58, 5.8, 0))):
        x0, z0 = -5.6, 104.2; t = np.linspace(0, 1, 12); q = hang(x0 + s * 3.2 * t ** 1.4, z0 + min(L, 7.) * .62 * t, 1.55 + .1 * k, CHEST); rod(m, 'moss', q, [.13, .1, .05], 5)
        rod(m, 'moss', hang(x0 - s * 1.7 * t ** 1.2, z0 - (2.2 + .4 * w) * t, 1.55 + .08 * k, CHEST), [.13, .14, .1], 5)
        for i in range(3, 11, 2):  # small narrow leaves, in pairs, curled as they dried
            for e in (1, -1): p = q[i]; d = unit(u * e * .8 + v * .75 + n * .25); sheet(m, 'moss', [[p + d * a * 1.05 + unit(np.cross(d, n)) * b * .24 * math.sin(math.pi * min(a + .08, 1)) + n * (.16 * a * a + .05 * abs(b)) for b in (-1, 0, 1)] for a in np.linspace(0, 1, 6)])
        for e in range(5 if w else 0): drop(m, 'bone', q[-1] + v * .16 * e + u * .13 * (-1) ** e + n * .05, .17, 7, 5)
    for h in (-.24, 0, .24): rod(m, 'hide', [tie + v * h + u * .62 * math.cos(a) + n * .42 * math.sin(a) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], .11, 5, closed=True)
    R = np.stack([u, v, n], 1); turned(m, 'honey', [(.02, .30), (1.24, .30), (1.3, .46), (1.16, .62), (.98, .6), (.92, .52), (.02, .54)], 26, tie + n * .18 - v * .1, R)
    f = [tie + n * .74 - v * .1 + u * x * .5 + v * y * .5 for x, y in ((0, 1.1), (.42, .3), (.34, -.45), (0, -.75), (-.34, -.45), (-.42, .3))]; rod(m, 'bone', f, .05, 5, closed=True)  # a flame, pressed into it


@worn(NECK)
def mark_quintilla(m):
    "A ribbon worn high round the neck, dark red, closed at the back with a small flat bow, and one drop of jet hanging from a gold bar in front. The drop has a red light in it."
    A = np.linspace(0, 2 * math.pi, 49); W = 1.95; base = lambda a: 1.75 + .25 * math.cos(a)
    sheet(m, 'velvet', [[neck(a, base(a) + h * W, .34 + .10 * math.sin(h * math.pi) + .02 * math.sin(9 * a)) for a in A] for h in np.linspace(0, 1, 6)])
    for h in (.05, .95): rod(m, 'black', [neck(a, base(a) + h * W, .42) for a in A[:-1]], .07, 5, closed=True)  # a black edge, sewn on
    f = neck(0, base(0) + W * .5, .5); o = unit(-_BACKWARD); rod(m, 'fgold', [f + [-.85, 0, 0] + o * .02, f + o * .1, f + [.85, 0, 0] + o * .02], [.06, .13, .06], 7)
    ring(m, 'fgold', f - _UP * .28 + o * .12, .2, .045, (1, 0, 0), 14, 5); d = f - _UP * .5 + o * .16; rod(m, 'fjet', [d, d - _UP * .5 + o * .02, d - _UP * 1.15 + o * .05, d - _UP * 1.65 + o * .06], [.05, .2, .42, .04], 14); ring(m, 'fgold', d - _UP * .08, .1, .04, _UP, 10, 5)
    b = neck(math.pi, base(math.pi) + W * .5, .55); q = unit(_BACKWARD)
    for s in (1, -1):  # the bow, lying flat against her
        t = np.linspace(0, 1, 13); sheet(m, 'velvet', [[b + np.array([s * 1.5 * math.sin(k * math.pi), 0, 0]) + _UP * (.42 * math.sin(k * 2 * math.pi) + e * .30 * (.5 + .5 * math.sin(k * math.pi))) + q * (.1 + .22 * math.sin(k * math.pi)) for e in (-1, 0, 1)] for k in t])
        sheet(m, 'velvet', [[b + np.array([s * (.2 + .55 * k), 0, 0]) - _UP * 2.6 * k + q * (.12 + .1 * math.sin(k * 3) + .22 * k) + np.array([e * .3, 0, 0]) + _UP * (.25 * e * s * (k > .95)) for e in (-1, 0, 1)] for k in np.linspace(0, 1, 8)])
    drop(m, 'velvet', b + q * .24, .3, 10, 8)
    for c, d in ((f - _UP * 1.3 + o * .9, o), (b + q * 1.3, q)): light(m, 'warm', c, d, 9.5, RED); light(m, 'star', c + d * .1, d, 4., RED); light(m, 'warm', c, (1, 0, 0), 8., RED); light(m, 'warm', c, (-1, 0, 0), 8., RED)  # the drop, and the knot behind: like the end of something burning, and never brighter or darker


@worn(CHEST)
def mark_linn(m):
    "A cockle shell pinned at the shoulder, and from it a short net of gray cord, three meshes deep, with a pearl at every knot."
    c, u, v, n = pinned(-5.7, 105.); hinge = c - v * 1.1 + n * .3; F = 11
    row = []
    for r in np.linspace(.08, 1, 9): row.append([hinge + (u * math.sin(a) + v * math.cos(a)) * 2.5 * r * (1 - .10 * (a / 1.15) ** 2) + n * (.75 * math.sin(r * 1.9) * math.cos(a * .9) + .10 * r * math.cos((a / 1.15 + 1) * F * math.pi)) for a in np.linspace(-1.15, 1.15, F * 4 + 1)])
    sheet(m, 'fpearl', row); rod(m, 'fpearl', row[-1], .07, 5); rod(m, 'fpearl', [hinge - u * .55 + n * .1, hinge + n * .2, hinge + u * .55 + n * .1], [.1, .26, .1], 7)
    K = []  # the net: each row half a mesh to the side of the one above
    for i, (z, w) in enumerate(((104., 3), (102.3, 4), (100.6, 3), (98.9, 2))): K.append(hang([-5.7 + (j - (w - 1) / 2) * 1.55 for j in range(w)], [z - .18 * abs(j - (w - 1) / 2) for j in range(w)], 1.5, CHEST))
    for i in range(3):
        for p in K[i]:
            for q in K[i + 1]:
                if abs(p[0] - q[0]) < 1.0: rod(m, 'linen', [p, (p + q) / 2 + [0, .1, -.1], q], .055, 4)
    for p in K[0]: rod(m, 'linen', [hinge + n * .1, (hinge + p) / 2 + [0, .15, 0], p], .055, 4)
    for i, l in enumerate(K): [drop(m, 'fpearl', p + [0, .16, 0], .27 if i < 3 else .36, 9, 7) for p in l]
    light(m, 'cool', c + n * 1.2, n, 9., BLUE); light(m, 'star', c + n * 1.3, n, 3.4, BLUE); light(m, 'cool', np.array([0, -9.5, 2.]), (0, -1, 0), 9., BLUE)  # the shell has a light in it, and something behind her does


@worn(HEAD)
def linen_face(m):
    "A face of folded linen, kindly meant: two dark buttons, one a little larger, a mouth in one line of gold thread, a seam down the middle and a patch on the cheek."
    A = np.linspace(math.radians(8), math.radians(172), 27); Z = np.linspace(-8.4, 7.6, 19)
    def at(a, z):
        k = 1 - .30 * max(0, (-2.5 - z) / 6) ** 1.6 - .16 * max(0, (z - 3.5) / 4) ** 2; nose = 1.15 * math.exp(-((a - math.pi / 2) / .17) ** 2 - ((z + .4) / 2.1) ** 2); brow = .35 * math.exp(-((z - 4.4) / 1.) ** 2); eye = -.5 * sum(math.exp(-((a - math.pi / 2 - s * .33) / .16) ** 2 - ((z - 2.6) / 1.1) ** 2) for s in (1, -1))
        r = 1 + .010 * math.sin(z * 5 + 3 * math.sin(a * 2)); return np.array([7.15 * k * r * math.cos(a), .9 + (10.9 + nose + brow + eye) * (.55 + .45 * k) * r * math.sin(a), z])
    out = lambda a, z: unit(np.array([math.cos(a) * 1.4, math.sin(a), .05])); sheet(m, 'gauze', [[at(a, z) for a in A] for z in Z])
    for s, R in ((1, 1.12), (-1, 1.3)):
        a = math.pi / 2 + s * .345; c, n = at(a, 2.5), out(a, 2.5); u = unit(np.cross(n, (0, 0, 1.))); v = np.cross(u, n); turned(m, 'fjet', [(R * .8, .02), (R, .12), (R * .98, .34), (R * .72, .42), (R * .62, .30), (.02, .28)], 20, c + n * .12, np.stack([u, v, n], 1))
        for d in (1, -1): rod(m, 'fgold', [c + n * .46 + (u * d + v) * .34, c + n * .5, c + n * .46 - (u * d + v) * .34], .055, 4)  # sewn on with a cross
    p = [at(math.pi / 2 + x, -4.3 - .55 * math.cos(x * 5.2)) + out(math.pi / 2 + x, 0) * .1 for x in np.linspace(-.30, .30, 19)]; rod(m, 'fgold', p, .085, 5)
    for i in range(1, 18, 2): rod(m, 'fgold', [p[i] + [0, .05, .38], p[i] + [0, .05, -.38]], .05, 4)
    rod(m, 'fgold', [at(math.pi / 2 + .012 * math.sin(z * 4), z) + [0, .07, 0] for z in np.linspace(3.6, 7.4, 14)], .05, 4); q = [at(math.pi / 2 + .62 + .11 * math.cos(t), -1.7 + 1.05 * math.sin(t)) + out(math.pi / 2 + .62, 0) * .1 for t in np.linspace(0, 6.283, 13)[:-1]]
    sheet(m, 'black', [[(np.mean(q, 0) * (1 - k) + w * k) + out(math.pi / 2 + .62, 0) * .06 for w in q + q[:1]] for k in (.02, 1)])
    for i in range(12): rod(m, 'fgold', [q[i] * 1.0 + out(2.2, 0) * .05, q[i] + (q[i] - np.mean(q, 0)) * .34], .045, 4)


@worn(NECK)
def linen_neck(m):
    "What shows between her robe and her face: the same linen, wound round five times, the end held with two gold stitches."
    A = np.linspace(0, 2 * math.pi, 41)
    for k in range(5):
        z, t = -3.3 + 1.66 * k, .32 * (-1) ** k; sheet(m, 'gauze', [[neck(a, z + h * 2.25 + t * math.sin(a + .7 * k), .30 + .10 * (k % 2) + .13 * math.sin(h * math.pi) + .03 * math.sin(7 * a + 2 * k)) for a in A] for h in np.linspace(0, 1, 5)])
    for h in (0, .55): rod(m, 'fgold', [neck(.62 + d, 2.0 + h + e, .62) for d, e in ((-.09, -.12), (0, .0), (.09, .12))], .05, 4)


@worn(HEAD)
def buttons(m):
    "What her two buttons do in the dark: hold what light there is, like a cat's. And one stitch at the back of her head that does the same."
    for s, R in ((1, 5.2), (-1, 6.)): a = math.pi / 2 + s * .345; n = unit(np.array([math.cos(a) * 1.4, math.sin(a), .05])); c = np.array([6.9 * math.cos(a), .9 + 11.1 * math.sin(a), 2.5]) + n * .9; light(m, 'star', c, n, R, WHITE); light(m, 'warm', c + n * .1, n, R * .4, WHITE)
    light(m, 'star', (0, -11.2, 1.5), (0, -1, 0), 5., WHITE)
    for s in (1, -1): light(m, 'star', (s * .4, 12.2, 2.5), (s, 0, 0), 8., WHITE); light(m, 'star', (s * .4, -11.4, 1.5), (s, 0, 0), 7., WHITE)  # and from the side


@worn(HEAD)
def taper(m):
    "A thin iron band, a cup on it, and one candle standing in that, lit. She has never dropped it."
    circ = lambda a, r=0., z=0.: np.array([(8.0 + r) * math.cos(a), 1.2 + (10.1 + r) * math.sin(a), 7.3 + z + .45 * math.sin(a)])
    rod(m, 'firon', [circ(a) for a in np.linspace(0, 2 * math.pi, 49)[:-1]], .16, 5, closed=True); rod(m, 'firon', [circ(a, .1, .5) for a in np.linspace(1.4, 2.9, 14)], .1, 4)
    c = circ(2.15, .9, .4); turned(m, 'firon', [(.3, -.6), (.9, -.2), (1.5, .5), (1.62, 1.1), (1.4, 1.0), (.9, .5)], 14, c); turned(m, 'fwax', [(.85, .4), (.88, 5.2), (.8, 5.7), (.5, 5.5), (.02, 5.4)], 12, c)
    for a in (.5, 2.6, 4.4): drop(m, 'fwax', c + np.array([.86 * math.cos(a), .86 * math.sin(a), 4.2 - a * .5]), .2, 6, 5)
    p = c + np.array([0, 0, 6.6]); t = [(0, 1, 0), (1, 0, 0)]
    for q in (0, math.pi / 2):
        x, y = 1.5 * math.cos(q + .4), 1.5 * math.sin(q + .4); m.quad('ghostflame', [(p[0] - x, p[1] - y, p[2] - .8), (p[0] + x, p[1] + y, p[2] - .8), (p[0] + x, p[1] + y, p[2] + 4.4), (p[0] - x, p[1] - y, p[2] + 4.4)], two=True)
        x, y = 6. * math.cos(q), 6. * math.sin(q); m.quad('ghostglow', [(p[0] - x, p[1] - y, p[2] - 4.6), (p[0] + x, p[1] + y, p[2] - 4.6), (p[0] + x, p[1] + y, p[2] + 7.4), (p[0] - x, p[1] - y, p[2] + 7.4)], two=True)
    m.extra['tint'] = GREEN


@prop('effect')
def srvprint(m):
    "Two bare footprints, wet, a step apart, with a very little light in them. +y is the way she was going."
    for s, y in ((-1, -13), (1, 13)):
        for (u, v, w, h) in ((0, 0, 9, 20), (0, 11, 8, 5)): card(m, 'motes', (s * 5 + u, y + v, .6), w, h, flat=True); card(m, 'cool', (s * 5 + u, y + v, .5), w * 1.5, h * 1.3, flat=True)
    m.extra['tint'] = BLUE


@prop('effect')
def srvember(m):
    "Where a fire has stood for a while: one ember, and the warmth round it."
    card(m, 'ember', (0, 0, .5), 44, 44, flat=True); card(m, 'warm', (2, 1, .7), 12, 12, flat=True); card(m, 'ember', (-9, 6, .6), 9, 9, flat=True)
