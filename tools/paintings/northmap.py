"""A painted map of the far north: a ragged coast, a dark sea, and drift ice closing to white."""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw

TITLE = 'The North, as far as known'
FRAME = 'plain worn'
VARIANTS = 1

H, W = 1000, 1360
S = 2                                   # the fine drawing is made at twice the size


# ---------------------------------------------------------------- small helpers
def _c(*v):
    return np.array(v, float)


def _smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _noise(rng, cell, octaves=4, aspect=1.0, gain=.5):
    """Soft cloud of values, mean 0, about -1..1. aspect > 1 stretches it sideways."""
    out = np.zeros((H, W))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        cy = max(cell / 2 ** o, 1.6)
        cx = cy * aspect
        g = rng.standard_normal((int(H / cy) + 4, int(W / cx) + 4)).astype(np.float32)
        im = Image.fromarray(g).resize((W, H), Image.BICUBIC, box=(1, 1, 1 + W / cx, 1 + H / cy))
        out += amp * np.asarray(im)
        tot += amp * amp
        amp *= gain
    return out / (np.sqrt(tot) * 1.6)


def _mix(a, b, t):
    t = t[..., None] if np.ndim(t) == 2 else t
    return a * (1 - t) + b * t


def _lum(a):
    return a @ np.array([.30, .59, .11])


# ---------------------------------------------------------------- the brush
class Brush:
    """One brush size: many bristly marks, ready turned to every angle."""
    N = 40

    def __init__(self, rng, length, width, kinds=5, dry=.5):
        self.marks = []
        R = int(np.ceil(np.hypot(length, width) / 2)) + 2
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(float)
        self.R, self.kinds = R, kinds
        for k in range(kinds):
            nb = max(int(width * 1.3), 4)
            load = np.clip(.75 + .35 * rng.standard_normal(nb), .1, 1.2)
            tone = ndi.gaussian_filter1d(rng.standard_normal(nb), .7)
            stop = .5 + dry * .5 * rng.random(nb)
            bend = rng.uniform(-.10, .10)
            row = []
            for a in range(self.N):
                t = np.pi * a / self.N
                u = (xx * np.cos(t) + yy * np.sin(t)) / (length / 2)
                v = (-xx * np.sin(t) + yy * np.cos(t)) / (width / 2)
                v = v + bend * (u * u - .3) * length / width
                b = np.clip((v + 1) / 2 * (nb - 1), 0, nb - 1)
                ld, tn, st = (np.interp(b, np.arange(nb), q) for q in (load, tone, stop))
                al = ld * _smooth(1.0, .72, np.abs(v)) * _smooth(-1, -.82, u) * _smooth(1.05, .3, u / (st + .25))
                al = np.clip(al, 0, 1)
                row.append((al.astype(np.float32), (al * tn).astype(np.float32)))
            self.marks.append(row)

    def lay(self, rng, img, hgt, study, ang, n, alpha=.85, vary=.05, hue=.02, where=None,
            thick=1.0, spread=.18, order=None):
        R = self.R
        if where is None:
            x = rng.integers(0, W, n)
            y = rng.integers(0, H, n)
        else:
            p = where.ravel().astype(float)
            cs = np.cumsum(p)
            if cs[-1] <= 0:
                return
            i = np.searchsorted(cs, rng.random(n) * cs[-1])
            y, x = np.divmod(np.minimum(i, H * W - 1), W)
        if order is not None:
            q = np.argsort(order[y, x] + rng.normal(0, .08, n))
            x, y = x[q], y[q]
        col = study[y, x] * (1 + vary * rng.standard_normal((n, 1))) + hue * rng.standard_normal((n, 3))
        a = np.round((ang[y, x] + spread * rng.standard_normal(n)) / np.pi * self.N).astype(int) % self.N
        k = rng.integers(0, self.kinds, n)
        al = alpha * rng.uniform(.6, 1.1, n)
        th = thick * (.35 + _lum(col))
        for j in range(n):
            m, t = self.marks[k[j]][a[j]]
            x0, y0 = x[j] - R, y[j] - R
            xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + 2 * R + 1, W), min(y0 + 2 * R + 1, H)
            if xa >= xb or ya >= yb:
                continue
            m = m[ya - y0:yb - y0, xa - x0:xb - x0]
            t = t[ya - y0:yb - y0, xa - x0:xb - x0]
            A = np.minimum(m * al[j], 1)[..., None]
            P = img[ya:yb, xa:xb]
            P += (col[j] * (1 + .10 * t[..., None]) - P) * A
            Q = hgt[ya:yb, xa:xb]
            Q += ((.5 + .5 * t) * th[j] - Q) * A[..., 0]


# ---------------------------------------------------------------- the invented coast
def _ragged(rng, pts, rough, levels, closed=False):
    p = np.array(pts, float)
    if closed:
        p = np.vstack([p, p[:1]])
    for _ in range(levels):
        d = p[1:] - p[:-1]
        L = np.hypot(d[:, 0], d[:, 1])[:, None]
        nrm = np.c_[-d[:, 1], d[:, 0]]
        f = np.clip(rng.normal(0, rough, (len(d), 1)), -2.2 * rough, 2.2 * rough)
        mid = (p[1:] + p[:-1]) / 2 + nrm * f * _smooth(3, 12, L) + rng.normal(0, .06, (len(d), 1)) * d
        q = np.empty((len(p) + len(mid), 2))
        q[0::2], q[1::2] = p, mid
        p = q
    return p


def _coast(rng):
    main = _ragged(rng, [(-40, 585), (60, 560), (128, 600), (176, 590), (214, 640), (190, 700), (262, 722),
                         (300, 770), (372, 762), (398, 838), (470, 852), (520, 806), (584, 792), (640, 822),
                         (668, 884), (760, 902), (828, 878), (870, 910), (960, 886), (1050, 896), (1118, 862),
                         (1150, 812), (1206, 800), (1250, 836), (1296, 800), (1320, 742), (1400, 720)], .17, 5)
    land = [np.vstack([main, [(1420, 1040), (-60, 1040)]])]
    isles = [((432, 772), 25, 14), ((478, 748), 12, 7), ((742, 812), 34, 17), ((700, 846), 13, 7), ((1226, 742), 27, 14),
             ((1180, 762), 10, 6), ((262, 640), 23, 13), ((296, 664), 9, 6), ((908, 852), 16, 8), ((92, 500), 30, 15),
             ((150, 520), 11, 7), ((1300, 668), 13, 7)]
    for (cx, cy), a, b in isles:
        t = np.linspace(0, 2 * np.pi, 8, endpoint=False) + rng.uniform(0, 1)
        r = rng.uniform(.65, 1.25, 8)
        land.append(_ragged(rng, np.c_[cx + a * r * np.cos(t), cy + b * r * np.sin(t)], .16, 3, True))
    return main, land


