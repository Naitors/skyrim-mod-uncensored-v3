"""Builds the castle's walls, floors, vaults, ribs, stairs, galleries, columns and windows from the plan (castle.py, layout.REGIONS),
and what a foot meets of them. A wall is a flat shape, cut by whatever opens in it, so an arch, a door and a window are all one job."""
import re, json, math, os, sys
import numpy as np, triangle
from shapely.geometry import Polygon, MultiPolygon, box, LineString, Point
from shapely.ops import unary_union
import layout as L, castle as C, meshlib as M
from meshlib import Mesh

STEP = 128        # shading vertices at least this often
T_ = 10           # half the thickness of a wall's collision
SIDES = {'x0': ('x', 0, 1), 'x1': ('x', 1, -1), 'y0': ('y', 2, 1), 'y1': ('y', 3, -1)}  # side: plane, index in the region, which way it faces
z0_ = lambda n: C.Z0.get(n, 0)
ROUND = 1.6       # how pointed the vaults are: 1 is a half circle


def arch(t, r=ROUND): return np.sqrt(np.clip(r * r - (np.abs(t) + r - 1) ** 2, 0, None)) / math.sqrt(2 * r - 1)
def slope(t, r=ROUND): h = np.sqrt(np.clip(r * r - (np.abs(t) + r - 1) ** 2, 1e-4, None)); return -np.sign(t) * (np.abs(t) + r - 1) / h / math.sqrt(2 * r - 1)
def samples(n=9): return np.sin(np.linspace(-1, 1, 2 * n + 1) * math.pi / 2) ** 1  # closer together where the arch is steep


def climb(n, u, axis):
    "How high the floor is in a stair with walls."
    s = C.SLOPE.get(n)
    if not s: return z0_(n)
    a, u0, z0, u1, z1, _ = s; return z0 + (z1 - z0) * (u - u0) / (u1 - u0) if axis == a else None


def shape(n, side):
    "The whole of one side of a room as a flat shape (along the wall, height)."
    r = L.REGIONS[n]; ax, i, _ = SIDES[side]; lo, hi = (r[2], r[3]) if ax == 'x' else (r[0], r[1]); v = C.VAULTS.get(n)
    if n in C.SLOPE:
        a, u0, za, u1, zb, h = C.SLOPE[n]
        if (ax == 'x') == (a == 'y'): return Polygon([(u0, za), (u1, zb), (u1, zb + h), (u0, za + h)])
        z = za if abs(r[i] - u0) < 1 else zb; return box(lo, z, hi, z + h)
    if not v: return box(lo, z0_(n), hi, r[4])
    p = [(lo, z0_(n))] + [(hi, z0_(n))]; cuts = v['ys'] if ax == 'x' else v['xs']; top = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        for t in samples(): top.append(((a + b) / 2 + t * (b - a) / 2, v['spring'] + (r[4] - v['spring']) * float(arch(t))))
    top = [q for k, q in enumerate(top) if not k or abs(q[0] - top[k - 1][0]) > 1e-6]; return Polygon(p + top[::-1])


def pointed(at, sill, w, spring, top, n=7):
    s = np.sin(np.linspace(-1, 1, 2 * n + 1) * math.pi / 2); return Polygon([(at - w / 2, sill), (at + w / 2, sill)] + [(at - t * w / 2, spring + (top - spring) * float(arch(t))) for t in s])
def window(w): return pointed(w['at'], w['sill'], w['w'], w['spring'], w['top'])


def beside(n, side):
    "The rooms that open on this side."
    ax, i, sg = SIDES[side]; r = L.REGIONS[n]; opp = {'x0': 'x1', 'x1': 'x0', 'y0': 'y1', 'y1': 'y0'}[side]
    return [(o, opp) for o, q in L.REGIONS.items() if o != n and abs(q[SIDES[opp][1]] - r[i]) < .5]


def wall(n, side):
    w = shape(n, side); hole = [shape(o, s) for o, s in beside(n, side)] + [window(q) for q in C.WINDOWS if q['n'] == n and q['side'] == side]
    return w.difference(unary_union(hole)) if hole else w


def polys(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if isinstance(p, Polygon) and p.area > 4]
def dense(ring, step=STEP):
    "Points on a ring, with more of them where a straight run crosses the grid, so that neighbours meet at the same places."
    out = []; c = [tuple(q[:2]) for q in ring]
    for a, b in zip(c[:-1], c[1:]):
        out.append(a); flat = [k for k in (0, 1) if abs(a[k] - b[k]) < 1e-6]
        if len(flat) == 1:
            k = 1 - flat[0]; lo, hi = sorted((a[k], b[k])); g = np.arange(math.ceil((lo + 6) / step) * step, hi - 6, step); g = g if a[k] < b[k] else g[::-1]
            out += [tuple((float(v), a[1]) if k == 0 else (a[0], float(v))) for v in g]
    return out


def triangles(p, step=STEP, inner=True):
    "One flat shape in triangles, no new points on its edge."
    V, S, H = [], [], []
    def ring(c):
        c = [q for k, q in enumerate(c) if math.dist(q, c[k - 1]) > .2]; k = len(V); V.extend(c); S.extend((k + i, k + (i + 1) % len(c)) for i in range(len(c)))
    ring(dense(p.exterior.coords, step))
    for h in p.interiors: ring(dense(h.coords, step)); H.append(Polygon(h).representative_point().coords[0])
    if inner:  # and a grid of points inside
        a, b, c, d = p.bounds; g = [(x, y) for x in np.arange(math.ceil(a / step) * step, c, step) for y in np.arange(math.ceil(b / step) * step, d, step)]; q = p.buffer(-step * .22)
        if not q.is_empty: V += [k for k in g if q.contains(Point(k))]
    d = dict(vertices=V, segments=S); H and d.update(holes=H); t = triangle.triangulate(d, 'pYY'); v, f = t['vertices'], t['triangles']; a = v[f]
    cr = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]); f = np.where((cr < 0)[:, None], f[:, ::-1], f); return v[f][np.abs(cr) > 1e-3]


