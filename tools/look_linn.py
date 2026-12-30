"""What only Linn wears of our own make. Her looks are in data/looks/Linn.json, the rules in expansion-build.md, "How the eight look".

Nothing on her is metal and nothing was bought: river pearls, no two alike, on thread as dark as wet hair; two empty shells; her own
fins. The fins leave her head as a closed fan, so that a hood has only one short slit to forgive on each side, and open above it."""
import math
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from meshlib import MATS, Mesh, rotx, roty, rotz
from house_people import worn, hair, hang, skin, stitches, bead, rng, cloth, flames, HEAD, NECK, CHEST, HIP, BONE
from fine import unit, curve, along, rod, sheet, turned, drop, ring, chain, lock


PEARL = 'riverpearl' if 'riverpearl' in MATS else 'fpearl'  # the house's own pearl went gray with everything else in it
def shaded(m, make, f):
    "Whatever make() draws, darker where f(uv) says so: wet at the root, stripes on a shell."
    t = Mesh(); make(t)
    for k, L in t.parts.items(): m.parts.setdefault(k, []).extend((P, N, U, C * np.clip(f(U), 0, 1)) for P, N, U, C in L)
def pearl(m, c, r, g, n=7, k=5): drop(m, PEARL, c, r, n, k, g.uniform(.84, 1.14, 3))  # out of a river, and none of them round
def tear(m, c, r, h, n=7): turned(m, PEARL, [(0, -h), (r * .84, -h * .88), (r * .92, -h * .66), (r * .30, -h * .30), (0, 0)], n, c)


# ---------------------------------------------------------------- the net
O = np.array([0, 1.6, 3.2])  # it lies on a wet head: one unit off the bone and no more, or a hood would show it
_EDGE = PchipInterpolator([0, 26, 60, 95, 130, 180], [7.35, 7.55, 6.3, 5., 2.4, -.4])
def edge(a, k=1.):
    "The rim of the net: along the hairline, over the ears, down to the nape. a: degrees from the middle of her brow, to her right."
    z = float(_EDGE(abs((a + 180) % 360 - 180))) - O[2]; b = math.radians(90 - a); f = 9.4 if z > 0 else 14.; q = math.sqrt(1 - (z / f) ** 2); return O + np.array([7.25 * q * math.cos(b), 9.15 * q * math.sin(b), z]) * k
POLE = unit((0, -.62, .78))
def net(a, v, k=1.):
    "Up from the rim to where the threads are gathered, high at the back of her head."
    e = edge(a) - O; r = np.array([7.25, 9.15, 9.4 if e[2] > 0 else 14.]); d = unit(e / r); w = math.acos(np.clip(d @ POLE, -1, 1)); s = (math.sin((1 - v) * w) * d + math.sin(v * w) * POLE) / math.sin(w); return O + s * np.array([7.25, 9.15, 9.4 if s[2] > 0 else 14.]) * k
HOME = {1: 47., -1: -47.}  # where the two shells sit, degrees from the middle of her brow
def shell_at(s):
    "Where a shell sits on the rim, and which way it lies: spire back and up, mouth forward. Both are wound the same way, as they are in any river."
    a = HOME[s]; p = edge(a, 1.055); n = unit(p - O); t = unit(edge(a - 4 * s) - edge(a + 4 * s)); u = np.cross(n, t) * s; R = np.stack([unit(t * .86 - u * .5), np.zeros(3), n], 1); R[:, 1] = np.cross(R[:, 2], R[:, 0]); return p + n * .18, R

# ---------------------------------------------------------------- the fins
_RAYS = CubicSpline([0, .5, 1], np.array([[(4.4, 1.5, 8.2), (7.1, 1.4, 13.2), (9.9, -.4, 18.6), (11.9, -4., 23.8), (12.5, -8.8, 28.)],
                                             [(4.6, .1, 7.9), (7.8, -1.5, 11.9), (10.9, -5., 15.8), (13., -9.8, 18.8), (13.8, -14.6, 20.6)],
                                             [(4.7, -1.4, 7.4), (8., -3.3, 9.2), (10.6, -6.2, 10.5), (12.4, -9.4, 11.1), (13.2, -12.4, 10.9)]]), bc_type='natural')
