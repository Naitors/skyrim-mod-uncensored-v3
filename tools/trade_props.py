"""The large pieces each of the six works with, or keeps because it pleases her. One or two of them make the view from her doorway.
Same conventions as room_props.py: the front faces +y, what hangs on a wall has its back at y=0, what hangs from above has z=0 at the top."""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect2
import meshlib as M, castle_props as CP
from meshlib import Mesh, rotx, roty, rotz
from props import prop, R as REG
from house_props import rng, circ, ring, cloth, I3
from castle_props import box, beam, cut, peg, boss, rect, chain, candle_, books, front, raised
from room_props import W, V, F, S, METAL, fill
from wonders import bx, post, hit, card, ringed, mirror

_B = set(REG); TAU = 2 * math.pi
SILKS = ('damask_r0', 'damask_r1', 'damask_r2', 'damask_r3', 'damask_r4', 'damask_r5', 'plaid', 'linen', 'honey', 'sea', 'velvet', 'green')
def wheel(m, mat, c, r, ax='x', spokes=6, rim=1.6, hub=3., n=24):
    "A spoked wheel round the axis x or y."
    n = M.round_enough(n, r); q = 4 if M.TOL else 6
    P = [(0, math.cos(a), math.sin(a)) if ax == 'x' else (math.cos(a), 0, math.sin(a)) for a in np.linspace(0, TAU, n + 1)]; m.tube(mat, [tuple(np.array(c) + r * np.array(p)) for p in P], rim, q)
    for k in range(spokes): a = k / spokes * TAU; d = np.array((0, math.cos(a), math.sin(a)) if ax == 'x' else (math.cos(a), 0, math.sin(a))); m.tube(mat, [tuple(np.array(c)), tuple(np.array(c) + r * d)], [rim * .9, rim * .7], q - 1)
    m.lathe(mat, [(0, -hub), (hub, -hub * .8), (hub, hub * .8), (0, hub)], 8, caps=False, c=c, R=roty(90) if ax == 'x' else rotx(90))
def cone_of_thread(m, c, k, h=8.):
    m.lathe(k, [(2.1, 1.), (2.5, 1.6), (1.4, h - 1), (.9, h - .6)], 7, c=c, caps=False); m.lathe('oak', [(2.7, 0), (2.7, .9), (0, 1)], 7, c=c, caps=False); m.lathe('oak', [(.6, h - 1), (.5, h + .6), (0, h + .7)], 4, c=c, caps=False)


# ---------------------------------------------------------------- smithy
@prop()
def forgehood(m):
    "The hood over the forge: riveted plates on four stone corbels, going up into the vault. 236 wide, 160 deep, from z=172 to 486."
    P = [(-118, 0, 172), (-118, 156, 172), (118, 156, 172), (118, 0, 172)]; Q = [(-46, 0, 330), (-46, 74, 330), (46, 74, 330), (46, 0, 330)]; T = [(-40, 0, 486), (-40, 62, 486), (40, 62, 486), (40, 0, 486)]
    for A, B, n in ((P, Q, 5), (Q, T, 3)):
        for i in range(3):
            a, b, c, d = (np.array(q, float) for q in (A[i], A[i + 1], B[i + 1], B[i])); m.quad('iron', [b, a, d, c], uv=None); m.quad('black', [a * [1, 1, 1], b, c, d], uv=None)
            for s, e in ((a, d), (b, c)): m.tube('firon', [tuple(s), tuple(e)], 2., 5)
            for u in np.linspace(.06, .94, 8): [m.lathe('firon', [(1.8, 0), (0, 1.3)] if M.TOL else [(1.7, 0), (1.3, .9), (.01, 1.3)], 7, caps=False, c=tuple(a + (b - a) * u + (d - a + ((c - b) - (d - a)) * u) * v), R=rotx(-90) if i == 1 else roty(90 if i == 2 else -90)) for v in (.05, .95)]
    for z, y, w in ((172, 156, 118), (330, 74, 46)): m.tube('firon', [(-w, 0, z), (-w, y, z), (w, y, z), (w, 0, z)], 3.2, 8)
    cut(m, 'firon', Polygon([(math.cos(a) * r, math.sin(a) * r) for a, r in ((k * math.pi / 8, 20 if k % 2 == 0 else 9) for k in range(16))]), 1.4, (0, 118.4, 244), rotx(-28) @ I3)
    for s in (-1, 1): cut(m, 'firon', [(0, 0), (120, 0), (120, -8), (60, -14), (14, -54), (0, -60)], 9, (s * 110, 0, 172), rotz(90)); m.tube('firon', [(s * 110, 10, 128), (s * 110, 44, 150), (s * 110, 90, 158)], 2.4, 5); m.tube('iron', [(s * 100, 152, 172), (s * 100, 152, 150), (s * 100 + 5, 152, 144), (s * 100 + 9, 152, 150)], 1.3, 4)
@prop()
def apron(m):
    "Brick laid herringbone before the forge, with an iron edge, and what forty years of sparks do to it. 290 along x, 230 along y."
    g = rng(7); [bx(m, 'firon', *q, 0, 1.3, .3) for q in ((-145, 145, -115, -110), (-145, 145, 110, 115), (-145, -140, -110, 110), (140, 145, -110, 110))]; P = Polygon([(-140, -110), (140, -110), (140, 110), (-140, 110)])
    for a in range(-26, 27):
        for b in range(-14, 15):
            x, y = a * 15 + (b % 2) * 7.5, b * 15; q = Polygon([(-14.4, -7), (14.4, -7), (14.4, 7), (-14.4, 7)]); t = math.radians(45 if a % 2 else -45); c, s = math.cos(t), math.sin(t); q = Polygon([(x + u * c - v * s, y + u * s + v * c) for u, v in q.exterior.coords[:-1]]).intersection(P)
            if q.is_empty or q.area < 20: continue
            e = np.array(q.exterior.coords[:-1]); z = .5 + g.uniform(0, .5); T = np.array([[(*e[0], z), (*e[k], z), (*e[k + 1], z)] for k in range(1, len(e) - 1)]); T = T if np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0])[2] > 0 else T[:, ::-1]; m.tris('brick', T)
