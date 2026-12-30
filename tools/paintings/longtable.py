"""A still life: the end of a long dark table after supper, by the light of one candle (variant 1: the candle has burned down by a finger, and nothing else)."""
import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw

TITLE = 'After Supper'
FRAME = 'carved oak'
VARIANTS = 2

H, W = 1000, 1360
RH, RW = 625, 850                       # size of the light study the brush works from
F = np.float32

# ------------------------------------------------------------------ small helpers

def _norm(v):
    return v / np.maximum(np.sqrt((v * v).sum(-1, keepdims=True)), 1e-9)

def _dot(a, b):
    return (a * b).sum(-1)

def _smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

_LAT = np.random.default_rng(41).random((32, 32, 32)).astype(F)

def _noise(p, f=(1, 1, 1), octaves=1, off=0.0):
    """Soft value noise in space, about 0..1."""
    q = np.stack([p[..., i] * f[i] + off * (3.7 + i) for i in range(3)], 0)
    out, amp, tot = 0, 1.0, 0
    for o in range(octaves):
        out = out + amp * ndi.map_coordinates(_LAT, q * 2 ** o + o * 5.3, order=1, mode='grid-wrap')
        tot += amp
        amp *= .5
    return out / tot

def _field(shape, cell, rng, octaves=1):
    """Soft noise on the picture plane, 0..1."""
    out, amp, tot = 0, 1.0, 0
    for o in range(octaves):
        c = max(cell / 2 ** o, 1.0)
        n = (int(shape[0] / c) + 4, int(shape[1] / c) + 4)
        g = rng.random(n).astype(F)
        yy = np.linspace(1, n[0] - 3, shape[0])
        xx = np.linspace(1, n[1] - 3, shape[1])
        out = out + amp * ndi.map_coordinates(g, np.meshgrid(yy, xx, indexing='ij'), order=3).astype(F)
        tot += amp
        amp *= .5
    return out / tot

# ------------------------------------------------------------------ the things on the table

class Thing:
    def __init__(self, name, mat, c, R, sdf, lip=1.0, seed=0):
        self.name, self.mat, self.c, self.R, self.sdf, self.lip, self.seed = name, mat, np.array(c, F), R, sdf, lip, seed

def _turned(points, R, cy):
    """Signed distance of a turned shape, from its half outline (r, y)."""
    n = 420
    s = n / R
    im = Image.new('L', (n + 40, 2 * n), 0)
    pts = [(r * s, (y - cy + R) * s) for r, y in points]
    ImageDraw.Draw(im).polygon(pts, fill=1)
    a = np.array(im)[:, :] > 0
    full = np.concatenate([a[:, ::-1], a], 1)
    d = (ndi.distance_transform_edt(~full) - ndi.distance_transform_edt(full)) / s
    d = ndi.gaussian_filter(d, 1.6)[:, n + 40:].astype(F)

    def f(r, y):
        u = np.clip(r * s, 0, d.shape[1] - 1.01)
        v = np.clip((y - cy + R) * s, 0, d.shape[0] - 1.01)
        return ndi.map_coordinates(d, [v, u], order=1, prefilter=False)
    return f

def _curve(pts, n=80):
    """A smooth outline r(y) through a few points of rising y."""
    y = np.array([p[1] for p in pts])
    r = np.array([p[0] for p in pts])
    yy = np.linspace(y[0], y[-1], n)
    return list(zip(PchipInterpolator(y, r)(yy), yy))

def _capsules(p, pts, rad):
    d = None
    for i in range(len(pts) - 1):
        a, b = np.array(pts[i], F), np.array(pts[i + 1], F)
        pa, ba = p - a, b - a
        h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
        e = np.sqrt(((pa - h[..., None] * ba) ** 2).sum(-1)) - (rad[i] + (rad[i + 1] - rad[i]) * h)
        d = e if d is None else np.minimum(d, e)
    return d

def _smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)

EDGE = -.56                             # where the table ends, towards us
STICK = np.array([-.215, 0, -.19], F)
WAX = .345                              # height of the candle
FINGER = .110                            # and how much of it is gone in the second state
FLAME = np.array([STICK[0], .085 + WAX + .062, STICK[2]], F)

