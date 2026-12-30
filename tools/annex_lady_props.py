"""What winter left in the house, and one chair for it. Ice that is mostly dark, frost where it is thin, wood gone silver. The front faces +y;
what hangs on a wall has its back at y=0. What is worn hangs from the head bone: x to her right, y forward, z up (house_people.py).

Nothing here gives light but the third piece she wears, and that so slowly that it can't be caught at it."""
import math
import numpy as np
import meshlib as M, castle_props as CP
from meshlib import Mesh, rotx, roty, rotz
from props import prop, R as REG
from house_props import rng, heightfield
from house_people import worn, HEAD
from castle_props import box, beam, cut, peg, boss, drift_
from fine import curve, along, rod, sheet, drop, turned, unit
from wonders import bx, hit, mirror

_B = set(REG); TAU = 2 * math.pi
def step(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def wander(seed, n=7, lo=.02, hi=.12):
    "A slow unevenness over a plane, between about -1 and 1."
    g = rng(seed); K = g.normal(0, 1, (n, 2)); K /= np.linalg.norm(K, axis=1, keepdims=True); K *= g.uniform(lo, hi, (n, 1)); ph = g.uniform(0, TAU, n); return lambda x, z: sum(np.sin(x * k[0] + z * k[1] + p) for k, p in zip(K, ph)) / n * 1.7
def shaded(m, mat, C): L = m.parts[mat]; L[-1] = (*L[-1][:3], np.clip(C, 0, 1))
def near(u, v, a, b, r0, r1):
    "How far a point is from a finger's shape between a and b, and how far along it that is."
    a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((u - a[0]) * d[0] + (v - a[1]) * d[1]) / (d @ d), 0, 1); return np.hypot(u - a[0] - t * d[0], v - a[1] - t * d[1]) - (r0 + (r1 - r0) * t), t
def melt(k, *D): "Shapes grown into one another."; return -k * np.log(sum(np.exp(-np.clip(d, -60, 60) / k) for d in D))


def relief(m, mat, f, xs, zs, shade=None, err=.1, tiles=((0, None), (0, None)), warp=None, drop_=None, sc=None, uv=None, weight=2.5, second=None):
    """A surface that looks to +y and stands f(x, z) out from the wall, with no more triangles than its shape and its shade need.
    err: how far off it may be, or a function of the piece that says so. tiles: where in xs and zs a new piece of the texture begins. drop_(x, z): True where there is nothing. second(x, z): what it is made of there, if not of one thing."""
    import meshoptimizer as mo
    X, Z = np.meshgrid(xs, zs, indexing='ij'); X, Z = warp(X, Z) if warp else (X, Z); Y = f(X, Z); S = shade(X, Z) if shade else np.ones(X.shape); e = .3
    N = np.stack([-(f(X + e, Z) - f(X - e, Z)) / (2 * e), np.ones(X.shape), -(f(X, Z + e) - f(X, Z - e)) / (2 * e)], -1); N = unit(N); O = drop_(X, Z) if drop_ else np.zeros(X.shape, bool); P = np.stack([X, Y, Z], -1); cuts = [[k for k in t if k is not None] + [len(q) - 1] for t, q in zip(tiles, (xs, zs))]
    for i, (a, b) in enumerate(zip(cuts[0], cuts[0][1:])):
        for j, (c, d) in enumerate(zip(cuts[1], cuts[1][1:])):
            s = (slice(a, b + 1), slice(c, d + 1)); p, n, h, o = (q[s].reshape(-1, *q.shape[2:]) for q in (P, N, S, O)); w = d - c + 1; I, J = np.meshgrid(np.arange(b - a), np.arange(d - c), indexing='ij'); k = (I * w + J).ravel(); F = np.concatenate([np.stack([k, k + 1, k + w + 1], 1), np.stack([k, k + w + 1, k + w], 1)]); F = F[~o[F].all(1)]
            if not len(F): continue
            ix = F.astype(np.uint32).ravel(); D = np.zeros_like(ix); q = (p + np.array([0, 1., 0]) * h[:, None] * weight).astype(np.float32); D = D[:mo.simplify(D, ix, np.ascontiguousarray(q), target_index_count=0, target_error=err(i, j) if callable(err) else err, options=mo.SIMPLIFY_ERROR_ABSOLUTE | mo.SIMPLIFY_LOCK_BORDER)].reshape(-1, 3)
            if uv: U = np.stack(uv(p[:, 0], p[:, 2]), -1)
            elif sc: U = np.stack([p[:, 0], -p[:, 2]], -1) / sc
            else: U = np.stack([(p[:, 0] - p[:, 0].min()) / np.ptp(p[:, 0]) + 10 * i, 1 - (p[:, 2] - p[:, 2].min()) / np.ptp(p[:, 2]) + 10 * j], -1)
            w_ = second(p[D][:, :, 0].mean(1), p[D][:, :, 2].mean(1)) if second else np.full(len(D), mat)
            for a_ in sorted(set(w_)): E = D[w_ == a_]; m.tris(str(a_), p[E], n[E], U[E]); shaded(m, str(a_), h[E])
def solid(m, mat, f, lo, hi, step_, err, shade=None):
    "A lump of something, rounded and rough, with no more triangles than it needs."
    tol = M.TOL; M.TOL = err / 4; m.sdf(mat, f, lo, hi, step_); M.TOL = tol
    if shade: shaded(m, mat, shade(m.parts[mat][-1][0]))


# ---------------------------------------------------------------- hands
# a hand that lies flat against a wall, seen from the room, fingers up: where each finger begins, how far it leans to +x, how long it is and how thick
FINGERS = ((3.25, 3.4, 11, 7.8, 1.02, .80), (1.0, 4.0, 2, 8.9, 1.05, .82), (-1.3, 3.7, -7, 8.1, 1.0, .78), (-3.5, 2.5, -20, 6.4, .88, .66))
def hand(u, v, slim=1.):
    """-> (how far it is to the edge of a hand, less than 0 inside; how hard that part of it presses, 0 to 1). The thumb is on the side of +x:
    a right hand laid on the wall by somebody in the room, or a left hand laid on it from behind. slim: how much narrower."""
    u = u / slim; D, W = [], 1.
    for x, z, a, l, r0, r1 in FINGERS:
        a = math.radians(a); d, t = near(u, v, (x, z), (x + l * math.sin(a), z + l * math.cos(a)), r0, r1); D.append(d); at = np.exp(-(np.maximum(d, -.2) / .8) ** 4) * (v > z + .5)
        for c in (.40, .72): W = W * (1 - .62 * at * np.exp(-((t - c) * l / .34) ** 2))
    a, t1 = near(u, v, (2.4, -3.6), (5.6, -.4), 1.75, 1.22); b, t2 = near(u, v, (5.6, -.4), (7.9, 2.9), 1.2, .92); D += [a, b]; W = W * (1 - .55 * np.exp(-np.hypot(u - 5.7, v + .2) ** 2 / .5))
    D += [near(u, v, *q)[0] for q in (((-2.5, -4.3), (-3.0, 2.2), 2.35, 1.75), ((2.0, -4.4), (2.7, 2.6), 2.4, 1.75), ((-.2, -4.9), (-.1, 3.2), 2.3, 1.8))]
    W = W * (1 - .55 * np.exp(-(((u - .1) / 1.7) ** 2 + ((v + 1.2) / 2.5) ** 2))) * (1 - .35 * np.exp(-((v - 3.1) / .4) ** 2) * (np.abs(u) < 5)); return melt(.32, *D) * min(1, slim), W