def _fill(polys):
    im = Image.new('L', (W * S, H * S), 0)
    d = ImageDraw.Draw(im)
    for p in polys:
        d.polygon([(x * S, y * S) for x, y in p], fill=255)
    return np.asarray(im.resize((W, H), Image.BOX), float) / 255


# ---------------------------------------------------------------- drift ice
def _track():
    P = np.array([(604, 786), (700, 742), (806, 690), (838, 610), (812, 530), (756, 462), (742, 392), (778, 330),
                  (762, 270), (716, 228), (694, 200), (700, 172)], float)
    t = np.linspace(0, 1, len(P))
    from scipy.interpolate import CubicSpline
    q = CubicSpline(t, P)(np.linspace(0, 1, 900))
    return q


def _ice(rng, track, land):
    """Labels of broken plates, and how near each point is to the edge of its own plate."""
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    pts = []
    y = -30.0
    while y < 720:
        step = 11 + 19 * _smooth(60, 560, y)
        n = int((W + 80) / (step * 1.45))
        pts.append(np.c_[np.linspace(-40, W + 40, n) + rng.normal(0, step * .5, n), y + rng.normal(0, step * .34, n)])
        y += step * .82
    pts = np.vstack(pts)
    big = []
    y = -60.0
    while y < 760:
        step = 26 + 52 * _smooth(40, 560, y)
        n = int((W + 120) / (step * 1.7))
        big.append(np.c_[np.linspace(-60, W + 60, n) + rng.normal(0, step * .6, n), y + rng.normal(0, step * .3, n)])
        y += step * .75
    big = np.vstack(big)
    sq = np.array([1, 1.7])
    _, par = cKDTree(big * sq).query(pts * sq + rng.normal(0, 7, pts.shape))
    broken = rng.random(len(big)) < (.18 + .30 * _smooth(230, 400, big[:, 1]) + .48 * _smooth(395, 450, big[:, 1]))
    grp = np.where(broken[par], len(big) + np.arange(len(pts)), par)
    wx, wy = _noise(rng, 26, 3) * 3.0, _noise(rng, 26, 3) * 2.2
    q = np.c_[(xx + wx).ravel(), ((yy + wy) * sq[1]).ravel()]
    _, near = cKDTree(pts * sq).query(q, workers=1)
    lab = grp[near].reshape(H, W)
    n = lab.max() + 1
    edge = np.zeros((H, W), bool)
    edge[:, 1:] |= lab[:, 1:] != lab[:, :-1]
    edge[1:] |= lab[1:] != lab[:-1]
    dist = ndi.distance_transform_edt(~edge)
    cnt = np.maximum(np.bincount(lab.ravel(), minlength=n), 1)
    cx = np.bincount(lab.ravel(), xx.ravel(), n) / cnt
    cy = np.bincount(lab.ravel(), yy.ravel(), n) / cnt
    # how closed the ice is
    line = 412 + 26 * np.sin(cx / 200 + .6) + 30 * np.sin(cx / 83 + 2.) + 60 * _smooth(1000, 1360, cx) + 58 * _smooth(330, 60, cx)
    close = (line - cy) / 150
    lead, _ = cKDTree(track).query(np.c_[cx, cy])
    wide = 5 + 34 * _smooth(250, 480, cy)
    close -= 1.1 * _smooth(wide + 16, wide - 4, lead) * _smooth(232, 266, cy)
    for (lx, ly, sx, sy, k) in [(250, 470, 170, 34, .5), (1120, 505, 180, 26, .55), (520, 470, 90, 22, .35)]:
        close += k * np.exp(-((cx - lx - (cy - ly)) / sx) ** 2 - ((cy - ly) / sy) ** 2)
    here = rng.random(n) < _smooth(-1.0, .42, close)
    dry = ndi.binary_dilation(land > .2, iterations=14)
    here &= np.bincount(lab.ravel(), dry.ravel(), n) < 1                # none of it lies on the land
    gap = 1.0 + 5.5 * _smooth(1.0, -.3, close) + rng.uniform(0, 2.0, n) * _smooth(1.6, .3, close)
    keep = here[lab]
    uneven = np.clip(.80 + 1.35 * _noise(rng, 58, 3), .0, 3.0)        # some seams shut, some open
    mask = keep * np.clip(dist - gap[lab] * uneven + .5, 0, 1)
    return lab, mask, dist, close, rng.normal(0, 1, n), rng.uniform(-.5, .5, n)


# ---------------------------------------------------------------- the painted cloud
def _cloud(rng):
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    z = np.full((H, W), -9e3)
    balls = []
    for x in np.arange(-40, W + 60, 27):
        e = abs(x - 690) / 690
        low = 34 + 128 * e ** 1.5 + 20 * np.sin(x / 71.) + 13 * np.sin(x / 31. + 1)
        for _ in range(4):
            r = rng.uniform(18, 50) * (.75 + .5 * e)
            balls.append((x + rng.normal(0, 18), low - r * .7 - abs(rng.normal(0, 40 * e + 8)), r))
    for bx, by, r in balls:
        x0, x1, y0, y1 = int(max(bx - r * 1.4, 0)), int(min(bx + r * 1.4 + 1, W)), int(max(by - r, 0)), int(min(by + r + 1, H))
        if x0 >= x1 or y0 >= y1:
            continue
        d = r * r - ((xx[y0:y1, x0:x1] - bx) / 1.3) ** 2 - (yy[y0:y1, x0:x1] - by) ** 2
        s = np.where(d > 0, np.sqrt(np.maximum(d, 0)) + .22 * by, -9e3)
        z[y0:y1, x0:x1] = np.maximum(z[y0:y1, x0:x1], s)
    inside = z > -8e3
    z = np.where(inside, z, 0)
    z = ndi.gaussian_filter(z, 1.6)
    gy, gx = np.gradient(z)
    nz = 1 / np.sqrt(1 + gx * gx + gy * gy)
    light = np.clip((-gx * -.45 * -1 + gy * .75) * nz * 1.0 + .5 * nz, 0, 1)
    ang = np.arctan2(gx, -gy)
    mask = ndi.gaussian_filter(inside.astype(float), 2.2)
    return mask, light, ang


