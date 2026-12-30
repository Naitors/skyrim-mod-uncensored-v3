"""What the bathhouse is made of. The big pieces are drawn round the middle of the hot spring (PX, PY in annex_bath.py): x goes east, y goes north, as in
the plan. Everything else has its front to +y and its back at y=0, like the rest of the furniture."""
import math
import numpy as np
from shapely.geometry import Polygon
import meshlib as M, castle_props as CP, room_props as RP
from meshlib import Mesh, rotx, roty, rotz
from props import prop, R as REG
from house_props import rng, cloth, I3, ring
from castle_props import box, beam, cut, peg, boss, candle_, leaf, leaves, drift_, icicles_, lightline, heightfield
from wonders import bx, hit, cell
from place_props import spark, ball

_B = set(REG); TAU = 2 * math.pi
HX, HY = 175., 210.               # half the hot spring, as cut into the floor
WATER = -11.                      # the water stands a hand below the floor
DEEP, SHELF, SEAT = -100., -70., -36.   # its floor, the floor before the stone bench, the bench
STEPS = (-172., -26.)             # the steps, along the north side, from x to x; they go down over 210
PLX, PLY, PHX, PHY = -356., -295., 65., 75.  # the cold one: its middle, and half of it
PDEEP, PRUN = -72., 104.          # how deep, and how long its slope is (from the north)
FALL_X = 14.                      # where the water comes down the rock, counted along the wall


def dim(m, k, only=None):
    "Stone darker than its picture: k for the first, or a function of the corners."
    for mat in m.parts:
        if only and mat not in only: continue
        m.parts[mat] = [(P, N, U, C * (k(P) if callable(k) else k)) for P, N, U, C in m.parts[mat]]
    return m
def smooth(m, mat, G, turn=False, crease=.45, sc=None):
    "A grid of points as rock: its edges soft, but not everywhere."
    G = np.asarray(G, float); a = np.gradient(G, axis=0); b = np.gradient(G, axis=1); n = np.cross(b, a); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); i, j = (q.ravel() for q in np.meshgrid(range(G.shape[0] - 1), range(G.shape[1] - 1), indexing='ij'))
    T, N = [], []
    for t in (((0, 0), (0, 1), (1, 1)), ((0, 0), (1, 1), (1, 0))): T.append(np.stack([G[i + p, j + q] for p, q in t], 1)); N.append(np.stack([n[i + p, j + q] for p, q in t], 1))
    T, N = np.concatenate(T), np.concatenate(N)
    if turn: T, N = T[:, ::-1], -N[:, ::-1]
    f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(f, axis=1); k = l > .01; T, N, f = T[k], N[k], f[k] / l[k][:, None]; s = np.sign((N * f[:, None]).sum(2, keepdims=True)); N = N * np.where(s == 0, 1, s) * crease + f[:, None] * (1 - crease); e = np.linalg.norm(N, axis=2, keepdims=True); N = np.where(e < 1e-6, f[:, None], N / np.maximum(e, 1e-6)); m.tris(mat, T, N)
def bumps(x, y, s=0.): return math.sin(x * .031 + y * .017 + s) + .6 * math.sin(x * .071 - y * .053 + 2.1 * s + 1) + .35 * math.sin(x * .17 + y * .13 + s * 3 + 2)
def ledges(x, z, step, s=0.): q = (z / step + .22 * math.sin(x * .023 + s) + .10 * math.sin(x * .067 + 2 * s)) % 1.; return 1 - q if q > .16 else q / .16 * .84  # rock that breaks in layers
def wet(P): return np.clip(.66 + .15 * np.sin(P[..., 0] * .05 + P[..., 2] * .08) + np.clip(P[..., 2] / 900, 0, .14), .46, .88)  # dark, and darker where it is wet, but a headset shows black as a gray hole: one can see where the rock is
def boulder(m, c, r, seed, flat=.62, step=6.5, mat='rock'):
    c = np.array(c, float); q = seed * 1.7; f = lambda p: np.linalg.norm((p - c) / [1.12, .92, flat], axis=-1) - r - r * .13 * np.sin(p[..., 0] * 5 / r + q) * np.sin(p[..., 1] * 4.4 / r + q) - r * .09 * np.sin(p[..., 2] * 7 / r + 2 * q); e = r * 1.25 + 4; m.sdf(mat, f, c - [e * 1.12, e, e * flat + 3], c + [e * 1.12, e, e * flat + 3], step)


# ---------------------------------------------------------------- under the floor
@prop()
def floorbath(m):
    "Everything below the floor, of both pools: the basins he walks about in, and the water, which never moves and stops nobody."
    g = rng(5)
    def side(p0, p1, z0, z1, seed, out=9, top=2.5):  # a wall of rock from p0 to p1, its face to the left of the way from one to the other
        p0, p1 = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(p1 - p0); u = (p1 - p0) / L; n = np.array([-u[1], u[0]]); xs, zs = np.linspace(0, L, max(3, int(L / 22)) + 1), np.array([z1, z1 - .5, z1 - 5, z1 - 14, z1 - 26, *np.linspace(z1 - 48, z0, max(2, int((z1 - 48 - z0) / 26) + 1))]) if z1 - z0 > 60 else np.array([z1, z1 - .5, *np.linspace(z1 - 5, z0, 3)])
        G = [[(*(p0 + u * x + n * ((-3 if z == z1 else top) + (0 if z > z1 - 1 else out * (.55 + .3 * bumps(x, z, seed)) * min(1, (z1 - z) / 14)))), z) for x in xs] for z in zs]; smooth(m, 'rock', G)
    t0, t1 = STEPS
    for a, b, z0, s in (((-HX, HY), (-HX, -HY), DEEP, 1), ((-HX, -HY), (HX, -HY), DEEP, 2), ((HX, -HY), (HX, HY), DEEP, 3), ((HX, HY), (t1, HY), SEAT, 4)): side(a, b, z0, 0, s)
    X, Y, A, B = PLX, PLY, PHX, PHY
    for a, b, s in (((X - A, Y + B), (X - A, Y - B), 5), ((X - A, Y - B), (X + A, Y - B), 6), ((X + A, Y - B), (X + A, Y + B), 7)): side(a, b, PDEEP, 0, s, 5)
    # floors: broken slabs
    G = [[(x, y, DEEP + 1.5 * bumps(x, y, 2)) for x in np.linspace(-HX, HX, 9)] for y in np.linspace(-HY, 0, 7)]; smooth(m, 'rock', G); box(m, 'rock', ((t1 + HX) / 2, 47, (DEEP + SHELF) / 2 - 8), (HX - t1, 96, 4), .5, R=rotx(math.degrees(math.atan2(SHELF - DEEP, 92))))
    box(m, 'rock', ((t1 + HX) / 2, 150, SHELF - 5), (HX - t1 + 4, 124, 10), 1); box(m, 'rock', (80, 192, (SHELF + SEAT) / 2), (HX * 2 - 190, 38, SEAT - SHELF), 3)
    for i in range(7): y = HY - 30 * i; z = -7 - 14. * i; box(m, 'dressed', ((t0 + t1) / 2, y - 15, z - 7), (t1 - t0 + (0 if i else 2), 31.5, 14), 1.6 + (i % 2) * .5); m.quad('rock', [(t1, y - 30, DEEP), (t1, y, DEEP), (t1, y, z), (t1, y - 30, z)])
    n = 7
    for i in range(n): d = PRUN / n; y = Y + B - d * i; z = PDEEP / n * (i + .5); box(m, 'dressed', (X, y - d / 2, z - 6), (2 * A - 4, d + 1, 12), 1.2)
    box(m, 'rock', (X, Y - B + (2 * B - PRUN) / 2, PDEEP - 4), (2 * A, 2 * B - PRUN + 4, 8), .5)
    for x, y, z, r_, f in ((-6, 178, 8, 27, .8), (-2, 136, 0, 19, .7)): boulder(m, (x, y, z), r_, r_ % 7, f, r_ / 5.5); hit(m, x - r_ * .8, x + r_ * .8, y - r_ * .66, y + r_ * .66, -40, z + r_ * f * .8)  # two that stand out of the water, beside the steps
    box(m, 'dressed', ((t0 + t1) / 2, HY + 1.6, -5), (t1 - t0 + 3, 4, 9.6), .3); box(m, 'dressed', (X, Y + B + 1.6, -4), (2 * A, 4, 7.6), .3)  # the edge of the floor, over the first step
    dim(m, wet); dim(m, 1.9, ('dressed',))
    # and the water
    for x0, x1, y0, y1, nx, ny in ((-HX + 2, HX - 2, -HY + 2, HY - 2, 12, 14), (X - A + 2, X + A - 2, Y - B + 2, Y + B - 2, 5, 6)):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; xs, ys = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1)
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(ys, ys[1:]): m.quad('water', [(a, c, WATER), (b, c, WATER), (b, d, WATER), (a, d, WATER)], uv=[(p / 150, q / 150) for p, q in ((a, c), (b, c), (b, d), (a, d))], two=True)
        L = m.parts['water']; w = max(x1 - x0, y1 - y0) / 2
        for k in range(len(L) - nx * ny * 2, len(L)): P, N, U, C = L[k]; r = np.maximum(np.abs(P[..., 0] - cx) / ((x1 - x0) / 2), np.abs(P[..., 1] - cy) / ((y1 - y0) / 2)); L[k] = (P, N, U, C * (.34 + .30 * np.clip(r, 0, 1) ** 3))
    # what a foot finds: smooth slopes under the steps, a flat floor, a bench, and walls all round
    low = -124.; slab = lambda P: m.hull([(x, y, z) for x, y, t in P for z in (t, low)]); h = HX + 30; k = HY + 30
    hit(m, -h, h, -k, 4, low, DEEP); slab([(t0 - 2, HY + .5, 0), (t1, HY + .5, 0), (t1, HY - 210, -98), (t0 - 2, HY - 210, -98), (t0 - 2, HY - 215, DEEP), (t1, HY - 215, DEEP)]); hit(m, t1, h, 90, HY + 6, low, SHELF); slab([(t1, 91, SHELF), (h, 91, SHELF), (h, 0, DEEP), (t1, 0, DEEP)]); hit(m, -6, HX + 4, 173, HY + 6, low, SEAT)
    hit(m, -h, -HX, -k, k, low, -1); hit(m, HX, h, -k, k, low, -1); hit(m, -h, h, -k, -HY, low, -1); hit(m, t1, h, HY, k, low, -1); hit(m, -h, t1 + 1, HY + .5, k, low, -1)
    slab([(X - A, Y + B + .5, 0), (X + A, Y + B + .5, 0), (X + A, Y + B - PRUN, PDEEP), (X - A, Y + B - PRUN, PDEEP), (X + A, Y - B, PDEEP), (X - A, Y - B, PDEEP)])
    hit(m, X - A - 20, X - A, Y - B - 20, Y + B + 20, low, -1); hit(m, X + A, X + A + 20, Y - B - 20, Y + B + 20, low, -1); hit(m, X - A, X + A, Y - B - 20, Y - B, low, -1); hit(m, X - A, X + A, Y + B + .5, Y + B + 20, low, -1)
