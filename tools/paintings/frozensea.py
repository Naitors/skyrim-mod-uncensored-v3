"""The frozen sea: a ridge of broken pack ice beside open water, and one long broken streak of light coming toward us."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

TITLE = 'The Sea, Closed for Winter'
FRAME = 'carved oak'
VARIANTS = 1

H, W = 1000, 1360
HOR = 408.0            # the horizon line, in pixels from the top
CX = 700.0
FOC = 1250.0
EYE = 2.7              # height of the eye above the water, meters
F32 = np.float32
LIGHT = np.array([0.70, 0.235, 0.62])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
SUNX = 955.0           # where on the horizon the light is


# ---------------------------------------------------------------- small tools
def mix(a, b, t):
    return a + (b - a) * t


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def tile_noise(rng, n=512, octaves=6, falloff=0.55):
    """Seamless cloud noise, mean 0, spread about 1."""
    out = np.zeros((n, n))
    amp = 1.0
    for o in range(octaves):
        c = 4 * 2 ** o
        g = rng.normal(size=(c, c))
        z = ndi.zoom(np.pad(g, 3, mode='wrap'), n / c, order=3, mode='nearest', grid_mode=True)
        k = 3 * n // c
        out += amp * z[k:k + n, k:k + n]
        amp *= falloff
    return ((out - out.mean()) / out.std()).astype(F32)


def chip_tile(rng, n=512, cells=420):
    """Seamless broken surface: every cell stands a little higher or lower than the next, and tilts its own way."""
    pts = rng.uniform(0, n, (cells, 2))
    yy, xx = np.mgrid[0:n, 0:n].astype(float)
    i = cKDTree(pts, boxsize=n).query(np.stack([yy.ravel(), xx.ravel()], 1))[1].reshape(n, n)
    lift, tilt = rng.normal(0, 1, cells), rng.normal(0, 1, (cells, 2))
    dy, dx = (yy - pts[i, 0] + n / 2) % n - n / 2, (xx - pts[i, 1] + n / 2) % n - n / 2
    out = lift[i] + (tilt[i, 0] * dy + tilt[i, 1] * dx) / (n / cells ** .5) * .9
    return ndi.gaussian_filter(out, 1.1, mode='wrap').astype(F32)


def look(tile, u, v):
    """Sample a seamless tile; one unit is one tile."""
    n = tile.shape[0]
    u, v = np.broadcast_arrays(u, v)
    return ndi.map_coordinates(tile, [np.asarray(v) * n, np.asarray(u) * n], order=1, mode='grid-wrap')


def quick(tile, u, v):
    """The same without blending, for the thousands of small questions."""
    n = tile.shape[0]
    return tile[(v * n).astype(np.int32) % n, (u * n).astype(np.int32) % n]


def ramp(v, stops):
    """A palette: value 0..1 to color through a list of (value, color)."""
    xs = [s[0] for s in stops]
    return np.stack([np.interp(v, xs, [s[1][c] for s in stops]) for c in range(3)], -1)


# ---------------------------------------------------------------- the ice, block by block
def unit(a):
    return a / (np.sqrt((a * a).sum(-1, keepdims=True)) + 1e-9)


class Block:
    """A broken plate: flat above and below, its sides split at odd angles. It lives in its own axes (a, b along it, n across)."""
    __slots__ = ('c', 'R', 'M', 'o', 'size', 'snow', 'seed', 'thick', 'old', 'box')

    def __init__(self, rng, c, r, thick, n, long=1.3, turn=0., sides=None, snow=.0, old=None):
        n = unit(np.asarray(n, float))
        up = np.array([0., 1., 0.]) if abs(n[1]) < .97 else np.array([0., 0., 1.])
        dip = unit(up - n * (up @ n))                                     # straight up along the plate
        a = np.cross(dip, n)
        ct, st = np.cos(turn), np.sin(turn)
        self.R = np.stack([a * ct + dip * st, -a * st + dip * ct, n])
        k = int(rng.integers(5, 8)) if sides is None else sides
        th = (np.arange(k) + rng.uniform(-.34, .34, k)) / k * 2 * np.pi
        w = np.stack([np.cos(th), np.sin(th), rng.normal(0, .30, k)], 1)
        rad = r * rng.uniform(.62, 1.12, k)
        rad = rad * np.sqrt((np.cos(th) * long ** .5) ** 2 + (np.sin(th) / long ** .5) ** 2)
        m = [w / np.linalg.norm(w, axis=1)[:, None]]
        o = [rad]
        face = np.array([[rng.normal(0, .05), rng.normal(0, .05), 1.], [rng.normal(0, .07), rng.normal(0, .07), -1.]])
        m.append(unit(face))
        o.append(np.array([thick / 2, thick / 2]))
        self.M, self.o = np.concatenate(m).astype(F32), np.concatenate(o).astype(F32)
        self.c, self.size, self.thick, self.snow = np.asarray(c, float), r, thick, snow
        self.seed = rng.random(4)
        self.old = rng.normal(0, 1) if old is None else old


def dist(b, q, tiles, fine=True, at=None):
    """How far a point (3, N) is from the block: rounded at the edges, chipped along them, with snow lying on what looks up."""
    at = at or quick
    P = b.R.astype(F32) @ (q - b.c[:, None].astype(F32))
    s = F32(b.size)
    e = b.M @ P - b.o[:, None]
    top = e.max(0)
    k = min(.030 * s, .16 * b.thick)
    ice = top + F32(k) * np.log(np.exp(np.clip((e - top) / F32(k), -30, 0)).sum(0))
    k2 = min(.13 * s, .30 * b.thick)
    rim = np.log(np.exp(np.clip((e - top) / F32(k2), -30, 0)).sum(0))              # 0 in the middle of a face, about .7 on an edge
    if fine:
        f = .055 / max(s, .3) ** .6
        u, v = P[0] + .6 * P[2] + F32(b.seed[0] * 90), P[1] - .8 * P[2] + F32(b.seed[1] * 90)
        near = np.minimum(rim * 1.45, 1) ** 2.4
        ice = ice + F32(.040 * s ** .8) * near * at(tiles[2], u * f * 2.1, v * f * 2.1) + F32(.030 * s ** .8) * near * at(tiles[0], u * f, v * f) \
            + F32(.006 * s) * at(tiles[0], u * f * .5 + .4, v * f * .5)
    ice = ice + F32(k * .3)
    if b.snow <= 0:
        return ice, None
    h = b.snow
    if fine:
        h = h * np.clip(.85 + .55 * at(tiles[0], q[0] * .10 + F32(b.seed[2]), q[2] * .10 + F32(b.seed[3])), .0, 1.7)
    e = b.M @ (P - b.R[:, 1:2].astype(F32) * h) - b.o[:, None]
    top = e.max(0)
    k = min(.10 * s, .6 * b.thick)
    snow = top + F32(k) * np.log(np.exp(np.clip((e - top) / F32(k), -30, 0)).sum(0)) + F32(.055 * s ** .5)
    return ice, snow


def render(blocks, eye, S, tiles, flip=False):
    """Look at all blocks from the eye, one pixel in S: depth, which block, snow or ice, and the way each surface faces."""
    h, w = int(H / S), int(W / S)
    Z = np.full((h, w), 1e9, F32)
    who = np.full((h, w), -1, np.int32)
    snowy = np.zeros((h, w), bool)
    N = np.zeros((3, h, w), F32)
    ey = -eye if flip else eye
    order = sorted(range(len(blocks)), key=lambda i: blocks[i].c[2] - blocks[i].size)
    sg = -1.0 if flip else 1.0
    for i in order:
        b = blocks[i]
        r = b.size * 1.35 + b.thick * .5 + b.snow
        x, y, z = b.c
        if z - r < 1.2:
            z0 = 1.2
        else:
            z0 = z - r
        px, py = CX + FOC * x / z, HOR - sg * FOC * (y - ey) / z
        pr = FOC * r / z0
        x0, x1 = int(max((px - pr) / S, 0)), int(min((px + pr) / S + 1, w))
        y0, y1 = int(max((py - pr) / S, 0)), int(min((py + pr) / S + 1, h))
        if x1 - x0 < 1 or y1 - y0 < 1 or pr / S < .6:
            continue
        gx = ((np.arange(x0, x1) + .5) * S - CX) / FOC
        gy = -sg * ((np.arange(y0, y1) + .5) * S - HOR) / FOC
        D = np.stack([np.broadcast_to(gx[None], (y1 - y0, x1 - x0)), np.broadcast_to(gy[:, None], (y1 - y0, x1 - x0)), np.ones((y1 - y0, x1 - x0))]).reshape(3, -1).astype(F32)
        o = np.array([0, ey, 0], F32)
        # where the ray meets the plain block, made a little larger
        A = b.M @ b.R.astype(F32)
        dn = A @ D
        dd = (A @ (o - b.c.astype(F32)))[:, None] - (b.o + .10 * b.size ** .7 + b.snow * np.maximum(A[:, 1], 0) + .02)[:, None]
        t = -dd / np.where(np.abs(dn) < 1e-7, 1e-7, dn)
        tin = np.where(dn < 0, t, -1e9).max(0)
        tout = np.where(dn > 0, t, 1e9).min(0)
        tin = np.maximum(tin, 1.0)
        zb = Z[y0:y1, x0:x1].ravel()
        k = np.nonzero((tin < tout) & (tin < zb))[0]
        if not len(k):
            continue
        t, tout, d = tin[k].copy(), np.minimum(tout, zb)[k], D[:, k]
        live = np.arange(len(k))
        done = np.zeros(len(k), bool)
        eps = np.maximum(.0012 * t, .002)
        for _ in range(18):
            a, c = dist(b, o[:, None] + d[:, live] * t[live], tiles)
            m = a if c is None else np.minimum(a, c)
            hit = m < eps[live]
            done[live[hit]] = True
            t[live] = np.where(hit, t[live], t[live] + m * .85)
            live = live[~hit & (t[live] < tout[live])]
            if not len(live):
                break
        k2 = np.nonzero(done)[0]
        if not len(k2):
            continue
        d, t, k = d[:, k2], t[k2], k[k2]
        q = o[:, None] + d * t
        a, c = dist(b, q, tiles, at=look)
        sn = np.zeros(len(k), bool) if c is None else c < a
        g = max(.010, .0016 * float(t.mean()), .012 * b.size)
        base = a if c is None else np.minimum(a, c)
        n = np.empty((3, len(k)), F32)
        for ax in range(3):
            q2 = q.copy()
            q2[ax] += F32(g)
            a2, c2 = dist(b, q2, tiles, at=look)
            n[ax] = (a2 if c2 is None else np.minimum(a2, c2)) - base
        n /= np.sqrt((n * n).sum(0)) + 1e-9
        ok = q[1] > -.02
        part = np.zeros((y1 - y0, x1 - x0), bool)                         # a chip that has come loose altogether is left out
        part.flat[k] = True
        lab, many = ndi.label(part)
        if many > 1:
            area = np.bincount(lab.ravel())
            area[0] = 0
            ok &= area[lab.flat[k]] > .03 * area.max()
        k, t, n, sn = k[ok], t[ok], n[:, ok], sn[ok]
        yy, xx = np.divmod(k, x1 - x0)
        yy, xx = yy + y0, xx + x0
        Z[yy, xx], who[yy, xx], snowy[yy, xx] = t, i, sn
        N[:, yy, xx] = n
    lab, k = ndi.label(who >= 0)                                          # crumbs that hang in the air are wiped away
    if k:
        area = np.bincount(lab.ravel())
        who[(area[lab] < 90 / S ** 2) & (lab > 0)] = -1
    deep = Z > 1.03 * ndi.median_filter(np.minimum(Z, 1e4), 11)           # and pinholes are closed
    lab, k = ndi.label(deep)
    area = np.bincount(lab.ravel())
    hole = (area[lab] < 160 / S ** 2) & (lab > 0)
    i, j = ndi.distance_transform_edt(hole | (who < 0), return_indices=True)[1]
    Z, who, snowy = (np.where(hole, a[i, j], a) for a in (Z, who, snowy))
    return Z, who, snowy, np.where(hole, N[:, i, j], N)


def shadow_of(blocks):
    """How far along the light the first block stands: a map seen from where the light comes."""
    r = unit(np.cross(LIGHT, [0, 1.0, 0]))
    u = np.cross(r, LIGHT)
    S = 9.0
    hh, ww = 360, 1500
    ox, oy = 560, 300
    K = np.full((hh, ww), -1e9, F32)
    for b in blocks:
        if b.c[2] > 95:
            continue
        rr = b.size * 1.25 + b.snow
        px, py = ox + S * (b.c @ r), oy - S * (b.c @ u)
        x0, x1, y0, y1 = int(max(px - S * rr, 0)), int(min(px + S * rr + 2, ww)), int(max(py - S * rr, 0)), int(min(py + S * rr + 2, hh))
        if x1 <= x0 or y1 <= y0:
            continue
        gx, gy = np.meshgrid((np.arange(x0, x1) + .5 - ox) / S, -(np.arange(y0, y1) + .5 - oy) / S)
        O = gx[..., None] * r + gy[..., None] * u
        A = b.M @ b.R
        dn = A @ LIGHT
        dd = (O - b.c) @ A.T - (b.o + b.snow * .8 * np.maximum(A[:, 1], 0))
        t = -dd / np.where(np.abs(dn) < 1e-7, 1e-7, dn)
        tin = np.where(dn < 0, t, -1e9).max(-1)
        tout = np.where(dn > 0, t, 1e9).min(-1)
        K[y0:y1, x0:x1] = np.maximum(K[y0:y1, x0:x1], np.where(tin < tout, tout, -1e9))

    def f(P, rng):
        x, y, k = ox + S * (P @ r), oy - S * (P @ u), P @ LIGHT
        tot, thick = 0, 0
        for ax, ay in ((0, 0), (1.3, .5), (-1.2, .8), (.4, -1.5), (-.7, -1.1)):
            jx, jy = rng.normal(0, .8, (2, len(x)))
            i, j = np.clip((y + ay + jy).astype(int), 0, hh - 1), np.clip((x + ax + jx).astype(int), 0, ww - 1)
            gap = K[i, j] - k
            tot = tot + (gap < .22)
            thick = thick + np.clip(gap, 0, 6)
        return tot / 5, thick / 5
    return f


# ---------------------------------------------------------------- where the ice lies
def shore(z):
    """x of the water's left edge at depth z: the foot of the ridge."""
    return -3.1 + .195 * z + .55 * np.sin(z * .33 + .6) + .012 * z * np.sin(z * .07 + 1)


