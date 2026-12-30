"""A sailing ship held fast in the ice at night, one lantern burning at the stern, footprints leading away."""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw

TITLE = 'Fast in the Ice'
FRAME = 'black and gold'
VARIANTS = 1

W, H = 1360, 1000
F, CX, YH, HC = 1330.0, 680.0, 545.0, 7.6      # lens, middle, horizon, height of the eye (m)
HEAD = np.radians(43.0)                        # how far the bow points to the left of straight away
HEEL = np.radians(8.5)                         # leaning to starboard (to the right)
TRIM = np.radians(1.8)                         # bow lifted a little by the ice
STERN = np.array([3.1, 43.0, 0.0])
LEN = 33.0
MOON = np.array([-.62, .55, .50]); MOON = MOON / np.linalg.norm(MOON)

A_FWD = np.array([-np.sin(HEAD), np.cos(HEAD), 0.0])
A_STB = np.array([np.cos(HEAD), np.sin(HEAD), 0.0])


def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def srgb(x):
    return np.clip(x, 0, None) ** (1 / 2.2)


def lin(c):
    return np.asarray(c, float) ** 2.2


class Noise:
    """Smooth lattice noise that can be asked anywhere."""
    def __init__(self, seed, n=128):
        self.n = n
        self.g = np.random.default_rng(seed).uniform(-1, 1, (n, n)).astype(np.float32)

    def fbm(self, x, y, octv=4, gain=.5):
        s, a, t = 0, 1.0, 0
        for i in range(octv):
            s = s + a * self._sm(x * 2 ** i + 17.3 * i, y * 2 ** i + 9.1 * i)
            t += a
            a *= gain
        return s / t * 1.6

    def _sm(self, x, y):
        x = np.asarray(x, dtype=np.float32); y = np.asarray(y, dtype=np.float32)
        xi, yi = np.floor(x), np.floor(y)
        fx, fy = x - xi, y - yi
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        x0, y0 = xi.astype(np.int64) % self.n, yi.astype(np.int64) % self.n
        x1, y1 = (x0 + 1) % self.n, (y0 + 1) % self.n
        g = self.g
        return (g[y0, x0] * (1 - fx) + g[y0, x1] * fx) * (1 - fy) + (g[y1, x0] * (1 - fx) + g[y1, x1] * fx) * fy


def project(p):
    p = np.asarray(p, float)
    return np.stack([CX + F * p[..., 0] / p[..., 1], YH - F * (p[..., 2] - HC) / p[..., 1]], -1)


def ship(u, v, w):
    """Ship measure (forward, starboard, up; metres) to the world, heeled and trimmed."""
    u, v, w = np.broadcast_arrays(*(np.asarray(q, float) for q in (u, v, w)))
    w2 = w * np.cos(TRIM) + (u - 8) * np.sin(TRIM)
    u2 = u * np.cos(TRIM) - w * np.sin(TRIM)
    v3 = v * np.cos(HEEL) + w2 * np.sin(HEEL)
    w3 = w2 * np.cos(HEEL) - v * np.sin(HEEL)
    return STERN + u2[..., None] * A_FWD + v3[..., None] * A_STB + w3[..., None] * np.array([0, 0, 1.0])


# ------------------------------------------------------------------ the ship
def sheer(u):
    q = np.asarray(u, float) / LEN
    s = 3.7 + 3.5 * np.clip(1 - q / .55, 0, 1) ** 1.5 + 2.3 * np.clip((q - .5) / .5, 0, 1) ** 1.7
    return s + .55 * (q < .30) + .45 * (q > .80)


def half(u, w):
    q = np.asarray(u, float) / LEN
    plan = np.where(q < .4, .74 + .26 * np.sin(np.clip(q / .4, 0, 1) * np.pi / 2), 1.0)
    end = np.clip((q - .52) / .48, 0, 1)
    flare = np.clip((w + 2) / 9, 0, 1)
    plan = plan * np.clip(1 - end ** (2.0 + 1.0 * flare), 0, 1) ** .72
    tuck = 1 - .55 * np.clip(1 - q / .3, 0, 1) ** 1.3 * np.clip((2.6 - w) / 4, 0, 1)
    tumble = 1 - .23 * np.clip((w - 1.0) / 6.5, 0, 1) ** 1.2
    return 4.25 * plan * tuck * tumble


class Mesh:
    def __init__(self):
        self.t, self.n, self.m, self.c = [], [], [], []

    def grid(self, P, mat, C, flip=False):
        """P (a, b, 3) corner points, C (a, b, 2) picture coordinates on the surface."""
        du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1)
        N = np.cross(du, dv)
        N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
        if flip:
            N = -N
        a, b, c, d = (slice(None, -1), slice(None, -1)), (slice(1, None), slice(None, -1)), (slice(1, None), slice(1, None)), (slice(None, -1), slice(1, None))
        for tri in ((a, b, c), (a, c, d)):
            self.t.append(np.stack([P[i].reshape(-1, 3) for i in tri], 1))
            self.n.append(np.stack([N[i].reshape(-1, 3) for i in tri], 1))
            self.c.append(np.stack([C[i].reshape(-1, 2) for i in tri], 1))
            self.m.append(np.full(len(self.t[-1]), mat))

    def tube(self, pts, rad, mat, sides=9):
        pts = np.asarray(pts, float)
        rad = np.broadcast_to(np.asarray(rad, float), len(pts))
        ax = pts[-1] - pts[0]
        ax = ax / np.linalg.norm(ax)
        e = np.cross(ax, [0.3, -1.0, .2]); e /= np.linalg.norm(e)
        g = np.cross(ax, e)
        th = np.linspace(0, 2 * np.pi, sides)
        ring = np.cos(th)[:, None] * e + np.sin(th)[:, None] * g
        P = pts[:, None, :] + rad[:, None, None] * ring[None]
        L = np.linspace(0, np.linalg.norm(pts[-1] - pts[0]), len(pts))
        C = np.stack(np.broadcast_arrays(L[:, None], th[None]), -1)
        self.grid(P, mat, C)
        # outward normals
        for k in (-2, -1):
            T = self.t[k].reshape(-1, 3)
            rel = T - pts[0]
            out = rel - (rel @ ax)[:, None] * ax
            out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-9
            self.n[k] = out.reshape(self.t[k].shape)

    def face(self, P, mat, C, out):
        """A flat patch that looks towards `out`."""
        self.grid(P, mat, C)
        if (self.n[-1].reshape(-1, 3).mean(0) @ out) < 0:
            self.n[-1], self.n[-2] = -self.n[-1], -self.n[-2]

    def slab(self, c, size, R, mat, rng):
        """A broken plate of ice: uneven outline, a snowy top, clean broken sides."""
        k = rng.integers(5, 9)
        th = np.sort(np.linspace(0, 2 * np.pi, k, endpoint=False) + rng.uniform(-.36, .36, k))
        r = rng.uniform(.62, 1.12, k) / 2
        x, y = np.cos(th) * r * size[0] * 1.15, np.sin(th) * r * size[1] * 1.15
        h = size[2] / 2
        zt = h * rng.uniform(.55, 1.25, k); zb = -h * rng.uniform(.6, 1.5, k)
        q = rng.uniform(.80, 1.0, k)
        top = np.stack([x * q, y * q, zt], -1) @ R.T + c
        bot = np.stack([x, y, zb], -1) @ R.T + c
        ct, cb = top.mean(0) + R[:, 2] * h * .25, bot.mean(0)
        o = np.stack([x, y], -1)
        T, Cc = [], []
        for i in range(k):
            j = (i + 1) % k
            for tri, cc in (((ct, top[i], top[j]), (o[i] * 0, o[i], o[j])), ((cb, bot[j], bot[i]), (o[i] * 0, o[j], o[i])),
                            ((top[i], bot[i], bot[j]), (o[i], o[i] * 1.6, o[j] * 1.6)), ((top[i], bot[j], top[j]), (o[i], o[j] * 1.6, o[j]))):
                T.append(tri); Cc.append(cc)
        T = np.array(T); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        flip = ((T.mean(1) - c) * n).sum(1) < 0
        n[flip] *= -1
        self.t.append(T); self.n.append(np.repeat(n[:, None], 3, 1)); self.c.append(np.array(Cc)); self.m.append(np.full(len(T), mat))

    def draw(self, buf):
        T, N, C, M = (np.concatenate(q) for q in (self.t, self.n, self.c, self.m))
        S = project(T)
        iz = 1 / T[..., 1]
        for i in range(len(T)):
            p = S[i]
            x0, x1 = int(max(0, np.floor(p[:, 0].min()))), int(min(W - 1, np.ceil(p[:, 0].max())))
            y0, y1 = int(max(0, np.floor(p[:, 1].min()))), int(min(H - 1, np.ceil(p[:, 1].max())))
            if x1 < x0 or y1 < y0:
                continue
            (ax, ay), (bx, by), (cx, cy) = p
            d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(d) < 1e-9:
                continue
            xs = np.arange(x0, x1 + 1) + .5 - cx
            ys = (np.arange(y0, y1 + 1) + .5 - cy)[:, None]
            l0 = ((by - cy) * xs + (cx - bx) * ys) / d
            l1 = ((cy - ay) * xs + (ax - cx) * ys) / d
            l2 = 1 - l0 - l1
            z = l0 * iz[i, 0] + l1 * iz[i, 1] + l2 * iz[i, 2]
            zb = buf['iz'][y0:y1 + 1, x0:x1 + 1]
            ok = (l0 >= -.002) & (l1 >= -.002) & (l2 >= -.002) & (z > zb)
            if not ok.any():
                continue
            zb[ok] = z[ok]
            a, b, c = l0[ok][:, None], l1[ok][:, None], l2[ok][:, None]
            buf['n'][y0:y1 + 1, x0:x1 + 1][ok] = a * N[i, 0] + b * N[i, 1] + c * N[i, 2]
            buf['c'][y0:y1 + 1, x0:x1 + 1][ok] = a * C[i, 0] + b * C[i, 1] + c * C[i, 2]
            buf['m'][y0:y1 + 1, x0:x1 + 1][ok] = M[i]