def floorice_(m, w, l, seed):
    "A pool frozen over, level with the floor and as hard. Nearly black, and one can see into it: pale frost, far down, that has grown into shapes."
    g = rng(seed); nx, ny = max(8, int(w / 15)), max(8, int(l / 15)); xs, ys = np.linspace(-w / 2 - 3, w / 2 + 3, nx + 1), np.linspace(-l / 2 - 3, l / 2 + 3, ny + 1); t = Mesh(); heightfield(t, 'snowbank', xs, ys, lambda x, y: -.12, sc=110); P, N, U, C = t.get('snowbank'); r = np.maximum(np.abs(P[..., 0]) / (w / 2), np.abs(P[..., 1]) / (l / 2)); q = np.array([[bumps(*p[:2] * 1.6, seed) for p in c] for c in P]); t.parts['snowbank'] = [(P, N, U, C * np.clip(.27 + .5 * np.clip(r, 0, 1) ** 5 + .13 * q, .16, .9))]; m.add(t, collide=False)
    def line(path, w0, w1, dark, z):  # one thread of frost
        T = []; k = len(path) - 1
        for i in range(k):
            a_, b_ = np.array(path[i]), np.array(path[i + 1]); d = b_ - a_; e = np.linalg.norm(d)
            if e < .5: continue
            s = np.array([-d[1], d[0]]) / e; u, v = (w0 + (w1 - w0) * j / k for j in (i, i + 1)); c = [(*(a_ - s * u), z), (*(b_ - s * v), z), (*(b_ + s * v), z), (*(a_ + s * u), z)]; T += [[c[0], c[1], c[2]], [c[0], c[2], c[3]]]
        if T: t = Mesh(); t.tris('snowbank', np.array(T)); dim(t, min(1., dark * 2.6)); m.add(t, collide=False)
    size = min(w, l) * .5
    for x, y, a0, s_, dark in ((-w * .05, -l * .10, .4, 1., .34), (w * .22, l * .20, 2.2, .7, .26), (-w * .24, l * .24, 4.4, .55, .24), (w * .20, -l * .32, 5.3, .5, .28)):  # frost flowers: long curved threads from one place, feathered, the outer ones lost in the dark
        for k in range(7):
            a = a0 + k * TAU / 7 * .74 + g.uniform(-.12, .12); L = size * s_ * g.uniform(.6, 1.05); bend = g.uniform(-.9, .9); p = [(x, y)]; n = 9
            for i in range(n): h = a + bend * (i / n) ** 1.3; p.append((p[-1][0] + math.cos(h) * L / n, p[-1][1] + math.sin(h) * L / n))
            p = [tuple(np.clip(q_, [-w * .47, -l * .47], [w * .47, l * .47])) for q_ in p]; line(p, 2.6 * s_, .5, dark, -.04)
            for i in range(2, n):
                for e in (-1, 1): h = a + bend * (i / n) ** 1.3 + e * .75; q_ = L * .20 * (1 - .7 * i / n) * g.uniform(.6, 1.2); c = p[i]; line([c, np.clip((c[0] + math.cos(h) * q_, c[1] + math.sin(h) * q_), [-w * .47, -l * .47], [w * .47, l * .47])], 1.3 * s_, .25, dark * .82, -.05)
    for _ in range(4 if w > 200 else 2):  # and cracks, in the top of it
        a = g.uniform(0, TAU); p = np.array([g.uniform(-w * .4, w * .4), g.uniform(-l * .4, l * .4)]); path = [tuple(p)]
        for _ in range(9): a += g.uniform(-.6, .6); p = np.clip(p + np.array([math.cos(a), math.sin(a)]) * g.uniform(12, 26) * (1 if w > 200 else .5), [-w / 2, -l / 2], [w / 2, l / 2]); path.append(tuple(p))
        line(path, .3, .9, .8, .06)
    hit(m, -w / 2 - 6, w / 2 + 6, -l / 2 - 6, l / 2 + 6, -18, 0)


# ---------------------------------------------------------------- the rock behind it, and what runs down it
def half_(z, side): return (258 if side < 0 else 252) - .17 * max(0, z) + 13 * math.sin(z * .029 + (0 if side < 0 else 2.1)) * min(1, max(0, z) / 40)  # how far it goes to either side
def deep_(x, z):
    "How far the rock behind the spring stands out from the wall. x along the wall, 0 the middle of the pool."
    lo, hi = 74., 0.; Z = (-6, 14, 44, 60, 128, 150, 226, 246, 300, 352); D = (79, 77, 72, 61, 57, 46, 41, 31, 19, 0); d = float(np.interp(z, Z, D)); d += 6 * bumps(x, z, 1) * min(1, max(0, (360 - z) / 90)) + 9 * ledges(x, z, 47, .7) - 4
    c = math.exp(-((x - FALL_X) / 34) ** 2); d -= c * (9 if z > 20 else 0); e = min(1., max(0., (half_(z, x) - abs(x)) / 92)); top = 1 if z < 200 else max(0., 1 - ((z - 200) / (120 + 32 * c + 16 * math.sin(x * .035))) ** 2) ** .5; d *= e ** .55 * top; return d if d > 9 else max(-4., d * 1.7 - 6.3)  # where it ends it goes into the wall at once
@prop()
def stones_bath(m):
    "Living rock behind the hot spring, 520 long, 350 high, broken in layers. It stands over the edge of the pool."
    Z = np.concatenate([[-5.4], np.arange(3, 356, 9.8)]); smooth(m, 'rock', [[(x, deep_(x, z), z) for u in np.linspace(-1, 1, 41) for x in [u * half_(z, u)]] for z in Z], turn=True)
    g = rng(11)
    for x, r, y, z in ((-226, 30, 40, 4), (-186, 22, 66, 0), (-126, 26, 74, -2), (96, 24, 76, -3), (150, 31, 62, 6), (205, 27, 48, 2), (236, 19, 30, 4), (-60, 17, 80, -4)): boulder(m, (x, y, max(z, r * .62 - 5)), r, x)
    P = m.parts; dim(m, wet); [m.parts.update({k: [(np.maximum(Q, [-1e9, -1e9, -5.4]), N, U, C) for Q, N, U, C in L]}) for k, L in P.items()]
    for x0, x1 in ((-240, -120), (-120, 0), (0, 120), (120, 236)): c = 60 if abs(x0 + x1) < 200 else 44; hit(m, x0, x1, 0, c + 14, -5, 46); hit(m, x0 * .9, x1 * .9, 0, c - 4, 46, 150); hit(m, x0 * .8, x1 * .8, 0, c - 20, 150, 240)
