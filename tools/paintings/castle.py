"""A half-ruined castle on dark cliffs above a frozen northern sea at dusk, the last sun under its bridge; four states of the same view."""
import math
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import Voronoi, cKDTree
from PIL import Image, ImageDraw

TITLE = 'The House, Late in the Day'
FRAME = 'gilded'
VARIANTS = 4            # 0 ruin, 1 sheltered, 2 restored, 3 enchanted

H, W = 1000, 1360
HZ = 592                # the horizon
SX, SY = 606, 556       # the sun, low behind the bridge
F = np.float32
YY, XX = np.mgrid[0:H, 0:W].astype(F)


# ---------------------------------------------------------------- small tools
def rng(k):
    return np.random.default_rng(718300 + k)


def C(*v):
    return np.array(v, F)


def sst(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t, F)
    if t.ndim >= 2 and t.shape[-1] != 1:
        t = t[..., None]
    return a * (1 - t) + b * t


def noise(k, sx, sy=None, octv=4, gain=.5):
    """Soft fractal noise over the canvas, about -1..1; sx, sy are the sizes of its largest blots."""
    sy = sy or sx
    r = rng(k)
    out = np.zeros((H, W), F)
    amp, tot = 1., 0.
    for _ in range(octv):
        gh, gw = int(H / sy) + 4, int(W / sx) + 4
        g = Image.fromarray(r.normal(0, 1, (gh, gw)).astype(F), 'F')
        ox, oy = r.random(2)
        box = (1 + ox, 1 + oy, 1 + ox + W / sx, 1 + oy + H / sy)
        out += amp * np.asarray(g.resize((W, H), Image.BICUBIC, box=box), F)
        tot += amp * amp
        amp *= gain
        sx, sy = max(sx / 2, 1.3), max(sy / 2, 1.3)
    return out / math.sqrt(tot) * .62


def blur(a, s):
    if a.ndim == 3:
        return np.stack([ndi.gaussian_filter(a[..., i], s) for i in range(3)], -1)
    return ndi.gaussian_filter(a, s)


def lum(a):
    return a[..., 0] * .3 + a[..., 1] * .59 + a[..., 2] * .11


def warp(a, dx, dy):
    return ndi.map_coordinates(a, [YY + dy, XX + dx], order=1, mode='nearest').astype(F)


def ramp(v, stops):
    xs = [s[0] for s in stops]
    return np.stack([np.interp(v, xs, [s[1][i] for s in stops]) for i in range(3)], -1).astype(F)


# ---------------------------------------------------------------- the brush
class Brush:
    """One size of brush: many marks, turned to all angles, each with its bristles, a loaded start and a dry end."""
    A, K = 40, 6

    def __init__(self, L, WD, k, dry=.5, curve=.10):
        r = rng(9000 + k)
        self.st = []
        R = int(math.ceil(L / 2 + WD / 2 + 2))
        gy, gx = np.mgrid[-R:R + 1, -R:R + 1].astype(F)
        for q in range(self.K):
            bri = ndi.gaussian_filter1d(r.random(256), .9)
            bri = (bri - bri.min()) / (bri.max() - bri.min())
            edge = ndi.gaussian_filter1d(r.normal(0, 1, 128), 5)
            edge = edge / (np.abs(edge).max() + 1e-6)
            cv = r.uniform(-1, 1) * curve
            d = dry * r.uniform(.5, 1.3)
            flip = -1 if q % 2 else 1
            row = []
            for a in range(self.A):
                th = a * math.pi / self.A
                u = (gx * math.cos(th) + gy * math.sin(th)) * flip
                v = -gx * math.sin(th) + gy * math.cos(th)
                v = v + cv * (u * u / L - L / 12)
                s = u / L + .5
                e = np.interp(np.clip(s, 0, 1) * 127, np.arange(128), edge) * .16 * WD
                p = np.clip((WD / 2 + e - np.abs(v)) / max(1., WD * .16) + .3, 0, 1)
                b = np.interp((v / WD + .5) * 26 + 100 + 3 * s, np.arange(256), bri).astype(F)
                along = sst(0, .05 + 1.2 / L, s) * (1 - sst(1 - .45 * d, 1.02, s + (.5 - b) * .55 * d))
                al = (p * along * (.70 + .30 * b)).astype(F)
                ys, xs = np.where(al > .02)
                y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
                row.append((al[y0:y1, x0:x1, None].copy(), b[y0:y1, x0:x1, None].copy(), y0 - R, x0 - R))
            self.st.append(row)


BR = {}


def brush(name):
    if name not in BR:
        spec = dict(wash=(190, 46, 1, .6, .10), broad=(110, 24, 2, .7, .12), mid=(62, 12, 3, .7, .12),
                    small=(34, 6.6, 4, .6, .10), fine=(19, 3.8, 5, .5, .06), hair=(12, 2.3, 6, .4, .04),
                    dab=(9, 5.0, 7, .3, .05), long=(70, 5.5, 8, .8, .08))[name]
        BR[name] = Brush(*spec)
    return BR[name]


class Canvas:
    def __init__(self):
        self.c = np.zeros((H, W, 3), F)
        self.h = np.zeros((H, W, 1), F)

    def lay(self, name, xs, ys, ths, cols, alpha, thick, k, mask=None, bristle=.22):
        st = brush(name).st
        r = rng(5000 + k)
        n = len(xs)
        ks = r.integers(0, Brush.K, n)
        ai = np.round(np.asarray(ths) / math.pi * Brush.A).astype(int) % Brush.A
        alpha = np.broadcast_to(np.asarray(alpha, F), (n,))
        thick = np.broadcast_to(np.asarray(thick, F), (n,))
        X, Y = np.round(xs).astype(int), np.round(ys).astype(int)
        c, h = self.c, self.h
        cols = np.asarray(cols, F)
        m3 = None if mask is None else mask[..., None]
        for i in range(n):
            al, b, oy, ox = st[ks[i]][ai[i]]
            y0, x0 = Y[i] + oy, X[i] + ox
            y1, x1 = y0 + al.shape[0], x0 + al.shape[1]
            if y0 < 0 or x0 < 0 or y1 > H or x1 > W:
                a0, b0 = max(0, -y0), max(0, -x0)
                a1, b1 = al.shape[0] - max(0, y1 - H), al.shape[1] - max(0, x1 - W)
                if a1 <= a0 or b1 <= b0:
                    continue
                al, b = al[a0:a1, b0:b1], b[a0:a1, b0:b1]
                y0, x0, y1, x1 = y0 + a0, x0 + b0, y0 + a1, x0 + b1
            a = al * alpha[i]
            if m3 is not None:
                a = a * m3[y0:y1, x0:x1]
            p = c[y0:y1, x0:x1]
            p += (cols[i] * (1 + bristle * (b - .5)) - p) * a
            q = h[y0:y1, x0:x1]
            q += (b * thick[i] - q) * a


def cover(cv, name, study, theta, n, k, alpha=.8, soft=1.5, jit=.06, hue=.03, spread=.18, mask=None,
          prob=None, impasto=1., bristle=.22, region=None):
    """Lay n marks of one brush all over (or where prob says), each taking its color from the study."""
    r = rng(k)
    xs, ys = r.random(n) * W, r.random(n) * H
    u = r.random(n)
    jv, jh, jt, ja = r.normal(0, 1, n), r.normal(0, 1, n), r.normal(0, 1, n), r.random(n)
    xi, yi = xs.astype(int), ys.astype(int)
    keep = np.ones(n, bool)
    if prob is not None:
        keep &= u < prob[yi, xi]
    if region is not None:
        keep &= region[yi, xi] > .35
    if keep.sum() == 0:
        return
    st = blur(study, soft) if soft > 0 else study
    col = st[yi, xi] * (1 + jit * jv)[:, None]
    col = col + jh[:, None] * hue * C(1, .1, -1)[None] * (.3 + lum(col))[:, None]
    th = theta[yi, xi] + jt * spread
    L = lum(col)
    thick = impasto * (.25 + 1.3 * np.clip(L, 0, 1))
    al = alpha * (.75 + .25 * ja)
    cv.lay(name, xs[keep], ys[keep], th[keep], np.clip(col, 0, 1.2)[keep], al[keep], thick[keep], k, mask, bristle)


def line(cv, name, pts, col, k, alpha=.85, thick=.6, step=.45, jit=.07, wob=.5, mask=None, bristle=.2):
    """Draw along a path with short overlapping marks, the way a loaded small brush does."""
    L = {'hair': 12, 'fine': 19, 'small': 34, 'dab': 9, 'mid': 62, 'long': 70}[name]
    P = np.asarray(pts, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    n = max(1, int(round(d[-1] / (L * step))))
    s = (np.arange(n) + .5) / n * d[-1]
    xs, ys = np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])
    e = L * .3
    dx = np.interp(s + e, d, P[:, 0]) - np.interp(s - e, d, P[:, 0])
    dy = np.interp(s + e, d, P[:, 1]) - np.interp(s - e, d, P[:, 1])
    r = rng(k)
    col = np.asarray(col, F)
    if col.ndim == 1:
        col = np.repeat(col[None], n, 0)
    else:
        col = np.stack([np.interp(s, np.linspace(0, d[-1], len(col)), col[:, i]) for i in range(3)], -1)
    col = col * (1 + jit * r.normal(0, 1, n))[:, None]
    cv.lay(name, xs + r.normal(0, wob, n), ys + r.normal(0, wob, n), np.arctan2(dy, dx), col, alpha, thick, k, mask, bristle)


# ---------------------------------------------------------------- a study made of cut shapes
class Layer:
    def __init__(self):
        self.c = np.zeros((H, W, 3), F)
        self.m = np.zeros((H, W), F)
        self.th = np.full((H, W), math.pi / 2, F)

    def poly(self, pts, col, th=None, holes=(), a=1., cut=False, ss=4):
        polys = [np.asarray(pts, float)]
        x0 = int(max(0, math.floor(min(p[:, 0].min() for p in polys)) - 1))
        x1 = int(min(W, math.ceil(max(p[:, 0].max() for p in polys)) + 2))
        y0 = int(max(0, math.floor(min(p[:, 1].min() for p in polys)) - 1))
        y1 = int(min(H, math.ceil(max(p[:, 1].max() for p in polys)) + 2))
        if x1 <= x0 or y1 <= y0:
            return
        im = Image.new('L', ((x1 - x0) * ss, (y1 - y0) * ss), 0)
        d = ImageDraw.Draw(im)
        off = np.array([x0, y0])
        for p in polys:
            d.polygon([tuple(q) for q in (p - off) * ss], fill=255)
        for hpt in holes:
            d.polygon([tuple(q) for q in (np.asarray(hpt, float) - off) * ss], fill=0)
        m = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), F) / 255 * a
        sl = (slice(y0, y1), slice(x0, x1))
        if cut:
            self.m[sl] *= 1 - m
            return
        if callable(col):
            c = col(XX[sl], YY[sl], sl)
        else:
            c = np.broadcast_to(C(*col), m.shape + (3,))
        self.c[sl] = self.c[sl] * (1 - m[..., None]) + c * m[..., None]
        self.m[sl] = np.maximum(self.m[sl], m)
        if th is not None:
            t = th(XX[sl], YY[sl]) if callable(th) else th
            self.th[sl] = np.where(m > .4, t, self.th[sl])


# ---------------------------------------------------------------- sky and ice (the same in all four)
CLOUD = 2