# ---------------------------------------------------------------- the picture
def paint(variant=0):
    rng = np.random.default_rng(7712)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    main, polys = _coast(rng)
    land = _fill(polys)
    track = _track()
    lab, ice, dist, close, tone, tilt = _ice(rng, track, land)
    cl_mask, cl_light, cl_ang = _cloud(rng)

    n1, n2, n3 = _noise(rng, 260, 4), _noise(rng, 90, 4, 2.4), _noise(rng, 40, 3, 3)
    off = ndi.distance_transform_edt(land < .5)          # sea: how far from land
    inn = ndi.distance_transform_edt(land > .5)          # land: how far from sea

    # --- study: the sea
    sea = _mix(_c(.098, .150, .215), _c(.205, .295, .325), _smooth(840, 330, yy + 90 * n1))
    sea = _mix(sea, _c(.070, .095, .155), .7 * _smooth(-.1, 1.1, n2 + .3 * n1))
    glow = np.exp(-((xx - 790) / 330) ** 2 - ((yy - 480) / 190) ** 2)
    sea = sea + glow[..., None] * _c(.055, .075, .065)
    sea = _mix(sea, _c(.40, .43, .35), .6 * np.exp(-off / 9.) * (.7 + .4 * n3))
    # --- study: the land
    earth = _mix(_c(.57, .44, .26), _c(.35, .255, .155), _smooth(-.7, .8, n2 + .5 * n1))
    earth = _mix(earth, _c(.43, .20, .14), .45 * _smooth(.1, 1.1, n1 - .4 * n2))
    earth = _mix(earth, _c(.66, .60, .46), .5 * _smooth(.35, 1.2, -n1 + .5 * n3))
    earth = _mix(earth, _c(.19, .14, .105), .7 * _smooth(870, 1015, yy + 30 * n1))
    earth = _mix(earth, _c(.72, .63, .43), .35 * np.exp(-inn / 7.))
    lee = np.exp(-((xx - 222) / 190) ** 2 - ((yy - 878) / 74) ** 2)                   # darker where the name will stand
    earth = _mix(earth, earth * _c(.60, .52, .48), .85 * lee)
    hy, hx = np.gradient(ndi.gaussian_filter(_noise(rng, 74, 4, 1.7), 2.5) * 20)
    earth = earth * np.clip(1 + .62 * (hx * .6 + hy * .8), .5, 1.6)[..., None]
    img = np.clip(_mix(sea, earth, (land > .5).astype(float)), 0, 1)
    # cliffs: the south faces of islands and bays, and the shadow they stand in
    face = np.zeros((H, W))
    for k in range(1, 15):
        face = np.maximum(face, np.roll(land, k, 0) * (k < 10 + 4 * n3))
    face = np.clip(face - land, 0, 1)
    isle = np.clip(land - _fill(polys[:1]), 0, 1) > .4
    near = ndi.distance_transform_edt(~isle) < 16
    drop = np.clip(6.5 + 6 * _noise(rng, 46, 3), 0, 12) * ~near             # how high the cliff stands here
    wall = np.clip(drop - off + .5, 0, 1) * (1 - land)
    surf = np.exp(-((off - drop - 3.2 - 1.2 * n3) / 1.9) ** 2) * (1 - land) * _smooth(-.5, .9, n3 + .7 * _noise(rng, 15, 2))
    foot = ndi.gaussian_filter(np.roll(land, 18, 0), 5) * (1 - land)
    study = img.copy()
    hgt = np.zeros((H, W))

    a_sea = .10 * np.sin(xx / 170 + yy / 90) + .22 * n1
    a_land = .45 * n2 + .35 * n1 - .1
    ang = np.where(land > .5, a_land, a_sea)
    big, mid, sml, tin = (Brush(rng, 88, 26), Brush(rng, 48, 13), Brush(rng, 26, 7), Brush(rng, 15, 4))
    img[:] = _mix(img, _c(.20, .15, .10), .35)           # brown ground shows through
    big.lay(rng, img, hgt, study, ang, 1500, .8, .10, .012)
    mid.lay(rng, img, hgt, study, ang, 6000, .8, .13, .014)
    # broken water: light and dark flecks along the swell
    fleck = study * (1 + .38 * np.clip(n3, -1, 1.3))[..., None]
    sml.lay(rng, img, hgt, np.where((land > .5)[..., None], study, fleck), ang, 14000, .75, .12, .014)
    tin.lay(rng, img, hgt, np.clip(fleck * 1.28 + _c(.03, .025, .015), 0, 1), a_sea, 6000, .45, .12, .012, (land < .5) * (off > 6) * _smooth(-.1, .9, n3))

    # --- cliffs, the surf under them, and the shadow they stand in
    grain = _noise(rng, 7, 2)
    img = _mix(img, _c(.045, .065, .095), .6 * foot)
    img = _mix(img, _c(.74, .75, .63), np.clip(.72 * surf * (1 + .6 * grain), 0, 1))
    rock = _mix(_c(.20, .14, .105), _c(.42, .315, .20), np.clip(.22 + .5 * n3 + .22 * grain, 0, 1))
    img = _mix(img, rock * (1 - .35 * _smooth(3, 11, off))[..., None], np.maximum(face, wall))

    # --- the ice, laid thick over the sea
    white = _smooth(.55, 1.85, (398 - yy) / 150 + .22 * n1 + .10 * n2)
    t = tone[lab]
    base = _mix(_c(.80, .775, .665), _c(.545, .60, .585), np.clip(.34 + .30 * t + .25 * n2, 0, 1))
    base = _mix(base, _c(.40, .485, .485), .75 * _smooth(.9, 1.5, t) * (1 - white))       # thin young ice
    base = base * (1 + .10 * n3 + .05 * n2)[..., None]
    base = _mix(base, _c(.88, .845, .72), white * .8)
    soft = ndi.gaussian_filter(ice, 3.2)
    sy, sx = np.gradient(soft)
    rim = np.clip((sy * .8 + sx * .5) * 14, -1, 1)
    base = base * (1 + .20 * rim * (1 - .7 * white))[..., None]
    ice_img, ih = base.copy(), np.zeros((H, W))
    a_ice = tilt[lab] + .1 + .3 * n2
    mid.lay(rng, ice_img, ih, base, a_ice, 4200, .75, .06, .012, (yy < 640))
    sml.lay(rng, ice_img, ih, base * 1.04, a_ice, 12000, .75, .07, .014, (yy < 640), 1.5)
    # thickness of the plates: a cold side below each one, then its shadow on the water
    side = np.zeros((H, W))
    for k in range(1, 8):
        side = np.maximum(side, np.roll(ice, k, 0) * (k <= 2 + 5 * _smooth(200, 520, yy)))
    shade = ndi.gaussian_filter(np.roll(ice, 9, 0), 3.5)
    img = _mix(img, _c(.055, .10, .14), .55 * shade * (1 - white))
    img = _mix(img, _c(.25, .385, .40), side * .9)
    slush = _smooth(.1, 1.1, (398 - yy) / 150 + .3 * n2)
    img = _mix(img, _c(.42, .50, .49), .55 * slush)
    img = _mix(img, ice_img, ice)
    veil = np.clip(white * (.80 + .16 * n2), 0, 1)       # farther up the plates are lost
    img = _mix(img, _c(.775, .75, .635), veil)
    hgt = hgt * (1 - ice) + ih * ice
    sml.lay(rng, img, hgt, np.clip(img * 1.03, 0, 1), .15 * n1 + .05, 3600, .6, .05, .012, _smooth(.5, 1, white), 1.6)

    ghost = np.exp(-((xx - 722) / 150) ** 2 - ((yy - 196) / 62) ** 2)      # a cold light where the way ends
    img = img * (1 - ghost[..., None] * _c(.045, .0, .010)) + ghost[..., None] * _c(.035, .05, .035)

    # --- cloud
    cb = _mix(_c(.49, .485, .455), _c(.88, .83, .69), _smooth(.08, .80, cl_light + .14 * n2))
    cb = _mix(cb, _c(.52, .42, .30), .22 * _smooth(.7, .1, cl_light))
    ci, ch = cb.copy(), np.zeros((H, W))
    zone = ndi.binary_dilation(cl_mask > .1, iterations=6)
    mid.lay(rng, ci, ch, cb, cl_ang, 1500, .6, .06, .014, zone, .7, .4)
    sml.lay(rng, ci, ch, np.clip(cb * 1.03, 0, 1), cl_ang + .3 * n2, 6000, .62, .07, .018, zone, .9, .38)
    ci = ci * .9 + ndi.gaussian_filter(ci, (1.6, 1.6, 0)) * .1
    img = _mix(img, _c(.45, .465, .44), .42 * ndi.gaussian_filter(np.roll(cl_mask, 10, 0), 9) * (1 - cl_mask))
    img = _mix(img, ci, cl_mask)
    hgt = hgt * (1 - cl_mask) + ch * cl_mask

    # --- the drawing on top
    img = np.clip(img, 0, 1)
    drawn = _drawing(rng, img, main, polys, land, track, drop, ice, cl_mask, white)
    wob = np.array([yy + .7 * _noise(rng, 14, 2), xx + .7 * _noise(rng, 14, 2)])
    drawn = np.stack([ndi.map_coordinates(drawn[..., c], wob, order=1, mode='nearest') for c in range(3)], -1)
    wear = np.clip(.90 + .20 * _noise(rng, 5, 2) + .12 * _noise(rng, 60, 3), .35, 1)
    diff = np.abs(drawn - img).sum(-1)
    img = img + (drawn - img) * wear[..., None]
    # tarnish and rubbed paint on everything drawn, then small strokes to bind it to the rest
    rub = _smooth(.03, .35, diff)
    pat = _noise(rng, 16, 3)
    img = img * (1 + rub * .20 * np.clip(pat, -1.6, 1))[..., None]
    img = _mix(img, _lum(img)[..., None] * _c(1.05, 1.0, .84), .22 * rub)
    lm = ndi.gaussian_filter(_lum(img), 1.0)
    ly, lx = np.gradient(lm)
    jxx, jyy, jxy = (ndi.gaussian_filter(q, 2.2) for q in (lx * lx, ly * ly, lx * ly))
    along = .5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2
    dot = Brush(rng, 11, 3)
    dot.lay(rng, img, hgt, img.copy(), along, 24000, .55, .09, .013, rub + .03, .5, .10)
    img = _names(rng, np.clip(img, 0, 1))

    return _age(rng, img, hgt, n1, n2)