def way(x, z): return deep_(x, z) + 1.6 + 5 * max(0., 1 - abs((z - 150) / 100) ** 2) * .4
def stones_crag_(m, w, h, d, seed=1, step=9.):
    "A shoulder of the same rock against a wall, w long, h high, d deep, running out to both sides."
    top = lambda x: h * (.72 + .28 * math.cos(x * 5.2 / w + seed)) * max(0, 1 - abs(2 * x / w) ** 2.6) ** .5; side = lambda x: max(0, 1 - abs(2 * x / w) ** 2.4) ** .6
    def f(x, v): z = v * top(x); return max(-1., (d * (1 - .62 * v ** 1.4) + d * .14 * bumps(x * 1.5, z * 1.5, seed) + d * .17 * ledges(x, z, 34, seed)) * side(x) * (1 - v ** 2.6) ** .5 - .8)
    X, V = np.linspace(-w / 2, w / 2, int(w / step) + 1), np.linspace(0, 1, int(h / step)); smooth(m, 'rock', [[(x, f(x, 0), -5.4) for x in X]] + [[(x, f(x, v), 1 + v * top(x)) for x in X] for v in V], turn=True); dim(m, wet); hit(m, -w * .36, w * .36, 0, d * .8, -5, h * .45); hit(m, -w * .26, w * .26, 0, d * .5, h * .45, h * .75)
def stones_moss_(m, w=64, h=70, seed=1):
    "Moss hanging down over rock, its top at the origin."
    f = lambda x, z: max(-.6, (5.5 + 1.6 * bumps(x * 5, z * 4, seed)) * max(0, 1 - abs(2 * x / w) ** 2.6) ** .5 * max(0, 1 - max(0, -z / (h * (.62 + .30 * math.sin(x * 9 / w + seed) + .08 * math.sin(x * 1.1 + seed)))) ** 2.4) ** .5 * min(1, (4 - z) / 5) - .5); X, Z = np.linspace(-w / 2, w / 2, 17), np.linspace(-h, 4, 15); smooth(m, 'moss', [[(x, f(x, z), z) for x in X] for z in Z], turn=True)
def stones_boulder_(m, r, seed=1, flat=.62): boulder(m, (0, 0, r * flat - 4), r, seed, flat, max(4.5, r / 5.5)); m.parts = {k: [(np.maximum(Q, [-1e9, -1e9, -5.4]), N, U, C) for Q, N, U, C in L] for k, L in m.parts.items()}; dim(m, lambda P: .72 * wet(P)); hit(m, -r * .8, r * .8, -r * .66, r * .66, -5, r * flat * 1.6 - 4)
ZS = np.concatenate([np.linspace(262, 60, 24), np.linspace(52, -4, 8)])
RUNS = ((0, 21, 262, 0.), (-15, 12, 256, 1.7), (15, 14, 258, 3.1), (4, 9, 240, 4.4), (-27, 7, 205, 5.2), (28, 8, 188, .8), (-8, 11, 150, 2.4), (13, 8, 118, 5.9))  # how far aside, how wide, where it begins
_calm = {}
def calm(x, z):
    "Water doesn't follow every edge of the rock: it goes over what stands out."
    k = math.floor(x / 12); t = x / 12 - k
    for q in (k, k + 1):
        if q not in _calm: Z = np.arange(-60, 340, 6.); w_ = np.array([way(q * 12., max(0, v)) for v in Z]); far = np.array([w_[max(0, i - 4):i + 5].max() for i in range(len(Z))]); _calm[q] = Z, np.convolve(np.pad(far, 6, 'edge'), np.ones(13) / 13, 'valid')
    return float(np.interp(z, *_calm[k]) * (1 - t) + np.interp(z, *_calm[k + 1]) * t)
def fall__(m, still=False):
    for j, (dx, w, top, ph) in enumerate(RUNS):
        f = lambda e, z: (lambda t: (lambda x: (x + e, calm(x, z) + .8 + j * .25, z))(FALL_X + dx * (1 + .5 * t) + 2.6 * t ** .7 * math.sin(z * .013 + ph) + .5 * math.sin(z * .05 + 2 * ph)))((262 - z) / 266); Z = np.array([z for z in ZS if z <= top]); wd = lambda z: w / 2 * (.7 + .5 * (262 - z) / 266 + .12 * math.sin(z * .035 + ph))
        for z, y in zip(Z, Z[1:]):
            for a, b in ((-1, 0), (0, 1)): m.quad('fall', [f(b * wd(y), y), f(a * wd(y), y), f(a * wd(z), z), f(b * wd(z), z)], uv=((b * w / 150 + j * .19, -y / 150), (a * w / 150 + j * .19, -y / 150), (a * w / 150 + j * .19, -z / 150), (b * w / 150 + j * .19, -z / 150)))
    y0 = way(FALL_X, 0)
    for i, a in enumerate(np.linspace(-1.25, 1.25, 7)):  # where it lands it spreads, low
        c, s = math.sin(a), math.cos(a); p = lambda r, z, q: (FALL_X + (c * r + s * q) * 1.0, y0 - 6 + (s * r - c * q), z); m.quad('fall', [p(10, 3, 5), p(10, 3, -5), p(30, -4.8, -10), p(30, -4.8, 10)], uv=((i * .13, .12), (i * .13 + .08, .12), (i * .13 + .08, .0), (i * .13, .0)), two=True)
@prop('effect', flow={'fall': ('v', -1, 3.2)})
def fallwater_bath(m): "The hot spring, coming out of the wall and down the rock. Quiet: it runs, it doesn't drop."; fall__(m)
def icicles_bath_(m, w=200, l=62, seed=1):
    "Icicles along an edge, w long, hanging from z=0."
    g = rng(seed); n = round(w / 13)
    for i in range(n): x = -w / 2 + w * (i + g.uniform(.1, .9)) / n; L = l * g.uniform(.25, 1) * (1.15 if i % 5 == 2 else .8); r = L * .05 + .9; m.lathe('ice', [(.01, -L), (r * .42, -L * .5), (r, 0), (r + 1.5, 2)], 5, c=(x, g.uniform(-2, 2), 0))
@prop()
def fallice_bath(m):
    "The same water as the winter found it: a curtain."
    g = rng(31)
    fold = lambda x: abs(math.sin(x * .21 + .6 * math.sin(x * .07))) ** .6 + .45 * abs(math.sin(x * .47 + 1)) ** .7; half = lambda z: 34 + 20 * (262 - z) / 266 + 4 * math.sin(z * .05)
    G = [[(FALL_X + u * half(z), way(FALL_X + u * half(z), z) - 1.5 + max(0, 1 - abs(u) ** 4) * (4 + (7.5 + 2.5 * math.sin(z * .06 + u * 5)) * fold(u * 46 + 6 * math.sin(z * .018))), z) for u in np.linspace(-1, 1, 39)] for z in np.linspace(-5.2, 264, 22)]; smooth(m, 'snowbank', G, turn=True, crease=.7)
    for k in range(13):  # and heavier ropes of it in front
        x = FALL_X - 30 + 60 * (k + g.uniform(.1, .9)) / 13; z1 = g.uniform(150, 262); z0 = g.uniform(20, 120) if k % 4 else -5; r0 = g.uniform(3.5, 7.5); rows = [(x + (x - FALL_X) * .5 * (z1 - z) / 266, way(x, z) + 8 + 1.5 * (z1 - z) / 100, z, max(.35, r0 * ((.6 + .6 * (z1 - z) / z1) if z0 < 0 else ((z - z0) / (z1 - z0)) ** .6) * (1 + .16 * math.sin(z * .05 + 2 * k)))) for z in np.linspace(z1, z0, 11)]; m.tube('ice' if k % 5 == 0 else 'snowbank', [q[:3] for q in rows], [q[3] for q in rows], 6)
    for x, z, w, n, l in ((-120, 150, 90, 9, 44), (100, 148, 100, 10, 52), (-150, 60, 80, 7, 26), (150, 58, 90, 8, 28), (30, 246, 120, 11, 50), (-60, 246, 70, 6, 40)): icicles_(m, w, l, n, (x, deep_(x, z) + 3, z - 2), int(x + 200))
    for x, r in ((FALL_X - 22, 15), (FALL_X + 4, 20), (FALL_X + 30, 14)): boulder(m, (x, way(x, 4) + 2, r * .5 - 4), r, x, .6, 5, 'snowbank')
    dim(m, lambda P: np.clip(.62 + P[..., 2] / 600, .6, 1.))
    m.parts = {k: [(np.maximum(Q, [-1e9, -1e9, -5.4]), N, U, C) for Q, N, U, C in L] for k, L in m.parts.items()}


