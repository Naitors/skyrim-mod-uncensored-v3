"""The furniture of the castle, all in one style for the hall: oak with pegged joints, turned and carved legs, edges rubbed pale.
Same conventions as props.py: front faces +y, what hangs on a wall has its back at y=0, what stands stands on z=0."""
import math
import numpy as np
from shapely.geometry import Polygon
import meshlib as M, castle
from meshlib import Mesh, rotx, roty, rotz
from props import prop, R as REG, candle_on
from house_props import bx, rng, circ, ring, cloth, heightfield, I3, book_, bottle, cup

_BEFORE = set(REG)
DULL = .84      # flat faces are a little darker than the edges, which hands have rubbed


def seen(q, hide):
    "What is left of (corners, normals, places in the picture, shade) without what looks to the sides in hide (x X y Y z Z): what lies on something, stands against something, or is let into it."
    for h in hide if M.TOL else (): k = q[1].mean(1)[:, 'xyz'.index(h.lower())] * (1 if h.isupper() else -1) < .3; q = tuple(w[k] for w in q)
    return q
def front(m, t, c=(0, 0, 0), R=None, least=-.5):
    "Put t down where one only ever stands before it (+y): what looks away from there is left out. Things on a shelf, bottles in a rack."
    for mat, L in t.parts.items():
        for i, q in enumerate(L if M.TOL and mat not in M.EFFECT else ()): n = np.cross(q[0][:, 1] - q[0][:, 0], q[0][:, 2] - q[0][:, 0]); L[i] = tuple(w[n[:, 1] > least * np.linalg.norm(n, axis=1)] for w in q)
    m.add(t, c, R=R, collide=False)
def box(m, mat, c, size, bev=.8, R=None, dull=DULL, hide=''):
    "A block whose edges are worn pale. hide: sides nobody can see."
    t = Mesh(); t.box(mat, (0, 0, 0), size, 0 if M.TOL and min(size) < 2.3 else bev); P, N, U, C = t.get(mat); C[:12] *= dull; t.parts[mat] = [seen((P, N, U, C), hide)]; m.add(t, c, R=I3 if R is None else R, collide=False)
def raised(m, mat, x0, x1, z0, z1, y, out=1., b=1., dull=DULL):
    "The front of a drawer or a panel: a flat face at y + out, sloping back to y all round. Ten triangles that catch the light like carving."
    a, c = [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)], [(x1 - b, y + out, z0 + b), (x0 + b, y + out, z0 + b), (x0 + b, y + out, z1 - b), (x1 - b, y + out, z1 - b)]; t = Mesh(); T = np.array([[q[i] for i in o] for q in [c] + [[a[i], a[(i + 1) % 4], c[(i + 1) % 4], c[i]] for i in range(4)] for o in ((0, 1, 2), (0, 2, 3))], float); t.tris(mat, T); P, N, U, C = t.get(mat); C[:2] *= dull; t.parts[mat] = [(P, N, U, C)]; m.add(t, collide=False)
def beam(m, mat, a, b, w, t, bev=.8, up=(0, 0, 1), grow=0., dull=DULL, ends=None, hide=''):
    "A piece of wood from a to b, w across and t thick; the grain runs along it. ends: which of its ends shows ('a', 'b', 'ab' or ''). hide: sides nobody can see; y is across, z the way that is up for it."
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); x = (b - a) / L; y = np.cross(np.array(up, float), x)
    if np.linalg.norm(y) < 1e-3: y = np.cross((0, 1., 0), x)
    y /= np.linalg.norm(y); z = np.cross(x, y); t_ = Mesh(); bev = min(bev, w * .3, t * .3); uvo = (a[0] * .37 + a[1] * .73, a[1] * 1.3 + a[2], a[2] + a[0])
    fine = bev > M.TOL * 1.5 and min(w, t) >= 2.3
    if M.TOL and (ends is not None or fine and w < 20):  # a rail or a post: worn along its length, square at its ends, which are let into something
        h, p, q = L / 2 + grow, w / 2, t / 2; O = [(p, bev - q), (p, q - bev), (p - bev, q), (bev - p, q), (-p, q - bev), (-p, bev - q), (bev - p, -q), (p - bev, -q)] if fine else [(p, -q), (p, q), (-p, q), (-p, -q)]; n = len(O); f = lambda i: [(h, *O[i]), (h, *O[(i + 1) % n]), (-h, *O[(i + 1) % n]), (-h, *O[i])]; e = 'ab' if ends is None else ends
        Q = [f(i) for i in range(0, n, n // 4)] + [f(i) for i in range(1, n, 2) if fine]; T = [[k[a_] for a_ in o] for k in Q for o in ((0, 2, 1), (0, 3, 2))] + [[(h, *O[0]), (h, *O[i]), (h, *O[i + 1])] for i in range(1, n - 1) if 'b' in e] + [[(-h, *O[0]), (-h, *O[i + 1]), (-h, *O[i])] for i in range(1, n - 1) if 'a' in e]
        T = np.array(T, float); t_.tris(mat, T, UV=M.triplanar(T + np.array(uvo), M.MATS[mat][1])); P, N, U, C = t_.get(mat); C[:8] *= dull; t_.parts[mat] = [seen((P, N, U, C), hide)]; m.add(t_, (a + b) / 2, R=np.stack([x, y, z], 1), collide=False); return
    t_.box(mat, (0, 0, 0), (L + grow * 2, w, t), bev if fine or not M.TOL else 0, uvo=uvo); P, N, U, C = t_.get(mat); C[:12] *= dull; t_.parts[mat] = [seen((P, N, U, C), hide)]; m.add(t_, (a + b) / 2, R=np.stack([x, y, z], 1), collide=False)
def mould(m, mat, a, b, P, up=(0, 0, 1), ends='', dull=DULL, back=()):
    "A moulding from a to b that shows only the sides given: P goes round what one sees of its section, (across, up) as for beam, with the outside on its right. Narrow sides are worn edges. back: the corners of its section that lie against the wall, where its ends are seen."
    a, b = np.array(a, float), np.array(b, float); h = np.linalg.norm(b - a) / 2; x = (b - a) / h / 2; y = np.cross(np.array(up, float), x); y /= np.linalg.norm(y); z = np.cross(x, y); uvo = (a[0] * .37 + a[1] * .73, a[1] * 1.3 + a[2], a[2] + a[0]); n = len(P); Q = [*P, *back]; t = Mesh()
    T = [[k[i] for i in o] for p, q in zip(P, P[1:]) for k in ([(h, *p), (h, *q), (-h, *q), (-h, *p)],) for o in ((0, 2, 1), (0, 3, 2))] + [[(h, *Q[0]), (h, *Q[i]), (h, *Q[i + 1])] for i in range(1, len(Q) - 1) if 'b' in ends] + [[(-h, *Q[0]), (-h, *Q[i + 1]), (-h, *Q[i])] for i in range(1, len(Q) - 1) if 'a' in ends]
    T = np.array(T, float); t.tris(mat, T, UV=M.triplanar(T + np.array(uvo), M.MATS[mat][1])); C = t.get(mat)[3]; C[:2 * n - 2] *= np.repeat([dull if math.dist(p, q) > 2 else 1. for p, q in zip(P, P[1:])], 2).reshape(-1, *[1] * (C.ndim - 1)); t.parts[mat] = [(*t.get(mat)[:3], C)]; m.add(t, (a + b) / 2, R=np.stack([x, y, z], 1), collide=False)
def tassels(m, mat, P, L, r=1.):
    "A fringe: one thin tassel hanging from each point of P, widest at its foot."
    P = np.array(P, float).reshape(-1, 3); A = [np.array([math.cos(q) * r, math.sin(q) * r, -L]) for q in (.5, 2.6, 4.7)]; T = [[p, p + A[i], p + A[(i + 1) % 3]] for p in P for i in range(3)] + [[p + A[0], p + A[2], p + A[1]] for p in P]; m.tris(mat, np.array(T))
def finial(m, mat, c, s, k=1.):
    "The turned end of a pole that points to side s."
    m.lathe(mat, [(1 * k, 0), (4.4 * k, 2 * k), (4 * k, 6 * k), (0, 10 * k)], 7 if M.TOL else 10, c=c, R=roty(90 * s), caps=False)
def post(m, mat, x, y, z0, z1, w, bev=.8, ends=None): beam(m, mat, (x, y, z0), (x, y, z1), w, w, bev, up=(0, 1, 0), ends=ends)
def cut(m, mat, poly, t, c=(0, 0, 0), R=None, bev=0, dull=DULL, back=True):
    "A flat shape sawn from a board, t thick, standing in the xz plane; the edge follows the curve. back: whether anyone can see the side that looks to -y."
    from shell import triangles
    q = poly if isinstance(poly, Polygon) else Polygon([a for a, b in zip(poly, [None, *poly]) if b is None or math.dist(a, b) > 1e-6]); q = q.simplify(M.TOL * 1.5) if M.TOL else q; R = I3 if R is None else R; c = np.array(c, float); sc = M.MATS[mat][1]; v = mat.endswith('v')
    for p in (q.geoms if hasattr(q, 'geoms') else [q]):
        T = triangles(p, 1e5, False); F = np.stack([T[..., 0], np.full(T.shape[:2], t / 2), T[..., 1]], -1); g = np.cross(F[0, 1] - F[0, 0], F[0, 2] - F[0, 0])[1] > 0; F = F if g else F[:, ::-1]; B = F[:0] if M.TOL and not back else F[:, ::-1] * [1, -1, 1]; uv = lambda Q: Q[..., [0, 2]] / sc
        k = Mesh(); k.tris(mat, np.concatenate([F, B]), UV=np.concatenate([uv(F), uv(B)])); P, N, U, C = k.get(mat); C *= dull; k.parts[mat] = [(P, N, U, C)]
        out = p.exterior  # asked for once: it is another object every time
        for r in [out] + list(p.interiors):
            e = np.array(r.coords); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]) / sc; Q, W, NN = [], [], []; d = np.diff(e, axis=0); n = np.stack([d[:, 1], -d[:, 0]], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); n = n * (1 if r.is_ccw else -1) * (1 if r is out else -1)
            cl = np.allclose(e[0], e[-1]); m_ = len(n)
            for i in range(m_):
                pn, nn = n[i - 1] if cl or i else n[i], n[(i + 1) % m_]; na = n[i] if pn @ n[i] < .75 else (pn + n[i]); nb = n[i] if nn @ n[i] < .75 else (nn + n[i]); na, nb = (np.array([q_[0], 0, q_[1]]) / np.linalg.norm(q_) for q_ in (na, nb))
                a, b = e[i], e[i + 1]; f = [(a[0], t / 2, a[1]), (b[0], t / 2, b[1]), (b[0], -t / 2, b[1]), (a[0], -t / 2, a[1])]; u = [(l[i], 0), (l[i + 1], 0), (l[i + 1], t / sc), (l[i], t / sc)]; w = [na, nb, nb, na]
                g = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0])); o = ((0, 1, 2), (0, 2, 3)) if g @ na > 0 else ((0, 2, 1), (0, 3, 2))
                for j in o: Q.append([f[z] for z in j]); W.append([u[z] for z in j]); NN.append([w[z] for z in j])
            k.tris(mat, Q, NN, W)
        m.add(k, c, R=R, collide=False)
def peg(m, c, ax='y', r=.7, mat='oakdark'): m.lathe(mat, [(r, 0), (0, .5)], 4 if M.TOL else 5, c=c, caps=False, R={'y': rotx(-90), 'Y': rotx(90), 'x': roty(90), 'X': roty(-90), 'z': I3}[ax])
def turned(m, mat, x, y, z0, z1, r, n=14, bulb=1., top=True):
    "A turned leg between two square blocks, with a carved bulb. top: whether its upper end shows."
    h = z1 - z0; b = min(9., h * .16); [beam(m, mat, (x, y, z), (x, y, z + b), r * 2, r * 2, .7, up=(0, 1, 0), ends=e) for z, e in ((z0, 'b'), (z1 - b, 'ab' if top else ''))]; a, c = z0 + b, z1 - b; k = c - a
    P = [(.92, 0), (.55, .09), (.50, .16), (.98 * bulb, .32), (1.08 * bulb, .42), (.98 * bulb, .52), (.52, .66), (.78, .71), (.46, .77), (.44, .88), (.92, 1)]; P = [q for i, q in enumerate(P) if i not in (2, 9)] if M.TOL and r < 4 else P
    m.lathe(mat, [(r * p, a + q * k) for p, q in P], min(n, 10 if r >= 4 else 8), c=(x, y, 0), caps=False)
    for i in range(8 if r >= 4 else 0): t = i * math.pi / 4; q = Mesh(); q.lathe(mat, [(0, -1), (r * .26, 0), (0, 1)], 4); q.parts[mat] = [seen((P_ * [1, 1, k * .13], N_, U_, C_), 'x') for P_, N_, U_, C_ in q.parts[mat]]; m.add(q, (x + math.cos(t) * r * 1.0 * bulb, y + math.sin(t) * r * 1.0 * bulb, a + k * .42), R=rotz(math.degrees(t)), collide=False)
def boss(m, mat, c, r, ax='y', n=8, base=False):
    "A round knob on a face, or, with its base, on the end of a rail."
    m.lathe(mat, [(r, 0), (r * .9, r * .3), (0, r * .7)] if r < 2.5 and M.TOL else [(r, 0), (r, r * .18), (r * .6, r * .46), (0, r * .7)] if r < 4.5 else [(r, 0), (r, r * .18), (r * .7, r * .42), (r * .5, r * .34), (0, r * .7)], 10 if r >= 4.5 else n if r >= 2.5 else 6 if r > 1.5 else 5, c=c, caps=base or not M.TOL, R={'y': rotx(-90), 'Y': rotx(90), 'x': roty(90), 'X': roty(-90), 'z': I3}[ax])
def rect(m, mat, uv, w, h, c=(0, 0, 0), R=None, nx=1, nz=1, wave=0., two=False, seed=0, flat=False):
    "A picture w wide and h high, standing and looking along +y, taken from the piece uv=(u0, v0, u1, v1) of its sheet. Cloth waves a little."
    R = I3 if R is None else R; g = rng(seed); ph = g.uniform(0, 6, 3); xs, zs = np.linspace(-w / 2, w / 2, nx + 1), np.linspace(0, h, nz + 1); Y = lambda x, z: wave * (math.sin(x * .055 + ph[0]) + .5 * math.sin(x * .021 + ph[1])) * (1 - z / h * .8) if wave else 0.
    G = np.array([[(x, Y(x, z), z) for x in xs] for z in zs]); T, U = [], []
    for i in range(nz):
        for j in range(nx):
            q = [(i, j + 1), (i, j), (i + 1, j), (i + 1, j + 1)]; u = [(uv[2] + (uv[0] - uv[2]) * (1 - (k[1] / nx)), uv[3] + (uv[1] - uv[3]) * k[0] / nz) for k in q]; u = [(uv[0] + (uv[2] - uv[0]) * (1 - k[1] / nx), uv[3] + (uv[1] - uv[3]) * k[0] / nz) for k in q]
            for o in ((0, 1, 2), (0, 2, 3)): T.append([G[q[k]] for k in o]); U.append([u[k] for k in o])
    T, U = np.array(T, float), np.array(U, float); k = Mesh(); k.tris(mat, T, UV=U)
    if two: k.tris(mat, T[:, ::-1] - [0, .05, 0], UV=U[:, ::-1])
    m.add(k, c, R=R, collide=False)


# ---------------------------------------------------------------- tables, chairs, benches
def table_(m, L, W, z=52.3, legs=2, mat='oak', dark='oakdark', gilt=False):
    n = max(3, round(W / 24)); w = (W - 14) / n
    for i in range(n): beam(m, mat, (-L / 2 + 11.6, -W / 2 + 7 + w * (i + .5), z - 2.6), (L / 2 - 11.6, -W / 2 + 7 + w * (i + .5), z - 2.6), w - .5, 5.2, 1.1, ends='')
    for s in (-1, 1): beam(m, mat, (-L / 2, s * (W / 2 - 3.6), z - 2.6), (L / 2, s * (W / 2 - 3.6), z - 2.6), 7, 5.2, 1.3); beam(m, mat, (s * (L / 2 - 6.6), -W / 2 + 5.8, z - 2.6), (s * (L / 2 - 6.6), W / 2 - 5.8, z - 2.6), 12.6, 5.3, 1.3, ends=''); [peg(m, (s * (L / 2 - 6.6), -W / 2 + 7 + w * (i + .5), z - .05), 'z') for i in range(n)]
    xs = np.linspace(-L / 2 + 34, L / 2 - 34, legs)
    for x in xs:
        beam(m, dark, (x, -W / 2 + 8, 4), (x, W / 2 - 8, 4), 11, 8, 2); [turned(m, mat, x, s * (W / 2 - 22), 8, z - 11, 6.2, top=False) for s in (-1, 1)]; beam(m, dark, (x, -W / 2 + 10, z - 8), (x, W / 2 - 10, z - 8), 10, 6, 1.4, ends='ab', hide='z')
        for s in (-1, 1): cut(m, mat, [(0, 0), (15, 0), (13, -3), (8, -5), (4, -9), (2.4, -15), (0, -17)], 4, (x, s * (W / 2 - 16), z - 11), rotz(90) if s < 0 else rotz(-90)); boss(m, 'gold' if gilt else dark, (x, s * (W / 2 - 8), 4), 3.2, 'y' if s > 0 else 'Y'); peg(m, (x + 5.1, s * (W / 2 - 22), 13), 'x'); peg(m, (x - 5.1, s * (W / 2 - 22), 13), 'X')
    beam(m, dark, (xs[0] - 9, 0, 17), (xs[-1] + 9, 0, 17), 5, 9, 1.4); [box(m, mat, (x + s * 8.6, 0, 17), (3, 3, 13), 0 if M.TOL else .6) for x, s in ((xs[0], -1), (xs[-1], 1))]
    for s in (-1, 1):  # the frieze under the top, with a run of small arches cut in it
        a = [(-L / 2 + 20, 0), (L / 2 - 20, 0), (L / 2 - 20, -4)]; k = max(4, round((L - 40) / 26)); q = (L - 40) / k
        for i in range(k): x0 = L / 2 - 20 - q * i; a += [(x0 - 2, -9)] + [(x0 - 2 - (q - 4) * (1 - math.cos(t)) / 2, -9 + 5.5 * math.sin(t)) for t in np.linspace(0, math.pi, 5 if M.TOL else 7)] + [(x0 - q + 2, -9)]
        a += [(-L / 2 + 20, -4)]; cut(m, mat, Polygon(a).buffer(0), 2.4, (0, s * (W / 2 - 9), z - 5.4), rotz(90 - 90 * s))
    m.col = [bx((0, 0, z - 3), (L / 2, W / 2, 3))] + [bx((x, 0, z / 2 - 3), (8, W / 2 - 8, z / 2 - 3)) for x in xs] + [bx((0, 0, 17), (L / 2 - 34, 4, 5))]
@prop(floor=0, hav='wood')
def oak_long(m): "The long table, 372 by 100, top at 52.3."; table_(m, 372, 100, legs=3)
@prop(floor=0, hav='wood')
def oak_table(m): "A table for four, 150 by 84."; table_(m, 150, 84)
@prop(floor=0, hav='wood')
def oak_desk(m): "A narrow one to stand against something, 130 by 52."; table_(m, 130, 52)