def sky_study():
    v = np.clip((HZ - YY) / HZ, 0, 1)
    v = v + noise(1, 500, 260, 3) * .05
    base = ramp(v, [(0, (.72, .50, .33)), (.10, (.70, .47, .33)), (.25, (.58, .43, .37)), (.45, (.42, .39, .41)),
                    (.68, (.26, .30, .38)), (1, (.15, .20, .29))])
    # the pale opening in the clouds, behind the towers
    g2 = np.exp(-(((XX - 800) / 430) ** 2 + ((YY - 330) / 230) ** 2))
    base = mix(base, C(.82, .71, .58), g2 * .74)
    g1 = np.exp(-(((XX - SX) / 330) ** 2 + ((YY - SY) / 150) ** 2))
    base = mix(base, C(1.0, .78, .46), g1 * .92)
    # sheets of cloud, drawn out along the wind and flatter toward the horizon
    per = np.interp(YY[:, 0], [0, HZ], [1.0, .30]).astype(F)[:, None]
    n = noise(CLOUD, 310, 84, 5, .52)
    yw = np.cumsum(1 / per, 0) / (1 / per).sum() * HZ * .9
    tilt = (XX - 680) * -.045 + 26 * np.sin(XX / 330.)
    wx = 150 * noise(8, 380, 150, 3) + (YY - 300) * -.9
    n = ndi.map_coordinates(n, [np.clip(yw + tilt + 60 + 22 * noise(9, 260, 120, 3), 0, H - 1), 230 + (XX + wx) * .66], order=1, mode='reflect').astype(F)
    n = n + .25 * noise(3, 190, 40, 4)
    open_ = g2 * .62 + g1 * .52
    top = sst(330, 40, YY) * .18 + sst(420, 0, XX) * .10 + sst(1080, 1360, XX) * .16
    cl = sst(.06, .62, n - open_ + top)
    cl = cl * (1 - .85 * sst(HZ - 118, HZ - 52, YY + 14 * noise(12, 200, 50, 3)))      # a strip left open along the edge of the world
    base = mix(base, C(.60, .43, .39), sst(520, 60, XX) * np.exp(-((YY - 545) / 60) ** 2) * .8)
    lit = np.clip(cl - np.roll(cl, -11, 0), 0, 1)     # undersides, where the low sun reaches
    near = np.exp(-(((XX - SX) / 560) ** 2 + ((YY - SY) / 380) ** 2))
    dark = mix(C(.17, .19, .26), C(.37, .24, .24), near)
    dark = mix(dark, C(.30, .27, .31), sst(.2, .8, noise(4, 220, 60, 3) + .3) * .5)
    out = mix(base, dark, cl * .86)
    rim = mix(C(.58, .36, .33), C(1.0, .72, .42), near)
    out = mix(out, rim, np.clip(lit * 2.4, 0, .85) * (.25 + .75 * near))
    # veiled disc
    d = np.hypot(XX - SX, (YY - SY))
    out = mix(out, C(1.0, .90, .62), sst(46, 10, d) * .55)
    out = mix(out, C(1.0, .95, .74), sst(21, 15, d) * .95)
    # far coast, almost lost: old peaks, their right flanks still seeing the sun
    pk = [(-14, 566), (30, 546), (64, 558), (112, 527), (146, 547), (170, 541), (212, 505), (246, 533), (268, 524), (312, 550), (344, 545), (398, 566), (452, 572),
          (520, 579), (640, 582), (900, 580), (1190, 574), (1270, 562), (1320, 568), (1380, 556)]
    M = Layer()
    line_ = smooth_path(pk, 9, 1.7, 13)
    fn = noise(10, 26, 40, 4)

    def coast(warm):
        def f(X, Y, sl):
            c = mix(C(.275, .275, .355), C(.80, .55, .37), np.exp(-((X - SX) / 170) ** 2))
            l = mix(C(.56, .46, .47), C(.97, .74, .48), np.exp(-((X - SX) / 260) ** 2))
            c = mix(c, l, np.clip(warm + .5 * sst(.1, .5, fn[sl]), 0, 1) * .8)
            return mix(c, mix(C(.47, .40, .43), C(.85, .60, .41), np.exp(-((X - SX) / 260) ** 2)), sst(550, HZ, Y) * .75)
        return f
    M.poly(np.r_[line_, [(1380, HZ + 3), (-14, HZ + 3)]], coast(0.))
    for x, y, w in ((30, 546, 30), (112, 527, 34), (170, 541, 20), (212, 505, 44), (268, 524, 36), (344, 545, 40), (1270, 562, 30)):
        M.poly(smooth_path([(x, y + 1), (x + w * .45, y + (HZ - y) * .42), (x + w * 1.05, HZ), (x + w * .5, HZ), (x + w * .34, y + (HZ - y) * .6), (x + w * .02, y + (HZ - y) * .34)], 5, 1.5, int(x) + 7), coast(.75), a=.8)
    out = mix(out, M.c, M.m * .9)
    th = (tilt * 0 - .045 + .08 * np.cos(XX / 330.) + noise(7, 300, 120, 2) * .22).astype(F)
    mist = np.exp(-((YY - HZ + 1) / 7.) ** 2) * .55
    out = mix(out, mix(C(.47, .41, .44), C(.93, .67, .44), np.exp(-((XX - SX) / 250) ** 2)), mist)
    return np.clip(out, 0, 1.1).astype(F), th, cl, M


def lead_x(Z):
    """The open water: where it runs, seen in the plane of the ice."""
    return 1.18 + .62 * np.sin(Z * 1.5 + 2.2) * np.exp(-Z * .12) - .10 * (Z - 1)


def floes():
    r = rng(20)
    return np.c_[r.uniform(-34, 34, 8200), r.uniform(.6, 26, 8200)]


def ice_seams():
    """The breaks between the plates, as lines on the canvas."""
    V = Voronoi(floes() * [1, 1.25])
    r = rng(31)
    nb = noise(32, 260, 60, 3)
    out = []
    for a, b in V.ridge_vertices:
        pull = r.random(3)
        if a < 0 or b < 0:
            continue
        A, B = V.vertices[a] / [1, 1.25], V.vertices[b] / [1, 1.25]
        if min(A[1], B[1]) < .75 or max(A[1], B[1]) > 3.9:
            continue
        qa, qb = 400 / A[1], 400 / B[1]
        pa, pb = np.array([700 + A[0] * qa, HZ - 7 + qa]), np.array([700 + B[0] * qb, HZ - 7 + qb])
        if max(pa[0], pb[0]) < -10 or min(pa[0], pb[0]) > W + 10 or np.hypot(*(pa - pb)) < 7:
            continue
        m = (pa + pb) / 2
        n = nb[int(np.clip(m[1], 0, H - 1)), int(np.clip(m[0], 0, W - 1))]
        out.append((pa, pb, (qa + qb) / 800, n, pull))
    return out


def ice_study():
    q = np.maximum(YY - HZ, 0) + 7
    Z, X = 400 / q, (XX - 700) / q
    r = rng(20)
    wx = noise(21, 60, 16, 3) * .012
    P = floes()
    tree = cKDTree(P * [1, 1.25])
    sel = YY > HZ - 1
    pts = np.c_[(X + wx)[sel], (Z + wx * .7)[sel] * 1.25]
    dd, ii = tree.query(pts, k=2)
    e = np.zeros((H, W), F)
    cell = np.zeros((H, W), int)
    e[sel], cell[sel] = dd[:, 1] - dd[:, 0], ii[:, 0]
    tone = r.normal(0, 1, len(P)).astype(F)[cell]
    glass = (r.random(len(P)) < .16).astype(F)[cell]
    fade = sst(12, 90, YY - HZ)
    px = q / 400 * 300                          # pixels to one step of the plane
    lane = np.exp(-(((XX - SX + (YY - HZ) * .16 + 26 * noise(22, 400, 90, 2)) / (52 + .50 * np.maximum(YY - HZ, 0))) ** 2))
    d = np.clip((YY - HZ) / (H - HZ), 0, 1)
    base = ramp(d, [(0, (.66, .48, .37)), (.12, (.55, .45, .42)), (.35, (.43, .42, .46)), (1, (.30, .34, .43))])
    base = mix(base, C(.43, .40, .46), sst(480, 120, XX) * np.exp(-np.maximum(YY - HZ, 0) / 80) * .85)
    gl = ramp(d, [(0, (1.0, .82, .52)), (.3, (.93, .74, .50)), (1, (.72, .58, .46))])
    out = mix(base, gl, np.clip(lane * (.92 - .10 * d + .10 * tone * fade), 0, 1))
    out = out * (1 + (.10 * tone - .30 * glass * (1 - lane)) * fade)[..., None] * 1.05
    drift = noise(23, 260, 16, 4)
    out = mix(out, mix(C(.60, .60, .68), C(1, .86, .62), lane), sst(.15, .9, drift) * .38)
    # pressure ridges: a lit far lip, a blue near side
    rid = np.exp(-(e / .040) ** 2) * sst(-.2, .7, noise(24, 150, 46, 3)) * fade
    h = blur(rid, (1.5, 1.5))
    sl = np.roll(h, -3, 0) - np.roll(h, 3, 0)
    out = mix(out, mix(C(.74, .66, .64), C(1.0, .88, .64), lane), np.clip(sl * 1.6, 0, .75))
    out = mix(out, mix(C(.15, .19, .28), C(.42, .29, .25), lane), np.clip(-sl * 1.9, 0, .8))
    thin = sst(1.9, .6, e * px) * sst(.1, -.5, noise(25, 260, 80, 2)) * fade
    out = mix(out, mix(C(.13, .17, .25), C(.34, .22, .20), lane), thin * .7)
    # open water, with a skin of the sky in it
    lx = lead_x(Z) + noise(26, 120, 30, 4) * .11
    wd = .15 + .09 * np.sin(Z * 2.3 + 1) + .03 * Z
    w = sst(2.2, -1.2, (np.abs(X - lx) - wd) * q / 1.0) * sst(8, 24, YY - HZ)
    wc = mix(ramp(d, [(0, (.74, .50, .34)), (.16, (.42, .34, .36)), (.35, (.19, .20, .28)), (1, (.12, .16, .24))]), C(.86, .58, .34), lane * .55)
    wc = wc * (1 + .10 * noise(27, 120, 9, 3))[..., None]
    lip = sst(.0, .5, np.roll(w, 5, 0) - w) * 1.0
    out = mix(out, wc, w)
    out = mix(out, mix(C(.78, .74, .76), C(1, .9, .68), lane), np.clip(lip, 0, 1) * .75)
    s = (XX - SX) / np.maximum(YY - HZ, 1) + noise(29, 120, 30, 3) * .10
    shr = sst(.24, .44, s) * sst(700, 716, YY)
    shl = sst(-.62, -.80, s) * sst(-2.3, -1.6, s) * sst(700, 716, YY)
    out = out * (1 - shr[..., None] * (1 - C(.59, .67, .78))) * (1 - shl[..., None] * (1 - C(.63, .69, .78)))
    th = noise(28, 240, 70, 2) * .12 + np.where(rid > .3, .1, 0)
    return np.clip(out, 0, 1.1).astype(F), th.astype(F), lane, w


# ---------------------------------------------------------------- rock
def smooth_path(pts, n=14, jit=0, k=0):
    P = np.asarray(pts, float)
    t = np.arange(len(P))
    s = np.linspace(0, len(P) - 1, (len(P) - 1) * n + 1)
    out = np.c_[np.interp(s, t, P[:, 0]), np.interp(s, t, P[:, 1])]
    if jit:
        r = rng(k)
        j = ndi.gaussian_filter1d(r.normal(0, 1, (len(s), 2)), .8, axis=0)
        out += j * jit
    return out


ROCK = {}


def rock_fields():
    if not ROCK:
        a = noise(40, 66, 210, 5, .55)
        b = noise(41, 26, 70, 4, .55)
        w = noise(42, 90, 90, 3) * 14
        f = warp(np.abs(a), w, w * .4) * 1.0 + .35 * np.abs(b)
        big = warp(noise(46, 210, 420, 3), w * 1.6, w)
        bs = blur(np.roll(big, -9, 1) - np.roll(big, 9, 1), 3) * 3.6
        ROCK['side'] = np.clip(blur(np.roll(f, -3, 1) - np.roll(f, 3, 1), .8) * 2.7 + bs, -1, 1)
        led = warp(noise(43, 150, 34, 4, .55), w, w * .3 + XX * .05)
        dl = np.roll(led, -4, 0) - np.roll(led, 4, 0)
        ROCK['ledge'] = sst(.16, .42, dl) * sst(-.25, .35, noise(44, 130, 90, 3) + .15)
        ROCK['tone'] = noise(45, 180, 120, 4)
    return ROCK