# ---------------------------------------------------------------- the kerb, and stone and tile round it
def bathkerb_(m, l, seed=1):
    "A low broad kerb, l long, 28 deep and 34 high. The water is on the side of y=0."
    g = rng(seed); n = max(2, round(l / 54)); X = np.linspace(-l / 2, l / 2, n + 1) + np.concatenate([[0], g.uniform(-7, 7, n - 1), [0]]); t = Mesh()
    for a, b in zip(X, X[1:]): box(t, 'dressed', ((a + b) / 2, 12.6, 12.5), (b - a - .7, 27.8 + g.uniform(-.6, .6), 29.6), 1.8)
    dim(t, .34); X = np.linspace(-l / 2, l / 2, max(2, round(l / 78)) + 1); u = Mesh()
    for a, b in zip(X, X[1:]): box(u, 'dressed', ((a + b) / 2, 13, 30.5), (b - a - .5, 31.6, 7), 2.2)
    dim(u, .52); m.add(t, collide=False); m.add(u, collide=False); hit(m, -l / 2, l / 2, -.5, 28.5, 0, 34)
def bathpier_(m, h=52, s=32):
    "The end of a kerb: a square post with a cap, for a lamp to stand on."
    t = Mesh(); box(t, 'dressed', (0, 0, 5), (s, s, 10), 1.6); box(t, 'dressed', (0, 0, h / 2), (s - 5, s - 5, h - 4), 1.4); dim(t, .34); m.add(t, collide=False); u = Mesh(); box(u, 'dressed', (0, 0, h - 3.5), (s + 1, s + 1, 7), 2.4); dim(u, .52); m.add(u, collide=False); hit(m, -s / 2, s / 2, -s / 2, s / 2, 0, h)
def tiles(m, at, nu, nv, pick, s=.92):
    "Small glazed tiles in rows: at(i, j) is a corner."
    Q = {}
    for i in range(nu):
        for j in range(nv):
            a, b, c, d = (np.array(at(*q), float) for q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))); o = (a + b + c + d) / 4; q = [o + (p - o) * s for p in (a, b, c, d)]; Q.setdefault(pick(i, j), []).extend([[q[0], q[1], q[2]], [q[0], q[2], q[3]]])
    for k, T in Q.items(): m.tris(k, np.array(T))
def band(i, j): return 'jet' if (i * 7 + j * 5) % 23 == 0 else 'bone' if (i + j) % 4 == 0 or (i - j) % 4 == 0 else 'bottle'  # here and there one is gone
def bathtiles_(m, l, z=9., h=16.):
    "A band of tiles on the outside of the kerb, between two brass lines."
    n = max(4, round(l / 5.6)); y = 27.6; tiles(m, lambda i, j: (l / 2 - i * l / n, y, z + j * h / 3), n, 3, band); [box(m, 'gold', (0, y, q), (l, .9, 1.1), .2) for q in (z - 1, z + h + 1)]
def floorrim_(m, w, l, gap=0., d=30.):
    "A border of tiles let into the floor round a pool w by l. gap: how much of the north side, from its west end, stays open."
    x0, x1, y0, y1 = -w / 2, w / 2, -l / 2, l / 2; e = d + 1.; z = .5
    def strip(a, b, n):  # from a to b, d wide to the right of the way
        a, b, n = np.array(a, float), np.array(b, float), np.array(n, float); L = np.linalg.norm(b - a); k = max(3, round(L / 7.5)); u = (b - a) / k; tiles(m, lambda i, j: (*(a + u * i + n * j * d / 4), z), k, 4, lambda i, j: 'jet' if j in (0, 3) else band(i, j), .9)
    strip((x0, y1 + d), (x0, y0 - d), (-1, 0)); strip((x0, y0), (x1, y0), (0, -1)); strip((x1, y0 - d), (x1, y1 + d), (1, 0)); strip((x1, y1), (x0 + gap, y1), (0, 1))
@prop(floor=0)
def bathrail(m):
    "A brass rail to hold on to, along the last of the floor and down over the first two steps. y=0 is the edge; the water is at -y."
    for y, z0 in ((22, 0), (-34, -5)): m.lathe('gold', [(4.4, 0), (3, 2), (1.7, 3.4), (1.7, 40 if y > 0 else 34)], 10, c=(0, y, z0), caps=False)
    m.tube('gold', [(0, 34, 58), (0, 34, 66), (0, 28, 71), (0, 20, 72), (0, -8, 64), (0, -40, 55), (0, -46, 50), (0, -46, 43)], 2.1, 9); [m.lathe('gold', [(1.7, 0), (2.6, 1), (2.6, 4), (1.7, 5)], 10, c=(0, y, z), caps=False) for y, z in ((22, 36), (-34, 28))]; [m.tube('gold', [(0, y, z), (0, y, q)], 1.7, 8) for y, z, q in ((22, 38, 71), (-34, 28, 57))]; [ball(m, 'gold', c, 3.1, 9) for c in ((0, 34, 56.5), (0, -46, 41.5))]
    m.hull([(x, y, z) for x in (-2.5, 2.5) for y, z in ((34, 72), (34, 58), (-46, 56), (-46, 42), (20, 74))]); hit(m, -3, 3, 19, 25, 0, 60)


# ---------------------------------------------------------------- lamps
@prop(floor=0)
def bathlamp(m):
    "A brass lantern to stand on a post, 40 high: a pierced foot, four panes of nothing, a dome with a ring."
    box(m, 'gold', (0, 0, 1.6), (17, 17, 3.2), 1); [m.tube('gold', [(a * 6.6, b * 6.6, 3), (a * 6.6, b * 6.6, 24)], .8, 6) for a in (-1, 1) for b in (-1, 1)]; box(m, 'gold', (0, 0, 24.6), (16.4, 16.4, 2), .7); m.lathe('gold', [(8.4, 25.5), (7.6, 28), (5.2, 32), (2.6, 34.4), (1.2, 35), (1.2, 36.5)], 12, caps=False); ring_ = [(0, 2.6 * math.cos(a), 39 + 2.6 * math.sin(a)) for a in np.linspace(0, TAU, 11)[:-1]]; m.tube('gold', ring_, .5, 4, closed=True)
    [m.tube('gold', [(6.6 * a, 6.6 * b, 14), (6.6 * c, 6.6 * d, 14)], .35, 4) for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]; candle_(m, (0, 0, 3), 3.6, 9, 1); hit(m, -8, 8, -8, 8, 0, 34)
def bathhang_(m, drop=150., r=17.):
    "The same lamp grown up, on a chain: a brass bowl with a ring of small flames, hanging from z=0."
    CP.chain(m, (0, 0, 0), (0, 0, -drop + 34), .8); z = -drop; [m.tube('gold', [(0, 0, z + 34), (math.cos(a) * r, math.sin(a) * r, z + 9)], .5, 4) for a in np.arange(3) * TAU / 3]; m.lathe('gold', [(.01, z - 6), (3, z - 5), (2, z - 2), (r * .7, z), (r, z + 6), (r + 1.4, z + 9), (r - .6, z + 9), (r * .8, z + 4), (.01, z + 3)], 18); [candle_(m, (math.cos(a) * r * .55, math.sin(a) * r * .55, z + 3.4), 2.4, 6 + i % 3 * 1.5, i) for i, a in enumerate(np.arange(5) * TAU / 5)]
def bathcandles_(m, n=5, seed=1, d=30.):
    "Candles somebody has stood on a rock, in their own wax."
    g = rng(seed); [(m.lathe('wax', [(4.6, -2), (4.2, .5), (2.8, 1.2)], 7, c=(x, y, 0), caps=False), candle_(m, (x, y, 0), g.uniform(1.9, 2.9), g.uniform(5, 14), i)) for i, (x, y) in enumerate((d * (i / max(1, n - 1) - .5) + g.uniform(-2, 2), g.uniform(-4, 4)) for i in range(n))]


# ---------------------------------------------------------------- linen, wood and copper
def towel(m, c, w, d, t, mat='linen', edge='jet', a=0., dull=1.):
    "One towel, folded in three, its fold to the front."
    u = Mesh(); u.box(mat, (0, 0, t / 2), (w, d, t), min(t * .46, 2.2)); [u.box(mat, (0, d / 2 - .15, t * q), (w - 1.4, .5, t * .05), 0) for q in ()]; T = Mesh(); T.box(edge, (0, 0, t / 2), (w * .10, d + .24, t + .24), min(t * .46, 2.2)) if edge else None; u.add(T, (w * .3, 0, 0), collide=False) if edge else None; dim(u, dull); m.add(u, c, R=rotz(a), collide=False)
def bathtowels_(m, n=5, w=34, d=22, seed=1):
    "A pile of folded towels."
    g = rng(seed); z = 0.
    for i in range(n): t = g.uniform(3.8, 5.2); towel(m, (g.uniform(-.8, .8), g.uniform(-.6, .6), z), w - i * .3, d - i * .2, t, 'starch' if i % 3 == 1 else 'linen', 'jet' if i % 2 == 0 else None, g.uniform(-3, 3)); z += t - .15
    hit(m, -w / 2, w / 2, -d / 2, d / 2, 0, z)