SNOW, HULL, STERNP, SPAR, ICE, GILT, CARGO = 1, 2, 3, 4, 5, 6, 7
LAMP = (-2.0, 0.0, 9.9)          # the lantern, in ship measure
MASTS = [(5.6, 19.5, 'mizzen'), (15.6, 28.0, 'main'), (25.4, 24.0, 'fore')]


def build_ship(mesh, rng):
    us = np.unique(np.concatenate([np.linspace(0, LEN, 64), [.3 * LEN - .02, .3 * LEN + .02, .8 * LEN - .02, .8 * LEN + .02]]))
    ts = np.linspace(0, 1, 22)
    U, Tt = np.meshgrid(us, ts, indexing='ij')
    w = -2.0 + Tt * (sheer(U) + 2.0)
    for side in (-1, 1):
        b = half(U, w)
        rake = np.where(U < 6, -(1 - U / 6) * .24 * np.clip(w - 1, 0, 9), 0) + np.where(U > LEN * .8, (U / LEN - .8) / .2 * .22 * w, 0)
        P = ship(U + rake, side * b, w)
        mesh.grid(P, HULL, np.stack([U, w], -1), flip=(side > 0))
        # rail: a thick lip along the sheer
        mesh.tube(P[:, -1], .17, SPAR, 7)
        # channels, where the shrouds come down
        for mu, _, _ in MASTS:
            q = np.linspace(mu - 2.6, mu + .8, 4)
            ww = np.minimum(sheer(q) - .5, sheer(mu) - .5)
            Q = np.stack([ship(q, side * (half(q, ww) + e), ww) for e in (-.1, .55)], 1)
            mesh.grid(Q, SPAR, np.zeros((4, 2, 2)))
            Q2 = np.stack([ship(q, side * (half(q, ww) + .55), ww - e) for e in (0, .16)], 1)
            mesh.grid(Q2, SPAR, np.zeros((4, 2, 2)))
    # the stern board
    ws = np.linspace(-1, sheer(0.) + .0, 26)
    vs = np.linspace(-1, 1, 20)
    V, Ww = np.meshgrid(vs, ws, indexing='ij')
    crown = 1.15 * (1 - V ** 2) * np.clip((Ww - 5) / (sheer(0.) - 5), 0, 1)
    P = ship(-.24 * np.clip(Ww - 1, 0, 9) - .02, V * half(0., Ww), Ww + crown)
    mesh.grid(P, STERNP, np.stack([V * half(0., Ww), Ww + crown], -1), flip=False)
    mesh.tube(P[:, -1], .20, GILT, 7)
    aft = -A_FWD
    rk = lambda w: -.24 * np.clip(np.asarray(w, float) - 1, 0, 9) - .06
    for w0, r in ((3.75, .17), (4.12, .10), (5.95, .16), (6.45, .11)):       # carved mouldings across it
        v = np.linspace(-1, 1, 12) * (half(0., w0) + .05)
        mesh.tube(ship(rk(w0), v, w0), r, GILT, 7)
    for sd in (-1, 1):
        ww = np.linspace(2.4, sheer(0.) + .1, 10)
        mesh.tube(ship(rk(ww), sd * half(0., ww), ww), .16, GILT, 7)
    # the quarter gallery: a small glazed bay on the near side
    g0, g1, wa, wb, wr = -1.0, 2.5, 3.9, 6.3, 7.5
    hb = lambda w: float(half(1., w))
    q = np.linspace(0, 1, 6)
    for v0, v1 in ((1, 1),):
        o = .95
        UU, WW = np.meshgrid(np.linspace(g0, g1, 8), np.linspace(wa, wb, 6), indexing='ij')
        mesh.face(ship(UU + rk(WW) * .8, -(half(1., WW) + o), WW), STERNP, np.stack([(UU - g0) * 1.0 - 2.6 + .05, WW], -1), -A_STB)
        VV, WW = np.meshgrid(np.linspace(0, o, 4), np.linspace(wa, wb, 6), indexing='ij')
        mesh.face(ship(g0 + rk(WW) * .8, -(half(1., WW) + VV), WW), STERNP, np.stack([VV * 1.3 - 2.6, WW], -1), aft)
        roof = np.stack([ship(np.linspace(g0 - .1, g1 + .1, 5) + rk(wb) * .8, -(hb(wb) + o + .12), wb), ship(np.linspace(g0 + .3, g1 - .5, 5) + rk(wr) * .8, -(hb(wr) + .02), wr)], 1)
        mesh.face(roof, HULL, np.stack(np.meshgrid(np.linspace(8, 10, 5), [3., 4.], indexing='ij'), -1), np.array([0, 0, 1.0]))
        rf = np.stack([roof[0], np.stack([ship(g0 + rk(wb) * .8, -hb(wb), wb), ship(g0 + rk(wr) * .8, -hb(wr), wr)])], 0)
        mesh.face(rf, HULL, np.zeros((2, 2, 2)) + 5, aft)
        foot = np.stack([ship(np.linspace(g0, g1, 5) + rk(wa) * .8, -(hb(wa) + o), wa), ship(np.linspace(g0 + .8, g1 - .6, 5) + rk(2.6) * .8, -hb(2.6), 2.6)], 1)
        mesh.face(foot, HULL, np.zeros((5, 2, 2)) + 3, -A_STB)
        for w0 in (wa, wb):
            mesh.tube(ship(np.linspace(g0, g1, 6) + rk(w0) * .8, -(hb(w0) + o + .03), w0), .12, GILT, 6)
            mesh.tube(ship(g0 + rk(w0) * .8, -(hb(w0) + np.linspace(0, o, 4)), w0), .12, GILT, 6)
    # spars
    for mu, top, name in MASTS:
        zs = np.linspace(2, top, 9)
        r = np.interp(zs, [2, top * .5, top], [.45, .27, .07]) * (1.0 if name != 'mizzen' else .8)
        mesh.tube(ship(mu - zs * .02, 0, zs), r, SPAR)
        cap = top * .56
        for q in (-1, 1):    # the fighting top, a small platform
            Q = np.stack([ship(mu + np.linspace(-.6, .6, 3), v, cap) for v in (0, q * .85)], 1)
            mesh.grid(Q, SPAR, np.zeros((3, 2, 2)))
    for mu, z, ln, tilt, br in YARDS:
        s = np.linspace(-1, 1, 9)
        mesh.tube(ship(mu + .5 + s * ln / 2 * np.sin(br), s * ln / 2 * np.cos(br) * np.cos(tilt), z + s * ln / 2 * np.sin(tilt)),
                  .21 * (1 - .62 * np.abs(s)) * (.6 + ln / 26), SPAR)
    s = np.linspace(0, 1, 8)
    mesh.tube(ship(LEN - 1.5 + s * 11.5, 0, 6.6 + s * 4.6), .33 * (1 - .66 * s), SPAR)
    mesh.tube(ship(31.0 + s * 8.0, 0, 3.5 + s * 1.9 + 1.0 * s * s), .55 * (1 - .62 * s), HULL, 8)
    for v in (-1, 1):
        mesh.tube(ship(31.0 + s * 7.6, v * 1.5 * (1 - s) ** 1.2, 5.5 + .75 * s + .5 * s * s), .13, GILT, 6)
        mesh.tube(ship(31.0 + s * 7.0, v * 1.5 * (1 - s) ** 1.2, 4.5 + 1.1 * s + .5 * s * s), .10, GILT, 6)
    # the lateen yard of the mizzen
    mesh.tube(ship(5.4 - 6 * (s - .45) * 1.1, .4, 12.4 + 9 * (s - .45)), .15 - .19 * np.abs(s - .45), SPAR)


YARDS = [(15.6, 14.6, 15.5, .02, .16), (15.6, 21.2, 11.0, -.05, .20), (15.6, 25.7, 6.6, .03, .1),
         (25.4, 12.6, 14.0, -.03, .05), (25.4, 18.4, 9.6, .30, .28)]


