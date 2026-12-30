"""What stands in the servants' hall: grey scrubbed wood, tarnished brass, smoked whitewash and slate, and eight places to sleep in a row.
Same conventions as props.py: the front faces +y, what hangs on a wall has its back at y=0, what stands stands on z=0."""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect2
import meshlib as M
from meshlib import Mesh, rotx, roty, rotz
from props import prop, R as REG
from house_props import bx, rng, ring, cloth
from castle_props import box, beam, cut, boss, pad, candle_, tongue, green, trail, leaf, leaves
from room_props import curtain, W
from place_props import spark, ball

_B = set(REG); TAU = 2 * math.pi
WOOD, PALE, DARK = 'drift', 'birch', 'oakdark'


# ---------------------------------------------------------------- what the rest is made with
def sv_blue(m, f, k=1., to='black'):
    "Whatever f makes of B comes out in this room's blue: to='black' for cloth, which is a midnight blue by candlelight, 'dressed' for slate and for paint the colour of it."
    t = Mesh(); f(t)
    for mat, L in t.parts.items(): m.parts.setdefault(to if mat == B else mat, []).extend((P, N, U, C * k) if mat == B else (P, N, U, C) for P, N, U, C in L)
    m.col += t.col
B = 'B'; M.MATS.setdefault(B, M.MATS['dressed'])  # stands for either while a thing is being made, and is never in one that is done
def sv_soft(m, mat, xs, ys, f, k=1.):
    "A soft shape over a piece of floor, shaded round."
    P = np.array([[(x, y, f(x, y)) for y in ys] for x in xs], float); e = .4; n = lambda x, y: np.array([-np.clip((f(x + e, y) - f(x - e, y)) / (2 * e), -3, 3), -np.clip((f(x, y + e) - f(x, y - e)) / (2 * e), -3, 3), 1.]); T, NN = [], []
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            for o in (((0, 0), (1, 0), (1, 1)), ((0, 0), (1, 1), (0, 1))): T.append([P[i + a, j + b] for a, b in o]); NN.append([n(xs[i + a], ys[j + b]) for a, b in o])
    T, NN = np.array(T), np.array(NN); NN /= np.linalg.norm(NN, axis=2, keepdims=True); t = Mesh(); t.tris(mat, T, NN); t.parts[mat] = [(p, q, u, c * k) for p, q, u, c in t.parts[mat]]; m.add(t, collide=False)
def sv_drape(m, mat, G):
    "Cloth over a grid of points, both sides, shaded round."
    G = np.array(G, float); a = np.gradient(G, axis=0); b = np.gradient(G, axis=1); N = np.cross(b, a); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); sc = M.MATS[mat][1]; T, W, U = [], [], []
    V = np.cumsum(np.r_[0, np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1)]) / sc; H = np.linspace(0, np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1).max() / sc, G.shape[1])
    for i in range(G.shape[0] - 1):
        for j in range(G.shape[1] - 1):
            for o in (((0, 0), (0, 1), (1, 1)), ((0, 0), (1, 1), (1, 0))): q = [(i + y, j + x) for y, x in o]; T.append([G[k] for k in q]); W.append([N[k] for k in q]); U.append([(H[k[1]], V[k[0]]) for k in q])
    T, W, U = np.array(T), np.array(W), np.array(U); f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); s = np.sign((f * W[:, 0]).sum(1)); W = W * np.where(s == 0, 1, s)[:, None, None]; m.tris(mat, T, W, U); m.tris(mat, T[:, ::-1], -W[:, ::-1], U[:, ::-1])
def sv_mound(m, mat, w, y0, y1, z, h, seed):
    "A blanket with something asleep under all of it: round, and nothing more to be seen."
    g = rng(seed); p = g.uniform(0, 6, 3); a, c, b = w / 2, (y0 + y1) / 2, (y1 - y0) / 2
    def f(x, y):
        u, v = min(1, abs(x) / a), min(1, abs(y - c) / b); return z + h * (1 - u ** 2.6) ** .7 * (1 - v ** 3.4) ** .6 * (.86 + .14 * math.cos((y - c) / b * 1.7 + .5)) + .55 * math.sin(x * .21 + y * .11 + p[0]) * (1 - u) * (1 - v) + .35 * math.sin(y * .31 - x * .13 + p[1]) * (1 - u) * (1 - v)
    sv_soft(m, mat, a * np.sin(np.linspace(-1, 1, 9) * math.pi / 2), c + b * np.sin(np.linspace(-1, 1, 13) * math.pi / 2), f)
def sv_board(m, mat, x0, x1, y0, y1, z, t=2.4, bev=.1): beam(m, mat, (x0, (y0 + y1) / 2, z - t / 2), (x1, (y0 + y1) / 2, z - t / 2), y1 - y0, t, bev)
def sv_up(m, mat, x, y, z0, z1, w, d=None, bev=.6): beam(m, mat, (x, y, z0), (x, y, z1), w, d or w, bev, up=(0, 1, 0))
def sv_tin(m, mat, c, r, h, lid=None, n=10): m.lathe(mat, [(r, 0), (r, h)], n, c=c); m.lathe(lid or mat, [(r * 1.06, h), (r * 1.06, h + 1.2), (r * .3, h + 1.5), (.01, h + 2.2)], n, c=c, caps=False)
def sv_pile(m, c, w, d, mats, t=2.6, seed=0, soft=.9):
    "Folded linen, squared up."
    g = rng(seed); z = c[2]
    for k in mats:
        def f(t_, k=k, z=z): t_.box(k, (c[0] + g.uniform(-.3, .3), c[1] + g.uniform(-.3, .3), z + t / 2), (w, d, t - .2), soft)
        sv_blue(m, f); z += t
def sv_basket(m, c, r, h): m.lathe('wicker', [(r * .8, 0), (r * .95, h * .5), (r, h), (r * 1.05, h + 1), (r * .92, h), (.01, h * .5)], 12, c=c, caps=False); [m.tube('wicker', [(c[0] + s * r, c[1] - 4, c[2] + h), (c[0] + s * (r + 2.4), c[1], c[2] + h + 6), (c[0] + s * r, c[1] + 4, c[2] + h)], .9, 4) for s in (-1, 1)]


# ---------------------------------------------------------------- the walls
def svwall_(m, side, seed=1):
    "Old whitewash over the dark stone of one wall, round its doors: smoked darker the higher it goes, gone in places, and at the top it gives up. A slate stripe along it, painted with a string. From the middle of the room."
    import shell as Sh, layout as L
    from shapely.geometry import Point
    from shapely import affinity
    from shapely.ops import unary_union
    ax, k, sg = Sh.SIDES[side]; r = L.REGIONS['SV']; cx, cy = (r[0] + r[1]) / 2, (r[2] + r[3]) / 2; at = r[k] + sg * 1.3; lo, hi = (r[2], r[3]) if ax == 'x' else (r[0], r[1]); g = rng(seed * 7 + len(side))
    u = np.linspace(lo, hi, 34); top = 205 + 26 * np.sin(u * .013 + seed) + g.normal(0, 7, 34); p = Sh.wall('SV', side).intersection(Polygon([(lo, 34), (hi, 34)] + list(zip(u[::-1], top[::-1]))))
    for _ in range(9):  # where it came away
        c = (g.uniform(lo, hi), g.choice((g.uniform(36, 60), g.uniform(120, 200)))); w = g.uniform(5, 14); p = p.difference(unary_union([affinity.scale(Point(c[0] + g.normal(0, w * .7), c[1] + g.normal(0, w * .5)).buffer(w * g.uniform(.35, .8), 3), 1, g.uniform(.6, 1.1)) for _ in range(5)]).buffer(1.5, 2).simplify(1.2))
    smoke = lambda z: np.interp(z, (34, 60, 110, 170, 240), (.5, .74, .8, .5, .2))
    def lay(t, mt, z0, z1, uv, shade):
        for q in Sh.polys(p.intersection(rect2(-1e5, z0, 1e5, z1))):
            if q.is_empty or q.area < 4: continue
            T = Sh.triangles(q, 1e5, False); P = np.stack([np.full(T.shape[:2], at - cx), T[..., 0] - cy, T[..., 1]], -1) if ax == 'x' else np.stack([T[..., 0] - cx, np.full(T.shape[:2], at - cy), T[..., 1]], -1)
            f = np.array([sg, 0, 0.] if ax == 'x' else [0, sg, 0.]); g_ = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) @ f; P[g_ < 0] = P[g_ < 0][:, ::-1]; along = (P[..., 1] if ax == 'x' else -P[..., 0]) * sg; b = Mesh(); b.tris(mt, P, UV=uv(along, P[..., 2]))
            for P_, N_, U_, C_ in b.parts.get(mt, []): t.parts.setdefault(mt, []).append((P_, N_, U_, C_ * smoke(P_[..., 2]) * shade))
    white = lambda u, z: np.stack([u / 420, -z / 420], -1); flat = lambda u, z: np.stack([u / 90, z / 40], -1)
    for a, b in ((34, 60), (60, 92), (102, 105), (106.4, 135), (135, 170), (170, 400)): lay(m, 'lime', a, b, white, 1.)
    sv_blue(m, lambda t: [lay(t, B, a, b, flat, .8) for a, b in ((92, 102), (105, 106.4))], .8, 'dressed')
def svgarland_(m, w, sag=12, seed=1, n=70, berries=8):
    "Dark ivy and dried heads of honesty on a string between two nails, w apart. Nobody remembers which winter."
    P = [(x, 3.5, -sag * (1 - (2 * x / w) ** 2)) for x in np.linspace(-w / 2, w / 2, 11)]; trail(m, P, seed, n, mat='green', size=7.5); g = rng(seed)
    for _ in range(berries): x = g.uniform(-w / 2, w / 2); m.lathe('bone', [(.01, -.3), (2, 0), (.01, .3)], 6, R=rotx(70 + 20 * math.sin(x)), c=(x, 6, -sag * (1 - (2 * x / w) ** 2) + g.uniform(-2, 2)))
    def bow(t):
        for s in (-1, 1): [cloth(t, B, [[(s * w / 2 + d * (1 + q * 3.4) - j * d * .2, 5.6, 1 - q * 9 + j * 2.4 - j) for j in (0, 1)] for q in (0, .5, 1)]) for d in (-1.6, 1.6)]; [cloth(t, B, [[(s * w / 2 + d * q * 5, 6, 1.4 + (j - .5) * (1.4 + 3.4 * math.sin(q * 2.4))) for j in (0, 1)] for q in (0, .5, 1)]) for d in (-1, 1)]
    sv_blue(m, bow)