def rolls_(m, n, x0, y, z, r=5.2, l=24.):
    for i in range(n): m.lathe(('linen', 'starch', 'linen', 'velvet')[i % 4], [(.01, 0), (r * .55, .3), (r * .9, .2), (r, 1.4), (r, l - 1.4), (r * .9, l), (.01, l)], 11, c=(x0 + (2 * r + .3) * i, y, z + r), R=rotx(90))
@prop()
def bathtowel(m):
    "One of them, by itself, on the kerb: for him."
    towel(m, (0, 0, 0), 36, 23, 5.2, 'starch', 'jet', 4); towel(m, (-1, .4, 5.1), 34, 22, 4.6, 'linen', None, -3); towel(m, (.5, -.3, 9.6), 34, 22, 4.8, 'starch', None, 5); towel(m, (-.6, .2, 14.3), 32, 21, 4.4, 'linen', 'jet', -2); m.box('honey', (9, 1, 20), (9, 6, 3.4), 1.4, R=rotz(24)); hit(m, -19, 19, -12.5, 12.5, 0, 21)
def slats_(m, w, d, z, n, mat='ebony', t=3.4): [beam(m, mat, (-w / 2, -d / 2 + (i + .5) * d / n, z - t / 2), (w / 2, -d / 2 + (i + .5) * d / n, z - t / 2), d / n - 1.3, t, .8) for i in range(n)]
def bathbench_(m, w=150, d=36, h=40, mat='ebony', under=()):
    "A bench that may get wet: slats of dark wood on three solid feet, pegged with brass. Its back at y=0. under: what has been pushed under it, and where."
    for k, x in under:
        q = CP.bucket() if k == 'bucket' else Mesh(); k == 'basket' and RP.basket_(q, 4, 'cloth'); m.add(q, (x, d / 2, 0), rot=x * 7, scale=.95 if k == 'basket' else .9, collide=False)
    t = Mesh(); slats_(t, w, d, h, 5, mat); k = 2 if w < 120 else 3
    for x in np.linspace(-w / 2 + 14, w / 2 - 14, k): beam(t, mat, (x, -d / 2 + 2, h - 6), (x, d / 2 - 2, h - 6), 6, 5, .9); [beam(t, mat, (x, s * (d / 2 - 6), 0), (x, s * (d / 2 - 6), h - 8), 6, 6, 1, up=(0, 1, 0)) for s in (-1, 1)]; [boss(t, 'gold', (x, -d / 2 + (i + .5) * d / 5, h - .1), 1.1, 'z') for i in range(5)]
    beam(t, mat, (-w / 2 + 14, 0, 11), (w / 2 - 14, 0, 11), 5, 4, .8); m.add(t, (0, d / 2, 0), collide=False); hit(m, -w / 2, w / 2, 0, d, h - 7, h); [hit(m, x - 3, x + 3, 2, d - 2, 0, h - 7) for x in (-w / 2 + 14, w / 2 - 14)]
@prop(floor=0)
def bathscreen(m):
    "A screen in three leaves, dark wood and linen, with towels thrown over the top. 150 wide, 158 high; it stands zigzag."
    for i, (x, a) in enumerate(((-50, 14), (0, -14), (50, 14))):
        t = Mesh(); w, h = 50, 156
        for s in (-1, 1): beam(t, 'ebony', (s * (w / 2 - 2), 0, 0), (s * (w / 2 - 2), 0, h), 4, 3.4, .8, up=(0, 1, 0)); ball(t, 'gold', (s * (w / 2 - 2), 0, h + 2), 2.4, 8)
        for z in (9, 78, h - 4): beam(t, 'ebony', (-w / 2 + 3, 0, z), (w / 2 - 3, 0, z), 3, 5, .7)
        for z0, z1, mat in ((11.5, 75.5, 'linen'), (80.5, h - 6.5, 'linen')): t.box(mat, (0, 0, (z0 + z1) / 2), (w - 8, .8, z1 - z0), 0)
        for z in (30, 58, 98, 134): t.box('jet', (0, 0, z), (w - 8, 1.1, 1.6), 0)
        [t.tube('ebony', [(q, .9 * s, 11), (q, .9 * s, h - 6)], .7, 5) for q in (-8, 8) for s in (-1, 1)]; m.add(t, (x, 0, 0), R=rotz(a), collide=False)
    for x, a, w, l0, l1, mat in ((-54, 14, 30, 58, 40, 'starch'), (46, 14, 26, 44, 62, 'linen')):
        g = rng(int(x + 99)); t = Mesh(); q = [(3.1 + .05 * v, 158 - v) for v in np.linspace(l0, 2, 7)] + [(1.6, 159.6), (-1.6, 159.6)] + [(-3.1 - .05 * v, 158 - v) for v in np.linspace(2, l1, 7)]; cloth(t, mat, [[(-w / 2 + w * u, y + .7 * math.sin(u * 9 + z * .06), z) for u in np.linspace(0, 1, 7)] for y, z in q]); m.add(t, (x, 0, 0), R=rotz(a), collide=False)
    hit(m, -75, 75, -8, 8, 0, 156); dim(m, 1.5)
def bathhooks_(m, w=120, n=5, seed=1, full=True):
    "A rail with brass hooks, and towels on them. The hooks are at z=0."
    g = rng(seed); beam(m, 'ebony', (-w / 2, 1.6, 0), (w / 2, 1.6, 0), 3.2, 9, .8, up=(0, 0, 1)) if False else box(m, 'ebony', (0, 1.6, 0), (w, 3.2, 9), .8)
    for i in range(n):
        x = -w / 2 + w * (i + .5) / n; boss(m, 'gold', (x, 3.2, 1), 2.6); m.tube('gold', [(x, 3, 1), (x, 7, -2), (x, 9, -1), (x, 9.6, 2)], .8, 5)
        if not full or i % 5 == 3: continue
        mat = ('linen', 'starch', 'linen', 'velvet', 'starch')[(i + seed) % 5]; l = g.uniform(52, 74); b = g.uniform(8, 11); k = np.linspace(0, 1, 9); cloth(m, mat, [[(x + (u - .5) * 2 * b * (.22 + .78 * v ** .5), 5.4 + (1.6 + 2.2 * v) * math.cos(u * 13 + i) * (.4 + v) + 2 * (1 - v), 2 - l * v - 5 * abs(u - .5) * v) for u in k] for v in (0, .06, .2, .45, .75, 1)])
def shelfful(m, x0, x1, y, z, seed):
    "What lies on one shelf of the linen press: towels folded, towels rolled, jars."
    g = rng(seed); x = x0
    while x < x1 - 22:
        k = g.integers(3)
        if k < 2: n = int(g.integers(3, 6)); q = Mesh(); bathtowels_(q, n, 26, 23, seed * 7 + int(x)); m.add(q, (x + 13.6, y - 13, z), collide=False); x += 28.5
        else: rolls_(m, 2, x + 5.4, y - 1, z, 5.2); rolls_(m, 1, x + 10.8, y - 1, z + 9.2, 5.2); x += 23
@prop(floor=0, hav='wood')
def bathpress(m):
    "The linen press: open shelves of dark wood, 128 wide, 176 high, 34 deep, full of towels."
    RP.made(m, 4, lambda t: CP.case(t, 128, 176, 34, 7, 4, stuff=False)); zs = np.linspace(8, 170, 5); [shelfful(m, -57, 58, 32, z + .15, 40 + i) for i, z in enumerate(zs[:-1])]; hit(m, -64, 64, 0, 34, 0, 182)
def bottle_(m, c, r, h, mat, top='wicker'): m.lathe(mat, [(.01, 0), (r * .9, .1), (r, h * .12), (r, h * .55), (r * .5, h * .74), (r * .34, h * .8), (r * .34, h * .96)], 10, c=c, caps=False); m.lathe(top, [(r * .4, 0), (r * .46, h * .1), (.01, h * .12)], 8, c=(c[0], c[1], c[2] + h * .94), caps=False)
def bathtray_(m, seed=1):
    "A tray with what one takes to a bath: soap in a dish, a brush, a sponge, oil in jars. 44 by 24."
    g = rng(seed); box(m, 'ebony', (0, 0, 1), (44, 24, 1.6), .5); [box(m, 'ebony', c, s, .5) for c, s in (((0, 11.4, 2.2), (44, 1.4, 3)), ((0, -11.4, 2.2), (44, 1.4, 3)), ((21.4, 0, 2.2), (1.4, 24, 3)), ((-21.4, 0, 2.2), (1.4, 24, 3)))]
    m.lathe('starch', [(5, 1.8), (6.6, 3.2), (6.2, 3.4), (.01, 2.6)], 14, c=(-13, 4, 0)); m.box('honey', (-13, 4, 4.4), (7.4, 4.8, 3), 1.3, R=rotz(g.uniform(-30, 30))); bottle_(m, (1, 6, 1.8), 3.4, 15, 'bottle'); bottle_(m, (8, 7, 1.8), 2.8, 12, 'amber'); m.lathe('starch', [(3.6, 1.8), (4.2, 5), (3.8, 9), (3, 9.8), (.01, 10.4)], 12, c=(15, 6, 0))
    t = Mesh(); t.box('ebony', (0, 0, 3.6), (11, 5, 2), .9); t.tube('ebony', [(5, 0, 3.6), (12, 0, 4), (17, 0, 4)], [1.2, .9, 1.1], 6); t.box('bone', (0, 0, 1.6), (10, 4.2, 2.4), .3); m.add(t, (2, -5, 1.8), R=rotz(g.uniform(-14, 14)), collide=False); ball(m, 'fhoney' if 'fhoney' in M.MATS else 'honey', (-14, -5.5, 4.8), 3.6, 9)