def ropes(rng):
    """Every rope as (points on the canvas, width in pixels, frost 0..1)."""
    out = []

    def rope(a, b, wd, sag=.0, fr=1.0, n=14):
        a, b = np.asarray(a, float), np.asarray(b, float)
        s = np.linspace(0, 1, n)[:, None]
        p = a + (b - a) * s
        p[:, 2] -= sag * 4 * (s * (1 - s))[:, 0]
        out.append((project(p), wd, fr, 1 / p[:, 1]))

    for mu, top, name in MASTS:
        cap = top * .56
        for side in (-1, 1):
            foot, head = [], []
            for k in range(5 if name != 'mizzen' else 4):
                uu = mu - 2.5 + .72 * k
                ww = sheer(mu) - .5
                a = ship(uu, side * (half(uu, ww) + .5), ww)
                b = ship(mu - .3, side * .18, cap + .2)
                rope(a, b, 2.1, 0, .9)
                foot.append(a); head.append(b)
            foot, head = np.array(foot), np.array(head)
            for q in np.linspace(.08, .86, 15):      # ratlines
                r = foot + (head - foot) * q
                rope(r[0], r[-1], 1.25, .05, .65, 5)
            for k in range(3):
                a = ship(mu - .8 + .5 * k, side * 1.15, cap)
                rope(a, ship(mu, side * .08, top * .80), 1.7, 0, 1.0)
            rope(ship(mu - 3.6, side * half(mu - 3.6, 4.), sheer(mu - 3.6) - .3), ship(mu - .2, 0, top * .97), 1.7, 0, 1.0)
    for mu, z, ln, tilt, br in YARDS:                # lifts, and footropes hanging under the yards
        ends = [ship(mu + .5 + s * ln / 2 * np.sin(br), s * ln / 2 * np.cos(br) * np.cos(tilt), z + s * ln / 2 * np.sin(tilt)) for s in (-.96, .96)]
        for e in ends:
            rope(e, ship(mu, 0, z + ln * .27), 1.5, .1, 1.0)
        mid = ship(mu + .5, 0, z)
        for e in ends:
            rope(e, mid, 1.5, .85, .9)
        for e, sd in zip(ends, (-1, 1)):
            rope(e, ship(mu - 9.0, sd * 2.5, max(4.5, z * .36)), 1.4, .9, .9)
    tip = lambda s: ship(LEN - 1.5 + s * 11.5, 0, 6.6 + s * 4.6)
    M = {n: (u, t) for u, t, n in MASTS}
    fu, ft = M['fore']; mu, mt = M['main']; zu, zt = M['mizzen']
    for q, s in ((.56, .62), (.80, .86), (.97, .99)):
        rope(ship(fu, 0, ft * q), tip(s), 1.9, .35, 1.0, 20)
    for q, r in ((.56, .26), (.80, .56), (.97, .80)):
        rope(ship(mu, 0, mt * q), ship(fu, 0, ft * r), 1.9, .5, 1.0, 20)
    for q, r in ((.56, .20), (.80, .54), (.97, .62)):
        rope(ship(zu, 0, zt * q), ship(mu, 0, mt * r), 1.7, .4, 1.0, 20)
    rope(ship(zu, 0, zt * .97), ship(-1.8, .8, 9.2), 1.7, .3, .8, 20)
    # a few parted ropes that only hang
    for u, v, z, l in ((15.9, -5.0, 14.5, 6.5), (25.9, 3.6, 12.6, 5.0), (15.8, 3.4, 21.0, 7.0), (26, -3.8, 17.4, 5.5), (15.7, -3.0, 21.2, 4.0)):
        p = ship(u, v, z)
        s = np.linspace(0, 1, 9)
        q = p + np.stack([.5 * s * s, 0 * s, -l * s], 1)
        out.append((project(q), 1.7, 1.0, 1 / q[:, 1]))
    return out


# ------------------------------------------------------------------ the ice
CRACK = np.array([[-9.4, 17.0], [-6.9, 21.5], [-6.0, 25.0], [-3.2, 28.0], [-3.9, 32.5], [-1.4, 36.0], [-2.7, 40.0], [-2.2, 44.0]])   # where the ice has opened, from us to the ship


def crack(X, Y, N):
    """How far from the open crack, in half widths of it (1 is the edge)."""
    X, Y = np.asarray(X, np.float32), np.asarray(Y, np.float32)
    d = np.full(np.broadcast(X, Y).shape, 99., np.float32)
    s = (Y < 47) & (np.abs(X + 4) < 14)
    if not s.any():
        return d
    px = X[s] + .55 * N[3].fbm(X[s] * .5, Y[s] * .42, 3)
    py = Y[s] + .35 * N[4].fbm(X[s] * .5 + 9, Y[s] * .42, 3)
    best = np.full(px.shape, 1e9, np.float32)
    for a, b in zip(CRACK[:-1], CRACK[1:]):
        ab = b - a
        t = np.clip(((px - a[0]) * ab[0] + (py - a[1]) * ab[1]) / (ab @ ab), 0, 1)
        best = np.minimum(best, np.hypot(px - a[0] - t * ab[0], py - a[1] - t * ab[1]))
    d[s] = best / (.42 + .95 * sm(44, 22, Y[s]) + .22 * N[5].fbm(Y[s] * .33, X[s] * .1, 2))
    return d


def ground_height(X, Y, N):
    far = sm(60, 260, Y)
    h = .55 * N[0].fbm(X * .045 + 3, Y * .07 + 5, 3) + .16 * N[1].fbm(X * .22 + Y * .10, Y * .42 - X * .06, 3)
    r = N[2].fbm(X * .34 + Y * .16, Y * .95 - X * .10, 3)
    h = h + .17 * np.clip(r, -.1, .8) * sm(75, 30, Y) + .30 * N[6].fbm(X * .13 + Y * .05, Y * .30 - X * .05, 2) * sm(60, 28, Y) + .03 * N[2].fbm(X * 1.1 + Y * .5, Y * 1.7, 2)
    # old pressure ridges lying across the plain
    for k, (yr, slope, amp, wd) in enumerate(((88, -.10, 2.0, 7), (135, .12, 2.9, 10), (210, -.05, 3.8, 16), (330, .04, 5.0, 30))):
        s = np.abs(Y - yr - slope * X * 1.6) < 2.4 * wd + 12
        if not s.any():
            continue
        Xs, Ys = X[s], Y[s]
        d = Ys - yr - slope * Xs * 1.6 - 9 * N[3].fbm(Xs * .03 + 11 * k, 0 * Ys + k * 3.3, 2)
        m = np.exp(-(d / wd) ** 2) * np.clip(.55 + .9 * N[4].fbm(Xs * .05 + 7 * k, Ys * .02 + k, 2), 0, 1.3)
        h[s] += amp * m * (.6 + .5 * np.abs(N[5].fbm(Xs * (.20 - .04 * k), Ys * .12 + 3 * k, 3)))
    if Y.max() > 150:
        b = np.maximum(1 - np.abs((X - 84) / 15 + (Y - 215) / 90), .72 - np.abs((X - 97) / 13)) * 10.5 + 1.1 * N[4].fbm(X * .13, Y * .10, 3)
        h = h + np.clip(b, 0, 9) * np.exp(-((Y - 215) / 16) ** 2)
    # drift swept up against the hull, and a hollow round it
    rel = np.stack([X - STERN[0], Y - STERN[1]], -1)
    u = rel @ A_FWD[:2]; v = rel @ A_STB[:2]
    du = np.maximum(np.maximum(-u, u - LEN), 0)
    d = np.hypot(np.maximum(np.abs(v) - 3.6, 0), du)
    h = h + 1.15 * np.exp(-(d / 2.6) ** 2) * (.6 + .5 * N[1].fbm(X * .3, Y * .3, 2)) * sm(-3, 3, u)
    # rise of the near ground at the left corner
    h = h + 2.2 * np.exp(-((X + 11.5) / 5.5) ** 2 - ((Y - 17.0) / 7.) ** 2)
    h = h - .3 * np.exp(-((X - 5) / 9) ** 2 - ((Y - 34) / 9) ** 2)
    d = crack(X, Y, N)
    h = h + .10 * np.exp(-((d - 1.5) / .5) ** 2) - .34 * sm(1.12, .86, d)
    return h


def ground(buf, N):
    ks = 1200
    Y = 1 / np.linspace(1 / 13.0, 1 / 900.0, ks)
    cols = np.arange(W) + .5
    Xg = (cols[None] - CX) * Y[:, None] / F
    Yg = np.broadcast_to(Y[:, None], Xg.shape)
    h = ground_height(Xg, Yg, N)
    dX = np.gradient(h, axis=1) / (Yg / F)
    dk = np.gradient(h, axis=0); dYk = np.gradient(Y)[:, None]; dXk = np.gradient(Xg, axis=0)
    dY = (dk - dX * dXk) / dYk
    sy = YH - F * (h - HC) / Yg
    m = np.minimum.accumulate(sy, axis=0)
    rows = np.arange(H) + .5
    idx = np.empty((H, W), int)
    for c in range(W):
        idx[:, c] = np.searchsorted(-m[:, c], -rows)
    hit = idx < ks
    idx = np.minimum(idx, ks - 1)
    cc = np.broadcast_to(np.arange(W), (H, W))
    n = np.stack([-dX[idx, cc], -dY[idx, cc], np.ones((H, W))], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    iz = np.where(hit, 1 / Yg[idx, cc], 0)
    buf['iz'][:] = iz
    buf['n'][:] = n
    buf['m'][:] = np.where(hit, SNOW, 0)
    buf['c'][..., 0] = Xg[idx, cc]; buf['c'][..., 1] = Yg[idx, cc]


def rot(rng, tilt, axis=None):
    a = rng.uniform(0, 2 * np.pi) if axis is None else axis
    k = np.array([np.cos(a), np.sin(a), 0])
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    R = np.eye(3) + np.sin(tilt) * K + (1 - np.cos(tilt)) * K @ K
    z = rng.uniform(0, 2 * np.pi)
    return R @ np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])


