"""An empty throne of black oak and tarnished gold on three worn steps, in the light of a window out of the picture."""
import numpy as np
from scipy import ndimage as ndi

TITLE = 'The Seat, Lately Vacated'
FRAME = 'black and gold'
VARIANTS = 1

H, W = 1360, 1000
F32 = np.float32

# ---- the room, in meters: X right, Y up, Z away from the eye ------------------------------------
EYE = 3.1                       # height of the eye
FOC = 1640.0                     # focal length in pixels
HOR = 450.0                      # row of the horizon
CX = 500.0
TX, TZ = -1.02, 9.7              # where the throne stands
PHI = np.radians(17.5)           # how far it is turned to the light
S_ = np.array([np.cos(PHI), -np.sin(PHI)])      # its right side, in (X, Z)
F_ = np.array([-np.sin(PHI), -np.cos(PHI)])     # its front
DAIS = 0.54
STEP = DAIS / 3
AZ, EL = np.radians(62.5), np.radians(45.0)     # the light: from high on the left, and behind
LW = np.array([-np.cos(AZ) * np.cos(EL), np.sin(EL), np.sin(AZ) * np.cos(EL)])
LL = np.array([LW[0] * S_[0] + LW[2] * S_[1], LW[1], LW[0] * F_[0] + LW[2] * F_[1]])   # the same, seen from the throne
FILL = 1.18
WALLX, WALLZ = -6.4, -4.2        # the window wall and the back wall, in the throne's own axes


def _local(X, Y, Z):
    dx, dz = X - TX, Z - TZ
    return (dx * S_[0] + dz * S_[1]).astype(F32), Y.astype(F32), (dx * F_[0] + dz * F_[1]).astype(F32)


# ---- small solids (distance fields) ---------------------------------------------------------------
def _box(x, y, z, hx, hy, hz, r=0.012):
    qx, qy, qz = np.abs(x) - hx + r, np.abs(y) - hy + r, np.abs(z) - hz + r
    o = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
    return o + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - r


def _sph(x, y, z, r):
    return np.sqrt(x * x + y * y + z * z) - r


def _rod(x, y, z, hy, r):
    a = np.sqrt(x * x + z * z) - r
    b = np.abs(y) - hy
    return np.minimum(np.maximum(a, b), 0) + np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2)


GAB0, GABT = 2.16, 2.78          # the gable: where it springs and where it ends


def _tall(y):
    """The back is drawn a little taller than it was first measured."""
    return np.where(y > 1.12, 1.12 + (y - 1.12) / 1.09, y)


def _wood(x, y, z, leaves=True):
    """The throne without the cloth; y from the top of the dais."""
    ax = np.abs(x)
    y = _tall(y)
    d = _box(x, y - .07, z, .66, .07, .52)
    d = np.minimum(d, _box(x, y - .30, z + .02, .52, .22, .37))
    d = np.minimum(d, _box(x, y - .545, z, .60, .045, .45, .02))
    # front posts with a scroll at the hand
    d = np.minimum(d, _box(ax - .57, y - .47, z - .40, .06, .40, .06))
    yy, zz = y - .93, z - .45
    rr = np.sqrt(yy * yy + zz * zz)
    d = np.minimum(d, np.maximum(rr - .105, np.abs(ax - .57) - .075))
    d = np.minimum(d, np.maximum(np.abs(rr - .085) - .02, np.abs(ax - .57) - .09))
    # arm, and the spindles under it
    d = np.minimum(d, _box(ax - .57, y - .93, z, .065, .045, .42, .02))
    zs = z - np.clip(np.round((z + .02) / .19), -1, 1) * .19 + .02
    sp = _rod(ax - .57, y - .74, zs, .16, .024)
    sp = np.minimum(sp, _sph(ax - .57, y - .74, zs, .046))
    d = np.minimum(d, sp)
    # the tall back
    d = np.minimum(d, _box(ax - .57, y - 1.13, z + .43, .072, 1.13, .072))
    d = np.minimum(d, _box(ax - .57, y - 2.28, z + .43, .095, .035, .095))
    d = np.minimum(d, _sph(ax - .57, y - 2.38, z + .43, .066))
    k = np.sqrt((ax - .57) ** 2 + (z + .43) ** 2)
    d = np.minimum(d, np.maximum((k - .040) + .145 * (y - 2.42), 2.40 - y))
    d = np.minimum(d, _box(x, y - 1.35, z + .44, .52, .86, .035))
    d = np.minimum(d, _box(x, y - 1.06, z + .43, .52, .045, .062))
    d = np.minimum(d, _box(x, y - 2.17, z + .43, .54, .038, .07))
    # gable, pierced by a round
    slope = (GABT - GAB0) / .56
    n = 1 / np.sqrt(1 + slope * slope)
    g = ((y - GABT) + slope * ax) * n
    e = np.maximum(np.maximum(g, GAB0 - y), np.abs(z + .43) - .04)
    ro = np.sqrt(x * x + (y - 2.39) ** 2)
    e = np.maximum(e, .115 - ro)
    e = np.minimum(e, np.maximum(np.maximum(np.abs(g) - .026, np.abs(z + .43) - .07), 2.14 - y))
    e = np.minimum(e, np.sqrt((ro - .130) ** 2 + (z + .43) ** 2) - .021)
    d = np.minimum(d, e)
    # leaves up the slope; at the top the two rafters cross and curl over, as on the old northern houses
    t = np.clip(np.round((ax - .16) / .13), 0, 2) * .13 + .16
    if leaves:
        d = np.minimum(d, _sph(ax - t - .03, y - (GABT - slope * t) - .05, z + .43, .034))
    q, _, u = _pathdist(ax, y, HORN)
    d = np.minimum(d, np.sqrt(q * q + (z + .43) ** 2) - (.037 - .034 * u))
    return d


def _pathdist(a, b, pts):
    """Distance to a chain of points, which side, and how far along."""
    best, side, run = None, None, None
    acc = 0.0
    for (a0, b0), (a1, b1) in zip(pts[:-1], pts[1:]):
        ux, uy = a1 - a0, b1 - b0
        L = np.hypot(ux, uy)
        t = np.clip(((a - a0) * ux + (b - b0) * uy) / (L * L), 0, 1)
        ex, ey = a - a0 - t * ux, b - b0 - t * uy
        d = np.sqrt(ex * ex + ey * ey)
        sg = np.where(ux * ey - uy * ex >= 0, 1, -1).astype(F32)
        if best is None:
            best, side, run = d, sg, t * L
        else:
            m = d < best
            best, side, run = np.where(m, d, best), np.where(m, sg, side), np.where(m, acc + t * L, run)
        acc += L
    return best, side, run