def seatback(m, w, z0, z1, y, mat='oak', dark='oakdark', crest='candle', lean=.09):
    "The back of a chair: two posts, a panel with folds in it, a cresting rail."
    R = rotx(math.degrees(lean)); at = lambda x, z: np.array([x, y - (z - z0) * lean, z])
    for s in (-1, 1): beam(m, mat, at(s * (w / 2 - 2.4), 0), at(s * (w / 2 - 2.4), z1), 4.8, 4.8, .9, up=(0, 1, 0), ends='b'); m.lathe(dark, [(1.6, 0), (2.8, 1.4), (1.4, 3), (2.6, 5.6), (.01, 8.4)], 8, c=at(s * (w / 2 - 2.4), z1 - .4), caps=False)
    for z, t in ((z0 + 9, 5), (z1 - 9, 7)): beam(m, mat, at(-w / 2 + 4, z), at(w / 2 - 4, z), 3.4, t, .7, ends=''); [peg(m, at(s * (w / 2 - 2.4), z) + [0, 2.5, 0], 'y', .6) for s in (-1, 1)]
    h = z1 - 13 - (z0 + 11.5); n = max(1, round((w - 10) / 22)); q = (w - 9.6) / n
    for i in range(n): x = -w / 2 + 4.8 + q * (i + .5); k = Mesh(); k.quad('fold', [(q / 2, 1.1, 0), (-q / 2, 1.1, 0), (-q / 2, 1.1, h), (q / 2, 1.1, h)], uv=((.25, 1), (0, 1), (0, 0), (.25, 0))); k.quad('fold', [(-q / 2, -1.1, 0), (q / 2, -1.1, 0), (q / 2, -1.1, h), (-q / 2, -1.1, h)], uv=((0, 1), (.25, 1), (.25, 0), (0, 0))); m.add(k, at(x, z0 + 11.5), R=R, collide=False)
    c = [(-w / 2 + 4, 0), (w / 2 - 4, 0), (w / 2 - 4, 4)] + [(x, 4 + 9 * math.cos(x / (w / 2 - 4) * math.pi / 2) ** .7 + 1.4 * math.cos(x * .9)) for x in np.linspace(w / 2 - 5, -w / 2 + 5, 17)] + [(-w / 2 + 4, 4)]; cut(m, mat, Polygon(c).buffer(0), 3.2, at(0, z1 - 6), R); boss(m, 'gold', at(0, z1 + .5) + [0, 1.6, 0], 3.4)
def chair_(m, w, d, back, arms, cushion='sea', mat='oak', dark='oakdark'):
    z = 31.5
    for s in (-1, 1): turned(m, mat, s * (w / 2 - 3), d - 4, 0, z - 1.8 if not arms else 50, 3.1, 10, top=False); beam(m, mat, (s * (w / 2 - 3), 5, 0), (s * (w / 2 - 3), 5, z), 4.8, 4.8, .8, up=(0, 1, 0), ends=''); beam(m, dark, (s * (w / 2 - 3), 5, 9), (s * (w / 2 - 3), d - 4, 9), 2.4, 3.6, .6, ends='')
    beam(m, dark, (-w / 2 + 3, d * .5, 9), (w / 2 - 3, d * .5, 9), 2.4, 3.6, .6, ends='')
    for a, b in (((-w / 2 + 2, d - 4), (w / 2 - 2, d - 4)), ((-w / 2 + 2, 5), (w / 2 - 2, 5)), ((-w / 2 + 3, 5), (-w / 2 + 3, d - 4)), ((w / 2 - 3, 5), (w / 2 - 3, d - 4))): beam(m, mat, (*a, z - 5), (*b, z - 5), 3, 7, .6, ends='')
    for s in (-1, 1): peg(m, (s * (w / 2 - 3), d - 4 + 3.2, z - 5), 'y', .6); peg(m, (s * (w / 2 - 3) + s * 3.2, d - 4, z - 5), 'x' if s > 0 else 'X', .6)
    box(m, mat, (0, d / 2 + .4, z - .6), (w - 1, d - 2, 2.4), .8, hide='z'); pad(m, cushion, (0, d / 2 + 1.5, z + .4), (w - 8, d - 9, 4.2)); seatback(m, w, z, back, 5, mat, dark)
    if arms:
        for s in (-1, 1):
            q = [(4, 0), (d - 1, 0), (d + 3, -1), (d + 4.6, -4), (d + 2.4, -6.4), (d, -5), (d - 3, -4), (d * .5, -2.6), (4, -4)]; cut(m, mat, q, 5.2, (s * (w / 2 - 3), 0, 54), rotz(90)); boss(m, 'gold', (s * (w / 2 - 3) + s * 2.6, d + 1.6, 50.6), 2.2, 'x' if s > 0 else 'X')
    m.col = [bx((0, d / 2 + 1, z / 2), (w / 2, d / 2, z / 2)), bx((0, 3, (z + back) / 2), (w / 2, 4, (back - z) / 2))]
def pad(m, mat, c, size, k=.35, cord=True):
    "A cushion: fat in the middle, with a cord round it."
    a, b, h = size[0] / 2, size[1] / 2, size[2]; g_ = np.array((-1, -.8, 0, .8, 1) if M.TOL else np.linspace(-1, 1, 5 if min(size[:2]) < 36 else 7)); f = lambda x, y: h * (max(0, 1 - (abs(x) / a) ** 6) * max(0, 1 - (abs(y) / b) ** 6)) ** k; t = Mesh(); heightfield(t, mat, g_ * a, g_ * b, f); P, N, U, C = t.get(mat); e = .5; V = P.reshape(-1, 3)
    gx, gy = (np.array([(f(x + dx * e, y + dy * e) - f(x - dx * e, y - dy * e)) / (2 * e) for x, y, _ in V]) for dx, dy in ((1, 0), (0, 1))); nn = np.stack([-np.clip(gx, -2, 2), -np.clip(gy, -2, 2), np.ones(len(V))], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); t.parts[mat] = [(P, nn.reshape(-1, 3, 3), U, C)]; m.add(t, c, collide=False)
    if cord: m.tube('gold' if mat in ('velvet', 'sea', 'plum') else mat, [(c[0] + x, c[1] + y, c[2] + .5) for x, y in ((-a, -b), (0, -b - .4), (a, -b), (a + .4, 0), (a, b), (0, b + .4), (-a, b), (-a - .4, 0))], .6, 3 if M.TOL else 4, closed=True)
@prop(floor=0, hav='wood')
def oak_chair(m): "A chair for the long table. Seat at 34."; chair_(m, 34, 32, 84, False)
@prop(floor=0, hav='wood')
def oak_armchair(m): "The one at the head, and the ones by the fire."; chair_(m, 44, 38, 98, True, 'velvet')
@prop(floor=0, hav='wood')
def oak_settle(m):
    "A settle for the fireside, 140 wide, seat at 34, with a chest under it."
    w, d = 140, 40
    for i in range(5): x = -w / 2 + 14 + i * 28; k = Mesh(); k.quad('fold', [(12.5, 0, 0), (-12.5, 0, 0), (-12.5, 0, 19), (12.5, 0, 19)], uv=((.25, 1), (0, 1), (0, 0), (.25, 0))); m.add(k, (x, d - 1.2, 6), collide=False)
    beam(m, 'oak', (-w / 2, d - 2, 3), (w / 2, d - 2, 3), 4, 6, .8, ends=''); beam(m, 'oak', (-w / 2, d - 2, 28), (w / 2, d - 2, 28), 4, 5, .8, ends=''); [beam(m, 'oak', (-w / 2 + i * 28, d - 2, 0), (-w / 2 + i * 28, d - 2, 30), 3.4, 4.2, .7, up=(0, 1, 0), ends='') for i in range(6)]
    beam(m, 'oak', (-w / 2, d / 2 + 2, 31), (w / 2, d / 2 + 2, 31), d - 2, 3, 1, ends=''); [pad(m, 'velvet', (x, d / 2 + 2, 32.2), (62, d - 8, 4.4)) for x in (-33, 33)]
    for i in range(5): x = -w / 2 + 14 + i * 28; k = Mesh(); k.quad('fold', [(12.5, 0, 0), (-12.5, 0, 0), (-12.5, 0, 62), (12.5, 0, 62)], uv=((.5, 1), (.25, 1), (.25, 0), (.5, 0))); k.quad('fold', [(-12.5, -3, 0), (12.5, -3, 0), (12.5, -3, 62), (-12.5, -3, 62)], uv=((.25, 1), (.5, 1), (.5, 0), (.25, 0))); m.add(k, (x, 4.4, 41), collide=False)
    for z, t in ((38, 6), (106, 7)): beam(m, 'oak', (-w / 2, 3, z), (w / 2, 3, z), 5, t, .9, ends='')
    [beam(m, 'oak', (-w / 2 + i * 28, 3, 0), (-w / 2 + i * 28, 3, 108), 4, 5, .8, up=(0, 1, 0), ends='') for i in range(6)]; c = [(-w / 2, 0), (w / 2, 0)] + [(x, 3 + 13 * math.cos(x / w * math.pi) ** 1.5 + 1.6 * math.cos(x * .45)) for x in np.linspace(w / 2, -w / 2, 41)]; cut(m, 'oak', Polygon(c).buffer(0), 3.4, (0, 3, 109)); boss(m, 'gold', (0, 4.8, 116), 5); [boss(m, 'oakdark', (s * 34, 4.8, 113), 3.4) for s in (-1, 1)]
    for s in (-1, 1): q = [(0, 0), (d, 0), (d, 32), (d - 3, 44), (d + 1, 52), (d - 4, 56), (d * .6, 52), (10, 60), (8, 82), (0, 108)]; cut(m, 'oakv', q, 4.4, (s * (w / 2 + 1.5), 0, 0), rotz(90)); peg(m, (s * (w / 2 + 3.7), d - 6, 28), 'x' if s > 0 else 'X')
    m.col = [bx((0, d / 2, 17), (w / 2 + 3, d / 2, 17)), bx((0, 3, 74), (w / 2 + 3, 4, 40))] + [bx((s * (w / 2 + 1.5), d / 2, 43), (2.5, d / 2, 11)) for s in (-1, 1)]
@prop(floor=0, hav='wood')
def oak_bench(m):
    "A bench, 120 long, seat at 32."
    beam(m, 'oak', (-60, 0, 30), (60, 0, 30), 24, 4, 1.4)
    for s in (-1, 1): q = [(-11, 0), (-6, 0), (-4, 5), (0, 8), (4, 5), (6, 0), (11, 0), (9, 14), (11, 28), (-11, 28), (-9, 14)]; cut(m, 'oakv', q, 4, (s * 46, 0, 0), rotz(90)); boss(m, 'oakdark', (s * 48, 0, 17), 3, 'x' if s > 0 else 'X'); peg(m, (s * 46, 6, 31.8), 'z'); peg(m, (s * 46, -6, 31.8), 'z')
    beam(m, 'oakdark', (-52, 0, 20), (52, 0, 20), 3, 6, .8); m.col = [bx((0, 0, 16), (60, 12, 16))]
@prop(floor=0, hav='wood')
def oak_stool(m):
    m.lathe('oak', [(13, 0), (14, 1), (14, 3), (12.6, 4), (.01, 4)], 16, c=(0, 0, 29)); pad(m, 'velvet', (0, 0, 32.6), (19, 19, 3.4))
    for i in range(3): a = i * 2.094 + .5; beam(m, 'oakv', (math.cos(a) * 13, math.sin(a) * 13, 0), (math.cos(a) * 8, math.sin(a) * 8, 30), 3.4, 3.4, .8, up=(0, 1, .1), ends='')
    ring(m, 'oakdark', 10.6, 1., 12, n=12); m.col = [bx((0, 0, 17), (13, 13, 17))]
@prop(floor=0, hav='wood')
def oak_side(m):
    "A small round table on one turned leg."
    m.lathe('oak', [(17, 0), (18, 1.2), (18, 2.8), (16.6, 3.8), (.01, 3.8)], 20, c=(0, 0, 42)); m.lathe('oakv', [(4, 6), (5.6, 9), (3, 13), (3.4, 18), (6.4, 25), (3.2, 32), (3, 36), (7, 42)], 10, caps=False)
    for i in range(3): a = i * 2.094; q = [(0, 14), (4, 13), (10, 8), (16, 2), (19, 1.6), (19, 0), (13, 0), (8, 4), (3, 7), (0, 7)]; cut(m, 'oak', q, 3.4, (0, 0, 0), rotz(math.degrees(a)))
    m.col = [bx((0, 0, 23), (13, 13, 23))]
@prop(floor=0, hav='wood')
def footstool(m): [turned(m, 'oak', x, y, 0, 11, 2.6, 8, top=False) for x in (-13, 13) for y in (-8, 8)]; box(m, 'oak', (0, 0, 12), (34, 24, 3), .8); pad(m, 'rug_fire', (0, 0, 13.4), (31, 21, 5)); m.col = [bx((0, 0, 8), (17, 12, 8))]
@prop(floor=0, hav='wood')
def throne(m):
    "The seat on the dais: oak on a stone foot, a fur over it, two carved stags' heads for arms, a tall back with a crown of points."
    box(m, 'dressed', (0, 40, 5), (112, 84, 10), 2.5); box(m, 'dressed', (0, 78, 3), (84, 22, 6), 2)
    w, d, z = 72, 50, 46
    for s in (-1, 1): post(m, 'oak', s * 33, 12, 10, 190, 9, 1.6, ends='b'); turned(m, 'oak', s * 33, 58, 10, 68, 5.4, top=False); q = [(8, 0), (56, 0), (62, 3), (66, 1), (65, -6), (58, -9), (40, -7), (8, -10)]; cut(m, 'oak', q, 8, (s * 33, 4, 74), rotz(90)); boss(m, 'gold', (s * 37, 64, 70), 4, 'x' if s > 0 else 'X'); cut(m, 'oakv', [(0, 0), (44, 0), (44, 10), (36, 16), (22, 34), (0, 44)], 3, (s * 33, 14, 22), rotz(90))
    box(m, 'oak', (0, 36, 27), (62, 46, 34), 1.4); box(m, 'oak', (0, 36, z - 2), (70, 52, 4), 1.4); pad(m, 'velvet', (0, 37, z), (56, 44, 6)); k = Mesh(); [k.quad('fold', [(10, 0, 0), (-10, 0, 0), (-10, 0, 24), (10, 0, 24)], uv=((.25, 1), (0, 1), (0, 0), (.25, 0))) or None for _ in (0,)]; [m.add(k, (x, 59.4, 14), collide=False) for x in (-20, 0, 20)]
    for i in range(3): x = -20 + i * 20; k = Mesh(); k.quad('fold', [(9.6, 0, 0), (-9.6, 0, 0), (-9.6, 0, 100), (9.6, 0, 100)], uv=((.25, 1), (0, 1), (0, 0), (.25, 0))); m.add(k, (x, 16.2, 62), collide=False)
    box(m, 'oak', (0, 12, 112), (62, 7, 106), 1); beam(m, 'oak', (-30, 15, 58), (30, 15, 58), 5, 8, 1, ends=''); beam(m, 'oak', (-30, 15, 166), (30, 15, 166), 5, 10, 1.4, ends='')
    c = [(-38, 0), (38, 0), (38, 10)]; T = [(30, 26), (24, 12), (16, 38), (9, 18), (0, 54), (-9, 18), (-16, 38), (-24, 12), (-30, 26)]; cut(m, 'oak', Polygon(c + T + [(-38, 10)]).buffer(0), 6, (0, 12, 172)); [boss(m, 'gold', (x, 15, 172 + q), r) for x, q, r in ((0, 24, 8), (-16, 18, 4), (16, 18, 4))]; [m.lathe('gold', [(1, 0), (3.4, 2), (3.6, 5), (1.6, 8), (.01, 11)], 10, c=(x, 12, 170 + q)) for x, q in ((0, 54), (-16, 38), (16, 38), (-30, 26), (30, 26))]
    for s in (-1, 1): m.lathe('gold', [(5, 0), (6.4, 2), (3, 5), (6, 10), (.01, 17)], 12, c=(s * 33, 12, 190)); [m.tube('bone', [(s * 33 + s * a * 2, 66, 76), (s * 33 + s * (4 + a * 5), 62 - a * 4, 84 + a * 2), (s * 33 + s * (3 + a * 6), 56 - a * 6, 92 + a * 3)], [1.3, 1, .3], 6) for a in (0, 1, 2)]
    cloth(m, 'fleece', [[(x, 17 + (0 if v < 4 else (v - 4) * 9.4) + math.sin(x * .2 + v) * .5, (132 - v * 20 if v < 4 else 54 - (v - 4) * .2 - (8 if v > 8 else 0))) for x in np.linspace(-24, 24, 9)] for v in range(9)]); m.col = [bx((0, 40, 5), (56, 42, 5)), bx((0, 34, 28), (38, 28, 18)), bx((0, 12, 110), (38, 6, 80))] + [bx((s * 33, 38, 60), (5, 26, 16)) for s in (-1, 1)]


# ---------------------------------------------------------------- books and thinking
def books(m, x0, x1, y, z, h, seed, d=11., fill=.93, back=False):
    "A row of books standing on a shelf, their backs to +y; some lean, some lie."
    g = rng(seed); x = x0; row = []
    while x < x1 - 2:
        if g.random() > fill:
            x += g.uniform(3, 9)
            if g.random() < .5 and x + 13 < x1:
                zz = z
                for _ in range(g.integers(1, 4)): t = g.uniform(1.6, 3.2); k = int(g.integers(0, 16)); bk(m, x + 6.5, y - d * .5, zz, 12.5, d * .9, t, k, lie=True, back=back); zz += t
                x += 14
            continue
        w, hh = g.uniform(1.8, 4.6), h * g.uniform(.66, .95); k = int(g.integers(0, 16))
        if x + w > x1: break
        row.append((x + w / 2, y - d / 2 - g.uniform(0, 1.2), w - .15, d * g.uniform(.82, 1), hh, k)); x += w
    for i, (a, b, w, e, hh, k) in enumerate(row):
        next_ = lambda j: 0 <= j < len(row) and abs(row[j][0] - a) < (row[j][2] + w) / 2 + .4 and row[j][4] > hh - .6 and row[j][1] + row[j][3] / 2 > b + e / 2 - .5
        bk(m, a, b, z, w, e, hh, k, sides=(not next_(i - 1), not next_(i + 1)), top=z + hh < 128, back=back)