def slabs(mesh, rng, N):
    def put(X, Y, sz, tilt, lift=0., axis=None):
        g = float(ground_height(np.array([X]), np.array([Y]), N)[0])
        mesh.slab(np.array([X, Y, g + lift]), sz, rot(rng, tilt, axis), ICE, rng)

    def heap(X, Y, size, k, axis):
        """Plates pushed over one another, a big one or two and the crumbs of the rest."""
        for i in range(k):
            s = size * (1.0 if i < 2 else rng.uniform(.18, .55))
            r = size * (.35 if i < 2 else 1.25)
            put(X + rng.normal(0, r * .8), Y + rng.normal(0, r * .55), (s * rng.uniform(1, 1.4), s, .16 * s + .12), rng.uniform(.25, .95), -.06 * s, axis + rng.normal(0, .5))
    a = HEAD + np.pi / 2
    for k in range(26):                              # the great plates, thrust up along the near side
        u = 2.5 + (LEN + .5) * (k + rng.uniform(0, 1)) / 26
        b = float(half(min(u, LEN - .5), 0.)) if u < LEN else 0.
        p = STERN + u * A_FWD - (b + rng.uniform(.6, 1.7)) * A_STB
        s = rng.uniform(1.7, 3.3)
        put(p[0], p[1], (s * rng.uniform(.9, 1.5), s, rng.uniform(.28, .5)), rng.uniform(.55, 1.2), rng.uniform(.0, .5), a + rng.normal(0, .35))
    for k in range(120):                             # and the rubble under them
        u = rng.uniform(1.0, LEN + 4)
        b = float(half(min(u, LEN - .5), 0.)) if u < LEN else 0.
        p = STERN + u * A_FWD - (b + .8 + abs(rng.normal(0, 1.7))) * A_STB
        s = rng.uniform(.35, 1.15)
        put(p[0], p[1], (s * 1.2, s, s * .4), rng.uniform(.2, 1.1), .0)
    for k in range(14):
        p = STERN + rng.uniform(3, LEN) * A_FWD + (4.8 + abs(rng.normal(0, 1.5))) * A_STB
        s = rng.uniform(1.0, 2.2)
        put(p[0], p[1], (s, s * 1.2, .4), rng.uniform(.3, 1.0), .2)
    heap(13.4, 49, 2.3, 14, 1.2)
    heap(18.5, 55, 3.0, 16, 1.0)
    heap(24.5, 60, 3.4, 16, 1.1)
    heap(8.6, 53.5, 2.4, 14, .9)
    heap(-26, 58, 3.0, 18, 1.7)
    heap(-34, 66, 3.6, 18, 1.5)
    heap(-14.5, 31.5, 2.0, 10, 1.9)
    for q in np.linspace(0, 1, 34):                  # the lips of the crack, pushed up in plates
        i = q * (len(CRACK) - 2.4)
        k = int(i)
        p = CRACK[k] + (CRACK[k + 1] - CRACK[k]) * (i - k)
        e = CRACK[k + 1] - CRACK[k]
        e = np.array([-e[1], e[0]]) / np.hypot(*e) * rng.choice([-1, 1])
        s = rng.uniform(.30, .75) if rng.random() < .72 else rng.uniform(.9, 1.7)
        p = p + e * (1.35 + s * .45 + abs(rng.normal(0, .35)))
        put(p[0], p[1], (s * 1.4, s, .15 * s + .10), rng.uniform(.12, .62), .02 * s, rng.uniform(0, 6.3))
    # the plates stood on end against the bow and under the quarter
    for u, off, s, t, l in ((31.5, 2.6, 4.4, 1.05, 1.0), (27.5, 2.2, 3.7, .85, .7), (21.0, 2.0, 3.2, 1.10, .9), (13.0, 1.9, 3.6, .92, .6), (8.0, 2.1, 2.7, 1.12, .5)):
        b = float(half(min(u, LEN - .5), 0.))
        p = STERN + u * A_FWD - (b + off) * A_STB
        put(p[0], p[1], (s * 1.25, s, .55), t, l, HEAD + np.pi / 2 + rng.normal(0, .25))
    # the dark near corner
    for X, Y, s, t, a in ((-11.3, 20.4, 3.0, .62, 1.0), (-8.9, 18.6, 2.0, .55, 1.9), (-12.6, 22.5, 3.2, 1.05, 1.5), (-7.6, 17.6, 1.1, .45, 1.2), (-9.6, 22.0, 1.4, .7, 2.0), (-7.4, 20.2, .8, .6, 1.4), (-6.2, 18.3, .55, .4, 1.4), (-11.0, 26.5, 1.9, .8, 1.7)):
        put(X, Y, (s * 1.3, s, .17 * s + .15), t, .30 * s, a)


def leavings(mesh, N):
    """A cask and a chest, left where they were set down."""
    g = lambda X, Y: float(ground_height(np.array([X]), np.array([Y]), N)[0])
    q = np.linspace(-1, 1, 7)
    X, Y = 8.7, 46.2
    a = np.array([.16, -.05, .98]); c = np.array([X, Y, g(X, Y) + .52])
    mesh.tube(c + q[:, None] * a * .72, .47 - .10 * q ** 2, CARGO, 13)
    mesh.tube(c + np.array([[.70], [.76]]) * a, (.38, .02), CARGO, 13)
    X, Y = 10.7, 47.6
    c = np.array([X, Y, g(X, Y) + .38]); R = rot(np.random.default_rng(5), .14, .4)
    for ax in range(3):
        for sg in (-1, 1):
            o = np.zeros(3); o[ax] = sg
            i, j = [k for k in range(3) if k != ax]
            P = np.zeros((2, 2, 3)); P[..., ax] = sg; P[0, :, i], P[1, :, i], P[:, 0, j], P[:, 1, j] = -1, 1, -1, 1
            mesh.face(P * np.array([.80, .55, .50]) @ R.T + c, CARGO, np.zeros((2, 2, 2)) + .5, R @ o)


def path():
    """The line of footprints, from the ladder at the stern away into the dark."""
    k = np.array([[2.3, 39.8], [3.4, 37.3], [4.9, 34.6], [6.0, 31.6], [6.7, 28.6], [8.1, 25.6], [10.6, 23.2], [14.2, 21.4]])
    t = np.arange(len(k))
    tt = np.linspace(0, len(k) - 1, 800)
    from scipy.interpolate import CubicSpline
    P = CubicSpline(t, k)(tt)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    s = np.arange(0, d[-1], .74)
    X, Y = np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])
    dx, dy = np.gradient(X), np.gradient(Y)
    l = np.hypot(dx, dy)
    side = np.where(np.arange(len(s)) % 2, .17, -.17)
    return X + side * dy / l, Y - side * dx / l, dx / l, dy / l