# ---------------------------------------------------------------- pen and small brush
def _drawing(rng, img, main, polys, land, track, drop, ice, cloud, white):
    big = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((W * S, H * S), Image.BICUBIC)
    bare = big.copy()
    d = ImageDraw.Draw(big, 'RGBA')

    def ink(c, a=1.0):
        return tuple(int(255 * min(max(v, 0), 1)) for v in c) + (int(255 * a),)

    def line(p, c, a=1.0, w=1.0):
        d.line([(x * S, y * S) for x, y in p], fill=ink(c, a), width=max(int(round(w * S)), 1), joint='curve')

    def poly(p, c, a=1.0):
        d.polygon([(x * S, y * S) for x, y in p], fill=ink(c, a))

    def at(m, x, y):
        return m[int(np.clip(y, 0, H - 1)), int(np.clip(x, 0, W - 1))]

    GOLD, DARK, BONE = _c(.74, .585, .32), _c(.115, .08, .065), _c(.85, .79, .63)
    RED, INK = _c(.47, .17, .125), _c(.17, .115, .085)

    # rhumb lines, only strong over open water
    rose = (1064, 612)
    for (cx, cy), n, a in [(rose, 32, .62), ((330, 486), 16, .36), ((640, 960), 16, .36)]:
        for k in range(n):
            t = 2 * np.pi * k / n
            line([(cx, cy), (cx + 1700 * np.cos(t), cy + 1700 * np.sin(t))], GOLD, a * (1 if k % 4 == 0 else .72 if k % 2 == 0 else .5),
                 1.6 if k % 4 == 0 else 1.0)
    keep = np.clip(1 - .55 * land - .62 * ice - white, 0, 1) * (1 - cloud)
    km = Image.fromarray((keep * 255).astype(np.uint8)).resize(big.size, Image.BICUBIC)
    big.paste(Image.composite(big, bare, km))
    d = ImageDraw.Draw(big, 'RGBA')

    # coast: water lines, cliff hatching, a firm edge
    for p in polys:
        q = np.asarray(p)
        seg = np.hypot(*(q[1:] - q[:-1]).T)
        s = np.r_[0, np.cumsum(seg)]
        for u in np.arange(0, s[-1], 4.2):
            i = min(np.searchsorted(s, u, 'right') - 1, len(q) - 2)
            f = (u - s[i]) / max(seg[i], 1e-6)
            x, y = q[i] + (q[i + 1] - q[i]) * f
            t = (q[i + 1] - q[i]) / max(seg[i], 1e-6)
            nx, ny = -t[1], t[0]
            if at(land, x + 5 * nx, y + 5 * ny) > .5:
                nx, ny = -nx, -ny
            if not (0 < x < W and 0 < y < H):
                continue
            L = rng.uniform(3, 7)
            line([(x, y), (x - nx * L + rng.normal(0, 1), y - ny * L + abs(rng.normal(0, 2)))], INK, .5, rng.uniform(1, 1.8))
            L = at(drop, x, y) * rng.uniform(.75, 1.15)
            if L > 2.5:
                line([(x, y), (x + nx * L + rng.normal(0, .8), y + ny * L)], DARK if rng.random() < .68 else _c(.52, .40, .26), .85, rng.uniform(1.1, 2))
        i = 0
        while i < len(q) - 1:                                # the lit lip of the land, broken here and there
            j = i + int(rng.integers(3, 16))
            line(q[i:j + 1], _c(.74, .62, .41), rng.uniform(.15, .85), rng.uniform(.9, 2.1))
            i = j

    # rivers
    for pts in [[(70, 905), (120, 830), (176, 790), (240, 742), (268, 724)], [(330, 960), (380, 900), (410, 846)],
                [(1180, 960), (1140, 910), (1128, 862)], [(580, 950), (610, 890), (655, 850)]]:
        line(_ragged(rng, pts, .13, 4), _c(.16, .25, .29), .9, 2.2)

    # mountains, back to front
    hills = []
    for (x0, y0, x1, y1, n, w) in [(56, 640, 170, 676, 3, 62), (50, 704, 190, 742, 3, 70), (60, 790, 130, 800, 1, 66), (232, 806, 352, 822, 2, 60),
                                   (420, 922, 640, 888, 5, 66), (470, 944, 600, 940, 2, 60), (710, 950, 990, 946, 5, 58), (1165, 880, 1330, 838, 4, 68),
                                   (1210, 930, 1320, 916, 2, 66)]:
        for k in range(n):
            f = (k + rng.uniform(.25, .75)) / n
            hills.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f + rng.normal(0, 7), w * rng.uniform(.7, 1.3)))
    for x, y, w in sorted(hills, key=lambda h: h[1]):
        h = w * rng.uniform(.70, 1.0)
        if not (46 + w * .5 < x < W - 46 - w * .5 and y < H - 46 and at(land, x, y - 2) > .5 and at(land, x - w * .4, y) > .5):
            continue
        t = np.linspace(0, 1, 9)
        L = np.c_[x - w * .66 * t ** .9, y - h * (1 - t) ** 1.15]
        Rr = np.c_[x + w * .62 * t ** .95, y - h * (1 - t) ** 1.1]
        L[1:-1] += rng.normal(0, w * .022, (7, 2))
        Rr[1:-1] += rng.normal(0, w * .022, (7, 2))
        spur = np.c_[x + w * (.02 + .10 * np.sin(t * 7 + rng.uniform(0, 6)) * t), y - h * (1 - t)]
        # the body, thinning out toward the foot so it sits in the ground
        for a in range(8):
            q = _mix(_c(.56, .44, .275), _c(.40, .30, .18), a / 8)
            poly([L[a], L[a + 1], spur[a + 1], spur[a]], q, 1 - .11 * a)
            poly([Rr[a], Rr[a + 1], spur[a + 1], spur[a]], _mix(_c(.185, .13, .10), _c(.27, .19, .125), a / 8), 1 - .11 * a)
        for k in range(13):                                  # hatching down the dark side
            f = (k + rng.uniform(0, .6)) / 13                # (closer near the top)
            p = np.array([np.interp(f, t, Rr[:, 0]), np.interp(f, t, Rr[:, 1])])
            v = np.array([-.16 * w, h * .36]) * (1 - .55 * f) * rng.uniform(.7, 1.2)
            line([p, p + v], DARK, .8, rng.uniform(1, 1.7))
        for k in range(8):                                   # and a few pale strokes down the lit one
            f = (k + rng.uniform(0, .8)) / 9
            p = np.array([np.interp(f, t, L[:, 0]), np.interp(f, t, L[:, 1])]) + [w * .03, 1]
            v = np.array([.10 * w, h * .30]) * (1 - .5 * f) * rng.uniform(.6, 1.2)
            line([p, p + v], BONE, .75 - .5 * f, rng.uniform(1.4, 3.0) * (1.2 - .7 * f))
        line(L[:7], DARK, .8, 1.5)
        line(Rr[:8], DARK, .9, 2.0)
    # a few dark woods
    for cx, cy, n in [(398, 926, 22), (760, 930, 26), (1080, 930, 34), (520, 850, 16), (210, 770, 18)]:
        q = np.c_[rng.normal(cx, 34, n), rng.normal(cy, 9, n)]
        for x, y in q[np.argsort(q[:, 1])]:
            if at(land, x, y) > .5:
                poly([(x - 3.4, y), (x, y - 11), (x + 3.4, y)], _c(.10, .12, .085), .9)

    # the way someone went: it stops
    s = np.r_[0, np.cumsum(np.hypot(*(track[1:] - track[:-1]).T))]
    u = 6.
    while u < s[-1]:
        x, y = track[min(np.searchsorted(s, u), len(track) - 1)] + rng.normal(0, .8, 2)
        pale = at(_lum(img), x, y) < .42
        g = track[min(np.searchsorted(s, u + 4), len(track) - 1)] - track[max(np.searchsorted(s, u - 4), 0)]
        g = g / (np.hypot(*g) + 1e-6) * rng.uniform(1.6, 2.9)
        line([(x - g[0], y - g[1]), (x + g[0], y + g[1])], _c(.80, .665, .42) if pale else _c(.46, .095, .07), rng.uniform(.75, 1), rng.uniform(2.9, 3.8) if pale else rng.uniform(3.2, 4.1))
        u += rng.uniform(9, 12.5)

    _serpent(rng, line, poly, 505, 700)
    for x, y, k, f in [(250, 566, 1.0, 1), (884, 792, 1.05, 1), (936, 446, .66, -1)]:
        _ship(rng, line, poly, x, y, k, f)
    _rose(line, poly, d, ink, *rose, 104)
    _scale(line, poly, 1004, 968)
    _border(rng, d, ink, big, bare, cloud)
    return np.asarray(big.resize((W, H), Image.BOX), float) / 255