def rock_color(near=0.):
    R = rock_fields()

    def f(X, Y, sl):
        s, l, t = R['side'][sl], R['ledge'][sl], R['tone'][sl]
        sun = np.exp(-(((X - SX) / 210) ** 2 + ((Y - SY) / 170) ** 2))
        col = mix(C(.165, .165, .205), C(.215, .185, .19), sst(-.6, .6, t))
        col = col * (1 + .25 * t * .5)[..., None]
        warm = mix(C(.36, .285, .275), C(.92, .56, .30), sun)
        col = mix(col, warm, np.clip(s, 0, 1) * (.40 + .52 * sun))
        col = mix(col, C(.085, .10, .155), np.clip(-s, 0, 1) * .85)
        snow = mix(C(.44, .46, .56), C(.90, .66, .46), np.clip(sun * .9 + .25 * np.clip(s, 0, 1), 0, 1))
        col = mix(col, snow, l * .85)
        # mist where the rock meets the ice
        col = mix(col, mix(C(.36, .35, .41), C(.80, .55, .36), sun), sst(640, 706, Y) * .45)
        return col
    return f


CLIFF_TOP = [(640, 512), (668, 506), (720, 500), (790, 494), (860, 488), (960, 486), (1060, 492), (1130, 502), (1200, 514),
             (1262, 528), (1300, 552), (1332, 580), (1362, 590)]


def cliffs(L):
    left = [(640, 512), (634, 540), (622, 556), (630, 584), (640, 610), (628, 636), (610, 668), (596, 704)]
    base = [(590, 706), (640, 716), (690, 704), (745, 699), (800, 716), (850, 732), (905, 735), (950, 716), (1010, 703), (1070, 712), (1130, 728), (1190, 736), (1240, 720), (1300, 708), (1362, 714)]
    foot = lambda x: float(np.interp(x, [q[0] for q in base], [q[1] for q in base]))
    top = smooth_path(CLIFF_TOP, 8, 1.6, 50)
    L.poly(np.r_[top, smooth_path(base[::-1], 10, 2.6, 51), smooth_path(left[::-1], 8, 3.4, 52)],
           rock_color(), th=lambda X, Y: 1.45 + .35 * np.sin(X / 47. + Y / 90.))
    sp = [(668, 514, 650, 716), (716, 540, 730, 703), (806, 512, 862, 736), (846, 590, 918, 738), (985, 504, 1000, 706), (1072, 556, 1112, 726), (1140, 522, 1196, 738), (1262, 560, 1290, 710)]
    rc = rock_color()

    def tint(col, a):
        def f(X, Y, sl):
            sun = np.exp(-((X - SX) / 190) ** 2)
            return mix(rc(X, Y, sl), mix(C(*col), C(.88, .55, .32) if col[0] > .2 else C(*col), sun), a * (.75 + .5 * TX_['b'][sl]))
        return f
    TX_ = {'b': np.clip(noise(47, 40, 90, 4), -1, 1)}
    r = rng(58)
    for i, (xa, ya, xb, yb) in enumerate(sp):
        t = np.linspace(0, 1, 9)
        j = np.r_[0, np.cumsum(r.normal(0, 6, 7)) * .8, 0]
        sx, sy = xa + (xb - xa) * t ** 1.4 + j, ya + (yb - ya) * t
        gl = (sp[i][0] - sp[i - 1][0]) if i else 46
        gr = (sp[i + 1][0] - sp[i][0]) if i < len(sp) - 1 else 60
        gl, gr = min(gl, 96), min(gr, 104)
        wl, wr = gl * .34 * (.5 + t * .8) + r.normal(0, 4, 9), gr * .52 * (.45 + .7 * t) + r.normal(0, 6, 9)
        L.poly(np.r_[np.c_[sx, sy], np.c_[sx + wr, sy + 3][::-1]], tint((.075, .09, .15), .60), th=lambda X, Y: 1.25 + .25 * np.sin(Y / 30.))
        L.poly(np.r_[np.c_[sx, sy], np.c_[sx - wl, sy + 3][::-1]], tint((.33, .28, .28), .36), th=lambda X, Y: 1.85 + .25 * np.sin(Y / 30.))
        for q in range(3):           # snow caught on the shoulders
            k = r.integers(1, 8)
            x, y, w = sx[k], sy[k], r.uniform(10, 26)
            L.poly([(x - w * .6, y + r.uniform(2, 7)), (x, y - 3), (x + w, y + r.uniform(3, 9)), (x + w * .5, y + 6), (x, y + 3)], (.50, .50, .59), th=.15, a=.85)
    # the stack that carries the far end of the bridge
    st = [(414, 706), (420, 660), (412, 628), (424, 590), (418, 552), (424, 520), (436, 508), (470, 503), (500, 506), (514, 516),
          (508, 548), (516, 584), (504, 620), (512, 660), (526, 706)]
    L.poly(np.r_[smooth_path(st, 7, 2.6, 53)], rock_color(), th=1.5)
    # the reef under the pier
    L.poly(smooth_path([(544, 708), (550, 690), (560, 676), (574, 672), (586, 684), (592, 708)], 6, 1.6, 54), rock_color(), th=1.3)
    r = rng(57)
    for x in (632, 668, 716, 772, 838, 872, 902, 936, 992, 1044, 1118, 1168, 1204, 1262, 1330):
        w, h = r.uniform(12, 30), r.uniform(14, 44)
        y = foot(x) + 4
        L.poly(smooth_path([(x - w, y), (x - w * .7, y - h * .6), (x - w * .1, y - h), (x + w * .5, y - h * .8), (x + w, y)], 4, 1.6, int(x)),
               lambda X, Y, sl: mix(mix(C(.44, .33, .28), C(.75, .48, .30), math.exp(-((x - SX) / 200) ** 2)), C(.105, .115, .165), sst(x - w * .8, x + w * .1, X)), th=1.2)
        L.poly([(x - w * .66, y - h * .62), (x - w * .1, y - h - 2), (x + w * .5, y - h * .8 - 1), (x, y - h * .74)], (.56, .54, .62), th=.2)
    # the shelf of heaped shore ice along the foot
    r = rng(55)
    for x in np.r_[np.arange(404, 540, 9), np.arange(536, 604, 9), np.arange(590, 1362, 10)]:
        w, h = r.uniform(9, 24), r.uniform(5, 15)
        y = foot(x) + r.uniform(-1, 7)
        sun = math.exp(-((x - SX) / 170) ** 2)
        c = mix(C(.45, .47, .56), C(.98, .76, .50), sun) * r.uniform(.72, 1.12)
        L.poly([(x - w, y + 4), (x - w * .5, y - h * r.uniform(.4, 1)), (x + w * .2, y - h), (x + w, y - h * r.uniform(0, .5)), (x + w, y + 5)],
               c, th=r.uniform(-.4, .4))


# ---------------------------------------------------------------- masonry
SHADE, LITE = C(.135, .143, .198), C(.46, .325, .262)
TX = {}


def tex():
    if not TX:
        TX['a'] = noise(60, 40, 46, 4)
        TX['b'] = noise(61, 16, 5, 3)
        TX['s'] = noise(62, 9, 90, 3)
        TX['n'] = noise(63, 30, 12, 4)
        TX['r'] = noise(64, 7, 60, 4, .6)
    return TX


def haze(col, X, Y, a=.13):
    sun = np.exp(-(((X - SX) / 260) ** 2 + ((Y - SY) / 220) ** 2))
    return mix(col, mix(C(.40, .36, .41), C(.95, .66, .40), sun), a * .7 + .20 * sun)


def wall(lit=0., drop=0., fade=.13):
    """A flat wall: lit 0..1 is how far it is turned to the sun."""
    T = tex()

    def f(X, Y, sl):
        c = mix(SHADE, LITE, lit)
        c = np.broadcast_to(c, X.shape + (3,)) * (1 + .17 * T['a'][sl] + .13 * T['b'][sl] + .12 * T['s'][sl])[..., None]
        c = mix(c, C(.42, .41, .48), sst(.62, 1.1, T['n'][sl]) * .5)
        return haze(c, X, Y, fade)
    return f


def drum(xl, xr, fade=.13, glow=1.):
    """A round wall, warm along the edge that sees the sun, cool on the far side."""
    T = tex()

    def f(X, Y, sl):
        t = np.clip((X - xl) / (xr - xl), 0, 1)
        c = mix(mix(LITE, C(.31, .25, .25), sst(0, .30, t)), SHADE * .92, sst(.2, .62, t))
        c = mix(c, C(.93, .62, .37), np.exp(-(t / .11) ** 2) * .62 * glow)
        c = mix(c, C(.25, .26, .33), sst(.78, 1., t) * .7)
        c = c * (1 + .16 * T['a'][sl] + .12 * T['b'][sl] + .12 * T['s'][sl])[..., None]
        c = mix(c, C(.42, .41, .48), sst(.70, 1.2, T['n'][sl]) * .45)
        return haze(c, X, Y, fade)
    return f


def roofing(xl, xr, snow=.55, lit=1.):
    """Slate under old snow; xl and xr may be functions of y (the two edges of the roof)."""
    T = tex()

    def f(X, Y, sl):
        a = xl(Y) if callable(xl) else xl
        b = xr(Y) if callable(xr) else xr
        t = np.clip((X - a) / np.maximum(b - a, 1.), 0, 1)
        sl_ = mix(C(.20, .19, .235), C(.13, .14, .19), t) * (1 + .2 * T['b'][sl])[..., None]
        sn = mix(C(.93, .70, .52), C(.47, .49, .60), sst(.02, .42 * lit + .03, t))
        sn = mix(sn, C(.35, .38, .49), sst(.55, 1, t))
        c = mix(sl_, sn, sst(-.55, .45, T['r'][sl] + (snow - .5) * 2.2 + .2 * T['s'][sl]) * .92)
        return haze(c, X, Y, .08)
    return f


def crenels(L, x0, x1, y, col, w=8., g=5.5, h=8., slope=0., k=0, ruin=0.):
    r = rng(1000 + k)
    x = x0
    while x < x1 - 2:
        e = min(x + w, x1)
        hh = h * (r.uniform(0, .9) if r.random() < ruin else r.uniform(.9, 1.08))
        ya, yb = y + (x - x0) * slope, y + (e - x0) * slope
        L.poly([(x, ya + 2), (x, ya - hh), (e, yb - hh), (e, yb + 2)], col, th=1.57)
        if hh > 3:
            L.poly([(x - .6, ya - hh + 1.2), (x - .6, ya - hh - 1.7), (e + .6, yb - hh - 1.7), (e + .6, yb - hh + 1.2)], (.60, .53, .54), th=0.)
        x = e + g


def broken(x0, x1, y, amp, k, n=9, lean=0.):
    """A broken wall head, left to right."""
    r = rng(1100 + k)
    xs = np.linspace(x0, x1, n)
    ys = y + r.uniform(-1, 1, n) * amp + np.linspace(-.5, .5, n) * lean
    out = []
    for i in range(n):
        out.append((xs[i], ys[i]))
        if i < n - 1 and r.random() < .6:
            out.append((xs[i] + (xs[i + 1] - xs[i]) * .45, ys[i] + r.uniform(-2, 2)))
            out.append((xs[i] + (xs[i + 1] - xs[i]) * .5, ys[i + 1]))
    return out


def snowcap(L, pts, th=5., col=(.60, .56, .60)):
    P = np.asarray(pts, float)
    L.poly(np.r_[P + [0, 1.], (P - [0, th])[::-1]], col, th=0.)


def spire(L, xl, xr, y, ax, ay, k, snow=.55, bow=.12):
    """A steep roof, a little hollow in the flanks, over a shadowed eave."""
    s = np.linspace(0, 1, 9)
    cv = bow * np.sin(s * math.pi)
    lx = xl + (ax - xl) * (s + cv * .55)
    rx = xr + (ax - xr) * (s + cv * .55)
    yy = y + (ay - y) * s
    fl = lambda Y: np.interp(-Y, -yy, lx)
    fr = lambda Y: np.interp(-Y, -yy, rx)
    base = [(xr, y), (xr - (xr - xl) * .25, y + 3.5), ((xl + xr) / 2, y + 5), (xl + (xr - xl) * .25, y + 3.5)]
    L.poly(np.r_[np.c_[lx, yy], np.c_[rx, yy][::-1], base], roofing(fl, fr, snow),
           th=lambda X, Y: np.where(X < ax, math.atan2(y - ay, xl - ax) % math.pi, math.atan2(y - ay, xr - ax)))
    L.poly([(ax - 1.1, ay + 5), (ax - .7, ay - 13), (ax + .7, ay - 13), (ax + 1.1, ay + 5)], (.16, .15, .18), th=1.57)


