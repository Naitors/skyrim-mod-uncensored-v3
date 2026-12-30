"""What the winter garden, the treasury, the observatory and the balcony are made of. The front faces +y; what stands against a wall has its back at y=0."""
import math
import numpy as np
from shapely.geometry import Polygon
import meshlib as M, castle_props as CP
from meshlib import Mesh, rotx, roty, rotz
from props import prop, R as REG
from house_props import rng, cloth, I3
from castle_props import box, beam, cut, peg, boss, rect, chain, candle_, green, trail, leaf, leaves, drift_, icicles_
from wonders import bx, hit, cell

_B = set(REG); TAU = 2 * math.pi
def ball(m, mat, c, r, n=10): m.lathe(mat, [(0, -r), (r, 0), (0, r)] if r < 2 and M.TOL else [(0, -r), (r * .62, -r * .78), (r * .95, -r * .3), (r * .95, r * .3), (r * .62, r * .78), (0, r)], n, c=c, caps=False)
def spark(m, k, c, d, s):
    "One small light of the sheet of eight, s across, facing d and its other side."
    d = np.array(d, float); d /= np.linalg.norm(d); a = np.cross([0, 0, 1.] if abs(d[2]) < .9 else [0, 1., 0], d); a /= np.linalg.norm(a); b = np.cross(d, a); c = np.array(c, float); u0, v0, u1, v1 = cell(k); h = s / 2; m.quad('wonder', [c - a * h - b * h, c + a * h - b * h, c + a * h + b * h, c - a * h + b * h], uv=((u0, v1), (u1, v1), (u1, v0), (u0, v0)), two=True)
def petals(m, mat, c, r, d, n=5, heart='gold', back=True, small=False):
    "An open flower at c, looking along d. back: whether it is seen from behind. small: far from any eye, one triangle to a petal."
    w = .38
    if M.TOL: w, n = (.38, n) if n < 6 else (.46, max(5, n - 2))
    d = np.array(d, float); d /= np.linalg.norm(d); a = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); a /= np.linalg.norm(a); b = np.cross(d, a); c = np.array(c, float); T = []
    for k in range(n): t = k * TAU / n; u = a * math.cos(t) + b * math.sin(t); s = -a * math.sin(t) + b * math.cos(t); T += [[c, c + u * r * .92 + s * r * .42 + d * r * .28, c + u * r * .92 - s * r * .42 + d * r * .28]] if small and M.TOL else [[c, c + u * r * .6 + s * r * w + d * r * .3, c + u * r + d * r * .18], [c, c + u * r + d * r * .18, c + u * r * .6 - s * r * w + d * r * .3]]
    T = np.array(T); m.tris(mat, T); m.tris(mat, T[:, ::-1]) if back or not M.TOL else None; m.lathe(heart, [(r * .16, 0), (0, r * .2)], 3 if small else 4, c=c + d * r * .05, caps=False)


# ---------------------------------------------------------------- the fall
_f = lambda x, z: 26 * math.sin(x * .021 + z * .013 + 1) + 15 * math.sin(x * .047 - z * .031) + 9 * math.sin(x * .09 + z * .083 + 2)
LEDGE = 610
def deep_(x, z):
    "How far the rock stands out from the wall."
    low = 34 + .5 * abs(_f(x, z)); high = 128 + _f(x, z) * .9; k = min(1, max(0, (z - 196) / 120)); d = low + (high - low) * (k * k * (3 - 2 * k)); e = min(1, (252 - abs(x)) / 90); return max(0, d * max(0, e) ** .6 * (1 if z < LEDGE else max(0, 1 - ((z - LEDGE) / 150) ** 2) ** .5))
@prop()
def fallrock(m):
    "The living rock behind the fall, 500 wide and 760 high, with a way through it that one has to be behind the water to see."
    X, Z = np.linspace(-252, 252, 31 if M.TOL else 37), np.linspace(0, LEDGE + 150, 37 if M.TOL else 47); P = np.array([[(x, deep_(x, z), z) for x in X] for z in Z]); T = []
    for i in range(len(Z) - 1):
        for j in range(len(X) - 1):
            if abs((X[j] + X[j + 1]) / 2) < 52 and Z[i] < 188: continue
            a, b, c, d = P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]; T += [[b, a, d], [b, d, c]]
    m.tris('rock', np.array(T)); g = rng(3)
    for x in (-56, 56): m.quad('rock', [(x, 0, 0), (x, 60, 0), (x, 60, 196), (x, 0, 196)][::1 if x < 0 else -1])
    for _ in range(13):
        s = g.choice((-1, 1)); x = s * g.uniform(140, 245); r = g.uniform(16, 38); y = deep_(x, 0) + g.uniform(0, 20); m.sdf('rock', (lambda c, r, q: lambda p: np.linalg.norm((p - c) / [1, .8, .7], axis=-1) - r - 3 * np.sin(p[..., 0] * .2 + q) * np.sin(p[..., 1] * .23) * np.sin(p[..., 2] * .19))(np.array([x, y, r * .3]), r, _), (x - r - 6, y - r, -2), (x + r + 6, y + r, r + 8), 8.5 if M.TOL else 6.5)
    [hit(m, a, b, 0, 48, 0, 196) for a, b in ((-250, -56), (56, 250))]; hit(m, -230, 230, 0, 120, 210, LEDGE + 60)
@prop()
def pool(m):
    "The basin it falls into: a low kerb in half an egg, 440 by 300. The water is a thing of its own."
    P = [(8, 0), (10, 5), (10, 21), (13, 23), (13, 28), (-13, 28), (-13, 23), (-10, 21), (-10, 0)]; A = np.linspace(0, TAU, 57); sc = 256; T, U = [], []; at = lambda a, o: ((206 + o) * math.cos(a), 262 + (126 + o) * math.sin(a))
    for a, b in zip(A, A[1:]):
        for (o, z), (q, w) in zip(P, P[1:]): f = [(*at(a, o), z), (*at(b, o), z), (*at(b, q), w), (*at(a, q), w)]; T += [[f[0], f[1], f[2]], [f[0], f[2], f[3]]]
    m.tris('dressed', np.array(T)); [m.col.append(('box', np.array([*at((a + b) / 2, 0), 14.]), np.array([12, math.dist(at(a, 0), at(b, 0)) / 2 + 2, 14.]), rotz(math.degrees(math.atan2(126 * math.cos((a + b) / 2), -206 * math.sin((a + b) / 2))) - 90))) for a, b in zip(A[::4], A[4::4])]; hit(m, -170, 170, 170, 354, 0, 22)
def disc_(m, mat, z): c = (0, 262, z); P = [(200 * math.cos(a), 262 + 120 * math.sin(a), z) for a in np.linspace(0, TAU, 41)]; m.tris(mat, np.array([[c, a, b] for a, b in zip(P, P[1:])]))
@prop()
def poolice(m): "Frozen over."; disc_(m, 'ice', 19); drift_(m, 150, 60, 10, (-90, 300, 19), 5, half=False); drift_(m, 110, 50, 8, (100, 250, 19), 6, half=False)
@prop()
def poolwater(m): "And not."; disc_(m, 'water', 19); [m.lathe('leaf', [(.01, 0), (9, .3), (10, .6), (.01, .9)], 9, c=(x, y, 19.4)) for x, y in ((-140, 300), (-120, 318), (130, 310), (152, 288), (90, 340))]; [petals(m, 'starch', (x, y, 21), 7, (0, .2, 1), 8) for x, y in ((-132, 306), (140, 300))]
def way(x, z):
    "Where the water comes down: out from the ledge, then nearly straight."
    t = max(0., LEDGE + 26 - z); return deep_(x * .9, LEDGE - 30) + 10 + 40 * (1 - math.exp(-t / 160)) + 14 * t / LEDGE