# ------------------------------------------------------------------ light and colour: the study
def study(rng, N):
    buf = {'iz': np.zeros((H, W)), 'n': np.zeros((H, W, 3)), 'c': np.zeros((H, W, 2)), 'm': np.zeros((H, W), int)}
    ground(buf, N)
    hull, ice = Mesh(), Mesh()
    build_ship(hull, rng)
    slabs(ice, rng, N)
    leavings(ice, N)
    hull.draw(buf)
    ice.draw(buf)
    yy, xx = np.mgrid[0:H, 0:W] + .5
    m = buf['m']
    solid = m > 0
    Y = 1 / np.maximum(buf['iz'], 1 / 900.)
    P = np.stack([(xx - CX) * Y / F, Y, HC - (yy - YH) * Y / F], -1)
    n = buf['n'] / (np.linalg.norm(buf['n'], axis=-1, keepdims=True) + 1e-9)

    # sky
    x, y = xx / W, yy / H
    a = -.22 * (x - .5)
    warp = N[6].fbm(x * 3.1, y * 4.2, 3)
    cl = N[7].fbm(x * 2.6 + .55 * warp + 4, (y + a) * 6.4 + .5 * warp, 5)
    fine = N[1].fbm(x * 8 + warp * 1.4, (y + a) * 20 + warp, 4)
    glow = np.exp(-((x - .31) / .29) ** 2 - ((y - .42) / .25) ** 2)
    glow2 = np.exp(-((x - .40) / .52) ** 2 - ((y - .53) / .12) ** 2)
    top = np.array([.078, .118, .222]); mid = np.array([.16, .26, .39]); pale = np.array([.66, .755, .735])
    t = sm(0, .56, y)[..., None]
    sky = top * (1 - t) + mid * t
    sky = sky + (pale - sky) * np.clip(.82 * glow + .40 * glow2, 0, .95)[..., None]
    dark = (sm(-.16, .50, cl + .26 * fine) * (1 - .55 * glow))[..., None]
    cloud = np.array([.105, .135, .215]) * (1 - .5 * glow[..., None]) + np.array([.24, .30, .36]) * .6 * glow[..., None]
    sky = sky * (1 - .78 * dark) + cloud * .78 * dark
    edge = np.exp(-((cl + .18 * fine + .06) / .11) ** 2)[..., None]
    sky = sky + edge * (.012 + .10 * glow[..., None]) * np.array([.85, 1, .98]) * np.clip(.6 + fine, 0, 1.4)[..., None]
    air = np.array([.215, .295, .37]) + np.array([.20, .20, .16]) * np.clip(glow2 + .3 * glow, 0, 1)[..., None]
    b = (.80 * np.exp(-((y - YH / H - .012) / (.030 + .012 * fine)) ** 2))[..., None]
    sky = sky * (1 - b) + air * b
    srng, stars = np.random.default_rng(77), []
    for i in range(60):                               # a few stars where the cloud is torn
        px, py = srng.integers(20, W - 20), srng.integers(12, 330)
        if dark[py, px, 0] < .32 and glow[py, px] < .6 and not solid[py - 5:py + 6, px - 5:px + 6].any():
            stars.append((px, py, srng.uniform(.25, .75), srng.uniform(1.8, 4.2)))
    skyl = lin(np.clip(sky, 0, 1))

    # shadows, from a plan of heights
    gs = .2
    ox, oy, nx, ny = -40., 10., 400, 400
    gx, gy = np.meshgrid(ox + gs * np.arange(nx), oy + gs * np.arange(ny))
    plan = ground_height(gx, gy, N)
    for M, isship in ((ice, 0), (hull, 1)):
        T = np.concatenate(M.t)
        if isship:
            mm = np.concatenate(M.m)
            T = T[mm == HULL]
        for q in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.34, .33, .33), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)):
            p = q[0] * T[:, 0] + q[1] * T[:, 1] + q[2] * T[:, 2]
            if isship:
                p = p[(p - STERN) @ A_FWD > .9]
            ix, iy = ((p[:, 0] - ox) / gs).round().astype(int), ((p[:, 1] - oy) / gs).round().astype(int)
            ok = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
            np.maximum.at(plan, (iy[ok], ix[ok]), p[ok, 2])
    # fill the deck of the ship
    rel = np.stack([gx - STERN[0], gy - STERN[1]], -1)
    gu, gv = rel @ A_FWD[:2], rel @ A_STB[:2]
    deck = (gu > .9) & (gu < LEN) & (np.abs(gv - .4) < half(np.clip(gu, 0, LEN), 3.))
    plan = np.where(deck, np.maximum(plan, sheer(np.clip(gu, 0, LEN)) - .4), plan)

    lamp = ship(*LAMP)

    def march(p, d, dist, steps, soft):
        lit = np.ones(len(p))
        for s in np.linspace(.03, 1, steps) ** 1.4:
            q = p + d * (dist * s)[:, None]
            hh = ndi.map_coordinates(plan, [(q[:, 1] - oy) / gs, (q[:, 0] - ox) / gs], order=1, mode='constant', cval=-9)
            lit = np.minimum(lit, np.clip(1 - (hh - q[:, 2] - .10) / (soft + .05 * dist * s), 0, 1))
        return lit

    moonlit = np.ones((H, W))
    near = solid & (Y < 85)
    p = P[near] + n[near] * .15
    moonlit[near] = march(p, np.broadcast_to(MOON, p.shape), np.full(len(p), 26.), 44, .35)
    moonlit = np.where(m == SPAR, 1, moonlit)
    to = lamp - P
    dl = np.linalg.norm(to, axis=-1)
    ld = to / dl[..., None]
    lamplit = np.zeros((H, W))
    near = solid & (dl < 34)
    p = P[near] + n[near] * .12
    lamplit[near] = march(p, ld[near], dl[near] * .93, 40, .22)
    lamplit = np.where((m == STERNP) | (m == SPAR) | (m == GILT) | (m == CARGO), 1, lamplit)
    lamplit = np.where(m == HULL, sm(2.0, -.6, buf['c'][..., 0]) * .8, lamplit)

    # colour of things
    c0, c1 = buf['c'][..., 0], buf['c'][..., 1]
    alb = np.zeros((H, W, 3))
    alb[m == SNOW] = (.80, .84, .88)
    k = (m == SNOW) & (Y < 48)
    wet = np.zeros((H, W, 1))
    wet[k, 0] = sm(1.08, .82, crack(c0[k], c1[k], N))
    alb = alb * (1 - wet) + np.array([.085, .150, .190]) * (1 + .35 * N[2].fbm(c0 * .9, c1 * .5, 3))[..., None] * wet
    k = m == ICE
    face = np.clip(n[..., 2], 0, 1)[..., None]
    grain = N[2].fbm(c0 * 1.3 + 5, c1 * 1.3, 3)[..., None]
    alb = np.where(k[..., None], np.array([.36, .60, .66]) * (1.12 + .55 * grain) * (1 - face) + np.array([.82, .86, .89]) * face, alb)
    k = m == HULL
    pl = np.abs(((c1 * 2.6 + .25 * np.sin(c0 * .2)) % 1) - .5)
    wood = np.array([.165, .130, .110]) * (1 + .55 * N[3].fbm(c0 * .5, c1 * 2.6, 3) - .45 * (pl > .44))[..., None]
    sh = sheer(c0) - c1
    band = np.exp(-((sh - 1.05) / .17) ** 2) + np.exp(-((sh - 2.1) / .15) ** 2) + np.exp(-((c1 - 1.6) / .2) ** 2)
    wood = wood * (1 - .35 * np.clip(band, 0, 1)[..., None])
    gilt = (np.exp(-((sh - .55) / .10) ** 2) * (.6 + .4 * np.sin(c0 * 5)) * sm(14, 4, c0))[..., None]
    wood = wood + gilt * np.array([.34, .24, .09])
    port = ((np.abs(((c0 - 7.2) % 3.1) - 1.55) < .42) & (np.abs(sh - 1.6) < .33) & (c0 > 8) & (c0 < 27))[..., None]
    wood = np.where(port, wood * .45 + np.array([.05, .012, .01]), wood)
    run = N[5].fbm(c0 * 1.7, c1 * .9, 4)
    frost = np.clip(np.exp(-((sh - .80) / .10) ** 2) + np.exp(-((sh - 1.88) / .09) ** 2) + np.exp(-((c1 - 1.85) / .10) ** 2) + sm(.25, 1.1, run * .8 + .8 * sm(2.0, .0, c1) + .35 * np.exp(-np.maximum(sh - 1.9, 0) / .5) - .1), 0, 1)
    wood = wood * (1 - .62 * frost[..., None]) + np.array([.52, .60, .66]) * .62 * frost[..., None]
    alb = np.where(k[..., None], wood, alb)
    k = m == STERNP                                   # the stern board: planks, windows, carving
    b = np.array([.17, .10, .07]) * (1 + .4 * N[3].fbm(c0 * 2, c1 * 3, 3))[..., None]
    win = (np.abs(((c0 + 2.6) % 1.3) - .65) < .43) & (np.abs(c1 - 5.0) < .62) & (np.abs(c0) < 2.62)
    mull = (np.abs(((c0 + 2.6) % .433) - .216) > .185) | (np.abs(((c1 - 4.38) % .42) - .21) > .175)
    sr, sa = np.hypot(c0, c1 - 7.25), np.arctan2(c1 - 7.25, c0)
    star = .9 * np.exp(-(sr / .20) ** 4) + .75 * np.exp(-((sr - .47) / .075) ** 2) * (.55 + .45 * np.cos(sa * 14)) + .9 * np.exp(-((sr - .88) / .085) ** 2) \
        + .75 * np.exp(-((c1 - 6.85 - .25 * np.cos(c0 * 3.6)) / .09) ** 2) * (np.abs(c0) > 1.05)
    carve = np.exp(-((c1 - 3.95) / .16) ** 2) + np.exp(-((c1 - 6.15) / .20) ** 2) + star \
        + np.exp(-((np.abs(c0) - 2.95) / .17) ** 2) * (.6 + .4 * np.sin(c1 * 7))
    b = b + np.clip(carve, 0, 1)[..., None] * np.array([.42, .29, .11]) * (.7 + .5 * N[2].fbm(c0 * 4, c1 * 4, 2))[..., None]
    b = np.where(win[..., None], np.where(mull[..., None], np.array([.26, .19, .10]), np.array([.06, .085, .11])), b)
    fr = .8 * sm(.45, 1.0, N[5].fbm(c0 * 1.3, c1 * 1.3, 4) + .6 * sm(3, 1, c1) + .5 * np.exp(-((c1 - 6.42) / .1) ** 2) + .5 * np.exp(-((c1 - 4.3) / .09) ** 2))[..., None]
    b = b * (1 - .55 * fr) + np.array([.55, .60, .62]) * .55 * fr
    alb = np.where(k[..., None], b, alb)
    k = m == GILT
    gd = np.array([.44, .31, .115]) * (.75 + .55 * N[2].fbm(c0 * 3.2, c1 * .9, 3) + .25 * np.sin(c0 * 9))[..., None]
    sn = sm(.45, .8, n[..., 2])[..., None]
    alb = np.where(k[..., None], np.clip(gd, .05, 1) * (1 - sn) + np.array([.8, .85, .88]) * sn, alb)
    k = m == CARGO
    sn = sm(.45, .85, n[..., 2])[..., None]
    alb = np.where(k[..., None], np.array([.36, .20, .11]) * (1 - .6 * np.exp(-((np.abs(c0 - .72) - .38) / .055) ** 2))[..., None] * (1 - sn) + np.array([.8, .84, .88]) * sn, alb)
    k = m == SPAR
    up = sm(-.1, .6, n[..., 2] - .45 * n[..., 0])[..., None]
    fz = np.clip((P[..., 2] - 4) / 14, 0, 1)[..., None]
    sp = np.array([.15, .115, .09]) * (1 - .85 * up) + np.array([.80, .86, .88]) * .85 * up
    alb = np.where(k[..., None], sp * (.75 + .45 * fz), alb)
    # snow on whatever looks upward
    cap = (sm(.5, .85, n[..., 2]) * ((m == HULL) | (m == STERNP)))[..., None]
    alb = alb * (1 - cap) + np.array([.8, .85, .88]) * cap

    k = (m == ICE) & (Y < 80)
    hg = P[..., 2][k] - ground_height(P[..., 0][k], P[..., 1][k], N)
    w = sm(.55, .0, hg + .35 * N[1].fbm(P[..., 0][k] * 1.6, P[..., 1][k] * 1.6 + P[..., 2][k], 3))[:, None] * .85
    n[k] = n[k] * (1 - w) + np.array([-.1, -.12, .98]) * w
    alb[k] = alb[k] * (1 - w) + np.array([.80, .84, .88]) * w
    # light on them
    amb = np.array([.030, .062, .128]) * (.62 + .38 * n[..., 2:3]) + np.array([.030, .044, .056]) * np.clip(-n[..., 0:1] * .7 + n[..., 1:2] * .5, 0, 1)
    # drift lying over the feet of the broken plates
    nm = np.clip((n * MOON).sum(-1), 0, 1)
    back = np.clip(n[..., 2] * .6 + .1, 0, 1) * .3
    moon = (nm + back) * moonlit
    patch = 1.75 * np.exp(-((x - .16) / .26) ** 2 - ((y - .655) / .075) ** 2) + .55 * np.exp(-((x - .90) / .16) ** 2 - ((y - .625) / .045) ** 2) \
        + 1.15 * np.exp(-((x - .30) / .22) ** 2 - ((y - .845 - .06 * (x - .3)) / .042) ** 2) + .55 * np.exp(-((x - .22) / .20) ** 2 - ((y - .935) / .040) ** 2) \
        + .55 * np.exp(-((x - .90) / .06) ** 2 - ((y - .525) / .035) ** 2)
    patch = .17 + patch * np.clip(.95 + .8 * N[6].fbm(x * 4 + 2, y * 13, 3), .15, 1.6)
    patch = np.where((m == HULL) | (m == SPAR) | (m == STERNP), .95, patch)
    patch = np.where(m == ICE, np.maximum(patch * .9, .72), patch)
    moon = moon * np.where(solid, patch, 1)
    amb = amb * np.where(m == ICE, 1.55, 1)[..., None]                    # light goes some way into ice
    L = amb + moon[..., None] * np.array([.29, .43, .54]) * .95
    nl = np.clip((n * ld).sum(-1) * .85 + .15, 0, 1)
    nl = np.where(m == SPAR, .25 + .75 * nl, nl)
    warm = np.clip(nl * lamplit * 225 / (dl ** 2 + 30), 0, 2.5) * np.where(m == SPAR, .55, 1)
    warm = warm * np.exp(-np.maximum(dl - 9, 0) / 4.2)
    L = L + warm[..., None] * np.array([1.0, .55, .19])
    L = L * np.where(((m == HULL) & (n[..., 2] < .55))[..., None], np.array([1.45, 1.6, 1.75]), 1)            # the snow throws some light up on it
    near_snow = (m == SNOW) & (Y < 40)                                      # drifts in the foreground, carved a little deeper
    cut = np.clip(1.04 + .75 * (n * np.array([-.80, .52, 0])).sum(-1), .66, 1.5)
    L = np.where(near_snow[..., None], L * cut[..., None] + np.array([.0, .010, .034]), L)
    col = alb * L
    # black water with a skin on it: it holds a little of the sky
    col = col + wet * np.array([.030, .055, .062]) * np.clip(.45 + 1.1 * N[6].fbm(c0 * .8, c1 * .35, 3), 0, 1.4)[..., None] * (1 - np.clip(warm, 0, 1))[..., None]
    # cold air between
    fog = (1 - np.exp(-np.maximum(Y - 34, 0) / 150)) * solid
    low = np.exp(-np.maximum(P[..., 2], 0) / 5.0)
    fog = np.clip(fog * (.55 + .6 * low), 0, .86)
    mist = lin(np.array([.20, .28, .36])) + (glow2 + .4 * glow)[..., None] * lin([.42, .50, .52])
    col = col * (1 - fog[..., None]) + mist * fog[..., None]
    img = np.where(solid[..., None], col, skyl)
    # a haze of light round the lantern
    lx, ly = project(lamp)
    r = np.hypot(xx - lx, (yy - ly) * 1.05)
    halo = .45 * np.exp(-r / 26) + .125 * np.exp(-r / 80) + .020 * np.exp(-r / 210)
    img = img + halo[..., None] * np.array([1.0, .56, .22])
    # the near ground sinks into the dark, and the right with it
    v = 1 - .50 * sm(.80, 1.04, y) * (1 - .55 * np.exp(-((x - .60) / .18) ** 2)) - .40 * sm(.74, 1.04, x) * sm(.5, .75, y)
    v = v * (1 - (.62 - .45 * np.clip(n[..., 2], 0, 1)) * (m == ICE) * np.exp(-((x + .02) / .17) ** 2 - ((y - .93) / .20) ** 2))
    img = img * v[..., None] * (1 + .30 * (m == ICE) * N[3].fbm(c0 * 2.2 + 3, c1 * 2.2, 4))[..., None]
    info = dict(m=m, P=P, n=n, Y=Y, lamp=(lx, ly), dl=dl, warm=warm, buf=buf, glow=glow, cl=cl, moon=moon, lx=lx, ly=ly, stars=stars)
    mx = img.max(-1, keepdims=True)
    img = img * np.where(mx > .5, (.5 + .46 * (1 - np.exp(-(mx - .5) / .46))) / np.maximum(mx, 1e-6), 1)
    out = srgb(img)
    out = out + .16 * (out - .33) * np.clip(out / .12, 0, 1)              # a little more depth
    return np.clip(out, .03, 1), info