def _serpent(rng, line, poly, x, y):
    """A long back that shows in four places and goes under again. No head."""
    wet, deep = _c(.70, .71, .55), _c(.040, .055, .065)
    for dx, dy, w, h in [(172, -15, 20, 8), (106, -9, 38, 19), (6, -2, 58, 33), (-112, 5, 46, 24)]:
        cx, cy = x + dx, y + dy
        t = np.linspace(-1, 1, 41)
        lean = .10 * w
        top = np.c_[cx + w * t + lean * (1 - t * t), cy - h * (1 - t * t) ** .62]
        poly(np.vstack([top, [(cx + w, cy + 3), (cx - w, cy + 3)]]), _c(.085, .130, .125))
        for k in range(4, 34):                               # the low light lies along the top of the back
            line(top[k:k + 2] + [0, 2.4], _c(.52, .56, .44), .62 * (1 - abs(t[k]) ** 2) * rng.uniform(.6, 1), 2.6)
        for k in range(3, 38, 2):                            # low spines, leaning back
            a = top[k]
            sz = h * .26 * (1 - abs(t[k]) ** 3) + 1
            poly([a + [-2.6, 1], a + [3.4, -sz], a + [3.2, 1.4]], deep)
        for f, al in ((.08, 1.0), (.18, .8), (.32, .5), (.48, .3), (.64, .16)):
            lo = np.c_[top[:, 0], top[:, 1] + (cy - top[:, 1]) * f + 1]
            for k in range(3, 30 - int(18 * f), 2):
                line(lo[k:k + 2] + rng.normal(0, .5, (2, 2)), wet, al * rng.uniform(.5, 1), rng.uniform(1.2, 2.6) * (1 - f * .5))
        for k in range(26):                                  # water closing over it
            u = rng.uniform(-1.35, 1.35)
            q = np.array([cx + w * u, cy + 1 + abs(rng.normal(0, 4.5)) - 2 * (abs(u) < 1)])
            L = rng.uniform(5, 17)
            line([q - [L, 0], q + [0, 1.2], q + [L, -.4]], _mix(_c(.16, .22, .26), _c(.72, .74, .64), rng.random()), rng.uniform(.3, .8), rng.uniform(1, 2.2))


