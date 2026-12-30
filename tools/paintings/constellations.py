"""An old painted chart of the night sky: a great divided circle, worn gold stars, seven chalk figures, banked cloud at the rim."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

TITLE = 'The Night Sky, Cleaned Once'
FRAME = 'black and gold'
VARIANTS = 1

H, W = 1360, 1000
CX, CY, R = 500.0, 604.0, 440.0          # the great circle
PX, PY = 474.0, 566.0                    # where its lines meet: a little off the middle, as a hand would have it
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


# ---------------------------------------------------------------- small tools
def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    t = np.asarray(t, np.float32)
    if t.ndim == 2:
        t = t[..., None]
    return a + (b - a) * t


def noise(rng, scale, octaves=4, stretch=(1, 1)):
    """Soft cloudy noise, 0..1, mean about .5."""
    out, amp, tot = np.zeros((H, W), np.float32), 1.0, 0.0
    for o in range(octaves):
        s = scale / 2 ** o
        h, w = int(H / (s * stretch[0])) + 4, int(W / (s * stretch[1])) + 4
        g = rng.random((h, w)).astype(np.float32)
        c = np.stack([YY / (s * stretch[0]) + 1, XX / (s * stretch[1]) + 1])
        out += amp * ndi.map_coordinates(g, c, order=1 if s < 6 else 3, mode='nearest')
        tot += amp
        amp *= .5
    out /= tot
    return np.clip((out - .5) * 1.7 + .5, 0, 1)


def curve(pts, step=1.0):
    """A soft line through the points; a point given as (x, y, 1) is a corner."""
    P = [np.array(p[:2], float) for p in pts]
    corner = [len(p) > 2 for p in pts]
    out = []
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        m0 = (b - P[i - 1]) / 2 if i > 0 and not corner[i] else (b - a) * .9
        m1 = (P[i + 2] - a) / 2 if i + 2 < len(P) and not corner[i + 1] else (b - a) * .9
        if i > 0 and not corner[i]:
            m0 *= min(1, 2 * np.hypot(*(b - a)) / (np.hypot(*(b - P[i - 1])) + 1e-6))
        if i + 2 < len(P) and not corner[i + 1]:
            m1 *= min(1, 2 * np.hypot(*(b - a)) / (np.hypot(*(P[i + 2] - a)) + 1e-6))
        n = max(2, int(np.hypot(*(b - a)) / step))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append((2 * t**3 - 3 * t**2 + 1) * a + (t**3 - 2 * t**2 + t) * m0 + (-2 * t**3 + 3 * t**2) * b + (t**3 - t**2) * m1)
    out.append(P[-1][None])
    return np.concatenate(out)


class Pen:
    """Lines of uneven pressure on a sheet twice as large."""
    def __init__(self, rng):
        self.im = Image.new('L', (W * 2, H * 2), 0)
        self.d = ImageDraw.Draw(self.im)
        self.rng = rng

    def line(self, p, width=2.0, press=1.0, wob=.9, vary=.45, gaps=0.0):
        rng = self.rng
        far = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        at = np.linspace(0, far[-1], max(2, int(far[-1] / .5)))
        p = np.stack([np.interp(at, far, p[:, 0]), np.interp(at, far, p[:, 1])], 1)
        n = len(p)
        if n < 2:
            return
        k = max(4, n // 50 + 3)
        def soft(lo, hi):
            return np.interp(np.linspace(0, k - 1, n), np.arange(k), rng.uniform(lo, hi, k))
        w = width * soft(1 - vary, 1 + vary)
        v = press * soft(.45 if gaps else .65, 1.0)
        if gaps:
            k2 = max(4, n // 28 + 3)
            v = v * (np.interp(np.linspace(0, k2 - 1, n), np.arange(k2), rng.random(k2)) > gaps)
        x, y = p[:, 0] + wob * soft(-1, 1), p[:, 1] + wob * soft(-1, 1)
        for i in range(n):
            if v[i] > .02:
                a, b, r = x[i] * 2, y[i] * 2, w[i]
                self.d.ellipse((a - r, b - r, a + r, b + r), fill=int(255 * v[i]))

    def get(self):
        return np.asarray(self.im.resize((W, H), Image.BOX), np.float32) / 255


def fill(poly):
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).polygon([tuple(q) for q in poly], fill=255)
    return np.asarray(im, np.float32) / 255


# ---------------------------------------------------------------- the brush
def brushes(rng, n=14, bl=96, bw=28):
    """Marks of a hog's-hair brush: streaks along, ragged ends."""
    out = []
    for _ in range(n):
        s = ndi.gaussian_filter1d(rng.random(bw), .8)
        s = (s - s.min()) / (np.ptp(s) + 1e-6)
        along = ndi.gaussian_filter(rng.random((bw, bl)), (.6, 9))
        along = (along - along.min()) / (np.ptp(along) + 1e-6)
        start, end = rng.uniform(.0, .12, bw), rng.uniform(.62, 1.0, bw)
        end = ndi.gaussian_filter1d(end, .7)
        u = np.linspace(0, 1, bl)[None]
        a = smooth(start[:, None] - .02, start[:, None] + .07, u) * (1 - smooth(end[:, None] - .22, end[:, None] + .02, u))
        v = np.abs(np.linspace(-1, 1, bw))[:, None]
        a = a * (1 - smooth(.78, 1.0, v)) * (.55 + .45 * smooth(.15, .5, .6 * s[:, None] + .5 * along))
        out.append((a.astype(np.float32), (.55 * s[:, None] + .45 * along - .5).astype(np.float32)))
    return out