def prints(img, info, N):
    """Footprints: a shadowed hollow with a lit far lip, pressed into the study."""
    X, Y, dx, dy = path()
    S = 3
    dark, lip = (Image.new('L', (W * S, H * S)) for _ in range(2))
    dd, dlip = ImageDraw.Draw(dark), ImageDraw.Draw(lip)
    th = np.linspace(0, 2 * np.pi, 18)
    z = ground_height(X, Y, N)
    prng = np.random.default_rng(8)
    X, Y = X + prng.normal(0, .035, len(X)), Y + prng.normal(0, .06, len(X))
    for i in range(len(X)):
        a, b = .29 * prng.uniform(.85, 1.2), .15 * prng.uniform(.85, 1.15)
        jt = prng.normal(0, .22); dx[i], dy[i] = dx[i] * np.cos(jt) - dy[i] * np.sin(jt), dx[i] * np.sin(jt) + dy[i] * np.cos(jt)
        ex, ey = np.cos(th) * a, np.sin(th) * b
        for d, off, g in ((dlip, -.13, 1.32), (dd, 0, 1.0)):
            px = X[i] + (ex * dx[i] - ey * dy[i]) * g
            py = Y[i] + (ex * dy[i] + ey * dx[i]) * g * 1.25 - off
            q = project(np.stack([px, py, np.full(18, z[i])], -1)) * S
            d.polygon([tuple(p) for p in q], fill=255)
    f = lambda im: np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255
    d, l = f(dark), f(lip)
    l = np.clip(l - d, 0, 1)
    warm = np.clip(info['warm'] * 1.3, 0, 1)[..., None]
    img = img + l[..., None] * (np.array([.10, .12, .13]) * (1 - warm) + np.array([.14, .11, .05]) * warm)
    img = img * (1 - .58 * d[..., None]) + d[..., None] * .58 * (np.array([.055, .085, .150]) * (1 - warm) + np.array([.24, .13, .07]) * warm)
    return np.clip(img, 0, 1), d, l


def late_prints(can, info, d, l):
    """The prints again, put in last with the point of the brush."""
    yy, xx = np.mgrid[0:H, 0:W]
    warm = np.clip(info['warm'] * 1.3, 0, 1)[..., None]
    fade = (1 - .45 * sm(1000, 1330, xx))[..., None]
    a = d[..., None] * .62 * fade
    can[:] = can * (1 - a) + (np.array([.075, .110, .185]) * (1 - warm) + np.array([.27, .145, .085]) * warm) * a
    a = l[..., None] * .34 * fade
    can[:] = can * (1 - a) + (np.array([.44, .52, .58]) * (1 - warm) + np.array([.98, .80, .52]) * warm) * a


# ------------------------------------------------------------------ the brush
def stamps(rng, ln, wd, nth=36, nvar=4):
    R = int(np.ceil(ln / 2 + wd / 2 + 2))
    g = np.arange(-R, R + 1)
    gx, gy = np.meshgrid(g, g)
    out = []
    for v in range(nvar):
        nb = max(5, int(wd * .9))
        br = ndi.gaussian_filter1d(rng.normal(0, 1, nb + 8), .7)
        br = br / br.std()
        ends = ndi.gaussian_filter1d(rng.uniform(-.28, .10, nb + 8), .8)
        ends0 = ndi.gaussian_filter1d(rng.uniform(-.10, .06, nb + 8), .8)
        bend = rng.uniform(-.55, .55)
        row = []
        for k in range(nth):
            th = np.pi * 2 * k / nth
            s = (gx * np.cos(th) + gy * np.sin(th)) / (ln / 2)
            t = (-gx * np.sin(th) + gy * np.cos(th)) / (wd / 2)
            t = t - bend * (s * s - .35)
            bi = (np.clip(t, -1.2, 1.2) + 1) / 2 * (nb - 1) + 4
            bt = np.interp(bi, np.arange(nb + 8), br)
            e1 = 1 + np.interp(bi, np.arange(nb + 8), ends)
            e0 = -1 - np.interp(bi, np.arange(nb + 8), ends0)
            soft = 2.2 / ln
            al = np.clip((e1 - s) / (soft * 3), 0, 1) * np.clip((s - e0) / soft, 0, 1) * np.clip((1.0 - np.abs(t)) * wd / 2 / (1.0 + .11 * wd), 0, 1)
            al = al * np.clip(1.06 + .22 * bt - .38 * sm(-.1, 1, s), 0, 1)
            ridge = .55 * bt + .9 * sm(.55, .95, np.abs(t)) + .5 * sm(.6, 1.0, s)
            row.append((al.astype(np.float32), bt.astype(np.float32) * al.astype(np.float32), ridge.astype(np.float32)))
        out.append(row)
    return R, out


def paint_layer(can, hgt, ref, theta, ln, wd, pts, rng, op=.9, vary=.05, hue=.02, thick=1.0):
    R, st = stamps(rng, ln, wd)
    nth = len(st[0])
    xi, yi = np.clip(pts[:, 0].astype(int), 0, W - 1), np.clip(pts[:, 1].astype(int), 0, H - 1)
    c = ref[yi, xi] * (1 + rng.normal(0, vary, len(pts)))[:, None] + rng.normal(0, hue, (len(pts), 3)) * (.35 + ref[yi, xi].mean(1, keepdims=True))
    c = np.clip(c, 0.02, 1).astype(np.float32)
    lum = c.mean(1)
    th = theta[yi, xi] + rng.normal(0, .17, len(pts)) + np.pi * (rng.random(len(pts)) < .5)
    ki = np.round(th / (2 * np.pi) * nth).astype(int) % nth
    va = rng.integers(0, len(st), len(pts))
    ops = op * rng.uniform(.72, 1.05, len(pts))
    bm = .018 + .034 * rng.random(len(pts))
    for i in range(len(pts)):
        al, bt, rd = st[va[i]][ki[i]]
        x0, y0 = xi[i] - R, yi[i] - R
        x1, y1 = x0 + 2 * R + 1, y0 + 2 * R + 1
        sx0, sy0 = max(0, -x0), max(0, -y0)
        sx1, sy1 = 2 * R + 1 - max(0, x1 - W), 2 * R + 1 - max(0, y1 - H)
        s = (slice(sy0, sy1), slice(sx0, sx1))
        d = (slice(max(0, y0), min(H, y1)), slice(max(0, x0), min(W, x1)))
        a = al[s] * ops[i]
        reg = can[d]
        reg += (c[i] - reg) * a[..., None] + (bt[s] * (bm[i] * (.25 + lum[i])))[..., None]
        hr = hgt[d]
        hr += (rd[s] * (thick * (.25 + 1.5 * lum[i])) - hr) * a