def rects(p, size=96):
    "A flat shape as few boxes as will do, for collision: rows between its own corners. Arches are taken in steps."
    if p.is_empty: return []
    R = [list(r.coords) for g in polys(p) for r in [g.exterior, *g.interiors]]; pts = [q for r in R for q in r]
    for r in R:  # an edge that climbs, the wall beside a stair: in rows no higher than a step is wide, or one box in its middle would be all there is of it
        for a, b in zip(r[:-1], r[1:]):
            if min(abs(a[0] - b[0]), n := abs(a[1] - b[1])) > 26: pts += [(0, a[1] + (b[1] - a[1]) * i / math.ceil(n / 25)) for i in range(1, math.ceil(n / 25))]
    zs = sorted({round(q[1], 1) for q in pts}); keep = [zs[0]]
    for z in zs[1:]:
        if z - keep[-1] > 24 or z == zs[-1]: keep.append(z)
    out = []; live = {}
    for a, b in zip(keep[:-1], keep[1:]):
        m = (a + b) / 2; row = p.intersection(LineString([(-1e5, m), (1e5, m)])); now = {}
        for s in (row.geoms if hasattr(row, 'geoms') else [row]):
            if s.is_empty or s.length < 2: continue
            k = (round(s.bounds[0]), round(s.bounds[2])); now[k] = [live[k][0], b] if k in live else [a, b]
        out += [(*k, *v) for k, v in live.items() if k not in now]; live = now
    return out + [(*k, *v) for k, v in live.items()]


