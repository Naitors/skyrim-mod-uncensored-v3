"""Every small model in the barrow. Each function returns a Mesh; origin and front are noted.

Convention: front faces +y, wall-mounted things have their back at y=0, floor things stand on z=0.
Units: 1 unit = 1.428 cm. A grown Nord is about 128 units tall.
"""
import math, sys, os
import numpy as np
import meshlib as M
from meshlib import Mesh, rotx, roty, rotz

R = {}
def prop(kind='static', hav='stone', mass=5, floor=None, **extra):
    def d(f):
        def g():
            m = Mesh('TM_' + f.__name__); m.kind = kind; m.hav = hav; m.mass = mass; m.extra = dict(extra); f(m); m.floor = floor; return m
        g.src = getattr(f, 'src', f.__code__.co_filename); R[f.__name__] = g; return g
    return d


def drips(m, z, r, n=7, seed=0, mat='wax'):
    g = np.random.default_rng(seed)
    for i in range(n):
        a = i / n * 6.283 + g.uniform(-.3, .3); L = g.uniform(3, 9); rr = g.uniform(.5, .9)
        m.tube(mat, [(math.cos(a) * r, math.sin(a) * r, z), (math.cos(a) * (r + .3), math.sin(a) * (r + .3), z - L * .5), (math.cos(a) * (r + .2), math.sin(a) * (r + .2), z - L)], [rr * .7, rr * 1.1, rr * 1.2] if M.TOL else [rr * .6, rr, rr * 1.1], 3 if M.TOL else 6)


def candle(m, z, r=4.6, h=13, seed=0, c=(0, 0)):
    c = np.array([c[0], c[1], 0.])
    t = Mesh(); t.lathe('wax', [(r * 1.5, 0), (r * 1.1, 1.6), (r, 3), (r * .98, h - 1), (r * .85, h), (0, h - 1)] if M.TOL else [(r * 1.5, 0), (r * 1.35, .8), (r * 1.05, 1.6), (r, 3), (r * .98, h - 1), (r * .85, h), (r * .5, h - .8), (.01, h - 1)], 12 if M.TOL else 14, caps=not M.TOL); drips(t, h - .4, r * .96, 6 if M.TOL else 7, seed)
    t.tube('iron', [(0, 0, h - 1.2), (.15, 0, h + .7), (.6, 0, h + 1.8)], .28, 3 if M.TOL else 5); m.add(t, c + [0, 0, z], collide=False)


@prop(floor=0)
def candlestand(m):
    "Stone baluster; the candle itself is a separate piece that sits at z=72.8, wick at 88."
    m.box('trim', (0, 0, 3), (30, 30, 6), 1.5); m.lathe('trim', [(13, 6), (13, 9), (9, 13), (6.5, 20), (6, 40), (7.6, 43), (7.6, 46), (6, 49), (6.2, 60), (9, 66), (14.5, 70), (15.5, 71.5), (15.5, 74), (13.5, 74), (12.5, 72.8), (.01, 72.8)], 20)
    m.col = [('box', np.array([0, 0, 3.]), np.array([15, 15, 3.]), np.eye(3)), ('box', np.array([0, 0, 38.]), np.array([8, 8, 34.]), np.eye(3)), ('box', np.array([0, 0, 73.]), np.array([12, 12, 3.]), np.eye(3))]


@prop(floor=0)
def candlestand_tall(m):
    "Taller chamber stand; candle sits at 83.6, wick at 98.8."
    m.box('trim', (0, 0, 4), (38, 38, 8), 2); m.box('carve', (0, 0, 14), (26, 26, 12), 1.5, uvo=(0, 0, 22)); m.lathe('trim', [(11, 20), (8, 26), (7, 50), (8.5, 53), (8.5, 57), (7, 60), (7.4, 70), (11, 77), (17, 81), (18, 82.5), (18, 85), (15.5, 85), (14.5, 83.6), (.01, 83.6)], 20)
    m.col = [('box', np.array([0, 0, 10.]), np.array([18, 18, 10.]), np.eye(3)), ('box', np.array([0, 0, 50.]), np.array([9, 9, 32.]), np.eye(3)), ('box', np.array([0, 0, 84.]), np.array([14, 14, 3.]), np.eye(3))]


@prop(floor=0, hav='cloth')
def candlehead(m):
    "The fat tallow candle that is touched: pinched out when lit, lit when dark. Generous hull so pointing at it is easy."
    candle(m, 0, r=5, h=13, seed=1); m.hull([(9 * math.cos(a), 9 * math.sin(a), z) for a in np.arange(8) * .785 for z in (0, 22)])


@prop('effect', sway=4.6)
def flame(m):
    "Candle flame; origin at the wick tip."
    for a in (0, 60, 120):
        c, s = math.cos(math.radians(a)) * 4.6, math.sin(math.radians(a)) * 4.6
        m.quad('flame', [(-c, -s, -1.6), (c, s, -1.6), (c, s, 12.5), (-c, -s, 12.5)], two=True)


@prop('effect', sway=5.3)
def flame_small(m):
    for a in (0, 60, 120):
        c, s = math.cos(math.radians(a)) * 2.2, math.sin(math.radians(a)) * 2.2
        m.quad('flame', [(-c, -s, -1), (c, s, -1), (c, s, 7.6), (-c, -s, 7.6)], two=True)


@prop('clutter', 'wood', 1, prn='SHIELD', nodes={'AttachLight': (0, 0, 14)}, sway=4.1, fxat=(0, 0, 8.4))
def wardencandle(m):
    "The Warden's Candle, held in the left hand. Grip at the origin, burning end up +z."
    m.lathe('iron', [(1.5, -9), (1.9, -8), (1.5, -7), (1.35, -2), (1.6, 0), (1.35, 1), (4.8, 1.6), (5.6, 2.6), (5.3, 2.9), (4.6, 2.1), (.01, 2.0)], 14); m.tube('iron', [(4.8, 0, 2.4), (7.6, 0, 1.2), (8, 0, -2.5), (5.8, 0, -4.6), (1.6, 0, -4.2)], .5, 7)
    m.lathe('wax', [(3.3, 2.1), (2.6, 2.8), (2.35, 7.2), (2, 7.7), (.01, 7.3)], 12); drips(m, 7.3, 2.3, 5, 4); m.tube('iron', [(0, 0, 7), (.1, 0, 8.8)], .2, 5)
    for a in (0, 60, 120):
        c, s = math.cos(math.radians(a)) * 2, math.sin(math.radians(a)) * 2
        m.quad('flame', [(-c, -s, 7.8), (c, s, 7.8), (c, s, 15.4), (-c, -s, 15.4)], two=True)
    m.hull([(x, y, z) for x in (-3, 3) for y in (-3, 3) for z in (-9, 8)])


# ---------------------------------------------------------------- the lord's end
@prop(floor=0)
def slab(m):
    "Sliding front of the upright sarcophagus: 176 wide, 284 tall. Origin bottom centre, front +y."
    m.box('trim', (0, 0, 142), (184, 14, 284), 3); m.box('carve', (0, 7.5, 262), (172, 3, 26), 1); m.box('carve', (0, 7.5, 12), (164, 3, 18), 1, uvo=(0, 0, 25))
    # a carved sleeping king in low relief, arms crossed over a sword
    def f(p):
        q = p - np.array([0, 7, 0]); x, y, z = q[..., 0], q[..., 1] * 1.15, q[..., 2]; ax = np.abs(x)
        head = np.sqrt((x / 13) ** 2 + (y / 13) ** 2 + ((z - 196) / 17) ** 2) - 1; crown = np.maximum(np.abs(z - 211) - 4, np.sqrt(x ** 2 + y ** 2) - 15 - .8 * np.cos(np.arctan2(y, x) * 9)) / 10
        body = np.maximum(np.sqrt((x / (30 - np.clip((150 - z) * .11, 0, 14))) ** 2 + (y / 13) ** 2) - 1, (np.abs(z - 98) - 74) / 20)
        sh = np.sqrt((x / 38) ** 2 + (y / 13) ** 2 + ((z - 164) / 15) ** 2) - 1
        t = np.clip((ax - 4) / 30, 0, 1); arm = np.sqrt((z - (128 + t * 26)) ** 2 + (y - 15) ** 2) / 7 - 1; arm = np.maximum(arm, (ax - 34) / 8)
        sw = np.maximum(np.maximum(ax - 4.2, np.abs(y - 15) - 5), np.abs(z - 80) - 62) / 6; gd = np.maximum(np.maximum(ax - 17, np.abs(y - 15) - 6), np.abs(z - 143) - 3) / 6
        beard = np.maximum(np.sqrt((x / (11 - np.clip((184 - z) * .25, 0, 9))) ** 2 + ((y - 6) / 11) ** 2) - 1, (np.abs(z - 172) - 15) / 8)
        d = np.minimum.reduce([head, crown, body, sh, arm, sw, gd, beard]); return np.maximum(d, -(q[..., 1]) / 10)
    m.sdf('trim', f, (-46, 6, 18), (46, 32, 222), 2.6)
    for x in (-66, 66): m.box('trim', (x, 8, 134), (10, 6, 216), 2)
    m.box('trim', (0, 8, 240), (142, 6, 8), 2); m.col = [('box', np.array([0, 0, 142.]), np.array([92, 8, 142.]), np.eye(3))]
    m.kind = 'animated'; m.hav = 'heavystone'


@prop(floor=0)
def surround(m):
    "Heavy frame around the lord's alcove (192 wide, 288 high opening). Origin floor centre on the wall face, front +y."
    for x in (-116, 116):
        m.box('trim', (x, 10, 12), (48, 28, 24), 3); m.box('blocks', (x, 7, 150), (36, 18, 252), 3); m.box('carve', (x, 16.5, 150), (20, 3, 236), 1); m.box('trim', (x, 10, 284), (50, 28, 20), 3)
        m.col += [('box', np.array([x, 9, 148.]), np.array([22, 12, 148.]), np.eye(3))]
    m.box('trim', (0, 9, 304), (290, 26, 22), 3); m.box('carve', (0, 8, 332), (262, 20, 34), 2, uvo=(0, 0, 22)); m.box('trim', (0, 10, 355), (296, 28, 14), 3)
    for i, (w, z) in enumerate(((220, 368), (150, 380), (84, 391))): m.box('trim', (0, 8, z), (w, 22, 12), 2)
    m.col.append(('box', np.array([0, 9, 340.]), np.array([146, 13, 50.]), np.eye(3)))