def lay(can, hgt, study, ang, loose, xs, ys, L, B, marks, rng, alpha=.85, jit=.03, body=.5, bend=.12, lift=.05):
    """Lay strokes at (xs, ys), colored from the study, turned by ang."""
    n = len(xs)
    Ls, Bs = L * rng.uniform(.6, 1.3, n), B * rng.uniform(.65, 1.3, n)
    th = ang[ys.astype(int), xs.astype(int)] + rng.normal(0, .15, n) * loose[ys.astype(int), xs.astype(int)]
    flip = rng.random(n) < .5
    col = study[ys.astype(int), xs.astype(int)]
    val = rng.normal(0, jit, n)[:, None]
    hue = rng.normal(0, jit * .45, (n, 3))
    col = np.clip(col * (1 + 2.0 * val) + val * .35 + hue * (.35 + col), 0, 1)
    k = rng.integers(0, len(marks), n)
    c = rng.uniform(-bend, bend, n)
    bw, bl = marks[0][0].shape
    for i in range(n):
        l, b, t = Ls[i], Bs[i], th[i] + (np.pi if flip[i] else 0)
        ct, st = np.cos(t), np.sin(t)
        ex, ey = abs(ct) * l / 2 + abs(st) * b * .7 + 2, abs(st) * l / 2 + abs(ct) * b * .7 + 2
        x0, x1 = max(0, int(xs[i] - ex)), min(W, int(xs[i] + ex) + 1)
        y0, y1 = max(0, int(ys[i] - ey)), min(H, int(ys[i] + ey) + 1)
        dx, dy = XX[0:1, x0:x1] - xs[i], YY[y0:y1, 0:1] - ys[i]
        u = (dx * ct + dy * st) / l
        v = (dy * ct - dx * st) / b + c[i] * (4 * u * u - .4) * min(2, l / b) * .5
        inside = (np.abs(u) < .5) & (np.abs(v) < .5)
        iu, iv = ((u + .5) * (bl - 1)).astype(np.int32), ((v + .5) * (bw - 1)).astype(np.int32)
        np.clip(iu, 0, bl - 1, iu); np.clip(iv, 0, bw - 1, iv)
        a0, s0 = marks[k[i]]
        a = a0[iv, iu] * inside
        s = s0[iv, iu]
        al = (a * alpha)[..., None]
        reg = can[y0:y1, x0:x1]
        reg += (col[i] * (1 + lift * 4 * s[..., None]) + lift * .3 * s[..., None] - reg) * al
        hr = hgt[y0:y1, x0:x1]
        hr += (body * (.5 + s) - hr * .55) * a


def scatter(rng, n, weight=None):
    if weight is None:
        return rng.uniform(1, W - 2, n), rng.uniform(1, H - 2, n)
    xs, ys = rng.uniform(1, W - 2, n * 4), rng.uniform(1, H - 2, n * 4)
    keep = rng.random(n * 4) < weight[ys.astype(int), xs.astype(int)]
    return xs[keep][:n], ys[keep][:n]