RAYS = 7
def ray(s, u):
    "One ray of a fin, as a function from root (0) to tip (1)."
    c = CubicSpline(np.linspace(0, 1, 5), _RAYS(u), bc_type='natural'); o = c(0); a, b = math.cos(.44), math.sin(.44)  # turned a quarter of a right angle outwards about its root, so that from the front it is a sail and not an edge
    return lambda t: (lambda q: np.stack([(o[0] + (q[..., 0] - o[0]) * a - (q[..., 1] - o[1]) * b) * s, o[1] + (q[..., 0] - o[0]) * b * .5 + (q[..., 1] - o[1]) * a, q[..., 2]], -1))(np.asarray(c(t)))

@worn(HEAD)
def linn_net(m):
    "A net of river pearls on thread as thin as wet hair, two empty shells caught in it at the brow, and her two fins, which rise like horns and end in drops that never fall."
    g = rng(6); n = 12; h = hair('Linn'); rows = (.0, .2, .42, .66, .86); a1 = 360 / n; dark = lambda f: shaded(m, f, lambda U: .42 + 0 * U[..., 0])
    for i in range(n):
        for d in (1, -1): dark(lambda t: rod(t, h, [net((i + d * (.5 * np.interp(v, rows, range(5)))) * a1, v, 1.01) for v in (0, .1, .2, .31, .42, .54, .66, .76, .86, .97)], .042, 3, ends='open', sc=9))
        for j, r in ((1, .31), (2, .26), (3, .21)): (pearl(m, net((i + .5 * (j % 2)) * a1, rows[j], 1.025), r * g.uniform(.85, 1.2), g, 6, 5 if j == 1 else 4) if (i + j) % 2 else drop(m, PEARL, net((i + .5 * (j % 2)) * a1, rows[j], 1.015), .13, 4, 3))
    pearl(m, net(0, 1, 1.03), .42, g); dark(lambda t: rod(t, h, [edge(a) for a in np.linspace(0, 360, 37)[:-1]], .06, 3, closed=True, sc=9))
    a = 0.  # the rim: one against the other across the brow, largest in the middle, and far apart where only the nape sees them
    while a < 178:
        r = .42 - .17 * min(a / 75, 1); [pearl(m, edge(q, 1.02), r * g.uniform(.88, 1.12), g, *((9, 5) if a < 40 else (6, 4))) for q in ({a, -a} if a else {0}) if abs(a - 47) > 5]; a += (2 * r + .05) / .148 if a < 88 else 19
    for a, L in ((0, 0), (15, .55), (-15, .55), (29, .25), (-29, .25)):  # what hangs at the hairline, well above her eyes
        p = edge(a, 1.03) - [0, 0, .3]; [drop(m, PEARL, p - [0, 0, .24 + .34 * j], .17, 6, 4) for j in range(2 if a == 0 else 1)]; tear(m, p - [0, -.05, .78 if a == 0 else .38], .36 if a == 0 else .2 + .06 * L, 1.15 if a == 0 else .5 + .5 * L, 9 if a == 0 else 6)
    for s in (1, -1): shell(m, *shell_at(s), 1. if s > 0 else .9)
    for s in (1, -1):  # the fins. Every ray runs on past the skin between them, thin as a whisker, and gives a little under its drop
        end = np.ones(RAYS); U = np.linspace(0, 1, (RAYS - 1) * 5 + 1); V = np.linspace(0, 1, 7); G = np.zeros((len(V), len(U), 3))
        if s < 0: end[4] = .82  # a hook, once. It healed
        for j, u in enumerate(U):
            f = u * (RAYS - 1); q = math.sin(math.pi * (f % 1)); e = np.interp(f, range(RAYS), end); cut = .91 - .13 * q ** 2.2 - (.26 * q ** 2 if s < 0 and 3 < f < 4 else 0); G[:, j] = ray(s, u)(V * e * cut) + np.outer(np.sin(V * math.pi * .75) ** 2, [s * (.34 * q * (1 if int(f) % 2 else -1) + .22 * math.sin(f * 2.1)), 0, 0])
        sheet(m, 'webbing', G, uv=np.stack(np.meshgrid(U * (RAYS - 1) / 9, .02 + V * .925), -1))
        for i, u in enumerate(np.linspace(0, 1, RAYS)):
            lead = i == 0; t = np.linspace(-.02, end[i], 13 if lead else 10); P_ = ray(s, u)(t) + np.outer(np.sin(np.clip(t / end[i], 0, 1) * math.pi * .75) ** 2, [s * .22 * math.sin(i * 2.1), 0, 0]); P_[:, 2] -= (0 if lead else .85) * np.clip((t / end[i] - .72) / .28, 0, 1) ** 2
            rod(m, h, P_, [.58, .48, .37, .22, .025] if lead else [.28, .22, .16, .10, .06], 6 if lead else 4, ends='open')
            if i: tear(m, P_[-1] + [0, 0, .06], .24 - .012 * i, .82 - .05 * i, 5)
        rod(m, h, [_RAYS(u)[0] * [s, 1, 1] + np.array([s * .10, 0, .15]) for u in np.linspace(-.42, 1.4, 9)], [.03, .42, .68, .52, .03], 6, flat=.8, out=(s, 0, .6), ends='open')

