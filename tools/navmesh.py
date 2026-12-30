"""Navmesh from the known floor plan: union of floor rectangles, minus walls and furniture, triangulated."""
import json, math, os, sys, heapq
import numpy as np, triangle
from shapely.geometry import Polygon, MultiPolygon, box, MultiPoint, Point
from shapely.ops import unary_union
import layout as L, castle as C, props, house_props, house_people, meshlib as M, house_layout as H, castle_props

WALL, THING = 22, 18  # keep this far from walls, from furniture


def prop_of(r):
    b = r['base']; return b[5:] if b.startswith('TM_S_') else L.BASE.get(b, {}).get('prop')


SKIP = {'blocker', 'doorleaf', 'slab', 'trap_blade_mount', 'candlehead'}
WING_SKIP = ('dark', 'Brick', 'Stack', 'Plaster', 'Crumbs', 'Shape', 'Folded', 'Bolt', 'Lid', 'floors', 'SeaShut', 'RaidSnow')  # states nobody but the player walks about in
def turned(r, w, d, c=(0, 0)): h = math.radians(-r['h']); q = [((x + c[0]) * r['scale'], (y + c[1]) * r['scale']) for x, y in ((-w, -d), (w, -d), (w, d), (-w, d))]; return Polygon([(r['x'] + x * math.cos(h) - y * math.sin(h), r['y'] + x * math.sin(h) + y * math.cos(h)) for x, y in q])
MESHES = {}
def solid_(p):
    "What a thing is and what one bumps into, as props.py last built it; it is made afresh only if it never was."
    import pickle; from types import SimpleNamespace as N; f = os.path.dirname(os.path.abspath(__file__)) + '/../build/col.pkl'
    if not MESHES and os.path.exists(f): MESHES.update({k: N(kind=a, col=b) for k, (a, b) in pickle.load(open(f, 'rb')).items()})
    if p not in MESHES: MESHES[p] = props.R[p]()
    return MESHES[p]
def obstacles(lo=6, hi=110, house=False):
    out = []
    for r in L.REFS:
        if r.get("north"): continue
        if r.get('below') and house: continue
        if r.get("wing") and not r.get('below'):
            if (not house or (r.get('sw') or r['id'] and r['id'][3:] or '').startswith(WING_SKIP)): continue
            v = H.VAN.get(r['base'].split('/')[-1])
            if v:
                out.append(turned(r, v[0], v[1])); continue
            if r['base'].startswith('vanilla:'): continue
        p = prop_of(r)
        if r['base'].endswith('CommonBed01'): out.append(box(r['x'] - 78, r['y'] - 42, r['x'] + 78, r['y'] + 42)); continue
        if not p or p in SKIP or p.startswith('trap_'): continue
        m = solid_(p)
        if m.kind in ('clutter', 'effect'): continue
        R = M.rotz(-r['h'])
        for c in m.col:
            pts = np.array([c[1] + c[3] @ (c[2] * [a, b, d]) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]) if c[0] == 'box' else c[1]
            pts = pts @ R.T * r['scale'] + [r['x'], r['y'], r['z']]
            if pts[:, 2].max() < lo or pts[:, 2].min() > hi: continue
            out.append(MultiPoint(pts[:, :2]).convex_hull)
    for n, x0, x1, y0, y1, z0, z1, _ in C.SOLIDS:
        if L.REGIONS[n][6] == (3 if house else 1) and z0 < hi and z1 > lo: out.append(box(x0, y0, x1, y1))
    for n, x, y, z0, z1, r in C.COLUMNS:
        if (L.REGIONS[n][6] == 3) == house and z0 < hi: out.append(Point(x, y).buffer(r * 1.75, 4))
    if house: out += [box(b[0], b[2], b[1], b[3]) for b in (f['b'] for f in C.FLIGHTS if f['z'][0] < 60)]
    return out


