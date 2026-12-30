"""Old spruce and birch deep in snow at blue dusk; a narrow track leads in between the trunks to a small pale opening."""
import math
import random

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

TITLE = 'The Track in the Forest'
FRAME = 'plain worn'
VARIANTS = 2

H, W, M = 1360, 1000, 110           # canvas, and a margin so that strokes may run over the edge
YH = 742.0                          # eye level
LX, LY = 580.0, 684.0               # the opening
G = H - YH


def C(*v):
    return np.array(v, np.float32)


class Dice(random.Random):
    """Quick single throws; always the same ones for the same seed."""
    def normal(self, a=0., b=1.):
        return self.gauss(a, b)

    def uniform(self, a=0., b=1.):
        return a + (b - a) * self.random()

    def integers(self, n):
        return int(self.random() * n)


def cl(v, a, b):
    return a if v < a else b if v > b else v


def mix(a, b, t):
    return a + (b - a) * t


def noise(rng, cells_y, cells_x, h=H + 2 * M, w=W + 2 * M):
    g = gaussian_filter(rng.standard_normal((cells_y + 6, cells_x + 6)), .7)
    g = g / g.std()
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return map_coordinates(g, [yy / h * cells_y + 2, xx / w * cells_x + 2], order=3).astype(np.float32)


# what stands in the wood: x at the foot, nearness (0 at eye level, 1 at the lower edge), half-width of the trunk in metres
STAND = ((395, .095, .23), (742, .100, .23), (150, .115, .23), (905, .120, .23), (688, .125, .12), (290, .165, .23),
         (420, .19, .12), (812, .20, .23), (205, .34, .23), (836, .37, .12), (948, .60, .12), (505, .060, .15), (655, .066, .15))


# ------------------------------------------------------------------ the brush
class Brush:
    def __init__(self):
        r = np.random.default_rng(77)
        self.bris = [gaussian_filter(r.random(400), .8, mode='wrap') for _ in range(5)]
        for i, b in enumerate(self.bris):
            self.bris[i] = np.clip((b - b.mean()) / b.std() * .24 + .55, 0, 1).astype(np.float32)
        self.cache = {}
        self.img = np.zeros((H + 2 * M, W + 2 * M, 3), np.float32)
        self.ht = np.zeros((H + 2 * M, W + 2 * M), np.float32)

    def stamp(self, li, wi, ai, bi, var):
        L, w, ang, bend = 1.22 ** li, 1.22 ** wi, ai * np.pi / 18, bi * .16
        R = int(L / 2 * (1 + abs(bend)) + w / 2 + 2)
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
        u = xx * np.cos(ang) + yy * np.sin(ang)
        v = -xx * np.sin(ang) + yy * np.cos(ang)
        t = u / (L / 2)
        v = v - bend * L * (t * t - .33)
        wp = np.maximum(w / 2 * (1 - .30 * np.clip(t, 0, 1) ** 2 - .18 * np.clip(-t, 0, 1) ** 4), .55)
        edge = np.clip(wp - np.abs(v) + .5, 0, 1)
        b1 = self.bris[var % 5]
        idx = np.arange(400)
        b = np.interp((v * .9 + u * .02 + 200 + 31 * var) % 399, idx, b1).astype(np.float32)
        rag = np.interp((v * .6 + 90 + 57 * var) % 399, idx, self.bris[(var + 2) % 5])
        end = 1.05 - .55 * rag * min(1., w / 5)
        ends = np.clip((end - np.abs(t)) * L / 2 / 1.3 + .3, 0, 1)
        dry = np.clip(1.25 - np.clip(t - .1, 0, 1) * 1.5 * (1.15 - b), 0, 1)
        a = edge * ends * dry * (.62 + .38 * b)
        h = a * (b * .8 + .45 * np.clip(np.abs(v) / wp, 0, 1) ** 3)
        return a.astype(np.float32), h.astype(np.float32), (b - .55).astype(np.float32), R

    def __call__(self, x, y, L, w, ang, col, op=.9, bend=0., body=.5, var=0):
        li = int(round(math.log(max(L, 2.)) / .19885))
        wi = int(round(math.log(max(w, 1.)) / .19885))
        ai = int(round(ang * 18 / np.pi)) % 36
        bi = int(round(max(-3, min(3, bend))))
        key = (li, wi, ai, bi, var % 5)
        s = self.cache.get(key)
        if s is None:
            a, h, b, R = self.stamp(*key)
            r, c = np.nonzero(a.any(1))[0], np.nonzero(a.any(0))[0]             # keep only the part of the square the mark covers
            q = (slice(r[0], r[-1] + 1), slice(c[0], c[-1] + 1)) if len(r) else (slice(0, 1), slice(0, 1))
            s = self.cache[key] = a[q], h[q], (1 + b[q] * .30)[..., None], R, q[0].start - R, q[1].start - R
        a, h, b, R, oy, ox = s
        ix, iy = int(x + M + .5), int(y + M + .5)
        if ix < R or iy < R or ix + R >= W + 2 * M or iy + R >= H + 2 * M:
            return
        sl = (slice(iy + oy, iy + oy + a.shape[0]), slice(ix + ox, ix + ox + a.shape[1]))
        al = a * op
        dst = self.img[sl]
        c = b * col
        c -= dst
        c *= al[..., None]
        dst += c
        hh = self.ht[sl]
        hh += (h * body - hh) * al * .8


