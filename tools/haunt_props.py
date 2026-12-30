"""What haunts the castle (expansion-build.md, "Haunted and beautiful"): mist that lies on the floor of the great rooms, moonlight and thin daylight falling through the tall windows.
Everything here is slow, far off or both. Nothing in this file ever happens suddenly."""
import math
import numpy as np
import castle as C
from props import prop, R as REG
_BEFORE = set(REG)
WARM = {'H': [((C.HX1 - 60, C.MID[2]), 330), ((-2700, C.MID[2]), 300), ((C.HCX, 2620), 200)]}  # it keeps away from the fire, the long table, the seat at the end


def mist_(m, n, x0, x1, y0, y1, z=0., layers=((17, 1.), (34, .62)), warm=(), step=74, tile=620.):
    "Two sheets of it, never quite flat, thinner towards what is warm, gone before the walls."
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; nx, ny = max(3, round((x1 - x0) / step)), max(3, round((y1 - y0) / step)); X, Y = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1), indexing='ij')
    for k, (h, a) in enumerate(layers):
        Z = z + h + h * .42 * np.sin(X / 131 + k * 2 + n) * np.cos(Y / 117 - k) + h * .2 * np.sin(Y / 61 + k * 3); A = np.full(X.shape, a); A *= np.clip(np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)) / 60, .25, 1)
        for (wx, wy), r in warm: A *= np.clip((np.hypot(X - wx, Y - wy) - r * .55) / (r * .75), 0, 1)
        P = np.stack([X - cx, Y - cy, Z], -1); U = np.stack([X / tile + k * .37, Y / tile + k * .61], -1); T = lambda G: np.concatenate([np.stack([G[:-1, :-1], G[1:, :-1], G[1:, 1:]], 2), np.stack([G[:-1, :-1], G[1:, 1:], G[:-1, 1:]], 2)], 0).reshape(-1, 3, *G.shape[2:])
        t, a_ = T(P), T(A); ok = a_.max(1) > .01; N = np.zeros_like(t[ok]); N[..., 2] = 1; m.parts.setdefault('mist', []).append((t[ok], N, T(U)[ok], a_[ok]))
@prop('effect', flow={'mist': ('u', 1., 190.)})
def mist_hall(m): "Over the floor of the great hall: 24 by 32 metres of it, ankle deep."; mist_(m, 1, C.HX0 + 6, C.HX1 - 6, 1060, C.HY1 - 6, warm=WARM['H'])


def beams_(m, mat, wins, slope, side, floor, o, long=None, patch=True):
    "A shaft from every window (castle.WINDOWS), and the shape of the window where it meets the floor."
    for w in wins:
        x0, x1, y0, y1 = C.HOUSE[w['n']][:4]
        h = w['w'] / 2 - 8; lo, hi = w['sill'] + 6, (w['spring'] + w['top']) / 2; s = w['side']; d, a = {'x0': ((1, 0), (0, 1)), 'x1': ((-1, 0), (0, 1)), 'y1': ((0, -1), (1, 0)), 'y0': ((0, 1), (1, 0))}[s]; b = {'x0': x0, 'x1': x1, 'y0': y0, 'y1': y1}[s]
        def at(u, z, l): q = np.array([b, w['at']]) if s[0] == 'x' else np.array([w['at'], b]); return np.array([q[0] + d[0] * l + a[0] * (u + side * l), q[1] + d[1] * l + a[1] * (u + side * l), z - slope * l]) - o
        land = lambda z: (z - floor) / slope
        def card(P, U, A): P, U, A = np.array(P, float), np.array(U, float), np.array(A, float); ix = [[0, 1, 2], [0, 2, 3]]; N = np.zeros((2, 3, 3)); N[..., 2] = 1; m.parts.setdefault(mat, []).append((P[ix], N, U[ix], A[ix]))
        for z in (lo + (hi - lo) * .28, lo + (hi - lo) * .72):  # lying in it, and one standing
            L = min(land(z), long or 1e9); card([at(-h, z, 0), at(h, z, 0), at(h, z, L), at(-h, z, L)], [(0, 0), (.5, 0), (.5, 1), (0, 1)], [.9, .9, .9, .9])
        for u in (-h * .4, h * .4): L0, L1 = min(land(lo), long or 1e9), min(land(hi), long or 1e9); card([at(u, lo, 0), at(u, hi, 0), at(u, hi, L1), at(u, lo, L0)], [(0, 0), (.5, 0), (.5, 1), (0, 1)], [.8] * 4)
        if patch: q = [at(-h, lo, land(lo)), at(h, lo, land(lo)), at(h, hi, land(hi)), at(-h, hi, land(hi))]; [p.__setitem__(2, floor + 2.4 - o[2]) for p in q]; card(q, [(.5, 1), (1, 1), (1, 0), (.5, 0)], [1, 1, .55, .55])