@prop()
def bellows(m):
    "The great bellows on their frame, 150 long along y; the nozzle points along -y."
    for s in (-1, 1):
        for y in (22, 118): bx(m, 'scorch', s * 34 - 4, s * 34 + 4, y - 4, y + 4, 0, 104, .8)
        bx(m, 'scorch', s * 34 - 3, s * 34 + 3, 22, 118, 88, 97, .8)
    bx(m, 'scorch', -34, 34, 114, 122, 90, 99, .8); G = []
    for k, z in enumerate((44, 50, 56, 62, 68, 74)):
        f = 1.0 if k % 2 == 0 else .86; t = k / 5; row = []
        for i in range(19): a = i / 18 * TAU; x = 28 * f * math.sin(a) * (1 if math.cos(a) > 0 else (1 - .62 * (-math.cos(a)) ** 1.4)); y = 74 + 46 * math.cos(a) * f; row.append((x, y, z + (y - 28) * .17 * t))
        G.append(row)
    cloth(m, 'hide', G); out = Polygon([(29 * math.sin(a) * (1 if math.cos(a) > 0 else (1 - .62 * (-math.cos(a)) ** 1.4)), 74 + 47 * math.cos(a)) for a in np.linspace(0, TAU, 25)[:-1]]); R = rotx(90)
    cut(m, 'scorch', [(x, -y) for x, y in out.exterior.coords][:-1], 4, (0, 0, 42), rotx(90))
    top = [(x, y, 75 + (y - 28) * .17) for x, y in out.exterior.coords[:-1]]; c = np.mean(top, 0); m.tris('scorch', np.array([[c, top[i], top[(i + 1) % len(top)]] for i in range(len(top))])[:, ::-1]); m.tris('scorch', np.array([[c, top[i], top[(i + 1) % len(top)]] for i in range(len(top))])); m.tube('scorch', top + top[:1], 1.8, 6)
    m.tube('firon', [(0, 30, 50), (0, 8, 47), (0, -16, 44)], [6, 4.4, 2.8], 10); m.tube('scorch', [(0, 118, 90), (0, 142, 112)], 2.4, 7); m.tube('iron', [(0, 100, 88), (0, 118, 97)], .8, 5); bx(m, 'iron', -8, 8, 66, 82, 83, 87, .5); hit(m, -38, 38, 16, 124, 0, 104)
@prop()
def hoist(m):
    "A beam across the vault with a chain hoist on it. Hangs from z=0; the hook is at -250. 420 long, along x."
    bx(m, 'scorch', -210, 210, -9, 9, -78, -56, 1.2); [m.tube('iron', [(s * 150, 0, 0), (s * 150, 0, -56)], 2., 6) for s in (-1, 1)]; [bx(m, 'iron', s * 150 - 4, s * 150 + 4, -10.4, 10.4, -80, -54, .4) for s in (-1, 1)]
    wheel(m, 'iron', (40, 0, -96), 13, 'y', 4, 2.); m.tube('iron', [(40, 0, -80), (40, 0, -96)], 2.4, 6)
    for x, z1 in ((27, -224), (53, -150)):
        z = -96.
        k = 0
        while z > z1: R = rotz(90 * (k % 2)); m.tube('iron', [tuple(np.array([x, 0, z]) + R @ np.array([1.7 * math.cos(a), 0, -3.4 + 3.4 * math.sin(a)])) for a in np.linspace(0, TAU, 9)] if not M.TOL else [tuple(np.array([x, 0, z]) + R @ np.array([u * 1.5, 0, -3.4 + v * 3.2])) for u, v in ((1, 1), (1, -1), (-1, -1), (-1, 1), (1, 1))], .6, 3 if M.TOL else 4); z -= 5.4; k += 1
    m.tube('firon', [(27, 0, -222), (27, 0, -232), (33, 0, -240), (30, 0, -250), (21, 0, -248), (20, 0, -241)], [1.6, 2.2, 2.4, 2.2, 1.6, .4], 7); wheel(m, 'iron', (-90, 0, -100), 20, 'y', 5, 1.6); m.tube('iron', [(-90, 0, -80), (-90, 0, -100)], 2, 6); m.tube('hide', [(-110, 0, -100), (-110, 0, -190), (-90, 0, -206), (-70, 0, -190), (-70, 0, -100)], 1.1, 5)
@prop()
def barstock(m):
    "Iron and steel in bars, leaning in a rack. 96 wide, 190 high."
    for z in (30, 118): bx(m, 'scorch', -50, 50, 0, 5, z, z + 8, .6); [m.tube('iron', [(x, 4, z + 5), (x, 20, z + 5)], 1.3, 6) for x in (-48, -24, 0, 24, 48)]
    g = rng(4); bx(m, 'scorch', -52, 52, 0, 24, 0, 6, .8)
    for k in range(17): x = -43 + k * 5.4 + g.uniform(-1, 1); h = g.uniform(130, 188); mat = ('iron', 'steel', 'iron', 'firon')[k % 4]; y = g.uniform(14, 19); (m.tube(mat, [(x, y, 6), (x, 6, h)], 1.6, 6) if k % 3 else box(m, mat, (x, 10.5, 6 + h / 2), (3.6, 1.4, h - 4), .1, R=rotx(math.degrees(math.atan2(y - 6, h)))))
    hit(m, -52, 52, 0, 24, 0, 180)