def _ship(rng, line, poly, x, y, k, f):
    dk, sail = _c(.09, .065, .055), _c(.84, .76, .58)
    P = lambda pts: [(x + f * k * a, y + k * b) for a, b in pts]
    poly(P([(-20, -7), (-15, -4), (12, -4), (20, -10), (15, 4), (8, 7), (-10, 7), (-17, 2)]), dk)
    line(P([(-20, -6), (-14, -3), (12, -3), (20, -9)]), _c(.62, .46, .27), .9, 1.3)
    line(P([(0, -4), (0, -39)]), dk, 1, 1.8)
    poly(P([(-9, -34), (11, -35), (16, -23), (13, -11), (-7, -10), (-3, -22)]), sail)
    line(P([(-9, -34), (11, -35)]), dk, 1, 1.6)
    line(P([(4, -34), (9, -23), (5, -11)]), _c(.47, .20, .14), .8, 2.4)
    line(P([(-20, -7), (0, -38), (20, -10)]), dk, .7, .9)
    poly(P([(0, -39), (-11, -43), (0, -45)]), _c(.50, .19, .14))
    for j in range(3):
        line(P([(-26 + 3 * j, 8 + 3 * j), (0, 9.5 + 3 * j), (24 - 3 * j, 8 + 3 * j)]), _c(.68, .70, .60), .55 - .13 * j, 1.3)


def _rose(line, poly, d, ink, x, y, R):
    G, g, D = _c(.80, .635, .345), _c(.52, .375, .185), _c(.105, .08, .075)
    ring = lambda r: [(x + r * np.cos(t), y + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 160)]
    poly(ring(R * .74), _c(.085, .12, .155), .62)
    for r, w, a in [(R * .74, 3.2, .95), (R * .66, 1.4, .85), (R * .36, 1.8, .9)]:
        line(ring(r), G, a, w)
    for k in range(64):
        t = 2 * np.pi * k / 64
        if k % 2:
            line([(x + r * np.cos(t), y + r * np.sin(t)) for r in (R * .67, R * .73)], G, .8, 1.6)

    def star(n, r, w, off, lit, dim):
        for k in range(n):
            t = 2 * np.pi * (k + off) / n - np.pi / 2
            tip = (x + r * np.cos(t), y + r * np.sin(t))
            for s, c in ((-1, lit), (1, dim)):
                sd = (x + w * np.cos(t + s * np.pi / 4), y + w * np.sin(t + s * np.pi / 4))
                poly([(x, y), sd, tip], c)
            line([(x + w * np.cos(t - np.pi / 4), y + w * np.sin(t - np.pi / 4)), tip,
                  (x + w * np.cos(t + np.pi / 4), y + w * np.sin(t + np.pi / 4))], D, .8, 1.1)
    star(8, R * .62, R * .16, .5, _c(.62, .60, .49), _c(.17, .22, .26))
    star(4, R * .80, R * .20, .5, _c(.56, .22, .16), _c(.25, .085, .075))
    star(4, R * 1.0, R * .23, 0, G, _c(.27, .18, .095))
    poly(ring(R * .085), G)
    poly(ring(R * .045), D)
    # the north mark: a lily
    q = y - R * 1.0
    poly([(x, q - 34), (x + 7, q - 17), (x + 3, q), (x - 3, q), (x - 7, q - 17)], G)
    for s in (-1, 1):
        t = np.linspace(0, 1, 16)
        line(np.c_[x + s * (3 + 15 * np.sin(t * 2.6)), q + 2 - 21 * t + 9 * t ** 3 * 1.6], G, 1, 3.6)
    line([(x - 9, q - 2), (x + 9, q - 2)], g, 1, 3)


def _scale(line, poly, x, y):
    L, h, n = 270, 11, 9
    D, B = _c(.12, .085, .065), _c(.83, .75, .56)
    poly([(x - 8, y - 9), (x + L + 8, y - 9), (x + L + 8, y + h + 8), (x - 8, y + h + 8)], _c(.17, .12, .09), .75)
    for k in range(n):
        a = x + L * k / n
        poly([(a, y), (a + L / n, y), (a + L / n, y + h), (a, y + h)], (D if k % 2 else B))
    line([(x, y), (x + L, y), (x + L, y + h), (x, y + h), (x, y)], B, .9, 1.4)