def lead(z):
    """How wide the open water is."""
    return 5.9 * np.exp(-z / 45) + 2.4 + .055 * z + .5 * np.sin(z * .27 + 2.0)


def ridge_top(z):
    base = 2.5 + .5 * np.sin(z * .55 + 1.0) + .35 * np.sin(z * 1.27)
    base += 2.9 * np.exp(-((z - 17.0) / 3.4) ** 2)           # the one great upheaval
    base += 1.3 * np.exp(-((z - 38) / 6.0) ** 2)
    base -= .8 * np.exp(-((z - 26) / 3.5) ** 2)
    return np.maximum(base, 1.1)


def lay_ice(rng, big=4):
    out = []
    hand = np.random.default_rng(big)

    def lean(deg, az):
        a = np.radians(deg)
        return np.array([np.sin(a) * np.cos(az), np.cos(a), -np.sin(a) * np.sin(az)])        # az .5 pi: leans back from us, face to us

    def put(x, y, z, r, th, deg, az, long=1.4, turn=0., sides=None, snow=0., old=None, rng=rng):
        out.append(Block(rng, (x, y, z), r, th, lean(deg, az), long, turn, sides, snow, old))

    # the great sheets, set by hand: few, large, and quiet
    put(-3.3, 2.75, 17.6, 3.10, .60, 61, 1.02, 1.9, .62, 5, .0, .6, hand)          # the tall one, thrown up like a roof
    put(-6.3, 2.20, 16.4, 2.90, .66, 38, 1.30, 1.6, -.20, 5, .37, -.5, hand)       # the broad one lying against it
    put(-4.9, 3.60, 20.5, 2.60, .55, 68, .80, 2.0, 1.05, 5, .0, -.2, hand)
    put(-3.85, 2.82, 19.15, 2.75, .40, 60, 1.05, 1.9, .70, 6, .0, -.8, hand)          # rafted: a second under the first
    put(-1.5, 1.45, 16.0, 1.90, .50, 47, .62, 1.8, .50, 6, .12, .2, hand)
    put(-4.7, .95, 11.9, 1.95, .52, 22, 1.50, 1.5, .12, 6, .24, -1., hand)         # and one slid down in front
    put(-.6, .95, 19.5, 1.55, .46, 60, .35, 1.7, .7, 5, .0, 1., hand)
    put(1.0, 1.55, 27.5, 1.85, .50, 58, .80, 1.8, .7, 5, .08, .4, hand)
    put(2.6, 2.30, 37.0, 2.70, .60, 60, .70, 1.8, .6, 5, .10, .1, hand)
    put(4.2, 1.80, 41.0, 2.10, .55, 48, .50, 1.5, .8, 5, .15, .3, hand)
    put(7.2, 2.40, 62.0, 3.30, .80, 55, .70, 1.8, .6, 5, .2, .1, hand)
    # the middle size, in heaps between them
    for _ in range(120):
        z = np.exp(rng.uniform(np.log(10.0), np.log(150)))
        s = rng.beta(1.5, 1.5) * 2 - 1
        h = ridge_top(z)
        wd = 1.25 * h
        r = min((.30 + rng.gamma(2.2, .20)) * (1 + z / 70), 2.6)
        y = h * (.08 + .52 * (1 - abs(s)) ** .8 * rng.uniform(.6, 1.15))
        if abs(z - 16.5) < 5.5 and s < .55:                       # the great ones stand clear
            r, y = r * .62, y * .55
        put(shore(z) - wd * 1.0 + s * wd, y, z, r, rng.uniform(.18, .32) * (1 + r * .5), rng.normal(46, 19), rng.normal(.95, .75), rng.uniform(1.1, 1.8),
            rng.normal(.3, .5), None, .13 * (rng.random() < .55))
    # and the crushed stuff, at the foot and in the gaps
    for _ in range(430):
        z = np.exp(rng.uniform(np.log(8.5), np.log(60)))
        h = ridge_top(z)
        s = rng.uniform(-.9, 1.12)
        r = (.07 + rng.gamma(1.8, .065)) * (1 + z / 45)
        y = h * .40 * max(1 - abs(s), 0) ** .8 + rng.uniform(.02, .30)
        put(shore(z) - 1.25 * h * (1 - s), y, z, r, r * rng.uniform(.6, 1.2), rng.uniform(0, 70), rng.uniform(0, 6.28), 1.3, 0, None, .06 * (rng.random() < .5))
    # the flat pack beyond the water, old floes frozen together, a few pushed up on edge
    for _ in range(170):
        z = np.exp(rng.uniform(np.log(11), np.log(330)))
        x = shore(z) + lead(z) + rng.uniform(0, 1) ** 1.3 * (6 + .55 * z)
        r = (1.0 + rng.gamma(2.2, .5)) * (1 + z / 45)
        x += r * .8
        put(x, .10 + rng.uniform(0, .12), z, r, .50 + .1 * r, rng.uniform(0, 3.0), rng.uniform(0, 6.28), rng.uniform(1., 1.6), rng.uniform(0, 3), None, .16)
    for _ in range(46):
        z = np.exp(rng.uniform(np.log(16), np.log(200)))
        x = shore(z) + lead(z) + 1.0 + rng.uniform(0, 1) * (3 + .5 * z)
        r = (.25 + rng.gamma(2.0, .16)) * (1 + z / 60)
        put(x, .35 + r * .2, z, r, .22 + .2 * r, rng.uniform(15, 65), rng.normal(.9, .8), 1.4, .3, None, .08)
    # what drifts in the open water; set by hand near by, scattered farther off
    for x, z, r, th, lg, tn in ((3.55, 8.6, 1.25, .62, 1.7, .25), (.70, 8.9, .52, .44, 1.6, -.3), (5.0, 11.6, .95, .55, 1.5, .5), (1.25, 13.4, .72, .46, 1.9, .1),
                                (2.0, 10.2, .26, .3, 1.3, .8), (4.7, 16.5, 1.1, .5, 1.7, -.2), (2.3, 18.6, .62, .42, 1.8, .2), (-.75, 9.7, .33, .32, 1.4, .4), (6.6, 14.2, 1.2, .55, 1.6, .1)):
        put(x, .06, z, r, th, rng.uniform(.5, 3.5), rng.uniform(0, 6.28), lg, tn, None, .13)
    for _ in range(34):
        z = np.exp(rng.uniform(np.log(19), np.log(170)))
        x = shore(z) + lead(z) * rng.beta(.55, .55)
        r = (.22 + rng.gamma(2.0, .17)) * (1 + z / 45)
        put(x, .05, z, r, .40 + .06 * r, rng.uniform(0, 3), rng.uniform(0, 6.28), rng.uniform(1.2, 2.0), rng.uniform(-.4, .4), None, .12)
    # the near lip we stand on, snowed over, half in shadow
    put(-3.9, -.02, 7.6, 2.05, .70, 3.0, 1.2, 1.9, .10, 7, .26, -.6)
    put(-1.75, -.02, 6.55, .62, .5, 3.0, 2.2, 1.6, .35, 6, .15, 0)
    return out