@prop()
def fallice(m):
    "The fall as the winter left it."
    g = rng(21)
    for k in range(46):
        x = -122 + 244 * (k % 23 + g.uniform(.1, .9)) / 23; r0 = g.uniform(5, 13) * (1.3 if k < 23 else .9); z1 = g.uniform(LEDGE - 10, LEDGE + 30); z0 = 14 if g.random() < .55 or k < 12 else g.uniform(60, 420); n = 11; y = (0 if k < 23 else 9)
        rows = [(x + 3 * math.sin(z * .02 + k), way(x, z) + y, z, max(.4, r0 * ((.45 + .55 * (z1 - z) / z1) if z0 < 20 else ((z - z0) / (z1 - z0)) ** .6) * (1 + .24 * math.sin(z * .055 + k * 2)))) for z in np.linspace(z1, z0, n)]; m.tube('ice', [q[:3] for q in rows], [q[3] for q in rows], 7)
    icicles_(m, 250, 120, 26, (0, way(0, LEDGE) + 8, LEDGE + 6), 9); [m.sdf('ice', (lambda c, r: lambda p: np.linalg.norm((p - c) / [1.3, 1, .7], axis=-1) - r - 3 * np.sin(p[..., 0] * .17) * np.sin(p[..., 1] * .2))(np.array([x, way(x, 20), 16.]), r), (x - 1.4 * r - 6, way(x, 20) - r - 5, 6), (x + 1.4 * r + 6, way(x, 20) + r + 5, 20 + r), 5) for x, r in ((-80, 26), (-20, 33), (50, 30), (100, 22))]; hit(m, -126, 126, 176, 206, 0, 500)
def water_(m, still=False):
    zs = np.linspace(LEDGE + 24, 20, 17)
    for w, dy, o, k in ((250, 0, 0, 14), (226, 7, .37, 12), (160, 13, .71, 8)):
        G = np.linspace(-w / 2, w / 2, k + 1); Pt = lambda x, z: (x * (1 + .05 * (LEDGE - z) / LEDGE), way(x, z) + dy + 3 * math.sin(x * .09 + z * .01), z)
        for a, b in zip(G, G[1:]):
            for z, y in zip(zs, zs[1:]): m.quad('fall', [Pt(b, y), Pt(a, y), Pt(a, z), Pt(b, z)], uv=((b / 110 + o, -y / 190), (a / 110 + o, -y / 190), (a / 110 + o, -z / 190), (b / 110 + o, -z / 190)), two=True)
    for x in np.linspace(-96, 96, 11):  # where it lands
        for h, y in ((20, 0), (13, 10)): m.quad('fall', [(x + 16, way(x, 20) + y + 6, 18), (x - 16, way(x, 20) + y + 6, 18), (x - 19, way(x, 20) + y + 16, 18 + h), (x + 19, way(x, 20) + y + 16, 18 + h)], uv=((.5 + x / 90, .1), (.2 + x / 90, .1), (.2 + x / 90, 0), (.5 + x / 90, 0)), two=True)
@prop('effect', flow={'fall': ('v', -1, 2.6)})
def fallwater(m): "The fall, falling."; water_(m)
@prop('effect')
def fallwater_still(m): "The fall, for those who would rather nothing moved."; water_(m)


# ---------------------------------------------------------------- what grows
def limbs(seed=5):
    "The branches of the old tree: paths with their thickness, and the places where leaves sit."
    g = rng(seed); B, tips = [], []
    def go(p, d, l, r, k):
        P, d = [np.array(p, float)], np.array(d, float); n = 5
        for i in range(n): d = d + g.normal(0, .16, 3) + [0, 0, .10 if k else .02]; d /= np.linalg.norm(d); P.append(P[-1] + d * l / n)
        B.append((P, np.linspace(r, r * .62, n + 1)))
        if k >= 2: tips.extend(P[2:])
        if k == 4: return
        for q in range(3 if k < 2 else 2): a = g.uniform(0, TAU); e = g.uniform(.55, .95); s = np.cross(d, [0, 0, 1.] if abs(d[2]) < .95 else [1., 0, 0]); s /= np.linalg.norm(s); t = np.cross(d, s); go(P[-1 if q < 2 else 3], d * math.cos(e) + (s * math.cos(a) + t * math.sin(a)) * math.sin(e), l * g.uniform(.62, .8), r * .58, k + 1)
    go((0, 0, 0), (.05, .03, 1), 190, 21, 0); return B, tips
@prop()
def oldtree(m):
    "Older than the roof. Bare, it is a drawing of itself."
    for P, r in limbs()[0]: m.tube('timber', *((P, r, 9 if r[0] > 8 else 6 if r[0] > 3 else 4) if not M.TOL or r[0] > 3 else (P[::2] + P[-1:], [*r[::2], r[-1]], 3)))
    for a in np.linspace(.3, 6, 6): m.tube('timber', [(0, 0, 26), (math.cos(a) * 24, math.sin(a) * 24, 10), (math.cos(a) * 52, math.sin(a) * 52, 1)], [15, 9, 3], 7)
    hit(m, -20, 20, -20, 20, 0, 190)
def crown(m, seed, per, mats, size, blossom=0.):
    g = rng(seed)
    for p in limbs()[1]:
        for _ in range(per):
            q = p + g.normal(0, 13, 3); d = g.normal(0, 1, 3) + [0, 0, -.3]
            if g.random() < blossom: petals(m, 'starch', q, size * .62, g.normal(0, 1, 3) + [0, 0, .5], 5, small=True)
            else: leaf(m, mats[int(g.integers(len(mats)))], q, d, np.array([0, 0, 1.]), size * g.uniform(.8, 1.3), size * .62)
    leaves(m)
@prop()
def treesnow(m): "Snow along the tops of its branches."; [m.tube('snowbank', [p + [0, 0, w * .55] for p, w in zip(P, r)], [min(5, w * .8 + .8) for w in r], 5) for P, r in limbs()[0][1:46]]
@prop()
def treeleaves(m): "Green again."; crown(m, 3, 5, ('leaf', 'moss', 'green'), 15)
@prop()
def treebloom(m): "And in flower, in midwinter."; crown(m, 4, 3, ('leaf', 'moss'), 17, .5)
@prop('effect')
def treelights(m): "Small lights in it that nobody hung there."; g = rng(8); L = limbs()[1]; [spark(m, "warm" if k % 3 else "star", L[int(g.integers(len(L)))] + [0, 0, -9], (math.cos(k), math.sin(k), 0), g.uniform(9, 17)) for k in range(40)]
def bed_(m, w=220, d=110, k=2, seed=1):
    "A bed with a kerb, w wide and d deep, its middle at 0, 0. k: 0 under snow, 1 newly planted, 2 green, 3 in full flower."
    for a, b, c, e in ((-w / 2, w / 2, -d / 2, -d / 2 + 9), (-w / 2, w / 2, d / 2 - 9, d / 2), (-w / 2, -w / 2 + 9, -d / 2 + 9, d / 2 - 9), (w / 2 - 9, w / 2, -d / 2 + 9, d / 2 - 9)): bx(m, 'dressed', a, b, c, e, 0, 26, 1.5)
    bx(m, 'char', -w / 2 + 8, w / 2 - 8, -d / 2 + 8, d / 2 - 8, 8, 20, 0); hit(m, -w / 2, w / 2, -d / 2, d / 2, 0, 24); g = rng(seed * 7 + k)
    if k == 0:
        drift_(m, w - 14, d - 14, 16, (0, 0, 19), seed, half=False)
        for _ in range(int(w * d / 1300)): x, y = g.uniform(-w / 2 + 16, w / 2 - 16), g.uniform(-d / 2 + 16, d / 2 - 16); [m.tube('timber', [(x, y, 20), (x + g.normal(0, 7), y + g.normal(0, 7), g.uniform(38, 66))], [1.1, .4], 4) for _ in range(3)]
        return
    n = int(w * d / (900 if k == 1 else 700))
    for i in range(n):
        x, y = g.uniform(-w / 2 + 17, w / 2 - 17), g.uniform(-d / 2 + 17, d / 2 - 17); h = g.uniform(14, 24) if k == 1 else g.uniform(24, 46) * (1.25 - .5 * abs(y) / (d / 2)); t = int(g.integers(3))
        if k == 1: green(m, (x, y, 20), 5, h, seed * 100 + i, 7, None); continue
        green(m, (x, y, 20), 10 if M.TOL else 9, h * .8, seed * 100 + i, 10 if t else 15, None, 'moss' if t else 'green')
        if t and (k == 3 or i % 3 == 0):
            for _ in range(2 if k == 3 else 1): q = (x + g.normal(0, 5), y + g.normal(0, 5), 20 + h * g.uniform(.9, 1.25)); m.tube('green', [(x, y, 20), q], .5, 3); petals(m, ('starch', 'damask_r5', 'damask_r4', 'honey', 'starch')[(seed + int(g.integers(3))) % 5], q, g.uniform(5.4, 8.6), (g.normal(0, .5), g.normal(0, .5), 1), int(g.integers(5, 8)))