# ---------------------------------------------------------------- in the ice of the fall
def _figure(x, z):
    "Somebody tall in a long dress, no nearer than that. Everything that is loose has gone to -x, as the wind left it."
    e = np.hypot((x + 1.2 + (z - 143) * .10) / 7.4, (z - 143) / 11.) * 8.4 - 8.4; D = [e] + [near(x, z, *q)[0] for q in (((-.6, 135), (0, 126), 3.6, 4.2), ((-10, 120.5), (10.5, 121), 4.6, 4.4), ((0, 121), (.5, 97), 10.5, 8.), ((.5, 99), (5, 4), 8.4, 26.), ((12.5, 119), (18, 97), 4.4, 3.8), ((18, 97), (15, 74), 3.8, 3.2), ((-12.5, 119), (-22, 99), 4.4, 3.8), ((-22, 99), (-20.2, 111.5), 3.7, 3.))]; return melt(2.6, *D)
def _wisp(x, z, a, b, c, r):
    "One line of the wind, from her head to the edge of the ice."
    t = np.clip((-3 - x) / 34, 0, 1); return np.exp(-((z - (a + b * t + c * t * t)) / (r * (1.15 - .8 * t))) ** 2) * step(x, -40, -31) * (1 - step(x, -6, 0))
_EW = wander(8, 6, .05, .2)
def _worn(x, z): "How much the outline of the slab is drawn in there, across and down."; return 1 - .045 * step(np.abs(x), 30, 45) * (1 + _EW(np.sign(x) * 40, z)), 1 - .035 * step(z, 150, 190) * (1 + _EW(x * 1.6, 0 * z))
def _slabwarp(x, z): a, b = _worn(x, z); return x * a, z * b
def _unwarp(x, z):
    u, v = x, z
    for _ in range(12): a, b = _worn(u, v); u, v = x / a, z / b
    return u, v
def _ice_y(x, z, parts=False, her=1.):
    d = _figure(x, z); i = 1 - step(d, -5., 1.); lost = 1 - .72 * step(z, 44, 6) - .30 * step(x, 8, 24) * step(z, 40, 90); i = i * np.clip(lost, .16, 1) * step(z, 0, 14) * her; n = wander(3, 9, .03, .16)(x, z)
    g = rng(17); c = -47; fl = np.full(np.shape(x), -9.)  # the ice came down in columns, side by side
    while c < 50: w = g.uniform(5.5, 10.5); c += w * .92; k = c + 1.9 * np.sin(z * g.uniform(.016, .03) + g.uniform(0, 6)); fl = np.maximum(fl, g.uniform(1.6, 3.4) - 3.6 * ((x - k) / w) ** 2 + .5 * np.sin(z * g.uniform(.06, .11) + g.uniform(0, 6))); c += w * .72
    out = 7.9 + fl + .55 * n
    # inside: planes, each turned another way. No more than that
    half = 8.4 + 17.6 * np.clip((99 - z) / 95, 0, 1); s = (x - (.5 + 4.5 * np.clip((99 - z) / 95, 0, 1))) / half; q = np.interp(s, (-1.3, -.74, -.34, .02, .40, .72, 1.3), (0, 1.0, .1, 1.25, .25, 1.0, 0)); skirt = 2.9 * np.clip((101 - z) / 60, 0, 1) * q
    trunk = 2.3 * (1 - np.abs(x - 2.5 + .1 * (z - 110)) / 14) * step(z, 94, 100) * (1 - step(z, 122, 130)); head = 2.5 * np.clip(1 - np.abs(x + 2.6 + (z - 143) * .10) / 10, 0, 1) * step(z, 130, 136)
    y = out * (1 - i) + (5.0 + skirt + trunk + head + fl * .22 + .25 * n) * i; w = sum(k * _wisp(x, z, *q) for k, q in ((1.5, (149, 4, 3, 1.5)), (1.2, (144, 7, -9, 1.2)), (1.3, (138.5, 9, -15, 1.4)), (.9, (152, 6, 9, 1.))))
    w = w * her; y = y + w * 1.5; h, p = hand(x + 20.2, z - 118, .92); h = h + 99 * (1 - her); k = 1 - step(h, -.55, .35); ring = np.exp(-((h - 1.) / .9) ** 2); y = y * (1 - np.exp(-(np.maximum(h, 0) / 3.4) ** 2)) + 10.5 * np.exp(-(np.maximum(h, 0) / 3.4) ** 2) - .7 * ring * (h > 0); y = y * (1 - k) + (11.9 + .75 * p) * k
    u, v = _unwarp(x, z); edge = np.clip(np.minimum((45 - np.abs(u)) / 8.5, (190 - v) / 12), 0, 1); y = np.clip(y, .6, 13.75) * np.sqrt(1 - (1 - edge) ** 2.4); return (y, d, i, k, ring * (h > 0), p, n, fl, w, q * (z < 96)) if parts else y
def _ice_c(x, z, her=1.):
    "Light and shadow: ice is dark where one sees into it, pale where it is thin or white with frost."
    y, d, i, k, ring, p, n, fl, w, q = _ice_y(x, z, True, her); c = .80 + .16 * np.clip(fl / 3, -1.2, 1) + .07 * n; c = c + .10 * her * np.exp(-((d - 2.2) / 2.6) ** 2) * (i < .9) * step(z, 20, 60); inside = .47 + .13 * np.clip(q, 0, 1.3) + .06 * step(x, 6, -8) + .10 * step(z, 134, 150) * step(x, 3, -4)
    c = c * (1 - i) + inside * i + .16 * np.clip(w, 0, 1.4); c = c * (1 - .42 * ring); c = c * (1 - k) + (.80 + .20 * p) * k; return np.clip(c * (.80 + .20 * step(z, 0, 30)), .3, 1)
