"""The northern lights in tarnished color, standing over a black fjord, with one dark stone on the near shore."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates, zoom

TITLE = 'The Lights Over the Fjord'
FRAME = 'gilded'
VARIANTS = 1

H, W = 1360, 1000
LIGHT, LAND, STONE = 23, 9, 53
FPX = 960.0                 # the lens
HORIZON = 872.0            # where the water meets the far shore
F32 = np.float32


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], F32)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t


def noise(rng, shape, sigma, octaves=1):
    """Soft noise, about -1..1."""
    out = np.zeros(shape, F32)
    amp, tot = 1.0, 0.0
    sy, sx = (sigma, sigma) if np.isscalar(sigma) else sigma
    for _ in range(octaves):
        k = max(1, int(min(sy, sx) / 3))
        small = rng.standard_normal((shape[0] // k + 4, shape[1] // k + 4)).astype(F32)
        small = gaussian_filter(small, (sy / k, sx / k), mode='wrap')
        small /= small.std() + 1e-6
        if k > 1:
            small = zoom(small, k, order=1)
        out += amp * small[:shape[0], :shape[1]]
        tot += amp * amp
        amp *= .5
        sy, sx = max(sy / 2, .6), max(sx / 2, .6)
    return np.clip(out / (2.2 * tot ** .5), -1.3, 1.3)


# ------------------------------------------------------------------ the brush

class Canvas:
    def __init__(self, rng):
        self.rng = rng
        # threads of uneven thickness, a little crooked, never a grid of dots
        warp = gaussian_filter(rng.standard_normal((H, W)).astype(F32), (11, .8))
        weft = gaussian_filter(rng.standard_normal((H, W)).astype(F32), (.8, 11))
        self.weave = (.36 * warp / warp.std() + .26 * weft / weft.std() + .45 * noise(rng, (H, W), 1.2)).astype(F32)
        self.col = np.empty((H, W, 3), F32)
        self.col[:] = rgb('3a3029')
        self.col += self.weave[..., None] * .010
        self.hgt = self.weave * .06
        # hairs of the brush: rows across, long along the stroke
        b = rng.standard_normal((512, 1024)).astype(F32)
        b = gaussian_filter(b, (1.1, 34), mode='wrap')
        b2 = gaussian_filter(rng.standard_normal((512, 1024)).astype(F32), (4.0, 60), mode='wrap')
        b = b / b.std() + .7 * b2 / b2.std()
        r = np.argsort(np.argsort(b.ravel())).reshape(b.shape)
        self.hair = (r / r.size).astype(F32)

    def stroke(self, x, y, ang, length, width, cols, alpha=.9, dry=.2, dry_end=.7, bend=0.0,
               load=.5, head=.06, tail=.25, grain=.12, clip=None, tipw=.5, slim=0.):
        """One stroke from (x, y) along ang. cols: (3,) or (n, 3) from start to end."""
        ca, sa = np.cos(ang), np.sin(ang)
        x1, y1 = x + ca * length, y + sa * length
        m = width * .70 + abs(bend) + 1
        ix0, ix1 = int(max(0, min(x, x1) - m)), int(min(W, max(x, x1) + m + 1))
        iy0, iy1 = int(max(0, min(y, y1) - m)), int(min(H, max(y, y1) + m + 1))
        if ix1 - ix0 < 1 or iy1 - iy0 < 1:
            return
        dx = np.arange(ix0, ix1, dtype=F32)[None, :] - F32(x)
        dy = np.arange(iy0, iy1, dtype=F32)[:, None] - F32(y)
        ul = dx * F32(ca) + dy * F32(sa)
        vl = dy * F32(ca) - dx * F32(sa)
        u = ul / F32(length)
        if bend:
            vl = vl - F32(4 * bend) * u * (1 - u)
        v = vl * F32(2 / width)
        if slim:
            v = v / np.maximum(np.clip(4 * u * (1 - u), 0, 1) ** F32(slim), .02)
        ins = (u > 0) & (u < 1) & (np.abs(v) < 1.36)
        if not ins.any():
            return
        o1, o2 = self.rng.integers(0, 512), self.rng.integers(0, 1024)
        row = vl + F32(256 + o1)
        lo = np.floor(row)
        f = row - lo
        lo, along = lo.astype(np.int32), ((ul + o2).astype(np.int32)) & 1023
        hair = self.hair[lo & 511, along] * (1 - f) + self.hair[(lo + 1) & 511, along] * f          # no hair ends in a step
        d = F32(dry) + F32(dry_end - dry) * np.clip(u, 0, 1)
        wv = self.weave[iy0:iy1, ix0:ix1]
        cover = np.clip((hair + F32(grain) * wv - d) * 5 + .5, 0, 1)
        edge = np.clip((1.05 - np.abs(v) + (hair - .5) * .5) * F32(max(width, 3) * .35), 0, 1)
        tip = F32(length / max(width, 1)) * u - .38 * v * v - np.abs(hair - .5) * F32(tipw)
        ends = np.clip(u / F32(head) + (hair - .5), 0, 1) * np.clip((1 - u) / F32(tail) + (hair - .5) * .8, 0, 1)
        ends = ends * np.clip(tip * F32(max(width, 3) * .4), 0, 1)
        a = (cover * edge * ends * ins * F32(alpha)).astype(F32)
        if clip is not None:
            a = a * clip[iy0:iy1, ix0:ix1]
        cols = np.asarray(cols, F32)
        if cols.ndim == 1:
            c = cols
        else:
            p = np.clip(u, 0, .9999) * (len(cols) - 1)
            i = p.astype(np.int32)
            f = (p - i)[..., None]
            c = cols[i] * (1 - f) + cols[np.minimum(i + 1, len(cols) - 1)] * f
        c = c * (1 + (hair[..., None] - .5) * F32(.16))
        box = self.col[iy0:iy1, ix0:ix1]
        aa = a[..., None]
        box += (c - box) * aa
        hb = self.hgt[iy0:iy1, ix0:ix1]
        ridge = .35 * np.clip(np.abs(v) * 1.6 - .7, 0, 1)
        hb += ((hair * .8 + ridge) * F32(load) + hb * .35 - hb) * a


# ------------------------------------------------------------------ the land, looked at through a little terrain

def land(rng):
    """Raycast a snow-covered fjord: returns depth, color study, the way each slope falls on the canvas."""
    n = 900
    xs = np.linspace(-5200, 5200, n)
    zs = np.linspace(500, 15000, n)
    X, Z = np.meshgrid(xs, zs)
    rid = np.zeros((n, n))
    amp, s = 1.0, 60.0
    for _ in range(6):
        r = noise(rng, (n, n), s)
        rid += amp * (1 - np.abs(r) * 2.0)
        amp *= .52
        s *= .5
    warp = noise(rng, (n, n), 50, 3) * 260
    warp2 = noise(rng, (n, n), 50, 3) * 260
    h = np.full((n, n), -60.0)
    # x, z, height, radius across, radius deep, sharpness
    for px, pz, ph, rx, rz, k in (
            (-1500, 2700, 1130, 1390, 2300, 1.25), (-900, 3900, 560, 900, 1500, 1.3),
            (2350, 4700, 1330, 1900, 2700, 1.2), (1500, 6200, 760, 1150, 1700, 1.3),
            (-1900, 8200, 1250, 2300, 2300, 1.2), (900, 12500, 900, 1900, 1500, 1.15),
            (-500, 13500, 760, 2400, 1500, 1.2), (3600, 9500, 1500, 2500, 2500, 1.2)):
        r = np.hypot((X + warp - px) / rx, (Z + warp2 - pz) / rz)
        m = ph * (1.12 - np.clip(r, 0, 1.2) ** (1 / k)) / 1.12
        m = np.where(m > 0, m * (.72 + .30 * rid), m * 1.5)
        h = np.maximum(h, m)
    gz, gx = np.gradient(h, zs[1] - zs[0], xs[1] - xs[0])
    fpx, cam = 960.0, 14.0
    zz = 700.0 * 1.0042 ** np.arange(727)
    col = np.arange(W)
    X2 = (col[None, :] - W * .5) * zz[:, None] / fpx
    iz2 = np.broadcast_to(((zz - 500) / 14500 * (n - 1))[:, None], X2.shape)
    hh2 = map_coordinates(h, [iz2, (X2 + 5200) / 10400 * (n - 1)], order=1, mode='nearest')
    y2 = np.where(hh2 > 0, HORIZON - fpx * (hh2 - cam) / zz[:, None], 9999.0)
    top = np.minimum.accumulate(y2, 0)                       # skyline so far, going away from us
    foot = HORIZON + fpx * cam / 2000
    hit = np.zeros((H, W), bool)
    depth = np.zeros((H, W), F32)
    rows = np.arange(int(foot) + 1)
    for c in range(W):
        i = np.searchsorted(-top[:, c], -(rows + .5))
        ok = i < len(zz)
        hit[rows[ok], c] = True
        depth[rows[ok], c] = zz[i[ok]]
    wx = (col[None, :] - W * .5) * depth / fpx
    ix = (wx + 5200) / 10400 * (n - 1)
    iz = (depth - 500) / 14500 * (n - 1)
    nx = -map_coordinates(gx, [iz, ix], order=1, mode='nearest')
    nz = -map_coordinates(gz, [iz, ix], order=1, mode='nearest')
    hh = map_coordinates(h, [iz, ix], order=1, mode='nearest')
    ln = np.sqrt(nx * nx + nz * nz + 1)
    N = np.stack([nx / ln, 1 / ln, nz / ln], -1)
    # the light hangs in the gap, high up and a little beyond
    L = np.stack([250 - wx, 3600 - hh, 4600 - depth], -1)
    L /= np.linalg.norm(L, axis=-1, keepdims=True)
    lam = np.clip((N * L).sum(-1), 0, 1)
    # the great curtain stands over the near shoulder too: a dim light from above and from the right
    S = np.array([.62, .74, -.26])
    over = np.clip((N * S).sum(-1), 0, 1)
    snow = N[..., 1] + .13 * noise(rng, (H, W), 7, 3) + .10 * smooth(500, 0, hh) - .02
    # snow lies on the ledges, which run a little aslant through all the rock
    bed = hh / 74.0 + wx / 420.0 + .75 * noise(rng, (H, W), (24, 70), 3)
    ledge = smooth(.52, .80, .5 + .5 * np.sin(bed * 2 * np.pi)) * smooth(-.5, .5, noise(rng, (H, W), (16, 44), 2) + .15)
    snow = smooth(.66, .84, snow + .30 * ledge * smooth(3900, 2600, depth))
    far = smooth(2500, 14000, depth)
    # downhill, as it falls on the canvas
    sx = nx * fpx / np.maximum(depth, 1)
    drop = (nx * nx + nz * nz)
    vx = sx - nz * (np.arange(W)[None, :] - W * .5) / np.maximum(depth, 1)
    vy = fpx * drop / np.maximum(depth, 1)
    ang = np.arctan2(vy + 1e-4, vx)
    return hit, depth, lam, over, snow, far, ang, hh


# ------------------------------------------------------------------ the light

def spline(pts, n):
    """Catmull-Rom through rows of numbers."""
    p = np.asarray(pts, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, len(pts) - 1 - 1e-6, n)
    i = t.astype(int)
    f = (t - i)[:, None]
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


ZENITH = (400.0, -1000.0)               # every ray leans toward this one place, far above the picture

# Each band of light is a curtain. Its lower edge is given as it lies on the canvas (x, y, strength), from the
# farthest fold to the nearest; from that the depth follows, and all else hangs from it.
HEM = HORIZON + 30.0                    # the height to which the lower edge sinks, if you go far enough
BANDS = (
    (((548, 868, .0), (556, 846, .8), (606, 826, 1.0), (640, 808, 1.0), (590, 794, .95), (508, 772, .95), (500, 752, .8),
      (580, 730, .8), (690, 712, .95), (742, 690, 1.05), (690, 664, .95), (560, 650, 1.0), (400, 642, 1.05), (262, 622, 1.05),
      (222, 590, .95), (300, 548, .80), (398, 506, .85), (404, 472, .95), (318, 440, .95), (170, 412, .95), (10, 384, .90),
      (-160, 350, .70)), 1.0, 2.7),
    (((1130, 742, .0), (1010, 728, .5), (926, 706, .75), (868, 676, .80), (850, 650, .75), (900, 628, .75), (985, 600, .50),
      (1060, 570, .30), (1120, 520, .2)), .60, 2.3),
)


def wander(rng, n, k):
    r = gaussian_filter1d(rng.standard_normal(n), k, mode='nearest')
    return r / r.std()


def light(rng):
    """All the light there is, ray by ray: the green body, the violet lower edge, the tired red far up."""
    parts = [np.zeros(H * W) for _ in range(3)]
    for pts, power, tall in BANDS:
        n = 16000
        c = spline(pts, n)
        z = FPX / np.maximum(HEM - c[:, 1], 6)
        x = (c[:, 0] - W * .5) / FPX * z
        s = np.clip(c[:, 2], 0, 1.3)
        x = x + (wander(rng, n, 130) * .012 + wander(rng, n, 380) * .022) * z ** .8          # small pleats in the great ones
        z = z * (1 + .010 * wander(rng, n, 150) + .014 * wander(rng, n, 430))
        run = np.hypot(np.gradient(x), np.gradient(z))
        ray = np.exp(.26 * wander(rng, n, 480) + .30 * wander(rng, n, 120) + .30 * wander(rng, n, 34) + .20 * wander(rng, n, 10))
        ray = ray / ray.mean()
        high = tall * np.exp(.24 * wander(rng, n, 640) + .22 * wander(rng, n, 90) + .16 * wander(rng, n, 24))
        low = 1 + .022 * wander(rng, n, 800) + .012 * wander(rng, n, 150) + .007 * wander(rng, n, 30)
        x0, y0 = W * .5 + FPX * x / z, HEM - FPX * low / z
        ln = FPX / z * high * .62 * (1 - .25 * smooth(3, 1.2, z))
        w = power * s * ray * run * FPX / z ** .9
        q = np.linspace(-.12, 1, 270)[None]                                   # along the ray, from under the edge to its tip
        soft = np.clip(ln * .055, 9, 30)[:, None]
        up = q * ln[:, None]
        glow = np.where(q < 0, np.exp(-(up / soft) ** 2), np.exp(-q * 1.9) * (1 - smooth(.42, 1, q))) * (1 + .8 * np.exp(-(up / (soft * 2.6)) ** 2))
        y = y0[:, None] - up
        x = x0[:, None] + (ZENITH[0] - x0[:, None]) * up / (y0[:, None] - ZENITH[1])
        ok = (x >= 0) & (x < W - 1) & (y >= 0) & (y < H - 1)
        k = ((w * ln / 270)[:, None] * glow)[ok]
        xi, yi = x[ok].astype(int), y[ok].astype(int)
        f = x[ok] - xi
        q, up, soft = (np.broadcast_to(a, x.shape)[ok] for a in (q, up, soft))
        edge = np.exp(-((up + soft * .75) / (soft * .95)) ** 2)
        for a, b in ((0, k * (1 - f)), (1, k * f)):
            i = yi * W + xi + a
            for part, share in zip(parts, (1 - .75 * edge, edge, smooth(.28, .85, q))):
                part += np.bincount(i, b * share, H * W)
    return [gaussian_filter(p.reshape(H, W), (6, 1.7)).astype(F32) for p in parts]


# old greens, old violets, and what a green turns to when it dies
G_HOT = rgb('d3dec4')
G_PALE = rgb('acbd9f')
G_MID = rgb('708d7b')
G_DEEP = rgb('3e5a56')
V_PALE = rgb('9a8794')
V_MID = rgb('66566d')
V_DEEP = rgb('41384f')
RUST = rgb('4b3a38')
NIGHT = rgb('222c40')
NIGHT_UP = rgb('1a2133')
NIGHT_LOW = rgb('3a4850')


def paint(variant=0):
    rng = np.random.default_rng(1719)
    cv = Canvas(rng)
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    g, hem, high = light(np.random.default_rng(LIGHT))
    s = np.percentile(g, 98.5)
    g, hem, high = g / s, hem / s, high / s
    veil = gaussian_filter(g, 46)                                              # the thin light that hangs between the rays
    rng = np.random.default_rng(11)
    # ---- study of the sky
    k = smooth(0, HORIZON, yy)[..., None]
    sky = mix(NIGHT_UP, NIGHT, smooth(0, .6, k))
    sky = mix(sky, NIGHT_LOW, smooth(.55, 1.0, k) * .75)
    sky *= (1 + .12 * noise(rng, (H, W), 45, 3))[..., None]
    sky = mix(sky, G_DEEP, np.clip(veil * 1.15, 0, .72)[..., None])
    body = 1 - np.exp(-(g + .25 * veil) * 1.55)
    aur = mix(G_DEEP, G_MID, smooth(.10, .50, body)[..., None])
    aur = mix(aur, G_PALE, smooth(.42, .80, body)[..., None])
    aur = mix(aur, G_HOT, smooth(.76, .97, body)[..., None] * .9)
    aur = mix(aur, mix(RUST, V_MID, .35), np.clip(1.5 * high / (g + .12), 0, .72)[..., None])
    full = mix(sky, aur, smooth(.0, .52, body)[..., None])
    share = gaussian_filter(smooth(.02, .72, hem / (.52 * g + hem + .05)), (8, 5))                 # lost where other light stands behind it
    vio = (1 - np.exp(-gaussian_filter(hem, (7, 3)) * 2.9)) * share
    full = mix(full, mix(V_DEEP, mix(V_MID, V_PALE, smooth(.45, .95, vio)[..., None]), smooth(.05, .5, vio)[..., None]),
               (smooth(.0, .66, vio) * .80)[..., None])
    lit = np.clip(body + vio, 0, 1)

    def pick(study, x, y, jig=.05):
        c = study[int(np.clip(y, 0, H - 1)), int(np.clip(x, 0, W - 1))]
        return np.clip(c * (1 + rng.normal(0, jig)) + rng.normal(0, jig * .22, 3), 0, 1)

    # ---- sky, laid in broad and crossed, dark first
    for n, w0, w1, al in ((900, 50, 95, .75), (2200, 22, 50, .6)):
        for _ in range(n):
            x, y = rng.uniform(-30, W + 30), rng.uniform(-30, HORIZON + 40)
            a = -.42 + .5 * np.sin(x * .004 + 1.1) * np.cos(y * .005) + rng.normal(0, .13)      # one arm, one way of moving it
            ln = rng.uniform(70, 190)
            cv.stroke(x - np.cos(a) * ln / 2, y - np.sin(a) * ln / 2, a, ln, rng.uniform(w0, w1),
                      pick(sky, x, y, .055), al * .9, .12, .5, rng.normal(0, 9), .14)

    # ---- the light: first a thin scumble rubbed in with a cloth, then pulled along the rays, broad and thin to narrow and thick
    rng = np.random.default_rng(LIGHT)
    cv.col[:] = mix(cv.col, gaussian_filter(full, (9, 5, 0)), (.62 * smooth(.02, .5, lit))[..., None])
    way = np.arctan2(ZENITH[1] - yy, ZENITH[0] - xx) + .035 * noise(rng, (H, W), 60, 2)
    sweep = np.cumsum(np.maximum(lit[:880:2, ::2], 0).ravel().astype(np.float64) ** 1.1)

    def pull(n, width, length, alpha, dry, dry_end, load, jig, off=0., gain=1.0, where=None):
        cum = sweep if where is None else np.cumsum(where[:880:2, ::2].ravel().astype(np.float64))
        at = np.minimum(np.searchsorted(cum, rng.random(n) * cum[-1]), len(cum) - 1)
        for j in at:
            y, x = (j // (W // 2)) * 2 + rng.random() * 2, (j % (W // 2)) * 2 + rng.random() * 2
            a = way[int(min(y, H - 1)), int(min(x, W - 1))] + rng.normal(0, .016)
            ln = length[0] * (length[1] / length[0]) ** rng.random()
            wd = width[0] * (width[1] / width[0]) ** rng.random()
            ca, sa = np.cos(a), np.sin(a)
            x0, y0 = x - ca * ln * .45, y - sa * ln * .45
            e = rng.normal(0, off)
            t = np.linspace(.03, .97, 9)
            ix = np.clip(x0 + e + ca * ln * t, 0, W - 1).astype(int)
            iy = np.clip(y0 + sa * ln * t, 0, H - 1).astype(int)
            cols = full[iy, ix] * gain * (1 + rng.normal(0, jig)) + rng.normal(0, jig * .16, 3)
            cv.stroke(x0, y0, a, ln, wd, np.clip(cols, 0, 1), alpha * rng.uniform(.6, 1.0), dry, dry_end, rng.normal(0, 3), load,
                      .34, .55, .13, None, 1.6, .30)

    pull(420, (34, 90), (150, 420), .52, .04, .55, .25, .05, 2)
    pull(1000, (12, 40), (90, 340), .60, .08, .65, .45, .06, 2)
    pull(1500, (5, 16), (50, 240), .60, .12, .70, .70, .06, 1)
    pull(900, (2.5, 6), (40, 200), .55, .22, .85, .80, .07, 1)
    top = smooth(.70, .97, body) * smooth(.5, .1, vio)
    pull(420, (5, 20), (40, 190), .74, .05, .80, 1.35, .04, 0, 1.06, top)          # the thick paint, where the folds turn
    pull(330, (4, 15), (22, 80), .55, .12, .80, .70, .07, 0, 1.05, vio ** 2 * lit)
    cv.col[:] = mix(cv.col, full, (.20 * smooth(.05, .5, lit))[..., None])          # and one thin glaze to hold it together

    rng = np.random.default_rng(5)
    # stars: a few touches of dry paint where the light is thin
    for _ in range(170):
        x, y = rng.uniform(0, W), rng.uniform(0, 760)
        gi = g[int(y), int(x)]
        if rng.random() < gi * 1.6 + .25:
            continue
        s = .8 + 1.5 * rng.random() ** 3
        dab(cv, x, y, s, mix(rgb('8f9188'), rgb('d8d0b0'), rng.random()), rng.uniform(.35, .9))

    # ---- the land
    rng = np.random.default_rng(LAND)
    hit, depth, lam, over, snow, far, ang, hh = land(rng)
    near_l = smooth(3600, 2300, depth) * smooth(430, 150, xx)
    lam = np.maximum(lam, (near_l * smooth(.18, .92, over) * .86))
    lit = smooth(.30, .97, lam)[..., None]
    sn = mix(rgb('28324a'), rgb('8b9b90'), lit)
    sn = mix(sn, rgb('c2c8b2'), smooth(.84, 1.0, lam)[..., None] * .55)
    rk = mix(rgb('1a1c26'), rgb('43433f'), lit)
    lnd = mix(rk, sn, snow[..., None])
    lnd = mix(lnd, rgb('55686a'), (far * .62)[..., None])
    lnd *= mix(.30, 1.0, smooth(-60, 400, hh))[..., None]        # the feet go dark
    lnd = mix(lnd, lnd * np.array([.74, .84, .86], F32), near_l[..., None])                       # and the near shoulder is dimmer
    sky_line = hit & ~np.roll(hit, 9, 0)                                      # a thin green edge where it stands against the light
    lnd = mix(lnd, rgb('87a08c'), (gaussian_filter(sky_line.astype(F32), 2.2) * (.25 + .75 * snow) * smooth(520, 160, xx) * .75).clip(0, 1)[..., None])
    gap = np.exp(-((xx - 575) / 190) ** 2 - ((yy - 800) / 90) ** 2)
    lnd *= (1 + .30 * gap)[..., None]
    pts = np.argwhere(hit)
    firm = np.clip(gaussian_filter(hit.astype(F32), 2.0) * 1.7, 0, 1)

    def slopes(n, w, l, al, dry, load, jig):
        sel = pts[rng.integers(0, len(pts), n)]
        sel = sel[np.argsort(-depth[sel[:, 0], sel[:, 1]] + rng.normal(0, 200, n))]
        for y, x in sel:
            f = 1 - .55 * far[y, x]
            a = ang[y, x] + rng.normal(0, .13)
            ln = rng.uniform(*l) * f
            cv.stroke(x - np.cos(a) * ln * .3, y - np.sin(a) * ln * .3, a, ln, rng.uniform(*w) * f,
                      pick(lnd, x, y, jig), al, dry, .7, rng.normal(0, 2), load, clip=firm)
    slopes(2600, (14, 26), (26, 60), .85, .05, .3, .05)
    slopes(6500, (6, 13), (14, 38), .85, .10, .5, .05)
    slopes(5200, (2.5, 5), (7, 20), .80, .15, .7, .07)

    rng = np.random.default_rng(31)
    # ---- the water: every small slope of it shows another piece of the sky, so the light is drawn out downward and broken level
    now = gaussian_filter(cv.col, (2.0, 1.6, 0))
    now = mix(now, gaussian_filter(cv.col, (9, 12, 0)), smooth(HORIZON - 20, HORIZON - 200, yy)[..., None] * .7)
    y0 = int(HORIZON) - 2
    wy = np.arange(y0, H)
    dn = np.maximum(wy - HORIZON, .8)[:, None]
    dist = FPX * 14.0 / dn                                                     # meters from the eye
    wx = (np.arange(W)[None] - W * .5) * dist / FPX
    a, b = [noise(rng, (512, 512), (3.0, 9.0), 3) for _ in range(2)]
    broad = noise(rng, (512, 512), (22, 40), 2)

    def look(t, u, v):
        return map_coordinates(t, [np.mod(v, 510), np.mod(u, 510)], order=1, mode='wrap')
    gust = smooth(-.55, .75, look(broad, wx * 1.1 + 40, np.broadcast_to(dist, wx.shape) * .42 + 9))      # still places and ruffled ones
    foot = dist * dist / (FPX * 14.0)                                          # how much water one row of the canvas covers
    bow = 5.0 * look(broad, wx * 2.3 + 11, np.broadcast_to(dist, wx.shape) * 1.1 + 70)         # no crest runs quite straight
    near_ = mix(.35, 1.25, smooth(90, 45, dist))
    refl, many = np.zeros((len(wy), W, 3), F32), 12
    for i in range(many):
        z = dist + foot * rng.uniform(-.7, .7, wx.shape)
        sl = .95 * look(a, wx * .50 + 100 + bow, z * 2.3 + .8 * bow) + near_ * look(b, wx * 1.3 - bow, z * 6.5 + .6 * bow) + rng.normal(0, .34, wx.shape)
        lift = 2 * FPX * sl * mix(.006, .021, gust) * mix(.35, 1, smooth(0, 60, dn))
        sy = np.clip(HORIZON - 3 - dn + lift, 0, HORIZON - 4)
        side = .9 * look(b, wx * .8 + 77 + bow, z * 4.0) + near_ * .8 * look(a, wx * 1.2 + 33, z * 9.0) + rng.normal(0, .5, wx.shape)
        sx = np.arange(W)[None] + side * mix(5, 15, smooth(0, 300, dn)) * mix(.4, 1, gust)
        for q in range(3):
            refl[..., q] += map_coordinates(now[..., q], [sy, np.clip(sx, 0, W - 1)], order=1)
    refl /= many
    lum = refl.mean(-1, keepdims=True)
    deep = rgb('101a28')
    refl = refl * mix(np.array([.62, .70, .77], F32), np.array([1.02, 1.09, 1.04], F32), smooth(.16, .44, lum))
    refl = mix(refl, deep, (mix(.10, .28, smooth(0, 320, dn)))[..., None])
    refl = refl * (1 + .10 * (gust - .5) * smooth(0, 80, dn))[..., None]
    ref_full = np.zeros((H, W, 3), F32)
    ref_full[wy] = gaussian_filter(refl, (1.4, 1.2, 0))
    ref_full[:y0] = ref_full[y0 + 3]
    cv.col[wy] = mix(cv.col[wy], ref_full[wy], .72)
    cv.hgt[wy] *= .3
    drawn = gaussian_filter(ref_full, (9, 2.5, 0))

    def across(study, x, y, a, ln, n=7):
        t = np.linspace(.03, .97, n)
        return study[np.clip(y + np.sin(a) * ln * t, y0 + 4, H - 1).astype(int), np.clip(x + np.cos(a) * ln * t, 0, W - 1).astype(int)]
    for n, w, l, al in ((110, (16, 40), (60, 160), .26), (260, (7, 16), (50, 130), .24)):          # drawn down, wet
        for _ in range(n):
            x, y = rng.uniform(0, W), HORIZON + rng.random() ** .8 * 420
            ln = rng.uniform(*l) * mix(.4, 1, float(smooth(0, 150, y - HORIZON)))
            a, top_ = np.pi / 2 + rng.normal(0, .02), max(HORIZON + 3, y - ln / 2)
            cv.stroke(x, top_, a, ln, rng.uniform(*w), across(drawn, x, top_, a, ln) * (1 + rng.normal(0, .035)), al, .05, .5,
                      rng.normal(0, 2), .25, .35, .5, .12, None, 1.6, .35)
    for n, thick_, al, wide, tell in ((3000, (1.5, 3.8), .55, (14, 130), .06), (190, (1.8, 4.2), .50, (90, 460), .10)):   # and wiped level, here and there
        for _ in range(n):
            q = rng.random() ** 1.1
            y = HORIZON + 5 + q * 390
            ln = wide[0] * (wide[1] / wide[0]) ** (rng.random() ** 1.3) * mix(.45, 1.25, q)
            x = rng.uniform(-40, W) - ln / 2
            xi = int(np.clip(x + ln / 2, 0, W - 1))
            if rng.random() > .10 + .90 * gust[min(int(y) - y0, len(wy) - 1), xi]:
                continue
            a = rng.normal(0, .009)
            c = across(ref_full, x, y + rng.normal(0, 4 + 12 * q), a, ln) * (1 + rng.normal(.03, tell))
            cv.stroke(x, y, a, ln, rng.uniform(*thick_) * mix(.5, 1.2, q), np.clip(c, 0, 1), al * rng.uniform(.4, 1), .10, .55,
                      rng.normal(0, 1.4), .3, .40, .50, .15, None, .8, 1.0)
    # a thread of light where water meets land
    for _ in range(120):
        x = rng.uniform(-20, W)
        ln = 9 * 12 ** rng.random()
        near_gap = np.exp(-((x + ln / 2 - 590) / 210) ** 2)
        cv.stroke(x, HORIZON + rng.normal(3, 2.0), rng.normal(0, .012), ln, rng.uniform(1.5, 3.6),
                  mix(rgb('2f3c45'), rgb('84958a'), rng.random() * (.25 + .75 * near_gap)), .55, .2, .8, 0, .5, .3, .5, .12, None, .5, .6)

    rng = np.random.default_rng(41)
    # ---- the near shore
    xs = np.arange(W)
    bank = spline([(0, 1172), (150, 1196), (330, 1232), (500, 1246), (640, 1226), (760, 1218), (880, 1196), (1001, 1168)], W)[:, 1]
    bank = bank + gaussian_filter(rng.standard_normal(W), 24) * 34 + gaussian_filter(rng.standard_normal(W), 7) * 5
    lump = noise(rng, (H, W), (16, 60), 3)
    into = (yy - bank[None, :])
    lee = .46 + .54 * np.exp(-((xx - 500) / 330) ** 2)                 # the crest is lit where the water is
    near = mix(mix(rgb('2c3643'), rgb('61736f'), lee[..., None]), rgb('2d3b45'), smooth(0, 150, into + lump * 30)[..., None])
    near = mix(near, rgb('8fa08e'), (smooth(26, 2, np.abs(into - 6)) * (.45 + .4 * lump) * lee)[..., None].clip(0, 1))
    near = mix(near, rgb('75877f'), (smooth(.25, .9, lump) * .6 * smooth(130, 20, into) * lee)[..., None])
    near = mix(near, rgb('1c2027'), (smooth(.35, .8, -lump) * .55)[..., None])
    # the wind has combed it into low ridges, and each one has a pale back and a blue front
    run = into + (xx - 500) * .10 + 16 * noise(rng, (H, W), 60, 2) + 7 * noise(rng, (H, W), (12, 40), 2)
    per = 30 + .22 * np.clip(into, 0, 200)
    ph = run / per
    fade = smooth(12, 40, into) * (.55 + .45 * noise(rng, (H, W), 70, 2))
    near = mix(near, rgb('93a593'), (np.clip(np.cos(ph * 2 * np.pi), 0, 1) ** 3 * .62 * fade * lee).clip(0, 1)[..., None])
    near = mix(near, rgb('1b2431'), (np.clip(np.cos(ph * 2 * np.pi + 2.2), 0, 1) ** 2 * .62 * fade).clip(0, 1)[..., None])
    sh = smooth(1.15, .55, np.abs(xx - 642 - .10 * (yy - 1250)) / (70 + .55 * np.maximum(yy - 1240, 0))) * smooth(1236, 1262, yy) * smooth(1420, 1290, yy)
    near = mix(near, rgb('1c2530'), (sh * .8)[..., None])                 # the light is behind the stone, and its shadow comes toward us
    for n, w, l in ((900, (16, 34), (50, 130)), (2400, (5, 14), (25, 80)), (1800, (2, 5), (10, 45))):
        for _ in range(n):
            x = rng.uniform(-20, W + 20)
            xi = int(np.clip(x, 0, W - 1))
            y = bank[xi] + 2 + rng.random() ** 1.2 * (H - bank[xi] + 10)
            sl = np.gradient(bank)[xi]
            a = np.arctan(sl) * .8 + rng.normal(0, .065)
            wd = rng.uniform(*w)
            y = max(y, bank[xi] + wd * .45)
            ln = rng.uniform(*l) * (.45 + .55 * smooth(0, 40, y - bank[xi]))
            cv.stroke(x - ln / 2, y - ln / 2 * np.sin(a), a, ln, wd, pick(near, x, y, .07), .85, .05, .55,
                      rng.normal(0, 3), .5, .2, .35)

    stone(cv, np.random.default_rng(STONE))
    rng = np.random.default_rng(77)
    # what is left of last summer: dry grass, standing out of the snow
    for gx, gn, gh in ((388, 24, 1.12), (442, 13, .74), (322, 9, .6), (822, 9, .62), (872, 17, .95), (934, 9, .6)):
        gy = bank[int(gx)] + rng.uniform(10, 26)
        for _ in range(gn):
            x, le = gx + rng.normal(0, 15), gh * rng.uniform(34, 104)
            a = -np.pi / 2 + rng.normal(.17, .17)
            c = mix(rgb('221d1c'), rgb('4c4536'), rng.random() ** 1.8)
            cv.stroke(x, gy + rng.uniform(-3, 9), a, le, rng.uniform(2.4, 4.4), c, .95, .0, .55, rng.uniform(-9, 3), .6, .05, .6, .05)
            if le > 58 and rng.random() < .7:                        # a seed head, bent over
                xe, ye = x + np.cos(a) * le * .93, gy + np.sin(a) * le * .93
                for i in range(4):
                    cv.stroke(xe - i * np.cos(a) * 5, ye - i * np.sin(a) * 5, a + rng.normal(.55, .35), rng.uniform(8, 15), 2.6, mix(c, rgb('6d6146'), .5), .8, .1, .6, 1, .7)
        for _ in range(12):
            cv.stroke(gx + rng.normal(-14, 20), gy + rng.uniform(0, 12), rng.normal(0, .15), rng.uniform(14, 40), rng.uniform(3, 7),
                      mix(rgb('45535a'), rgb('8c9c8d'), rng.random() * lee[int(gy), gx]), .8, .1, .6, 1, .6)
    rng = np.random.default_rng(61)
    return finish(cv, rng, yy, xx)


def dab(cv, x, y, s, c, al):
    x0, y0 = int(x) - 9, int(y) - 9
    if x0 < 0 or y0 < 0 or x0 + 19 > W or y0 + 19 > H:
        return
    yy, xx = np.mgrid[y0:y0 + 19, x0:x0 + 19]
    a = (np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (2 * s * s)) ** 1.5) * al)[..., None].astype(F32)
    cv.col[y0:y0 + 19, x0:x0 + 19] = mix(cv.col[y0:y0 + 19, x0:x0 + 19], c, a)
    cv.hgt[y0:y0 + 19, x0:x0 + 19] += a[..., 0] * .8


def stone(cv, rng):
    """One tall stone, leaning a little, dark against the pale water."""
    by, cx, top = 1262.0, 642.0, 330
    hs = np.arange(top + 1)
    q = top / 305.0
    l = [(0, -68), (40, -65), (84, -58), (130, -61), (176, -57), (222, -60), (262, -54), (290, -50), (300, -47), (305, -40)]
    e = [(0, -46), (60, -40), (120, -46), (180, -38), (230, -43), (270, -36), (305, -34)]               # where the two faces meet
    k = [(0, 66), (46, 63), (100, 55), (140, 60), (176, 55), (206, 57), (222, 52), (236, 36), (258, 12), (280, -12), (305, -36)]
    rough = gaussian_filter(rng.standard_normal((3, top + 1)), (0, 5)) * np.array([[5], [9], [6]])
    lx, ex, rx = (np.interp(hs, [a * q for a, _ in v], [b * 1.04 for _, b in v]) + rough[i] - hs * .045
                  for i, v in enumerate((l, e, k)))
    yy, xx = np.mgrid[0:H, 0:W].astype(F32)
    up = np.clip(by - yy, 0, top).astype(int)
    fray = noise(rng, (H, W), 4, 2) * 1.6
    body = np.clip(np.minimum(xx - cx - lx[up], rx[up] - xx + cx) + fray, 0, 1.6) / 1.6
    body = (body * (yy > by - top + 1) * (yy < by + 14)).astype(F32)
    body = gaussian_filter(body, .8)
    face = noise(rng, (top + 20, 200), (34, 12), 3)
    chip = noise(rng, (top + 20, 200), (10, 18), 2)
    inside = body[..., None] * .92
    cv.col[:] = mix(cv.col, rgb('1b1d25'), inside)
    for n, w, ln in ((380, (14, 26), (40, 110)), (900, (6, 13), (20, 70)), (900, (2, 6), (10, 40))):
        for _ in range(n):
            h = int(rng.uniform(0, top - 2))
            u = rng.random()
            x = cx + mix(lx[h], rx[h], u)
            f = face[h, int(u * 199)] + .7 * chip[h, int(u * 199)]
            left = x - cx < ex[h]
            wd = rng.uniform(*w)
            if left:
                wd = min(wd, 10)
                c = mix(rgb('1d252c'), rgb('3d4a48'), np.clip(.26 + f * .60 + h / 900, 0, 1))
            else:
                c = mix(rgb('14161e'), rgb('2d2d2e'), np.clip(.36 + f * .6, 0, 1))
                c = mix(c, rgb('37424a'), smooth(.88, 1.0, u) * .5)
            c = c * mix(.78, 1.0, smooth(0, 100, h))
            le = rng.uniform(*ln)
            a = -np.pi / 2 - .045 + (rng.normal(0, .06) if rng.random() < .85 else rng.normal(.55, .25))
            cv.stroke(x, by - h + le * .5, a, le, wd, c * (1 + rng.normal(0, .08)), .9, .03, .45, rng.normal(0, 1.2), .7,
                      .15, .3, .08, body)
    for _ in range(60):                                          # the arris catches the light, here and there
        h = int(rng.uniform(40, top - 6))
        if face[h, 60] < 0:
            continue
        cv.stroke(cx + ex[h] + rng.normal(0, 1.5), by - h, -np.pi / 2 - .045 + rng.normal(0, .06), rng.uniform(8, 30),
                  rng.uniform(1.5, 4), mix(rgb('66766e'), rgb('a3ae98'), rng.random()), .55, .25, .9, 0, .9, .2, .4, .1, body)
    for _ in range(80):                                          # old snow lies along the break
        t = rng.random()
        h = int(np.interp(t, [0, 1], [top - 4, 236 * q]))
        x = cx + rx[h] - rng.uniform(0, 7)
        cv.stroke(x - 7, by - h - 3, .80 + rng.normal(0, .22), rng.uniform(9, 20), rng.uniform(3, 7),
                  mix(rgb('5f6f6e'), rgb('a9b3a0'), rng.random()), .8, .08, .6, 0, .9, .2, .35, .1)
    crack = spline([(cx + 58, by - 236), (cx + 40, by - 205), (cx + 34, by - 176), (cx + 12, by - 141), (cx + 6, by - 108), (cx - 16, by - 84)], 40)
    for i in range(38):                                          # one old crack runs down it, aslant
        x, y = crack[i]
        a = np.arctan2(crack[i + 1, 1] - y, crack[i + 1, 0] - x) + rng.normal(0, .10)
        cv.stroke(x + rng.normal(0, .8), y, a, rng.uniform(7, 13), rng.uniform(2.2, 4.2) * (1 - i / 60), rgb('0f1118'), .8, .02, .5, 0, .2, .2, .4, .05, body)
        if rng.random() < .45:
            cv.stroke(x + 3, y + 1, a, rng.uniform(5, 11), 1.8, mix(rgb('3f4b50'), rgb('6c7a74'), rng.random()), .5, .15, .7, 0, .8, .2, .4, .1, body)
    for _ in range(460):                                         # snow blown against its foot
        u = np.clip(rng.normal(0, 78), -170, 170)
        y = by - 15 * np.exp(-((u + 8) / 60) ** 2) + rng.uniform(-3, 34)
        c = mix(rgb('36424d'), rgb('87978d'), np.clip(rng.random() * 1.1 - (y - by) * .024 - .25 * (u > 0), 0, 1))
        cv.stroke(cx + u - 18, y, u * .0030 + rng.normal(0, .08), rng.uniform(16, 46), rng.uniform(3, 10), c, .8, .10, .6,
                  rng.normal(0, 2), .7, .2, .4, .1)


# ------------------------------------------------------------------ three hundred years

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


def finish(cv, rng, yy, xx):
    col, hgt = cv.col, cv.hgt
    # raking light over the thick paint
    gy, gx = np.gradient(gaussian_filter(hgt, .7))
    rel = np.clip(-(gx * .6 + gy * .8), -.5, .5)
    lum = col.mean(-1)
    col = col * (1 + (rel * (.55 + .7 * lum))[..., None]) + (np.clip(rel - .08, 0, 1) * .10)[..., None]
    col = col * (1 + .09 * smooth(.42, .62, lum))[..., None]
    # cracks: a few that run far and many that do not, plainest where the paint is thick and light
    lum = gaussian_filter(col.mean(-1), 7)
    ease = np.clip(.12 + smooth(.16, .50, lum) * .85 + .22 * noise(rng, (H, W), 90, 2), .04, 1)
    cr = craquelure(rng, ease) * mix(.35, 1, smooth(.14, .45, lum))
    col = col * (1 - (cr * .30)[..., None] * np.array([.80, .88, .95], F32))
    col = col + (np.clip(np.roll(cr, (1, 1), (0, 1)) - cr, 0, 1) * .03)[..., None]
    grey = (col @ np.array([.30, .59, .11], F32))[..., None]
    col = mix(grey, col, .90)                                        # the pigments have tired
    # varnish: brown and gold, pooled in the corners
    cx, cy = (xx - W / 2) / (W / 2), (yy - H * .47) / (H / 2)
    r = np.sqrt(cx ** 2 * .9 + cy ** 2)
    pool = np.clip(smooth(.62, 1.38, r) + .16 * noise(rng, (H, W), 120, 3), 0, 1)
    tint = mix(np.array([1.02, .985, .90], F32), np.array([.76, .62, .44], F32), (pool * .85)[..., None])
    col = col * tint + np.array([.050, .036, .014], F32) * (.55 + .6 * pool)[..., None]
    grime = smooth(H - 120, H, yy + 40 * noise(rng, (H, W), 40, 3))
    col = mix(col, rgb('2a2620'), (grime * .26)[..., None])
    specks = np.zeros((H, W), F32)                                   # flies have been here
    for _ in range(36):
        specks[rng.integers(4, H - 4), rng.integers(4, W - 4)] = rng.uniform(1.5, 5)
    col = col * (1 - np.clip(gaussian_filter(specks, 1.0), 0, .4))[..., None]
    return np.clip(col, 0, 1).astype(np.float64)
