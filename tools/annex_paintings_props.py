"""The twelve paintings, framed (annex_paintings.py says where each hangs; the pictures themselves are in tools/paintings/).
Same conventions as castle_props.py: the front faces +y, the back is at y=0. The middle of the canvas is at x=0, z=0.

Everything here is on the castle's one large sheet, so a painting is melted into the furniture next to it and costs no draw call. A canvas is one flat picture;
where a second state differs, that part of it is cut out along straight lines that run right through, and shows another place on the sheet."""
import math
import numpy as np
import sheets
from meshlib import Mesh, rotx, roty
from props import prop, R as REG
from castle_props import boss
from house_props import bx, rng
_BEFORE = set(REG)

LONG = 95.2; PX = LONG / sheets.CANVAS[0]            # 1.36 m, and the size of a pixel. All twelve are painted to the same scale
LIP = .6                                             # how far the frame reaches over the canvas
KIND = dict(castle='gilded', aurora='gilded', stormsea='gilded', iceship='black and gold', constellations='black and gold', emptythrone='black and gold', longtable='carved oak', stag='carved oak', frozensea='carved oak', winterforest='plain worn', northmap='plain worn', ownchoice='plain worn')
# the section of each frame, from the edge of the picture outward: (how far out, how far from the wall), and what each stretch is made of. A band of ornament has its foot toward the picture
CANVAS_Y = 1.3
FRAMES = {
    'gilded': ([(0, 1), (0, 2.6), (.7, 3.1), (1.5, 2.5), (2.4, 2.7), (6.8, 5.1), (7.5, 5.3), (8.2, 4.5), (8.2, 0)], ['gold', 'gold', 'gold', 'gold', 'gilt', 'gold', 'gold', 'gold']),
    'black and gold': ([(0, 1), (0, 2.3), (.7, 2.8), (1.4, 2.2), (6, 3.9), (6.5, 4.5), (7.3, 4.3), (7.6, 3.4), (7.6, 0)], ['gold', 'gold', 'gold', 'lacquer', 'gold', 'ebony', 'ebony', 'ebony']),
    'carved oak': ([(0, 1), (0, 2.2), (.9, 2.7), (1.6, 2.2), (6.2, 3.7), (6.8, 4.5), (7.6, 4.3), (8, 3.6), (8, 0)], ['oak', 'oak', 'oak', 'oakleaf', 'oak', 'oak', 'oak', 'oak']),
    'plain worn': ([(0, 1), (0, 2), (.8, 2.7), (4.9, 3.1), (5.6, 2.4), (5.6, 0)], ['drift', 'drift', 'drift', 'drift', 'drift'])}
PLATE = 25.6, 3.2; AT = {'gilded': 4.6, 'black and gold': 3.7, 'carved oak': 3.9, 'plain worn': 2.9}  # its size, and how far out on the frame its middle is
TILE = 34.                                           # how long one length of the ornament is
def half(name): w, h = sheets.size(name); return w * PX / 2, h * PX / 2
def outer(name): return tuple(q - LIP + FRAMES[KIND[name]][0][-1][0] for q in half(name))
def letter(): from paintings.sheet import CAP; return CAP * PLATE[0] / sheets.SMALL[0]


def canvas(m, name, state=0, y=CANVAS_Y):
    "The picture, as evenly bright as it was painted: it takes no shade from its frame."
    W, H = sheets.size(name); R = sheets.PATCH.get((name, state), []); X, Y = (sorted({0, n, *(q for r in R for q in (r[k], r[k] + r[k + 2]))}) for k, n in ((0, W), (1, H))); a, b = half(name)
    for x0, x1 in zip(X, X[1:]):
        for y0, y1 in zip(Y, Y[1:]):
            i = next((i for i, r in enumerate(R) if r[0] <= x0 < r[0] + r[2] and r[1] <= y0 < r[1] + r[3]), None); stem, (ox, oy, w, h) = (f'pic_{name}', (0, 0, W, H)) if i is None else (f'pic_{name}_{state}{"ab"[i]}', R[i])
            c = [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]; m.quad(stem, [(a - u * PX, y, b - v * PX) for u, v in c], uv=[tuple(sheets.place('tm_' + stem, ((u - ox) / w, (v - oy) / h))) for u, v in c])
    for k, L in m.parts.items():
        if k[:4] == 'pic_': L[:] = [(P, N, U, np.full_like(C, 2.)) for P, N, U, C in L]