def shell(m, c, R, k):
    "A river snail's, a little over three turns, worn to mother of pearl. The mouth is dark: nobody home."
    n = 23; q = np.linspace(0, 1, n); w = np.exp(3.1 * (q - 1)); a = -2 * math.pi * 3.2 * (1 - q); ax = np.array([-1.38 * (1 - w), 0 * q, 0 * q]).T; rad = np.stack([0 * q, np.cos(a), np.sin(a)], 1); mid = ax + rad * (w * .50)[:, None]; b = np.linspace(0, 2 * math.pi, 8)
    G = [mid[i] + w[i] * .56 * (np.cos(b)[:, None] * rad[i] + np.sin(b)[:, None] * np.array([1.18, 0, 0])) for i in range(n)]; G = np.array(G) * k @ R.T + c
    shaded(m, lambda t: sheet(t, PEARL, G[:, ::-1], wrap=True, two=False, uv=np.stack(np.meshgrid(np.linspace(1, 0, 8), q), -1)), lambda U: 1 - .55 * np.isclose(U[..., 0], 2 / 7) - .25 * np.isclose(U[..., 0], 5 / 7))
    M_ = mid[-1] * k; L = [[(M_ + rr * k * .53 * (math.cos(x) * rad[-1] + math.sin(x) * np.array([1.18, 0, 0])) - dp * np.array([0, -rad[-1][2], rad[-1][1]])) @ R.T + c for x in b[::-1]] for rr, dp in ((1.04, .0), (.86, .10), (.45, .30), (.01, .36))]
    shaded(m, lambda t: sheet(t, PEARL, L, wrap=True, two=False, uv=np.stack(np.meshgrid(np.linspace(0, 1, 8), np.linspace(0, 1, 4)), -1)), lambda U: 1 - 1.5 * U[..., 1])