def bk(m, x, y, z, w, d, h, k, lie=False, sides=(True, True), top=True, back=False):
    "One book. top: whether anyone is tall enough to look down on it. back: whether the pages can be seen from behind."
    u0, v0 = (k % 8) / 8, (k // 8) / 2; e = .004; a, b, c, t = x - w / 2, x + w / 2, y + d / 2, y - d / 2; F = [(b, c, z), (a, c, z), (a, c, z + h), (b, c, z + h)]; uv = ((u0 + .125 - e, v0 + .5 - e), (u0 + e, v0 + .5 - e), (u0 + e, v0 + e), (u0 + .125 - e, v0 + e))
    if lie: uv = ((u0 + e, v0 + .5 - e), (u0 + e, v0 + e), (u0 + .125 - e, v0 + e), (u0 + .125 - e, v0 + .5 - e))
    m.quad('spines', F, uv=uv); s = (u0 + .05, v0 + .03); f = [(u0 + .03, v0 + .02), (u0 + .06, v0 + .02), (u0 + .06, v0 + .04), (u0 + .03, v0 + .04)]
    if sides[0]: m.quad('spines', [(a, c, z), (a, t, z), (a, t, z + h), (a, c, z + h)], uv=f)
    if sides[1]: m.quad('spines', [(b, t, z), (b, c, z), (b, c, z + h), (b, t, z + h)], uv=f)
    if back: m.quad('parch', [(a, t, z), (b, t, z), (b, t, z + h), (a, t, z + h)], uv=((0, 0), (.1, 0), (.1, .1), (0, .1)))
    if lie or top or not M.TOL: m.quad('spines' if lie else 'parch', [(b, c, z + h), (a, c, z + h), (a, t, z + h), (b, t, z + h)], uv=f if lie else ((0, 0), (.1, 0), (.1, .1), (0, .1)))
def case(m, w, h, d, seed, shelves, back=True, mat='oak', dark='oakdark', crown=True, stuff=True):
    for s in (-1, 1): beam(m, mat, (s * (w / 2 - 2), d / 2, 0), (s * (w / 2 - 2), d / 2, h), d, 4, .9, up=(1, 0, 0), ends=''); [peg(m, (s * w / 2, d * .5 + q, 10), 'x' if s > 0 else 'X') for q in (-5, 5)]; k = Mesh(); k.quad('fold', [(d * .36, 0, 0), (-d * .36, 0, 0), (-d * .36, 0, h * .8), (d * .36, 0, h * .8)], uv=((.25, 1), (0, 1), (0, 0), (.25, 0))); m.add(k, (s * (w / 2 + .15), d / 2, h * .1), R=rotz(-90 * s), collide=False)
    if back: m.box(dark, (0, 1, h / 2), (w - 6, 2, h - 4), 0, faces='yY')
    beam(m, mat, (-w / 2, d / 2 + 1, 4), (w / 2, d / 2 + 1, 4), d + 3, 8, 1.4); zs = np.linspace(8, h - 6, shelves + 1); g = rng(seed)
    for i, z in enumerate(zs[:-1]):
        if i: beam(m, mat, (-w / 2 + 3, d / 2, z - 1.2), (w / 2 - 3, d / 2, z - 1.2), d - 1, 2.6, .5, ends='', hide='y'); [peg(m, (s * (w / 2 - 6), d - .6, z - 1.2), 'y', .5) for s in (-1, 1)]
        gap = zs[i + 1] - z - 3
        if stuff: books(m, -w / 2 + 5, w / 2 - 5, d - 2, z + .1, gap, seed * 31 + i, d=min(12, d - 4))
    beam(m, mat, (-w / 2 - 1, d / 2 + 1, h - 2), (w / 2 + 1, d / 2 + 1, h - 2), d + 3, 6, 1.4)
    if crown: c = [(-w / 2 - 1, 0), (w / 2 + 1, 0), (w / 2 + 1, 5)] + [(x, 6 + 12 * math.cos(x / (w + 2) * math.pi) ** 2 + 1.5 * math.cos(x * .5)) for x in np.linspace(w / 2, -w / 2, 13 if M.TOL else 25)] + [(-w / 2 - 1, 5)]; cut(m, mat, Polygon(c).buffer(0), 3, (0, d - 1, h)); boss(m, 'gold', (0, d + .5, h + 9), 4.4)
    m.col = [bx((0, d / 2, h / 2), (w / 2, d / 2 + 1, h / 2))]
@prop(floor=0, hav='wood')
def bookcase(m): "Tall bookcase, 126 wide, 214 high."; case(m, 126, 214, 24, 3, 6)
@prop(floor=0, hav='wood')
def bookcase_b(m): "Another."; case(m, 126, 214, 24, 8, 6)
@prop(floor=0, hav='wood')
def bookcase_low(m): "A low one, 126 by 92, that things can stand on."; case(m, 126, 92, 24, 15, 2, crown=False)
@prop(floor=0, hav='wood')
def ladder(m):
    "A library ladder leaning back against its shelves."
    for s in (-1, 1): beam(m, 'oak', (s * 14, 42, 0), (s * 11, 4, 176), 4.4, 3.2, .7, up=(1, 0, 0))
    for i in range(8): t = (i + .7) / 8.4; beam(m, 'oak', (-13.4 + t * 3, 42 - 38 * t, 176 * t), (13.4 - t * 3, 42 - 38 * t, 176 * t), 7, 2.2, .5, up=(0, 0, 1))
    m.col = [bx((0, 24, 60), (16, 20, 60))]
@prop(floor=0, hav='wood')
def readdesk(m):
    "A sloping desk with a great book open on it, two candles and a pen."
    table_(m, 96, 54, z=50); k = rotx(16); t = Mesh(); box(t, 'oak', (0, 0, 0), (58, 36, 3), .8); [t.box('parch', (s * 13, 0, 2.6), (25, 30, 2.4), .8, R=roty(s * 5)) for s in (-1, 1)]; t.box('velvet', (0, 0, 1.5), (54, 33, .8), .2); [t.box('char', (s * 13 + x * 0, 11 - i * 3.1, 4.0), (19, .6, .1), 0, R=roty(s * 5), faces='Z') for s in (-1, 1) for i in range(8) for x in (0,)]; m.add(t, (0, -2, 58), R=k, collide=False); box(m, 'oak', (0, -14, 55), (58, 3, 9), .6)
    bk(m, 38, -12, 50, 12, 15, 3, 5, True); bk(m, 38, -12, 53, 11, 14, 2.4, 9, True); m.lathe('jet', [(3, 0), (3.4, 1.4), (3, 4), (1.6, 5)], 10, c=(-37, 8, 50)); m.tube('linen', [(-37, 8, 53), (-39, 5, 60), (-42, 1, 67)], [.3, .9, .1], 4)
@prop(floor=0, hav='wood')
def armillary(m):
    "The heavens in brass rings, on a turned stand, 130 high."
    m.lathe('oakv', [(16, 0), (17, 2), (16, 5), (6, 9), (4, 14), (6.6, 24), (4, 36), (3.4, 52), (7, 56), (7, 60), (3, 62)], 12); c = (0, 0, 92)
    for i, (r, a, b) in enumerate(((29, 0, 0), (28, 90, 0), (27, 66, 20), (25, 0, 70), (22, 40, -30), (18, 100, 45))): P = np.array(circ(r, 30 if i < 3 else 24)) @ (rotx(a) @ roty(b)).T + c; m.tube('fgold', P, .95 if i < 3 else .65, 4, closed=True)
    m.tube('gold', [(0, 0, 60), (0, 0, 124)], .8, 6); m.lathe('sea', [(.01, -7), (4, -5.8), (6.4, -3), (7, 0), (6.4, 3), (4, 5.8), (.01, 7)], 16, c=c); [m.lathe(k, [(.01, -r), (r * .8, -r * .6), (r, 0), (r * .8, r * .6), (.01, r)], 8, c=np.array(c) + q) for k, r, q in (('gold', 2.6, (14, 6, 9)), ('pearl', 1.8, (-10, 12, -6)), ('fgarnet', 1.6, (4, -19, 4)))]; m.col = [bx((0, 0, 60), (15, 15, 60))]


# ---------------------------------------------------------------- the map table, music
@prop(floor=0, hav='wood')
def maptable(m):
    "A broad table with the coast painted on it, small ships and markers standing about, a pair of dividers, rolled charts."
    table_(m, 190, 132, z=52.3, legs=2); m.box('oakdark', (0, 0, 52.9), (166, 112, 1.2), .3); m.quad('map', [(80, 54, 53.7), (-80, 54, 53.7), (-80, -54, 53.7), (80, -54, 53.7)], uv=((0, 0), (1, 0), (1, 1), (0, 1))[::1]); g = rng(3)
    for x, y, a in ((-40, -30, 20), (20, -38, -30), (54, -24, 60)): t = Mesh(); t.lathe('walnut', [(.01, 0), (2.4, .4), (3, 2), (3.2, 3)], 8); P, N, U, C = t.get('walnut'); t.parts['walnut'] = [(P * [2.2, .8, 1], N, U, C)]; t.tube('walnut', [(0, 0, 2), (0, 0, 13)], .3, 5); cloth(t, 'linen', [[(-3.4 + 6.8 * i / 3, .8 * math.sin(i), 4 + z * 3.4) for i in range(4)] for z in range(3)]); m.add(t, (x, y, 53.7), a, collide=False)
    for i in range(9): x, y = g.uniform(-60, 62), g.uniform(2, 44); c = ('velvet', 'sea', 'gold')[i % 3]; m.lathe('walnut', [(1.5, 0), (1.5, .6), (.4, 1), (.3, 9)], 6, c=(x, y, 53.7)); m.tris(c, [[(x, y, 62.5), (x + 5, y + .6, 60.8), (x, y, 59)], [(x, y, 59), (x + 5, y + .6, 60.8), (x, y, 62.5)]])
    m.tube('fgold', [(30, 20, 54), (33, 24, 66), (40, 26, 54)], .5, 5); [m.tube('parch', [(-84, -46 + i * 4.6, 54.4 + 1.2), (-52, -52 + i * 4.8, 55.6)], 2.2, 10) for i in range(3)]
@prop(floor=0, hav='wood')
def chartchest(m):
    "Drawers for charts, with rolls in a rack on top. 110 by 40 by 60."
    for i in range(5): raised(m, 'oak', -50, 50, 3.8 + i * 10.4, 14.2 + i * 10.4, 39, 1., 1.); [m.tube('gold', [(x - 5, 40.6, 9 + i * 10.4 + 1), (x - 4, 43, 9 + i * 10.4 - 1.4), (x + 4, 43, 9 + i * 10.4 - 1.4), (x + 5, 40.6, 9 + i * 10.4 + 1)], .5, 3) for x in (-26, 26)]
    for s in (-1, 1): beam(m, 'oak', (s * 53, 20, 0), (s * 53, 20, 58), 42, 6, 1, up=(1, 0, 0))
    beam(m, 'oak', (-57, 20, 59), (57, 20, 59), 44, 4, 1.2); g = rng(6)
    for i in range(11): x = -44 + i * 8.8; r = g.uniform(1.8, 3); m.tube('parch', [(x, 6, 61 + r), (x + g.uniform(-3, 3), 36, 61 + r)], r, 7)
    for i in range(5): m.tube('parch', [(-30 + i * 14, 7, 67), (-30 + i * 14 + g.uniform(-3, 3), 34, 67)], 2.3, 7)
    m.col = [bx((0, 20, 31), (57, 22, 31))]
@prop(floor=0, hav='wood')
def harp(m):
    "A great harp, 168 high: oak, gilded, with a stag's head at the end of the neck."
    q = [(-34, 0), (-20, 0), (-14, 14), (22, 122), (30, 138), (20, 148), (8, 130)]; cut(m, 'oakv', Polygon(q).buffer(-1).buffer(1), 13); cut(m, 'oakv', [(-24, 6), (-19, 6), (22, 126), (17, 128)], 15)
    N = [(18 - i * 4.6, 146 + 12 * math.sin(i * .30) - i * .8) for i in range(16)]; cut(m, 'oak', Polygon(N + [(x, z - 8 - 2 * math.sin(i * .3)) for i, (x, z) in list(enumerate(N))[::-1]]).buffer(0), 6); e = N[-1]
    m.tube('oakv', [(e[0] + 2, 0, e[1] - 4), (e[0] - 5, 0, 104), (e[0] - 3, 0, 60), (-34, 0, 6)], [4, 5, 5.4, 6], 10); [m.lathe('gold', [(5.4, 0), (6.4, 1), (6.4, 3), (5.4, 4)], 12, c=(e[0] - 4.4 + d, 0, z), caps=False) for z, d in ((104, 0), (62, 1))]
    for i in range(20): t = (i + 1) / 21; a = (-20 + 42 * t, 14 + 110 * t); j = int((1 - t) * 14.9); m.tube('fgold' if i % 7 == 0 else 'linen', [(a[0], 0, a[1]), (N[j][0], 0, N[j][1] - 5)], .18, 3)
    boss(m, 'gold', (e[0] - 2, 3.2, e[1] - 4), 5); [m.tube('gold', [(e[0] - 5, 0, e[1]), (e[0] - 12, s * 6, e[1] + 12), (e[0] - 9, s * 10, e[1] + 24)], [1.2, .9, .3], 6) for s in (-1, 1)]; box(m, 'oakdark', (-24, 0, 2), (34, 26, 5), 1.2); m.col = [bx((-6, 0, 80), (32, 10, 80))]
def lute_(m, c, R=None, mat='walnut'):
    t = Mesh(); t.sdf(mat, lambda p: np.maximum(np.linalg.norm(p * [1 / 13., 1 / 9., 1 / 17.] * [1, 1, 1 + 0 * 1.], axis=-1) - 1, p[..., 1] - 0) * 6, (-15, -11, -19), (15, 3, 21), 1.8); t.box('oak', (0, .5, 0), (24, .7, 30), .2); t.lathe('char', [(3.6, 0), (3.6, .2), (.01, .2)], 12, c=(0, .8, 4), R=rotx(-90)); beam(t, 'oakv', (0, 0, 14), (0, 0, 46), 3.6, 2.4, .6, up=(0, 1, 0)); beam(t, 'oakdark', (0, 0, 45), (0, -9, 52), 5, 2, .5, up=(0, 1, 0)); [t.tube('fgold', [(-1.4 + i * .56, 1.4, -10), (-1.2 + i * .48, 1.8, 46)], .1, 3) for i in range(6)]; t.box('oakdark', (0, 1.2, -10), (9, 1, 1.6), .2); m.add(t, c, R=R, collide=False)
@prop(floor=0, hav='wood')
def lutestand(m):
    "A lute leaning in its stand."
    for s in (-1, 1): beam(m, 'oak', (s * 11, 9, 0), (s * 8, -4, 38), 2.4, 2.4, .5, up=(1, 0, 0)); beam(m, 'oak', (s * 10, 6, 11), (s * 10, 16, 13), 2.2, 2.2, .5)
    beam(m, 'oak', (-10, 2, 22), (10, 2, 22), 2.4, 2.4, .5); beam(m, 'oak', (0, -18, 0), (0, -4, 36), 2.4, 2.4, .5, up=(1, 0, 0)); lute_(m, (0, 9, 32), rotx(14)); m.col = [bx((0, 2, 30), (13, 13, 30))]
@prop(floor=0, hav='wood')
def drum(m):
    "A deep drum with laced hides, 46 high."
    m.lathe('walnutv', [(17, 0), (18, 4), (18, 40), (17, 44)], 20); m.lathe('hide', [(18.6, 0), (18.6, 3), (16, 4.2), (.01, 4)], 20, c=(0, 0, 42)); [ring(m, 'gold', 18.7, .8, z, n=20) for z in (5, 41)]
    m.tube('linen', [(math.cos(i * math.pi / 9) * 18.7, math.sin(i * math.pi / 9) * 18.7, 40 if i % 2 else 6) for i in range(18)], .45, 4, closed=True); [m.tube('oak', [(-9 + i * 5, -12, 47), (1 + i * 4, 9, 47.4)], [.7, 1.1], 6) for i in (0, 1)]; m.col = [bx((0, 0, 23), (17, 17, 23))]
@prop(floor=0, hav='wood')
def musicstand(m):
    m.lathe('oakv', [(3, 4), (4.4, 7), (2, 11), (2, 60), (3.4, 64), (1.6, 70), (1.6, 78)], 10); [cut(m, 'oak', [(0, 10), (4, 9), (15, 1.6), (18, 1.4), (18, 0), (12, 0), (3, 4), (0, 4)], 2.6, (0, 0, 0), rotz(a)) for a in (30, 150, 270)]
    t = Mesh(); q = Polygon([(-18, 0), (18, 0), (20, 14), (13, 26), (0, 30), (-13, 26), (-20, 14)]); q = q.difference(Polygon([(-9, 8), (0, 5), (9, 8), (6, 18), (0, 23), (-6, 18)])); cut(t, 'oak', q, 1.6); box(t, 'oak', (0, 2, 1), (38, 5, 1.6), .4); t.box('parch', (-6, 1.4, 14), (17, .3, 23), 0, R=roty(3)); t.box('parch', (8, 1.6, 13), (15, .3, 21), 0, R=roty(-5)); [t.box('char', (-6, 1.7, 5 + i * 3), (13, .1, .3), 0) for i in range(7)]; m.add(t, (0, 1, 74), R=rotx(24), collide=False); m.col = [bx((0, 0, 50), (10, 10, 50))]


# ---------------------------------------------------------------- light
def chain(m, a, b, r=.9, n=None):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = n or max(2, int(L / (17 if M.TOL else 13))); u = (b - a) / L; far = M.TOL > .3
    if far and L <= 200: m.tube('iron', [a, b], r, 4); return
    if L > 200: m.tube('iron', [a, b], r, 4); [m.lathe('iron', [(r * .6, 0), (r * 2.2, 3.5), (r * .6, 7)], 4, c=a + u * L * (i + .65) / 14, caps=False) for i in range(13)]; return
    for i in range(n): c = a + (b - a) * (i + .5) / n; P = np.array([(x * r * 1.6, 0, z * L / n * .56) for x, z in ((1, 1), (-1, 1), (-1, -1), (1, -1))] if M.TOL else [(math.cos(t) * r * 1.9, 0, math.sin(t) * L / n * .62) for t in np.arange(6) * math.pi / 3]) @ rotz(90 * (i % 2)).T + c; m.tube('iron', P, r * .55, 3 if r < 1.5 or M.TOL else 4, closed=True)
def candle_(m, c, r=2.1, h=9., seed=0, lit=True, mat='wax', n=6, drip=True, foot=False):
    m.lathe(mat, [(r * 1.15, 0), (r, h - .5), (0, h - .1)], n, c=c, caps=foot)
    if M.TOL <= .15: a = seed * 2.4; x, y = math.cos(a), math.sin(a); c_ = np.array(c, float); m.lathe('char', [(.24, 0), (0, 1.5)], 3, c=c_ + (0, 0, h - .4), caps=False); drip and m.lathe(mat, [(0, -.5), (r * .34, .6), (0, h * .55)], 3, c=c_ + (x * r * .98, y * r * .98, h - .2), R=rotx(180), caps=False)
    if lit: tongue(m, np.array(c, float) + [0, 0, h + .6], r * .9 + 1.6)
def tongue(m, c, s):
    for a in (0, 90): x, y = math.cos(math.radians(a + 20)) * s, math.sin(math.radians(a + 20)) * s; m.quad('flame', [(c[0] - x, c[1] - y, c[2] - s * .35), (c[0] + x, c[1] + y, c[2] - s * .35), (c[0] + x, c[1] + y, c[2] + s * 2.7), (c[0] - x, c[1] - y, c[2] + s * 2.7)], two=True)
@prop('effect')
def chandelier(m): "For the middle of the hall."; chandelier_(m)
def chandelier_(m, up=930., lit=True):
    "Three rings of candles, 250 across, hung on one long chain. Its middle is z=0."
    for r, z, k in ((124, 0, 20), (84, 46, 14), (44, 88, 8)):
        f = 1.45 if M.TOL else 1.  # hung up in a hall nobody comes nearer than a few steps
        ring(m, 'iron', r, 3.3, z, n=max(14, round(r / 4.5 / f)), k=4); f == 1. and ring(m, 'iron', r - 7, 1.5, z + 1, n=max(12, round(r / 6)), k=3); [m.tube('gold', [(math.cos(a) * (r + 1), math.sin(a) * (r + 1), z - 3), *([] if M.TOL else [(math.cos(a) * (r + 5), math.sin(a) * (r + 5), z - 9)]), (math.cos(a) * (r - 1), math.sin(a) * (r - 1), z - 15)], [1.5, .3] if M.TOL else [1.5, 1.2, .3], 3) for a in np.arange(k) * 2 * math.pi / k]
        for i in range(k): a = i * 2 * math.pi / k; x, y = math.cos(a) * r, math.sin(a) * r; m.lathe('iron', [(0, 2.6), (6, 7), (0, 6)], 5 if M.TOL else 6, c=(x, y, z), caps=False); candle_(m, (x, y, z + 6), 2.5, 12 + (i * 5 % 4), i, lit, n=4 if M.TOL else 5, drip=i % 3 == 0 and not M.TOL)
    for i in range(4):
        a = i * math.pi / 2 + .3; p = [(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((124, 3), (84, 49), (44, 91), (7, 128))]; [m.tube('iron', [p[j], tuple((np.array(p[j]) + p[j + 1]) / 2 - [0, 0, 5]), p[j + 1]], 1.6, 4) for j in range(3)]
    m.lathe('gold', [(0, 112), (5, 116), (9, 124), (6, 131), (10, 137), (5, 146), (2, 152)], 9, caps=False); chain(m, (0, 0, 150), (0, 0, up), 2.)
@prop('effect')
def lantern_h(m): "For under the gallery."; lantern_(m)
def lantern_(m, drop=210.):
    "A hanging lantern of iron and horn glass, 30 high, on a chain. Hung from its top at z=0."
    z = -drop; [m.lathe('iron', [(9.8, 0), (10.6, 1.6), (8, 3)], 6, c=(0, 0, z + q)) for q in (0, 27)]; m.lathe('iron', [(10, -.8), (7, 5), (3, 8), (2.2, 12), (0, 13)], 6, c=(0, 0, z + 29.4), caps=False); [m.tube('iron', [(math.cos(a) * 9.4, math.sin(a) * 9.4, z + 2), (math.cos(a) * 9.4, math.sin(a) * 9.4, z + 28)], .8, 3) for a in np.arange(6) * math.pi / 3]; candle_(m, (0, 0, z + 3), 3, 9, 1); chain(m, (0, 0, z + 42), (0, 0, 0), 1.1)
    for i in range(6): a, b = i * math.pi / 3, (i + 1) * math.pi / 3; m.quad('emberglow', [(math.cos(a) * 9.2, math.sin(a) * 9.2, z + 3), (math.cos(b) * 9.2, math.sin(b) * 9.2, z + 3), (math.cos(b) * 9.2, math.sin(b) * 9.2, z + 27), (math.cos(a) * 9.2, math.sin(a) * 9.2, z + 27)])
@prop('effect', floor=0)
def candelabrum(m):
    "A standing candelabrum, 128 high, nine lights."
    m.lathe('iron', [(15, 0), (15, 2), (6, 5), (2.2, 15)], 9 if M.TOL else 12, caps=False); m.lathe('iron', [(2.2, 15), (2, 60), (4.2, 65), (2, 70), (2, 104), (5, 108), (2.4, 112)], 6 if M.TOL else 7, caps=False); [m.tube('iron', [(math.cos(a) * 5, math.sin(a) * 5, 5), (math.cos(a) * 14, math.sin(a) * 14, 5), (math.cos(a) * 20, math.sin(a) * 20, 0)], 1.7, 3) for a in np.arange(3) * 2.094]
    for i in range(8): a = i * math.pi / 4; r = 20 if i % 2 else 13; z = 106 if i % 2 else 114; m.tube('iron', [(0, 0, 100), (math.cos(a) * r * .5, math.sin(a) * r * .5, 95), (math.cos(a) * r, math.sin(a) * r, 99), (math.cos(a) * r, math.sin(a) * r, z)], 1.1, 3); m.lathe('gold', [(0, 0), (4.2, 1.8), (0, 1.6)], 5 if M.TOL else 7, caps=False, c=(math.cos(a) * r, math.sin(a) * r, z)); candle_(m, (math.cos(a) * r, math.sin(a) * r, z + 1.6), 1.9, 9 + i % 3, i, n=4 if M.TOL else 6, drip=i % 2 == 0 and not M.TOL)
    candle_(m, (0, 0, 112), 2.2, 13, 3); m.col = [bx((0, 0, 55), (9, 9, 55))]
@prop('effect')
def sconce(m):
    "Two candles on a wall plate."
    m.lathe('iron', [(10, 0), (10, 1.4), (6, 2.6), (2, 5), (0, 5.4)], 12, R=rotx(-90), caps=False); boss(m, 'gold', (0, 2, 0), 5)
    for s in (-1, 1): m.tube('iron', [(0, 3, -2), (s * 5, 10, -8), (s * 10, 13, -5), (s * 10, 13, 2)], 1.2, 4); m.lathe('gold', [(0, 0), (4.5, 2), (0, 1.8)], 8, c=(s * 10, 13, 1), caps=False); candle_(m, (s * 10, 13, 2.6), 2.1, 10, s + 2)


# ---------------------------------------------------------------- what hangs and what stands up high
def banner_(m, i, w=94, h=470, rows=2):
    "Hung from z=0 downwards, off a pole, 14 out from the wall."
    m.tube('oakdark', [(-w / 2 - 8, 14, 3), (w / 2 + 8, 14, 3)], 2.4, 6); [finial(m, 'gold', (s * (w / 2 + 7), 14, 3), s) for s in (-1, 1)]; [m.tube('iron', [(s * w * .38, 0, 8), (s * w * .38, 8, 8), (s * w * .38, 14, 3)], 1.4, 3) for s in (-1, 1)]
    u = i / 6 + .002; rect(m, 'banners', (u, 0, u + 1 / 6 - .004, 1), w, h, (0, 14, -h), nx=7 if rows == 2 else 6, nz=rows, wave=3., two=True, seed=i); tassels(m, 'gold', [(x, 14, -h + .4) for x in np.linspace(-w / 2 + 2, w / 2 - 2, 17)], 11.4, 1.3)
for _i in range(6): prop()(type(banner_)(banner_.__code__, globals(), f'banner{_i}', (_i, 94, 470, 2)))
def tapestry_(m, i, w=230, h=230):
    m.tube('oakdark', [(-w / 2 - 10, 5, 3), (w / 2 + 10, 5, 3)], 2.6, 6); [finial(m, 'gold', (s * (w / 2 + 9), 5, 3), s, 1.04) for s in (-1, 1)]; [m.box('oakdark', (x, 4.4, 1), (4, 1.4, 7), 0, faces='yYxXz') for x in np.linspace(-w / 2 + 8, w / 2 - 8, 9)]
    u, v = i % 2 / 2 + .002, i // 2 / 2 + .002; rect(m, 'tapestries', (u, v, u + .496, v + .496), w, h, (0, 5, -h), nx=9, nz=2, wave=1.6, two=True, seed=i + 9)
for _i in range(4): prop()(type(tapestry_)(tapestry_.__code__, globals(), f'tapestry{_i}', (_i, 230, 230)))
@prop()
def corbel(m):
    "A stone bracket for something to stand on, its top at z=0, 50 deep."
    for z0, z1, a, b in ((-8, 0, 30, 52), (-20, -8, 25, 42), (-34, -20, 18, 30), (-50, -34, 11, 17)): m.box('dressed', (0, b / 2, (z0 + z1) / 2), (a * 2, b, z1 - z0), 2)
    boss(m, 'dressed', (0, 30, -27), 8, base=True)
@prop(floor=0)
def warden(m, arm='candle'):
    "A robed watcher in pale stone, 176 high, hood up, holding a candle before the breast. No face to speak of."
    from skimage.measure import marching_cubes
    def f(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; w = 20 + 10 * np.exp(-(z / 30) ** 2) + 5 * np.exp(-((z - 118) / 22) ** 2); a = np.arctan2(y, x); fold = 1.5 * np.sin(a * 11 + z * .012) * np.clip((130 - z) / 40, 0, 1) + .8 * np.sin(a * 23 + 1) * np.clip((90 - z) / 60, 0, 1)
        body = (np.hypot(x, y / .78) - w - fold) * .8; body = np.maximum(body, z - 138); body = np.maximum(body, -z)
        head = np.linalg.norm((p - [0, 1, 152]) / [13.5, 15, 19], axis=-1) * 13.5 - 13.5; cowl = np.linalg.norm((p - [0, 10, 150]) / [9, 12, 13], axis=-1) * 9 - 9; h = np.maximum(head, -cowl); face = np.linalg.norm((p - [0, 5, 149]) / [7.6, 8, 11], axis=-1) * 7.6 - 7.6
        d = np.inf
        for s in (-1, 1):
            for A, B, r0, r1 in (((s * 24, 0, 126), (s * 27, 8, 100), 8, 8.6), ((s * 27, 8, 100), (s * 7, 25, 104), 8.6, 6), ((s * 7, 25, 104), (s * 1.5, 28, 108), 4, 3.6)):
                A, B = np.array(A, float), np.array(B, float); t = np.clip(((p - A) @ (B - A)) / ((B - A) @ (B - A)), 0, 1); d = np.minimum(d, np.linalg.norm(p - A - t[..., None] * (B - A), axis=-1) - r0 - (r1 - r0) * t)
        k = 5.; u = -k * np.log(np.exp(-np.clip(body, -40, 60) / k) + np.exp(-np.clip(d, -40, 60) / k) + np.exp(-np.clip(h, -40, 60) / k)); return np.minimum(u, face)
    tol = M.TOL; M.TOL = tol and max(tol, .25); m.sdf('dressed', f, (-46, -40, -1), (46, 40, 176), 3.4); M.TOL = tol  # they stand high up: the outline and the big folds are enough
    m.box('dressed', (0, 0, 2), (66, 56, 5), 1.5); m.lathe('dressed', [(4.6, 0), (4.6, 2), (3.4, 3), (3.4, 15), (0, 16)], 9, c=(0, 28, 106), caps=False); m.col = [bx((0, 0, 80), (26, 22, 80))]
@prop('effect')
def wardenlight(m): "The flame on the candle a stone watcher holds."; tongue(m, (0, 28, 123), 5)
@prop(floor=0)
def bust(m):
    "A small pillar with a bowl of greenery on it, 104 high."
    m.box('dressed', (0, 0, 4), (34, 34, 8), 1.5); m.lathe('dressed', [(13, 8), (13, 11), (10, 14), (9, 20), (8.6, 58), (10, 62), (13, 66), (15, 70), (15, 74)], 16); green(m, (0, 0, 74), 20, 26, 5); m.col = [bx((0, 0, 40), (15, 15, 40))]


# ---------------------------------------------------------------- things that grow
def leaf(m, mat, P, d, up, l, w):
    "One leaf, folded a little along its middle."
    d = d / np.linalg.norm(d); s = np.cross(d, up); s /= max(np.linalg.norm(s), 1e-6); u = np.cross(s, d); a, b, c, e = P, P + d * l * .45 + s * w / 2 + u * w * .16, P + d * l - u * l * .12, P + d * l * .45 - s * w / 2 + u * w * .16; T = [[a, b, c], [a, c, e]]; T = np.array(T); LV.setdefault(mat, []).append(T)
def blade(m, mat, P, d, l, w):
    "One long leaf that bends over near its end: four triangles."
    s = np.cross(d, [0, 0, 1.]); s /= max(np.linalg.norm(s), 1e-6); q = P + d * l * .55; e = q + (d + [0, 0, -.55]) / np.linalg.norm(d + [0, 0, -.55]) * l * .5; a, b = q - s * w / 2, q + s * w / 2; LV.setdefault(mat, []).append(np.array([[P, a, b], [a, e, b]]))
LV = {}
def leaves(m):
    for mat, L in LV.items(): T = np.concatenate(L); m.tris(mat, T); m.tris(mat, T[:, ::-1])
    LV.clear()
def green(m, c, r, h, seed, n=70, pot=True, mat='moss', berries=0):
    "A bowl of something with long leaves."
    c = np.array(c, float); g = rng(seed)
    if M.TOL: h *= 1.04; n = round(n * .66)  # fewer and broader leaves that cover the same
    if pot: m.lathe('dressed' if pot == 1 or pot is True else pot, [(r * .5, 0), (r * .7, r * .2), (r * .82, r * .5), (r * .92, r * .6), (r * .76, r * .62), (0, r * .56)] if M.TOL else [(r * .5, 0), (r * .7, r * .2), (r * .82, r * .5), (r * .9, r * .56), (r * .9, r * .64), (r * .78, r * .62), (.01, r * .56)], 13 if M.TOL else 16, c=c, caps=not M.TOL); c = c + [0, 0, r * .56]
    for i in range(n): a, e = g.uniform(0, 6.283), g.uniform(.15, 1.3); d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); p = c + [math.cos(a) * g.uniform(0, r * .5), math.sin(a) * g.uniform(0, r * .5), g.uniform(0, h * .3)]; l = h * g.uniform(.5, .95); m_ = g.random(); blade(m, mat if m_ < .75 else 'green', p, d, l, l * (.215 if M.TOL else .15))
    b = 1.35 if M.TOL else 1.1; leaves(m); [m.lathe('red', [(0, -b), (b, 0), (0, b)], 3 if M.TOL else 4, c=c + [g.normal(0, r * .5), g.normal(0, r * .5), g.uniform(h * .2, h * .6)], caps=False) for _ in range(math.ceil(berries * .7) if M.TOL else berries)]
def trail(m, path, seed, n, mat='moss', size=6.5, stem=.5):
    "Ivy along a path."
    if M.TOL: k = .45 if M.TOL > .3 else .5; n, size = max(2, round(n * k)), size * k ** -.5  # fewer and larger leaves that cover the same
    P = np.array(path, float); g = rng(seed); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); at = lambda t: np.array([np.interp(t * l[-1], l, P[:, k]) for k in range(3)]); m.tube('wood', [at(t) + g.normal(0, .8, 3) for t in np.linspace(0, 1, max(3, int(l[-1] / 32)) if M.TOL else max(4, int(l[-1] / 22)))], stem, 3)
    for _ in range(n): p = at(g.uniform()); d = g.normal(0, 1, 3); d[2] = d[2] * .5 - .25; s = size * g.uniform(.6, 1.25); leaf(m, mat if g.random() < .8 else 'green', p + g.normal(0, 1.5, 3), d, np.array([0, 0, 1.]), s, s * .8)
    leaves(m)
@prop(floor=0)
def planter(m):
    "A stone trough of winter green with red berries, 110 long."
    m.box('dressed', (0, 0, 13), (110, 30, 26), 2.5); m.box('dressed', (0, 0, 25), (116, 36, 5), 2); m.box('char', (0, 0, 27.6), (100, 22, 1), 0, faces='Z'); [green(m, (x, 0, 26), 16, 30, i + 3, 36, None, berries=6) for i, x in enumerate((-38, -13, 13, 38))]; m.col = [bx((0, 0, 16), (58, 18, 16))]
@prop()
def railgreen(m):
    "A long box that hangs on the inner side of a balustrade, ivy falling out of it. Top of the rail z=0, 150 long, 130 of trailing."
    m.box('oakdark', (0, 12, -8), (150, 15, 13), 1.2); [m.box('iron', (x, 6, -5), (3, 22, 1.6), 0) for x in (-60, 0, 60)]; g = rng(12)
    for i in range(6): green(m, (-62 + i * 25, 12, -4), 13, 21, 40 + i, 17, None, berries=2)
    for i in range(10): x = -66 + i * 14.6 + g.uniform(-4, 4); L = g.uniform(45, 130); trail(m, [(x, 17, -3), (x + g.uniform(-3, 3), 21, -10), (x + g.uniform(-7, 7), 20.5, -L * .5), (x + g.uniform(-10, 10), 20, -L)], 60 + i, int(L * .16), size=8)
@prop()
def hangbasket(m):
    "A basket of fern on three chains. Hung from z=0, 150 down."
    m.lathe('wicker', [(4, 0), (12, 3), (17, 9), (18, 14), (16.6, 14), (10, 5)], 13, c=(0, 0, -150)); [m.tube('iron', [(math.cos(a) * 17, math.sin(a) * 17, -137), (0, 0, -96)], .5, 3) for a in np.arange(3) * 2.094]; chain(m, (0, 0, -96), (0, 0, 0), .8); green(m, (0, 0, -140), 20, 34, 77, 64, None); [trail(m, [(math.cos(a) * 15, math.sin(a) * 15, -137), (math.cos(a) * 22, math.sin(a) * 22, -150), (math.cos(a) * 22, math.sin(a) * 22, -186)], 90 + i, 13) for i, a in enumerate(np.arange(6) * 1.047)]


# ---------------------------------------------------------------- underfoot
def rug_(m, mat, w, l, fringe=True):
    n, k = max(4, int(w / 40)), max(4, int(l / 40)); g = rng(int(w + l)); xs, ys = np.linspace(-w / 2, w / 2, n + 1), np.linspace(-l / 2, l / 2, k + 1); Z = lambda x, y: .9 * min(1, (w / 2 - abs(x)) / 1.5 + .12, (l / 2 - abs(y)) / 1.5 + .12) + (.5 * math.sin(x * .031 + y * .02) ** 6)
    T, U = [], []
    for i in range(n):
        for j in range(k):
            q = [(xs[a], ys[b], Z(xs[a], ys[b])) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; u = [((p[0] + w / 2) / w, (p[1] + l / 2) / l) for p in q]
            for o in ((0, 1, 2), (0, 2, 3)): T.append([q[c] for c in o]); U.append([u[c] for c in o])
    m.tris(mat, T, UV=U)
    if fringe: F = []; [F.extend([[(x, s * l / 2, .5), (x + 1.7, s * l / 2, .5), (x + .85 + g.uniform(-1, 1), s * (l / 2 + 5), .25)][::s]]) for s in (-1, 1) for x in np.arange(-w / 2 + .5, w / 2 - 1, 2.6)]; m.tris('starch', F)
RUG_SIZES = {'rug_hall': (190, 443), 'rug_fire': (330, 242), 'rug_book': (300, 219), 'rug_song': (270, 270), 'rug_map': (320, 240), 'rug_arms': (300, 231)}
for _k, (_w, _l) in RUG_SIZES.items(): prop(floor=0, hav='cloth')(type(rug_)((lambda m, k, w, l: rug_(m, k, w, l)).__code__, globals(), _k + '_', (_k, _w, _l)))


# ---------------------------------------------------------------- arms, trophies
def shield_(m, c, r, a, b, R=None):
    t = Mesh(); t.lathe(a, [(r, 0), (r * .96, 1.4), (r * .5, 3), (.01, 3.4)], 24, R=rotx(-90)); ring(t, 'iron', r, 1.1, 0, n=24, k=6); P, N, U, C = t.get('iron'); t.parts['iron'] = [(P @ rotx(-90).T + [0, .6, 0], N @ rotx(-90).T, U, C)]; t.lathe('iron', [(5.6, 0), (5.2, 2), (3, 4.4), (.01, 5)], 12, c=(0, 2.6, 0), R=rotx(-90))
    for i in range(4): a_ = i * math.pi / 2; beam(t, b, (math.cos(a_) * 7, 3.0, math.sin(a_) * 7), (math.cos(a_) * r * .9, 1.9, math.sin(a_) * r * .9), 5, 1, .3, up=(0, 1, 0))
    [t.lathe('gold', [(1.1, 0), (.8, .8), (.01, 1)], 6, c=(math.cos(q) * r * .93, 1.2, math.sin(q) * r * .93), R=rotx(-90)) for q in np.arange(12) * math.pi / 6]; m.add(t, c, R=I3 if R is None else R, collide=False)
def sword_(m, c, R, L=92):
    t = Mesh(); q = [(-2.6, 0), (2.6, 0), (2, L * .86), (0, L), (-2, L * .86)]; cut(t, 'steel', q, .8, dull=1); t.box('steel', (0, 0, L * .42), (.9, 1.3, L * .7), 0); box(t, 'gold', (0, 0, -1), (19, 2.6, 2.6), .8); t.tube('hide', [(0, 0, -2), (0, 0, -15)], 1.4, 6); t.lathe('gold', [(0, 0), (2.8, 1), (2.8, 3), (0, 4)], 8, c=(0, 0, -19), caps=False); m.add(t, c, R=R, collide=False)
def axe_(m, c, R, L=88):
    t = Mesh(); t.tube('oakv', [(0, 0, 0), (0, 0, L)], 1.4, 8)
    for s in (-1, 1): cut(t, 'steel', [(0, L - 17), (s * 9, L - 21), (s * 15, L - 27), (s * 17, L - 12), (s * 15, L + 3), (s * 9, L - 3), (0, L - 6)][::1], 1.4, dull=1)
    m.add(t, c, R=R, collide=False)
@prop()
def crossed(m): "A round shield with two swords behind it."; [sword_(m, (s * -33, 2.4, -30), roty(s * 40)) for s in (-1, 1)]; shield_(m, (0, 4, 0), 27, 'sea', 'oak')
@prop()
def crossed_axes(m): [axe_(m, (s * -29, 2.4, -34), roty(s * 40)) for s in (-1, 1)]; shield_(m, (0, 4, 0), 25, 'velvet', 'oakdark')
@prop()
def antlers(m):
    "A stag's skull on a shield of oak, the horns 100 across."
    q = [(-15, 14), (0, 18), (15, 14), (14, -8), (0, -26), (-14, -8)]; cut(m, 'oak', Polygon(q).buffer(2), 3, (0, 1.6, 0)); m.lathe('bone', [(.01, -20), (3, -18), (4, -8), (7.4, 2), (7, 9), (.01, 13)], 10, c=(0, 8, -1), R=rotx(-14)); [m.lathe('char', [(2, 0), (1.6, .5), (.01, .6)], 8, c=(s * 4.6, 14.2, 1), R=rotx(-90)) for s in (-1, 1)]
    for s in (-1, 1):
        B = [(s * 4, 6, 11), (s * 16, 9, 22), (s * 34, 13, 34), (s * 44, 18, 54), (s * 42, 20, 72)]; m.tube('bone', B, [2.4, 2.2, 2, 1.5, .3], 7)
        for i, L in ((1, 20), (2, 22), (3, 17)): p = np.array(B[i], float); m.tube('bone', [p, p + [s * -3, 9, L * .5], p + [s * -7, 11, L]], [1.6, 1.2, .25], 6)
@prop(floor=0, hav='wood')
def armsrack(m):
    "A rack with spears, axes and swords standing in it, 130 wide."
    for s in (-1, 1): beam(m, 'oak', (s * 62, 12, 0), (s * 62, 12, 96), 24, 5, 1, up=(1, 0, 0))
    for z, y in ((8, 12), (52, 7), (88, 7)): beam(m, 'oak', (-60, y, z), (60, y, z), 20 if z < 10 else 6, 5, 1)
    for i in range(4): x = -50 + i * 14; m.tube('oakv', [(x, 16, 10), (x, 9, 150)], 1.2, 7); cut(m, 'steel', [(-2.4, 0), (2.4, 0), (3.2, 7), (0, 21), (-3.2, 7)], 1, (x, 8.8, 149), dull=1)
    axe_(m, (10, 14, 11), rotx(3), 92); axe_(m, (28, 14, 11), rotx(3), 84); [sword_(m, (x, 13, 34), rotx(4), 74) for x in (43, 54)]; m.col = [bx((0, 12, 48), (65, 12, 48))]
@prop(floor=0, hav='wood')
def armour(m):
    "A suit on its stand, 150 high: cuirass, helm, pauldrons, a sword before it."
    box(m, 'oak', (0, 0, 3), (40, 34, 6), 1.2); post(m, 'oak', 0, 0, 6, 128, 5); beam(m, 'oak', (-20, 0, 112), (20, 0, 112), 4, 4)
    def tr(p): x, y, z = p[..., 0], p[..., 1], p[..., 2]; w = 14 + 5 * np.clip((z - 80) / 30, -1, 1) - 3 * np.exp(-((z - 82) / 9) ** 2); return np.maximum(np.maximum(np.hypot(x, y / .66) - w, z - 118), 72 - z) * .8
    m.sdf('steel', tr, (-24, -18, 68), (24, 18, 122), 2.4); [m.lathe('gold', [(12.6 + q, 0), (13.2 + q, 1.4), (12.6 + q, 2.8)], 18, c=(0, 0, z), caps=False) for z, q in ((82, -.6),)]
    for s in (-1, 1): [m.lathe('steel', [(11 - i * 1.3, 0), (10 - i * 1.3, 3.4), (5 - i * .6, 6), (0, 6.8)], 10, c=(s * (20 + i * 3), 0, 112 - i * 6), R=roty(s * (24 + i * 16))) for i in range(3)]
    m.lathe('steel', [(9, 0), (10, 3), (10.4, 11), (9, 18), (5, 23), (0, 25)], 14, c=(0, 0, 124)); m.box('char', (0, 9.8, 134), (13, 1.6, 1.8), 0, faces='YxX'); cut(m, 'gold', [(-1.4, 0), (1.4, 0), (1.4, 24), (-1.4, 24)], 2, (0, 10, 124)); cloth(m, 'velvet', [[(x, 2 + 8 * math.cos(x / 14) + math.sin(x * .7) * .8, z) for x in np.linspace(-14, 14, 8)] for z in (76, 52, 30)]); sword_(m, (0, 21, 84), roty(180), 74); m.col = [bx((0, 0, 72), (22, 16, 72))]


# ---------------------------------------------------------------- walls
def wainscot_(m, w, h=112):
    "Oak panelling: a skirting, stiles and rails, folded panels, a moulded cap. Back at y=0, 5 thick."
    n = max(1, round(w / 46)); q = w / n; e = lambda z, P, *q: mould(m, 'oak', (-w / 2, 0, z), (w / 2, 0, z), P, ends='ab', back=q)  # only what one sees from the room
    e(0, [(-1.3, 0), (6, 0), (6, 11), (5, 12), (-1.3, 12)]); e(h * .42, [(-1.3, -4), (3.9, -4), (4.6, -3.3), (4.6, 3.3), (3.9, 4), (-1.3, 4)]); e(h - 12, [(-1.3, -4), (4, -4), (4.7, -3.3), (4.7, 6)], (-1.3, 6)); e(h - 6, [(0, 0), (6, 0), (7.4, 1.4), (7.4, 4.6), (6, 6), (-.6, 6)])
    for i in range(n + 1): x = float(np.clip(-w / 2 + i * q, -w / 2 + 3, w / 2 - 3)); mould(m, 'oak', (x, 0, 11), (x, 0, h - 6), [(2.2, -1.3), (2.2, 5), (1.5, 5.7), (-1.5, 5.7), (-2.2, 5), (-2.2, -1.3)], up=(0, 1, 0))
    m.quad('oak', [(-w / 2, -1.3, 0), (w / 2, -1.3, 0), (w / 2, -1.3, h), (-w / 2, -1.3, h)])  # its back: past a door or a window one can look behind it from outside
    for i in range(n):
        x = -w / 2 + (i + .5) * q
        for z0, z1 in ((12, h * .42 - 4), (h * .42 + 4, h - 16)): a, b = q / 2 - 3.2, z1 - z0; k = Mesh(); k.quad('fold', [(a, 0, 0), (-a, 0, 0), (-a, 0, b), (a, 0, b)], uv=((.5, 1), (0, 1), (0, 0), (.5, 0))); m.add(k, (x, 1.6, z0), collide=False)
def painted_(m, w, h, mat='plaster_hall'):
    "Painted plaster with a border along the top, 1.4 thick."
    b = 30; m.quad(mat, [(w / 2, 1.2, 0), (-w / 2, 1.2, 0), (-w / 2, 1.2, h - b), (w / 2, 1.2, h - b)], uv=((w / 300, (h - b) / 300), (0, (h - b) / 300), (0, 0), (w / 300, 0))); m.quad('border', [(w / 2, 1.4, h - b), (-w / 2, 1.4, h - b), (-w / 2, 1.4, h), (w / 2, 1.4, h)], uv=((round(w / 120 * 2) / 2, 1), (0, 1), (0, 0), (round(w / 120 * 2) / 2, 0)))
    for s in (-1, 1): m.quad(mat, [(s * w / 2, 1.2 if s < 0 else 0, 0), (s * w / 2, 0 if s < 0 else 1.2, 0), (s * w / 2, 0 if s < 0 else 1.2, h), (s * w / 2, 1.2 if s < 0 else 0, h)][::1], uv=((0, 0), (.01, 0), (.01, 1), (0, 1)))
def screen_(m, w, h=150, two=True):
    "A panelled screen between two places, folded panels below, open arches with turned bars above. Stands on y=0, 7 thick."
    n = max(2, round(w / 40)); q = w / n; k = h * .56
    for z, t in ((5, 10), (k, 7), (h - 4, 8)): beam(m, 'oak', (-w / 2, 0, z), (w / 2, 0, z), 7, t, 1)
    for i in range(n + 1): x = float(np.clip(-w / 2 + i * q, -w / 2 + 3, w / 2 - 3)); beam(m, 'oak', (x, 0, 0), (x, 0, h), 6, 6, .9, up=(0, 1, 0), ends='b'); [peg(m, (x, s * 3.1, z), 'y' if s > 0 else 'Y', .6) for z in (5, k, h - 4) for s in (-1, 1)]; m.lathe('oak', [(2, 0), (3.6, 1.6), (1.8, 3.6), (3.4, 7), (0, 11)], 8, c=(x, 0, h - .4), caps=False)
    for i in range(n):
        x = -w / 2 + (i + .5) * q; a = q / 2 - 2.8; b = k - 13.5
        for s in (1, -1): p = [(a * s, s * 1.2, 0), (-a * s, s * 1.2, 0), (-a * s, s * 1.2, b), (a * s, s * 1.2, b)]; t = Mesh(); t.quad('fold', p, uv=((.5, 1), (0, 1), (0, 0), (.5, 0))); m.add(t, (x, 0, 10), collide=False)
        [m.lathe('oakv', [(1.4, 0), (2, 3), (1.1, 6), (2.2, (h - k) * .4), (1.1, (h - k) * .72), (1.8, h - k - 9)], 6, c=(x + o * q * .25, 0, k + 3), caps=False) for o in (-1, 0, 1)]
        ar = Polygon([(-a, 0), (a, 0), (a, -13)] + [(a * math.cos(t), -13 + 9 * math.sin(t)) for t in np.linspace(.08, math.pi - .08, 7 if M.TOL else 11)] + [(-a, -13)]).buffer(0); cut(m, 'oak', ar, 2.6, (x, 0, h - 7.6))
    m.col = [bx((0, 0, h / 2), (w / 2, 4, h / 2))]
for _w in (150, 190, 230): prop(floor=0, hav='wood')(type(screen_)((lambda m, w: screen_(m, w)).__code__, globals(), f'screen_{_w}', (_w,)))


# ---------------------------------------------------------------- small things that make it a home
@prop()
def tablelife(m):
    "What lies about on a table between meals: a bowl of apples, a book, a glove."
    m.lathe('walnut', [(6, 0), (11, 2), (13, 6), (12.2, 6), (6, 2)], 16); g = rng(2); [m.lathe('red' if i % 3 else 'honey', [(.8, -2.3), (2.4, -1.2), (2.8, .3), (1.8, 2), (.5, 1.8)], 9, c=(math.cos(i * 1.26) * (5.6 if i < 5 else 0), math.sin(i * 1.26) * (5.6 if i < 5 else 0), 5 + (3.4 if i == 5 else 0))) for i in range(6)]; book_(m, (24, 3, 0), 16, 12, 3.2, 'velvet', 20); book_(m, (23, 3, 3.2), 14, 11, 2.4, 'green', 34)
@prop(floor=0)
def logstore(m):
    "Split logs stacked in an iron hoop, 90 across."
    ring_ = [(math.cos(a) * 44, 14, 46 + math.sin(a) * 44) for a in np.linspace(-math.pi / 2 - .0, 1.5 * math.pi, 41)[:-1]]; m.tube('iron', ring_, 1.8, 6, closed=True); m.tube('iron', [(x, 30, z) for x, _, z in ring_], 1.8, 6, closed=True); [beam(m, 'iron', (s * 26, 6, 1.5), (s * 26, 38, 1.5), 4, 3, .5) for s in (-1, 1)]; g = rng(8)
    for z in np.arange(8, 62, 9.4):
        w = math.sqrt(max(0, 42 ** 2 - (z - 46) ** 2)) - 4
        for x in np.arange(-w, w + .1, 9.8): r = g.uniform(4.2, 5); a = g.uniform(0, 6); q = Mesh(); q.lathe('wood', [(r, -17), (r, 17)], 7); m.add(q, (x + (4.6 if int(z) % 2 else 0) * (abs(x) < w - 6), 22, z + g.uniform(-.4, .4)), R=rotx(90) @ rotz(g.uniform(0, 60)), collide=False); m.lathe('honey', [(r * .92, 0), (.01, .1)], 7, c=(x + (4.6 if int(z) % 2 else 0) * (abs(x) < w - 6), 39.2, z), R=rotx(-90))
    m.col = [bx((0, 22, 40), (44, 18, 40))]
@prop(floor=0)
def bucket(m): m.lathe('oakv', [(9, 0), (11, 18), (10.2, 18), (8.6, 3), (.01, 3)], 14); [ring(m, 'iron', 9.6 + z * .08, .6, z, n=14, k=4) for z in (4, 14)]; m.tube('iron', [(11, 0, 17), (9, 0, 26), (0, 0, 30), (-9, 0, 26), (-11, 0, 17)], .5, 5); m.col = [bx((0, 0, 9), (10, 10, 9))]
@prop(floor=0, hav='wood')
def windowbench(m):
    "A deep bench for a window, 210 wide, with cushions, a folded rug and a cup somebody forgot. Seat at 34."
    for i in range(7): x = -90 + i * 30; k = Mesh(); k.quad('fold', [(14, 0, 0), (-14, 0, 0), (-14, 0, 22), (14, 0, 22)], uv=((.25, 1), (0, 1), (0, 0), (.25, 0))); m.add(k, (x, 47, 5), collide=False)
    beam(m, 'oak', (-105, 24, 31), (105, 24, 31), 50, 4, 1.4, ends='ab', hide='y'); beam(m, 'oak', (-105, 47, 3), (105, 47, 3), 4, 6, .8, ends='', hide='yz'); [beam(m, 'oak', (-105 + i * 30, 46.2, 0), (-105 + i * 30, 46.2, 29.5), 3.4, 4, .7, up=(0, 1, 0), ends='', hide='z') for i in range(8)]; pad(m, 'sea', (0, 24, 32.8), (200, 44, 6)); [m.add(cush(c, back=False), (x, 11, 37), R=rotz(a) @ rotx(62), collide=False) for x, a, c in ((-86, -24, 'velvet'), (-60, 8, 'honey'), (84, 20, 'plaid'))]; m.box('fleece', (38, 22, 40.5), (44, 30, 5), 2); cup(m, 'gold', (-14, 36, 38.4), 3, 6); m.col = [bx((0, 24, 17), (105, 25, 17))]
def cush(mat, a=32, h=9, back=True):
    "A loose cushion. back: whether its other side shows, or it leans on something."
    t = Mesh(); pad(t, mat, (0, 0, 0), (a, a, h * .5)); u = Mesh()
    if M.TOL and not back: b = a / 2; t.quad(mat, [(-b, -b, 0), (-b, b, 0), (b, b, 0), (b, -b, 0)]); return t
    pad(u, mat, (0, 0, 0), (a, a, h * .5), cord=False); t.add(u, (0, 0, 0), R=rotx(180), collide=False); return t
@prop(floor=0)
def pillows(m): "A heap of cushions on the floor."; [m.add(cush(c, 40, 13), (x, y, z), R=rotz(a) @ rotx(t), collide=False) for x, y, z, a, t, c in ((0, 0, 7, 10, 0, 'velvet'), (34, 8, 7, 50, 0, 'sea'), (8, -18, 20, 0, 58, 'honey'), (40, -14, 21, -14, 60, 'plaid'))]
@prop(floor=0, hav='wood')
def chesstable(m):
    "A small table with a game somebody is winning."
    table_(m, 60, 60, z=46); m.box('oakdark', (0, 0, 46.7), (40, 40, 1.4), .3); [m.box('bone' if (i + j) % 2 else 'jet', (-14 + i * 4, -14 + j * 4, 47.5), (3.98, 3.98, .3), 0, faces='Z') for i in range(8) for j in range(8)]; g = rng(4)
    for i in range(19): x, y = -14 + 4 * int(g.integers(0, 8)), -14 + 4 * (int(g.integers(0, 3)) if i % 2 else 7 - int(g.integers(0, 3))); h = (3.2, 3.2, 4.6, 5.6, 6.6)[int(g.integers(0, 5))]; m.lathe('bone' if i % 2 else 'jet', [(1.3, 0), (1.4, .5), (.6, 1.1), (.5, h * .6), (1, h * .72), (.8, h * .9), (0, h)], 7, c=(x, y, 47.6), caps=False)
@prop(floor=0, hav='wood')
def embroidery(m):
    "A tall embroidery frame with work half done on it, and a basket of silks beside."
    for s in (-1, 1): beam(m, 'oak', (s * 40, 0, 0), (s * 40, 0, 104), 5, 4, .8, up=(0, 1, 0)); beam(m, 'oak', (s * 40, -18, 2.5), (s * 40, 18, 2.5), 5, 5, 1)
    [m.lathe('oak', [(2.8, 0), (2.8, 80)], 10, c=(-40, 0, z), R=roty(90)) for z in (34, 98)]; rect(m, 'tapestries', (.502, .502, .998, .998), 70, 62, (0, 1.6, 35), two=True); beam(m, 'oak', (-38, 0, 14), (38, 0, 14), 4, 4, .7)
    m.lathe('wicker', [(9, 0), (12, 5), (13, 12), (12, 12), (8, 3)], 14, c=(26, 26, 0)); g = rng(1); [m.lathe(c, [(0, -3.4), (3, -1.8), (3.6, 0), (3, 1.8), (0, 3.4)], 7, caps=False, c=(26 + g.uniform(-6, 6), 26 + g.uniform(-6, 6), 11 + g.uniform(0, 3))) for c in ('velvet', 'gold', 'sea', 'green', 'honey', 'starch')]; m.col = [bx((0, 0, 52), (43, 8, 52))]
@prop(floor=0, hav='wood')
def waxbench(m):
    "Candles being dipped: a rack with rows of them hanging, a crock of wax, a folded cloth."
    table_(m, 110, 48, z=48); [beam(m, 'oak', (s * 46, 0, 48), (s * 46, 0, 92), 4, 4, .8, up=(0, 1, 0)) for s in (-1, 1)]
    for y in (-9, 0, 9): beam(m, 'oak', (-48, y, 92), (48, y, 92), 2.4, 2.4, .4); [m.lathe('wax', [(0, 0), (1.5, 1), (1.1, 15), (0, 17)], 5, c=(x + y * .2, y, 70), caps=False) or m.tube('linen', [(x + y * .2, y, 86), (x + y * .2, y, 92)], .2, 3) for x in np.arange(-38, 40, 8.4)]
    m.lathe('amber', [(8, 0), (10, 4), (10, 14), (9, 15), (8.4, 12), (.01, 12)], 14, c=(-24, 13, 48)); m.box('linen', (24, 14, 50), (24, 15, 4), 1); m.col.append(bx((0, 0, 72), (50, 12, 22)))
@prop(floor=0)
def basin(m):
    "A stone basin with water in it, shells and smooth glass round the rim, 74 across."
    m.lathe('dressed', [(26, 0), (26, 4), (14, 9), (11, 18), (13, 26), (26, 34), (36, 42), (37, 47), (33, 47), (28, 42), (.01, 38)], 28); m.lathe('water', [(33, 0), (.01, .1)], 28, c=(0, 0, 45), caps=False); g = rng(7)
    for i in range(13): a = i * .483 * 1.0; m.lathe(('pearl', 'bone', 'ice')[i % 3], [(.01, 0), (2.6, .6), (3, 1.4), (1.4, 3), (.01, 3.6)], 8, c=(math.cos(a) * 35, math.sin(a) * 35, 47))
    m.col = [bx((0, 0, 24), (30, 30, 24))]
@prop(floor=0, hav='wood')
def winerack(m):
    "Bottles lying in a lattice of oak, 110 by 110, glasses on top."
    for s in (-1, 1): beam(m, 'oak', (s * 55, 14, 0), (s * 55, 14, 108), 28, 5, 1, up=(1, 0, 0))
    beam(m, 'oak', (-58, 14, 109), (58, 14, 109), 31, 5, 1.4); beam(m, 'oak', (-55, 14, 4), (55, 14, 4), 28, 7, 1); beam(m, 'oakdark', (-52, 1, 56), (52, 1, 56), 2, 100, .2); g = rng(5)
    for i in range(5):
        for j in range(5):
            x, z = -42 + i * 21, 17 + j * 20; beam(m, 'oak', (x - 10.5, 14, z - 10), (x + 10.5, 14, z - 10), 26, 1.8, .3, ends='', hide='y') if j else None
            if i < 4: beam(m, 'oak', (x + 10.5, 14, z - 9), (x + 10.5, 14, z + 9), 26, 1.8, .3, up=(1, 0, 0), ends='', hide='Y')
            if g.random() < .84: t = Mesh(); bottle(t, (x, 5, z - 5.4), i * 5 + j, ('bottle', 'red', 'amber')[int(g.integers(0, 3))], 1.1, tip=rotx(-90)); front(m, t)
    [m.lathe('crystal', [(3, 0), (.6, .8), (.5, 5), (2.6, 8), (3, 12), (2.7, 12), (2.2, 8)], 10, c=(x, 16 + (x % 3), 111.6)) for x in (-34, -24, -14)]; m.lathe('fgold', [(6, 0), (5, 1), (3, 6), (6, 12), (4, 18), (3, 24), (3.6, 25)], 14, c=(20, 15, 111.6)); m.col = [bx((0, 14, 55), (58, 15, 55))]
@prop(floor=0, hav='wood')
def mannequin(m): "A dressmaker's figure in a half-finished gown, pins in it."; mannequin_(m)
def mannequin_(m, mat='velvet'):
    m.lathe('oakv', [(15, 0), (15, 2), (4, 5), (2.6, 10), (2.6, 40)], 14)
    def g_(p): x, y, z = p[..., 0], p[..., 1], p[..., 2]; w = 11.5 + 4 * np.exp(-((z - 99) / 9) ** 2) + 3.5 * np.exp(-((z - 113) / 6) ** 2) + 15 * np.clip((78 - z) / 52, 0, 1) ** 1.1 - 2.4 * np.exp(-((z - 82) / 8) ** 2) - 10.5 * np.clip((z - 115) / 4, 0, 1); a = np.arctan2(y, x); f = 1.5 * np.sin(a * 13) * np.clip((76 - z) / 40, 0, 1); return np.maximum(np.maximum(np.hypot(x, y / .74) - w - f, z - 124), 22 - z) * .75
    m.sdf(mat, g_, (-32, -28, 18), (32, 28, 128), 2.6); m.lathe('gold', [(9.6, 0), (10.2, 1.2), (9.6, 2.4)], 16, c=(0, 0, 81), caps=False); m.lathe('oak', [(3, 0), (4, 2), (2, 5), (.01, 6)], 10, c=(0, 0, 124)); m.tube('starch', [(-11, 9, 112), (0, 13.5, 100), (11, 9, 112)], .8, 5); m.col = [bx((0, 0, 62), (20, 18, 62))]
@prop(floor=0)
def coatrack(m):
    "A row of pegs with cloaks, a shelf of hats over it. 130 wide, back at y=0, hung so that the pegs are at 118."
    beam(m, 'oak', (-65, 1.6, 118), (65, 1.6, 118), 3, 14, 1); beam(m, 'oak', (-65, 11, 136), (65, 11, 136), 22, 3, 1); [cut(m, 'oak', [(0, 0), (18, 0), (14, -4), (6, -8), (2, -16), (0, -16)], 3, (s * 56, 1, 134), rotz(90)) for s in (-1, 1)]
    for i in range(6): x = -52 + i * 21; m.tube('oakdark', [(x, 2, 116), (x, 9, 119)], 1.3, 6)
    for i, (mat, L) in ((0, ('sea', 86)), (1, ('fur', 70)), (3, ('plaid', 80)), (4, ('velvet', 90))): x = -52 + i * 21; cloth(m, mat, [[(x + (j - 4) * 3.4 * (.3 + .7 * t ** .6), 7 + 3.4 * math.sin(j * 1.9 + i) * (.4 + t) + 3 * t, 117 - L * t) for j in range(9)] for t in (0, .12, .35, .65, 1)])
    m.lathe('fur', [(8, 0), (9, 4), (7, 10), (.01, 12)], 12, c=(-30, 11, 137.6)); m.lathe('hide', [(12, 0), (12, 1), (7, 2), (6.4, 9), (.01, 11)], 14, c=(20, 11, 137.6))


# ---------------------------------------------------------------- windows, and what is outside them
def shape_(w, sill, spring, top, n=9):
    from shell import pointed
    return pointed(0, sill, w, spring, top, n)
def glass_(m, w, sill, spring, top, state='whole'):
    "A tall window: stone lights with a rose over them, leaded glass, or what the winters left of it. Stands in the middle of the wall's thickness at y=-22, z as in the plan."
    full = shape_(w, sill, spring, top); n = 3 if w > 210 else 2; bar = 7.; g = rng(int(w + top)); q = (w - 8) / n; ls = []; hh = top - spring; low = spring - (30 if n == 3 else 14)
    for i in range(n):
        x = -w / 2 + 4 + (i + .5) * q; a = q / 2 - bar / 2; z1 = low + (hh * .30 if n == 3 and i == 1 else 0); ls.append(Polygon([(x - a, sill + 5), (x + a, sill + 5)] + [(x + a * math.cos(t), z1 + a * 1.35 * math.sin(t)) for t in np.linspace(0, math.pi, 9 if M.TOL else 13)]))
    r = w * (.150 if n == 3 else .17); c = (0, low + hh * (.30 if n == 3 else 0) + q * .68 + r + 5); from shapely.geometry import Point
    ls.append(Point(c).buffer(r, 4 if M.TOL else 5).difference(unary([Polygon([(c[0], c[1])] + [(c[0] + r * 1.1 * math.cos(t + d), c[1] + r * 1.1 * math.sin(t + d)) for d in (-.07, .07)]) for t in np.arange(6) * math.pi / 3 + math.pi / 6])).difference(Point(c).buffer(r * .2, 2 if M.TOL else 4)))
    if n == 3:
        for s in (-1, 1): ls.append(Point((s * q, low + q * .68 + 16)).buffer(12, 3 if M.TOL else 4))
    rest = full.buffer(-6); ls = [k.intersection(rest) for k in ls]; stone = full.difference(unary(ls)); stone = stone; tr = unary([Polygon([(-w / 2, z - 2.6), (w / 2, z - 2.6), (w / 2, z + 2.6), (-w / 2, z + 2.6)]) for z in [sill + (spring - sill) * .5]]).intersection(full); stone = stone.union(tr)
    if state == 'broken':  # the rose and most of a mullion are gone
        h = Polygon([(-w * .16, spring - 60), (w * .2, spring - 90), (w * .34, spring + hh * .4), (w * .1, top - 30), (-w * .2, spring + hh * .5)]); stone = stone.difference(h)
    cut(m, 'dressed', stone, 12, (0, -22, 0), dull=1)
    pane = lambda P, mat, o: [rect_poly(m, mat, p, -22 + o) for p in (P.geoms if hasattr(P, 'geoms') else [P]) if hasattr(p, 'exterior') and p.area > 6]
    if state[:5] == 'jewel':  # the one that has a tower behind it: coloured all over and lit from inside the glass, one picture across the whole window
        z0, z1 = sill, top; lit = lambda P: [m.tris('jewel', F, UV=np.stack([.5 - F[..., 0] / w * .96, (z1 - F[..., 2]) / (z1 - z0)], -1)) for F in [flat_(p, -22) for p in (P.geoms if hasattr(P, 'geoms') else [P]) if hasattr(p, 'exterior') and p.area > 6]]
        gone = [] if state == 'jewel' else [Polygon([(-w, spring - 40), (w, spring - 110), (w, top), (-w, top)])] if state == 'jewel1' else [Polygon([(-w * .5, sill + 210), (-w * .1, sill + 120), (w * .16, sill + 236), (w * .5, sill + 170), (w * .5, spring + 20), (w * .1, spring + 60), (-w * .2, spring - 50), (-w * .5, spring + 10)])]
        for k in ls: lit(k.difference(unary(gone)) if gone else k)
        if gone:  # planks close behind, whatever is missing
            z = sill + 2; k = 0
            while z < top - 14: a = w / 2 if z < spring else max(10, w / 2 * math.sqrt(max(.02, 1 - ((z - spring) / hh) ** 1.6)) + 4); beam(m, 'timber', (-a, -29 + (k % 2), z + 10), (a, -29 + (k % 2), z + 10), 2.4, 21.4, .7 - .06 * (k % 3), up=(0, 1, 0)); z += 20.5; k += 1
    elif state == 'whole': [pane(k, 'stained' if i >= n else 'quarry', 0) for i, k in enumerate(ls)]
    elif state == 'boards':
        z = sill + 10; k = 0
        while z < spring + hh * .55: a = min(w / 2 - 3, w / 2 * (1 if z < spring else math.sqrt(max(.05, 1 - ((z - spring) / hh) ** 1.6)))); beam(m, 'timber', (-a, -15 + (k % 2) * 2, z + g.uniform(-4, 4)), (a, -15 + (k % 2) * 2, z + g.uniform(-4, 4)), 2.4, 17, .5, up=(0, 1, 0)) if k % 6 != 3 else None; z += g.uniform(19, 23); k += 1
        for s in (-1, 1): beam(m, 'timber', (s * w * .28, -11, sill + 6), (s * w * .28, -11, spring + hh * .3), 9, 3, .5, up=(0, 1, 0))
    else:
        for i, k in enumerate(ls[:n]):  # shards still in the leads
            x0, z0, x1, z1 = k.bounds
            for e in range(5): a = g.uniform(x0, x1); p = Polygon([(a - g.uniform(6, 20), z0), (a + g.uniform(6, 20), z0), (a + g.uniform(-6, 6), z0 + g.uniform(16, 60))]).intersection(k); pane(p, 'quarry', 0)
        drift_(m, w * .9, 40, 15, (0, -18, sill), 3, half=False); icicles_(m, w * .74, 46, 9, (0, -19, spring + hh * .32), 5)
def unary(L): from shapely.ops import unary_union; return unary_union([k for k in L if not k.is_empty])
def LineAt(z): return Polygon([(-1, z), (1, z), (1, z + 1)])
def flat_(p, y):
    from shell import triangles
    T = triangles(p, 1e5, False); F = np.stack([T[..., 0], np.full(T.shape[:2], float(y)), T[..., 1]], -1); return F if np.cross(F[0, 1] - F[0, 0], F[0, 2] - F[0, 0])[1] > 0 else F[:, ::-1]
def rect_poly(m, mat, p, y, sc=(128, 128)):
    from shell import triangles
    T = triangles(p, 1e5, False); F = np.stack([T[..., 0], np.full(T.shape[:2], float(y)), T[..., 1]], -1); g = np.cross(F[0, 1] - F[0, 0], F[0, 2] - F[0, 0])[1] > 0; F = F if g else F[:, ::-1]; m.tris(mat, F, UV=np.stack([-F[..., 0] / sc[0], -F[..., 2] / sc[1]], -1))
def drift_(m, w, d, h, c, seed, half=True, mat='snowbank'):
    "Snow that has settled: deepest at the back if there is a wall there."
    g = rng(seed); a, b, e = g.uniform(0, 6, 3); n, k = max(5, int(w / 14)), max(4, int(d / 11)); xs = np.linspace(-w / 2, w / 2, n + 1); ys = np.linspace(0 if half else -d / 2, d if half else d / 2, k + 1)
    def f(x, y):
        u = abs(x) / (w / 2); v = y / d if half else abs(y) / (d / 2); v = np.clip(v + .10 * math.sin(x * .04 + a) + .06 * math.sin(x * .11 + b), 0, 1.2); u = np.clip(u + .08 * math.sin(y * .05 + e), 0, 1.2); return h * max(0., 1 - (u ** 2.6 + v ** 1.9)) ** .8 * (1 + .13 * math.sin(x * .05 + b) * math.cos(y * .06 + a)) - .4
    t = Mesh(); heightfield(t, mat, xs, ys, f); P, N, U, C = t.get(mat); V = P.reshape(-1, 3); q = 1.; gx = np.array([f(x + q, y) - f(x - q, y) for x, y, _ in V]) / 2; gy = np.array([f(x, y + q) - f(x, y - q) for x, y, _ in V]) / 2; nn = np.stack([-gx, -gy, np.ones(len(V))], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); keep = P[:, :, 2].max(1) > -.3; t.parts[mat] = [(P[keep], nn.reshape(-1, 3, 3)[keep], U[keep], C[keep])]; m.add(t, c, collide=False)
def icicles_(m, w, l, n, c, seed, k=7):
    g = rng(seed)
    for i in range(n): x = -w / 2 + w * (i + g.uniform(.1, .9)) / n; L = l * g.uniform(.3, 1); m.lathe('ice', [(.01, -L), (L * .012 + .3, -L * .7), (L * .03 + .5, -L * .3), (L * .05 + .9, 0), (L * .05 + 2.4, 2)], k, c=(c[0] + x, c[1] + g.uniform(-2, 2), c[2]))
def sea_(m, night=False, R=4300., a0=196., a1=372., eye=130.):
    "The sky and the sea, painted, a long way out. Placed at the middle of the house; it goes from a0 to a1 degrees clockwise from north, and the sky goes on overhead."
    mat = 'seanight' if night else 'seaday'; n, more = 17, 5; zs = [(eye - 1139, .998), (eye - 520, .81), (eye - 160, .66), (eye - 40, .605), (eye + 40, .568), (eye + 300, .47), (eye + 800, .30), (eye + 1590, .004), (eye + 5200, .003)]; T, U = [], []; A = a0 + (a1 - a0) / n * np.arange(n + more + 1); P = lambda a, z: (math.sin(math.radians(a)) * R * (1 if z < 2000 else .45), math.cos(math.radians(a)) * R * (1 if z < 2000 else .45), z)
    for i in range(n + more):  # the last five are the picture again, mirrored: who looks out sideways sees no end to it
        for (z, v), (y, w) in zip(zs[:-1], zs[1:]):
            q = [P(A[i], z), P(A[i + 1], z), P(A[i + 1], y), P(A[i], y)]; u0, u1 = (min(q_, 2 * n - q_) / n for q_ in (i, i + 1)); uv = [(u0, v), (u1, v), (u1, w), (u0, w)]
            for o in ((0, 1, 2), (0, 2, 3)): T.append([q[k] for k in o]); U.append([uv[k] for k in o])
    z = zs[0][0]  # and the water comes in below, up to the foot of the cliff, for whoever leans over the balustrade
    for i in range(n + more):
        u0, u1 = (min(q_, 2 * n - q_) / n for q_ in (i, i + 1)); I = lambda a, r: (math.sin(math.radians(a)) * R * r, math.cos(math.radians(a)) * R * r, z)
        for r0, r1, v0, v1 in ((1., .62, .998, .9), (.62, .3, .9, .998), (.3, .05, .998, .93)):
            q = [I(A[i], r0), I(A[i + 1], r0), I(A[i + 1], r1), I(A[i], r1)]; uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            for o in ((0, 1, 2), (0, 2, 3)): t = [q[k] for k in o]; w_ = [uv[k] for k in o]; up_ = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))[2] > 0; T.append(t if up_ else t[::-1]); U.append(w_ if up_ else w_[::-1])
    k = 24; c = (-130, -202, 1960.); q = lambda i, r: (c[0] + r * math.cos(i * 2 * math.pi / k), c[1] + r * math.sin(i * 2 * math.pi / k), c[2]); w = lambda p: (.5 + (p[0] - c[0]) / 2600, .13 + (p[1] - c[1]) / 9200)  # and a lid over the broken roof
    for i in range(k): t = [c, q(i + 1, 1000), q(i, 1000)]; T.append(t); U.append([w(p) for p in t])
    m.tris(mat, T, UV=U)