OUTSIDE = ('BD_', 'BA')  # part of the house's floor as well
def walk(flag, wall=WALL, thing=THING):
    house = flag == 3
    U = unary_union([box(r[0], r[2], r[1], r[3]) for n, r in L.REGIONS.items() if (r[6] == flag or house and n in OUTSIDE) and n not in C.Z0 and n not in C.SLOPE])
    U = U.difference(unary_union([box(q[0] - wall, q[2] - wall, q[1] + wall, q[3] + wall) for n, qs in C.HOLES.items() for q in qs if n not in C.Z0 and L.REGIONS[n][6] == flag])) if house else U  # nobody but him goes into the water
    P = U.buffer(-wall, join_style='mitre').difference(unary_union([o.buffer(thing, join_style='mitre', mitre_limit=2) for o in obstacles(house=house)]))
    P = P.buffer(-6, join_style='mitre').buffer(6, join_style='mitre').simplify(5)  # drop slots nobody fits through
    parts = [p for p in (P.geoms if isinstance(P, MultiPolygon) else [P]) if p.area > 4000]; return parts


def ends(f, e=WALL):
    "The bottom and the top edge of a flight, as far as feet go."
    x0, x1, y0, y1 = f['b']; u = f['up']; a, b = (((x0 + e, y0), (x1 - e, y0)), ((x0 + e, y1), (x1 - e, y1))) if u in 'NS' else (((x0, y0 + e), (x0, y1 - e)), ((x1, y0 + e), (x1, y1 - e))); return (a, b) if u in 'NE' else (b, a)


def sheets(ground):
    """Every floor of the house: a flat shape and how high it is at (x, y). Where two meet they share an edge, point for point."""
    g = 34; join = lambda p, e, d: p.union(MultiPoint([*e, *[(x + d[0] * g, y + d[1] * g) for x, y in e]]).convex_hull); UP = dict(N=(0, 1), S=(0, -1), E=(1, 0), W=(-1, 0)); out = []
    hall = [f for f in C.FLIGHTS if f['n'] == 'H']; tower = [f for f in C.FLIGHTS if f['n'] == 'TW']; R = L.REGIONS; back = lambda u: tuple(-v for v in UP[u])
    ground = join(ground, ends(hall[0])[0], back(hall[0]['up'])); out.append((ground, lambda x, y: 0.))
    for f in hall + tower:
        a, b = ends(f); z0, z1 = f['z']; k = 0 if f['up'] in 'EW' else 1; u0, u1 = a[0][k], b[0][k]; out.append((Polygon([a[0], a[1], b[1], b[0]]), lambda x, y, k=k, u0=u0, u1=u1, z0=z0, z1=z1: z0 + (z1 - z0) * ((x, y)[k] - u0) / (u1 - u0)))
    land = box(*[C.DECKS[-1][i] for i in (1, 3, 2, 4)]).buffer(-WALL, join_style='mitre'); land = join(land, ends(hall[0])[1], UP[hall[0]['up']])
    for f in hall[1:]: land = join(land, ends(f)[0], back(f['up']))
    out.append((land, lambda x, y: C.DECKS[-1][5]))
    t = C._t; low = box(C._x1 - t, C._y0 + t, C._x1, C._y1).union(box(C._x0 + t, C._y1 - t, C._x1, C._y1))  # nobody stands up straight under the first steps
    up = unary_union([box(d[1], d[3], d[2], d[4]) for d in C.DECKS[:-1]] + [box(R[n][0], R[n][2], R[n][1], R[n][3]) for n in ('HT', 'T', 'HO', 'TW', 'HR', 'AR')]).buffer(-WALL, join_style='mitre').difference(unary_union([low.buffer(WALL, join_style='mitre')] + [o.buffer(THING, join_style='mitre') for o in obstacles(C.DECK + 6, C.DECK + 110, True)]))
    for f in hall[1:]: up = join(up, ends(f)[1], UP[f['up']])
    up = join(up, ends(tower[0])[0], back(tower[0]['up'])); up = max(up.geoms, key=lambda p: p.area) if hasattr(up, 'geoms') else up; out.append((up, lambda x, y: C.DECK))
    for a, b in zip(tower[:-1], tower[1:]): out.append((MultiPoint([*ends(a)[1], *ends(b)[0]]).convex_hull, lambda x, y, z=a['z'][1]: z))
    r = R['O']; q = C.HOLES['O'][0]; top = box(r[0], r[2], r[1], r[3]).buffer(-WALL, join_style='mitre').difference(unary_union([box(q[0], q[2], q[1], q[3]).buffer(WALL, join_style='mitre')] + [o.buffer(THING, join_style='mitre') for o in obstacles(1506, 1610, True)])); top = join(top, ends(tower[-1])[1], UP[tower[-1]['up']])
    out.append((max(top.geoms, key=lambda p: p.area) if hasattr(top, 'geoms') else top, lambda x, y: 1500.)); return out