@prop(floor=0)
def statue(m):
    "The promised statue: an enormous plinth and a very small jarl."
    m.box('trim', (0, 0, 6), (92, 92, 12), 3); m.box('blocks', (0, 0, 42), (74, 74, 60), 3); m.box('carve', (0, 0, 80), (80, 80, 16), 2, uvo=(0, 0, 24)); m.box('trim', (0, 0, 92), (92, 92, 10), 3)
    m.box('trim', (0, 0, 99), (16, 16, 5), 1)
    def f(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2] - 101; a = np.abs(x)
        head = np.sqrt(x ** 2 + y ** 2 + (z - 23) ** 2) - 3.4; body = np.maximum(np.sqrt(x ** 2 + (y * 1.3) ** 2) - (5.4 - .09 * z), np.abs(z - 9.5) - 9.5); arm = np.sqrt((x - 6.2 - (z - 13) * -.12) ** 2 + (y - (17 - z) * .2) ** 2) - 1.6; arm = np.maximum(arm, np.abs(z - 13) - 5.5)
        armu = np.maximum(np.sqrt((x + 6 + (z - 17) * .25) ** 2 + y ** 2) - 1.6, np.abs(z - 21) - 6); nose = np.sqrt(x ** 2 + (y - 3.6) ** 2 + (z - 22.6) ** 2) - 1.3; crown = np.maximum(np.sqrt(x ** 2 + y ** 2) - 3.9, np.abs(z - 25.8) - 1.3)
        return np.minimum.reduce([head, body, arm, armu, nose, crown])
    m.sdf('trim', f, (-10, -8, 100), (10, 8, 131), .8)
    m.col = [('box', np.array([0, 0, 49.]), np.array([40, 40, 49.]), np.eye(3)), ('box', np.array([0, 0, 6.]), np.array([46, 46, 6.]), np.eye(3))]