# ---------------------------------------------------------------- the seven figures
def figures():
    """name -> (place x, y, size, turn, closed outlines, inner lines, stars (x, y, size)); all patterns invented."""
    F = {}
    F['tower'] = (-.31, -.53, .325, -8, [[
        (-.36, 1.02, 1), (-.25, .70), (-.215, .20), (-.20, -.42, 1), (-.34, -.52, 1), (-.34, -.86, 1), (-.20, -.86, 1), (-.20, -.74, 1),
        (-.075, -.74, 1), (-.075, -.88, 1), (.075, -.88, 1), (.075, -.74, 1), (.20, -.74, 1), (.20, -.86, 1), (.34, -.86, 1), (.34, -.52, 1),
        (.20, -.42, 1), (.215, .20), (.25, .70), (.36, 1.02, 1), (-.36, 1.02, 1)]],
        [[(-.34, -.54), (0, -.50), (.34, -.54)], [(-.205, -.40), (0, -.36), (.205, -.40)], [(-.22, .28), (0, .33), (.22, .28)],
         [(-.11, 1.0, 1), (-.11, .74), (0, .60), (.11, .74), (.11, 1.0, 1)],
         [(-.035, .10, 1), (-.035, -.08), (0, -.13), (.035, -.08), (.035, .10, 1), (-.035, .10, 1)],
         [(0, -.88), (.0, -1.18)], [(0, -1.18, 1), (.17, -1.12), (.30, -1.17, 1), (.18, -1.06), (0, -1.05, 1)]],
        [(-.36, 1.02, 5), (.36, 1.02, 6), (-.20, -.42, 6), (.34, -.86, 8), (-.34, -.86, 5), (0, -1.18, 9), (.0, -.13, 4), (.215, .22, 5)])
    F['ship'] = (.42, -.40, .285, 9, [[
        (-1.02, .06, 1), (-.92, .30), (-.70, .56), (-.35, .68), (.10, .70), (.50, .64), (.80, .44), (.96, .12), (1.04, -.14, 1), (.90, .10), (.66, .30),
        (.30, .38), (-.10, .40), (-.50, .36), (-.80, .22), (-1.02, .06, 1)],
        [(-.50, -.84, 1), (-.10, -.80), (.48, -.86, 1), (.62, -.50), (.60, -.18), (.44, .12, 1), (.10, .04), (-.40, .14, 1), (-.34, -.20), (-.36, -.54), (-.50, -.84, 1)]],
        [[(.0, .40), (.01, -.2), (.0, -1.12)], [(-.60, -.86), (0, -.82), (.58, -.88)], [(0, -1.08), (-.86, .16)], [(0, -1.08), (.94, .04)],
         [(-.94, .28), (-.30, .52), (.30, .53), (.88, .28)], [(-.80, .42), (-.30, .61), (.40, .61)],
         [(-.17, -.80), (-.08, -.3), (-.16, .07)], [(.20, -.81), (.30, -.4), (.22, .06)],
         [(0, -1.12, 1), (-.16, -1.05), (-.32, -1.14, 1), (-.15, -.98), (0, -1.0, 1)]],
        [(-1.02, .06, 7), (1.04, -.14, 8), (0, -1.12, 9), (-.50, -.84, 5), (.48, -.86, 5), (.44, .12, 5), (-.35, .68, 6), (.50, .64, 5)])
    F['wolf'] = (-.578, .165, .247, 2, [[
        (1.40, -.29, 1), (1.385, -.365, 1), (1.25, -.41), (1.13, -.435), (1.06, -.52), (1.00, -.565, 1), (.94, -.74, 1), (.84, -.60, 1), (.66, -.64), (.38, -.565), (.06, -.45), (-.28, -.44), (-.56, -.42), (-.72, -.33, 1),
        (-.92, -.25), (-1.08, -.08), (-1.20, .16), (-1.33, .42, 1), (-1.12, .30), (-.96, .10), (-.80, -.05, 1), (-.77, .11), (-.84, .27), (-.985, .41), (-1.00, .60), (-1.05, .80, 1), (-.86, .82, 1), (-.88, .66), (-.84, .47), (-.60, .30), (-.44, .13), (-.28, -.01, 1),
        (-.04, .07), (.16, .13), (.30, .16, 1), (.35, .36), (.45, .56), (.58, .72), (.64, .84, 1), (.83, .81, 1), (.72, .67), (.62, .50), (.58, .31), (.66, .16, 1), (.75, .12, 1), (.72, .03, 1), (.83, -.01, 1), (.80, -.09, 1), (.93, -.12, 1), (1.07, -.165), (1.23, -.20), (1.35, -.215, 1), (1.40, -.29, 1)]],
        [[(-.42, .12), (-.34, .30), (-.47, .47), (-.44, .64), (-.44, .80, 1), (-.27, .80, 1), (-.32, .62), (-.27, .44), (-.14, .27), (-.10, .07)],
         [(.22, .15), (.13, .35), (.05, .53), (-.08, .68, 1), (.03, .78, 1), (.17, .61), (.27, .45), (.35, .33)],
         [(.86, -.61), (.80, -.76, 1), (.73, -.63)], [(1.00, -.55), (.95, -.65), (.90, -.61)], [(.87, -.50), (.73, -.36), (.83, -.24), (.76, -.10)], [(.44, -.57), (.35, -.33), (.45, -.04)],
         [(-.46, -.42), (-.62, -.18), (-.54, .06)], [(-.80, -.20), (-1.00, .02), (-1.16, .26)], [(1.10, -.245), (1.23, -.285), (1.38, -.28)]],
        [(.94, -.79, 5), (.34, -.50, 5), (.48, -.05, 7), (-.72, -.30, 6), (-1.33, .44, 6), (-.95, .83, 5), (.75, .86, 7), (-.34, -.02, 4)])
    x, y, q, turn, out, ins, st = F['wolf']
    flip = lambda o: [(-p[0],) + tuple(p[1:]) for p in o]
    F['wolf'] = (x, y, q, turn, [flip(o) for o in out], [flip(o) for o in ins], flip(st))
    F['key'] = (.675, .115, .245, 24, [[
        (-.075, -.42, 1), (-.075, .98, 1), (.075, .98, 1), (.075, .90, 1), (.40, .90, 1), (.40, .74, 1), (.27, .74, 1), (.27, .64, 1), (.42, .64, 1), (.42, .48, 1), (.075, .48, 1),
        (.075, -.42, 1), (.15, -.50), (-.0, -.53), (-.15, -.50), (-.075, -.42, 1)]],
        [], [(0, -1.22, 8), (-.36, -.70, 5), (.36, -.70, 6), (0, -.46, 5), (0, .98, 7), (.42, .48, 6), (.40, .90, 5)])
    F['anvil'] = (-.40, .60, .212, 6, [[
        (-1.08, -.44, 1), (-.80, -.52), (-.46, -.54, 1), (.86, -.54, 1), (.86, -.26, 1), (.52, -.20), (.30, -.02), (.28, .18), (.44, .36), (.66, .44, 1), (.66, .66, 1),
        (-.52, .66, 1), (-.52, .44, 1), (-.30, .36), (-.16, .18), (-.18, .0), (-.40, -.16), (-.72, -.26), (-1.08, -.44, 1)]],
        [[(-.46, -.54), (-.44, -.36), (-.46, -.18)], [(-.44, -.36), (.2, -.35), (.86, -.36)], [(-.52, .50), (.66, .50)], [(.62, -.54, 1), (.62, -.48, 1), (.72, -.48, 1), (.72, -.54, 1)]],
        [(-1.08, -.44, 8), (-.46, -.54, 5), (.86, -.54, 7), (.29, .08, 4), (.66, .66, 6), (-.52, .66, 6)])
    F['cup'] = (.485, .635, .225, 12, [[
        (-.58, -.80, 1), (-.54, -.40), (-.38, -.08), (-.12, .08), (-.07, .20), (-.16, .30), (-.07, .40), (-.09, .62), (-.24, .76), (-.46, .84, 1), (-.30, .93), (0, .96), (.30, .93), (.46, .84, 1),
        (.24, .76), (.09, .62), (.07, .40), (.16, .30), (.07, .20), (.12, .08), (.38, -.08), (.54, -.40), (.58, -.80, 1), (.30, -.70), (0, -.67), (-.30, -.70), (-.58, -.80, 1)]],
        [[(-.58, -.80), (-.30, -.90), (0, -.93), (.30, -.90), (.58, -.80)], [(-.54, -.50), (-.2, -.38), (.2, -.38), (.54, -.50)], [(-.52, -.40), (-.2, -.28), (.2, -.28), (.52, -.40)],
         [(-.15, .27), (0, .31), (.15, .27)], [(-.44, .85), (0, .78), (.44, .85)]],
        [(-.58, -.80, 7), (.58, -.80, 6), (0, -.33, 5), (0, .30, 4), (-.46, .84, 5), (.46, .84, 7)])
    return F


def place(p, f):
    x, y, s, turn = f[:4]
    a = np.deg2rad(turn)
    p = np.asarray(p, float)
    q = np.empty((len(p), 2))
    q[:, 0] = CX + R * (x + s * (p[:, 0] * np.cos(a) - p[:, 1] * np.sin(a)))
    q[:, 1] = CY + R * (y + s * (p[:, 0] * np.sin(a) + p[:, 1] * np.cos(a)))
    return q