@prop(floor=0, hav='wood')
def bathtrays(m): "One by itself."; bathtray_(m, 2)
@prop(floor=0)
def bathcistern(m):
    "Clean water: a copper cistern with a brass tap on a stand of dark wood, over a stone bowl; a dipper, two cups. 92 wide, its back at y=0."
    t = Mesh(); [beam(t, 'ebony', (x, y, 0), (x, y, 66), 6, 6, 1, up=(0, 1, 0)) for x in (-33, 33) for y in (6, 40)]; [beam(t, 'ebony', (x, 6, z), (x, 40, z), 5, 5, .8) for x in (-33, 33) for z in (16, 58)]; [beam(t, 'ebony', (-33, y, z), (33, y, z), 5, 5, .8) for y in (6, 40) for z in (16, 58)]; t.add((lambda q: (slats_(q, 78, 44, 68.6, 4), q)[1])(Mesh()), (0, 23, 0), collide=False); t.add((lambda q: (slats_(q, 64, 34, 21, 4), q)[1])(Mesh()), (0, 23, 0), collide=False); m.add(t, collide=False)
    m.lathe('copper', [(20, 0), (22, 1), (22.5, 4), (23.5, 40), (22.5, 46), (19, 52), (11, 57), (4, 59), (.01, 59.5)], 26, c=(0, 23, 68.8), caps=False); [m.lathe('gold', [(23.2 + e, 0), (24.4 + e, 1), (24.4 + e, 3), (23.2 + e, 4)], 26, c=(0, 23, 68.8 + z), caps=False) for z, e in ((2.4, -.6), (39, .3))]; m.lathe('gold', [(1.6, 0), (1.4, 3), (4, 5), (4.6, 8), (3, 11), (.01, 12)], 12, c=(0, 23, 128)); [boss(m, 'gold', (math.cos(a) * 23.4, 23 + math.sin(a) * 23.4, 89), 1.4, 'z') for a in ()]
    m.tube('gold', [(0, 44, 77), (0, 53, 77), (0, 56, 75), (0, 56.4, 71)], [2, 1.7, 1.7, 1.9], 9); m.tube('gold', [(-5, 50, 82), (5, 50, 82)], 1, 6); m.tube('gold', [(0, 50, 77), (0, 50, 82)], 1, 6); m.lathe('gold', [(3.6, 0), (3.6, 1.2), (.01, 1.4)], 12, c=(0, 45.4, 77), R=rotx(-90), caps=False)
    for x, r in ((30, 0), (-29, 1)): m.lathe('copper', [(2.8, 0), (3.2, .5), (3.9, 7.5), (3.5, 7.5), (2.8, 1), (.01, .8)], 12, c=(x, 36, 68.8)); m.tube('copper', [(x + 3.8, 36, 74.8), (x + 6, 36, 74.4), (x + 6, 36, 71), (x + 3.4, 36, 70.4)], .5, 5)
    u = Mesh(); bathtowels_(u, 3, 27, 22, 9); m.add(u, (-16, 24, 21), collide=False); u = Mesh(); rolls_(u, 3, 6, 34, 21); m.add(u, collide=False)
    b = Mesh(); b.lathe('dressed', [(13, 0), (15, 3), (11, 8), (12, 20), (19, 29), (22, 35), (20.4, 36), (17, 31), (.01, 26)], 20); b.lathe('water', [(.01, 32), (18, 32)], 18, caps=False) if False else b.lathe('jet', [(18.2, 32), (.01, 32.1)], 18, caps=False); dim(b, .7, ('dressed',)); m.add(b, (0, 62, 0), collide=False); hit(m, -39, 39, 0, 46, 0, 128); hit(m, -20, 20, 44, 82, 0, 35)
@prop(floor=0)
def bathmirror(m):
    "A round mirror in brass, 62 across, on the wall; its middle at z=0. It has gone blind: dark in the middle, clouded round the edge."
    m.lathe('steel', [(27, 0), (22, .05), (16, .06), (9, .08), (.01, .1)], 30, c=(0, 2.4, 0), R=rotx(-90), caps=False); dim(m, lambda P: np.clip(.10 + .5 * (np.hypot(P[..., 0], P[..., 2]) / 27) ** 5 + .10 * np.sin(P[..., 0] * .4) * np.sin(P[..., 2] * .33 + 1), .05, .7)); m.lathe('gold', [(31.5, 0), (31.5, 2), (29.6, 4), (27.4, 3.6), (26.6, 2)], 34, R=rotx(-90), caps=False); [boss(m, 'gold', (math.cos(a) * 29.6, 3.4, math.sin(a) * 29.6), 1.6) for a in np.arange(12) * TAU / 12]
def bathpalm_(m, n=13, h=120., seed=1, pot=True):
    "Something large and green that likes the steam: long leaves over a copper pot."
    g = rng(seed); z = 0.
    if pot: m.lathe('copper', [(17, 0), (20, 2), (23, 16), (24, 28), (26, 31), (25, 33), (21.5, 31), (.01, 29)], 22, caps=False); m.lathe('moss', [(21.4, 29.5), (10, 31.5), (.01, 32)], 14, caps=False); [m.lathe('gold', [(24.3, 0), (25.2, 1), (24.6, 2.2)], 22, c=(0, 0, 25), caps=False)]; z = 30.; hit(m, -18, 18, -18, 18, 0, 32)
    for i in range(n):
        a = i * 2.4 + g.uniform(-.3, .3); l = h * g.uniform(.62, 1.); up = g.uniform(.72, 1.25); w = l * g.uniform(.11, .15); k = 7; P = []
        for q in np.linspace(0, 1, k): r = l * (q * math.cos(up) + .42 * q ** 2.4 * math.sin(up)); zz = l * (q * math.sin(up) - .52 * q ** 2.6); P.append(np.array([math.cos(a) * r, math.sin(a) * r, z + zz]))
        s = np.array([-math.sin(a), math.cos(a), 0]); W = [w * (.10 + 1.9 * q * (1 - q) ** .8) for q in np.linspace(0, 1, k)]; T = []
        for q in range(k - 1):
            u, v = P[q], P[q + 1]
            for e in (-1, 1): b, c = u + s * W[q] * e + (0, 0, W[q] * .35), v + s * W[q + 1] * e + (0, 0, W[q + 1] * .35); T += [[u, b, c], [u, c, v]] if e < 0 else [[u, c, b], [u, v, c]]
        T = np.array(T); mat = 'green' if i % 3 else 'moss'; m.tris(mat, T); m.tris(mat, T[:, ::-1])
@prop(floor=0)
def bathmat(m):
    "A mat of wooden slats to step out on, 92 by 54."
    for i in range(9): beam(m, 'ebony', (-46, -24 + i * 6, 2.6), (46, -24 + i * 6, 2.6), 4.6, 2.2, .6)
    [beam(m, 'ebony', (x, -27, 1), (x, 27, 1), 4, 1.6, .3) for x in (-34, 0, 34)]
@prop(floor=0)
def bathslippers(m):
    "Two felt slippers, where somebody stepped out of them."
    for x, a in ((-6, -8), (6, 13)): t = Mesh(); t.box('fleece', (0, 0, 1), (8.6, 23, 2), .9); t.sdf('velvet', lambda p: np.maximum(np.linalg.norm((p - np.array([0, 4., 1.6])) / [.52, .92, .52], axis=-1) - 8.6, -(np.linalg.norm((p - np.array([0, 1., 1.8])) / [.44, .92, .42], axis=-1) - 8.6)), (-6, -6, 1.6), (6, 14, 8), 1.4); m.add(t, (x, 0, 0), R=rotz(a), collide=False)


# ---------------------------------------------------------------- before anybody had swept
@prop(floor=0)
def bathbroken(m):
    "What the first winter left of a bench: two feet standing, the slats down at one end, snow on them."
    t = Mesh(); beam(t, 'drift', (-60, 14, 38), (52, 20, 3), 7, 3.2, .8); beam(t, 'drift', (-58, 24, 36), (66, 40, 3), 7, 3.2, .8); beam(t, 'drift', (-56, 5, 38), (20, 2, 12), 7, 3.2, .8); [beam(t, 'drift', (-52, y, 0), (-52, y, 32), 6, 6, 1, up=(0, 1, 0)) for y in (6, 28)]; beam(t, 'drift', (-52, 3, 34), (-52, 31, 34), 6, 5, .9); beam(t, 'drift', (40, 6, 3), (70, 12, 3), 6, 6, 1); m.add(t, collide=False); drift_(m, 116, 44, 13, (12, 22, 0), 8, half=False); icicles_(m, 60, 12, 7, (-30, 6, 33), 4); hit(m, -62, 0, 2, 30, 0, 34)
