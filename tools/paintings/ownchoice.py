"""A lamplit passage at night, its red curtain held aside by nobody; snow has blown in at the open door, and no foot has marked it."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

TITLE = 'Nobody at the Door'
FRAME = 'plain worn'
VARIANTS = 1

W, H = 1000, 1360
S = 1                                   # the study is made at 1/S size
F, CX, CY = 1000.0, 505.0, 682.0        # lens, vanishing point (full size pixels)
EYE = np.array([0.22, 1.65, 0.0], np.float32)
A0, A1 = 3.6, 4.1                       # near wall
B0, B1 = 6.4, 6.85                      # second wall
END = 12.4                              # far wall
CUR = 6.30                              # the curtain hangs here
LAMP = np.array([0.52, 2.86, 8.7], np.float32)
MOON = np.array([0.52, -0.34, 0.74], np.float32)      # comes in at the open door, behind whoever is looking


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Noise:
    """Tileable soft noise, looked up by world position."""
    def __init__(self, rng, n=512):
        self.n = n
        self.t = []
        for s in (1.2, 3.0, 8.0):
            g = ndi.gaussian_filter(rng.standard_normal((n, n)), s, mode='wrap')
            self.t.append((g / g.std()).astype(np.float32))

    def __call__(self, u, v, k=1, scale=40.0):
        a = (u * scale).astype(np.int64) % self.n
        b = (v * scale).astype(np.int64) % self.n
        return self.t[k][b, a]

    def soft(self, u, v, k=1, scale=40.0):
        """The same, but without steps between one cell and the next."""
        u, v = u * scale, v * scale
        a, b = np.floor(u), np.floor(v)
        fu, fv = u - a, v - b
        a, b = a.astype(np.int64) % self.n, b.astype(np.int64) % self.n
        a1, b1, t = (a + 1) % self.n, (b + 1) % self.n, self.t[k]
        return ((t[b, a] * (1 - fu) + t[b, a1] * fu) * (1 - fv) + (t[b1, a] * (1 - fu) + t[b1, a1] * fu) * fv).astype(np.float32)


# ---------------------------------------------------------------- the room
def arch(x, y, w, h, k=0.86):
    """Less than nought inside the opening."""
    up = np.maximum(y - h, 0) * k
    return np.sqrt(x * x + up * up) - w


def gate_a(x, y):
    return arch(x, y, 1.16, 2.20)


def gate_b(x, y):
    return arch(x, y, 1.06, 2.10)


class Courses:
    """Hand-cut stone: courses of uneven height, stones of uneven length, here and there one split in two."""
    def __init__(self, seed, a0, a1, b0, b1, high, wide, split=.16):
        r = np.random.default_rng(seed)
        b = [b0]
        while b[-1] < b1:
            b.append(b[-1] + high[0] + (high[1] - high[0]) * r.random())
        rows = []
        for i in range(len(b) - 1):
            j = [a0 - r.random() * wide[1]]
            while j[-1] < a1:
                w = wide[0] * (wide[1] / wide[0]) ** r.random()
                j.append(j[-1] + w * (.6 + .4 * (b[i + 1] - b[i]) / high[1]))
            rows.append(j)
        n = max(map(len, rows))
        self.b = np.array(b, np.float32)
        self.j = np.array([j + [1e3 + k for k in range(n + 1 - len(j))] for j in rows], np.float32)
        k = self.j.shape
        self.tone, self.ta, self.tb = r.random(k + (2,)).astype(np.float32), r.normal(0, 1, k + (2,)).astype(np.float32), r.normal(0, 1, k + (2,)).astype(np.float32)
        tall = (self.b[1:] - self.b[:-1])[:, None] > high[0] + .55 * (high[1] - high[0])
        self.cut = np.where((r.random(k) < split * 2) & tall, r.uniform(.35, .65, k), 0).astype(np.float32)

    def __call__(self, a, b, round_=.045):
        r = np.clip(np.searchsorted(self.b, b) - 1, 0, len(self.b) - 2)
        c = np.zeros(a.shape, np.int64)
        for k in range(1, self.j.shape[1] - 1):
            c += a > self.j[r, k]
        l, w = self.j[r, c], self.j[r, c + 1]
        lo, hi = self.b[r], self.b[r + 1]
        cut = self.cut[r, c]
        mid = lo + cut * (hi - lo)
        top = (cut > 0) & (b > mid)
        lo, hi = np.where(top, mid, lo), np.where((cut > 0) & ~top, mid, hi)
        q = top.astype(np.int64)
        dx, dy = np.minimum(a - l, w - a), np.minimum(b - lo, hi - b)
        d = np.where((dx < round_) & (dy < round_), round_ - np.hypot(round_ - dx, round_ - dy), np.minimum(dx, dy))
        u, v = (a - l) / (w - l) - .5, (b - lo) / (hi - lo) - .5
        return d, self.tone[r, c, q], u, v, self.ta[r, c, q] * u + self.tb[r, c, q] * v


FRONT = Courses(41, -2.6, 2.6, -.3, 4.4, (.15, .46), (.24, 1.05), .30)
BACK = Courses(77, -3, 3, -.3, 4.4, (.16, .42), (.24, .95))
SIDE = Courses(58, 0, 7.2, -.3, 4.4, (.17, .42), (.28, 1.05))
FLAGS = Courses(19, -3, 3, 1.5, 13, (.38, .84), (.42, 1.25), .10)
RING = np.cumsum(np.r_[-.35, np.random.default_rng(6).uniform(.23, .50, 26)]).astype(np.float32)      # the stones of the arch, along its edge
REACH = np.random.default_rng(9).uniform(.20, .39, 27).astype(np.float32)                             # and how far each bites into the wall


def along_arch(x, y, w, h, k=.86):
    """Length along the edge of the opening, up from the floor at the left, over the top and down on the right."""
    top = np.pi * w
    up = np.pi - np.arctan2(np.maximum(y - h, 0) * k, x)
    return np.where(y < h, np.where(x < 0, y, 2 * h + top - y), h + w * up)


def voussoir(x, y, w, h):
    s_ = along_arch(x, y, w, h)
    i = np.clip(np.searchsorted(RING, s_) - 1, 0, 25)
    return i, np.minimum(s_ - RING[i], RING[i + 1] - s_)


GRIP = 1.30                             # the height at which the cloth is held


def curtain_edge(y):
    """Left-hand edge, which hangs straight, and the free edge, which is drawn aside at one point."""
    up = np.clip((y - GRIP) / (3.34 - GRIP), 0, 1)
    dn = np.clip((GRIP - y) / GRIP, 0, 1)
    r = np.where(y > GRIP, -0.47 + 0.92 * up ** 1.55, -0.47 - 0.13 * np.sin(np.clip(dn * 3.2, 0, 1.5708)) + 0.10 * dn)
    r = r + 0.100 * np.exp(-((y - GRIP) / 0.055) ** 2)          # the bunched edge
    l = -1.27 + 0.05 * np.exp(-((y - GRIP) / 0.6) ** 2) + 0.012 * np.sin(y * 4)
    return l, r


def in_curtain(x, y):
    l, r = curtain_edge(y)
    return (x > l) & (x < r) & (y > 0.02 + 0.02 * np.sin(x * 23)) & (y < 3.34)


def folds(x, y):
    """Where a point lies across the cloth, and how the folds run: straight on the left, gathering to the grip."""
    l, r = curtain_edge(y)
    s = np.clip((x - l) / (r - l), 0, 1)
    near = np.exp(-((y - GRIP) / 0.75) ** 2)
    q = s ** (1.0 + 0.9 * near)
    w = 0.09 * np.sin(y * 1.7 + 1) + 0.03 * np.sin(y * 4.6 + s * 4)
    ph = 2 * np.pi * (q * 4.3 + 0.55 * np.sin(q * 5.1 + 0.6) + w)
    f = np.sin(ph) + 0.42 * np.sin(ph * 2.3 + 1.1 - 3 * w)
    return s, f, np.cos(ph)


def drift(x, z, ns):
    """Depth of the snow that has blown in over the floor: deep at the door, in tongues further on."""
    a = ns.soft(x * .55 + 3.1, z * .30, 2, 20) * .5 + ns.soft(x + z * .25, z * .35, 2, 9) * .5
    reach = 4.55 - 0.95 * np.clip(x + 0.75, 0, 3) ** 1.1 + 1.30 * np.exp(-((x + 1.02) / 0.36) ** 2) + .28 * a          # how far in it comes
    h = 0.165 * (1 - np.exp(-np.clip(reach + .35 - z, 0, 9) / 1.05)) ** 1.9 * (1 + .30 * a)            # it ends in nothing
    h = h + 0.18 * np.exp(-((x + 1.32) / 0.34) ** 2 - ((z - 3.42) / 0.50) ** 2)                     # heaped against the jamb
    u, v = .60 * (x + .62) - .80 * (z - 3.05), .80 * (x + .62) + .60 * (z - 3.05)                    # one long ridge, from the door to the jamb:
    v = v + .10 * np.sin(u * 2.3 + .6) + .05 * a
    r = np.where(v < 0, np.exp(-(v / .52) ** 2 * lerp(1, .55, smooth(0, -.6, v))), np.exp(-np.maximum(v, 0) ** 1.5 / .115))      # a long back to the wind, a steep lee
    h = h + .23 * r * np.exp(-(np.maximum(np.abs(u) - .35, 0) / .85) ** 2)
    h = h + 0.07 * np.exp(-((x - 1.45) / 0.46) ** 2 - ((z - 3.05) / 0.36) ** 2)                    # and round the feet of the chair
    b = ns.soft(x * .6 + 1.7, z * .45, 2, 13)
    rip = np.sin((z * 1.0 + x * .42 + .10 * a) * 17.0 + 2.6 * a + 1.8 * b) * np.clip(.75 + .55 * b, 0.1, 1.5)
    h = h + 0.0062 * rip * smooth(0.02, .12, h) + 0.012 * ns.soft(x * .7 + z * .2, z * .5, 2, 26) * smooth(0.0, .10, h)
    return h - 0.016 - .05 * smooth(4.7, 6.4, z)


def grains(x, z, ns):
    """How the last of the snow lies: in patches, streaks and single grains."""
    return .85 * ns.soft(x, z * .7, 0, 120) + .45 * ns.soft(x * .7 + z * .35, z * .5, 1, 44) + .70 * ns.soft(x * .55 + z * .35, z * .42, 2, 34)


def boxes():
    b = []
    # chair in the near room, right: (x0,x1,y0,y1,z0,z1,kind); it stands turned, see CHAIR
    x0, x1, z0, z1 = -.235, .235, -.215, .215
    p = 0.042
    for xx in (x0, x1 - p):
        b.append((xx, xx + p, 0, 0.46, z0, z0 + p, 'chair'))
        b.append((xx, xx + p, 0, 1.13, z1 - p, z1, 'chair'))
        b.append((xx + .005, xx + p - .005, .16, .19, z0 + p, z1 - p, 'chair'))
    b.append((x0 - .012, x1 + .012, 0.445, 0.485, z0 - .015, z1, 'chair'))
    b.append((x0 + p, x1 - p, 0.985, 1.095, z1 - p + .008, z1 - .008, 'chair'))
    b.append((x0 + p, x1 - p, 0.715, 0.775, z1 - p + .008, z1 - .008, 'chair'))
    b.append((x0 + p, x1 - p, 0.25, 0.28, z0 + .008, z0 + p - .008, 'chair'))
    # the rod the cloth hangs from
    b.append((-1.50, 1.42, 3.36, 3.40, 6.27, 6.31, 'iron'))
    # beams, middle and far rooms
    for z in (4.9, 5.7, 7.7, 8.6, 9.6, 10.6, 11.6):
        b.append((-2.8, 2.8, 3.72, 3.98, z, z + 0.22, 'oak'))
    # a bench under the far window
    b.append((-0.75, 0.95, 0.43, 0.49, 11.75, 12.15, 'oak'))
    for xx in (-0.62, 0.74):
        b.append((xx, xx + .08, 0, 0.43, 11.80, 12.10, 'oak'))
    return b


CHAIR = (1.20, 2.99, np.cos(-.62), np.sin(-.62))         # where it stands, and how far it is turned


def slab(o, d, b, tmax):
    """Ray against a box; the depth along d and which face."""
    if b[6] == 'chair':
        cx, cz, c, s = CHAIR
        o = [c * (o[0] - cx) - s * (o[2] - cz), o[1], s * (o[0] - cx) + c * (o[2] - cz)]
        d = [c * d[0] - s * d[2], d[1], s * d[0] + c * d[2]]
    with np.errstate(divide='ignore', invalid='ignore'):
        tn = np.full(d[0].shape, 1e-4, np.float32)
        tf = tmax
        ax = np.zeros(d[0].shape, np.int8)
        for i in range(3):
            inv = 1.0 / np.where(np.abs(d[i]) < 1e-7, 1e-7, d[i])
            t0 = (b[2 * i] - o[i]) * inv
            t1 = (b[2 * i + 1] - o[i]) * inv
            lo = np.minimum(t0, t1)
            hi = np.maximum(t0, t1)
            ax = np.where(lo > tn, i, ax)
            tn = np.maximum(tn, lo)
            tf = np.minimum(tf, hi)
    return tn < tf, tn, ax


def lamp_vis(P, rng, bx, n=6):
    """How much of the lamp each point sees (a soft light, a few hand's breadths wide)."""
    out = np.zeros(P[0].shape, np.float32)
    small = [b for b in bx if b[6] == 'oak' and b[5] < 12.0 and b[3] < 3]
    small = small[:1] and small
    for k in range(n):
        r = 0.036 * np.sqrt(rng.random(P[0].shape, np.float32))
        a = rng.random(P[0].shape, np.float32) * 6.2832
        L = [LAMP[0] + r * np.cos(a), LAMP[1] + r * np.sin(a), LAMP[2]]
        D = [L[i] - P[i] for i in range(3)]
        dz = np.where(np.abs(D[2]) < 1e-5, 1e-5, D[2])
        v = np.ones(P[0].shape, bool)
        for z, g in ((A0, gate_a), (A1, gate_a), (B0, gate_b), (B1, gate_b)):
            t = (z - P[2]) / dz
            c = (t > 1e-3) & (t < 1)
            v &= ~(c & (g(P[0] + t * D[0], P[1] + t * D[1]) > 0))
        t = (CUR - P[2]) / dz
        c = (t > 1e-3) & (t < 1)
        v &= ~(c & in_curtain(P[0] + t * D[0], P[1] + t * D[1]))
        if k < 3:
            for b in small:
                hit, _, _ = slab([p + 2e-3 * q for p, q in zip(P, D)], D, b, np.float32(1.0))
                v &= ~hit
        out += v
    return out / n


def worn(g, w, h, seed):
    """The same opening, its edge rubbed and chipped by three hundred winters."""
    r = np.random.default_rng(seed)
    t = ndi.gaussian_filter1d(r.normal(size=4096), 14) * 1.0
    t = .0065 * ndi.gaussian_filter1d(r.normal(size=4096), 60) * 14 + .0022 * t / t.std()
    t = np.maximum(t, -.012)

    def f(x, y):
        _, d = voussoir(x, y, w, h)
        i = (along_arch(x, y, w, h) * 420).astype(np.int64) % 4096
        return g(x, y) - t[i] - .011 * np.exp(-(d / .022) ** 2)
    return f


def study(rng):
    """Mass, depth and light: a small plain picture of the passage, in linear light."""
    h, w = H // S, W // S
    ns = Noise(rng)
    py, px = np.mgrid[0:h, 0:w].astype(np.float32)
    px = (px + 0.5) * S
    py = (py + 0.5) * S
    d = [(px - CX) / F, -(py - CY) / F, np.ones((h, w), np.float32)]
    best = np.full((h, w), 1e9, np.float32)
    kind = np.zeros((h, w), np.int8)
    N = np.zeros((3, h, w), np.float32)

    def put(t, ok, k, n):
        m = ok & (t > 1e-3) & (t < best)
        best[m] = t[m]
        kind[m] = k
        for i in range(3):
            N[i][m] = n[i][m] if isinstance(n[i], np.ndarray) else n[i]

    with np.errstate(divide='ignore', invalid='ignore'):
        put(-EYE[1] / d[1], d[1] < 0, 1, (0, 1, 0))                      # floor
        put((3.98 - EYE[1]) / d[1], d[1] > 0, 2, (0, -1, 0))             # ceiling
        for z0, z1, xw in ((0, A0, 2.05), (A1, B0, 2.55), (B1, END, 2.7)):
            for s in (-1, 1):
                t = (s * xw - EYE[0]) / d[0]
                put(t, (t > z0) & (t < z1), 3, (-s, 0, 0))
    for a, b, g in ((A0, A1, worn(gate_a, 1.16, 2.20, 3)), (B0, B1, gate_b)):
        xa, ya = EYE[0] + d[0] * a, EYE[1] + d[1] * a
        ga = g(xa, ya)
        put(np.full((h, w), a, np.float32), ga > 0, 4, (0, 0, -1))
        gb = g(EYE[0] + d[0] * b, EYE[1] + d[1] * b)
        lo, hi = np.full((h, w), a, np.float32), np.full((h, w), b, np.float32)
        for _ in range(14):
            mid = (lo + hi) / 2
            inn = g(EYE[0] + d[0] * mid, EYE[1] + d[1] * mid) < 0
            lo, hi = np.where(inn, mid, lo), np.where(inn, hi, mid)
        X, Y = EYE[0] + d[0] * hi, EYE[1] + d[1] * hi
        e = 1e-3
        nx, ny = -(g(X + e, Y) - g(X - e, Y)), -(g(X, Y + e) - g(X, Y - e))
        nx, ny = ndi.gaussian_filter(nx, 5), ndi.gaussian_filter(ny, 5)
        nn = np.sqrt(nx * nx + ny * ny) + 1e-9
        put(hi, (ga < 0) & (gb > 0), 5, (nx / nn, ny / nn, np.zeros_like(nx)))
    put(np.full((h, w), END, np.float32), np.ones((h, w), bool), 6, (0, 0, -1))
    # the curtain and its folds
    xc, yc = EYE[0] + d[0] * CUR, EYE[1] + d[1] * CUR
    s, fold, fn = folds(xc, yc)
    put(np.full((h, w), CUR, np.float32), in_curtain(xc, yc), 7, (fn * 0.7, 0 * fn, -np.sqrt(1 - 0.49 * fn * fn)))
    bx = boxes()
    names = {'oak': 8, 'iron': 9, 'chair': 8}
    for b in bx:
        hit, t, ax = slab(EYE, d, b, best)
        if b[6] == 'chair':
            _, _, c, q = CHAIR
            e = [c * d[0] - q * d[2], d[1], q * d[0] + c * d[2]]
            m = [np.where(ax == i, -np.sign(e[i]), 0).astype(np.float32) for i in range(3)]
            n = [c * m[0] + q * m[2], m[1], -q * m[0] + c * m[2]]
        else:
            n = [np.where(ax == i, -np.sign(d[i]), 0).astype(np.float32) for i in range(3)]
        put(t, hit, names[b[6]], n)

    # snow, blown in over the threshold
    fl = kind == 1
    t = np.where(fl, best, 1.0)
    for _ in range(5):
        hs = np.clip(drift(EYE[0] + d[0] * t, t, ns), 0, 1)
        t = np.where(fl, (hs - EYE[1]) / np.minimum(d[1], -1e-3), t)
    xs, zs, e = EYE[0] + d[0] * t, t, 0.02
    hs = drift(xs, zs, ns)
    lies = smooth(-.70, 1.0, hs / .017 - .55 * grains(xs, zs, ns) + .10)
    sn = fl & (lies > .02)
    gx_ = ndi.gaussian_filter((drift(xs + e, zs, ns) - drift(xs - e, zs, ns)) / (2 * e), 2.2)
    gz_ = ndi.gaussian_filter((drift(xs, zs + e, ns) - drift(xs, zs - e, ns)) / (2 * e), 2.6)
    nn = np.sqrt(gx_ ** 2 + gz_ ** 2 + 1)
    best = np.where(sn, t, best)
    for i, q in enumerate((-gx_ / nn, 1 / nn, -gz_ / nn)):
        N[i][sn] = q[sn]
    kind[sn] = 10
    thick = np.where(fl, lies * lerp(.62, 1, smooth(0, .04, hs)), 0)
    for i, q in enumerate((0., 1., 0.)):                                 # a thin dusting has no shape of its own
        N[i][sn] = lerp(q, N[i], smooth(.0, .050, hs))[sn]
    wide = ndi.gaussian_filter(np.where(sn, hs, 0), 26)
    crest = np.where(sn, np.clip((hs - wide) / .035, 0, 1), 0) * thick

    P = [EYE[i] + d[i] * best for i in range(3)]
    x, y, z = P
    n1 = ns(x + z * 0.37, y + z * 0.21, 1, 34)
    n2 = ns(x * 0.8 + z, y - z * 0.4 + x * .1, 2, 16)
    n0 = ns(x + z, y + z * .7, 0, 60)

    # ---- what things are made of
    alb = np.zeros((h, w, 3), np.float32)

    def paintin(k, col, amt=0.10):
        m = kind == k
        c = np.asarray(col, np.float32)
        alb[m] = c * np.exp(amt * (0.7 * n2[m] + 0.6 * n1[m] + 0.35 * n0[m]))[:, None]

    paintin(1, (0.47, 0.40, 0.30), 0.12)
    paintin(2, (0.046, 0.040, 0.038))
    for k in (3, 4, 5, 6):
        paintin(k, (0.42, 0.34, 0.245), 0.13)
    paintin(7, (0.36, 0.040, 0.032), 0.07)
    paintin(8, (0.13, 0.075, 0.045), 0.16)
    paintin(9, (0.17, 0.13, 0.10))

    # worn flagstones, no two alike
    m = (kind == 1) | (kind == 10)
    Ng = N.copy()                                                    # how the walls stand, before the chisel
    rough = lambda u, v: .62 * ns.soft(u, v, 2, 26) + .38 * ns.soft(u, v, 1, 40)

    def lay_stone(T, m, a, b, ia, ib, deep, relief, broken, wob):
        """Tone of each stone, dark in the joints, and its surface turned as the chisel left it."""
        a, b = a[m], b[m]
        p, q = a + wob * ns.soft(a * .7 + 3, b * .7, 2, 9) + wob * .4 * ns.soft(a, b, 2, 40), b + wob * ns.soft(a * .7, b * .7 + 5, 2, 9) + wob * .4 * ns.soft(a + 7, b, 2, 40)

        def height(p, q):
            d, t, u, v, tilt = T(p, q)
            return d, t, v, .024 * smooth(-.002, .050, d) + .020 * tilt + .0052 * rough(p * 1.7, q * 1.7)
        e = .007
        d, t, v, h0 = height(p, q)
        _, _, _, h1 = height(p + e, q)
        _, _, _, h2 = height(p, q + e)
        N[ia][m] -= relief * np.clip((h1 - h0) / e, -.9, .9)
        N[ib][m] -= relief * np.clip((h2 - h0) / e, -.9, .9)
        open_ = smooth(-.9, .9, ns.soft(a * .8 + 1, b * .8, 2, 22) + .6 * ns.soft(a, b, 2, 60))         # in places the mortar still stands
        w = .004 + .013 * smooth(-1, 1.3, ns.soft(a + 9, b * .9, 2, 14))
        joint = 1 - smooth(w * .4, w + .010, d)
        return lerp(1, lerp(broken, deep, open_), joint), t, v, joint
    keep = N.copy()
    j, t, v, _ = lay_stone(FLAGS, m, x, z, 0, 2, .34, .20, .84, .020)
    bare = np.where(kind == 10, np.clip(1 - 1.5 * thick, 0, 1), 1)
    for i in range(3):
        N[i][m] = lerp(keep[i], N[i], bare)[m]
    wear = np.exp(-((x[m] - 0.05) / 0.62) ** 2)
    fl = lerp(0.70, 1.16, t) * lerp(1, j ** 1.25, 1 - .30 * smooth(8.5, 12, z[m])) * (1 + 0.16 * wear)
    fl = fl * lerp(1.0, 0.40, smooth(8.2, 12.2, z[m])) * lerp(1.0, 0.72, smooth(4.2, 2.6, z[m])) * lerp(.80, 1, smooth(5.0, 8.0, z[m]))
    alb[m] = np.where((kind[m] == 1)[:, None], alb[m], np.array([0.47, 0.40, 0.30], np.float32)) * fl[:, None]
    # the snow lies thin at its edge, and lets the stone through
    alb = np.where((kind == 10)[..., None], alb * (1 - thick[..., None]) + np.array([.78, .81, .84]) * thick[..., None] * (1 + .03 * n1[..., None]), alb).astype(np.float32)
    # hand-cut blocks in the walls; rougher plaster in the far room
    for T, m, a_, b_, ia, ib in ((FRONT, (kind == 4) & (z < A0 + .1), x, y, 0, 1), (BACK, (kind == 4) & (z > A0 + .1), x, y, 0, 1),
                                 (SIDE, (kind == 3) & (z < B1), z, y, 2, 1)):
        j, t, v, jt = lay_stone(T, m, a_, b_, ia, ib, .30, 1.0, .80, .022)
        n = rough(a_[m] * 2.2, b_[m] * 2.2)
        pit = smooth(.8, 1.6, n0[m] + .5 * n1[m])
        f = lerp(.60, 1.30, t ** 1.2) * j * (1 + .10 * n) * (1 - .25 * pit)
        alb[m] *= f[:, None]
        alb[m] *= lerp(np.array([1.08, .98, .86], np.float32), np.array([.90, .98, 1.08], np.float32), ((t * 7.3) % 1)[:, None])      # some stones are browner, some grayer
    # the stones round the two arches: each its own length, biting into the wall
    for z0, z1, w_, h_ in ((A0, A1, 1.16, 2.20), (B0, B1, 1.06, 2.10)):
        g_ = (gate_a if z0 == A0 else gate_b)(x, y)
        i, dv = voussoir(x, y, w_, h_)
        tn = (np.sin(i * 12.9898 + z0) * 43758.5453) % 1
        front = (kind == 4) & (np.abs(z - z0) < 1e-2) & (g_ < REACH[i])
        inner = (kind == 5) & (z >= z0 - .02) & (z <= z1 + .02)
        edge_ = np.minimum(dv, np.where(front, REACH[i] - g_, 9))
        brk = smooth(-.8, .8, ns.soft(x + z * 1.3, y, 2, 24))
        jt = 1 - smooth(.004, .020 + .010 * brk, edge_)
        f = lerp(.84, 1.34, tn) * lerp(1, lerp(.72, .34, brk), jt) * (1 + .14 * rough(x * 2 + z, y * 2 + z * .6))
        base_ = np.array([0.45, 0.365, 0.265], np.float32) * np.exp(.10 * (.7 * n2 + .6 * n1))[..., None]
        for m in (front, inner):
            alb[m] = (base_ * f[..., None])[m]
        rub = np.exp(-(np.maximum(g_, 0) / .030) ** 2) * front            # the edge is worn round, and paler
        alb *= (1 + .45 * rub * (.6 + .5 * n1).clip(0, 1.4))[..., None]
        N[0] = np.where(front, N[0] - .55 * rub * np.sign(x), N[0])
        jx = np.where(front & (jt > .3), .4, 1)
        N[2] = np.where(front, N[2] * jx, N[2])
    nn = np.sqrt(N[0] ** 2 + N[1] ** 2 + N[2] ** 2) + 1e-6
    N /= np.where(kind == 7, 1, nn)
    # old oak to the height of a table round the far room
    m = ((kind == 6) | ((kind == 3) & (z > B1))) & (y < 0.98)
    a = np.where(kind == 6, x, z)
    pn = np.abs(a / 0.62 - np.round(a / 0.62)) * 0.62
    f = lerp(0.55, 1.0, smooth(0.02, 0.05, pn)) * lerp(1.5, 1.0, smooth(0.0, 0.05, 0.98 - y)) * (1 + 0.12 * n1)
    alb[m] = (np.array([0.185, 0.098, 0.050], np.float32) * f[..., None])[m]
    # the chair: black oak, its seat worn pale
    m = (kind == 8) & (z < A0)
    alb[m] *= np.where(N[1] > 0.5, 2.8, 0.62)[m][:, None]
    m = (kind == 8) & (z > 11)                               # the bench stands dark against the panels
    alb[m] *= np.where(N[1] > 0.5, 3.0, 0.42)[m][:, None]
    # skirting of damp and soot
    m = (kind >= 3) & (kind <= 6)
    alb[m] *= lerp(0.62, 1.0, smooth(0.0, 0.7, y + 0.1 * n2))[m][:, None]
    m = (kind == 4) & (z < A0 + .02)
    big1, big2 = ns.soft(x * .30 + 2, y * .22, 2, 11), ns.soft(x * .9 + 5, y * .16 + 1, 2, 16)
    soot = smooth(2.15, 3.75, y + .28 * big1 + .22 * np.abs(x - .1) ** 1.6 * .5)                     # smoke of three hundred winters has gone up here
    alb[m] *= lerp(1.0, .38, soot)[m][:, None]
    run = smooth(.75, 1.7, big2) * smooth(3.9, 2.9, y) * smooth(.25, 1.1, y)                            # and water has come down
    alb[m] *= (1 - .42 * run)[m][:, None] * lerp(np.ones(3), np.array([.86, 1.0, .92]), run[m][:, None])

    # ---- light
    warm = np.array([1.0, 0.60, 0.235], np.float32)
    cold = np.array([0.27, 0.53, 0.95], np.float32)
    D = [LAMP[i] - P[i] for i in range(3)]
    dist = np.sqrt(sum(q * q for q in D))
    nl = sum(N[i] * D[i] for i in range(3)) / dist
    nl = np.where(sum(Ng[i] * D[i] for i in range(3)) < .02, -1, nl)               # a wall with its back to the lamp stays dark
    v = lamp_vis(P, rng, bx)
    v = ndi.gaussian_filter(v, 1.3)
    wrap = np.clip((nl + 0.12) / 1.12, 0, 1) ** 0.72
    wrap = np.where(kind == 10, 2.0 * np.clip(nl - .05, 0, 1) ** 1.35, wrap)
    fall = 1.0 / (1.0 + (dist / 2.5) ** 2.1) * lerp(0.62, 1.0, smooth(2.6, 6.2, z))
    lampE = v * wrap * fall * np.where((kind == 10) | (kind == 1), lerp(np.where(kind == 10, 0.10, 0.30), 1.0, smooth(2.7, 6.0, z)), lerp(0.55, 1.0, smooth(3.4, 5.0, z)))
    room = np.where(z > B0 + .02, 1.0, np.where(z > A0 + .02, 0.36, 0.10))
    bounce = room * 0.085 * np.exp(-np.abs(z - 8.6) * 0.16)
    # light coming back up off the lit floor, in the middle room and the soffits
    under = np.clip(-Ng[1], 0, 1) * 0.20 * np.exp(-np.maximum(6.2 - z, 0) * 0.42)
    gain = np.where((kind == 6) | ((kind == 3) & (z > B1)), 1.35, 1.0)
    E = (lampE * 8.4 * gain)[..., None] * warm
    # what is only dimly lit is lit redder
    E += (bounce + under)[..., None] * np.array([1.0, 0.47, 0.20], np.float32)
    E *= lerp(np.array([1.10, 0.80, 0.60], np.float32), np.ones(3, np.float32), smooth(0.02, 0.42, lampE)[..., None])
    big = ndi.zoom(ndi.gaussian_filter(rng.standard_normal((h // 4 + 1, w // 4 + 1)), 17), 4, order=1)[:h, :w]
    big = (.42 + .34 * (smooth(-1.1, 1.1, big / big.std()) - .5))[..., None]
    amb = lerp(np.array([0.0125, 0.0235, 0.0500], np.float32), np.array([0.0370, 0.0205, 0.0225], np.float32), big)
    E += amb * lerp(1.0, 0.45, smooth(A0, B0, z))[..., None]

    # the moon, through the one open door behind us: it lies over the snow, and climbs the wall at the right
    md = MOON
    t = (z + 1.0) / md[2]
    wx, wy = x - t * md[0], y - t * md[1]
    near = (z < A0 + .02) & ((kind == 1) | (kind == 10) | (kind == 4) | (kind == 8))
    ta = (A0 - z) / md[2]                                            # what reaches the passage has come through the first arch
    past = (z >= A0 + .02) & (z < B0) & ((kind == 1) | (kind == 10) | (kind == 5) | (kind == 3)) & (gate_a(x + ta * md[0], y + ta * md[1]) < 0)
    soft = .035 + .05 * np.clip(z - 2.4, 0, 2) * .3
    moon = smooth(soft, -soft, arch(wx + 2.40, wy, 1.30, 2.86, 1.35)) * (near | past)
    # the chair stands in it
    under_ = np.ones((h, w), np.float32)
    for b in [b for b in bx if b[6] == 'chair']:
        hit, _, _ = slab([P[i] - 2e-3 * md[i] for i in range(3)], [np.full((h, w), -md[i], np.float32) for i in range(3)],
                         b, np.float32(4.0))
        moon *= np.where(hit, np.where(kind == 8, 0.25, 0.10), 1.0)
        under_ = np.where(hit, 0, under_)
    moon = np.where((kind == 10) | (kind == 1), ndi.gaussian_filter(moon, 3.2), ndi.gaussian_filter(moon, 2.4))
    mnl = np.clip(-(N[0] * md[0] + N[1] * md[1] + N[2] * md[2]), 0, 1)
    low = np.where((kind == 10) | (kind == 1), 3.3 * np.clip(mnl, 0, 1) ** 1.5 * 1.6 * lerp(1, .55, smooth(3.3, 4.6, z)), mnl * 1.0)
    low = np.where(kind == 4, low * 1.55, low)
    E += (moon * low * 0.46 * (0.85 + 0.12 * n2))[..., None] * cold
    E += ((kind == 10) * .056 * (.6 + .5 * N[1]))[..., None] * cold              # snow keeps a little light of its own
    E += (crest * .30 * lerp(.45, 1, ndi.gaussian_filter(moon, 12)) * smooth(5.2, 3.6, z))[..., None] * cold             # most of all along its crest
    # the snow-light that comes in with the open door, over the front wall and the floor; it falls from the left
    side = np.clip(-.62 * N[0] + .30 * N[1] - .74 * N[2], 0, 1.2) ** 1.4
    E += ((z < A0 + .02) * (.018 + .062 * np.exp(-((y - .5) / 1.35) ** 2)) * np.where(kind == 1, .5 * N[1] + .3, side))[..., None] * cold
    glow = np.exp(-(((x - 1.5) / 0.8) ** 2 + ((y - 1.1) / 1.0) ** 2)) * (z < A0 + .01)
    E += (glow * 0.026 * (.4 + side))[..., None] * cold
    # a breath of the warm room on the stones nearest the arch
    ga = np.maximum(gate_a(x, y), 0)
    E += ((kind == 4) * (z < A0 + .02) * .050 * np.exp(-ga / .17) * (.35 + .5 * np.clip(-Ng[0] * np.sign(x) * 1.6, 0, 1)) * lerp(.35, 1, smooth(2.9, 1.2, y)))[..., None] * warm

    # what the chair keeps from the floor and the wall behind it, darkest where the feet stand
    rest = np.where((kind != 8) & (z < A0 + .02), lerp(.50, 1, ndi.gaussian_filter(under_, 5)), 1)
    cx, cz, c, q = CHAIR
    for fx_, fz_ in ((-.214, -.194), (.214, -.194), (-.214, .194), (.214, .194)):
        gx_, gz_ = cx + c * fx_ + q * fz_, cz - q * fx_ + c * fz_
        rest = rest * np.where((kind == 1) | (kind == 10), 1 - .55 * np.exp(-((x - gx_ - .02) / .055) ** 2 - ((z - gz_ - .05) / .10) ** 2), 1)
    E *= rest[..., None]
    img = alb * E
    # the curtain is lit from behind and lets some of it through
    m = kind == 7
    thin = np.clip(0.56 + 0.40 * fold, 0.31, 1.4) * lerp(0.35, 1.15, np.exp(-((yc - 2.35) / 0.95) ** 2))
    thin = thin * lerp(0.55, 1.15, s)
    rim = smooth(0.90, 0.985, s) * lerp(0.6, 1.0, smooth(0.2, 1.4, yc))
    glowc = thin[..., None] * np.array([0.190, 0.0125, 0.0080], np.float32) + rim[..., None] * np.array([0.46, 0.115, 0.028], np.float32)
    front = np.clip(0.35 + 0.5 * fold, 0, 2)[..., None] * np.array([0.022, 0.0045, 0.0050], np.float32)
    img[m] = ((glowc + front) * (1 + 0.10 * n1)[..., None])[m]
    # far window: night, frost, a little snow on the sill
    m = kind == 6
    wx, wy = x + 0.10, y - 1.05
    win = arch(wx, wy, 0.46, 1.45, 0.7)
    inside = m & (win < 0) & (wy > 0)
    night = lerp(np.array([0.050, 0.105, 0.190]), np.array([0.022, 0.050, 0.115]), smooth(0, 1.9, wy)[..., None])
    snow = smooth(0.34, 0.10, wy + 0.10 * np.sin(wx * 5 + 1) + 0.05 * n1)
    night = night + snow[..., None] * np.array([0.24, 0.31, 0.40])
    frost = smooth(-0.20, 0.0, win) * 0.10
    night = night + frost[..., None] * np.array([0.5, 0.75, 1.0])
    night = night * lerp(1.0, 0.62, smooth(0.3, 1.0, wy))[..., None]
    lead = (np.abs(wx) < 0.026) | (np.abs(((wy - 0.05) % 0.48)) < 0.036)
    night = np.where(lead[..., None], np.array([0.03, 0.022, 0.016]), night)
    img[inside] = night[inside]
    rimw = m & (win > 0) & (win < 0.10) & (wy > -0.1)
    img[rimw] *= 0.55
    # the glow about the lamp; its flames are set in last, by hand
    fx = CX + F * (LAMP[0] - EYE[0]) / LAMP[2]
    fy = CY - F * (LAMP[1] - EYE[1]) / LAMP[2]
    rr = np.sqrt((px - fx) ** 2 + (py - fy) ** 2)
    hz = smooth(A0, B1, z)
    img += ((0.20 * np.exp(-(rr / 60) ** 1.3) + 0.050 * np.exp(-(rr / 210) ** 1.2)) * lerp(0.35, 1, hz))[..., None] * warm
    # dust in the air of the passage
    img += (0.012 * hz)[..., None] * np.array([1.0, .66, .36])
    d.append(np.where(((kind == 1) | (kind == 10)) & (z < 5.6), smooth(-.115, -.012, hs) * (1 - thick) ** 1.5 * (.25 + smooth(.2, 1.4, grains(xs, zs * 1.6, ns))) * smooth(7, 3, z), 0) + 1e-9)
    return img, kind, best, N, d


def tone(img):
    """Linear light to old paint: lifted, warm darks and rounded lights."""
    x = np.maximum(img, 0) * 1.32
    x = x * (1 + x / 5.0) / (1 + x * 0.92)
    s = np.clip(x, 0, 1) ** (1 / 2.2)
    base = np.array([0.062, 0.052, 0.068], np.float32)
    return base + s * (1 - base) * 0.98


# ---------------------------------------------------------------- the brush
class Brush:
    """Bristle marks at many angles and bends, kept so that each is made once."""
    def __init__(self):
        self.kept = {}

    def get(self, L, Wd, ai, bend, var):
        key = (L, Wd, ai, bend, var)
        if key in self.kept:
            return self.kept[key]
        rng = np.random.default_rng([L, int(Wd * 10), ai, bend + 5, var])
        r = int(np.ceil((L + Wd) / 2)) + 2
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
        a = ai * np.pi / 24
        u = xx * np.cos(a) + yy * np.sin(a)
        v = -xx * np.sin(a) + yy * np.cos(a)
        uu = u / (L / 2)
        v = v - bend * 0.11 * L * (uu * uu - 0.4)
        vv = v / (Wd / 2)
        nb = max(4, int(Wd * 0.9))
        bris = ndi.gaussian_filter1d(rng.random(nb * 4), 1.1)
        bris = (bris - bris.min()) / (np.ptp(bris) + 1e-6)
        b = np.interp(vv, np.linspace(-1.1, 1.1, bris.size), bris)
        ends = 1 - 0.30 * np.interp(vv, np.linspace(-1.1, 1.1, 9), rng.random(9))
        side = np.clip((1 - np.abs(vv)) * Wd / 2.2, 0, 1)
        cap = np.clip((ends - np.abs(uu)) * L / 5.0, 0, 1)
        dry = np.clip(1.25 - 0.55 * (uu + 1) * (1 - b), 0, 1)
        al = (side * cap * dry * (0.62 + 0.38 * b)).astype(np.float32)
        hg = (al * (0.25 + 0.75 * b) * (0.8 + 0.5 * np.clip(np.abs(vv), 0, 1) ** 3)).astype(np.float32)
        self.kept[key] = (r, al, hg)
        return self.kept[key]


def brushwork(ref, ang, rng):
    """Lay the study in as strokes, broad to fine, dark before light."""
    br = Brush()
    lum = ref @ np.array([0.3, 0.59, 0.11], np.float32)
    can = np.empty_like(ref)
    ground = np.array([0.23, 0.155, 0.105], np.float32)
    can[:] = ground * (0.75 + 0.7 * ndi.gaussian_filter(lum, 40))[..., None]
    hgt = np.zeros((H, W), np.float32)
    soft = np.stack([ndi.gaussian_filter(ref[..., c], 7) for c in range(3)], -1)
    gx, gy = ndi.gaussian_filter(lum, 3, order=(0, 1)), ndi.gaussian_filter(lum, 3, order=(1, 0))
    gm = np.sqrt(gx * gx + gy * gy)
    # edges between colors of one lightness count too, when the last touches are placed
    ge = sum(np.hypot(ndi.sobel(soft[..., c], 0), ndi.sobel(soft[..., c], 1)) for c in range(3)) / 3
    layers = [(120, 44, 1500, .80, .045), (84, 28, 3600, .82, .045), (54, 17, 8000, .84, .038),
              (38, 11, 9500, .86, .030), (26, 6.5, 15000, .90, .022), (16, 3.8, 22000, .92, .016),
              (10, 2.5, 24000, .92, .012)]
    for li, (L, Wd, n, op, jit) in enumerate(layers):
        r3 = np.stack([ndi.gaussian_filter(ref[..., c], Wd * 0.20) for c in range(3)], -1)
        if li > 2:
            r3 = r3 + 0.75 * (ref - soft)
        err = np.abs(can - r3).sum(-1)
        err = ndi.uniform_filter(err, max(3, int(Wd * .7)))[::2, ::2]
        floor_ = [1.0, .30, .10, .035, .012, .004, .002, 0][li]
        p = np.maximum(err - [0, 0, .05, .045, .035, .025, .02, 0][li], 0) ** 1.2 + floor_ * 0.05
        if li == 7:                                # last, loaded touches where the light lies, well clear of edges
            p = (np.clip(lum - 0.30, 0.012, 1) * (ndi.maximum_filter(gm, 33) < 0.010) * (ndi.maximum_filter(ge, 25) < 0.060))[::2, ::2]
        c = np.cumsum(p.ravel())
        idx = np.searchsorted(c, rng.random(n) * c[-1])
        ys = np.clip((idx // (W // 2)) * 2 + rng.integers(0, 2, n), 0, H - 1)
        xs = np.clip((idx % (W // 2)) * 2 + rng.integers(0, 2, n), 0, W - 1)
        o = np.argsort(lum[ys, xs] * 0.6 + rng.random(n) * 0.5)
        ys, xs = ys[o], xs[o]
        hue = rng.normal(0, jit, (n, 3)) * np.array([.55, .45, .75]) + rng.normal(0, jit, (n, 1)) * 0.95
        ai = ang[ys, xs] + rng.normal(0, [.45, .40, .30, .20, .12, .08, .06, .16][li], n)
        ai = np.round(ai / (np.pi / 24)).astype(int) % 24
        bend = rng.integers(-1, 2, n)
        var = rng.integers(0, 4, n)
        short = gm[ys, xs] > 0.012
        lcol = lum[ys, xs]
        cols = r3[ys, xs] * (1 + hue * 1.6) + hue * 0.35
        if li == 7:
            cols = cols * rng.uniform(0.94, 1.15, (n, 1))
        opa = op * (0.72 + 0.28 * np.clip(lcol * 2.4, 0, 1)) * rng.uniform(.8, 1.0, n)
        thick = (0.10 + 1.1 * np.clip(lcol, 0, 1) ** 1.5) * (Wd ** 0.40)
        for i in range(n):
            q = L if not short[i] or li >= 5 else int(L * 0.66)
            r, al, hg = br.get(q, Wd, int(ai[i]), int(bend[i]), int(var[i]))
            y, x = int(ys[i]), int(xs[i])
            y0, y1, x0, x1 = max(0, y - r), min(H, y + r + 1), max(0, x - r), min(W, x + r + 1)
            sy, sx = y0 - y + r, x0 - x + r
            a = al[sy:sy + y1 - y0, sx:sx + x1 - x0] * opa[i]
            t = can[y0:y1, x0:x1]
            t += a[..., None] * (cols[i] - t)
            g = hgt[y0:y1, x0:x1]
            g += a * (hg[sy:sy + y1 - y0, sx:sx + x1 - x0] * thick[i] - g * 0.75)
    return can, hgt


def directions(kind, best, N, d, ref, rng):
    """Which way the brush runs: along the forms, and along the edges where there are any."""
    h, w = kind.shape
    a = np.full((h, w), np.pi / 2, np.float32)
    a[(kind == 1) | (kind == 10)] = 0.0
    m = kind == 10
    a[m] = np.clip(np.arctan2(N[2], 1.0) * .8 - N[0] * 1.6, -.6, .6)[m] + .16
    a[(kind == 4) | (kind == 6)] = 0.55
    a[(kind == 2) | (kind == 8) & (EYE[1] + d[1] * best > 3.5)] = 0.0
    a[(kind == 8) & (N[1] > 0.5)] = 0.0
    m = kind == 5
    a[m] = np.arctan2(-N[0], -N[1] + 1e-6)[m]
    py, px = np.mgrid[0:h, 0:w].astype(np.float32) * S
    rad = np.arctan2(py - CY, px - CX)
    m = kind == 3
    a[m] = rad[m]
    # the wall over the arches is brushed round them
    r_ = np.random.default_rng(3).uniform(-.6, .6, (len(FRONT.b), 40))      # every stone is brushed its own way
    m = kind == 4
    wx_, wy_ = EYE[0] + d[0] * best, EYE[1] + d[1] * best
    i_ = np.clip(np.searchsorted(FRONT.b, wy_) - 1, 0, len(FRONT.b) - 2)
    c_ = sum((wx_ > FRONT.j[i_, k]).astype(int) for k in range(1, FRONT.j.shape[1] - 1))
    a[m] = (.12 + r_[i_, np.minimum(c_, 39)])[m]
    a[kind == 6] = np.pi / 2 - .35
    c2, s2 = np.cos(2 * a), np.sin(2 * a)
    n = ndi.zoom(ndi.gaussian_filter(rng.standard_normal((h // 4 + 1, w // 4 + 1)), 13), 4, order=1)[:h, :w]
    n = n / n.std() * 0.17
    c2, s2 = np.cos(2 * (a + n)), np.sin(2 * (a + n))
    c2, s2 = ndi.gaussian_filter(c2, 9) * 1.0, ndi.gaussian_filter(s2, 9) * 1.0
    lum = ref.mean(-1)[::S, ::S]
    gx, gy = ndi.gaussian_filter(lum, 2.4, order=(0, 1)), ndi.gaussian_filter(lum, 2.4, order=(1, 0))
    jxx, jyy, jxy = [ndi.gaussian_filter(q, 3.2) for q in (gx * gx, gy * gy, gx * gy)]
    # double angle of the edge direction (across the gradient)
    e2, f2 = -(jxx - jyy), -2 * jxy
    k = 1.0 / 0.00005
    c2, s2 = c2 + e2 * k, s2 + f2 * k
    ang = 0.5 * np.arctan2(s2, c2)
    return ang


def scatter(can, hgt, rng, at):
    """The last grains, that the wind has carried on over the bare stone."""
    h = np.cumsum(at.ravel().astype(np.float64))
    for j in np.searchsorted(h, rng.random(2600) * h[-1]):
        y, x = divmod(int(j), W)
        if not (5 < x < W - 6 and 5 < y < H - 6):
            continue
        r, q = .55 + 1.3 * rng.random() ** 3 * (y / H) ** 2, 1 + .8 * rng.random()
        gy, gx = np.mgrid[-4:5, -4:5].astype(np.float32)
        m = np.exp(-((gx + rng.uniform(-.5, .5)) / (r * q)) ** 2 - ((gy + rng.uniform(-.5, .5)) / r) ** 2) * rng.uniform(.35, .85)
        sl = (slice(y - 4, y + 5), slice(x - 4, x + 5))
        c = can[sl]
        c += m[..., None] * (np.clip(c[4, 4] * 1.25 + np.array([.10, .13, .17], np.float32), 0, .85) - c)
        hgt[sl] += m * .4
    return can, hgt


def flurry(can, hgt, rng):
    """A few flakes still in the air, that came in with the last gust."""
    n = 150
    x = rng.beta(1.1, 1.9, n) * W * .80 - 10
    y = H * (1.02 - rng.beta(1.2, 1.6, n) * .60)
    for i in range(n):
        near = rng.random() ** 3
        L, w = 1.6 + 5.5 * near * rng.uniform(.4, 1), 1.0 + 1.5 * near
        a = .34 + rng.normal(0, .30)
        r = int(L + w * 2 + 3)
        x0, y0 = int(x[i]), int(y[i])
        if x0 - r < 0 or y0 - r < 0 or x0 + r >= W or y0 + r >= H:
            continue
        gy, gx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
        u, v = gx * np.cos(a) + gy * np.sin(a), -gx * np.sin(a) + gy * np.cos(a)
        m = np.exp(-(np.maximum(np.abs(u) - L * .5, 0) / w) ** 2 - (v / w) ** 2) * rng.uniform(.30, .80)
        sl = (slice(y0 - r, y0 + r + 1), slice(x0 - r, x0 + r + 1))
        can[sl] += m[..., None] * (np.array([.66, .73, .78], np.float32) - can[sl])
        hgt[sl] += m * .5
    return can, hgt


def flames(can, hgt, best):
    """An iron crown with five candles, each a few touches of a small brush."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    k = F / LAMP[2]
    xm, ym = CX + k * (LAMP[0] - EYE[0]), CY - k * (LAMP[1] - 0.16 - EYE[1])
    seen = ndi.gaussian_filter((best > LAMP[2] - .1).astype(np.float32), .8)
    iron = np.array([0.20, 0.120, 0.070], np.float32)

    def lay(a, c, h=0.):
        a = np.clip(a, 0, 1) * seen
        can[:] = can + a[..., None] * (np.asarray(c, np.float32) - can)
        hgt[:] = hgt + h * a

    rx, ry = 0.335 * k, 0.062 * k
    top = ym - 1.02 * k
    for q in (-.86, .10, .80):                               # chains, up into the dark
        x0, y0 = xm + q * rx, ym - ry * np.sqrt(1 - q * q) * (1 if q < .5 else -1)
        t = np.clip((yy - top) / (y0 - top), 0, 1)
        lay(np.clip(1.25 - np.abs(xx - (xm + (x0 - xm) * t)), 0, 1) * (yy > top) * (yy < y0) * (.55 + .35 * np.sin(yy * 1.3)), iron * 1.25)
    cand = [(-.94, .12), (-.42, -.90), (.36, -.94), (.95, -.08), (.05, 1.0)]
    r = np.sqrt(((xx - xm) / rx) ** 2 + ((yy - ym) / ry) ** 2)
    back = (yy < ym)
    lay(np.clip(1.7 - np.abs(r - 1) * ry * 1.05, 0, 1) * back, iron * 1.5)
    for q, (cx, cy) in enumerate(cand):
        if q == 4:
            lay(np.clip(2.6 - np.abs(r - 1) * ry * 1.25, 0, 1) * ~back, iron)
            lay(np.clip(1.0 - np.abs(r - .93) * ry * 1.6, 0, 1) * ~back, (0.62, 0.38, 0.18))
        x0, y0 = xm + cx * rx, ym + cy * ry
        wax, tall, sway = (15, 12, 17, 13, 14)[q], (21, 24, 20, 23, 26)[q], (-.10, .05, -.04, .10, .02)[q]
        lay(np.clip(3.2 - np.abs(xx - x0), 0, 1) * np.clip(y0 - yy + 1, 0, 1) * np.clip(yy - y0 + wax, 0, 1), (0.80, 0.60, 0.36), .3)
        y1 = y0 - wax + 1
        t = (y1 - yy) / tall
        wide = 8.6 * np.sqrt(np.clip(t + 0.06, 0, 1)) * np.clip(1.04 - t, 0, 1) ** 0.75
        x1 = x0 + sway * tall * np.clip(t, 0, 1) ** 2
        lay(np.exp(-(((xx - x1) / 15) ** 2 + ((yy - y1 + tall * .45) / 19) ** 2)) * 0.62, (0.99, 0.74, 0.38))
        lay(np.clip(wide - np.abs(xx - x1) + 0.4, 0, 1) * (t > -0.06) * (t < 1.04), (1.0, 0.82, 0.44), .8)
        lay(np.clip(wide * 0.6 - np.abs(xx - x1) + 0.4, 0, 1) * (t > 0.05) * (t < 0.80), (1.0, 0.97, 0.82), .6)
    return can, hgt


# ---------------------------------------------------------------- three hundred years
def craquelure(rng, ease, counts=(70, 700, 900)):
    """Old cracks: a few run far, others leave them at an angle and stop where they meet one. ease (0..1): how readily the paint breaks here."""
    seen = np.zeros((H // 2 + 1, W // 2 + 1), np.int32)
    crowd = np.zeros((H // 24 + 1, W // 24 + 1), np.float32)
    im = Image.new('L', (W * 2, H * 2), 0)
    d = ImageDraw.Draw(im)
    nodes, own = [], 0
    for lvl, (n, lo, hi, width, wander) in enumerate(zip(counts, (260, 40, 14), (1100, 280, 70), (2, 2, 1), (.10, .13, .16))):
        old = list(nodes)
        for _ in range(n):
            own += 1
            if old and rng.random() < .85:
                x, y, b = old[rng.integers(len(old))]
                a0 = b + (-1, 1)[rng.integers(2)] * rng.normal(1.45, .25)
            else:
                x, y, a0 = rng.uniform(2, W - 2), rng.uniform(2, H - 2), rng.uniform(0, 6.283)
            if ease[int(y), int(x)] < rng.random() * .8 or crowd[int(y) // 24, int(x) // 24] > (20, 14, 26)[lvl]:
                continue
            life, off, pts, k = lo * (hi / lo) ** rng.random(), 0.0, [(x, y)], 0
            while life > 0:
                off = .93 * off + rng.normal(0, wander)              # it wavers, and keeps its way
                if rng.random() < .02:
                    a0 += rng.normal(0, .35)
                a = a0 + off
                x, y = x + 3 * np.cos(a), y + 3 * np.sin(a)
                if not (1 <= x < W - 1 and 1 <= y < H - 1):
                    break
                life -= 3 if ease[int(y), int(x)] > .35 else 9
                j, i, k = int(y) // 2, int(x) // 2, k + 1
                pts.append((x, y))
                if k > 2 and seen[j, i] and seen[j, i] != own:
                    break
                seen[j, i] = own
                crowd[int(y) // 24, int(x) // 24] += 1
                if k % 3 == 0:
                    nodes.append((x, y, a))
            q = [(2 * u, 2 * v) for u, v in pts]
            m = max(2, int(len(q) * .75))
            if len(q) > 3:
                d.line(q[:m], 255, width)
                d.line(q[m - 1:], 185, max(1, width - 1))            # and closes toward its end
    return np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255


def age(can, hgt, rng):
    lum = can.mean(-1)
    can = lerp(lum[..., None], can, .90)                                # the reds have faded
    # raking light over the ridges of the paint
    hh = ndi.gaussian_filter(hgt, 0.95)
    gx, gy = np.gradient(hh, axis=1), np.gradient(hh, axis=0)
    rel = np.clip(-(gx * 0.55 + gy * 0.85), -0.6, 0.6)
    can = can * (1 + rel * 0.34)[..., None] + (np.clip(rel, 0, 1) * 0.03)[..., None]
    # weave, where the paint is thin
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    weave = (np.sin(xx * 1.9 + 0.6 * np.sin(yy * 0.05)) + np.sin(yy * 1.9 + 0.6 * np.sin(xx * 0.04))) * 0.5
    can = can * (1 + 0.022 * weave * np.clip(1 - lum * 1.8, 0, 1))[..., None]
    # cracks
    big = ndi.zoom(ndi.gaussian_filter(rng.standard_normal((H // 8 + 1, W // 8 + 1)), 9), 8, order=1)[:H, :W]
    big = big / big.std()
    ease = np.clip(.10 + .22 * big + .85 * smooth(.16, .55, ndi.gaussian_filter(lum, 7)), .04, .55)
    c = craquelure(rng, ease) * lerp(.4, 1, smooth(.15, .5, lum))
    can = can * (1 - .21 * c)[..., None]
    can = can + (np.roll(np.roll(c, 1, 0), 1, 1) * 0.03 * lum)[..., None]
    # varnish: gold-brown, thicker in the corners, with a little grime below
    r = np.sqrt(((xx - W * .5) / (W * .62)) ** 2 + ((yy - H * .50) / (H * .62)) ** 2)
    v = np.clip(0.34 + 0.50 * smooth(0.55, 1.35, r) + 0.045 * big, 0, 1)[..., None]
    can = can * lerp(np.ones(3), np.array([0.95, 0.83, 0.62]), v)
    can = can + v * np.array([0.026, 0.016, 0.004])
    g = smooth(H * 0.90, H * 1.02, yy + 14 * big)[..., None]
    can = can * (1 - 0.26 * g) + g * np.array([0.022, 0.018, 0.014])
    return can


def paint(variant=0):
    rng = np.random.default_rng(1741)
    img, kind, best, N, d = study(rng)
    small = tone(img).astype(np.float32)
    ref = small
    ang = directions(kind, best, N, d, ref, rng)
    can, hgt = brushwork(ref, ang, rng)
    fine = ref - np.stack([ndi.gaussian_filter(ref[..., c], 5) for c in range(3)], -1)
    can = lerp(can, ref, .34) + .13 * fine                              # a thin glaze, and the drawing brought back through it
    can, hgt = flames(can, hgt, best)
    can, hgt = scatter(can, hgt, np.random.default_rng(88), d[3])
    can, hgt = flurry(can, hgt, np.random.default_rng(612))
    return np.clip(age(can, hgt, rng), 0, 1).astype(np.float64)