class Shell:
    def __init__(s): s.chunks = {}; s.keep = []; s.tag = None  # tag: the stages a piece is there in, like 's12' (dress.py)

    def cuts(s, n):
        "Where a room is cut into pieces, so that few lights touch each and what is out of sight isn't drawn."
        x0, x1, y0, y1, h = L.REGIONS[n][:5]; v = C.VAULTS.get(n); q = 560
        f = lambda a, b, c: list(c) if c and max(np.diff(c)) < 700 else [a + (b - a) * i / max(1, round((b - a) / q)) for i in range(max(1, round((b - a) / q)) + 1)]
        if n in C.ROOM: return [x0, (x0 + x1) / 2, x1], [y0, (y0 + y1) / 2, y1], [z0_(n), h]  # in quarters
        zz = [z0_(n), h] if h - z0_(n) < 700 else [z0_(n), z0_(n) + (656 if n == 'H' else 420), h]
        return f(x0, x1, v and v['xs']), f(y0, y1, v and v['ys']), zz

    def chunk(s, n, x, y, z):
        c = s.cuts(n) if n not in s.__dict__ else s.__dict__[n]; s.__dict__[n] = c; i = tuple(int(np.clip(np.searchsorted(a, p, 'right') - 1, 0, len(a) - 2)) for a, p in zip(c, (x, y, z))); k = (n, *i, *([s.tag] if s.tag else []))
        if k not in s.chunks: s.chunks[k] = Mesh(f'TM_{n}_{i[0]}{i[1]}{i[2]}' + (f'_{s.tag}' if s.tag else ''))
        return s.chunks[k]

    def flat(s, n, mat, p, put, face, cut, step=STEP):
        "A flat shape on its plane: `put` turns its two numbers into a place, `face` is the way it looks, `cut` the grid it is cut to."
        for a, b in zip(cut[0][:-1], cut[0][1:]):
            for c, d in zip(cut[1][:-1], cut[1][1:]):
                for q in polys(p.intersection(box(a, c, b, d))):
                    t = triangles(q, step); P = put(t.reshape(-1, 2)).reshape(-1, 3, 3); g = np.cross(P[0, 1] - P[0, 0], P[0, 2] - P[0, 0]); P = P if g @ face > 0 else P[:, ::-1]; m = P.reshape(-1, 3).mean(0); s.chunk(n, *m).tris(mat, P)

    def tri(s, n, mat, P, N=None, UV=None):
        P = np.asarray(P, float).reshape(-1, 3, 3); m = P.mean(1); k = [s.chunk(n, *q) for q in m]
        for c in {id(q): q for q in k}.values():
            i = [j for j, q in enumerate(k) if q is c]; c.tris(mat, P[i], None if N is None else np.asarray(N, float).reshape(-1, 3, 3)[i], None if UV is None else np.asarray(UV, float).reshape(-1, 3, 2)[i])

    def solid(s, n, mat, c, size, bevel=2, collide=False): s.chunk(n, *c).box(mat, c, size, bevel, collide=collide)
    def bar(s, n, c, half): s.chunk(n, *c).col.append(('box', np.asarray(c, float), np.asarray(half, float), np.eye(3)))

    # ---- parts
    def walls(s, n):
        ws, _, _, _ = C.STYLE[L.REGIONS[n][5]]; cx, cy, cz = s.cuts(n); r = L.REGIONS[n]
        for side, (ax, i, sg) in SIDES.items():
            w = wall(n, side); at = r[i]
            if w.is_empty: continue
            put = (lambda q: np.c_[np.full(len(q), at), q]) if ax == 'x' else (lambda q: np.c_[q[:, 0], np.full(len(q), at), q[:, 1]]); face = np.array([sg, 0, 0.] if ax == 'x' else [0, sg, 0.])
            if n in C.SLOPE: s.flat(n, ws, w, put, face, ((-1e5, 1e5), (-1e5, 1e5)))
            else: s.flat(n, ws, w, put, face, (cy if ax == 'x' else cx, cz))
            solid = unary_union([w] + [window(q) for q in C.WINDOWS if q['n'] == n and q['side'] == side])  # a pane is as good as a wall to a foot
            for a, b, c, d in rects(solid):
                for k in range(m := max(1, round((b - a) / 700))): e, f = a + (b - a) * k / m, a + (b - a) * (k + 1) / m; q, h = ((at - sg * T_, (e + f) / 2, (c + d) / 2), (T_, (f - e) / 2, (d - c) / 2)) if ax == 'x' else (((e + f) / 2, at - sg * T_, (c + d) / 2), ((f - e) / 2, T_, (d - c) / 2)); s.chunk(n, q[0] + (sg * (T_ + 1) if ax == 'x' else 0), q[1] + (0 if ax == 'x' else sg * (T_ + 1)), q[2]).col.append(('box', np.array(q, float), np.array(h, float), np.eye(3)))
            if n in C.SLOPE: continue
            st = r[5]
            def line(z, prof, mat, uvh=None):
                g = w.intersection(LineString([(-1e5, z + .5), (1e5, z + .5)]))
                for q in (g.geoms if hasattr(g, 'geoms') else [g]):
                    if q.length > 6: s.strip(n, mat, ax, at, q.bounds[0], q.bounds[2], sg, [(d, z + e) for d, e in prof], uvh)
            z = z0_(n)
            if st == 'rough' or st == 'grotto': line(z, [(6, 0), (5, 11), (0, 15)], 'rough')
            elif r[4] - z > 260: line(z, [(10, 0), (10, 22), (6, 27), (6, 33), (0, 37)], 'trim' if st == 'blocks' else 'dressed')
            else: line(z, [(5, 0), (5, 12), (0, 16)], 'trim' if st == 'blocks' else 'dressed')
            v = C.VAULTS.get(n)
            if v and v['spring'] - z > 200: line(v['spring'] - 26, [(0, 0), (7, 5), (7, 11), (12, 15), (12, 22), (0, 26)], 'trim' if st == 'blocks' else 'dressed')
            if n in ('H', 'F', 'A', 'B', 'D'): line({'H': 300, 'F': 330, 'A': 262, 'B': 330, 'D': 300}[n], [(3.5, 0), (3.5, 34)], 'carve', 34); line({'H': 334, 'F': 364, 'A': 296, 'B': 364, 'D': 334}[n], [(3.5, 0), (9, 2), (9, 9), (0, 13)], 'trim' if st == 'blocks' else 'dressed')

    def strip(s, n, mat, ax, at, lo, hi, sg, prof, uvh=None):
        "A moulding along a wall: a profile of (how far out, how high), bottom to top."
        cu = [lo] + [v for v in np.arange(math.ceil((lo + 8) / 160) * 160, hi - 8, 160)] + [hi]; l = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(prof[:-1], prof[1:])])]); P, U = [], []
        for a, b in zip(cu[:-1], cu[1:]):
            for i in range(len(prof) - 1):
                q, uv = [], []
                for u, k in ((a, i), (b, i), (b, i + 1), (a, i + 1)): d, z = prof[k]; q.append((at + sg * d, u, z) if ax == 'x' else (u, at + sg * d, z)); t = u * (sg if ax == 'x' else -sg); uv.append((t / (2 * uvh), .5 * (1 - l[k] / l[-1])) if uvh else (t / M.MATS[mat][1], -l[k] / M.MATS[mat][1]))
                if (ax == 'x') != (sg > 0): q, uv = q[::-1], uv[::-1]
                P += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; U += [[uv[0], uv[1], uv[2]], [uv[0], uv[2], uv[3]]]
        s.tri(n, mat, P, UV=U)

    def floors(s, n):
        _, fl, ce, _ = C.STYLE[L.REGIONS[n][5]]; x0, x1, y0, y1, h = L.REGIONS[n][:5]; z = z0_(n); cx, cy, _ = s.cuts(n)
        if n in C.SLOPE: return s.steps_between_walls(n, fl, ce)
        P = box(x0, y0, x1, y1).difference(unary_union([box(a, c, b, d) for a, b, c, d in C.HOLES.get(n, [])])) if n in C.HOLES else box(x0, y0, x1, y1)
        s.flat(n, fl, P, lambda q: np.c_[q, np.full(len(q), float(z))], np.array([0, 0, 1.]), (cx, cy))
        for q in rects(P): 
            for a, b in zip(cx[:-1], cx[1:]):
                e, f = max(a, q[0]), min(b, q[1])
                if f > e: s.bar(n, ((e + f) / 2, (q[2] + q[3]) / 2, z - 12), ((f - e) / 2, (q[3] - q[2]) / 2, 12))
        if n in C.OPEN: return
        if n in C.VAULTS: s.vault(n, ce); s.bar(n, ((x0 + x1) / 2, (y0 + y1) / 2, h + 14), ((x1 - x0) / 2, (y1 - y0) / 2, 12)); return
        up = [(o, q) for o, qs in C.HOLES.items() for q in qs if L.REGIONS[o][0] < (x0 + x1) / 2 < L.REGIONS[o][1] and L.REGIONS[o][2] < (y0 + y1) / 2 < L.REGIONS[o][3] and 0 < z0_(o) - h < 60]; Q = box(x0, y0, x1, y1)
        for o, (a, b, c, d) in up:  # a stair goes up through it
            Q = Q.difference(box(a, c, b, d)); lo, hi = h, z0_(o)
            for ax, at, e, f, sg in (('x', a, c, d, 1), ('x', b, c, d, -1), ('y', c, a, b, 1), ('y', d, a, b, -1)): s.flat(n, C.STYLE[L.REGIONS[n][5]][0], box(e, lo, f, hi), (lambda q, at=at: np.c_[np.full(len(q), at), q]) if ax == 'x' else (lambda q, at=at: np.c_[q[:, 0], np.full(len(q), at), q[:, 1]]), np.array([sg, 0, 0.] if ax == 'x' else [0, sg, 0.]), ((-1e5, 1e5), (-1e5, 1e5)))
        s.flat(n, ce, Q, lambda q: np.c_[q, np.full(len(q), float(h))], np.array([0, 0, -1.]), (cx, cy))
        for q in rects(Q): s.bar(n, ((q[0] + q[1]) / 2, (q[2] + q[3]) / 2, h + 8), ((q[1] - q[0]) / 2, (q[3] - q[2]) / 2, 7))

    def vault(s, n, mat):
        v = C.VAULTS[n]; S, H = v['spring'], L.REGIONS[n][4] - v['spring']; xs, ys = v['xs'], v['ys']; sc = M.MATS[mat][1]; big = xs[-1] - xs[0] > 900; t = samples(9 if big else 7); m = len(t) // 2; rib = C.STYLE[L.REGIONS[n][5]][3]
        k = np.linspace(0, 1, 7 if big else 5)
        for x0, x1 in zip(xs[:-1], xs[1:]):
            for y0, y1 in zip(ys[:-1], ys[1:]):
                cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; P, N, U = [], [], []
                L_ = lambda half: np.concatenate([[0], np.cumsum(np.hypot(np.diff(t) * half, np.diff(arch(t)) * H))])
                for along in (0, 1):  # two tunnels crossing; each keeps the part above the other
                    h_, d_ = (a, b) if along == 0 else (b, a); l = L_(h_)
                    for sg in (-1, 1):
                        def at(i, j):  # across the tunnel, then from the crossing out to the wall
                            w = float(t[i]); e = abs(w) + (1 - abs(w)) * k[j]; u, w2 = w * h_, sg * e * d_; g = float(slope(w)) * H / h_; q = math.sqrt(1 + g * g); z = S + H * float(arch(w)); nn = (g / q, 0, -1 / q)
                            return ((cx + u, cy + w2, z), nn, (w2 / sc, l[i] / sc)) if along == 0 else ((cx + w2, cy + u, z), (0, g / q, -1 / q), (w2 / sc, l[i] / sc))
                        for i in range(len(t) - 1):
                            for j in range(len(k) - 1):
                                q = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]
                                for c in ((0, 1, 2), (0, 2, 3)):
                                    p = np.array([q[e][0] for e in c]); g = np.cross(p[1] - p[0], p[2] - p[0])
                                    if np.linalg.norm(g) < 1e-3: continue
                                    c = c if g @ np.mean([q[e][1] for e in c], 0) > 0 else c[::-1]; P.append([q[e][0] for e in c]); N.append([q[e][1] for e in c]); U.append([q[e][2] for e in c])
                if n in C.HEALS: s.heals(n, mat, P, N, U)
                else: s.tri(n, mat, P, N, U)
                w = 17 if big else 9 if max(a, b) > 260 else 7
                for q in (1, -1): s.rib(n, rib, [(cx + a * e, cy + q * b * e, S + H * float(arch(e))) for e in t], w * .8, w)
                s.tag = 's123' if n in C.HEALS and C.hole(n, cx, cy) else None; s.chunk(n, cx, cy, S + H - 6).lathe(rib, [(.1, -w * 2.2), (w * 1.1, -w * 1.9), (w * 1.9, -w * .9), (w * 2.1, 0)], 12, c=(cx, cy, S + H - 2)); s.tag = None
        w = 20 if big else 10
        for i, x in enumerate(xs):  # arches from wall to wall, and along the walls
            for y0, y1 in zip(ys[:-1], ys[1:]): e = -1 if i == len(xs) - 1 else 1 if i == 0 else 0; s.rib(n, rib, [(x + e * 3, (y0 + y1) / 2 + (y1 - y0) / 2 * q, S + H * float(arch(q))) for q in t], w * (.55 if e else 1), w * (.7 if e else 1.2))
        for i, y in enumerate(ys):
            for x0, x1 in zip(xs[:-1], xs[1:]): e = -1 if i == len(ys) - 1 else 1 if i == 0 else 0; s.rib(n, rib, [((x0 + x1) / 2 + (x1 - x0) / 2 * q, y + e * 3, S + H * float(arch(q))) for q in t], w * (.55 if e else 1), w * (.7 if e else 1.2))
        foot = {'H': C.DECK + 46}.get(n, z0_(n))
        for x in xs:  # shafts that carry them
            for y in ys:
                edge = x in (xs[0], xs[-1]) or y in (ys[0], ys[-1])
                if not edge: continue
                z = foot if n != 'H' or y in (ys[0], ys[-1]) or True else 0
                if any(q[0] - 30 < x < q[1] + 30 and q[2] - 30 < y < q[3] + 30 for o, q in L.REGIONS.items() if o != n and z0_(o) < S and q[4] > z + 1): z = max(q[4] for o, q in L.REGIONS.items() if o != n and q[0] - 30 < x < q[1] + 30 and q[2] - 30 < y < q[3] + 30 and z0_(o) < S) + 40
                if any(q['n'] == n and (abs(q['at'] - (y if q['side'][0] == 'x' else x)) < q['w'] / 2 + 26) and (abs((x if q['side'][0] == 'x' else y) - L.REGIONS[n][SIDES[q['side']][1]]) < 1) for q in C.WINDOWS): continue
                if S - z > 90: s.shaft(n, rib, x, y, z, S, 20 if big else 13 if H > 200 else 9, corbel=z > z0_(n) + 1)

    def heals(s, n, mat, P, N, U):
        "One bay of a vault in three states: with the hole in it, whole, and as a sky."
        P, N, U = (np.array(q, float) for q in (P, N, U)); keep = ~np.array([C.hole(n, *p.mean(0)[:2]) for p in P]); t0 = s.tag
        s.tag = 's12'; s.tri(n, mat, P, N, U); s.tag = 's3'; s.tri(n, 'heaven', P, N, U * M.MATS[mat][1] / 1100.); s.tag = 's0'
        if keep.any(): s.tri(n, mat, P[keep], N[keep], U[keep])
        if not keep.all():  # the thickness of what is left, seen from below
            q = np.round(P, 1); seen = {}
            for i in np.flatnonzero(~keep):
                for a, b in ((0, 1), (1, 2), (2, 0)): seen[frozenset((tuple(q[i, a]), tuple(q[i, b])))] = P[i].mean(0)
            E = []
            for i in np.flatnonzero(keep):
                for a, b in ((0, 1), (1, 2), (2, 0)):
                    o = seen.get(frozenset((tuple(q[i, a]), tuple(q[i, b]))))
                    if o is None or tuple(q[i, a]) == tuple(q[i, b]): continue
                    u, v = P[i, a], P[i, b]; j = 38 + 14 * math.sin(u[0] * .05 + u[1] * .03); c = [u, v, v + [0, 0, j], u + [0, 0, j]]; g = np.cross(c[1] - c[0], c[2] - c[0]); c = c if g @ (o - (u + v) / 2) > 0 else c[::-1]; E += [[c[0], c[1], c[2]], [c[0], c[2], c[3]]]
            if E: s.tri(n, 'blocks', E)
        s.tag = t0

    def rib(s, n, mat, path, w, d):
        "A stone rib along a curve overhead: a rounded bar half sunk in the vault."
        if n in C.HEALS and s.tag is None and any(C.hole(n, *q[:2]) for q in path):
            run = []; s.tag = 's0'
            for q in list(path) + [None]:
                if q is not None and not C.hole(n, *q[:2]): run.append(q); continue
                if len(run) > 2: s.rib(n, mat, run, w, d)
                run = []
            s.tag = 's123'; s.rib(n, mat, path, w, d); s.tag = None; return
        p = np.array(path, float); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); side = np.cross(T, (0, 0, 1.)); side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9); down = np.cross(side, T); down[down[:, 2] > 0] *= -1
        prof = [(-w, -2), (-w, d * .55), (-w * .55, d), (w * .55, d), (w, d * .55), (w, -2)]; l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]) / M.MATS[mat][1]; P, U = [], []
        R = [p + side * a + down * b for a, b in prof]; c = np.cumsum([0] + [math.dist(a, b) for a, b in zip(prof[:-1], prof[1:])]) / M.MATS[mat][1]
        for i in range(len(p) - 1):
            for j in range(len(prof) - 1):
                q = [R[j][i], R[j + 1][i], R[j + 1][i + 1], R[j][i + 1]]; uv = [(c[j], l[i]), (c[j + 1], l[i]), (c[j + 1], l[i + 1]), (c[j], l[i + 1])]; g = np.cross(q[1] - q[0], q[2] - q[0]); o = np.mean(q, 0) - (p[i] + p[i + 1]) / 2
                if g @ o < 0: q, uv = q[::-1], uv[::-1]
                P += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; U += [[uv[0], uv[1], uv[2]], [uv[0], uv[2], uv[3]]]
        s.tri(n, mat, P, UV=U)

    def shaft(s, n, mat, x, y, z0, z1, r, corbel=False, free=False, sides=12):
        a = [(r * 1.75, 0), (r * 1.75, r * .7), (r * 1.35, r * 1.0), (r * 1.45, r * 1.3), (r, r * 1.7)] if not corbel else [(.1, -r * 2.6), (r * .8, -r * 1.7), (r * 1.4, -r * .5), (r * 1.4, 0), (r, r * .4)]
        cap = [(r, -r * 2.6), (r * 1.18, -r * 2.5), (r * 1.18, -r * 2.2), (r * 1.05, -r * 2.05), (r * 1.3, -r * 1.2), (r * 1.85, -r * .5), (r * 1.95, -r * .45), (r * 1.95, 0)]; h = z1 - z0; k = max(1, round(h / 260)); body = [(r, a[-1][1] + (h - r * 2.6 - a[-1][1]) * i / k) for i in range(1, k)]
        prof = a + body + [(p, h + q) for p, q in cap]; t = Mesh().lathe(mat, prof, sides, c=(x, y, z0), caps=False); P, N, U, _ = t.get(mat); s.tri(n, mat, P, N, U)
        if not corbel: q = 8; R = r * 1.2; c = s.chunk(n, x, y, (z0 + z1) / 2); c.col.append(('hull', np.array([(x + R * math.cos(e), y + R * math.sin(e), z) for e in np.arange(q) * 2 * math.pi / q + math.pi / q for z in (z0, z1)])))

    def reveals(s, n):
        "The thickness of the wall round each window."
        for q in C.WINDOWS:
            if q['n'] != n: continue
            ax, i, sg = SIDES[q['side']]; at = L.REGIONS[n][i]; mat = C.STYLE[L.REGIONS[n][5]][3]; c = list(window(q).exterior.coords); D = 44; P = []
            for a, b in zip(c[:-1], c[1:]):
                f = lambda u, d: (at - sg * d, u[0], u[1]) if ax == 'x' else (u[0], at - sg * d, u[1]); r = [f(a, 0), f(b, 0), f(b, D), f(a, D)]; g = np.cross(np.subtract(r[1], r[0]), np.subtract(r[2], r[0])); m = np.mean(r, 0); o = np.array(f((q['at'], (q['sill'] + q['spring']) / 2), D / 2)) - m
                r = r if g @ o > 0 else r[::-1]; P += [[r[0], r[1], r[2]], [r[0], r[2], r[3]]]
            s.tri(n, mat, P)
            # a moulded edge round it on the room side
            c = np.array(c[:-1]); c = np.roll(c, -1, 0); path = [(at + sg * 1, u, z) if ax == 'x' else (u, at + sg * 1, z) for u, z in c[:]]; s.frame(n, mat, path, np.array([sg, 0, 0.] if ax == 'x' else [0, sg, 0.]), 9, 7, (q['at'], (q['sill'] + q['spring']) / 2), ax)

    def frame(s, n, mat, path, out, w, d, mid, ax):
        p = np.array(path, float); m = np.array([p[0, 0], *mid] if ax == 'x' else [mid[0], p[0, 1], mid[1]]); away = p - m; away -= np.outer(away @ out, out); away /= np.linalg.norm(away, axis=1, keepdims=True)
        R = [p, p + out * d, p + away * w + out * d, p + away * w * 1.6]; P = []
        for i in range(len(p) - 1):
            for j in range(3):
                q = [R[j][i], R[j + 1][i], R[j + 1][i + 1], R[j][i + 1]]; g = np.cross(q[1] - q[0], q[2] - q[0]); want = [-away[i], out, away[i] + out * .5][j]; q = q if g @ want > 0 else q[::-1]; P += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
        s.tri(n, mat, P)

    def deck(s, n, x0, x1, y0, y1, z):
        mat = 'dressed'; r = L.REGIONS[n]; cx, cy, _ = s.cuts(n); b = z - C.SLAB
        s.flat(n, 'flags', box(x0, y0, x1, y1), lambda q: np.c_[q, np.full(len(q), float(z))], np.array([0, 0, 1.]), (cx, cy)); s.flat(n, 'ashlar', box(x0, y0, x1, y1), lambda q: np.c_[q, np.full(len(q), float(b))], np.array([0, 0, -1.]), (cx, cy))
        others = unary_union([box(d[1] - .6, d[3] - .6, d[2] + .6, d[4] + .6) for d in C.DECKS if d[0] == n and d[5] == z and d[1:5] != (x0, x1, y0, y1)] + [box(r[0] - 9, r[2] - 9, r[0] + .5, r[3] + 9), box(r[1] - .5, r[2] - 9, r[1] + 9, r[3] + 9), box(r[0] - 9, r[2] - 9, r[1] + 9, r[2] + .5), box(r[0] - 9, r[3] - .5, r[1] + 9, r[3] + 9)])
        for ax, at, lo, hi, sg in (('x', x0, y0, y1, -1), ('x', x1, y0, y1, 1), ('y', y0, x0, x1, -1), ('y', y1, x0, x1, 1)):
            e = LineString([(at, lo), (at, hi)] if ax == 'x' else [(lo, at), (hi, at)]).difference(others)
            for q in (e.geoms if hasattr(e, 'geoms') else [e]):
                if q.length > 4: u = (q.bounds[1], q.bounds[3]) if ax == 'x' else (q.bounds[0], q.bounds[2]); s.strip(n, mat, ax, at, *u, sg, [(0, b), (6, b + 3), (6, b + 9), (2, b + 12), (2, b + 22), (9, b + 25), (9, z), (0, z)])
        for a, c in zip(cx[:-1], cx[1:]):
            for d, e in zip(cy[:-1], cy[1:]):
                p, q, u, v = max(a, x0), min(c, x1), max(d, y0), min(e, y1)
                if q > p and v > u: s.bar(n, ((p + q) / 2, (u + v) / 2, z - C.SLAB / 2), ((q - p) / 2, (v - u) / 2, C.SLAB / 2))

    def flight(s, n, b, up, z, solid):
        "Steps to look at, a slope to walk on."
        x0, x1, y0, y1 = b; ax = 0 if up in 'EW' else 1; run = (x1 - x0) if ax == 0 else (y1 - y0); k = max(1, round((z[1] - z[0]) / 11.3)); rise, go = (z[1] - z[0]) / k, run / k; far = up in 'EN'; lo, hi = (y0, y1) if ax == 0 else (x0, x1); mat = 'dressed'
        u0 = (x0 if ax == 0 else y0) if far else (x1 if ax == 0 else y1); d = 1 if far else -1; pt = lambda u, w, h: (u, w, h) if ax == 0 else (w, u, h); P = []; under = 26
        def quad(q, want): q = [np.array(c, float) for c in q]; g = np.cross(q[1] - q[0], q[2] - q[0]); q = q if g @ np.asarray(want, float) > 0 else q[::-1]; P.extend([[q[0], q[1], q[2]], [q[0], q[2], q[3]]])
        ws = np.linspace(lo, hi, max(2, round((hi - lo) / 160) + 1))
        for i in range(k):
            a, c, h0, h1 = u0 + d * go * i, u0 + d * go * (i + 1), z[0] + rise * i, z[0] + rise * (i + 1); nose = d * 1.6
            for w, v in zip(ws[:-1], ws[1:]):
                quad([pt(a, w, h0), pt(a, v, h0), pt(a, v, h1 - 2.4), pt(a, w, h1 - 2.4)], pt(-d, 0, 0)); quad([pt(a - nose, w, h1 - 2.4), pt(a - nose, v, h1 - 2.4), pt(a - nose, v, h1), pt(a - nose, w, h1)], pt(-d, 0, 0)); quad([pt(a - nose, w, h1), pt(a - nose, v, h1), pt(c, v, h1), pt(c, w, h1)], (0, 0, 1))
            for w, sg in ((lo, -1), (hi, 1)):  # the cheeks
                bot = [z[0] if solid else max(z[0] - 40, h - under - rise) for h in (h0, h1)]; quad([pt(a, w, bot[0]), pt(c, w, bot[1]), pt(c, w, h1), pt(a, w, h1)], pt(0, sg, 0))
            if not solid: b0, b1 = (max(z[0] - 40, h - under - rise) for h in (h0, h1)); quad([pt(a, lo, b0), pt(a, hi, b0), pt(c, hi, b1), pt(c, lo, b1)], (0, 0, -1))
        s.tri(n, mat, P); e = u0 + d * run; q = [pt(u, w, h) for w in (lo, hi) for u, h in ((u0, z[0]), (e, z[1]), (e, (z[0] - 2) if solid else z[1] - under), (u0, z[0] - (2 if solid else under)))]; c = np.mean(q, 0); s.chunk(n, *c).col.append(('hull', np.array(q, float)))

    def rail(s, n, path):
        "A balustrade: posts, turned balusters, a hand rail that follows the steps."
        mat = 'dressed'; H = C.RAIL
        for i, (p, q) in enumerate(zip(path[:-1], path[1:])):
            p, q = np.array(p, float), np.array(q, float); l = math.hypot(q[0] - p[0], q[1] - p[1]); u = np.array([(q[0] - p[0]) / l, (q[1] - p[1]) / l, 0]); v = np.array([-u[1], u[0], 0]); at = lambda t, o=0., z=0.: p + (q - p) * (t / l) + v * o + np.array([0, 0, z]); bays = max(1, round(l / 180)); steep = abs(q[2] - p[2]) > 1; lift = 9 if steep else 0
            for prof, uvw in (([(-7, H - 9), (-9, H - 6), (-9, H - 2), (-6, H), (6, H), (9, H - 2), (9, H - 6), (7, H - 9)], 0), ([(-7, -2), (-7, 8 + lift), (7, 8 + lift), (7, -2)], 1)):
                P = []
                for a, b in zip(np.linspace(0, l, bays + 1)[:-1], np.linspace(0, l, bays + 1)[1:]):
                    for (o0, z0), (o1, z1) in zip(prof, prof[1:] + (prof[:1] if not uvw else [])): r = [at(a, o0, z0), at(b, o0, z0), at(b, o1, z1), at(a, o1, z1)]; P += [[r[0], r[1], r[2]], [r[0], r[2], r[3]]]
                s.tri(n, mat, P)
            m = max(2, round(l / 34)); t = Mesh().lathe(mat, [(5.4, 6), (3, 13), (5.6, 27), (2.6, 44), (4.6, H - 9)], 6, caps=False); B, N, U, _ = t.get(mat); ks = [(k + .5) / m * l for k in range(m)]
            for t_ in ks: o = at(t_, 0, lift * .5); s.tri(n, mat, B + o, N, U)
            for t_ in ([0] if i == 0 else []) + [l]: o = at(t_); s.chunk(n, *o).box(mat, (o[0], o[1], o[2] + (H + 6) / 2 + (6 if steep else 0)), (22, 22, H + 6 + (12 if steep else 0)), 1.5); s.chunk(n, *o).lathe(mat, [(9, 0), (9, 3), (5, 5), (9, 11), (9.5, 16), (6, 22), (.1, 25)], 10, c=(o[0], o[1], o[2] + H + 5 + (12 if steep else 0)))
            for a, b in zip(np.linspace(0, l, bays + 1)[:-1], np.linspace(0, l, bays + 1)[1:]): h = [at(t_, o, z) for t_ in (a, b) for o in (-6, 6) for z in (0, 190)]; c = np.mean(h, 0); s.chunk(n, *(c - [0, 0, 90])).col.append(('hull', np.array(h)))

    def steps_between_walls(s, n, fl, ce):
        a, u0, za, u1, zb, h = C.SLOPE[n]; x0, x1, y0, y1 = L.REGIONS[n][:4]; up = {('y', False): 'S', ('y', True): 'N', ('x', True): 'E', ('x', False): 'W'}[a, u1 > u0]; s.flight(n, (x0, x1, y0, y1), up, (za, zb), False)
        q = [(x0, u0, za + h), (x1, u0, za + h), (x1, u1, zb + h), (x0, u1, zb + h)] if a == 'y' else [(u0, y0, za + h), (u0, y1, za + h), (u1, y1, zb + h), (u1, y0, zb + h)]; q = np.array(q, float); g = np.cross(q[1] - q[0], q[2] - q[0]); q = q if g[2] < 0 else q[::-1]; m = 6
        lerp = lambda i, j: q[0] * (1 - i) * (1 - j) + q[1] * i * (1 - j) + q[2] * i * j + q[3] * (1 - i) * j; P = []
        for j in range(m): r = [lerp(0, j / m), lerp(1, j / m), lerp(1, (j + 1) / m), lerp(0, (j + 1) / m)]; P += [[r[0], r[1], r[2]], [r[0], r[2], r[3]]]
        s.tri(n, ce, P)

    def build(s):
        for n in L.REGIONS:
            if n not in C.OPEN: s.walls(n); s.reveals(n)
            s.floors(n)
        for d in C.DECKS: s.deck(*d)
        for n, x0, x1, y0, y1, z in C.LANDINGS: s.deck(n, x0, x1, y0, y1, z)
        for f in C.FLIGHTS: s.flight(**f)
        for q in C.RAILS: s.rail(*q)
        for n, x0, x1, y0, y1, z0, z1, mat in C.SOLIDS:
            top = (min(1.5, (z1 - z0) / 4) if z1 - z0 < 20 else 2); nx, ny, nz = (max(1, round((b - a) / 260)) for a, b in ((x0, x1), (y0, y1), (z0, z1)))
            if max(x1 - x0, y1 - y0, z1 - z0) < 400: s.solid(n, mat, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), top, True); continue
            for i in range(nx):
                for j in range(ny):
                    for k in range(nz): d = ((x1 - x0) / nx, (y1 - y0) / ny, (z1 - z0) / nz); s.solid(n, mat, (x0 + d[0] * (i + .5), y0 + d[1] * (j + .5), z0 + d[2] * (k + .5)), (d[0] + .02, d[1] + .02, d[2] + .02), 0, True)
        for n, x, y, z0, z1, r in C.COLUMNS:
            s.tag = 's123' if (x, y) in C.LOOSE else None; s.shaft(n, 'trim' if n in ('F', 'CR') else 'dressed', x, y, z0, z1, r, free=True, sides=20 if r > 50 else 16)
        s.tag = None; return s