# ---------------------------------------------------------------- color
SNOW = [(0.00, (.060, .082, .105)), (0.20, (.150, .200, .240)), (0.42, (.315, .365, .400)),
        (0.62, (.545, .540, .530)), (0.82, (.835, .755, .620)), (1.00, (.965, .890, .725))]
EDGE = [(0.00, (.036, .060, .070)), (0.20, (.074, .132, .140)), (0.42, (.170, .268, .262)),
        (0.62, (.355, .450, .410)), (0.82, (.700, .690, .560)), (1.00, (.940, .870, .700))]


def shade(blocks, buf, eye, S, tiles, shadow, flip=False):
    """Color and stroke direction for every pixel that is ice."""
    Z, who, snowy, N3 = buf
    h, w = Z.shape
    hit = who >= 0
    yy, xx = np.nonzero(hit)
    z = Z[yy, xx].astype(float)
    X = ((xx + .5) * S - CX) * z / FOC
    Y = (-eye + ((yy + .5) * S - HOR) * z / FOC) if flip else (eye - ((yy + .5) * S - HOR) * z / FOC)
    P = np.stack([X, Y, z], 1)
    N = N3[:, yy, xx].T.astype(float)
    idx, sn = who[yy, xx], snowy[yy, xx]
    R = np.array([b.R for b in blocks])[idx]
    C0 = np.array([b.c for b in blocks])[idx]
    old = np.array([b.old for b in blocks])[idx]
    size = np.array([b.size for b in blocks])[idx]
    L = np.einsum('nij,nj->ni', R, P - C0)                              # the block's own coordinates
    f = 1 / np.maximum(size, .5) ** .5
    big = look(tiles[0], L[:, 0] * .10 * f + old * 3, L[:, 1] * .10 * f + old + L[:, 2] * .1)
    fine = look(tiles[1], L[:, 0] * .30 * f + old, L[:, 1] * .30 * f + L[:, 2] * .3)
    bed = look(tiles[1], L[:, 0] * .03 + old, L[:, 2] * 1.3 + L[:, 1] * .02)

    lam = np.clip(N @ LIGHT, 0, 1)
    rs = np.random.default_rng(8)
    s, t = shadow(P + N * .10, rs)
    im, tk = np.zeros((h, w)), np.zeros((h, w))
    im[yy, xx], tk[yy, xx] = s, t
    m = np.maximum(ndi.gaussian_filter(hit.astype(float), 1.6), 1e-3)
    lit = (ndi.gaussian_filter(im, 1.6) / m)[yy, xx]
    tk = (ndi.gaussian_filter(tk, 1.6) / m)[yy, xx]
    lit = lit * mix(.55, 1, smooth(.2, 2.2, Y + .06 * z))                # low down it comes through haze and other ice
    up = .5 + .5 * N[:, 1]
    # hollows, from the depths around each pixel
    d = np.where(hit, np.log(np.maximum(Z, 1e-6)), 0)
    occ = np.zeros((h, w))
    for sg, wt in ((3, 1.3), (9, 1.3), (26, .9)):
        k = np.maximum(ndi.gaussian_filter(hit.astype(float), sg / S * 2), 1e-3)
        occ += wt * np.clip(d - ndi.gaussian_filter(d, sg / S * 2) / k, 0, .14)
    occ = occ[yy, xx]
    # where a surface turns over an edge
    turn = np.zeros((h, w))
    G = [ndi.gaussian_filter(N3[i] * hit, 1.0) for i in range(2)]
    turn[:, 1:-1] += G[0][:, 2:] - G[0][:, :-2]
    turn[1:-1] += (1 if flip else -1) * (G[1][2:] - G[1][:-2])
    turn = smooth(.18, .9, turn[yy, xx])

    base = .115 + .275 * up ** 1.3
    val = base + .66 * lam ** .85 * lit
    val += .050 * big + .022 * fine
    val += .045 * smooth(1.0, 5.5, Y)
    val -= 1.75 * occ
    val -= .10 * smooth(1.1, 0, Y) * (1 - .5 * lit)
    val += .52 * turn * np.clip(.22 + .95 * (N @ LIGHT), 0, 1) * mix(.40, 1, lit) * smooth(.1, 1.2, Y)      # a thin bright line on what faces the light
    # and a rim of it where a block stands against what is farther off, on the side of the light
    rim = np.zeros((h, w))
    bx, by = (SUNX - (xx + .5) * S), (HOR + 30 - (yy + .5) * S)
    if not flip:
        m = np.hypot(bx, by) + 1e-6
        for far_, wt in ((2.2, .6), (4.6, .4)):
            j = np.clip((xx + bx / m * far_ / S * 1.6 + .5).astype(int), 0, w - 1)
            i = np.clip((yy + np.minimum(by / m, -.25) * far_ / S * 1.6 + .5).astype(int), 0, h - 1)
            rim[yy, xx] += wt * smooth(.035, .10, np.where(hit[i, j], d[i, j], 9) - np.log(z))
    rim = (ndi.gaussian_filter(rim, .6))[yy, xx] * smooth(-.9, .6, fine + .8 * big) * np.exp(-np.hypot(bx, by * 1.3) / 620) * smooth(.15, 1.0, Y)
    val += .62 * rim * (.35 + .65 * ndi.maximum_filter(im, int(9 / S) * 2 + 1)[yy, xx])
    glow = np.exp(-tk / 1.1) * (1 - lit) * smooth(-.1, .5, -(N @ LIGHT) + .5) * smooth(.4, 2.0, Y)
    # snow: combed by the wind, bluer in the shade
    comb = look(tiles[0], P[:, 0] * .035 + P[:, 2] * .02, P[:, 2] * .16 - P[:, 0] * .03)
    snow = ramp(np.clip(val + .075 + .035 * comb * smooth(40, 10, z), 0, 1), SNOW)
    raw = ramp(np.clip(val * .90 + .10 * glow + .030 * bed * (np.abs(np.einsum('ni,ni->n', N, R[:, 2])) < .7), 0, 1), EDGE)
    raw = raw + (glow * .85)[:, None] * np.array([.035, .150, .120])
    # frost and blown snow on the ice, thicker toward its upper end; old breaks healed white
    dust = smooth(-.1, 1.5, big * .7 + .45 * fine + 1.5 * N[:, 1] - .5 + .25 * L[:, 1] / np.maximum(size, .3)) * .55
    raw = mix(raw, ramp(np.clip(val + .03, 0, 1), SNOW), dust[:, None])
    vein = np.abs(look(tiles[0], L[:, 0] * .085 * f + old * 5, L[:, 1] * .05 * f + .37)) + .20 * np.abs(fine)
    vein = smooth(.12, .02, vein) * smooth(50, 14, z) * smooth(-.4, .8, big)
    raw = mix(raw, raw * .75 + np.array([.150, .185, .175]) * smooth(.05, .40, val)[:, None], (.45 * vein)[:, None])
    raw = raw * (1 + np.clip(old, -1.5, 1.5)[:, None] * np.array([.07, .01, -.05]))
    col = np.where(sn[:, None], snow, raw)

    C = np.zeros((h, w, 3))
    C[yy, xx] = col
    # stroke direction: down along a plate, level along snow and broken sides
    T = R[:, 1].copy()
    side = np.abs(np.einsum('ni,ni->n', N, R[:, 2])) < .7
    T[side] = np.cross(N[side], R[side, 2])
    T[sn] = np.cross(N[sn], np.array([.12, 1.0, .1]))
    Q = P + T * .02 * z[:, None]
    dx = Q[:, 0] / Q[:, 2] - P[:, 0] / P[:, 2]
    dy = -(Q[:, 1] / Q[:, 2] - P[:, 1] / P[:, 2])
    A = np.zeros((h, w))
    A[yy, xx] = np.arctan2(dy, dx) + .16 * big
    D = np.full((h, w), 1e4)
    D[yy, xx] = z
    return C, A, D, hit