@prop()
def bladebarrel(m):
    "A cask of blades waiting for their handles."
    m.lathe('scorch', [(17, 0), (20, 14), (20.6, 24), (19.6, 36), (17.4, 46), (16, 46), (16, 40), (.01, 40)], 20); [m.lathe('iron', [(r, z), (r + .5, z + .1), (r + .5, z + 3), (r, z + 3.1)], 20) for r, z in ((18.4, 6), (20.6, 20), (18.6, 38))]; g = rng(12)
    for k in range(9): a, r = g.uniform(0, TAU), g.uniform(2, 10); x, y = r * math.cos(a), r * math.sin(a); t = Mesh(); cut(t, 'steel', [(-1.8, 0), (1.8, 0), (1.5, 56), (0, 64), (-1.5, 56)], .7, (0, 0, 0)); t.tube('iron', [(0, 0, -12), (0, 0, 0)], [.8, 1.1], 5); m.add(t, (x + 6 * math.cos(a), y + 6 * math.sin(a), 90 + g.uniform(-6, 6)), R=rotz(g.uniform(0, 180)) @ roty(180) @ rotx(0), collide=False)
    hit(m, -18, 18, -18, 18, 0, 50)
@prop()
def horsebrasses(m):
    "A row of small things she has made for no reason: a leaf, a fish, a sun, a bird, a key. 120 wide, hung at z=0."
    m.tube('firon', [(-62, 3, 0), (62, 3, 0)], 1.2, 7); [boss(m, 'firon', (s * 62, 3, 0), 3, 'x' if s > 0 else 'X', base=True) for s in (-1, 1)]
    leaf = [(0, -13), (5, -6), (6, 2), (0, 13), (-6, 2), (-5, -6)]; fish = [(-12, 0), (-4, 5), (6, 3), (11, 7), (10, 0), (11, -7), (6, -3), (-4, -5)]; sun = [(math.cos(a) * r, math.sin(a) * r) for a, r in ((k * math.pi / 9, 11 if k % 2 == 0 else 6.4) for k in range(18))]; bird = [(-13, 2), (-6, 5), (-2, 11), (2, 5), (8, 6), (13, 2), (6, 0), (1, -7), (-3, -1)]; key = [(-3, 12), (3, 12), (5, 8), (3, 4), (1.4, 4), (1.4, -8), (5, -8), (5, -11), (-1.4, -11), (-1.4, 4), (-3, 4), (-5, 8)]
    for x, p, mat in zip((-48, -24, 0, 24, 48), (leaf, fish, sun, bird, key), ('copper', 'steel', 'gold', 'firon', 'steel')): m.tube('iron', [(x, 4, 0), (x, 4, -9)], .4, 4); cut(m, mat, [(a, b - 22) for a, b in p], 1., (x, 3.6, 0))


# ---------------------------------------------------------------- linen
@prop()
def loom(m):
    "An upright loom, 190 wide, 86 deep, 206 high, with a hanging half done on it."
    w = 'birch'
    for s in (-1, 1):
        bx(m, w, s * 90 - 5, s * 90 + 5, 10, 24, 0, 206, 1.); bx(m, w, s * 90 - 5, s * 90 + 5, 0, 86, 0, 8, 1.); bx(m, w, s * 90 - 4, s * 90 + 4, 62, 72, 8, 70, .8); beam_(m, w, (s * 90, 66, 60), (s * 90, 22, 120), 6); boss(m, 'gold', (s * 90, 24.6, 190), 4)
    m.tube('birchv', [(-96, 17, 194), (96, 17, 194)], 6, 11); m.tube('birchv', [(-96, 17, 30), (96, 17, 30)], 7, 11); [wheel(m, w, (s * 100, 17, 194), 13, 'x', 6, 1.4) for s in (-1,)]; bx(m, w, -90, 90, 11, 23, 200, 206, .8); top = [(-90, 0)] + [(-90 + 180 * i / 20, 10 + 12 * math.sin(math.pi * i / 20)) for i in range(21)] + [(90, 0)]; cut(m, w, top, 3, (0, 15.5, 206))
    rect(m, 'hangings', (.001, .10, .249, .498), 156, 78, (0, 24, 36)); g = rng(5)  # woven so far; the rest is warp
    for i in range(79): x = -78 + i * 2; m.box('starch', (x, 23.4, 152), (.34, .34, 78), 0, faces='yYxX') if i % 2 == 0 else None
    bx(m, w, -92, 92, 26, 31, 118, 124, .6); bx(m, w, -92, 92, 25, 30, 150, 153, .4); [m.tube('starch', [(x, 27, 124), (x, 27, 150)], .28, 3) for x in range(-80, 81, 8)]
    for i in range(11): x = -70 + i * 14; k = SILKS[i % 6]; m.tube(k, [(x, 27, 116), (x + g.uniform(-2, 2), 29, 104), (x + g.uniform(-3, 3), 30, 92 - g.uniform(0, 12))], .5, 3); m.lathe(k, [(0, 0), (1.5, 2), (1.6, 7), (0, 10)], 6, caps=False, c=(x, 30, 80 - g.uniform(0, 6)))
    bx(m, w, -92, 92, 60, 78, 44, 50, .9); hit(m, -96, 96, 8, 34, 0, 200); hit(m, -96, 96, 58, 80, 0, 50)
