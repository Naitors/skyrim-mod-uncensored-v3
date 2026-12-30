"""A great stag at the edge of a snowy clearing in the last light, his breath going up toward the trees."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

TITLE = 'Last Light, Early Snow'
FRAME = 'carved oak'
VARIANTS = 1
H, W = 1360, 1000
SS = 2
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


# ---------------------------------------------------------------- small tools
def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blur(a, s):
    return ndi.gaussian_filter(a, s, mode='nearest')


def noise(rng, sx, sy=None, octaves=1):
    """Smooth noise with mean 0 and spread 1, features about sx by sy pixels."""
    sy = sy or sx
    out = np.zeros((H, W), np.float32)
    amp = 1.0
    for _ in range(octaves):
        h, w = int(H / sy) + 4, int(W / sx) + 4
        g = rng.standard_normal((h, w)).astype(np.float32)
        yy = np.linspace(1, h - 3, H)
        xx = np.linspace(1, w - 3, W)
        g = ndi.map_coordinates(g, np.meshgrid(yy, xx, indexing='ij'), order=2, mode='nearest') if h * w < 40000 else \
            np.asarray(Image.fromarray(g).resize((W, H), Image.BICUBIC))
        out += amp * g
        amp *= .5
        sx, sy = sx / 2, sy / 2
    return (out - out.mean()) / (out.std() + 1e-6)


def spline(pts, closed=False, n=14):
    """Centripetal-ish Catmull-Rom through the points (any number of columns)."""
    p = np.asarray(pts, float)
    if closed:
        p = np.vstack([p[-1], p, p[0], p[1]])
    else:
        p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-2][None])
    return np.vstack(out)


def tube(pts, n=14):
    """Outline of a limb: points are (x, y, radius)."""
    c = spline(pts, n=n)
    d = np.gradient(c[:, :2], axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    r = np.maximum(c[:, 2:3], .3)
    return np.vstack([c[:, :2] + nrm * r, (c[:, :2] - nrm * r)[::-1]])


# ---------------------------------------------------------------- the stag, built as an animal is: bone lengths first, then flesh, then coat
# One unit is a hundredth of his height at the withers. x runs from chest to rump, y up from the snow, z away from us.
PX, X0, FOOT = 4.62, 366., 1108.             # pixels in a unit, where his chest stands, and his near forefoot
FAR, EYEH = 470., 66.                        # how far off he is, and how high our eye
TURN, NOD = np.radians(13.), np.radians(15.)       # he stands turned toward us a little, and his head a little more


def _bones():
    """Rounded limbs: end, end, flatness, softness of the join, which way the hair lies, what kind of coat."""
    B = []

    def add(a, b, flat=1., k=3., hair=(1, -.3), coat='body', piv=None):
        B.append((np.array(a[:3], float), a[3], np.array(b[:3], float), b[3], flat, k, hair, coat, piv))
    # trunk: deep behind the forelegs, drawn up toward the flank
    add((31, 73.5, 0, 25), (55, 77, 0, 21.5), .68, 5, (1, -.22), 'side')
    add((55, 78.5, 0, 19.5), (80, 80.5, 0, 17.5), .74, 6, (1, -.12), 'side')
    add((78, 79.5, 0, 17.6), (87.5, 76.5, 0, 12.2), .82, 6, (.7, -.7), 'rump')
    add((29, 91, 0, 9), (40, 89, 0, 9), .6, 5, (1, -.15), 'side')
    add((13, 73, 0, 14.5), (27, 70, 0, 20), .74, 6, (.45, -.9), 'mane')
    add((22, 58.5, 0, 10), (38, 58, 0, 9), .7, 6, (.8, -.5), 'belly')
    # neck and mane
    add((20, 84, 0, 18.5), (6, 107, 0, 12.8), .68, 8, (.35, -.9), 'neck')
    add((6, 107, 0, 12.8), (-1.5, 125.5, 0, 7.8), .72, 5, (.35, -.9), 'neck')
    add((4.5, 84, 0, 12.5), (-3.2, 103, 0, 10.8), .70, 8, (.12, -1), 'mane')
    add((-3.2, 103, 0, 10.4), (-5, 116.5, 0, 7), .74, 6, (.12, -1), 'mane')
    # head
    h = 'head'
    add((-3.5, 128.5, 0, 7.2), (-11, 127, 0, 6.3), .84, 3, (.9, -.25), h, 1)
    add((-10, 126.6, 0, 6.0), (-27.5, 118.6, 0, 3.7), .80, 3, (.9, .35), h, 1)
    add((-28, 117.6, 0, 3.6), (-29.6, 117.0, 0, 3.4), .95, 2, (.9, .35), 'nose', 1)
    add((-5, 122.5, 0, 5.6), (-24, 114.8, 0, 2.5), .70, 3, (.9, .3), 'jaw', 1)
    for s in (-1, 1):
        add((-9.5, 129.8, 3.7 * s, 2.1), (-13.5, 128.0, 3.6 * s, 1.5), 1, 1.6, (.9, .2), h, 1)               # the brow above the eye
        ear = [(-1.5, 131.5, 4.8 * s, 1.5), (2.2, 134.4, 8.0 * s, 2.9), (6.0, 137.2, 11.4 * s, 2.5), (9.8, 139.8, 14.6 * s, .5)]
        for a, b in zip(ear, ear[1:]):
            add(a, b, .55, .5, (1, .75), 'ear', 1)
    add((96, 86, 0, 3.0), (99.5, 76.5, 0, 1.9), 1, 2, (.2, -1), 'tail')

    def fore(z, elbow, knee, ball, toe, k):
        add((20.5, 78, z * .72, 12.5), (elbow[0] + 1, elbow[1] + 4, z * .95, 8.2), .62, 5, (.3, -.95), 'side')
        add((*elbow, z, 6.8), (knee[0] + .5, knee[1] + 3, z, 3.2), .85, 4, (.05, -1), 'leg')
        add((knee[0] - .5, knee[1] + 1.6, z, 2.95), (knee[0] - .3, knee[1] - 2.0, z, 2.6), .9, 2.4, (.05, -1), 'leg')
        add((knee[0] + .4, knee[1] - 1, z, 1.75), (ball[0] + .2, ball[1] + 1.5, z, 1.2), .9, 1.6, (.05, -1), 'shank')
        add((knee[0] + 1.7, knee[1] - 3, z, .75), (ball[0] + 1.3, ball[1] + 1, z, .8), .8, .7, (.05, -1), 'shank')            # the sinew behind the bone
        add((ball[0] + .5, ball[1] - .2, z, 2.25), (ball[0], ball[1] - 1.8, z, 2.2), .9, 2.4, (.05, -1), 'shank')
        add((ball[0] - .3, ball[1] - 1.5, z, 1.75), (toe[0] + 1.9, toe[1] + 3.0, z, 1.7), .9, 1.2, (-.4, -.9), 'shank')
        add((toe[0] + 1.9, toe[1] + 1.8, z, 2.6), (toe[0], toe[1] + .8, z, 1.8), .85, .8, (-.4, -.9), 'hoof')

    fore(-8.5, (24.5, 55), (22.2, 28.5), (23.0, 9.4), (18.6, 0), 0)
    fore(8.5, (20.5, 56), (12.8, 30.5), (10.8, 10.4), (5.6, .6), 1)

    def hind(z, hip, stifle, hock, ball, toe):
        add((*hip, z * .72, 15.0), (stifle[0] + 3, stifle[1] + 3.5, z * .95, 11.8), .60, 6, (.25, -.95), 'rump')
        add((86.5, 73, z * .8, 10.5), (hock[0] - 5.5, stifle[1] - 5, z, 7.2), .66, 6, (.15, -1), 'rump')             # the long muscle behind the thigh
        add((stifle[0] + 2, stifle[1] + 1, z, 9.6), (hock[0] - 1.6, hock[1] + 4.0, z, 3.4), .72, 5, (.6, -.8), 'thigh')
        add((hock[0] - 4.5, hock[1] + 9, z, 2.3), (hock[0] + 2.0, hock[1] + 2.6, z, 2.0), .75, 1.8, (.5, -.85), 'leg')      # the sinew, down to the point of the hock
        add((hock[0] - .2, hock[1] + 1, z, 3.0), (hock[0], hock[1] - 3, z, 2.7), .85, 2.6, (-.05, -1), 'leg')
        add((hock[0] - .2, hock[1] - 2, z, 1.95), (ball[0] + .1, ball[1] + 1.5, z, 1.3), .85, 1.6, (-.1, -1), 'shank')
        add((hock[0] + 1.6, hock[1] - 2, z, .9), (ball[0] + 1.5, ball[1] + 1, z, .85), .8, .7, (-.1, -1), 'shank')
        add((ball[0] + .5, ball[1] - .2, z, 2.4), (ball[0], ball[1] - 1.9, z, 2.3), .9, 2.4, (-.1, -1), 'shank')
        add((ball[0] - .3, ball[1] - 1.6, z, 1.85), (toe[0] + 2.0, toe[1] + 3.0, z, 1.8), .9, 1.2, (-.4, -.9), 'shank')
        add((toe[0] + 2, toe[1] + 1.8, z, 2.7), (toe[0], toe[1] + .8, z, 1.9), .85, .8, (-.4, -.9), 'hoof')

    hind(-9, (81, 78), (72.5, 58), (89.5, 36.5), (86.2, 10.4), (81.4, 0))
    hind(9, (80, 78), (68.5, 58), (79.5, 38), (73.6, 10.6), (68.6, .6))
    return B


def _antlers():
    """Two beams, back and out and up; from each, single tines that do not fork again."""
    out = []
    for s, m in ((1, .90), (-1, .93)):
        rows = [[(-2.8, 133.5, 3.0, 2.9), (0.5, 139, 5.6, 2.45), (7, 147.5, 11, 2.3), (12.5, 157, 16.5, 2.15), (14.6, 167, 19.5, 1.95), (12.4, 176.5, 19.5, 1.45), (8.0, 184.5, 17.5, .30)],
                [(-1.6, 137, 4.6, 2.0), (-7.5, 138.4, 6.6, 1.75), (-13.5, 141.8, 8.4, 1.35), (-17.6, 148.6, 9.6, .28)],
                [(7.4, 148.5, 11.6, 1.9), (1.8, 150.4, 14.6, 1.65), (-3.8, 154.6, 16.8, 1.25), (-6.6, 162.0, 18.0, .28)],
                [(14.4, 164.5, 19.0, 1.7), (8.2, 167.0, 21.6, 1.45), (2.6, 172.0, 23.6, 1.1), (.4, 179.4, 24.4, .26)],
                [(14.2, 170.0, 19.6, 1.55), (18.6, 175.6, 21.0, 1.2), (20.6, 183.6, 21.6, .28)]]
        for t in rows:
            p = spline([(x * m if i else x, 133.5 + (y - 133.5) * m, z * s, r) for i, (x, y, z, r) in enumerate(t)], n=7)
            out.append((s, p))
    return out


HAIR = dict(body=0, side=0, rump=1, belly=2, mane=3, neck=4, head=5, jaw=6, nose=7, ear=8, tail=9, leg=10, shank=11, hoof=12, thigh=13, horn=14)


def _turned(p, ang, c):
    """Turn a point about an upright axis at c."""
    x, z = p[0] - c[0], p[2] - c[1]
    return np.array([c[0] + np.cos(ang) * x - np.sin(ang) * z, p[1], c[1] + np.sin(ang) * x + np.cos(ang) * z])


def _place(p, head):
    if head:
        p = _turned(p, NOD, (2., 0.))
    return _turned(p, TURN, (45., 0.))


def _limbs(horn):
    """Everything as (a, ra, b, rb, flat, axis across, softness, hair on the screen, coat, how far along)."""
    L = []
    if horn:
        for s, p in _antlers():
            n = len(p) - 1
            for i in range(n):
                a, b = _place(p[i, :3], True), _place(p[i + 1, :3], True)
                d = b - a
                L.append((a, p[i, 3], b, p[i + 1, 3], 1., np.array([0, 0, 1.]), .02 if i else 1.1, (d[0], d[1]), 14, (i + .5) / n, s))
        return L
    for a, ra, b, rb, flat, k, hair, coat, piv in _bones():
        ang = TURN + (NOD if piv else 0)
        q = np.array([-np.sin(ang), 0, np.cos(ang)])
        L.append((_place(a, piv), ra, _place(b, piv), rb, flat, q, k, (hair[0] * np.cos(ang), hair[1]), HAIR[coat], 0., 0))
    return L


def _reach(l, p):
    """Distance from points p (3, N) to one limb."""
    a, ra, b, rb, flat, q, *_ = l
    f = np.float32
    ab = (b - a)
    x = [p[i] - f(a[i]) for i in range(3)]
    if flat != 1.:
        t = (x[0] * f(q[0]) + x[2] * f(q[2])) * f(1 / flat - 1)
        x = [x[0] + t * f(q[0]), x[1], x[2] + t * f(q[2])]
        t = (ab @ q) * (1 / flat - 1)
        ab = ab + t * q
    h = np.clip((x[0] * f(ab[0]) + x[1] * f(ab[1]) + x[2] * f(ab[2])) / f(ab @ ab + 1e-6), 0, 1)
    d2 = sum((x[i] - h * f(ab[i])) ** 2 for i in range(3))
    return np.sqrt(d2) - (f(ra) + h * f(rb - ra))


def _joined(limbs, p, full=False):
    """All limbs grown into one body."""
    d = None
    ds = []
    for l in limbs:
        e = _reach(l, p)
        if full:
            ds.append(e)
        if d is None:
            d = e
            continue
        k = np.float32(l[6])
        h = np.clip(.5 + .5 * (d - e) / k, 0, 1)
        d = d + (e - d) * h - k * h * (1 - h)
    return (d, ds) if full else d


def beast(horn=False, S=2):
    """Look at him: how near each line of sight comes, where it lands, which way the surface faces, how the hair lies."""
    limbs = _limbs(horn)
    h, w = H // S, W // S
    eye = np.array([(CXV - X0) / PX, EYEH, -FAR])
    near, dep = np.full((h, w), 40., np.float32), np.full((h, w), 1e6, np.float32)
    N = np.zeros((3, h, w), np.float32)
    kind = np.zeros((15, h, w), np.float32)
    hx, hy, along, shut = (np.zeros((h, w), np.float32) for _ in range(4))
    # how each limb falls on the picture
    foc = PX * FAR
    box = []
    for a, ra, b, rb, *r in limbs:
        pp = []
        for q, rr in ((a, ra), (b, rb)):
            z = q[2] - eye[2]
            pp.append((CXV + foc * (q[0] - eye[0]) / z, HZV - foc * (q[1] - eye[1]) / z, foc * (rr + (6 if horn else 22)) / z))
        box.append((min(p[0] - p[2] for p in pp), max(p[0] + p[2] for p in pp), min(p[1] - p[2] for p in pp), max(p[1] + p[2] for p in pp)))
    box = np.array(box)
    T = 40
    where, land = [], []
    for j0 in range(0, h, T):
        for i0 in range(0, w, T):
            hit = np.nonzero((box[:, 0] < (i0 + T) * S) & (box[:, 1] > i0 * S) & (box[:, 2] < (j0 + T) * S) & (box[:, 3] > j0 * S))[0]
            if not len(hit):
                continue
            some = [limbs[i] for i in hit]
            sl = (slice(j0, min(h, j0 + T)), slice(i0, min(w, i0 + T)))
            y, x = np.mgrid[sl].astype(np.float32)
            y, x = (y.ravel() + .5) * S, (x.ravel() + .5) * S
            v = np.stack([(x - CXV) / foc, -(y - HZV) / foc, np.ones_like(x)])
            v /= np.sqrt((v * v).sum(0))
            e = eye.astype(np.float32)[:, None]
            t = np.full(x.shape, FAR - 70, np.float32)
            low = np.full(x.shape, 40., np.float32)
            live = np.arange(len(x))
            done = np.zeros(len(x), bool)
            for _ in range(60):
                d = _joined(some, e + v[:, live] * t[live])
                low[live] = np.minimum(low[live], d)
                got = d < .03
                done[live[got]] = True
                t[live] += np.maximum(d, .03) * np.float32(.82)
                live = live[~got & (t[live] < FAR + 120)]
                if not len(live):
                    break
            near[sl] = np.where(done, 0, np.maximum(low, 0)).reshape(near[sl].shape)
            where.append((y[done] / S - .5).astype(np.int64) * w + (x[done] / S - .5).astype(np.int64))
            land.append((v[:, done], t[done]))
    # and now the surface itself, with the whole of him in mind
    i, v, t = np.concatenate(where), np.concatenate([q[0] for q in land], 1), np.concatenate([q[1] for q in land])
    for _ in range(4):
        t = t + .85 * _joined(limbs, eye.astype(np.float32)[:, None] + v * t)
    p = eye.astype(np.float32)[:, None] + v * t
    _, ds = _joined(limbs, p, True)
    g = []
    for ax in range(3):
        q = np.zeros((3, 1), np.float32)
        q[ax] = .25
        g.append(_joined(limbs, p + q) - _joined(limbs, p - q))
    g = np.stack(g)
    g /= np.sqrt((g * g).sum(0)) + 1e-9
    ds = np.stack(ds)
    wt = np.exp(-np.maximum(ds - ds.min(0), 0) / (2.6 if not horn else .3))
    wt /= wt.sum(0)
    dep.ravel()[i] = t
    for ax in range(3):
        N[ax].ravel()[i] = g[ax]
    for A, f in ((hx, lambda l: l[7][0] / (np.hypot(*l[7]) + 1e-6)), (hy, lambda l: l[7][1] / (np.hypot(*l[7]) + 1e-6)), (along, lambda l: l[9])):
        A.ravel()[i] = sum(wt[k] * np.float32(f(l)) for k, l in enumerate(limbs))
    for k, l in enumerate(limbs):
        kind[l[8]].ravel()[i] += wt[k]
    if horn:
        shut += 1
    else:
        shut.ravel()[i] = sum(np.clip(_joined(limbs, p + g * r) / r, -.2, 1) * q for r, q in ((3., .3), (8., .4), (16., .3)))
    return dict(near=near, dep=dep, N=N, kind=kind, hx=hx, hy=hy, along=along, open=shut)


CXV, HZV = 500., FOOT - EYEH * PX * FAR / (FAR - 8.5)


# ---------------------------------------------------------------- bare branches
def grow(rng, x, y, ang, r, length, depth, out, bend=0., lift=.10):
    """One bough and all it carries. Angles in radians, 0 to the right, pi/2 up."""
    n = max(4, int(length / 15))
    pts = [(x, y, r)]
    a = ang
    step = length / n
    r1 = max(r * .42, .45)
    turn = rng.normal(bend, .04)
    side = 1 if rng.random() < .5 else -1
    wait = 1
    for i in range(n):
        turn = turn * .55 + rng.normal(bend * .3, .11)
        a += turn + lift * np.sin(np.pi / 2 - a) * .5
        st = step * rng.uniform(.75, 1.25)
        x += np.cos(a) * st
        y -= np.sin(a) * st
        rr = r + (r1 - r) * ((i + 1) / n) ** .8
        pts.append((x, y, rr))
        wait -= 1
        if depth > 0 and wait <= 0 and i < n - 1:
            side = -side if rng.random() < .8 else side
            left = 1 - i / n
            grow(rng, x, y, a + side * rng.uniform(.35, .85), max(rr * rng.uniform(.38, .62), .5),
                 length * rng.uniform(.30, .55) * (.45 + .75 * left), depth - 1, out, -side * .03, lift)
            wait = int(rng.integers(1, 4))
    out.append(np.array(pts))


def bough(rng, pts, out, twig=110, depth=2, gap=(20, 46), first=.12):
    """A bough drawn by hand, with twigs grown along it, turning up toward the light like tines."""
    c = spline(pts, n=12)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))]
    out.append(c[::4])
    s = seg[-1] * first
    side = 1 if rng.random() < .5 else -1
    while s < seg[-1] * .9:
        i = min(int(np.searchsorted(seg, s)), len(c) - 2)
        d = c[i + 1, :2] - c[i, :2]
        a = np.arctan2(-d[1], d[0])
        up = np.sign(np.sin(np.pi / 2 - a)) or 1
        side = -side if rng.random() < .55 else up
        grow(rng, c[i, 0], c[i, 1], a + side * rng.uniform(.45, .95), max(c[i, 2] * rng.uniform(.42, .62), .8),
             twig * rng.uniform(.45, 1.25) * (1 - .45 * s / seg[-1]), depth, out, side * .035, .10)
        s += rng.uniform(*gap)


def branches(paths, rng=None, minr=.55):
    im = Image.new('L', (W * SS, H * SS), 0)
    d = ImageDraw.Draw(im)
    for p in paths:
        q = p.copy()
        q[:, 2] = np.maximum(q[:, 2], minr)
        q[-1, 2] = .3
        o = tube(q, n=5) if len(q) > 2 else None
        if o is not None:
            d.polygon([(float(a) * SS, float(b) * SS) for a, b in o], fill=255)
    return np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255


# ---------------------------------------------------------------- the brush
def make_brush(rng, L, B, ang, curve, dry):
    """One bristle mark: coverage and thickness of paint."""
    R = int(np.ceil(np.hypot(L, B) * .5 + abs(curve) * L * .3)) + 2
    y, x = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
    c, s = np.cos(ang), np.sin(ang)
    u = (x * c - y * s) / (L * .5)
    v = (x * s + y * c) / (B * .5)
    v = v - curve * (u * u - .33) * L / B
    k = 25
    br = ndi.gaussian_filter1d(rng.standard_normal(k), .7)
    br = (br - br.min()) / (np.ptp(br) + 1e-6)
    vi = np.clip((v * .5 + .5) * (k - 1), 0, k - 1)
    streak = np.interp(vi, np.arange(k), br).astype(np.float32)
    ends = np.interp(vi, np.arange(k), ndi.gaussian_filter1d(rng.uniform(.55, 1.05, k), .6)).astype(np.float32)
    a = np.clip((1 - np.abs(v)) * B * .34, 0, 1) * np.clip((ends - u) * L * .10, 0, 1) * np.clip((u + ends) * L * .22, 0, 1)
    fade = np.clip((u + 1) * .5, 0, 1)
    a = a * np.clip(1 - dry * fade * (1.25 - streak) * 1.5, 0, 1)
    h = a * (.45 + .75 * streak + .35 * np.clip(np.abs(v) - .6, 0, 1))
    return a, h, R


class Canvas:
    def __init__(self, base, rng):
        self.c = base.astype(np.float32).copy()
        self.h = np.zeros((H, W), np.float32)
        self.rng = rng

    def strokes(self, study, theta, L, B, n, weight=None, opacity=.85, vary=.035, hue=.02, thick=1., dry=.5, clip=None,
                bend=.10, spread=.16, color=None):
        """Lay n marks of about L by B pixels, taking color from the study and direction from theta."""
        rng = self.rng
        NA = 28
        bank = [[make_brush(rng, L * rng.uniform(.75, 1.25), B * rng.uniform(.75, 1.2), np.pi * i / NA, c * bend, dry)
                 for c in (-1, -.3, .3, 1)] for i in range(NA)]
        if weight is None:
            xs, ys = rng.uniform(0, W, n), rng.uniform(0, H, n)
        else:
            cw = np.cumsum(weight.ravel().astype(np.float64))
            idx = np.searchsorted(cw, rng.uniform(0, cw[-1], n))
            idx = np.minimum(idx, H * W - 1)
            ys, xs = np.divmod(idx, W)
            xs = xs + rng.uniform(-.5, .5, n)
            ys = ys + rng.uniform(-.5, .5, n)
        xi, yi = np.clip(xs.astype(int), 0, W - 1), np.clip(ys.astype(int), 0, H - 1)
        th = theta[yi, xi] + rng.normal(0, spread, n)
        ai = np.round((th % np.pi) / np.pi * NA).astype(int) % NA
        ci = rng.integers(0, 4, n)
        cols = study[yi, xi] if color is None else np.broadcast_to(np.asarray(color, np.float32), (n, 3))
        val = rng.normal(0, vary, n)[:, None]
        cols = np.clip(cols * (1 + val * 2.2) + val * .35 + rng.normal(0, hue, (n, 3)) * np.array([1.1, .6, 1.]), 0, 1).astype(np.float32)
        lum = cols.mean(1)
        op = opacity * rng.uniform(.75, 1.1, n)
        C, HH = self.c, self.h
        for i in range(n):
            a, h, R = bank[ai[i]][ci[i]]
            x, y = xi[i], yi[i]
            x0, x1, y0, y1 = max(0, x - R), min(W, x + R + 1), max(0, y - R), min(H, y + R + 1)
            sl = (slice(y0 - y + R, y1 - y + R), slice(x0 - x + R, x1 - x + R))
            m = a[sl] * min(op[i], 1.)
            if clip is not None:
                m = m * clip[y0:y1, x0:x1]
            p = C[y0:y1, x0:x1]
            p += (cols[i] - p) * m[..., None]
            q = HH[y0:y1, x0:x1]
            q += (h[sl] * thick * (.35 + lum[i]) - q) * m * .9

    def lay(self, mask, color, thick=.3):
        m = np.clip(mask, 0, 1)
        self.c += (color - self.c) * m[..., None]
        self.h += (thick * (.35 + np.mean(color)) - self.h) * m * .7

    def line(self, pts, colors, rng, step=.45, rough=.35):
        """Drag a loaded brush along a line: points (x, y, radius), colors per point, broken as it goes."""
        c = spline(pts, n=16)
        seg = np.r_[0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))]
        m = max(3, int(seg[-1] / 1.1))
        t = np.linspace(0, seg[-1], m)
        x, y, r = (np.interp(t, seg, c[:, k]) for k in range(3))
        colors = np.atleast_2d(colors)
        cc = np.stack([np.interp(t / seg[-1], np.linspace(0, 1, len(colors)), colors[:, k]) for k in range(3)], 1)
        w = np.clip(1 + min(rough, .8) * ndi.gaussian_filter1d(rng.standard_normal(m), 14) * 2.0, .55, 1.5)
        al = np.clip(1.05 + rough * ndi.gaussian_filter1d(rng.standard_normal(m), 8) * 3.6, 0, 1)
        for i in range(m):
            rr = max(r[i] * w[i], .5)
            R = int(rr + 2)
            xa, ya = int(x[i]), int(y[i])
            x0, x1, y0, y1 = max(0, xa - R), min(W, xa + R + 1), max(0, ya - R), min(H, ya + R + 1)
            if x0 >= x1 or y0 >= y1:
                continue
            d = np.hypot(XX[y0:y1, x0:x1] - x[i], YY[y0:y1, x0:x1] - y[i])
            a = np.clip(rr - d + .5, 0, 1) * step * .72 * al[i]
            p = self.c[y0:y1, x0:x1]
            p += (cc[i].astype(np.float32) - p) * a[..., None]
            q = self.h[y0:y1, x0:x1]
            q += ((.35 + cc[i].mean()) * .9 - q) * a


def ramp(stops, x):
    xs = [s[0] for s in stops]
    return np.stack([np.interp(x, xs, [s[1][k] for s in stops]) for k in range(3)], -1).astype(np.float32)


def mix(a, b, m):
    return a + (np.asarray(b, np.float32) - a) * np.asarray(m)[..., None]


def flow(guides, sig=45.):
    """Direction field from guide lines (doubled angles, blended by nearness)."""
    P, A = [], []
    for g in guides:
        c = spline(g, n=6)
        d = np.gradient(c, axis=0)
        P.append(c)
        A.append(np.arctan2(-d[:, 1], d[:, 0]))
    P, A = np.vstack(P), np.concatenate(A)
    small = 8
    gy, gx = np.mgrid[0:H:small, 0:W:small]
    d2 = (gx[..., None] - P[:, 0]) ** 2 + (gy[..., None] - P[:, 1]) ** 2
    w = np.exp(-d2 / (2 * sig * sig)) + 1e-4 / (1 + d2)
    s, c = (w * np.sin(2 * A)).sum(-1), (w * np.cos(2 * A)).sum(-1)
    t = np.arctan2(s, c) / 2
    s2 = ndi.zoom(np.sin(2 * t), small, order=1)[:H, :W]
    c2 = ndi.zoom(np.cos(2 * t), small, order=1)[:H, :W]
    return (np.arctan2(s2, c2) / 2).astype(np.float32)


def lump(x, y, a, b, ang):
    c, s = np.cos(ang), np.sin(ang)
    u, v = (XX - x) * c - (YY - y) * s, (XX - x) * s + (YY - y) * c
    return np.exp(-((u / a) ** 2 + (v / b) ** 2))


# ---------------------------------------------------------------- the study: masses, light and air
def horizon_line(rng):
    x = np.arange(W)
    return 812 + 10 * np.sin(x / 170. + 1) + 5 * np.sin(x / 61.) - 14 * sm(500, 1000, x) - 8 * sm(300, 0, x)


def background(rng):
    n1, n2, n3 = noise(rng, 420, 90, 3), noise(rng, 180, 60, 3), noise(rng, 60, 60, 3)
    tilt = YY + .10 * (XX - 350) + 14 * n1
    sky = ramp([(0, (.135, .175, .235)), (110, (.235, .275, .315)), (200, (.42, .425, .40)), (290, (.70, .635, .495)),
                (380, (.93, .82, .60)), (480, (.98, .81, .55)), (560, (.80, .54, .36)), (700, (.40, .22, .19))], tilt)
    dim = ramp([(0, (.095, .125, .195)), (200, (.15, .18, .245)), (380, (.27, .235, .26)), (480, (.38, .235, .215)),
                (600, (.32, .17, .17))], tilt)
    glow = np.exp(-(((XX - 350) / 400) ** 2 + ((YY - 390) / 360) ** 2))
    sky = dim + (sky - dim) * np.clip(glow * 1.18, 0, 1)[..., None]
    cloud = sm(.35, 1.6, n1 + .5 * n2) * sm(20, 200, YY) * sm(430, 250, YY)
    sky = mix(sky, (.235, .185, .215), cloud * .55)
    under = sm(.2, 1.3, np.roll(n1 + .5 * n2, -22, 0)) * sm(.6, -.1, n1 + .5 * n2) * glow * sm(90, 260, YY)
    sky = mix(sky, (.78, .55, .37), under * .38)

    # the far wood: three ranks, each paler and softer the farther off it stands
    hz = horizon_line(rng)[None, :]
    x = np.arange(W)
    img = sky
    fine = noise(rng, 9, 6, 2)
    for k, (top, amp, soft, col, warm) in enumerate([(556, 62, 2.4, (.40, .33, .325), .62), (612, 84, 1.8, (.285, .245, .265), .46),
                                                     (676, 100, 1.2, (.180, .165, .195), .16)]):
        base = top - (70 + 74 * k) * sm(520, 1000, x) - (24 + 62 * k) * sm(190, 0, x)
        line = np.full(W, 2000.)
        yb = np.zeros((H, W), np.float32)
        cx = -30.
        while cx < W + 30:
            hh, ww = rng.uniform(.45, 1.45) * amp, rng.uniform(15, 27) * (1 + .4 * k)
            sl = (slice(0, 840), slice(int(max(0, cx - 1.5 * ww - 12)), int(min(W, max(1, cx + 1.5 * ww + 12)))))
            dy = YY[sl] - (base[int(np.clip(cx, 0, W - 1))] - hh)
            half = ww * np.clip(dy / (hh * 1.7), 0, 1.15) ** .85 * (1 + .22 * np.sin(dy / (3.6 + 1.6 * k) + cx))
            yb[sl] = np.maximum(yb[sl], sm(2.5, -2.5, np.abs(XX[sl] - cx) + 3.0 * fine[sl] - half) * (dy > 0))
            cx += ww * rng.uniform(.65, 1.7)
        m = blur(np.maximum(yb, sm(-2, 8, YY - base[None, :] - amp * .55 + 4 * fine)), soft)
        c = np.broadcast_to(np.array(col, np.float32), (H, W, 3))
        dep = YY - base[None, :]
        c = mix(c, (.66, .40, .26), glow ** 1.4 * warm * sm(150, -40, dep))
        c = c * (1 + .10 * fine * sm(120, 0, dep) + .07 * n2)[..., None]
        mist = sm(620, 822, YY + 14 * n2) * (.86 - .13 * k)
        c = mix(c, (.47, .445, .455), mist)
        img = img + (c - img) * m[..., None]
        # stems, standing in the mist
        stems = np.zeros((H, W), np.float32)
        for _ in range(26 - 5 * k):
            sx, sw = rng.uniform(0, W), rng.uniform(1.6, 3.4) * (1 + .7 * k)
            ys = rng.uniform(640, 720)
            sl = (slice(540, 860), slice(int(max(0, sx - 30)), int(min(W, sx + 30))))
            stems[sl] = np.maximum(stems[sl], np.clip(sw - np.abs(XX[sl] - sx - (YY[sl] - 800) * rng.normal(0, .025)) + .5, 0, 1)
                                   * sm(ys, ys + 70, YY[sl]) * rng.uniform(.5, 1))
        img = mix(img, np.array([.20, .165, .185]) + .05 * (1 - k), stems * (.42 + .10 * k) * m)

    # the clearing
    t = (YY - hz) / (H - hz)
    lane = t + .012 * n1 + .006 * n2
    snow = ramp([(0, (.50, .455, .44)), (.05, (.86, .77, .64)), (.13, (.86, .775, .65)), (.24, (.585, .58, .58)), (.42, (.44, .47, .515)),
                 (.70, (.315, .355, .425)), (1, (.165, .19, .26))], lane)
    # drifts, low as sleeping animals, their far edges lit and their near sides blue
    dr = noise(rng, 330, 54) + .55 * noise(rng, 130, 26) + .22 * noise(rng, 46, 13)
    sl = blur(np.gradient(dr, axis=0), 2) * (14 + 16 * np.clip(t, 0, 1))
    snow = snow * (1 + .19 * np.clip(sl, -1.6, 1.6))[..., None]
    snow = mix(snow, (.80, .71, .585), np.clip(sl - .55, 0, 1) * .30 * sm(.75, .15, t))
    side = 1 - .34 * sm(560, 1000, XX) - .12 * sm(150, 0, XX)
    snow = snow * side[..., None]
    g = blur((YY > hz).astype(np.float32), 2.5)
    img = img + (snow - img) * g[..., None]
    return np.clip(img, 0, 1), glow, g, n1, n2, n3


def paint(variant=0):
    rng = np.random.default_rng(1709)
    study, glow, ground, n1, n2, n3 = background(rng)
    hz = horizon_line(rng)[None, :]

    # shadow of the animal and the hollows of its tracks, before anything stands on the snow
    sh = np.zeros((H, W), np.float32)
    for p, l in zip(FEET, (1., .8, 1., .8)):
        cx, cy, _ = spot(p)
        s = np.clip((YY - cy) / 150, 0, 1.4)
        w = 11 + 30 * s
        sh = np.maximum(sh, l * np.exp(-((XX - cx - 78 * s) / w) ** 2) * sm(-8, 6, YY - cy) * sm(1.35, .6, s))
        sh = np.maximum(sh, .9 * np.exp(-((XX - cx + 1) / 24) ** 2 - ((YY - cy - 3) / 7) ** 2))
    body_sh = np.exp(-((XX - 660 - .3 * (YY - 1290)) / 255) ** 4 - ((YY - 1290) / 58) ** 2)
    sh = np.maximum(sh, body_sh * .9)
    for x, y, r, lean in ((924, 985, 58, .45), (62, 935, 20, .55)):              # and of the trees
        s = np.clip((YY - y) / 330, 0, 1.3)
        w = r * (1 + .9 * s)
        sh = np.maximum(sh, np.clip((w - np.abs(XX - x - lean * 330 * s)) / (6 + 40 * s) + .5, 0, 1) * sm(-12, 10, YY - y) * sm(1.25, .2, s) * .85)
    study = mix(study, (.125, .15, .225), sh * ground * .85)

    # directions of the brush over sky, wood and snow
    th = np.full((H, W), .12, np.float32) + .16 * n1 + .30 * sm(400, 60, YY) * sm(200, 900, XX)
    wood = sm(540, 610, YY) * (1 - ground)
    th = th * (1 - wood) + wood * (np.pi / 2 + .12 * n2)
    th = np.where(ground > .5, .02 + .16 * n1 + .10 * n2 - .16 * sm(900, 1300, YY) * sm(400, 0, XX) + .12 * sm(1000, 1300, YY) * sm(400, 900, XX), th)

    base = np.array([.285, .135, .115], np.float32) * (1 + .10 * n3[..., None] + .05 * n2[..., None])
    base = mix(base, (.27, .235, .245), ground * .93)            # the snow lies over a gray ground, not a red one
    base = mix(base, (.20, .135, .145), sm(420, 200, YY) * .75)
    cv = Canvas(np.clip(mix(base, study, .38 + .3 * (np.abs(XX - 500) > 485)), 0, 1), rng)
    cv.strokes(study, th, 120, 34, 1500, opacity=.80, vary=.03, thick=.7, dry=.75)
    cv.strokes(study, th, 72, 20, 4200, opacity=.80, vary=.034, thick=.9, dry=.65)
    cv.strokes(study, th, 40, 11, 8000, opacity=.78, vary=.034, thick=1., dry=.6)
    edge = blur(np.abs(ndi.sobel(study.mean(2), 0)) + np.abs(ndi.sobel(study.mean(2), 1)), 4)
    cv.strokes(study, th, 20, 5.5, 9000, weight=.25 * edge.mean() + edge, opacity=.75, vary=.03, thick=1., dry=.5)

    firs = (1 - ground) * sm(440, 540, YY) * (.35 + sm(830, 640, YY))
    cv.strokes(study, th, 24, 7, 2600, weight=firs + 1e-9, opacity=.75, vary=.02, hue=.012, dry=.5, spread=.3)
    droop = np.where(rng.random((H, W)) < .5, .55, -.55) * sm(720, 640, YY) + np.pi / 2 * sm(640, 720, YY)
    cv.strokes(study, droop.astype(np.float32), 9.5, 3.5, 22000, weight=firs * (.30 + sm(760, 640, YY)) + 1e-9, opacity=.80, vary=.022, hue=.012, dry=.35, spread=.3)
    # ---- the bare trees behind him
    trng = np.random.default_rng(77)
    frng = np.random.default_rng(5)
    for x, top, foot, wd, k in [(708, 500, 800, 44, .45), (640, 566, 806, 36, .60), (786, 520, 806, 48, .80), (836, 610, 812, 36, 1.), (985, 500, 806, 52, .8),
                                (18, 560, 806, 40, .75), (238, 606, 806, 30, .45), (128, 590, 804, 34, .55)]:
        dark = np.array([.118, .112, .142]) + (1 - k) * np.array([.12, .085, .075])
        hgt = foot - top
        cv.line([(x, top - 8, .8), (x + 1, top + hgt * .4, 2.2), (x, foot, 4)], np.stack([dark, dark, dark * .5 + .19]), frng, step=.6, rough=.3)
        y = top + 4.
        while y < foot - 40:
            t = (y - top) / hgt
            half = wd * min(1., (t * 1.35) ** .8 + .05) * frng.uniform(.45, 1.15)
            fog = sm(.45, 1., t) * .75
            for sd in (-1, 1):
                w = half * frng.uniform(.75, 1.1)
                col = dark * frng.uniform(.8, 1.2) * (1 - fog) + np.array([.37, .35, .365]) * fog
                r = 2.0 + 3.2 * min(t * 1.6, 1)
                cv.line([(x, y, r * .8), (x + sd * w * .5, y + w * .20, r), (x + sd * w, y + w * .46 - 3, .8)], col, frng, step=.55, rough=.6)
                if frng.random() < .24:                          # snow on the shelf of the bough
                    cv.line([(x + sd * w * .25, y - r * .6 + w * .08, .8), (x + sd * w * .6, y - r * .6 + w * .24, 1.5), (x + sd * w * .92, y + w * .40 - 4, .6)],
                            np.array([.36, .325, .33]) * (1 - .2 * k) * frng.uniform(.8, 1.15), frng, step=.45, rough=1.)
            y += frng.uniform(5, 9) * (1 + .7 * t)
    far, mid, near = [], [], []
    for x, y, a, r, l, dep, lst in [(752, 814, 1.52, 9, 520, 3, far)]:
        grow(trng, x, y, a, r, l, dep, lst)
    # the near oak on the right, whose boughs come down to meet the antlers
    trunk = np.array([(928, 1016, 82), (924, 975, 60), (916, 890, 47), (908, 760, 41), (912, 600, 38), (900, 440, 34), (880, 300, 28), (872, 170, 21), (850, 40, 15), (840, -40, 12)], float)
    near.append(trunk)
    for t, tw, dp in [([(906, 486, 17), (836, 436, 13), (752, 414, 10.5), (672, 360, 8.5), (622, 286, 6.4), (606, 208, 4.6), (616, 128, 2.6)], 120, 2),
                      ([(890, 336, 15), (806, 282, 12), (722, 250, 9.5), (650, 186, 7.4), (612, 112, 5.2), (606, 30, 3)], 120, 2),
                      ([(874, 186, 12), (802, 128, 9.5), (724, 94, 7.4), (664, 42, 5), (632, -20, 3)], 110, 2),
                      ([(886, 300, 11), (940, 236, 8), (984, 200, 6), (1030, 130, 4)], 100, 2),
                      ([(908, 560, 12), (956, 500, 9), (1000, 470, 7), (1040, 420, 5)], 90, 2),
                      ([(862, 90, 8), (900, 40, 6), (930, -20, 4)], 80, 1)]:
        bough(trng, t, mid, tw, dp)
    # a thin tree on the left
    lt = np.array([(62, 962, 34), (61, 930, 22), (58, 820, 16), (66, 640, 14), (56, 460, 12), (70, 300, 10), (62, 150, 7), (74, 30, 5), (70, -30, 4)], float)
    near.append(lt)
    for t, tw, dp in [([(60, 448, 8), (112, 396, 6.6), (156, 326, 5.4), (172, 244, 4.4), (164, 160, 3.4), (182, 76, 2)], 100, 2),
                      ([(66, 292, 8), (112, 232, 6.2), (138, 156, 4.8), (132, 78, 3.6), (152, -10, 2)], 100, 2),
                      ([(68, 120, 5), (112, 74, 4), (150, 20, 3), (214, -20, 2)], 80, 2),
                      ([(58, 560, 7), (24, 500, 5), (-10, 470, 4)], 70, 2), ([(62, 380, 6), (30, 300, 5), (8, 210, 4), (-14, 130, 3)], 90, 2)]:
        bough(trng, t, mid, tw, dp)
    # the snow comes up clean against the foot of the wood
    rim = sm(0, 7, YY - hz + 2 * n3) * sm(46, 14, YY - hz)
    cv.strokes(mix(study, study[np.clip((hz + 22).astype(int), 0, H - 1)[0], np.arange(W)][None], sm(24, 6, YY - hz)), np.full((H, W), .02, np.float32), 26, 6, 1100,
               weight=rim + 1e-9, opacity=.9, vary=.03, clip=rim, spread=.10, dry=.3)
    rough = np.clip(.80 + .22 * n3 + .2 * noise(rng, 5, 5), .15, 1)
    f = blur(branches(far, minr=.8), 1.1) * sm(808, 740, YY)
    cv.lay(f * .42 * rough, np.array([.235, .165, .165], np.float32), .25)
    f = branches(mid, minr=.7)
    dry = np.clip(.97 + .05 * n3 + .07 * noise(rng, 4, 4), .5, 1)
    tone = mix(np.zeros((H, W, 3), np.float32) + np.array([.122, .086, .090], np.float32), (.25, .155, .125), np.clip(glow, 0, 1) ** 2 * .55)
    tone = np.clip(tone * (1 + .16 * noise(rng, 14, 14, 2))[..., None], 0, 1)
    cv.c += (tone - cv.c) * (f * .94 * dry)[..., None]
    cv.h += (.20 - cv.h) * f * .6
    e = blur(np.clip(f - np.roll(np.roll(f, 3, 0), 3, 1), 0, 1), .6) * f
    cv.lay(e * .55 * np.clip(.4 + .7 * noise(rng, 30, 30), 0, 1), np.array([.42, .32, .25], np.float32), .4)

    # trunks, with bark laid down their length
    tm = branches(near)
    tstudy = np.zeros((H, W, 3), np.float32) + np.array([.145, .105, .105], np.float32)
    left = tm - np.roll(tm, 9, 1)
    tstudy = mix(tstudy, (.42, .27, .19), blur(np.clip(left, 0, 1), 3.5) * (.35 + .65 * glow) * 1.1)
    tstudy = mix(tstudy, (.19, .205, .255), blur(np.clip(tm - np.roll(tm, -14, 1), 0, 1), 5) * .7)
    tclip = np.clip(blur(tm, .8) * 1.3 - .1, 0, 1)
    vert = np.full((H, W), np.pi / 2, np.float32) + .12 * n2
    cv.lay(tclip * .8, np.array([.15, .10, .098], np.float32), .3)
    cv.strokes(tstudy, vert, 46, 9, 1300, weight=tm + 1e-9, opacity=.8, vary=.05, clip=tclip, dry=.7)
    cv.strokes(tstudy, vert, 24, 4.5, 2200, weight=tm + 1e-9, opacity=.7, vary=.06, clip=tclip, dry=.6)
    # snow lodged here and there on the upper side of the boughs
    for p in mid:
        if p[:, 2].mean() < 2.2:
            continue
        i = 1
        while i < len(p) - 3:
            ln = int(trng.integers(2, 5))
            q = p[i:i + ln + 1].copy()
            run = q[-1, :2] - q[0, :2]
            if len(q) >= 3 and abs(run[0]) > .55 * np.hypot(*run) and trng.random() < .75:
                q[:, 1] -= q[:, 2] * .85
                q[:, 2] = np.clip(q[:, 2] * .20, .5, 1.5) * np.r_[.4, np.ones(len(q) - 2), .3]
                cv.line(q, np.array([[.43, .42, .44]]) * trng.uniform(.8, 1.12), trng, step=.42, rough=1.3)
            i += ln + int(trng.integers(0, 3))
    # the snow drifts up round the feet of the trees
    for x, y, w_ in ((924, 996, 92), (62, 946, 40)):
        top = y - 15 * np.exp(-((XX - x) / (w_ * .7)) ** 2) + 3 * n3 + 3 * n2
        d = sm(-6, 7, YY - top) * sm(w_ * 1.7, w_ * .7, np.abs(XX - x)) * sm(y + 60, y + 14, YY)
        cv.strokes(study, th, 30, 7, 460, weight=d + 1e-9, opacity=.85, vary=.03, clip=d)
        cv.strokes(study * 1.10, th, 17, 3.6, 260, weight=d * sm(22, 3, YY - top) + 1e-9, opacity=.5, vary=.04, clip=d)

    him = paint_stag(cv, rng, glow, n1, n2, n3)
    drift(cv, rng, study, th, n2, n3)
    foreground(cv, rng, study, n1, n2, n3, np.maximum(tm, him))
    snowfall(cv)
    return finish(cv, rng, n1, n2, n3)


# ---------------------------------------------------------------- the animal
def _full(a, order=Image.BICUBIC):
    return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), order), np.float32)


def spot(p, head=False):
    """Where a point of the animal falls on the picture, and the size of one unit there."""
    q = _place(np.array(p, float), head)
    e = ((CXV - X0) / PX, EYEH, -FAR)
    z = q[2] - e[2]
    return CXV + PX * FAR * (q[0] - e[0]) / z, HZV - PX * FAR * (q[1] - e[1]) / z, PX * FAR / z


FEET = [(20.5, 0, -8.5), (7.5, .6, 8.5), (83, 0, -9), (70, .6, 9)]


def combed(grain, th, length, step):
    """Noise drawn out along the lie of the hair."""
    dx, dy = np.cos(th), -np.sin(th)
    out = np.zeros_like(grain)
    n = int(length / 2 / step)
    yy, xx = np.mgrid[0:grain.shape[0], 0:grain.shape[1]].astype(np.float32)
    for k in range(-n, n + 1):
        out += ndi.map_coordinates(grain, [yy + dy * k * step, xx + dx * k * step], order=1, mode='nearest')
    return (out - out.mean()) / (out.std() + 1e-6)


def coat(q, near):
    """What the eye would see of him: shape, light, the lie of the hair. All at full size."""
    ins = q['near'] <= 0
    i = ndi.distance_transform_edt(~ins, return_distances=False, return_indices=True)
    grow_ = lambda a: _full(a[i[0], i[1]])
    N = np.stack([grow_(q['N'][k]) for k in range(3)])
    N /= np.sqrt((N * N).sum(0)) + 1e-6
    return dict(cover=np.clip(1.15 - _full(q['near']) * PX / 1.5, 0, 1), dep=grow_(q['dep']), N=N, th=np.arctan2(grow_(q['hy']), grow_(q['hx'])),
                along=np.clip(grow_(q['along']), 0, 1), open=np.clip(grow_(q['open']), 0, 1), kind=np.stack([np.clip(grow_(q['kind'][k]), 0, 1) for k in range(15)]))


def way(v):
    v = np.array(v, np.float32)
    return v / np.linalg.norm(v)


def paint_stag(cv, rng, glow, n1, n2, n3):
    flesh, horn = coat(beast(False), 0), coat(beast(True), 0)
    hm = horn['cover'] * np.where(flesh['cover'] > .5, sm(1.5, -1.5, horn['dep'] - flesh['dep']), 1)
    fm = flesh['cover']
    N, kd, th = flesh['N'], flesh['kind'], flesh['th']
    K = {k: kd[v] for k, v in HAIR.items()}
    K['side'] = kd[0]
    shape = lambda c: np.broadcast_to(np.asarray(c, np.float32), (H, W, 3)).copy()

    # ---- the hair: fine on head and legs, long and rough on neck and mane
    box = (slice(400, 1150), slice(170, 870))
    lie = th[box] + .20 * n3[box]
    fine, mid, rough = (np.zeros((H, W), np.float32) for _ in range(3))
    white = lambda s: blur(rng.standard_normal((750, 700)).astype(np.float32), s)
    fine[box] = combed(white(.7), lie, 15, 1.5)
    mid[box] = combed(white(1.7), lie + .10 * n2[box], 30, 3)
    rough[box] = combed(white(3.1), lie + .16 * n3[box], 54, 5)
    shag = np.clip(K['mane'] * 1.1 + K['neck'] * .9 + K['belly'] * .8 + .25 * K['side'], 0, 1)
    sleek = np.clip(K['head'] + K['jaw'] + K['nose'] + K['leg'] + K['shank'] + K['hoof'] + K['ear'], 0, 1)
    hair = (.55 * fine + .45 * mid) * (1 - shag) + (.25 * fine + .50 * mid + .75 * rough) * shag
    hair = hair * (1 - .55 * sleek)

    # ---- his colors
    c = np.zeros((H, W, 3), np.float32)
    tint = dict(side=(.360, .225, .155), rump=(.345, .215, .150), belly=(.170, .118, .105), mane=(.205, .132, .108), neck=(.265, .165, .122), head=(.330, .222, .165),
                jaw=(.380, .285, .215), nose=(.150, .110, .108), ear=(.290, .195, .150), tail=(.40, .27, .18), leg=(.265, .172, .132), shank=(.235, .160, .130), hoof=(.095, .074, .082),
                thigh=(.305, .195, .142))
    tot = np.zeros((H, W), np.float32)
    for k, v in tint.items():
        c += K[k][..., None] * np.array(v, np.float32)
        tot += K[k]
    c /= np.maximum(tot, 1e-3)[..., None]
    rx, ry, u = spot((93, 80, -5))                                  # the pale patch beside the tail
    c = mix(c, (.66, .52, .37), np.clip(lump(rx + 3, ry + 6, 17, 52, 1.72) * 1.3, 0, 1) * np.clip(K['rump'] + K['tail'] + K['thigh'], 0, 1) * .75)
    c = mix(c, (.21, .135, .11), np.clip(lump(*spot((55, 97, 0))[:2], 210, 12, -.02), 0, 1) * .55)            # and the dark line along the spine
    c = c * (1 + .08 * n2 + .05 * n3)[..., None]

    # ---- the light: last sun from behind him on the left, dusk from above, a little cold from the snow
    dot = lambda v: N[0] * v[0] + N[1] * v[1] + N[2] * v[2]
    N = N + np.stack([.10 * hair * np.sin(th), -.10 * hair * np.cos(th), 0 * hair]) * (1 - .5 * sleek)
    ao = .30 + .70 * sm(.05, .95, flesh['open'])
    sky = np.clip(.42 + .58 * dot(way((-.42, .72, -.55))), 0, 1) ** 1.7
    side = np.clip(dot(way((-.80, .28, -.42))), 0, 1) ** 1.4
    side = side * (1 - .62 * sm(570, 650, XX) * sm(960, 860, YY))
    snow = np.clip(.15 - .85 * N[1], 0, 1)
    E = np.array([.98, .95, .92]) * (1.20 * sky * ao)[..., None] + np.array([1.15, .88, .62]) * (.40 * side * ao)[..., None] + np.array([.52, .60, .78]) * (.42 * snow * ao)[..., None] + .15
    c = c * E
    at = lambda p, a, b, ang=0.: lump(*spot(p)[:2], a * PX, b * PX, ang)
    c = c * (1 + .30 * at((21, 80, -11), 7, 15, .35) - .30 * at((38, 63, -12), 6, 13, -.15) - .24 * at((68, 70, -13), 5, 12, -.2) + .22 * at((83, 84, -12), 9, 9)
             + .16 * at((50, 82, -14), 14, 8, .05) - .16 * at((34, 86, -10), 4, 12, -.5))[..., None]
    for z, a, b, k in ((-8.5, (20.9, 29.5), (91.0, 37.5), 1.), (8.5, (11.4, 31.0), (81.0, 39.0), .5)):                 # knee and hock stand out from the shin
        c = c * (1 + k * (.62 * at((*a, z), 1.7, 3.2) - .30 * at((a[0] + 3.2, a[1] - 6, z), 1.3, 9) + .55 * at((b[0] - .8, b[1] - .5, z), 2.0, 3.6, -.3) - .28 * at((b[0] + .4, b[1] - 11, z), 1.3, 8, -.12)))[..., None]
    c = c * (1 + (.17 + .13 * shag) * np.clip(hair, -2.2, 2.2))[..., None]
    behind = np.clip(dot(way((-.40, .52, .72))) + .05 * hair, 0, 1)
    edge = behind ** 1.5 * np.clip(1 + .35 * hair, .2, 2) * sm(1120, 800, YY) + .25 * behind ** 1.5
    c = mix(c, (.93, .76, .52), np.clip(1.30 * edge, 0, .92))
    c = c * (1 - .34 * sm(467, 476, flesh['dep']) * np.clip(K['leg'] + K['shank'] + K['thigh'] + K['hoof'], 0, 1))[..., None]            # the far legs stand in his own shade
    g_ = c.mean(2, keepdims=True)
    c = np.clip(g_ + (c - g_) * .76, .035, 1) * np.array([.98, .985, 1.03], np.float32)

    # ---- his colors go on: broad for the masses, then hair by hair
    e = fm * (1 - fm) * 4
    clip = np.clip(fm * 1.25 - .12 + .22 * hair * e, 0, 1)
    w = (fm > .5) + 1e-9
    wide = lambda s: np.stack([blur(c[..., k], s) for k in range(3)], -1)
    cv.lay(clip * .97, wide(6), .3)
    cv.strokes(wide(3), th, 40, 11, 1100, weight=w * (1 - .8 * sleek), opacity=.70, vary=.02, hue=.010, clip=clip, spread=.14)
    loose = np.maximum(clip, np.clip(blur(fm, 2.6) * 1.35 - .12, 0, 1) * np.clip(.25 + .75 * shag, 0, 1) * (1 - sleek))
    cv.strokes(c, th, 26, 5.4, 3400, weight=w * (1 - .7 * sleek), opacity=.66, vary=.030, hue=.012, clip=loose, spread=.16)
    cv.strokes(c, th, 17, 3.1, 5200, weight=w * (.5 + .5 * sleek + .4 * shag), opacity=.68, vary=.035, hue=.012, clip=np.where(sleek > .4, clip, loose), spread=.15)
    cv.strokes(c, th, 11, 2.1, 5200, weight=w * (.25 + 1.6 * sleek), opacity=.70, vary=.028, hue=.010, clip=clip, spread=.12, dry=.35)
    cv.c += (c - cv.c) * (clip * .30)[..., None]

    # ---- locks: they hang from throat and breast, and part over the shoulder
    def locks(n, weight, lo, hi, dark, r=1.5, sway=.20):
        cw = np.cumsum((weight * w).ravel().astype(np.float64))
        for j in np.minimum(np.searchsorted(cw, rng.uniform(0, cw[-1], n)), H * W - 1):
            y, x = divmod(int(j), W)
            a = th[y, x] + rng.normal(0, sway)
            L = rng.uniform(lo, hi)
            b = rng.normal(0, .22)
            base = c[y, x]
            col = base * rng.uniform(.38, .62) if rng.random() < dark else np.minimum(base * rng.uniform(1.25, 1.7) + .02, .85)
            p1 = (x + np.cos(a) * L * .5, y - np.sin(a) * L * .5)
            cv.line([(x, y, r * .55), (*p1, r * rng.uniform(.8, 1.15)), (p1[0] + np.cos(a + b) * L * .5, p1[1] - np.sin(a + b) * L * .5, .35)], col, rng, step=.50, rough=.45)
    front = blur(np.clip(fm - np.roll(fm, 14, 1), 0, 1), 3) * np.clip(K['mane'] + K['neck'], 0, 1)
    locks(170, front + .05 * K['mane'], 22, 50, .55, 1.7)
    locks(150, (K['neck'] + .8 * K['mane']) * (1 - sm(370, 420, XX) * (1 - sm(.93, 1, blur(fm, 9)))), 18, 40, .60, 1.4)
    under = blur(np.clip(fm - np.roll(fm, -12, 0), 0, 1), 3) * np.clip(K['belly'] + K['mane'] + .5 * K['side'], 0, 1)
    locks(80, under, 14, 28, .75, 1.4)
    within = sm(.93, 1, blur(fm, 9))
    locks(190, within * (K['side'] * sm(560, 420, XX) + .35 * K['side'] + .30 * K['rump']), 12, 26, .55, 1.1, .16)

    # ---- the last sun along nape and back: thick bone-colored paint, broken
    top = np.clip(fm - np.roll(np.roll(fm, 5, 0), 1, 1), 0, 1) * sm(780, 690, YY) * sm(330, 372, XX) * (1 - K['ear'])
    top = blur(top, .8) * np.clip(.66 + .50 * noise(rng, 60, 38, 2), .10, 1.4)
    over = np.maximum(clip, np.clip(blur(fm, 1.5) * 1.5 - .1, 0, 1))
    cv.strokes(shape((.80, .665, .475)), th, 22, 4.2, 420, weight=top + 1e-9, opacity=.60, vary=.07, clip=over, spread=.16, thick=1.7, dry=.8)
    cv.strokes(shape((.88, .76, .57)), th, 14, 2.8, 420, weight=top ** 1.4 + 1e-9, opacity=.78, vary=.06, clip=over, spread=.20, thick=2., dry=.7)

    brow = blur(np.clip(fm - np.roll(np.roll(fm, 4, 0), 2, 1), 0, 1), .7) * np.clip(K['head'], 0, 1) * sm(350, 335, XX) * np.clip(.7 + .5 * noise(rng, 26, 26), .1, 1.3)
    cv.strokes(shape((.86, .73, .53)), th, 13, 2.4, 300, weight=brow + 1e-9, opacity=.70, vary=.05, clip=over, spread=.12, thick=1.8, dry=.7)

    # ---- the lower legs: short dry hairs along the bone, warm where the sun comes round them and cool from the snow behind
    low = np.clip(K['shank'] + K['leg'], 0, 1) * sm(900, 940, YY)
    warm = blur(np.clip(fm - np.roll(fm, 4, 1), 0, 1), .8) * low
    cool = blur(np.clip(fm - np.roll(fm, -4, 1), 0, 1), .8) * low
    cv.strokes(shape((.52, .385, .265)), th, 12, 1.9, 260, weight=low * (.4 + warm) + 1e-9, opacity=.42, vary=.07, clip=clip, spread=.14, dry=.6)
    cv.strokes(shape((.115, .085, .085)), th, 13, 1.8, 200, weight=low * (.3 + cool) + 1e-9, opacity=.45, vary=.02, clip=clip, spread=.14, dry=.4)
    cv.strokes(shape((.78, .63, .44)), th, 13, 1.7, 170, weight=warm + 1e-9, opacity=.60, vary=.06, clip=over, spread=.10, thick=1.5, dry=.6)
    cv.strokes(shape((.40, .44, .53)), th, 14, 1.6, 150, weight=cool + 1e-9, opacity=.55, vary=.04, clip=over, spread=.10, dry=.6)

    antlers(cv, rng, horn, hm)
    head(cv, rng, c, clip)
    breath(cv, rng, glow)
    return np.maximum(fm, hm)


def antlers(cv, rng, q, m):
    """Dark and grooved at the root, worn pale at every tip."""
    N, t, th = q['N'], q['along'], q['th']
    dot = lambda v: N[0] * v[0] + N[1] * v[1] + N[2] * v[2]
    box = (slice(200, 520), slice(240, 540))
    g = np.zeros((H, W), np.float32)
    g[box] = combed(blur(rng.standard_normal((320, 300)).astype(np.float32), .8), th[box], 22, 2)
    c = ramp([(0, (.225, .158, .122)), (.45, (.300, .220, .165)), (.72, (.47, .375, .285)), (.90, (.80, .70, .545)), (1, (.90, .82, .67))], t + .04 * g)
    low = sm(460, 380, YY)                                           # the beam itself stays brown well up
    c = c * (.42 + .75 * np.clip(.4 + .6 * dot(way((-.55, .55, -.62))), 0, 1))[..., None] * (1 + .13 * g)[..., None]
    c = mix(c, (.96, .80, .56), np.clip(dot(way((-.62, .35, .70))), 0, 1) ** 1.6 * (.62 + .25 * low))
    c = mix(c, (.085, .062, .070), np.clip(dot(way((.72, -.45, -.2))), 0, 1) ** 1.6 * .55 * (1 - .5 * t))
    c = np.clip(c, .03, 1)
    clip = np.clip(m * 1.2 - .1, 0, 1)
    cv.lay(clip * .96, c, .4)
    w = (m > .4) + 1e-9
    cv.strokes(c, th, 16, 3.0, 1000, weight=w, opacity=.62, vary=.03, hue=.01, clip=clip, spread=.05, dry=.6, bend=.03)
    cv.strokes(c, th, 10, 2.0, 1300, weight=w, opacity=.62, vary=.03, hue=.01, clip=clip, spread=.05, dry=.5, bend=.03, thick=1.3)
    cv.c += (c - cv.c) * (clip * .35)[..., None]
    for s in (1, -1):                                                # the rough crown where each leaves the skull
        x, y, u = spot((-2.6, 134.0, 3.1 * s), True)
        for _ in range(16):
            b = rng.uniform(-1, 1)
            cv.line([(x + b * 2.9 * u, y + abs(b) * 2.4, 1.5), (x + b * 3.2 * u, y - 4, 1.8), (x + b * 2.6 * u, y - 8, .6)], np.array([.34, .25, .185]) * rng.uniform(.40, 1.25), rng, step=.4)


def head(cv, rng, c, clip):
    """Eye, nose, mouth, ear: a few touches each."""
    def dab(pts, col, step=.55, rough=.2):
        cv.line(np.array([(*spot(p[:3], True)[:2], p[3]) for p in pts]), np.asarray(col, float), rng, step=step, rough=rough)
    DK = (.070, .050, .058)
    x, y, u = spot((-11.4, 127.9, -5.0), True)
    cv.lay(np.clip(lump(x - 3, y + 6, 13, 4.5, .5), 0, 1) * .62, np.array([.115, .078, .078], np.float32), .3)       # the hollow under the eye
    eye = np.clip(1.6 - np.hypot(((XX - x) + .25 * (YY - y)) / 6.6, ((YY - y) - .22 * (XX - x)) / 4.6) * 1.2, 0, 1)
    cv.lay(eye * .95, np.array(DK, np.float32), .5)
    cv.line([(x - 8, y - 2, .8), (x - 2, y - 6, 1.5), (x + 7, y - 4, 1.0)], np.array([.50, .375, .27]), rng, step=.5, rough=.3)               # lid
    cv.line([(x - 2.6, y - 1.8, .8), (x - 1.0, y - 2.2, .9)], np.array([.74, .68, .58]), rng, step=.8, rough=0)
    dab([(-29.8, 119.4, -3.0, 2.0), (-30.8, 117.8, -3.0, 2.6), (-30.4, 116.0, -2.8, 1.8)], DK, .55, .2)
    dab([(-29.0, 120.4, -2.4, .8), (-31.0, 119.4, -2.2, 1.2), (-32.2, 117.8, -2.0, .8)], (.62, .56, .50), .5, .4)                             # wet light on it
    dab([(-31.2, 114.3, -2.2, .9), (-26.0, 114.6, -3.2, 1.2), (-20.5, 116.0, -3.9, .6)], (.105, .072, .075), .5, .3)                          # mouth
    dab([(-29.0, 113.2, -2.4, .9), (-25.0, 113.2, -2.8, 1.3), (-20.0, 113.6, -3.2, .7)], (.52, .43, .34), .35, .5)                              # pale chin
    ear = [(-.6, 131.8, -6.6), (3.0, 134.4, -10.2), (6.4, 136.9, -13.4), (9.2, 139.0, -15.4)]
    dab([(*p, r) for p, r in zip(ear, (1.6, 5.2, 4.2, .6))], [(.095, .064, .068), (.150, .098, .090)], .5, .2)                               # the hollow of the ear
    for i in range(9):
        t = i / 8
        p = np.array(ear[0]) + (np.array(ear[3]) - ear[0]) * t
        dab([(p[0] - .4, p[1] - 1.0, p[2], .9), (p[0] + .9, p[1] + .3, p[2], 1.1), (p[0] + 2.4, p[1] + 1.5, p[2], .4)], (.36, .265, .20), .30, .6)
    dab([(-1.0, 133.6, -7.0, .8), (2.4, 137.0, -10.0, 1.6), (6.0, 139.4, -13.2, 1.4), (10.0, 140.4, -15.4, .6)], [(.72, .56, .39), (.90, .76, .56)], .5, .5)
    for _ in range(34):                                              # a tuft between the antlers
        q = (rng.uniform(-6.0, .5), rng.uniform(133.2, 134.8), rng.uniform(-3.4, 1.5))
        dab([(*q, 1.4), (q[0] - 1.1, q[1] - 1.0, q[2], 1.4), (q[0] - rng.uniform(1.6, 3.4), q[1] - rng.uniform(2.2, 3.6), q[2], .4)], np.array([.24, .155, .12]) * rng.uniform(.6, 1.7), .4)


def breath(cv, rng, glow):
    """One breath: close and white at the nostril, then drifting off to the left and coming apart."""
    rng = np.random.default_rng(31)
    x0, y0, _ = spot((-31.4, 117.4, -2.6), True)
    gx, gy = XX[::2, ::2], YY[::2, ::2]
    d = np.zeros(gx.shape, np.float32)
    c = spline(np.array([(-3, 1, 3), (-14, 5, 5.5), (-32, 9, 9.5), (-58, 8, 15), (-88, -1, 21), (-122, -17, 27), (-158, -36, 32)], float), n=10)
    for i, (x, y, r) in enumerate(c):
        t = i / (len(c) - 1)
        for _ in range(5):
            a, b = rng.normal(0, r * .55, 2)
            rr = r * rng.uniform(.35, .75)
            d += (1 - t) ** 1.5 * np.exp(-((gx - x0 - x - a) ** 2 + (gy - y0 - y - b * .8) ** 2) / (2 * rr * rr)) * .30 * min(1., 9 / r + .22)
    d = np.asarray(Image.fromarray(d).resize((W, H), Image.BICUBIC))
    n = noise(rng, 30, 20, 3)
    far = np.clip((x0 - XX) / 130, 0, 1)
    d = np.clip(d, 0, 1.0) * np.clip(1 + (.15 + .62 * far) * n - .25 * far, .0, 1.6) * sm(x0 - 1, x0 - 9, XX)
    d = blur(np.clip(d, 0, .95), 1.6)
    col = np.array([.88, .82, .71], np.float32)
    cv.lay(d * .60, col, .3)
    th = flow([[(x0, y0), (x0 - 40, y0 + 9), (x0 - 90, y0), (x0 - 160, y0 - 36)]], 60.)
    st = np.zeros((H, W, 3), np.float32) + col
    cv.strokes(st, th, 30, 9, 90, weight=d ** 1.5 + 1e-9, opacity=.17, vary=.04, clip=np.clip(d * 1.6, 0, 1), spread=.45, dry=.9, bend=.35)


def drift(cv, rng, study, th, n2, n3):
    """Fresh snow, deep enough to take his feet."""
    for p, w in zip(FEET, (42, 34, 44, 36)):
        px, py, _ = spot(p)
        u = (XX - px + 4) / w                                    # he has trodden it down where he stands, and it is pushed up in front and behind
        top = py - 9 - 11 * np.exp(-((u + .82) / .30) ** 2) - 13 * np.exp(-((u - .74) / .34) ** 2) + 6 * np.maximum(np.abs(u) - 1, 0) ** 2 + 3.5 * n3 + 1.5 * n2
        d = sm(-4, 5, YY - top) * sm(w * 1.5, w * .7, np.abs(XX - px)) * sm(py + 34, py + 6, YY)
        cv.strokes(study, th, 28, 7, 240, weight=d + 1e-9, opacity=.9, vary=.03, clip=d, spread=.12)
        lip = d * sm(13, 2, YY - top) * sm(.25, .6, np.abs(u))
        cv.strokes(np.clip(study * 1.22 + .02, 0, 1), th, 17, 4.2, 80, weight=lip + 1e-9, opacity=.60, vary=.04, clip=d, spread=.14, thick=1.3)
        hole = np.exp(-((XX - px - 2) / 14) ** 2 - ((YY - top + 1) / 4.5) ** 2)
        cv.lay(hole * .60, np.array([.115, .105, .140], np.float32), .1)


def snowfall(cv):
    """The first of it: few flakes, wide apart, larger the nearer they fall."""
    r = np.random.default_rng(24)
    for i in range(330):
        x, y = r.uniform(0, W), r.uniform(0, H)
        near = r.random() ** 2.6
        a, b = 1.5 + 3.4 * near, 1.5 + 4.6 * near
        k = r.uniform(.30, .62) + .20 * near
        R = int(b * 2.2) + 2
        x0, x1, y0, y1 = max(0, int(x) - R), min(W, int(x) + R + 1), max(0, int(y) - R), min(H, int(y) + R + 1)
        dx, dy = XX[y0:y1, x0:x1] - x, YY[y0:y1, x0:x1] - y
        u, v = dx + .35 * dy, dy - .35 * dx
        m = np.exp(-((u / a) ** 2 + (v / b) ** 2) ** 1.3) * k
        q = cv.c[y0:y1, x0:x1]
        c = np.array([.74, .72, .68], np.float32) * (.80 + .20 * r.random())
        q += (np.maximum(c, q) - q) * m[..., None]
        cv.h[y0:y1, x0:x1] += (1.0 - cv.h[y0:y1, x0:x1]) * m * .8


# ---------------------------------------------------------------- the near ground
def foreground(cv, rng, study, n1, n2, n3, trees):
    # thick light on the clearing where the last sun crosses it
    lane = np.exp(-((YY - 872 - .03 * (XX - 300) - 7 * n1) / 26) ** 2) * sm(760, 420, XX) * sm(-60, 160, XX)
    lane = lane + .6 * np.exp(-((YY - 935 - 8 * n2) / 13) ** 2) * sm(520, 260, XX)
    st = np.zeros((H, W, 3), np.float32) + np.array([.84, .745, .60], np.float32)
    keep = np.clip(1 - 1.3 * blur(trees, 1.5), 0, 1)
    cv.strokes(st, np.full((H, W), .03, np.float32), 34, 6, 420, weight=lane + 1e-9, opacity=.55, vary=.05, clip=np.clip(lane * 1.5, 0, 1) * keep, dry=.9, thick=1.6, spread=.08)

    th0 = np.full((H, W), .02, np.float32)
    # a fallen bough in the snow
    brng = np.random.default_rng(12)
    fall = []
    bough(brng, [(-30, 1292, 17), (50, 1270, 14.5), (130, 1264, 12), (206, 1240, 10), (276, 1226, 7.6), (336, 1186, 5.4), (392, 1168, 3)], fall, 125, 2, (34, 70), .10)
    f = branches(fall, minr=.8)
    cv.lay(blur(np.roll(np.roll(f, 14, 0), 12, 1), 5) * .55, np.array([.080, .095, .145], np.float32), .1)
    cl = np.clip(f * 1.1, 0, 1) * np.clip(.86 + .16 * n3, 0, 1)
    cv.lay(cl * .95, np.array([.088, .068, .080], np.float32), .4)
    fth = flow([p[:, :2] for p in fall if p[:, 2].max() > 4], 14.)
    cv.strokes(np.zeros((H, W, 3), np.float32) + np.array([.155, .11, .11], np.float32), fth, 26, 4, 420, weight=f + 1e-9, opacity=.55, vary=.05, clip=cl, spread=.08)
    e = blur(np.clip(f - np.roll(f, 5, 0), 0, 1), .8) * np.clip(.5 + .8 * noise(brng, 30, 30), 0, 1)
    cv.strokes(np.zeros((H, W, 3), np.float32) + np.array([.37, .385, .44], np.float32), fth, 20, 3.4, 420, weight=e + 1e-9, opacity=.6, vary=.06, clip=np.clip(blur(f, 1.) * 1.4, 0, 1), spread=.10, dry=.8)
    d = sm(-5, 8, YY - (1284 - .10 * XX + 7 * n2 + 5 * n3)) * sm(300, 170, XX) * sm(1345, 1300, YY)       # half under the drift
    cv.strokes(study, th0, 30, 7, 420, weight=d + 1e-9, opacity=.8, vary=.03, clip=d)

    # dead stalks at the near edge
    for x, y, hgt in [(712, 1380, 150), (742, 1384, 215), (764, 1380, 130), (912, 1385, 220), (938, 1388, 320), (960, 1385, 260), (978, 1380, 350), (884, 1382, 140)]:
        for _ in range(2):
            lean = brng.normal(.02, .09)
            hh = hgt * brng.uniform(.7, 1.05)
            xx = x + brng.uniform(-10, 10)
            pts = np.array([(xx, y, 3.4), (xx + lean * hh * .4, y - hh * .5, 2.3), (xx + lean * hh * 1.25, y - hh, .8)])
            cv.line(pts, np.array([[.075, .062, .078], [.095, .072, .080], [.15, .108, .10]]), brng, step=.75, rough=.35)
            for f in np.r_[.52:.98:7j] + brng.uniform(-.03, .03, 7):
                c = pts[1, :2] + (pts[2, :2] - pts[1, :2]) * (f * 2 - 1)
                sd = brng.choice([-1, 1])
                k = 1.25 - f * .6
                cv.line([(c[0], c[1], 1.3), (c[0] + sd * 4 * k, c[1] - 9 * k, 1.6), (c[0] + sd * brng.uniform(5, 13) * k, c[1] - brng.uniform(16, 24) * k, .6)],
                        np.array([.13, .094, .092]) * brng.uniform(.8, 1.3), brng, step=.65, rough=.4)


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


def finish(cv, rng, n1, n2, n3):
    c, h = cv.c, cv.h
    # light raking over the ridges of the paint, and the weave where it lies thin
    weave = .5 * (np.sin(XX * 2 * np.pi / 5.2) * np.sin(YY * 2 * np.pi / 5.2))
    hh = h + .020 * weave * np.clip(1 - h, .2, 1)
    gy, gx = np.gradient(blur(hh, .7))
    rel = np.clip(-(gx * .6 + gy * .9), -.16, .16)
    c = c * (1 + 1.15 * rel[..., None]) + np.clip(rel, 0, 1)[..., None] * .10
    # warm varnish, thicker toward the corners and unevenly wiped
    r = np.hypot((XX - 470) / 700, (YY - 660) / 860)
    v = np.clip(.42 + .62 * sm(.55, 1.25, r) + .06 * n1 + .04 * n2, 0, 1.1)
    tint = 1 - v[..., None] * (1 - np.array([.90, .80, .60], np.float32))
    c = c * tint * (1 - .30 * sm(.70, 1.35, r))[..., None]
    c = c + np.array([.022, .013, .004], np.float32) * v[..., None]
    # cracks: a coarse net and a finer one, plainest in thick light paint
    lum = blur(c.mean(2), 5)
    where = np.clip(.22 + 1.25 * lum + .20 * noise(rng, 170), .08, 1.)
    k = craquelure(rng, np.clip(where * .62, .04, .60)) * np.clip(.35 + .8 * lum, 0, 1) * .34
    c = c * (1 - k[..., None] * np.array([.62, .68, .74], np.float32))
    lip = np.clip(np.roll(k, 1, 0) - k, 0, 1)
    c = c + lip[..., None] * .05 * c
    c = c.mean(2, keepdims=True) * .09 + c * .91                 # reds and golds gone a little faint
    # grime along the bottom edge
    g = sm(1230, 1375, YY + 16 * n2) * .38
    c = mix(c, (.115, .085, .065), g)
    return np.clip(LIFT * np.clip(c, 0, 1) ** GAMMA, 0, 1).astype(np.float64)


GAMMA, LIFT = .92, 1.03

if __name__ == '__main__':
    import sys
    import time
    t0 = time.time()
    a = paint()
    out = sys.argv[1]
    im = Image.fromarray((a * 255 + .5).astype(np.uint8))
    im.save(out + '.png')
    hf = im.resize((W // 2, H // 2), Image.LANCZOS)
    hf.save(out + '_half.png')
    hf.resize((125, 170), Image.LANCZOS).save(out + '_tiny.png')
    b = np.asarray(hf, float).mean(2) / 255
    print('time %.1f mean %.3f  >.55 %.3f  <.05 %.3f' % (time.time() - t0, b.mean(), (b > .55).mean(), (b < .05).mean()))