def sky_paint(tiles, yy, xx):
    """A low lid of rose and violet cloud, with one thin strip open along the horizon."""
    e = np.maximum(HOR - yy, 0) + 7
    u = (xx - CX) / e
    v = 60 / e
    calm = smooth(10, 130, e)          # too far off to tell one cloud from another
    n1 = look(tiles[0], u * .055 + .1, v * .42 + .13) * calm
    n2 = look(tiles[1], u * .16 + .4, v * 1.0 + .3) * calm
    band = look(tiles[0], xx / 5200 + .3, yy / 620 + .02 * n1 + .55)
    el = np.maximum(HOR - yy, 0) / HOR
    val = .60 - .24 * smooth(.30, 1.05, el) + .105 * n1 + .030 * n2 + .080 * band
    val -= .12 * smooth(620, 0, xx) * smooth(1.0, .2, el)
    # underside of the lid, dark just over the strip
    rag = 34 + 6.0 * look(tiles[0], xx / 1700, .2) + 3.0 * look(tiles[0], xx / 600, .7)
    px = np.maximum(HOR - yy, 0)
    val -= .20 * np.exp(-((px - rag * 2.3) / (rag * 1.1)) ** 2) * smooth(150, 900, xx)
    pal = [(0.0, (.10, .11, .12)), (.25, (.250, .235, .262)), (.45, (.445, .405, .425)), (.62, (.655, .590, .560)), (1.0, (.94, .86, .76))]
    c = ramp(np.clip(val, 0, 1), pal)
    c = c + (n2 * .008)[..., None] * np.array([1, .2, -1.2])
    strip = smooth(rag * 1.2, rag * .7, px) * (.36 + .64 * np.exp(-((xx - SUNX) / 330) ** 2))
    strip = strip * (.86 + .14 * smooth(-1, 1, n1))
    c = mix(c, np.array([.99, .885, .705]), strip[..., None])
    halo = np.exp(-px / 105) * np.exp(-((xx - SUNX + 20) / 400) ** 2) * .55
    return mix(c, np.array([.93, .76, .62]), halo[..., None])