def round_tower(L, xl, xr, top, base, k, head=True, roof=None, ruin=0., snow=.55, hd=None):
    w = xr - xl
    if ruin or hd:
        hd = hd or broken(xl, xr, top, ruin, k, 8)
        L.poly([(xl, base)] + hd + [(xr, base)], drum(xl, xr), th=1.57)
        snowcap(L, hd, 4.)
        return
    L.poly([(xl, base), (xl, top), (xr, top), (xr, base)], drum(xl, xr), th=1.57)
    if head:
        o = max(3., w * .08)
        hh = max(13., w * .36)
        L.poly([(xl + 1, top + hh + 5), (xl - o, top + hh - 3), (xr + o, top + hh - 3), (xr - 1, top + hh + 5)], (.12, .115, .145), th=0.)
        L.poly([(xl - o, top + hh - 2), (xl - o, top), (xr + o, top), (xr + o, top + hh - 2), ((xl + xr) / 2, top + hh + 1)], drum(xl - o, xr + o), th=1.57)
        if roof is None:
            crenels(L, xl - o, xr + o, top + 1, drum(xl - o, xr + o), w * .17, w * .105, w * .17, k=k)
        else:
            spire(L, xl - o - 4, xr + o + 4, top, (xl + xr) / 2 + roof[1], roof[0], k, snow)


def lancet(x, y, w, h):
    """A pointed window, its sill at y."""
    a = w / 2
    return [(x - a, y), (x - a, y - h * .62), (x - a * .62, y - h * .84), (x, y - h), (x + a * .62, y - h * .84), (x + a, y - h * .62), (x + a, y)]


# ---------------------------------------------------------------- the castle, stage by stage
TIMBER, PALE, INK = C(.43, .315, .245), C(.55, .43, .345), C(.115, .11, .145)

#        x    y    w   h    stage at which it is lit
WIN = [(934, 452, 9.5, 44, 0),                                                      # the one that never went out
       (846, 454, 9.5, 46, 2), (875, 453, 9.5, 46, 1), (905, 453, 9.5, 45, 2), (963, 451, 9.5, 44, 2),
       (795, 392, 9, 30, 2), (795, 446, 8, 22, 9),
       (946, 270, 9.5, 38, 2), (976, 270, 9.5, 38, 9), (946, 348, 8.5, 30, 9), (976, 206, 8, 24, 2), (899, 262, 6, 32, 9), (946, 206, 8, 24, 2),
       (762, 322, 7, 25, 2), (762, 378, 7, 21, 9), (762, 430, 7, 20, 2),
       (1120, 392, 8, 28, 2), (1124, 446, 7, 22, 9), (1046, 470, 7, 20, 2), (1043, 494, 6, 13, 9),
       (668, 456, 8, 20, 1), (1236, 480, 7, 18, 2), (466, 466, 7, 18, 2)]