# ------------------------------------------------------------------ the studies
def studies(rng):
    yy, xx = np.mgrid[-M:H + M, -M:W + M].astype(np.float32)
    n1, n2 = noise(rng, 9, 7), noise(rng, 26, 19)
    # the air: dusk overhead, a pale place low between the trees
    t = np.clip(yy / YH, 0, 1)[..., None]
    air = mix(C(.115, .175, .300), C(.235, .310, .420), t ** 1.2)
    dx, dy = (xx - LX), (yy - LY)
    rad = np.sqrt((dx * (1 + .35 * np.clip(-dy / 110, 0, 1.4))) ** 2 + (dy / np.where(dy < 0, 2.0, 1.1)) ** 2)
    g3 = np.exp(-(rad / 300) ** 1.4)[..., None]
    g2 = np.exp(-(rad / 100) ** 1.8)[..., None]
    g1 = np.exp(-(rad / 60) ** 3.4)[..., None]
    air = mix(air, C(.34, .405, .505), g3 * .8)
    air = mix(air, C(.66, .645, .63), g2 * .85)
    air = mix(air, C(.945, .915, .825), g1 * .96)
    air *= (1 + .10 * n1 + .05 * n2)[..., None]
    # the ground
    s = np.clip((yy - YH) / G, 0, 1.3)
    ctl_s = np.array([0, .05, .12, .22, .36, .55, .8, 1.3])
    ctl_x = np.array([578, 590, 634, 650, 585, 470, 400, 385])
    ss = np.linspace(0, 1.3, 400)
    cx = gaussian_filter(np.interp(ss, ctl_s, ctl_x), 9, mode='nearest')
    xc = np.interp(s, ss, cx).astype(np.float32)
    hw = 112 * s + 6
    du = (xx - xc) / hw
    g = gaussian_filter(rng.standard_normal((90, 160)), 1.6)
    g /= g.std()
    pn = map_coordinates(g, [np.clip((np.log(s + .05) + 3) * 21, 0, 89),
                             np.clip(80 + (xx - xc) / (s + .06) / 75, 0, 159)], order=1).astype(np.float32)
    trough = np.exp(-du ** 2 * 1.1)
    lip = np.exp(-((np.abs(du) - 1.35) / .38) ** 2)
    hg = gaussian_filter(.42 * pn - 1.1 * trough + .35 * lip, 2)
    slope = np.gradient(hg, axis=1) * (hw + 30) * .55
    ang = -np.arctan(np.clip(gaussian_filter(slope, (5, 14)) * .62, -.34, .34)) + .07 * n2      # low drifts, not a herringbone
    k = np.clip(.5 + .22 * pn + .10 * n1 + .22 * lip - .38 * trough, 0, 1)[..., None]
    gr = mix(C(.100, .150, .270), C(.330, .410, .535), k)
    spill = np.exp(-(s / .23) ** 1.2) * np.exp(-(np.abs(xx - xc) / (215 + 470 * s)) ** 1.6)
    along = np.exp(-(s / .55) ** 1.5) * np.exp(-((du - .15) / .75) ** 2)
    lit = np.clip(spill * 1.68 + along * .56 + .42 * lip * np.exp(-s / .5), 0, 1)
    gr = mix(gr, C(.93, .89, .78), (lit * np.clip(.8 + .2 * pn, .4, 1.1))[..., None])
    # long shadows fall toward us, away from the light, and leave pale lanes between them
    phi = (xx - LX) / np.maximum(yy - YH, 1)
    sh = np.zeros_like(s)
    for tx, ts, thw in STAND:
        p0, pw = (tx - LX) / (G * ts), 369 * thw * 1.5 / G
        f = np.exp(-((phi - p0) / pw) ** 2) * np.clip((s - ts) / (.10 * ts + .004), 0, 1) * np.exp(-(s - ts).clip(0) / (.10 + 1.1 * ts))
        sh = np.maximum(sh, f)
    sh = gaussian_filter(sh, (2, 3)) * (1 - .55 * trough)
    gr = mix(gr, gr * C(.40, .47, .62) + C(.0, .004, .014), (sh * .85)[..., None])
    gr *= (1 - .45 * np.clip(s - .30, 0, 1) - .16 * np.clip(np.abs(xx - 520) / 520, 0, 1.2))[..., None]
    return dict(air=np.clip(air, 0, 1), gr=np.clip(gr, 0, 1), ang=ang, s=s, xc=lambda q: np.interp(q, ss, cx), du=du)