def water_paint(mir, tiles, yy, xx, rng):
    """Black near the eye, a mirror far off; every small slope of it shows another piece of what stands above."""
    dn = np.maximum(yy - HOR, 1.0)
    dist = EYE * FOC / dn
    wx = (xx - CX) * dist / FOC
    foot = dist * dist / (FOC * EYE)
    bow = .06 * look(tiles[0], wx * .012, dist * .02 + .3)
    out = np.zeros(yy.shape + (3,))
    many = 8
    for _ in range(many):
        z = dist + foot * rng.uniform(-.6, .6, yy.shape)
        r1 = look(tiles[1], wx * .020 + bow, z * .085 + bow)
        r2 = look(tiles[1], wx * .065 + .3 - bow, z * .30 + bow)
        lift = (r1 * .8 + r2 * .8 * smooth(40, 12, dist) + rng.normal(0, .35, yy.shape)) * mix(3, 17, smooth(5, 260, dn))
        sy = np.clip(yy + lift, HOR + 1, H - 1)
        sx = np.clip(xx + mix(1, 9, smooth(5, 260, dn)) * (r2 + rng.normal(0, .4, yy.shape)), 0, W - 1)
        for c in range(3):
            out[..., c] += ndi.map_coordinates(mir[..., c], [sy, sx], order=1)
    out /= many
    sinv = EYE / np.sqrt(dist ** 2 + EYE ** 2)
    rip = look(tiles[1], wx * .030 + bow, dist * .10)
    fres = np.clip((.06 + .94 * (1 - sinv) ** 5.0) * (1 + .20 * rip), 0, 1)
    deep = np.array([.046, .080, .098]) + .010 * rip[..., None]
    water = mix(deep, out * np.array([.86, .95, 1.0]), fres[..., None])
    # skins of new ice, dull and flat
    skin = smooth(.7, 1.6, look(tiles[0], wx * .030 + .2, dist * .045 + .4) + .5 * look(tiles[1], wx * .08, dist * .22))
    water = mix(water, np.array([.215, .262, .272]) * (.6 + .5 * fres[..., None]), (skin * .38)[..., None])
    # the streak of light: whole at the horizon, and the nearer it comes the more the water breaks it
    n = look(tiles[1], wx * .026 + bow * 2 + .15, dist * .115 + bow) * mix(.12, 1, smooth(8, 26, dist)) \
        + look(tiles[1], wx * .070 + .6, dist * .33 + bow) * smooth(60, 14, dist) * .65 + .95 * look(tiles[1], wx * .17 + .1, dist * 1.10 - bow) * smooth(24, 9, dist)
    mid = SUNX - 5 - .11 * dn + 9 * look(tiles[0], dn / 900, .37) * smooth(20, 200, dn)
    wide = 26 + .30 * dn
    far = np.abs(xx - mid) / wide
    need = -1.9 + 1.2 * far ** 1.3 + 2.65 * smooth(0, 300, dn) + .30 * smooth(330, 600, dn)
    path = smooth(need, need + mix(.55, .95, smooth(120, 420, dn)), n) * smooth(3.0, 1.2, far) * mix(1, .62, smooth(150, 560, dn))
    glint = mix(np.array([.97, .865, .66]), np.array([.90, .755, .53]), smooth(80, 520, dn)[..., None])
    water = mix(water, glint, np.clip(path, 0, .95)[..., None])
    sheen = np.exp(-far ** 2 * .55) * (.17 * smooth(590, 60, dn) + .03) * (1 + .5 * np.clip(n, -1.2, 1.2))
    water = water + sheen[..., None] * np.array([.9, .72, .50])
    return water, path