def fewer(chunks):
    """Fewer pieces to draw. The night sky in the vault has no light of its own and needs no cutting up: one piece to a room. And what is whole again from
    the second stage on (s123) isn't laid over the piece it mends: there is one piece for the ruin, and one for afterward. What a foot meets of it stays a piece of
    its own that is always there and draws nothing: a floor that is switched, be it for a blink, is a floor somebody falls through."""
    for k in [k for k in chunks if k[4:] == ('s3',) and set(chunks[k].parts) == {'heaven'} and not chunks[k].col]:
        one = (k[0], 0, 0, 1, 's3')
        if k != one: c = chunks.pop(k); chunks.setdefault(one, Mesh(f'TM_{k[0]}_001_s3')).add(c)
    for k in [k for k in chunks if k[4:] == ('s123',) and k[0] in C.HOUSE and k[:4] in chunks]:
        base = chunks.pop(k[:4]); chunks[k].add(base, collide=False); chunks.setdefault((*k[:4], 's0'), Mesh(base.name + '_s0')).add(base, collide=False)
        if base.col: chunks[k[:4]] = Mesh(base.name); chunks[k[:4]].col = base.col
    key = lambda t: tuple(int(q) if q.isdigit() else q for q in t.split())
    for a, L_ in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/walls-joined.json'))).items():  # neighbors that no more than three lights reach together are one drawing. checks/glow.py watches it
        for b in L_:
            if key(a) in chunks and key(b) in chunks: chunks[key(a)].add(chunks.pop(key(b)))
    a, b = ('H', 0, 4, 1), ('H', 0, 3, 1)  # the corner of the gallery has no damage of its own: it goes with both states of its neighbor
    base = chunks.pop(a); [chunks[*b, st].add(base, collide=False) for st in ('s0', 's123')]; chunks[a] = Mesh(base.name); chunks[a].col = base.col