@prop(floor=0)
def goldpile(m):
    "Grave-goods: a heap of dull coin, urns and a tipped goblet."
    g = np.random.default_rng(3)
    def f(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; r = np.sqrt((x / 34) ** 2 + (y / 24) ** 2); return z - 15 * np.clip(1 - r, 0, 1) ** .8 - .6 * np.sin(x * .9) * np.sin(y * 1.1 + x * .3)
    m.sdf('gold', lambda p: np.maximum.reduce([f(p), -p[..., 2] - 1, (np.sqrt((p[..., 0] / 34) ** 2 + (p[..., 1] / 24) ** 2) - 1) * 24]), (-36, -26, -2), (36, 26, 18), 1.7)
    for _ in range(90):
        a, r = g.uniform(0, 6.28), math.sqrt(g.uniform(0, 1.25)); x, y = 34 * r * math.cos(a), 24 * r * math.sin(a); z = max(0, 15 * max(0, 1 - r) ** .8) + .5
        t = Mesh(); t.lathe('gold', [(1.7, -.2), (1.8, 0), (1.7, .2)], 8); m.add(t, (x, y, z), R=rotz(g.uniform(0, 360)) @ rotx(g.uniform(-28, 28)))
    m.add(urn_a(), (-24, 12, 0), 20, .8, collide=False); t = goblet(); m.add(t, (14, 13, 6), R=rotz(40) @ rotx(74), collide=False)
    m.col = [('box', np.array([0, 0, 5.]), np.array([26, 18, 5.]), np.eye(3))]


# ---------------------------------------------------------------- stone fittings
@prop(floor=0)
def pillar(m):
    "Gallery pillar, 384 tall, 72 across the base."
    m.box('trim', (0, 0, 9), (76, 76, 18), 3); m.box('trim', (0, 0, 24), (66, 66, 12), 3); m.lathe('blocks', [(27, 30), (26, 60), (25, 200), (26, 316)], 8, R=rotz(22.5), caps=False); m.box('carve', (0, 0, 332), (62, 62, 32), 2, uvo=(0, 0, 21)); m.box('trim', (0, 0, 356), (76, 76, 16), 3); m.box('trim', (0, 0, 374), (92, 92, 20), 3)
    m.lathe('trim', [(29, 176), (30, 180), (30, 190), (29, 194)], 8, R=rotz(22.5), caps=False); m.col = [('box', np.array([0, 0, 192.]), np.array([28, 28, 192.]), np.eye(3)), ('box', np.array([0, 0, 15.]), np.array([38, 38, 15.]), np.eye(3))]


@prop(floor=0)
def pillar_great(m):
    "Chamber pillar, 608 tall, 104 across the base."
    m.box('trim', (0, 0, 14), (112, 112, 28), 4); m.box('trim', (0, 0, 38), (96, 96, 20), 4); m.lathe('blocks', [(42, 48), (40, 120), (38, 360), (40, 500)], 8, R=rotz(22.5), caps=False); m.box('carve', (0, 0, 524), (94, 94, 48), 3, uvo=(0, 0, 0)); m.box('trim', (0, 0, 560), (116, 116, 24), 4); m.box('trim', (0, 0, 590), (140, 140, 36), 4)
    for z in (150, 330): m.lathe('trim', [(43, z), (45, z + 5), (45, z + 19), (43, z + 24)], 8, R=rotz(22.5), caps=False)
    m.col = [('box', np.array([0, 0, 304.]), np.array([41, 41, 304.]), np.eye(3)), ('box', np.array([0, 0, 24.]), np.array([56, 56, 24.]), np.eye(3))]


def nicheframe(m, w, h):
    for x in (-w / 2 - 10, w / 2 + 10): m.box('trim', (x, 5, h / 2), (20, 14, h), 2); m.box('trim', (x, 6, 8), (26, 18, 16), 2); m.col.append(('box', np.array([x, 5, h / 2]), np.array([10, 7, h / 2]), np.eye(3)))
    m.box('trim', (0, 6, h + 12), (w + 52, 18, 24), 3); m.box('carve', (0, 4, h + 38), (w + 28, 12, 28), 2, uvo=(0, 0, 26)); m.box('trim', (0, 6, h + 56), (w + 46, 16, 8), 2)
    m.col.append(('box', np.array([0, 5, h + 30.]), np.array([w / 2 + 24, 8, 30.]), np.eye(3)))


@prop(floor=0)
def nicheframe_g(m): "Frame for the 128 x 224 niches."; nicheframe(m, 128, 224)


@prop(floor=0)
def nicheframe_t(m): "The Thane's smaller alcove, 96 x 208."; nicheframe(m, 96, 208)


def frame(m, w, h, d=8, t=22):
    for x in (-w / 2 - t / 2, w / 2 + t / 2): m.box('trim', (x, d / 2, h / 2), (t, d + 2, h), 2)
    m.box('trim', (0, d / 2 + 1, h + t / 2), (w + 2 * t + 10, d + 6, t), 2)


for _w, _h in ((192, 224), (192, 240), (224, 256), (256, 288), (128, 208), (96, 192), (96, 176), (280, 490)):
    def _f(m, w=_w, h=_h): "Door surround, wall face at y=0."; frame(m, w, h)
    _f.__name__ = f'frame_{_w}_{_h}'; prop(floor=0)(_f)


@prop(floor=0)
def plaque(m):
    "Small worn name stone, 34 x 18, back at y=0, centre at the origin."
    m.box('trim', (0, 1.5, 0), (36, 3, 20), 1); m.box('tablet', (0, 2.6, 0), (30, 2, 14), .5, uvo=(20, 0, 20))


def picture(m, mat, w, h, y, c=(0, 0, 0), R=None):
    q = np.array([(w / 2, y, -h / 2), (-w / 2, y, -h / 2), (-w / 2, y, h / 2), (w / 2, y, h / 2)], float); R = np.eye(3) if R is None else R
    m.quad(mat, q @ R.T + c, uv=((0, 1), (1, 1), (1, 0), (0, 0)))


@prop()
def nameplate(m):
    "Freshly cut name stone for the last niche."
    m.box('trim', (0, 1.5, 0), (52, 3, 28), 1); picture(m, 'nameplate', 48, 24, 3.05)


@prop()
def sign(m):
    "The carved sign on the porch, 104 x 52."
    m.box('trim', (0, 2.5, 0), (112, 5, 60), 1.5); picture(m, 'sign', 104, 52, 5.05); m.col = [('box', np.array([0, 2.5, 0.]), np.array([56, 2.5, 30.]), np.eye(3))]


@prop(floor=0)
def tablet(m):
    "The complaints: a fresh stone tablet that leans on whatever is behind it. Bottom edge at the origin."
    A = rotx(12); m.box('trim', A @ np.array([0, 0, 30.]), (44, 6, 60), 1.5, R=A); picture(m, 'tablet', 38, 54, 3.06, A @ np.array([0, 0, 30.]), A)
    m.col = [('box', A @ np.array([0, 0, 30.]), np.array([22, 3, 30.]), A)]


@prop(floor=0)
def socket(m):
    "Trap socket: a waist-high stone with a square recess. Seat at z=58."
    m.box('trim', (0, 0, 5), (44, 44, 10), 2); m.box('blocks', (0, 0, 30), (32, 32, 42), 2); m.box('trim', (0, 0, 53), (40, 40, 6), 1.5)
    for x, y, a, b in ((0, 17, 40, 6), (0, -17, 40, 6), (17, 0, 6, 28), (-17, 0, 6, 28)): m.box('trim', (x, y, 60), (a, b, 9), 1)
    m.box('iron', (0, 0, 57), (24, 24, 2), .4); m.lathe('iron', [(3.4, 58), (3.4, 58.6), (.01, 58.6)], 8); m.col = [('box', np.array([0, 0, 28.]), np.array([20, 20, 28.]), np.eye(3))]


@prop(floor=0)
def pedestal(m):
    "Offering pedestal, top at z=74."
    m.lathe('trim', [(26, 0), (26, 6), (20, 10), (14, 18), (12.5, 40), (14, 56), (21, 64), (25, 67), (25, 74), (.01, 74)], 20); m.lathe('gold', [(18, 74.02), (18.6, 74.5), (18, 74.9), (17.4, 74.5), (18, 74.02)], 24, caps=False)
    m.col = [('box', np.array([0, 0, 37.]), np.array([14, 14, 37.]), np.eye(3)), ('box', np.array([0, 0, 70.]), np.array([20, 20, 4.]), np.eye(3))]


@prop(floor=0)
def ledge(m):
    "Offering ledge on two corbels, top at z=70, back at y=0."
    m.box('trim', (0, 13, 67), (56, 26, 6), 1.5)
    for x in (-18, 18): m.box('trim', (x, 8, 58), (10, 16, 12), 2); m.box('trim', (x, 4, 47), (8, 8, 12), 1.5)
    m.col = [('box', np.array([0, 13, 66.]), np.array([28, 13, 4.]), np.eye(3))]


@prop(floor=0)
def bench(m):
    "Stone bench, seat at z=34, 128 long, back at y=0."
    m.box('slab', (0, 17, 31), (128, 34, 7), 1.5)
    for x in (-46, 46): m.box('blocks', (x, 16, 14), (18, 26, 28), 2)
    m.col = [('box', np.array([0, 17, 17.]), np.array([64, 17, 17.]), np.eye(3))]


@prop(floor=0)
def doorleaf(m):
    "Half of a great door, 143 wide, 492 tall, 18 thick, origin bottom centre: two metres by seven. Slides sideways."
    m.box('trim', (0, 0, 246), (143, 18, 492), 3)
    for s in (1, -1):
        for z, h in ((66, 100), (300, 112), (424, 104)): m.box('blocks', (0, s * 8.5, z), (112, 4, h), 2)
        for z in (128, 232): m.box('carve', (0, s * 9, z), (128, 4, 18), 1, uvo=(0, 0, 21))
        m.box('trim', (0, s * 9, 180), (112, 5, 74), 3); m.lathe('carve', [(30, 0), (30, 3), (24, 4.5), (20, 3), (.01, 4)], 20, c=(0, s * 11, 180), R=rotx(-90 * s))
        for z in (18, 362, 478): m.box('iron', (0, s * 9.4, z), (140, 3, 11), .8)
        for x in (-60, -36, -12, 12, 36, 60):
            for z in (18, 362, 478): m.lathe('iron', [(2.6, 0), (2.1, 1.6), (.01, 2.3)], 6, c=(x, s * 10.9, z), R=rotx(-90 * s))
    m.kind = 'animated'; m.hav = 'heavystone'  # no collision here on purpose: a separate hidden blocker is switched instead


# ---------------------------------------------------------------- the little thane
@prop(floor=0)
def thaneplinth(m):
    "Where his head goes. Top at z=76."
    m.box('trim', (0, 0, 4), (36, 36, 8), 2); m.box('blocks', (0, 0, 36), (24, 24, 58), 2); m.box('carve', (0, 0, 60), (27, 27, 10), 1, uvo=(0, 0, 0)); m.box('trim', (0, 0, 70), (34, 34, 12), 2)
    m.lathe('trim', [(8, 76), (8, 77), (6.4, 77), (6, 76.3), (.01, 76.3)], 14); m.col = [('box', np.array([0, 0, 38.]), np.array([16, 16, 38.]), np.eye(3))]


def skull_f(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; a = np.abs(x)
    cran = np.sqrt((x / 5.0) ** 2 + ((y + 1.2) / 6.2) ** 2 + ((z - 8.6) / 5.2) ** 2) - 1; face = np.sqrt((x / 3.9) ** 2 + ((y - 3) / 3.6) ** 2 + ((z - 5.2) / 4.2) ** 2) - 1
    jaw = np.sqrt((x / 3.2) ** 2 + ((y - 3.3) / 2.8) ** 2 + ((z - 1.9) / 1.9) ** 2) - 1; brow = np.sqrt((x / 4.3) ** 2 + ((y - 3.8) / 2.1) ** 2 + ((z - 8.2) / 1.1) ** 2) - 1
    cheek = np.sqrt(((a - 3.3) / 1.2) ** 2 + ((y - 3.4) / 2.4) ** 2 + ((z - 4.9) / .9) ** 2) - 1
    d = np.minimum.reduce([cran * 4.8, face * 3.6, jaw * 2, brow * 1.2, cheek]); eye = (np.sqrt(((a - 1.95) / 1.45) ** 2 + ((y - 6) / 2.6) ** 2 + ((z - 6.5) / 1.35) ** 2) - 1) * 1.4
    nose = (np.sqrt((x / .75) ** 2 + ((y - 6.6) / 1.4) ** 2 + ((z - 4.6) / 1.1) ** 2) - 1); mouth = np.maximum(np.abs(z - 2.9) - .22, np.maximum(4.0 - y, a - 2.7)); teeth = np.maximum(np.maximum(np.abs(np.sin(x * 3.6)) * -.2 + .06, np.abs(z - 2.9) - 1.1), 5.7 - y)
    return np.maximum.reduce([d, -eye, -nose, -mouth, -teeth])


def crown(m, z, r, y0=0.):
    m.lathe('gold', [(r, z), (r + .25, z + .1), (r + .25, z + 1.5), (r, z + 1.6), (r - .25, z + 1.5), (r - .25, z + .1), (r, z)], 18, c=(0, y0, 0), caps=False)
    for i in range(7):
        a = i / 7 * 6.283; m.box('gold', (math.cos(a) * r, y0 + math.sin(a) * r, z + 2.2), (.5, 1.5, 2.2), .1, R=rotz(math.degrees(a)))


@prop('clutter', 'bone', 3, floor=0)
def skull(m):
    "The Little Thane's head, crown and all. Origin under the jaw, face +y. A little larger than life so it is easy to hold."
    m.sdf('bone', lambda p: skull_f(p / 1.15) * 1.15, (-7, -10, -1), (7, 10, 17), .62); crown(m, 12.6, 5.0, -1.4)
    m.hull([(x * 5.2, y - 1, z) for x in (-1, 1) for y in (-6.2, 6.5) for z in (0, 14)])


@prop(floor=0, hav='bone')
def bonepile(m):
    "The rest of the Little Thane, waiting."
    g = np.random.default_rng(11)
    def bone(L, r):
        t = Mesh(); t.tube('bone', [(0, 0, -L / 2), (0, 0, -L / 2 + r * 2), (0, 0, 0), (0, 0, L / 2 - r * 2), (0, 0, L / 2)], [r * 1.5, r, r * .8, r, r * 1.5], 7); return t
    for i in range(16): m.add(bone(g.uniform(14, 30), g.uniform(.9, 1.6)), (g.normal(0, 11), g.normal(0, 8), 2 + abs(g.normal(0, 3))), R=rotz(g.uniform(0, 360)) @ rotx(90 + g.uniform(-14, 14)))
    for i in range(7):
        a = np.linspace(-2.2, 2.2, 9); m.tube('bone', [(math.sin(t) * 7 + 3, i * 3.2 - 10, 7 + math.cos(t) * 5 - 2) for t in a], [.5] + [.8] * 7 + [.5], 6)
    m.box('iron', (-16, 6, 1.4), (3.4, 34, 1), .3, R=rotz(24)); m.box('iron', (-16, 6, 1.6), (10, 2, 1.4), .3, R=rotz(24))


@prop(floor=0)
def goat(m):
    "The goat. Stone, a hand high, on its own little block, worn smooth by patting."
    m.box('trim', (0, 0, 14), (30, 18, 28), 2)
    def f(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2] - 28; ay = np.abs(y)
        body = np.sqrt((x / 8) ** 2 + (y / 3.6) ** 2 + ((z - 9.5) / 4) ** 2) - 1; neck = np.sqrt(((x - 7 - (z - 13) * .3) / 2.2) ** 2 + (y / 2) ** 2 + ((z - 13.5) / 4.2) ** 2) - 1; head = np.sqrt(((x - 11) / 3.9) ** 2 + (y / 1.8) ** 2 + ((z - 17 + (x - 11) * .35) / 1.9) ** 2) - 1
        legs = np.minimum.reduce([np.maximum((np.sqrt((x - lx) ** 2 + (ay - 2) ** 2) - 1.15) / 1.5, (np.abs(z - 4) - 4) / 2) for lx in (-5.5, 5.5)]); horn = np.sqrt((np.sqrt((x - 6.4) ** 2 + (z - 18.4) ** 2) - 3.4) ** 2 + (ay - 1.1) ** 2) / .75 - 1; horn = np.maximum(horn, -(z - 18.6)); beard = np.sqrt(((x - 12.3) / .9) ** 2 + (y / .7) ** 2 + ((z - 13.6) / 2.2) ** 2) - 1
        tail = np.sqrt(((x + 8.4) / 1.8) ** 2 + (y / 1) ** 2 + ((z - 11.8) / 1.4) ** 2) - 1; return np.minimum.reduce([body, neck, head, legs, horn, beard, tail])
    m.sdf('trim', f, (-11, -5, 27.5), (16, 5, 52), .75); m.col = [('box', np.array([0, 0, 14.]), np.array([15, 9, 14.]), np.eye(3)), ('box', np.array([1, 0, 38.]), np.array([10, 4, 10.]), np.eye(3))]


# ---------------------------------------------------------------- clutter
@prop('clutter', 'stone', 10, floor=0)
def urn_a(m): m.lathe('rough', [(7, 0), (8, 1), (12, 10), (13.5, 18), (12, 27), (7.5, 33), (6.6, 36), (8.6, 39), (8.6, 40.5), (6.4, 40), (5.6, 34), (.01, 30)], 18, collide=True)


@prop('clutter', 'stone', 10, floor=0)
def urn_b(m):
    m.lathe('trim', [(6, 0), (9, 2), (11, 12), (10.4, 24), (8.4, 28), (8.8, 29)], 18, collide=True); m.lathe('trim', [(9.6, 29), (9.4, 31), (6, 34), (2.2, 35), (2.6, 38), (.01, 39.4)], 18)


@prop(floor=0)
def urns(m):
    "A solemn little group of funeral urns."
    m.add(urn_a(), (-15, 0, 0)); m.add(urn_b(), (12, 5, 0), 0, 1.1); m.add(urn_a(), (6, -18, 0), 0, .62)


@prop('clutter', 'metal', 2, floor=0)
def goblet(m): m.lathe('gold', [(4.4, 0), (4.6, .5), (1.6, 1.6), (.9, 4), (1.2, 6), (3.8, 8), (4.9, 11), (4.8, 15), (4.45, 15), (4.4, 11.2), (3.2, 8.8), (.01, 8.2)], 18, collide=True)


@prop('clutter', 'metal', 3, floor=0)
def baitcup(m):
    "The good cup. Two handles, much too shiny."
    m.lathe('gold', [(5.6, 0), (5.8, .7), (2.4, 2.2), (1.4, 5), (1.9, 7.6), (6, 10), (7.8, 14.5), (7.6, 20), (7.1, 20), (7.2, 14.8), (5.2, 11), (.01, 10.4)], 20, collide=True)
    for s in (-1, 1): m.tube('gold', [(s * 7.4, 0, 18.4), (s * 11, 0, 18.6), (s * 12, 0, 14.6), (s * 10, 0, 11.6), (s * 6.6, 0, 11.4)], .62, 7)
    for i in range(8): a = i / 8 * 6.283; m.lathe('iron', [(1, -.5), (1, .5), (.01, .9)], 6, c=(math.cos(a) * 7.6, math.sin(a) * 7.6, 16.6), R=rotz(math.degrees(a)) @ roty(90))


@prop('clutter', 'wood', 2, floor=0)
def soupbowl(m):
    "A bowl of something warm."
    m.lathe('wood', [(4.2, 0), (4.4, .8), (7.4, 3.6), (8.6, 7.4), (8, 7.6), (7, 4.6), (.01, 3.8)], 18, collide=True); m.lathe('bread', [(7.72, 6.2), (.01, 6.35)], 18, caps=False)
    for x, y in ((2, 1), (-3, 2), (.5, -3.4)): m.lathe('leaf', [(.9, 6.2), (.8, 6.8), (.01, 7)], 7, c=(x, y, 0))
    m.tube('wood', [(3, -3, 5.6), (8, -8, 9.6), (11.5, -11.5, 13)], [1.2, .5, .6], 7)


@prop(floor=0, hav='metal')
def kettle(m):
    "Iron soup pot on its hook, hung over the coals. Origin at the pot's base."
    m.lathe('iron', [(6, 0), (10, 2), (13, 8), (13.4, 13), (11.4, 19), (12.8, 21), (12.4, 21.6), (10.6, 19.4), (10.8, 17), (.01, 16.6)], 20); m.lathe('bread', [(10.9, 17.2), (.01, 17.4)], 20, caps=False)
    a = np.linspace(0, math.pi, 11); m.tube('iron', [(math.cos(t) * 12.6, 0, 20 + math.sin(t) * 13) for t in a], .7, 7); m.tube('iron', [(0, 0, 33), (0, 0, 62)], .6, 6); m.tube('wood', [(5, 2, 17), (9, 4, 25), (13, 6, 34)], [1.4, .7, .8], 7)
    m.col = [('box', np.array([0, 0, 10.]), np.array([11, 11, 10.]), np.eye(3))]


@prop('clutter', 'wood', 1, floor=0)
def bread(m): m.sdf('bread', lambda p: np.sqrt((p[..., 0] / 11) ** 2 + (p[..., 1] / 6) ** 2 + ((p[..., 2] - 2) / 5.4) ** 2) - 1 + .05 * np.cos(p[..., 0] * .9) * (p[..., 2] > 3), (-12, -7, -.4), (12, 7, 8.4), .9); m.hull([(x, y, z) for x in (-9, 9) for y in (-5, 5) for z in (0, 6)])


# ---------------------------------------------------------------- the nook
@prop(floor=0, hav='wood')
def shelf(m):
    "Trap-part shelf, 168 wide, boards at z=40 and z=88, back at y=0."
    for x in (-80, 0, 80): m.box('wood', (x, 14, 58), (6, 26, 116), 1)
    for z in (6, 38, 86, 118): m.box('wood', (0, 14, z), (168, 30, 4), .8)
    m.box('wood', (0, 1.2, 62), (164, 2, 114), 0); m.col = [('box', np.array([0, 14, z]), np.array([84, 15, 2.]), np.eye(3)) for z in (6., 38., 86., 118.)] + [('box', np.array([x, 14, 58.]), np.array([3, 13, 58.]), np.eye(3)) for x in (-80, 0, 80)] + [('box', np.array([0, 1.2, 62.]), np.array([82, 1, 58.]), np.eye(3))]


@prop(floor=0, hav='wood')
def bookshelf(m):
    "The Warden's own shelf, 112 wide, boards at z=52 and z=88, a few books that are never opened."
    for x in (-53, 53): m.box('wood', (x, 11, 58), (6, 20, 116), 1)
    for z in (8, 50, 86, 114): m.box('wood', (0, 11, z), (112, 22, 4), .8)
    m.box('wood', (0, 1.2, 60), (108, 2, 110), 0); g = np.random.default_rng(5); x = -47
    while x < 2:
        w = g.uniform(3, 6); h = g.uniform(18, 25); m.box(('cloth', 'fur', 'parch')[g.integers(3)], (x + w / 2, 11, 88 + h / 2), (w - .4, 14, h), .6); x += w
    x = 6
    while x < 47: w = g.uniform(3.5, 6.5); h = g.uniform(17, 24); m.box(('cloth', 'fur')[g.integers(2)], (x + w / 2, 11, 10 + h / 2), (w - .4, 14, h), .6); x += w
    m.add(urn_b(), (-34, 11, 10), 0, .7, collide=False)
    m.col = [('box', np.array([0, 11, z]), np.array([56, 11, 2.]), np.eye(3)) for z in (8., 50., 86., 114.)] + [('box', np.array([x, 11, 58.]), np.array([3, 10, 58.]), np.eye(3)) for x in (-53, 53)] + [('box', np.array([-22, 11, 99.]), np.array([25, 7, 11.]), np.eye(3))]


@prop(floor=0, hav='wood')
def lectern(m):
    "Reading stand. The reader stands at -y and looks towards +y. Desk centre at (0,0,72), sloped 28 degrees."
    m.box('trim', (0, 2, 3), (34, 30, 6), 1.5); m.box('wood', (0, 4, 34), (9, 9, 58), 1.2); A = rotx(28); m.box('wood', (0, 2, 70), (40, 30, 3), .8, R=A); c = np.array([0, 2, 70]) + A @ np.array([0, -15.5, 2.4]); m.box('wood', c, (40, 2, 4), .5, R=A)
    for x in (-6, 6): m.box('wood', (x, 6, 60), (3, 12, 12), .8)
    m.add(candle_on(5), (16, 12, 78), collide=False); m.col = [('box', np.array([0, 4, 34.]), np.array([6, 6, 34.]), np.eye(3)), ('box', np.array([0, 2, 70.]), np.array([20, 15, 1.6]), A)]


def candle_on(seed, h=9, r=2.6): t = Mesh(); candle(t, 0, r, h, seed); return t


@prop(floor=0)
def stubs(m):
    "Four burnt-down candle ends on a saucer of old wax."
    m.lathe('wax', [(11, 0), (10, .8), (.01, 1)], 18)
    for i, (x, y, h) in enumerate(((-4, 2, 7), (4, 3, 4.5), (0, -4, 9), (6, -4, 3))): m.add(candle_on(i + 9, h, 2.3), (x, y, .6), collide=False)


@prop(floor=0, hav='wood')
def chair(m):
    "Hrodgir's chair, worn to one person's shape. Faces +y, seat at z=34."
    for x in (-15, 15):
        m.box('wood', (x, 14, 16), (5, 5, 32), .8); m.box('wood', (x, -14, 40), (5, 5, 80), .8, R=rotx(5)); m.box('wood', (x, 0, 53), (5, 32, 3.4), .8); m.box('wood', (x, 13, 43), (4, 4, 22), .7)
    m.box('wood', (0, 0, 32), (36, 34, 4), 1); m.box('wood', (0, -17, 74), (34, 4, 8), .8, R=rotx(5)); m.box('wood', (0, -15.6, 60), (26, 3, 14), .8, R=rotx(5)); m.box('wood', (0, 14, 12), (28, 3, 3), .5)
    # a cushion with a dent in it
    m.sdf('cloth', lambda p: np.maximum((np.abs(p[..., 0] / 14.5) ** 4 + np.abs(p[..., 1] / 13.5) ** 4) ** .25 - 1, (np.abs(p[..., 2] - 36) - 3.2 + 2.2 * np.exp(-(p[..., 0] ** 2 + (p[..., 1] + 1) ** 2) / 70)) / 6), (-16, -15, 32), (16, 15, 41), 1.4)
    m.box('fur', (0, -16.5, 84), (32, 7, 3), 1.2, R=rotx(5)); m.box('fur', (0, -20.6, 66), (30, 2.4, 34), 1, R=rotx(5))
    m.col = [('box', np.array([0, 0, 18.]), np.array([18, 17, 18.]), np.eye(3)), ('box', np.array([0, -16, 60.]), np.array([17, 4, 24.]), rotx(5))] + [('box', np.array([x, 0, 45.]), np.array([3, 16, 10.]), np.eye(3)) for x in (-15, 15)]


@prop(floor=0, hav='wood')
def table(m):
    "Small table, 112 x 48, top at z=52."
    m.box('wood', (0, 0, 50), (112, 48, 4), 1); m.box('wood', (0, 0, 44), (98, 36, 8), .8)
    for x in (-48, 48):
        for y in (-17, 17): m.box('wood', (x, y, 22), (6, 6, 44), 1)
    m.col = [('box', np.array([0, 0, 49.]), np.array([56, 24, 3.]), np.eye(3))] + [('box', np.array([x, 0, 22.]), np.array([4, 20, 22.]), np.eye(3)) for x in (-48, 48)]


@prop(floor=0, hav='wood')
def dicetable(m):
    "The Brunns' table, 56 square, top at z=46."
    m.box('trim', (0, 0, 43), (56, 56, 6), 1.5); m.box('blocks', (0, 0, 20), (22, 22, 40), 2); m.box('trim', (0, 0, 3), (34, 34, 6), 1.5); m.col = [('box', np.array([0, 0, 43.]), np.array([28, 28, 3.]), np.eye(3)), ('box', np.array([0, 0, 20.]), np.array([12, 12, 20.]), np.eye(3))]


@prop(floor=0, hav='wood')
def stool(m):
    m.lathe('wood', [(13, 28), (14, 29), (14, 31), (13, 32), (.01, 32)], 16)
    for i in range(3): a = i * 2.094; m.tube('wood', [(math.cos(a) * 8, math.sin(a) * 8, 29), (math.cos(a) * 12, math.sin(a) * 12, 0)], 1.8, 7)
    m.col = [('box', np.array([0, 0, 16.]), np.array([11, 11, 16.]), np.eye(3))]


@prop(floor=0)
def dice(m):
    "Bone dice, mid-game."
    g = np.random.default_rng(2)
    for x, y in ((-3, 1), (2, 4), (4, -3)): m.box('bone', (x, y, 1.2), (2.4, 2.4, 2.4), .35, R=rotz(g.uniform(0, 90)))


@prop(floor=0)
def dicecup(m): m.lathe('wood', [(3, 0), (3.6, 7), (3.1, 7), (2.6, 1), (.01, .9)], 14)


@prop(floor=0)
def winnings(m):
    "One Brunn's pile. It only ever gets bigger."
    g = np.random.default_rng(8)
    for k, (x, y, n) in enumerate(((0, 0, 9), (4.2, 1, 6), (1.6, 4.2, 4), (-3.8, 2.6, 5))):
        for i in range(n): m.lathe('gold', [(1.7, 0), (1.8, .25), (1.7, .5)], 10, c=(x + g.uniform(-.2, .2), y + g.uniform(-.2, .2), i * .55))
    m.lathe('bone', [(1, 0), (1.3, 1), (.7, 2.4), (.01, 3)], 8, c=(-1, -4, 0))


@prop(hav='wood')
def hookboard(m):
    "Three hooks on a board, 84 wide, each with a tag: felt, wool, iron. Hooks at x=-28, 0, 28 and z=0; back at y=0."
    m.box('wood', (0, 1.5, 4), (88, 3, 20), .8)
    for i, x in enumerate((-28, 0, 28)):
        m.tube('iron', [(x, 2, 6), (x, 6, 5), (x, 9, 1), (x, 11.5, 2), (x, 11.8, 5)], .9, 7); m.tube('parch', [(x + 7, 3, 9), (x + 7, 3.6, 4)], .25, 4)
        m.box(('cloth', 'fur', 'iron')[i], (x + 7, 3.8, -.5), (8, .9, 9), .3)


@prop('clutter', 'metal', 2)
def lantern(m):
    "Small horn lantern; origin at the top of its ring so it hangs from a hook."
    m.tube('iron', [(math.sin(t) * 2.6, 0, -2.6 - math.cos(t) * -2.6) for t in np.linspace(0, 6.283, 13)][:-1], .4, 6, closed=True); m.lathe('iron', [(1, -5), (6.4, -9), (6.6, -10), (5.4, -10.4)], 6)
    m.lathe('iron', [(6, -25.6), (6.6, -25), (6.6, -23.8), (5.4, -23.4), (.01, -23.4)], 6)
    for i in range(6): a = math.radians(i * 60); m.tube('iron', [(math.cos(a) * 5.7, math.sin(a) * 5.7, -24), (math.cos(a) * 5.7, math.sin(a) * 5.7, -10)], .45, 5)
    m.lathe('wax', [(2.4, -23.3), (2.2, -18), (.01, -17.6)], 10); m.hull([(x, y, z) for x in (-5.5, 5.5) for y in (-5.5, 5.5) for z in (-25, -6)])


@prop(floor=None, hav='metal')
def bell(m):
    "Bronze bell under the ceiling, chain with a wooden grip. Origin at the ceiling bracket, grip centre at z=-128."
    m.box('wood', (0, 0, -4), (30, 8, 8), 1); a = np.linspace(0, 1, 9); m.lathe('gold', [(12.6, -38), (13, -37), (11, -33), (8.4, -26), (7.6, -18), (6.2, -13.5), (3, -11.5), (.01, -11)], 22); m.lathe('gold', [(11.8, -38), (10, -33), (7.4, -26), (6.6, -18), (.01, -14)], 22, caps=False); m.tube('iron', [(0, 0, -4), (0, 0, -12)], 1.4, 7); m.lathe('iron', [(.01, -41), (2.4, -39), (2.4, -37), (.8, -35), (.7, -16)], 10)
    z = -8; k = 0
    while z > -116:
        t = np.linspace(0, 6.283, 9)[:-1]; m.tube('iron', [((math.cos(u) * 1.5 if k % 2 else 0) + 16, 0 if k % 2 else math.cos(u) * 1.5, z - 3 + math.sin(u) * 3) for u in t], .5, 5, closed=True); z -= 4.4; k += 1
    m.tube('iron', [(0, 0, -6), (16, 0, -6), (16, 0, -9)], 1, 6); m.lathe('wood', [(1.6, -137), (2.8, -134), (2.4, -128), (2.8, -121), (1.6, -118)], 12, c=(16, 0, 0)); m.extra['grip'] = (16, 0, -128)


@prop(floor=0)
def hearth(m):
    "Nook hearth, 132 wide, 52 deep, back at y=0. Fire sits at (0,26,8)."
    m.box('slab', (0, 30, 3), (140, 60, 6), 1.5); m.box('rough', (0, 5, 62), (132, 10, 112), 0)
    for x in (-54, 54): m.box('blocks', (x, 25, 48), (24, 50, 84), 2)
    m.box('trim', (0, 27, 96), (142, 58, 14), 2); m.box('carve', (0, 27, 112), (124, 48, 18), 1.5, uvo=(0, 0, 20)); m.box('blocks', (0, 21, 172), (100, 42, 104), 2)
    m.tube('iron', [(-44, 26, 80), (44, 26, 80)], 1.4, 8); m.col = [('box', np.array([x, 25, 48.]), np.array([12, 25, 48.]), np.eye(3)) for x in (-54, 54)] + [('box', np.array([0, 24, 160.]), np.array([66, 26, 64.]), np.eye(3)), ('box', np.array([0, 4, 60.]), np.array([66, 5, 60.]), np.eye(3)), ('box', np.array([0, 30, 3.]), np.array([70, 30, 3.]), np.eye(3))]


def curtain(m, w, h):
    n = int(w / 3); x = np.linspace(-w / 2, w / 2, n + 1); y = 2.4 * np.sin(x * .42) + 1.1 * np.sin(x * .19 + 1); zs = np.linspace(4, h, 7); m.tube('wood', [(-w / 2 - 6, 0, h + 1), (w / 2 + 6, 0, h + 1)], 1.6, 8)
    for s in (0, 1):
        P, U = [], []
        for i in range(n):
            for j in range(6):
                k = (1.15 - .3 * zs[j] / h, 1.15 - .3 * zs[j + 1] / h); q = [(x[i], y[i] * k[0], zs[j]), (x[i + 1], y[i + 1] * k[0], zs[j]), (x[i + 1], y[i + 1] * k[1], zs[j + 1]), (x[i], y[i] * k[1], zs[j + 1])]; u = [(a / 60, -b / 60) for a, b in ((x[i], zs[j]), (x[i + 1], zs[j]), (x[i + 1], zs[j + 1]), (x[i], zs[j + 1]))]
                for t in ((0, 1, 2), (0, 2, 3)): t = t[::-1] if s else t; P.append([q[a] for a in t]); U.append([u[a] for a in t])
        m.tris('fur', P, UV=U)


@prop(floor=0, hav='cloth')
def curtain_96_188(m): "Hide curtain over the Nook door. No collision: walk through it."; curtain(m, 96, 186)


@prop(floor=0, hav='cloth')
def curtain_96_172(m): curtain(m, 96, 170)


@prop('static', 'cloth')
def rug(m):
    "Threadbare woven rug, 170 x 110, 1 unit thick."
    n = 14; g = np.random.default_rng(12); P = []; Z = .7 + g.random((n + 1, n + 1)) * .5; Z[0] = Z[-1] = .15; Z[:, 0] = Z[:, -1] = .15; xs, ys = np.linspace(-85, 85, n + 1), np.linspace(-55, 55, n + 1)
    for i in range(n):
        for j in range(n): q = [(xs[a], ys[b], Z[a, b]) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; P += [q[0], q[1], q[2], q[0], q[2], q[3]]
    P = np.array(P).reshape(-1, 3, 3); m.tris('cloth', P, UV=np.stack([P[:, :, 1] / 60, P[:, :, 0] / 60], -1))
    for s in (-1, 1):
        for y in np.linspace(-53, 53, 28): m.tube('parch', [(s * 84, y, .4), (s * 90, y + g.uniform(-1.5, 1.5), .3)], .45, 4)


@prop(floor=0, hav='wood')
def woodpile(m):
    "Split logs, stacked by someone tidy. 70 wide, back at y=0."
    g = np.random.default_rng(13)
    for r in range(5):
        for i in range(7 - r % 2): x = -30 + i * 10 + (r % 2) * 5; m.tube('wood', [(x + g.uniform(-.6, .6), 2 + g.uniform(0, 3), 5 + r * 8.6), (x + g.uniform(-.6, .6), 34 + g.uniform(-3, 3), 5 + r * 8.6)], 4.8 + g.uniform(-.6, .3), 7)
    m.col = [('box', np.array([0, 18, 22.]), np.array([36, 18, 22.]), np.eye(3))]


@prop('static', 'cloth')
def cloak(m):
    "An old travelling cloak on a peg. Peg at the origin, back at y=0."
    m.tube('wood', [(0, 0, 0), (0, 7, 2)], 1.2, 7); P = []; U = []; n = 22; zs = np.linspace(2, -78, 9)
    def pt(i, z): t = i / n * 2 - 1; w = 7 + (2 - z) ** .62 * 1.05; return (t * w, 3.2 + 3.2 * (1 - t * t) + 1.7 * math.cos(t * 13 + 1) * min(1, (2 - z) / 24), z)
    for i in range(n):
        for z0, z1 in zip(zs[:-1], zs[1:]): q = [pt(i, z0), pt(i, z1), pt(i + 1, z1), pt(i + 1, z0)]; P += [q[0], q[1], q[2], q[0], q[2], q[3]]
    m.tris('cloth', P); m.box('fur', (0, 4.6, 0), (16, 6, 6), 2)


@prop('static', 'cloth')
def herbs(m):
    "Drying herbs and garlic on a cord, hung between two pegs 72 apart. Origin at the left peg height, back at y=0."
    g = np.random.default_rng(15); x = np.linspace(-36, 36, 13); z = -6 * (1 - (x / 36) ** 2); m.tube('parch', [(a, 4, b) for a, b in zip(x, z)], .4, 5)
    for s in (-36, 36): m.tube('wood', [(s, 0, 0), (s, 6, 1)], 1, 6)
    for i, a in enumerate(np.linspace(-28, 28, 6)):
        z0 = -6 * (1 - (a / 36) ** 2)
        if i % 3 == 2:
            for k in range(4): m.lathe('bone', [(.01, 0), (2, .8), (2.6, 2.4), (1.6, 4.2), (.4, 6)], 8, c=(a + (k % 2) * 3 - 1.5, 4, z0 - 6 - k * 3.6))
        else:
            for k in range(9): b = g.uniform(-4, 4); m.tube('leaf', [(a, 4, z0), (a + b * .4, 4 + g.uniform(-1, 1), z0 - 8), (a + b, 4 + g.uniform(-2, 2), z0 - g.uniform(14, 20))], [.3, .7, .25], 5)


@prop(floor=0)
def jars(m):
    "A row of stoppered jars and one mug, 60 long."
    g = np.random.default_rng(16)
    for i in range(5): x = -26 + i * 11; r = g.uniform(3.4, 4.8); h = g.uniform(9, 14); m.lathe('rough' if i % 2 else 'trim', [(r * .8, 0), (r, 1.5), (r, h * .7), (r * .6, h * .9), (r * .65, h)], 12, c=(x, g.uniform(-1, 1), 0)); m.lathe('cloth', [(r * .8, h), (r * .7, h + 1.4), (.01, h + 1.8)], 10, c=(x, 0, 0))
    m.lathe('wood', [(3, 0), (3.4, 7.4), (2.9, 7.4), (2.6, 1), (.01, .9)], 12, c=(28, 0, 0)); m.tube('wood', [(31, 0, 6), (34, 0, 5.4), (34, 0, 2.6), (31, 0, 2)], .6, 6)


@prop(floor=0, hav='cloth')
def boots(m):
    "One pair of enormous muddy boots, retired."
    for s in (-1, 1):
        t = Mesh(); t.sdf('fur', lambda p: np.minimum(np.maximum(np.sqrt((p[..., 0] / 4.6) ** 2 + ((p[..., 1] + 4) / 5.2) ** 2) * 4.6 - 4.6 + .5 * np.sin(p[..., 2] * .7), np.maximum(-p[..., 2], p[..., 2] - 24)), (np.sqrt((p[..., 0] / 4.8) ** 2 + ((p[..., 1] - 3) / 10) ** 2 + ((p[..., 2] - 2) / 6.4) ** 2) - 1) * 4.6 + 20 * (p[..., 2] < 0)), (-6, -10, -.6), (6, 14, 26), 1.1); m.add(t, (s * 7, 0, 0), s * -9)


@prop(floor=0, hav='wood')
def broom(m):
    "Leans back 9 degrees against a wall behind it (-y)."
    A = rotx(9); t = Mesh(); t.tube('wood', [(0, 0, 20), (.6, 0, 60), (0, 0, 104)], 1.4, 7); t.lathe('parch', [(7, 0), (6.4, 6), (3.4, 18), (2, 24)], 12); t.tube('fur', [(math.cos(a) * 3.4, math.sin(a) * 3.4, 18) for a in np.linspace(0, 6.283, 11)[:-1]], .6, 5, closed=True); m.add(t, (0, 0, 1), R=A)


@prop(floor=0, hav='wood')
def hatrack(m):
    "Haldrek's hat rack: a pole with four pegs. Pegs at z=92 (+-x, +-y 13 out)."
    m.lathe('wood', [(13, 0), (13, 3), (4, 6), (2.6, 12), (2.4, 98), (3.6, 100), (3, 103), (.01, 104.5)], 14)
    for a in range(4): c, s = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2); m.tube('wood', [(c * 2, s * 2, 86), (c * 10, s * 10, 90), (c * 13, s * 13, 95)], 1.1, 7)
    m.col = [('box', np.array([0, 0, 50.]), np.array([5, 5, 50.]), np.eye(3))]


@prop(floor=0, hav='cloth')
def blanket(m):
    "A neatly folded blanket."
    for i in range(5): m.box('cloth', (0, 0, 1.6 + i * 3), (34 - i * .5, 24 - i * .4, 3.1), 1.2)


@prop(floor=0, hav='cloth')
def flowers(m):
    "Mountain flowers tied with wool, laid on a ledge."
    g = np.random.default_rng(6)
    for i in range(9):
        y, z = g.uniform(-3, 3), g.uniform(.6, 2.4); m.tube('leaf', [(-9, y * .3, 1), (0, y * .6, z), (9 + g.uniform(0, 4), y * 1.5, z + 1)], .3, 5)
        c = np.array([10 + g.uniform(0, 4), y * 1.5, z + 1.4])
        for k in range(5): a = k * 1.257; m.lathe('parch' if i % 3 else 'cloth', [(1.1, 0), (.9, .4), (.01, .5)], 6, c=c + [0, math.cos(a) * 1.4, math.sin(a) * 1.1 + .6], R=roty(80))
        m.lathe('gold', [(.6, 0), (.01, .7)], 6, c=c + [.2, 0, .6], R=roty(80))
    m.tube('cloth', [(-4, math.cos(a) * 2, 1.5 + math.sin(a) * 1.4) for a in np.linspace(0, 6.283, 9)[:-1]], .5, 5, closed=True)


@prop('clutter', 'cloth', 1, floor=0)
def slippers(m):
    "Felt slippers, side by side."
    for s in (-1, 1):
        t = Mesh()
        def f(p):
            x, y, z = p[..., 0], p[..., 1], p[..., 2]; w = 4.1 - .06 * np.abs(y - 3); top = 5.2 - .16 * np.maximum(y, -4)
            shell = (np.sqrt((x / w) ** 2 + (y / 11) ** 2) ** 2.4 + np.abs((z - 1.6) / (top - 1.6)) ** 2.4) ** (1 / 2.4) - 1
            hole = (np.sqrt((x / (w - 1.2)) ** 2 + ((y + 3.4) / 4.6) ** 2) ** 3 + np.abs((z - 5.4) / 4.2) ** 3) ** (1 / 3) - 1; return np.maximum(shell * 3, -hole * 3)
        t.sdf('cloth', f, (-5, -12, -.2), (5, 12, 7), .7); m.add(t, (s * 6, 0, 0), s * -4)
    m.hull([(x, y, z) for x in (-10, 10) for y in (-10, 10) for z in (0, 5)])


@prop('clutter', 'wood', 1, floor=0)
def ledger(m):
    "The Ledger, lying open. Pages up, spine along y, 34 x 24."
    m.box('fur', (0, 0, .7), (36, 25, 1.4), .4)
    for s in (-1, 1):
        x = np.linspace(0, 17, 9); z = 1.4 + 2.6 * np.sin(np.clip(x / 17, 0, 1) * 3.0) ** .7 * (1 - x / 26); P = []
        for i in range(8): q = [(s * x[i], -11.5, z[i]), (s * x[i + 1], -11.5, z[i + 1]), (s * x[i + 1], 11.5, z[i + 1]), (s * x[i], 11.5, z[i])]; q = q if s > 0 else q[::-1]; P += [q[0], q[1], q[2], q[0], q[2], q[3]]
        m.tris('parch', P)
        for y in np.arange(-8.5, 9, 2.1):
            q = [(s * 3, y, z[2] + .05), (s * 14.5, y, z[7] + .12), (s * 14.5, y + .5, z[7] + .12), (s * 3, y + .5, z[2] + .05)]; m.quad('iron', q if s > 0 else q[::-1], uv=None)
    m.hull([(x, y, z) for x in (-18, 18) for y in (-12, 12) for z in (0, 4)])


@prop('clutter', 'cloth', 1, floor=0)
def book(m): "A closed book, 15 x 20 x 4, lying flat."; m.box('fur', (0, 0, 2), (15, 20, 4), .5); m.box('parch', (.6, 0, 2), (14.6, 19, 3), 0); m.hull([(x, y, z) for x in (-7, 7) for y in (-10, 10) for z in (0, 4)])


@prop('clutter', 'cloth', 1, floor=0)
def note(m): "A folded letter."; m.box('parch', (0, 0, .35), (16, 11, .7), .1); m.lathe('cloth', [(1.7, .7), (1.5, 1.2), (.01, 1.3)], 10); m.hull([(x, y, z) for x in (-8, 8) for y in (-5.5, 5.5) for z in (0, 1.2)])


@prop(floor=0, hav='metal')
def strongbox(m):
    "Lost property: the Warden's wages end up in here. 46 x 28 x 26."
    m.box('wood', (0, 0, 11), (46, 28, 20), 1.2); m.box('wood', (0, 0, 23), (48, 30, 5), 1.4)
    for x in (-15, 15): m.box('iron', (x, 0, 12.5), (4, 30.6, 26), .6)
    m.box('iron', (0, 15, 19), (8, 2, 9), .6); m.col = [('box', np.array([0, 0, 13.]), np.array([24, 15, 13.]), np.eye(3))]


# ---------------------------------------------------------------- trap parts and traps
@prop('clutter', 'metal', 14, floor=0)
def part_blade(m):
    "Blade hub: a toothed iron wheel on a short axle."
    m.lathe('iron', [(10, 6), (10.6, 7), (10.6, 11), (10, 12), (4, 12), (4, 16), (2.4, 16.4), (.01, 16.4)], 20); m.lathe('iron', [(.01, 1), (2.4, 1), (4, 2), (4, 6), (10, 6)], 20)
    for i in range(8): a = i / 8 * 6.283; m.box('iron', (math.cos(a) * 12, math.sin(a) * 12, 9), (4.4, 4, 4.6), .6, R=rotz(math.degrees(a)))
    m.hull([(12.4 * math.cos(a), 12.4 * math.sin(a), z) for a in np.arange(8) * .785 for z in (1, 16)])


@prop('clutter', 'metal', 12, floor=0)
def part_spear(m):
    "Spear crank: a bent iron handle on a drum."
    m.lathe('wood', [(7.4, 0), (8, 1), (8, 11), (7.4, 12), (.01, 12)], 16); m.lathe('iron', [(8.2, 2), (8.6, 2.4), (8.6, 4), (8.2, 4.4)], 16, caps=False); m.lathe('iron', [(8.2, 7.6), (8.6, 8), (8.6, 9.6), (8.2, 10)], 16, caps=False)
    m.tube('iron', [(0, 0, 11), (0, 0, 15), (5, 0, 17.6), (12, 0, 17.6), (13, 0, 18.4), (13, 0, 24)], 1.4, 8); m.lathe('wood', [(1.6, 18.6), (2.3, 20), (2.2, 24), (1.6, 25.4), (.01, 25.6)], 10, c=(13, 0, 0)); m.hull([(x, y, z) for x in (-8, 8) for y in (-8, 8) for z in (0, 12)]); m.hull([(x, y, z) for x in (-1, 15) for y in (-2, 2) for z in (12, 25)])


@prop('clutter', 'wood', 9, floor=0)
def part_dart(m):
    "Dart bellows: two boards, a leather gusset, a bone nozzle."
    m.box('wood', (0, 0, 2), (18, 24, 2.4), .6); m.box('wood', (0, -1, 12), (18, 22, 2.4), .6, R=rotx(-7)); 
    for i in range(4): m.box('fur', (0, -.5, 4.2 + i * 1.9), (16.6 - (i % 2) * 2.4, 20.5 - (i % 2) * 2.4, 1.9), .5)
    m.lathe('bone', [(3, 0), (2.2, 4), (1.4, 10), (1.7, 11), (1.1, 11.2)], 10, c=(0, 11, 4.6), R=rotx(-90)); m.box('wood', (0, -14, 13.6), (5, 8, 2.4), .7, R=rotx(-7)); m.hull([(x, y, z) for x in (-9, 9) for y in (-14, 12) for z in (.8, 14)])


@prop('clutter', 'stone', 12, floor=0)
def part_oil(m):
    "Oil jar, sealed with wax and a cloth."
    m.lathe('rough', [(6, 0), (7, .8), (10.6, 8), (11, 14), (8.6, 20), (5.4, 23), (5.6, 25)], 18, collide=True); m.lathe('cloth', [(8.6, 22.4), (7.4, 24.4), (6, 25.6), (.01, 26.4)], 14); m.tube('fur', [(math.cos(a) * 6.5, math.sin(a) * 6.5, 24) for a in np.linspace(0, 6.283, 13)[:-1]], .6, 5, closed=True)
    for s in (-1, 1): m.tube('rough', [(s * 9, 0, 19), (s * 13, 0, 18.6), (s * 13.4, 0, 14), (s * 10.6, 0, 11)], 1.2, 7)


@prop('clutter', 'heavystone', 18, floor=0)
def part_gate(m):
    "Gate weight: a squared stone with an iron ring."
    m.box('trim', (0, 0, 8.5), (20, 20, 17), 2.2); m.box('iron', (0, 0, 8.5), (21, 4, 17.8), .5); m.box('iron', (0, 0, 8.5), (4, 21, 17.8), .5); m.tube('iron', [(math.cos(a) * 4.4, 0, 21 + math.sin(a) * 4.4) for a in np.linspace(0, 6.283, 13)[:-1]], 1.1, 7, closed=True); m.hull([(x, y, z) for x in (-10, 10) for y in (-10, 10) for z in (0, 17)])


@prop('animated', 'metal')
def trap_blade(m):
    "Great swinging blade. Origin is the pivot; hangs down 232, swings in the x-z plane."
    m.lathe('iron', [(7, -9), (8, -8), (8, 8), (7, 9), (.01, 9)], 14, R=rotx(90)); m.box('wood', (0, 0, -92), (8, 7, 172), 1.4)
    for z in (-24, -90, -156): m.box('iron', (0, 0, z), (10, 9, 9), .8)
    # crescent blade, thin in y
    a = np.linspace(-1.05, 1.05, 21); ou = [(math.sin(t) * 62, -170 - math.cos(t) * 62) for t in a]; inn = [(math.sin(t) * 46, -150 - math.cos(t) * 34 - 6 * abs(math.sin(t)) ** 3) for t in a]; P = []
    for s in (1, -1):
        for i in range(20):
            q = [(ou[i][0], 0, ou[i][1]), (ou[i + 1][0], 0, ou[i + 1][1]), (inn[i + 1][0], s * 2.2, inn[i + 1][1]), (inn[i][0], s * 2.2, inn[i][1])]; q = q if s < 0 else q[::-1]; P += [q[0], q[1], q[2], q[0], q[2], q[3]]
    for i in range(20): q = [(inn[i][0], -2.2, inn[i][1]), (inn[i + 1][0], -2.2, inn[i + 1][1]), (inn[i + 1][0], 2.2, inn[i + 1][1]), (inn[i][0], 2.2, inn[i][1])]; P += [q[0], q[1], q[2], q[0], q[2], q[3]]
    m.tris('iron', P); m.box('iron', (0, 0, -184), (16, 5, 14), 1.2); m.extra['bsx'] = 9


@prop('static', 'stone')
def trap_blade_mount(m):
    "Stone bracket that carries the blade. Origin at the pivot, grows upward 130 (hidden in the ceiling)."
    for y in (-15, 15): m.box('trim', (0, y, 60), (26, 8, 140), 2)
    m.box('iron', (0, 0, 0), (7, 44, 7), 1); m.box('trim', (0, 0, 92), (34, 44, 80), 2)


@prop('animated', 'metal')
def trap_spears(m):
    "Nine floor spears. Origin at the floor line when fully raised; sunk it sits 118 lower."
    for i in range(3):
        for j in range(3):
            x, y = (i - 1) * 44 + (j % 2) * 10 - 5, (j - 1) * 34; m.tube('wood', [(x, y, -10), (x, y, 82)], 1.8, 7); m.lathe('iron', [(2.4, 80), (2.8, 86), (5, 92), (3, 104), (.01, 114)], 4, c=(x, y, 0)); m.tube('iron', [(x, y, 76), (x, y, 84)], 2.4, 7)


@prop('static', 'stone')
def trap_spearplate(m):
    "Bored floor plate the spears come through, 2 units proud."
    m.box('trim', (0, 0, .2), (152, 118, 3), .8)
    for i in range(3):
        for j in range(3): x, y = (i - 1) * 44 + (j % 2) * 10 - 5, (j - 1) * 34; m.lathe('iron', [(5.4, 1.4), (5.2, 2.1), (4.4, 2.1), (4.2, 1.72), (.01, 1.72)], 12, c=(x, y, 0))


@prop('static', 'stone')
def trap_dartpanel(m):
    "Dart wall: a carved panel with nine bone mouths. Back at y=0, centre at z=0."
    m.box('trim', (0, 3, 0), (92, 8, 72), 2); m.box('carve', (0, 7, 27), (80, 3, 11), .6, uvo=(0, 0, 0)); m.box('carve', (0, 7, -27), (80, 3, 11), .6, uvo=(0, 0, 0))
    for i in range(3):
        for j in range(3): m.lathe('bone', [(3.8, 0), (3.6, 2.4), (2.4, 3), (1.8, 2), (.01, .4)], 10, c=((i - 1) * 28, 6.6, (j - 1) * 13), R=rotx(-90))


@prop('animated', 'metal')
def trap_dart(m):
    "One dart, point along +y."
    m.tube('wood', [(0, -9, 0), (0, 6, 0)], .5, 6); m.lathe('iron', [(1.1, 0), (.8, 3), (.01, 7)], 6, c=(0, 6, 0), R=rotx(-90))
    for a in (0, 120, 240): Rm = roty(a); m.quad('parch', np.array([(.3, -9, 0), (2.4, -10, 0), (2.4, -6.5, 0), (.3, -4, 0)]) @ Rm.T, uv=None, two=True)


@prop('static', 'stone')
def trap_oilpool(m):
    "Spilled oil, 150 across."
    g = np.random.default_rng(4); a = np.linspace(0, 6.283, 49)[:-1]; r = 62 + 9 * np.sin(a * 3 + 1) + 6 * np.sin(a * 5) + 4 * np.sin(a * 9 + 2); ring = np.stack([r * np.cos(a), r * np.sin(a) * .9, np.full(48, .35)], 1); inner = ring * [.86, .86, 1] + [0, 0, .5]; P = []
    for i in range(48): k = (i + 1) % 48; P += [ring[i], ring[k], inner[k], ring[i], inner[k], inner[i], inner[i], inner[k], (0, 0, .95)]
    P = np.array(P).reshape(-1, 3, 3); m.tris('oil', P, UV=P[:, :, :2] / 90)


@prop('animated', 'metal')
def trap_lamp(m):
    "Oil lamp on a chain. Origin at the lamp's base."
    m.lathe('iron', [(5, 0), (9, 2), (12, 7), (11.4, 11), (8, 12), (6, 11), (.01, 10.5)], 18)
    for i in range(3): a = i * 2.094; m.tube('iron', [(math.cos(a) * 11, math.sin(a) * 11, 10), (0, 0, 40)], .5, 5)
    m.tube('iron', [(0, 0, 40), (0, 0, 150)], .7, 6)


def gate(m, w):
    n = int(w // 21) | 1; 
    for i in range(n): x = (i - (n - 1) / 2) * (w - 14) / (n - 1); m.box('iron', (x, 0, 108), (4.4, 4.4, 196), .8); m.lathe('iron', [(3.4, 12), (.01, 0)][::-1], 4, c=(x, 0, 0), R=rotz(45))
    for z in (28, 78, 128, 178): m.box('iron', (0, 0, z), (w - 4, 6.4, 6), .8)
    m.box('wood', (0, 0, 212), (w - 2, 9, 14), 1.4); m.col = [('box', np.array([0, 0, 110.]), np.array([w / 2 - 2, 4, 108.]), np.eye(3))]


for _w in (128, 224, 256, 320):
    def _g(m, w=_w): "Spear gate. Origin at floor centre when down."; gate(m, w)
    _g.__name__ = f'trap_gate_{_w}'; prop('animated', 'metal', floor=None)(_g)


# ---------------------------------------------------------------- hats (origin where the head node sits), and small wearables
@prop('static', 'metal')
def hat_iron(m):
    m.lathe('iron', [(7.6, 1), (8.2, 1.4), (8.2, 3.6), (7.7, 4), (7.2, 9), (5, 13.4), (2, 15.6), (.01, 16.2)], 18, c=(0, -.4, 0)); m.box('iron', (0, 8, 2.2), (2, 1.2, 8), .3); m.box('iron', (0, -.4, 10.4), (1.6, 14.6, 10), .5)


@prop('static', 'cloth')
def hat_fur(m): m.lathe('fur', [(8.4, 1.4), (10, 2.4), (10.2, 5.4), (8.8, 6.6), (8, 7), (7.4, 11), (4.4, 14), (.01, 15)], 18, c=(0, -.4, 0))


@prop('static', 'cloth')
def hat_straw(m): m.lathe('parch', [(17, 3.4), (17.4, 3.8), (12, 5.2), (8.2, 5.8), (7.6, 9.6), (6.4, 12.6), (.01, 13.4)], 22, c=(0, -.6, 0)); m.lathe('parch', [(7.6, 4.6), (12, 4.4), (17, 3.4)][::-1], 22, c=(0, -.6, 0), caps=False); m.lathe('cloth', [(8.5, 5.9), (8.3, 8.4)], 22, c=(0, -.6, 0), caps=False)


# the same hats, worn: a hit-effect model that hangs from the head bone
for _h, _f in (('iron', hat_iron), ('fur', hat_fur), ('straw', hat_straw)):
    def _g(m, f=_f): m.add(f(), (0, 2.1, 0), scale=1.08); m.col = []  # a skull reaches from 6 behind its bone to 10 in front
    _g.__name__ = 'worn_' + _h; prop('effect', attacht='NamedNode&NPC Head [Head]')(_g)


@prop('clutter', 'metal', 14, prn='WeaponSword', floor=None)
def ninedayblade(m):
    "Ancient Nord sword. Grip at the origin, blade along +z."
    P = []; W = [(4.0, 6), (3.5, 14), (3.3, 50), (2.7, 64), (0.05, 74)]
    for (a, z0), (b, z1) in zip(W[:-1], W[1:]):
        for s in (1, -1):
            for t in (1, -1):
                q = [(0, s * .75, z0), (t * a, 0, z0), (t * b, 0, z1), (0, s * .75 * (b > .1), z1)]; q = q if s * t < 0 else q[::-1]; P += [q[0], q[1], q[2], q[0], q[2], q[3]]
    m.tris('iron', P); m.box('iron', (0, 0, 5), (15, 3, 2.4), .7); m.box('gold', (0, 0, 7), (6, 2.6, 2.6), .7)
    for s in (-1, 1): m.box('gold', (s * 7.4, 0, 5.4), (2.4, 3.4, 4), .7)
    m.lathe('fur', [(1.3, -7), (1.5, -3), (1.35, 0), (1.5, 4)], 10); m.lathe('gold', [(.01, -11.4), (2, -10.6), (2.4, -9), (1.6, -7.2), (1.3, -6.8)], 10)
    for z in range(9): m.box('gold', (0, 0, 14 + z * 4.2), (.6, 1.7, 1.6), .1)
    m.hull([(x, y, z) for x in (-4, 4) for y in (-1, 1) for z in (-11, 72)])


# ---------------------------------------------------------------- outside air
@prop('static', 'cloth')
def snowdrift(m):
    "Drift of blown snow, 180 wide, 60 deep, back at y=0."
    far = lambda x: 62 * np.clip(1 - (np.abs(x) / 96) ** 2, 0, 1) ** .6 * (.8 + .13 * np.sin(x * .11 + 2) + .07 * np.sin(x * .31))  # where the snow gives up
    g = lambda x, t: 26 * np.clip(1 - np.abs(x) / 97, 0, 1) ** .7 * (1 - t) ** 1.5 * (1 + .18 * np.sin(x * .07 + 1) + .1 * np.sin(x * .17)) - .9 * t ** 6
    xs = np.linspace(-96, 96, 49); ts = np.linspace(0, 1, 11); P = []; at = lambda x, t: (x, t * far(x), g(x, t))
    for i in range(48):
        for j in range(10): q = [at(xs[i], ts[j]), at(xs[i + 1], ts[j]), at(xs[i + 1], ts[j + 1]), at(xs[i], ts[j + 1])]; P += [q[0], q[1], q[2], q[0], q[2], q[3]]
    P = np.array(P, float).reshape(-1, 3, 3); P = P[np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) > .05]; m.tris('snowbank', P)


@prop('effect', sway=6)
def snowfall(m):
    "Slow drifting flakes seen against the dark, a few crossed planes."
    for a in (20, 75, 130): c, s = math.cos(math.radians(a)) * 70, math.sin(math.radians(a)) * 70; m.quad('snow', [(-c, -s, 0), (c, s, 0), (c, s, 190), (-c, -s, 190)], uv=((0, 1.4), (1, 1.4), (1, 0), (0, 0)), two=True)


@prop('effect')
def skyslit(m):
    "Bright slit of winter sky high in the entrance wall, 88 x 18, back at y=0."
    m.quad('skyglow', [(44, .5, -9), (-44, .5, -9), (-44, .5, 9), (44, .5, 9)])


@prop('static', 'stone')
def blocker(m):
    "Invisible in game (collision only): fills the closed front door, 280 x 490."
    m.col = [('box', np.array([0, 0, 245.]), np.array([140, 10, 245.]), np.eye(3))]


@prop('static', 'cloth')
def mouth(m):
    "Nothing at all, but a place. Voices need something to come out of, and a speck would be one more thing to draw for each of them."
    m.extra['nodes'] = {'Voice': (0, 0, 0)}


@prop('static', 'cloth')
def dust(m):
    "Four thousand years of it, on a ledge."
    m.box('parch', (0, 0, .2), (10, 6, .4), .1)


def build(out, only=None):
    import json, pickle
    import dress; old = json.load(open(f'{out}/props.json')) if os.path.exists(f'{out}/props.json') and os.path.exists(f'{out}/col.pkl') else {}
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs(f'{out}/meshes/tallowmound', exist_ok=True); info = json.load(open(f'{out}/props.json')) if only else {}; cols = pickle.load(open(f'{out}/col.pkl', 'rb')) if only and os.path.exists(f'{out}/col.pkl') else {}; todo = [k for k in wanted() if not only or k.startswith(only) or k.endswith(tuple(q[1:] for q in only if q[0] == '*') or '\n') or k not in info]
    keep = pickle.load(open(f'{out}/col.pkl', 'rb')) if old else {}; stamps = {k: dress.stamp(k) if k[:2] == 'd_' else _stamp(k) for k in todo}
    same = [k for k in stamps if old.get(k, {}).get('stamp') == stamps[k] and k in keep and os.path.exists(f'{out}/meshes/tallowmound/tm_{k}.nif')]; info.update({k: old[k] for k in same}); cols.update({k: keep[k] for k in same}); todo = [k for k in todo if k not in same]
    with ProcessPoolExecutor() as ex:
        wrong = []; J = {k: ex.submit(_one, k, out) for k in todo}
        for k, j in J.items():
            try: name, d, col = j.result(); info[name] = d | ({'stamp': stamps[name]} if name in stamps else {}); cols[name] = (d['kind'], col)
            except Exception as e: import traceback; wrong.append(k); traceback.print_exception(e); info.pop(k, None)
    json.dump(info, open(f'{out}/props.json', 'w'), indent=0); pickle.dump(cols, open(f'{out}/col.pkl', 'wb'))  # what did work needn't be made again
    if wrong: raise SystemExit(f'not made: {wrong}')
    return info


_SRC = {}
def _stamp(k):
    "What a single thing is made of: the file it is drawn in, and the files everything is drawn with."
    import hashlib; d = os.path.dirname(os.path.abspath(__file__)); h = lambda *f: _SRC.setdefault(f, hashlib.md5(b''.join(open(q, 'rb').read() for q in f)).hexdigest()[:12]); return h(*(f'{d}/{q}.py' for q in ('props', 'meshlib', 'nif', 'sheets', 'fine', 'house_props', 'castle_props'))) + (h(*([R[k].src] if isinstance(R[k].src, str) else R[k].src)) if hasattr(R[k], 'src') else str(k))
def wanted():
    "What is put down somewhere. The castle's furniture mostly isn't: it is melted together first (dress.py)."
    import castle_props, room_props, wonders, trade_props, place_props, barrow_props, haunt_props, annex, layout as L; annex.props()
    put = {r['base'][5:] for r in L.REFS if r['base'].startswith('TM_S_')} | {b['prop'] for b in L.BASE.values()} | {p for q in annex.each() for p in getattr(q, 'HELD', ())}; furn = castle_props.OWN | room_props.OWN | set(wonders.OWN) | set(trade_props.OWN) | set(place_props.OWN) | set(barrow_props.OWN) | {k for q in annex.props() for k in q.OWN}; return sorted((k for k in R if k not in furn or k in put), key=lambda k: (not k.startswith('d_'), k))


def used():
    "What he opens, presses, sits on or goes through: never so dark that he has to feel for it."
    if 'used' not in _SRC: import layout as L; _SRC['used'] = {b['prop'] for b in L.BASE.values() if b.get('kind') in ('CONT', 'DOOR', 'FURN', 'ACTI', 'BOOK')}
    return _SRC['used']
LIKE = {'blocks': 'ashlar', 'rough': 'dressed', 'cloth': 'linen', 'horn': 'bone'}
def solid_box(c):
    "The corners of the box round one of a thing's solid shapes."
    if c[0] == 'box': d = np.abs(np.asarray(c[3]) * np.asarray(c[2])).sum(1); return np.array([c[1] - d, c[1] + d])
    return np.array([c[1].min(0), c[1].max(0)])
def _one(name, out):
    M.TOL = .1; m = R[name](); M.TOL = 0.
    if {'prn', 'attacht'} & set(m.extra) or m.kind == 'clutter': m = R[name]()  # held or worn, right before the eyes: as fine as it was drawn
    for L in m.parts.values():  # a sliver without a side of its own looks up: a surface that faces nowhere can't be lit
        L[:] = [(p, np.where((np.linalg.norm(n, axis=-1, keepdims=True) > .5), n, [0., 0., 1.]), u, c) for p, n, u, c in L]
    if m.parts:
        m.bake(floor=m.floor, dist=70, strength=.27 if name in used() else .45)
        for k, L in m.parts.items():  # what lies on the floor and is walked on goes only half as dark in its corners
            if k not in M.EFFECT: L[:] = [(P, N, U, np.minimum(np.where((N[..., 2] > .7) & (P[..., 2] < 14), .57 + .43 * C, C) * (1.25 if name in used() else 1), 1.)) for P, N, U, C in L]  # and what he uses is up to a quarter lighter where it was dark
        if name.startswith('d_') or name in ('house_plinthbowl', 'house_windowseat'):  # four old textures are not on the sheets, and each would be one more thing to draw: their nearest relation, at the same size
            for a, b in LIKE.items():
                if a in m.parts: q = M.MATS[a][1] / M.MATS[b][1]; m.parts.setdefault(b, []).extend((P, N, U * q, C) for P, N, U, C in m.parts.pop(a))
        m.parts = M.lean(m.parts, .05 if {'prn', 'attacht'} & set(m.extra) or m.kind == 'clutter' else .45 if name[:3] == 'd_u' else .4 if name[:3] == 'd_h' else .3 if name.startswith('d_') else .8 if name in ('buttresses', 'cliff') else .1)
    open(f'{out}/meshes/tallowmound/tm_{name}.nif', 'wb').write(m.to_nif())
    if m.parts: lo, hi = m.bounds()
    elif not m.col: lo, hi = np.full(3, -1.), np.ones(3)
    else: Q = np.concatenate([solid_box(c) for c in m.col]); lo, hi = Q.min(0), Q.max(0)  # nothing to draw, only something to press: where that is
    return name, dict(kind=m.kind, lo=[round(float(x), 2) for x in lo], hi=[round(float(x), 2) for x in hi], tris=sum(len(p[0]) for L in m.parts.values() for p in L), doc=(R[name].__doc__ or '')), m.col


if __name__ == '__main__':
    import time, props, house_props, house_people, layout, castle_props, room_props, wonders, trade_props, place_props, barrow_props, haunt_props, annex  # as modules, so all the files fill the one table
    annex.props()
    t = time.time(); i = props.build(sys.argv[1] if len(sys.argv) > 1 else 'build', tuple(sys.argv[2:]) or None); print(len(i), 'props', sum(x['tris'] for x in i.values()), 'triangles', round(time.time() - t, 1), 's')