def stairsnow_(m, w=350, run=600., rise=400., k=35, seed=3, most=.62):
    "Snow that lies on a flight of steps: along both sides, thin in the middle, a little on every tread. y=0 is the foot."
    go, up = run / k, rise / k; g = rng(seed); a, b, c = g.uniform(0, 6, 3)
    for s in (-1, 1):
        T, N = [], []; n = 9; W = [w * most * (.5 + .24 * math.sin(i * .23 + a + s) + .16 * math.sin(i * .71 + b * s) + .06 * math.sin(i * 2.3 + c)) for i in range(k + 1)]
        for i in range(k):
            q = max(20., W[i]); z = (i + 1) * up; X = np.linspace(0, q, n); H = 6.5 * np.clip(1 - (X / q) ** 1.6, 0, 1) + .4; H[-1] = -.6; y0, y1 = i * go - 3.4, (i + 1) * go + .5
            for j in range(n - 1):
                x, X_ = s * (w / 2 - X[j]), s * (w / 2 - X[j + 1]); h, h_ = H[j], H[j + 1]; f = [(x, y0 + 2.5, z + h * .55), (X_, y0 + 2.5, z + h_ * .55), (X_, y1, z + h_), (x, y1, z + h)]; r = [(x, y0, z - min(up - 1, h * 1.2)), (X_, y0, z - max(-.6, min(up - 1, h_ * 1.2))), f[1], f[0]]
                for q4 in (f, r):
                    q5 = q4 if s < 0 else q4[::-1]
                    for o in ((0, 1, 2), (0, 2, 3)): T.append([q5[e] for e in o])
        m.tris('snowbank', np.array(T, float))