def _border(rng, d, ink, big, bare, cloud):
    """The ruled edge of the map, which the cloud and the white have eaten along the top."""
    a = Image.new('L', big.size, 0)
    ov = Image.new('RGB', big.size, (0, 0, 0))
    e, o = ImageDraw.Draw(a), ImageDraw.Draw(ov)
    m, w = 20 * S, 11 * S
    X, Y = W * S, H * S
    dark, bone = ink(_c(.13, .09, .07))[:3], ink(_c(.76, .66, .45))[:3]
    e.rectangle([m, m, X - m, Y - m], outline=235, width=w)
    o.rectangle([0, 0, X, Y], fill=dark)
    st = 34 * S
    for k in range(-1, 90):
        if k % 2:
            o.rectangle([k * st, Y - m - w, k * st + st, Y - m], fill=bone)
            o.rectangle([m, k * st, m + w, k * st + st], fill=bone)
            o.rectangle([X - m - w, k * st, X - m, k * st + st], fill=bone)
    for r, c in ((m - 2 * S, bone), (m, dark), (m + w - S, dark), (m + w + 3 * S, bone)):
        o.rectangle([r, r, X - r, Y - r], outline=c, width=int(1.5 * S))
        e.rectangle([r, r, X - r, Y - r], outline=215, width=int(1.5 * S))
    fade = np.clip(_smooth(150, 420, np.arange(H))[:, None] * np.ones((1, W)), 0, 1) * (1 - cloud)
    fm = Image.fromarray((fade * 255).astype(np.uint8)).resize(big.size, Image.BICUBIC)
    am = Image.fromarray((np.asarray(a, np.uint16) * np.asarray(fm, np.uint16) // 255).astype(np.uint8))
    big.paste(ov, (0, 0), am)


# Each letter as the pen went: (width, strokes), the small letters one unit high.
HAND = {
    'o': (.95, [[(.55, 1), (.15, .75), (.08, .4), (.27, .04), (.5, 0)], [(.5, 1), (.83, .74), (.88, .42), (.7, .1), (.45, 0)]]),
    'e': (.80, [[(.5, 1), (.16, .78), (.08, .42), (.27, .06), (.5, 0), (.8, .2)], [(.46, 1), (.74, .87), (.66, .6), (.12, .44)]]),
    'a': (.98, [[(.8, .96), (.46, 1), (.15, .72), (.08, .3), (.25, .02), (.5, .16), (.77, .6)], [(.82, 1), (.76, .3), (.84, .02), (1.02, .16)]]),
    'f': (.60, [[(.86, 1.74), (.62, 1.92), (.40, 1.6), (.32, .9), (.26, .1), (.13, -.46), (-.12, -.58)], [(.04, .97), (.68, 1.02)]]),
    'S': (1.12, [[(1.06, 1.56), (.80, 1.86), (.38, 1.74), (.28, 1.36), (.56, 1), (.86, .62), (.76, .14), (.36, -.04), (-.02, .26)]]),
    'G': (1.42, [[(1.2, 1.54), (.88, 1.86), (.42, 1.62), (.12, 1), (.2, .3), (.62, -.03), (1.1, .2)], [(1.12, .84), (1.08, .4), (1.10, .02), (.98, -.34)],
                 [(.76, .82), (1.34, .87)]]),
    'h': (.98, [[(-.02, 1.8), (.18, 1.96)], [(.18, 1.96), (.15, 1), (.14, 0)], [(.15, .56), (.42, .97), (.72, .88), (.76, .42), (.72, .05), (.94, .13)]]),
    's': (.70, [[(.66, .84), (.42, 1), (.15, .8), (.32, .54), (.57, .28), (.42, .02), (.03, .14)]]),
    't': (.62, [[(.30, 1.42), (.24, .6), (.28, .08), (.46, .02), (.64, .2)], [(.0, .97), (.58, 1.01)]]),
    'T': (1.10, [[(-.06, 1.52), (.14, 1.8), (.66, 1.76), (1.3, 1.92)], [(.64, 1.76), (.58, .9), (.5, .1), (.27, -.06), (.05, .1)]]),
    'P': (1.12, [[(.34, 1.78), (.29, .9), (.26, 0)], [(-.02, 1.5), (.26, 1.82), (.8, 1.88), (1.08, 1.46), (.8, .98), (.34, .88)], [(.04, 0), (.52, .03)]]),
    'l': (.44, [[(-.02, 1.8), (.18, 1.96)], [(.18, 1.96), (.14, 1), (.14, .3), (.22, .02), (.44, .15)]]),
    'I': (.70, [[(.36, 1.8), (.31, .9), (.28, 0)], [(-.02, 1.62), (.3, 1.84), (.74, 1.88)], [(-.02, .0), (.3, -.02), (.62, .06)]]),
    'c': (.76, [[(.74, .82), (.5, 1), (.16, .76), (.08, .4), (.28, .05), (.5, 0), (.78, .2)]]),
    'N': (1.52, [[(-.12, .12), (.1, -.04), (.26, .3), (.32, 1.8)], [(.04, 1.7), (.32, 1.8)], [(.32, 1.8), (.72, .9), (1.14, .02)],
                 [(1.14, .02), (1.18, 1.1), (1.3, 1.74), (1.56, 1.82)]]),
    'b': (.94, [[(-.02, 1.8), (.18, 1.96)], [(.18, 1.96), (.15, 1), (.15, .1)], [(.15, .56), (.42, .99), (.78, .84), (.84, .4), (.62, .05), (.34, -.02), (.15, .14)]]),
    'd': (.98, [[(.8, .96), (.46, 1), (.15, .72), (.08, .3), (.25, .02), (.5, .16), (.77, .6)], [(.84, 1.94), (.78, 1), (.76, .3), (.84, .02), (1.02, .16)]]),
    'y': (.92, [[(.0, .86), (.16, 1), (.18, .42), (.38, .03), (.72, .34)], [(.82, 1), (.75, .2), (.6, -.42), (.28, -.68), (-.06, -.52)]]),
    'm': (1.46, [[(.02, .86), (.17, 1)], [(.17, 1), (.14, 0)], [(.15, .52), (.42, .97), (.66, .86), (.66, .4), (.64, 0)],
                 [(.66, .52), (.92, .97), (1.18, .86), (1.18, .4), (1.16, .05), (1.38, .14)]]),
    'k': (.90, [[(-.02, 1.8), (.18, 1.96)], [(.18, 1.96), (.15, 1), (.14, 0)], [(.15, .46), (.46, .98), (.72, .86), (.54, .58), (.2, .48)],
                [(.40, .54), (.62, .12), (.94, .08)]]),
}


def _spline(p, n=26):
    p = np.asarray(p, float)
    if len(p) == 2:
        return p[0] + (p[1] - p[0]) * np.linspace(0, 1, 8)[:, None]
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, 1, n // 2)[:, None]
    out = []
    for a, b, c, e in zip(q[:-3], q[1:-2], q[2:-1], q[3:]):
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t ** 2 + (3 * b - a - 3 * c + e) * t ** 3))
    return np.vstack(out)