def snowtongue_(m, w=300, d=240, h=60, seed=3):
    "Snow that came in by the window: high under it, thin as a cloth where it ends."
    g = rng(seed); xs, ys = np.linspace(-w / 2, w / 2, 21), np.linspace(0, d, 17)
    def f(x, y): v = y / d; u = abs(x) / (w / 2 * (1 - .38 * v + .08 * math.sin(y * .05))); return max(0, h * (1 - v) ** 1.7 * max(0, 1 - u ** 2.6) + 2.4 * max(0, 1 - max(u, v) ** 3) + 1.6 * bumps(x, y, seed) * (1 - v) * max(0, 1 - u ** 2)) - .4
    t = Mesh(); G = [[(x, y, f(x, y)) for x in xs] for y in ys]; smooth(t, 'snowbank', G, crease=.8); P, N, U, C = t.get('snowbank'); N = np.where((N[..., 2:] < 0), -N, N); k = P[..., 2].max(1) > -.35; F = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 2] < 0; P[F], N[F], U[F] = P[F][:, ::-1], N[F][:, ::-1], U[F][:, ::-1]; m.tris('snowbank', P[k], N[k])
def hoar_(m, w, h, seed=1, n=70):
    "Hoarfrost on a wall: small white needles in patches, the middle of its foot at the origin."
    g = rng(seed); T = []
    for _ in range(n):
        c = np.array([g.normal(0, w / 4), 0, abs(g.normal(0, h / 2.2))]); a = g.uniform(0, TAU)
        for k in range(5): b = a + k * TAU / 5 + g.uniform(-.2, .2); l = g.uniform(3, 9); d = np.array([math.cos(b) * l, g.uniform(1.2, 4), math.sin(b) * l]); s = np.array([-math.sin(b), 0, math.cos(b)]) * .7; T += [[c + s, c - s, c + d], [c - s, c + s, c + d]]
    m.tris('snowbank', np.array(T))


# ---------------------------------------------------------------- outside the window. The origin is under the middle of it, on the line of the wall; outside is -y
RO = 384.
def hill(x, y): d = max(0., -y - 42); u = min(1., d / 300); return 56 + 150 * u ** 1.5 + 34 * u * math.sin(x * .011 + .7) + 9 * u * bumps(x, y, 4) + 10 * min(1., abs(x) / 300) ** 2
def oldfir_(m, c, h, seed, snow=None):
    "A thin old fir, ragged; with snow=, only what lies on it."
    g = rng(seed); n = 7; r0 = h * .19; c = np.array(c, float); lean = g.uniform(-.05, .05, 2)
    if snow is None: m.tube('timber', [c - (0, 0, 14), c + (lean[0] * h * .5, lean[1] * h * .5, h * .5)], [h * .017, h * .010], 5)
    for i in range(n):
        q = i / n; z0 = h * (.14 + .74 * q); r = r0 * (1 - .84 * q) * g.uniform(.82, 1.12); z1 = z0 + h * .21; k = 7; A = np.arange(k * 2 + 1) * math.pi / k + i * .9; j_ = g.uniform(.72, 1.25, 2 * k); R_ = [r * (1 if j % 2 == 0 else .50) * j_[j] for j in range(2 * k)]; R_.append(R_[0]); D = [-h * .02 * j_[j] if j % 2 == 0 else h * .045 for j in range(2 * k)]; D.append(D[0]); T = []; o = c + (lean[0] * z0, lean[1] * z0, 0)
        a1 = 1. if snow is None else .52; up = 0 if snow is None else 1.1
        for j in range(2 * k):
            e = lambda q_, t: o + (math.cos(A[q_]) * R_[q_] * t, math.sin(A[q_]) * R_[q_] * t, z0 + D[q_] + (z1 - z0 - D[q_]) * (1 - t) + up); T.append([o + (0, 0, z1 + up), e(j, a1), e(j + 1, a1)])
            if snow is None: T.append(T[-1][::-1])
        m.tris(snow or 'green', np.array(T), UV=None if snow in (None, 'snowbank') else np.tile([[.74, .36], [.76, .40], [.78, .40]], (len(T), 1, 1)))
def bare_(m, c, h, seed):
    "A dead tree."
    g = rng(seed); c = np.array(c, float)
    def limb(p, d, l, r, k):
        P = [p]
        for i in range(4): d = d + g.normal(0, .16, 3) + (0, 0, .05); d /= np.linalg.norm(d); P.append(P[-1] + d * l / 4)
        few = 2 if M.TOL and not k else 1; m.tube('timber', P[::few], np.linspace(r, r * .45, 5)[::few], 5 if k == 3 else 3)  # the thinnest twigs, four steps behind the glass, bend once
        if k:
            for i in (2, 3, 4) if k == 3 else (2, 4): a = g.uniform(0, TAU); limb(P[i], d * .55 + np.array([math.cos(a), math.sin(a), .35]) * .8, l * g.uniform(.42, .62), r * .5, k - 1)
    limb(c - (0, 0, 10), np.array([0, 0, 1.]), h * .62, h * .022, 3)
FIRS = ((-250, -205, 270, 1), (-196, -262, 310, 2), (-128, -318, 240, 3), (-300, -120, 230, 4), (150, -318, 250, 6), (206, -240, 330, 7), (276, -168, 260, 8), (-78, -352, 170, 9), (296, -90, 200, 10))
BARE = ((44, -286, 300, 3), (-52, -322, 190, 8), (108, -196, 190, 12))
def slope():
    k, n = (18, 11) if M.TOL else (26, 15)
    A, R_ = np.linspace(math.pi, TAU, k + 1), np.linspace(0, 1, n + 1); return [[(math.cos(a) * RO * r, -40 + math.sin(a) * (RO - 0) * r if r else -40., hill(math.cos(a) * RO * r, -40 + math.sin(a) * RO * r)) for a in A] for r in R_]
@prop()
def snowhill_bath(m):
    "Outside: a white slope with young firs on it. By night this is all there is, and the sky."
    smooth(m, 'snowbank', slope(), crease=1.); P, N, U, C = m.get('snowbank'); F = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 2] < 0; P[F], N[F], U[F] = P[F][:, ::-1], N[F][:, ::-1], U[F][:, ::-1]; N = np.where(N[..., 2:] < 0, -N, N); m.parts['snowbank'] = [(P, N, U, C)]; [(oldfir_(m, (x, y, hill(x, y)), h, s), oldfir_(m, (x, y, hill(x, y)), h, s, 'snowbank')) for x, y, h, s in FIRS]; dim(m, .28, ('green',)); [bare_(m, (x, y, hill(x, y)), h, s) for x, y, h, s in BARE]; dim(m, .3, ('timber',))
def dome(m, mat, u0, u1, v0, v1):
    A = np.linspace(math.pi - .04, TAU + .04, 25); L = [(1, 40), (1, 230), (1, 400), (.93, 540), (.76, 660), (.48, 750), (.16, 795), (.0, 800)]; T, U = [], []; p = lambda i, k: (math.cos(A[i]) * RO * L[k][0], -40 + math.sin(A[i]) * RO * L[k][0], L[k][1]); w = lambda i, k: (u0 + (u1 - u0) * i / 24, v0 + (v1 - v0) * L[k][1] / 800)
    for i in range(24):
        for k in range(len(L) - 1):
            for t in (((i, k), (i + 1, k), (i + 1, k + 1)), ((i, k), (i + 1, k + 1), (i, k + 1))): T.append([p(*q) for q in t][::-1]); U.append([w(*q) for q in t][::-1])
    T, U = np.array(T), np.array(U); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); c = T.mean(1) - (0, -40, 200); f = (n * c).sum(1) > 0; T[f], U[f] = T[f][:, ::-1], U[f][:, ::-1]; m.tris(mat, T, UV=U)
@prop('effect')
def seaday_bath(m):
    "The same by day: a grey-white sky, and its light on the snow."
    dome(m, 'seaday', .64, .985, .43, .02); G = np.array(slope()); G[..., 2] += .5; t = Mesh(); smooth(t, 'snowbank', G); P = t.get('snowbank')[0]; F = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 2] < 0; P[F] = P[F][:, ::-1]; h = P[..., 2] - 56; m.tris('seaday', P, UV=np.stack([.80 + .0002 * P[..., 0], .16 + .16 * np.clip(h / 220, 0, 1) + .05 * np.sin(P[..., 0] * .021 - P[..., 1] * .016) + .03 * np.sin(P[..., 0] * .043 + P[..., 1] * .031)], -1)); [oldfir_(m, (x, y, hill(x, y) + .6), h_, s, 'seaday') for x, y, h_, s in FIRS]