def trellis_(m, w=180, h=230, k=2, seed=1):
    "A lattice on the wall and what climbs it. k: 0 bare and iced, 1 new shoots, 2 leaves, 3 roses."
    n = max(2, round(w / 30)); [bx(m, 'timber', x - 1.6, x + 1.6, 3, 5.4, 0, h, 0 if M.TOL else .3, 'yz') for x in np.linspace(-w / 2, w / 2, n + 1)]; [bx(m, 'timber', -w / 2 - 3, w / 2 + 3, 1, 3.4, z - 1.6, z + 1.6, 0 if M.TOL else .3, 'y') for z in np.linspace(24, h - 6, max(3, round(h / 38)))]; g = rng(seed + 50)
    for s in range(max(3, int(w / 34))):
        x = -w / 2 + w * (s + g.uniform(.2, .8)) / max(3, int(w / 34)); top = h * g.uniform(.72, 1.08) * (.45 if k == 1 else 1); P = [(x, 6, 12)]
        while P[-1][2] < top: P.append((float(np.clip(P[-1][0] + g.normal(0, 11), -w / 2, w / 2)), 6.4 + g.uniform(0, 2.6), P[-1][2] + 22))
        if k == 0: m.tube('timber', P, np.linspace(1.6, .5, len(P)), 5); continue
        trail(m, P, seed * 31 + s, int(top * (.18 if k == 1 else .32)), 'moss' if s % 3 else 'leaf', 10 if k == 1 else 14, 1.1)
        if k >= 2: [petals(m, ('starch', 'damask_r4')[(s + seed) % 2], np.array(P[int(g.integers(2, len(P)))]) + [g.normal(0, 9), 5 + g.uniform(0, 3), g.normal(0, 7)], g.uniform(5, 8), (g.normal(0, .4), 1, g.normal(0, .3)), 7) for q in range(3 if k == 2 else 6)]
    for L in m.parts.values():
        for q in L: q[0][..., 2] = np.maximum(q[0][..., 2], 0)  # what hangs lowest lies on the ground
@prop()
def gardenbench(m):
    "A curved seat of stone, 120 long."
    A = np.linspace(-.5, .5, 13); R = 120
    for r0, r1, z0, z1 in ((100, 140, 28, 35),):
        T = []; q = lambda r, a, z: (r * math.sin(a), R - r * math.cos(a) - 0, z)
        for a, b in zip(A, A[1:]): T += [[q(r0, a, z1), q(r1, a, z1), q(r1, b, z1)], [q(r0, a, z1), q(r1, b, z1), q(r0, b, z1)], [q(r1, a, z0), q(r1, b, z0), q(r1, b, z1)], [q(r1, a, z0), q(r1, b, z1), q(r1, a, z1)], [q(r0, b, z0), q(r0, a, z0), q(r0, a, z1)], [q(r0, b, z0), q(r0, a, z1), q(r0, b, z1)]]
        for a, s in ((A[0], 1), (A[-1], -1)): f = [q(r0, a, z0), q(r1, a, z0), q(r1, a, z1), q(r0, a, z1)][::s]; T += [[f[0], f[1], f[2]], [f[0], f[2], f[3]]]
        T = np.array(T); q_ = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); w_ = T.mean(1); ref = np.stack([w_[:, 0] * .0, w_[:, 1] * 0, w_[:, 2] - 31.5], 1); flat = np.abs(q_[:, 2]) > np.abs(q_[:, :2]).max(1); ang = np.arctan2(w_[:, 0], R - w_[:, 1]); out = np.stack([np.sin(ang), -np.cos(ang), 0 * ang], 1) * np.sign(np.hypot(w_[:, 0], R - w_[:, 1]) - 120)[:, None]; ends = np.abs(ang) > .499; out[ends] = np.stack([np.cos(ang), np.sin(ang), 0 * ang], 1)[ends] * np.sign(ang[ends])[:, None]
        ref[~flat] = out[~flat]; bad = (q_ * ref).sum(1) < 0; T[bad] = T[bad][:, ::-1]; m.tris('dressed', T)
    for a in (-.36, .36): m.box('dressed', (120 * math.sin(a), R - 120 * math.cos(a), 14), (16, 30, 28), 2, R=rotz(math.degrees(a)))
    hit(m, -62, 62, -20, 34, 0, 34)
@prop()
def irontable(m):
    "A small round table of wrought iron with a glass top."
    m.lathe('firon', [(24, 50), (25, 51), (25, 52.6), (24, 53)], 24, caps=False); m.lathe('sea', [(0, 51.6), (24, 51.6), (24, 52.4), (0, 52.4)], 24); m.tube('firon', [(0, 0, 14), (0, 0, 51)], 1.6, 6); [m.tube('firon', [(math.cos(a) * 21, math.sin(a) * 21, 0), (math.cos(a) * 17, math.sin(a) * 17, 5), (math.cos(a) * 5, math.sin(a) * 5, 16), (math.cos(a) * 3, math.sin(a) * 3, 34), (math.cos(a) * 14, math.sin(a) * 14, 46), (math.cos(a) * 21, math.sin(a) * 21, 50)], [1.8, 1.5, 1.3, 1.1, 1.1, 1.3], 5) for a in np.arange(3) * 2.094]; hit(m, -20, 20, -20, 20, 0, 52)
@prop()
def ironchair(m):
    "Its chair, with a cushion."
    m.lathe('firon', [(17, 30), (18, 31), (18, 32), (17, 33)], 18, c=(0, 15, 0), caps=False); m.lathe('sea', [(.01, 31), (16.4, 31), (17, 33), (15, 35.4), (.01, 36)], 18, c=(0, 15, 0)); [m.tube('firon', [(x * 1.1, 15 + (y - 15) * 1.1, 0), (x, y, 31)], 1.2, 5) for x, y in ((-12, 27), (12, 27), (-12, 3), (12, 3))]; P = [(-16 * math.cos(a), 1 - 3 * math.sin(a), 32 + 54 * math.sin(a) ** .8) for a in np.linspace(0, math.pi, 15)]; m.tube('firon', P, 1.4, 5); m.tube('firon', [(0, 0, 33), (0, -2, 85)], .8, 4)
    for s in (-1, 1): m.tube('firon', [(0, -1, 50), (s * 7, -1.4, 58), (s * 8, -1.6, 67), (s * 3, -1.8, 70), (s * 2, -1.6, 64)], .8, 4)
    hit(m, -18, 18, -3, 33, 0, 34); hit(m, -16, 16, -4, 1, 30, 86)