@prop('effect')
def seaday(m): "The grey sea, by day."; sea_(m)
def sea_from_(m, night, i, at): t = Mesh(); sea_(t, night); k = 1 - .012 * (i + 1); m.add(t, np.array([-3008, 1842, 0.]) - at + np.array([0, 0, 130.]) * (1 - k), scale=k)
for _i, (_n, _at) in enumerate(castle.SEEN_FROM.items()):
    for _night in (0, 1):
        def _f(m, a=(_night, _i, np.array(_at, float))): sea_from_(m, *a)
        _f.__name__ = ('seanight_' if _night else 'seaday_') + _n; _f.__doc__ = 'The sea, seen from another room.'; prop('effect')(_f)
@prop('effect')
def seanight(m): "The sea and the green sky, by night."; sea_(m, True)


@prop(floor=0)
def seadoors(m):
    "The way out over the sea: oak and leaded glass, 280 wide, 490 high. Its two leaves are things of their own, because she can shut them (annex_lady_props.py). Middle of the wall at y=-24."
    y = -24; [beam(m, 'oak', (x, y, 0), (x, y, 488), 12, 12, 1.4, up=(0, 1, 0)) for x in (-134, 134)]; [beam(m, 'oak', (x, y, 0), (x, y, 486), 9, 9, 1.2, up=(0, 1, 0)) for x in (-72, 72)]; [beam(m, 'oak', (-134, y, z), (134, y, z), 12, t, 1.4) for z, t in ((233, 14), (482, 12), (6, 10))]
    for x0, x1 in ((-128, -76.5), (76.5, 128)):
        beam(m, 'oak', (x0, y, 74), (x1, y, 74), 7, 7, .9); k = Mesh(); k.quad('fold', [(24, 0, 0), (-24, 0, 0), (-24, 0, 58), (24, 0, 58)], uv=((.5, 1), (0, 1), (0, 0), (.5, 0))); m.add(k, ((x0 + x1) / 2, y + 2, 12), collide=False); box(m, 'oak', ((x0 + x1) / 2, y, 41), (52, 3, 60), 0); m.quad('quarry', [(x1, y, 78), (x0, y, 78), (x0, y, 226), (x1, y, 226)], uv=((0, 1.15), (.4, 1.15), (.4, 0), (0, 0)))
    for x0, x1 in ((-128, -76.5), (-67.5, 67.5), (76.5, 128)): m.quad('stained' if x0 < -100 or x0 > 0 else 'quarry', [(x1, y, 240), (x0, y, 240), (x0, y, 476), (x1, y, 476)], uv=((0, 1.84), ((x1 - x0) / 128, 1.84), ((x1 - x0) / 128, 0), (0, 0)))
    [beam(m, 'oak', (x, y, 240), (x, y, 476), 4, 5, .6, up=(0, 1, 0)) for x in (-22.5, 22.5)]; beam(m, 'oak', (-68, y, 358), (68, y, 358), 4, 5, .6)
    m.col = [bx((s * 104, y, 243), (32, 6, 243)) for s in (-1, 1)] + [bx((0, y, 360), (72, 6, 126))]