def mesh(S):
    "Several floors in one mesh. No new points on any edge, so that the floors stay sewn together."
    P, T, at = [], [], {}
    for p, z in S:
        pts, seg, holes = [], [], []
        def ring(c):
            c = [tuple(q[:2]) for q in c][:-1]; c = [q for i, q in enumerate(c) if math.dist(q, c[i - 1]) > 1.5]; d = []
            for a, b in zip(c, c[1:] + c[:1]):  # the same places on an edge, whichever side it is seen from
                e = sorted((a, b)); n = max(1, math.ceil(math.dist(a, b) / 170)); m = [(e[0][0] + (e[1][0] - e[0][0]) * k / n, e[0][1] + (e[1][1] - e[0][1]) * k / n) for k in range(n + 1)]; d += (m if e[0] == a else m[::-1])[:-1]
            k = len(pts); pts.extend(d); seg.extend((k + i, k + (i + 1) % len(d)) for i in range(len(d)))
        ring(p.exterior.coords)
        for h in p.interiors: ring(h.coords); holes.append(Polygon(h).representative_point().coords[0])
        d = dict(vertices=pts, segments=seg); holes and d.update(holes=holes); t = triangle.triangulate(d, 'pq20YYa22000'); V, F = t['vertices'], t['triangles'].astype(int)
        a = V[F]; u, w = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]; cr = u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]; F = np.where((cr < 0)[:, None], F[:, ::-1], F); ix = []
        for x, y in V:
            k = (round(float(x), 1), round(float(y), 1), round(float(z(x, y)))); 
            if k not in at: at[k] = len(P); P.append([float(x), float(y), float(z(x, y))])
            ix.append(at[k])
        T += [[ix[i] for i in f] for f, c in zip(F, cr) if abs(c) > 1e-6 and len({ix[i] for i in f}) == 3]
    T = np.array(T); E = {}
    for i, q in enumerate(T):
        for k in range(3): E.setdefault(tuple(sorted((int(q[k]), int(q[(k + 1) % 3])))), []).append((i, k))
    N = -np.ones_like(T)
    for v in E.values():
        assert len(v) <= 2
        if len(v) == 2: (a, b), (c, d_) = v; N[a, b] = c; N[c, d_] = a
    return np.array(P), T, N


class Nav:
    """Point location and shortest walks, used by the checks and the simulator."""
    def __init__(s, V, T, N): s.V, s.T, s.N = np.asarray(V, float)[:, :2], np.asarray(T), np.asarray(N); s.c = s.V[s.T].mean(1); s.z = np.asarray(V, float)[:, 2]; s.zt = s.z[s.T].mean(1)
    def find(s, x, y, slack=0., z=0.):
        "The triangle under a foot; `z` tells the floors apart."
        a, b, c = (s.V[s.T[:, i]] for i in range(3)); f = lambda p, q: (q[:, 0] - p[:, 0]) * (y - p[:, 1]) - (q[:, 1] - p[:, 1]) * (x - p[:, 0]); ln = lambda p, q: np.linalg.norm(q - p, axis=1)
        d = np.minimum.reduce([f(a, b) / ln(a, b), f(b, c) / ln(b, c), f(c, a) / ln(c, a)]) - np.where(np.abs(s.zt - z) > 130, 1e6, 0); i = int(d.argmax()); return i if d[i] >= -slack else -1
    def path(s, A, B):
        i, j = (s.find(q[0], q[1], 30, q[2] if len(q) > 2 else 0.) for q in (A, B)); A, B = A[:2], B[:2]
        if i < 0 or j < 0: return None
        if i == j: return [A, B]
        g = {i: 0}; prev = {}; H = [(0, i)]; pos = {i: np.array(A, float)}
        while H:
            _, u = heapq.heappop(H)
            if u == j: break
            for k in range(3):
                v = s.N[u, k]
                if v < 0: continue
                m = (s.V[s.T[u, k]] + s.V[s.T[u, (k + 1) % 3]]) / 2; c = g[u] + np.linalg.norm(m - pos[u])
                if c < g.get(v, 1e18): g[v] = c; prev[v] = u; pos[v] = m; heapq.heappush(H, (c + np.linalg.norm(m - B), v))
        if j not in prev: return None
        tri = [j]
        while tri[-1] != i: tri.append(prev[tri[-1]])
        tri = tri[::-1]; portals = []
        for u, v in zip(tri[:-1], tri[1:]): k = [k for k in range(3) if s.N[u, k] == v][0]; portals.append((s.V[s.T[u, (k + 1) % 3]], s.V[s.T[u, k]]))
        return funnel(np.array(A, float), np.array(B, float), portals)