def castle_study(v):
    """The rock and all that stands on it. Gives the cut study, the small strokes that finish it, and the lit windows."""
    L = Layer()
    D = []            # small strokes: (brush, points, color, alpha)
    whole = v >= 2
    # --- behind: the right-hand tower
    if whole:
        round_tower(L, 1090, 1156, 306, 512, 1, roof=(214, 0), snow=.6)
    elif v == 1:
        round_tower(L, 1090, 1156, 352, 512, 1, ruin=5)
    else:
        round_tower(L, 1090, 1156, 376, 512, 1, hd=[(1090, 374), (1094, 366), (1101, 368), (1105, 382), (1112, 388), (1115, 408), (1123, 419), (1131, 413), (1135, 396), (1142, 391), (1147, 396), (1156, 389)])
    # --- the keep: a square tower, its narrow side to the sun
    kl, km, kr = 884, 914, 1006
    if whole:
        L.poly([(kl, 500), (kl, 172), (km, 176), (km, 500)], wall(.95), th=1.57)
        L.poly([(km, 500), (km, 176), (kr, 173), (kr, 500)], wall(.10), th=1.57)
        for y, a in ((300, .5), (222, .6)):
            L.poly([(kl - 1, y - 2), (km, y + 1), (kr + 1, y - 2), (kr + 1, y + 3), (km, y + 6), (kl - 1, y + 3)], (.36, .31, .32), th=0., a=a)
        L.poly([(kl - 6, 182), (km, 188), (kr + 6, 183), (kr + 2, 193), (km, 199), (kl - 2, 192)], (.12, .115, .15), th=0.)
        L.poly([(kl - 6, 184), (kl - 6, 160), (km - 1, 163), (km - 1, 190)], wall(1.), th=1.57)
        L.poly([(km - 1, 190), (km - 1, 163), (kr + 6, 160), (kr + 6, 185)], wall(.16), th=1.57)
        # the great roof, two faces
        ax, ay = 944, 78
        edge = lambda Y: np.interp(Y, [ay, 163], [ax - 8, km - 1])
        L.poly([(kl - 9, 161), (km - 1, 165), (925, 126), (ax - 8, ay), (909, 122)],
               roofing(lambda Y: np.interp(Y, [ay, 161], [ax - 8, kl - 9]), edge, .72), th=lambda X, Y: 2.05 + 0 * X)
        L.poly([(km - 1, 165), (kr + 9, 161), (987, 124), (ax + 26, ay), (ax - 8, ay), (925, 126)],
               roofing(edge, lambda Y: np.interp(Y, [ay, 161], [ax + 26, kr + 9]), .56, .1), th=lambda X, Y: 1.15 + .3 * (X > 960))
        L.poly([(ax - 1.4, ay + 8), (ax - .8, ay - 20), (ax + .8, ay - 20), (ax + 1.4, ay + 8)], (.15, .14, .17), th=1.57)
        L.poly([(ax - 10, ay + 2), (ax - 10, ay - 3), (ax + 28, ay - 3), (ax + 28, ay + 2)], (.74, .62, .56), th=0.)
        L.poly([(990, 128), (990, 92), (1001, 92), (1001, 150)], wall(.12), th=1.57)
        L.poly([(988, 93), (988, 88), (1003, 88), (1003, 93)], (.52, .46, .48), th=0.)
        for q, (x0, x1) in enumerate(((873, 894),)):
            L.poly([(x0, 160), (x0, 204), ((x0 + x1) / 2, 219), (x1, 204), (x1, 160)], drum(x0, x1), th=1.57)
            spire(L, x0 - 3, x1 + 3, 160, (x0 + x1) / 2, 106, 30 + q, .6)
    else:
        if v == 0:
            hl = [(kl, 252), (kl + 7, 243), (kl + 13, 247), (kl + 18, 262), (km, 266)]
            hr = [(km, 266), (922, 282), (931, 280), (934, 304), (944, 309), (950, 327), (963, 329), (968, 316), (977, 313), (981, 290),
                  (989, 286), (992, 272), (999, 268), (kr, 276)]
        else:
            hl = [(kl, 250), (kl + 9, 247), (kl + 18, 253), (km, 254)]
            hr = [(km, 254), (926, 258), (938, 256), (950, 262), (964, 259), (978, 263), (990, 257), (kr, 260)]
        back = [(km + 6, 330), (km + 6, 262 if v == 0 else 256), (948, 252 if v else 270), (kr - 5, 262 if v == 0 else 256), (kr - 5, 330)]
        L.poly(back, (.115, .11, .15), th=1.57)
        L.poly([(kl, 500)] + hl + [(km, 500)], wall(.95), th=1.57)
        L.poly([(km, 500)] + hr + [(kr, 500)], wall(.10), th=1.57)
        L.poly([(kl - 1, 298), (km, 301), (kr + 1, 298), (kr + 1, 303), (km, 306), (kl - 1, 303)], (.36, .31, .32), th=0., a=.45)
        snowcap(L, hl, 4., (.90, .70, .54))
        snowcap(L, hr, 5.)
        if v == 0:       # a breach, and the dark inside it
            L.poly([(958, 372), (962, 356), (972, 350), (984, 357), (988, 374), (983, 396), (985, 412), (970, 420), (960, 408), (963, 392)],
                   (.085, .085, .125), th=1.57)
            D += [('hair', [(938, 312), (934, 345), (941, 372), (936, 398)], INK, .8), ('hair', [(1000, 280), (995, 318), (1000, 350)], INK, .6)]
    # --- the slender tower
    if whole:
        round_tower(L, 741, 783, 262, 512, 2, roof=(146, 0), snow=.6)
    elif v == 1:
        round_tower(L, 741, 783, 270, 512, 2, ruin=2)
        L.poly([(733, 270), (791, 270), (766, 226), (758, 226)], lambda X, Y, sl: mix(PALE, TIMBER * .62, sst(738, 786, X)) *
               (.86 + .28 * (np.sin(X * 1.1 + (Y - 226) * .1) > 0))[..., None], th=1.45)
        snowcap(L, [(748, 249), (757, 229), (767, 229), (770, 240)], 4., (.80, .67, .58))
    else:
        round_tower(L, 741, 783, 282, 512, 2, hd=[(741, 352), (745, 340), (750, 343), (754, 326), (761, 322), (764, 305), (769, 301), (772, 288), (778, 285), (783, 296)])
    # --- house between keep and tower
    L.poly([(1004, 500), (1004, 432), (1094, 430), (1094, 500)], wall(.14), th=1.57)
    if v == 0:
        L.poly([(1000, 436), (1012, 402), (1030, 401), (1036, 416), (1047, 420), (1052, 436)], roofing(1000, 1052, .6, .2), th=1.2)
        L.poly([(1052, 437), (1056, 429), (1070, 432), (1080, 426), (1098, 434)], (.13, .125, .165), th=0.)
        for x in (1046, 1058, 1070, 1082):
            D.append(('hair', [(x, 434), (x + 8, 404 + (x % 5) * 2)], C(.15, .13, .15), .85))
    else:
        L.poly([(998, 436), (1012, 399), (1086, 397), (1100, 434)], roofing(1000, 1102, .62 if whole else .5, .2), th=1.2)
        if v == 1:
            L.poly([(1040, 435), (1046, 399), (1078, 398), (1088, 434)], lambda X, Y, sl: mix(TIMBER, PALE, .25 + .5 * (np.sin(X * .95) > 0)), th=1.45)
    # --- the great hall
    L.poly([(772, 505), (772, 402), (796, 318), (821, 410), (821, 505)], wall(.86), th=1.57)
    L.poly([(821, 505), (821, 410), (990, 405), (990, 505)], wall(.14), th=1.57)
    L.poly([(821, 410), (990, 405), (990, 413), (821, 419)], (.105, .10, .135), th=0., a=.85)
    hr_ = lambda s: .70 if whole else .62
    fl = lambda Y: np.interp(Y, [318, 412], [796, 817])
    fr = lambda Y: np.interp(Y, [316, 408], [972, 995])
    L.poly([(817, 414), (796, 317), (972, 315), (995, 408)], roofing(fl, fr, hr_(0), .35), th=1.33)
    L.poly([(768, 408), (794, 314), (798, 314), (822, 415), (816, 415), (796, 328), (775, 408)], (.88, .69, .54), th=1.4)
    if v == 0:
        hole = [(836, 398), (831, 372), (840, 360), (836, 338), (846, 316), (858, 322), (884, 316), (900, 324), (915, 317), (934, 316), (938, 338), (929, 352), (939, 374),
                (933, 392), (915, 396), (904, 388), (889, 400), (868, 392), (853, 404)]
        L.poly(hole, lambda X, Y, sl: mix(C(.075, .078, .125), C(.17, .15, .19), sst(395, 318, Y)), th=1.4)
        # snow that has come in and lies on the floor and the beams
        L.poly([(840, 396), (846, 385), (862, 379), (880, 383), (898, 376), (917, 382), (930, 390), (915, 395), (904, 387), (889, 399), (868, 391), (853, 403)],
               (.52, .55, .66), th=0.)
        L.poly([(846, 316), (858, 322), (884, 316), (900, 324), (915, 317), (934, 316), (938, 334), (915, 330), (884, 332), (856, 334), (842, 332)], cut=True, col=None)
        for i, x in enumerate((848, 862, 877, 892, 907, 922)):
            top = (312, 330, 306, 345, 316, 309)[i]
            D.append(('fine' if i % 2 else 'hair', [(x + 14, 400), (x + 14 - (400 - top) * .24, top)], C(.17, .14, .15), .95))
            D.append(('hair', [(x + 12.3, 392), (x + 12.3 - (392 - top) * .24, top)], C(.60, .54, .54), .55))
        D.append(('hair', [(842, 352), (880, 349), (931, 353)], C(.16, .13, .14), .9))
        D.append(('hair', [(842, 350), (880, 347), (905, 349)], C(.62, .60, .66), .6))
    if v == 1:
        pl = [(833, 404), (828, 374), (822, 346), (828, 316), (944, 315), (950, 342), (956, 372), (960, 402)]

        def boards(X, Y, sl):
            u = X - (Y - 316) * .24
            r = rng(77).uniform(.66, 1.22, 40)[np.clip((u - 780) / 7.6, 0, 39).astype(int)]
            c = mix(TIMBER, PALE, .72) * 1.10 * r.astype(F)[..., None]
            c = c * (1 - .5 * (np.mod(u - 780, 7.6) < 1.2))[..., None]
            return mix(c, C(.60, .57, .61), sst(.34, .58, TX['r'][sl] + .06) * .7)
        L.poly(pl, boards, th=1.33)
        for y in (340, 374):
            D.append(('fine', [(826 + (y - 316) * .2, y), (948 + (y - 316) * .2, y - 1)], C(.24, .18, .15), .9))
            D.append(('hair', [(826 + (y - 316) * .2, y - 2.4), (948 + (y - 316) * .2, y - 3.4)], C(.72, .60, .50), .7))
        snowcap(L, [(826, 319), (870, 317), (905, 318), (946, 317)], 3.4, (.70, .62, .60))
    else:
        L.poly([(795, 319), (795, 314), (972 if whole else 838, 312), (972 if whole else 838, 317)], (.78, .66, .60), th=0.)
        if v == 0:
            L.poly([(940, 318), (941, 312), (972, 312), (972, 317)], (.70, .62, .60), th=0.)
    if whole:            # small dormers and a ridge crest
        for x in (858, 905, 952):
            L.poly([(x - 7, 384), (x - 7, 368), (x, 355), (x + 8, 368), (x + 8, 384)], wall(.12), th=1.57)
            L.poly([(x - 10, 370), (x, 351), (x + 11, 370), (x + 7, 371), (x, 358), (x - 6, 371)], (.66, .58, .58), th=.9)
    for x in (832, 860, 890, 919, 948, 977):      # buttresses
        L.poly([(x - 3, 505), (x - 3, 424), (x, 418), (x + 3.4, 424), (x + 3.4, 505)], wall(.55), th=1.57)
        L.poly([(x + .8, 505), (x + .8, 424), (x + 3.6, 424), (x + 3.6, 505)], (.12, .115, .15), th=1.57)
    # chimney
    ct = 282 if v else 300
    L.poly([(965, 345), (965, ct), (970, ct), (970, 345)], wall(.9), th=1.57)
    L.poly([(970, 345), (970, ct), (981, ct), (981, 345)], wall(.05), th=1.57)
    L.poly([(963, ct + 1), (963, ct - 5), (983, ct - 5), (983, ct + 1)], (.52, .46, .48), th=0.)
    # --- the outer wall, drawn along the edge of the rock
    def run(x0, x1, y0, y1, ruin, k):
        s = (y1 - y0) / (x1 - x0)
        xs = np.linspace(x0, x1, 12)
        foot = np.interp(xs, [p[0] for p in CLIFF_TOP], [p[1] for p in CLIFF_TOP]) + 13 + 5 * np.sin(xs * .19)
        L.poly([(x0, y0), (x1, y1)] + list(zip(xs[::-1], foot[::-1])), wall(.15), th=1.57)
        L.poly([(x0, y0 + 6), (x1, y1 + 6), (x1, y1 + 9), (x0, y0 + 9)], (.115, .11, .145), th=0., a=.7)
        crenels(L, x0, x1, y0 + .5, wall(.30), 8, 5.5, 7.5, s, 40 + k, ruin)
    rn = (.62, .30, 0, 0)[v]
    run(690, 1032, 474, 466, rn, 0)
    run(1064, 1214, 472, 484, rn, 1)
    run(1256, 1330, 498, 556, rn, 2)
    if v == 0:           # the wall is down in one place
        L.poly([(1140, 470), (1146, 484), (1154, 487), (1159, 501), (1170, 504), (1178, 497), (1182, 484), (1190, 481), (1196, 470)], None, cut=True)
        snowcap(L, [(1144, 486), (1153, 489), (1159, 503), (1170, 506), (1179, 498), (1184, 485)], 4.)
        for q, (x, y) in enumerate(((1150, 512), (1164, 516), (1177, 512), (1188, 519), (1171, 524))):
            L.poly([(x - 6, y + 3), (x - 4, y - 4), (x + 3, y - 5), (x + 7, y + 3)], (.30, .28, .32) if q % 2 else (.55, .54, .61), th=.2)
    if whole:
        round_tower(L, 1028, 1066, 436, 526, 5)
        round_tower(L, 1212, 1258, 444, 544, 6)
    else:
        round_tower(L, 1028, 1066, 446, 526, 5, ruin=5, hd=None if v else [(1028, 458), (1033, 450), (1041, 451), (1046, 463), (1054, 470), (1058, 484), (1066, 487)])
        round_tower(L, 1212, 1258, 458, 544, 6, ruin=7, hd=None if v else [(1212, 498), (1220, 494), (1225, 480), (1233, 476), (1238, 463), (1248, 459), (1252, 468), (1258, 470)])
    # --- the gatehouse at the bridge
    gt = 420 if v else 454
    L.poly([(642, 518), (642, gt), (654, gt + 3), (654, 520)], wall(1.), th=1.57)
    L.poly([(654, 520), (654, gt + 3), (694, gt), (694, 518)], wall(.16), th=1.57)
    if whole:
        L.poly([(638, 430), (638, 414), (654, 418), (654, 435)], wall(1.), th=1.57)
        L.poly([(654, 435), (654, 418), (698, 414), (698, 431)], wall(.2), th=1.57)
        L.poly([(634, 415), (654, 420), (664, 372)], roofing(634, 664, .75), th=2.0)
        L.poly([(654, 420), (702, 415), (677, 371), (664, 372)], roofing(652, 703, .55, .15), th=1.1)
    else:
        hd = broken(642, 694, gt, 3, 9, 9, -4) if v else [(642, 441), (647, 431), (655, 429), (661, 434), (665, 446), (674, 449), (680, 457), (688, 456), (694, 464)]
        L.poly([(642, gt + 14)] + hd + [(694, gt + 14)], wall(.4), th=1.57)
        snowcap(L, hd, 4.)
        if v == 1:
            L.poly([(638, 422), (698, 420), (690, 404), (646, 405)], lambda X, Y, sl: mix(TIMBER, PALE, .5 * (np.sin(X * .9) > 0)), th=1.5)
    # --- the bridge
    deck, th_ = 503, 11
    A1 = [(520, 640), (520, 552), (524, 533), (533, 521), (542, 517), (551, 521), (560, 533), (564, 552), (564, 640)]
    A2 = [(582, 640), (582, 552), (586, 533), (596, 521), (606, 517), (616, 521), (626, 533), (631, 552), (631, 640)]
    if v >= 2:
        L.poly([(506, deck), (644, deck - 1), (644, 560), (506, 560)], wall(.22, fade=.2), th=0., holes=[A1, A2])
    else:
        L.poly([(506, deck), (586, deck), (592, deck + 7), (598, deck + 6), (597, 519), (590, 527), (586, 533), (582, 552), (582, 560), (506, 560)], wall(.22, fade=.2), th=0., holes=[A1])
        L.poly([(624, deck + 4), (644, deck - 1), (644, 556), (631, 552), (626, 533), (621, 524)], wall(.22, fade=.2), th=0.)
        if v == 1:
            L.poly([(584, deck - 2), (632, deck - 2), (632, deck + 3), (584, deck + 3)], TIMBER, th=0.)
            for a, b in (((598, 505), (584, 548)), ((612, 505), (631, 546)), ((598, 505), (631, 538)), ((612, 505), (584, 538))):
                D.append(('hair', [a, b], C(.27, .19, .15), .95))
            for x in (588, 603, 618, 632):
                D.append(('hair', [(x, 502), (x, 491)], C(.27, .19, .15), .9))
            D.append(('hair', [(586, 492), (634, 491)], C(.27, .19, .15), .8))
    L.poly([(564, 540), (582, 540), (584, 680), (561, 680)], drum(561, 584, .2), th=1.57)
    if v >= 2:
        crenels(L, 508, 642, deck, wall(.3, fade=.2), 6, 5, 4.6, 0, 70, 0)
    else:
        crenels(L, 508, 586, deck, wall(.3, fade=.2), 6, 5, 4.6, 0, 70, (.7, .4)[v])
    # --- the watch tower on the stack
    if whole:
        round_tower(L, 447, 486, 430, 516, 8)
    else:
        round_tower(L, 447, 486, 446, 516, 8, ruin=6, hd=None if v else [(447, 456), (452, 449), (459, 450), (463, 461), (470, 466), (474, 480), (481, 484), (486, 492)])
    # --- windows, all dark here; the lit ones are put in at the end
    lit = []
    for x, y, w, h, stage in WIN:
        if L.m[int(y - h - 3), int(x)] > .9 and L.m[int(y), int(x)] > .9 and (whole or y - h > 296 or not 884 < x < 1006):
            L.poly(lancet(x, y + 2, w + 4, h + 5), (.40, .33, .31), th=1.57, a=.7)
            L.poly(lancet(x, y, w, h), (.095, .09, .135), th=1.57)
            if stage <= v:
                lit.append((x, y, w, h))
    # --- timber scaffold and hoist
    if v == 1:
        P = C(.20, .16, .15)
        for q in ([(931, 264), (956, 268), (983, 263), (982, 292), (984, 325), (970, 331), (957, 326), (943, 332), (931, 327), (933, 296)],
                  [(1109, 346), (1132, 349), (1131, 376), (1133, 407), (1120, 411), (1108, 408)]):
            x0, x1, y1 = q[0][0], max(z[0] for z in q), max(z[1] for z in q)
            L.poly(q, lambda X, Y, sl: mix(C(.66, .53, .42), C(.37, .335, .36), sst(x0, x1 + 8, X + 5 * np.sin(Y / 9.))) * (1 + .20 * np.sin((X - x0) * .62 + np.sin(Y / 17.) * 1.4) * sst(y1 - 70, y1, Y) + .10 * TX['a'][sl])[..., None], th=1.5)
        for x in (906, 930, 956, 983, 1013):
            D.append(('fine', [(x, 405 if x < 1000 else 430), (x + .5, 216 + (x % 3) * 4)], P, .95))
            D.append(('hair', [(x - 1.6, 400), (x - 1.2, 222 + (x % 3) * 4)], C(.62, .47, .34), .5))
        for y in (232, 262, 296, 330, 366):
            D.append(('fine', [(899 - y % 5, y + 1), (960, y - 1), (1021 + y % 4, y + (y % 7) - 3)], C(.25, .19, .165), .95))
            D.append(('hair', [(900, y - 2), (960, y - 4), (1018, y - 3.6)], C(.72, .58, .46), .72))
        for a, b in (((906, 296), (930, 262)), ((956, 330), (983, 296)), ((983, 262), (1013, 232)), ((930, 366), (956, 330)), ((983, 366), (1013, 330))):
            D.append(('hair', [a, b], P, .85))
        # the crane: one long spar, stayed back to the scaffold, with a balk of timber on its rope
        D += [('fine', [(938, 262), (1034, 172)], P, .95), ('hair', [(938, 259), (1032, 170)], C(.62, .50, .40), .6), ('hair', [(1030, 176), (975, 214), (907, 230)], P, .6),
              ('hair', [(1033, 174), (1033, 205)], C(.24, .19, .17), .8), ('hair', [(1033, 204), (1020, 214)], P, .8), ('hair', [(1033, 204), (1046, 211)], P, .8),
              ('small', [(1014, 216), (1052, 211)], C(.33, .25, .20), .95), ('hair', [(1013, 213), (1052, 208)], C(.66, .53, .42), .8)]
        for x in (1086, 1108, 1132, 1160):
            D.append(('fine', [(x, 470), (x, 330 + (x % 4) * 3)], P, .92))
        for y in (346, 378, 412):
            D.append(('fine', [(1081, y + 1), (1166, y - 2 + y % 3)], C(.25, .19, .165), .95))
            D.append(('hair', [(1082, y - 1.6), (1164, y - 4.4)], C(.70, .56, .45), .65))
        D += [('hair', [(1086, 412), (1108, 378)], P, .8), ('hair', [(1132, 378), (1160, 346)], P, .8)]
    # --- cloths on the walls
    if whole:
        flag = [(944, 58, 30, 7), (1123, 203, 21, 5), (762, 135, 22, 5), (466, 404, 16, 4), (1235, 416, 16, 4)]
        for i, (x, y, l, w) in enumerate(flag):
            pts = [(x + 1, y + 2), (x + l * .4, y + 1 + (i % 2) * 2), (x + l * .8, y + 5)]
            D.append(('hair', [(x, y - 1), (x, y + 32)], C(.12, .11, .14), .9))
            D.append(('fine', pts, C(.175, .075, .09), .9))
        for x, y, h in ((727, 480, 30), (817, 478, 30), (1008, 474, 28), (1100, 482, 26), (1180, 488, 24)):
            D.append(('dab', [(x, y + 2), (x + .6, y + h * .9)], C(.18, .075, .09), .84))
            D.append(('hair', [(x - 1.6, y + 3), (x - 1.4, y + h * .6)], C(.31, .15, .14), .4))
    return L, D, lit