def gardenlamp_(m, lit=True):
    "An iron post with a lantern, 196 high."
    m.lathe('firon', [(11, 0), (11, 4), (6, 8), (4, 16), (2.4, 22), (2.2, 150), (4, 153), (2.2, 156), (2.2, 162)], 8, caps=False); m.tube('firon', [(-12, 0, 146), (12, 0, 146)], 1., 4); [m.tube('firon', [(9 * math.cos(a), 9 * math.sin(a), 164), (12 * math.cos(a), 12 * math.sin(a), 186)], .8, 3) for a in np.arange(6) * TAU / 6]; m.lathe('firon', [(9.6, 162), (9.6, 164), (.01, 164)], 6); m.lathe('firon', [(13.5, 186), (7, 193), (2, 196), (1, 201), (.01, 202)], 6); candle_(m, (0, 0, 164), 2.4, 10, 1, lit=lit); hit(m, -8, 8, -8, 8, 0, 190)
def fir_(m, h=150, snow=True, seed=1):
    "A small fir in a stone pot."
    g = rng(seed); m.lathe('dressed', [(14, 0), (18, 4), (20, 24), (23, 26), (23, 31), (17, 31), (0, 28)], 13, caps=False); m.tube('timber', [(0, 0, 26), (0, 0, h)], [2.6, .6], 4); n = int(h / 11)
    for i in range(n):
        z = 42 + (h - 46) * i / n; r = (h - z) * .34 + 5; k = int(6 + r / 4.5) if M.TOL else int(9 + r / 3); w = .42 if M.TOL else .30
        for q in range(k):
            a = q / k * TAU + i * .7 + g.normal(0, .1); d = np.array([math.cos(a), math.sin(a), -.32 + g.normal(0, .06)]); p = np.array([0, 0, z + g.normal(0, 2)]); leaf(m, 'green' if (q + i) % 3 else 'moss', p, d, np.array([0, 0, 1.]), r * g.uniform(.85, 1.08), r * w)
            if snow and g.random() < .6: leaf(m, 'snowbank', p + d * r * .3 + [0, 0, 1.6], d, np.array([0, 0, 1.]), r * .62, r * w * .8)
    leaves(m); hit(m, -21, 21, -21, 21, 0, 60)


def bracketbasket_(m, k=2):
    "An iron arm on the wall with a basket of fern hanging from it. The arm is at z=0. k: 0 empty and iced."
    m.tube('firon', [(0, 0, -34), (0, 1.6, 0), (0, 40, 0), (0, 44, -3)], 1.4, 5); m.tube('firon', [(0, 1, -30), (0, 14, -22), (0, 30, -2)], 1., 4); m.lathe('firon', [(5, 0), (5, 1.4), (2, 2.4)], 8, R=rotx(-90)); t = CP.hangbasket() if k else Mesh()
    if not k: t.lathe('wicker', [(4, 0), (12, 3), (17, 9), (18, 14), (16.6, 14), (10, 5)], 16, c=(0, 0, -150)); [t.tube('iron', [(math.cos(a) * 17, math.sin(a) * 17, -137), (0, 0, -96)], .5, 4) for a in np.arange(3) * 2.094]; chain(t, (0, 0, -96), (0, 0, 0), .8); icicles_(t, 30, 16, 7, (0, 0, -150), 3); drift_(t, 30, 30, 7, (0, 0, -141), 3, half=False)
    t.col = []; m.add(t, (0, 40, -2), collide=False, scale=.8)
@prop(floor=0)
def pottingbench(m):
    "Where things are sown: 150 wide, against a wall."
    for x in (-68, 68): [bx(m, 'timber', x - 4, x + 4, y - 4, y + 4, 0, 50, .8) for y in (6, 40)]
    bx(m, 'oak', -76, 76, 0, 47, 50, 54, .8); bx(m, 'timber', -70, 70, 6, 42, 14, 17, .6); bx(m, 'oak', -76, 76, 0, 3, 54, 96, .6); bx(m, 'oak', -76, 76, 0, 17, 94, 97, .6); g = rng(14)
    pot = lambda x, y, z, s, mat='brick': m.lathe(mat, [(4 * s, 0), (6 * s, 9 * s), (6.8 * s, 9.2 * s), (6.8 * s, 12 * s), (5.6 * s, 12 * s), (0, 9.6 * s)] if M.TOL else [(4 * s, 0), (6 * s, 9 * s), (6.8 * s, 9 * s), (6.8 * s, 12 * s), (5.6 * s, 12 * s), (5.4 * s, 9.5 * s), (.01, 9.4 * s)], 11 if M.TOL else 14, c=(x, y, z), caps=False)
    for i, x in enumerate((-64, -44, -23, 0, 24, 46, 65)): pot(x, 9, 97, 1. - .1 * (i % 3)); (green(m, (x, 9, 106), 6, 20, 300 + i, 16, None, 'moss' if i % 2 else 'green') if i % 3 != 2 else None)
    for i in range(4): pot(-56 + g.normal(0, .3), 26, 54 + i * 4.6, 1.15)
    for i in range(5): x = -26 + i * 13; pot(x, 34, 54, .72); (green(m, (x, 34, 60), 4, 11, 320 + i, 9, None, 'leaf') if i else None)
    m.lathe('copper', [(10, 0), (10.6, 2), (10, 17), (7, 19), (6, 19), (6, 17)], 18, c=(52, 24, 54)); m.tube('copper', [(41, 24, 58), (32, 24, 66), (24, 24, 76)], [1.8, 1.4, 1.2], 7); m.lathe('copper', [(1, 0), (4, 4), (3.8, 4.6), (.01, 5)], 10, c=(24, 24, 75), R=roty(-50)); m.tube('copper', [(60, 24, 58), (69, 24, 66), (60, 24, 76), (52, 24, 74)], 1.1, 6)
    cut(m, 'steel', [(-3, 0), (3, 0), (3.4, 9), (0, 15), (-3.4, 9)], .6, (-6, 18, 54.8), rotx(-90) @ rotz(20)); m.tube('oak', [(-6, 18, 55.4), (-1, 4.6, 56)], 1.3, 7); [m.box('parch', (10 + i * 6.5, 14, 54.6 + i * .3), (6, 9, .5), .1, R=rotz(8 * i - 14)) for i in range(3)]; m.lathe('wicker', [(3, 0), (4.4, 1.4), (4.4, 5), (3, 6.4), (.01, 6.4)], 12, c=(34, 14, 54))
    m.sdf('hide', lambda p: np.linalg.norm((p - [-36, 24, 27]) / [1, .75, 1], axis=-1) - 12 - .8 * np.sin(p[..., 0] * .7) * np.sin(p[..., 2] * .6), (-52, 10, 16), (-20, 38, 42), 1.6); pot(20, 24, 17, 1.7); pot(46, 24, 17, 1.4); hit(m, -76, 76, 0, 47, 0, 56)
