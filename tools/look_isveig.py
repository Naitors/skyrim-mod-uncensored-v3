"""What Isveig wears besides the stopped wind (annex_lady_props.py): frost on her hands, and a snow crystal at her collar. Her looks are in
data/looks/Isveig.json, the rules in expansion-build.md, "How the eight look"."""
import math
import numpy as np
from house_people import worn, skin, rng, CHEST, HANDS, BONE
from fine import unit, curve, rod, sheet, drop

TAU = 2 * math.pi
# ---------------------------------------------------------------- her hands. Along the bone: z to the fingers, y out of the back of the hand, x to the thumb's side or away from it
_X = np.array([-3., -2., -1., 0., 1., 2., 3.]); _H = np.array([[.56, 1.21, 1.47, 1.42, 1.10, .3, -.8], [.77, 1.24, 1.38, 1.29, .95, .16, -1.], [.87, 1.19, 1.25, 1.13, .83, .34, -.52], [.94, 1.19, 1.15, .99, .69, .28, -.28], [.76, .90, .86, .74, .27, -.20, -1.03], [.3, .45, .45, .3, -.1, -.6, -1.5]])  # how high the back of a hand is, for every x here and every two units of z: measured with rays on a public test hand
def back(x, z): z = min(max(z / 2, 0), 5); i = min(int(z), 4); return float(np.interp(x, _X, _H[i] * (1 - z + i) + _H[i + 1] * (z - i)))
def _hand(m, s, ribs, seed):
    """Frost that has crept up from the wrist, the way it grows on a window: a few long ferns that start where they like, bend, and pay no
    heed to where a finger begins. ribs: from and to (x, z), how far it bows, how long its leaves are at the widest."""
    g = rng(seed); at = lambda x, z, o: np.array([s * x, back(x, z) + o, z]); hi = lambda z: 1.1 + .24 * z
    def strip(p, q, w, n=4, bow=0.):  # flat on the skin. w: how wide, spread from its root to its tip
        p, q = np.array(p), np.array(q); d = unit(q - p); r = np.array([d[1], -d[0]]); T = np.linspace(0, 1, n); C = [p + (q - p) * t + r * bow * math.sin(math.pi * t) for t in T]; W = np.interp(T, np.linspace(0, 1, len(w)), w)
        G = [[at(np.clip(c[0] + r[0] * e * k, -3., hi(c[1]) + .15), min(max(c[1] + r[1] * e * k, .02), 8.9), .05 + .05 * (1 - abs(e)) * (1 - t)) for e in (1, 0, -1)] for c, t, k in zip(C, T, W)]
        sheet(m, 'frostpane', G, uv=np.stack(np.meshgrid([.012, .05, .012], np.linspace(.99, .93, n)), -1), two=False); return C, d, r
    for p, q, bow, wide in ribs:
        rib, _, _ = strip(p, q, (.03, .15, .10, .0), 8, bow); L = math.dist(p, q); k = round(L / .66); side = g.choice([-1, 1])
        for j in range(1, k + 1):
            t = min(.97, (j + g.uniform(-.25, .25)) / (k + .6)); i = min(int(t * 7), 6); c = rib[i] + (rib[i + 1] - rib[i]) * (t * 7 - i); d = unit(rib[i + 1] - rib[i]); l = wide * math.sin(math.pi * min(1, .18 + t * .84)) ** .8 * g.uniform(.5, 1.2) + .12
            for e in (1, -1):
                if (j + (e == side)) % 5 == 0: continue  # one has not grown yet
                a = math.radians(50 + g.uniform(-9, 9)) * e; v = np.array([d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a)]); strip(c, c + v * l, (.045, .055, .0), 3, .16 * l * e)
                if l > 1.:  # and leaves on the leaf
                    for f in (.35, .6): b_ = math.radians(48) * -e; u = np.array([v[0] * math.cos(b_) - v[1] * math.sin(b_), v[0] * math.sin(b_) + v[1] * math.cos(b_)]); o = c + v * l * f + np.array([v[1], -v[0]]) * .16 * l * e * math.sin(math.pi * f); strip(o, o + u * l * .42 * (1.1 - f), (.05, .0), 2)