# ---------------------------------------------------------------- the near shore
CREST = [(-10, 752), (60, 744), (130, 750), (230, 782), (330, 830), (430, 872), (540, 903), (690, 930), (860, 946), (1010, 936),
         (1130, 908), (1220, 882), (1300, 866), (1370, 856)]


def shore_study():
    L = Layer()
    top = smooth_path(CREST, 12, 2.2, 80)
    cy = np.interp(XX[0], top[:, 0], top[:, 1]).astype(F)
    a, b, st = noise(81, 150, 40, 5), noise(82, 40, 14, 4), noise(83, 90, 60, 4)
    lane = np.exp(-(((XX - 520) / 230) ** 2))

    def f(X, Y, sl):
        dp = Y - cy[None, sl[1]]
        c = mix(C(.155, .135, .145), C(.215, .180, .165), sst(-.5, .5, st[sl]))
        c = c * (1 + .22 * b[sl])[..., None]
        sn = sst(.02, .27, a[sl] + .42 * b[sl] + .34 * np.exp(-dp / 22) - .06 - .25 * sst(60, 200, dp))
        s = mix(C(.36, .39, .50), C(.86, .66, .48), np.exp(-dp / 13) * (.28 + .72 * lane[sl]))
        s = s * (1 - .30 * sst(20, 200, dp))[..., None]
        return mix(c, s, sn * .9)
    L.poly(np.r_[top, [(1370, 1010), (-10, 1010)]], f, th=lambda X, Y: .10 + .16 * np.sin(X / 90.) + np.where(X < 560, .28, np.where(X > 960, -.18, 0)))
    r = rng(84)
    for x, y, w, h in ((1292, 872, 40, 34), (1338, 868, 34, 52), (1252, 890, 24, 16), (30, 760, 40, 26), (212, 790, 26, 17), (372, 860, 20, 12), (1105, 922, 17, 10)):
        pts = [(x - w, y + 8), (x - w * .82, y - h * .45), (x - w * .3, y - h), (x + w * .34, y - h * .92), (x + w * .9, y - h * .3), (x + w, y + 10)]
        L.poly(smooth_path(pts, 5, 1.4, int(x)), lambda X, Y, sl: mix(C(.34, .27, .24), C(.125, .115, .15), sst(x - w, x + w * .3, X)) * (1 + .3 * b[sl])[..., None], th=1.2)
        L.poly([(x - w * .78, y - h * .45), (x - w * .3, y - h - 3), (x + w * .34, y - h * .92 - 3), (x + w * .86, y - h * .34), (x + w * .3, y - h * .72), (x - w * .3, y - h * .74)],
               (.60, .55, .58), th=.1)
    r = rng(86)
    for i in range(34):
        x = r.choice([r.uniform(-5, 700), r.uniform(1000, 1365)])
        y = np.interp(x, top[:, 0], top[:, 1]) + 16 + r.random() ** 1.3 * 190
        if y > 1004:
            continue
        w = r.uniform(4, 9) * (1 + (y - 760) / 160.)
        h = w * r.uniform(.5, 1.0)
        L.poly(smooth_path([(x - w, y + 2), (x - w * .8, y - h * .5), (x - w * .2, y - h), (x + w * .5, y - h * .8), (x + w, y + 3), (x, y + 5)], 4, .8, 870 + i),
               lambda X, Y, sl: mix(C(.30, .235, .215), C(.10, .10, .14), sst(x - w * .6, x + w * .3, X)), th=.4)
        L.poly([(x - w * .8, y - h * .5), (x - w * .2, y - h - 2.5), (x + w * .5, y - h * .85 - 1.5), (x + w * .75, y - h * .4), (x + w * .1, y - h * .62)], (.62, .56, .57), th=.1)
        L.poly([(x + w * .7, y + 1), (x + w * 1.9, y + 5), (x + w * .5, y + 6), (x - w * .4, y + 5)], (.20, .22, .32), th=.2, a=.7)
    # stones that have lain here longer than the house has stood
    for k, (x, y, w, h) in enumerate(((1172, 916, 46, 34), (1226, 906, 30, 20), (1122, 926, 22, 13))):
        q = smooth_path([(x - w, y + 4), (x - w * .92, y - h * .42), (x - w * .55, y - h * .86), (x - w * .05, y - h), (x + w * .45, y - h * .78), (x + w * .9, y - h * .30), (x + w * 1.02, y + 5)], 6, 1.3, 85 + k)
        L.poly(q, lambda X, Y, sl: mix(C(.47, .355, .29), C(.13, .12, .16), sst(x - w * .9, x + w * .25, X + (Y - y) * .5)) * (1 + .3 * b[sl] + .12 * st[sl])[..., None], th=1.1)
        L.poly([(x - w * .80, y - h * .60), (x - w * .55, y - h * .90 - 3), (x - w * .05, y - h - 4), (x + w * .45, y - h * .80 - 3), (x + w * .86, y - h * .34 - 1), (x + w * .40, y - h * .62), (x, y - h * .80), (x - w * .45, y - h * .70)],
               (.62, .56, .57), th=.1)
        L.poly([(x - w * 1.25, y + 9), (x - w * .6, y - 1), (x + w * .3, y + 3), (x + w * .9, y - 2), (x + w * 1.4, y + 8)], (.50, .48, .56), th=0.)
    return L