def draw_figures(rng):
    """-> body mask, chalk lines, stars [(x, y, r)]"""
    body, stars = np.zeros((H, W), np.float32), []
    pen = Pen(rng)
    for name, f in figures().items():
        for o in f[4]:
            c = place(curve(o, .008), f)
            c = c[np.r_[True, np.hypot(*np.diff(c, axis=0).T) > .15]]
            body = np.maximum(body, fill(c))
            pen.line(c, 2.35, 1.0, wob=1.1)
            pen.line(c + rng.normal(0, 1.2, 2), .9, .55, wob=2.2, gaps=.45)       # a second, searching line
        for o in f[5]:
            pen.line(place(curve(o, .008), f), 1.35, .85, wob=.9)
        if name == 'key':                                                       # three rings for a handle
            for (kx, ky) in ((0, -.98), (-.24, -.72), (.24, -.72)):
                for rr, ww in ((.235, 1.6), (.125, 1.1)):
                    t = np.linspace(0, 2 * np.pi * 1.03, 220) + rng.uniform(0, 6)
                    ring = place(np.stack([kx + rr * np.cos(t), ky + rr * np.sin(t)], 1), f)
                    pen.line(ring, ww, .95, wob=.7)
                    if rr > .2:
                        body = np.maximum(body, fill(ring))
        for (sx, sy, sr) in f[6]:
            q = place([(sx, sy)], f)[0]
            stars.append((q[0], q[1], sr * 1.0))
    # the serpent: a long winding body about the lower middle
    mid = curve([(.135, .015), (.29, .02), (.39, .13), (.32, .26), (.15, .295), (.01, .37), (-.02, .50), (.10, .585), (.21, .67), (.17, .81), (.03, .885), (-.08, .86)], .004)
    mid = np.stack([CX + R * mid[:, 0], CY + R * mid[:, 1]], 1)
    n = len(mid)
    t = np.linspace(0, 1, n)
    tan = np.gradient(ndi.gaussian_filter1d(mid, 6, axis=0, mode='nearest'), axis=0)
    tan /= np.hypot(*tan.T)[:, None] + 1e-9
    nor = np.stack([-tan[:, 1], tan[:, 0]], 1)
    wid = 16.5 * np.interp(t, [0, .012, .03, .055, .085, .11, .35, .7, 1], [.22, .50, .80, 1.12, .72, .60, 1.0, .74, .03])
    a, b = mid + nor * wid[:, None], mid - nor * wid[:, None]
    ring = np.concatenate([a, b[::-1]])
    body = np.maximum(body, fill(ring))
    pen.line(a, 1.7, 1, wob=1.0); pen.line(b, 1.7, 1, wob=1.0)
    for i in range(int(n * .12), int(n * .95), 11):                              # bands across the belly
        w = np.linspace(-.25, .95, 30)[:, None]
        bow = (1 - (w * 2 - 1) ** 2) * 3
        pen.line(mid[i] + nor[i] * wid[i] * w + tan[i] * bow, 1.0, .75, wob=.4)
    tip = mid[0]
    for s in (-1, 1):
        pen.line(curve([tuple(tip), tuple(tip - tan[0] * 13), tuple(tip - tan[0] * 25 + nor[0] * 6 * s)], 1), .8, .8, wob=.3)
    for u, r in ((.052, 6), (.17, 5), (.30, 7), (.43, 5), (.55, 8), (.68, 5), (.80, 6), (.985, 6)):
        q = mid[int(u * (n - 1))]
        stars.append((q[0], q[1], r))
    # short hatching on the shadowed side, as an engraver would do it
    soft = ndi.gaussian_filter(body, 5)
    gx, gy = ndi.sobel(soft, 1), ndi.sobel(soft, 0)
    dark = np.clip((gx * .8 + gy * .45) * 5, 0, 1) * (body > .5) + .10 * (body > .5)
    hat = Pen(rng)
    x, y = scatter(rng, 60000, dark)
    for i in range(min(len(x), 3300)):
        a = np.arctan2(gy[int(y[i]), int(x[i])], gx[int(y[i]), int(x[i])]) + .5 + rng.normal(0, .12)
        s = np.linspace(-.5, .5, 12)[:, None] * rng.uniform(6, 13)
        hat.line(np.array([x[i], y[i]]) + s * np.array([np.cos(a), np.sin(a)]), .8, .9, wob=.3)
    for name, step in (('tower', .115),):                                        # and courses of stone
        f = figures()[name]
        for j in range(12):
            yy = .93 - j * step
            half = np.interp(yy, [-.42, .2, .7, 1.02], [.19, .205, .24, .34])
            for k in range(5):
                xx = -half + 2 * half * (k + rng.uniform(.0, .5)) / 5
                if rng.random() < .62:
                    hat.line(place(np.stack([np.linspace(xx, xx + half * .3, 26), np.full(26, yy) + .03 * (1 - (xx / half) ** 2)], 1), f), .9, .9, wob=.3)
    return body, pen.get(), hat.get() * (body > .5), stars


