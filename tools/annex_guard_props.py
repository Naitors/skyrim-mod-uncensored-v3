"""What belongs to somebody who stands where she was put. Stone like the rest of the castle, plain steel, things kept in order with a ruler.
The front faces +y; what hangs on a wall has its back at y=0. What is worn hangs from the head bone: x to her right, y forward, z up.

The statue is three pieces of carving in one: armor and coat in broad planes, the hands and the head finer, for they are nearer to one's own."""
import math
import numpy as np
import meshlib as M
from meshlib import Mesh, rotx, roty, rotz
from props import prop, R as REG
from house_props import rng
from house_people import worn, HEAD
from castle_props import box, beam, cut, peg, boss
from annex_lady_props import step, wander, shaded, near, melt, relief, solid, ink, script
from fine import curve, rod, sheet, unit
from wonders import bx, hit

_B = set(REG); TAU = 2 * math.pi
def ell(p, c, r): r = np.array(r, float); q = (p - np.array(c, float)) / r; l = np.linalg.norm(q, axis=-1); return (l - 1) * l / np.maximum(np.linalg.norm(q / r, axis=-1), 1e-6)
def limb(p, a, b, r0, r1): a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - r0 - (r1 - r0) * t
def planes(x, y, hw, hd, n, turn=0.): "Something cut with n flat sides, hw to the side and hd to the front."; r = np.max([x / hw * math.cos(a) + y / hd * math.sin(a) for a in turn + np.arange(n) * TAU / n], axis=0); return (r - 1) * np.minimum(hw, hd)
def grain(p, k=1.): "The weather on it."; x, y, z = (p[..., i] * k for i in range(3)); return np.sin(x * .41 + z * .17 + 1) * np.sin(y * .37 - z * .23) + .6 * np.sin(z * .53 + x * .19) * np.sin(x * .61 - y * .47 + 2)


# ---------------------------------------------------------------- the crown, small and large
MERLONS = [math.radians(90 + 51.4286 * k) for k in range(7)]; GONE = 6  # one straight in front, and so round to her left. The one that is missing: before her right temple
def _mural(p, rx, ry, z0, hb, hm, th, only=None, skip=(), chip=.12, joint=.0, seed=0):
    "The top of a small tower: a band hb high with seven merlons hm high on it, th thick. only: this merlon and nothing else. skip: broken off, with a stump."
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; a = np.arctan2(y / ry, x / rx); R = np.sqrt((rx * np.cos(a)) ** 2 + (ry * np.sin(a)) ** 2); d = np.hypot(x, y) - np.hypot(rx * np.cos(a), ry * np.sin(a)); wall = np.abs(d) - th / 2; s = rx / 9; D = []
    arc = lambda c: ((a - c + math.pi) % TAU - math.pi) * R; w = TAU / 7 * (rx + ry) / 2 * .50; jag = lambda c: .28 * s * np.sin(arc(c) * 2.6 / s + 1) + .20 * s * np.sin(arc(c) * 6.1 / s + d * 3) + .22 * s * np.sin(d * 2.2 / s)
    for k, c in enumerate(MERLONS):
        u = np.abs(arc(c)) - w / 2 - .05 * s * (z - z0 - hb) / hm; top = z0 + hb + hm; cut_ = z0 + hb + .30 * hm + jag(c)
        if only is not None and k != only: continue
        e = np.maximum(u, wall + .04 * s); D.append(np.maximum(e, np.maximum(z - top, (cut_ if only is not None else z0 + hb * .6) - z)) if k not in skip else np.maximum(e, np.maximum(z - cut_, z0 + hb * .6 - z)))
    if only is None: D.append(np.maximum(np.maximum(wall, z - z0 - hb), z0 - z)); q = np.maximum(np.abs(d - th / 2) - .22 * s, np.abs(z - z0 - .9 * s * .55) - 0)
    v = np.min(D, axis=0) + chip * s * (.5 + .5 * np.sin(x * 1.9 / s + seed) * np.sin(y * 1.7 / s + z * 2.3 / s) + .5 * np.sin(z * 3.1 / s + x * 2.7 / s + 2))
    if joint and only is None:  # it is laid in two courses, like a wall
        zj = z0 + hb * .52; f = np.abs(z - zj); up = z > zj; aw = np.min([np.abs(arc(c + (math.pi / 7 if not o else 0))) + 99 * (up != bool(o)) for c in MERLONS for o in (0, 1)], axis=0); f = np.minimum(f, np.where(z < z0 + hb, aw, 99)); v = v + joint * np.exp(-(f / (.17 * s)) ** 2)
    return v