def tree_limbs():
    """A dead pine, bent by one wind for all its years. Drawn once by hand, twigs by rule."""
    out = []
    trunk = smooth_path([(101, 818), (103, 790), (108, 730), (100, 660), (112, 585), (138, 510), (150, 440), (178, 372), (222, 318), (270, 288)], 10, .8, 90)
    out.append((trunk, 21, 3.2))
    limbs = [([(103, 676), (60, 640), (22, 622), (-14, 616)], 9, 2), ([(112, 590), (164, 566), (212, 566), (262, 548), (306, 552)], 8.5, 1.4),
             ([(134, 520), (96, 486), (72, 440), (66, 396)], 6.5, 1.2), ([(148, 452), (206, 436), (262, 444), (324, 424)], 6.5, 1.0),
             ([(172, 384), (160, 334), (176, 286)], 4.6, 1), ([(214, 324), (270, 330), (330, 312)], 4.2, .9), ([(101, 640), (150, 626), (186, 634)], 4.5, 1)]
    r = rng(91)
    for q, (p, a, b) in enumerate(limbs):
        P = smooth_path(p, 9, 1.0, 92 + q)
        out.append((P, a, b))
        n = len(P)
        for _ in range(5 + n // 7):
            i = int(r.uniform(.25, .98) * (n - 2))
            d = P[i + 1] - P[i]
            th = math.atan2(d[1], d[0]) + r.choice([-1, 1]) * r.uniform(.4, 1.1)
            ln = r.uniform(22, 62)
            bend = -th * .5 + r.uniform(-.3, .3)      # everything leans the way the wind goes
            t = np.linspace(0, 1, 7)
            ang = th + bend * t
            tw = P[i] + np.c_[np.cumsum(np.cos(ang)), np.cumsum(np.sin(ang))] * ln / 7
            wd = max(1.1, (a + (b - a) * i / n) * .42)
            out.append((tw, wd * 1.15, .9))
            for _ in range(r.integers(1, 4)):
                j = r.integers(2, 6)
                t2 = th + bend * t[j] + r.uniform(-.8, .8)
                l2 = r.uniform(9, 26)
                out.append((np.array([tw[j], tw[j] + l2 * .5 * np.array([math.cos(t2), math.sin(t2)]), tw[j] + l2 * np.array([math.cos(t2 * .6), math.sin(t2 * .6)])]), .95, .6))
    return out


def limb_mask(limbs, ss=3):
    im = Image.new('L', (420 * ss, 820 * ss), 0)
    d = ImageDraw.Draw(im)
    for P, a, b in limbs:
        n = len(P)
        w = np.linspace(a, b, n)
        t = np.gradient(P, axis=0)
        nn = np.c_[-t[:, 1], t[:, 0]] / (np.hypot(t[:, 0], t[:, 1])[:, None] + 1e-6)
        A, B = (P + nn * w[:, None] / 2 + [30, 0]) * ss, (P - nn * w[:, None] / 2 + [30, 0]) * ss
        for i in range(n - 1):
            d.polygon([tuple(A[i]), tuple(A[i + 1]), tuple(B[i + 1]), tuple(B[i])], fill=255)
    m = np.asarray(im.resize((420, 820), Image.BOX), F) / 255
    out = np.zeros((H, W), F)
    out[:820, :390] = m[:, 30:]
    return out


# ---------------------------------------------------------------- three hundred years
def cracks(L, hgt):
    """Fine broken nets of cracks, closest in the pale thick paint."""
    out = np.zeros((H, W), F)
    for k, (n, wd, dens) in enumerate(((7000, .40, .56), (24000, .34, .42))):
        r = rng(100 + k)
        g = math.sqrt(W * H * 1.12 / n)
        gx, gy = np.meshgrid(np.arange(-1, W / g + 2), np.arange(-1, H * 1.12 / g + 2))
        P = (np.c_[gx.ravel(), gy.ravel()] + r.uniform(.12, .88, (gx.size, 2))) * g
        dx, dy = noise(110 + k, 46, 46, 3) * 9, noise(112 + k, 46, 46, 3) * 9
        dd, _ = cKDTree(P).query(np.c_[(XX + dx).ravel(), ((YY + dy) * 1.12).ravel()], k=2)
        e = (dd[:, 1] - dd[:, 0]).reshape(H, W).astype(F)
        ln = np.clip(1.15 - e / (wd * 2), 0, 1)
        out = np.maximum(out, ln * dens * sst(-.25 + .3 * k, .45 + .3 * k, noise(114 + k, 170, 170, 3) + 1.1 * (blur(L, 6) - .30) + .5 * (blur(hgt, 4) - .35)))
    return out


def age(cv, L1, h1):
    c, h = cv.c, cv.h[..., 0]
    # the light rakes over the ridges of the paint
    hs = ndi.gaussian_filter(h, .7)
    rel = (np.roll(hs, 1, 1) - np.roll(hs, -1, 1)) * .5 + (np.roll(hs, 1, 0) - np.roll(hs, -1, 0)) * .8
    L0 = lum(c)
    c = c * (1 - np.clip(rel, -.3, .3) * (.20 + .27 * np.clip(L0, 0, 1)))[..., None]
    weave = (np.sin(XX * 1.9 + noise(120, 60, 60, 2) * 2) * np.sin(YY * 1.9 + noise(121, 60, 60, 2) * 2)).astype(F)
    c = c * (1 + .018 * weave * (1 - np.clip(h, 0, 1)))[..., None]
    # faded, and the darks sunk a little into brown
    g = lum(c)[..., None]
    c = g + (c - g) * .90
    c = np.clip(c, 0, 1.2) ** 1.10 * 1.10
    # varnish: honey-brown, thicker toward the corners, never quite even
    rr = np.sqrt(((XX - 700) / 860) ** 2 + ((YY - 480) / 640) ** 2)
    th = np.clip(.26 + .66 * sst(.55, 1.35, rr) + .13 * noise(122, 360, 300, 4) + .05 * noise(123, 30, 90, 3), 0, 1.3)
    c = c * np.exp(-th[..., None] * C(.15, .28, .58))
    c = mix(c, lum(c)[..., None] * C(1.10, .97, .72), np.float32(.10))
    c = c + C(.030, .022, .012) * (.5 + th[..., None])          # a skin of light on old varnish: no true black
    # grime along the lower edge, where the dust lay
    gr = sst(955, 1005, YY + 14 * noise(124, 80, 30, 3)) * .30 + sst(14, -6, np.minimum(np.minimum(XX, W - XX), YY)) * .25
    c = c * (1 - gr[..., None] * C(.75, .85, .95))
    ck = cracks(L1, h1)
    c = c * (1 - .46 * ck[..., None]) + C(.05, .035, .02) * ck[..., None] * .4
    lip = np.clip(np.roll(np.roll(ck, 1, 0), 1, 1) - ck, 0, 1)
    c = c * (1 + .09 * lip[..., None])
    return c


# ---------------------------------------------------------------- the picture
_shared = {}


def ground():
    """Everything that does not change: sky, ice, near shore. Painted once, the same strokes every time."""
    if _shared:
        return _shared
    sky, ts, cl, coast = sky_study()
    ice, ti, lane, water = ice_study()
    _shared.update(cl=cl, sky=sky, ts=ts, ice=ice, ti=ti, lane=lane, water=water)
    cv = Canvas()
    cv.c[:] = C(.30, .21, .15) * (1 + .10 * noise(130, 90, 60, 4))[..., None]
    up, dn = np.zeros((H, W), F), np.zeros((H, W), F)
    up[:HZ + 1], dn[HZ:] = 1, 1
    dts = np.clip(blur(np.abs(lum(sky) - blur(lum(sky), 9)), 5) * 14, 0, 1)
    dti = np.clip(blur(np.abs(lum(ice) - blur(lum(ice), 6)), 3) * 11, 0, 1)
    cover(cv, 'wash', sky, ts, 1500, 1, .80, 10, .06, .035, .12, region=up, impasto=.5, bristle=.10)
    cover(cv, 'broad', sky, ts, 5200, 2, .74, 6, .055, .045, .13, region=up, impasto=.6, bristle=.12)
    cover(cv, 'mid', sky, ts, 13000, 3, .72, 3, .05, .04, .15, region=up, prob=.35 + .65 * dts, impasto=.8, bristle=.15)
    cover(cv, 'small', sky, ts, 20000, 4, .66, 1.6, .05, .03, .16, region=up, prob=.12 + .75 * dts)
    cm = rough(coast.m, 14, .8) * sst(HZ + 1, HZ - 9, YY) * .92
    ct = np.where(np.roll(coast.m, 0) > .5, .75 + .5 * np.sin(XX / 21.), 0).astype(F)
    cover(cv, 'small', sky, ct, 30000, 12, .7, 1.2, .06, .03, .5, region=coast.m, mask=cm)
    cover(cv, 'fine', sky, ct, 70000, 13, .72, .4, .07, .03, .4, region=coast.m, mask=cm)
    cover(cv, 'broad', ice, ti, 3600, 5, .8, 5, .06, .04, .12, region=dn, mask=dn)
    cover(cv, 'mid', ice, ti, 13000, 6, .76, 2.6, .06, .035, .12, region=dn, mask=dn, prob=.4 + .6 * dti)
    cover(cv, 'small', ice, ti, 34000, 7, .74, 1.3, .06, .03, .14, region=dn, mask=dn, prob=.18 + .8 * dti)
    cover(cv, 'fine', ice, ti, 60000, 8, .72, .7, .06, .03, .2, region=dn, mask=dn, prob=.06 + .9 * dti)
    ns = 0
    for pa, pb, w, n, u in ice_seams():
        if u[0] > .66 + .5 * n:
            continue
        ns += 1
        m = (pa + pb) / 2
        la = float(lane[int(np.clip(m[1], 0, H - 1)), int(np.clip(m[0], 0, W - 1))])
        k = int(max(3, np.hypot(*(pb - pa)) / 9))
        t = np.linspace(0, 1, k)[:, None]
        rr = rng(20000 + ns)
        P = pa + (pb - pa) * t + rr.normal(0, 1, (k, 2)) * [2.2, 1.1] * (.4 + w) * np.sin(t * math.pi)
        dk = mix(C(.13, .165, .25), C(.44, .28, .22), la)
        lt = mix(C(.52, .54, .64), C(1.0, .88, .64), la)
        wide = u[1] < .30 + .25 * n
        line(cv, 'fine' if wide else 'hair', P, dk, 21000 + ns * 3, .72 if wide else .62, .3, .34, .07, .3, dn)
        if u[2] < .75:
            e0 = int(u[2] * k * .5)
            line(cv, 'hair', (P + [0, 2.6 + 1.6 * w * wide])[e0:e0 + max(2, int(k * .7))], lt, 21001 + ns * 3, .58, 1.1, .5, .12, .6, dn)
        if wide and u[2] < .5:          # blocks thrown up along the break
            nb = rr.integers(2, 6)
            tt = rr.random(nb)[:, None]
            q = pa + (pb - pa) * tt
            cv.lay('dab', q[:, 0], q[:, 1] - 2, rr.uniform(-.5, .5, nb), np.tile(lt, (nb, 1)), .7, 1.3, 21002 + ns * 3, dn)
            cv.lay('dab', q[:, 0] + 2, q[:, 1] + 3, rr.uniform(-.5, .5, nb), np.tile(dk, (nb, 1)), .5, .4, 21002 + ns * 3, dn)
    # the sun itself, thick
    r = rng(9)
    n = 60
    a, q = r.random(n) * 6.283, np.sqrt(r.random(n)) * 14
    cv.lay('small', SX + np.cos(a) * q, SY + np.sin(a) * q * .8, r.normal(0, .3, n), np.tile(C(1.04, .95, .70), (n, 1)), .7, 1.5, 9)
    _shared['cv'] = cv
    return _shared


def add_glow(c, m, col, s, amt):
    g = blur(m, s)
    c += g[..., None] * col * amt


def rough(m, k, a=1.0):
    """The edge of a shape as a hand leaves it."""
    return np.clip(ndi.gaussian_filter(warp(m, noise(k, 13, 13, 3) * a, noise(k + 1, 13, 13, 3) * a), .55), 0, 1)


def curtains():
    """Northern light: hanging folds behind the towers."""
    A, V = np.zeros((H, W), F), np.zeros((H, W), F)
    ray = noise(140, 15, 900, 3, .7)
    ray2 = noise(141, 60, 1200, 3)
    for k, (y0, amp, ph, hh, s) in enumerate(((290, 46, .3, 180, 1.05), (205, 34, 2.1, 150, .75))):
        x = XX[0]
        e = y0 - .10 * (x - 500) + amp * np.sin(x / 175. + ph) + amp * .4 * np.sin(x / 61. + ph * 3)
        d = e[None] - YY
        f = np.exp(-np.clip(d, 0, None) / hh) * sst(-26, 10, d) * s
        f = f * (.58 + .42 * ray) * np.clip(.75 + .6 * ray2, 0, 1.4) * sst(430, 760, x)[None] * sst(1360, 1180, x)[None]
        A += np.clip(f, 0, 1.2)
        V += np.clip(f, 0, 1.2) * sst(30, 170, d)
    return np.clip(A, 0, 1.2), np.clip(V / np.maximum(A, 1e-3), 0, 1)


def paint(variant=0):
    v = int(variant)
    G = ground()
    cv = Canvas()
    cv.c, cv.h = G['cv'].c.copy(), G['cv'].h.copy()
    # --- the light behind the house (last state only)
    if v == 3:
        A, V = curtains()
        A = A * (1 - .72 * blur(G['cl'], 5))
        gl = mix(C(.26, .56, .43), C(.38, .25, .47), V)
        st = blur(cv.c, 2) * (1 - .20 * A)[..., None] + gl * A[..., None] * .50
        up = (YY < HZ).astype(F)
        tv = np.full((H, W), 1.52, F) + noise(142, 200, 300, 2) * .12
        cover(cv, 'broad', st, tv, 4200, 200, .42, 4, .05, .04, .10, prob=np.clip(A * 1.5, 0, 1) * up, region=up)
        cover(cv, 'mid', st, tv, 14000, 201, .40, 2, .06, .04, .08, prob=np.clip(A * 1.4, 0, 1) * up, region=up)
        cover(cv, 'long', st, tv, 9000, 202, .40, 1, .08, .05, .06, prob=np.clip(A * 1.3, 0, 1) * up, region=up)
        ic = np.exp(-(((XX - 930) / 340) ** 2 + ((YY - 785) / 90) ** 2)) * sst(708, 730, YY)
        ic = ic * np.clip(.62 + .55 * noise(143, 200, 12, 4) + .5 * G['water'] + .5 * (G['cv'].h[..., 0] - .4), 0, 1.4)
        cv.c += mix(C(.13, .32, .25), C(.19, .17, .28), sst(-.3, .5, noise(144, 260, 60, 2))) * ic[..., None] * .34
    # --- the rock
    K = Layer()
    cliffs(K)
    km = rough(K.m, 150, 1.3)
    reg = K.m
    cover(cv, 'mid', K.c, K.th, 9000, 20, .85, 2, .07, .04, .25, region=reg, mask=km)
    cover(cv, 'small', K.c, K.th, 40000, 21, .80, 1.0, .08, .04, .28, region=reg, mask=km)
    cover(cv, 'fine', K.c, K.th, 90000, 22, .75, .5, .08, .04, .30, region=reg, mask=km, prob=np.full((H, W), .8, F))
    # --- the house
    L, D, lit = castle_study(v)
    lm = rough(L.m, 160, .9)
    r0 = blur(np.abs(lum(L.c) - blur(lum(L.c), 3)), 2) * 9
    base = cv.c.copy()
    cv.c += (blur(L.c, .0) * .94 - cv.c) * (lm * .8)[..., None]
    cover(cv, 'small', L.c, L.th, 60000, 30, .72, 1.2, .08, .04, .10, region=L.m, mask=lm, prob=np.clip(1 - r0, .25, 1))
    cover(cv, 'fine', L.c, L.th, 190000, 31, .74, .5, .08, .04, .12, region=L.m, mask=lm)
    cover(cv, 'hair', L.c, L.th, 230000, 32, .78, 0, .07, .035, .12, region=L.m, mask=lm, prob=np.clip(.15 + r0, 0, 1))
    for i, (b, pts, col, al) in enumerate(D):
        line(cv, b, pts, col, 300 + i, al, .7, .32, .08, .35)
    r = rng(63)
    ex, ey = np.array([p[0] for p in CLIFF_TOP]), np.array([p[1] for p in CLIFF_TOP])
    for i in range(300):
        x = r.uniform(646, 1330)
        if 1022 < x < 1072 or 1206 < x < 1264:
            continue
        y = np.interp(x, ex, ey) + 14 + r.normal(0, 1) * 4.5
        sn = r.random() < .62
        c = mix(C(.40, .41, .52), C(.70, .57, .50), r.random() ** 2) if sn else mix(C(.10, .105, .15), C(.27, .22, .22), r.random())
        cv.lay('hair' if r.random() < .55 else 'dab', [x], [y], [np.interp(x, [640, 1130, 1230, 1262, 1330], [-.05, .10, .18, .45, .68]) + r.normal(0, .16)], [c], .70, .8 if sn else .3, 900 + i)
    if v < 2:
        r = rng(64)
        for i, (x, y, w) in enumerate(((846, 214, 7), (868, 196, 6), (1040, 238, 7), (1062, 222, 5), (1022, 206, 5), (826, 238, 5), (1086, 262, 6), (1180, 322, 5))[:(8, 2)[v]]):
            d = r.uniform(-.4, .4)
            line(cv, 'hair', [(x - w, y - w * (.5 - d)), (x - w * .4, y - w * .45), (x, y)], C(.13, .115, .14), 1200 + i * 2, .8, .4, .3, .05, .2)
            line(cv, 'hair', [(x, y), (x + w * .5, y - w * .5), (x + w, y - w * (.35 + d))], C(.13, .115, .14), 1201 + i * 2, .8, .4, .3, .05, .2)
    # --- smoke
    if v:
        for q, (x, y, s) in enumerate([(975, 288, 1.)] + ([(1047, 398, .5)] if v >= 2 else [])):
            r = rng(210 + q)
            n = 2600
            t = r.random(n) ** .8
            px = x + 235 * s * t ** 1.9 + 8 * np.sin(t * 8.5) * t + r.normal(0, 1, n) * (.8 + 11 * t * s)
            py = y - 118 * s * t ** .8 - 5 * np.sin(t * 7 + 1) * t + r.normal(0, 1, n) * (.5 + 7 * t * s)
            dn_ = np.zeros((H, W), F)
            np.add.at(dn_, (np.clip(py, 0, H - 1).astype(int), np.clip(px, 0, W - 1).astype(int)), ((1 - t) ** 1.1 * (.5 + t * s * 2.2) * sst(-.03, .16, t)).astype(F))
            dn_ = blur(dn_, 1.6) + .8 * blur(dn_, 4)
            a = np.clip(dn_ * 1.0, 0, 1) * .46
            col = mix(C(.60, .52, .50), C(.50, .45, .47), sst(0, 150 * s, XX - x))
            st = mix(cv.c, col, a)
            cover(cv, 'small', st, np.full((H, W), -.55, F), 60000, 212 + q, .7, .6, .05, .03, .22, prob=np.clip(a * 5, 0, 1), region=(a > .02).astype(F), impasto=.5, bristle=.12)
    # --- the lit windows
    if lit:
        wm = Layer()
        for x, y, w, h in lit:
            wm.poly(lancet(x, y, w, h), (1, 1, 1))
        boost = (1.25, 1.1, 1.0, 1.12)[v]
        add_glow(cv.c, wm.m, C(.95, .48, .17), 17, 1.5 * boost)
        add_glow(cv.c, wm.m, C(.98, .52, .20), 6, .62 * boost)
        m = np.clip(rough(wm.m, 170, .5) * 1.1, 0, 1)
        for i, (x, y, w, h) in enumerate(lit):
            r = rng(400 + int(x) * 3 + int(y))
            n = int(16 + w * h / 9)
            yy = y - r.random(n) * h
            t = (y - yy) / h
            col = mix(C(1.06, .84, .47), C(.92, .52, .22), np.clip(t * .8 + r.uniform(0, .3, n), 0, 1)[:, None])
            cv.lay('hair', x + r.uniform(-.5, .5, n) * w, yy, 1.57 + r.normal(0, .15, n), col, .92, 1.2, 401 + i, m)
            if w > 7:
                line(cv, 'hair', [(x, y), (x, y - h * .9)], C(.34, .17, .10), 500 + i, .55, .4, .4, .05, .1, m)
                line(cv, 'hair', [(x - w / 2, y - h * .52), (x + w / 2, y - h * .52)], C(.34, .17, .10), 540 + i, .45, .4, .4, .05, .1, m)
        # and what the ice gives back of them
        k = (.05, .09, .20, .62)[v]
        rm = np.zeros((H, W), F)
        for x, y, w, h in lit:
            ln = 60 + (500 - y) * .30
            rm += np.exp(-((XX - x - (YY - 712) * .03) / (3.5 + .05 * np.maximum(YY - 712, 0))) ** 2) * sst(706, 730, YY) * np.exp(-np.maximum(YY - 716, 0) / ln)
        rm *= .62 + .55 * noise(171, 30, 7, 3) + .5 * G['water']
        cv.c += np.clip(rm, 0, 1.3)[..., None] * C(.78, .42, .17) * k
        for i, (x, y, w, h) in enumerate(lit):
            r = rng(600 + int(x) * 3 + int(y))
            n = 15
            t = r.random(n) ** 1.6
            yy = 728 + t * (90 + (500 - y) * .3)
            cv.lay('hair', x + (yy - 712) * .03 + r.normal(0, 1, n) * (1.5 + 5 * t), yy, r.normal(0, .06, n), np.tile(C(.95, .62, .32), (n, 1)), k * (1 - t * .8) * .8, .6, 601 + i)
    # --- pale lights that drift about the towers
    if v == 3:
        W_ = [(714, 232, 3.0), (812, 196, 2.2), (846, 268, 2.6), (852, 120, 3.0), (1040, 134, 2.6), (1058, 246, 3.2), (1188, 270, 2.6), (1080, 176, 1.9),
              (1200, 382, 2.0), (584, 452, 2.2), (716, 398, 1.9), (1300, 470, 2.0), (694, 618, 1.9), (1096, 636, 2.0)]
        dm, sh_ = np.zeros((H, W), F), np.zeros((H, W), F)
        for x, y, s in W_:
            dm += np.exp(-((XX - x) ** 2 + (YY - y) ** 2) / (2 * s * s)).astype(F)
            # each drags a breath of light behind it, and lays a little on the ice
            u, w = XX - x, YY - y - 5 * np.sin((XX - x) / 13.)
            dm += (.20 * np.exp(-(w / (1.2 * s)) ** 2) * np.exp(np.minimum(u, 0) / 13.) * (u < 0)).astype(F)
            sh_ += np.exp(-((XX - x) / (5 + .05 * np.maximum(YY - 712, 0))) ** 2) * sst(708, 734, YY) * np.exp(-np.maximum(YY - 718, 0) / 62)
        add_glow(cv.c, dm, C(.40, .66, .68), 13, 2.1)
        add_glow(cv.c, dm, C(.52, .78, .78), 4.5, .75)
        cv.c += np.clip(dm, 0, 1)[..., None] * C(.50, .62, .60) * .8
        cv.c += (sh_ * (.6 + .6 * noise(172, 30, 7, 3)))[..., None] * C(.20, .42, .42) * .42
    # --- someone going home over the ice
    fx, fy = 566, 806
    sh = [(fx - 1, fy + 1), (fx - 14, fy + 26), (fx - 34, fy + 62)]
    line(cv, 'small', sh, C(.36, .27, .27), 800, .55, .3, .3, .05, .5)
    for i, t in enumerate(np.linspace(0, 1, 15)):
        x, y = fx - 4 - 92 * t - 10 * math.sin(t * 5), fy + 8 + 84 * t
        line(cv, 'hair', [(x - 2 - t * 2 + (i % 2) * (4 + 3 * t), y), (x + 2 + t * 2 + (i % 2) * (4 + 3 * t), y + .5)], C(.30, .235, .26), 810 + i, .62, .2, .5)
    F_ = Layer()
    F_.poly(smooth_path([(fx - 5.5, fy + 2), (fx - 5.8, fy - 5), (fx - 4.4, fy - 13), (fx - 3.8, fy - 17), (fx - 2.2, fy - 19), (fx - 2.6, fy - 23), (fx + .4, fy - 26), (fx + 2.6, fy - 23), (fx + 2.4, fy - 19),
                         (fx + 4.4, fy - 16.5), (fx + 5.0, fy - 8), (fx + 7.4, fy + 1), (fx + 2.2, fy + .2), (fx + 1, fy + 3), (fx - 1.4, fy + .6)], 3), lambda X, Y, sl: mix(C(.19, .13, .13), C(.13, .11, .14), sst(fx - 3, fx + 5, X)))
    cv.c += (F_.c - cv.c) * F_.m[..., None] * .96
    line(cv, 'hair', [(fx + 2.6, fy - 22), (fx + 4.6, fy - 15), (fx + 5.6, fy - 5)], C(.86, .58, .36), 830, .5, .8, .4)
    # --- the near shore, and the tree
    S = shore_study()
    sm = rough(S.m, 180, 1.6)
    cover(cv, 'mid', S.c, S.th, 9000, 50, .95, 3, .08, .04, .22, region=S.m, mask=sm)
    cover(cv, 'mid', S.c, S.th, 15000, 51, .8, 2, .09, .04, .28, region=S.m, mask=sm)
    cover(cv, 'small', S.c, S.th, 42000, 52, .74, 1, .09, .04, .30, region=S.m, mask=sm, prob=np.full((H, W), .7, F))
    cover(cv, 'fine', S.c, S.th, 60000, 53, .7, .5, .09, .04, .3, region=S.m, mask=sm, prob=np.full((H, W), .9, F))
    cy = lambda x: np.interp(x, [p[0] for p in CREST], [p[1] for p in CREST])
    r = rng(54)
    for i in range(150):                 # dead grass along the crest and through the snow
        x = r.choice([r.uniform(0, 640), r.uniform(1010, 1360)])
        y = cy(x) + abs(r.normal(0, 1)) * 34 + 3
        for j in range(r.integers(2, 6)):
            h, ln = r.uniform(8, 20) + 16 * r.random() ** 4, r.uniform(-.1, .9)
            xb = x + r.uniform(-7, 7)
            P = [(xb, y), (xb + h * ln * .35, y - h * .6), (xb + h * ln, y - h)]
            line(cv, 'hair', P, mix(C(.15, .12, .12), C(.50, .38, .27), r.random() ** 2.2), 1000 + i * 7 + j, .62, .6, .5, .08, .2)
    lm_ = limb_mask(tree_limbs()) * sst(812, 800, YY + 5 * np.sin(XX / 5.))
    tm = rough(lm_, 190, .7)
    e = np.clip(blur(lm_, 1.2) - np.roll(np.roll(blur(lm_, 1.2), 3, 0), 1, 1), 0, 1)       # snow and light on the upper side
    e2 = np.clip(blur(lm_, 1.2) - np.roll(blur(lm_, 1.2), -4, 1), 0, 1)                    # the sun's side
    tc = np.broadcast_to(C(.105, .10, .13), (H, W, 3)) * (1 + .3 * noise(191, 5, 40, 3))[..., None]
    tc = mix(tc, C(.62, .56, .58), np.clip(e * 1.5, 0, .9) * sst(-.3, .3, noise(192, 40, 40, 3) + .1))
    tc = mix(tc, C(.62, .37, .23), np.clip(e2 * 1.3, 0, .75))
    cv.c += (tc - cv.c) * tm[..., None] * .93
    tt = np.full((H, W), 1.45, F)
    cover(cv, 'fine', tc, tt, 90000, 60, .6, .4, .08, .03, .3, region=lm_, mask=tm)
    r = rng(61)
    for i in range(26):                  # snow drifted against the root
        x = 103 + r.normal(0, 1) * 24
        y = 808 + r.uniform(-3, 9) + abs(x - 103) * .10
        cv.lay('small' if i < 12 else 'fine', [x], [y], [.05 + (x - 103) * .006], [mix(C(.38, .40, .50), C(.66, .54, .48), r.random())], .75, .9, 62 + i)
    return np.clip(age(cv, lum(G['cv'].c), G['cv'].h[..., 0]), 0, 1).astype(np.float64)


if __name__ == '__main__':
    import sys
    import time
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    tag = sys.argv[2] if len(sys.argv) > 2 else 'try'
    for q in ([int(x) for x in sys.argv[3]] if len(sys.argv) > 3 else range(VARIANTS)):
        t = time.process_time()
        a = paint(q)
        im = Image.fromarray((a * 255 + .5).astype(np.uint8))
        im.save('%s/%s_%d.png' % (out, tag, q))
        im.resize((W // 2, H // 2), Image.LANCZOS).save('%s/%s_%d_half.png' % (out, tag, q))
        g = a @ np.array([.2126, .7152, .0722])
        print(q, 'cpu %.1fs mean %.3f  >.55 %.3f  <.05 %.3f' % (time.process_time() - t, g.mean(), (g > .55).mean(), (g < .05).mean()), flush=True)