def study(rng):
    tiles = [tile_noise(rng, 512, 5, .5), tile_noise(rng, 512, 7, .72), chip_tile(rng)]
    blocks = lay_ice(np.random.default_rng(12), 12)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    shadow = shadow_of(blocks)
    S = 1.6
    C, A, D, hit = shade(blocks, render(blocks, EYE, S, tiles), EYE, S, tiles, shadow)
    air = lambda xx: mix(np.array([.47, .43, .45]), np.array([.88, .765, .62]), np.exp(-((xx - SUNX) / 300) ** 2)[..., None])

    def full(a, order=1):                                                   # up to the size of the canvas
        h, w = a.shape[:2]
        q = [(yy + .5) * h / H - .5, (xx + .5) * w / W - .5]
        if a.ndim == 2:
            return ndi.map_coordinates(a, q, order=order, mode='nearest')
        return np.stack([ndi.map_coordinates(a[..., i], q, order=order, mode='nearest') for i in range(a.shape[2])], -1)
    cover = np.clip((full(ndi.gaussian_filter(hit.astype(float), 1.0)) - .5) * 1.7 + .5, 0, 1)      # no stair along an edge
    fill = ndi.distance_transform_edt(~hit, return_indices=True)[1]          # color runs on a little past the edge, so no dark seam shows
    C, A, D = C[tuple(fill)], A[tuple(fill)], D[tuple(fill)]
    C, D = full(ndi.gaussian_filter(C, (.75, .75, 0))), full(D, 0)
    A = .5 * np.arctan2(full(np.sin(2 * A)), full(np.cos(2 * A)))
    fade = (1 - np.exp(-np.maximum(D - 16, 0) / 135))[..., None]
    C = mix(C, air(xx), fade * .92)
    C = C + (np.exp(-((xx - SUNX) / 260) ** 2) * smooth(12, 60, D) * .06)[..., None] * np.array([1, .8, .55])

    # the same ice seen from under the water, for the mirror
    S2 = 3.0
    R, _, D2, hit2 = shade(blocks, render([b for b in blocks if b.c[2] < 130], EYE, S2, tiles, True), EYE, S2, tiles, shadow, True)
    fill = ndi.distance_transform_edt(~hit2, return_indices=True)[1]
    c2 = np.clip(full(ndi.gaussian_filter(hit2.astype(float), .8)), 0, 1)[..., None]
    R = mix(full(R[tuple(fill)]), air(xx), (1 - np.exp(-np.maximum(full(D2[tuple(fill)], 0) - 16, 0) / 135))[..., None] * .92)
    mir = mix(sky_paint(tiles, 2 * HOR - yy, xx), R, c2)
    water, path = water_paint(ndi.gaussian_filter(mir, (3, 1.2, 0)), tiles, yy, xx, np.random.default_rng(5))
    below = yy > HOR
    out = np.where(below[..., None], water, sky_paint(tiles, yy, xx))
    # a dark line where ice stands in water
    foot = np.clip(ndi.gaussian_filter(np.roll(cover, 7, 0), (4, 3)) - cover, 0, 1) * below
    out = out * (1 - .55 * foot)[..., None]
    out = mix(out, C, cover[..., None])
    ang = np.where(cover > .5, A, np.where(below, 0, .10 * look(tiles[0], xx / 1500, yy / 900) - .03))
    lay = np.where(cover > .5, 2, np.where(below, 1, 0))
    # the near corners stand in shadow
    sh = 1 - .26 * smooth(740, 1000, yy) * (1 - .5 * smooth(500, 900, xx) * smooth(1200, 900, xx))
    sh = sh * (1 - .10 * smooth(300, 40, xx))
    return np.clip(out * sh[..., None], 0, 1), ang, lay, D, tiles, path


