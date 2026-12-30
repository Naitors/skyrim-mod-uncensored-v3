"""A storm at sea off a northern cliff: one great wave against a break of sulfur light, and far off a beacon."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.signal import lfilter
from scipy.spatial import cKDTree

TITLE = 'Heavy Weather off the Point'
FRAME = 'gilded'
VARIANTS = 1

W, H = 1360, 1000
F = 1150.0            # focal length in pixels
CX, HY = 680.0, 418.0  # where the eye is level: the horizon
EYE = 5.5             # height of the eye above the still water, meters
f32 = np.float32
w2, h2 = W // 2, H // 2     # the study is made at half size; the brush gives the rest


GY, GX = (np.mgrid[0:h2, 0:w2].astype(f32) + .5) * 2


# ---------------------------------------------------------------- small helpers
def ss(a, b, x):
    t = np.clip((x - a) / np.where(np.abs(b - a) < 1e-6, 1e-6, b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t


def col(*c):
    return np.array(c, f32)


def blur(a, s):
    if a.ndim == 3:
        return np.stack([ndi.gaussian_filter(a[..., i], s, mode='nearest') for i in range(a.shape[2])], -1)
    return ndi.gaussian_filter(a, s, mode='nearest')


class Noise:
    """Smooth random hills, one hill about one unit wide, on a tile that repeats."""
    def __init__(self, seed, n=512, wave=16):
        r = np.random.default_rng(seed)
        fy = np.fft.fftfreq(n)[:, None] * wave
        fx = np.fft.rfftfreq(n)[None] * wave
        q = np.hypot(fx, fy)
        band = np.exp(-((q - .8) / .38) ** 2)
        a = np.fft.irfft2(np.fft.rfft2(r.normal(size=(n, n))) * band, (n, n))
        self.a = (a / a.std()).astype(f32)
        self.n, self.w = n, wave

    def __call__(self, u, v):
        n = self.n
        u = np.asarray(u, f32) * self.w
        v = np.asarray(v, f32) * self.w
        u, v = np.broadcast_arrays(u, v)
        i, j = np.floor(u), np.floor(v)
        a, b = u - i, v - j
        i, j = i.astype(np.int32) % n, j.astype(np.int32) % n
        i1, j1 = (i + 1) % n, (j + 1) % n
        t = self.a
        return (t[j, i] * (1 - a) + t[j, i1] * a) * (1 - b) + (t[j1, i] * (1 - a) + t[j1, i1] * a) * b

    def fbm(self, u, v, k=4, gain=.5):
        s, g, tot = 0, 1., 0.
        for o in range(k):
            s = s + g * self(u * 2.03 ** o + 7.1 * o, v * 2.03 ** o + 3.7 * o)
            tot += g * g
            g *= gain
        return s / np.sqrt(tot)


N1, N2, N3 = Noise(11), Noise(12), Noise(13)

# ---------------------------------------------------------------- the water, as a real surface
D = np.array([.80, -.60])     # the way the seas run: to the right and toward us
T = np.array([.60, .80])      # along the crests
P = np.array([-5.6, 20.0])    # the peak of the great wave
#        s0     t0    amp  wl   wr   Lf   Lb
SEAS = [(0.0,   0.0,  8.7, 15., 12.5, 3.3, 4.6),
        (11.8, -1.0,  2.7, 9.0, 12., 1.8, 3.6),
        (17.5, -8.0,  1.0, 6.0, 9.0, 1.2, 2.6),
        (-15., 38.0,  6.6, 15., 18., 2.8, 8.0),
        (-2.0, 52.0,  5.6, 13., 20., 2.6, 6.5),
        (-44., 74.0,  7.6, 26., 30., 4.5, 10.),
        (-12., 88.0,  6.2, 22., 28., 4.0, 9.0),
        ]


def sea(x, z, full=False):
    """Height of the water; with full also crest nearness, foam seed and wave coordinates."""
    x = np.asarray(x, f32)
    z = np.asarray(z, f32)
    s = (x - P[0]) * D[0] + (z - P[1]) * D[1]
    t = (x - P[0]) * T[0] + (z - P[1]) * T[1]
    s = s + .8 * N1(t / 17, s / 40) + .20 * N1(t / 4.6 + 3, s / 22)
    lump = 1 + .030 * N2(t / 6.0, s / 30) + .026 * N2(t / 1.9, s / 12)
    h = np.zeros(np.broadcast(x, z).shape, f32)
    thin = np.zeros_like(h)
    lip = np.zeros_like(h)
    cave = np.zeros_like(h)
    for s0, t0, A, wl, wr, Lf, Lb in SEAS:
        q = s - s0 - .012 * (t - t0) ** 2 * (t < t0)
        u = t - t0
        a = A * np.exp(-(np.abs(u) / np.where(u < 0, wl, wr)) ** 2.3) * lump
        front = np.exp(-np.maximum(q, 0) / Lf)
        back = np.exp(-(np.minimum(q, 0) / Lb) ** 2)
        p = np.where(q > 0, front, back)
        trough = np.exp(-((q - 3.2 * Lf) / (1.6 * Lf)) ** 2)
        h = np.maximum(h, a * p) + .25 * np.minimum(h, a * p) - .10 * a * trough
        if full:
            thin = np.maximum(thin, np.where(q > -.3, np.exp(-np.maximum(q, 0) / (.62 * Lf)), 0) * a / 9)
            lip = np.maximum(lip, np.exp(-(q / (.35 + .05 * A)) ** 2) * np.clip(a / 5, 0, 1))
            # where the crest has begun to come down over its own face
            reach = .17 * A * np.exp(-((u + .5) / (.50 * wr)) ** 2) * (.72 + .22 * N3(t / 2.3, s0) + .16 * N3(t / .8, s0 + 3) + .10 * N1(t / .33, s / 6))
            reach = np.maximum(reach, .02)
            cave = np.maximum(cave, np.where(q > 0, np.exp(-np.maximum(q - reach, 0) / (.20 * A)) * ss(.03, .12, reach / A), 0))
    far = ss(24, 60, z)
    ph = s / 27 + .22 * N3(t / 40, s / 60)
    fr = ph - np.floor(ph)
    tr = np.where(fr < .72, np.exp(-((.72 - fr) / .30) ** 2), np.exp(-(fr - .72) / .09))
    am = np.clip(2.6 + 1.3 * N2(t / 34, s / 30 + 9), .3, 6)
    h = h + far * am * tr * .8
    # chop riding on the seas
    c1 = 1 - np.abs(N1(s / 4.4 + .3 * N2(t / 6, s / 6), t / 7.5)) * 1.1
    c2 = 1 - np.abs(N2(s / 1.8 + .4 * N1(t / 3, s / 3), t / 3.4)) * 1.1
    c3 = 1 - np.abs(N3(s / .75 + .3 * N1(t / 1.4, s / 1.4), t / 1.5)) * 1.1
    k = np.exp(-z / 90)
    h = h + .34 * c1 * k + .15 * c2 * np.exp(-z / 45) + .055 * c3 * np.exp(-z / 22)
    if full:
        thin = np.maximum(thin, far * am / 9 * np.where(fr > .70, np.exp(-(fr - .72) / .06), 0))
        lip = np.maximum(lip, far * np.exp(-((fr - .72) / .035) ** 2) * np.clip(am / 3.4, 0, 1))
        return h, thin, lip, s, t, cave
    return h


def net(u, v, seed):
    """How far a place is from the threads of a net with rounded holes (0 on a thread, about 1 in the middle of a hole)."""
    r = np.random.default_rng(seed)
    n = 48
    jy, jx = np.mgrid[0:n, 0:n]
    p = np.stack([jx.ravel(), jy.ravel()], 1) + .5 + r.uniform(-.46, .46, (n * n, 2))
    q = np.stack([np.mod(u, n).ravel(), np.mod(v, n).ravel()], 1).clip(0, n - 1e-3)
    d, _ = cKDTree(p, boxsize=n).query(q, k=3)
    a = 1 / (1 / np.maximum(d[:, 1] - d[:, 0], 1e-4) + 1 / np.maximum(d[:, 2] - d[:, 0], 1e-4))      # rounds the corners
    return (a * 2.6).reshape(u.shape).astype(f32)


def look_at_sea():
    """For every pixel of the picture: where the eye meets the water (or not)."""
    K = 1300
    zk = np.geomspace(3.2, 900, K).astype(f32)
    px = GX[0]
    X = (px[:, None] - CX) / F * zk[None]
    h = sea(X, np.broadcast_to(zk, X.shape))
    ys = HY - F * (h - EYE) / zk
    top = np.minimum.accumulate(ys, 1)          # the skyline so far, going away from us
    Z = np.full((h2, w2), np.inf, f32)
    rows = GY[:, 0]
    for i in range(w2):
        k = np.searchsorted(-top[i], -rows, side='left')      # first k with top <= row
        ok = k < K
        k0 = np.maximum(k, 1)
        kk = np.minimum(k0, K - 1)
        a, b = ys[i, kk - 1], ys[i, kk]
        w = np.clip((a - rows) / np.where(np.abs(a - b) < 1e-4, 1, a - b), 0, 1)
        Z[ok, i] = (zk[kk - 1] + (zk[kk] - zk[kk - 1]) * w)[ok]
    return Z


# ---------------------------------------------------------------- the sky
BONE, SULF = col(.95, .89, .71), col(.78, .66, .39)
SLATE, DEEPS = col(.235, .262, .300), col(.125, .145, .190)


SUN = (742, 368)      # where the light breaks through


def sky():
    y, x = GY, GX
    # everything leans with the wind
    u, v = (x + .6 * y) / 300, y / 175
    big = N3.fbm(u, v, 5, .5)
    # heaped cloud: rounded lumps with creases between them
    heap, g = 0, 1.
    for o in range(4):
        k = 1.9 ** o
        heap = heap - g * np.abs(N1(u * 1.15 * k + 3.1 * o + .22 * N2(u * k, v * k), v * 1.25 * k + 1.7 * o + .22 * N3(u * k, v * k)))
        g *= .52
    heap = blur(heap, 1.2)
    gy, gx = np.gradient(blur(heap, 2.2))
    dx, dy = SUN[0] - x, SUN[1] - y
    m = np.hypot(dx, dy) + 30
    warm = np.clip(-(gx * dx + gy * dy) / m * 14, -1, 1)      # sides turned to the light
    cool = np.clip((gx * .45 + gy * .9) * 12, -1, 1)          # tops, under what is left of the day
    # the under edge of the wall of cloud: long and low, torn
    edge = 226 + 120 * ((x - 760) / 600) ** 2
    edge = edge + 16 * N2.fbm(x / 230 + y / 400, x * 0 + 1.3, 3, .5) + 20 * big + 20 * (heap + 1.2)
    under = ss(-12, 20, y - edge)                 # 1 in the open light
    lx = np.exp(-((x - 740) / 400) ** 2)
    glow = np.exp(-((x - 740) / 285) ** 2 - ((y - 350) / 104) ** 2)
    light = mix(col(.50, .45, .35), SULF, lx[..., None])
    light = mix(light, BONE, np.clip(glow * 1.75 + .08 * big, 0, 1)[..., None])
    bars = ss(.1, 1.1, N2.fbm((x + .3 * y) / 330, y / 26, 4, .55))
    light = mix(light, col(.46, .42, .37), (.60 * bars * (1 - .72 * glow))[..., None])
    # the wall
    lum = np.clip(.40 + .26 * cool + .20 * big, 0, 1)
    lum = lum * mix(1.0, .62, ss(20, 250, y)) + .16 * ss(760, 0, x) * ss(300, 0, y)
    wall = mix(DEEPS, SLATE * 1.15, ss(.08, .66, lum)[..., None])
    wall = mix(wall, col(.43, .435, .43), (.85 * ss(.58, .98, lum))[..., None])
    wall = mix(wall, col(.265, .19, .175), (.30 * ss(-.2, 1.5, N2(u * .8, v * .8)) * ss(420, 100, y))[..., None])
    near = np.exp(-(m / 300) ** 2)
    rim = np.exp(-np.maximum(edge - y, 0) / 34) * lx
    wall = mix(wall, col(.62, .52, .34), np.clip(rim * (.20 + .70 * np.maximum(warm, 0)) + near * .30 * np.maximum(warm, 0), 0, .8)[..., None])
    c = mix(wall, light, under[..., None])
    # rain hanging out of the wall, far right and far left
    rs = N1.fbm((x + .5 * y) / 60, y / 900, 3, .5)
    rain = (ss(900, 1120, x + .4 * y) + .8 * ss(330, 60, x - .1 * y)) * ss(200, 330, y)
    c = mix(c, mix(col(.215, .24, .27), col(.35, .35, .33), ss(-1, 1.8, rs)[..., None]), np.clip(rain, 0, .85)[..., None])
    return c.astype(f32)


# ---------------------------------------------------------------- the cliff
def ridge(pts, x, rough, seed):
    p = np.array(pts, f32)
    y = np.interp(x, p[:, 0], p[:, 1])
    n = Noise(seed)
    return y + rough * (n.fbm(x / 60, x * 0 + .5, 4, .5)) * ss(p[0, 0], p[0, 0] + 60, x)


FIRE = (1031, 258)


def cliffs(c):
    """The far headland with its fire, then the near wall of rock. Returns the picture and which rock is where."""
    y, x = GY, GX
    xs = GX[0]
    which = np.zeros((h2, w2), np.int8)
    a = ridge([(958, 436), (966, 396), (980, 372), (986, 318), (1000, 300), (1006, 272), (1024, 266), (1052, 267), (1084, 256), (1150, 236), (1360, 170)], xs, 2.0, 31)
    b = ridge([(1090, 440), (1104, 404), (1112, 338), (1134, 318), (1142, 246), (1160, 226), (1168, 162), (1206, 150), (1222, 112), (1290, 98), (1310, 66), (1360, 58)], xs, 3.5, 32)
    for i, (top, lit, dark, haze) in enumerate([(a, col(.430, .425, .385), col(.215, .232, .250), .42), (b, col(.470, .420, .320), col(.105, .115, .132), .12)]):
        m = ss(-1.5, 1.5, y - top[None])
        d = y - top[None]
        # blocks of rock, tall and narrow, each face turned a little more or less to the light; beds cut across them
        rr = np.random.default_rng(70 + i)
        bw, bh = [(30., 74.), (44., 104.)][i]
        px, py = np.meshgrid(np.arange(930, W + 60, bw), np.arange(20, 480, bh))
        px = px + rr.uniform(-.5, .5, px.shape) * bw + .10 * (250 - py)
        py = py + rr.uniform(-.5, .5, px.shape) * bh
        fx, fy = x + 5 * N3(x / 40, y / 50), y + 9 * N1(x / 30, y / 60)
        k = x > 930
        dd, ii = cKDTree(np.stack([px.ravel() / bw, py.ravel() / bh], 1)).query(np.stack([fx[k] / bw, fy[k] / bh], 1), k=2)
        edge, turn, tone = np.ones_like(x), np.zeros_like(x), np.zeros_like(x)
        edge[k] = dd[:, 1] - dd[:, 0]
        turn[k] = (fx[k] - px.ravel()[ii[:, 0]]) / bw
        tone[k] = rr.random(px.size)[ii[:, 0]]
        lum = .10 + .50 * tone * ss(.55, -.35, turn) + .36 * ss(-.05, -.5, turn) + .07 * N2.fbm(x / 26, y / 50, 3, .5)
        lum = lum * (1 - .60 * ss(.16, .02, edge))
        beds = (y + .22 * x) / 37 + .5 * N2(x / 110, y / 90)
        beds = beds - np.floor(beds)
        lum = lum * (1 - .30 * ss(.72, .95, beds)) + .09 * ss(.25, .05, beds)
        lum = lum * mix(1.25, .50, ss(0, 300, x - (975 + 125 * i)))
        lum = np.clip(lum + .30 * np.exp(-np.maximum(d, 0) / 6), 0, 1)
        k = mix(dark, lit, lum[..., None])
        k = mix(k, col(.33, .345, .35), (haze * (.35 + ss(300, 440, y)))[..., None])
        c = mix(c, k, m[..., None])
        which[m > .5] = i + 1
    return c, which


# ---------------------------------------------------------------- color and depth study
def study():
    y, x = GY, GX
    S = sky()
    # mirror of the sky the water sees, soft
    sm = blur(S[::2, ::2], 7)
    C, rock = cliffs(S.copy())
    Z = look_at_sea()
    wet = np.isfinite(Z)
    rock = np.where(wet, 0, rock)
    z = np.where(wet, Z, 900)
    X = (x - CX) / F * z
    h, thin, lip, s, t, cave = sea(X, z, True)
    e = np.maximum(.03, z * .0022)
    hx = (sea(X + e, z) - sea(X - e, z)) / (2 * e)
    hz = (sea(X, z + e) - sea(X, z - e)) / (2 * e)
    nn = 1 / np.sqrt(hx * hx + hz * hz + 1)
    nx, ny, nz = -hx * nn, nn, -hz * nn
    r = np.sqrt(X * X + (h - EYE) ** 2 + z * z)
    vx, vy, vz = X / r, (h - EYE) / r, z / r
    cosv = np.clip(-(vx * nx + vy * ny + vz * nz), 0, 1)
    dn = -cosv
    rx, ry, rz = vx - 2 * dn * nx, vy - 2 * dn * ny, vz - 2 * dn * nz
    ahead = ss(.05, .35, rz)
    rzz = np.maximum(rz, .08)
    qx = np.clip((CX + F * rx / rzz) / 4, 0, W // 4 - 1)
    qy = np.clip((HY - F * np.abs(ry) / rzz * .8 - 10) / 4, 0, H // 4 - 1)
    R = np.stack([ndi.map_coordinates(sm[..., i], [qy, qx], order=1, mode='nearest') for i in range(3)], -1)
    R = mix(mix(col(.150, .175, .205), col(.27, .30, .32), ss(.2, 1, ry)[..., None]), R, ahead[..., None])
    fres = .05 + .95 * (1 - cosv) ** 4
    body = mix(col(.066, .116, .138), col(.135, .212, .208), ss(-1.5, 6, h)[..., None])
    # light through the thin top of the wave
    toward = np.exp(-((x - 740) / 420) ** 2)
    tl = np.clip(thin * (.35 + 1.0 * np.exp(-((x - 700) / 250) ** 2)), 0, 1)
    body = mix(body, col(.190, .300, .262), np.clip(tl * 1.5, 0, 1)[..., None])
    body = mix(body, col(.50, .575, .40), ss(.30, .85, tl)[..., None])
    w = mix(body, R, np.clip(fres * .92, 0, 1)[..., None])
    # ---- foam: skeins drawn up the face, marbled in the hollows
    ws, wt = s + .55 * N1(t / 2.6, s / 2.6) + .2 * N2(t / .9, s / .9), t + .6 * N2(t / 2.6 + 4, s / 2.6) + .2 * N3(t / .9, s / .9)
    front = ss(.15, .9, nx * D[0] + nz * D[1])
    v1, v2 = np.ones_like(h), np.ones_like(h)
    k = wet & (z < 120)
    v1[k] = net((wt / mix(2.3, 1.7, front))[k], (ws / mix(2.0, 3.6, front))[k], 21)
    v2[k] = net((wt / .85 + .5 * N2(t, s))[k], (ws / mix(.8, 1.35, front))[k], 22)
    patch = N2.fbm(t / 10 + 2.4, s / 12, 3, .5)
    dens = np.clip(.52 + .42 * patch + .55 * lip + .22 * ss(3.0, -1, h) - .24 * ss(720, 1000, y + .15 * x), 0, 1.5)
    near = np.exp(-z / 60)
    web = ss(.46 * dens + .05, .12 * dens, v1) + .55 * ss(.44 * dens, .08 * dens, v2) * ss(.45, 1.0, dens)
    web = np.clip(web * ss(.12, .65, dens), 0, 1) * mix(.35, 1, near)
    torn = np.clip(lip * 1.35 + .28 * N1.fbm(t / .9, s / .7, 3, .6) * (lip > .05), 0, 1)
    w = w * (1 - (.72 * cave)[..., None] * col(1, .95, .9))
    foam = np.clip(np.maximum(web * .80 * (1 - .75 * cave), ss(.45, .95, torn)), 0, 1)
    # foam is bone where the sky's light finds it, slate blue in the shade
    lit = np.clip(.30 + .55 * (nx * -.42 + ny * .52 + nz * .74) + .35 * tl, 0, 1) * mix(.66, 1.06, toward)
    fc = mix(col(.395, .440, .445), col(.66, .655, .595), ss(.10, .66, lit)[..., None])
    fc = mix(fc, col(.93, .885, .75), ss(.60, 1.0, lit)[..., None])
    w = mix(w, fc, (foam * .93)[..., None])
    # dusk under the great wave and along the bottom
    sink = ss(600, 1040, y) * .30 + .20 * ss(300, 0, x) * ss(300, 700, y) + .16 * ss(980, 1360, x)
    w = w * (1 - sink[..., None] * col(1.0, .92, .84))
    # air between: salt haze by distance
    hz_ = (1 - np.exp(-np.maximum(z - 26, 0) / 150))
    hc = mix(col(.40, .40, .37), col(.74, .66, .45), np.exp(-((x - 745) / 260) ** 2)[..., None])
    hc = mix(hc, col(.25, .275, .30), ss(860, 1080, x)[..., None])
    w = mix(w, hc, (hz_ * .72)[..., None])
    C = np.where(wet[..., None], w, C)
    depth = np.where(wet, np.log(z), np.where(rock == 2, 9.0, np.where(rock == 1, 10., 11.))).astype(f32)
    # which way the water runs, on the canvas
    ds = hx * D[0] + hz * D[1]
    zz = z * z
    ux = F * (D[0] * z - X * D[1]) / zz
    uy = -F * (ds * z - (h - EYE) * D[1]) / zz
    dt = hx * T[0] + hz * T[1]
    ax = F * (T[0] * z - X * T[1]) / zz
    ay = -F * (dt * z - (h - EYE) * T[1]) / zz
    return dict(C=np.clip(C, 0, 1).astype(f32), depth=depth, wet=wet, rock=rock, z=z, lip=np.where(wet, lip, 0), foam=np.where(wet, foam, 0), web=np.where(wet, np.clip(web, 0, 1), 0), cave=np.where(wet, cave, 0),
                ux=ux, uy=uy, ax=ax, ay=ay, front=front, h=h, s=s, t=t, tl=tl)


# ---------------------------------------------------------------- the brush
def up(a, order=1):
    """Half-size study to full size."""
    if a.ndim == 3:
        return np.stack([up(a[..., i], order) for i in range(a.shape[2])], -1)
    return np.asarray(Image.fromarray(a.astype(f32), 'F').resize((W, H), Image.BICUBIC if order else Image.NEAREST))


def grain_of(st):
    """Which way the brush goes at each place."""
    C, wet, rock = st['C'], st['wet'], st['rock']
    # water: along the run of the sea, up and down the faces
    m = np.hypot(st['ux'], st['uy']) + 1e-6
    ux, uy = st['ux'] / m, st['uy'] / m
    flip = np.where(uy < 0, -1, 1)
    ux, uy = ux * flip, uy * flip
    k = .22 * N1(GX / 90, GY / 60)
    ux, uy = ux * np.cos(k) - uy * np.sin(k), ux * np.sin(k) + uy * np.cos(k)
    fw = blur(np.where(wet, st['web'], 0), 1.0)
    gy, gx = np.gradient(fw)
    J = [blur(q, 3) for q in (gx * gx, gy * gy, gx * gy)]
    th = .5 * np.arctan2(2 * J[2], J[0] - J[1]) + np.pi / 2
    co = np.hypot(J[0] - J[1], 2 * J[2]) / (J[0] + J[1] + 1e-6) * ss(.10, .5, blur(st['web'], 3)) * 1.6
    a = np.arctan2(uy, ux)
    a = .5 * np.arctan2(np.sin(2 * a) + co * np.sin(2 * th), np.cos(2 * a) + co * np.cos(2 * th))
    ux, uy = np.cos(a), np.sin(a)
    # sky: along the forms of the cloud, else down the wind
    L = blur(C @ col(.3, .5, .2), 5)
    gy, gx = np.gradient(L)
    J = [blur(q, 7) for q in (gx * gx, gy * gy, gx * gy)]
    th = .5 * np.arctan2(2 * J[2], J[0] - J[1]) + np.pi / 2
    co = np.hypot(J[0] - J[1], 2 * J[2]) / (J[0] + J[1] + 1e-6)
    base = np.deg2rad(-15) + .22 * N2(GX / 330, GY / 220)
    base = np.where((GY > 300) & (GX > 420) & (GX < 1010), np.deg2rad(-3) + .1 * N2(GX / 160, GY / 60), base)
    a = np.stack([np.cos(2 * base) * .75 + np.cos(2 * th) * co * .55, np.sin(2 * base) * .75 + np.sin(2 * th) * co * .55])
    a = .5 * np.arctan2(blur(a[1], 3), blur(a[0], 3))
    # rock: down the fissures, with some strokes along the beds
    fall = np.deg2rad(97) + .12 * N3(GX / 60, GY / 70)
    beds = np.deg2rad(-13) + .2 * N3(GX / 60, GY / 70)
    b = np.where(N1(GX / 70, GY / 26) > 1.0, beds, fall)
    a = np.where(rock > 0, b, a)
    return up(np.where(wet, ux, np.cos(a)), 0), up(np.where(wet, uy, np.sin(a)), 0)


class Canvas:
    def __init__(self, ground):
        self.im = Image.fromarray((np.clip(ground, 0, 1) * 255).astype(np.uint8))
        self.hi = Image.new('L', (W, H), 90)
        self.d, self.dh = ImageDraw.Draw(self.im), ImageDraw.Draw(self.hi)

    def strokes(self, r, sx, sy, C, dirs, depth, wide, long, nb, M=9, jit=.03, own=.35, stop=.16, near=.16, skip=.05, load=1., tint=None, thick=None):
        """Lay one stroke at each place: a path that follows the grain and stops at an edge, drawn hair by hair."""
        n = len(sx)
        if not n:
            return
        DX, DY = dirs
        ix = lambda q: np.clip(q, 0, W - 1).astype(np.int32)
        iy = lambda q: np.clip(q, 0, H - 1).astype(np.int32)
        wide = np.broadcast_to(np.asarray(wide, f32), n) * r.uniform(.72, 1.25, n)
        long = np.broadcast_to(np.asarray(long, f32), n) * r.uniform(.6, 1.35, n)
        c0, d0 = C[iy(sy), ix(sx)], depth[iy(sy), ix(sx)]
        half = M // 2
        PX, PY = np.zeros((n, M), f32), np.zeros((n, M), f32)
        QX, QY = np.zeros((n, M), f32), np.zeros((n, M), f32)
        PX[:, half], PY[:, half] = sx, sy
        QX[:, half], QY[:, half] = DX[iy(sy), ix(sx)], DY[iy(sy), ix(sx)]
        for way in (1, -1):
            x, y = sx.copy(), sy.copy()
            vx, vy = QX[:, half].copy(), QY[:, half].copy()
            live = np.ones(n, bool)
            for k in range(1, half + 1):
                gx, gy = DX[iy(y), ix(x)], DY[iy(y), ix(x)]
                sg = np.where(gx * vx + gy * vy < 0, -1, 1)
                gx, gy = .7 * gx * sg + .3 * vx, .7 * gy * sg + .3 * vy
                m = np.hypot(gx, gy) + 1e-6
                gx, gy = gx / m, gy / m
                tx, ty = x + way * gx * long / (M - 1), y + way * gy * long / (M - 1)
                live &= (np.abs(depth[iy(ty), ix(tx)] - d0) < near) & (np.abs(C[iy(ty), ix(tx)] - c0).max(1) < stop)
                x, y = np.where(live, tx, x), np.where(live, ty, y)
                vx, vy = np.where(live, gx, vx), np.where(live, gy, vy)
                j = half + way * k
                PX[:, j], PY[:, j], QX[:, j], QY[:, j] = x, y, vx, vy
        # a stroke stopped at once by an edge on both sides would only leave a chip
        run = np.hypot(PX[:, -1] - PX[:, 0], PY[:, -1] - PY[:, 0])
        k = run > np.minimum(wide * 1.2, .3 * long)
        jit = np.broadcast_to(np.asarray(jit, f32), n)[k]
        t2 = None if tint is None else (lambda c: tint(c, k))
        self.hairs(r, PX[k], PY[k], QX[k], QY[k], wide[k], nb, C, c0[k], jit, own, skip, load, t2)

    def hairs(self, r, PX, PY, QX, QY, wide, nb, C, c0, jit=.03, own=.35, skip=.05, load=1., tint=None, ends=(.16, .26)):
        """The hairs of each stroke, side by side along its path, uneven at both ends."""
        n, M = PX.shape
        ix = lambda q: np.clip(q, 0, W - 1).astype(np.int32)
        iy = lambda q: np.clip(q, 0, H - 1).astype(np.int32)
        o = (np.arange(nb) + .5) / nb - .5
        off = o[None] * wide[:, None] + r.normal(0, .06, (n, nb)) * wide[:, None]
        e = np.abs(o[None]) * 2
        t0 = np.clip(r.uniform(0, ends[0], (n, nb)) + .10 * e ** 2, 0, .45) * (M - 1)
        t1 = (1 - np.clip(r.uniform(0, ends[1], (n, nb)) + .12 * e ** 2, 0, .45)) * (M - 1)
        m = 7
        tt = t0[..., None] + (t1 - t0)[..., None] * np.linspace(0, 1, m)
        i = np.minimum(tt.astype(np.int32), M - 2)
        fr = (tt - i).astype(f32)
        row = np.arange(n)[:, None, None]
        g = lambda A: A[row, i] * (1 - fr) + A[row, i + 1] * fr
        nx, ny = -g(QY), g(QX)
        bx, by = g(PX) + nx * off[..., None], g(PY) + ny * off[..., None]
        mid = m // 2
        cb = C[iy(by[..., mid]), ix(bx[..., mid])]
        c = c0[:, None] * (1 - own) + cb * own
        jit = np.broadcast_to(np.asarray(jit, f32), n)[:, None, None]
        # two pigments that never quite mixed: a warm and a cool
        c = c * (1 + r.normal(0, 1.7, (n, 1, 1)) * jit) + r.normal(0, .28, (n, 1, 1)) * jit * col(1, .15, -1) + r.normal(0, 1, (n, nb, 1)) * jit * (.35 + c)
        if tint is not None:
            c = tint(c)
        # toward its end the hair runs dry and takes the color of what is there
        ce = C[iy(by[..., -1]), ix(bx[..., -1])]
        c2 = (np.clip(c * .62 + ce * .38, 0, 1) * 255).astype(int).tolist()
        c3 = (np.clip(c * .30 + ce * .70, 0, 1) * 255).astype(int).tolist()
        c = (np.clip(c, 0, 1) * 255).astype(int)
        lum = c.mean(-1) / 255
        hh = 60 + 95 * lum * load + r.normal(0, 26, (n, nb)) + r.normal(0, 10, (n, 1))
        hh = np.clip(hh, 5, 250).astype(int)
        wd = np.maximum(1, np.round(wide / nb * 1.55)).astype(int)
        keep = r.random((n, nb)) >= skip
        pts = np.stack([bx, by], -1).reshape(n, nb, m * 2).round(1).tolist()
        c, hh, wd, keep = c.tolist(), hh.tolist(), wd.tolist(), keep.tolist()
        L1, L2 = self.d.line, self.dh.line
        for a in range(n):
            wa = wd[a]
            for b in range(nb):
                if keep[a][b]:
                    q = pts[a][b]
                    if wa < 2:
                        L1(q, tuple(c[a][b]), wa)
                        L2(q, hh[a][b], wa)
                        continue
                    w2_, w3_ = (wa * 2 + 1) // 3, max(1, wa // 3)
                    L1(q[8:], tuple(c3[a][b]), w3_)
                    L1(q[6:12], tuple(c2[a][b]), w2_)
                    L1(q[:4], tuple(c[a][b]), w2_)
                    L1(q[2:10], tuple(c[a][b]), wa)
                    L2(q[8:], hh[a][b] // 2 + 40, w3_)
                    L2(q[:10], hh[a][b], w2_)


    def glaze(self, C, much):
        """Bring the drawing back through the broad paint."""
        a = np.asarray(self.im, f32)
        a = a + (C * 255 - a) * much[..., None]
        self.im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        self.d = ImageDraw.Draw(self.im)

    def soften(self, sigma, much):
        """Go over it with a dry badger brush, while it is wet."""
        a = np.asarray(self.im, f32)
        b = np.stack([ndi.gaussian_filter(a[..., i], sigma) for i in range(3)], -1)
        a = a + (b - a) * much[..., None]
        self.im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        q = np.asarray(self.hi, f32)
        q = q + (ndi.gaussian_filter(q, sigma) - q) * np.clip(much * 1.25, 0, 1)
        self.hi = Image.fromarray(q.astype(np.uint8))
        self.d, self.dh = ImageDraw.Draw(self.im), ImageDraw.Draw(self.hi)


def seeds(r, gap, keep=None):
    """Places for the brush, spread evenly but not in rows; keep is how likely each place is."""
    y, x = np.mgrid[gap / 2:H:gap, gap / 2:W:gap]
    x = (x + r.uniform(-.6, .6, x.shape) * gap).ravel()
    y = (y + r.uniform(-.6, .6, y.shape) * gap).ravel()
    x, y = np.clip(x, 0, W - 1).astype(f32), np.clip(y, 0, H - 1).astype(f32)
    o = r.permutation(len(x))
    x, y = x[o], y[o]
    if keep is not None:
        k = r.random(len(x)) < keep[y.astype(int), x.astype(int)]
        x, y = x[k], y[k]
    return x, y


def tooth(seed):
    """The weave of the canvas, that a dry brush catches on."""
    r = np.random.default_rng(seed)
    a = ndi.gaussian_filter(r.normal(size=(H, W)).astype(f32), (.9, 1.5))
    a = a / a.std()
    y, x = np.mgrid[0:H, 0:W].astype(f32)
    weave = np.sin(x * 2 * np.pi / 5.2) * np.sin(y * 2 * np.pi / 5.2)
    return .5 + .22 * a + .04 * weave


def crest(i, t):
    """Where the crest of sea number i stands on the canvas, and how many pixels a meter is there."""
    s0, t0, A, wl, wr, Lf, Lb = SEAS[i]
    u = t - t0
    q = s0 + .012 * u ** 2 * (u < 0)
    s = q.copy()
    for _ in range(4):
        s = q - .8 * N1(t / 17, s / 40) - .20 * N1(t / 4.6 + 3, s / 22)
    x, z = P[0] + s * D[0] + t * T[0], P[1] + s * D[1] + t * T[1]
    h = sea(x, z)
    a = A * np.exp(-(np.abs(u) / np.where(u < 0, wl, wr)) ** 2.3)
    return CX + F * x / z, HY - F * (h - EYE) / z, F / z, a, z


def along(i, r, n, lo, hi):
    """Places along crest number i, spread evenly to the eye, fewer where the sea is lower."""
    t = np.linspace(lo, hi, 500)
    x, y, sc, a, z = crest(i, t)
    c = np.cumsum(sc * a * (.25 + a / a.max()) * ss(lo, lo + .45 * (hi - lo) * (i == 1) + .01, t))
    return np.interp(r.uniform(0, c[-1], n), c, t)


def seen(x, y, z, far):
    """Is this bit of crest in sight, or behind a nearer sea?"""
    ok = (x > -200) & (x < W + 60)
    f = far[np.clip(y - 5, 0, H - 1).astype(int), np.clip(x, 0, W - 1).astype(int)]
    return ok & (z < f * 1.05)


def lips(cv, r, C, far):
    """The crests come down: water thrown forward in arcs, light on the crown and gray beneath."""
    tau = np.linspace(0, 1, 9)[None]
    for part in range(3):
        if part == 1:       # the gray under-paint of the fall is blended before the lights go on
            cv.soften(1.8, np.full((H, W), .55, f32))
        for i, k in ((5, 60), (4, 130), (3, 160), (0, 900), (1, 420)):
            s0, t0, A, wl, wr, Lf, Lb = SEAS[i]
            t = np.sort(along(i, r, k, t0 - [.95, .80][i == 1] * wl, t0 + .80 * wr))[::-1]       # far ones first
            x, y, sc, a, z = crest(i, t)
            u = t - t0
            big = np.exp(-((u + .5) / (.52 * wr)) ** 2)
            fing = np.clip(.82 + .30 * N3(t / 2.3, t * 0 + i) + .30 * N3(t / .8, t * 0 + 3) + .15 * N2(t / .3, t * 0 + 3), .12, 1.7)
            go = a * (.08 + .16 * big) * fing * sc * r.uniform(.75, 1.15, k)
            dn = a * (.05 + .25 * big) * fing * sc * r.uniform(.7, 1.15, k)
            part_len = [1.0, .80, .50][part]
            q = tau * part_len * r.uniform([.8, .45, .5][part], 1.1, (k, 1))
            back = a * r.uniform(.0, .06, k) * sc
            X = x[:, None] - back[:, None] + (go + back)[:, None] * q
            Y = y[:, None] + sc[:, None] * .10 - r.uniform(-.02, .17, k)[:, None] * dn[:, None] * np.sin(np.pi * np.minimum(q * 1.6, 1)) + dn[:, None] * q ** 2.1
            gx, gy = np.gradient(X, axis=1), np.gradient(Y, axis=1)
            m = np.hypot(gx, gy) + 1e-3
            sun = np.exp(-((x - 700) / 470) ** 2) * [.5, .46, .36][part] + [.5, .56, .72][part]
            sun = sun * mix(.62, 1, np.exp(-np.maximum(y - 520, 0) / 260))
            base = [col(.355, .400, .408), col(.70, .695, .635), col(1.0, .97, .86)][part]
            c0 = base[None] * (sun * r.uniform(.84, 1.08, k))[:, None]
            c0 = c0 * mix(col(.86, .96, 1.03), col(1, 1, 1), np.clip(sun * 1.5 - .5, 0, 1)[:, None])
            against = np.exp(-((x - 730) / 150) ** 2) * (y < 460) * [.75, .55, 0][part]      # dark where the sky behind it is bright
            c0 = mix(c0, col(.30, .325, .285), against[:, None])
            ok = (a > .32 * A) & (r.random(k) < [1, .85, .35 + .65 * big][part] if part < 2 else (a > .4 * A) & (r.random(k) < .50 + .75 * big))
            size = np.hypot(X[:, -1] - X[:, 0], Y[:, -1] - Y[:, 0])
            w = np.minimum(np.clip(sc * a * [.034, .030, .027][part], 2, 26), size * .26)
            ok = ok & (size > [9, 13, 20][part])
            sel = ok & seen(x, y, z, far)
            nb = [6, 5, 4][part]
            cv.hairs(r, X[sel].astype(f32), Y[sel].astype(f32), (gx / m)[sel], (gy / m)[sel], w[sel], nb, C, c0[sel].astype(f32), jit=.035, own=.06, skip=[.05, .16, .22][part], load=[.8, 1.2, 1.7][part], ends=(.10, .42))


def spray(a, r, th, far):
    """Spindrift torn off the crests and blown flat: a dry brush dragged down the wind, catching on the weave."""
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    for i, n in ((5, 50), (4, 80), (3, 130), (0, 1500), (1, 420)):
        s0, t0, A, wl, wr, Lf, Lb = SEAS[i]
        t = along(i, r, n, t0 - [.9, .3][i == 1] * wl, t0 + .7 * wr)
        x, y, sc, am, z = crest(i, t)
        gust = np.clip(.55 + .6 * N2(t / 3.1, t * 0 + 5 + i), .05, 1.6)
        L = np.minimum(am * .80 * gust * sc, 330) * r.uniform(.2, 1.15, n)
        up_ = am * .055 * sc * r.normal(.6, .8, n)
        x0 = x + r.uniform(-.05, .16, n) * am * sc * .6
        y0 = y + r.uniform(-.045, .05, n) * am * sc
        val = np.clip(r.uniform(35, 150, n) * np.clip(gust, .3, 1), 0, 255)
        wd = np.clip(sc * .07 * r.uniform(.4, 1.6, n), 2, 7)
        for j in np.flatnonzero(seen(x, y, z, far)):
            pts = []
            for q in np.linspace(0, 1, 7):
                pts.append((x0[j] + L[j] * q, y0[j] - up_[j] * np.sin(q * 2.2) + .10 * L[j] * q * q))
            for m in range(6):
                if r.random() < .84 - .07 * m:
                    d.line([pts[m], pts[m + 1]], int(val[j] * (1 - m / 6.6)), max(1, int(round(wd[j] * (1 - m / 9)))))
    # the long veil: every crest trails its own smoke down the wind
    tr = Image.new('L', (W, H), 0)
    dt = ImageDraw.Draw(tr)
    for i in (3, 0, 1):
        s0, t0, A, wl, wr, Lf, Lb = SEAS[i]
        t = np.linspace(t0 - [.95, .05][i == 1] * wl, t0 + .8 * wr, 420)
        x, y, sc, am, z = crest(i, t)
        g = np.clip(.45 + .55 * N2(t / 2.2, t * 0 + 8 + i) + .3 * N1(t / .7, t * 0 + 2), 0, 1.5) * am / A * [1, .5, 0, .4][i]
        for j in np.flatnonzero(seen(x, y, z, far)):
            q = .028 * am[j] * sc[j]
            dt.line([(x[j], y[j] - q), (x[j], y[j] + .6 * q)], int(np.clip(150 * g[j], 0, 255)), 3)
    k = np.exp(-1 / 85.)
    tr = lfilter([1 - k], [1, -k], np.asarray(tr, f32) / 255, axis=1).astype(f32)
    tr = ndi.gaussian_filter(tr, 2.2)
    yy, xx = GY, GX
    tr = tr * (.35 + ss(-.5, 1.3, up(N3.fbm((xx - .6 * yy) / 210, (yy + .05 * xx) / 9, 3, .6))) * 1.5)
    # surf going up at the foot of the rocks
    su = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(su)
    for bx, by, hi, n in ((1112, 426, 96, 330), (1200, 432, 58, 170), (972, 430, 36, 90)):
        g = r.normal(0, .5, n)
        for j in range(n):
            v = hi * r.uniform(.3, 1.1) * np.exp(-g[j] ** 2)
            x0 = bx + g[j] * hi * .5 + r.normal(0, hi * .07)
            lean = g[j] * .35 + .22
            foot = by + abs(r.normal(0, 7)) - 3
            pts = [(x0 + lean * v * q + .10 * v * q * q, foot - v * (2.0 * q - 1.05 * q * q)) for q in (0, .3, .6, .9, 1.15)]
            for m in range(4):
                if r.random() < .8 - .5 * (abs(g[j]) > .75):
                    d.line([pts[m], pts[m + 1]], int(r.uniform(60, 190) * (1 - m / 5)), 2)
    B = ndi.gaussian_filter(np.asarray(su, f32) / 255, 1.0)
    A = np.asarray(im, f32) / 255
    veil = np.clip(ndi.gaussian_filter(A, 15) * 1.1, 0, .55) + np.clip(ndi.gaussian_filter(A, 4) * .5, 0, .3)
    dry = ss(.0, .42, ndi.gaussian_filter(A, (.8, 1.8)) * 1.5 - th * .60) * ss(.03, .15, A)
    grit = ndi.gaussian_filter(r.normal(size=(H, W)).astype(f32), 1.2)
    dry = np.maximum(dry, ss(.05, .75, B * 1.6 + .05 * grit / grit.std() * (B > .02)) * .8)
    veil = veil + ndi.gaussian_filter(B, 9) * .9
    x = np.arange(W, dtype=f32)[None]
    sun = np.exp(-((x - 740) / 380) ** 2)
    y = np.arange(H, dtype=f32)[:, None]
    tone = mix(col(.56, .58, .56), col(.93, .875, .71), (sun * mix(1, .6, ss(420, 700, y)))[..., None])
    a = mix(a, tone * .90, np.clip(veil * .46, 0, .5)[..., None])
    a = mix(a, tone * .97, np.clip(tr * 6.5, 0, .72)[..., None])
    return mix(a, tone * 1.04, (dry * .74)[..., None]), dry


def brushwork(st):
    r = np.random.default_rng(1741)
    C = np.clip(up(st['C']), 0, 1)
    depth = up(st['depth'], 0)
    wet, rock = up(st['wet'].astype(f32), 0), up(st['rock'].astype(f32), 0)
    G = grain_of(st)
    web = up(st['web'])
    hush = up(ss(560, 760, GY) * ss(760, 520, GX) * ss(150, 330, GX))             # here the water only turns over in the dark
    web = web * (1 - .75 * hush)
    Lm = C @ col(.3, .5, .2)
    busy = ndi.gaussian_filter(np.abs(Lm - ndi.gaussian_filter(Lm, 6)), 4)
    busy = np.clip(busy / .045, 0, 1) * (1 - .6 * hush)
    eye = up(np.exp(-((GX - 640) / 520) ** 2 - ((GY - 380) / 330) ** 2))
    small = lambda q, s_: blur(q[::2, ::2], s_).repeat(2, 0).repeat(2, 1)
    cv = Canvas(mix(small(C, 8), col(.21, .165, .125), .35))
    calm = lambda x, y, k: k * np.where(depth[y.astype(int), x.astype(int)] > 10.5, .55, 1)      # the sky is laid in quietly
    x, y = seeds(r, 25)
    cv.strokes(r, x, y, small(C, 5), G, depth, 46, 230, 15, jit=calm(x, y, .035), stop=.22, near=.30)
    x, y = seeds(r, 13)
    cv.strokes(r, x, y, small(C, 1.6), G, depth, 21, 130, 9, jit=calm(x, y, .03), stop=.17, near=.2)
    thin = np.clip(1.15 - Lm * 1.6, .25, .9)
    air = up((st['depth'] > 10.5).astype(f32))
    cv.soften(3.4, np.clip(thin * mix(.6, 1.1, air), 0, .9))
    cv.glaze(small(C, .7), mix(.40, .70, np.maximum(air, .8 * (rock > 0))))
    x, y = seeds(r, 8, np.clip(.10 + .8 * busy + .18 * wet - .25 * air + .7 * (rock > 0), 0, 1))
    cv.strokes(r, x, y, small(C, .5), G, depth, 10, 74, 5, jit=calm(x, y, .028), stop=.12, near=.14)
    cv.soften(2.0, np.clip(thin * mix(.75, 1.0, air), 0, .8))
    cv.glaze(small(C, .5), mix(.28, .42, air))
    # long pulls of the brush up the faces of the seas
    face = up(np.where(st['wet'], st['front'], 0))
    x, y = seeds(r, 13, np.clip(face * .42, 0, 1))
    flick = r.random(len(x))
    cv.strokes(r, x, y, small(C, 3.5), G, depth, 15, 260, 7, M=13, jit=.02, stop=.3, near=.35, skip=.12, own=.25, tint=lambda c, k: c * np.where(flick[k] < .55, .86, 1.12)[:, None, None])
    cv.soften(2.2, np.clip(thin * wet * .9, 0, .75))
    x, y = seeds(r, 5, np.clip((busy - .25) * (.30 + .75 * eye) * (1 - .5 * air) + .3 * (rock > 0), 0, .8))
    cv.strokes(r, x, y, C, G, depth, 5, 34, 3, jit=calm(x, y, .025), stop=.11, near=.10, load=1.2)
    # skeins of foam, long and following the water
    x, y = seeds(r, 7, np.clip((web - .30) * 1.1, 0, .8) * wet)
    cv.strokes(r, x, y, small(C, .6), G, depth, 8.5, 46, 4, jit=.03, stop=.16, near=.12, skip=.10, load=1.4, tint=lambda c, k: c * 1.06)
    x, y = seeds(r, 8, np.clip((web - .62) * 1.3, 0, .6) * wet)
    cv.strokes(r, x, y, C, G, depth, 5, 60, 3, M=11, jit=.04, stop=.2, near=.12, skip=.2, load=1.9, tint=lambda c, k: c * 1.20 + .02)
    far = up(st['z'], 0)
    lips(cv, r, C, far)
    return cv, r, far


def old(a, hi, dry):
    """Raking light on the paint, then three hundred years: varnish, cracks, grime."""
    y, x = np.mgrid[0:H, 0:W].astype(f32)
    h = ndi.gaussian_filter(np.asarray(hi, f32), .8) / 255 + .08 * ndi.gaussian_filter(dry, .8)
    gy, gx = np.gradient(h)
    a = a * (1 + np.clip((gx * .7 + gy * .9) * 1.1, -.14, .17))[..., None]
    a = a * (1 + .022 * np.sin(x * 2 * np.pi / 5.2) * np.sin(y * 2 * np.pi / 5.2))[..., None]
    lum = ndi.gaussian_filter(a @ col(.3, .5, .2), 3)
    # cracks: a net of islands, each broken again; plain in thick pale paint, nearly lost in the dark
    wx = x + 4 * up(N1(GX / 44, GY / 44)) + .9 * up(N2(GX / 16, GY / 16))
    wy = y + 4 * up(N2(GX / 44, GY / 44)) + .9 * up(N3(GX / 16, GY / 16))
    crack, r = 0, np.random.default_rng(1702)
    for gap, wide, much in ((58, .9, 1.0), (25, .7, .62)):
        gy_, gx_ = np.mgrid[-gap:H + 2 * gap:gap, -gap:W + 2 * gap:gap]
        p = np.stack([gx_.ravel(), gy_.ravel()], 1) + r.uniform(-.48, .48, (gx_.size, 2)) * gap
        d, _ = cKDTree(p).query(np.stack([wx.ravel(), wy.ravel()], 1).astype(f32), k=2)
        g = (d[:, 1] - d[:, 0]).reshape(H, W).astype(f32)
        ey, ex = np.gradient(ndi.gaussian_filter(g, 1.5))
        g = g / np.clip(np.hypot(ex, ey), .25, 2)          # every crack as thin as the next
        crack = np.maximum(crack, much * ss(wide * 1.9, .1, g))
    crack = crack * (.35 + .65 * ss(-.7, .9, up(N3(GX / 75, GY / 75))))
    crack = crack * mix(.20, 1, ss(.16, .60, lum))
    a = a * (1 - (.40 * crack)[..., None] * col(.85, .95, 1.0))
    a = np.clip(a, 0, 1) ** .945
    a = a + (.17 * ss(.40, .72, lum))[..., None] * a      # the lights are the thickest paint, and have kept best
    # varnish
    q = np.hypot((x - W * .52) / (W * .62), (y - H * .46) / (H * .66))
    coat = np.clip(.16 + .30 * ss(.55, 1.25, q) + .03 * up(N1(GX / 160, GY / 130)), 0, .6)[..., None]
    amber = a * col(1.05, .91, .66) + col(.030, .021, .008)
    a = mix(a, amber, np.clip(coat * 1.7, 0, 1))
    a = a * (1 - .26 * ss(.75, 1.35, q))[..., None]
    dirt = ss(H - 70, H, y + 10 * up(N2(GX / 50, GY / 30))) * .22
    a = mix(a, col(.14, .115, .085), dirt[..., None])
    return np.clip(a, 0, 1)


def paint(variant=0):
    st = study()
    cv, r, far = brushwork(st)
    a = blur(np.asarray(cv.im, f32) / 255, .55)
    a, dry = spray(a, r, tooth(5), far)
    # the fire on the point, a few dabs, its smoke laid over by the wind
    y, x = np.mgrid[0:H, 0:W].astype(f32)
    fx, fy = FIRE
    q = np.hypot(x - fx, (y - fy) * 1.1)
    sm = np.exp(-((y - (fy - 12 - .30 * (x - fx) + 5 * np.sin((x - fx) / 17))) / (4 + .10 * np.maximum(x - fx, 0))) ** 2) * ss(-2, 12, x - fx) * ss(120, 10, x - fx)
    a = mix(a, col(.17, .165, .17), (.42 * sm)[..., None])
    a = a + (.28 * np.exp(-(q / 9) ** 2) + .15 * np.exp(-(q / 32) ** 2))[..., None] * col(1, .50, .17)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for dx, dy, ln, wd, cc in ((-4, 6, 7, 3, (132, 60, 32)), (3, 6, 7, 3, (140, 62, 32)), (-3, 3, 9, 4, (214, 108, 44)), (2, 3, 13, 4, (222, 122, 46)), (-1, 4, 8, 4, (254, 220, 142)), (7, -9, 4, 2, (196, 92, 40))):
        d.line([(fx + dx, fy + dy), (fx + dx + ln * .38, fy + dy - ln)], cc, wd)
    b = np.asarray(im, f32) / 255
    a = b.copy()
    a[200:300, 980:1090] = blur(b[200:300, 980:1090], .8)
    return old(a, cv.hi, dry).astype(float)