# Somebody lives in one of the two, and by the next morning he has moved house. Nobody has mentioned it.
def lodger(m, s, shy):
    "A crab no bigger than a thumbnail, at home in the shell on this side. shy: his claws across the door, and two eyes over the top of them."
    c, R = shell_at(s); k = 1. if s > 0 else .9; c = c + R @ [0, .5 * k, 0]; R = R @ np.diag([s, s, 1]); at = lambda p: np.asarray(p, float) * k @ R.T + c; part = lambda f, v0, v1: shaded_v(m, f, v0, v1); line = lambda t, p, r, n, o='open': rod(t, 'fhorn', at(curve(p, n)), r, 4, ends=o, v01=True)
    for x, d in ((.17, .10), (-.15, -.12)):  # eyes on stalks, and they are not quite looking the same way
        top = np.array([x + d * (.6 if shy else 1.5), .30 + .10 * (x > 0) - (.02 if shy else 0), .34 if shy else .62]); part(lambda t: line(t, [(x * .8, .08, -.12), (x, .2, .15), top], [.075, .06, .055], 4), .05, .35); part(lambda t: drop(t, 'fhorn', at(top + [d * .1, .05, .07]), .125 * k, 7, 5), .95, .99)
    for x, a in ((.30, .5), (-.28, -.3)) if not shy else ():  # feelers, out in the air of the room
        part(lambda t: line(t, [(x * .5, .1, .0), (x, .35, .45), (x * 2.1 + a * .3, .75, .95), (x * 3.4 + a, 1.0, 1.35)], [.03, .024, .016, .006], 7), .2, .9)
    for q, big in ((1, 1.), (-1, .72)):  # one claw is always the larger
        w = np.array([-.10 * q, -.10 - .05 * q, .30]) if shy else np.array([.40 * q, -.24, .30]); f = unit((-q * 1., .22 * q, .12)) if shy else unit((.42 * q, -.70, .55)); u = unit(np.cross(f, (.2 * q, .3, 1.))); n = np.cross(f, u); b = w - f * .34 * big
        part(lambda t: line(t, [(.2 * q, -.1, -.2), (.34 * q, -.12, .10), b], [.07, .10, .09], 5), .10, .30)
        part(lambda t: rod(t, 'fhorn', at(curve([b, b + f * .22 * big, b + f * .52 * big + u * .05, b + f * .86 * big + u * .02 - n * .02], 7)), np.array([.10, .21, .23, .19, .02]) * big * k, 5, flat=.7, out=R @ n, ends='open', v01=True), .12, .80)
        part(lambda t: rod(t, 'fhorn', at(curve([b + f * .40 * big + u * .16 * big, b + f * .62 * big + u * .30 * big, b + f * .92 * big + u * .12 * big], 5)), np.array([.10, .09, .015]) * big * k, 4, flat=.8, out=R @ n, ends='open', v01=True), .35, .90)
    for j, x in enumerate((-.46, -.52, .50) if not shy else (-.44, .46)):  # and a few feet over the sill
        y = (.10, -.18, .12)[j]; part(lambda t: line(t, [(x * .6, y, -.1), (x * .95, y, .20), (x * 1.35, y - .05, .16), (x * 1.55, y - .10, -.14)], [.06, .055, .045, .012], 6), .15, .85)
def shaded_v(m, make, v0, v1):
    "Horn, but only the part of it from v0 to v1: ash at 0, black glass at 1."
    t = Mesh(); make(t)
    for k, L in t.parts.items(): m.parts.setdefault(k, []).extend((P, N, np.stack([U[..., 0], v0 + (v1 - v0) * np.clip(U[..., 1], 0, 1)], -1), C) for P, N, U, C in L)
@worn(HEAD)
def linn_lodger_right(m):
    "Somebody at home in the shell at her right temple, leaning out to see who it is."
    lodger(m, 1, False)
@worn(HEAD)
def linn_lodger_left(m):
    "The next day: the same somebody, in the shell at her left temple, with his claws across the door."
    lodger(m, -1, True)


# ---------------------------------------------------------------- the hair
_C = np.array(BONE[CHEST])
def fall(x, z, off, back):
    "Down over what she has on: out as far as it must, and in again only slowly. World heights, her own middle."
    w = -1 if back else 1; y = None; Y = []
    for a, b in zip(x, z): t = max(w * skin(a + d, min(b, 107.), back) for d in (-.9, 0, .9)) + off; y = t if y is None else max(t, y - .17 * (last - b)); last = b; Y.append(w * y)
    Y = np.array(Y); T_ = np.array([max(w * skin(a + d, min(b, 107.), back) for d in (-.9, 0, .9)) + off * .8 for a, b in zip(x, z)])
    for _ in range(3): Y[1:-1] = w * np.maximum(T_[1:-1], w * (Y[:-2] + 2 * Y[1:-1] + Y[2:]) / 4)
    return np.stack([x, Y, z], 1)
def wet(m, h, p, w, n, sides, out, dark=(.28, 1.)):
    "One lock of it: black where it is thick and wet, the color of the sea where it thins."
    q = curve(p, 240); d = np.linalg.norm(np.diff(q, axis=0), axis=1); b = np.linalg.norm(np.diff(unit(np.diff(q, axis=0)), axis=0), axis=1); e = np.r_[0, np.cumsum(d * (1 + 11 * np.convolve(np.r_[b[0], b] / d, np.ones(17) / 17, 'same')))]; t = np.interp(np.linspace(0, e[-1], n), e, np.arange(240)); p = np.stack([np.interp(t, np.arange(240), q[:, j]) for j in range(3)], 1)  # more rings where it bends
    shaded(m, lambda t: rod(t, h, p - _C, w * np.interp(np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))] / np.linalg.norm(np.diff(p, axis=0), axis=1).sum(), np.linspace(0, 1, 60), along([.16, .75, 1., 1., .92, .75, .45, .02], 60)), sides, flat=.42, out=out, around=.5 + .5 * (w > .8), sc=26, ends='open'), lambda U: dark[0] + (dark[1] - dark[0]) * np.clip((U[..., 1] * 26 - 5) / 34, 0, 1)); return p