def _slab(m, her):
    fx = np.r_[np.linspace(-45, -32, 6), np.linspace(-30.5, -9.5, 29), np.linspace(-6.5, 45, 20)]; i0 = int(np.abs(fx).argmin()); fx[i0] = 0; fz = np.r_[np.linspace(0, 106, 38), np.linspace(108.4, 132.4, 33), np.linspace(135.5, 190, 20)]; at = [int(np.abs(fz - z).argmin()) for z in (47.5, 95, 141)]
    warp = _slabwarp
    relief(m, 'ice', lambda x, z: _ice_y(x, z, her=her), fx, fz, lambda x, z: _ice_c(x, z, her), err=lambda i, j: .17 if her and (i, j) == (0, 2) else .32, tiles=((0, i0), (0, *at)), warp=warp, weight=3.)
    e = [warp(np.array(float(x)), np.array(float(z))) for x, z in [(-45, z) for z in fz[::6]] + [(x, 190) for x in fx[6::6]] + [(45, z) for z in fz[-7::-6]]]; c = (0, 0, 90); m.tris('ice', np.array([[c, (float(b[0]), 0, float(b[1])), (float(a[0]), 0, float(a[1]))] for a, b in zip(e, e[1:] + e[:1])])); shaded(m, 'ice', np.full((len(e), 3), .45))  # its back, for whoever goes behind the fall
    drift_(m, 96, 15, 5, (0, 7.6, 0), 4, half=False); m.parts['snowbank'] = [tuple(np.concatenate([q[k] for q in m.parts['snowbank']]) for k in range(4))]; m.col = []; hit(m, -44, 44, 0, 12, 0, 188)
@prop()
def iceshape(m): "A slab of the fall's ice, 90 wide and 190 high, and a trick of the light in it: broad planes, somebody's outline, and one hand laid flat against the inside at 118."; _slab(m, 1.)
@prop()
def iceblank(m): "The same slab with nobody in it. The two take turns in one place, so their edges and their backs are the same to a hair."; _slab(m, 0.)


def _patch(x, z, a, b, seed): n = wander(seed, 7, .1, .5); t = np.hypot(x / a, (z - .5) / b) + 1e-9; u, v = x / t, (z - .5) / t; return t / (1 + .12 * n(u, v))  # 1 at its edge
def _blob(a, b, seed):
    "A square net of points drawn out to that edge."
    n = wander(seed, 7, .1, .5)
    def w(X, Z): x, z = X * np.sqrt(1 - Z * Z / 2), Z * np.sqrt(1 - X * X / 2); t = np.hypot(x, z) + 1e-9; k = 1 + .12 * n(x / t * a, z / t * b); return x * k * a, z * k * b + .5
    return w
RUNS = ((1.6, -6.5, -11.4, .62), (-2.3, -6.4, -9.8, .5), (3.7, -5.2, -7.9, .4))  # where the water ran before it stood still again
def _print_y(x, z, parts=False):
    r = _patch(x, z, 13.2, 14.4, 5); h, p = hand(x, z); k = 1 - step(h, -1.15, .25); lip = np.exp(-((h - .75) / .62) ** 2); n = wander(6, 9, .2, 1.1)(x, z); base = (1.55 + .13 * n) * np.sqrt(np.clip(1 - np.clip(r, 0, 1) ** 2.6, 0, 1)); run = sum(np.exp(-(np.maximum(near(x, z, (a, b), (a + .3, c), w * .8, w)[0] + w, 0) / w) ** 2) for a, b, c, w in RUNS)
    y = base + (.34 * lip + .30 * run * (h > .3)) * step(r, 1, .8) - 1.25 * k * (.45 + .55 * p) * step(r, 1.02, .9); y = np.maximum(y, .05 + .1 * step(r, 1, .95)); return (y, h, k, p, lip, n, r, run) if parts else y
@prop()
def iceprint(m):
    "The print of a man's right hand, melted into ice: five fingers, the heel of it, and three places where the water ran and stopped again. Hung with the middle of the palm at z=0."
    def c(x, z): y, h, k, p, lip, n, r, run = _print_y(x, z, True); return np.clip((.72 + .10 * n + .28 * lip + .10 * run) * (1 - k) + (.62 - .22 * p) * k, .2, 1)
    g = np.linspace(-1, 1, 52); relief(m, 'snowbank', _print_y, g, g, c, err=.045, warp=_blob(13.2, 14.4, 5), sc=48, weight=.9, second=lambda x, z: np.where(hand(x, z)[0] < -.12, 'crystal', np.where(hand(x, z)[0] < 1.25, 'snowbank', 'ice')))