def _letters(rng, text, at, size, gap=.12, arc=0.0, nib=.21):
    """A mask of the words, written with a broad pen held aslant. size is the height of a small letter."""
    K = 3
    im = Image.new('L', (W * K, H * K), 0)
    d = ImageDraw.Draw(im)
    adv = [(HAND[c][0] + gap if c != ' ' else .62 + gap) * size for c in text]
    x = -sum(adv) / 2
    pen = np.radians(36)
    for c, a in zip(text, adv):
        if c != ' ':
            turn, lift, grow = rng.normal(0, .022), rng.normal(0, .035), rng.normal(1, .025)
            for st in HAND[c][1]:
                q = _spline(np.array(st) + rng.normal(0, .012, (len(st), 2)))
                q = np.c_[q[:, 0] + .17 * q[:, 1], q[:, 1] + lift] * size * grow
                q = np.c_[q[:, 0] * np.cos(turn) - q[:, 1] * np.sin(turn), q[:, 0] * np.sin(turn) + q[:, 1] * np.cos(turn)]
                X = x + q[:, 0]
                X, Y = at[0] + X, at[1] - q[:, 1] - arc * X * X
                w = nib * size / 2 * (1 + .12 * np.sin(np.linspace(0, 5, len(X)) + rng.uniform(0, 6)))
                ox, oy = w * np.cos(pen), -w * np.sin(pen)
                for i in range(len(X) - 1):
                    d.polygon([(K * (X[i] - ox[i]), K * (Y[i] - oy[i])), (K * (X[i] + ox[i]), K * (Y[i] + oy[i])),
                               (K * (X[i + 1] + ox[i + 1]), K * (Y[i + 1] + oy[i + 1])),
                               (K * (X[i + 1] - ox[i + 1]), K * (Y[i + 1] - oy[i + 1]))], fill=255)
                d.line([(K * u, K * v) for u, v in zip(X, Y)], fill=255, width=max(int(K * nib * size * .26), 1))
        x += a
    return np.asarray(im.resize((W, H), Image.BOX), float) / 255


def _names(rng, img):
    worn = np.clip(.93 + .16 * _noise(rng, 6, 2) + .10 * _noise(rng, 40, 2), .5, 1)
    for text, at, size, col, back, ba, gap, arc in [
            ('Sea of Ghosts', (500, 604), 32, _c(.88, .77, .52), _c(.07, .10, .15), .55, .16, .00035),
            ('The Pale', (222, 896), 29, _c(.97, .87, .64), _c(.14, .095, .07), .85, .20, .0002),
            ('Ice', (1062, 300), 38, _c(.20, .16, .145), _c(.76, .74, .64), .95, .72, .0),
            ('Nobody came back to say', (692, 116), 17, _c(.20, .14, .115), _c(.83, .79, .66), .60, .20, -.00012)]:
        m = _letters(rng, text, at, size, gap, arc)
        img = _mix(img, back, ba * np.clip(ndi.gaussian_filter(m, size * .22) * 2.6, 0, 1))
        img = _mix(img, col * (1 + .05 * _noise(rng, 9, 2))[..., None], m * worn)
    return img


# ---------------------------------------------------------------- three hundred years
def _cracks(rng, cell, warp):
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    n = int(H * W / cell ** 2)
    p = np.c_[rng.uniform(-20, W + 20, n), rng.uniform(-20, H + 20, n)] * [1, .8]
    q = np.c_[(xx + warp * _noise(rng, cell * .7, 3)).ravel(), ((yy + warp * _noise(rng, cell * .7, 3)) * .8).ravel()]
    dd, ii = cKDTree(p).query(q, k=2, workers=1)
    s = np.hypot(*(p[ii[:, 0]] - p[ii[:, 1]]).T)
    e = (dd[:, 1] ** 2 - dd[:, 0] ** 2) / (2 * s + 1e-6)
    return np.clip(1.15 - e.reshape(H, W), 0, 1)


def _age(rng, img, hgt, n1, n2):
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    # light raking over the paint, and the weave under it
    g = ndi.gaussian_filter(hgt, .7)
    gy, gx = np.gradient(g)
    weave = np.sin(xx * 2 * np.pi / 4.3) * np.sin(yy * 2 * np.pi / 4.1)
    img = img * (1 + np.clip(-(gx * .6 + gy * .8) * .52, -.10, .13) + .012 * weave)[..., None]
    lum = np.clip(_lum(img), 0, 1)
    # cracks: fine, uneven, more of them in the thick light paint
    ck = np.maximum(_cracks(rng, 17, 7) * _smooth(-.1, .7, _noise(rng, 48, 3)) * .8,
                    _cracks(rng, 46, 13) * _smooth(-.7, .3, _noise(rng, 60, 2)))
    amt = (.09 + .24 * _smooth(.25, .8, lum)) * np.clip(.6 + .6 * _noise(rng, 170, 3), .08, 1.15)
    img = img * (1 - ck * amt)[..., None]
    img = img + (np.roll(ck, 1, 0) * amt * .07)[..., None]
    # varnish
    ex, ey = np.abs(xx / W - .5) * 2, np.abs(yy / H - .47) * 2
    corner = np.clip(ex ** 3.2 * .62 + ey ** 3.4 * .5, 0, 1.2)
    coat = np.clip(.42 + .55 * corner + .13 * n1 + .05 * n2, .15, 1.25)
    tint = _c(1.0, .875, .66)
    img = img * (1 - coat[..., None] * (1 - tint))
    img = img * (1 - .40 * np.clip(corner, 0, 1))[..., None]
    img = _mix(img, _c(.235, .165, .09), .16 * coat)
    # smoke and dust along the foot
    img = _mix(img, _c(.12, .09, .065), .42 * _smooth(905, 1005, yy + 16 * n2))
    return np.clip(img, .012, 1)


if __name__ == '__main__':
    import sys
    import time
    out = sys.argv[1] if len(sys.argv) > 1 else 'northmap'
    t0 = time.time()
    a = paint()
    l = _lum(a)
    print('%.1f s  mean %.3f  >.55 %.3f  <.05 %.3f' % (time.time() - t0, a.mean(), (l > .55).mean(), (l < .05).mean()))
    im = Image.fromarray((a * 255 + .5).astype(np.uint8))
    im.save(out + '_full.png')
    im.resize((W // 2, H // 2), Image.LANCZOS).save(out + '.png')
    im.resize((170, 125), Image.LANCZOS).save(out + '_tiny.png')