@prop(floor=0)
def greathearth(m):
    "The great hearth of the hall: 330 wide, 60 deep, a mouth 190 by 136 with an arch to it, a carved band, a shelf with candles. The fire sits at (0, 34, 7)."
    m.box('slab', (0, 44, 3), (300, 88, 6), 1.5); m.box('slab', (0, 30, 5.6), (196, 52, 2.4), .8); m.box('brick', (0, 3, 74), (206, 6, 148), 0); [m.box('brick', (s * 97, 24, 74), (8, 46, 148), 0) for s in (-1, 1)]; m.box('char', (0, 6.4, 62), (150, 1, 108), 0)
    for s in (-1, 1):
        m.box('dressed', (s * 128, 26, 11), (62, 60, 22), 2.5); m.box('dressed', (s * 132, 22, 84), (56, 44, 126), 2); m.lathe('dressed', [(15, 22), (15, 28), (11, 32), (10, 37), (10, 118), (12, 122), (11, 126), (17, 138), (20, 142), (20, 148)], 16, c=(s * 124, 46, 0)); m.box('dressed', (s * 128, 28, 155), (66, 64, 14), 2)
        for i in range(7): z = 44 + i * 11; m.lathe('gold' if i % 3 == 0 else 'dressed', [(10.4, 0), (11.6, 1.4), (10.4, 2.8)], 16, c=(s * 124, 46, z), caps=False) if i % 3 == 0 else None
    a = [(-100, 0), (-100, 44)] ; A = Polygon([(-102, 44), (-102, 0)] + [(-95 * math.cos(t), 0 + 32 * math.sin(t)) for t in np.linspace(0, math.pi, 17)] + [(102, 0), (102, 44)]).buffer(0); cut(m, 'dressed', A, 40, (0, 24, 118), dull=1); boss(m, 'gold', (0, 44, 156), 9)
    m.box('dressed', (0, 28, 178), (322, 62, 32), 2); r = 34; [m.quad('carve', [(x + 40, 59.4, 163), (x - 40, 59.4, 163), (x - 40, 59.4, 193), (x + 40, 59.4, 193)], uv=((1, .5), (0, .5), (0, 0), (1, 0))) for x in (-120, -40, 40, 120)]
    for z, d, w in ((196, 70, 336), (201, 76, 344)): m.box('dressed', (0, d / 2 - 2, z), (w, d, 5), 1.2)
    m.box('dressed', (0, 14, 214), (300, 28, 22), 2); g = rng(3)
    for i, x in enumerate((-140, -126, -110, 104, 122, 138)): candle_(m, (x, 52 + (i % 2) * 7, 203.4), 2.6, 9 + (i * 5) % 9, i)
    bk(m, -60, 50, 203.4, 16, 21, 4, 5, True); bk(m, -59, 50, 207.4, 14, 19, 3, 9, True); m.lathe('gold', [(8, 0), (7, 2), (3, 5), (3, 9), (9, 14), (11, 22), (9, 24), (.01, 21)], 16, c=(-8, 50, 203.4)); m.lathe('jet', [(4, 0), (6, 6), (5, 14), (2.4, 19), (3.4, 23)], 14, c=(44, 52, 203.4)); trail(m, [(-100, 72, 203), (-60, 74, 199), (-20, 74, 203), (30, 74, 198), (70, 74, 203), (98, 72, 202)], 5, 70, size=8)
    m.tube('iron', [(-90, 34, 104), (90, 34, 104)], 1.8, 8); [m.tube('iron', [(x, 60, 6), (x, 60, 26)], 2, 7) or m.tube('iron', [(x, 60, 10), (x, 16, 10)], 1.8, 6) or m.lathe('gold', [(1, 0), (3.6, 2), (3.2, 6), (.01, 8)], 10, c=(x, 60, 25)) for x in (-62, 62)]
    m.col = [bx((s * 130, 28, 80), (32, 30, 80)) for s in (-1, 1)] + [bx((0, 36, 182), (170, 38, 24)), bx((0, 4, 74), (100, 5, 74)), bx((0, 44, 3), (150, 44, 3))]