def paint(variant=0):
    rng = np.random.default_rng(1723)
    st = studies(rng)
    B = Brush()
    air, gr, gang = st['air'], st['gr'], st['ang']
    gr_soft = gaussian_filter(gr, (2, 2, 0))

    def at(a, x, y):
        return a[int(min(max(y + M, 0), H + 2 * M - 1)), int(min(max(x + M, 0), W + 2 * M - 1))]

    def glow(x, y, r=250.):
        return math.exp(-math.hypot(x - LX, (y - LY) * .75) / r)

    # ground tone: a warm red-brown priming that shows through here and there
    B.img[:] = C(.20, .145, .115)
    both = np.where((np.arange(H + 2 * M) - M < YH)[:, None, None], air, gr)
    B.img[:] = mix(B.img, both, .72)

    # -------------------------------------------------------------- air
    flow = noise(rng, 6, 5)
    for w, L, n, op in ((30, 85, 1500, .85), (17, 48, 4200, .8), (9, 27, 5200, .75)):
        x = rng.uniform(-60, W + 60, n); y = rng.uniform(-60, YH + 25, n); zz = np.exp(rng.normal(0, .28, n))
        if w < 12:
            m = rng.random(n) < .55
            x[m] = LX + rng.normal(0, 95, m.sum()); y[m] = np.minimum(LY + rng.normal(-30, 120, m.sum()), YH + 20)
        a = -.62 + .30 * flow[np.clip(y + M, 0, H).astype(int), np.clip(x + M, 0, W).astype(int)] + rng.normal(0, .22, n) + 1.35 * (rng.random(n) < .18); j = rng.normal(0, 1, (n, 4)); v = rng.integers(0, 5, n)
        for i in range(n):
            c = at(air, x[i], y[i]) * (1 + .075 * j[i, 0]) + C(.016, 0, -.016) * j[i, 1]
            B(x[i], y[i], L * zz[i], w * zz[i], a[i], c, op, j[i, 2] * .45, .3 + .5 * c[0], v[i])

    n = 650; x = rng.uniform(-60, W + 60, n); y = rng.uniform(-60, YH - 60, n); j = rng.normal(0, 1, (n, 4)); v = rng.integers(0, 5, n)
    for i in range(n):
        if glow(x[i], y[i], 120) < .35:
            c = at(air, x[i], y[i]) * (1.03 + .11 * j[i, 0]) + C(.016, 0, -.012) * j[i, 1]
            B(x[i], y[i], 70 + 14 * j[i, 2], 17 + 4 * j[i, 3], -.62 + .5 * float(flow[int(max(y[i] + M, 0)), int(max(x[i] + M, 0))]) + .12 * j[i, 2], c, .42, j[i, 3] * .5, .35, v[i])

    # -------------------------------------------------------------- snow
    for w, L, n, op in ((26, 100, 1300, .9), (13, 62, 4200, .8), (7, 34, 8500, .75), (4, 20, 5500, .7)):
        q = rng.random(n) ** (1.0 if w > 20 else 1.5)
        y = YH + 2 + q * (G + 70); x = rng.uniform(-60, W + 60, n)
        j = rng.normal(0, 1, (n, 4)); v = rng.integers(0, 5, n)
        for i in range(n):
            f = (.35 + .65 * min(1, q[i] * 2.2)) * math.exp(.28 * j[i, 0]) * (1 + .5 * q[i])
            if w < 9 and q[i] > .30 and v[i] < 3:           # broad and quiet in front
                continue
            c = at(gr, x[i], y[i]) * (1 + .085 * j[i, 1]) + C(.014, .002, -.012) * j[i, 1]
            B(x[i], y[i], L * f, w * (.45 + .55 * f), at(gang, x[i], y[i]) + .10 * j[i, 2], c, op, j[i, 3] * .7, .3 + .7 * c[1], v[i])

    n = 750; q = .16 + .84 * rng.random(n); y = YH + q * (G + 60); x = rng.uniform(-60, W + 60, n); j = rng.normal(0, 1, (n, 4)); v = rng.integers(0, 5, n)
    for i in range(n):
        c = at(gr, x[i], y[i]) * (1.03 + .10 * j[i, 0]) + C(.012, .0, -.010) * j[i, 1]
        B(x[i], y[i], (50 + 60 * q[i]) * (1 + .2 * j[i, 2]), (8 + 14 * q[i]) * (1 + .2 * j[i, 3]), at(gang, x[i], y[i]) + .06 * j[i, 2], c, .48, j[i, 3] * .5, .6, v[i])

    # the track itself: trodden hollows, each with a pale lip on the side turned to the light
    r = Dice(41)
    s = .035; k = 0
    while s < 1.05:
        m = 369 * s; yb = YH + G * s; k += 1
        xx0 = float(st['xc'](s)) + (1 if k % 2 else -1) * m * .10 + r.normal(0, m * .05)
        w0, l0 = m * r.uniform(.13, .19) + 2, m * r.uniform(.05, .075) + 1.2
        base = at(gr, xx0, yb)
        for i in range(3 + int(26 * min(1, s * 2))):
            u, z = r.uniform(-1, 1), r.uniform(-1, 1)
            if u * u + z * z > 1:
                continue
            B(xx0 + u * w0 * .5, yb + z * l0 * .55, min(6 + w0 * .4, 30), min(1.6 + l0 * .32, 8), .12 * u + r.normal(0, .10), base * (.70 + .07 * r.normal()) + C(0, .004, .016), .62, .6, .2, r.integers(5))
        for i in range(2 + int(12 * min(1, s * 2))):
            u = r.uniform(-1, 1)
            if math.sin(u * 7 + s * 40) < -.35:
                continue
            B(xx0 + u * w0 * .55, yb + l0 * (.95 - .45 * u * u) + r.normal(0, .5), min(5 + w0 * .3, 24), min(1.5 + l0 * .20, 6), -.45 * u + r.normal(0, .16), mix(base, C(.90, .87, .78), .13 + .32 * math.exp(-s / .25)), .6, 0, .9, r.integers(5))
        s += .012 + s * .135

    # -------------------------------------------------------------- trees
    DARK, SNOW_SH, SNOW_MD, SNOW_LT = C(.060, .088, .105), C(.255, .335, .465), C(.43, .50, .60), C(.90, .84, .71)

    def haze_of(s):
        return float(.66 * math.exp(-s * 6.0))

    def tint(c, x, y, hz):
        return mix(c, at(air, x, min(y, YH - 8)), hz)

    def foot(x, s, tw, r, shade=True):
        """Snow heaped round the foot of a trunk, and the shadow it throws toward us."""
        m = 369 * s; yb = YH + G * s
        ddx, ddy = (x - LX), max(yb - YH, 8)
        ln = math.hypot(ddx, ddy)
        for i in range(int(14 + 60 * min(s, .5)) if shade else 0):
            q = r.random() ** 1.3 * (m * 1.5 + 14)
            px, py = x + ddx / ln * q + r.normal(0, tw * .35), yb + ddy / ln * q
            c = at(gr, px, py) * .60 + C(0, .004, .018)
            B(px, py, 10 + m * .16, 2.5 + tw * .24, math.atan2(ddy, ddx) + r.normal(0, .1), c, .45, 0, .2, r.integers(5))
        for i in range(int(18 + 210 * min(s, .8))):
            u = r.normal(0, 1); px = x + u * tw * .70; z = r.random(); py = yb + u * u * tw * .07 + tw * (.16 - .36 * z) + r.normal(0, 1)
            c = mix(at(gr, px, py + 4), SNOW_LT, .02 + .07 * z + .45 * glow(px, py, 150)) * (.90 + .22 * z + .09 * r.normal())
            B(px, py, min(6 + tw * .42, 34), min(2 + tw * .11, 8), .22 * u + r.normal(0, .08), c, .85, 1, .8, r.integers(5))

    def trunk(pts, wid, r, hz, col, birch=False):
        """pts: list of (x, y) from foot to top; wid: widths."""
        pts = np.asarray(pts, float); seg = np.hypot(*np.diff(pts, axis=0).T); cum = np.r_[0, np.cumsum(seg)]
        tot = cum[-1]; wmax = max(wid)
        sw = min(max(1.7, wmax * .15), 7.5)
        step = max(2.0, sw * (.42 if birch else .8)); n = int(tot / step)
        rows = int(cl(wmax / sw * (.55 if birch else .8), 2, 14))
        if wmax > 14 and not birch:
            for i in range(int(tot / (wmax * .22))):
                q = (i + r.random()) * wmax * .22; w = np.interp(q, cum, wid)
                for e in (-.54, 0, .54):
                    px, py = np.interp(q, cum, pts[:, 0]) + e * w * .5, np.interp(q, cum, pts[:, 1])
                    if -60 < py < H + 60:
                        B(px, py, min(w * .8, 70), w * .34, math.pi / 2 + r.normal(0, .05), tint(col * (.72 + .10 * r.normal()), px, py, hz), .95, 0, .2, r.integers(5))
        for i in range(n):
            q = (i + r.random()) / n * tot
            px, py = np.interp(q, cum, pts[:, 0]), np.interp(q, cum, pts[:, 1]); w = np.interp(q, cum, wid)
            q2 = min(q + 4, tot); tx, ty = np.interp(q2, cum, pts[:, 0]) - np.interp(q2 - 4, cum, pts[:, 0]), np.interp(q2, cum, pts[:, 1]) - np.interp(q2 - 4, cum, pts[:, 1])
            ta = math.atan2(ty, tx)
            if py < -50 or py > H + 60:
                continue
            side = 1. if px < LX else -1.
            g = glow(px, py, 260)
            for k in range(rows):
                e = r.uniform(-1, 1); f = e * side          # f: +1 on the edge toward the light
                if birch:
                    sh = cl(.42 + .50 * f - .25 * f * f * (f < 0) + .16 * r.normal(), 0, 1)
                    c = mix(C(.165, .215, .300), C(.560, .555, .530), sh)
                    c = mix(c, C(.95, .90, .78), cl(g * 1.25 * max(0, f) ** 1.5, 0, 1))
                    c = tint(c * (1 + .07 * r.normal()) + C(.015, .0, -.015) * r.normal(), px, py, hz)
                    if r.random() < .55:
                        B(px + e * w * .36, py, max(2.5, w * .30 * (1.1 - .5 * abs(e))), sw * .8, ta + np.pi / 2 + .30 * e + r.normal(0, .10), c, .8, 0, .7, r.integers(5))
                    else:
                        B(px + e * w * .42, py, sw * 3.2, sw * .7, ta + r.normal(0, .08), c, .8, 0, .6, r.integers(5))
                else:
                    c = col * (1 + .17 * r.normal()) + C(.010, .0, -.008) * r.normal()
                    c = c * (1 + .75 * max(0, f) ** 2) + C(.075, .085, .100) * (max(0, f) ** 5 * (.4 + .9 * r.random()))
                    c = mix(c, C(.55, .47, .42), cl(g * max(0, f) ** 3 * 1.0, 0, .7))
                    c = mix(c, SNOW_SH * .46, .50 * max(0, -f) ** 1.5)
                    if r.random() < .16:                    # the furrows of the bark
                        c = c * .55 + C(0, .004, .012)
                    c = tint(c, px, py, hz)
                    B(px + e * w * .43, py, sw * r.uniform(2.0, 4.6), sw * r.uniform(.5, 1.1), ta + .10 * math.sin(py / 21 + e * 5) + r.normal(0, .09), c, .85, r.normal() * .5, .5, r.integers(5))

    def bough(x, y, dr, l, m, hz, r, droop, near=False):
        """A spruce bough weighed down with snow: dark needles hanging, snow lying along the top in lumps."""
        kink = r.normal(0, .05); lift = r.uniform(.05, .22)
        f = lambda t: (x + dr * l * (t - .10 * droop * t * t), y + l * (droop * (1.10 * t * t - .06 * t) - lift * t ** 5 + kink * math.sin(t * 5)))
        th = max(1.9, min(m * .125, 24)) * r.uniform(.75, 1.25)
        sw = min(max(1.7, th * .42), 5.2)
        ph, ph2 = r.uniform(0, 6), r.uniform(0, 6)
        rows = max(1, int(th / sw / 1.5))
        n = int(max(5, l / (sw * .62)))
        for i in range(n):
            t = (i + r.random()) / n; px, py = f(t)
            hl = (l * .17 + th * .9) * (1.05 - .6 * t) * (1 + .45 * math.sin(ph2 + t * l / (th * 1.9))) * r.uniform(.6, 1.25)
            for k in range(rows + 1):
                c = (DARK + C(.012, .022, .010) * r.normal()) * (1 + .30 * r.normal())
                c = c + C(.07, .065, .05) * glow(px, py, 170)
                c = tint(c, px, py + hl * .4, hz)
                z = (k + r.random()) / (rows + 1)
                B(px + r.normal(0, th * .22) + dr * hl * .22 * z, py + hl * z * .85, max(hl * 1.1 / (rows + 1), sw * 3), sw * r.uniform(.6, 1.1), np.pi / 2 - dr * (.42 * t + .16) + r.normal(0, .20), c, .9, r.normal() * .8, .25, r.integers(5))
        if m > 90 and l > 80 and not near:
            for q in (.30, .45, .58, .72, .86):
                q += r.normal(0, .05); px, py = f(q)
                bough(px, py, dr if r.random() < .7 else -dr, l * r.uniform(.13, .25), m * .58, hz, r, r.uniform(.5, 1.25), True)
        toward = (LX - x) * dr > 0
        dusk = .50 + .40 * cl(y / YH, 0, 1) + (.10 if toward else 0) - .10 * min(1, m / 250)
        n = int(max(5, l / (sw * .55)))
        for i in range(n):
            t = (i + r.random()) / n; px, py = f(t); x2, y2 = f(min(t + .06, 1.05)); x1, y1 = f(t - .06)
            load = .52 + .40 * math.sin(ph + t * l / (th * 2.1)) + .22 * math.sin(ph2 * 3 + t * l / (th * .9)) + .16 * r.normal()
            if load < (.24 if m < 90 else .36) or t < .03:
                continue
            g = glow(px, py, 185); ta = math.atan2(y2 - y1, x2 - x1); tk = th * (.40 + .55 * load) * (1.12 - .55 * t)
            for k in range(rows + 1):
                z = (k + r.random()) / (rows + 1)           # 0 at the needles, 1 on the crest
                c = mix(SNOW_SH, SNOW_MD, cl(.05 + .85 * z + .22 * r.normal(), 0, 1.15)) * dusk
                c = mix(c, SNOW_LT, cl(g * (1.15 if toward else .5) * (.45 + .65 * z), 0, .95))
                c = tint(c, px, py, hz * .85)
                if m > 90 and r.random() < .10:             # needles showing through
                    B(px, py + tk * (.2 - z * .7), sw * 3.2, sw * .7, ta + dr * r.uniform(.3, 1.1), tint(DARK * r.uniform(.8, 1.7), px, py, hz), .85, 0, .3, r.integers(5))
                    continue
                B(px, py + tk * (.15 - z * .85), sw * r.uniform(1.8, 3.4), sw * r.uniform(.75, 1.15), ta * .8 + r.normal(0, .26), c, .9, r.uniform(-1.2, .3) * dr, .5 + .5 * z, r.integers(5))

    def spruce(x, s, tall, crown, seed, spread=2.7, lean=0., gap=None):
        r = Dice(seed); m = 369 * s; yb = YH + G * s; hz = haze_of(s)
        tw = max(4., m * .46); top = yb - tall * m
        foot(x, s, tw, r)
        ys = np.linspace(yb, max(top, -80), 9); fr = (yb - ys) / (tall * m)
        pts = [(x + lean * (yb - yy) + math.sin(i * 1.7 + seed) * tw * .06, yy) for i, yy in enumerate(ys)]
        wid = [tw * (1 - .85 * q) * (1.18 if i == 0 else 1) for i, q in enumerate(fr)]
        trunk(pts, wid, r, hz, C(.088, .080, .090))
        foot(x, s, tw * .9, r, False)
        # dead stubs under the crown
        for i in range(int(5 + 6 * min(1, s * 4))):
            h0 = r.uniform(.9, crown + .6) * m; d = r.choice([-1, 1]); y0 = yb - h0
            if y0 < -20:
                continue
            twig(x + lean * h0 + d * tw * .35, y0, -math.pi / 2 + d * r.uniform(1.3, 1.9), m * r.uniform(.35, 1.0), max(1.2, m * .028), C(.095, .080, .088), hz, r, 1, s > .12)
        gapm = max(.42 * m, 8.) if gap is None else gap
        lev = np.arange(top + 3, yb - crown * m, gapm)
        ragL, ragR = r.uniform(.75, 1.15), r.uniform(.75, 1.15)                # an old tree is never even
        for y0 in lev[::-1]:
            q = (y0 - top) / (tall * m)
            l0 = spread * m * min(1., 1.55 * q ** .8 + .03) * (1 + .18 * math.sin(y0 / gapm * .9 + seed))
            if y0 < -150:
                continue
            x0 = x + lean * (yb - y0)
            for d in ((-1, 1) if r.random() < .5 else (1, -1)):
                if r.random() < .13:
                    continue
                bough(x0, y0 + r.normal(0, gapm * .42), d, l0 * (ragL if d < 0 else ragR) * r.uniform(.50, 1.15), m, hz, r, r.uniform(.40, 1.25) if m < 90 else r.uniform(.30, .85))
            if r.random() < .85:                            # one that comes toward us
                bough(x0 + r.normal(0, tw * .3), y0 + gapm * .3, r.choice([-1, 1]), l0 * r.uniform(.22, .5), m, hz, r, r.uniform(1.0, 2.0))

    def sapling(x, s, tall, seed, bow):
        """A young spruce bent under its snow until it stands like something with its head down."""
        r = Dice(seed); m = 369 * s; yb = YH + G * s; hz = haze_of(s); h = tall * m
        foot(x, s, m * .5, r)
        for q in np.arange(0, 1, .045):
            ax = x + bow * h * q ** 2.2; ay = yb - h * (q - .16 * abs(bow) * 2 * q ** 3)
            wd = h * .26 * (1 - q) ** .8 + m * .05
            for d in (-1, 1):
                bough(ax, ay, d, wd * r.uniform(.7, 1.15), m * .9, hz, r, r.uniform(.25, .6) + .9 * q)
            bough(ax, ay + 2, r.choice([-1, 1]), wd * .45, m * 1.1, hz, r, .4 + 1.3 * q)
        foot(x, s, m * .45, r)

    def twig(x, y, a, l, w, c0, hz, r, depth, frost):
        """A thin limb that weakens and hangs as it goes."""
        n = int(max(3, l / 9)); step = l / n; frph = r.uniform(0, 6)
        for i in range(n):
            a += r.normal(0, .10) + (np.pi / 2 - a if abs(a) < 7 else 0) * (.05 + .05 * depth)
            nx, ny = x + math.cos(a) * step, y + math.sin(a) * step
            ww = max(1., w * (1 - .75 * i / n))
            c = tint(c0 * (1 + .15 * r.normal()), nx, ny, hz)
            B((x + nx) / 2, (y + ny) / 2, step * 1.7, ww, a, c, .85 if ww > 1.6 else .62, 0, .2, r.integers(5))
            if frost and math.sin(i * .55 + frph) + .4 * r.normal() > .05 and abs(math.cos(a)) > .25:
                B((x + nx) / 2, (y + ny) / 2 - ww * .55, step * 1.2, max(1., ww * .55), a, tint(mix(SNOW_MD, SNOW_LT, glow(x, y)), nx, ny, hz), .75, 0, .6, r.integers(5))
            x, y = nx, ny
            if depth < 2 and i > n * .22 and r.random() < (.34 if depth == 0 else .30):
                twig(x, y, a + r.choice([-1, 1]) * r.uniform(.3, .8), l * r.uniform(.35, .6), ww * .62, c0, hz, r, depth + 1, frost)

    def birch(x, s, lean, seed, limbs=9, curve=0.):
        r = Dice(seed); m = 369 * s; yb = YH + G * s; hz = haze_of(s) * .9; tw = max(4, m * .24)
        foot(x, s, tw, r)
        ys = np.linspace(yb, max(yb - 17 * m, -90), 12)
        fx = lambda yy: x + lean * (yb - yy) + curve * ((yb - yy) / 700) ** 2 * 100 + math.sin((yb - yy) / m * .8 + seed) * tw * .16
        wid = [tw * max(.2, 1 - (yb - yy) / (17 * m) * .9) * (1.25 if i == 0 else 1) for i, yy in enumerate(ys)]
        BR = C(.115, .092, .105)
        for i in range(limbs):                              # limbs behind the trunk
            h0 = r.uniform(3.0, 13) * m; y0 = yb - h0
            if y0 < -60:
                y0 = r.uniform(-60, 260)
            d = r.choice([-1, 1])
            twig(fx(y0), y0, -np.pi / 2 + d * r.uniform(.5, 1.0), m * r.uniform(1.6, 3.0), max(1.3, m * .045), BR, hz, r, 0, s > .15)
        trunk([(fx(yy), yy) for yy in ys], wid, r, hz, None, True)
        for i in range(int(34 + 60 * min(1, s * 2))):       # the black marks in the bark
            yy = r.uniform(max(-20, yb - 12 * m), yb - .1 * m); w = np.interp(-yy, -ys, wid)
            e = r.uniform(-.8, .8)
            c = tint(C(.085, .075, .085), x, yy, hz)
            B(fx(yy) + e * w * .4, yy, w * r.uniform(.2, .6), max(1.1, w * r.uniform(.03, .09)), r.normal(0, .1) - math.atan(lean), c, .8, .8, .2, r.integers(5))
        for i in range(int(18 + 40 * min(1, s * 2))):       # old rough bark at the foot
            yy = yb - abs(r.normal(0, .55)) * m; w = np.interp(-yy, -ys, wid)
            B(fx(yy) + r.uniform(-.45, .45) * w, yy, w * .5, max(1.2, w * .10), np.pi / 2 + r.normal(0, .3), tint(C(.10, .085, .09), x, yy, hz), .7, 0, .3, r.integers(5))
        foot(x, s, tw * .9, r, False)

    # farther still, trunks gone to breath in the light
    r = Dice(9)
    for dx0, wd, top in ((-47, 5, 470), (-36, 3.5, 545), (-27, 2.6, 600), (27, 2.4, 590), (35, 3.6, 520), (46, 5, 480), (-70, 6, 380), (72, 6, 400), (-18, 1.7, 640)):
        x = LX + dx0
        for y in np.arange(top, YH + 9, 4.0):
            q = (y - top) / (YH - top)
            c = mix(at(air, x, y), C(.36, .39, .45), .40 + .22 * r.random())
            B(x + r.normal(0, .5), y, 15, max(1.2, wd * (.35 + .65 * q)), math.pi / 2 + r.normal(0, .05), c, .75, 0, .3, r.integers(5))
            if q < .80 and r.random() < .75:
                d = r.choice([-1, 1]); l = (4 + 15 * q) * r.uniform(.5, 1.2)
                B(x + d * l * .5, y + l * .2, l, 2.4, d * .55, mix(at(air, x, y), C(.40, .44, .50), .42), .7, d, .4, r.integers(5))
    # far wall of the forest, with one gap
    r = Dice(5)
    far = []
    x = -40.
    while x < W + 60:
        if not (LX - 48 < x < LX + 50):
            far.append((x, r.uniform(.030, .055)))
        x += r.uniform(17, 34)
    far += [(LX - 56, .040), (LX + 60, .044)]
    for i, (x, s) in enumerate(sorted(far, key=lambda q: q[1])):
        spruce(x, s, r.uniform(15, 25), r.uniform(1.5, 4.5), 100 + i, spread=1.75)
    birch(505, .060, .015, 31, 5); birch(655, .066, -.02, 32, 5); birch(462, .075, -.01, 33, 5)
    # the nave
    sapling(478, .085, 2.2, 301, .2); sapling(716, .11, 2.6, 302, -.2)
    spruce(395, .095, 24, 3.4, 201, spread=2.3)
    spruce(742, .100, 25, 3.2, 202, spread=2.2)
    spruce(150, .115, 24, 2.6, 203)
    spruce(905, .120, 22, 2.2, 204)
    birch(688, .125, -.02, 34, 6)
    spruce(290, .165, 26, 2.9, 205, spread=2.0)
    birch(420, .19, .012, 35, 6)
    sapling(340, .20, 1.9, 303, .22); sapling(893, .22, 2.4, 304, -.2)
    spruce(812, .20, 26, 2.8, 206, spread=2.0)
    # what stands near
    spruce(205, .34, 26, 2.7, 207, spread=1.5)
    birch(836, .37, -.022, 36, 7, .03)
    birch(948, .60, .018, 37, 8, -.02)
    spruce(52, .80, 26, 2.05, 208, spread=1.25, lean=.02)

    r = Dice(61)
    for cx0, n, hgt in ((232, 13, 150), (880, 17, 190), (965, 9, 230), (760, 5, 90)):
        for i in range(n):                                  # dead stalks through the snow
            x = cx0 + r.normal(0, 34); y = r.uniform(1300, 1400); hh = hgt * r.uniform(.4, 1.1)
            a = -math.pi / 2 + r.normal(.05, .20); da = r.normal(0, .030); k = int(hh / 9)
            c0 = mix(C(.075, .070, .085), C(.20, .165, .135), r.random() ** 2)
            for z in range(k):
                nx, ny = x + math.cos(a) * 9, y + math.sin(a) * 9
                B((x + nx) / 2, (y + ny) / 2, 16, 3.0 - 1.7 * z / k, a, c0 * (1 + .1 * r.normal()), .85, 0, .3, r.integers(5))
                a += da + (r.normal(0, .5) if r.random() < .05 else 0); x, y = nx, ny
            for z in range(4 if r.random() < .6 else 0):    # a seed head
                B(x + r.normal(0, 2), y + z * 4 - 6, 10, 3.2, a + r.normal(0, .5), c0 * 1.15, .85, 0, .4, r.integers(5))

    if variant:
        walker(B, at, gr)
    return finish(B, rng, st)