@worn(HANDS[0])
def isv_frost_left(m): "Frost on the back of her left hand."; _hand(m, 1, (((-1.9, .1), (-.5, 8.1), -.8, 2.1), ((1.0, .9), (2.2, 6.4), .5, 1.15)), 5)
@worn(HANDS[1])
def isv_frost_right(m): "Frost on the back of her right hand. It isn't the same frost: here it came from the thumb's side."; _hand(m, -1, (((1.5, .1), (-1.7, 7.7), .9, 2.0), ((-1.6, .7), (-2.5, 4.8), -.3, .8), ((1.3, 3.4), (1.6, 7.7), .35, 1.0)), 9)

# ---------------------------------------------------------------- a snow crystal at her collar, another one every day of the week
def _crystal(m, heart, arm, pairs, tip, thick=.07):
    """Six arms, flat, clear, and exact: heart, the plate in the middle (radius); arm, how long; pairs, (how far out, how long) of the side
    branches; tip, what each arm ends in: 'needle', 'plate' or 'fork'."""
    c = np.array([-.0, skin(0, 105.6) + .62, 105.6]) - BONE[CHEST]; F = unit(np.array([0, 1., .28])); X = np.array([1., 0, 0]); Y = np.cross(F, X) * -1; Y = Y if Y[2] > 0 else -Y
    P = lambda r, a, o=0.: c + (X * math.cos(a) + Y * math.sin(a)) * r + F * o; blade = lambda a, b, w: rod(m, 'fstarch', [a, (a + b) / 2, b], [w, w * .92, w * .45], 4, flat=.55, out=F, ends='open', sc=400.)
    def plate(r0, q, r, turn=math.pi / 6):  # a six-sided plate, thicker in the middle, seen from both sides
        o = P(r0, q) if r0 else c; R = [o + (X * math.cos(q + turn - k * TAU / 6) + Y * math.sin(q + turn - k * TAU / 6)) * r for k in range(7)]; E = [o + (v - o) * .55 + F * thick * .8 for v in R]; B = [o + (v - o) * .55 - F * thick * .8 for v in R]
        sheet(m, 'fstarch', [B, R, E], two=False, sc=400.); m.tris('fstarch', [[o + F * thick * 1.1, E[k], E[k + 1]] for k in range(6)]); m.tris('fstarch', [[o - F * thick * 1.1, B[k + 1], B[k]] for k in range(6)])
    plate(0, 0, heart)
    for k in range(6):
        q = math.pi / 2 + k * TAU / 6; blade(P(heart * .7, q), P(arm, q), thick)
        for r, l in pairs: [blade(P(r, q), P(r, q) + (X * math.cos(q + s * TAU / 6) + Y * math.sin(q + s * TAU / 6)) * l, thick * .72) for s in (1, -1)]
        if tip == 'plate': plate(arm, q, .20)
        if tip == 'fork': [blade(P(arm * .93, q), P(arm * .93, q) + (X * math.cos(q + s * .55) + Y * math.sin(q + s * .55)) * .30, thick * .7) for s in (1, -1)]
WEEK = ((.30, 1.45, ((.55, .42), (.85, .34), (1.12, .20)), 'needle'), (.52, 1.30, ((.80, .36),), 'plate'), (.18, 1.50, ((.42, .62), (1.05, .28)), 'fork'), (.40, 1.42, ((.66, .24), (.90, .40)), 'plate'), (.24, 1.38, ((.60, .56),), 'fork'), (.60, 1.48, ((.95, .22), (1.22, .30)), 'needle'), (.14, 1.52, ((.36, .22), (.62, .36), (.90, .44), (1.20, .18)), 'needle'))
for _k, _w in enumerate(WEEK):
    def _f(m, w=_w): _crystal(m, *w)
    _f.__name__ = f'isv_snow{_k}'; _f.__doc__ = 'One snow crystal, large and perfect. Tomorrow it is a different one.'; worn(CHEST)(_f)