@prop('effect')
def glassprint(m):
    "The same hand on a window: clear glass where it lay, and frost round it that thins out and is gone. The middle of the palm is at z=0; it lies .4 off the glass."
    n = wander(12, 9, .2, .9); H = lambda x, z: hand(x, z)[0] + .08 * n(x, z); far = lambda x, z: _patch(x, z, 14.4, 15.6, 9)
    def c(x, z): h = H(x, z); return step(h, -.05, .30) * (1 - step(far(x, z), .50, 1.)) * (.66 + .34 * np.exp(-((h - .7) / .9) ** 2) + .12 * n(z, x))
    X, Z = np.linspace(-15.6, 15.6, 53), np.linspace(-16.4, 17.2, 57)  # sixteen pieces of the frosted corner of a pane, thickest close beside the hand
    for i in range(4):
        for j in range(4):
            def uv(x, z, i=i, j=j): u, v = .008 + .11 * np.abs(x - (-7.8, 7.8)[i // 2]) / 7.8, .008 + .11 * np.abs(z - (-8., 8.8)[j // 2]) / 8.4; return (u if (i + j // 2) % 2 else 1 - u), (v if (j + i // 2) % 2 else 1 - v)
            relief(m, 'frostpane', lambda x, z: np.full(np.shape(x), .4), X[13 * i:13 * i + 14], Z[14 * j:14 * j + 15], c, err=.05, drop_=lambda x, z: (H(x, z) < -.3) | (far(x, z) > 1), uv=uv, weight=1.4)


# ---------------------------------------------------------------- what she wears: the wind, when it stopped
EAR = np.array([-6.9, -.8, 3.]); ROOT = lambda u: np.array([-6.75 - .55 * math.sin(math.pi * min(1, max(0, u))), .3 - 3.4 * u, 6.9 - 8.4 * u])  # from over her left ear down to behind it
def path(u, L, rise, out=.50, n=15, bend=.34):
    "One blade: up from its root, out to her left and back, and flatter the farther it gets. L long."
    L = L * .97; t = np.linspace(0, 1, n); a = math.radians(rise) * (1 - .75 * t); o = out * (1 - bend * t); h = np.sqrt(np.maximum(0, 1 - o ** 2)); d = np.stack([-o, -h * np.cos(a), h * np.sin(a)], 1); return ROOT(u) + np.r_[np.zeros((1, 3)), np.cumsum((d[:-1] + d[1:]) / 2, 0)] * L / (n - 1)
def wide(p):
    "Which way a blade is broad, and which way it is thin: broad across the wind, upright."
    T = unit(np.gradient(p, axis=0)); a = np.array([-.30, .12, 1.]); a = unit(a - T * (T @ a)[:, None]); return a, unit(np.cross(T, a))
def clear_blade(m, u, L, rise, w, out=.5, rib='ice', r=.11, bend=.34, light=None, lean=.0):
    "A blade one can see through: frost along its edges, a rib in it, and hardly anything between."
    n = 24; p = path(u, L, rise, out, n, bend); a, o = wide(p); t = np.linspace(0, 1, n); W = w * (.22 + .78 * np.sin(np.minimum(t / .30, 1) * math.pi / 2) ** 1.2) * (1 - t ** 2.3) ** .75; q = np.linspace(-1, 1, 5); G = np.array([[p[i] + a[i] * W[i] * (.5 * s + .16 * t[i]) + o[i] * w * (.10 * s * s + lean * s) for s in q] for i in range(n)])
    sheet(m, 'frostpane', G, uv=np.stack(np.meshgrid([.015, .09, .17, .09, .015], np.linspace(.99, .72, n)), -1), two=False)  # frost from the corner of a pane: thick at the root and along the edges, and gone in the middle
    for j, k in ((0, 1.), (4, .6)): rod(m, rib, G[:, j], [r * k, r * k * 1.1, r * k * .8, .012], 5)
    if light is not None: sheet(m, 'ghostglow', G + o[:, None] * .03, uv=np.stack(np.meshgrid(np.linspace(.22, .78, 5), np.linspace(0, 1, n) + light), -1), two=False)
def crust(m, r, flat, seed, a=0., b=1., shade=.9, step_=.30, err=.035):
    "What holds it: rime along the root, r thick at its thickest, and rough."
    U = np.linspace(a, b, 34); Q = np.array([ROOT(u) for u in U]); g = rng(seed); W = r * (1 - np.abs(np.linspace(-1, 1, 34)) ** 3 * .6) * np.interp(U, np.linspace(a, b, 12), g.uniform(.60, 1.25, 12)); K = g.normal(0, 1, (7, 3)); K = K / np.linalg.norm(K, axis=1, keepdims=True) * g.uniform(2.2, 6., (7, 1)) / max(.55, r) ** .6; ph = g.uniform(0, TAU, 7)
    def n(q): return sum(np.sin(q @ k + p) for k, p in zip(K, ph)) / 7 * 1.8
    def f(q):
        sh = q.shape[:-1]; q = q.reshape(-1, 3); c = (q[:, None] - Q) * [1 / flat, 1, 1]; d = np.sqrt((c * c).sum(2)) - W; return (melt(r * .22, *d.T) + n(q) * r * .22 + r * .16).reshape(sh)
    lo, hi = Q.min(0) - [r * flat * 1.6, r * 1.6, r * 1.6], Q.max(0) + [r * flat * 1.6, r * 1.6, r * 1.6]; solid(m, 'snowbank', f, lo, hi, step_, err, lambda P: shade * (.80 + .20 * step(P[..., 2], -2, 8)) * (1 + .16 * n(P * 1.7))); P, N, U, C = m.parts['snowbank'][-1]; m.parts['snowbank'][-1] = (P, N, U * 4, C); y, z = P[..., 1] - lo[1], P[..., 2] - lo[2]; tri = lambda q, w: .012 + .10 * np.abs(q / w % 2 - 1); m.tris('frostpane', P + N * .06, N, np.stack([tri(y, 1.9), 1 - tri(z, 2.3)], -1)); shaded(m, 'frostpane', .45 + .5 * C)  # and hoar on it
def plume(m, u, L, rise, w, th, out, seed, bend=.34):
    "A blade of rime: thick in the middle, sharp at its edges, barbed along the upper one, and hoar frost on it."
    g = rng(seed); n = 17; k = 10; p = path(u, L, rise, out, n, bend); a, o = wide(p); T = unit(np.gradient(p, axis=0)); t = np.linspace(0, 1, n); W = w * .5 * np.clip(.45 + t / .20, .45, 1) * (1 - t ** 2.1) ** .85 * (1 + .10 * np.interp(t, np.linspace(0, 1, 9), g.uniform(-1, 1, 9))); H = np.maximum(th * .5 * (1 - .80 * t), .06); K = g.normal(0, 1, (6, 3)); K = K / np.linalg.norm(K, axis=1, keepdims=True) * g.uniform(1.6, 4.2, (6, 1)); ph = g.uniform(0, TAU, 6)
    q = np.linspace(0, TAU, k + 1); ca, sa = np.cos(q), np.sin(q); no = lambda G: sum(np.sin(G @ v + f) for v, f in zip(K, ph)) / 6 * 1.8; mid = p + a * (.16 * w * t)[:, None]
    G = mid[:, None] + a[:, None] * (W[:, None] * ca)[..., None] + o[:, None] * (H[:, None] * (1 - np.abs(ca) ** 1.6) * np.sign(np.round(sa, 6)))[..., None]; N = no(G); G = G + o[:, None] * (N * np.minimum(.16, .30 * H[:, None]) * (np.abs(ca) < .95) * np.sign(sa))[..., None] + a[:, None] * (N * .10 * ca)[..., None]; G[:, -1] = G[:, 0]; G[-1] = p[-1] + a[-1] * .16 * w; sheet(m, 'snowbank', G, wrap=True, two=False, sc=26)
    c = .66 + .22 * ca ** 4 * np.ones((n, 1)) + .16 * N; P, N_, U, C = m.parts['snowbank'][-1]; v = c.reshape(-1)[((P.reshape(-1, 3)[:, None] - G.reshape(-1, 3)[None]) ** 2).sum(2).argmin(1)].reshape(-1, 3); m.parts['snowbank'][-1] = (P, N_, U, np.clip(v, .3, 1)); B = []
    for x in np.arange(.10, .90, 1.9 / L): x = x + g.uniform(-.02, .02); at = lambda q: np.array([np.interp(x, t, q[:, e]) for e in range(3)]); e = at(mid) + at(a) * np.interp(x, t, W) * .86; d = unit(at(T) * .90 + at(a) * .44 + at(o) * g.uniform(-.25, .25)); l = g.uniform(1.0, 2.3) * (1 - .55 * x) * w / 3; b = .20 * w / 3 * (1.3 - x); r = [e - at(T) * b * 1.6, e + at(o) * b * .8, e + at(T) * b * 1.6, e - at(o) * b * .8]; B += [[r[y], r[(y + 1) % 4], e + d * l] for y in range(4)]
    B = np.array(B); ce = B.mean(1); m.tris('snowbank', B, UV=np.stack([B[..., 1], B[..., 2]], -1) / 26); shaded(m, 'snowbank', np.tile([.72, .72, 1.], (len(B), 1)))
    for s_, r0, r1, off in ((1, -.88, .92, .07), (-1, -.88, .92, .07), (0, .55, 1.42, 0)):  # hoar: on both its faces, and standing off its upper edge
        r = np.linspace(r0, r1, 5 if s_ else 3); F = np.array([[mid[y] + a[y] * W[y] * z + o[y] * s_ * (H[y] * (1 - min(1, abs(z)) ** 1.6) * 1.12 + off) for z in r] for y in range(n)]); V = np.abs(np.linspace(-1, 1, len(r))) if s_ else np.array([1, .7, .1]); sheet(m, 'frostpane', F, uv=np.stack(np.meshgrid(.012 + .13 * (1 - V) + g.uniform(0, .02), .988 - .17 * t), -1), two=False); P, N_, U, C = m.parts['frostpane'][-1]; shaded(m, 'frostpane', C * .85)
BLADES1 = ((.03, 18, 50, 2.6, 1.0, .44), (.16, 23, 42, 3.0, 1.2, .52), (.32, 25, 31, 3.3, 1.35, .55), (.48, 23.5, 20, 3.2, 1.3, .60), (.64, 24, 10, 3.0, 1.2, .53), (.80, 20.5, 0, 2.7, 1.1, .55), (.96, 14, -9, 2.1, .9, .50), (.24, 13.5, 52, 2.0, .9, .68), (.56, 13, 26, 2.1, 1.0, .76))
@worn(HEAD)
def lady_ice1(m):
    "The wind that blew the great door shut, where it stopped: a heavy white crust behind her left ear, and thick rough blades swept back from it."
    for i, (u, L, a, w, th, o) in enumerate(BLADES1): plume(m, u, L, a, w, th, o, 30 + i)
    crust(m, 1.75, .55, 3, err=.07)
    for u, L, a, w, o in ((.10, 25, 39, .30, .60), (.40, 26, 25, .34, .47), (.72, 24, 5, .28, .62)): p = path(u, L, a, o, 14); rod(m, 'crystal', p, [w, w * .9, w * .6, .02], 6, flat=.5, out=wide(p)[1])  # and clear ones in it
@worn(HEAD)
def lady_ice2(m):
    "The same wind, later: five long blades, thin and clear, and only a rime of white at the root."
    for u, L, a, w, o in ((.05, 21, 47, 2.0, .46), (.24, 25.5, 35, 2.5, .53), (.46, 26, 22, 2.7, .55), (.68, 24, 9, 2.3, .52), (.90, 19.5, -4, 1.8, .48), (.0, 21, 66, 1.9, .80), (.12, 22.5, 54, 2.1, .72)): clear_blade(m, u, L, a, w, o)
    crust(m, .62, .75, 7, .02, .94, .9, .17, .035)
VIOLET = (.80, .66, 1.)
def _third(m):
    B = ((.06, 20, 46, 1.8, .47), (.26, 25, 36, 2.2, .53), (.48, 26, 23, 2.4, .55), (.70, 23.5, 9, 2.1, .52), (.92, 18, -5, 1.6, .47), (.0, 21.5, 66, 1.8, .80), (.12, 23, 54, 2.0, .72))  # the last two reach up and out: the ones he sees from the front
    for k, (u, L, a, w, o) in enumerate(B): clear_blade(m, u, L, a, w, o, 'fpearl', .10, light=.16 * k)
    crust(m, .34, .8, 9, .04, .95, .9, .12, .028); m.extra['tint'] = VIOLET
    a = ROOT(.02) + [-.1, .1, .2]; st = curve([a, a + [-.35, .15, 2.], a + [-1.1, .3, 3.7], a + [-2.1, .4, 4.25], a + [-2.8, .45, 3.85]], 16); rod(m, 'moss', st, [.13, .11, .085, .06], 6); c = st[-1]; d = unit(np.array([-.22, .06, -1.])); x = unit(np.cross(d, (0, 1, 0))); y = np.cross(d, x)
    drop(m, 'moss', c + d * .18, .21, 8, 6, (1, 1, 1.35)); rod(m, 'moss', curve([st[-5], st[-5] + [-.55, .1, .55], st[-5] + [-1.1, .15, .5]], 7), [.07, .08, .01], 5, flat=.4, out=(0, 0, 1))  # one snowdrop, nodding
    for k in range(3):
        q = k * TAU / 3 + .3; e = x * math.cos(q) + y * math.sin(q); s = np.cross(d, e); G = [[c + d * (.25 + 1.75 * t) + e * (.10 + .62 * math.sin(t * 2.1) * (1 - .22 * t)) + s * j * .52 * math.sin(math.pi * min(1, .10 + .86 * t)) ** .8 - e * .22 * j * j * math.sin(math.pi * t) for j in (-1, -.5, 0, .5, 1)] for t in np.linspace(0, 1, 8)]; sheet(m, 'fstarch', G, sc=400)
        q += TAU / 6; e = x * math.cos(q) + y * math.sin(q); s = np.cross(d, e); sheet(m, 'fstarch', [[c + d * (.3 + .95 * t) + e * (.10 + .24 * math.sin(t * 2)) + s * j * .26 for j in (-1, 0, 1)] for t in np.linspace(0, 1, 5)], sc=400)
    for k, (L, b) in enumerate(((3.4, -.5), (2.5, .75))): p = curve([a, a + [-.25 * (k + 1), b * .5, L * .5], a + [-.8 - .5 * k, b * 1.4, L * .92], a + [-1.5 - .6 * k, b * 2, L]], 10); rod(m, 'moss', p, [.10, .17, .15, .01], 5, flat=.35, out=(-.5, .3, 1))
    white = [(P, N, U, C * .50) for P, N, U, C in m.parts.pop('fstarch')]
    for mat, tone in (('moss', .21), ('snowbank', .65), ('fpearl', .49)): white += [(P, N, U * .02, C * tone) for P, N, U, C in m.parts.pop(mat)]  # stem, rime and the thin edges in one draw call with the flower: one white, four tones
    m.parts['fstarch'] = white
@worn(HEAD)
def lady_ice3(m):
    "The same, as thin as glass, with a light in it that takes half a minute from root to tip, and one snowdrop that has no business to be out."
    _third(m); m.extra['flow'] = {'ghostglow': ('v', -1, 28.)}
@worn(HEAD)
def lady_ice3_still(m): "The same, for those who would rather nothing moved."; _third(m)


# ---------------------------------------------------------------- her chair, and what stays behind
def frond(m, mat, p, w, out, n=15, seed=1):
    "A fern of frost, flat on whatever is behind it: p, the line it grows along; w, how far its leaves reach at the widest. Every leaf bends over towards the tip."
    g = rng(seed); p = curve(p, 40); T = unit(np.gradient(p, axis=0)); P = []; at = lambda t: (np.array([np.interp(t * 39, np.arange(40), p[:, k]) for k in range(3)]), unit(np.array([np.interp(t * 39, np.arange(40), T[:, k]) for k in range(3)])))
    def face(*q): P.append(q if np.cross(q[1] - q[0], q[2] - q[0]) @ out > 0 else q[::-1])
    def blade(a, d, l, b): s = unit(np.cross(d, out)); face(a - s * b, a + s * b, a + d * l)
    for a, b in zip(p[:-1:3], p[3::3]): i = len(P) / 13; blade(a, unit(b - a), np.linalg.norm(b - a) * 1.3, .30 * (1 - i) + .10)
    for i in range(n):
        t = .03 + .95 * i / (n - 1); c, d = at(t); s = unit(np.cross(d, out)); R = w * (1 - t) ** .75 * (.35 + .65 * min(1, t * 4.5))
        for e in (1, -1):
            l = R * g.uniform(.84, 1.1); k0 = unit(s * e * .86 + d * .50); k1 = unit(s * e * .60 + d * .80); mid = c + k0 * l * .55; steps = max(2, int(l / 1.25)); blade(c, k0, l * .62, .20); blade(mid - k1 * .1, k1, l * .5, .14)
            for j in range(1, steps): f = j / steps; k = k0 if f < .55 else k1; q = c + k0 * l * min(f, .55) + k1 * l * max(f - .55, 0) * 1.1; sw = unit(np.cross(k, out)); r = l * .30 * (1 - f) ** .9 + .22; [blade(q, unit(k * .80 + sw * h * .60), r, .11) for h in (1, -1)]
    Q = np.array(P); m.tris(mat, Q, UV=np.stack([Q[..., 0], Q[..., 2]], -1) / 60)
@prop(floor=0, hav='wood')
def ladychair(m):
    "A narrow chair with a very high back: black oak that old frost has turned to silver, a worn cushion the color of midnight. Seat at 34. Something has grown up the back of it."
    w, d, z, top = 31., 32., 31.5, 128.; A, V, K = 'ebony', 'driftv', 'drift'; lean = .062; at = lambda x, h: np.array([x, 5 - (h - z) * lean * (h > z), h]); R = rotx(math.degrees(lean)); g = rng(4)
    for s in (-1, 1):
        x = s * (w / 2 - 2.5); beam(m, V, (x, 5, 0), (x, 5, z), 4.6, 4.8, .9, up=(0, 1, 0), ends=''); beam(m, V, at(x, z), at(x, top - 8), 4.4, 4.6, .9, up=(0, 1, 0), ends='b'); m.lathe('ebonyv', [(1.5, 0), (2.6, 1.2), (1.3, 2.6), (2.2, 5), (.9, 9), (.01, 14)], 8, c=at(x, top - 8.2), caps=False)
        beam(m, V, (x, d - 3.5, 0), (x, d - 3.5, z - 1), 4.4, 4.4, .9, up=(0, 1, 0), ends='a'); beam(m, 'ebony', (x, 5, 10), (x, d - 3.5, 10), 2.2, 3.4, .5, ends=''); peg(m, (x, d - 1.2, z - 5), 'y', .6, 'ebony')
    beam(m, 'ebony', (-w / 2 + 3, d * .55, 10), (w / 2 - 3, d * .55, 10), 2.2, 3.4, .5, ends='')
    for a, b in (((-w / 2 + 2, d - 3.5), (w / 2 - 2, d - 3.5)), ((-w / 2 + 2, 5), (w / 2 - 2, 5)), ((-w / 2 + 2.6, 5), (-w / 2 + 2.6, d - 4)), ((w / 2 - 2.6, 5), (w / 2 - 2.6, d - 4))): beam(m, K, (*a, z - 4.6), (*b, z - 4.6), 2.8, 6.4, .6, ends='')
    box(m, K, (0, d / 2 + .6, z - .6), (w - .6, d - 1.6, 2.4), .8, hide='z')
    # the back: three narrow panels that end in points, the one at her left the highest
    for h, t in ((z + 7, 4.4), (72, 3.2)): beam(m, K, at(-w / 2 + 4, h), at(w / 2 - 4, h), 3., t, .6, ends='')
    xs = np.linspace(-w / 2 + 4.6, w / 2 - 4.6, 4); from shapely.geometry import Polygon
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        c = (a + b) / 2; q = b - a; h0, h1 = z + 9, top - 14 + (3 - i) * 0; o = (c - 0) * R[0, 0]; pts = [(-q / 2, 0), (q / 2, 0), (q / 2, h1 - h0 - 7)] + [(q / 2 * math.cos(t), h1 - h0 - 7 + 9 * math.sin(t) ** .8) for t in np.linspace(0, math.pi, 9)[1:-1]] + [(-q / 2, h1 - h0 - 7)]; cut(m, 'ebonyv', pts, 1.4, at(c, h0) - R @ np.array([0, .6, 0]), R, dull=.62)
        if i: beam(m, V, at(a, h0), at(a, h1 - 4), 1.5, 3., .4, up=(0, 1, 0), ends='')
    X = np.linspace(w / 2 - 3.4, -w / 2 + 3.4, 21); Z = [2.2 + 13 * max(0., 1 - abs((x + 4.5) / (w / 2 + 1.1 if x > -4.5 else w / 2 - 7.6))) ** 1.35 for x in X]; crest = Polygon([(-w / 2 + 3.4, -5), (w / 2 - 3.4, -5), *zip(X, Z)]).difference(Polygon([(6.8 * math.cos(t), -5.5 + 4.6 * math.sin(t)) for t in np.linspace(0, math.pi, 10)]))
    cut(m, V, crest, 3.2, at(0, top - 12), R, dull=.9)
    t = Mesh(); CP.pad(t, 'black', (0, d / 2 + 1.6, z + .6), (w - 5.4, d - 8, 4.4), k=.42, cord=False); P, N, U, C = t.get('black'); r = np.hypot(P[..., 0] / 9, (P[..., 1] - d / 2 - 1) / 9); t.parts['black'] = [(P, N, U, C)]; m.add(t, collide=False)
    m.tube('steel', [(a_, b_, z + 1.1) for a_, b_ in ((-12.6, 6), (0, 5.6), (12.6, 6), (13, 17), (12.6, 29.4), (0, 30), (-12.6, 29.4), (-13, 17))], .45, 4, closed=True); m.parts['steel'] = [(P, N, U, C * .7) for P, N, U, C in m.parts['steel']]
    out = R @ np.array([0, 1., 0]); on = lambda x, h, o=1.15: at(x, h) + out * o; frond(m, 'snowbank', [on(9.2, z + 11.6), on(7, 58), on(2.4, 80), on(-3.6, 98), on(-9., 109)], 9.5, out, 21, 6)
    m.tube('snowbank', [at(x, top - 12) + R @ np.array([0, .2, z_]) for x, z_ in zip(X[::2], Z[::2])], .8, 4)  # rime, where the crest was wet
    old = lambda P, C: C * (.80 + .20 * step(P[..., 2], 20, 118) + .09 * np.sin(P[..., 0] * .31 + P[..., 2] * .10) * np.sin(P[..., 2] * .23 + 1))  # it grows paler towards the top, where nobody's hand has been
    for k in (V, K): m.parts[k] = [(P, N, U, np.clip(old(P, C) * .84, 0, 1)) for P, N, U, C in m.parts[k]]
    m.col = []; hit(m, -w / 2, w / 2, 0, d, 0, z + 2); hit(m, -w / 2, w / 2, -2, 6, z, top + 4)


@prop(floor=0)
def icecup(m):
    "A small pewter cup, and in it a cup of ice: what was left of something hot, standing up by itself."
    n = 18; m.lathe('steel', [(2.7, 0), (2.8, .5), (2.1, .9), (2.4, 1.6), (3.25, 3.2), (3.35, 5.8), (3.55, 6.6), (3.42, 6.75), (3.2, 6.4), (3.1, 5.2)], n, caps=False); m.lathe('steel', [(2.7, 0), (.01, .01)][::-1], n, caps=False); m.tube('steel', [(3.2, 0, 5.4), (4.7, 0, 5.7), (5.3, 0, 4.2), (4.6, 0, 2.6), (3.05, 0, 2.5)], [.36, .42, .42, .38, .3], 6); [m.lathe('steel', [(r, z - .16), (r + .12, z), (r, z + .16)], n, caps=False) for r, z in ((3.32, 4.9), (3.0, 2.6))]
    m.parts['steel'] = [(P, N, U, C * (.62 + .10 * np.sin(P[..., 0] * 1.3 + P[..., 2] * 1.9) * np.sin(P[..., 1] * 1.7 + 1) + .08 * step(P[..., 2], 5.8, 6.6))) for P, N, U, C in m.parts['steel']]
    A = np.linspace(0, TAU, n * 2 + 1); lip = lambda a: 9.6 + .35 * np.sin(2 * a + .6) + .22 * np.sin(3 * a) + .10 * np.sin(7 * a + 1); prof = ((3.02, 5.6, 0), (2.98, 7.2, .1), (2.86, 8.8, .8), (2.74, 9.6, 1), (2.50, 9.72, 1), (2.32, 9.3, .9), (2.2, 8.4, .5), (1.95, 7.3, .1), (1.2, 6.7, 0), (.02, 6.55, 0))
    sheet(m, 'crystal', [[(r * math.cos(a), r * math.sin(a), z + (float(lip(a)) - 9.6) * k) for a in A] for r, z, k in prof], wrap=True, two=False); P, N, U, C = m.parts['crystal'][-1]; m.parts['crystal'][-1] = (P, N, U, np.clip(.62 + .38 * step(P[..., 2], 7.6, 9.6) * np.ones(P.shape[:2]), 0, 1))
    m.hull([(4.4 * math.cos(a), 4.4 * math.sin(a), z) for a in np.arange(8) * TAU / 8 for z in (0, 10)])


def _latch(m, up):
    pl = [(-2.7, -13), (0, -15), (2.7, -13), (3., -6), (3.2, 1), (3.2, 7.4), (1.3, 8.8), (0, 12), (-1.3, 8.8), (-3.2, 7.4), (-3.2, 1), (-3., -6)]; cut(m, 'iron', pl, 1., (0, .5, 0), dull=.78, back=False); nail = lambda x, z: m.lathe('iron', [(.62, 0), (.5, .35), (.01, .5)], 6, c=(x, 1., z), R=rotx(-90), caps=False); [nail(*q) for q in ((0, -13.2), (0, 9.9), (-2.1, -7.4), (2.1, -7.4))]
    m.tube('steel', [(0, .8, -11.4), (0, 4., -11), (0, 5.4, -8), (0, 5.3, -4.6), (0, 3.8, -2.4), (0, .8, -1.9)], [.62, .7, .95, .92, .7, .62], 8)  # to hold it by
    a = 38 if up else 0; t = Mesh(); beam(t, 'steel', (1., 0, 0), (-5., 0, 0), 1.1, 1.9, .3); t.lathe('steel', [(1.35, -.62), (1.35, .62), (.7, 1.), (.01, 1.1)], 10, R=rotx(-90)); m.add(t, (1.7, 1.8, 4.6), R=roty(a), collide=False)  # the bar: it turns on its right end
    m.tube('steel', [(-2.4, .8, 3.), (-2.4, 3.4, 3.), (-2.4, 3.9, 3.8), (-2.4, 3.9, 5.2), (-2.4, 4.4, 6.4)], [.55, .6, .55, .5, .25], 6)  # what it falls into
    s = Mesh(); s.tube('steel', [(0, 0, 0), (0, 2.6, .1), (0, 4.8, -.35), (0, 6.6, .4)], [.55, .7, 1.05, 1.15], 8); P, N, U, C = s.get('steel'); s.parts['steel'] = [(P * [1.35, 1, .5], unit(N / [1.35, 1, .5]), U, C)]; m.add(s, (0, .8, .9), R=rotx(-24 if up else 10), collide=False)  # where the thumb goes
    if up: m.tube('steel', [(-1.9, .8, 6.5), (-1.9, 2.9, 6.6), (-1.9, 3.1, 7.3)], [.4, .36, .25], 5)  # a small hook that keeps it so
    m.parts['steel'] = [(P, N, U, np.clip(C * (.45 + .40 * step(P[..., 1], 1.2, 4.4)), 0, 1)) for P, N, U, C in m.parts['steel']]; m.col = []; hit(m, -3.2, 3.2, 0, 7, -15, 12)  # rubbed bright where a hand has been
@prop('static', 'metal')
def balclatch(m): "The latch of the balcony door, down in its catch. 6.4 wide: it sits on a post."; _latch(m, False)
@prop('static', 'metal')
def balclatch_up(m): "The latch of the balcony door, lifted, and left so."; _latch(m, True)
def _leaf(m, s, shut):
    "One leaf of the way out over the sea (castle_props.seadoors), hung on the post at s * 67. Shut, its panel looks into the hall, and there is one on the side of the sea as well."
    t = Mesh(); w = 66; [beam(t, 'oak', (x, 0, 11), (x, 0, 226), 6, 8, 1, up=(0, 1, 0)) for x in (4, w - 4)]; [beam(t, 'oak', (0, 0, z), (w, 0, z), 6, h, 1) for z, h in ((17, 12), (76, 8), (221, 10))]; box(t, 'oak', (w / 2, 0, 46), (w - 14, 3, 54), 0); k = Mesh(); k.quad('fold', [(25, 0, 0), (-25, 0, 0), (-25, 0, 48), (25, 0, 48)], uv=((.5, 1), (0, 1), (0, 0), (.5, 0))); t.add(k, (w / 2, 1.8, 24), collide=False); t.quad('quarry', [(w - 8, 0, 80), (8, 0, 80), (8, 0, 216), (w - 8, 0, 216)], uv=((0, 1.06), (.4, 1.06), (.4, 0), (0, 0))); boss(t, 'gold', (w - 5, 3, 104), 3.4)
    if shut:
        t.add(k, (w / 2, -1.8, 24), R=rotz(180), collide=False)
        if s > 0: mirror(t)
    m.add(t, (s * 67, -24, 0), R=rotz(0) if shut else rotz(180 - 74) if s > 0 else rotz(74), collide=False)
@prop(floor=0, hav='wood')
def sealeaf_open(m): "The two leaves of the way out over the sea, standing open into the hall. Nothing to walk into."; [_leaf(m, s, False) for s in (-1, 1)]
@prop(floor=0, hav='wood')
def sealeaf_shut(m): "And shut: a strip covers where they meet, and one the crack at each post."; [_leaf(m, s, True) for s in (-1, 1)]; [beam(m, 'oak', (x, y, 11), (x, y, 226), w, d, .5, up=(0, 1, 0)) for x, y, w, d in ((0, -24, 4.6, 5.4), (-66.6, -24.6, 2.2, 3), (66.6, -24.6, 2.2, 3))]; hit(m, -67.5, 67.5, -27, -21, 0, 230)


def ink(m, mat, P, w, up, z=0.):
    "A line drawn with a pen that is now broad and now fine. P: points in a plane whose normal is up."
    P = np.asarray(P, float); T = unit(np.gradient(P, axis=0)); s = np.cross(up, T); k = w * (.55 + .45 * np.abs(T @ unit(np.array([.7, .7, 0]) if abs(up[2]) > .5 else np.array([.7, 0, .7])))); a, b = P - s * k[:, None] / 2, P + s * k[:, None] / 2; Q = [q for i in range(len(P) - 1) for q in ([a[i], a[i + 1], b[i + 1]], [a[i], b[i + 1], b[i]])]; m.tris(mat, np.array(Q))
def script(x0, x1, y, h, seed, at):
    "Words in a good hand that nobody can read: strokes, loops, gaps. at(x, y): where that is."
    g = rng(seed); x = x0; out = []
    while x < x1 - h * .8:
        l = min(g.uniform(2.2, 5.6) * h, x1 - x); n = max(6, int(l / h * 6)); t = np.linspace(0, 1, n); f = l / h * 5.2; tall = g.uniform(0, 1, n) > .86; v = .32 * h * np.sin(t * f) + .30 * h * tall * np.sign(g.uniform(-1, 1, n)); u = x + l * t + .16 * h * np.cos(t * f); out.append([at(a, y + b) for a, b in zip(u, v)]); x += l + h * g.uniform(.55, .9)
    return out
@prop('static', 'cloth', floor=0)
def ladycard(m):
    "An invitation on thick paper, folded once and never sent: a snowflake, some lines in a very good hand, and one line with nothing on it. Read from the side of +y."
    W, D = 14., 10.; lift = lambda x: .55 + 1.25 * ((x + W / 2) / W) ** 1.5; X = np.linspace(-W / 2, W / 2, 9); up = lambda x, o=0.: lift(x) + o  # the fold is at -x; the upper half has begun to open
    for f, t in ((lambda x: .1 + 0 * x, .34), (lift, .34)): G = np.array([[(x, y, f(x) + .05 * math.sin(y * .5 + x * .3)) for x in X] for y in (D / 2, 0, -D / 2)]); sheet(m, 'parch', G, thick=t, sc=70)
    m.tube('parch', [(-W / 2 + .05, -D / 2, .34), (-W / 2 + .05, D / 2, .34)], .36, 6); m.parts['parch'] = [(P, N, U, np.clip(C * (1.02 - .22 * np.exp(-((W / 2 - np.abs(P[..., 0])) / .8) ** 2) - .18 * np.exp(-((D / 2 - np.abs(P[..., 1])) / .7) ** 2)), 0, 1)) for P, N, U, C in m.parts['parch']]
    at = lambda x, y: (-x, -y, float(lift(-x)) + .24 + .05 * math.sin(-y * .5 - x * .3)); u = np.array([0, 0, 1.])  # x to the reader's right, y up the page, for somebody at +y
    for k in range(6): a = k * math.pi / 3; ink(m, 'jet', [at(.75 * q * math.cos(a), 3.5 + .75 * q * math.sin(a)) for q in np.linspace(.12, 1, 4)], .11, u); [ink(m, 'jet', [at(.48 * math.cos(a) + r * math.cos(a + e), 3.5 + .48 * math.sin(a) + r * math.sin(a + e)) for r in (0, .3)], .08, u) for e in (.9, -.9)]
    for i, (a, b, y, h) in enumerate(((-3.6, 3.6, 1.95, .56), (-5.2, 5.2, -1.05, .5), (-5.2, 4.4, -2.15, .5), (-4.6, 2.6, -3.25, .5))): [ink(m, 'jet', P, .13, u) for P in script(a, b, y, h, 20 + i, at)]
    ink(m, 'jet', [at(x, .28) for x in np.linspace(-4.4, 4.4, 9)], .07, u)  # the line for his name
    m.col = []; hit(m, -7, 7, -5, 5, 0, 2)


OWN = {k for k in REG if k not in _B and not k.startswith('worn_')}