# ---------------------------------------------------------------- the brush
def brushes(rng, length, width, angles=24, kinds=5):
    """Bristle marks: alpha and thickness, turned to every direction."""
    R = int(np.ceil(length * .62 + 2))
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(float)
    out = []
    for k in range(kinds):
        nb = max(int(width * 1.6), 5)
        bris = ndi.gaussian_filter1d(rng.normal(size=nb * 4), 1.0)
        bris = bris / bris.std()
        start = ndi.gaussian_filter1d(rng.normal(size=nb * 4), .9) * 1.6
        bend = rng.uniform(-.22, .22) / length
        row = []
        for a in range(angles):
            t = a * np.pi / angles
            for back in (0, 1):
                tt = t + back * np.pi
                u = xx * np.cos(tt) + yy * np.sin(tt)
                v = -xx * np.sin(tt) + yy * np.cos(tt) + bend * u * u
                q = (v / width + .5)
                pos = np.clip(q, 0, 1) * (nb - 1) + nb
                b = np.interp(pos.ravel(), np.arange(nb * 4), bris).reshape(u.shape)
                e = np.interp(pos.ravel(), np.arange(nb * 4), start).reshape(u.shape)
                s = u / length + .5
                along = smooth(-.02, .08, s + .02 * e) * smooth(1.04, .66, s + .07 * e)
                across = smooth(0, .16, q) * smooth(1, .84, q)
                dry = smooth(.45, 1.0, s)
                al = along * across * np.clip(1 - dry * (.55 + .45 * b) * .8, .0, 1)
                th = al * (.55 + .28 * b + .5 * np.exp(-((q - .08) / .09) ** 2) + .5 * np.exp(-((q - .92) / .09) ** 2) + .4 * np.exp(-((s - .9) / .07) ** 2))
                al = np.where(al < .02, 0, al)
                iy, ix = np.nonzero(al)
                cut = (slice(iy.min(), iy.max() + 1), slice(ix.min(), ix.max() + 1))
                row.append((al[cut].astype(np.float32), th[cut].astype(np.float32), iy.min() - R, ix.min() - R))
        out.append(row)
    return out, angles