def beam_(m, mat, a, b, t): a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d); box(m, mat, tuple((a + b) / 2), (t, t, l), .6, R=rotx(-math.degrees(math.atan2(d[1], d[2]))))
def silkrail_(m, w=240, h=210, seed=1):
    "Silks thrown over a high rail on the wall, each falling as it likes. Hung from z=0."
    g = rng(seed); m.tube('birchv', [(-w / 2 - 10, 14, 0), (w / 2 + 10, 14, 0)], 2.4, 7); [m.tube('gold', [(s * w / 2, 0, 5), (s * w / 2, 14, 5), (s * w / 2, 14, 0)], 1.1, 6) for s in (-1, 1)]; [boss(m, 'gold', (s * (w / 2 + 10), 14, 0), 4, 'x' if s > 0 else 'X', base=True) for s in (-1, 1)]; x = -w / 2 + 6; k = int(g.integers(6))
    while x < w / 2 - 16:
        b = min(g.uniform(22, 34), w / 2 - 4 - x); l = h * g.uniform(.55, 1); mat = SILKS[k % len(SILKS)]; k += int(g.integers(1, 4)); n = int(b / 2.6); ph = g.uniform(0, 6); fall = [(9, -l * .55), (10.5, -l * .3), (11, -3), (14, 2.8), (17.4, -3), (18.4, -l * .35), (19, -l * .7), (19, -l)]
        cloth(m, mat, [[(x + b * i / n + .8 * math.sin(z * .03 + ph), y + (1.3 if abs(z) > 4 else .2) * math.sin(i / n * TAU * 2.6 + ph), z + (.8 * math.sin(i / n * 3 + ph) * 3 if j in (0, 7) else 0)) for i in range(n + 1)] for j, (y, z) in enumerate(fall)]); x += b + g.uniform(1, 6)
def threadwall_(m, i=0, w=176, h=150, seed=3):
    "Thread on pegs, every colour there is, in the order of the rainbow and then of her own. The board's foot is at z=0."
    bx(m, W(i), -w / 2, w / 2, 0, 2.4, 0, h, .6); [bx(m, W(i), a, b, 0, 5, c, d, .6) for a, b, c, d in ((-w / 2 - 3, w / 2 + 3, -3, 1), (-w / 2 - 3, w / 2 + 3, h - 1, h + 3), (-w / 2 - 3, -w / 2 + 1, 0, h), (w / 2 - 1, w / 2 + 3, 0, h))]; nx, nz = int(w / 9.4), int(h / 11)
    C_ = ('red', 'damask_r3', 'ember', 'honey', 'gold', 'damask_r2', 'green', 'moss', 'sea', 'damask_r5', 'damask_r1', 'plaid', 'velvet', 'damask_r4', 'starch', 'linen'); g = rng(seed)
    for a in range(nx):
        for b in range(nz):
            x, z = -w / 2 + (a + .5) * w / nx, (b + .5) * h / nz; k = C_[min(len(C_) - 1, int((a + g.uniform(-.8, .8) + b * .3) / (nx + nz * .3) * len(C_))) if a > 0 else 0]
            if g.random() < .05: m.tube('oak', [(x, 2, z), (x, 9, z + .6)], .5, 5); continue
            m.lathe(k, [(3.7, 0), (3.7, 5.8), (1.3, 6.4)], 6, c=(x, 3, z), R=rotx(-90), caps=False); m.lathe('oak', [(1.3, 6.4), (0, 6.5)], 6, c=(x, 3, z), R=rotx(-90), caps=False)


# ---------------------------------------------------------------- stillroom
@prop()
def still(m):
    "A copper still on a brick hearth, with its swan neck, a worm in a tub and a jar that fills one drop at a time. 230 wide, 90 deep, 214 high."
    bx(m, 'brick', -98, 4, 0, 84, 0, 62, 1.); bx(m, 'slab', -102, 8, 0, 88, 62, 67, .8); cut(m, 'black', [(-66, 8), (-66, 34)] + [(-47 + 19 * math.cos(a), 34 + 14 * math.sin(a)) for a in np.linspace(math.pi, 0, 9)] + [(-28, 34), (-28, 8)], 1, (0, 84.4, 0)); m.tube('iron', [(-68, 85.6, 34), *[(-47 + 21 * math.cos(a), 85.6, 34 + 16 * math.sin(a)) for a in np.linspace(math.pi, 0, 9)], (-26, 85.6, 34)], 1.6, 6); [m.box('ember', (-58 + k * 7, 82.8 + k % 2, 11), (6, 5, 5), 1.4) for k in range(4)]
    m.lathe('copper', [(26, 67), (36, 72), (41, 86), (40, 100), (33, 114), (22, 122), (15, 128), (15, 134), (24, 142), (27, 154), (21, 168), (11, 176), (8, 182), (0, 183)], 22, c=(-47, 44, 0), caps=False); [m.lathe('gold', [(r, z - 1.4), (r + 1.6, z), (r, z + 1.4)], 22, caps=False, c=(-47, 44, 0)) for r, z in ((40.6, 92), (22, 122), (15, 131))]
    m.tube('copper', [(-47, 44, 180), (-45, 44, 198), (-32, 44, 208), (-12, 44, 204), (10, 44, 184), (34, 44, 158), (52, 44, 140)], [8, 7.4, 6.4, 5.4, 4.6, 3.8, 3.2], 9); [boss(m, 'gold', (-47 + 34 * math.cos(a), 44 + 34 * math.sin(a), 110), 1.6) for a in np.linspace(.4, 2.7, 6)]
    m.lathe('pine', [(29, 0), (32, 4), (34, 60), (36, 88), (33, 88), (32, 82), (0, 82)], 18, c=(66, 44, 24)); m.lathe('water', [(0, 0), (32, 0)], 18, c=(66, 44, 107)); [m.lathe('copper', [(31.6, z), (34.2, z + .2), (34.8, z + 5), (31.6, z + 5.2)], 18, caps=False, c=(66, 44, 0)) for z in (36, 74, 98)]; [bx(m, 'timber', 66 + s * 22 - 5, 66 + s * 22 + 5, 20, 68, 0, 24, .8) for s in (-1, 1)]
    m.tube('copper', [(66 + 24 * math.cos(a), 44 + 24 * math.sin(a), 141 - a * 2.4) for a in np.linspace(2.6, 2.6 + TAU * 2.2, 40)[:28 if M.TOL else 40:]], 2.8, 5 if M.TOL else 8);  # the rest of the worm is under water
    m.tube('copper', [(66, 76, 40), (66, 90, 38), (66, 92, 32)], 1.8, 7); bx(m, 'pine', 54, 78, 80, 102, 0, 12, .7); m.lathe('bottle', [(5, 0), (7, 2), (7.4, 9), (3, 14), (2.4, 17), (3, 18), (2, 18), (.01, 12)], 12, c=(66, 91, 12)); hit(m, -102, 8, 0, 88, 0, 180); hit(m, 30, 102, 8, 80, 0, 112)