@prop(floor=0)
def sundial(m):
    "A dial on a short pillar. It is always the hour at which the sun set on the last fine day."
    m.lathe('dressed', [(20, 0), (20, 5), (13, 9), (10, 14), (8.4, 40), (10, 58), (16, 62), (16, 68), (.01, 68)], 16); m.lathe('fgold', [(14, 68), (14, 69.4), (.01, 69.6)], 28); cut(m, 'fgold', [(-9, 0), (8, 0), (8, 13)], .8, (0, 0, 69.5), rotz(90)); [m.box('fjet', (math.cos(a) * 11.4, math.sin(a) * 11.4, 69.8), (3, .7, .3), 0, R=rotz(-math.degrees(a))) for a in np.arange(12) * TAU / 12]; trail(m, [(12, 6, 2), (9, 7, 20), (-3, 9, 34), (-10, 2, 46), (-8, -6, 58)], 91, 30); hit(m, -16, 16, -16, 16, 0, 70)
@prop()
def cliff(m):
    "What the balcony stands on, going down to the water. The house is at y=0, the balcony comes out to 352."
    g = rng(17); A, H_ = np.linspace(-900, 900, 46), np.array([-14, -40, -90, -160, -250, -360, -500, -660, -840]); n = lambda a, b: math.sin(a * .011 + b * .017 + 1.3) + .6 * math.sin(a * .031 - b * .023) + .35 * math.sin(a * .07 + b * .061 + 2)
    P = [[(a, (372 if abs(a) < 330 else 60 + 312 * math.exp(-((abs(a) - 330) / 130) ** 2)) - (26 if k == 0 else 0) + (0, 6, 20, 44, 78, 120, 175, 240, 320)[k] + (0 if k == 0 else 15 * n(a, h) * min(1.6, .4 + k * .2)), h + (0 if k == 0 else 9 * n(a * 1.3, h + 400))) for a in A] for k, h in enumerate(H_)]; T, U = [], []
    for k in range(len(H_) - 1):
        for i in range(len(A) - 1): a, b, c, d = P[k][i], P[k][i + 1], P[k + 1][i + 1], P[k + 1][i]; T += [[a, b, d], [b, c, d]]
    m.tris('rock', np.array(T)); top = [[(a, y, -15) for y in (-10, P[0][i][1])] for i, a in enumerate(A)]; T = np.array([t for p, q in zip(top, top[1:]) for t in ([q[0], q[1], p[1]], [q[0], p[1], p[0]])]); m.tris('snowbank', T if np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0])[2] > 0 else T[:, ::-1])
    for _ in range(26): i, k = int(g.integers(2, len(A) - 2)), int(g.integers(1, 6)); q = P[k][i]; m.lathe('snowbank', [(g.uniform(18, 46), -5), (g.uniform(12, 20), 3), (.01, g.uniform(5, 9))], 9, c=(q[0], q[1] + 3, q[2]))
@prop()
def buttress(m): buttress_(m)
def buttress_(m, k=7):
    "A great wall coming out of the house beside the balcony, its foot in the cliff. From y=0 out to 430, 36 thick, up to 1180."
    bx(m, 'ashlar', -18, 18, -10, 430, -700, 1180, 0); m.lathe('ashlar', [(30, -700), (30, 1180)], 14, c=(0, 430, 0)); hit(m, -20, 20, 0, 440, -10, 400)
    for z, o in ((-4, 6), (330, 5), (672, 5), (1040, 7)): bx(m, 'dressed', -18 - o, 18 + o, -8, 430, z, z + 16, 2); m.lathe('dressed', [(30, z), (31 + o, z + 2), (31 + o, z + 14), (30, z + 16)], 14, c=(0, 430, 0), caps=False); drift_(m, 50, 400, 7, (0, 215, z + 15), int(z) % 7, half=False)
    for i in range(6): bx(m, 'ashlar', -24, 24, 14 + i * 70, 54 + i * 70, 1180, 1232, 1.5); bx(m, 'snowbank', -22, 22, 16 + i * 70, 52 + i * 70, 1232, 1238, 1)
    m.lathe('dressed', [(38, 1180), (40, 1190), (4, 1330), (.01, 1340)], 14, c=(0, 430, 0))
    for s in (-1, 1): t = Mesh(); icicles_(t, 380, 24, 26, (0, 0, 0), 5 + s, k); m.add(t, (s * 23, 210, 332), R=rotz(90), collide=False)
@prop()
def buttresses(m):
    "The three that are seen from the balcony, as one thing. From the middle between the two upper ones, y out to sea."
    for x, z, k in ((-325, 0, 5), (325, 0, 5), (-715, -480, 3)): t = Mesh(); buttress_(t, k); m.add(t, (x, 0, z))  # nobody comes nearer to their icicles than two steps, and to those of the lowest than six
@prop()
def outerwall(m):
    """The hall's own wall as one sees it from the balcony, between the buttresses and over them: flat, with a hole for every window and door. The house is at y=0 and
    x runs north from the middle of the balcony. Without it one looks through the back of the wall into the hall."""
    import castle as C, shell; from shapely.geometry import box as rect_; from shapely.ops import unary_union
    o = C.MID[1]; w = [shell.window(q) for q in C.WINDOWS if (q['n'], q['side']) == ('H', 'x0')] + [rect_(r[2], -50, r[3], r[4]) for r in (C.HOUSE['BD_'], C.HOUSE['HE'])]
    P = unary_union([rect_(o - 345, -14, o + 345, 1640), rect_(o - 600, 1180, o + 600, 1640)]).difference(unary_union(w))
    for p in shell.polys(P): t = shell.triangles(p); m.tris('ashlar', np.stack([t[..., 0] - o, np.full(t.shape[:2], -4.), t[..., 1]], -1)[:, ::-1])
@prop()
def bellpull(m):
    "A brass rose on the wall with a broad embroidered strap to pull, and a tassel. From 168 down to 84."
    m.lathe('fgold', [(9, 0), (9, 1.2), (6, 2.4), (2, 3.4), (.01, 5)], 18, c=(0, 0, 168), R=rotx(-90)); [m.lathe('fgold', [(1.7, 0), (.01, 1.6)], 8, c=(7 * math.cos(a), 1.2, 168 + 7 * math.sin(a)), R=rotx(-90)) for a in np.arange(8) * TAU / 8]
    m.quad('velvet', [(3.4, 3, 98), (-3.4, 3, 98), (-3.4, 3, 166), (3.4, 3, 166)], two=True); [m.box('fgold', (s * 3.4, 3, 132), (.7, .6, 68), .1) for s in (-1, 1)]; [m.lathe('fgold', [(1.5, -.2), (.01, .7)], 4, c=(0, 3.1, z), R=rotx(-90)) for z in range(104, 164, 8)]
    m.lathe('fgold', [(4.4, 98), (4.6, 96), (3, 94), (1.4, 93), (2.6, 91), (2.8, 89), (1.4, 87.6)], 12, c=(0, 3, 0)); [m.tube('red', [(1.4 * math.cos(a), 3 + 1.4 * math.sin(a), 88), (2.6 * math.cos(a), 3 + 2.6 * math.sin(a), 78)], [.5, .3], 4) for a in np.arange(12) * TAU / 12]; hit(m, -7, 7, 0, 7, 78, 176)
@prop(floor=0)
def beehive(m):
    "A straw skep on a stand, for when there is something to fly to."
    [bx(m, 'timber', x - 2.4, x + 2.4, y - 2.4, y + 2.4, 0, 34, .5) for x in (-16, 16) for y in (-13, 13)]; bx(m, 'timber', -22, 22, -19, 19, 34, 37, .6); [m.lathe('wicker', [(r - 2.2, 0), (r, 1.2), (r + .3, 2.6), (r - 2.2, 5)], 16, c=(0, 0, 37 + i * 4.6)) for i, r in enumerate((17, 18, 18.2, 17.6, 16, 13.4, 9.6, 5))]; m.box('black', (0, 17.4, 40), (7, 2.4, 4), .4); hit(m, -21, 21, -19, 19, 0, 72)