def _things(variant=0):
    T = []
    # --- silver jug
    body = _curve([(.112, 0), (.118, .012), (.104, .028), (.070, .045), (.066, .060), (.092, .085), (.148, .15), (.168, .225),
                   (.150, .30), (.108, .375), (.080, .43), (.074, .47), (.080, .53), (.098, .585)], 160)
    lid = _curve([(.110, .586), (.112, .600), (.100, .612), (.080, .632), (.048, .655), (.020, .668), (.012, .676), (.022, .692),
                  (.020, .708), (.004, .718)], 60)
    rings = [(r + .006 * np.exp(-((y - .47) / .007) ** 2) + .005 * np.exp(-((y - .315) / .006) ** 2)
              + .004 * np.exp(-((y - .10) / .006) ** 2), y) for r, y in body]
    jug = _turned([(0, 0)] + rings + lid + [(0, .718)], .42, .36)
    jc = np.array([.135, 0, .24], F)
    a = np.radians(-22)
    hx, hz = np.cos(a), np.sin(a)
    prof = [(.066, .540), (.146, .578), (.212, .555), (.236, .490), (.226, .410), (.196, .330), (.166, .262), (.182, .228)]
    t = np.linspace(0, len(prof) - 1, 26)
    pr, py = CubicSpline(np.arange(len(prof)), [q[0] for q in prof])(t), CubicSpline(np.arange(len(prof)), [q[1] for q in prof])(t)
    handle = [(r * hx, y, r * hz) for r, y in zip(pr, py)]
    grip = .0125 + .0035 * np.sin(np.pi * t / t[-1]) + .0042 * np.exp(-((t - 1.9) / .22) ** 2) - .003 * (t > t[-1] - .3)
    spout = [(-.070 * hx, .50, -.070 * hz), (-.118 * hx, .565, -.118 * hz), (-.138 * hx, .592, -.138 * hz)]

    def f_jug(p):
        q = p - jc
        r = np.sqrt(q[..., 0] ** 2 + q[..., 2] ** 2)
        d = jug(r, q[..., 1])
        d = _smin(d, _capsules(q, spout, [.032, .022, .010]), .02)
        return np.minimum(d, _capsules(q, handle, list(grip)))
    T.append(Thing('jug', 'silver', jc + np.array([.04, .36, 0], F), .43, f_jug, .9))

    # --- candlestick and candle
    dish = _turned([(0, 0), (.085, 0), (.120, .008), (.146, .022), (.150, .030), (.143, .032), (.110, .020), (.06, .016), (.030, .022),
                    (.024, .040), (.036, .050), (.030, .060), (.034, .085), (.044, .090), (.044, .097), (0, .097)], .20, .05)

    def f_dish(p):
        q = p - STICK
        d = dish(np.sqrt(q[..., 0] ** 2 + q[..., 2] ** 2), q[..., 1])
        ring = q - np.array([-.168, .032, -.03], F)
        t = np.sqrt((np.sqrt(ring[..., 0] ** 2 + ring[..., 1] ** 2) - .026) ** 2 + ring[..., 2] ** 2) - .007
        return np.minimum(d, t)
    T.append(Thing('stick', 'brass', STICK + np.array([-.02, .05, 0], F), .20, f_dish, .9))

    def candle(top):
        def f_candle(p):
            q = p - STICK
            ang = np.arctan2(q[..., 2], q[..., 0])
            down = top - q[..., 1]
            run = (.0042 * np.exp(-((ang + 1.9) / .22) ** 2) * _smooth(.17, .12, down)
                   + .0048 * np.exp(-((ang + .75) / .20) ** 2) * _smooth(.10, .07, down)
                   + .0040 * np.exp(-((ang + 2.75) / .24) ** 2) * _smooth(.25, .20, down))
            r = np.sqrt(q[..., 0] ** 2 + q[..., 2] ** 2) - .0265 - run - .004 * _smooth(.02, .0, down)
            y = np.maximum(q[..., 1] - top - .05 * (r + .0265) + .004 * np.sin(2 * ang), .08 - q[..., 1])
            return np.minimum(np.maximum(r, y), 0) + np.sqrt(np.maximum(r, 0) ** 2 + np.maximum(y, 0) ** 2)
        return f_candle
    top = .085 + WAX - (FINGER if variant else 0)
    T.append(Thing('candle', 'wax', STICK + np.array([0, .085 + top / 2, 0], F), .27, candle(top), .8))

    # --- silver plate, with a cut cheese and a piece of it
    plate = _turned([(0, 0), (.13, 0), (.165, .010), (.235, .026), (.252, .031), (.256, .036), (.250, .040), (.236, .035), (.162, .019),
                     (.13, .011), (0, .011)], .28, .02)
    pc = np.array([.325, 0, -.215], F)
    T.append(Thing('plate', 'silver', pc + np.array([0, .02, 0], F), .27,
                   lambda p: plate(np.sqrt((p[..., 0] - pc[0]) ** 2 + (p[..., 2] - pc[2]) ** 2), p[..., 1]), .9))
    cc = pc + np.array([.080, .011, .056], F)
    a0, a1 = np.radians(164), np.radians(281)
    n0 = np.array([-np.sin(a0), 0, np.cos(a0)], F)
    n1 = np.array([np.sin(a1), 0, -np.cos(a1)], F)

    def f_cheese(p):
        q = p - cc
        r = np.sqrt(q[..., 0] ** 2 + q[..., 2] ** 2)
        bulge = .006 * (1 - ((q[..., 1] - .06) / .06) ** 2)
        x = r - .150 - bulge
        y = np.abs(q[..., 1] - .062) - .060 + .02 * r
        d = np.minimum(np.maximum(x, y), 0) + np.sqrt(np.maximum(x + .012, 0) ** 2 + np.maximum(y + .012, 0) ** 2) - .012 * ((x > -.012) & (y > -.012))
        d = np.maximum(x, y) * .5 + d * .5
        wob = .004 * (_noise(q, (26, 9, 26), 2) - .5)
        wedge = np.maximum(-(q @ n0), -(q @ n1)) + wob          # inside the missing piece this is below 0
        return np.maximum(d, -wedge)
    T.append(Thing('cheese', 'cheese', cc + np.array([0, .06, 0], F), .18, f_cheese, .75))
    sc = pc + np.array([-.160, .019, -.045], F)

    def f_slice(p):
        q = p - sc
        ca, sa = np.cos(.5), np.sin(.5)
        x, z = q[..., 0] * ca + q[..., 2] * sa, -q[..., 0] * sa + q[..., 2] * ca
        return np.maximum.reduce([np.abs(q[..., 1] - .017) - .017 - .012 * x, -z - .034, (z * .9 + np.abs(x) * .42) - .038, np.abs(x) - .072])
    T.append(Thing('slice', 'cheese', sc + np.array([0, .02, 0], F), .11, f_slice, .8))

    # --- green bowl
    out = _curve([(.092, 0), (.096, .012), (.088, .022), (.118, .040), (.170, .072), (.212, .115), (.236, .160), (.247, .178)], 60)
    inn = _curve([(.0, .034), (.10, .040), (.160, .078), (.196, .118), (.218, .160), (.232, .182)], 60)
    bowl = _turned([(0, 0)] + out + [(.243, .187), (.236, .188)] + inn[::-1], .29, .1)
    bc = np.array([.655, 0, .13], F)
    T.append(Thing('bowl', 'glaze', bc + np.array([0, .1, 0], F), .285,
                   lambda p: bowl(np.sqrt((p[..., 0] - bc[0]) ** 2 + (p[..., 2] - bc[2]) ** 2), p[..., 1]), .85))

    # --- apples
    ap = [(.0001, -.060), (.018, -.068), (.040, -.066), (.064, -.045), (.080, -.012), (.085, .018), (.078, .048), (.058, .068), (.034, .074),
          (.016, .066), (.0001, .050)]
    t = np.linspace(0, 1, len(ap))
    tt = np.linspace(0, 1, 90)
    apx, apy = PchipInterpolator(t, [p[0] for p in ap])(tt), PchipInterpolator(t, [p[1] for p in ap])(tt)
    apple = _turned(list(zip(apx, apy)), .13, 0)

    def add_apple(name, c, axis, size, seed):
        c = np.array(c, F)
        ax = _norm(np.array(axis, F))
        side = _norm(np.cross(ax, np.array([.3, .1, 1], F)))

        def f(p):
            q = (p - c) / size
            y = q @ ax
            r = np.sqrt(np.maximum(_dot(q, q) - y * y, 0))
            lump = 1 + .03 * (q @ side) / .08
            d = apple(r / lump, y)
            stem = _capsules(q, [ax * .045, ax * .085 + side * .008, ax * .108 + side * .022], [.0042, .0036, .0048])
            return np.minimum(d, stem) * size
        th = Thing(name, 'apple', c, .118 * size, f, .85, seed)
        th.axis, th.side, th.size = ax, side, size
        T.append(th)
    add_apple('apple1', bc + np.array([-.108, .128, -.035], F), (-.35, .8, -.55), 1.0, 1)
    add_apple('apple2', bc + np.array([.070, .126, -.085], F), (.5, .75, -.35), .98, 2)
    add_apple('apple3', bc + np.array([.045, .150, .085], F), (.1, 1, .25), 1.04, 3)
    add_apple('apple4', (.700, .071, -.345), (-.30, .90, -.42), 1.06, 4)

    # --- bread: half a round loaf
    lc = np.array([-.665, 0, .17], F)
    rad = np.array([.285, .200, .215], F)
    cut = _norm(np.array([.80, .12, -.60], F))

    def f_bread(p):
        q = p - lc - np.array([0, .035, 0], F)
        k0 = np.sqrt(((q / rad) ** 2).sum(-1))
        k1 = np.sqrt(((q / rad ** 2) ** 2).sum(-1))
        d = k0 * (k0 - 1) / np.maximum(k1, 1e-4)
        d = d - .020 * (_noise(q, (9, 9, 9), 2) - .5)
        s = (q[..., 0] * .86 + q[..., 2] * .5) / .105 + .3
        s = np.abs(s - np.round(s)) * .105
        d = d + .024 * np.exp(-(s / .014) ** 2) * _smooth(.05, .15, q[..., 1])
        d = np.maximum(d, -(p[..., 1] - .002))
        c = (q @ cut) - .085 + .005 * (_noise(q, (16, 16, 16), 2, 1.) - .5)
        return np.maximum(d, c)
    T.append(Thing('bread', 'bread', lc + np.array([0, .1, 0], F), .34, f_bread, .7))
    T[-1].cut, T[-1].at = cut, lc

    # --- cloth: thrown down, and falling over the edge
    rng = np.random.default_rng(77)
    folds = []
    kc = np.array([-.615, -.355], F)
    for i in range(15):
        ang = rng.uniform(-.55, .55) + (1.35 if i % 3 else .25)
        m = kc + np.array([rng.uniform(-.24, .26), rng.uniform(-.17, .13)])
        L = rng.uniform(.10, .24)
        dv = np.array([np.cos(ang), np.sin(ang)]) * L
        folds.append((m - dv, m + dv, rng.uniform(.028, .062), rng.uniform(.018, .036), rng.uniform(-.5, .5)))

    def _fall_mid(s):
        return -.670 - .16 * np.minimum(s, 0) + .012 * np.sin(s * 22)

    def _fall_half(s):
        return .215 * np.clip(1 + np.minimum(s, 0) / .262, 0, 1) ** .72 - .004

    def cloth_h(x, s):
        """Height of the cloth off the table; s runs back from the edge, and down it when below 0."""
        z = s + EDGE
        h = .014 + 0 * x
        for a, b, hh, w, bend in folds:
            dx, dz = b[0] - a[0], b[1] - a[1]
            L2 = dx * dx + dz * dz
            u = np.clip(((x - a[0]) * dx + (z - a[1]) * dz) / L2, 0, 1)
            bow = bend * .10 * u * (1 - u) * 4
            ex, ez = x - (a[0] + u * dx - bow * dz), z - (a[1] + u * dz + bow * dx)
            e = np.sqrt(ex * ex + ez * ez)
            h = np.maximum(h, hh * np.exp(-(e / w) ** 1.6) * (.6 + .4 * np.sin(np.pi * np.clip(u, .08, .92)))) + .20 * hh * np.exp(-(e / (w * 1.5)) ** 2)
        crease = np.abs(ndi.map_coordinates(_LAT[5], [(x * 11 + z * 6) % 31, (z * 13 - x * 4) % 31], order=1) - .5) * 2
        h = h + .010 * (1 - np.minimum(crease * 2.2, 1)) * _smooth(.014, .04, h)
        hang = _smooth(.13, -.03, s)
        u = (x - _fall_mid(s)) / np.maximum(_fall_half(s), .03)
        pleat = .5 + .5 * np.sin(u * 7.6 + .9 * np.sin(u * 3.1 + 1.) + 1.5 + s * 2.)
        h = h * (1 - .8 * hang) + hang * (.010 + .058 * pleat ** 1.5 * _smooth(-.32, -.09, s))
        return h

    def cloth_edge(x, s):
        """Below 0 inside the outline of the cloth."""
        z = s + EDGE
        ex = (x - kc[0]) / .345
        ez = (z - kc[1]) / .235
        r = np.sqrt(ex * ex + ez * ez)
        th = np.arctan2(ez, ex)
        blob = r - 1 - .10 * np.sin(3 * th + .6) - .07 * np.sin(5 * th + 2.) - .03 * np.sin(11 * th)
        fall = np.maximum(np.abs(x - _fall_mid(s)) - _fall_half(s), s - .2) / .25
        blob = np.where(s < .0, 9., blob)
        return np.minimum(blob, fall) * .22

    def f_cloth(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        s = z - EDGE
        over = _smooth(.0, .03, -s)                # past the edge the cloth turns down
        top_ = np.maximum(y - cloth_h(x, s), cloth_edge(x, s))
        top_ = np.maximum(np.maximum(top_, -s - .015), -y - .004)
        hs = np.minimum(y, 0)
        side_ = np.maximum(-(z - EDGE) - cloth_h(x, hs) - .004, np.maximum(cloth_edge(x, hs), y - .012))
        side_ = np.maximum(side_, z - EDGE - .01)
        return np.minimum(top_, side_) + 0 * over
    T.append(Thing('cloth', 'cloth', (-.68, -.06, -.40), .52, f_cloth, .45))

    # --- crumbs
    crumbs = [(rng.uniform(-.40, -.30), rng.uniform(-.02, .06)) for _ in range(4)] + [(rng.uniform(-.10, .10), rng.uniform(-.47, -.34)) for _ in range(6)] \
        + [(-.03, -.13), (.02, -.09), (.055, -.505), (-.20, -.50)]
    size = rng.uniform(.0028, .0072, len(crumbs))

    def f_crumbs(p):
        d = np.full(p.shape[:-1], 9, F)
        for (x, z), k in zip(crumbs, size):
            d = np.minimum(d, np.sqrt(((p[..., 0] - x) / 1.5) ** 2 + ((p[..., 1] - k * .5) * 1.1) ** 2 + (p[..., 2] - z) ** 2) - k)
        return d
    T.append(Thing('crumbs', 'crumb', (-.12, .0, -.21), .40, f_crumbs, 1.0))

    # --- knife, its handle out over the edge
    tip, end = np.array([-.150, .010, -.385], F), np.array([.190, .021, -.770], F)
    kd = _norm(end - tip)
    ks = _norm(np.cross(np.array([0, 1, 0], F), kd))
    ku = np.cross(kd, ks)
    LK = float(np.sqrt(((end - tip) ** 2).sum()))

    def f_blade(p):
        q = p - tip
        u, v, w = q @ kd, q @ ks, q @ ku
        half = .024 * np.sqrt(np.clip(u / .09, 0, 1)) + .002
        return np.maximum.reduce([np.abs(v - .006 * (1 - np.clip(u / .1, 0, 1))) - half, np.abs(w) - .0035, -u, u - .325]) * .9
    T.append(Thing('blade', 'steel', tip + kd * .16, .19, f_blade, .8))

    def f_handle(p):
        q = p - tip
        u, v, w = q @ kd, q @ ks, q @ ku
        x = np.clip((u - .32) / (LK - .32), 0, 1)
        rr = .0165 + .008 * x ** 2 - .003 * np.sin(np.pi * x)
        e = np.sqrt((v / 1.15) ** 2 + (w / .8) ** 2) - rr
        ee = np.abs(u - (.32 + LK) / 2) - (LK - .32) / 2
        return np.maximum(e, ee)
    T.append(Thing('handle', 'horn', tip + kd * (LK + .32) / 2, .17, f_handle, .75))

    # --- far down the table, hardly seen
    cup = _turned([(0, 0), (.062, 0), (.064, .010), (.020, .022), (.013, .05), (.018, .085), (.045, .11), (.062, .15), (.066, .21), (.063, .245),
                   (.058, .245), (.058, .20), (.05, .15), (0, .12)], .20, .12)
    for i, (x, z, k) in enumerate([(-.80, 1.60, 1.2), (.80, 2.05, 1.2)]):
        c = np.array([x, 0, z], F)
        T.append(Thing('cup%d' % i, 'silver', c + np.array([0, .12 * k, 0], F), .16 * k,
                       lambda p, c=c, k=k: k * cup(np.sqrt((p[..., 0] - c[0]) ** 2 + (p[..., 2] - c[2]) ** 2) / k, p[..., 1] / k), .85))
    return T

# ------------------------------------------------------------------ light

def _span(th, ro, rd, tmax):
    oc = th.c - ro
    b = _dot(oc, rd)
    d2 = _dot(oc, oc) - b * b
    k = th.R ** 2 - d2
    m = k > 0
    e = np.sqrt(np.maximum(k, 0))
    t0, t1 = np.maximum(b - e, .002), np.minimum(b + e, tmax)
    return m & (t1 > t0), t0, t1

def _trace(things, ro, rd, tmax, steps=60, eps=.0009):
    t = tmax.copy()
    who = np.full(len(rd), -1, np.int16)
    for i, th in enumerate(things):
        m, t0, t1 = _span(th, ro, rd, t)
        idx = np.nonzero(m)[0]
        tt = t0[idx]
        for _ in range(steps):
            if not len(idx):
                break
            d = th.sdf(ro[idx] + rd[idx] * tt[:, None])
            hit = d < eps * (1 + tt * .3)
            if hit.any():
                t[idx[hit]] = tt[hit]
                who[idx[hit]] = i
            tt = tt + np.maximum(d * th.lip, .0006)
            go = ~hit & (tt < t1[idx])
            idx, tt = idx[go], tt[go]
    return t, who

def _shadow(things, p, n, light, size, steps=34):
    """0 in shadow, 1 in light, soft between."""
    ro = p + n * .006
    rd = light - ro
    L = np.sqrt(_dot(rd, rd))
    rd = rd / L[:, None]
    res = np.ones(len(p), F)
    for th in things:
        m, t0, t1 = _span(th, ro, rd, L - .03)
        m &= res > -1
        idx = np.nonzero(m)[0]
        tt = np.maximum(t0[idx], .008)
        for _ in range(steps):
            if not len(idx):
                break
            d = th.sdf(ro[idx] + rd[idx] * tt[:, None])
            res[idx] = np.minimum(res[idx], d * L[idx] / (size * tt))
            tt = tt + np.maximum(d * th.lip, .008)
            go = (res[idx] > -1) & (tt < t1[idx])
            idx, tt = idx[go], tt[go]
    return _smooth(-1, 1, res)

def _normals(things, p, who):
    n = np.zeros_like(p)
    n[:, 1] = 1
    e = .0016
    for i, th in enumerate(things):
        m = who == i
        if m.any():
            q = p[m]
            g = [th.sdf(q + np.array(v, F) * e) * 1.0 for v in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]
            n[m] = _norm(np.stack([g[0] + g[1] - g[2] - g[3], g[0] - g[1] + g[2] - g[3], g[0] - g[1] - g[2] + g[3]], -1))
    return n

def _open(things, p, n):
    """How much of the room a point can see (dark in the corners)."""
    a = np.ones(len(p), F)
    for h, k in ((.03, .45), (.10, .40)):
        q = p + n * h
        d = np.full(len(p), h, F)
        d = np.minimum(d, np.where(q[:, 2] > EDGE, np.abs(q[:, 1]), h) if h else d)
        for th in things:
            m = ((q - th.c) ** 2).sum(-1) < (th.R + h) ** 2
            if m.any():
                d[m] = np.minimum(d[m], np.maximum(th.sdf(q[m]), 0))
        a -= k * (1 - d / h)
    return np.clip(a, .05, 1)

LIGHT = np.array([1.0, .60, .27], F) * .50

def _albedo(th, p, n):
    """Color of the stuff (linear), its gloss, and how tight the gloss is."""
    m = th.mat
    N = len(p)
    one = np.ones((N, 1), F)
    if m == 'silver':
        t = _noise(p, (14, 9, 14), 3, .4)
        c = np.array([.060, .046, .033], F) * one * (.35 + 1.0 * t[:, None])
        return c, .75 - .5 * _smooth(.42, .75, t), 160
    if m == 'brass':
        t = _noise(p, (20, 20, 20), 3, .9)
        return np.array([.26, .165, .062], F) * one * (.45 + .8 * t[:, None]), .40, 60
    if m == 'steel':
        t = _noise(p, (30, 30, 30), 3, .2)
        return np.array([.10, .098, .095], F) * one * (.4 + .9 * t[:, None]), .8, 60
    if m == 'horn':
        t = _noise(p, (40, 40, 9), 2, .7)
        at = (p - np.array([-.150, .010, -.385], F)) @ _norm(np.array([.340, .011, -.385], F))
        cap = (_smooth(.352, .346, at) + _smooth(.492, .498, at))[:, None]
        c = np.array([.36, .225, .115], F) * one * (.45 + 1.1 * t[:, None])
        return c * (1 - cap) + cap * np.array([.10, .066, .036], F), .45, 40
    if m == 'wax':
        return np.array([.78, .66, .44], F) * one, .10, 30
    if m == 'cloth':
        t = _noise(p, (7, 7, 7), 3, .1)
        stain = _smooth(.60, .72, _noise(p, (6, 3, 6), 2, 2.3))
        c = np.array([.66, .575, .43], F) * one * (.82 + .3 * t[:, None])
        return c * (1 - stain[:, None] * np.array([.20, .36, .50], F)), 0., 10
    if m == 'glaze':
        t = _noise(p, (11, 5, 11), 3, 1.4)
        c = np.array([.060, .135, .058], F) * one * (.5 + 1.1 * t[:, None])
        rim = _smooth(.165, .184, p[:, 1] + .010 * (t - .5)) * .85
        foot = _smooth(.034, .024, p[:, 1] + .02 * (t - .5)) * (n[:, 1] < .4)
        c = c * (1 - rim[:, None]) + rim[:, None] * np.array([.24, .165, .070], F)
        c = c * (1 - foot[:, None]) + foot[:, None] * np.array([.22, .115, .060], F)
        return c, 1.5, 160
    if m == 'cheese':
        t = _noise(p, (18, 18, 18), 3, .6)
        c = np.array([.68, .51, .22], F) * one * (.80 + .4 * t[:, None])
        if th.name == 'cheese':
            q = p - (th.c - np.array([0, .06, 0], F))
            r = np.sqrt(q[:, 0] ** 2 + q[:, 2] ** 2)
            rind = np.maximum(_smooth(.140, .148, r), _smooth(.106, .112, q[:, 1]) * .8)
            rind = np.maximum(rind, _smooth(.010, .004, q[:, 1]))[:, None]
            c = c * (1 - rind) + rind * np.array([.36, .19, .062], F) * (.6 + .8 * t[:, None])
            hole = _smooth(.80, .86, _noise(p, (34, 40, 34), 1, 3.1))[:, None]
            c = c * (1 - .45 * hole)
        return c, .10, 25
    if m == 'bread':
        inside = _smooth(.90, .97, n @ th.cut)[:, None]
        t = _noise(p, (12, 12, 12), 3, .5)[:, None]
        crumb = np.array([.36, .245, .145], F) * (.62 + .7 * _noise(p, (24, 24, 24), 3, .3)[:, None])
        pore = _smooth(.66, .80, _noise(p, (52, 60, 52), 1, .9)) + _smooth(.74, .82, _noise(p, (27, 34, 27), 1, 2.9))
        crumb = crumb * (1 - .62 * np.clip(pore, 0, 1)[:, None])
        q = p - th.at - np.array([0, .035, 0], F)
        deep = np.sqrt(((q / np.array([.285, .200, .215], F)) ** 2).sum(-1))
        crumb = crumb * (1 - .78 * _smooth(.915, .975, deep)[:, None])
        flour = _smooth(.5, .72, _noise(p, (9, 9, 9), 3, 1.9))[:, None] * np.clip(n[:, 1:2], 0, 1)
        crust = np.array([.26, .110, .040], F) * (.45 + 1.1 * t)
        crust = crust * (1 - .5 * flour) + .5 * flour * np.array([.52, .40, .26], F)
        return crust * (1 - inside) + crumb * inside, .05, 12
    if m == 'apple':
        q = (p - th.c) / th.size
        y = q @ th.axis
        a = np.arctan2(q @ np.cross(th.axis, th.side), q @ th.side)
        streak = _noise(np.stack([np.cos(a) * 3.2, y * 5, np.sin(a) * 3.2], -1), (2, 2, 2), 3, th.seed * 1.3)
        blush = .5 + .5 * np.cos(a - th.seed * 1.7)
        red = _smooth(.30, .72, streak * .75 + blush * .42 + (.0 if th.seed != 3 else -.28))[:, None]
        c = np.array([.42, .30, .070], F) * (1 - red) + red * np.array([.340, .050, .028], F)
        cup = np.maximum(_smooth(.062, .050, np.sqrt(np.maximum(_dot(q, q) - y * y, 0)) + .036) * (y > 0), 0)[:, None]
        c = c * (1 - cup) + cup * np.array([.22, .17, .05], F)
        stem = ((np.sqrt(np.maximum(_dot(q, q) - y * y, 0)) < .012 + .02 * (y > .08)) & (y > .05))[:, None]
        c = np.where(stem, np.array([.07, .042, .02], F), c)
        return c * (.78 + .4 * streak[:, None]), .28, 70
    return np.array([.46, .29, .14], F) * one, 0., 10

def _wood(p, front):
    x, z = p[:, 0], p[:, 2]
    PL = .335
    k = np.floor((x + .13 + .004 * np.sin(z * 5)) / PL)
    e = np.abs((x + .13 + .004 * np.sin(z * 5)) / PL - k - .5) * 2
    tone = np.sin(k * 12.9898) * 43758.5453
    tone = tone - np.floor(tone)
    q = np.stack([x + k * 3.1, 0 * x if not front else p[:, 1], z], -1)
    if front:
        g = _noise(q, (26, 40, 3), 3, 1.1)
    else:
        warp = _noise(q, (4, 1, 1.6), 2, .3) * .10
        g = _noise(q + warp[:, None] * np.array([1, 0, 0], F), (46, 1, 2.2), 3, 1.1)
    c = np.array([.150, .072, .034], F) * (.45 + 1.0 * g[:, None]) * (.72 + .5 * tone[:, None])
    gap = _smooth(.972, .990, e)[:, None]
    ring = np.sqrt((x - .50) ** 2 + ((z + .02)) ** 2)
    c = c * (1 - .85 * gap)
    if not front:
        wear = _smooth(.45, .75, _noise(q, (5, 1, 4), 3, 2.2))[:, None]
        c = c * (1 + .45 * wear)
    return c + 0 * ring[:, None], g

def _shade(things, shadowers, p, n, v, who, vis, ao, bare=False):
    """Light every point: v looks from the point to the eye."""
    L = FLAME - p
    d2 = _dot(L, L)
    L = L / np.sqrt(d2)[:, None]
    fall = 1 / (d2 + .045) * np.where(p[:, 2] > 1.2, 1.9, 1)
    nl = _dot(n, L)
    col = np.zeros_like(p)
    fill = np.array([.030, .027, .032], F) * (.65 + .35 * n[:, 1:2]) + np.array([.030, .022, .016], F) * np.clip(-n[:, 2:3], 0, 1)
    bounce = np.array([.060, .028, .012], F) * np.clip(.4 - .6 * n[:, 1:2], 0, 1) * (1 / (d2 + .5))[:, None]
    for i, th in enumerate(things):
        m = who == i
        if not m.any():
            continue
        c, gloss, tight = _albedo(th, p[m], n[m])
        wrap = {'cloth': .22, 'wax': .5, 'cheese': .16, 'apple': .06, 'bread': .10}.get(th.mat, .0)
        lam = np.clip((nl[m] + wrap) / (1 + wrap), 0, 1)
        vv = vis[m]
        if wrap > .1:
            vv = vv * .9 + .1 * _smooth(-.4, .6, nl[m])
        lit = (lam * vv * fall[m])[:, None] * LIGHT
        out = c * (lit + (fill[m] + bounce[m]) * ao[m][:, None])
        h = _norm(L[m] + v[m])
        s = np.clip(_dot(n[m], h), 0, 1) ** tight
        g = gloss if np.ndim(gloss) else np.full(m.sum(), gloss, F)
        out = out + (g * s * vis[m] * fall[m] * (tight ** .5) * .055)[:, None] * LIGHT * (c * 1.6 + .25 if th.mat in ('silver', 'brass', 'steel') else 1)
        if th.mat == 'wax':
            top = .085 + WAX - (FINGER if th.short else 0)
            down = np.clip(top - p[m][:, 1], 0, 1)
            rim = np.clip(_dot(n[m], v[m]), 0, 1)
            glow = (1.7 * np.exp(-down / .035) + .50 * np.exp(-down / .15)) * (.55 + .45 * rim)
            side = .55 + .45 * _smooth(-1, .8, n[m][:, 0] * .8 - n[m][:, 2] * .4)
            out = c * (fill[m] + np.array([.13, .062, .020], F) * side[:, None]) + glow[:, None] * np.array([1.0, .52, .17], F) * .62 * side[:, None]
        if th.mat == 'cloth':
            thin = _smooth(.02, -.05, p[m][:, 1])
            out = out + c * thin[:, None] * np.array([.055, .032, .016], F) * (.5 + .5 * n[m][:, :1])
        col[m] = out
    return col

def _table(p, vis, ao, front, v):
    L = FLAME - p
    d2 = _dot(L, L)
    L = L / np.sqrt(d2)[:, None]
    fall = 1 / (d2 + .045)
    c, g = _wood(p, front)
    fill = np.array([.030, .027, .032], F)
    if front:
        y = p[:, 1]
        c = c * (.75 + .5 * _noise(p, (9, 30, 9), 2, .8)[:, None])
        roll = _smooth(-.016, -.002, y) * (.5 + .9 * _noise(p, (14, 1, 1), 3, 3.))
        out = c * (np.array([.058, .046, .044], F) * ao[:, None] + (roll * fall * .22 * vis)[:, None] * LIGHT)
        return out
    n = np.zeros_like(p)
    n[:, 1] = 1
    n[:, 0] += (g - .5) * .10
    n = _norm(n)
    fall = fall * (1 - .93 * _smooth(.2, 2.1, p[:, 2]))
    out = c * ((np.clip(_dot(n, L), 0, 1) * vis * fall)[:, None] * LIGHT * 1.42 + fill * ao[:, None])
    h = _norm(L + v)
    s = np.clip(_dot(n, h), 0, 1)
    out = out + ((s ** 30 * .10 + s ** 150 * .10) * vis * fall * (.35 + .9 * g))[:, None] * LIGHT
    worn = _smooth(.022, .004, p[:, 2] - EDGE) * _smooth(.35, .6, _noise(p, (12, 1, 1), 3, .6))
    return out * (1 + .9 * worn[:, None])

EYE = np.array([.03, .98, -3.3], F)
LOOK = np.array([.025, .225, 0], F)
WIDE = 1.96                              # width of the view at the distance of the table

def _camera():
    f = _norm(LOOK - EYE)
    r = _norm(np.cross(np.array([0, 1, 0], F), f))
    u = np.cross(f, r)
    dist = float(np.sqrt(((LOOK - EYE) ** 2).sum()))
    return f, r, u, dist

def _project(p):
    """World to picture, in study pixels (x, y)."""
    f, r, u, dist = _camera()
    q = p - EYE
    k = dist / (q @ f) * RW / WIDE
    return RW / 2 + (q @ r) * k, RH / 2 - (q @ u) * k

def _study(variant):
    """The light and color study: color (linear), which thing, and which way the brush should go."""
    things = _things(variant)
    first = _things(0)
    for th in things:
        th.short = bool(variant)
    for th in first:
        th.short = False
    # The candle is lit from where it stood, so that nothing else in the picture moves.
    shadowers = [t for t in first if t.name not in ('candle', 'cup0', 'cup1')]
    f, r, u, dist = _camera()
    yy, xx = np.mgrid[0:RH, 0:RW].astype(F)
    sx = (xx.ravel() + .5 - RW / 2) * WIDE / RW
    sy = (RH / 2 - yy.ravel() - .5) * WIDE / RW
    rd = _norm(f * dist + sx[:, None] * r + sy[:, None] * u).astype(F)
    N = len(rd)
    ro = np.broadcast_to(EYE, (N, 3)).astype(F)

    # the table: top, front edge, and what is under it
    t = np.full(N, 60, F)
    kind = np.full(N, -9, np.int16)                       # -9 the dark, -2 table top, -3 its edge, -4 under it
    tt = -EYE[1] / np.minimum(rd[:, 1], -1e-4)
    q = ro + rd * tt[:, None]
    lip = EDGE + .006 * (_noise(q * np.array([1, 0, 0], F), (7, 1, 1), 3, 4.) - .5)
    m = (rd[:, 1] < -1e-4) & (q[:, 2] > lip) & (np.abs(q[:, 0]) < 1.42)
    t[m], kind[m] = tt[m], -2
    tf = (EDGE - EYE[2]) / rd[:, 2]
    q = ro + rd * tf[:, None]
    m = (q[:, 1] <= .001) & (q[:, 1] > -.082) & (kind != -2)
    t[m], kind[m] = tf[m], -3
    ta = (EDGE + .10 - EYE[2]) / rd[:, 2]
    q = ro + rd * ta[:, None]
    m = (kind == -9) & (q[:, 1] < 0)
    t[m], kind[m] = ta[m], -4

    t2, who = _trace(things, ro, rd, t)
    hit = who >= 0
    t = np.where(hit, t2, t)
    p = ro + rd * t[:, None]
    n = _normals(things, p, who)
    n[kind == -3] = np.where(hit[kind == -3][:, None], n[kind == -3], np.array([0, 0, -1], F))
    n[(kind == -4) & ~hit] = np.array([0, 0, -1], F)
    v = -rd
    # hammered silver, rough bread
    for i, th in enumerate(things):
        if th.mat in ('silver', 'brass'):
            mm = who == i
            if mm.any():
                w = np.stack([_noise(p[mm], (30, 30, 30), 2, .3 + a) - .5 for a in range(3)], -1)
                n[mm] = _norm(n[mm] + .10 * w)
    ids = np.where(hit, who, kind)
    seen = hit | (kind == -2) | (kind == -3) | (kind == -4)
    vis = np.zeros(N, F)
    ao = np.ones(N, F)
    s = np.nonzero(seen & (kind != -4) | hit)[0]
    for part in np.array_split(s, 4):
        vis[part] = _shadow(shadowers, p[part], n[part], FLAME, .030)
        ao[part] = _open(shadowers, p[part], n[part])
    col = np.zeros((N, 3), F)
    col[hit] = _shade(things, shadowers, p[hit], n[hit], v[hit], who[hit], vis[hit], ao[hit])
    m = (ids == -2)
    col[m] = _table(p[m], vis[m], ao[m], False, v[m])
    m = (ids == -3)
    col[m] = _table(p[m], vis[m], ao[m], True, v[m])
    m = (ids == -4)
    y = p[m][:, 1]
    col[m] = np.array([.0085, .0028, .0016], F) * (1 + 1.2 * _smooth(-.7, -.1, y))[:, None]

    # silver gives back the table as it was laid
    shiny = np.nonzero(hit & np.isin(who, [i for i, th in enumerate(things) if th.mat in ('silver', 'steel', 'glaze', 'brass')]))[0]
    rn, rv = n[shiny], v[shiny]
    rr = _norm(2 * _dot(rn, rv)[:, None] * rn - rv)
    ro2 = p[shiny] + rn * .008
    tm = np.where(rr[:, 1] < -1e-3, -ro2[:, 1] / np.minimum(rr[:, 1], -1e-3), 30).astype(F)
    base = tm < 29
    t3, who3 = _trace(first, ro2, rr, np.minimum(tm, 6), 40, .002)
    p3 = ro2 + rr * np.minimum(t3, 30)[:, None]
    h3 = who3 >= 0
    c3 = np.zeros_like(p3)
    if h3.any():
        n3 = _normals(first, p3[h3], who3[h3])
        k = np.ones(h3.sum(), F)
        c3[h3] = _shade(first, first, p3[h3], n3, -rr[h3], who3[h3], k * .8, k * .6)
    m = base & ~h3 & (p3[:, 2] > EDGE)
    k = np.ones(m.sum(), F)
    c3[m] = _table(p3[m], k * .75, k * .7, False, -rr[m])
    m = ~base & ~h3
    c3[m] = np.array([.010, .008, .009], F) + np.array([.020, .012, .006], F) * _smooth(-.2, 1, rr[m] @ _norm(np.array([-.6, .3, -.7], F)))[:, None]
    c3 = c3 * (.35 + 1.5 * np.minimum(c3.mean(-1, keepdims=True) / .10, 1.2))
    toL = _norm(FLAME - ro2)
    c3 += np.exp((_dot(rr, toL) - 1) * 420)[:, None] * np.array([1.0, .66, .30], F) * 5 * (vis[shiny] > .3)[:, None]
    tarn = _noise(p[shiny], (14, 9, 14), 3, .4)
    fres = .04 + .5 * (1 - np.clip(_dot(rn, rv), 0, 1)) ** 4
    mats = np.array([{'silver': 0, 'steel': 1, 'glaze': 2, 'brass': 3}.get(th.mat, 0) for th in things])[who[shiny]]
    amt = np.choose(mats, [.86 - .55 * _smooth(.40, .74, tarn), .40 + 0 * tarn, fres, .30 + 0 * tarn])
    amt = amt * np.where(np.isin(who[shiny], [i for i, th in enumerate(things) if th.name == 'plate']), .42, 1)
    tint = np.array([[.95, .87, .74], [.92, .88, .80], [1, 1, 1], [.95, .66, .30]], F)[mats]
    col[shiny] += c3 * tint * amt[:, None]

    # which way the brush goes: round the turned things, along the folds, along the boards
    d3 = np.cross(np.array([0, 1, 0], F), n)
    small = np.sqrt(_dot(d3, d3)) < .12
    d3[small] = np.array([1, 0, 0], F)
    for i, th in enumerate(things):
        mm = who == i
        if th.mat == 'apple' and mm.any():
            a = th.axis - _dot(n[mm], th.axis)[:, None] * n[mm]
            d3[mm] = a
        if th.mat == 'wax' and mm.any():
            d3[mm] = np.array([.03, 1, 0], F)
        if th.name == 'bread' and mm.any():
            spin = _noise(p[mm], (13, 13, 13), 2, 5.)[:, None] * 2.4 - 1.6
            d3[mm] = np.where((n[mm] @ th.cut)[:, None] > .9, np.cos(spin) * r + np.sin(spin) * u, d3[mm])
        if th.name in ('blade', 'handle') and mm.any():
            d3[mm] = np.array([.34, 0, -.385], F)
        if th.name == 'cloth' and mm.any():
            low = p[mm][:, 1] < .012
            d3[mm] = np.where((low & (p[mm][:, 2] < EDGE))[:, None], np.array([.05, 1, 0], F), d3[mm])
    d3[ids == -2] = np.array([1, 0, 0], F)
    d3[ids == -3] = np.array([1, 0, 0], F)
    d3[ids == -4] = np.array([1, 0, .0], F)
    dx, dy = d3 @ r, d3 @ u
    ang = np.arctan2(-dy, dx)
    gone = np.where(ids == -2, _smooth(.35, 1.75, p[:, 2] + .25 * np.abs(p[:, 0])), 0) + (ids == -9)
    return (col.reshape(RH, RW, 3), ids.reshape(RH, RW), ang.reshape(RH, RW).astype(F), gone.reshape(RH, RW, 1).astype(F))

def _tone(c):
    """Light to paint: a long shoulder in the lights, deep colored darks."""
    c = np.maximum(c, 0) * 2.65
    m = c.max(-1, keepdims=True) + 1e-6
    each, whole = c * (1 + c / 9) / (1 + c * .72), c * (1 + m / 9) / (1 + m * .72)
    c = each * .42 + whole * .58                          # so that the lights stay warm and do not turn lemon
    return np.clip(c, 0, 1) ** (1 / 2.2)

def _air(variant):
    """The dark behind, the glow in it, and the flame (on the study's plane, paint values)."""
    yy, xx = np.mgrid[0:RH, 0:RW].astype(F)
    f0 = _project(FLAME)
    f1 = _project(FLAME - np.array([0, FINGER if variant else 0, 0], F))
    d0 = np.hypot((xx - f0[0]) / 1.12, yy - (f0[1] + 12)) / RW
    d1 = np.hypot(xx - f1[0], (yy - f1[1]) / 1.15) / RW
    wide = np.exp(-(d0 / .20)) * .62 + np.exp(-(d0 / .5) ** 2) * .16
    near = np.exp(-(d1 / .042)) * .80 + np.exp(-(d1 / .016) ** 2) * .30
    return wide, near, f1

# ------------------------------------------------------------------ the painting

def _brushes(length, width, rng, turns=32, bends=3, hairs=3):
    """A box of brush marks: how the paint covers, and how thick it lies."""
    R = int(np.ceil(length * .5 + width * .5 + 2))
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(F)
    box = []
    for h in range(hairs):
        n = max(int(width * 1.1), 4)
        comb = ndi.gaussian_filter1d(rng.random(n + 6).astype(F), .7)
        comb = (comb - comb.min()) / (np.ptp(comb) + 1e-6)
        ends = ndi.gaussian_filter1d(rng.random(n + 6).astype(F), .8) - .5
        for b in range(bends):
            bow = (b - (bends - 1) / 2) * .16
            for k in range(turns):
                a = np.pi * k / turns
                u = (xx * np.cos(a) + yy * np.sin(a)) / (length * .5)
                v = (-xx * np.sin(a) + yy * np.cos(a)) / (width * .5) + bow * (u * u - .4) * length / width
                pos = (v * .5 + .5) * (n - 1) + 3
                c = np.interp(pos, np.arange(n + 6), comb).astype(F)
                e = np.interp(pos, np.arange(n + 6), ends).astype(F)
                uu = u + e * .5
                soft = 2.2 / width + .05
                cover = _smooth(1 + soft, 1 - soft - .12, np.abs(v)) * _smooth(-1.02, -.86, uu) * _smooth(1.02, .55, uu)
                dry = np.clip(1.25 - _smooth(-.2, 1., uu) * (1 - c) * 1.1, 0, 1)
                cover = cover * dry * (.62 + .38 * c)
                thick = cover * (.35 + .75 * c + .35 * _smooth(.75, 1., np.abs(v)) + .3 * _smooth(.3, .8, uu))
                box.append((cover.astype(F), (c - .5).astype(F), thick.astype(F)))
    return R, box, turns, bends, hairs

def _lay(can, hgt, study, ids, ang, weight, count, length, width, sigma, load, rng, dark_soft, firm=1.0, jitter=.22, tint=.05, fat=1.0):
    """Lay one coat: many marks of one brush, each the color of the study beneath it."""
    look = np.stack([ndi.gaussian_filter(study[..., i], sigma) for i in range(3)], -1) if sigma > .3 else study
    R, box, turns, bends, hairs = _brushes(length, width, rng)
    w = np.cumsum(weight.ravel().astype(np.float64))
    at = np.searchsorted(w, (np.arange(count) + rng.random(count)) / count * w[-1])
    at = np.minimum(at, len(w) - 1)
    at = at[rng.permutation(count)]
    wy, wx = np.unravel_index(at, weight.shape)
    sy, sx = H / weight.shape[0], W / weight.shape[1]
    ys = np.clip((wy + rng.random(count)) * sy, 0, H - 1).astype(int)
    xs = np.clip((wx + rng.random(count)) * sx, 0, W - 1).astype(int)
    a = ang[ys, xs] + rng.normal(0, jitter, count)
    pick = (np.round((a % np.pi) / np.pi * turns).astype(int) % turns) + turns * (rng.integers(0, bends, count) + bends * rng.integers(0, hairs, count))
    col = look[ys, xs]
    lum = col @ np.array([.3, .59, .11], F)
    vary = rng.normal(0, 1, (count, 1)).astype(F) * tint + rng.normal(0, 1, (count, 3)).astype(F) * tint * np.array([.5, .35, .6], F)
    col = col * (1 + vary) + vary * .012
    op = load * (.72 + .28 * rng.random(count).astype(F))
    leak = np.clip(1 - firm * _smooth(dark_soft, dark_soft + .16, lum), .03, 1)
    body = (.35 + .75 * lum) * fat
    for i in range(count):
        y, x = ys[i], xs[i]
        y0, y1, x0, x1 = max(y - R, 0), min(y + R + 1, H), max(x - R, 0), min(x + R + 1, W)
        cover, comb, thick = box[pick[i]]
        cut = (slice(y0 - y + R, y1 - y + R), slice(x0 - x + R, x1 - x + R))
        here = (slice(y0, y1), slice(x0, x1))
        m = cover[cut] * op[i]
        if leak[i] < .97:
            m = m * np.where(ids[here] == ids[y, x], 1, leak[i]).astype(F)
        c = can[here]
        c += m[..., None] * (col[i] * (1 + .16 * comb[cut][..., None]) - c)
        h = hgt[here]
        h += m * (thick[cut] * body[i] - h)

def _cracks(rng, light):
    """Fine age cracks: thin crooked nets, closer together where the paint is light and thick."""
    out = np.zeros((H, W), F)
    yy, xx = np.mgrid[0:H, 0:W].astype(F)
    for cell, keep in ((44, .47), (20, .58)):
        n = int(H * W / cell ** 2)
        pts = np.stack([rng.random(n) * (H + 80) - 40, rng.random(n) * (W + 80) - 40], -1)
        wy = yy + (_field((H, W), 26, rng, 3) - .5) * 22
        wx = xx + (_field((H, W), 26, rng, 3) - .5) * 22
        step = 1
        d, _ = cKDTree(pts).query(np.stack([wy[::step, ::step].ravel(), wx[::step, ::step].ravel()], -1), k=2)
        gap = (d[:, 1] - d[:, 0]).reshape(H, W).astype(F)
        part = _field((H, W), 60, rng, 2)
        some = _smooth(keep + .10, keep - .06, part - (light - .3) * .42)
        out = np.maximum(out, _smooth(1.3, .30, gap) * some * (1. if cell > 30 else .75))
    return out

def _flame(can, hgt, at, rng):
    """The flame itself, laid thick and wet, last of all."""
    k = W / RW
    x0, y0 = at[0] * k, at[1] * k
    y1, y2 = y0 + 34, y0 - 62                                 # foot and tip
    box = (slice(int(y2 - 30), int(y1 + 30)), slice(int(x0 - 50), int(x0 + 50)))
    yy, xx = np.mgrid[box].astype(F)
    t = np.clip((y1 - yy) / (y1 - y2), 0, 1)
    lean = 5.5 * np.sin(t * 2.6) * t
    half = 20 * np.clip(np.sin(np.pi * t ** .62), 0, 1) ** .9 * (1 - .28 * t) + .1
    e = np.abs(xx - x0 - lean) / half
    inside = _smooth(1.12, .70, e) * _smooth(0, .05, t) * _smooth(1, .93, t)
    core = _smooth(.85, .15, e) * _smooth(.10, .34, t) * _smooth(1.0, .62, t)
    streak = ndi.gaussian_filter(rng.random(yy.shape).astype(F), (9, 1.1)) - .5
    streak = streak / (np.abs(streak).max() + 1e-6)
    c = np.array([.96, .56, .15], F) * (1 - core[..., None]) + np.array([1.0, .95, .74], F) * core[..., None]
    base = (_smooth(.20, .04, t) * .75)[..., None]
    c = c * (1 - base) + base * np.array([.36, .30, .34], F)
    c = c * (1 + .10 * streak[..., None])
    can[box] += (inside * .96)[..., None] * (c - can[box])
    hgt[box] += inside * (.9 + .5 * streak - hgt[box])
    wick = _smooth(2.6, 1.2, np.abs(xx - x0 - 2.2 * np.sin((y1 - yy) / 11))) * (yy < y1 + 5) * (yy > y1 - 24)
    can[box] += (wick * .85)[..., None] * (np.array([.16, .07, .04], F) - can[box])

def _picture(variant, a, b):
    """The study in paint values, with the air in it."""
    lin, ids, ang, gone = _study(variant)
    wide, near, at = _air(variant)
    pic = _tone(lin)
    # the dark behind: brown, wine and a breath of midnight, never plain black
    xn = np.linspace(0, 1, RW, dtype=F)[None, :, None] + .22 * (b[..., None] - .5)
    yn = np.linspace(0, 1, RH, dtype=F)[:, None, None]
    night = np.clip(_smooth(.50, .98, xn) + .8 * _smooth(.16, -.05, xn) * _smooth(.6, .1, yn), 0, 1) * .85
    back = np.array([.118, .072, .062], F) * (1 - night) + np.array([.066, .078, .112], F) * night
    back = back * (.70 + .60 * a[..., None]) + (b[..., None] - .5) * np.array([.030, -.004, -.040], F)
    air = wide[..., None] * np.array([.330, .175, .070], F)
    here = pic + .55 * back * np.array([.95, .80, .72], F) * (1 - np.clip(pic / .35, 0, 1)) + air * .22
    pic = here * (1 - gone) + (back + air * .85) * gone
    pic = pic + near[..., None] * np.array([.70, .40, .14], F) * (1 - pic * .6)
    return np.clip(pic, 0, 1), ids, ang, at

def paint(variant=0):
    rng = np.random.default_rng(1650)
    a, b = _field((RH, RW), 210, rng, 3), _field((RH, RW), 120, rng, 3)
    paint_, ids, ang, at = _picture(variant, a, b)
    first, ids0 = (paint_, ids) if not variant else _picture(0, a, b)[:2]

    k = (H / RH, W / RW)
    big = np.stack([ndi.zoom(paint_[..., i], k, order=1, mode='nearest', grid_mode=True) for i in range(3)], -1)
    yy = np.minimum((np.arange(H) / k[0]).astype(int), RH - 1)
    xx = np.minimum((np.arange(W) / k[1]).astype(int), RW - 1)
    # outlines of the things, drawn out smoothly to the size of the canvas
    idb, best = ids[yy][:, xx], np.zeros((H, W), F)
    for i in np.unique(ids):
        near_ = ndi.zoom(ndi.gaussian_filter((ids == i).astype(F), .8), k, order=1, mode='nearest', grid_mode=True)
        idb = np.where(near_ > best, i, idb)
        best = np.maximum(best, near_)
    # brush directions: the dark is scrubbed in loose sweeps
    swirl = (_field((RH, RW), 170, rng, 2) - .5) * 5.0 + .7
    ang = np.where(ids == -9, swirl, ang)
    # on the flat of the table it lies across, but turns to follow the edge of a shadow or a board
    soft = ndi.gaussian_filter(paint_ @ np.array([.3, .59, .11], F), 1.6)
    gy, gx = ndi.sobel(soft, 0), ndi.sobel(soft, 1)
    along = np.arctan2(gx, -gy)
    slope = np.hypot(gx, gy)
    turn = np.where(np.isin(ids, (-2, -3, -4)), _smooth(.03, .10, slope), .9 * _smooth(.16, .42, slope)) * (ids != -9)
    c2 = np.cos(2 * ang) * (1 - turn) + np.cos(2 * along) * turn
    s2 = np.sin(2 * ang) * (1 - turn) + np.sin(2 * along) * turn
    c2, s2 = ndi.gaussian_filter(c2, 1.2), ndi.gaussian_filter(s2, 1.2)
    angb = (.5 * np.arctan2(s2, c2))[yy][:, xx]

    # where the small brushes go: edges, lights, small forms. Taken from the first state for both.
    lum = first @ np.array([.3, .59, .11], F)
    edge = ndi.gaussian_filter(np.hypot(ndi.sobel(lum, 0), ndi.sobel(lum, 1)), 1.5)
    solid = ndi.gaussian_filter((ids0 >= 0).astype(F), 3)
    w1 = np.ones((RH, RW), F)
    w2 = .35 + solid * 1.0 + np.clip(edge * 2, 0, 1)
    loaf = ndi.gaussian_filter((ids0 == 10).astype(F), 1)
    w3 = .06 + loaf * .5 + solid * .45 + np.clip(edge * 3, 0, 1.3) * (.3 + lum)
    w4 = .01 + loaf * .55 + solid * .12 + np.clip(edge * 4, 0, 1.6) * (.15 + lum)

    rng = np.random.default_rng(1651)
    ground = np.array([.27, .145, .095], F)
    can = ground * (.8 + .4 * _field((H, W), 30, rng, 3)[..., None])
    can = can.astype(F)
    hgt = np.zeros((H, W), F)
    _lay(can, hgt, big, idb, angb, w1, 1500, 150, 44, 9, .92, rng, .22, .8, .30, .10)
    _lay(can, hgt, big, idb, angb, w1, 5200, 84, 23, 5, .88, rng, .17, .9, .26, .085)
    _lay(can, hgt, big, idb, angb, w2, 13000, 46, 12, 2.4, .86, rng, .14, .95, .20, .075)
    _lay(can, hgt, big, idb, angb, w3, 22000, 27, 6.5, 1.2, .84, rng, .12, .97, .16, .06)
    _lay(can, hgt, big, idb, angb, w4, 24000, 15, 3.6, .5, .85, rng, .12, .97, .14, .05)
    w5 = np.clip(lum - ndi.gaussian_filter(lum, 7) - .035, 0, .3) * solid + 1e-5
    _lay(can, hgt, np.clip(big * 1.10 + .03, 0, 1), idb, angb, w5, 3000, 14, 4.6, .9, .85, rng, .12, .97, .25, .04, 1.4)
    _knife(can, hgt, np.random.default_rng(1653))
    _flame(can, hgt, at, rng)
    return _age(can, hgt, np.random.default_rng(1652))

def _knife(can, hgt, rng):
    """The knife gets its edge last, with the smallest brush."""
    tip, end = np.array([-.150, .010, -.385], F), np.array([.190, .021, -.770], F)
    kd = _norm(end - tip)
    ks = _norm(np.cross(np.array([0, 1, 0], F), kd))
    ku = np.cross(kd, ks)
    LK = float(np.sqrt(((end - tip) ** 2).sum()))
    k = W / RW
    at = lambda u, v, w=.004: np.array(_project(tip + kd * u + ks * v + ku * w), float).reshape(-1)[:2] * k

    def pull(us, vs, col, wide, much, thick=.5, w=.004, taper=True):
        """One pull of the brush through some places on the knife."""
        us, vs = np.asarray(us, float), np.asarray(vs, float)
        t = np.linspace(0, 1, 60 if abs(us[-1] - us[0]) < .01 else 420)
        q = np.array([at(a, b, w) for a, b in zip(np.interp(t, np.linspace(0, 1, len(us)), us), np.interp(t, np.linspace(0, 1, len(vs)), vs))])
        q = q + ndi.gaussian_filter1d(rng.normal(0, 1.6 * len(t) ** .5 / 7.7, q.shape), len(t) / 9, axis=0)
        x0, y0 = np.maximum(np.floor(q.min(0) - 12).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(q.max(0) + 12).astype(int), [W, H])
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(F)
        d = np.sqrt((xx[..., None] - q[:, 0]) ** 2 + (yy[..., None] - q[:, 1]) ** 2)
        i = d.argmin(-1)
        s_ = t[i]
        ww = wide * (np.clip(np.sin(np.pi * np.clip(s_, .02, .98)) * 2.2, .25, 1) if taper else 1)
        a = np.clip((ww - d.min(-1)) / 1.3 + .5, 0, 1) * much * (.88 + .12 * np.sin(s_ * 9 + 2))
        c = np.asarray(col, F)
        can[y0:y1, x0:x1] += a[..., None] * (c - can[y0:y1, x0:x1])
        hgt[y0:y1, x0:x1] += a * thick

    # which side of it lies toward the candle: the one that is higher on the canvas
    up = 1 if at(.2, .02)[1] < at(.2, -.02)[1] else -1
    # blade: cold gray, a warm reflection of the board, the lit back and the dark edge
    pull([.055, .16, .315], [-.012 * up, -.014 * up, -.016 * up], (.30, .235, .185), 4.2, .55)
    pull([.040, .15, .318], [.006 * up, .008 * up, .009 * up], (.52, .50, .455), 4.6, .60)
    pull([.012, .10, .318], [.013 * up, .0225 * up, .0235 * up], (.93, .82, .60), 1.5, .92, .9)
    pull([.060, .12, .20], [.012 * up, .014 * up, .014 * up], (.97, .90, .72), 2.3, .75, 1.0)
    pull([.004, .09, .318], [-.012 * up, -.0245 * up, -.0265 * up], (.075, .048, .036), 1.9, .85)
    # handle: old dark horn between a collar and a cap, two pins through it
    a, b = .345, LK - .010
    for v, c, w_, m in ((-.016, (.105, .058, .036), 5.6, .92), (-.004, (.235, .125, .066), 6.4, .90), (.009, (.40, .235, .120), 5.0, .85)):
        pull([a, (a + b) / 2, b], [v * up, v * up * .86, v * up * 1.15], c, w_, m, .4, .012, False)
    pull([a + .012, (a + b) / 2, b - .02], [.0125 * up, .0115 * up, .0145 * up], (.86, .60, .33), 1.7, .80, .9, .014)
    pull([a, (a + b) / 2, b + .01], [-.0215 * up, -.0195 * up, -.0250 * up], (.060, .036, .028), 4.4, .92, .3, .008)
    for u in (.40, .455):
        pull([u, u + .003], [.001, .001], (.09, .052, .034), 4.2, .85, .3, .016, False)
        pull([u, u + .002], [.003 * up, .003 * up], (.90, .68, .38), 2.4, .92, .9, .016, False)
    for u, w_, sp in ((.332, 4.0, .021), (LK + .001, 5.0, .0245)):
        pull([u, u], [-sp * up, sp * up], (.36, .215, .095), w_, .95, .5, .010, False)
        pull([u - .002, u - .002], [-.004 * up, sp * .82 * up], (.95, .74, .40), w_ * .46, .92, 1.0, .012)


def _age(can, hgt, rng):
    """Raking light on the paint, weave, cracks, varnish, grime."""
    light = ndi.gaussian_filter(can @ np.array([.3, .59, .11], F), 5)
    h = ndi.gaussian_filter(hgt, .7)
    rake = (np.roll(h, (-1, -1), (0, 1)) - np.roll(h, (1, 1), (0, 1)))
    yy, xx = np.mgrid[0:H, 0:W].astype(F)
    weave = np.sin(xx * 2 * np.pi / 5.1 + .6 * np.sin(yy / 40)) * np.sin(yy * 2 * np.pi / 5.1)
    out = can * (1 + np.clip(rake, -.4, .4) * .25 + weave[..., None][..., 0] * .010)[..., None]
    cr = _cracks(rng, light)[..., None]
    cr = cr * (.10 + .09 * _smooth(.12, .6, light)[..., None])
    out = out * (1 - cr) + cr * np.array([.10, .060, .040], F)
    lip = np.roll(cr, (1, 1), (0, 1)) * (1 - cr)
    out = out * (1 + lip * .20)
    # varnish: warm, thicker in the corners, run and mottled
    r = np.hypot((xx / W - .5) * 2, (yy / H - .5) * 2)
    old = np.clip(.34 + .42 * _smooth(.65, 1.45, r) + .22 * (_field((H, W), 260, rng, 3) - .5), 0, 1)[..., None]
    out = out * (1 - old * np.array([.04, .15, .27], F)) + old * np.array([.030, .017, .006], F)
    out = out * (1 - .30 * _smooth(.85, 1.5, r)[..., None])
    grime = _smooth(.90, 1.0, yy / H + .05 * (_field((H, W), 90, rng, 3) - .5))[..., None]
    out = out * (1 - .30 * grime) + grime * np.array([.018, .013, .010], F)
    fly = _smooth(.992, .998, ndi.gaussian_filter(rng.random((H, W)), 1.0) * 1.0 + .205)[..., None]
    out = out * (1 - .4 * fly)
    return np.clip(out, 0, 1).astype(np.float64)

if __name__ == '__main__':
    import sys, time
    out = '/tmp/claude-0/s/307969720112/scratchpad/paint/longtable/'
    tag = sys.argv[1]
    for v in range(VARIANTS) if len(sys.argv) < 3 else [int(sys.argv[2])]:
        t0, c0 = time.time(), time.process_time()
        a = paint(v)
        im = Image.fromarray((a * 255 + .5).astype('uint8'))
        im.save(out + '%s_%d.png' % (tag, v))
        half = im.resize((W // 2, H // 2), Image.LANCZOS)
        half.save(out + '%s_%d_half.png' % (tag, v))
        l = np.asarray(half) @ np.array([.2126, .7152, .0722]) / 255
        print(v, 'wall %.0f cpu %.0f' % (time.time() - t0, time.process_time() - c0),
              'mean %.3f  >.55 %.1f%%  <.05 %.1f%%' % (l.mean(), 100 * (l > .55).mean(), 100 * (l < .05).mean()))