@prop()
def dipbeam(m):
    "Two chains from the vault and a beam between them, for candles to hang from while they set. 320 long; z=0 is the top of the vault, the beam's underside is at -236."
    bx(m, 'pine', -160, 160, -4, 4, -236, -227, .8); [chain(m, (x, 0, 0), (x, 0, -227), .8) for x in (-120, 120)]; [m.tube('iron', [(x, 0, -236), (x, 0, -240), (x + 2, 0, -241)], .5, 5) for x in range(-150, 151, 20)]; hit(m, -160, 160, -4, 4, -236, -227)
def bunch(m, c, l, k, seed):
    g = rng(seed); x, y, z = c; m.tube('hide', [(x, y, z), (x, y, z - 3)], .6, 3); k_ = 1.3 if M.TOL else 1.  # fewer and larger
    for q in range(6 if M.TOL else 9):
        a = g.uniform(0, TAU); s = l * g.uniform(.75, 1); e = np.array([x + math.cos(a) * s * .24, y + math.sin(a) * s * .24, z - 3 - s]); m.tube('green', [(x, y, z - 2), tuple(np.array([x, y, z - 3 - s * .4]) + (e - [x, y, z]) * [.4, .4, 0]), tuple(e)], .4, 3)
        for j in range(3): p = np.array([x, y, z - 3 - s * (.45 + .2 * j)]) + (e - [x, y, 0]) * [.3 + .22 * j] * np.array([1, 1, 0]); b = g.uniform(0, TAU); d = np.array([math.cos(b) * 3.4, math.sin(b) * 3.4, -3]) * k_; u = np.array([-math.sin(b) * 1.5, math.cos(b) * 1.5, 0]) * k_; m.quad(k, [p, p + d * .5 + u, p + d, p + d * .5 - u], uv=((0, 0), (1, 0), (1, 1), (0, 1)), two=True)
def herbrail_(m, w=200, drop=20, seed=2):
    "A pole on cords with herbs tied along it, upside down. Hangs from z=0."
    g = rng(seed); [m.tube('hide', [(s * w * .42, 0, 0), (s * w * .42, 0, -drop)], .6, 3) for s in (-1, 1)]; m.tube('pinev', [(-w / 2, 0, -drop), (w / 2, 0, -drop)], 2., 6); n = int(w / 15)
    for i in range(n): bunch(m, (-w / 2 + (i + .5) * w / n, 0, -drop - 1), g.uniform(20, 34), ('leaf', 'green', 'honey', 'damask_r4', 'leaf', 'starch', 'sea')[int(g.integers(7))], seed * 40 + i)
@prop()
def seedchest(m):
    "Seventy-two small drawers, each with a brass pull and a label in a round hand. 150 wide, 38 deep, 168 high."
    bx(m, 'pine', -75, 75, 0, 36, 10, 150, .8); bx(m, 'pine', -78, 78, 0, 39, 0, 10, 1.); bx(m, 'pine', -79, 79, 0, 40, 150, 156, 1.); top = [(-76, 0)] + [(-76 + 152 * i / 20, 3 + 9 * math.sin(math.pi * i / 20)) for i in range(21)] + [(76, 0)]; cut(m, 'pine', top, 2.4, (0, 35, 156)); g = rng(8)
    for a in range(9):
        for b in range(8): x, z = -66.6 + a * 16.6, 19 + b * 17.2; o = 3.4 if g.random() < .07 else 0; bx(m, 'pine', x - 7.4, x + 7.4, 34, 37 + o, z - 7.4, z + 7.4, .5, 'y') if o or not M.TOL else raised(m, 'pine', x - 8, x + 8, z - 8, z + 8, 36, 1., .9); m.box('parch', (x, 37.1 + o, z + 2.8), (8, .2, 4.4), 0, faces='Y'); m.lathe('gold', [(.8, 0), (1.5, 2), (0, 2.8)], 6, caps=False, c=(x, 37 + o, z - 3), R=rotx(-90))
    hit(m, -78, 78, 0, 39, 0, 156)