def gilding_(m, r=34, top=640):
    "Gold on a column: rings under and over the capital, one above the foot, and a painted band between two more."
    for z, q in ((r * 1.62, 1.02), (r * 1.62 + 5, 1.04), (118, 1.0), (300, 1.0), (top - r * 2.6, 1.05), (top - r * .5, 1.87)): m.lathe('gold', [(r * q, 0), (r * q + 2.6, 2.5), (r * q, 5)], 16, c=(0, 0, z - 2.5), caps=False)
    n = 20; h = 176.; T, U = [], []
    for i in range(n):
        a, b = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n; k = r + .7; q = [(math.cos(a) * k, math.sin(a) * k, 121), (math.cos(b) * k, math.sin(b) * k, 121), (math.cos(b) * k, math.sin(b) * k, 121 + h), (math.cos(a) * k, math.sin(a) * k, 121 + h)]; w = 1.
        for o in ((0, 1, 2), (0, 2, 3)): T.append([q[j] for j in o]); U.append([((i / n * w, 1), ((i + 1) / n * w, 1), ((i + 1) / n * w, 0), (i / n * w, 0))[j] for j in o])
    N = np.array(T) * [1, 1, 0]; m.tris('column', T, N / np.linalg.norm(N, axis=2, keepdims=True), UV=U)


# ---------------------------------------------------------------- the grand stair's carpet; lights on the balustrade
def stairrunner_(m, w=170, run=600., rise=400., k=35):
    "A carpet that goes down the grand stair: y=0 is the foot, y=run the head, under brass rods."
    go, up = run / k, rise / k; P = [(-46, .5)]
    for i in range(k): P += [(i * go - 2.0, i * up + .6), (i * go - 2.0, (i + 1) * up + .5), (i * go + go * .5, (i + 1) * up + .6)]
    P += [(run + 60, rise + .6)]; P = np.array(P); l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); L = 443 * w / 190; T, U = [], []
    for i in range(len(P) - 1):
        a, b = l[i] / L, l[i + 1] / L; f = int(min(a, b)); a, b = a - f, min(1., b - f); q = [(-w / 2, *P[i]), (w / 2, *P[i]), (w / 2, *P[i + 1]), (-w / 2, *P[i + 1])]; uv = [(0, a), (1, a), (1, b), (0, b)]
        for o in ((0, 1, 2), (0, 2, 3)): T.append([q[j] for j in o]); U.append([uv[j] for j in o])
    m.tris('rug_hall', T, UV=U); [m.tube('gold', [(-w / 2 - 6, i * go - 2.6, i * up + 1.6), (w / 2 + 6, i * go - 2.6, i * up + 1.6)], .9, 6) for i in range(k)]
@prop('effect')
def raillight(m):
    "A little lantern that stands on the end of a post, 26 high."
    m.lathe('iron', [(7, 0), (7.6, 1), (0, 2.2)], 6, caps=False); m.lathe('iron', [(0, .6), (7.6, 0), (5, 4), (2, 7), (0, 10)], 6, c=(0, 0, 19), caps=False); [m.tube('iron', [(math.cos(a) * 6.6, math.sin(a) * 6.6, 2), (math.cos(a) * 6.6, math.sin(a) * 6.6, 19.6)], .6, 3) for a in np.arange(6) * math.pi / 3]; candle_(m, (0, 0, 2), 2.2, 7, 1)
    for i in range(6): a, b = i * math.pi / 3, (i + 1) * math.pi / 3; m.quad('emberglow', [(math.cos(a) * 6.4, math.sin(a) * 6.4, 3), (math.cos(b) * 6.4, math.sin(b) * 6.4, 3), (math.cos(b) * 6.4, math.sin(b) * 6.4, 19), (math.cos(a) * 6.4, math.sin(a) * 6.4, 19)])


# ---------------------------------------------------------------- corners that belong to somebody
@prop(floor=0, hav='wood')
def desk_exact(m):
    "A desk where everything lies square to everything else: ledgers by size, seven keys in a row, a hand bell."
    table_(m, 110, 50, z=50); [bk(m, -36, -8, 50 + i * 3, 17 - i * 1.6, 22 - i * 2, 2.8, (3, 3, 5, 5, 9)[i], True) for i in range(5)]; m.box('parch', (0, 3, 50.6), (20, 28, .8), 0); [m.box('char', (0, -7 + i * 2.7, 51.1), (15, .5, .1), 0) for i in range(8)]
    for i in range(7): x = 18 + i * 4.4; ring(m, 'fgold', 1.4, .35, 50.5, (x, 12), 8, 4); m.tube('fgold', [(x, 10.6, 50.5), (x, 3, 50.5)], .35, 4); m.box('fgold', (x + .9, 4, 50.5), (1.6, 1.8, .5), 0)
    m.lathe('fgold', [(4.6, 0), (4, 2), (2.4, 5.4), (.8, 6.4), (.7, 9), (1.3, 10), (.01, 11)], 12, c=(33, -10, 50)); m.lathe('jet', [(2.6, 0), (3, 1.4), (1.4, 4)], 10, c=(14, -12, 50)); [m.tube('starch', [(14 + i, -12, 52), (17 + i * 2, -14, 62)], [.3, .1], 3) for i in range(2)]
@prop(floor=0, hav='wood')
def mendbench(m):
    "A bench with a helm taken apart on it, rivets in a dish, a hammer, a rag."
    table_(m, 120, 50, z=50); m.lathe('steel', [(9, 0), (10, 3), (10.4, 9), (8, 15), (4, 19), (.01, 20)], 14, c=(-30, 0, 50)); [m.lathe('gold', [(.9, 0), (.7, .5), (.01, .7)], 6, c=(10 + math.cos(i) * 3 * (i % 3) * .6, 10 + math.sin(i) * 3 * (i % 3) * .6, 50.8)) for i in range(14)]; m.lathe('walnut', [(4, 0), (6, 1.6), (5.6, 1.8), (3.6, .6), (.01, .6)], 12, c=(10, 10, 50))
    m.tube('oak', [(26, -14, 51.4), (44, 4, 51.4)], 1.2, 7); box(m, 'steel', (27, -13, 51.8), (11, 4.4, 4), .5, rotz(135)); cloth(m, 'plaid', [[(-2 + x, -16 + y, 50.5 + .8 * math.sin(x * .5 + y * .3)) for x in range(0, 17, 4)] for y in range(0, 15, 5)]); m.box('steel', (-4, 8, 50.8), (15, 4, .8), .2); [m.tube('steel', [(-52 + i * 5, -12, 51), (-50 + i * 5, 12, 51)], .7, 5) for i in range(3)]
@prop(floor=0, hav='wood')
def herbtable(m):
    "Pots of green things, a mortar, bunches tied up to dry on a bar over it."
    table_(m, 110, 48, z=48); [beam(m, 'oak', (s * 50, -14, 48), (s * 50, -14, 122), 4, 4, .8, up=(0, 1, 0)) for s in (-1, 1)]; beam(m, 'oak', (-54, -14, 120), (54, -14, 120), 3.4, 4, .6); g = rng(9)
    for i in range(6): x = -40 + i * 16; [leaf(m, 'moss' if i % 2 else 'green', np.array([x, -14, 116.]), np.array([g.normal(0, .25), g.normal(0, .25), -1.]), np.array([0, 1., 0]), g.uniform(16, 30), 6 if M.TOL else 4.4) for _ in range(8 if M.TOL else 12)]; m.lathe('linen', [(1.5, 0), (1.5, 2)], 5, c=(x, -14, 114), caps=False)
    leaves(m); green(m, (-34, 2, 48), 9, 17, 3, 34, 'walnut'); green(m, (-12, -2, 48), 8, 13, 4, 30, 'walnut', berries=7); m.lathe('dressed', [(5, 0), (4, 2), (7.4, 9), (6.4, 9), (4, 4), (.01, 3.4)], 14, c=(12, 4, 48)); m.tube('dressed', [(12, 4, 52), (17, 7, 62)], [1.8, 1.1], 8); [bottle(m, (28 + i * 7, -4 + (i % 2) * 9, 48), i, ('bottle', 'amber', 'red')[i % 3], .8) for i in range(4)]
@prop(floor=0)
def shellshelf(m):
    "A low wide shelf with what the sea has brought: shells, glass, a coil of rope, a lantern, a thing nobody has a name for."
    case(m, 126, 60, 24, 1, 1, crown=False, stuff=False); g = rng(14)
    for i in range(16): x = -54 + i * 7.2; m.lathe(('pearl', 'bone', 'ice', 'sea')[i % 4], [(.01, 0), (2.8, .7), (3.2, 1.6), (1.5, 3.4), (.01, 4)], 8, c=(x, 14 + g.uniform(-4, 5), 60.8 if i % 2 else 8.4))
    [ring(m, 'linen', 11 - i * .2, 1.4, 10 + i * 2.6, (-30, 13), 16, 6) for i in range(4)]; m.lathe('bottle', [(5, 0), (6, 3), (6, 9), (2, 14), (2, 19), (2.6, 20)], 12, c=(34, 13, 8)); m.lathe('pearl', [(.01, 0), (5, 1), (9, 5), (8, 10), (3, 14), (.01, 17)], 14, c=(8, 13, 60.6))
@prop(floor=0, hav='wood')
def armlow(m):
    "An armchair by a fire or a shelf: broad, low, buttoned, seat at 34."
    pad(m, 'velvet', (0, 26, 26), (46, 42, 9)); box(m, 'oak', (0, 25, 16), (54, 46, 12), 1.2, hide='z'); box(m, 'velvet', (0, 25, 24), (48, 44, 6), 1.4, hide='zxX'); [m.lathe('oakv', [(1.6, 0), (3, 3), (1.7, 6), (3.2, 10), (3.2, 11)], 7, c=(x, y, 0), caps=False) for x in (-24, 24) for y in (5, 45)]
    for s in (-1, 1): m.add(roll(46, 6.5, 'velvet'), (s * 27, 26, 46), R=rotx(-90), collide=False); box(m, 'velvet', (s * 27, 26, 34), (9, 44, 22), 1.2, hide='zZ'); boss(m, 'oak', (s * 27, 49, 46), 5.6)
    t = Mesh(); q = Polygon([(-29, 0), (29, 0), (31, 34)] + [(31 * math.cos(a), 34 + 17 * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 9 if M.TOL else 13)] + [(-31, 34)]).buffer(0); cut(t, 'velvet', q, 10, dull=1); cut(t, 'oak', q.buffer(2).difference(q.buffer(-1.4)), 11.4); [boss(t, 'gold', (x, 5, z), 1.1) for x, z in ((-14, 14), (0, 14), (14, 14), (-7, 26), (7, 26), (-14, 38), (0, 38), (14, 38))]; m.add(t, (0, 6, 36), R=rotx(7), collide=False); m.col = [bx((0, 26, 17), (30, 25, 17)), bx((0, 4, 60), (30, 7, 28))] + [bx((s * 27, 27, 43), (6, 23, 9)) for s in (-1, 1)]
def roll(l, r, mat): t = Mesh(); t.lathe(mat, [(0, -l / 2 - r * .3), (r * .8, -l / 2), (r, -l / 2 + 3), (r, l / 2 - 3), (r * .8, l / 2), (0, l / 2 + r * .3)], 11 if M.TOL else 12, caps=False); return t


# ---------------------------------------------------------------- what the winters did
def shard(g, r, mat, flat=.6):
    p = g.normal(0, 1, (11, 3)); p /= np.linalg.norm(p, axis=1, keepdims=True); p *= [r * g.uniform(.8, 1.3), r * g.uniform(.7, 1.1), r * flat * g.uniform(.8, 1.2)]; return hull_(p, mat)
def hull_(p, mat):
    import trimesh
    h = trimesh.convex.convex_hull(p); t = Mesh(); t.tris(mat, h.vertices[h.faces]); return t
@prop(floor=0)
def stones_a(m): "A heap of what used to be the vault, snow on it. 190 across, 60 high."; stones_(m, 190, 130, 56, 3)
@prop(floor=0)
def stones_b(m): "A smaller heap."; stones_(m, 120, 90, 34, 8)
def stones_(m, w, d, h, seed):
    g = rng(seed); n = int(w * d / 520)
    for i in range(n):
        a, e = g.uniform(0, 6.283), math.sqrt(g.uniform(0, 1)); x, y = math.cos(a) * e * w / 2, math.sin(a) * e * d / 2; r = g.uniform(7, 19) * (1.25 - .7 * e); z = max(0, h * (1 - e) - r * .4) * g.uniform(.4, 1); m.add(shard(g, r, 'ashlar' if g.random() < .7 else 'dressed'), (x, y, z + r * .5), R=rotz(g.uniform(0, 360)) @ rotx(g.uniform(-25, 25)), collide=False)
    drift_(m, w * 1.1, d * 1.1, h * .52, (0, 0, 0), seed + 1, half=False); m.col = [bx((0, 0, h * .3), (w * .36, d * .36, h * .3))]
@prop(floor=0)
def ribfall(m):
    "A piece of a rib that came down whole and lies on its side, 260 long."
    P = [(-130 + i * 26, 18 * math.sin(i * .32), 11 + 26 * math.sin(i / 10 * math.pi)) for i in range(11)]; m.tube('dressed', P, 14, 6); g = rng(4); [m.add(shard(g, g.uniform(6, 12), 'dressed'), (g.uniform(-120, 120), g.uniform(-30, 30), 4), collide=False) for _ in range(9)]; drift_(m, 280, 90, 17, (0, 4, 0), 6, half=False); m.col = [bx((-70, 5, 14), (56, 16, 14)), bx((70, 5, 14), (56, 16, 14)), bx((0, 12, 28), (30, 16, 14))]
def drums_(m, r=34, n=5, seed=1):
    "A column that fell: its foot still standing, the drums lying where they rolled, snow between."
    g = rng(seed); m.lathe('dressed', [(r * 1.75, 0), (r * 1.75, r * .7), (r * 1.35, r), (r * 1.45, r * 1.3), (r, r * 1.7), (r, 96), (r * .8, 101), (r * .5, 96), (.01, 104)], 16)
    y = r * 2.4
    for i in range(n): t = Mesh(); L = g.uniform(44, 62); t.lathe('dressed', [(r * .94, 0), (r, 2), (r, L - 2), (r * .9, L)], 16); a = g.uniform(-14, 14); x = g.uniform(-12, 12); m.add(t, (x, y, r * .93), R=rotz(a) @ rotx(-90), collide=False); m.col.append(bx((x, y + L / 2, r * .9), (r * .8, L / 2, r * .85))); y += L + g.uniform(3, 14)
    t = Mesh(); t.lathe('dressed', [(r, 0), (r * 1.18, 4), (r * 1.3, 40), (r * 1.95, 66), (r * 1.95, 84)], 16); m.add(t, (10, y + 10, r * 1.4), R=rotz(12) @ rotx(-78), collide=False); m.col.append(bx((10, y + 46, r), (r * 1.3, 36, r))); drift_(m, 170, y + 120, 26, (0, (y + 60) / 2, 0), seed + 3, half=False); m.col.append(bx((0, 0, 50), (r * 1.2, r * 1.2, 50)))
@prop(floor=0)
def drums(m): drums_(m)
def _drift(name, a):
    def f(m): drift_(m, a[0], a[1], a[2], (0, 0, 0), a[3], half=a[4])
    f.__name__ = name; f.__doc__ = 'Snow that came in.'; prop(floor=0)(f)
for _n, _a in dict(drift_s=(120, 60, 24, 5, True), drift_m=(230, 100, 46, 7, True), drift_l=(420, 150, 74, 9, True), snowmound=(260, 190, 34, 11, False), snowflat=(430, 330, 9, 13, False)).items(): _drift(_n, _a)
@prop()
def iciclerow(m): "Icicles along an edge, 200 long, hanging from z=0."; icicles_(m, 200, 62, 26, (0, 0, 0), 21)
@prop()
def tatter(m):
    "What is left of a long banner."
    banner_(m, 1, 94, 470, 12); k = Mesh(); P, N, U, C = [np.concatenate([q[i] for q in m.parts['banners']]) for i in range(4)]; g = rng(5); c = P.mean(1); lim = -250 - 90 * np.sin(c[:, 0] * .09) - 60 * np.sin(c[:, 0] * .23 + 1); keep = (c[:, 2] > lim) & ~((np.abs(c[:, 0] - 14) < 11) & (c[:, 2] < -160)); m.parts['banners'] = [(P[keep], N[keep], U[keep], C[keep] * .62)]; f = np.concatenate([q[0] for q in m.parts['gold']]); hi = f.mean(1)[:, 2] > -30; m.parts['gold'] = [tuple(np.concatenate([q[i] for q in m.parts['gold']])[hi] for i in range(4))]