def jgrid(rng, sp):
    gx, gy = np.meshgrid(np.arange(sp / 2, W + sp / 2, sp), np.arange(sp / 2, H + sp / 2, sp))
    p = np.stack([gx.ravel(), gy.ravel()], -1) + rng.uniform(-sp * .6, sp * .6, (gx.size, 2))
    p[:, 0] = np.clip(p[:, 0], 0, W - 1); p[:, 1] = np.clip(p[:, 1], 0, H - 1)
    return p[rng.permutation(len(p))]


def directions(ref, info, N):
    """Which way the brush goes: along the forms, with the wind in the sky, with the planks on the ship."""
    g = ref.mean(-1)
    g = ndi.gaussian_filter(g, 2.2)
    gx, gy = ndi.sobel(g, 1), ndi.sobel(g, 0)
    a, b, c = (ndi.gaussian_filter(q, 6) for q in (gx * gx, gy * gy, gx * gy))
    ex, ey = a - b, 2 * c                               # doubled angle of the gradient
    yy, xx = np.mgrid[0:H, 0:W]
    m = info['m']
    base = -.22 + .55 * N[6].fbm(xx / W * 3 + 1, yy / H * 4, 2)                     # sky
    n = info['n']
    slope = np.where(m == SNOW, np.clip(-n[..., 0] * 1.6, -.6, .6) * .8, 0)
    base = np.where(m == SNOW, slope + .10 * N[4].fbm(xx / 90., yy / 40., 2), base)
    a0 = project(ship(8., -4.2, 3.)); a1 = project(ship(22., -4.2, 3.2))
    hd = np.arctan2(a1[1] - a0[1], a1[0] - a0[0])
    base = np.where(m == HULL, hd, base)
    base = np.where(m == STERNP, 1.45, base)
    base = np.where(m == SPAR, 1.75, base)
    base = np.where(m == GILT, 1.2, base)
    w = np.select([m == 0, m == SNOW, m == HULL, m == STERNP, m == SPAR, m == ICE, m == GILT, m == CARGO], [.012, .010, .05, .01, .0002, .0002, .0002, .0002])
    X, Yv = -ex + w * np.cos(2 * base), -ey + w * np.sin(2 * base)
    X, Yv = ndi.gaussian_filter(X, 1.5), ndi.gaussian_filter(Yv, 1.5)
    return .5 * np.arctan2(Yv, X)


# ------------------------------------------------------------------ the picture
def paint(variant=0):
    rng = np.random.default_rng(1741)
    N = [Noise(100 + i) for i in range(9)]
    st, info = study(rng, N)
    st, fd, fl = prints(st, info, N)
    m = info['m']
    yy, xx = np.mgrid[0:H, 0:W]
    ref = st.astype(np.float32)
    theta = directions(ref, info, N)
    bl = lambda s: ndi.gaussian_filter(ref, (s, s, 0))
    # a warm brown ground, thinly covered
    can = (bl(14) * .72 + np.array([.20, .145, .105]) * .28).astype(np.float32)
    hgt = np.zeros((H, W), np.float32)
    r1, r2, r3, r4 = bl(9), bl(4), bl(2), bl(.9)
    detail = ndi.gaussian_filter(np.abs(ref - r1).mean(-1), 4)
    shipm = ndi.gaussian_filter(((m == HULL) | (m == STERNP) | (m == SPAR) | (m == GILT) | (m == CARGO)).astype(np.float32), 3)
    p = jgrid(rng, 19); paint_layer(can, hgt, r1, theta, 104, 30, p, rng, .90, .055, .012, .8)
    p = jgrid(rng, 11.5)
    keep = (rng.random(len(p)) < .85) & (shipm[p[:, 1].astype(int), p[:, 0].astype(int)] < .6)
    paint_layer(can, hgt, r2, theta, 66, 17, p[keep], rng, .80, .055, .011, .9)
    k = .55 * np.clip(1 - 2.2 * can.mean(-1, keepdims=True), .1, 1)            # wet paint dragged together in the darks
    can[:] = can * (1 - k) + ndi.gaussian_filter(can, (3, 3, 0)) * k

    def refine(ref_, sp, ln, wd, lo, hi, keepmin, vary, hue, thick, op=.88):
        p = jgrid(rng, sp)
        err = ndi.gaussian_filter(np.abs(can - ref_).mean(-1), 1.2)
        q = err[p[:, 1].astype(int), p[:, 0].astype(int)] / (.06 + ref_.mean(-1)[p[:, 1].astype(int), p[:, 0].astype(int)] * .6)
        p = p[rng.random(len(p)) < np.maximum(sm(lo, hi, q), keepmin)]
        h = len(p) // 2                                  # short fat touches and long thin ones
        paint_layer(can, hgt, ref_, theta, ln * .72, wd * 1.15, p[:h], rng, op, vary, hue, thick)
        paint_layer(can, hgt, ref_, theta, ln * 1.3, wd * .85, p[h:], rng, op, vary, hue, thick)
        return len(p)
    refine(r3, 7.5, 38, 9, .06, .28, .10, .055, .011, 1.0, .82)
    calm = np.clip(1 - 9 * ndi.gaussian_filter(np.abs(r4 - r1).mean(-1), 5), 0, 1) * (1 - shipm)
    calm = (calm * np.clip(.42 + .22 * (m == 0) + .5 * N[8].fbm(xx / 170., yy / 90., 3), .05, .92))[..., None]
    can[:] = can * (1 - calm) + ndi.gaussian_filter(can, (3.4, 3.4, 0)) * calm
    hgt[:] = hgt * (1 - .5 * calm[..., 0])
    refine(r4, 5, 22, 5.6, .07, .28, .01, .045, .009, .9, .85)
    refine(ref, 3.6, 12, 3.4, .10, .32, .0, .04, .007, .7, .9)
    refine(ref, 2.6, 7, 2.4, .16, .40, .0, .03, .006, .5, .95)
    e = ndi.gaussian_filter((m == ICE).astype(np.float32), 2.5)                # the broken edges once more, with a small firm brush
    for sp, ln, wd in ((4.2, 17, 4.6), (2.9, 9, 2.8)):
        p = jgrid(rng, sp)
        p = p[rng.random(len(p)) < e[p[:, 1].astype(int), p[:, 0].astype(int)] * .8]
        paint_layer(can, hgt, ref, theta, ln, wd, p, rng, .85, .05, .010, .8)
    k = (ndi.gaussian_filter(((m == STERNP) | (m == GILT)).astype(np.float32), 1.5) * .55 + shipm * .30 + .42 * ndi.gaussian_filter((m == ICE).astype(np.float32), 1.5))[..., None]
    can[:] = can * (1 - k) + bl(.65) * k

    late_prints(can, info, fd, fl)
    rig(can, hgt, info, rng, N)
    for px, py, a, r in info['stars']:
        sl = (slice(py - 5, py + 6), slice(px - 5, px + 6))
        g = a * np.exp(-((xx[sl] - px) ** 2 + (yy[sl] - py) ** 2 * 1.3) / r)[..., None]
        can[sl] = can[sl] * (1 - g) + np.array([.80, .86, .84]) * g
    lantern(can, hgt, info, rng)

    # light raking over the thick paint
    hh = ndi.gaussian_filter(hgt, .7)
    rel = -(ndi.sobel(hh, 1) + ndi.sobel(hh, 0)) / 8
    rel = np.clip(rel, -.5, .5)
    lum = can.mean(-1)
    out = can * (1 + (.05 + .18 * sm(.30, .62, lum))[..., None] * rel[..., None]) + (.05 * np.clip(rel, 0, 1) * (.3 + lum))[..., None]
    return age(np.clip(out, 0, 1), hgt, rng, N)