# ---------------------------------------------------------------- cellar
def cask_(m, r=84, i=4):
    "A great cask lying on its cradle, its carved face looking along +y. Its middle is r+14 up."
    z = r + 14; L_ = 60; m.lathe(W(i), [(r * .94, 1), (r, 3), (r * 1.03, 26), (r, L_ - 4), (r * .985, L_), (r * .90, L_), (r * .90, L_ - 5), (0, L_ - 5)], 40, c=(0, 0, z), R=rotx(-90), caps=False); [m.lathe('fgold', [(r * q + 1.6, y + .2), (r * q + 1.6, y + 5), (r * q, y + 5.3)], 40, c=(0, 0, z), R=rotx(-90), caps=False) for q, y in ((1.02, 12), (1.02, 42), (.99, 53))]
    f = L_ - 4.6; [bx(m, V(i), -r * .9 + k * r * 1.8 / 9 + .5, -r * .9 + (k + 1) * r * 1.8 / 9 - .5, f - .6, f, z - math.sqrt(max(0, (r * .88) ** 2 - (max(abs(-r * .9 + k * r * .2), abs(-r * .9 + (k + 1) * r * .2))) ** 2)) + 1, z + math.sqrt(max(0, (r * .88) ** 2 - (max(abs(-r * .9 + k * r * .2), abs(-r * .9 + (k + 1) * r * .2))) ** 2)) - 1, 0, 'y') for k in range(1, 8)]
    for k in range(7):  # a vine round the face, with grapes, in relief
        a = math.radians(20 + k * 23.5); p = (r * .66 * math.cos(a), f + 1, z + r * .66 * math.sin(a)); b = a + .2; m.tube('fgold', [(r * .72 * math.cos(b_), f + 1, z + r * .72 * math.sin(b_)) for b_ in np.linspace(a - .2, a + .2, 4)], 1.1, 4); [m.lathe('fgarnet', [(0, -2.2), (2.2, 0), (0, 2.2)], 6, caps=False, c=(p[0] * .88 + dx, f + 1.4, z + (p[2] - z) * .88 + dz)) for dx, dz in ((0, 0), (3.4, .6), (-3.2, .8), (1.6, -3.2), (-1.6, -3.), (0, -6))]
    cut(m, 'fgold', [(0, 24), (13, 6), (10, -14), (0, -22), (-10, -14), (-13, 6)], 2, (0, f, z)); cut(m, W(i), [(0, 19), (9.6, 5), (7.4, -11), (0, -17), (-7.4, -11), (-9.6, 5)], 2.8, (0, f, z)); m.tube('fgold', [(0, f, z - r * .62), (0, f + 13, z - r * .62), (0, f + 13, z - r * .62 - 7)], [2.4, 2.4, 1.8], 8); m.tube('fgold', [(-4, f + 9, z - r * .62 + 4), (4, f + 9, z - r * .62 + 4)], 1.1, 6)
    for y in (6, 46): cut(m, W(i), Polygon([(-r * .92, 0), (r * .92, 0), (r * .92, r * .62), (-r * .92, r * .62)]).difference(Polygon([(r * 1.04 * math.cos(a), z + r * 1.04 * math.sin(a)) for a in np.linspace(0, TAU, 41)])), 9, (0, y, 0))
    hit(m, -r, r, 0, L_, 0, z + r * .9)
def bottlewall_(m, w=300, h=230, seed=2, nz=7):
    "A wall of bottles in a niche, with the light behind them. Six kinds of glass; three quarters full."
    i = 4; g = rng(seed); nx = int(w / 17); [m.quad('wonder', [(x + w * .26, y, 4), (x - w * .26, y, 4), (x - w * .26, y, h), (x + w * .26, y, h)], uv=((.27, .06), (.48, .06), (.48, .46), (.27, .46))) for x, y in ((-w * .24, 1.2), (w * .24, 1.3), (0, 1.5), (-w * .24, 1.7), (w * .24, 1.8))]; bx(m, W(i), -w / 2, w / 2, 0, 1, 0, h, 0); [bx(m, W(i), x0, x1, 0, 30, z0, z1, .8) for x0, x1, z0, z1 in ((-w / 2 - 7, -w / 2, 0, h), (w / 2, w / 2 + 7, 0, h), (-w / 2 - 7, w / 2 + 7, h, h + 7), (-w / 2 - 7, w / 2 + 7, 0, 7))]
    for j in range(1, nz): z = 7 + (h - 7) * j / nz; bx(m, W(i), -w / 2, w / 2, 2, 27, z - 1.6, z + 1, .4, 'xXy'); m.tube('fgold', [(-w / 2, 27.4, z - .3), (w / 2, 27.4, z - .3)], .6, 3)
    for a in range(nx):
        for b in range(nz):
            if g.random() < .22: continue
            x, z = -w / 2 + (a + .5) * w / nx + g.uniform(-1.4, 1.4), 8 + (h - 7) * b / nz; s = (h - 7) / nz / 33 * g.uniform(.84, 1.02); k = ('bottle', 'fgarnet', 'amber', 'bottle', 'sea', 'red')[int(g.integers(6))]; r = 4.6 * min(1.25, s * 1.2); t = Mesh(); t.lathe(k, [(r * .95, 0), (r, 15 * s), (r * .4, 20 * s), (r * .34, 25.6 * s), (r * .48, 26.4 * s), (0, 27.4 * s)], 8, c=(x, 15 + g.uniform(-2, 3), z), caps=False); front(m, t)
    top = [(-w / 2 - 7, 0)] + [(-w / 2 - 7 + (w + 14) * k / 24, 4 + 16 * math.sin(math.pi * k / 24) ** 1.2) for k in range(25)] + [(w / 2 + 7, 0)]; cut(m, W(i), top, 3, (0, 26, h + 7)); boss(m, 'fgold', (0, 29, h + 15), 5); hit(m, -w / 2 - 7, w / 2 + 7, 0, 30, 0, h)