HIGH = lambda: [w for w in C.WINDOWS if w['n'] == 'H' and w['side'] == 'x0' and w['sill'] > 600]
@prop('effect')
def moonbeams(m): "The moon through the high windows over the sea: five shafts, and five windows lying on the floor."; beams_(m, 'moonbeams', HIGH(), 1.16, .22, 0., np.array([C.HCX, 1842., 0.]))
@prop('effect')
def sunbeams(m): "By day the sun hardly clears the ice. What comes in is thin, low and gold, and gets as far as the columns."; beams_(m, 'sunbeams', HIGH() + [w for w in C.WINDOWS if w['n'] == 'H' and w['side'] == 'x0' and w['sill'] < 600], .30, -.18, 0., np.array([C.HCX, 1842., 0.]), long=900, patch=False)


def _room(n, side):
    at = np.array(C.MOON[n]); w = [q for q in C.WINDOWS if q['n'] == n.upper() and q['side'] == side]; deep = C.HOUSE[n.upper()]; deep = (deep[1] - deep[0]) if side[0] == 'x' else deep[3] - deep[2]; k = max((q['spring'] + q['top']) / 2 - at[2] for q in w) / (deep * .72)
    def moon(m): beams_(m, 'moonbeams', w, k, .16, at[2], at)
    def sun(m): beams_(m, 'sunbeams', w, k * .8, -.14, at[2], at, long=deep * .7, patch=False)
    for f, d in ((moon, 'The moon, through the windows of one room.'), (sun, 'Thin daylight, through the windows of one room.')): f.__name__ += '_' + n; f.__doc__ = d; prop('effect')(f)
for _n, _s in (('sw', 'y1'), ('lq', 'y1'), ('o', 'y1'), ('wl', 'x0'), ('ar', 'x1')): _room(_n, _s)
def _mist(n, warm=()):
    r = C.HOUSE[n.upper()]; at = C.MISTY[n]
    def mist(m): mist_(m, len(n), r[0] + 6, r[1] - 6, r[2] + 6, r[3] - 6, at[2], warm=warm)
    mist.__name__ += '_' + n; mist.__doc__ = 'Over the floor of one room.'; prop('effect', flow={'mist': ('u', 1., 170.)})(mist)
_mist('g')
@prop('effect', flow={'mist': ('u', 1., 150.)})
def mist_f(m): "Round the feet of whoever comes into the last chamber."; mist_(m, 5, -1040, 1040, 3274, 5354, layers=((20, 1.), (42, .55)), step=92)


@prop('effect')
def ribmoon(m):
    "The moon on the edges of the ribs, so that the dark overhead still has a height. Faint, and only on the side of the sea."
    import shell; v = C.VAULTS['H']; S, H = v['spring'], C.CROWN - v['spring']; xs, ys = v['xs'], v['ys']; t = shell.samples(9); o = np.array([C.HCX, 1842., 0.]); a = (xs[1] - xs[0]) / 2; z = S + H * shell.arch(t)
    for y0, y1 in zip(ys[:-1], ys[1:]):
        cy, b = (y0 + y1) / 2, (y1 - y0) / 2
        for q in (1, -1): _edge(m, np.stack([C.HCX + a * t, cy + q * b * t, z], 1) - o, 13.6, 17.)
    for y in ys[1:-1]: _edge(m, np.stack([C.HCX + a * t, 0 * t + y, z], 1) - o, 20., 24.)
def _edge(m, p, w, d):
    p = p[[not C.hole('H', *(q[:2] + [C.HCX, 1842])) for q in p]]; T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); side = np.cross(T, (0, 0, 1.)); side /= np.linalg.norm(side, axis=1, keepdims=True); down = np.cross(side, T); down[down[:, 2] > 0] *= -1
    sg = np.where(np.abs(side[:, :1]) > .2, -np.sign(side[:, :1]), 1.); r0, r1 = p + side * sg * w * 1.08 + down * d * .5, p + side * sg * w * .5 + down * d * 1.08; l = [.02 + .03 * (i % 2) for i in range(len(p))]; k = np.clip(.45 + (p[:, 0] + 840) / 1680 * .55, 0, 1)
    P, U, A = [], [], []
    for i in range(len(p) - 1):
        for c in ((0, 1, 2), (0, 2, 3)): q = [r0[i], r1[i], r1[i + 1], r0[i + 1]]; u = [(.12, l[i]), (.38, l[i]), (.38, l[i + 1]), (.12, l[i + 1])]; f = [k[i], k[i], k[i + 1], k[i + 1]]; P.append([q[j] for j in c]); U.append([u[j] for j in c]); A.append([f[j] for j in c])
    N = np.zeros((len(P), 3, 3)); N[..., 2] = -1; m.parts.setdefault('moonbeams', []).extend([(np.array(P) - [0, 0, .4 * e], N, np.array(U), np.array(A)) for e in range(3)])  # three thin layers, a hair apart


def ghostly(name):
    "Something that burns, burning cold: the same thing with the flame of a dead candle."
    def f(m):
        t = REG[name]()
        for k, L in t.parts.items(): m.parts.setdefault('ghostflame' if k == 'flame' else k, []).extend(L)
        m.col = t.col
    f.__name__ = 'ghost' + name.replace('float', ''); f.__doc__ = ghostly.__doc__; return f
prop()(ghostly('floatcandles'))


OWN = {k for k in REG if k not in _BEFORE}