def rig(can, hgt, info, rng, N):
    S = 3
    lay = {k: Image.new('L', (W * S, H * S)) for k in ('rope', 'fur')}
    dr = {k: ImageDraw.Draw(v) for k, v in lay.items()}
    iz = info['buf']['iz']
    for pts, wd, fr, oz in ropes(rng):
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        n = max(3, int(d[-1] / 7))
        s = np.linspace(0, d[-1], n)
        px, py = np.interp(s, d, pts[:, 0]), np.interp(s, d, pts[:, 1])
        load = np.clip(ndi.gaussian_filter1d(rng.normal(.85, .55, n), 1.3), .25, 1.15)
        zz = np.interp(s, d, oz)
        cx, cy = np.clip(px.astype(int), 0, W - 1), np.clip(py.astype(int), 0, H - 1)
        seen = iz[cy, cx] < zz * 1.012
        for i in range(n - 1):
            if not (seen[i] and seen[i + 1]):
                continue
            f = int(255 * min(1, load[i]))
            q = [(px[i] * S, py[i] * S), (px[i + 1] * S, py[i + 1] * S)]
            dr['rope'].line(q, fill=f, width=int(round(wd * S)))
            g = fr * load[i]
            if g > .35:
                w2 = wd * (.55 + .75 * g)
                q = [(x, y - wd * S * .45) for x, y in q]
                dr['fur'].line(q, fill=int(255 * min(1, g)), width=max(1, int(round(w2 * S * .8))))
    f = lambda im: np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255
    rope, fur = f(lay['rope']), f(lay['fur'])
    yy, xx = np.mgrid[0:H, 0:W]
    m = info['m']
    r = np.hypot(xx - info['lx'], yy - info['ly'])
    warm = np.exp(-r / 120)[..., None]
    brk = np.clip(.75 + .6 * N[2].fbm(xx / 23., yy / 23., 3), .15, 1)
    up = sm(YH - 40, 160, yy)
    body = np.array([.115, .125, .165]) * (1 - warm) + np.array([.34, .20, .10]) * warm
    pale = np.array([.60, .69, .70]) * (.70 + .30 * up)[..., None] * (1 - .7 * warm) + np.array([.95, .70, .40]) * .75 * warm
    over = np.where(m == 0, 1.0, .75)
    a = (rope * .80 * over)[..., None]
    can[:] = can * (1 - a) + body * a
    a = (fur * brk * (.42 + .46 * up) * over)[..., None]
    can[:] = can * (1 - a) + pale * a
    hgt += 1.3 * fur * brk
    # icicles from the rail, the channels and the yards
    ic = Image.new('L', (W * S, H * S)); d = ImageDraw.Draw(ic)
    def drip(P, k, lo, hi):
        for j in range(k):
            q = project(P(rng.uniform(0, 1)))
            l = rng.uniform(lo, hi) * rng.random() ** .6
            d.polygon([((q[0] - 1.3) * S, q[1] * S), ((q[0] + 1.3) * S, q[1] * S), (q[0] * S, (q[1] + l) * S)], fill=int(rng.uniform(130, 255)))
    drip(lambda s: ship(LEN - 1.5 + s * 11, 0, 6.35 + s * 4.6), 26, 6, 22)
    for mu, _, _ in MASTS:
        drip(lambda s: ship(mu - 2.6 + 3.4 * s, -(half(mu, sheer(mu) - .5) + .5), sheer(mu) - .7), 18, 6, 24)
    drip(lambda s: ship(-.75, (s * 2 - 1) * 2.9, 3.8), 20, 5, 20)
    for mu, z, ln, tilt, br in YARDS:
        drip(lambda s: ship(mu + .5 + (s * 2 - 1) * ln / 2 * np.sin(br), (s * 2 - 1) * ln / 2 * np.cos(tilt), z - .15 + (s * 2 - 1) * ln / 2 * np.sin(tilt)), int(ln * 1.3), 4, 15)
    a = (f(ic) * .62)[..., None]
    can[:] = can * (1 - a) + (np.array([.50, .60, .64]) * (1 - warm) + np.array([.98, .74, .42]) * warm) * a
    # the ladder over the quarter, down to where the footprints begin
    ld = Image.new('L', (W * S, H * S)); d = ImageDraw.Draw(ld)
    tp = [ship(-.9, v, 6.9) for v in (-2.75, -2.15)]
    bt = [np.array([2.2 + e, 40.6, .1]) for e in (-.25, .3)]
    A = [project(q) for q in tp]; B = [project(q) for q in bt]
    sw = lambda t: 5 * np.sin(t * np.pi) + 1.5 * np.sin(t * 9)
    tt = np.linspace(0, 1, 16)
    R0 = [A[0] + (B[0] - A[0]) * t + (sw(t), 0) for t in tt]; R1 = [A[1] + (B[1] - A[1]) * t + (sw(t + .02), 0) for t in tt]
    for R in (R0, R1):
        d.line([tuple(q * S) for q in R], fill=230, width=4)
    for q0, q1 in zip(R0[1:], R1[1:]):
        d.line([tuple((q0 + (-1, rng.uniform(-1, 1))) * S), tuple((q1 + (1, rng.uniform(-1, 1.5))) * S)], fill=int(rng.uniform(170, 255)), width=5)
    k = f(ld)
    sh = np.roll(k, (3, -4), (0, 1))[..., None]
    can[:] = can * (1 - .45 * sh)
    a = (k * .80)[..., None]
    can[:] = can * (1 - a) + np.array([.60, .43, .26]) * a


def lantern(can, hgt, info, rng):
    lx, ly = info['lamp']
    S = 4
    h = 21.0                                            # half its height in pixels
    img = Image.new('RGBA', (W, H))
    x0, y0, w, hh = int(lx) - 40, int(ly) - 50, 80, 110
    im = Image.new('RGBA', (w * S, hh * S)); d = ImageDraw.Draw(im)
    c = lambda x, y: ((lx - x0 + x + (y * -.12)) * S, (ly - y0 + y) * S)
    poly = lambda pts, col: d.polygon([c(*p) for p in pts], fill=tuple(int(255 * q) for q in col))
    iron = (.15, .095, .065, 1); gold = (.50, .34, .14, 1)
    d.line([c(0, h), c(1, h + 8), c(-6, h + 16), c(-4, h + 30)], fill=(44, 30, 22, 255), width=4 * S)
    prof = [(7.5, h), (12.5, h * .15), (11.5, -h * .42)]
    body = [(a, b) for a, b in prof] + [(-a, b) for a, b in prof[::-1]]
    poly(body, (1, .76, .36, 1))
    poly([(a * .66, b * .9) for a, b in body], (1, .90, .58, 1))
    d.ellipse([c(-4.4, -h * .30), c(5.2, h * .62)], fill=(255, 250, 222, 255))
    for t in (-1, -.36, .36, 1):
        d.line([c(a * t, b) for a, b in prof], fill=(84, 50, 26, 255 if abs(t) > .9 else 150), width=int(1.7 * S))
    d.line([c(-12.5, h * .15), c(12.5, h * .15)], fill=(96, 58, 28, 120), width=S)
    poly([(-9.5, h + 3), (9.5, h + 3), (8.5, h - 1), (-8.5, h - 1)], gold)
    poly([(-13.5, -h * .38), (13.5, -h * .38), (11.5, -h * .58), (7.5, -h * .84), (3, -h * .98), (-3, -h * .98), (-7.5, -h * .84), (-11.5, -h * .58)], iron)
    poly([(-13.5, -h * .36), (13.5, -h * .36), (13, -h * .46), (-13, -h * .46)], gold)
    poly([(-3, -h * .96), (3, -h * .96), (1.2, -h * 1.22), (-1.2, -h * 1.22)], gold)
    poly([(-12, -h * .56), (1, -h * .74), (0, -h * .97), (-3, -h * .98), (-7.5, -h * .86)], (.58, .62, .62, .85))
    a = np.asarray(im.resize((w, hh), Image.BOX), np.float32) / 255
    d2 = can[y0:y0 + hh, x0:x0 + w]
    d2[:] = d2 * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot(xx - lx, yy - ly)
    k = (.30 * np.exp(-r / 20) + .07 * np.exp(-r / 60))[..., None]
    can[:] = 1 - (1 - can) * (1 - k * np.array([1, .70, .34]))


# ------------------------------------------------------------------ three hundred years
def age(img, hgt, rng, N):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = xx / W, yy / H
    lum = img.mean(-1)
    # varnish: browner and thicker towards the corners, uneven where it ran
    e = np.hypot((x - .5) * 1.75, (y - .5) * 1.75)
    v = np.clip(.22 + .68 * sm(.50, 1.20, e) + .14 * N[8].fbm(x * 4, y * 3, 4), 0, 1)[..., None]
    tint = 1 - v * (1 - np.array([1.0, .885, .640]))
    out = img * tint + v * np.array([.072, .044, .008]) * (1 - lum[..., None])
    out = out * (1 - .16 * sm(.62, 1.3, e))[..., None]
    # cracks: a wandering net, finer where the paint is thick and light
    wx = 8 * N[0].fbm(x * 40, y * 30, 3); wy = 8 * N[3].fbm(x * 40, y * 30, 3)
    thick = np.clip(.18 + 1.25 * ndi.gaussian_filter(lum, 7) + .30 * N[4].fbm(x * 5, y * 4, 3), 0, 1)
    crack = np.zeros((H, W), np.float32)
    q = np.stack([(xx + wx).ravel(), (yy + wy).ravel()], -1)
    for cell, wid, lo, hi, amt in ((34, .50, .25, .62, .54), (16, .42, .48, .85, .46)):
        n = int(W * H / cell ** 2)
        P = rng.uniform(-20, 1, (n, 2)) * 0 + rng.uniform(0, 1, (n, 2)) * [W + 40, H + 40] - 20
        dd, _ = cKDTree(P).query(q, k=2)
        ed = (dd[:, 1] - dd[:, 0]).reshape(H, W).astype(np.float32)
        gate = sm(lo, hi, thick) * np.clip(.65 + .9 * N[5].fbm(x * 13 + cell, y * 10, 3), 0, 1)
        crack = np.maximum(crack, np.exp(-(ed / wid) ** 2 * .7) * gate * amt)
    lift = np.roll(crack, (1, 1), (0, 1)) * (1 - crack)
    out = out * (1 - .50 * crack[..., None]) + np.array([.055, .038, .022]) * .5 * crack[..., None]
    out = out * (1 + .10 * lift[..., None])
    # the weave of the canvas, hardly there; dust and grime along the foot
    weave = (np.sin(xx * 2 * np.pi / 3.3) * np.sin(yy * 2 * np.pi / 3.3))
    out = out * (1 + .012 * weave)[..., None]
    gr = (sm(.90, 1.0, y) * np.clip(.55 + .7 * N[7].fbm(x * 9, y * 5, 4), 0, 1))[..., None]
    out = out * (1 - .28 * gr) + np.array([.075, .058, .040]) * .28 * gr
    return np.clip(out, 0, 1).astype(np.float64)


if __name__ == '__main__':
    import sys, os, time
    out = sys.argv[1] if len(sys.argv) > 1 else 'iceship.png'
    t0 = time.time()
    a = paint(0)
    lum = a @ np.array([.2126, .7152, .0722])
    print('%.1f s  mean %.3f  luma %.3f  >.55 %.3f  <.05 %.3f' % (time.time() - t0, a.mean(), lum.mean(), (lum > .55).mean(), (lum < .05).mean()))
    im = Image.fromarray((a * 255 + .5).astype(np.uint8))
    im.save(out)
    im.resize((W // 2, H // 2), Image.LANCZOS).save(os.path.splitext(out)[0] + '_half.png')