# ---------------------------------------------------------------- well
@prop()
def wallfountain(m):
    "Water comes out of the wall into three shells, one under the other. 210 wide, 104 deep, 300 high."
    cut(m, 'dressed', [(-92, 0), (-92, 176)] + [(92 * -math.cos(a), 176 + 104 * math.sin(a)) for a in np.linspace(0, math.pi, 25)] + [(92, 176), (92, 0)], 5, (0, 0, 0)); m.tube('dressed', [(-94, 6, 0), (-94, 6, 176)] + [(-94 * math.cos(a), 6, 176 + 106 * math.sin(a)) for a in np.linspace(0, math.pi, 25)] + [(94, 6, 176), (94, 6, 0)], 5, 8)
    for k in range(13):  # a fan of ribs behind it
        a = math.pi * (k + .5) / 13; m.tube('fpearl' if k % 2 else 'starch', [(12 * math.cos(a), 6, 180 + 12 * math.sin(a)), (78 * math.cos(a), 7, 180 + 82 * math.sin(a))], [3, 9], 7)
    for r, y, z, h in ((26, 26, 168, 14), (44, 40, 112, 20), (92, 6, 24, 30)):
        n = 28; q = lambda a, s, up: (r * s * (1 + .05 * math.cos(a * 11)) * math.cos(a), max(2, y * (0 if r > 80 else .45) + r * s * (1 + .05 * math.cos(a * 11)) * (1.04 if r > 80 else 1) * math.sin(a)), z + up)
        rows = [(.2, -h), (.62, -h * .72), (.92, -h * .2), (1., 1.6), (.94, 1.8), (.86, -h * .22)]; A = np.linspace(0, math.pi, n + 1); cloth(m, 'starch' if r < 80 else 'dressed', [[q(a, s, u) for a in A] for s, u in rows]); P = [q(a, .88, -h * .18) for a in A]; c = np.array([0, 3, z - h * .18]); m.tris('water', np.array([[c, P[i], P[i + 1]] for i in range(n)]))
    m.lathe('dressed', [(30, 0), (24, 5), (18, 10)], 16, c=(0, 34, 0)); m.lathe('dressed', [(.01, -4), (15, 0), (17, 4), (13, 8), (.01, 8)], 18, c=(0, 4, 190), R=rotx(-90)); m.lathe('fpearl', [(.01, 0), (11, 2), (12.5, 5), (9, 7), (5, 9)], 16, c=(0, 11, 190), R=rotx(-90)); m.tube('fgold', [(0, 12, 190), (0, 22, 189), (0, 27, 186)], [4, 3.6, 4.4], 10); hit(m, -94, 94, 0, 96, 0, 56); hit(m, -44, 44, 0, 60, 0, 190)
def fall_(m):
    for w, y0, z0, y1, z1 in ((8, 27, 186, 32, 166), (26, 49, 167, 58, 112), (48, 74, 111, 82, 24)):
        P = [(y0 + (y1 - y0) * math.sin(t * math.pi / 2), z0 + (z1 - z0) * t ** 1.6) for t in np.linspace(0, 1, 6)]
        for (a, b), (c, d), t0, t1 in zip(P, P[1:], np.linspace(0, 1, 6), np.linspace(0, 1, 6)[1:]): [m.quad('fall', [(w / 2 * q, c + e, d), (-w / 2 * q, c + e, d), (-w / 2 * q, a + e, b), (w / 2 * q, a + e, b)], uv=((w / 60 + o, t1 + o), (o, t1 + o), (o, t0 + o), (w / 60 + o, t0 + o)), two=True) for q, e, o in ((1, 0, .1), (.7, 2.5, .55))]
@prop('effect', flow={'fall': ('v', -1, 1.1)})
def fountainfall(m): "The water in it, falling."; fall_(m)
@prop()
def rowboat(m):
    "A small boat hung on four ropes, 300 long along x, with a lamp and a blanket in it. z=0 is the ceiling; the keel is at -200."
    n = 20; H_ = [[] for _ in range(9)]
    for i in range(n + 1):
        t = i / n * 2 - 1; b = 44 * (1 - abs(t) ** 2.4) ** .8; sheer = 14 * t * t; keel = 16 * abs(t) ** 3
        for j in range(9): a = (j / 8 - .5) * math.pi; H_[j].append((t * 150, b * math.sin(a) * (abs(math.sin(a)) ** .15 if a else 1), -200 + keel + (46 + sheer - keel) * (1 - math.cos(a)) ** .9))
    cloth(m, 'drift', H_); [m.tube('drift', [H_[j][i] for i in range(n + 1)], 2.2, 6) for j in (0, 8)]; m.tube('drift', H_[4], 2.4, 6); [m.tube('driftv', [H_[j][i] for j in range(9)], 1.1, 5) for i in range(3, n - 1, 3)]; [bx(m, 'drift', x - 9, x + 9, -36, 36, -172, -169, .6) for x in (-60, 20)]
    for x in (-105, 105):
        for s in (-1, 1): m.tube('hide', [(x, s * 26, -148), (x * .96, s * 20, 0)], 1., 5)
    [m.tube('drift', [(-80, y, -166), (120, y + 6, -160)], 1.6, 7) for y in (-12, 10)]; [cut(m, 'drift', [(-20, -5), (20, -7), (20, 7), (-20, 5)], 1.4, (136, y + 6, -159), rotx(90)) for y in (-12, 10)]; cloth(m, S(5), [[(60 + 30 * u, y, -167 + 5 * math.sin(u * 5) * .3 + (20 if abs(y) > 33 else 0) - (6 if abs(y) > 38 else 0)) for u in np.linspace(0, 1, 6)] for y in (-43, -38, -30, -10, 10, 30, 38, 43)])
def cord(m, mat, P, r):
    "A thin cord along a wall: only the side that looks into the room."
    P = np.array(P, float); d = np.gradient(P, axis=0); s = np.cross((0, 1., 0), d); s = s / np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9) * r; a, b = P + s, P - s; T = np.concatenate([np.stack([a[:-1], b[:-1], b[1:]], 1), np.stack([a[:-1], b[1:], a[1:]], 1)]); f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1] < 0; T[f] = T[f][:, ::-1]; m.tris(mat, T)