def lay_strokes(rng, canvas, relief, ref, ang, where, n, length, width, opacity, jitter, keep, body, wob):
    """Lay n strokes; each takes one color from the study and does not stray far over a firm edge."""
    sets, na = brushes(rng, length, width)
    p = where.ravel() / where.sum()
    pos = np.searchsorted(np.cumsum(p), rng.random(n))
    pos = np.minimum(pos, H * W - 1)
    py, px = np.divmod(pos, W)
    lum = ref[py, px].mean(1)
    tone = ref @ np.array([.7, .9, 1.4], np.float32)
    order = np.argsort(lum + rng.normal(0, .16, n))
    py, px = py[order], px[order]
    a = ang[py, px] + rng.normal(0, wob, n)
    dirs = np.floor((a % (2 * np.pi)) / np.pi * na + .5).astype(int) % (2 * na)
    kinds = rng.integers(0, len(sets), n)
    shift = rng.normal(0, jitter, n)
    hue = rng.normal(0, jitter * .30, (n, 1)) * np.array([1.0, .1, -1.0]) + rng.normal(0, jitter * .10, (n, 3))
    hue = hue.astype(np.float32)
    shift = shift.astype(np.float32)
    op = (opacity * rng.uniform(.75, 1.0, n)).astype(np.float32)
    for i in range(n):
        y, x = int(py[i]), int(px[i])
        half, back = divmod(int(dirs[i]), na)
        al, th, oy, ox = sets[kinds[i]][2 * back + half]
        oy, ox = oy + y, ox + x
        y0, y1, x0, x1 = max(oy, 0), min(oy + al.shape[0], H), max(ox, 0), min(ox + al.shape[1], W)
        if y1 <= y0 or x1 <= x0:
            continue
        al = al[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
        th = th[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
        c0 = ref[y, x]
        c = c0 * (1 + shift[i]) + hue[i] * (.35 + c0.mean())
        if keep > 0:
            d = np.abs(tone[y0:y1, x0:x1] - tone[y, x])
            al = al * np.clip(1.6 - d / keep, 0, 1)
        m = (al * op[i])[..., None]
        sub = canvas[y0:y1, x0:x1]
        sub += (c - sub) * m
        r = relief[y0:y1, x0:x1]
        fat = body * (.35 + 1.3 * float(c0.mean()))
        r += (th * fat - r) * (al * .8)


def paint(variant=0):
    rng = np.random.default_rng(6071)
    ref, ang, lay, D, tiles, path = study(rng)
    ref = ref.astype(F32)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)

    # a warm brown ground, scrubbed on
    g = look(tiles[1], xx / 900, yy / 900)
    canvas = (np.array([.215, .160, .110]) * (1 + .10 * g[..., None])).astype(F32)
    relief = np.zeros((H, W), F32)

    lum = ref.mean(-1)
    soft = ndi.gaussian_filter(ref, (3, 3, 0)).astype(F32)
    edge = ndi.gaussian_gradient_magnitude(lum, 1.6)
    edge = np.clip(ndi.gaussian_filter(edge, 2.5) / .035, 0, 1)
    # along an edge the brush follows the edge
    q = ndi.gaussian_filter(lum, 1.4)
    gy, gx = np.gradient(q)
    J = [ndi.gaussian_filter(v, 3.2) for v in (gx * gx, gy * gy, gx * gy)]
    way = .5 * np.arctan2(2 * J[2], J[0] - J[1]) + np.pi / 2
    firm = np.hypot(J[0] - J[1], 2 * J[2]) / (J[0] + J[1] + 1e-9) * smooth(.012, .035, np.sqrt(J[0] + J[1])) * 1.8 * (lay == 2)
    wild = .30 * look(tiles[0], xx / 420, yy / 420) + .22 * look(tiles[0], xx / 130 + .3, yy / 130)
    ang = ang + wild * (lay == 2)
    ang = .5 * np.arctan2(np.sin(2 * ang) + firm * np.sin(2 * way), np.cos(2 * ang) + firm * np.cos(2 * way))
    ice = (lay == 2).astype(float)
    flat = np.ones((H, W))
    air = (lay == 0).astype(float)
    sea = (lay == 1).astype(float)
    blur = ndi.gaussian_filter(ref, (7, 7, 0))
    lay_strokes(rng, canvas, relief, blur, ang, flat, 2400, 120, 32, .85, .05, .55, .4, .20)
    lay_strokes(rng, canvas, relief, soft, ang, air, 3400, 96, 21, .75, .032, .40, .34, .12)
    lay_strokes(rng, canvas, relief, soft, ang, 1.001 - air, 5200, 62, 16, .85, .06, .36, .75, .18)
    lay_strokes(rng, canvas, relief, soft, ang, air, 1500, 74, 13, .50, .036, .30, .30, .16)
    relief[:] = mix(relief, ndi.gaussian_filter(relief, (1.0, 9)) * 1.6, air.astype(F32))
    lay_strokes(rng, canvas, relief, ref, ang, ice, 7500, 46, 15, .82, .050, .20, .8, .16)
    lay_strokes(rng, canvas, relief, ref, ang, ice * (.3 + edge), 7000, 30, 9, .85, .055, .18, .9, .20)
    lay_strokes(rng, canvas, relief, ref, ang, sea, 5200, 44, 6, .80, .055, .30, .7, .035)
    lay_strokes(rng, canvas, relief, ref, ang, ice * (.05 + edge), 14000, 20, 5.4, .86, .040, .12, 1.0, .12)
    lay_strokes(rng, canvas, relief, ref, ang, sea * (.10 + edge), 9000, 26, 3.4, .85, .045, .20, .9, .03)
    lay_strokes(rng, canvas, relief, ref, ang, ice * edge ** 1.5, 17000, 12, 2.8, .92, .035, .10, 1.1, .08)
    lay_strokes(rng, canvas, relief, ref, ang, sea * (.03 + edge ** 1.5), 7000, 14, 2.4, .85, .04, .15, .9, .03)
    # last, the lights: few, fat, and exact
    bright = smooth(.50, .72, lum) * (lay > 0)
    hi = np.clip(ref * 1.07 + .015, 0, 1).astype(F32)
    lay_strokes(rng, canvas, relief, hi, ang, bright * ice, 2600, 18, 5, .8, .035, .18, 1.7, .16)
    lay_strokes(rng, canvas, relief, hi, ang, bright * sea * smooth(.2, .8, path), 1900, 26, 3.6, .85, .03, .20, 1.8, .03)
    lay_strokes(rng, canvas, relief, hi, ang, air * smooth(.70, .84, lum), 650, 58, 7, .7, .03, .20, .8, .035)
    return finish(rng, np.clip(canvas, 0, 1).astype(float), relief.astype(float), lum, tiles, yy, xx)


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


def finish(rng, c, relief, lum, tiles, yy, xx):
    c = c ** .92
    # light raking over the paint
    weave = .035 * (np.sin(xx * 2 * np.pi / 4.1) + np.sin(yy * 2 * np.pi / 4.3)) * (1 - smooth(.1, .8, relief))
    r = ndi.gaussian_filter(relief + weave, .7)
    gx, gy = np.gradient(r, axis=1), np.gradient(r, axis=0)
    c = c * (1 + np.clip(.36 * gy + .25 * gx, -.16, .19))[..., None]

    # varnish: brown-gold, thicker in the corners and where it ran
    rr = ((xx / W - .52) / .62) ** 2 + ((yy / H - .46) / .62) ** 2
    thick = np.clip(.18 + .43 * smooth(.45, 1.75, rr) + .05 * look(tiles[0], xx / 1700 + .2, yy / 2600 + .7), 0, .85)[..., None]
    c = c * mix(np.ones(3), np.array([.88, .75, .50]), thick)
    c = c + thick * np.array([.030, .020, .006])

    # cracks: over sky and ice alike, plainest where the paint is fat and light
    fat = smooth(.11, .46, ndi.gaussian_filter(lum, 9))
    ease = np.clip(.10 + .85 * fat + .16 * look(tiles[0], xx / 800 + .6, yy / 800 + .1), .04, 1)
    k = craquelure(rng, ease) * mix(.35, 1, fat) * .19
    c = c * (1 - k[..., None] * np.array([.80, .86, .92]))
    c = c * (1 + .10 * np.roll(k, (1, 1), (0, 1))[..., None])

    # soot and dust along the bottom, a rubbed rim
    grime = smooth(900, 1000, yy) * (.6 + .3 * look(tiles[1], xx / 700, yy / 700))
    c = mix(c, np.array([.115, .092, .068]), np.clip(grime * .42, 0, .6)[..., None])
    rim = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy))
    c = c * (1 - .28 * np.exp(-rim / 13))[..., None]
    # nothing falls to dead black
    c = np.array([.036, .034, .033]) + c * .965
    return np.clip(c, 0, 1)