@prop(floor=0)
def frozenbooks(m):
    "A bookcase that has come apart, what was on it frozen into one heap."
    for s in (-1, 1): beam(m, 'oakdark', (s * 60, 12, 0), (s * 56, 14, 130 if s < 0 else 78), 22, 4, .9, up=(1, 0, 0))
    for z, a in ((30, 0), (66, 7), (100, -16)): beam(m, 'oakdark', (-58, 12, z), (58 if z < 90 else 10, 12, z + a), 20, 3, .5)
    books(m, -54, 30, 20, 31.6, 30, 41, fill=.8); g = rng(6); [bk(m, g.uniform(-50, 60), g.uniform(24, 58), g.uniform(0, 5), 12, 15, 3, int(g.integers(0, 16)), True) for _ in range(16)]; drift_(m, 170, 84, 17, (0, 4, 0), 17); m.col = [bx((0, 12, 40), (60, 12, 40))]
@prop(floor=0)
def sapling(m):
    "A small pine that has seeded itself in a crack of the floor and is doing rather well. 120 high."
    m.tube('wood', [(0, 0, 0), (1, 1, 40), (0, 0, 118)], [3, 2.2, .4], 7); g = rng(33)
    for i in range(13): z = 22 + i * 7.6; r = (122 - z) * .42 + 3; k = 9; [leaf(m, 'moss', np.array([0, 0, z]), np.array([math.cos(a), math.sin(a), -.18 + .3 * i / 13]), np.array([0, 0, 1.]), r, r * .42) for a in np.arange(k) * 2 * math.pi / k + i * .7 + g.uniform(0, .3)]
    leaves(m); drift_(m, 90, 90, 9, (0, 0, 0), 4, half=False); [m.add(shard(g, 7, 'flags'), (math.cos(a) * 17, math.sin(a) * 17, 2), collide=False) for a in np.arange(6) * 1.05]


# ---------------------------------------------------------------- what mending looks like
@prop(floor=0)
def scaffold(m):
    "Poles, planks and a ladder: 300 long, 90 deep, decks at 200 and 400, poles to 470."
    g = rng(3)
    for x in (-145, 0, 145):
        for y in (-40, 40): m.tube('timber', [(x, y, 0), (x + g.uniform(-3, 3), y, 470)], 4.4, 7); m.box('timber', (x, y, 1.5), (18, 18, 3), .5)
    for z in (190, 390):
        for y in (-40, 40): m.tube('timber', [(-158, y, z), (158, y, z + g.uniform(-2, 2))], 3.6, 6)
        for x in (-145, 0, 145): m.tube('timber', [(x, -52, z + 6), (x, 52, z + 6)], 3.4, 6); [m.lathe('linen', [(6.4, 0), (6.8, 2), (6.8, 7), (6.4, 9)], 8, c=(x, y, z - 2), caps=False) for y in (-40, 40)]
        for i in range(5): beam(m, 'boards', (-152 + g.uniform(-6, 6), -36 + i * 18, z + 11.6), (152 + g.uniform(-6, 6), -36 + i * 18, z + 11.6), 16.6, 3, .4)
    for y in (-40, 40): m.tube('timber', [(-145, y, 30), (0, y, 186)], 3, 6); m.tube('timber', [(0, y, 230), (145, y, 386)], 3, 6); m.tube('timber', [(-156, y, 450), (156, y, 450)], 3, 6)
    for z0, x0 in ((0, 60), (200, -90)):
        for s in (-1, 1): m.tube('oak', [(x0 + s * 13, 58, z0), (x0 + s * 13, 44, z0 + 226)], 2.4, 6)
        for i in range(12): t = (i + .6) / 12.4; m.tube('oak', [(x0 - 13, 58 - 14 * t, z0 + 226 * t), (x0 + 13, 58 - 14 * t, z0 + 226 * t)], 1.5, 5)
    m.lathe('oakv', [(9, 0), (11, 18), (10, 18), (8.6, 3), (.01, 3)], 12, c=(-80, 0, 203)); m.tube('linen', [(-150, 52, 398), (-150, 60, 300), (-150, 56, 214)], 1, 5); m.col = [bx((x, y, 235), (5, 5, 235)) for x in (-145, 0, 145) for y in (-40, 40)] + [bx((0, 0, z + 10), (156, 46, 5)) for z in (190, 390)]
@prop(floor=0)
def timberstack(m):
    "New beams and boards, stacked with laths between them, 230 long."
    g = rng(5)
    for i in range(3):
        for j in range(4): beam(m, 'oak', (-115 + g.uniform(-7, 7), -30 + j * 20, 11 + i * 17), (115 + g.uniform(-7, 7), -30 + j * 20 + g.uniform(-1, 1), 11 + i * 17), 15, 13, 1)
        [m.box('timber', (x, 0, 3 + i * 17), (4, 78, 3), .3) for x in (-80, 0, 80)]
    [beam(m, 'boards', (-100 + g.uniform(-8, 8), -22 + j * 15, 54 + k * 2.6), (96 + g.uniform(-8, 8), -22 + j * 15, 54 + k * 2.6), 13, 2.4, .3) for j in range(4) for k in range(2)]; m.col = [bx((0, 0, 28), (118, 40, 28))]
@prop(floor=0)
def sawhorse(m):
    "Two trestles with a beam across, a saw in it, shavings under."
    for x in (-52, 52): [beam(m, 'timber', (x + s * 5, t * 24, 0), (x + s * 2, t * 5, 48), 5, 4, .6, up=(1, 0, 0)) for s in (-1, 1) for t in (-1, 1)]; beam(m, 'timber', (x, -26, 50), (x, 26, 50), 9, 7, .8)
    beam(m, 'oak', (-96, 0, 60), (92, 0, 60), 13, 13, 1); t = Mesh(); cut(t, 'steel', [(0, 0), (56, 3), (56, 8), (0, 16)], .5, dull=1); t.box('oak', (-6, 0, 8), (13, 2, 15), .8); m.add(t, (26, 0, 62), R=rotz(80) @ roty(-14), collide=False); g = rng(2); [m.tube('honey', [(p[0], p[1], .5), (p[0] + 2, p[1] + 1.6, 2.4), (p[0] + 4, p[1], .8)], [.4, .8, .3], 4) for p in g.normal(0, 1, (34, 2)) * [44, 18]]; m.col = [bx((0, 0, 33), (94, 14, 33))]
@prop(floor=0)
def stoneyard(m):
    "Cut stones waiting, a drum for a column, a mallet and chisels, a bucket of lime."
    for x, y, z, a in ((-50, 0, 14, 4), (-8, 6, 14, -6), (-30, 2, 42, 10)): box(m, 'dressed', (x, y, z), (38, 30, 27), 1.4, rotz(a), 1)
    m.lathe('dressed', [(32, 0), (34, 2), (34, 40), (31, 42), (.01, 42)], 16, c=(62, 0, 0)); m.lathe('oakv', [(9, 0), (11, 18), (10, 18), (9.6, 13), (.01, 13)], 12, c=(18, 36, 0)); m.lathe('lime', [(10, 13.4), (.01, 13.6)], 12, c=(18, 36, 0), caps=False); m.tube('oak', [(52, -6, 45), (76, 8, 45)], 1.4, 6); m.lathe('oak', [(5, -8), (6, -6), (6, 6), (5, 8)], 10, c=(76, 8, 47), R=rotx(90)); [m.tube('steel', [(48 + i * 5, 12, 43.2), (56 + i * 5, 24, 43.2)], .8, 5) for i in range(3)]; m.col = [bx((-28, 3, 28), (44, 18, 28)), bx((62, 0, 21), (30, 30, 21))]
@prop()
def tarp(m):
    "Sailcloth hung on a rope between two walls or posts, 300 by 260, hanging from z=0."
    m.tube('linen', [(-156, 0, 2), (-60, 0, -5), (60, 0, -5), (156, 0, 2)], 1.1, 5); g = rng(4); cloth(m, 'linen', [[(x, 7 * math.sin(x * .06 + 1) * t + 3 * math.sin(x * .17) * t, -4 - 250 * t - 8 * (1 - (x / 150) ** 2) * (1 - t)) for x in np.linspace(-148, 148, 27)] for t in (0, .15, .4, .7, 1)])


# ---------------------------------------------------------------- when it is all awake
@prop('effect')
def floatcandles(m):
    "Candles that hang in the air with nothing under them, spread over 420 by 420, from z=0 to 150."
    g = rng(77); P = []
    while len(P) < 26:
        q = (g.uniform(-205, 205), g.uniform(-205, 205))
        if all(math.dist(q, p) > 52 for p in P): P.append(q)
    for i, (x, y) in enumerate(P): candle_(m, (x, y, g.uniform(0, 150)), g.uniform(2.2, 3.4), g.uniform(11, 24), i, n=5, drip=i % 3 == 0, foot=True)
@prop('effect')
def floorstar(m):
    "Lines of light in the floor: a wheel of knots, 520 across."
    for r in (250, 214, 66): lightline(m, circ(r, 48, .6), 15, True)
    for i in range(6): a = i * math.pi / 3; lightline(m, [((140 + 74 * math.cos(t)) * math.cos(a) - 74 * math.sin(t) * math.sin(a), (140 + 74 * math.cos(t)) * math.sin(a) + 74 * math.sin(t) * math.cos(a), .7) for t in np.linspace(0, 2 * math.pi, 25)[:-1]], 7, True)
def lightline(m, path, w, closed=False):
    P = np.array(path, float); n = len(P); T, U = [], []; pre = lambda i: P[i % n] if closed else P[min(max(i, 0), n - 1)]; l = 0.
    side = [np.cross((0, 0, 1.), (pre(i + 1) - pre(i - 1))) for i in range(n)]; side = [q / np.linalg.norm(q) * w / 2 for q in side]
    for i in range(n if closed else n - 1):
        j = (i + 1) % n; d = float(np.linalg.norm(P[j] - P[i])); q = [P[i] - side[i], P[j] - side[j], P[j] + side[j], P[i] + side[i]]; u = [(l, 1), (l + d / 160, 1), (l + d / 160, 0), (l, 0)]; l += d / 160
        if np.cross(q[1] - q[0], q[2] - q[0])[2] < 0: q, u = q[::-1], u[::-1]
        for o in ((0, 1, 2), (0, 2, 3)): T.append([q[k] for k in o]); U.append([u[k] for k in o])
    m.tris('floorlight', T, UV=U)
@prop('effect')
def floorring(m): "One ring of it round the foot of a column."; lightline(m, circ(84, 40, .6), 12, True)
@prop('effect')
def floorline(m): "One straight line of it, 450 long, along y."; lightline(m, [(0, y, .6) for y in np.linspace(-225, 225, 6)], 14)


# ---------------------------------------------------------------- stand-ins, for pictures only: these pieces are Skyrim's own and aren't here
def ware(m, n):
    k = 'silver' if n.startswith('Silver') else 'glaze' if n.startswith('Glazed') else 'steel'
    k = {'silver': 'steel', 'glaze': 'sea', 'steel': 'steel'}[k] if k not in M.MATS else k
    if 'Plate01' in n: m.lathe(k, [(7, 0), (8, .4), (11.6, 1.5), (11.6, 1.9), (7.6, .9), (.01, .8)], 24)
    elif 'Platter' in n: t = Mesh(); t.lathe(k, [(9, 0), (10, .4), (13, 1.8), (13, 2.2), (9, 1), (.01, .9)], 24); P, N, U, C = t.get(k); m.parts[k] = [(P * [1.55, 1, 1], N, U, C)]
    elif 'Bowl' in n: m.lathe(k, [(3.4, 0), (3.6, .6), (7, 3), (8.4, 6), (8, 6.2), (6.4, 3.4), (.01, 1.4)], 20)
    elif 'Goblet' in n: m.lathe(k, [(3.4, 0), (3, .5), (.8, 1.4), (.7, 5), (2.4, 7), (3.4, 10), (3.3, 13), (3, 13), (3, 10), (.01, 7.6)], 16)
    elif 'Cup' in n: m.lathe(k, [(2.8, 0), (3.2, .5), (3.5, 6), (3.2, 6), (2.9, 1), (.01, .9)], 16)
    elif 'Jug' in n: s = 1.25 if 'Large' in n or 'Silver' in n else .85; m.lathe(k, [(4 * s, 0), (6.6 * s, 4 * s), (6.8 * s, 8 * s), (4 * s, 14 * s), (3 * s, 18 * s), (4 * s, 21 * s), (3.6 * s, 21 * s), (2.6 * s, 18 * s), (.01, 17 * s)], 18); m.tube(k, [(3 * s, 0, 19 * s), (9 * s, 0, 17 * s), (9 * s, 0, 10 * s), (6.4 * s, 0, 7 * s)], .7 * s, 6)
    elif 'Pot' in n: m.lathe(k, [(5, 0), (9, 3), (10, 9), (8, 14), (7, 15), (6.6, 14), (.01, 12)], 20)
    elif 'Fork' in n: m.tube(k, [(0, -8, .5), (0, 3, .5)], .5, 5); [m.tube(k, [(0, 3, .5), (x, 5, .5), (x, 9, .7)], .28, 4) for x in (-1, 0, 1)]
    elif 'Knife' in n: m.tube(k, [(0, -9, .5), (0, -1, .5)], .7, 5); m.box(k, (0, 4, .5), (1.5, 11, .4), .1)
    elif 'Candle' in n: m.lathe(k, [(5, 0), (4.4, 1), (1.2, 3), (1, 12), (2.6, 13), (2.4, 15), (.01, 14)], 14); m.lathe('wax', [(1.4, 0), (1.3, 12), (.01, 13)], 9, c=(0, 0, 14))
@prop('static', 'metal')
def tablefork(m):
    "A plain steel fork with three teeth, lying on a table, 15 long, the teeth toward +y."
    R = rotz(90) @ rotx(90); w = 1.05; q = [(-7.4, -.5), (-6.8, -.72), (-1.2, -.36), (1.6, -.4), (3.2, -w), (7.4, -w), (7.4, -.62), (4., -.55), (4., -.22), (7.6, -.2), (7.6, .2), (4., .22), (4., .55), (7.4, .62), (7.4, w), (3.2, w), (1.6, .4), (-1.2, .36), (-6.8, .72), (-7.4, .5)]
    cut(m, 'steel', q, .34, (0, 0, .25), R=R, bev=.08)
@prop('static', 'metal')
def tableknife(m):
    "A plain table knife with a dark wooden handle, 16 long, the point toward +y."
    R = rotz(90) @ rotx(90); cut(m, 'steel', [(-1.6, -.45), (5.6, -.8), (7.4, -.5), (8., .2), (7.8, .55), (-1.6, .55)], .26, (0, 0, .25), R=R, bev=.06); box(m, 'oakdark', (0, -4.6, .5), (1.25, 6.2, .9), .3)
WARE = ('SilverPlate01', 'SilverPlatter01', 'SilverBowl01', 'SilverBowl02', 'SilverGoblet01', 'SilverGoblet02', 'SilverJug01', 'SilverCandleStick01Off', 'SilverCandleStick02Off', 'SilverCandleStick03Off', 'GlazedPlate01', 'GlazedBowl01', 'GlazedBowl02', 'GlazedCup01', 'GlazedGoblet01', 'GlazedJugLarge01', 'GlazedJugLarge01Nordic', 'GlazedJugSmall01', 'GlazedJugSmall01Nordic', 'GlazedPot01', 'GlazedPot02', 'BasicFork01', 'BasicKnife01')
@prop(floor=0, hav='cloth')
def tablerunner(m):
    "A runner for the long table: a strip of the carpet-maker's best, fringed, hanging a little over both ends. 34 by 420, for a table 372 long."
    n = 30; xs = np.linspace(-210, 210, n + 1); z = lambda x: .45 if abs(x) < 185.6 else .45 - (abs(x) - 185.6) * .98; X = lambda x: x if abs(x) < 185.6 else math.copysign(185.6 + min(1.2, (abs(x) - 185.6)), x); T, U = [], []
    for a, b in zip(xs[:-1], xs[1:]):
        q = [(X(a), -17, z(a)), (X(b), -17, z(b)), (X(b), 17, z(b)), (X(a), 17, z(a))]; uv = [(0, a / 90), (0, b / 90), (1, b / 90), (1, a / 90)]; uv = [((v % 1) * 0 + .5 + (v) * .12, .02 + u * .96) for u, v in uv]
        for o in ((0, 1, 2), (0, 2, 3)): T.append([q[k] for k in o]); U.append([uv[k] for k in o])
    m.tris('velvet', T); [m.tris('gold', [[(x0, s * 15, .6), (x1, s * 15, .6), (x1, s * 16.4, .6)], [(x0, s * 15, .6), (x1, s * 16.4, .6), (x0, s * 16.4, .6)]]) for s in (-1, 1) for x0, x1 in ((-185, 185),)]; [m.tube('gold', [(s * 186.8, y, -23.6), (s * 186.8, y, -30)], [.5, .3], 4) for s in (-1, 1) for y in np.linspace(-16, 16, 12)]
def hallsnow_(m):
    g = rng(12)
    for k in range(6):
        a = k * 1.13; x, y = (0, 0) if not k else (math.cos(a * 2) * 90 * math.sqrt(k), math.sin(a * 2) * 130 * math.sqrt(k)); w = 210; c, s = math.cos(a) * w, math.sin(a) * w; u = g.uniform(0, 1); v = g.uniform(0, 1)
        m.quad('snow', [(x - c, y - s, 0), (x + c, y + s, 0), (x + c, y + s, 1450), (x - c, y - s, 1450)], uv=((u, v + 7.), (u + 1.7, v + 7.), (u + 1.7, v), (u, v)), two=True)
def runner_(m, w=110, l=440, mat='rug_song', fringe=True):
    "A long narrow carpet, its pattern coming round again every four widths."
    n = max(1, round(l / (w * 3.2))); d = l / n
    for i in range(n): t = Mesh(); rug_(t, mat, w, d - .4, False); m.add(t, (0, -l / 2 + d * (i + .5), 0), collide=False)
    m.tris('linen', [[(x, s * l / 2, .5), (x + 2.2, s * l / 2, .5), (x + 1.1 + s * .6, s * (l / 2 + 5), .25)][::s] for s in (-1, 1) for x in np.arange(-w / 2 + 1, w / 2 - 2, 3.4)])
@prop('effect', flow={'snow': ('v', -1., 4.5)})
def hallsnow(m): "Snow coming down through the hole in the great roof, 1450 high. It really falls, two thirds of a metre a second."; hallsnow_(m)
def veil_(m):
    "Northern lights that have come indoors: two curtains wandering along the vault, 1700 long, from 1130 to 1430 up. Middle at 0, 0."
    for k, (z0, z1, a, p) in enumerate(((1150, 1400, 150, 0.), (1190, 1440, 110, 1.9))):
        Y = np.linspace(-850, 850, 40); X = a * np.sin(Y / 310 + p) + 40 * np.sin(Y / 97 + p); d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]); U = d / d[-1] * 3.
        for i in range(39): q = [(X[i], Y[i], z0 + 30 * math.sin(i * .5)), (X[i + 1], Y[i + 1], z0 + 30 * math.sin(i * .5 + .5)), (X[i + 1], Y[i + 1], z1), (X[i], Y[i], z1)]; m.quad('aurora', q, uv=((U[i] + k * .4, 1), (U[i + 1] + k * .4, 1), (U[i + 1] + k * .4, 0), (U[i] + k * .4, 0)), two=True)
@prop('effect', flow={'aurora': ('u', 1., 210.)})
def veil(m): "It drifts the length of itself in ten minutes."; veil_(m)
@prop('effect')
def veil_still(m): "For those who would rather it stood still."; veil_(m)
OWN = {k for k in REG if k not in _BEFORE}