def funnel(a, b, P):
    P = P + [(b, b)]; out = [tuple(a)]; ap = a; l = r = a; li = ri = 0; i = 0; area = lambda p, q, r_: (q[0] - p[0]) * (r_[1] - p[1]) - (q[1] - p[1]) * (r_[0] - p[0]); eq = lambda p, q: abs(p[0] - q[0]) + abs(p[1] - q[1]) < 1e-6
    n = 0
    while i < len(P) and n < 5000:
        n += 1; L_, R_ = P[i]
        if area(ap, r, R_) >= 0:
            if eq(ap, r) or area(ap, l, R_) < 0: r, ri = R_, i
            else: out.append(tuple(l)); ap = l; i = li; l = r = ap; ri = li; i += 1; continue
        if area(ap, l, L_) <= 0:
            if eq(ap, l) or area(ap, r, L_) > 0: l, li = L_, i
            else: out.append(tuple(r)); ap = r; i = ri; l = r = ap; li = ri; i += 1; continue
        i += 1
    if not eq(out[-1], b): out.append(tuple(b))
    return out


def load(out='build'): return {k: Nav(v['v'], v['t'], v['n']) for k, v in json.load(open(f'{out}/navmesh.json')).items()}


def build(out):
    M_ = walk(1); m = max(M_, key=lambda p: p.area); nk = max(walk(2), key=lambda p: p.area); W_ = walk(3, thing=13); w = max(W_, key=lambda p: p.area); res = {}
    for k, p in (('main', [(m, lambda x, y: 0.)]), ('nook', [(nk, lambda x, y: 0.)]), ('house', sheets(w))): V, T, N = mesh(p); res[k] = dict(v=[[round(float(c), 3) for c in q] for q in V], t=T.tolist(), n=N.tolist())
    json.dump(res, open(f'{out}/navmesh.json', 'w')); return res, [p for p in M_ if p is not m] + [p for p in W_ if p is not w]


def draw(path, out='build'):
    from PIL import Image, ImageDraw
    d = json.load(open(f'{out}/navmesh.json')); k = .19; X = lambda x, y: ((x + 4700) * k, (6200 - y) * k); im = Image.new('RGB', (int(6300 * k), int(8300 * k)), (18, 18, 22)); g = ImageDraw.Draw(im)
    for n, r in L.REGIONS.items(): (a, b), (c, e) = X(r[0], r[3]), X(r[1], r[2]); g.rectangle([a, b, c, e], outline=(90, 90, 100)); g.text((a + 3, b + 2), n, fill=(150, 150, 160))
    for n, c in (('main', (70, 160, 110)), ('nook', (170, 130, 70)), ('house', (90, 120, 190))):
        for t in sorted(d[n]['t'], key=lambda t: d[n]['v'][t[0]][2]): u = min(1, max(d[n]['v'][i][2] for i in t) / 1500); g.polygon([X(*d[n]['v'][i][:2]) for i in t], fill=tuple(int(v // 3 + u * 90) for v in c), outline=c)
    for r in L.REFS:
        i = r['id'] or ''
        if r['base'].endswith('XMarkerHeading'): x, y = X(r['x'], r['y']); g.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(230, 90, 80)); h = math.radians(r['h']); a, b = X(r['x'] + 26 * math.sin(h), r['y'] + 26 * math.cos(h)); g.line([x, y, a, b], fill=(230, 90, 80))
        if 'candle' in r: x, y = X(r['x'], r['y']); g.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 210, 80))
    im.save(path)


if __name__ == '__main__':
    o = sys.argv[1] if len(sys.argv) > 1 else 'build'; r, lost = build(o); print({k: (len(v['v']), len(v['t'])) for k, v in r.items()}, 'islands left out:', [[round(q) for q in p.bounds] for p in lost])
    if len(sys.argv) > 2: draw(sys.argv[2], o)