def build(out):
    from concurrent.futures import ProcessPoolExecutor
    s = Shell().build(); os.makedirs(f'{out}/meshes/tallowmound', exist_ok=True); T = [c.all_tris() for c in s.chunks.values()]
    np.save(f'{out}/occluders.npy', np.concatenate(T).astype(np.float32)); info = {}; fewer(s.chunks)
    with ProcessPoolExecutor(initializer=_init, initargs=(out,)) as ex:
        for k, d in ex.map(_one, [(k, c) for k, c in s.chunks.items()], [out] * len(s.chunks), chunksize=2): info[k] = d
    json.dump(info, open(f'{out}/shell.json', 'w'), indent=0); return info


def _init(out):
    global SC
    SC = M.make_scene(np.load(f'{out}/occluders.npy'))


SOOT = {'H': (300, 1250, .58), 'G': (260, 1000, .45), 'F': (300, 1200, .35), 'O': (1620, 2100, .4), 'TW': (900, 1700, .45)}  # from where up, to where, how much of the light it takes. In all other rooms: the vault
def age(n, c):
    "The higher up, the darker the stone: three hundred years of candles, and nobody with a ladder that long. In streaks, not in stripes."
    if n not in C.HOUSE and n != 'F': return
    a, b, most = SOOT.get(n) or (C.Z0.get(n, 0) + 170, C.Z0.get(n, 0) + 420, .42)
    for m, L in c.parts.items():
        if m in M.EFFECT: continue
        for i, (P, N, U, K) in enumerate(L): x, y, z = P[..., 0], P[..., 1], P[..., 2]; t = np.where(N[..., 2] > .7, 0, 1) * np.clip((z - a + 60 * np.sin(x / 71 + y / 83) + 34 * np.sin(x / 29 - y / 37)) / (b - a), 0, 1); L[i] = (P, N, U, K * (1 - most * t * t * (3 - 2 * t)))