# ---------------------------------------------------------------- the eight places to sleep
BEDS = {0: (52, 'linen'), 1: (52, 'linen'), 2: (52, 'linen'), 5: (52, 'velvet'), 6: (52, 'velvet')}; LONG = 136
def svbed_(m, k):
    "A plain narrow bed, its head at the wall. They are all made exactly alike, to the fold; what is on, over or under one of them is all there is to tell it by."
    w, mat = BEDS[k]; h = 58; a = w / 2 - 2
    for s in (-1, 1):
        for y, z in ((3, h), (LONG - 3, 34)): sv_up(m, WOOD, s * a, y, 0, z, 4.2); m.lathe(WOOD, [(1.6, 0), (2.7, 1.8), (.01, 4.2)], 6, c=(s * a, y, z), caps=False)
        beam(m, WOOD, (s * a, 3, 17), (s * a, LONG - 3, 17), 2.6, 7, .5)
    top = [(x, h - 8 + 6 * math.cos(x / a * 1.5) ** 1.3) for x in np.linspace(-a, a, 9)]; cut(m, WOOD, [(a, 26), (-a, 26)] + top, 2.2, (0, 3, 0)); sv_board(m, WOOD, -a, a, LONG - 4.2, LONG - 1.8, 30, 14)
    m.box('linen', (0, LONG / 2, 23.6), (w - 5.4, LONG - 9, 9), 2.4); pad(m, 'starch', (0, 18, 28), (w - 13, 21, 6.6), cord=False)
    m.box(mat, (0, (39 + LONG - 6) / 2, 25), (w - 4.4, LONG - 45, 9), 2.4); m.box('starch', (0, 40, 29.5), (w - 4.6, 13, 1.6), .6); sv_blue(m, lambda t: t.box(B, (0, 121, 29.6), (w - 4.2, 5, .5), .1))
    if k == 0:  # squared up with a ruler, and the kit under it
        for y in (47.6, 50): m.box('gold', (0, y, 29.55), (w - 9, .7, .3), 0)
        c = (3, 118, 0); [box(m, PALE, (c[0] + x, c[1] + y, 5), q, 0) for x, y, q in ((-12, 0, (1.4, 16, 10)), (12, 0, (1.4, 16, 10)), (0, -8, (24, 1.4, 10)), (0, 8, (24, 1.4, 10)))]; m.tube(PALE, [(c[0] - 12, c[1], 9), (c[0] - 9, c[1], 13), (c[0] + 9, c[1], 13), (c[0] + 12, c[1], 9)], .7, 4)
        for i, q in enumerate(('red', 'sea', 'honey', 'black', 'ember', 'starch')): m.lathe(q, [(2, 4), (2, 10)], 6, c=(c[0] - 8 + i % 3 * 8, c[1] - 3.6 + i // 3 * 7, 0))
    if k == 1:  # a shawl, folded in three, and a small pair of slippers side by side
        m.box('black', (0, 116, 30.6), (34, 17, 2.4), .9); m.box('black', (0, 116.6, 32.4), (33, 14, 1.4), .6); [m.box('starch', (0, y, 33.2), (33, .8, .2), 0) for y in (112, 114)]
        for s in (-1, 1): sv_boot(m, 'black', (a - 12 + s * 4, LONG - 14, 0), 1.4, 2.)
    if k == 2:  # what she couldn't throw away
        sv_board(m, WOOD, -23, 23, .5, 12, 74, 2); [cut(m, WOOD, [(0, 0), (9, 0), (7, -4), (1.6, -8), (0, -8)], 1.8, (s * 17, 1, 72), rotz(90)) for s in (-1, 1)]
        for i, (x, y, z) in enumerate(((-18, 6, 5), (-13, 4, 2.6), (-9, 8, 7), (-4, 5, 3.4), (1.5, 7.4, 4.6))): candle_(m, (x, y, 74), 1.7, z, i, lit=False, mat=('honey', 'wax', 'honey', 'wax', 'amber')[i])
        m.lathe('amber', [(3.6, 0), (4.6, 1.4), (4.6, 7), (3.6, 8.6)], 10, c=(13, 6.4, 74)); m.lathe('starch', [(5.2, 8), (4, 8.8), (3.4, 10.2), (.01, 10.8)], 10, c=(13, 6.4, 74), caps=False); m.tube('honey', [(13 + 3.8 * math.cos(t), 6.4 + 3.8 * math.sin(t), 82.6) for t in np.arange(8) * TAU / 8], .4, 4, closed=True)
    m.col = [bx((0, LONG / 2, 15), (w / 2, LONG / 2, 15)), bx((0, 3, h / 2), (w / 2, 3, h / 2))]
def svbroken_(m, w, seed):
    "What is left of a cot after so many winters: a frame on its knees, and boards."
    g = rng(seed); a = w / 2 - 2; sv_up(m, 'drift', -a, 3, 0, 44, 4); beam(m, 'drift', (a, 3, 0), (a - 5, 7, 38), 4, 4); beam(m, 'drift', (-a, 3, 32), (a - 4, 6, 27), 2, 12, .4, up=(0, 1, 0)); beam(m, 'drift', (-a, 3, 17), (-a + 2, LONG - 6, 2.4), 2.6, 6); beam(m, 'drift', (a, 5, 15), (a - 3, 92, 2.2), 2.6, 6); beam(m, 'drift', (a - 16, LONG - 12, 2), (a, LONG - 30, 2.4), 4, 4)
    for i in range(5): y = 20 + i * 19; z = 16 - i * 2.4; s = g.choice((-1, 1)); beam(m, 'timber', (-a + 1, y + g.uniform(-3, 3), z if s > 0 else 1.4), (a - 3, y + g.uniform(-6, 6), z if s < 0 else 1.4), 9, 1.4, .3)
    sv_soft(m, 'fleece', np.linspace(-a + 4, a - 6, 6), np.linspace(34, 96, 7), lambda x, y: 10 - y * .07 + 1.8 * math.sin(x * .3 + seed) * math.cos(y * .16 + seed), .5); m.col = [bx((0, LONG / 2, 9), (w / 2, LONG / 2, 9))]
def svbed_drawer_(m):
    "The bottom drawer of something that must have been enormous, lined with folded linen, with a bolster like a reel of thread at one end."
    x, y0, y1, h = 64, 3, 51, 22
    for y in (y0 + 1.4, y1 - 1.4): m.box('oakdark', (0, y, h / 2 + 1), (2 * x, 2.8, h), .7)
    for s in (-1, 1): m.box('oakdark', (s * (x - 1.4), 27, h / 2 + 1), (2.8, y1 - y0, h), .7); m.box('oakdark', (s * 50, 27, 1), (8, 46, 2), .4)
    m.box('oak', (0, y1 + 1.2, h / 2 + 1.5), (2 * x + 6, 2.6, h + 3), .9)
    for s in (-1, 1): m.lathe('gold', [(3.2, 0), (2.4, 1), (1.4, 2.4), (2.2, 4), (.01, 5)], 10, c=(s * 34, y1 + 2.4, 13), R=rotx(-90), caps=False)
    m.box('linen', (0, 27, 9), (2 * x - 7, y1 - y0 - 7, 13), 2.2)
    for i, (q, k) in enumerate((('starch', 0), ('linen', 1.7), ('starch', 3.2))): m.box(q, (4, 27, 16.4 + k), (92 - i * 3, y1 - y0 - 9 - i, 1.6), .6)
    m.lathe('wood', [(8, -20), (8, -18), (5.6, -17), (5.6, 17), (8, 18), (8, 20)], 16, c=(-51, 27, 23), R=rotx(90)); m.lathe('honey', [(5.6, -16.8), (6.7, -15), (6.9, 0), (6.7, 15), (5.6, 16.8)], 16, c=(-51, 27, 23), R=rotx(90), caps=False)
    m.col = [bx((0, 27, 12), (67, 26, 12))]
def svbed_cradle_(m):
    "An iron cradle on two feet, with ashes in it."
    R_ = [(24 * math.cos(t), 24 - 15 * math.sin(t)) for t in np.linspace(0, math.pi, 8)]
    for s in (-1, 1):
        m.tube('iron', [(s * 46, 4, 0), (s * 47, 12, 15), (s * 47, 27, 34), (s * 47, 42, 15), (s * 46, 50, 0)], 1.5, 5); m.tube('iron', [(s * 47, 11, 7), (s * 47, 43, 7)], 1.1, 4); m.tube('iron', [(s * 47, 27, 33), (s * 50, 27, 40), (s * 46, 27, 43), (s * 44, 27, 39)], 1., 4)
    for x in np.linspace(-44, 44, 7): m.tube('iron', [(x, 27 + y, z) for y, z in R_], .8, 4)
    for y, z in R_: m.tube('iron', [(-47, 27 + y, z), (-22, 27 + y, z - .8), (22, 27 + y, z - .8), (47, 27 + y, z)], .75 if 1 < abs(y) < 23 else 1.2, 4)
    sv_soft(m, 'char', np.linspace(-43, 43, 9), np.linspace(6, 48, 6), lambda x, y: 11 + 11 * max(0, 1 - (x / 46) ** 4) * max(0, 1 - ((y - 27) / 23) ** 2) ** .5 + .8 * math.sin(x * .4) * math.sin(y * .5))
    m.col = [bx((0, 27, 17), (50, 25, 17))]
def svbed_coals_(m):
    "Coals for it, dull for now."
    g = rng(8)
    for i in range(24): x, y = g.uniform(-37, 37), 27 + g.normal(0, 7); q = g.uniform(2.6, 4.4); m.box('coal' if i % 3 else 'char', (x, y, 21.6 - abs(y - 27) * .22), (q * 1.4, q, q), 0, R=rotz(g.uniform(0, 180)) @ rotx(g.uniform(-30, 30)))
def svbed_tub_(m):
    "A long copper tub of still water on two blocks of wood, with a rolled rim and a brass ring at each end."
    t = Mesh(); t.lathe('copper', [(40, 5), (48, 7), (52, 14), (53, 30), (55, 33), (54.6, 34.6), (52.6, 34), (51, 30), (50, 25)], 26, caps=False); t.lathe('gold', [(53.4, 26), (54, 27), (53.4, 28)], 26, caps=False)
    s_ = np.array([1., .54, 1.]); [m.parts.setdefault(k, []).append(((P * s_) + [0, 29.7, 0], N / s_ / np.linalg.norm(N / s_, axis=-1, keepdims=True), U, C)) for k, L in t.parts.items() for P, N, U, C in L]
    w = Mesh(); w.lathe('sea', [(50.6, 25.4), (.01, 25.4)], 26, caps=False); [m.parts.setdefault('sea', []).append(((P * s_) + [0, 29.7, 0], N, U * .4, C * .55)) for P, N, U, C in w.parts['sea']]
    for s in (-1, 1): m.box('timber', (s * 27, 29.7, 4), (9, 46, 8), 1); m.tube('gold', [(s * (54 + 3 * math.sin(q)), 29.7 + 5 * math.cos(q), 24 - 5 * abs(math.sin(q))) for q in np.linspace(0, math.pi, 6)], .8, 4)
    m.col = [bx((0, 29.7, 17), (54, 29, 17))]


def _nap(name, mat, w, seed, trim=None):
    def f(m):
        sv_mound(m, mat, w - 5, 24, LONG - 8, 29.2, 14.5, seed)
        if trim: [m.box(trim, (0, y, 29.6), (w - 9, .8, .4), 0) for y in (27, LONG - 11)]
        m.col = [bx((0, LONG / 2 + 8, 34), (w / 2 - 6, 46, 5))]
    f.__name__ = name; f.__doc__ = 'Somebody is asleep in here. More than that is nobody\'s business.'; prop(floor=None, hav='cloth')(f)
for _k, _t in ((0, 'gold'), (1, None), (2, None), (5, None), (6, None)): _nap(f'svbed_nap{_k}', BEDS[_k][1], BEDS[_k][0], 40 + _k, _t)
@prop(floor=None, hav='cloth')
def svbed_nap3(m):
    "A quilt drawn up over something that lies very straight. One gold stitch keeps it shut."
    f = lambda x, y: 17.4 + 12.5 * max(0, 1 - (abs(x - 6) / 47) ** 4) ** .7 * max(0, 1 - (abs(y - 27) / 18) ** 2.4) ** .7; sv_soft(m, 'quilt', 6 + 47 * np.sin(np.linspace(-1, 1, 13) * math.pi / 2), 27 + 18 * np.sin(np.linspace(-1, 1, 9) * math.pi / 2), f)
    for x in (-16, 0, 16): m.tube('gold', [(6 + x - 2.6, 25.6, f(6 + x - 2.6, 25.6) + .3), (6 + x, 27, f(6 + x, 27) + .7), (6 + x + 2.6, 28.4, f(6 + x + 2.6, 28.4) + .3)], .35, 4)
    m.col = [bx((6, 27, 24), (38, 14, 5))]
@prop('effect', sway=9., fxat=(0, 27, 20))
def svbed_nap4(m):
    "The coals are awake. Everything else in there is asleep."
    sv_soft(m, 'emberglow', np.linspace(-41, 41, 8), np.linspace(9, 45, 6), lambda x, y: 13.4 + 13 * max(0, 1 - (x / 46) ** 4) * max(0, 1 - ((y - 27) / 23) ** 2) ** .5)
    for x, y, s in ((-20, 25, 3.4), (3, 30, 4.4), (22, 26, 3.2)): tongue(m, (x, y, 27), s)
    spark(m, 'ember', (0, 27, 27.4), (0, 0, 1), 62)
@prop('effect', sway=11., fxat=(0, 29.7, 24))
def svbed_nap7(m):
    "A faint light, a long way down in very little water."
    for x, s in ((-17, 40), (15, 46)): spark(m, 'cool', (x, 29.7, 26), (0, 0, 1), s)
    spark(m, 'motes', (0, 29.7, 26.4), (0, 0, 1), 40)


# ---------------------------------------------------------------- the fire
def svhearth_stone_(m):
    "The chimney: brick behind, stone at the sides, a pine beam across and a whitewashed hood over it. 170 wide, the fire at y=24."
    o, h = 56, 98; xs, zs = np.linspace(-59, 59, 8), np.linspace(0, h + 3, 6); T = np.array([[[(xs[i + a], 4, zs[j + b]) for a, b in o] for o in (((1, 0), (0, 0), (0, 1)), ((1, 0), (0, 1), (1, 1)))] for i in range(7) for j in range(5)]).reshape(-1, 3, 3); m.tris('brick', T); L = m.parts['brick'][-1]; m.parts['brick'][-1] = (*L[:3], np.clip(.16 + .8 * np.abs(T[..., 0] / 59) ** 1.6 + .25 * (T[..., 2] < 1), 0, 1))
    for s in (-1, 1):
        m.box('brick', (s * 59, 22, h / 2), (5, 44, h), 0)
        for i, (z0, z1) in enumerate(((0, 26), (26, 50), (50, 76), (76, 99))): m.box('dressed', (s * (73 - i % 2), 22 + i % 2, (z0 + z1) / 2), (28, 46, z1 - z0 - .5), 1.8)
        cut(m, WOOD, [(0, 0), (12, 0), (11, -4), (5, -9), (3, -15), (0, -15)], 10, (s * 73, 45, 99), rotz(90))
    m.box('slab', (0, 45, 2.4), (190, 84, 4.8), 1.6); beam(m, WOOD, (-88, 25, 107), (88, 25, 107), 48, 16, 1.6); beam(m, WOOD, (-95, 28, 117.4), (95, 28, 117.4), 56, 4.6, 1.2)
    for i in range(6): boss(m, 'gold', (-70 + i * 28, 49, 107), 3)
    a, b = (84, 47, 119.6), (42, 21, 336); at = lambda s, d, t: (s * (a[0] + (b[0] - a[0]) * t), (a[1] + (b[1] - a[1]) * t) if d else 0, a[2] + (b[2] - a[2]) * t)
    def hood(t, mat, u, v, out):
        for q in ([at(1, 1, u), at(-1, 1, u), at(-1, 1, v), at(1, 1, v)], [at(1, 0, u), at(1, 1, u), at(1, 1, v), at(1, 0, v)], [at(-1, 1, u), at(-1, 0, u), at(-1, 0, v), at(-1, 1, v)]): t.quad(mat, np.array(q) + [0, out, 0], uv=None)
    hood(m, 'lime', 0, 1, 0); sv_blue(m, lambda t: hood(t, B, .33, .385, .35), .8, 'dressed'); sv_blue(m, lambda t: hood(t, B, .405, .413, .35), .8, 'dressed')
    [m.tube('iron', [(-34, y, 11), (34, y, 11)], 1.2, 5) for y in (14, 24, 34)]
    for s in (-1, 1): m.tube('iron', [(s * 34, 8, 11), (s * 34, 40, 11), (s * 34, 42, 24)], 1.4, 5); [m.tube('iron', [(s * 34, y, 4), (s * 34, y, 11)], 1.4, 5) for y in (12, 38)]; ball(m, 'gold', (s * 34, 42, 26), 2.6, 8)
    m.tube('iron', [(-54, 10, 60), (-54, 10, 88), (-50, 11, 90), (-8, 25, 90), (-6, 26, 87)], 1.1, 5); m.tube('iron', [(-54, 10, 66), (-30, 18, 89)], .8, 4); m.tube('iron', [(-6, 26, 88), (-6, 26, 72)], .6, 4)
    c = (-6, 26, 50); m.lathe('iron', [(7, 0), (10.4, 3), (10.8, 9), (8, 14), (7.4, 14.6), (4, 16), (.01, 16.6)], 12, c=c); m.tube('iron', [(-15, 26, 63), (-12, 26, 71), (-6, 26, 73), (0, 26, 71), (3, 26, 63)], .7, 4); m.tube('iron', [(3, 26, 57), (9, 26, 60), (11, 26, 65)], [1.6, 1.2, .9], 5)
    m.col = [bx((s * 73, 23, 50), (15, 24, 50)) for s in (-1, 1)] + [bx((0, 3, 50), (58, 4, 50)), bx((0, 28, 109), (95, 28, 11)), bx((0, 17, 180), (74, 17, 60)), bx((0, 24, 7), (36, 15, 7)), bx((0, 45, 2), (95, 42, 2.4))]
def svhearth_shelf_(o):
    "On the shelf over the fire: brass in a row, by size, and the glass that says when supper is over."
    m = Mesh()
    g = 'gold'
    for i, x in enumerate((-82, -68, -56, -46)): k = 1 - i * .14; m.lathe(g, [(6 * k, 0), (6 * k, 1), (2 * k, 3), (1.6 * k, 9 * k), (3 * k, 12 * k), (1.4 * k, 14 * k), (2.6 * k, 18 * k)], 8, c=(x, 26, 0)); candle_(m, (x, 26, 18 * k), 1.5 * k, 8 * k, i, lit=False)
    for z in (0, 17): m.lathe(WOOD, [(6, z), (6, z + 1.6)], 9, c=(0, 26, 0))
    m.lathe('ice', [(4.4, 1.6), (4, 6), (.7, 9.4), (4, 12.8), (4.4, 17)], 9, c=(0, 26, 0), caps=False); [m.tube(WOOD, [(5 * math.cos(a), 26 + 5 * math.sin(a), 1), (5 * math.cos(a), 26 + 5 * math.sin(a), 17.6)], .5, 4) for a in (.5, 2.6, 4.7)]
    for x, r, h, k in ((40, 5.4, 11, 'starch'), (54, 4.6, 9, 'starch'), (66, 4., 7.4, 'starch')): sv_blue(m, lambda t: sv_tin(t, k, (x, 24, 0), r, h, B), .8, 'dressed'); 
    m.lathe(g, [(5, 0), (5.6, 5), (4.4, 7), (.01, 8)], 10, c=(82, 26, 0)); m.tube(g, [(76.6, 26, 5), (77, 26, 11), (82, 26, 13), (87, 26, 11), (87.4, 26, 5)], .6, 4)
    o.add(m, (0, 0, 119.8), collide=False)
def svhearth_green_(m):
    "Tied along the shelf over the fire."
    svgarland_(o := Mesh(), 150, 12, 5, 32); m.add(o, (0, 56, 116), collide=False)
def svhearth_logs_(m):
    "Three logs and what they have become."
    for y, z, l, r, a in ((17, 14.4, 60, 4.2, 4), (29, 14.2, 56, 3.8, -5), (23, 20.6, 50, 3.6, 9)): t = Mesh(); t.lathe('scorch', [(r * .9, -l / 2), (r, -l / 4), (r * .94, l / 4), (r * .84, l / 2)], 8); m.add(t, (0, y, z), R=rotz(a) @ roty(90), collide=False)
    g = rng(2); [m.box('coal', (g.uniform(-26, 26), 24 + g.normal(0, 6), 7.4 + g.uniform(0, 2)), (5, 4, 3.4), 0, R=rotz(g.uniform(0, 180))) for _ in range(14)]; m.box('coal', (0, 24, 6), (58, 22, 2), .5)
def sv_lick(m, x, y, z, w, h, a, lean=0.):
    "One flame, broad below, seen from any side."
    for t in (a, a + 1.2, a + 2.3): c, s = math.cos(t) * w / 2, math.sin(t) * w / 2; m.quad('flame', [(x - c, y - s, z), (x + c, y + s, z), (x + c + lean, y + s, z + h), (x - c + lean, y - s, z + h)], two=True)
@prop('effect', sway=6.2, fxat=(0, 24, 12))
def svhearth_flames(m):
    "A low steady fire, banked by somebody who knows how."
    for i, (x, y, w, h) in enumerate(((-23, 23, 15, 17), (-16, 28, 21, 26), (-9, 21, 23, 33), (-2, 28, 26, 42), (5, 20, 25, 37), (11, 27, 24, 31), (18, 22, 19, 25), (24, 26, 14, 16), (-5, 16, 20, 20), (8, 15, 18, 18))): sv_lick(m, x, y, 9, w, h, i * .7, -x * .1)
    m.quad('emberglow', [(30, 36, 10.4), (-30, 36, 10.4), (-30, 12, 10.4), (30, 12, 10.4)]); spark(m, 'warm', (0, 41, 46), (0, 1, .1), 86)


# ---------------------------------------------------------------- the table
def svtable_(m):
    "A long plain table, 180 by 66: three boards scrubbed white, on two trestles. Top at 52.3."
    for i in range(3): beam(m, PALE, (-90, -22 + i * 22, 50), (90, -22 + i * 22, 50), 21.7, 4.6, .9)
    for s in (-1, 1):
        x = s * 66; beam(m, WOOD, (x, -29, 45.4), (x, 29, 45.4), 7, 5, .8); beam(m, WOOD, (x, -24, 3), (x, 24, 3), 8, 6, 1)
        for q in (-1, 1): beam(m, WOOD, (x, q * 20, 5), (x, q * 11, 44), 5, 6, .8, up=(1, 0, 0))
        beam(m, WOOD, (x, -14, 24), (x, 14, 24), 4, 6, .6)
    beam(m, WOOD, (-74, 0, 24), (74, 0, 24), 4, 6, .8); m.col = [bx((0, 0, 50), (90, 33, 2.4)), bx((-66, 0, 24), (5, 26, 24)), bx((66, 0, 24), (5, 26, 24))]
def svbench_(m, L):
    "A bench to go with it, seat at 32."
    beam(m, PALE, (-L / 2, 0, 30), (L / 2, 0, 30), 20, 4, 1); beam(m, WOOD, (-L / 2 + 10, 0, 22), (L / 2 - 10, 0, 22), 3, 5, .6)
    for s in (-1, 1): cut(m, WOOD, [(-10, 0), (-4, 0), (0, 7), (4, 0), (10, 0), (8, 14), (8.6, 28), (-8.6, 28), (-8, 14)], 3.6, (s * (L / 2 - 16), 0, 0), rotz(90))
    m.col = [bx((0, 0, 16), (L / 2, 10, 16))]
SEATS = ((-60, -1), (0, -1), (60, -1), (-34, 1), (36, 1))  # along the table, and which side of it
def svware_set_(m):
    "Five wooden bowls, pewter mugs, one loaf, and exactly the right number of spoons."
    z = 52.3; g = rng(6)
    for i, (x, s) in enumerate(SEATS):
        y = s * 21; m.lathe('steel', [(7.8, 0), (9.4, .9), (.01, .7)], 12, c=(x, y, z), caps=False); m.lathe('oak', [(3.6, 0), (5.4, 2), (6.8, 4.6), (6.1, 4.6), (5, 3.2)], 12, c=(x, y, z + .8), caps=False); m.lathe('ember' if i % 2 else 'bone', [(5.4, 3.5), (.01, 3.6)], 9, c=(x, y, z + .8), caps=False)
        q = x - s * 13; m.lathe('steel', [(3.5, 0), (2.9, 1.6), (3.1, 7.6), (2.7, 7.6), (.01, 5.4)], 9, c=(q, y - s * 5, z), caps=False); m.tube('steel', [(q - s * 3, y - s * 5, z + 6.6), (q - s * 5.4, y - s * 5, z + 6), (q - s * 5.2, y - s * 5, z + 2.6), (q - s * 3, y - s * 5, z + 2)], .45, 4)
        m.lathe(PALE, [(.01, 0), (1.7, 2), (.5, 4.6), (.5, 12.4)], 5, c=(x + s * 12, y + s * 5, z + .5), R=rotx(90 * s) @ np.diag([1., .3, 1.]) if s > 0 else rotx(-90) @ np.diag([1., .3, 1.]))
    m.box(PALE, (4, 0, z + .8), (30, 15, 1.6), .5); sv_soft(m, 'honey', np.linspace(-9, 9, 7), np.linspace(-5.6, 5.6, 6), lambda x, y: z + 1.5 + 6.6 * max(0, 1 - (x / 9) ** 4) ** .5 * max(0, 1 - (y / 5.6) ** 4) ** .5, .72); m.box('steel', (17, 0, z + 1.8), (2.2, 13, .3), .1)
    m.lathe('steel', [(5, 0), (5.4, .8), (4.4, 2), (5.8, 6), (5.4, 10), (3.4, 14), (3.8, 17), (3.3, 17), (3., 14), (.01, 13)], 12, c=(-24, 1, z)); m.tube('steel', [(-20.4, 1, z + 15), (-16.4, 1, z + 13), (-17, 1, z + 6), (-19, 1, z + 4)], .7, 4)
    m.lathe('oak', [(6, 0), (10, 5), (9.4, 5.2), (6, 2), (.01, 1.6)], 13, c=(38, 0, z)); [ball(m, 'oakdark' if i % 3 else 'timber', (38 + 5 * math.cos(i * 1.26) * (i < 5), 5 * math.sin(i * 1.26) * (i < 5), z + 5.4 + 2.6 * (i == 5)), 2.6, 5) for i in range(6)]
    for i, x in enumerate((-64, 68)): m.lathe('iron', [(5, 0), (5.2, 1), (2, 1.6), (1.8, 4), (2.6, 5)], 9, c=(x, 0, z)); candle_(m, (x, 0, z + 4.6), 1.9, 9 + i * 2, i, lit=False)
def svware_lit_(m):
    "The two flames on the table, and a small glow round each."
    for i, x in enumerate((-64, 68)): z = 52.3 + 4.6 + 9 + i * 2; tongue(m, (x, 0, z + 1.8), 1.7); spark(m, 'warm', (x, 0, z + 2), (0, 1, 0), 15); spark(m, 'warm', (x, 0, z + 2), (1, 0, 0), 15)
def svtable_runner_(m):
    "Best linen down the middle, on days that deserve it: which days those are is on the rota."
    q = [(-92.5, 38), (-90.7, 52.8), (90.7, 52.8), (92.5, 38)]
    for a, b, k in ((-10, -8, B), (-8, -6.4, 'starch'), (-6.4, 6.4, B), (6.4, 8, 'starch'), (8, 10, B)): sv_blue(m, lambda t: cloth(t, k, [[(x, y, z) for y in (a, b)] for x, z in q]))
    for s in (-1, 1): m.tube('starch', [(s * 92.5, -10, 38), (s * 92.5, 10, 38)], .5, 4)


# ---------------------------------------------------------------- the board with the bells
BELLS = [-62.5 + 25 * i for i in range(6)]
def svbell_board(m):
    "Six bells, six signs. 160 wide, 92 high: a carved frame, a blue ground, a crest, and a wire to each bell."
    sv_blue(m, lambda t: t.box(B, (0, 2, 35), (152, 3, 68), 0), .95, 'dressed')
    for z, w, d, t in ((1.5, 164, 12, 3), (67, 160, 8, 7), (71.4, 168, 13, 2.6)): beam(m, DARK, (-w / 2, d / 2, z), (w / 2, d / 2, z), d, t, .8)
    for s in (-1, 1): sv_up(m, DARK, s * 76.5, 4, 2, 64, 7, 8); [m.lathe('gold', [(2, 0), (1.6, .7), (0, 1.1)], 7, c=(s * 76.5, 8, z), R=rotx(-90), caps=False) for z in (12, 33, 54)]; cut(m, DARK, [(0, 0), (11, 0), (10, -4), (4, -8), (2, -14), (0, -14)], 5, (s * 62, .5, 0), rotz(90))
    c = [(-70, 0), (70, 0)] + [(x, 4 + 17 * max(0, math.cos(x / 140 * math.pi)) ** 1.5 + 1.6 * math.cos(x * .36)) for x in np.linspace(70, -70, 33)]; cut(m, DARK, Polygon(c).buffer(0), 3, (0, 3.6, 72.6)); m.lathe('gold', [(6.4, 0), (6.4, 1), (4.6, 1.8), (4, 1.4), (.01, 1.4)], 14, c=(0, 5, 82), R=rotx(-90)); [m.box('oakdark', (r * math.sin(a) / 2, 6.6, 82 + r * math.cos(a) / 2), (.7, .4, r), 0, R=roty(math.degrees(a))) for r, a in ((3, 1.1), (4.4, -.6))]
    for i in range(24): m.box(DARK, (-73.6 + i * 6.4, 6.6, 62), (3.4, 4, 3), 0)  # teeth, all the way along
    for i, x in enumerate(BELLS): m.box(PALE, (x, 4.4, 13), (21, 1.8, 19), 0); m.box('bone', (x, 5.2, 13), (18.4, .8, 16.4), 0); m.tube('steel', [(x, 6.6, 55), (x, 6.6, 59.4 - i * .55), (78, 6.6, 59.4 - i * .55)], .18, 3); m.lathe('gold', [(2.6, 0), (2.2, 1.4), (.9, 2), (.9, 5), (.01, 5)], 8, c=(x, 3.4, 53), R=rotx(-90))
    s = lambda k: (BELLS[k], 5.9, 13)
    def shape(k, mat, pts, t=.7, y=0.): cut(m, mat, pts, t, np.array(s(k)) + [0, y, 0])
    m.tube('steel', [(BELLS[0] - 5.4, 6.3, 6.6), (BELLS[0] + 5.4, 6.3, 19.6)], [.15, .6], 4); m.tube('red', [(BELLS[0] + 5.2, 6.4, 19), (BELLS[0] + 7.6, 6.4, 16), (BELLS[0] + 3, 6.4, 12.4), (BELLS[0] + 6.4, 6.4, 9), (BELLS[0] + 1.6, 6.4, 6.8)], .4, 4)
    m.tube('oakdark', [(BELLS[1] - 5.6, 6.3, 6.4), (BELLS[1] - .6, 6.3, 12.4)], .7, 5)
    for j, a in enumerate(np.linspace(-.9, .95, 6)): d = np.array([math.sin(a + .72), math.cos(a + .72)]); n = np.array([d[1], -d[0]]); p = np.array([-.8, -.8]); shape(1, 'black' if j % 2 else 'pearl', [tuple(p), tuple(p + d * 5 + n * 1.7), tuple(p + d * 9), tuple(p + d * 5 - n * 1.7)], .5, .1 * (j % 2))
    shape(2, 'honey', [(-2, -5.6), (2, -5.6), (2, 2.4), (1.2, 3), (-2, 2.4)]); shape(2, 'gold', [(-5, -7), (5, -7), (4, -5.4), (-4, -5.4)]); shape(2, 'ember', [(0, 3.2), (1.5, 4.8), (.2, 8), (-1.3, 4.9)])
    m.add(_slant(lambda t: (cut(t, 'oakdark', [(-.8, -7), (.8, -7), (.8, 4), (-.8, 4)], .7), cut(t, 'jet', [(-5, 2.6), (4, 2.6), (5.4, 4.4), (4, 6.4), (-5, 6.4)], 1.))), s(3), R=roty(28), collide=False)
    shape(4, 'velvet', [(-3.4, 3.6), (3.4, 3.6), (2.6, .2), (0, -1.4), (-2.6, .2)], .8); shape(4, 'pearl', [(-3.9, 6.4), (-3.5, 3.6), (3.5, 3.6), (3.9, 6.4)], .4); shape(4, 'pearl', [(-.5, -1.4), (.5, -1.4), (.6, -5.6), (3.4, -6.8), (-3.4, -6.8), (-.6, -5.6)], .5)
    fan = [(7 * math.sin(a), -4 + 10.4 * math.cos(a) - .7 * (j % 2)) for j, a in enumerate(np.linspace(-1.25, 1.25, 13))]; shape(5, 'sea', fan + [(1.8, -6.6), (-1.8, -6.6)]); [m.tube('pearl', [(BELLS[5] + .5 * math.sin(a), 6.4, 13 - 5), (BELLS[5] + 6.4 * math.sin(a), 6.4, 13 - 4 + 9.4 * math.cos(a))], .28, 3) for a in np.linspace(-1., 1., 5)]
    m.col = [bx((0, 4, 45), (80, 5, 46))]
def _slant(f): t = Mesh(); f(t); return t
def svbell_board_(m): svbell_board(m)
def svbell_set_(m, mat):
    "The bells themselves, each at the end of a curled spring. They remember being pulled for a long moment."
    for i, x in enumerate(BELLS):
        s = 1 if i % 2 else -1; P = [(x + s * (1.4 + t * .52) * math.sin(t), 7.4, 53 + (1.4 + t * .52) * math.cos(t)) for t in np.linspace(0, 10.2, 14)]; e = np.array(P[-1]); b = np.array([x, 9.6, 39.4]); m.tube(mat, P + [tuple((e + b) / 2 + [s * -1.6, .6, 1]), tuple(b)], .5, 3)
        m.lathe(mat, [(6, -9.6), (4.6, -6.6), (3.9, -2.6), (2.7, -.5), (.01, .1)], 11, c=b, caps=False); m.lathe('char', [(5.6, -9.4), (.01, -4)], 7, c=b, caps=False); m.lathe('iron', [(.01, -11), (1.2, -9.8), (.01, -8.6)], 5, c=b)
def svbell_green_(m):
    "Tied along the top of the board."
    svgarland_(o := Mesh(), 160, 10, 2, 32); m.add(o, (0, 0, 106), collide=False)
def svbell_shine_(m):
    "A faint cold light under each, blue going to green. It isn't the fire's."
    for i, x in enumerate(BELLS): spark(m, 'cool', (x, 14.8, 31), (0, 1, 0), 21); spark(m, 'cool', (x, 11, 30.4), (0, 0, 1), 13)


def svlectern_(m):
    "Under the bells: a desk to stand before. The slope looks at whoever comes."
    for a in (45, 135): t = Mesh(); beam(t, DARK, (-15, 0, 3), (15, 0, 3), 6, 6, 1); m.add(t, (0, 14, 0), a, collide=False)
    m.lathe(DARK + 'v', [(4.6, 5), (5.4, 8), (3.2, 12), (3, 30), (4.4, 36), (3, 42), (2.8, 62), (4.6, 68)], 10, c=(0, 14, 0), caps=False); R = rotx(-24); t = Mesh(); beam(t, DARK, (-21, 0, 0), (21, 0, 0), 30, 2.4, .7); beam(t, DARK, (-21, 14.4, 2), (21, 14.4, 2), 2, 3.6, .5); m.add(t, (0, 15, 74), R=R, collide=False); [cut(m, DARK, [(-9, 0), (9, -7), (9, -9), (3, -14), (-3, -14), (-9, -9)], 3, (s * 9, 14, 78), rotz(90)) for s in (-1, 1)]
    m.lathe('iron', [(2.4, 0), (2.4, 3.4), (1, 4)], 7, c=(17, 3.4, 80)); m.tube('pearl', [(17, 3.4, 82), (19, 2, 93)], [.3, .9], 3); m.col = [bx((0, 14, 34), (9, 9, 34)), ('box', np.array([0, 15, 74.]), np.array([21, 15, 1.6]), R)]
def svlectern_page_(m):
    "The rota. Six rows, seven columns, and somebody has used a ruler for the frame, the lines and, one suspects, the ribbon."
    R = rotx(-24); t = Mesh(); t.box('oakdark', (0, -1, 1.9), (37, 26, 1.2), .3); t.box('parch', (0, -1, 2.7), (34.6, 23.6, .5), .1); g = rng(9); q = ('starch', 'black', 'honey', 'ember', 'velvet', 'sea')
    for i in range(8): t.box('char', (-9 + i * 3.6, -1.8, 3), (.16, 17.4, .1), 0, faces='Z')
    for i in range(7): t.box('char', (0, 6.9 - i * 2.9, 3), (32, .16, .1), 0, faces='Z')
    for i in range(6): t.box(q[i], (-13, 5.4 - i * 2.9, 3.02), (4.6, 1.7, .16), 0, faces='Z'); [t.box(q[i], (-7.2 + j * 3.6, 5.4 - i * 2.9, 3.02), (1.7, 1.3, .14), 0, faces='Z') for j in range(7) if (i * 3 + j * 2) % 5 > 1]
    t.box('oakdark', (-6, 9, 3.02), (20, 1.2, .12), 0, faces='Z'); t.lathe('red', [(2, 0), (1.7, .6), (.01, .7)], 9, c=(13, 9, 2.9)); sv_blue(t, lambda u: u.box(B, (13, 5.6, 3), (1.6, 6, .2), 0, faces='Z'), .8); m.add(t, (0, 15, 74), R=R @ rotz(180), collide=False)
@prop(floor=None, hav='wood')
def svlectern_rota(m): "What one presses to read it. The page is drawn with the room."; R = rotx(-24); m.col = [('box', np.array([0, 15, 74.]) + R @ np.array([0, 1, 2.4]), np.array([18.5, 13, 1.2]), R)]


# ---------------------------------------------------------------- sitting by the fire
def svsettle_(m):
    "A settle with a high back and two wings, 130 wide, seat at 33: whoever sits there has the fire at one end and the beds behind her."
    w, d = 130, 36; n = 9
    for i in range(n): x = -w / 2 + (i + .5) * w / n; beam(m, DARK, (x, 3, 6), (x, 3, 104), w / n - .4, 2.4, .1, up=(0, 1, 0))
    beam(m, DARK, (-w / 2 - 2, 4, 105), (w / 2 + 2, 4, 105), 7, 4, 1); beam(m, DARK, (-w / 2, d / 2 + 2, 30), (w / 2, d / 2 + 2, 30), d - 2, 3.4, 1); beam(m, DARK, (-w / 2, d - 3, 24), (w / 2, d - 3, 24), 2.4, 9, .6)
    for s in (-1, 1): cut(m, DARK, [(0, 0), (d, 0), (d, 34), (d - 2, 44), (d + 1, 50), (d - 5, 54), (16, 56), (13, 70), (17, 88), (12, 102), (0, 104)], 3.4, (s * w / 2, 0, 0), rotz(90))
    sv_blue(m, lambda t: [pad(t, B, (x, d / 2 + 3, 31.6), (60, d - 9, 4.4), cord=False) for x in (-32, 32)])
    t = Mesh(); pad(t, 'quilt', (0, 0, 0), (25, 23, 7), cord=False); m.add(t, (44, 10.5, 49), R=rotz(-14) @ rotx(-72), collide=False); t = Mesh(); pad(t, 'starch', (0, 0, 0), (21, 19, 6), cord=False); m.add(t, (-48, 10, 47), R=rotz(12) @ rotx(-74), collide=False)
    m.col = [bx((0, d / 2, 17), (w / 2 + 2, d / 2, 17)), bx((0, 4, 54), (w / 2 + 2, 4, 54))]
def svmending_(m):
    "The mending corner: a stool, a basket of wool, a hoop with something half finished in it, and one stocking that is mostly darn."
    c = (0, 0); m.lathe(WOOD, [(12, 27), (13, 28), (13, 30.4), (.01, 30.4)], 14, c=(*c, 0)); sv_blue(m, lambda t: pad(t, B, (*c, 30.4), (19, 19, 3.4), cord=False), .8); [beam(m, WOOD, (12 * math.cos(a), 12 * math.sin(a), 0), (7 * math.cos(a), 7 * math.sin(a), 28), 3, 3, .5, up=(0, 1, .1)) for a in (.6, 2.7, 4.8)]
    sv_basket(m, (33, -2, 0), 13, 15); [ball(m, k, (33 + 6 * math.cos(i * 1.3), -2 + 6 * math.sin(i * 1.3), 14 + i % 2 * 3), 4.4, 8) for i, k in enumerate(('starch', 'black', 'honey', 'ember', 'velvet', 'sea'))]; [m.tube(PALE, [(30 + s, -4, 14), (26 + s * 6, 4, 30)], .35, 4) for s in (-1, 1)]
    P = [(30 + q[0], 10, q[1]) for q in ((0, 11), (0, 0))]; m.tube('starch', [(29, 10.4, 20), (29, 12, 13), (29, 12.6, 6), (32, 12.8, 4)], [2.2, 2.4, 2.1, 1.6], 6); m.box('ember', (29, 14.4, 10), (2.6, .5, 3), .1); m.box('sea', (30.4, 14.2, 6), (2.6, .5, 2.4), .1)
    m.col = [bx((0, 0, 16), (12, 12, 16)), bx((33, -2, 8), (12, 12, 8))]
def svhoop_(m):
    "A standing hoop: six colours in a row on white, five of them done."
    m.tube(WOOD, [(-11, 0, 0), (0, 0, 3), (11, 0, 0)], 1.4, 5); m.tube(WOOD, [(0, -9, 0), (0, 0, 3), (0, 9, 0)], 1.4, 5); m.tube(WOOD, [(0, 0, 3), (0, 0, 40)], 1.3, 6); t = Mesh(); t.tube(WOOD, [(14 * math.cos(a), 14 * math.sin(a), 0) for a in np.arange(16) * TAU / 16], .9, 5, closed=True); t.lathe('starch', [(13.4, .1), (.01, .2)], 16, caps=False); t.lathe('starch', [(.01, -.2), (13.4, -.1)], 16, caps=False)
    for i, k in enumerate(('honey', 'black', 'ember', 'velvet', 'sea')): t.box(k, (-7.6 + i * 3.4, 1, .4), (2, 12 - abs(i - 2) * 1.6, .3), .1)
    m.add(t, (0, 2, 52), R=rotx(62), collide=False)


# ---------------------------------------------------------------- work
def sviron(m, c, a=0., s=1.):
    t = Mesh(); q = Polygon([(-4, -6), (4, -6), (4.4, 0), (2.6, 5), (0, 8.4), (-2.6, 5), (-4.4, 0)]); u = Mesh(); cut(u, 'jet', q, 2.6, bev=0); t.add(u, (0, 0, 1.4), R=rotx(-90), collide=False); t.tube('iron', [(0, -4, 2.6), (0, -4, 6), (0, 3, 6.4), (0, 3, 2.6)], .6, 4); t.tube(PALE, [(0, -3.4, 6), (0, 2.4, 6.4)], 1.2, 6); m.add(t, c, a, s, collide=False)
def svironing_(m):
    "The ironing table, 100 by 40, padded, a stripe along its edge, and the shirt that is next."
    beam(m, WOOD, (-50, 20, 48), (50, 20, 48), 40, 4, .8); [beam(m, WOOD, (x, y, 0), (x, y, 46), 4.4, 4.4, .7, up=(0, 1, 0)) for x in (-45, 45) for y in (4, 36)]; beam(m, WOOD, (-47, 20, 13), (47, 20, 13), 34, 2.4, .5); m.box('starch', (0, 20, 50.7), (98, 39, 1.8), .7); m.box('starch', (0, 40.1, 48), (98, .8, 6), .2); sv_blue(m, lambda t: t.box(B, (0, 40.6, 46.4), (98, .3, 1.2), 0))
    z = 51.7; cloth(m, 'linen', [[(x + 0 * y, y, z + .5 + .3 * math.sin(x * .5 + y * .3)) for x in np.linspace(-20, 14, 6)] for y in np.linspace(6, 34, 4)] + [[(x, 41.4 + q * .6, 49 - q * 12) for x in np.linspace(-20, 14, 6)] for q in (0, 1)]); cloth(m, 'linen', [[(14 + 13 * u, y + u * 6, z + .7) for u in (0, .5, 1)] for y in (8, 13, 18)]); [ball(m, 'pearl', (-3, y, z + 1), .8, 5) for y in (12, 19, 26)]
    m.lathe('iron', [(6.4, 0), (6.4, 1.4)], 9, c=(34, 27, z)); sviron(m, (34, 26, z + 1.4), 24); sviron(m, (22, 28, z + .2), -40); sv_pile(m, (-36, 16, z), 21, 17, ('starch', B, 'starch', 'velvet'), 3.6, 3, .6); m.lathe('steel', [(4, 0), (6.4, 3.6), (6, 3.8), (3.6, 1), (.01, .8)], 11, c=(-34, 34, z))
    sv_basket(m, (-22, 21, 14.2), 14, 16); sv_pile(m, (-22, 21, 25), 17, 15, ('starch', B, 'linen'), 3, 4, 0); sv_pile(m, (20, 21, 14.2), 26, 20, ('linen', 'starch', 'plaid', 'starch'), 3.4, 5, 0); m.col = [bx((0, 20, 26), (50, 20, 26))]
def svcopper_(m):
    "The laundry copper: a brick block with a fire under it and a copper pan let into the top, a lid leaning by, and the paddle."
    m.box('brick', (0, 29, 25), (60, 58, 50), 0); m.box('slab', (0, 29, 51.4), (64, 62, 3.4), 1); m.lathe('copper', [(24, 49), (24.4, 58), (26.6, 60), (26.6, 61.6), (24.6, 61.8), (23, 59), (22.4, 54)], 20, c=(0, 30, 0), caps=False); m.lathe('ice', [(23.4, 56), (.01, 56)], 20, c=(0, 30, 0), caps=False); g = rng(4)
    for i in range(9): a, r = g.uniform(0, TAU), g.uniform(3, 17); m.lathe('pearl', [(g.uniform(3, 5.4), 0), (2.6, 1.8), (.01, 2.6)], 7, c=(r * math.cos(a), 30 + r * math.sin(a), 56), caps=False)
    m.box('iron', (0, 58.6, 18), (22, 1.6, 18), .4); m.box('char', (0, 59.6, 11.6), (16, .3, 3), 0); m.tube('gold', [(5, 59.4, 20), (5, 61.6, 20), (10, 61.6, 20)], .7, 4); m.box('slab', (0, 62, 1.6), (34, 8, 3.2), .6)
    m.tube('iron', [(-20, 7, 52), (-20, 7, 118), (-20, 1, 126)], 4.2, 8); ring(m, 'iron', 4.8, .8, 66, (-20, 7), 8, 4); m.tube(PALE, [(12, 40, 57), (26, 14, 99)], 1.2, 6); m.lathe(PALE, [(24.6, 0), (24.6, 1.8), (.01, 1.8)], 16, c=(27.5, 60, 24), R=rotz(-66) @ rotx(-83)) if False else None; m.col = [bx((0, 29, 27), (31, 30, 27)), bx((0, 30, 56), (26, 26, 5))]
def svwash_(m):
    "Two baskets, one of white and one of everything else. They are never to meet."
    sv_basket(m, (-17, 16, 0), 14, 17); sv_basket(m, (17, 18, 0), 14, 17); g = rng(7)
    for i in range(8):
        s = -1 if i % 2 else 1; k = ('starch', 'linen')[i // 2 % 2] if s < 0 else ('ember', 'sea', 'velvet', 'honey')[i // 2]; a, r = g.uniform(0, 6), g.uniform(0, 5); t = Mesh(); t.box(k, (0, 0, 0), (16, 11, 4.6), 1.4); m.add(t, (s * 17 + r * math.cos(a), 17 + r * math.sin(a), 14.6 + i * .5), R=rotz(g.uniform(0, 180)) @ rotx(g.uniform(-18, 18)), collide=False)
    m.col = [bx((-17, 16, 9), (12, 12, 9)), bx((17, 18, 9), (12, 12, 9))]
def sv_boot(m, mat, c, h, k=1.):
    "One boot or shoe, toe to +y, h high."
    x, y, z = c; m.box('hide', (x, y + 1.4, z + .6), (4.4, 12.6, 1.2), 0); sv_soft(m, mat, x + 2.2 * np.sin(np.linspace(-1, 1, 5) * math.pi / 2), y + 1.4 + 6.2 * np.sin(np.linspace(-1, 1, 5) * math.pi / 2), lambda u, v: z + 1.1 + (3.2 - .16 * (v - y)) * max(0, 1 - ((u - x) / 2.25) ** 4) ** .5 * max(0, 1 - ((v - y - 1.4) / 6.3) ** 4) ** .5)
    if h > 4: m.lathe(mat, [(2.1, 1), (2.2, h * .5), (2.6, h), (2, h - 3)], 6, c=(x, y - 2, z), caps=False)
def svboots_(m):
    "A boot rack: every pair has its place, toes to the front, and there is a brush for each kind of mud."
    for z in (8, 27, 46): sv_board(m, WOOD, -37, 37, 1, 21, z)
    for s in (-1, 1): sv_board(m, WOOD, s * 37 - 1.2, s * 37 + 1.2, 1, 22, 47, 47)
    for i, (x, z, k, h) in enumerate(((-26, 8, 'black', 14), (-8, 8, 'hide', 15), (10, 8, 'char', 12), (27, 8, 'hide', 9), (-26, 27, 'velvet', 3), (-9, 27, 'velvet', 3))): [sv_boot(m, k, (x + s * 2.9, 9, z), h) for s in (-1, 1)]
    for x, k in ((-26, 'char'), (-17, 'hide')): sv_tin(m, 'copper', (x, 10, 46), 3.6, 2.6, k)
    for x, a in ((-2, 12), (12, -8)): t = Mesh(); t.box(WOOD, (0, 0, 3.2), (12, 4.4, 2), .8); t.box('jet', (0, 0, 1.2), (11, 3.8, 2.4), .3); m.add(t, (x, 11, 46), a, collide=False)
    m.box('linen', (27, 11, 47), (12, 9, 2), .7); m.col = [bx((0, 11.5, 24), (38, 11, 24))]


def sv_broom(m, x, y, z0, z1, kind, k='wicker'):
    "Something on a long handle, standing or hanging the right way up: its head at z0."
    if kind == 'besom': m.tube('timber', [(x, y, z0 + 20), (x, y, z1)], 1.2, 5); m.lathe(k, [(7.4, 0), (6.4, 8), (3.4, 20), (1.8, 26)], 10, c=(x, y, z0)); [ring(m, 'hide', r, .5, z, (x, y), 8, 3) for z, r in ((z0 + 17, 4.2), (z0 + 21, 3.2))]
    elif kind == 'broom': m.tube(WOOD, [(x, y, z0 + 9), (x, y, z1)], 1.1, 5); m.box(WOOD, (x, y, z0 + 9), (20, 5, 3.4), 0); m.box(k, (x, y, z0 + 4), (19, 4.4, 8), 0)
    elif kind == 'mop':
        m.tube(WOOD, [(x, y, z0 + 16), (x, y, z1)], 1.1, 5); m.lathe('iron', [(2, 15), (2, 19)], 6, c=(x, y, z0))
        for i in range(7): a = i * TAU / 7; m.tube(k, [(x, y, z0 + 17), (x + 3.4 * math.cos(a), y + 2.4 * math.sin(a), z0 + 12), (x + 5 * math.cos(a), y + 3 * math.sin(a), z0 + 1 + i % 3)], [.8, 1.1, .9], 3)
    elif kind == 'duster':
        m.lathe(WOOD, [(.9, 14), (1.1, 26), (1.5, 30), (.01, 31)], 6, c=(x, y, z0)); m.lathe('gold', [(1.7, 12), (1.7, 15)], 6, c=(x, y, z0)); g = rng(int(abs(x) * 7) + 3)
        for i in range(12): a = g.uniform(0, TAU); d = np.array([math.cos(a) * .55, math.sin(a) * .5, -1.]); d /= np.linalg.norm(d); leaf(m, k if i % 3 else 'pearl', np.array([x, y, z0 + 13]), d, np.array([math.cos(a), math.sin(a), .4]), g.uniform(11, 16), 7.4)
        leaves(m)
def svbrooms_(m):
    "Brooms, mops and dusters on one long rail, by height. Two buckets and a dustpan under them, facing the same way."
    sv_board(m, WOOD, -56, 56, 0, 2.4, 122, 9); sv_board(m, WOOD, -57, 57, 0, 8, 124, 2.4); [m.tube(WOOD, [(-50 + i * 14.3, 2, 115), (-50 + i * 14.3, 9, 117)], .9, 5) for i in range(8)]
    for i, (kind, z0, z1, k) in enumerate((('besom', 6, 116, 'wicker'), ('broom', 10, 114, 'honey'), ('mop', 14, 112, 'linen'), ('broom', 20, 113, 'jet'), ('mop', 30, 114, 'starch'))): sv_broom(m, -50 + i * 14.3, 8, z0, z1, kind, k)
    for i, k in ((5, 'black'), (6, 'fleece'), (7, 'ember')): x = -50 + i * 14.3; t = Mesh(); sv_broom(t, x, 8, 78 + (7 - i) * 3, 0, 'duster', k); m.add(t, collide=False); m.tube('hide', [(x, 8, 109 + (7 - i) * 3), (x, 8.4, 117)], .3, 3)
    for x, r in ((26, 9.6), (47, 8.4)):
        m.lathe(PALE + 'v', [(r * .82, 0), (r, 18), (r * .9, 18), (r * .76, 4), (.01, 4)], 11, c=(x, 13, 0)); [ring(m, 'iron', r * q, .5, z, (x, 13), 11, 3) for z, q in ((4, .88), (14, .98))]; m.tube('iron', [(x - r, 13, 17), (x - r * .8, 16, 24), (x, 18, 27), (x + r * .8, 16, 24), (x + r, 13, 17)], .5, 4)
    m.box('starch', (26, 13, 17), (12, 9, 4), 1, R=rotx(12)); cloth(m, 'linen', [[(47 + u, 22 + q * .5, 19 - q * 9) for u in (-6, 0, 6)] for q in (0, .5, 1)]); m.box('copper', (36, 4, 60), (16, 2, 13), 0); m.tube('copper', [(36, 4, 66), (36, 4, 76)], .9, 5); m.box(WOOD, (50, 4, 63), (4, 3, 16), 0); m.box('jet', (50, 6.4, 60), (3.6, 3.4, 9), 0)
    m.col = [bx((-4, 9, 58), (52, 6, 58)), bx((37, 13, 13), (19, 9, 13))]


# ---------------------------------------------------------------- on the walls
PEGS = ('starch', 'black', 'honey', 'moss', 'ember', 'velvet', 'velvet', 'sea')
def svpegs_row_(m, L=336):
    "A rail with eight pegs and a shelf over it, 336 long. The pegs are at z=0."
    sv_blue(m, lambda t: beam(t, B, (-L / 2, 1.4, 0), (L / 2, 1.4, 0), 2.6, 13, .5, up=(0, 1, 0)), .8, 'dressed'); sv_board(m, WOOD, -L / 2 - 2, L / 2 + 2, 0, 14, 22); 
    for i in range(5): x = (i - 2) * L / 4.2; cut(m, WOOD, [(0, 0), (12, 0), (10, -4), (3, -11), (0, -13)], 2.4, (x, .5, 20), rotz(90))
    for i in range(8): x = (i - 3.5) * L / 8.2; m.lathe('gold', [(2.6, 0), (2.4, .8), (1, 1.2)], 8, c=(x, 2.8, 0), R=rotx(-90)); m.lathe(WOOD, [(1, 0), (.9, 6), (1.8, 7), (1.5, 8.4), (.01, 8.8)], 6, c=(x, 3, 0), R=rotx(-80), caps=False)
def svpegs_worn_(m, L=336):
    "Eight sashes and eight caps in six colours, each ironed, each exactly one hand apart from the next."
    for i, k in enumerate(PEGS):
        x = (i - 3.5) * L / 8.2; tr = {'starch': 'gold', 'black': 'starch', 'ember': 'hide', 'honey': 'starch', 'moss': 'honey', 'velvet': 'jet', 'sea': 'pearl'}[k]
        for s, l in ((-1, 46), (1, 40)):
            G = [[(x + s * (1.6 + q * 5.6) + (u - .5) * (4 + 5.6 * min(1, q * 2)), 6.4 - q * 2 + (.9 if u == .5 else 0) + (.5 if s > 0 else 0), 1.6 - q * l) for u in (0, .5, 1)] for q in (0, .2, .6, 1)]; sv_drape(m, k, G); e = np.array(G[-1]); d = np.array([0, .3, 0]); cloth(m, tr, [list(e + d + [0, 0, 5]), list(e + d + [0, 0, 3])]); m.tube(tr, [tuple(p) for p in e], .5, 4)
        if i % 2 == 0: m.lathe(k, [(7.4, 0), (7.6, 2.4), (8.8, 4), (8, 6.6), (4, 8.2), (.01, 8.6)], 11, c=(x, 7, 22)); m.lathe(tr, [(7.8, .4), (7.9, 2)], 11, c=(x, 7, 22), caps=False)
        else: m.lathe(k, [(6.4, 0), (6.8, 2.2), (8.2, 3.4), (7.2, 5.8), (3, 7), (.01, 7.2)], 11, c=(x, 11, 4), R=rotx(-64)); m.lathe(tr, [(6.7, .3), (6.9, 1.9)], 11, c=(x, 11, 4), R=rotx(-64), caps=False)
def sv_lamp(m, c, k=1., full=.5):
    "A brass lamp with its glass off or on, and as much oil in it as somebody remembered."
    x, y, z = c; m.lathe('gold', [(4.2 * k, 0), (4 * k, 1), (1.6 * k, 2), (1.4 * k, 4 * k)], 8, c=c, caps=False); m.lathe('bottle' if full > .5 else 'ice', [(1.6 * k, 4 * k), (3.8 * k, 5.6 * k), (3.8 * k, 8.4 * k), (1.8 * k, 10 * k)], 8, c=c, caps=False); m.lathe('gold', [(2 * k, 10 * k), (2.2 * k, 11 * k), (1.4 * k, 12 * k)], 7, c=c, caps=False); m.lathe('crystal', [(1.8 * k, 12 * k), (2.6 * k, 15 * k), (1.7 * k, 18 * k), (1.5 * k, 23 * k)], 7, c=c, caps=False)
def svshelf_(m, what, w=124, n=2):
    "Plain shelves on brackets, one over the other, 34 apart; the lowest at z=0."
    for i in range(n): sv_board(m, WOOD, -w / 2, w / 2, 0, 17, i * 34, 2.2); [cut(m, WOOD, [(0, 0), (14, 0), (12, -4), (4, -10), (0, -12)], 2.2, (s * (w / 2 - 9), .4, i * 34 - 2.2), rotz(90)) for s in (-1, 1)]; beam(m, WOOD, (-w / 2, 1, i * 34 + 2), (w / 2, 1, i * 34 + 2), 1.6, 4, .4)
    x0 = -w / 2; g = rng(len(what) * 5 + 1)
    if what == 'lamps':
        for i, f in enumerate((.9, .2, .9, .2, .9)): sv_lamp(m, (x0 + 10 + i * 13, 9, 0), 1., f)
        m.lathe('copper', [(5.4, 0), (6, 1), (6, 8), (2, 12), (1.6, 13), (.01, 13.4)], 11, c=(x0 + 80, 9, 0)); m.tube('copper', [(x0 + 85, 9, 4), (x0 + 90, 9, 9), (x0 + 95, 9, 13.6)], [1.4, .8, .5], 5); m.tube('copper', [(x0 + 75, 9, 9), (x0 + 71, 9, 7), (x0 + 74.4, 9, 2)], .5, 4)
        for i, x in enumerate((106,)): sv_candlebox(m, (x0 + x, 9, 0), 27)
        for i, x in enumerate((14, 44)): sv_candlebox(m, (x0 + x, 9, 34), 25)
        for i in range(4): sv_tin(m, ('copper', 'gold', 'bottle', 'gold')[i], (x0 + 66 + i * 9, 9, 34), 3.6, (5, 4, 6, 3.6)[i], 'starch' if i == 2 else None)
        m.box('honey', (x0 + 108, 9, 35.4), (15, 11, 2.8), 0); m.box('linen', (x0 + 108, 9, 38), (14, 10, 2.4), .8)
    if what == 'irons':
        for i in range(3): sviron(m, (x0 + 10 + i * 13, 9, 0), 0, 1 - i * .14)
        sv_tin(m, 'starch', (x0 + 52, 9, 0), 5, 8, 'gold'); sv_tin(m, 'starch', (x0 + 64, 9, 0), 4, 6, 'gold'); m.box('sea', (x0 + 76, 9, 2), (8, 8, 4), .8)
    if what == 'soaps':
        for i in range(5): m.box(('wax', 'honey', 'leaf')[i % 3], (x0 + 8 + i % 3 * 8 + i // 3 * 4, 8, 1.8 + i // 3 * 3.4), (7, 10, 3.2), .7)
        for i, x in enumerate((36, 47, 57)): m.lathe('bottle' if i % 2 else 'ice', [(3.4, 0), (4, 1), (4, 7), (1.8, 9.6), (1.8, 12), (.01, 12.4)], 9, c=(x0 + x, 8, 0))
        sv_pile(m, (x0 + 76, 9, 0), 20, 13, ('starch', B, 'starch', 'starch'), 2.6, 9, 0)
def sv_candlebox(m, c, w):
    x, y, z = c; [m.box(WOOD, (x, y + s * 5.4, z + 3), (w, 1, 6), 0) for s in (-1, 1)]; [m.box(WOOD, (x + s * w / 2, y, z + 3), (1, 11.8, 6), 0) for s in (-1, 1)]
    for i in range(4): m.tube('wax' if i % 3 else 'honey', [(x - w / 2 + 1.4, y - 3.6 + i * 2.3, z + 5.2 + i % 2), (x + w / 2 - 3 - i % 2, y - 3.6 + i * 2.3, z + 5.2 + i % 2)], 1.05, 4)
def svairer_rails_(m):
    "Three rails on two ropes under the vault, let down for the washing and never quite pulled up again. The rails are at z=0."
    for s in (-1, 1): m.tube('linen', [(s * 62, -16, 1), (s * 62, 0, 26), (s * 62, 16, 1)], .45, 3); m.tube('linen', [(s * 62, 0, 26), (s * 14, 0, 152)], .45, 3); m.box('iron', (s * 62, 0, 1), (1.6, 40, 5), .4)
    [beam(m, WOOD, (-74, y, 1), (74, y, 1), 2.6, 2.6, .5) for y in (-16, 0, 16)]; m.lathe('gold', [(3.4, -1), (3.4, 1)], 9, c=(0, 0, 154), R=rotx(90)); m.box('iron', (0, 0, 160), (3, 2, 12), .3)
def svairer_wash_(m):
    "What hangs there today: two sheets, two cloths, an apron, and stockings that nearly match."
    def hang(t, mat, x0, x1, y, l0, l1, seed): p = seed * 1.7; sv_drape(t, mat, [[(x, y + s * (1.7 + q * .6) + .9 * math.sin(x * .33 + p) * q, 2.7 - q * l + (.6 * math.sin(x * .21 + p) if q == 1 else 0)) for x in np.linspace(x0, x1, max(4, int((x1 - x0) / 7)))] for s, l, Q in ((-1, l0, (1, .5, .06)), (1, l1, (.06, .5, 1))) for q in Q])
    for q in (('starch', -58, -10, -16, 40, 44, 1), ('linen', 6, 52, -16, 38, 30, 2), ('starch', -54, -26, 0, 26, 30, 3), ('starch', 22, 56, 16, 40, 36, 4), ('plaid', -48, -20, 16, 26, 22, 5), ('black', -16, 10, 0, 34, 34, 7), ('black', -14, 8, 16, 24, 24, 8)): hang(m, *q)
    for i, (x, k) in enumerate(((28, 'char'), (34, 'char'), (41, 'ember'), (47, 'sea'))): m.tube(k, [(x, 1, 2), (x, 2, -14), (x, 3, -19), (x + 3, 5, -21)], [1.6, 1.5, 1.4, 1], 5)
def svcurtain_(m, dark=False, L=112):
    "Beside a bed: a rail on two posts, clear of what hangs on the wall, and a curtain that is drawn back by day."
    F = 20
    [(sv_up(m, WOOD, 0, y, 0, 190, 3.2), m.lathe('gold', [(1.6, 0), (2.6, 1.8), (.01, 4.4)], 6, c=(0, y, 190), caps=False)) for y in (F, L)]; m.tube('gold', [(0, F, 184), (0, L, 184)], .8, 5); us = np.linspace(0, 1, 27); tie = .42
    def row(q):
        t = 1 - q; w = .34 + .66 * (((t - tie) / (1 - tie)) ** 1.4 if t > tie else ((tie - t) / tie) ** .8 * .4); return [((3 + 2.4 * q) * math.sin(u * 40 + .5 * math.sin(q * 3)) * (.55 + .45 * w), F + 2 + (L - F - 6) * u * w, 183 - 169 * q + (1.4 * math.sin(u * 9) if q == 1 else 0)) for u in us]
    def f(t): sv_drape(t, 'velvet' if dark else B, [row(q) for q in (0, .16, .34, .5, .6, .74, 1)])
    sv_blue(m, f); m.box('gold' if dark else 'starch', (0, F + 17, 14 + 169 * tie), (8, 33, 3), 0)
def svshade_(m):
    "A stand between two beds with a lamp on it, and a dark shade on that. No brighter than it has to be."
    m.lathe(WOOD, [(9, 0), (9, 1.4), (3, 3), (2, 10), (3, 22), (2, 40)], 9, c=(0, 11, 0), caps=False); m.lathe(WOOD, [(10.4, 40), (11, 41), (11, 42.6), (.01, 42.6)], 14, c=(0, 11, 0)); m.lathe('gold', [(4, 0), (4, .8), (1.2, 2), (1, 9), (2.4, 10), (2.4, 13)], 9, c=(0, 11, 42.6)); m.lathe('velvet', [(9.6, 10), (9.7, 11), (5, 22), (4.6, 22), (9.2, 10)], 12, c=(0, 11, 42.6), caps=False); m.lathe('gold', [(9.9, 9.6), (9.9, 10.6)], 12, c=(0, 11, 42.6), caps=False); m.box('jet', (6, 17, 43.6), (6, 4.4, 1.6), .3)
def svshade_glow_(m): "What gets out under the shade."; spark(m, 'warm', (0, 11, 51), (0, 0, 1), 26); spark(m, 'warm', (0, 13, 58), (0, 1, 0), 30)
def svlantern_(m, lit=False):
    "The one lantern of the first winter, and apart from it what burns in it: a thing that burns has to be able to go out alone."
    import castle_props, dress; o = Mesh(); castle_props.lantern_(o, 200.); o.parts = {k: v for k, v in o.parts.items() if (k in dress.BURNS) == lit}; m.add(o, collide=False)
@prop('effect')
def svlantern_lit(m): svlantern_(m, True)
def svcloaks_(m):
    "Two dark cloaks with their hoods up, on two hooks. There is nobody in them. One looks twice."
    sv_board(m, WOOD, -30, 30, 0, 2.2, 3, 7); us = np.linspace(-1, 1, 11)
    for s in (-1, 1):
        x = s * 15; m.lathe('gold', [(1.6, 0), (1, 3), (1.8, 5), (.01, 5.6)], 6, c=(x, 2, 0), R=rotx(-80)); R_ = lambda rows, lift=0.: [[(x + u * w, 2.4 + lift + d * (1 - u * u) ** .5 + 1.3 * f * math.sin(u * 8 + s), z) for u in us] for z, w, d, f in rows]
        sv_drape(m, 'char', R_(((1, 1.6, 3, 0), (-4, 5.4, 6, 0), (-12, 5.8, 7, 0), (-16, 7.6, 6, .2), (-22, 12, 6.4, .5), (-49, 13, 6.6, 1), (-89, 15, 7, 1.3)))); sv_drape(m, 'velvet', R_(((-88, 15, 7, 1.3), (-91.4, 15.1, 7, 1.3)), .15)); m.lathe('jet', [(3.4, 0), (3.2, .5), (.01, .6)], 9, c=(x, 9.2, -8), R=rotx(-86))


# ---------------------------------------------------------------- what works by itself
def _swing(n, target, per, ax, amp, lift=0.):
    "One slow swing there and back, looping."
    k = np.linspace(0, 1, 9); s = np.sin(k * TAU); mk = lambda v: {'Num Keys': 9, 'Interpolation': 1, 'Keys': [{'Time': float(a * per), 'Value': float(b)} for a, b in zip(k, v)]}; F = -3.4028234663852886e+38; T = n.blocks[target][1]['Translation']
    data = n.add('NiTransformData', **{'Num Rotation Keys': 1, 'Rotation Type': 4, 'XYZ Rotations': [mk(s * amp if a == ax else s * 0) for a in range(3)], 'Translations': {'Num Keys': 9, 'Interpolation': 1, 'Keys': [{'Time': float(a * per), 'Value': dict(x=T['x'], y=T['y'], z=float(T['z'] + lift * math.sin(a * TAU * 2 + 1)))} for a in k]}, 'Scales': {'Num Keys': 0, 'Keys': []}})
    it = n.add('NiTransformInterpolator', Transform={'Translation': T, 'Rotation': dict(w=F, x=F, y=F, z=F), 'Scale': F}, Data=data)
    return n.add('NiTransformController', **{'Next Controller': -1, 'Flags': 72, 'Frequency': 1., 'Phase': 0., 'Start Time': 0., 'Stop Time': float(per), 'Target': target, 'Interpolator': it})
def sv_helpers():
    "What is at work, each by itself: (its mesh, where it hangs from, seconds for one swing, round which axis, how far, how much up and down)."
    a, b, c = Mesh('sv0'), Mesh('sv1'), Mesh('sv2'); sv_broom(a, 0, 0, -112, 0, 'broom', 'honey'); sv_broom(b, 0, 0, -31, 0, 'duster', 'black'); sv_broom(c, 0, 0, -31, 0, 'duster', 'ember'); c.add(b, (-52, 14, -18), collide=False); return [(a, (0, 0, 115), 9.4, 1, .12, 0.), (c, (38, 6, 148), 7.8, 1, .16, 1.6)]
def sv_moving(m, W_):
    "Makes m a thing whose parts each move by themselves, slowly. W_: (mesh, where it hangs from, seconds for one swing, round which axis, how far, how much up and down)."
    import nif
    for t, p, *_ in W_: m.add(t, p, collide=False)
    def out():
        n = nif.Nif(); root = n.add('BSFadeNode', Name={'Index': n.string(m.name)}, Flags=524302, Rotation=M.IDENT); extra = [n.add('BSXFlags', Name={'Index': n.string('BSX')}, **{'Integer Data': 1})]; kids = []
        P = {k: [np.concatenate([p[j] for p in L]) for j in range(4)] for k, L in m.parts.items()}; at = {k: 0 for k in P}  # the shade it was given standing together goes with each
        for t, p, per, ax, amp, lift in W_:
            for k, L in t.parts.items(): q = sum(len(x[0]) for x in L); i = at[k]; t.parts[k] = [(P[k][0][i:i + q] - np.array(p, float), *(P[k][j][i:i + q] for j in (1, 2, 3)))]; at[k] += q
            s = t.on_sheets(); h = n.add('NiNode', Name={'Index': n.string(t.name)}, Flags=14, Rotation=M.IDENT, Translation=M.vec(p)); f = [x for k in s.parts for x in M._shape(n, s, k)]; n.blocks[h][1].update({'Num Children': len(f), 'Children': f}); n.blocks[h][1]['Controller'] = _swing(n, h, per, ax, amp, lift); kids.append(h)
        n.blocks[root][1].update({'Num Extra Data List': 1, 'Extra Data List': extra, 'Collision Object': -1, 'Num Children': len(kids), 'Children': kids}); return n.write()
    m.to_nif = out
@prop('effect')
def svhelp(m):
    "A broom and two dusters getting on with it. Nobody is holding them."
    sv_moving(m, sv_helpers())
@prop('static', floor=None, hav='wood')
def svhelp_still(m):
    "The same three, for those who would rather they stood still: leaning on nothing, between two strokes."
    [m.add(t, p, collide=False) for t, p, *_ in sv_helpers()]
def sv_bells(): t = Mesh('sv0'); svbell_set_(t, 'gold'); u = Mesh('sv0'); u.add(t, (0, -7.4, -53), collide=False); return [(u, (0, 7.4, 53), 1.9, 0, .021, 0.)]
@prop('effect')
def svbell_tremble(m):
    "The six bells, each moving by less than a finger's breadth, as if a hand had just left them."
    sv_moving(m, sv_bells())
@prop('static', floor=None, hav='wood')
def svbell_tremble_still(m):
    "The six bells, quite still."
    svbell_set_(m, 'gold')


# ---------------------------------------------------------------- small loose things, never quite where they were
@prop(floor=0, hav='wood')
def svloose_stool(m):
    "A three-legged stool, low enough to reach the hem of something."
    m.lathe('oak', [(10, 17), (11, 18), (11, 20.4), (.01, 20.4)], 12); [beam(m, 'oak', (10 * math.cos(a), 10 * math.sin(a), 0), (6 * math.cos(a), 6 * math.sin(a), 18), 2.6, 2.6, .4, up=(0, 1, .1)) for a in (.6, 2.7, 4.8)]; m.col = [bx((0, 0, 10), (9, 9, 10))]
@prop(floor=0, hav='cloth')
def svloose_shoes(m):
    "One pair of black shoes, very small, toes together."
    for s in (-1, 1): sv_boot(m, 'jet', (s * 3, 0, 0), 3.4)
@prop(floor=0, hav='metal')
def svloose_candle(m):
    "A chamber candlestick with a ring to carry it by. It has burned down since this morning, and nobody has carried it."
    m.lathe('iron', [(6, 0), (7, 1), (6.6, 1.2), (2, .8), (1.9, 3)], 11); m.tube('iron', [(6.4, 0, .8), (9.4, -2, 2), (10.6, 0, 2.4), (9.4, 2, 2), (6.4, 0, .8)], .4, 4); candle_(m, (0, 0, 2.4), 1.6, 4.4, 3, lit=False)


OWN = [n for n in REG if n not in _B]