# ---------------------------------------------------------------- the painting
def paint(variant=0):
    rng = np.random.default_rng(71083)
    marks = brushes(rng)
    d = np.hypot(XX - CX, YY - CY)
    n1, n2, n3 = noise(rng, 260), noise(rng, 90), noise(rng, 34, 3)
    wx, wy = (noise(rng, 210) - .5) * 150, (noise(rng, 210) - .5) * 150

    # 1. the sky: midnight blue, a pale river of light across it, darker to the edge
    night = mix((.085, .115, .215), (.180, .245, .395), smooth(.25, .8, n1))
    night = mix(night, (.22, .20, .30), .35 * smooth(.55, .9, n2))
    ax = np.deg2rad(-74)
    along = (XX + wx - PX) * np.cos(ax) + (YY + wy - PY) * np.sin(ax)
    across = -(XX + wx - PX) * np.sin(ax) + (YY + wy - PY) * np.cos(ax) + 46 * np.sin(along / 150)
    river = np.exp(-(across / 80) ** 2) * (.62 + .75 * n2) * (1 - .55 * smooth(230, 470, np.abs(along + 60)))
    split = np.exp(-((across - 16) / 20) ** 2) * smooth(.35, .75, n3 * .5 + n1 * .5) * smooth(60, 170, np.abs(along))
    river = np.clip(river - .55 * split, 0, 1)
    glow = np.exp(-(np.hypot(XX - PX, YY - PY) / 100) ** 2)
    light = np.clip(river * .85 + glow * .42, 0, 1)
    sky = mix(night, (.44, .52, .61), light)
    sky = mix(sky, (.80, .82, .78), smooth(.42, .98, light + .22 * (n3 - .5)))
    sky *= (1 - .42 * smooth(.62, 1.0, d / R))[..., None]

    body, chalk, hatch, stars = draw_figures(rng)
    inner = ndi.gaussian_filter(body, 1.2)
    edge = np.clip(ndi.gaussian_filter(1 - body, 9) * 1.9, 0, 1) * inner
    lit = ndi.gaussian_filter(body, 5)
    lx, ly = ndi.sobel(lit, 1), ndi.sobel(lit, 0)
    side = np.clip(.5 + 3.2 * (lx * .6 + ly * .8), 0, 1)
    sky = mix(sky, sky * .82 + np.float32((.03, .05, .08)), inner * .7)
    sky = mix(sky, (.50, .575, .62), edge * (.14 + .72 * side))

    # 2. banked cloud in the corners: black oak and dull gold, lit from the circle
    z = np.full((H, W), -200, np.float32)
    puffs = []
    for _ in range(3000):
        x, y = rng.uniform(-80, W + 80), rng.uniform(-80, H + 80)
        a, out = np.arctan2(y - CY, x - CX), np.hypot(x - CX, y - CY) - R
        q = rng.uniform(.8, 1.25) * np.clip(44 + .30 * out, 40, 120)
        bank = 26 * np.sin(3 * a + 1.1) + 20 * np.sin(7 * a + .4)
        if out - q * .85 > 20 - bank and all((x - a_) ** 2 + (y - b_) ** 2 > (.66 * max(q, c_)) ** 2 for a_, b_, c_ in puffs):
            puffs.append((x, y, q))
    qx, qy = XX + (n2 - .5) * 34, YY + (np.roll(n2, 311, 1) - .5) * 34
    for x, y, q in puffs:
        s = np.clip(q * q - (qx - x) ** 2 - ((qy - y) * 1.10) ** 2, 0, None)
        z = np.maximum(z, np.where(s > 0, np.sqrt(s) + .45 * (np.hypot(x - CX, y - CY) - R), -200))
    cloud = ndi.gaussian_filter((z > -100).astype(np.float32), 1.6)
    zz = ndi.gaussian_filter(np.where(z > -100, z, -20), 3.0)
    gx, gy = ndi.sobel(zz, 1) / 8, ndi.sobel(zz, 0) / 8
    nn = np.sqrt(gx * gx + gy * gy + 1)
    tx, ty = (CX - XX) / (d + 1), (CY - YY) / (d + 1)
    lum = np.clip((-(gx * tx + gy * ty) * .95 + .16) / nn, 0, 1) * (.30 + .70 * np.exp(-(np.clip(d - R, 0, None) / (165 + 130 * smooth(CY + 200, CY + 640, YY))) ** 1.3))      # the row of moons lights what is below
    lum = lum * (.66 + .40 * (.5 + .5 * np.cos(np.arctan2(YY - CY, XX - CX) - 2.5)))      # most light at the lower left
    lum = np.clip(lum * (.7 + .6 * n2), 0, 1)
    cl = mix((.120, .102, .118), (.215, .175, .165), smooth(.02, .28, lum))
    cl = mix(cl, (.235, .100, .095), .6 * smooth(.40, .75, np.roll(n1, 400, 0)) * (1 - lum))
    cl = mix(cl, (.115, .130, .20), .55 * smooth(.45, .8, n1) * (1 - lum))
    cl = mix(cl, (.445, .36, .315), smooth(.22, .55, lum))
    cl = mix(cl, (.88, .79, .70), smooth(.46, .84, lum) * .9)
    study = mix(sky, cl, cloud)
    ringshade = np.exp(-((d - R - 20) / 20) ** 2) * (1 - cloud)
    study = study * (1 - .35 * ringshade[..., None])

    # 3. the strokes: round the pole in the sky, round each roll in the cloud, along each figure
    a_sky = np.arctan2(YY - PY, XX - PX) + np.pi / 2 + (n2 - .5) * 1.1
    zs = ndi.gaussian_filter(zz, 5)
    a_riv = ax + (n2 - .5) * .9
    k = .85 * smooth(.30, .75, river)
    a_sky = .5 * np.arctan2((1 - k) * np.sin(2 * a_sky) + k * np.sin(2 * a_riv), (1 - k) * np.cos(2 * a_sky) + k * np.cos(2 * a_riv))
    a_cl = np.arctan2(ndi.sobel(zs, 0), ndi.sobel(zs, 1)) + np.pi / 2
    b2 = ndi.gaussian_filter(body, 7)
    a_fig = np.arctan2(ndi.sobel(b2, 0), ndi.sobel(b2, 1)) + np.pi / 2
    ang = np.where(cloud > .5, a_cl, np.where(b2 > .12, a_fig, a_sky)).astype(np.float32)
    loose = 1.1 - .5 * cloud
    can = np.empty((H, W, 3), np.float32)
    can[:] = (.235, .165, .115)                                                  # the brown ground
    can += .05 * (n3 - .5)[..., None]
    hgt = np.zeros((H, W), np.float32)
    blur = np.stack([ndi.gaussian_filter(study[..., i], 9) for i in range(3)], -1)
    lay(can, hgt, blur, ang, loose, *scatter(rng, 2300), 130, 40, marks, rng, .85, .035, .3, lift=.03)
    blur = np.stack([ndi.gaussian_filter(study[..., i], 3) for i in range(3)], -1)
    lay(can, hgt, blur, ang, loose, *scatter(rng, 8500), 66, 18, marks, rng, .85, .032, .45, lift=.035)
    lay(can, hgt, study, ang, loose, *scatter(rng, 15000, 1 - .65 * cloud), 38, 9, marks, rng, .75, .042, .55)
    busy = np.clip(.12 + 1.2 * light + 1.0 * (b2 > .03) + .9 * cloud * smooth(.3, .6, lum) - .12 * cloud, 0, 1)
    lay(can, hgt, np.clip(study * 1.06, 0, 1), ang, loose, *scatter(rng, 15000, busy), 23, 5.2, marks, rng, .75, .055, .8, lift=.08)

    # 4. what was drawn on it: gold lines, ring, chalk, stars
    tooth = noise(rng, 5, 2)                                                    # the grain that catches a dry line
    wear = noise(rng, 120, 5)
    seen = 1 - cloud
    pen, pale, dark = Pen(rng), Pen(rng), Pen(rng)
    t = np.linspace(0, 2 * np.pi, 2900)
    def circle(x, y, r):
        return np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1)
    for r, w in ((R + 24, 2.1), (R + 19, 1.0), (R, 1.9), (R - 7, .9)):
        pen.line(circle(CX, CY, r), w, 1, wob=.5)
    pen.line(circle(PX + 4, PY + 6, R * .345), 1.35, 1, wob=.6)
    pen.line(circle(PX + 9, PY + 11, R * .675), 1.35, 1, wob=.6)
    e = circle(0, 0, 1) * np.array([R * .90, R * .56])                            # a leaning circle, seen aslant
    ea = np.deg2rad(-31)
    e = np.stack([CX - 8 + e[:, 0] * np.cos(ea) - e[:, 1] * np.sin(ea), CY + 22 + e[:, 0] * np.sin(ea) + e[:, 1] * np.cos(ea)], 1)
    pen.line(e, 1.15, .95, wob=.6)
    pen.line(e + (e - e.mean(0)) * .018, .6, .7, wob=.6)
    for k in range(12):
        a = np.deg2rad(k * 30 + 11)
        ux, uy = np.cos(a), np.sin(a)
        bx, by = PX - CX, PY - CY
        far = -(bx * ux + by * uy) + np.sqrt((bx * ux + by * uy) ** 2 + R * R - bx * bx - by * by)
        s = np.arange(26 if k % 3 else 20, far - 6, .9)
        pen.line(np.stack([PX + ux * s, PY + uy * s], 1), 1.35 if k % 3 == 0 else 1.05, 1, wob=.7)
    for k in range(180):                                                        # the scale round the rim
        a = 2 * np.pi * k / 180 + .02
        s = np.arange(R, R + (19 if k % 5 == 0 else 6.5), .8)
        pen.line(np.stack([CX + s * np.cos(a), CY + s * np.sin(a)], 1), .8 if k % 5 == 0 else .55, .9, wob=.2)
    for k in range(36):
        a0, a1 = 2 * np.pi * k / 36 + .02, 2 * np.pi * (k + 1) / 36 + .02
        s = np.linspace(a0 + .012, a1 - .012, 90)
        if k % 2 == 0:
            for rr in (R + 9.5, R + 12.5, R + 15.5):
                pale.line(np.stack([CX + rr * np.cos(s), CY + rr * np.sin(s)], 1), 2.3, 1, wob=.6, gaps=.05)
    gold_line = pen.get() * (.38 + .62 * smooth(.22, .55, wear)) * (.55 + .45 * smooth(.25, .6, tooth)) * seen
    bone = pale.get() * (.60 + .40 * smooth(.25, .6, wear)) * (.65 + .35 * smooth(.3, .6, tooth)) * seen
    can = mix(can, mix((.62, .53, .37), (.92, .84, .66), n2), bone)
    shimmer = smooth(.35, .75, noise(rng, 46, 3))
    gold = mix((.52, .385, .18), (.92, .75, .42), shimmer)
    can = mix(can, can * .55, np.roll(gold_line, (1, 1), (0, 1)) * .6)
    can = mix(can, gold, gold_line * .92)
    hgt += gold_line * .5

    dry = chalk * (.42 + .58 * smooth(.28, .60, tooth)) * (.60 + .40 * smooth(.25, .6, np.roll(wear, 300, 0)))
    haze = ndi.gaussian_filter(chalk, 3.2) * .9
    can = mix(can, (.60, .68, .72), np.clip(haze, 0, 1) * .36)
    can = mix(can, (.70, .77, .79), hatch * (.25 + .75 * smooth(.30, .62, tooth)) * .60)
    can = mix(can, (.92, .94, .88), dry)
    hgt += dry * .45

    # stars: small raised dots of leaf over red clay; many are rubbed away
    dots = []
    for _ in range(1150):
        a, rr = rng.uniform(0, 2 * np.pi), R * .985 * np.sqrt(rng.random())
        x, y = CX + rr * np.cos(a), CY + rr * np.sin(a)
        if rng.random() < .30 + .9 * light[int(y), int(x)]:
            dots.append((x, y, rng.choice([1.3, 1.7, 2.2, 3.0], p=[.45, .33, .16, .06]), 0))
    dots += [(x, y, r * .92, 1) for x, y, r in stars]
    tarn = ndi.gaussian_filter(rng.random((H, W)), 1.9).astype(np.float32)
    tarn = np.clip(.5 + (tarn - .5) / tarn.std() * .17, 0, 1)
    for x, y, r, big in dots:
        lost = rng.random() < (.17 if big else .26)
        m = int(r * 3.4 + 4)
        x0, x1, y0, y1 = max(0, int(x) - m), min(W, int(x) + m + 1), max(0, int(y) - m), min(H, int(y) + m + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        gx_, gy_ = XX[y0:y1, x0:x1] - x, YY[y0:y1, x0:x1] - y
        th = np.arctan2(gy_, gx_)
        rad = np.hypot(gx_, gy_) * (1 + .045 * np.sin(3 * th + x) + .03 * np.sin(5 * th + y))
        s = seen[y0:y1, x0:x1]
        c = can[y0:y1, x0:x1]
        disc = np.clip(r - rad + .5, 0, 1) * s
        if big or r > 2.5:
            c[:] = mix(c, (.60, .66, .66), np.exp(-(rad / (r * 1.9)) ** 2) * .34 * s)
        shade = np.clip(r - np.hypot(gx_ - r * .35, gy_ - r * .45) + .8, 0, 1) * s
        c[:] = mix(c, c * .35, shade * .75)
        if lost:
            c[:] = mix(c, mix((.33, .15, .11), (.52, .43, .33), smooth(.45, .7, tarn[y0:y1, x0:x1])), disc * .85)
            keep = disc * smooth(.50, .62, tarn[y0:y1, x0:x1])
        else:
            keep = disc * (.35 + .65 * smooth(.22, .40, tarn[y0:y1, x0:x1])) if r > 2.5 else disc
            c[:] = mix(c, (.36, .17, .12), disc * .8)
        dome = np.clip(.62 - (gx_ * .5 + gy_ * .75) / (r + .5) * .55, 0, 1)
        leaf = mix((.46, .32, .13), (.98, .86, .56), dome)
        c[:] = mix(c, leaf, keep)
        hgt[y0:y1, x0:x1] += disc * (.7 if lost else 1.4)

    # the star where the lines meet
    gx_, gy_ = XX - PX, YY - PY
    rad, th = np.hypot(gx_, gy_), np.arctan2(gy_, gx_) + .2
    def rays(k, turn, long, base):
        w = np.abs(((th + turn) * k / (2 * np.pi)) % 1 - .5) * 2                   # 1 on a ray, 0 between
        return np.clip((base + (long - base) * np.clip(w - .35, 0, 1) ** 1.6 / .65 ** 1.6 - rad) * .8 + .5, 0, 1), w
    s2, _ = rays(6, np.pi / 6, 27, 8)
    s1, w1 = rays(6, 0, 42, 9)
    st = np.maximum(s1, s2)
    can = mix(can, (.76, .77, .70), np.exp(-(rad / 40) ** 2) * .55)
    can = mix(can, can * .4, np.roll(st, (3, 2), (0, 1)) * .65)
    facet = np.clip(.60 + .34 * np.sign(np.sin(6 * th)) * np.clip(rad / 14, 0, 1) - .012 * (gx_ + gy_), .1, 1)
    leaf = mix((.50, .35, .15), (.99, .87, .57), facet)
    can = mix(can, (.40, .17, .12), st)
    can = mix(can, leaf, st * (.15 + .85 * smooth(.30, .46, tarn)))
    boss = np.clip(9.5 - rad + .5, 0, 1)
    can = mix(can, mix((.55, .39, .17), (1.0, .92, .66), np.clip(.6 - (gx_ + gy_ * 1.3) / 22, 0, 1)), boss)
    hgt += st * 1.2 + boss

    # 5. a row of moons under the circle, from sliver to full and back
    mar = noise(rng, 17, 2)
    face = np.zeros((H, W), np.float32)
    rims = np.zeros((H, W), np.float32)
    for i in range(7):
        turn = np.deg2rad((i - 3) * 13.6)
        a = np.pi / 2 - turn
        x, y, r = CX + (R + 120) * np.cos(a), CY + (R + 120) * np.sin(a), 29 - 1.5 * abs(i - 3)
        dx, dy = XX - x, YY - y
        gx_, gy_ = dx * np.cos(turn) - dy * np.sin(turn), dx * np.sin(turn) + dy * np.cos(turn)
        rad = np.hypot(dx, dy) * (1 + .012 * np.sin(3 * np.arctan2(dy, dx) + i))
        disc = np.clip(r - rad + .5, 0, 1)
        f = (i - 3) / 3.55
        half = np.sqrt(np.clip(r * r - gy_ * gy_, 0, None))
        cut = half * (1 - 2 * abs(f))                                            # where day meets night
        side_ = gx_ if f < 0 else -gx_
        litm = np.clip((side_ + cut) * .55 + .5, 0, 1) if f else np.ones((H, W), np.float32)
        litm = litm * disc
        can = mix(can, can * .45, np.clip((r + 7 - np.hypot(dx - 2, dy - 3)) / 3, 0, 1) * .6)
        can = mix(can, mix((.21, .225, .30), (.12, .125, .18), np.clip(rad / r, 0, 1)), disc * .95)
        ball = np.sqrt(np.clip(1 - (rad / r) ** 2, 0, 1))
        moon = mix((.42, .39, .36), (1.0, .97, .86), np.clip(.34 + .52 * ball ** .6 - .46 * smooth(.50, .66, np.roll(mar, i * 37, 1)) - .30 * (dx + dy) / r * .5, 0, 1))
        can = mix(can, moon, litm)
        hgt += litm * .4
        face = np.maximum(face, disc)
        rims = np.maximum(rims, np.exp(-((rad - r - 1.6) / 1.2) ** 2))
    lay(can, hgt, can.copy(), ang, loose * 2, *scatter(rng, 1500, face), 15, 4.4, marks, rng, .7, .045, .6)
    can = mix(can, gold, rims * .85 * (.35 + .65 * smooth(.25, .5, wear)))

    return age(can, hgt, rng, tooth, n1, n2, seen)


def cracks(rng):
    """Fine nets of cracks -> (dark lines, cupped edges)."""
    wxy = np.stack([(noise(rng, 130, 3) - .5) * 40, (noise(rng, 130, 3) - .5) * 40], -1)
    fine_ = np.stack([(noise(rng, 12, 2) - .5) * 3, (noise(rng, 12, 2) - .5) * 3], -1)
    p = np.stack([XX, YY], -1) + wxy + fine_
    out = []
    for step, w in ((52, .85), (21, .6)):
        gy, gx = np.mgrid[-2:H // step + 4, -2:W // step + 4]
        pts = (np.stack([gx, gy], -1).reshape(-1, 2) + rng.uniform(-.46, .46, (gx.size, 2))) * step
        dist, _ = cKDTree(pts).query(p.reshape(-1, 2), k=2)
        gap = (dist[:, 1] - dist[:, 0]).reshape(H, W).astype(np.float32)
        out.append((np.exp(-(gap / (1.25 * w)) ** 2), np.exp(-((gap - 3.4) / 2.2) ** 2)))
    return out


def age(can, hgt, rng, tooth, n1, n2, seen):
    """Relief, canvas, one bad cleaning, varnish, cracks, grime."""
    # light over the ridges of the paint, and the weave under it
    h = ndi.gaussian_filter(hgt, .7)
    relief = np.clip(-(ndi.sobel(h, 1) * .5 + ndi.sobel(h, 0) * .85), -1.6, 1.6)
    can = can * (1 + .085 * relief[..., None]) + .012 * relief[..., None]
    def threads(at, n):
        g = ndi.gaussian_filter1d(rng.random(n + 40), .85)
        return np.interp(at, np.arange(n + 40) - 20, (g - g.mean()) / g.std()).astype(np.float32)
    weave = .5 * threads(XX + (n2 - .5) * 9, W) + .5 * threads(YY + (n1 - .5) * 9, H)
    can = can * (1 + .022 * weave[..., None])

    # the bad cleaning: somebody wiped in arcs from the upper right and stopped
    warp = (n2 - .5) * 46
    cx, cy = 668.0, 432.0
    u, v = (XX - cx) * .86 - (YY - cy) * .5, (XX - cx) * .5 + (YY - cy) * .86
    patch = 1 - smooth(.80, 1.06, np.sqrt((u / 205) ** 2 + (v / 262) ** 2) + warp / 230)
    arcs = np.hypot(XX - 1010, YY - 900) + (n1 - .5) * 60
    sw = .5 + .5 * np.sin(arcs / 13.5)
    sw = .50 + .50 * smooth(.15, .75, sw * .6 + .5 * noise(rng, 30, 3))
    clean = patch * sw
    for x, y0, ln, w in ((571, 640, 300, 3.2), (612, 660, 150, 2.4), (738, 600, 235, 3.6), (779, 560, 110, 2.6)):   # and the runs it left
        xx = x + 7 * np.sin(YY / 61 + x) + 3 * np.sin(YY / 23 + 2 * x)
        end = y0 + ln
        w = w * (.7 + .8 * smooth(end - 60, end - 8, YY) + .35 * np.sin(YY / 31 + x))
        run = np.exp(-((XX - xx) / w) ** 2) * smooth(y0 - 90, y0, YY) * (1 - smooth(end - 8, end, YY)) * (.35 + .65 * n2)
        clean = np.maximum(clean, run * .75)
    clean = clean * seen
    lum = can.mean(-1, keepdims=True)
    raw = lum + (can - lum) * .86
    raw = raw * 1.26 + np.float32((.058, .072, .082))
    can = mix(can, raw, clean)
    g = rng.random((600, 160)).astype(np.float32)                                # rubbed through to the ground, along the wiping
    streak = ndi.map_coordinates(g, [np.clip(arcs / 2.6, 0, 598), np.clip((np.arctan2(YY - 900, XX - 1010) + np.pi) * 14, 0, 158)], order=1)
    scrub = clean * smooth(.52, .80, .42 * streak + .22 * tooth + .36 * noise(rng, 60, 3) + .035 * weave)
    can = mix(can, (.58, .53, .44), np.clip(scrub, 0, 1) * .60)

    # varnish: warm, brown in the corners, gathered at the edge of the wiped place
    r = np.sqrt(((XX - W / 2) / (W * .62)) ** 2 + ((YY - H * .46) / (H * .62)) ** 2)
    thick = np.clip(.34 + .62 * smooth(.45, 1.15, r) + .28 * (n1 - .5), 0, 1.1)
    tide = np.exp(-((patch - .16) / .13) ** 2) * (patch > .004)
    thick = thick * (1 - .85 * clean) + .22 * tide * seen
    glaze = np.exp(-thick[..., None] * np.float32((.16, .40, .98)))
    can = can * glaze + np.float32((.050, .034, .010)) * thick[..., None]

    # cracks
    (d1, e1), (d2, e2) = cracks(rng)
    lum = ndi.gaussian_filter(can.mean(-1), 6)
    where = .30 + .70 * smooth(.12, .45, lum)
    area = smooth(.38, .62, noise(rng, 170, 3))
    c = np.clip(d1 * .55 * where + d2 * .42 * where * area, 0, 1)
    can = can * (1 + .05 * (e1 * where)[..., None])
    can = mix(can, can * .42 + np.float32((.02, .014, .008)), c)

    flake = noise(rng, 10, 2) * smooth(.02, .2, ndi.gaussian_filter(d1, 2.5)) * (.55 + .45 * smooth(.5, .8, noise(rng, 150, 2)))
    q = np.quantile(flake, .9983)
    gone = smooth(q, q + .02, flake)
    can = mix(can, can * .5, np.clip(np.roll(gone, (-1, -1), (0, 1)) - gone, 0, 1) * .8)
    can = mix(can, mix((.27, .19, .135), (.40, .32, .24), tooth), gone * .8)

    # grime along the bottom, a few fly specks and small losses
    g = smooth(H - 150, H, YY + 60 * (n2 - .5)) * .42 + smooth(60, 0, np.minimum(XX, W - XX) + 26 * (n1 - .5)) * .16
    can = mix(can, (.105, .080, .062), g)
    for _ in range(46):
        x, y, q = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(.8, 1.9)
        y0, x0 = int(max(0, y - 4)), int(max(0, x - 4))
        s = np.clip(q - np.hypot(XX[y0:y0 + 9, x0:x0 + 9] - x, YY[y0:y0 + 9, x0:x0 + 9] - y) + .5, 0, 1)
        can[y0:y0 + 9, x0:x0 + 9] = mix(can[y0:y0 + 9, x0:x0 + 9], (.10, .075, .06), s * .7)
    # nothing goes to plain black
    can = np.clip(can, 0, 1)
    can = can + np.float32((.050, .043, .050)) * (1 - can) ** 6
    return np.clip(can, 0, 1).astype(np.float32)