def tread(c):
    "What he walks on never goes darker than the feet can read (checks/tone.py, murk): the shadow of the corners stays, and half its depth goes."
    for m, L in c.parts.items():
        if m not in M.EFFECT: L[:] = [(P, N, U, np.where(N[..., 2] > .7, .57 + .43 * K, K)) for P, N, U, K in L]
def _one(kc, out):
    k, c = kc; big = k[0] in ('H', 'F', 'G', 'O', 'B', 'A', 'D') or k[0] in C.VAULTS; c.bake(SC, rays=40, dist=420 if big else 150, strength=.55); age(k[0], c); tread(c); lo, hi = c.bounds() if c.parts else (np.min([b[1] - b[2] if b[0] == 'box' else b[1].min(0) for b in c.col], 0), np.max([b[1] + b[2] if b[0] == 'box' else b[1].max(0) for b in c.col], 0)); o = np.round(np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, z0_(k[0])]))
    for m, P in c.parts.items(): c.parts[m] = [(np.concatenate([p[0] for p in P]) - o, np.concatenate([p[1] for p in P]), np.concatenate([p[2] for p in P]), np.concatenate([p[3] for p in P]))]
    c.parts = M.lean(c.parts, .4 if k[0] == 'H' and k[3] == 1 else .2, True, .008)  # its rim is where the next piece begins
    c.col = [('box', b[1] - o, b[2], b[3]) if b[0] == 'box' else ('hull', b[1] - o) for b in c.col]; name = c.name.lower(); open(f'{out}/meshes/tallowmound/{name}.nif', 'wb').write(c.to_nif()); lo, hi = lo - o, hi - o
    return name, dict(pos=[float(v) for v in o], lo=[float(v) for v in lo], hi=[float(v) for v in hi], tris=len(c.all_tris()), boxes=len(c.col), room=k[0], shapes=len(c.parts), **({'sw': k[4]} if len(k) > 4 else {}))


if __name__ == '__main__':
    import time; t = time.time(); d = (sys.argv[1] if len(sys.argv) > 1 else 'build') + '/meshes/tallowmound'; mine = {'tm_' + n.lower() for n in L.REGIONS}
    for f in os.listdir(d) if os.path.isdir(d) else (): f[-4:] == '.nif' and (q := re.fullmatch(r'(tm_\w+?)_\d{3}(_s\d+)?\.nif', f)) and q[1] in mine and os.remove(f'{d}/{f}')  # pieces of an earlier plan
    i = build(sys.argv[1] if len(sys.argv) > 1 else 'build'); print(len(i), 'pieces', sum(v['tris'] for v in i.values()), 'triangles', round(time.time() - t, 1), 's')