@prop('effect')
def seanight_bath(m): "And by night: lights over the hill."; dome(m, 'seanight', .16, .50, .52, .02)
def flakes(m, Y, z0, z1, w, two=False, wide=190.):
    for k, y in enumerate(Y): u = .37 * k; n = (z1 - z0) / wide; a = w * (1 + .0016 * -y); m.quad('snow', [(a / 2, y, z0), (-a / 2, y, z0), (-a / 2, y, z1), (a / 2, y, z1)], uv=((u, n), (u + a / wide, n), (u + a / wide, 0), (u, 0)), two=two)
@prop('effect', flow={'snow': ('v', -1., 11.)})
def snowfall_bath(m): "Snow coming down outside, without hurry: few flakes and large ones, or it looks like dust on the glass."; flakes(m, (-110,), 0, 470, 330, wide=600.)
@prop('effect', flow={'snow': ('v', -1., 6.5)})
def snowfall_bathin(m):
    "What finds its way in by the broken window."
    flakes(m, (34, 82), .5, 330, 190, True)


# ---------------------------------------------------------------- steam, and what is over it once everything is awake
MIST = {'glow': (.29, 1.), 'waterglow': (.25, 1.)}  # how far into the middle of its picture one goes: never as far as its bright heart
def plume(m, x, y, z0, h, w, a, u, sway=14., v=1.4, flat=False):
    "A breath of steam: thin where it begins, wide in the middle, nothing where it ends. Two pale pictures, a warm and a cold one, make a grey. flat: mist that lies on the floor, h long."
    n = 9; q = np.linspace(0, 1, n + 1); c, s = math.cos(a), math.sin(a); wide = lambda t: w * .5 * math.sin(math.pi * min(1, t) ** .8) ** .8 if 0 < t < 1 else 0.
    if flat: at = lambda t, e, o: (x + c * h * (t - .5) - s * (e * 2 * wide(t) + sway * math.sin(t * 5 + u)), y + s * h * (t - .5) + c * (e * 2 * wide(t) + sway * math.sin(t * 5 + u)), z0 + o + 3 * math.sin(t * 7 + u))
    else: at = lambda t, e, o: (x + c * e * 2 * wide(t) + sway * math.sin(t * 3 + u) * t, y + s * e * 2 * wide(t) + sway * .6 * math.cos(t * 2.4 + u) * t + o, z0 + h * t)
    for k, (mat, (deep, _)) in enumerate(MIST.items()):
        o = k * .3; d = 0.
        for t0, t1 in zip(q, q[1:]):
            for e0, e1, u0, u1 in ((-.5, 0, 0, deep), (0, .5, deep, 0)): m.quad(mat, [at(t0, e0, o), at(t0, e1, o), at(t1, e1, o), at(t1, e0, o)], uv=((u0, u + d - t0 * v), (u1, u + d - t0 * v), (u1, u + d - t1 * v), (u0, u + d - t1 * v)), two=not flat)
PLUMES = ((118, 40, 96, 120), (126, -40, 120, 130), (70, -96, 90, 140), (-10, -150, 84, 130), (104, -150, 110, 120), (-96, -150, 76, 110), (-60, -70, 62, 100), (140, 96, 84, 90), (-128, -60, 56, 86), (142, -100, 130, 110))
DRIFT = {'glow': ('v', 1, 23.), 'waterglow': ('v', 1, 31.)}
@prop('effect', flow=DRIFT)
def poolwater_steam(m): "Steam over the hot spring: low, slow and warm. It keeps away from the steps and from where he sits."; [plume(m, x, y, -4.8, h, w, i * 1.3, i * .31) for i, (x, y, h, w) in enumerate(PLUMES)]
@prop('effect', flow=DRIFT)
def poolwater_steamthin(m): "Half of it."; [plume(m, x, y, -4.8, h * .8, w * .8, i * 1.3, i * .31) for i, (x, y, h, w) in enumerate(PLUMES) if i % 2 == 0]
@prop('effect', flow={'waterglow': ('v', 1, 67.), 'glow': ('v', 1, 89.)})
def floormist_bath(m):
    "Mist on the floor and over the water, hardly higher than an ankle. It creeps."
    for i, (x, y, l, w, a) in enumerate(((0, -20, 390, 300, 1.4), (-40, 60, 330, 260, 1.7), (60, -90, 330, 270, .4), (-300, 20, 470, 260, 1.6), (-250, 250, 380, 220, .2), (30, 290, 420, 180, .06), (-120, -300, 460, 200, 3.0), (-330, -250, 330, 230, .9))): plume(m, x, y, 3.2 + (i % 4) * 2.6 - (6 if i < 3 else 0), l, w, a, i * .37, 16., 1.2, True)
def lights_(m):
    g = rng(23); spark(m, 'cool', (237 - deep_(112, 118), 112, 118), (0, 1, 0), 15)  # one keeps close to the rock
    for i in range(11):
        a = i * 2.39996; r = 34 + 118 * math.sqrt((i + .5) / 11); x, y = 18 + math.cos(a) * r * .9, -52 + math.sin(a) * r; z = g.uniform(34, 128) if y < 60 else g.uniform(104, 140); e = g.uniform(15, 26); [spark(m, 'cool', (x, y, z), (math.cos(q), math.sin(q), 0), e) for q in (0, 2.1)]; spark(m, 'cool', (x, y, z), (1, 1, 0), e * .42)
@prop('effect', sway=43)
def floorlights_bath(m): "Pale lights that have come for the warmth, over the steam. They drift; not one of them blinks."; lights_(m)
@prop('effect')
def floorlights_bath_still(m): "And for those who would rather they stood still."; lights_(m)
@prop('effect')
def floorglow_bath(m):
    "The spring, lit from below. Lies on the water."
    z = WATER + .5
    for x, y, r, k in ((20, -40, 190, 0), (30, -100, 130, 1)): x0, x1, y0, y1 = max(-HX + 3, x - r), min(HX - 3, x + r), max(-HY + 3, y - r), min(HY - 3, y + r); u = lambda q: (q - x + r) / (2 * r); v = lambda q: (q - y + r) / (2 * r); m.quad('waterglow', [(x0, y0, z + k * .12), (x1, y0, z + k * .12), (x1, y1, z + k * .12), (x0, y1, z + k * .12)], uv=((u(x0), v(y0)), (u(x1), v(y0)), (u(x1), v(y1)), (u(x0), v(y1))))
    m.quad('waterglow', [(PLX - PHX + 3, PLY - PHY + 3, z), (PLX + PHX - 3, PLY - PHY + 3, z), (PLX + PHX - 3, PLY + PHY - 3, z), (PLX - PHX + 3, PLY + PHY - 3, z)])
@prop('effect')
def floorlines_bath(m):
    "Lines of light let into the floor: in from the door, round the kerb, and to the cold one."
    z = .8; X = -HX - 66; Y = HY + 74; S = -HY - 66; arc = lambda c, r, a, b, n=7: [(c[0] + math.cos(t) * r, c[1] + math.sin(t) * r, z) for t in np.linspace(a, b, n)]
    lightline(m, [(HX - 30, Y, z), (-100, Y, z)] + arc((X + 40, Y - 40), 40, math.pi / 2, math.pi) + arc((X + 40, S + 40), 40, math.pi, 1.5 * math.pi) + [(-100, S, z), (HX - 20, S, z)], 8); lightline(m, [(-267, 400, z), (-267, 330, z), (-262, 300, z), (X - 6, Y - 60, z)][:3] + arc((-222, 300), 40, math.pi, 1.5 * math.pi, 6)[1:], 7)
    e = 20; x0, x1, y0, y1 = PLX - PHX - 8, PLX + PHX + e, PLY - PHY - 8, PLY + PHY + e; lightline(m, [(x0, y1, z)] + arc((x1 - 16, y1 - 16), 16, math.pi / 2, 0, 5) + [(x1, y0, z)], 7)


_IN = [0]
def aged(m): dim(m, .60, ('gold',)); dim(m, .46, ('copper',)); dim(m, .80, ('linen', 'starch', 'fleece')); return m  # brass and copper long unpolished; linen the color of bone
def _own(f):  # whatever is made of other things is aged once, as a whole
    def g(m, *a, **k):
        _IN[0] += 1; t = Mesh()
        try: f(t, *a, **k)
        finally: _IN[0] -= 1
        m.add(t if _IN[0] else aged(t))
    return g
def _reg(f):
    def g():
        _IN[0] += 1
        try: m = f()
        finally: _IN[0] -= 1
        return m if m.kind != 'static' or _IN[0] else aged(m)
    return g
for _n in [n for n in REG if n not in _B]: REG[_n] = _reg(REG[_n])
for _n in [n for n in globals() if n.startswith('bath') and n.endswith('_')]: globals()[_n] = _own(globals()[_n])


OWN = [n for n in REG if n not in _B]