def walker(B, at, gr):
    """Someone small, hooded, going away. No random numbers here: nothing else may move."""
    x, y, tall = 604, 792, 54                               # where the feet are; 54 of 1360 high
    dk = C(.195, .185, .205)
    for i in range(7):                                      # a little shade on the snow, toward us
        B(x + 1 + i * 1.6, y + 1 + i * 2.6, 20 - i, 4.5, .12, at(gr, x, y + 8) * .62, .40 - .045 * i, 0, .2, i)
    yy, xx = np.mgrid[-tall - 4:6, -16:17].astype(np.float32)
    h = -yy / tall                                          # 0 at the hem, 1 at the tip of the hood
    half = np.interp(h, (-.1, 0, .12, .42, .60, .68, .745, .81, .89, .95, 1.0, 1.03),
                     (8.6, 8.4, 7.6, 6.2, 6.5, 5.8, 3.9, 3.8, 3.4, 2.3, .9, 0))
    mid = -2.6 * np.clip(h, 0, 1) ** 3 + .7 * np.sin(h * 5) + 1.2 * np.clip(.2 - h, 0, 1)     # a little bowed
    drag = .8 * np.sin(xx * 1.37 + .4) + 1.6 * np.sin(xx * .53 + 1) + .5 * np.sin(xx * 2.9 + 2)    # the hem, dragged ragged by a dry brush
    a = np.clip((half - np.abs(xx - mid)) / 1.7 + .35, 0, 1) * np.clip((drag - yy + 1.5 - .16 * (xx - mid)) / 7. + .35, 0, 1) * np.clip((1.03 - h) * 20, 0, 1)
    folds = .10 * np.sin((xx - mid) * (1.15 - .25 * h) + 1.2 * h) + .06 * np.sin(xx * 2.3 + yy * .12)
    edge = np.clip((-(xx - mid) - half + 2.6) / 2.2, 0, 1)      # light along one side
    c = dk * (1 + folds)[..., None] + C(.12, .115, .10) * (edge * .8)[..., None]
    sl = (slice(y + M - tall - 4, y + M + 6), slice(x + M - 16, x + M + 17))
    B.img[sl] += (c - B.img[sl]) * (a * .84)[..., None]
    B.ht[sl] += (.25 + folds - B.ht[sl]) * a * .8
    for i, u in enumerate((-8, 1, 9)):                      # snow over the hem
        B(x + u, y + 2.5, 10, 2.6, .06 * u / 8, at(gr, x + u, y + 5), .7, 0, .7, i)