# ---------------------------------------------------------------- the treasury
def coin(m, c, g, mat='gold', r=1.7): t = Mesh(); t.lathe(mat, [(r, 0), (r, .35), (.01, .36)], 6); m.add(t, c, R=rotz(g.uniform(0, 360)) @ rotx(g.uniform(-38, 38)), collide=False)
def heap_(m, r=60, h=34, seed=1, n=150, back=False):
    "Gold, poured out: r wide, h high. back: against a wall."
    g = rng(seed); f = lambda x, y: h * max(0, 1 - (math.hypot(x, y) / (r * (1 + .12 * math.sin(3 * math.atan2(y, x) + seed) + .07 * math.sin(7 * math.atan2(y, x)))))) ** .95 * (1 + .05 * math.sin(x * .4) * math.sin(y * .37)); k = 9; A = np.linspace(0, math.pi if back else TAU, 15 if back else 27); T = []
    P = [[(r * 1.16 * t * math.cos(a), r * 1.16 * t * math.sin(a)) for a in A] for t in np.linspace(0, 1, k + 1) ** .8]; Q = [[np.array([x, y, max(.1, f(x, y))]) for x, y in row] for row in P]
    for i in range(k):
        for j in range(len(A) - 1): T += [[Q[i][j], Q[i + 1][j], Q[i + 1][j + 1]], [Q[i][j], Q[i + 1][j + 1], Q[i][j + 1]]]
    m.tris('coins', np.array(T))
    for _ in range(n): a, t = g.uniform(0, math.pi if back else TAU), g.uniform(0, 1.22) ** .7; x, y = r * t * math.cos(a), r * t * math.sin(a); coin(m, (x, y, max(.2, f(x, y)) + .5), g, 'gold' if g.random() < .9 else 'steel')
    for q in range(int(r / 14)):  # and among it, better things
        a, t = g.uniform(.2, math.pi - .2), g.uniform(.15, .8); x, y = r * t * math.cos(a), r * t * math.sin(a); z = f(x, y); w = q % 4; t_ = Mesh()
        if w == 0: t_.lathe('fgold', [(4, 0), (4.4, .8), (1, 2.6), (.9, 7), (4, 10), (5, 17), (4.6, 17), (3.6, 11), (.01, 10)], 12)
        elif w == 1: t_.lathe(('fgarnet', 'sea', 'fjet')[q % 3], [(.01, -3), (2.6, 0), (1.8, 1.4), (.01, 1.5)], 6, c=(0, 0, 3))
        elif w == 2: [t_.tube('fgold', [(7 * math.cos(b), 7 * math.sin(b), 0), (7.6 * math.cos(b), 7.6 * math.sin(b), 8)], [1, .4], 4) for b in np.arange(8) * TAU / 8]; t_.tube('fgold', [(7 * math.cos(b), 7 * math.sin(b), 0) for b in np.linspace(0, TAU, 17)], 1.1, 6)
        else: t_.lathe('steel', [(.01, 0), (6, .4), (9, 1.6), (9.4, 1.6), (6, 0), (.01, -.4)], 14)
        m.add(t_, (x, y, z), R=rotz(g.uniform(0, 360)) @ rotx(g.uniform(-50, 50)), collide=False)
    hit(m, -r * .7, r * .7, 0 if back else -r * .7, r * .7, 0, h * .45)
@prop()
def hoard0(m): "The first of it: a dish of coins on the table, and a purse."; g = rng(1); m.lathe('steel', [(.01, 0), (7, .5), (12, 3), (12.4, 3), (8, 0), (.01, -.3)], 18); [coin(m, (g.normal(0, 4), g.normal(0, 4), 1.4 + g.uniform(0, 2)), g) for _ in range(46)]; m.sdf('hide', lambda p: np.linalg.norm((p - [22, 4, 6]) / [1, .8, .9], axis=-1) - 7 - .6 * np.sin(p[..., 0] * 1.1), (12, -5, 0), (32, 13, 15), 1.2)
@prop()
def hoard1(m): "A heap one could count in an evening."; heap_(m, 40, 20, 2, 130)
@prop()
def hoard2(m): "One that takes a week."; heap_(m, 72, 44, 3, 200, back=True)
@prop()
def hoard3(m): "One nobody would count."; heap_(m, 92, 60, 4, 240, back=True)
@prop()
def hoard4(m): "One to stand and look at."; heap_(m, 104, 66, 5, 260)
@prop()
def hoard5(m): "It has reached the shelves."; heap_(m, 118, 86, 6, 300, back=True)
def lift(m, k, only=None):
    "Worn pale by hands, so that it can be found after dark: what it is made of gives back k times the light. Below one: faded and grown dark."
    for L in [L for q, L in m.parts.items() if not only or q in only]: L[:] = [(P, N, U, C * k) for P, N, U, C in L]
def coffer_(m, open_=True, gold=0, seed=1):
    "An iron-bound chest, 84 wide."
    bx(m, 'oakdark', -42, 42, 0, 46, 0, 34, 1.); [bx(m, 'firon', x - 3, x + 3, -.6, 46.8, -.4, 34.4, .5) for x in (-32, 0, 32)]; [bx(m, 'firon', -42.6, 42.6, -.6, 46.8, z, z + 4, .5) for z in (0, 30)]; bx(m, 'fgold', -6, 6, 46, 48.4, 22, 34, .6); L = Mesh(); P = [(0, 0)] + [(23 - 23 * math.cos(a), 15 * math.sin(a)) for a in np.linspace(0, math.pi, 13)]
    for a, b in zip(P[1:], P[2:]): L.quad('oakdark', [(-42, a[0], a[1]), (42, a[0], a[1]), (42, b[0], b[1]), (-42, b[0], b[1])][::-1]); L.quad('black', [(-42, a[0], a[1] - .1), (42, a[0], a[1] - .1), (42, b[0], b[1] - .1), (-42, b[0], b[1] - .1)])
    [cut(L, 'oakdark', [(y, z) for y, z in P[1:]], 2, (s * 41, 0, 0), rotz(90)) for s in (-1, 1)]; [L.tube('firon', [(x, y, z + .4) for y, z in P[1:]], 1.4, 5) for x in (-32, 0, 32)]; m.add(L, (0, 0, 34), R=rotx(82 if open_ else 0), collide=False)
    if gold: t = Mesh(); heap_(t, 62, 12, seed, 150); t.col = []; t.parts = {k: [(np.clip(p, [-38, -20, 0], [38, 20, 99]), n, u, c) for p, n, u, c in v] for k, v in t.parts.items()}; m.add(t, (0, 23, 34.2), collide=False)
    hit(m, -42, 42, 0, 47, 0, 36)
@prop()
def coffer(m): "Open, and full."; coffer_(m, True, 1, 4)
@prop()
def coffer_empty(m): "Open, and not."; coffer_(m, True, 0)
@prop()
def coffer_shut(m): "Shut."; coffer_(m, False, 0); lift(m, 1.45)
@prop()
def strongdoor(m):
    "The leaf of the treasury's door, 100 wide and 200 high, iron over oak, with a wheel. It hangs at x=0 and stands to +x."
    bx(m, 'oakdark', 0, 98, -4, 4, 2, 200, .8); [bx(m, 'firon', 0, 98, -5.4, 5.4, z - 6, z + 6, .8) for z in (16, 62, 108, 154, 190)]; [bx(m, 'firon', x - 5, x + 5, -5, 5, 2, 200, .8) for x in (5, 93)]; [boss(m, 'fgold', (x, 5.6, z), 2.2) for z in (16, 62, 108, 154, 190) for x in (18, 34, 50, 66, 82)]; m.tube('fgold', [(50 + 17 * math.cos(a), 13, 128 + 17 * math.sin(a)) for a in np.linspace(0, TAU, 25)], 1.7, 7); [m.tube('fgold', [(50, 13, 128), (50 + 17 * math.cos(a), 13, 128 + 17 * math.sin(a))], 1.2, 5) for a in np.arange(5) * TAU / 5]; m.tube('firon', [(50, 4, 128), (50, 15, 128)], 3, 8); [m.tube('firon', [(98, 0, z), (107, 0, z)], 3, 8) for z in (62, 108, 154)]; hit(m, 0, 98, -5, 5, 0, 200)