# ---------------------------------------------------------------- the statue
FEET = [((s * 12., -8.5), (s * 14.6, 8.5), 5.3, 4.7) for s in (-1, 1)]; BUTT = (0, 23)  # heel, toe, and how wide; and where the halberd stands
def _coat(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; Y = y + 4; t = np.clip((108 - z) / 98, 0, 1); a = np.arctan2(Y, x); r = TAU / 24
    skirt = planes(x, Y, 19.5 + 8. * t, 12.6 + 5.6 * t, 12, r) - 3.4 * (.12 + t) * (1 - 1.5 * np.abs(((a * 11 / TAU + .3) % 1.) * 2 - 1)) * step(np.abs(x), 9, 12); skirt = np.maximum(np.maximum(skirt, z - 107), 11.5 + .7 * np.sin(a * 5) - z)
    tab = np.maximum(planes(x, Y, 22 + 8. * t, 14.6 + 6.2 * t, 12, r), np.abs(x) - 9.5 - 1.5 * t); tab = np.maximum(np.maximum(tab, z - 106), 20 - z)  # a plain panel before and behind
    belt = np.maximum(planes(x, Y, 21.2, 14.4, 12, r), np.abs(z - 106) - 2.9); buckle = np.max([np.abs(x) - 4.2, np.abs(z - 106) - 4.2, np.abs(Y - 13.6) - 2.2], axis=0)
    up = np.clip((z - 106) / 34, 0, 1); chest = planes(x, Y, 19.6 + 3.8 * up, 12.6 + 1.6 * up, 8, TAU / 16); chest = np.maximum(np.maximum(chest, 104 - z), (z - 151.5 + .30 * np.abs(x)) * .95); d = [skirt, tab, belt, buckle, chest]
    for s in (-1, 1):
        c = (s * 27.5, -4, 140.5); q = ell(p, c, (10.8, 12.6, 11.4)) - 1.2 * ((z * .24) % 1.); d.append(np.maximum(q, 131 - z)); d.append(limb(p, (s * 29.5, -4, 138), (s * 33.5, .5, 115), 7., 6.2)); d.append(ell(p, (s * 34.2, .5, 113.5), (6.6, 7.2, 6.4))); d.append(limb(p, (s * 33.5, 1.5, 113.5), (s * 15, 16.5, 116.5), 6., 5.))
        d.append(np.maximum(limb(p, (s * 12.4, -5, 2), (s * 12, -5, 30), 6.0, 6.6), 1.0 - z)); f = near(x, y, *FEET[s > 0])[0]; h = np.interp(y, (-14, -6, 2, 13), (8.4, 8.4, 6.4, 3.4)); d.append(np.maximum(np.maximum(f, z - h + .06 * np.clip(f + 6, 0, 9) ** 2 * .5), -z))
    return np.min(d, axis=0) + .16 * grain(p)
def _gorget(p): x, y, z = p[..., 0], p[..., 1] + 4, p[..., 2]; r = 11.6 - .22 * (z - 146); return np.maximum(np.maximum(planes(x, y, r, r * 1.02, 10), z - 154), 144 - z)
def _hands(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = []
    for s, h in ((-1, 113.6), (1, 118.4)):  # her right one lies on her left one
        d.append(limb(p, (s * 21, 11.8, 115.6), (s * 11.5, 19.6, h + .9), 5.9, 4.3)); d.append(ell(p, (s * 3.4, 21.8, h), (7.6, 5.4, 2.7)))
        for i, l in enumerate((5.4, 6.2, 6., 4.8)): c = -s * (1.9 + 0) + s * (5.6 - i * 2.75); d.append(limb(p, (c, 23.2, h + .5), (c - s * .4, 23.2 + l * .72, h - .9), 1.45, 1.3)); d.append(limb(p, (c - s * .4, 23.2 + l * .72, h - .9), (c - s * .5, 23.6 + l * .66, h - 3.6), 1.3, 1.15))
        d.append(limb(p, (s * 4.4, 18.6, h + .4), (-s * 1.6, 17.8, h - .4), 1.6, 1.3))
    return melt(.35, *d) + .05 * grain(p, 2.)
HAIR = (0, -3.6, 171.6), (9.7, 11.2, 10.8)
def _head(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; X = np.abs(x); q = np.stack([X, y, z], -1)
    d = melt(1.1, ell(p, (0, -3, 169.5), (8.7, 10.3, 11.4)), ell(p, (0, 1.4, 161.6), (6.5, 6.7, 7.2)), limb(p, (0, -5, 146), (0, -3.6, 160), 6.9, 6.3)); d = np.maximum(d, (y - 7.6) * .94 + .11 * X)  # the front of a face, cut nearly flat
    d = melt(.7, d, limb(q, (0, 6.3, 171.6), (5.4, 5.0, 171.0), 1.75, 1.4), limb(p, (0, 7.2, 170.6), (0, 9.1, 165.2), .9, 1.25), ell(q, (4.3, 4.9, 164.6), (2.6, 2.4, 2.8)), ell(p, (0, 6.6, 156.9), (2.9, 2.1, 2.1)))
    d = np.maximum(d, -(ell(q, (3.5, 8.0, 168.5), (2.5, 1.9, 1.55))) * .8); d = melt(.35, d, ell(q, (3.45, 5.55, 168.3), (2.15, 1.65, 1.35)), ell(p, (0, 6.75, 161.4), (2.7, 1.5, 1.25))); d = np.maximum(d, .55 - np.hypot((y - 8.6) * .8, (z - 161.45 - .035 * x * x) * 1.5) - 9. * (X > 2.5))  # lids that are shut, or never were open; a mouth that says nothing
    hair = ell(p, *HAIR); hair = np.maximum(hair, np.where(z < 176.4, y - 1.6 + .5 * (176.4 - z) * .55, -9)); hair = np.maximum(hair, 156.5 - z + .25 * np.abs(y + 6)); hair = hair + .14 * np.sin(np.arctan2(x, y + 4) * 24) * (z < 176); return np.maximum(np.min([d, hair], axis=0) + .05 * grain(p, 1.7), 147 - z)
def _braid(m, c, rx, ry, r, z, tilt=0., n=54):
    "A braid laid round a head: one rope of stone, cut crosswise on both sides so that three run over and under. Only its outer side is there."
    A = np.linspace(0, TAU, n + 1); phi = np.radians([-100, -58, -20, 20, 58, 100]); w = A * 14; P, C = [], []
    for a, k in zip(A, w): o = np.array([math.cos(a) / rx, math.sin(a) / ry, 0]); o /= np.linalg.norm(o); b = np.array([rx * math.cos(a), ry * math.sin(a), 0]) + c + [0, 0, z + tilt * math.sin(a)]; cut_ = [abs(math.sin(k + 1.35 * abs(f) * (1 if f > 0 else 1) + (math.pi / 2 if f > 0 else 0))) for f in phi]; P.append([b + (o * math.cos(f) + np.array([0, 0, math.sin(f)])) * r * (.80 + .30 * q) for f, q in zip(phi, cut_)]); C.append([.70 + .30 * q for q in cut_])
    P[-1], C[-1] = P[0], C[0]; P = np.array(P); sheet(m, 'dressed', P.transpose(1, 0, 2), two=False); T, N, U, _ = m.parts['dressed'][-1]; m.parts['dressed'][-1] = (T, N, U, np.array(C).ravel()[((T.reshape(-1, 3)[:, None] - P.reshape(-1, 3)[None]) ** 2).sum(2).argmin(1)].reshape(-1, 3)); return P
def _sentinel(m, whole):
    solid(m, 'dressed', lambda p: np.minimum(_coat(p), _gorget(p)), (-46, -26, -1.3), (46, 26, 156), 2.2, .55); P, N, U, C = m.parts['dressed'][-1]; m.parts['dressed'][-1] = (np.maximum(P, [-99, -99, 0]), N, U, C)
    solid(m, 'dressed', _hands, (-29, 5, 106), (29, 33, 124), 1.0, .27); solid(m, 'dressed', _head, (-12, -17, 146), (12, 13, 184), .8, .125, lambda P: .90 + .10 * step(P[..., 1], 2, 7))
    _braid(m, np.array([0, -3.4, 0]), 9.4, 10.9, 1.9, 177.3, -.9)
    o = np.array([0, -3.4, 0]); cr = lambda p, **k: _mural(p - o, 9.2, 10.7, 179.4, 4.9, 5.6, 2.1, seed=2, chip=.13, **k); solid(m, 'dressed', lambda p: cr(p, skip=() if whole else (GONE,)), (-13, -17, 178), (13, 11, 191), .62, .23); cap = np.array([[(0, -3.4, 183.2), (8.6 * math.cos(a), -3.4 + 10.1 * math.sin(a), 181.4), (8.6 * math.cos(b), -3.4 + 10.1 * math.sin(b), 181.4)] for a, b in zip(np.linspace(0, TAU, 15), np.linspace(0, TAU, 15)[1:])]); m.tris('dressed', cap)
    if whole: rod(m, 'gold', _seam(9.2, 10.7, 179.4, 4.9, 5.6, 2.1) + o, .16, 4, closed=True, sc=60)
    x, y = BUTT; m.lathe('dressed', [(1.0, 0), (2.3, 2.6), (2.3, 6), (2.0, 7), (2.0, 80), (3.1, 81.5), (3.1, 84), (2.5, 85), (2.5, 104), (3.9, 106), (3.9, 110.6), (3.2, 111.8), (0, 111.8)], 8, c=(x, y, 0), caps=False); cut(m, 'dressed', AXE, 2.6, (x, y, 94), dull=.95)
    edge = wander(31, 9, .12, .5); reg = lambda p: ell(p, (-27, -5, 150), (13.5, 14, 13)) + 2.6 * edge(p[..., 0] + p[..., 2] * .6, p[..., 1]); solid(m, 'moss', lambda p: np.maximum(np.minimum(_coat(p), 9) - .95 - .5 * edge(p[..., 1] * 1.7, p[..., 0] * 1.7), np.maximum(reg(p), _coat(p) * -1 - 1.2)), (-46, -24, 128), (-8, 12, 160), 1.7, .42, lambda P: .74 + .26 * step(P[..., 2], 138, 153))
    m.col = []; hit(m, -28, 28, -20, 13, 0, 108); hit(m, -40, 40, -17, 12, 106, 152); hit(m, -11, 11, -15, 9, 152, 190); hit(m, -16, 16, 14, 30, 78, 122); hit(m, -3, 3, 20, 26, 0, 78)
AXE = [(1.8, -9.5), (6.5, -7.6), (9.2, -13.6), (13.4, -11.4), (15.8, -5.2), (16.4, 1.), (15.4, 7.4), (12.6, 13.), (9.0, 11.2), (6.6, 6.2), (1.8, 7.8), (-1.8, 7.8), (-4.6, 5.4), (-9.6, 3.6), (-14.6, -2.4), (-9., -1.4), (-4.6, -3.4), (-1.8, -9.5)]
def _seam(rx, ry, z0, hb, hm, th, grow=.03):
    "Where the merlon was set back: once round the break."
    c = MERLONS[GONE]; s = rx / 9; w = TAU / 7 * (rx + ry) / 2 * .50; P = []; R = math.hypot(rx * math.cos(c), ry * math.sin(c)); h = w / 2 / R * .97; L = [(a, 1) for a in np.linspace(c - h, c + h, 9)] + [(a, -1) for a in np.linspace(c + h, c - h, 9)]
    for a, e in L: d = e * (th / 2 + grow * s); u = (a - c) * R; j = .28 * s * math.sin(u * 2.6 / s + 1) + .20 * s * math.sin(u * 6.1 / s + d * 3) + .22 * s * math.sin(d * 2.2 / s); r = 1 + d / math.hypot(rx * math.cos(a), ry * math.sin(a)); P.append((rx * math.cos(a) * r, ry * math.sin(a) * r, z0 + hb + .30 * hm + j))
    return np.array(P)
@prop(floor=0)
def sentinel(m): "A sentinel in stone, 190 high, armed, at her ease: both hands on the head of the halberd she has planted before her. The crown is the top of a tower, and one merlon of it is gone. She stands on z=0; on her plinth that is 20.7 above the floor."; _sentinel(m, False)
@prop(floor=0)
def sentinel_whole(m): "The same with the merlon back in its place, and a thin line of gold where it broke."; _sentinel(m, True)
@prop(floor=0)
def sentbase(m):
    "Her plinth: 74 by 64, 22 high, worn round at the edges, with two hollows a foot long, and a small one before them. Whatever stood here stood for a long time. The hollows are 1.2 deep: she stands at z=20.7."
    n = wander(4, 9, .05, .22)
    def f(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; X, Y = np.abs(x), np.abs(y); b = lambda a, c, z0, z1, r: np.linalg.norm(np.maximum(np.stack([X - a + r, Y - c + r, np.abs(z - (z0 + z1) / 2) - (z1 - z0) / 2 + r], -1), 0), axis=-1) - r
        d = np.minimum(np.minimum(b(37, 32, -4, 5.6, 1.6), b(33.4, 28.4, 0, 19, .8)), b(36, 31, 16.4, 22, 1.9)); d = d + .16 * grain(p) * (z < 21) + 1.3 * np.clip(n(x + 40, y + z * 2) - .1, 0, 1) * (np.maximum(X - 33, Y - 28) > 0)
        k = np.minimum(np.minimum(*(near(x, y, *q)[0] for q in FEET)), np.hypot(x - BUTT[0], y - BUTT[1]) - 2.4); return np.maximum(d, z - 22 + 1.2 * (1 - step(k, -.6, 1.6)) + .14 * np.exp(-(np.hypot(x, y + 2) / 22) ** 2))
    solid(m, 'dressed', f, (-39, -34, -2.2), (39, 34, 23.8), 1.5, .11, lambda P: 1 - .20 * np.clip((22 - P[..., 2]) / 1.2, 0, 1) * (P[..., 2] > 20.4)); P, N, U, C = m.parts['dressed'][-1]; k = P[..., 2].max(1) > .1; m.parts['dressed'][-1] = (np.maximum(P[k], [-99, -99, 0]), N[k], U[k], C[k]); hit(m, -36, 36, -31, 31, 0, 21.4); m.col = m.col[-1:]


# ---------------------------------------------------------------- the crown she wears
def _worncrown(m, err, **k):
    C = lambda p: _mural(np.stack([p[..., 0], p[..., 1] - 1.2, p[..., 2] - .044 * (p[..., 1] - 1.2)], -1), 8.65, 10.75, 7.2, 3.0, 4.0, 1.1, seed=5, chip=.075, joint=.13, **k)
    solid(m, 'dressed', C, (-10.6, -11.4, 5.6), (10.6, 13.8, 16), .27, err, lambda P: .74 + .26 * step(P[..., 2], 8.4, 14)); P, N, U, C = m.parts['dressed'][-1]; m.parts['dressed'][-1] = (P, N, U * 8, C)
@worn(HEAD)
def murcrown(m): "A small crown of the castle's own stone, like the top of a tower: two courses and seven merlons, and only a stump where the one before her right temple was."; _worncrown(m, .055, skip=(GONE,))
@worn(HEAD)
def murmerlon(m):
    "The seventh merlon, set back on its stump, with a thin line of gold where it broke."
    _worncrown(m, .035, only=GONE); q = _seam(8.65, 10.75, 7.2, 3.0, 4.0, 1.1, -.02); q[:, 2] += .044 * q[:, 1]; rod(m, 'fgold', q + [0, 1.2, 0], .075, 5, closed=True)


# ---------------------------------------------------------------- her halberd
def _blade(m, X, Z, T, c, shade):
    "A forged blade: X, Z and T, how thick, over a grid that runs from the shaft to the edge. Both its sides."
    for e in (1, -1): G = np.stack([X, e * T, Z], -1) + c; G = G if (np.cross(G[1, 0] - G[0, 0], G[0, 1] - G[0, 0])[1] * e < 0) else G; n = np.cross(G[1, 1] - G[0, 1], G[1, 2] - G[1, 1]); sheet(m, 'steel', G if n[1] * e < 0 else G[:, ::-1], two=False, sc=70); P = m.parts['steel'][-1][0]; shaded(m, 'steel', shade(P))
@prop('static', 'metal')
def halberd_rack(m):
    "Her halberd: 200 long, plain, and looked after. It stands on z=0, its blade towards +x; it can lean or stand in a rack."
    rod(m, 'driftv', [(0, 0, z) for z in np.linspace(5, 158, 14)], [1.35, 1.42, 1.36, 1.3], 10, ends='open'); m.parts['driftv'] = [(P, N, U, C * (.96 - .18 * np.exp(-((P[..., 2] - 104) / 16) ** 2) - .14 * np.exp(-((P[..., 2] - 66) / 12) ** 2))) for P, N, U, C in m.parts['driftv']]  # darker where two hands have been
    m.lathe('steel', [(0, 0), (.7, .8), (1.5, 6), (1.62, 7), (1.62, 11), (1.4, 11.6)], 10, caps=False); m.lathe('steel', [(1.45, 151), (1.75, 152), (1.75, 154), (1.6, 155), (1.6, 172), (1.85, 173), (1.85, 175), (1.1, 176.4)], 10, caps=False)
    for e in (1, -1): beam(m, 'steel', (e * 1.42, 0, 128), (e * 1.42, 0, 152), 1.5, .5, .1, up=(1, 0, 0)); [m.lathe('steel', [(.42, 0), (.01, .3)], 6, c=(e * 1.68, 0, z), R=roty(90 * e), caps=False) for z in (131, 140, 149)]
    m.parts['steel'] = [(P, N, U, C * .66) for P, N, U, C in m.parts['steel']]
    m.lathe('steel', [(1.15, 175.6), (1.5, 179), (.01, 200)], 4, caps=False); u, v = np.meshgrid(np.r_[0, .3, .6, .82, .93, 1.], np.linspace(-1, 1, 11), indexing='ij'); side = np.clip((1 - np.abs(v)) / .16, 0, 1); thick = lambda a: np.interp(u, (0, .82, 1.), (a, a * .55, 0)) * side
    lo, hi = 4.6 + 6.6 * u ** 1.7, 4.2 + 5.0 * u ** 1.5; _blade(m, 1.2 + u * (13.6 - 2.6 * v * v), np.where(v > 0, v * hi, v * lo), thick(.8), (0, 0, 163), lambda P: .52 + .40 * step(P[..., 0], 9, 13.6))  # the blade
    _blade(m, -1.2 - 11.4 * u, v * 3.7 * (1 - u) ** .85 - 3.4 * u ** 1.8, thick(.85), (0, 0, 164), lambda P: .52 + .30 * step(-P[..., 0], 7, 12))  # and the beak behind it
    m.col = []; hit(m, -2, 2, -2, 2, 0, 200); hit(m, -11, 14, -1, 1, 152, 174)


# ---------------------------------------------------------------- the board with the way below on it
K_ = .0134; ON = 3.  # how large the plan is, and how far the face of the board stands off the wall
def _on(y, x=0.): "Where a place below (x to the east, y inwards) is on the board. One walks from left to right."; return 39 - (y + 448) * K_, -x * K_
DOORS = [_on(y) for y in (0, 640, 2240, 3216)]; NOBODY = (34., -21.)  # the front door, and the three doorways after it; and the hole beside the plan
def rule(m, mat, a, b, w, y=ON + .07):
    "A line drawn along a ruler on something that hangs on a wall."
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); s = np.array([-d[1], d[0]]) * w / 2; Q = [(u, y, v) for u, v in (a - s, b - s, b + s, a + s)]; m.quad(mat, Q if np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))[1] > 0 else Q[::-1], uv=None)
@prop('static', 'wood')
def dutyboard(m):
    "The way below as a plan, on a board 90 by 60, painted by somebody who owns a ruler. Four doorways, a hole in each; a fifth hole low down on the left, beside everything. Middle at z=0; its face is 3 off the wall."
    from shapely.geometry import box as rect_; from shapely.ops import unary_union; import castle; g = rng(8)
    for i in range(3):
        box(m, 'birch', (0, ON / 2 + .1, -19.6 + 19.6 * i), (86.5, ON - .2, 19.5), .3, hide='yY'); X, Z = (-43.2, -37, 0, 37, 43.2), [-19.6 + 19.6 * i + z for z in ((-9.7, -3, 9.7), (-9.7, 9.7), (-9.7, 3, 9.7))[i]]
        [m.quad('birch', [(b, ON, c), (a, ON, c), (a, ON, d), (b, ON, d)], uv=None) for a, b in zip(X, X[1:]) for c, d in zip(Z, Z[1:])]  # in pieces, or all its corners are in the shadow of the frame, and then the whole board is dark
    for z in (-28.6, 28.6): beam(m, 'oak', (-45, 2, z), (45, 2, z), 4, 2.8, .5)
    for x in (-43.6, 43.6): beam(m, 'oak', (x, 2, -26.8), (x, 2, 26.8), 4, 2.8, .5, up=(0, 1, 0)); [peg(m, (x, 3.9, z), 'y', .55, 'iron') for z in (-28.6, 28.6)]
    R = []
    for k in 'P1 A AB B0 B B1 B2 BC1 BC2 C BD D1 D D2 DF F'.split(): x0, x1, y0, y1 = castle.DUNGEON[k][:4]; a, b = _on(y0, x0), _on(y1, x1); R.append(rect_(min(a[0], b[0]) - .01, min(a[1], b[1]), max(a[0], b[0]) + .01, max(a[1], b[1])))  # what anybody may know. Not the rest
    U = unary_union(R).buffer(.02, join_style=2).simplify(.03)
    for p in (U.geoms if hasattr(U, 'geoms') else [U]):
        for ring in (p.exterior, *p.interiors): q = np.array(ring.coords); [rule(m, 'bone', a - unit(b - a) * .2, b + unit(b - a) * .2, .48) for a, b in zip(q, q[1:]) if np.linalg.norm(b - a) > .05]
    for a in np.arange(37.6, -37.4, -2.2): rule(m, 'bone', (a, 0), (a - 1.0, 0), .22) if min(abs(a - .5 - x) for x, _ in DOORS) > 1.9 else None  # and the way through
    for i, (x, z) in enumerate(DOORS): [rule(m, 'trim', (x, e * 1.9), (x, e * 4.6), .95, ON + .1) for e in (-1, 1)]; [rule(m, 'trim', (x + (i / 2 - j) * 1.15, 5.9), (x + (i / 2 - j) * 1.15, 8.4), .46, ON + .1) for j in range(i + 1)]
    for x, z in DOORS + [NOBODY]: m.lathe('steel', [(1.45, 0), (1.3, .28), (.92, .30), (.82, .06)], 12, c=(x, ON, z), R=rotx(-90), caps=False); m.lathe('char', [(.86, .05), (.01, .02)], 10, c=(x, ON, z), R=rotx(-90), caps=False)
    m.parts['steel'] = [(P, N, V, C * .6) for P, N, V, C in m.parts['steel']]
    rule(m, 'bone', (-8, -23), (-38, -23), .3); [rule(m, 'bone', (-8 - 3 * i, -23), (-8 - 3 * i, -21.4 if i % 5 else -20.6), .22) for i in range(11)]  # how many paces that is
    [m.parts.__setitem__(k, [(P, N, V, C * f) for P, N, V, C in m.parts[k]]) for k, f in (('bone', .92), ('trim', .86), ('birch', .88))]; m.col = []; hit(m, -45, 45, 0, 3.8, -30, 30)
@prop('static', 'wood')
def dutypeg(m):
    "A peg 6 long, its head cut like a small tower. The origin is where it goes into the board: 1.4 of it are in the hole."
    m.lathe('oak', [(.55, -1.4), (.72, 0), (.78, 2.7)], 8, R=rotx(-90), caps=False); m.lathe('dressed', [(.78, 2.5), (1.3, 2.8), (1.22, 3.9), (.75, 3.9), (.01, 3.7)], 12, R=rotx(-90), caps=False)
    for i in range(4): a = i * TAU / 4 + TAU / 8; box(m, 'dressed', (1.0 * math.cos(a), 4.15, 1.0 * math.sin(a)), (.5, .9, .72), .1, R=roty(-math.degrees(a)))
    m.col = []; hit(m, -1.6, 1.6, -.5, 4.6, -1.6, 1.6)


# ---------------------------------------------------------------- what she counts
def _five(m, mat, x, z, h, n, g, y, shade):
    "Up to four strokes, and a bar through them. (x, z) is the upper left corner, as one stands before it."
    d = h * .30; q = [((x - j * d + g.uniform(-.04, .04) * h, z + g.uniform(-.05, .05) * h), (x - j * d + g.uniform(-.05, .05) * h, z - h + g.uniform(-.05, .05) * h)) for j in range(min(n, 4))] + ([((x + d * .75, z - h * .74), (x - d * 3.75, z - h * .26))] if n > 4 else [])
    for a, b in q: a, b = np.array(a), np.array(b); u = (b - a) / np.linalg.norm(b - a); s = np.array([-u[1], u[0]]) * h * .066; Q = np.array([(p, y, r) for p, r in (a - s * .6, b - u * h * .28 - s * .8, b, b - u * h * .28 + s * .8, a + s * .6)]); T = np.array([[Q[0], Q[i], Q[i + 1]] for i in (1, 2, 3)]); T = T if np.cross(T[2][1] - T[2][0], T[2][2] - T[2][0])[1] > 0 else T[:, ::-1]; m.tris(mat, T); shaded(m, mat, np.full((3, 3), shade * g.uniform(.86, 1.)))
@prop('static', 'stone')
def dutyslate(m):
    "A slate on a nail, 30 by 22: a line and a name scratched into it, and below them what has been counted since, in fives, down to the edge. Middle of the slate at z=0."
    n = wander(23, 9, .15, .7); X, Z = np.linspace(-15, 15, 31), np.linspace(-11, 11, 23); warp = lambda x, z: (x * (1 - .012 * (1 + n(x * 0 + 40 * np.sign(x), z))), z * (1 - .016 * (1 + n(x, 40 * np.sign(z)))))
    e = lambda x, z: np.clip(np.minimum(14.7 - np.abs(x), 10.7 - np.abs(z)) / .7, 0, 1); relief(m, 'dressed', lambda x, z: .35 + .85 * np.sqrt(1 - (1 - e(x, z)) ** 2) * (1 + .05 * n(x, z)), X, Z, lambda x, z: .54 + .07 * n(x, z) + .10 * (1 - e(x, z)), err=.05, warp=warp, sc=80, weight=1.5)
    r = [(-15, -11), (15, -11), (15, 11), (-15, 11)]; q = [tuple(float(v) for v in warp(np.array(float(a)), np.array(float(b)))) for a, b in r]
    for (a, b), (c, d) in zip(q, q[1:] + q[:1]): Q = [(a, 0, b), (c, 0, d), (c, .36, d), (a, .36, b)]; o = np.array([(a + c) / 2, 0, (b + d) / 2]); m.quad('dressed', Q if np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0])) @ o > 0 else Q[::-1], uv=None); m.parts['dressed'][-1] = (*m.parts['dressed'][-1][:3], np.full_like(m.parts['dressed'][-1][3], .54))
    y = 1.34; g = rng(3); [ink(m, 'bone', P, .26, (0, 1, 0)) for P in script(-12.2, 11.2, 7.4, 1.25, 21, lambda a, b: (-a, y, b)) + script(1.6, 11.2, 4.0, 1.5, 25, lambda a, b: (-a, y, b + .12 * a - .8))]
    for i in range(24): _five(m, 'bone', 12.5 - (i % 6) * 4.35, 1.7 - (i // 6) * 3.2, 2.5, 5, g, y, .95)
    m.tube('linen', [(9, 1.0, 10.2), (3, .9, 13.4), (0, .9, 14.8), (-3, .9, 13.4), (-9, 1.0, 10.2)], .22, 5); m.lathe('iron', [(.32, 0), (.3, 1.4), (.6, 1.5), (.01, 1.8)], 7, c=(0, 0, 14.7), R=rotx(-90), caps=False); m.col = []; hit(m, -15, 15, 0, 1.4, -11, 11)
def _tally(m, done):
    g = rng(77); n = 0
    for r in range(15):
        for c in range(6):
            if r == 14 and c > 3: continue
            _five(m, 'fstarch', 27.4 - c * 9.7 + g.uniform(-.3, .3), -1.4 - r * 7.1 + g.uniform(-.25, .25), 5.2, 3 if (r, c) == (14, 3) else 5, g, .28, .62 + .14 * r / 14)
    if done: rule(m, 'fstarch', (28.6, -107.6), (-28.8, -107.4), .42, .3); rule(m, 'fstarch', (28.4, -108.7), (-28.4, -108.6), .30, .3); m.parts['fstarch'] = [(P, N, U, C * .74 if i > len(m.parts['fstarch']) - 3 else C) for i, (P, N, U, C) in enumerate(m.parts['fstarch'])]
    m.parts['fstarch'] = [(P, N, U * 0 + [0.1191, 0.0566], C) for P, N, U, C in m.parts['fstarch']]  # pale where the stone is fresh: one flat spot of a white cloth, between two threads
@prop('static', 'stone')
def tallywall0(m): "The count goes on down the wall: 60 across, 110 down from z=0, in fives, all of them straight. The last five are only three."; _tally(m, False)
@prop('static', 'stone')
def tallywall1(m): "The same, and a line under it, drawn twice, with a ruler."; _tally(m, True)


# ---------------------------------------------------------------- two stones
@prop(floor=0, hav='cloth')
def warmstone(m):
    "A smooth flat stone as large as two hands, that has lain by a fire, on a cloth folded three times."
    n = wander(5, 7, .12, .4)
    def cloth(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = []; sag = .30 * np.exp(-(x / 8) ** 2 - (y / 6) ** 2)
        for i, (w, l, a) in enumerate(((12.4, 9., .02), (12.0, 8.6, -.03), (11.7, 8.3, .015))): u, v = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a); c = .56 + i * .98 + .12 * n(x + 9 * i, y) * (i > 0) - sag * i / 2; q = np.stack([np.abs(u + .3 * (i == 1)) - w + .5, np.abs(v) - l + .5, np.abs(z - c)], -1); d.append(np.linalg.norm(np.maximum(q, 0), axis=-1) - .50)
        return np.min(d, axis=0)
    solid(m, 'linen', cloth, (-14, -10.4, -.6), (14, 10.4, 4.4), .46, .10, lambda P: .66 + .24 * step(P[..., 2], .2, 2.6)); P, N, U, C = m.parts['linen'][-1]; m.parts['linen'][-1] = (np.maximum(P, [-99, -99, 0]), N, U * 3.2, C)
    f = lambda p: ell(p, (0, 0, 4.7), (9.2, 6.2, 2.35)) + .16 * np.sin(p[..., 0] * .5 + 1) * np.sin(p[..., 1] * .6) + .10 * np.sin(p[..., 0] * .3 - p[..., 1] * .7); solid(m, 'dressed', f, (-10.6, -7.6, 1.8), (10.6, 7.6, 7.8), .6, .035, lambda P: .60 + .10 * step(P[..., 2], 3.4, 6.6)); P, N, U, C = m.parts['dressed'][-1]; m.parts['dressed'][-1] = (P, N, U * 2.4, C); m.col = []; hit(m, -12, 12, -8.6, 8.6, 0, 3); hit(m, -8.4, 8.4, -5.4, 5.4, 3, 6.9)
@prop('clutter', 'stone', .5, floor=0)
def mosspebble(m):
    "A pebble with moss on one side. It fits in a closed hand."
    f = lambda p: ell(p, (0, 0, 1.42), (2.7, 2.0, 1.45)) + .10 * np.sin(p[..., 0] * 1.3 + 1) * np.sin(p[..., 1] * 1.6 + p[..., 2]); solid(m, 'dressed', f, (-3.3, -2.6, -.3), (3.3, 2.6, 3.3), .34, .03, lambda P: .70 + .14 * step(P[..., 2], .3, 2.4)); P, N, U, C = m.parts['dressed'][-1]; m.parts['dressed'][-1] = (P, N, U * 7, C)
    w = wander(9, 7, .8, 2.2); solid(m, 'moss', lambda p: np.maximum(f(p) - .15 - .07 * w(p[..., 0], p[..., 1] * 2), ell(p, (-1.5, -.3, 2.3), (1.9, 1.9, 1.7)) + .35 * w(p[..., 0] + p[..., 2], p[..., 1])), (-3.6, -2.6, .2), (1.2, 2.2, 3.6), .30, .035, lambda P: .72 + .28 * step(P[..., 2], 1.2, 2.8)); P, N, U, C = m.parts['moss'][-1]; m.parts['moss'][-1] = (P, N, U * 3, C)
    m.hull([(2.6 * math.cos(a) * r, 1.95 * math.sin(a) * r, z) for a in np.arange(8) * TAU / 8 for r, z in ((.55, 0), (1, 1.4), (.5, 2.8))])


OWN = {k for k in REG if k not in _B and not k.startswith('worn_')}