def finish(B, rng, st):
    img = np.clip(B.img[M:-M, M:-M], 0, 1); ht = B.ht[M:-M, M:-M]
    r = np.random.default_rng(909)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lum = img @ C(.30, .59, .11)
    # raking light over thick paint and canvas
    weave = (np.sin(xx * 2.1) * np.sin(yy * 2.1)) * .035
    hh = gaussian_filter(ht, .8) + weave * (1 - np.clip(ht, 0, 1))
    gy, gx = np.gradient(hh)
    img = img * (1 + np.clip((-gx - gy) * .55, -.16, .22))[..., None]
    # craquelure
    wx, wy = noise(r, 30, 22, H, W) * 7 + noise(r, 150, 110, H, W) * 3, noise(r, 30, 22, H, W) * 7 + noise(r, 150, 110, H, W) * 3
    P = np.stack([(xx + wx).ravel(), (yy + wy).ravel()], 1)
    crack = np.zeros((H, W), np.float32)
    for n, wd, amt in ((4200, .58, .62), (13000, .50, .50)):
        pts = r.uniform((-20, -20), (W + 20, H + 20), (n, 2)) * (.8, 1)
        d, _ = cKDTree(pts).query(P * np.float32([.8, 1]), k=2)
        e = (d[:, 1] - d[:, 0]).reshape(H, W).astype(np.float32)
        gate = np.clip(noise(r, 16, 12, H, W) * .28 + noise(r, 120, 90, H, W) * .38 + (.50 if n < 5000 else .12), 0, 1)
        crack = np.maximum(crack, np.clip(1 - e / (wd * 2), 0, 1) * gate * amt)
    crack *= .16 + .60 * np.clip(gaussian_filter(lum, 3) * 1.3, 0, 1)
    img = img * (1 - .50 * crack[..., None]) + C(.10, .075, .05) * (crack * .25)[..., None]
    # varnish: brown-gold, thicker in the corners, uneven; grime along the bottom
    cor = np.clip(np.hypot((xx - W * .54) / (W * .62), (yy - H * .52) / (H * .60)) - .55, 0, 1) ** 1.4
    v = np.clip(.34 + .74 * cor + .07 * noise(r, 7, 5, H, W), 0, 1)[..., None]
    img = img * mix(C(1, 1, 1), C(.86, .73, .47), v) + C(.030, .020, .008) * v
    grime = np.clip((yy - H + 90) / 90, 0, 1) ** 2 * (.6 + .3 * noise(r, 5, 30, H, W))
    img = img * (1 - .30 * np.clip(grime, 0, 1))[..., None]
    img = np.clip(img * 1.10, 0, 1) ** .90
    return np.clip(img, 0, 1).astype(np.float64)