@worn(CHEST)
def linn_strands(m):
    "Wet hair: a few heavy locks down her back and over one shoulder, run together at the top and to points at the ends, with pearls caught in it."
    g = rng(12); h = hair('Linn'); T = np.linspace(0, 1, 13)
    back = [(-5.9, -7.6, 33, .80, 0), (-4.6, -6.9, 38, 1.15, 1), (-3.3, -4.3, 41, .95, 0), (-2.0, -3.4, 45, 1.25, 1), (-.9, -.6, 47, 1.0, 0), (.3, 1.2, 43, 1.3, 1), (1.5, 2.2, 48, .95, 0), (2.7, 4.6, 41, 1.2, 1), (3.9, 5.3, 44, .9, 0), (5.1, 7.4, 37, 1.1, 1), (6.0, 8.2, 31, .7, 0),
            (-5.2, -5.4, 35, .30, 2), (-2.6, -5.6, 42, .34, 2), (.1, -2.0, 49, .32, 2), (1.0, 3.4, 45, .30, 2), (3.6, 6.4, 40, .34, 2)]
    for i, (x0, x1, L, w, lay) in enumerate(back):
        ph = g.uniform(0, 6); up = g.uniform(-1.2, 1.2); z = 108.5 - (L - 13) * T; x = x0 + (x1 - x0) * T ** .8 * 1.1 + (.25 + .75 * T) * np.sin(T * 7 + ph); f = fall(x, z, 1.35 + .34 * lay, True)
        p = wet(m, h, np.vstack([[(x0 * .42, -7.7 - .12 * lay, 121.8 + up), (x0 * .70, -8.7 - .2 * lay, 116.6), (x0 * .92, (-9. - .25 * lay + f[0, 1]) / 2, 112.3)], f]), w, 15 if lay < 2 else 10, (4, 5, 3)[lay], (x0 * .05, -1, .05))
        if lay == 1: [pearl(m, p[j] - _C - [0, w * .42 + .10, 0], .30 - .015 * k, g, 6, 5) for k, j in enumerate(((5, 10), (8,), (6, 11))[i // 2 % 3])]
        if lay == 0: tear(m, p[-1] - _C + [0, 0, .1], .24, .8, 6)
    side = [(5.2, 3.6, 36, 1.1, 0), (6.5, 6.3, 43, 1.2, 1), (7.8, 7.4, 39, .95, 0), (8.9, 9.8, 30, .7, 1), (5.9, 5.0, 46, .34, 2), (7.2, 8.8, 41, .32, 2)]
    for s, rows in ((1, side), (-1, [(5.4, 5.0, 24, .55, 0), (6.3, 6.8, 17, .32, 1)])):
        for i, (x0, x1, L, w, lay) in enumerate(rows):  # past the side of her neck and over the collarbone
            z = 106.6 - .3 * i - L * T; x = x0 + (x1 - x0) * T + (.2 + .7 * T) * np.sin(T * 7 + i * 2.1); f = fall(x, z, 1.55 + .34 * lay, False); o = x0 - 5.2
            p = wet(m, h, np.vstack([[(3.4 + .25 * o, -7.6, 121.5), (4.7 + .5 * o, -5.4, 115.6), (5.3 + .8 * o, -1.6, 111.9 - .28 * o)], f]) * [s, 1, 1], w, 18 if w > .4 else 10, 5 if w > .4 else 3, (s * .15, 1, .25))
            if i in (1, 2) and s > 0: [pearl(m, p[j] - _C + [0, w * .42 + .10, 0], .30, g, 6, 5) for j in (6, 9, 11)[i - 1:]]
            if lay == 0: tear(m, p[-1] - _C + [0, 0, .1], .24, .8, 6)