HORN = [(-.06, 2.68), (.06, 2.86), (.15, 3.02), (.195, 3.14), (.20, 3.25)]
ARM = [(.735, .30), (.725, .60), (.70, .93), (.64, 1.025), (.55, 1.03), (.465, .97), (.42, .80), (.36, .66), (.22, .625)]
SPILL = [(-.15, .63), (.20, .625), (.44, .63), (.535, .58), (.555, .40), (.56, .22), (.60, .165), (.70, .05), (.84, .025)]


def _cloth(x, y, z):
    # over the arm
    d, sd, r = _pathdist(x, y, ARM)
    k = .5 + .5 * np.abs(r - .85) / .8
    fold = np.sin(z * 31 + 2.3 * np.sin(r * 2.6)) * .55 + np.sin(z * 17 + 1.0 - r * 2.2) * .45
    hem = .33 + .05 * np.sin(r * 5 + 1) + .07 * np.clip((r - .9), 0, 1)
    a = np.maximum(np.abs(d * sd - .026 * k * fold) - .012, np.abs(z - .06 - .05 * r) - hem)
    # and off the front of the seat
    d, sd, r = _pathdist(z, y, SPILL)
    c = .31 - .16 * np.clip(r - .5, 0, 1.0)
    w = .20 + .05 * np.sin(r * 4.0) + .10 * np.clip(r - .85, 0, .5)
    fold = np.sin((x - c) * 38 + 1.4 * np.sin(r * 4)) * .6 + np.sin((x - c) * 21 + r * 3.0) * .5
    b = np.maximum(np.abs(d * sd - .028 * (.45 + np.clip(r, 0, 1)) * fold) - .012, np.abs(x - c) - w)
    return np.minimum(a, b)


def _throne(x, y, z):
    return np.minimum(_wood(x, y, z), _cloth(x, y, z))


def _outline(x, y, z):
    """What is left of it in the shadow on the floor: small things melt away over that distance."""
    return np.minimum(_wood(x, y, z, False), _cloth(x, y, z))


STEPS = [(1.82, 1.66), (1.42, 1.32), (1.02, .98)]      # half width and half depth, from the floor up
STEPZ = .22


def _dais(x, y, z):
    """Three steps, hollowed in the middle by feet; y from the floor."""
    d = None
    for i, (hx, hz) in enumerate(STEPS):
        top = STEP * (i + 1)
        dip = .060 * np.exp(-(x + .05) ** 2 / .22) * np.clip((z - STEPZ - hz + .5) / .5, 0, 1)
        chip = .006 * np.sin(x * 5.3 + i * 2) * np.sin(x * 13.7 + 1.7 * np.sin(x * 3) + i) + .003 * np.sin(z * 11 + 2 * np.sin(z * 4) + i)
        b = _box(x, y - top / 2 + dip + chip, z - STEPZ + chip, hx, top / 2, hz, .028)
        d = b if d is None else np.minimum(d, b)
    return d


def _march(f, o, d, tn, tf, n=70, k=.8, eps=.0015):
    """o, d: lists of three arrays; returns the distance along the ray, inf where nothing is met."""
    out = np.full(tn.shape, np.inf, F32)
    idx = np.flatnonzero(tf > tn)
    t = tn[idx].astype(F32)
    for _ in range(n):
        if len(idx) == 0:
            break
        s = f(o[0][idx] + d[0][idx] * t, o[1][idx] + d[1][idx] * t, o[2][idx] + d[2][idx] * t)
        hit = s < eps
        out[idx[hit]] = t[hit]
        t = t + np.maximum(s * k, eps)
        keep = ~hit & (t < tf[idx])
        idx, t = idx[keep], t[keep]
    return out


def _slab(o, d, lo, hi):
    tn, tf = np.full(o[0].shape, 1e-3, F32), np.full(o[0].shape, 1e4, F32)
    for a in range(3):
        inv = 1.0 / np.where(np.abs(d[a]) < 1e-7, 1e-7, d[a])
        t0, t1 = (lo[a] - o[a]) * inv, (hi[a] - o[a]) * inv
        tn = np.maximum(tn, np.minimum(t0, t1))
        tf = np.minimum(tf, np.maximum(t0, t1))
    return tn, tf


def _normal(f, x, y, z, e=.003):
    n = np.stack([f(x + e, y, z) - f(x - e, y, z), f(x, y + e, z) - f(x, y - e, z), f(x, y, z + e) - f(x, y, z - e)], -1)
    return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)