def showcase_(m, seed=1, w=110):
    "A table with a glass lid, and what lies on the velvet under it."
    g = rng(seed); h = 58; [m.lathe('walnut', [(3, 0), (2, 3), (3.6, 20), (2.4, 34), (4, h - 8)], 8, c=(x, y, 0), caps=False) for x in (-w / 2 + 6, w / 2 - 6) for y in (6, 40)]; bx(m, 'walnut', -w / 2, w / 2, 0, 46, h - 8, h, .8); bx(m, 'velvet', -w / 2 + 1, w / 2 - 1, 1, 45, h, h + .8, 0, 'z'); [m.tube('fgold', q, .9, 4) for q in ([(-w / 2 + 1, 1, h), (-w / 2 + 1, 1, h + 17), (w / 2 - 1, 1, h + 17), (w / 2 - 1, 1, h)], [(-w / 2 + 1, 45, h), (-w / 2 + 1, 45, h + 10), (w / 2 - 1, 45, h + 10), (w / 2 - 1, 45, h)], [(-w / 2 + 1, 1, h + 17), (-w / 2 + 1, 45, h + 10)], [(w / 2 - 1, 1, h + 17), (w / 2 - 1, 45, h + 10)])]
    for k in range(5):
        x = -w / 2 + 14 + k * (w - 28) / 4; y = 20 + g.uniform(-5, 9); t = (k + seed) % 5; z = h + .8
        if t == 0: m.tube('fgold', [(x + 8 * math.cos(a), y + 9 * math.sin(a) * (1 if math.sin(a) < 0 else .7), z + .5) for a in np.linspace(0, TAU, 19)], .6, 3); [ball(m, 'fgarnet', (x + d, y - 8.6 + abs(d) * .3, z + 1), 1.4, 6) for d in (-4, 0, 4)]
        elif t == 1: m.lathe('fgold', [(6, 0), (6.4, 3), (6, 3), (5.4, .4)], 12, caps=False, c=(x, y, z)); [m.tube('fgold', [(x + 6 * math.cos(a), y + 6 * math.sin(a), z + 2), (x + 6.8 * math.cos(a), y + 6.8 * math.sin(a), z + 8)], [.8, .3], 3) for a in np.arange(7) * TAU / 7]
        elif t == 2: ball(m, 'sea', (x, y, z + 4), 4, 8); m.lathe('fgold', [(3.4, 0), (2.6, 1.6)], 10, c=(x, y, z))
        elif t == 3: cut(m, 'steel', [(-1.4, -9), (1.4, -9), (1, 7), (0, 10), (-1, 7)], .6, (x, y, z + .8), rotx(-90)); cut(m, 'fgold', [(-4, -10), (4, -10), (4, -8.6), (-4, -8.6)], 1.2, (x, y, z + .8), rotx(-90)); m.tube('hide', [(x, y + 10, z + 1), (x, y + 16, z + 1)], 1, 5)
        else: [ball(m, 'fpearl', (x + 6 * math.cos(a), y + 6 * math.sin(a), z + 1.2), 1.2, 6) for a in np.arange(11) * TAU / 11]
    hit(m, -w / 2, w / 2, 0, 46, 0, h + 10)
@prop()
def barrack(m):
    "Bars of metal on a rack, every kind the smith knows, 120 wide."
    for z in (12, 42, 72): bx(m, 'oakdark', -60, 60, 0, 30, z - 4, z, .6)
    [bx(m, 'oakdark', x - 3, x + 3, 0, 30, 0, 100, .6) for x in (-58, 0, 58)]
    for z, mats in ((12, ('iron', 'steel')), (42, ('fgold', 'sea')), (72, ('copper', 'fgold'))):
        for side, mat in zip((-1, 1), mats):
            for r in range(3):
                for q in range(4 - r): cut(m, mat, [(-5, 0), (5, 0), (3.8, 5), (-3.8, 5)], 22, (side * 29 - 18 + r * 6 + q * 12, 15, z + r * 5.2))
    hit(m, -61, 61, 0, 30, 0, 100)


@prop(floor=0)
def scales(m):
    "For weighing coin, with a ledger and a stack of weights. It stands on a table."
    m.lathe('fgold', [(9, 0), (9, 1.4), (3, 3), (1.4, 6), (1.2, 30), (2, 32), (.01, 34)], 16); m.tube('fgold', [(-17, 0, 28), (-8, 0, 30), (0, 0, 29), (8, 0, 30), (17, 0, 28)], .8, 6)
    for s, d in ((-1, 0), (1, -3)): [m.tube('fgold', [(s * 17, 0, 28), (s * 17 + math.cos(a) * 6, math.sin(a) * 6, 12 + d)], .25, 4) for a in np.arange(3) * 2.094]; m.lathe('fgold', [(.01, 10 + d), (4, 10.4 + d), (6.4, 12 + d), (6, 12.2 + d), (.01, 10.8 + d)], 16, c=(s * 17, 0, 0))
    g = rng(5); [coin(m, (17 + g.normal(0, 1.8), g.normal(0, 1.8), 8 + q * .3), g) for q in range(9)]; [m.lathe('gold', [(r, 0), (r, r * 1.3), (.8, r * 1.4), (.8, r * 2), (.01, r * 2.1)], 10, c=(-34 + i * 8, 9, 0)) for i, r in enumerate((3.4, 2.7, 2.1, 1.6))]
    m.box('hide', (-28, -9, 1), (30, 20, 1.4), .4); [m.box('parch', (-28 + s * 7, -9, 2.6), (13.4, 18, 2.4), .7, R=roty(s * 5)) for s in (-1, 1)]; [m.box('char', (-28 + s * 7, -3 - i * 2.2, 4.05), (9 if i % 3 else 6, .5, .1), 0, R=roty(s * 5)) for s in (-1, 1) for i in range(6)]; m.tube('starch', [(-8, -13, 1), (-16, -6, 9)], [.4, .1], 4)
@prop(floor=0)
def stove(m):
    "A round iron stove with its door open, on a stone foot, its pipe going up into the wall. 210 high."
    m.lathe('dressed', [(34, 0), (34, 7), (.01, 7)], 12, c=(0, 36, 0)); [m.tube('firon', [(17 * math.cos(a), 36 + 17 * math.sin(a), 8), (15 * math.cos(a), 36 + 15 * math.sin(a), 18)], [3, 2], 7) for a in np.arange(3) * 2.094 + .5]
    m.lathe('firon', [(16, 17), (21, 20), (22, 24), (20.6, 26), (20.6, 60), (22, 62), (22, 65), (17, 70), (10, 78), (7, 82)], 20, c=(0, 36, 0), caps=False); m.lathe('firon', [(6.4, 80), (6.4, 168), (7.4, 169), (7.4, 173), (6.4, 174), (6.4, 176)], 14, c=(0, 36, 0)); m.tube('firon', [(0, 36, 170), (0, 34, 186), (0, 24, 196), (0, 0, 198)], 6.4, 12); m.box('ember', (0, 55.8, 38), (17, 3, 13), .5); m.box('black', (0, 54.8, 39), (20, 2, 17), .5)
    [m.tube('firon', [(x, 58, 30), (x, 58, 48)], .7, 5) for x in (-7, -3.5, 0, 3.5, 7)]; m.tube('fgold', [(23 * math.cos(a), 36 + 23 * math.sin(a), 63.5) for a in np.linspace(0, TAU, 33)], .7, 5); m.lathe('copper', [(8, 71), (10, 74), (10, 82), (6, 88), (2, 89), (2, 91), (.01, 92)], 16, c=(11, 30, 0)); m.tube('copper', [(19, 30, 78), (26, 30, 82), (28, 30, 88)], [1.8, 1.4, 1.2], 7); hit(m, -24, 24, 12, 60, 0, 90)