def rails(m, name, deep=0., cord=True):
    "Four rails with mitred corners, and the brass plate on the lowest. deep: how far the frame stands out from the wall on its own sides. cord: does it hang by a string."
    P, mats = FRAMES[KIND[name]]; a, b = (q - LIP for q in half(name)); s = np.r_[0, np.cumsum([math.dist(p, q) for p, q in zip(P, P[1:])])]
    n = [np.array([p[1] - q[1], q[0] - p[0]]) / math.dist(p, q) for p, q in zip(P, P[1:])]  # looks out of the frame
    for k, mat in enumerate(mats):
        (d0, y0), (d1, y1) = P[k], P[k + 1]; y1 = -deep if k == len(mats) - 1 else y1; band = mat in sheets.BANDS; soft = lambda i, j: n[i] if not 0 <= j < len(n) or n[i] @ n[j] < .5 else (n[i] + n[j]) / np.linalg.norm(n[i] + n[j]); n0, n1 = soft(k, k - 1), soft(k, k + 1)
        for turn in range(4):
            along, away = (a, b) if turn % 2 == 0 else (b, a); t = math.radians(90 * turn); X, Z = np.array([math.cos(t), 0, math.sin(t)]), np.array([math.sin(t), 0, -math.cos(t)])  # the first is the lowest: along to its +x, out is down
            C = [X * u * (along + d) + Z * (away + d) + [0, y, 0] for u, d, y in ((-1, d0, y0), (1, d0, y0), (1, d1, y1), (-1, d1, y1))]; N = [Z * q[0] + [0, q[1], 0] for q in (n0, n0, n1, n1)]
            scale = TILE if band else 96.; run = 2 * (along + 8.2) / scale; run = max(1, round(run)) if band else run; g = [(.5 + u * run / 2 * (along + d) / (along + 8.2)) for u, d in ((-1, d0), (1, d0), (1, d1), (-1, d1))]
            V = [1., 1., 0., 0.] if band else [(s[k] + turn * 5.3) / 24.] * 2 + [(s[k + 1] + turn * 5.3) / 24.] * 2; stem = 'tm_' + mat; U = [tuple(sheets.place(stem, (u, v))) if band else (u, v) for u, v in zip(g, V)]
            for o in ((0, 1, 2), (0, 2, 3)):
                T, M_ = np.array([C[i] for i in o]), np.array([N[i] for i in o])
                if np.cross(T[1] - T[0], T[2] - T[0]) @ M_.mean(0) < 0: o = o[::-1]
                m.tris(mat, [[C[i] for i in o]], [[N[i] for i in o]], [[U[i] for i in o]])
    x, z = a + 4.2, b + 4.2
    if KIND[name] == 'gilded': [boss(m, 'gold', (u * x, 4.6, v * z), 3.6, base=True) for u in (-1, 1) for v in (-1, 1)]
    if KIND[name] == 'plain worn':
        [m.lathe('oak', [(.8, 0), (.7, .5), (0, .7)], 6, c=(u * (a + 2.8 + e), 2.9, v * (b + 2.8 - e)), R=rotx(-90), caps=False) for u in (-1, 1) for v in (-1, 1) for e in (-1.1, 1.1)]
        top = b + 13 + a * .12
        if cord: m.tube('hide', [(-a * .6, 1.4, b + 5), (0, 1.2 - deep, top), (a * .6, 1.4, b + 5)], .28, 3); m.lathe('iron', [(.5, 0), (.5, 1.6), (1.1, 1.7), (0, 2.2)], 6, c=(0, -deep, top - .2), R=rotx(-90), caps=False)  # a nail and a string
    # the plate lies along the slope of the rail, so that it looks up at whoever reads it
    w, h = PLATE; at = AT[KIND[name]]; k = max(i for i in range(len(P) - 1) if P[i][0] <= at); (d0, y0), (d1, y1) = P[k], P[k + 1]; f = math.atan2(y1 - y0, d1 - d0); up, out = np.array([0, -math.sin(f), math.cos(f)]), np.array([0, math.cos(f), math.sin(f)]); o = np.array([0, y0 + (at - d0) * math.tan(f), -b - at]) + out * .5
    q = [o + np.array([u * w / 2, 0, 0]) + up * v * h / 2 for u, v in ((1, -1), (-1, -1), (-1, 1), (1, 1))]; stem = f'plate_{name}'; m.quad(stem, q, uv=[tuple(sheets.place('tm_' + stem, c)) for c in ((0, 1), (1, 1), (1, 0), (0, 0))])
    for i in range(4): m.quad('gold', [q[i], q[(i + 1) % 4], q[(i + 1) % 4] - out * .7, q[i] - out * .7][::-1], uv=None)
def painting(m, name, state=0, off=0., foot=None, roll=0.):
    """One of them, hanging. state: of the picture, or None for only its frame. off: how far from the wall. foot: how high, seen from its middle, the panelling behind it
    ends: an oak panel stands on that and carries the painting. Without one the frame itself is that much deeper. roll: how crooked it hangs."""
    t = Mesh(); deep = off if foot is None else 0.; rails(t, name, deep, foot is None)
    if state is not None: canvas(t, name, state)
    c = np.array([0, 0, outer(name)[1]]); G = roty(roll); m.add(t, c - G @ c + [0, off, 0], R=G, collide=False)
    if foot is not None:
        a, b = (q + 2.6 for q in outer(name)); e = a + 1.
        def face(out, *P):  # the grain runs along the longer side, and whichever way its corners were named, it looks out
            P = np.array(P, float); n = np.cross(P[1] - P[0], P[2] - P[0]); P = P if n @ np.array(out, float) > 0 else P[::-1]; k = np.ptp(P, 0).argsort(); m.quad('oak', P, uv=P[:, [k[2], k[1]]] / 96)
        face((0, 1, 0), (a, off, foot), (-a, off, foot), (-a, off, b), (a, off, b)); y = off + 1.6
        for s in (-1, 1): face((s, 0, 0), (s * a, off, foot), (s * a, off, b), (s * a, 0, b), (s * a, 0, foot)); face((s, 0, 0), (s * e, 0, b), (s * e, y, b + .9), (s * e, y, b + 2.4), (s * e, 0, b + 2.4))
        for out, p, q in (((0, .5, -1), (0, b), (y, b + .9)), ((0, 1, 0), (y, b + .9), (y, b + 2.4)), ((0, 0, 1), (y, b + 2.4), (0, b + 2.4))): face(out, (e, *p), (-e, *p), (-e, *q), (e, *q))  # and a cap on top