def _noise(rng, shape, sig, out=None):
    """Soft noise, mean 0, about unit spread."""
    s = np.broadcast_to(np.atleast_1d(np.array(sig, float)), (2,))
    q = [max(1, int(v / 2.5)) for v in s]
    a = rng.standard_normal((shape[0] // q[0] + 6, shape[1] // q[1] + 6))
    a = ndi.gaussian_filter(a, [s[0] / q[0], s[1] / q[1]])
    if max(q) > 1:
        a = ndi.zoom(a, q, order=1)
    a = a[:shape[0], :shape[1]]
    return ((a - a.mean()) / a.std()).astype(F32)


def _ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---- the light -------------------------------------------------------------------------------------
class _Shadow:
    """What the throne keeps the window from, seen along the light."""
    def __init__(self, n=560):
        l = LL / np.linalg.norm(LL)
        u = np.cross([0, 1, 0], l); u /= np.linalg.norm(u)
        v = np.cross(l, u)
        self.l, self.u, self.v = l, u, v
        c = np.array([0, 1.70, 0.05])
        self.c, self.r, self.n = c, 2.1, n
        g = (np.arange(n) + .5) / n * 2 * self.r - self.r
        U, V = np.meshgrid(g, g)
        U, V = U.ravel(), V.ravel()
        o = [(c[a] + u[a] * U + v[a] * V + l[a] * 4).astype(F32) for a in range(3)]
        d = [np.full(U.shape, -l[a], F32) for a in range(3)]
        tn, tf = _slab(o, d, (-.9, -.02, -.65), (.9, 3.55, .98))
        self.t = _march(_outline, o, d, tn, tf, 60, .85, .003).reshape(n, n)

    def __call__(self, x, y, z, soft=.017, taps=17, bias=.03):
        """x, y, z in the throne's axes, y from the top of the dais; 1 in the light."""
        px, py, pz = x - self.c[0], y - self.c[1], z - self.c[2]
        a = (px * self.u[0] + py * self.u[1] + pz * self.u[2] + self.r) / (2 * self.r) * self.n - .5
        b = (px * self.v[0] + py * self.v[1] + pz * self.v[2] + self.r) / (2 * self.r) * self.n - .5
        t = 4 - (px * self.l[0] + py * self.l[1] + pz * self.l[2])
        rad = (.3 + np.clip(t - 3.2, 0, 6) * soft / (2 * self.r) * self.n)
        out = np.zeros(x.shape, F32)
        for i in range(taps):
            an, q = i * 2.39996, np.sqrt((i + .5) / taps)
            ia = np.rint(a + np.cos(an) * q * rad).astype(int)
            ib = np.rint(b + np.sin(an) * q * rad).astype(int)
            ok = (ia >= 0) & (ia < self.n) & (ib >= 0) & (ib < self.n)
            s = self.t[np.clip(ib, 0, self.n - 1), np.clip(ia, 0, self.n - 1)]
            out += np.where(ok & (s < t - bias), 0, 1)
        return out / taps


LH = np.array([LL[0], LL[2]]) / np.hypot(LL[0], LL[2])        # the way to the window, on the floor
WDIST, WHW = 7.0, 1.16                                        # how far off it is, half its width
WLO = (WDIST - 1.75) * np.tan(EL)
WTOP = DAIS + 4.02 + WDIST * np.tan(EL)
WSP = WTOP - 2.55


def _window(x, y, z, soft=.03):
    """In the throne's axes, y from the floor: how much of the window a point sees."""
    w = z + .12
    t = WDIST - (x * LH[0] + w * LH[1])
    zz, yy = -x * LH[1] + w * LH[0] - .12, y + t * np.tan(EL)
    s = soft + .005 * np.abs(t)
    up = np.clip((yy - WSP) / (WTOP - WSP), 0, 1)
    hw = WHW * (np.sqrt(9 - 5 * up * up) - 2)           # a pointed head
    m = _ss(-s, s, hw - np.abs(zz)) * _ss(-s, s, yy - WLO) * _ss(-s, s, WTOP - yy)
    return m.astype(F32)


# ---- carving ---------------------------------------------------------------------------------------
def _braid(u, v, w, pitch, strand):
    """Two bands crossing up a strip of half width w: height 0..1."""
    a = np.sin(v / pitch * np.pi) * w
    b = -a
    da, db = np.abs(u - a), np.abs(u - b)
    ha = np.clip(1 - (da / strand) ** 2, 0, 1)
    hb = np.clip(1 - (db / strand) ** 2, 0, 1)
    over = np.cos(v / pitch * np.pi) > 0
    return np.where(over, np.maximum(ha, hb * .72 * (ha <= 0)), np.maximum(hb, ha * .72 * (hb <= 0)))


def _rings(x, y):
    """A chain of rings up the middle of the panel, each through the next, and scrolls beside it."""
    P, R, w = .222, .150, .027
    k = np.floor(y / P)
    c = np.zeros(x.shape, F32)
    for o in (0, 1):                               # the ring below, then the one above
        yc = (k + o) * P
        r = np.sqrt(x * x + ((y - yc) * .98) ** 2)
        b = np.clip(1 - ((r - R) / w) ** 2, 0, 1) * ((yc > .1) & (yc < .95))
        over = ((x > 0) == (o == 1))
        c = np.where(over, np.where(b > 0, b, c), np.maximum(c, b * (c <= 0)))
    ax = np.abs(x)
    q = np.abs(y % P - P / 2) / (P / 2)            # and a strap laced across it in lozenges
    a = np.abs(ax / .205 + q - 1) * .085
    lz = np.clip(1 - (a / .017) ** 2, 0, 1) * (y > .06) * (y < .96)
    c = np.where((ax > .11) & (lz > 0), lz, np.maximum(c, .85 * lz * (c <= 0)))
    yy = (y - P / 2) % P - P / 2                   # scrolls between the chain and the border
    cx = ax - .315
    r = np.sqrt(cx * cx + yy * yy)
    t = np.arctan2(yy, cx) / (2 * np.pi)
    arm = np.abs((r / .044 - t) % 1 - .5) * .044
    sc = np.clip(1 - (arm / .0135) ** 2, 0, 1) * (r < .088)
    stem = np.clip(1 - ((ax - .415 - .012 * np.sin(y / P * 2 * np.pi)) / .015) ** 2, 0, 1)
    dia = np.clip(1 - (np.abs(ax) + np.abs((y + P / 2) % P - P / 2)) / .035, 0, 1)
    return np.maximum(np.maximum(c, .85 * sc * (c <= 0)), np.maximum(.8 * stem, dia))


def _carve(x, y, z):
    """Height of the carving (0..1) and where the gold still sits, on the throne."""
    ax = np.abs(x)
    y = _tall(y)
    h = np.zeros(x.shape, F32)
    g = np.zeros(x.shape, F32)
    pan = (z > -.42) & (z < -.33) & (ax < .49) & (y > 1.10) & (y < 2.11)
    c = _rings(x, y - 1.09)
    edge = _ss(.44, .455, ax) + _ss(1.17, 1.155, y) + _ss(2.05, 2.065, y)
    h = np.where(pan, np.maximum(c, np.clip(edge, 0, 1)), h)
    g = np.where(pan, np.clip(c * 1.9 - .5, 0, 1) * .62 + np.clip(edge, 0, 1) * .6, g)
    low = (z > -.42) & (z < -.33) & (ax < .49) & (y > .6) & (y < 1.01)
    fl = .5 + .5 * np.cos(x * 2 * np.pi / .125)
    h = np.where(low, fl, h)
    post = (np.abs(ax - .57) < .08) & (y < 2.24) & (z < -.33)
    h = np.where(post, _braid(np.where(np.abs(ax - .57) < .066, ax - .57, z + .43), y, .036, .125, .024), h)
    g = np.where(post, np.clip(h * 1.4 - .6, 0, 1) * .35, g)
    fp = (np.abs(ax - .57) < .07) & (y > .1) & (y < .84) & (z > .3)
    h = np.where(fp, _braid(np.where(z > .455, ax - .57, z - .40), y, .032, .105, .021), h)
    g = np.where(fp, np.clip(h * 1.4 - .6, 0, 1) * .4, g)
    un = (y > .14) & (y < .50) & (z > .33) & (ax < .52)
    q = (x + 1.04) % .208 - .104
    ar = np.where(y < .34, np.abs(np.abs(q) - .078), np.abs(np.sqrt(q * q + (y - .34) ** 2) - .078))
    h = np.where(un, _ss(.026, .012, ar), h)
    g = np.where(un, _ss(.02, .010, ar) * .7, g)
    band = (np.abs(y - .545) < .05) & (z > .38)
    g = np.where(band, .55 + .45 * (np.cos(x * 2 * np.pi / .08) > .2), g)
    h = np.where(band, .5 + .5 * np.cos(x * 2 * np.pi / .08), h)
    ro = np.sqrt((y - .93) ** 2 + (z - .45) ** 2)
    sc = (ro < .11) & (np.abs(ax - .57) > .06)
    g = np.where(sc, .85, g)
    h = np.where(sc, .5 + .5 * np.cos(ro * 160 + 2 * np.arctan2(y - .93, z - .45)), h)
    top = y > 2.20
    rr = np.sqrt(x * x + (y - 2.39) ** 2)
    g = np.where(top, .12, g)
    g = np.where(top & (np.abs(rr - .130) < .028), .95, g)
    slope = (GABT - GAB0) / .56
    gg = np.abs((y - GABT) + slope * ax) / np.sqrt(1 + slope * slope)
    g = np.where(top & (gg < .035) & (ax < .55), .85, g)
    g = np.where(top & (ax > .45), .85, g)
    g = np.where(y > 2.80, .25 + .75 * _ss(2.98, 3.06, y), g)
    rail = (np.abs(y - 2.17) < .042) | (np.abs(y - 1.06) < .05)
    rail &= (ax < .5) & (z > -.40) & (z < -.3)
    g = np.where(rail, .45, g)
    h = np.where(rail, .5 + .5 * np.cos(x * 2 * np.pi / .07), h)
    return h.astype(F32), np.clip(g, 0, 1).astype(F32)


# ---- the study: what is there and how the light finds it (linear light) ------------------------------
def _study(rng):
    jj, ii = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5)
    dX, dY, dZ = (jj - CX) / FOC, (HOR - ii) / FOC, np.ones((H, W))
    ox, oy, oz = _local(np.zeros(1), np.array([EYE]), np.zeros(1))
    o = [np.full(H * W, v[0], F32) for v in (ox, oy, oz)]
    d = [(dX * S_[0] + dZ * S_[1]).ravel().astype(F32), dY.ravel().astype(F32), (dX * F_[0] + dZ * F_[1]).ravel().astype(F32)]
    n = H * W
    T = np.full(n, 1e4, F32)
    mat = np.zeros(n, np.int8)            # 0 nothing 1 floor 2 back wall 3 side wall 4 pillar 5 step 6 throne 7 cloth
    N = np.zeros((n, 3), F32)

    def put(t, k, nor):
        m = (t > .01) & (t < T)
        T[m] = t[m]
        mat[m] = k
        N[m] = nor[m] if getattr(nor, 'ndim', 1) == 2 else nor
    put(np.where(d[1] < -1e-5, -o[1] / np.minimum(d[1], -1e-5), np.inf), 1, np.array([0, 1, 0], F32))
    put(np.where(d[2] < 0, (WALLZ - o[2]) / np.where(d[2] < 0, d[2], 1), np.inf), 2, np.array([0, 0, 1], F32))
    put(np.where(d[0] < 0, (WALLX - o[0]) / np.where(d[0] < 0, d[0], 1), np.inf), 3, np.array([1, 0, 0], F32))
    for px, pz, r in PILLARS:
        A = d[0] ** 2 + d[2] ** 2
        qx, qz = o[0] - px, o[2] - pz
        for lo, hi, rr in ((0, .28, r * 1.35), (.28, .42, r * 1.18), (.42, 60, r)):
            B = qx * d[0] + qz * d[2]
            D = B * B - A * (qx * qx + qz * qz - rr * rr)
            t = np.where(D > 0, (-B - np.sqrt(np.maximum(D, 0))) / A, np.inf)
            yy = o[1] + d[1] * np.where(np.isfinite(t), t, 0)
            t = np.where((yy >= lo) & (yy < hi), t, np.inf)
            tt = np.where(np.isfinite(t), t, 0)
            put(t, 4, np.stack([(qx + d[0] * tt) / rr, 0 * tt, (qz + d[2] * tt) / rr], -1))
    tn, tf = _slab(o, d, (-1.9, -.01, -1.5), (1.9, DAIS + .02, 1.95))
    t = _march(_dais, o, d, tn, np.minimum(tf, T), 50, .9)
    m = np.flatnonzero(np.isfinite(t))
    p = [o[a][m] + d[a][m] * t[m] for a in range(3)]
    N[m], T[m], mat[m] = _normal(_dais, *p, e=.006), t[m], 5
    o2 = [o[0], o[1] - DAIS, o[2]]
    tn, tf = _slab(o2, d, (-.9, -.02, -.65), (.9, 3.55, .98))
    t = _march(_throne, o2, d, tn, np.minimum(tf, T), 90, .8)
    m = np.flatnonzero(np.isfinite(t))
    p = [o2[a][m] + d[a][m] * t[m] for a in range(3)]
    cl = _cloth(*p) < _wood(*p)
    N[m], T[m], mat[m] = _normal(_throne, *p), t[m], np.where(cl, 7, 6)
    thr = m

    P = [o[a] + d[a] * T for a in range(3)]
    ao = np.ones(n, F32)
    q = P[0][thr], P[1][thr] - DAIS, P[2][thr]
    occ = 0
    for k, w in ((.03, .5), (.08, .3), (.18, .2)):
        occ = occ + w * np.clip(1 - _throne(q[0] + N[thr, 0] * k, q[1] + N[thr, 1] * k, q[2] + N[thr, 2] * k) / k, 0, 1)
    ao[thr] = 1 - occ
    m = np.flatnonzero((mat == 5) | (mat == 1))
    q = P[0][m], P[1][m], P[2][m]
    occ = 0
    for k, w in ((.05, .20), (.16, .36)):
        a_ = _dais(q[0] + N[m, 0] * k, q[1] + N[m, 1] * k, q[2] + N[m, 2] * k)
        occ = occ + w * np.clip(1 - a_ / k, 0, 1)
    for k, w in ((.08, .45), (.25, .4)):
        b_ = _throne(q[0] + N[m, 0] * k, q[1] + N[m, 1] * k - DAIS, q[2] + N[m, 2] * k)
        occ = occ + w * np.clip(1 - np.maximum(b_, 0) / k, 0, 1)
    ao[m] = np.clip(1 - occ, .1, 1)

    # carving: tilt the skin by the slope of the pattern
    h = np.zeros(n, F32)
    gold = np.zeros(n, F32)
    w6 = thr[mat[thr] == 6]
    q = [P[0][w6], P[1][w6] - DAIS, P[2][w6]]
    h0, g0 = _carve(*q)
    e = .006
    G = np.stack([_carve(q[0] + e, q[1], q[2])[0] - h0, _carve(q[0], q[1] + e, q[2])[0] - h0, 0 * h0], -1) / e * .013
    nn = N[w6] - G * (1 - np.abs(N[w6]))
    N[w6] = nn / np.linalg.norm(nn, axis=1, keepdims=True)
    h[w6], gold[w6] = h0, g0
    ao[w6] *= .55 + .45 * np.where(g0 > 0, np.clip(h0 + .1, 0, 1), 1)

    sh = _Shadow()
    lit = _window(*P) * np.clip(N @ LL.astype(F32), 0, 1)
    k = np.flatnonzero(lit > .002)
    q = [P[0][k] + N[k, 0] * .02, P[1][k] - DAIS + N[k, 1] * .02, P[2][k] + N[k, 2] * .02]
    lit[k] *= sh(*q)
    lit[mat == 4] *= .35

    return dict(P=P, N=N, T=T, mat=mat, ao=ao, h=h, gold=gold, lit=lit, sh=sh, d=d, o=o)


PILLARS = [(-3.0, -2.6, .42), (2.05, -2.6, .42), (-3.0, -7.0, .4)]


def _color(s, rng):
    P, N, mat, lit, ao, gold, h = (s[k] for k in ('P', 'N', 'mat', 'lit', 'ao', 'gold', 'h'))
    n = H * W
    x, y, z = P
    sun = np.array([1.0, .86, .62], F32) * 5.2
    sky = np.array([.115, .165, .25], F32)
    alb = np.zeros((n, 3), F32)
    n1 = _noise(rng, (H, W), 5).ravel()
    n2 = _noise(rng, (H, W), 26).ravel()
    # stone: flags and joints in the floor, courses in the wall
    stone = np.array([.235, .205, .165], F32)
    alb[:] = stone
    alb *= (1 + .10 * n1 + .13 * n2)[:, None]
    m = (mat == 1) | ((mat == 5) & (N[:, 1] > .7))
    big = np.where(mat == 1, 1.0, .82)
    row = np.floor((z + 20) / (.72 * big))
    fx = (x + 20 + row * .37) / (1.05 * big) % 1
    fz = (z + 20) / (.72 * big) % 1
    j = np.minimum(np.minimum(fx, 1 - fx) * 1.05, np.minimum(fz, 1 - fz) * .72)
    cell = np.sin(row * 12.9 + np.floor((x + 20 + row * .37) / (1.05 * big)) * 78.2) * 43758.5
    cell = cell - np.floor(cell)
    alb = np.where(m[:, None], alb * (.80 + .40 * cell)[:, None] * (1 - .62 * _ss(.022, .006, j))[:, None], alb)
    alb = np.where((m & (cell > .55))[:, None], alb * np.array([1.05, .97, .88], F32), alb)
    # wood, gold, cloth
    m = mat == 6
    grain = _noise(rng, (H, W), (22, 1.6)).ravel()
    oak = np.array([.036, .0235, .0175], F32) * (1 + .22 * grain + .10 * n2)[:, None]
    au = np.array([.40, .255, .090], F32) * (1 + .18 * n1)[:, None]
    worn = np.clip(gold * (1.02 + .22 * _noise(rng, (H, W), 9).ravel() + .20 * n1), 0, 1)
    wood = oak * (1 - worn[:, None]) + au * worn[:, None]
    alb = np.where(m[:, None], wood, alb)
    red = np.array([.082, .0195, .0165], F32) * (1 + .08 * n1 + .08 * n2)[:, None]
    alb = np.where((mat == 7)[:, None], red, alb)
    # ---- light
    amb = (.45 + .55 * np.clip(N[:, 1] * .6 + .4, 0, 1)) * ao
    far = np.exp(-np.maximum(s['T'] - 7.5, 0) / 5.5)
    amb = amb * (.30 + .70 * far)
    fall = np.where(mat <= 5, .36 + .66 * np.exp(-np.maximum((x - .1) ** 2 + (z - .8) ** 2 - .6, 0) / 4.2), 1)
    fall = fall * (1 + .10 * n2 + .07 * n1)
    C = alb * (sky * amb[:, None] + sun * (lit * fall)[:, None])
    # the edges the window finds from behind
    Tm = s['T'].reshape(H, W)
    in_ = (mat >= 6).reshape(H, W)
    rim2 = np.zeros((H, W), F32)
    for k, wt in ((2, .5), (4, .35), (7, .15)):
        jump = np.roll(Tm, (k, int(k * .7)), (0, 1)) - Tm
        rim2 += wt * in_ * _ss(.05, .22, jump)
    seen = np.zeros(n, F32)
    k = np.flatnonzero(in_)
    seen[k] = _window(x[k], y[k], z[k])
    rim2 = rim2.ravel() * seen * np.clip(.75 + .35 * n1 + .25 * n2, 0, 1.3)
    C += (alb * 2.6 + .035) * sun * (rim2 * .80)[:, None]
    # light thrown back by the lit steps and floor
    for (bx, by, bz, st, col) in ((.9, .1, 2.4, 1.7, (1, .74, .46)), (1.3, .6, .5, .5, (1, .78, .52)), (-1.3, .5, -.3, .5, (1, .80, .56))):
        vx, vy, vz = bx - x, by - y, bz - z
        r2 = vx * vx + vy * vy + vz * vz
        r = np.sqrt(r2)
        c = np.clip((N[:, 0] * vx + N[:, 1] * vy + N[:, 2] * vz) / r * .8 + .2, 0, 1)
        C += alb * np.array(col, F32) * (st * c / (r2 + .9) * ao * np.where(mat >= 6, 1.25, .42))[:, None]
    # and a softer light from the rest of the hall in front of it
    lf = np.array([-.42, .50, .76], F32)
    C += alb * np.array([.95, .86, .70], F32) * (FILL * np.clip(N @ lf * .85 + .15, 0, 1) * ao ** 1.5 * np.where(mat >= 6, 1, np.where(mat == 5, .30, 0)))[:, None]
    # gleam on gold, oak and worn stone
    D = np.stack(s['d'], -1)
    D = D / np.linalg.norm(D, axis=1, keepdims=True)
    hv = LL.astype(F32) - D
    hv /= np.linalg.norm(hv, axis=1, keepdims=True)
    sp = np.clip((N * hv).sum(1), 0, 1)
    see = lit > .002
    C += (sun * .32) * (see * (sp ** 26) * (mat == 6) * (.25 + 1.6 * worn) * ao)[:, None] * np.array([1, .82, .5], F32)
    C += (sun * .06) * (lit * sp ** 14 * ((mat == 1) | (mat == 5)))[:, None]
    # a colder rim from the dark end of the hall
    rim = np.clip(1 + (N * D).sum(1), 0, 1) ** 3
    C += np.array([.030, .043, .062], F32) * (rim * (mat >= 6) * ao)[:, None] * 1.3
    # the far wall: tall blind arches, courses of stone, a hanging nobody has taken down
    m = mat == 2
    bay = (x + 1.0 + 30) % 3.6 - 1.8
    sp_y = 5.2
    a = np.where(y < sp_y, np.abs(bay), np.sqrt(bay ** 2 + ((y - sp_y) * .8) ** 2))
    arch = _ss(1.22, 1.16, a)
    mold = np.exp(-((a - 1.27) / .06) ** 2) - np.exp(-((a - 1.13) / .06) ** 2)
    f = (1 - .45 * arch) * (1 + .9 * mold)
    cy = np.abs((y / .42) % 1 - .5) > .46
    f = f * np.where(cy, .75, 1)
    C = np.where(m[:, None], C * f[:, None], C)
    hang = m & (np.abs(bay) < .62) & (y > 1.45 + .10 * np.sin(x * 7.3) + .07 * np.sin(x * 19 + 1)) & (y < 5.4)
    fo = 1 + .35 * np.sin(bay * 24 + .5 * np.sin(y * 1.3))
    blue = np.array([.028, .047, .092], F32) * (fo * (1 + .2 * n2))[:, None] * far[:, None] * 1.25
    trim = _ss(.05, .01, np.abs(np.abs(bay + .03 * np.sin(y * 1.9)) - .52)) * (.55 + .45 * n2)
    blue += np.array([.070, .050, .022], F32) * (np.clip(trim, 0, 1) * fo * far)[:, None] * 1.35
    C = np.where(hang[:, None], blue, C)
    # height takes the light away
    up = np.exp(-np.maximum(y - 3.0, 0) / 6.0)
    C *= np.where(mat >= 5, 1, .35 + .65 * up)[:, None]
    # air: the dark has a color, and the beam stands in it
    fog = 1 - np.exp(-np.maximum(s['T'] - 6, 0) / 16)
    C = C * (1 - fog[:, None]) + np.array([.019, .026, .040], F32) * fog[:, None]
    return C.reshape(H, W, 3)


def _beam(s, rng):
    q = 4
    T = s['T'].reshape(H, W)[q // 2::q, q // 2::q]
    d = [a.reshape(H, W)[q // 2::q, q // 2::q] for a in s['d']]
    o = [a[0] for a in s['o']]
    acc = np.zeros(T.shape, F32)
    dust = _noise(rng, (T.shape[0], T.shape[1]), 16) * .11 + _noise(rng, T.shape, 5) * .06
    z0, z1, K = 3.0, 15.0, 56
    dt = (z1 - z0) / K
    jit = rng.random(T.shape).astype(F32)
    for k in range(K):
        t = z0 + (k + jit) * dt
        on = t < T
        x, y, z = o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t
        w = _window(x, y, z, .10) * on
        i = w > .01
        if i.any():
            w[i] *= s['sh'](x[i], y[i] - DAIS, z[i], soft=.0055, taps=3)
        acc += w * dt
    acc = ndi.gaussian_filter(acc * (1 + dust), 1.2)
    acc = ndi.zoom(acc, q, order=1)[:H, :W]
    vx, vy = CX + FOC * LW[0] / LW[2], HOR - FOC * LW[1] / LW[2]
    jj, ii = np.meshgrid(np.arange(W), np.arange(H))
    th = np.arctan2(jj - vx, ii - vy)
    ray = ndi.gaussian_filter1d(rng.standard_normal(900), 7) * 3.4 + ndi.gaussian_filter1d(rng.standard_normal(900), 22) * 5
    ray = np.interp(th, np.linspace(th.min(), th.max(), 900), ray)
    acc = acc * np.clip(1 + .10 * ray, .6, 1.5) * (.70 + .78 * _ss(H * .72, 0, ii)) * (.55 + .45 * _ss(-60, 230, jj))
    return acc


def _tone(C):
    C = np.maximum(C, 0)
    C = C * (1 + C / 2.2) / (1 + C)
    return np.where(C <= .0031308, C * 12.92, 1.055 * np.maximum(C, 1e-9) ** (1 / 2.4) - .055)


def _depthstudy():
    rng = np.random.default_rng(1709)
    s = _study(rng)
    C = _color(s, rng)
    B = _beam(s, rng)
    C = C + B[..., None] * np.array([.0215, .0180, .0125], F32)
    return _tone(C * 1.25).astype(F32), s, B


# ---- the hand: strokes over the study ----------------------------------------------------------------
class _Brush:
    """Bristle marks of one size, at every angle, a few of each."""
    NA, NV = 36, 5

    def __init__(self, rng, length, width, dry=.5):
        self.s = []
        R = int(np.ceil(np.hypot(length, width) / 2)) + 2
        g = np.arange(-R, R + 1)
        X, Y = np.meshgrid(g, g)
        for v in range(self.NV):
            nb = max(5, int(width / 1.3))
            br = np.clip(rng.normal(.74, .26, nb), .12, 1.0)
            end = rng.uniform(-.13, .13, nb)
            lift = rng.uniform(.45, 1, nb)
            bow = rng.uniform(-.10, .10)
            row = []
            for a in range(self.NA):
                t = a / self.NA * np.pi
                u = (X * np.cos(t) + Y * np.sin(t)) / (length / 2)
                w = (-X * np.sin(t) + Y * np.cos(t)) / (width / 2) + bow * (u * u - .4) * length / width
                k = np.clip((w + 1) / 2 * (nb - 1), 0, nb - 1)
                k0 = np.floor(k).astype(int)
                k1, f = np.minimum(k0 + 1, nb - 1), k - k0
                hair = br[k0] * (1 - f) + br[k1] * f
                e = end[k0] * (1 - f) + end[k1] * f
                body = _ss(1.12, .78, np.abs(w)) * _ss(1.05 + e, .80 + e, u) * _ss(-1.02 + e * .4, -.88 + e * .4, u)
                thin = 1 - dry * _ss(-.2, 1.0, u) * (1 - lift[k0])
                al = np.clip(body * (.35 + .65 * hair) * thin, 0, 1).astype(F32)
                row.append((al, (al * hair).astype(F32)))
            self.s.append(row)
        self.R = R


def _lay(cv, ht, br, rng, xs, ys, ang, col, op, thick):
    R = br.R
    vs = rng.integers(0, br.NV, len(xs))
    aa = np.rint(ang / np.pi * br.NA).astype(int) % br.NA
    flip = rng.random(len(xs)) < .5
    for x, y, a, v, c, o, th, fl in zip(xs.tolist(), ys.tolist(), aa.tolist(), vs.tolist(), col, op.tolist(), thick.tolist(), flip.tolist()):
        x0, x1, y0, y1 = max(x - R, 0), min(x + R + 1, W), max(y - R, 0), min(y + R + 1, H)
        if x1 <= x0 or y1 <= y0:
            continue
        al, hh = br.s[v][a]
        if fl:
            al, hh = al[::-1, ::-1], hh[::-1, ::-1]
        sl = (slice(y0 - y + R, y1 - y + R), slice(x0 - x + R, x1 - x + R))
        m = al[sl] * o
        p = cv[y0:y1, x0:x1]
        p += m[..., None] * (c - p)
        q = ht[y0:y1, x0:x1]
        q += m * (hh[sl] * th - q * .7)


def _flow(img, s):
    """Which way the brush goes: along the forms, and along the stones where there is no form."""
    mat = s['mat'].reshape(H, W)
    l = ndi.gaussian_filter(img @ np.array([.3, .59, .11], F32), 1.6)
    gx, gy = ndi.sobel(l, 1), ndi.sobel(l, 0)
    sg = 4.0
    a, b, c = (ndi.gaussian_filter(v, sg) for v in (gx * gx, gy * gy, gx * gy))
    along = .5 * np.arctan2(2 * c, a - b) + np.pi / 2
    coh = np.sqrt((a - b) ** 2 + 4 * c * c) / (a + b + 2e-4)
    # the lie of the place itself
    P = s['P']
    Xs = S_[0]; Zs = S_[1]
    zc = (s['T']).reshape(H, W)
    jj, ii = np.meshgrid(np.arange(W), np.arange(H))
    du = FOC / zc * Xs - (jj - CX) / zc * Zs
    dv = -(ii - HOR) / zc * Zs
    lie = np.arctan2(dv, du)
    lie = np.where(np.isin(mat, (2, 3, 4)), np.pi * .5, lie)
    lie = np.where(mat == 6, np.pi * .5, lie)
    w = np.clip(coh * 1.6, 0, 1) ** 1.5
    cx = np.cos(2 * along) * w + np.cos(2 * lie) * (1 - w)
    cy = np.sin(2 * along) * w + np.sin(2 * lie) * (1 - w)
    return (.5 * np.arctan2(cy, cx)).astype(F32), coh.astype(F32)


def _strokes(img, s, B, rng):
    mat = s['mat'].reshape(H, W)
    ang, coh = _flow(img, s)
    lum = img @ np.array([.3, .59, .11], F32)
    foc = ndi.gaussian_filter((mat >= 6).astype(F32), 14)
    foc = np.clip(foc * 1.3, 0, 1)
    thro = ndi.binary_dilation(mat >= 6, iterations=4)
    cv = np.empty((H, W, 3), F32)
    cv[:] = np.array([.25, .19, .135], F32)
    cv *= (1 + .10 * _noise(rng, (H, W), (3, 14)) + .06 * _noise(rng, (H, W), 60))[..., None]
    ht = np.zeros((H, W), F32)
    drift = np.stack([_noise(rng, (H, W), 34) for _ in range(3)], -1) * np.array([.011, .007, .012], F32)

    def go(br, n, blur, jit, spread, p=None, op=(.75, .98), body=1.0, sharp=0.):
        src = np.stack([ndi.gaussian_filter(img[..., k], blur) for k in range(3)], -1) if blur else img
        if sharp:
            src = src + sharp * (src - np.stack([ndi.gaussian_filter(src[..., k], 5) for k in range(3)], -1))
        if p is None:
            xs, ys = rng.integers(0, W, n), rng.integers(0, H, n)
        else:
            cp = np.cumsum(p.ravel().astype(np.float64))
            i = np.searchsorted(cp, rng.random(n) * cp[-1])
            i = np.minimum(i, H * W - 1)
            ys, xs = i // W, i % W
        c = src[ys, xs] + drift[ys, xs] * (.4 + 1.2 * lum[ys, xs, None])
        L = lum[ys, xs]
        v = rng.normal(0, jit, n)[:, None]
        t = rng.normal(0, jit * .55, n)[:, None]
        c = c * (1 + v) + t * np.array([.8, .1, -.9]) * (.12 + c)
        c = np.clip(c, .02, 1).astype(F32)
        a = ang[ys, xs] + rng.normal(0, spread, n) * (1.25 - .9 * np.clip(coh[ys, xs], 0, 1))
        o = rng.uniform(op[0], op[1], n)
        _lay(cv, ht, br, rng, xs, ys, a, c, o, body * (.25 + 1.5 * np.clip(L, 0, .8)))

    calm = np.where(thro, .12, 1.0)
    go(_Brush(rng, 104, 34), 2600, 11, .13, .55, op=(.7, .95), body=.8)
    go(_Brush(rng, 62, 20), 7500, 5, .14, .42, p=calm, op=(.6, .92), body=.9)
    go(_Brush(rng, 34, 11), 13000, 2.2, .11, .32, p=np.where(thro, .35, 1), op=(.55, .92), body=1.0)
    for k, (n, ln, wd, bl) in enumerate(((22000, 20, 6.5, 1.0), (24000, 14, 4.2, .6), (22000, 10, 3.0, 0))):
        err = np.abs(ndi.gaussian_filter(cv, (1.2, 1.2, 0)) - img).sum(-1)
        err = np.clip(err - .045, 0, .5) * (.05 + lum * 1.2 + 2.4 * foc)
        go(_Brush(rng, ln, wd, .3), n, bl, .055, .16, p=ndi.gaussian_filter(err, 1.0), op=(.6, .95), body=(.8, .65, .6)[k], sharp=.18)
    # dust, where the beam stands in front of the dark
    n = 330
    w = np.clip(ndi.gaussian_filter(B, 6) - .25, 0, 1.6) * _ss(.62, .25, lum) * np.clip(1 + .8 * _noise(rng, (H, W), 60), .1, 3)
    cp = np.cumsum(w.ravel().astype(np.float64))
    i = np.searchsorted(cp, rng.random(n) * cp[-1])
    for y0, x0, r, o in zip((i // W).tolist(), (i % W).tolist(), (.9 + rng.gamma(1.4, .55, n)).tolist(), rng.uniform(.15, .60, n).tolist()):
        R = int(r * 2) + 2
        a, b, c, e = max(y0 - R, 0), min(y0 + R + 1, H), max(x0 - R, 0), min(x0 + R + 1, W)
        yy, xx = np.mgrid[a:b, c:e]
        m = np.exp(-(((yy - y0) ** 2 + (xx - x0) ** 2) / (r * r)) ** 1.5).astype(F32) * o / (1 + .25 * r)
        p = cv[a:b, c:e]
        p += m[..., None] * (np.array([.86, .77, .56], F32) - p)
        ht[a:b, c:e] += m * .5
    return cv, ht


def _cracks(rng, scale, warp):
    """Distance to the nearest crack, in pixels, and a value for each flake."""
    from scipy.spatial import cKDTree
    n = int(H * W / scale ** 2)
    pts = np.stack([rng.uniform(-20, H + 20, n), rng.uniform(-20, W + 20, n) * .82], -1)
    ii, jj = np.meshgrid(np.arange(H), np.arange(W), indexing='ij')
    a = ii + warp * _noise(rng, (H, W), scale * .5) + .55 * _noise(rng, (H, W), 2)
    b = (jj + warp * _noise(rng, (H, W), scale * .5) + .55 * _noise(rng, (H, W), 2)) * .82
    d, k = cKDTree(pts).query(np.stack([a.ravel(), b.ravel()], -1), k=2, workers=1)
    gap = np.linalg.norm(pts[k[:, 0]] - pts[k[:, 1]], axis=1)
    e = (d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.maximum(gap, 1))
    return e.reshape(H, W).astype(F32), (k[:, 0] % 97 / 97.).reshape(H, W).astype(F32)


def _age(cv, ht, rng):
    lum = cv @ np.array([.3, .59, .11], F32)
    # the light on the paint itself
    h = ndi.gaussian_filter(ht, .95)
    rel = (h - np.roll(h, (2, 2), (0, 1)))
    cv = cv * (1 + np.clip(rel, -.5, .5) * .27)[..., None]
    # canvas
    jj, ii = np.meshgrid(np.arange(W), np.arange(H))
    weave = np.sin(jj * 2 * np.pi / 4.0) * np.sin(ii * 2 * np.pi / 4.0)
    cv = cv * (1 + .010 * weave)[..., None]
    # varnish, thicker in the corners and in old runs
    r = np.sqrt(((jj - W * .47) / (W * .62)) ** 2 + ((ii - H * .50) / (H * .62)) ** 2)
    th = .30 + .62 * _ss(.55, 1.35, r) + .06 * _noise(rng, (H, W), 70) + .035 * _noise(rng, (H, W), (60, 7))
    th = np.clip(th, 0, 1)[..., None].astype(F32)
    tint = np.array([.97, .84, .60], F32) ** (th * 1.05)
    cv = cv * tint + np.array([.030, .019, .006], F32) * th
    cv = cv * (1 - .26 * _ss(.80, 1.5, r))[..., None]
    # cracks
    place = np.clip(.70 + .28 * _noise(rng, (H, W), 120), .2, 1.2)
    paintthick = np.clip(.12 + 1.45 * lum, .15, 1.1)
    for sc, wd, st in ((34, .60, .21), (15, .50, .14)):
        e, cell = _cracks(rng, sc, sc * .07)
        keep = _ss(.2, .9, .55 + .32 * _noise(rng, (H, W), 24) + (.15 if sc > 30 else -.12))
        c = np.exp(-(e / wd) ** 2) * st * keep * place * paintthick
        cup = np.exp(-((e - 2.6) / 1.6) ** 2) * .035 * keep * paintthick
        cv = cv * (1 - np.clip(c, 0, .62))[..., None] * (1 + cup)[..., None]
    # grime along the bottom
    g = _ss(H * .93, H * 1.0, ii + 14 * _noise(rng, (H, W), 40)) * .30
    cv = cv * (1 - g)[..., None] + np.array([.060, .050, .038], F32) * g[..., None]
    return np.clip(cv, 0, 1)


def paint(variant=0):
    img, s, B = _depthstudy()
    rng = np.random.default_rng(88)
    cv, ht = _strokes(img, s, B, rng)
    return _age(cv, ht, rng)


if __name__ == '__main__':
    import sys, time
    from PIL import Image
    t = time.time()
    a = paint(0)
    out = sys.argv[1]
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
    im.save(out + '.png')
    im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(out + '_half.png')
    b = np.asarray(im.resize((im.width // 2, im.height // 2), Image.LANCZOS)) / 255.
    l = b @ [.299, .587, .114]
    print('%.1f s  mean %.3f  >.55 %.3f  <.05 %.3f' % (time.time() - t, l.mean(), (l > .55).mean(), (l < .05).mean()))