def scallop(m, mat, c, s, R=None, n=6):
    "A ribbed shell lying against something, its hinge down, s from the hinge to the middle, looking along +y."
    B = np.linspace(-.95, .95, n + 1); at = lambda b, q, y: (s * 1.5 * q * math.sin(b) * .62, s * y, s * (-.5 + 1.5 * q * math.cos(b * .8))); a = (0, s * .14, -s * .5); I = [at(b, .62, .36 if k % 2 else .2) for k, b in enumerate(B)]; O = [at(b, 1. if k % 2 else .9, .02) for k, b in enumerate(B)]; T = []
    for k in range(n): T += [[a, I[k], I[k + 1]], [I[k], O[k], O[k + 1]], [I[k], O[k + 1], I[k + 1]]]
    T = np.array(T, float); f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1] < 0; T[f] = T[f][:, ::-1]; t = Mesh(); t.tris(mat, T); m.add(t, c, R=R, collide=False)
def netdrape_(m, w=220, h=130, seed=4):
    "A fishing net slung along a wall with glass floats and a few shells in it. Hung from z=0."
    g = rng(seed); nx, nz = int(w / 11), int(h / 11); Y = lambda u, v: 3 + 5 * math.sin(u * 7 + v * 3) ** 2; Zt = lambda u: -20 * (1 - abs(math.cos(u * math.pi * 2))); P = lambda u, v: (-w / 2 + w * u, Y(u, v), Zt(u) - h * v * (.72 + .28 * math.sin(u * math.pi * 3 + 1) ** 2))
    for k in range(-nz, nx + 1):
        A = [P((k + t) / nx, t / nz) for t in range(nz + 1) if 0 <= k + t <= nx]; B = [P((k + nz - t) / nx, t / nz) for t in range(nz + 1) if 0 <= k + nz - t <= nx]; [cord(m, 'hide', q, .36) if M.TOL else m.tube('hide', q, .32, 3) for q in (A, B) if len(q) > 1]
    m.tube('hide', [P(u, 0) for u in np.linspace(0, 1, 24)], 1., 4); [m.tube('iron', [(-w / 2 + w * u, 0, 1), (-w / 2 + w * u, 8, 2)], 1., 4) for u in (0, .5, 1)]
    for _ in range(7): u, v = g.uniform(.06, .94), g.uniform(.3, .95); x, y, z = P(u, v); r = g.uniform(4.5, 8); m.lathe(('bottle', 'sea', 'amber')[int(g.integers(3))], [(0, -r), (r * .7, -r * .7), (r, 0), (r * .7, r * .7), (0, r)], 10, c=(x, y + r, z), caps=False)
@prop()
def grotto(m):
    "A seat in a niche of shells for one, 130 wide, 74 deep, 230 high."
    n = 12; g = rng(9); R0 = lambda a, z: 60 * (1 if z < 150 else math.sqrt(max(.02, 1 - ((z - 150) / 78) ** 2)))
    G = [[(R0(a, z) * math.cos(a), 70 - R0(a, z) * 1.1 * math.sin(a) if z < 229 else 12, z) for a in np.linspace(0, math.pi, n + 1)] for z in (0, 40, 90, 150, 180, 205, 222, 228)]; cloth(m, 'dressed', G); [bx(m, 'dressed', s * 66 - 8, s * 66 + 8, 0, 74, 0, 160, 1.) for s in (-1, 1)]
    out = Polygon([(-76, 150), (-76, 170)] + [(-76 * math.cos(a), 170 + 74 * math.sin(a)) for a in np.linspace(0, math.pi, 21)] + [(76, 170), (76, 150)]).difference(Polygon([(-58, 140), (-58, 150)] + [(-58 * math.cos(a), 150 + 76 * math.sin(a)) for a in np.linspace(0, math.pi, 21)] + [(58, 150), (58, 140)])); cut(m, 'dressed', out, 12, (0, 62, 0))
    for k in range(110):
        a, z = g.uniform(.12, math.pi - .12), g.uniform(52, 212); r = R0(a, z) - 1; x, y = r * math.cos(a), 70 - r * 1.1 * math.sin(a); s = g.uniform(4.5, 9.5); q = lambda a, z: np.array([R0(a, z) * math.cos(a), 70 - R0(a, z) * 1.1 * math.sin(a), z]); u = q(a, z + 1) - q(a, z - 1); u /= np.linalg.norm(u); o = np.cross(u, q(a + .01, z) - q(a - .01, z)); o /= np.linalg.norm(o); o *= 1 if o @ (np.array([0, 40, 120]) - (x, y, z)) > 0 else -1; scallop(m, ('starch', 'bone', 'fpearl', 'damask_r5')[k % 4], np.array([x, y, z]) + o * .6, s, np.stack([np.cross(o, u), o, u], 1) @ roty(g.uniform(0, 360)))  # its back to the wall
    for k in range(17): a = math.pi * (k + .5) / 17; scallop(m, 'starch' if k % 2 else 'fpearl', (67 * -math.cos(a), 68, 160 + 72 * math.sin(a)), 8, roty(90 - math.degrees(math.pi - a)), 8)
    bx(m, 'dressed', -58, 58, 18, 66, 0, 32, 1.4); bx(m, S(5), -54, 54, 16, 64, 32, 38, 2.2); [hit(m, a, b, 0, 74, 0, 200) for a, b in ((-74, -58), (58, 74))]; hit(m, -58, 58, 0, 66, 0, 34); hit(m, -58, 58, 0, 14, 0, 220)


OWN = [n for n in REG if n not in _B]