def wrapped(m, name):
    "One that hasn't been hung yet: in sacking, tied with string, leaning against the wall. Stands on z=0, its back to y=0."
    a, b = (q + 1.5 for q in outer(name)); g = rng(len(name)); t = Mesh(); n, k = 8, 7; X, Z = np.r_[-a, np.linspace(3 - a, a - 3, n - 2), a], np.r_[0, np.linspace(3, 2 * b - 3, k - 2), 2 * b]; sag = np.array([[0 if i in (0, n - 1) or j in (0, k - 1) else g.uniform(-1.3, 1.) + (1.1 if i % 2 else -.4) for i in range(n)] for j in range(k)])
    F = np.array([[(x + g.uniform(-.6, .6) * (j not in (0, k - 1)), 7 + sag[j, i] - 2.6 * ((i in (0, n - 1)) + (j in (0, k - 1))), z) for i, x in enumerate(X)] for j, z in enumerate(Z)]); uv = lambda p: (p[0] / 40, -p[2] / 40)
    dx, dz = np.gradient(F, axis=1), np.gradient(F, axis=0); N = np.cross(dz, dx); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    for j in range(k - 1):
        for i in range(n - 1):
            q = [(j, i + 1), (j, i), (j + 1, i), (j + 1, i + 1)]; [t.tris('linen', [[F[q[o]] for o in T]], [[N[q[o]] for o in T]], [[uv(F[q[o]]) for o in T]]) for T in ((0, 1, 2), (0, 2, 3))]
    edge = [F[0, ::-1], F[:, 0], F[-1], F[::-1, -1]]
    for e in edge:
        for p, q in zip(e, e[1:]): t.quad('linen', [p, q, (q[0], 0, q[2]), (p[0], 0, p[2])][::-1], uv=None)
    for x in (-a * .42, a * .45): t.tube('hide', [(x, 0, -.4), (x, 4.6, -.4), *[(x + .3 * math.sin(z), 8.3 + .4 * math.sin(z * .3), z) for z in np.linspace(3, 2 * b - 3, 5)], (x, 4.6, 2 * b + .4), (x, 0, 2 * b + .4)], .42, 3)
    z = b * 1.05; t.tube('hide', [(-a - .4, 0, z), (-a - .4, 4.6, z), *[(x, 8.5 + .4 * math.sin(x * .3), z) for x in np.linspace(-a + 3, a - 3, 5)], (a + .4, 4.6, z), (a + .4, 0, z)], .42, 3); [t.tube('hide', [(-a * .42, 8.8, z), (-a * .42 + s * 3.4, 10, z + 1.6), (-a * .42 + s * 4.6, 8.7, z - 3)], .4, 3) for s in (-1, 1)]
    R = rotx(7.5); lean = 2 * b * math.sin(math.radians(7.5)); m.add(t, (0, lean + .4, .9), R=R, collide=False)  # what he bumps into is what he can point at: pichand_sack_


# ---------------------------------------------------------------- what is a thing of its own: the two canvases that change, and what he points at
def _one(name, state, aside):  # a second state is drawn a little to the side of its own middle and put down as much to the other: so the script can tell the two places apart (TM_Haunt.Same)
    def f(m): t = Mesh(); canvas(t, name, state); m.add(t, (aside, 0, 0))
    f.__name__ = f'pic_{name}{state}'; f.__doc__ = 'A canvas without its frame.'; return f
ASIDE = 6.
for _n in ('longtable', 'winterforest'): prop()(_one(_n, 0, 0.)); prop()(_one(_n, 1, ASIDE))
def _hand(name, high): f = lambda m: m.__setattr__('col', [bx((0, 7.2, 0), high)]); f.__name__ = name; f.__doc__ = 'What one points at. Nothing to see: the painting is drawn with the room.'; prop(hav='wood')(f)
_hand('pichand_wide', (55, 7, 42)); _hand('pichand_high', (42, 7, 55))
@prop(hav='cloth')
def pichand_sack_wide(m): "The same for one in sacking that leans on the wall, lying."; m.col = [bx((0, 11, 42), (54, 10, 41))]
@prop(hav='cloth')
def pichand_sack_high(m): "And for one that stands upright."; m.col = [bx((0, 12, 57), (43, 11, 56))]
OWN = set(REG) - _BEFORE