@prop('effect')
def stoveglow(m): "What shows between the bars."; spark(m, 'warm', (0, 60, 38), (0, 1, 0), 46); spark(m, 'warm', (0, 78, 8), (0, 0, 1), 90)


# ---------------------------------------------------------------- the top of the tower
@prop()
def telescope(m):
    "Brass, on a stone pier, longer than the man who made it was tall. The tube looks up along +y."
    m.lathe('dressed', [(34, 0), (34, 8), (26, 12), (20, 18), (18, 60), (22, 64), (22, 70)], 20); m.lathe('fgold', [(15, 70), (15, 76), (9, 80), (8, 96)], 18); R = rotx(38); c = np.array([0, 0, 118]); t = Mesh()
    t.lathe('gold', [(9, -110), (9.6, -108), (9.6, -30), (11, -28), (11, -20), (12.6, -18), (12.6, 90), (14.6, 92), (14.6, 108), (13.4, 108), (13.4, 100), (.01, 100)], 22, R=rotx(-90)); [t.lathe('fgold', [(r, y), (r + 1.2, y + .4), (r + 1.2, y + 4), (r, y + 4.4)], 22, R=rotx(-90), caps=False) for r, y in ((9.6, -100), (9.6, -60), (12.6, 0), (12.6, 50))]; t.lathe('gold', [(4, -134), (4.4, -132), (3.4, -116), (5, -110)], 12, R=rotx(-90)); t.lathe('flens', [(13.2, 100.4), (.01, 101.4)], 20, R=rotx(-90), caps=False); t.tube('gold', [(16, -80, 8), (16, 0, 8)], 1.8, 8)
    m.add(t, c, R=R, collide=False); [m.tube('fgold', [(s * 15, 0, 94), (s * 16, 0, 118)], [3, 4], 8) for s in (-1, 1)]; ringed_ = [(20 * math.cos(a), 20 * math.sin(a)) for a in np.linspace(0, TAU, 25)]; m.tube('fgold', [(23, y, 100 + z) for y, z in ringed_], 1.2, 6); [m.tube('fgold', [(23, 0, 100), (23, y, 100 + z)], .8, 5) for y, z in ringed_[::5]]; m.tube('fgold', [(12, 0, 100), (24, 0, 100)], 1.6, 6); hit(m, -24, 24, -24, 24, 0, 130)
@prop()
def orrery(m):
    "The sun and its company, on brass arms under the dome. Hangs from z=0; the sun is at -190."
    m.tube('fgold', [(0, 0, 0), (0, 0, -240)], 2.2, 6); ball(m, 'honey', (0, 0, -190), 24, 16); ball(m, 'fgold', (0, 0, -244), 7, 10); g = rng(4)
    for r, a, s, mat, z in ((52, .4, 5, 'bone', -190), (80, 2.1, 8, 'damask_r4', -194), (112, 4.0, 9, 'sea', -198), (142, 5.3, 7, 'ember', -202), (178, 1.2, 17, 'amber', -206), (214, 3.2, 14, 'honey', -210)):
        m.tube('fgold', [(r * math.cos(t), r * math.sin(t), z) for t in np.linspace(0, TAU, M.round_enough(48, r * 1.5) + 1)], .85, 3 if M.TOL else 5); m.tube('fgold', [(0, 0, z), (r * math.cos(a), r * math.sin(a), z)], 1.2, 4); p = (r * math.cos(a), r * math.sin(a), z - s - 6); m.tube('fgold', [(p[0], p[1], z), p], .8, 3); ball(m, mat, p, s, 12 if s > 10 else 10)
        if s > 15: m.lathe('fgold', [(s * 1.35, 0), (s * 1.9, .4), (s * 1.9, .9), (s * 1.35, .6)], 26, c=p, R=rotx(24), caps=False)
@prop('effect')
def orrerylight(m): "The sun in it, when it is allowed to."; [spark(m, "warm", (0, 0, -190), d, s) for d, s in (((0, 1, 0), 170), ((1, 0, 0), 170), ((0, 0, 1), 150))]; [spark(m, "star", (r * math.cos(a), r * math.sin(a), z), (0, 1, 0), s) for r, a, z, s in ((112, 4.0, -213, 40), (178, 1.2, -229, 52), (214, 3.2, -230, 46))]
@prop()
def starglobe(m):
    "The sky from outside, in a walnut stand, 110 high."
    [m.tube('walnut', [(26 * math.cos(a), 26 * math.sin(a), 0), (18 * math.cos(a), 18 * math.sin(a), 30), (31 * math.cos(a), 31 * math.sin(a), 62)], [3, 2.4, 2.8], 8) for a in np.arange(4) * TAU / 4 + .4]; m.lathe('walnut', [(29, 62), (36, 62), (36, 66), (29, 66)], 28, caps=False); ball(m, 'fjet', (0, 0, 70), 27, 24); m.tube('fgold', [(0, 30 * math.cos(a), 70 + 30 * math.sin(a)) for a in np.linspace(0, TAU, 33)], 1.1, 6); g = rng(2)
    for _ in range(46): d = g.normal(0, 1, 3); d /= np.linalg.norm(d); boss_ = d * 27.2 + [0, 0, 70]; m.lathe('fgold', [(.9, -.2), (.01, .7)], 5, c=boss_, R=rotz(math.degrees(math.atan2(d[1], d[0]))) @ roty(math.degrees(math.acos(d[2]))))
    hit(m, -30, 30, -30, 30, 0, 96)
@prop()
def glowcaps(m):
    "Small pale mushrooms in a crack. The light is theirs."
    g = rng(6)
    for _ in range(9): x, y, h = g.normal(0, 11), abs(g.normal(3, 5)), g.uniform(4, 13); m.tube('bone', [(x, y, -1), (x + g.normal(0, 1.4), y + g.uniform(0, 1.6), h)], .7, 5); r = g.uniform(2, 4.6); m.lathe('sea', [(r, 0), (r * .9, r * .35), (0, r * .85)], 7, c=(x, y + .6, h - .4)); m.lathe('fpearl', [(.01, .3), (r * .96, 0)], 7, c=(x, y + .6, h - .5), caps=False)
@prop('effect')
def glowcapslight(m): "It."; spark(m, 'cool', (0, 9, 31), (0, 1, 0), 60); spark(m, 'cool', (0, 5, 1.2), (0, 0, 1), 120)
def bigbooks_(m, w=120, seed=1):
    "Books in two leaning towers and an open one, on the floor by a chair."
    g = rng(seed)
    for x, n in ((-22, 6), (16, 9)):
        z = 0
        for k in range(n): a, b, t = g.uniform(17, 25), g.uniform(13, 18), g.uniform(3, 6); m.box(('velvet', 'hide', 'green', 'red', 'sea')[int(g.integers(5))], (x + g.normal(0, 1.4), g.normal(0, 1.4), z + t / 2), (a, b, t), .6, R=rotz(g.uniform(-24, 24))); z += t


OWN = [n for n in REG if n not in _B]
