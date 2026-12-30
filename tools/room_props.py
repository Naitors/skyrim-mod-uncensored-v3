"""What stands in the six rooms, the garden, the treasury and the tower. Each room has the wood, the cloth and the metal of whoever lives
in it. Same conventions as props.py: the front faces +y, what hangs on a wall has its back at y=0, what stands stands on z=0.
i is the room: 0 linen, 1 bedchamber, 2 stillroom, 3 smithy, 4 cellar, 5 well."""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect2
import meshlib as M, castle_props as CP
from meshlib import Mesh, rotx, roty, rotz
from props import prop, R as REG
from house_props import bx, rng, circ, ring, cloth, heightfield, I3, bottle, cup
from castle_props import box, beam, cut, peg, turned, boss, rect, pad, case, books, chain, candle_, tongue, green, trail, rug_, drift_, icicles_, stones_, front, raised, mould, tassels, finial

WOOD = ('birch', 'walnut', 'pine', 'scorch', 'ebony', 'drift'); METAL = ('gold', 'steel', 'gold', 'iron', 'fgold', 'pearl')
W = lambda i: WOOD[i]
V = lambda i: WOOD[i] + 'v'
F = lambda i: 'fold_' + WOOD[i]
S = lambda i: f'damask_r{i}'
_BEFORE = set(REG)


def dress_(m, t, i):
    "Put somebody else's furniture into this room's wood, cloth and metal."
    K = {'oak': W(i), 'oakv': V(i), 'oakdark': W(i), 'walnut': W(i), 'walnutv': V(i), 'fold': F(i), 'velvet': S(i), 'sea': S(i), 'plaid': S(i), 'gold': METAL[i], 'fgold': METAL[i], 'rug_fire': S(i)}
    for k, L in t.parts.items(): m.parts.setdefault(K.get(k, k), []).extend(L)
    m.col += t.col
def as_(m, base, i):
    t = Mesh()
    if isinstance(base, str): t = REG[base]()
    else: getattr(CP, base[0])(t, *base[1:])
    dress_(m, t, i)
def made(m, i, f): t = Mesh(); f(t); dress_(m, t, i)
for _i in range(6):  # those somebody sits on have a name of their own
    for _n in ('armlow', 'oak_chair', 'oak_stool', 'oak_settle', 'oak_armchair'): prop(floor=0, hav='wood')(type(as_)((lambda m, b, i: as_(m, b, i)).__code__, dict(globals()), f'{_n}_{_i}', (_n, _i)))


# ---------------------------------------------------------------- walls and ceilings, made to the shape of the room
def middle(n): import layout as L; r = L.REGIONS[n]; return (r[0] + r[1]) / 2, (r[2] + r[3]) / 2
def skin_(m, n, side, i, z0, band=26, out=1.3):
    "Painted plaster over a wall, from z0 up to the vault, round its doors and windows, with a border along the bottom. In the castle's own numbers, from the middle of the room."
    import shell as Sh, layout as L
    ax, k, sg = Sh.SIDES[side]; r = L.REGIONS[n]; cx, cy = middle(n); p = Sh.wall(n, side); at = r[k] + sg * out
    def lay(mat, q, uv):
        if q.is_empty: return
        for g in Sh.polys(q):
            T = Sh.triangles(g, 1e5, False); P = np.stack([np.full(T.shape[:2], at - cx), T[..., 0] - cy, T[..., 1]], -1) if ax == 'x' else np.stack([T[..., 0] - cx, np.full(T.shape[:2], at - cy), T[..., 1]], -1)
            f = np.array([sg, 0, 0.] if ax == 'x' else [0, sg, 0.]); g_ = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) @ f; P[g_ < 0] = P[g_ < 0][:, ::-1]; along = (P[..., 1] if ax == 'x' else -P[..., 0]) * sg; m.tris(mat, P, UV=np.stack(uv(along, P[..., 2]), -1))
    lay(f'plaster_r{i}', p.intersection(rect2(-1e5, z0 + band, 1e5, 1e5)), lambda u, z: (u / 300, -z / 300)); lay(f'border_r{i}', p.intersection(rect2(-1e5, z0, 1e5, z0 + band)), lambda u, z: (u / (band * 8), (z0 + band - z) / band))
def ceil_(m, n, i, off=1.4):
    "The painted underside of a vault, just below the stone."
    import shell as Sh, castle as C
    got = []
    class Catch(Sh.Shell):
        def tri(s, n, mat, P, N=None, UV=None): got.append((P, N, UV, mat))
        def rib(s, *a): pass
        def shaft(s, *a, **k): pass
        def chunk(s, *a): return Mesh()
    Catch().vault(n, C.STYLE[C.HOUSE[n][5]][2]); cx, cy = middle(n)
    for P, N, U, mat in got:
        if N is not None: P, N, U = (np.asarray(q, float) for q in (P, N, U)); m.tris(f'ceiling_r{i}', P + N * off - [cx, cy, 0], N, U * M.MATS[mat][1] / 420)


# ---------------------------------------------------------------- cloth
def curtain(m, mat, a, b, z1, z0, folds=7, deep=5., tie=None, seed=0):
    "Cloth hanging in folds from a to b (each x, y). tie: (how high, how much is left of the width there), drawn toward a."
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([-d[1], d[0]]); g = rng(seed); ph = g.uniform(0, 6, 3); c = folds * 4 + 1; G = []
    for q in (0, .3, .5, 1 - tie[0], .8, 1) if tie else (0, .5, 1):
        z = z1 + (z0 - z1) * q; w = 1.
        if tie: t = (z - z0) / (z1 - z0); h = tie[0]; w = tie[1] + (1 - tie[1]) * (((t - h) / (1 - h)) ** 1.4 if t > h else ((h - t) / h) ** .8 * .42)
        e = .4 * math.sin(q * 3 + ph[1]) / (c - 1)  # four points to a fold, two at the top and two at the bottom: none lies hidden between the others
        G.append([(*(a + d * L * (u + (e if 0 < k < c - 1 else 0)) * w + n * (deep * .95 * (.55 + .45 * q) * (1, 1, -1, -1)[(k + seed) % 4] * (1 - .4 * (1 - w)))), z + (1.2 * math.sin(u * 9 + ph[2]) if q == 1 else 0)) for k, u in enumerate(np.linspace(0, 1, c))])
    cloth(m, mat, G)
def valance(m, mat, a, b, z, drop, n, fringe=None):
    "A strip cut in scallops, along the top of something."
    a, b = np.array(a, float), np.array(b, float); q = 4; G = [[], []]
    for k in range(n * q + 1): p = a + (b - a) * k / (n * q); e = abs(math.sin(k / q * math.pi)) ** .6; [G[j].append((*p, z - drop * (.6 + .4 * e) * j)) for j in range(2)]
    cloth(m, mat, G)
    if fringe: m.tube(fringe, G[1], .8, 3)
def hang_(m, i, w=210, h=210):
    "One of the six hangings, off a rail."
    m.tube(V(i), [(-w / 2 - 10, 5, 3), (w / 2 + 10, 5, 3)], 2.6, 6); [finial(m, METAL[i], (s * (w / 2 + 9), 5, 3), s, 1.04) for s in (-1, 1)]; [m.box(W(i), (x, 4.4, 1), (4, 1.4, 7), 0, faces='yYxXz') for x in np.linspace(-w / 2 + 8, w / 2 - 8, 9)]
    u, v = i % 4 / 4 + .001, i // 4 / 2 + .002; rect(m, 'hangings', (u, v, u + .248, v + .496), w, h, (0, 5, -h), nx=9, nz=2, wave=1.6, seed=i + 9); tassels(m, METAL[i], [(x, 5, -h + .4) for x in np.linspace(-w / 2 + 2, w / 2 - 2, 19)], 9.4, 1.2)
def drape_(m, i, w=150, h=300, tie=True):
    "A pair of curtains on a rail, for a window or a wall. Hung from z=0."
    m.tube(METAL[i], [(-w / 2 - 14, 8, 2), (w / 2 + 14, 8, 2)], 1.8, 6); [boss(m, METAL[i], (s * (w / 2 + 14), 8, 2), 4.4, 'x' if s > 0 else 'X', base=True) for s in (-1, 1)]; [m.tube(METAL[i], [(s * w / 2, 0, 2), (s * w / 2, 8, 2)], 1.2, 4) for s in (-1, 1)]
    for s in (-1, 1):
        q = w * .46 if tie else w * .49; curtain(m, S(i), (s * w / 2, 8), (s * (w / 2 - q), 8), 1, -h, 5, 4.6, (.42, .34) if tie else None, 3 + s); [ring(m, METAL[i], 2.8, .5, 0) or None for _ in ()]
        if tie: z = -h * .58; m.tube(METAL[i], [(s * (w / 2 + 2), 3, z + 5), (s * (w / 2 - q * .2), 14.5, z), (s * (w / 2 - q * .37), 8, z - 2), (s * (w / 2 - q * .2), 2, z)], 1.1, 4); m.lathe(METAL[i], [(0, 3), (2, 1), (1.4, -1), (2.4, -9), (0, -10)][::-1], 6, caps=False, c=(s * (w / 2 - q * .2), 14.5, z))


# ---------------------------------------------------------------- the hearth, and what hangs over the middle of a room
def hearth_(m, i, w=116, h=104, top=236):
    "A chimneypiece: carved stone jambs, a deep mantel, and a painted panel over it. Back at y=0, 46 deep; the fire goes at y=24."
    o = w / 2; col = (('dressed', 'carve'),) ; st = 'dressed'
    m.box('brick', (0, 2, h / 2), (w + 4, 4, h), 0); [m.box('brick', (s * (o + 1), 20, h / 2), (4, 38, h), 0, R=rotz(s * 7)) for s in (-1, 1)]; m.box('char', (0, 3, h * .42), (w * .62, 2.6, h * .8), 0); m.box('slab', (0, 40, 2.4), (w + 76, 84, 4.8), 1.6)
    for s in (-1, 1):
        x = s * (o + 17); m.box(st, (x, 20, 9), (36, 42, 18), 2); m.box(st, (x, 18, h / 2 + 4), (28, 36, h - 14), 1.6); m.lathe(st, [(8.6, 0), (8.6, 4), (6.6, 8), (6, 12), (5.6, h - 38), (7.6, h - 33), (9.4, h - 25), (9.4, h - 21)], 14, c=(x, 38, 18)); boss(m, METAL[i], (x, 47.4, h - 4), 4.6)
        cut(m, st, [(0, 0), (22, 0), (20, -7), (12, -10), (5, -18), (0, -20)], 26, (x, 30, h + 1), rotz(90))
    a = [(-o - 34, 0), (o + 34, 0), (o + 34, 25), (-o - 34, 25)]; arch = [(o * math.cos(t), -4 + 13 * math.sin(t)) for t in np.linspace(0, math.pi, 15)]; cut(m, st, Polygon(a).difference(Polygon([(o, -9), *arch, (-o, -9)])), 40, (0, 20, h))
    m.quad('carve', [(o + 30, 40.4, h + 13), (-o - 30, 40.4, h + 13), (-o - 30, 40.4, h + 24), (o + 30, 40.4, h + 24)], uv=((0, .5), (4, .5), (4, 0), (0, 0))); m.box(st, (0, 24, h + 28), (w + 82, 52, 7), 2); m.box(W(i), (0, 25, h + 33.4), (w + 90, 55, 4.6), 1.2)
    z = h + 36; b = w + 40  # over the mantel: posts, a panel, a cornice
    [beam(m, W(i), (s * b / 2, 6, z), (s * b / 2, 6, top), 11, 9, 1.4, up=(0, 1, 0)) for s in (-1, 1)]; beam(m, W(i), (-b / 2 - 9, 8, top), (b / 2 + 9, 8, top), 17, 8, 2); beam(m, W(i), (-b / 2, 5, z + 4), (b / 2, 5, z + 4), 7, 8, 1); m.box(W(i), (0, 1.6, (z + top) / 2), (b, 3, top - z), 0)
    q = 1 / 8; e = (top - z - 18) ; rect(m, S(i), (0, 0, (b - 16) / 90, e / 90), b - 16, e, (0, 3.4, z + 9)); [boss(m, METAL[i], (s * b / 2, 11, zz), 4.2) for s in (-1, 1) for zz in (z + 12, top - 12)]
    [m.tube('iron', [(-w * .3, y, 12), (w * .3, y, 12)], 1.2, 6) for y in (14, 24, 34)]; [m.tube('iron', [(s * w * .3, 10, 12), (s * w * .3, 38, 12), (s * w * .3, 40, 24)], 1.4, 6) for s in (-1, 1)]; [m.tube('iron', [(s * w * .3, y, 0), (s * w * .3, y, 12)], 1.4, 6) for s in (-1, 1) for y in (12, 38)]
    m.col = [bx((s * (o + 17), 21, h / 2), (18, 23, h / 2)) for s in (-1, 1)] + [bx((0, 3, h / 2), (o, 4, h / 2)), bx((0, 26, h + 18), (o + 40, 27, 18)), bx((0, 6, (z + top) / 2), (b / 2 + 6, 8, (top - z) / 2)), bx((0, 24, 7), (w * .32, 15, 7)), bx((0, 40, 2), (w / 2 + 38, 42, 2.4))]
def pendant_(m, i, up=170.):
    "A light for the middle of a room, its ring at z=0, hung from `up` above. No two rooms have the same."
    k = METAL[i]; C_ = lambda a, r, z=0.: (math.cos(a) * r, math.sin(a) * r, z); n = (8, 8, 6, 8, 10, 8)[i]; r = (44, 46, 46, 48, 44, 46)[i]; T = np.arange(n) * 2 * math.pi / n
    if i == 0:   # an embroidery hoop, two rings of wood, ribbons from it
        ring(m, 'birch', r, 2.4, 0, n=32, k=8); ring(m, 'gold', r - 5, 1.2, 1, n=32); [m.tube(k, [C_(a, r), C_(a, 12, 48), (0, 0, 64)], .7, 3) for a in T[::2]]; [curtain(m, ('damask_r0', 'starch')[j % 2], C_(a + .2, r)[:2], C_(a + .34, r)[:2], -1, -26 - 9 * (j % 3), 1, 1.4, None, j) for j, a in enumerate(T)]
    elif i == 1:   # a star of steel with eight points
        for j, a in enumerate(T): beam(m, 'steel', C_(a, 6), C_(a, r + (14 if j % 2 == 0 else 0)), 3.4, 2.4, .6); m.lathe('steel', [(0, -7), (3, 0), (0, 11)], 4, caps=False, c=C_(a, r + (14 if j % 2 == 0 else 0)), R=rotz(math.degrees(a)) @ roty(90))
        ring(m, 'steel', 26, 1.3, 0, n=24); m.lathe('steel', [(0, -16), (6, -6), (9, 0), (6, 6), (2, 14), (2, 62)], 10, caps=False); [m.tube('steel', [C_(a, 30), (0, 0, 60)], .6, 3) for a in T[::2]]
    elif i == 2:   # a wreath of fir and honey apples
        g = rng(5); P = [C_(a, r) for a in np.arange(25) * 2 * math.pi / 24]; ring(m, 'pine', r, 2.2, 0, n=24); [trail(m, [(p[0], p[1], p[2] + dz) for p in P], 80 + int(dz * 3), 130, size=8) for dz in (-1.5, 2)]; [m.lathe(('honey', 'red')[j % 2], [(0, -3), (2.8, -.6), (2.6, 1.6), (0, 2.4)], 7, caps=False, c=C_(j * .7, r + 3, g.uniform(-3, 2))) for j in range(9)]; [m.tube('wicker', [C_(a, r), (0, 0, 60)], .8, 3) for a in T[::2]]
    elif i == 3:   # a cartwheel with an iron tyre
        ring(m, 'scorch', r - 4, 4, 0, n=28, k=4); ring(m, 'iron', r + .5, 2.4, 0, n=28, k=4); m.lathe('scorch', [(9, -8), (10, -3), (10, 5), (7, 9)], 12); [beam(m, 'scorch', C_(a + .4, 8), C_(a + .4, r - 4), 5, 3.4, .8) for a in T]; [chain(m, C_(a, r - 4, 3), (0, 0, 62), .9, 5) for a in T[::2]]
    elif i == 4:   # ebony and hanging drops
        for rr, z, q in ((44, 0, 30), (26, 24, 18)): ring(m, 'ebony', rr, 2.6, z, n=30, k=8); ring(m, 'fgold', rr, 1, z + 2.6, n=30); [m.lathe('crystal', [(0, -11), (1.8, -7), (0, 0)], 4, caps=False, c=C_(a, rr, z - 2.4)) for a in np.arange(q) * 2 * math.pi / q]
        m.lathe('ebony', [(0, -20), (4, -14), (3, -6), (7, 2), (4, 12), (2.4, 22), (5, 30), (2, 44), (2, 62)], 10, caps=False); [m.tube('ebony', [(0, 0, 4), C_(a, 24, -7), C_(a, r)], 1.7, 4) for a in T[::2]]
    else:   # floats of green glass in a net
        ring(m, 'drift', r, 2.8, 0, n=28, k=7); [m.tube('linen', [C_(a, r), C_(a + .2, 26, 32), (0, 0, 62)], .65, 3) for a in np.arange(12) * math.pi / 6]; [m.tube('linen', [C_(a, r), C_(a + .3, 24, -12), (0, 0, -16)], .55, 3) for a in np.arange(12) * math.pi / 6]
        g = rng(8); [(m.lathe('bottle' if j % 3 else 'ice', [(0, -q), (q * .7, -q * .7), (q, 0), (q * .7, q * .7), (0, q)], 10, caps=False, c=C_(j * 2.4, 14 + 9 * (j % 2), -5 + q * .5))) for j, q in enumerate((9, 7, 10, 6, 8, 7))]
    for j, a in enumerate(T): m.lathe(k if i != 1 else 'steel', [(0, 0), (4.4, 2.2), (0, 2)], 8, caps=False, c=C_(a, r, 2.2)); candle_(m, C_(a, r, 4), 2.1, 10 + j * 5 % 4, j)
    chain(m, (0, 0, 62), (0, 0, up), 1.1)
def sconce_(m, i): made(m, i, lambda t: [t.parts.setdefault(k, []).extend(L) for k, L in REG['sconce']().parts.items()])
def rugr_(m, i, w=230, l=334): rug_(m, f'rug_r{i}', w, l)
def overdoor_(m, i, w=150):
    "Carving over a low door: a shelf of wood with a crest on it. Its foot is z=0."
    beam(m, W(i), (-w / 2, 5, 3), (w / 2, 5, 3), 10, 6, 1.4); c = [(-w / 2 + 6, 0), (w / 2 - 6, 0)] + [(x, 5 + 30 * max(0, math.cos(x / w * math.pi)) ** 1.6 + 2.4 * math.cos(x * .5)) for x in np.linspace(w / 2 - 6, -w / 2 + 6, 23 if M.TOL else 37)]; cut(m, W(i), Polygon(c).buffer(0), 4, (0, 4, 6), back=False); boss(m, METAL[i], (0, 6, 24), 8, base=True); [boss(m, METAL[i], (s * w * .27, 6, 14), 5, base=True) for s in (-1, 1)]


# ---------------------------------------------------------------- cupboards and shelves, and what is in them
def fill(m, what, x0, x1, y, z, h, seed, i, round_=False):
    "What is on one shelf, from x0 to x1, its front at y. round_: whether one can walk round it, or only ever stands before it."
    if what == 'books': return books(m, x0, x1, y, z, h, seed, back=round_)
    t = Mesh(); fill_(t, what, x0, x1, y, z, h, seed, i); m.add(t, collide=False) if round_ else front(m, t, least=-.6)
def folded(m, mat, x0, x1, y0, y1, z, t, top):
    "Folded cloth lying on a shelf: a round fold in front, its ends, and its upper side if nothing lies on that."
    e = min(1.4, t * .45); P, N = [], []; f = lambda z_: np.array([0, 1, z_]) / math.hypot(1, z_)
    for (ya, za, na), (yb, zb, nb) in (((y1 - e, z, -1.4), (y1, z + t / 2, 0)), ((y1, z + t / 2, 0), (y1 - e, z + t, 1.4))): q = [(x1, ya, za), (x0, ya, za), (x0, yb, zb), (x1, yb, zb)]; w = [f(na), f(na), f(nb), f(nb)]; [(P.append([q[k] for k in o]), N.append([w[k] for k in o])) for o in ((0, 1, 2), (0, 2, 3))]
    P, N = np.array(P, float), np.array(N); sc = M.MATS[mat][1]; m.tris(mat, P, N, np.stack([P[..., 0], P[..., 2]], -1) / sc)
    for x, s in ((x0, -1), (x1, 1)): q = [(x, y1 - e, z), (x, y0, z), (x, y0, z + t), (x, y1 - e, z + t)][::-s]; m.tris(mat, [[(x, y1 - e, z), (x, y1 - e, z + t), (x, y1, z + t / 2)][::-s], [q[0], q[1], q[2]], [q[0], q[2], q[3]]])
    if top: m.tris(mat, [[(x1, y1 - e, z + t), (x0, y1 - e, z + t), (x0, y0, z + t)], [(x1, y1 - e, z + t), (x0, y0, z + t), (x1, y0, z + t)]])
def fill_(m, what, x0, x1, y, z, h, seed, i):
    g = rng(seed); x = x0 + 2
    while x < x1 - 5:
        if what == 'cloth':
            w = min(g.uniform(17, 26), x1 - x - .5)
            if g.random() < .7:
                zz = z; pile = []
                for _ in range(int(g.integers(2, 6))):
                    t = g.uniform(2.2, 4.2)
                    if zz + t > z + h - 2: break
                    pile.append(((S(i), 'starch', 'linen', 'damask_r0', 'damask_r4', 'velvet', 'green', 'plaid')[g.integers(8)], zz, t)); zz += t
                for k, (q, a, t) in enumerate(pile): folded(m, q, x + .5, x + w - .5, y - 15.5, y - .5, a + .05, t - .1, k == len(pile) - 1)
            else: r = min(4.6, h * .28); [m.lathe((S(i), 'starch', 'velvet', 'sea')[(j + seed) % 4], [(r, 0), (r, 15), (r * .9, 16.4), (0, 16)], 9, caps=False, c=(x + r + (j % 2) * 2 * r + (j // 2) * r, y - 16.5, z + r + (j // 2) * r * 1.75), R=rotx(-90)) for j in range(3 if w > 4 * r + 1 else 1)]
            x += w
        elif what == 'jars':
            r = g.uniform(3, 6.4); r = min(r, (x1 - x) / 2.1); q = min(h - 3, r * g.uniform(1.8, 3.2)); k = ('honey', 'amber', 'bottle', 'crystal', 'starch', 'dressed', 'red')[g.integers(7)]; m.lathe(k, [(r * .8, 0), (r, q * .15), (r, q * .7), (r * .68, q * .9)], 8, c=(x + r, y - 7.5, z), caps=False); m.lathe(('parch', W(i), 'gold')[g.integers(3)], [(r * .84, 0), (r * .84, 1.6), (0, 2.4)], 7, caps=False, c=(x + r, y - 7.5, z + q * .9)); x += 2 * r + g.uniform(.6, 3)
        elif what == 'bottles':
            r = 3.; bottle(m, (x + r, y - 7, z), int(g.integers(999)), ('bottle', 'red', 'amber', 'crystal')[g.integers(4)], min(1.25, (h - 1) / 20.5)); x += 2 * r + g.uniform(.8, 2)
        elif what == 'shells':
            r = g.uniform(3, 6.5); c = np.array((x + r, y - 7.5, z + r * .5))
            if g.random() < .5: m.lathe('pearl', [(r * .7, -r * .5), (r, 0), (r * .5, r * .5), (0, r * .7)], 9, c=c, caps=False)
            else: m.tube('pearl', [c + [math.cos(t) * r * (1 - t / 15), 0, math.sin(t) * r * (1 - t / 15) + r * .5] for t in np.linspace(0, 13, 20)], [max(.3, r * .36 * (1 - t / 15)) for t in np.linspace(0, 13, 20)], 5)
            x += 2 * r + 2
        elif what == 'tools':
            t = g.integers(3); q = g.uniform(8, 13)
            if t == 0: m.box('iron', (x + 6, y - 8, z + 3), (12, 7, 6), 1); m.box('iron', (x + 6, y - 8, z + 8), (8, 5, 4), 0)
            elif t == 1: [m.tube('steel', [(x + 3 + j * 3, y - 14, z + 1 + j * .4), (x + 3 + j * 3, y - 1, z + 1 + j * .4)], .9, 5) for j in range(4)]
            else: m.lathe('iron', [(5, 0), (6, 8), (0, 6)], 10, caps=False, c=(x + 6, y - 8, z)); [m.tube('scorch', [(x + 6 + g.uniform(-3, 3), y - 8, z + 1), (x + 6 + g.uniform(-6, 6), y - 8 + g.uniform(-3, 3), z + min(h - 1, 17))], .8, 4) for _ in range(5)]
            x += 14 + g.uniform(0, 4)
        elif what == 'thread':
            r = 2.7; zz = z
            while zz + 6.4 < z + h: q = (x - x0) / (x1 - x0) * 11 + (zz - z) * .05; k = ('red', 'velvet', 'fember', 'honey', 'gold', 'green', 'moss', 'damask_r5', 'sea', 'damask_r1', 'damask_r0', 'starch')[int(q) % 12]; m.lathe('birch', [(r, 0), (r, .7), (r * .7, .9)], 7, c=(x + r, y - 4, zz), caps=False); m.lathe(k, [(r * .8, .9), (r * .95, 2.6), (r * .8, 4.6)], 7, c=(x + r, y - 4, zz), caps=False); m.lathe('birch', [(r * .8, 4.6), (r, 4.7), (r, 5.6), (0 if zz + 12.5 >= z + h else r * .7, 5.6 if zz + 12.5 >= z + h else 6.1)], 7, c=(x + r, y - 4, zz), caps=False); zz += 6.1
            x += 2 * r + .5
def row_(m, what, w, h, seed, i):
    "A row of things on a table or a mantel, w long, their front at y=0."
    fill(m, what, -w / 2, w / 2, 0, 0, h, seed, i, round_=True)
def shelves_(m, i, w=126, h=214, n=6, what=('books',), d=24, seed=1):
    "Open shelves up to a carved top. what: what is on them, from the bottom up."
    made(m, i, lambda t: case(t, w, h, d, seed, n, stuff=False)); zs = np.linspace(8, h - 6, n + 1); [fill(m, what[k % len(what)], -w / 2 + 5, w / 2 - 5, d - 2, z + .1, zs[k + 1] - z - 3, seed * 31 + k, i) for k, z in enumerate(zs[:-1])]
def cabinet_(m, i, w=104, h=96, d=34, doors=2, top=None, seed=1):
    "A cupboard with folded panels in its doors, a drawer over each, turned feet. top: what stands on it."
    x = W(i); [m.lathe(x, [(3, 0), (5, 2), (5.4, 5), (3, 8)], 9, caps=False, c=(s * (w / 2 - 7), y, 0)) for s in (-1, 1) for y in (6, d - 6)]; m.box(x, (0, d / 2 - .8, (h + 5) / 2), (w - 4, d - 4, h - 13), 0)
    for z, t, o in ((10, 6, 2), (h - 24, 4, .6), (h - 2, 5, 4)): beam(m, x, (-w / 2 - o * .5, d / 2 + o * .3, z), (w / 2 + o * .5, d / 2 + o * .3, z), d + o, t, 1.2)
    q = (w - 8) / doors
    for k in range(doors + 1): u = -w / 2 + 4 + k * q; beam(m, x, (np.clip(u, -w / 2 + 3, w / 2 - 3), d - 2, 8), (np.clip(u, -w / 2 + 3, w / 2 - 3), d - 2, h - 4), 6, 4, .8, up=(0, 1, 0), ends='', hide='z')
    for k in range(doors):
        u = -w / 2 + 4 + (k + .5) * q; a = q / 2 - 5; t = Mesh(); t.quad(F(i), [(a, 0, 0), (-a, 0, 0), (-a, 0, h - 43), (a, 0, h - 43)], uv=((.5, 1), (0, 1), (0, 0), (.5, 0))); m.add(t, (u, d - .6, 15), collide=False); raised(m, x, u - a - 1, u + a + 1, h - 20, h - 6, d - 2.8, 3.2, 1.2); m.lathe(METAL[i], [(.8, 0), (.8, 1.6), (1.9, 2.6), (0, 4.4)], 7, caps=False, c=(u, d + .4, h - 13), R=rotx(-90)); ring_ = u + (a - 4) * (1 if k % 2 == 0 else -1); m.lathe(METAL[i], [(.7, 0), (.7, 2), (1.7, 3), (0, 4)], 6, caps=False, c=(ring_, d - .6, h * .42), R=rotx(-90))
        [m.box(METAL[i], (u - (a - 1) * (1 if k % 2 == 0 else -1), d - .2, z), (8, .8, 2.2), 0, faces='YxXzZ') for z in (22, h - 36)]
    if top: g = rng(seed); fill(m, top, -w / 2 + 8, w / 2 - 8, d - 5, h + .6, 24, seed, i)
    m.col = [bx((0, d / 2, h / 2), (w / 2 + 1, d / 2 + 1, h / 2))]
def mirror_(m, i, w=62, h=168):
    "A long glass in a carved frame, tilted a little, on two feet."
    R = rotx(-6); c = np.array((0, 12., 12.)); E = [(w / 2 * math.sin(t) * (1 if abs(math.cos(t)) < .7 else 1), (h - 20) / 2 * (1 - math.cos(t))) for t in np.linspace(0, 2 * math.pi, 41)]; E = [(math.copysign(abs(x / (w / 2)) ** .6 * w / 2, x), z) for x, z in E]
    t = Mesh(); out = Polygon(E); cut(t, W(i), out.difference(out.buffer(-6)), 5, (0, 0, 0)); cut(t, 'mirror', out.buffer(-5.5), 1, (0, 0, 0)); t.tube(METAL[i], [(x, 2.8, z) for x, z in out.buffer(-6).exterior.coords[::2]], .75, 3); boss(t, METAL[i], (0, 2.6, h - 23), 5.5); m.add(t, c, R=R, collide=False)
    for s in (-1, 1): turned(m, W(i), s * (w / 2 + 6), 12, 4, h * .74, 3, 10); beam(m, W(i), (s * (w / 2 + 6), -8, 2.6), (s * (w / 2 + 6), 34, 2.6), 6, 5, 1.6); boss(m, METAL[i], (s * (w / 2 + 2), 12, h * .5 + 6), 3, 'X' if s > 0 else 'x', base=True)
    m.col = [bx((0, 12, h / 2), (w / 2 + 9, 8, h / 2))]
def fourposter_(m, i, w=176, l=208, h=250):
    "Four carved posts and a roof of cloth, to stand round the game's great bed. The head is at y=0, the foot at y=l. Under the roof is the painted night."
    x_ = W(i)
    for s in (-1, 1):
        for y in (7, l - 7):
            x = s * (w / 2 - 6); m.box(x_, (x, y, 14), (15, 15, 28), 1.6); boss(m, METAL[i], (x, y + (7.6 if y > 50 else 0), 15), 4.4); m.lathe(x_, [(6.6, 0), (7.4, 4), (4.6, 9), (4.2, 16), (6.2, 30), (7, 46), (6.2, 62), (4, 74), (5.7, 80), (3.8, 86), (3.2, 176), (4.7, 182), (3.4, 188), (5, 212)], 11, c=(x, y, 28), caps=False)
            for k in range(6): a = k * math.pi / 3; t = Mesh(); t.lathe(x_, [(0, -18), (2., -5), (2., 5), (0, 18)], 4, caps=False, R=rotz(60 * k)); m.add(t, (x + math.cos(a) * 6.4, y + math.sin(a) * 6.4, 74), collide=False)
    fr = [((-w / 2, 7), (w / 2, 7)), ((-w / 2, l - 7), (w / 2, l - 7)), ((-w / 2 + 6, 0), (-w / 2 + 6, l)), ((w / 2 - 6, 0), (w / 2 - 6, l))]
    for a, b in fr: beam(m, x_, (*a, h - 6), (*b, h - 6), 12, 12, 2); beam(m, x_, (*a, h + 3), (*b, h + 3), 19, 6, 2.4)
    for s in (-1, 1): m.lathe(METAL[i], [(2, 0), (4.4, 3), (2.6, 6), (3.6, 11), (0, 19)], 8, caps=False, c=(s * (w / 2 - 6), l - 7, h + 6))
    c = [(-w / 2 + 14, 0), (w / 2 - 14, 0)] + [(x, 3 + 20 * math.cos(x / (w - 24) * math.pi) ** 1.4 + 1.5 * math.cos(x * .4)) for x in np.linspace(w / 2 - 14, -w / 2 + 14, 25 if M.TOL else 41)]; cut(m, x_, Polygon(c).buffer(0), 4, (0, l - 5, h + 6)); boss(m, METAL[i], (0, l - 2.6, h + 17), 7)
    q = [(-w / 2 + 12, 13, h - 10), (w / 2 - 12, 13, h - 10), (w / 2 - 12, l - 13, h - 10), (-w / 2 + 12, l - 13, h - 10)]; m.quad(f'ceiling_r{i}', q[::-1], uv=((0, 0), (.36, 0), (.36, .44), (0, .44))); m.quad(S(i), [(p[0], p[1], p[2] + 1.4) for p in q], uv=((0, 0), (1.8, 0), (1.8, 2.2), (0, 2.2)))
    o = 3.4; valance(m, S(i), (-w / 2 + 2, l - o + 2), (w / 2 - 2, l - o + 2), h - 9, 25, 7, METAL[i]); [valance(m, S(i), (s * (w / 2 - o + 2), 8), (s * (w / 2 - o + 2), l - 8), h - 9, 25, 8, METAL[i]) for s in (-1, 1)]
    for s in (-1, 1):
        curtain(m, S(i), (s * (w / 2 - 3), l - 14), (s * (w / 2 - 3), l - 62), h - 12, 6, 4, 3.6, (.40, .30), 5 + s); curtain(m, S(i), (s * (w / 2 - 3), 14), (s * (w / 2 - 3), 58), h - 12, 6, 4, 3.6, (.40, .34), 9 + s); [m.tube(METAL[i], [(s * (w / 2 - 9), y - 7, h * .42), (s * (w / 2 + 3), y - 4, h * .415), (s * (w / 2 + 3), y + 8, h * .415), (s * (w / 2 - 9), y + 10, h * .42)], 1.2, 4) for y in (20, l - 24)]
    m.box(x_, (0, 2.5, 72), (w - 16, 5, 112), 1); k = 4
    for j in range(k): u = -w / 2 + 14 + (w - 28) * (j + .5) / k; a = (w - 28) / k / 2 - 2.6; t = Mesh(); t.quad(F(i), [(a, 0, 0), (-a, 0, 0), (-a, 0, 74), (a, 0, 74)], uv=((.5, 1), (0, 1), (0, 0), (.5, 0))); m.add(t, (u, 5.5, 46), collide=False)
    c = [(-w / 2 + 8, 0), (w / 2 - 8, 0)] + [(x, 2 + 17 * abs(math.cos(x / (w - 16) * 2 * math.pi)) ** .7 + 8 * math.cos(x / (w - 16) * math.pi)) for x in np.linspace(w / 2 - 8, -w / 2 + 8, 33 if M.TOL else 49)]; cut(m, x_, Polygon(c).buffer(0), 5, (0, 4, 126)); boss(m, METAL[i], (0, 7, 140), 7); [boss(m, METAL[i], (s * w * .25, 7, 131), 4.4) for s in (-1, 1)]
    m.col = [bx((s * (w / 2 - 6), y, h / 2), (8, 8, h / 2)) for s in (-1, 1) for y in (7, l - 7)] + [bx((0, 3, 72), (w / 2, 5, 72))]
def bath_(m, i):
    "A deep copper bath with a rolled rim, a linen sheet over one end, steam not included."
    n = 28; P = [(.52, 5), (.72, 7), (.86, 14), (.94, 26), (1., 40), (1.06, 43), (1.06, 46), (1., 47), (.95, 44), (.9, 28), (.82, 16), (.62, 10), (.01, 9)]; Z = lambda a: 1 + .16 * math.cos(a) ** 2 * (1 if math.cos(a) > 0 else .5); G = [[(math.cos(a) * r * 62, math.sin(a) * r * 34, 5 + (z - 5) * (Z(a) if z > 20 else 1)) for a in np.linspace(0, 2 * math.pi, n + 1)] for r, z in P]
    T, U = [], []
    for j in range(len(P) - 1):
        for k in range(n): q = [G[j][k], G[j][k + 1], G[j + 1][k + 1], G[j + 1][k]]; T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; u = [(k / 7, j / 3), ((k + 1) / 7, j / 3), ((k + 1) / 7, (j + 1) / 3), (k / 7, (j + 1) / 3)]; U += [[u[0], u[1], u[2]], [u[0], u[2], u[3]]]
    m.tris('copper' if 'copper' in M.MATS else 'honey', np.array(T, float), UV=U)
    w = [(math.cos(a) * 56, math.sin(a) * 30.6, 36) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]; m.tris('water', [[(0, 0, 36), w[k], w[(k + 1) % 24]] for k in range(24)]); [m.lathe('iron', [(6, 0), (5, 3), (3, 6)], 10, c=(x, y, 0)) for x in (-26, 26) for y in (-13, 13)]
    cloth(m, 'starch', [[(-70 + 26 * u, v * (37 if abs(v) < .99 else 38), (56 if abs(v) < .9 else 50) - (0 if abs(v) < .99 else 14 + 5 * math.sin(u * 7)) - 3 * u) for v in (-1, -.985, -.92, -.5, 0, .5, .92, .985, 1)] for u in np.linspace(0, 1, 6)]); m.col = [bx((0, 0, 24), (68, 36, 24))]
def basket_(m, i, what='cloth', r=17, h=22, seed=3):
    g = rng(seed); m.lathe('wicker', [(r * .8, 0), (r * .95, h * .4), (r * 1.02, h), (r * .92, h), (0, h * .45)], 14, caps=False); ring(m, 'wicker', r * 1.02, 1.3, h, n=14); [m.tube('wicker', [(s * r, -4, h), (s * (r + 3), 0, h + 7), (s * r, 4, h)], 1.1, 4) for s in (-1, 1)]
    for _ in range(9):
        a, q = g.uniform(0, 6.28), g.uniform(0, r * .6); c = (math.cos(a) * q, math.sin(a) * q, h * .62 + g.uniform(0, h * .4))
        if what == 'cloth': t = Mesh(); box(t, (S(i), 'starch', 'linen')[_ % 3], (0, 0, 0), (r * 1.1, r * .7, 5), 2.2, dull=1, hide='z'); m.add(t, c, R=rotz(g.uniform(0, 180)) @ rotx(g.uniform(-16, 16)), collide=False)
        elif what == 'wool': m.lathe((S(i), 'starch', 'honey', 'velvet')[_ % 4], [(0, -5), (3.5, -3.6), (5, 0), (3.5, 3.6), (0, 5)], 8, c=c, caps=False)
        else: t = Mesh(); t.lathe('timber', [(0, -r * .8), (2.7, -r * .78), (2.7, r * .78), (0, r * .8)], 7, caps=False); m.add(t, (c[0] * .2, c[1] * .3, c[2] + 4), R=rotz(g.uniform(0, 180)) @ rotx(90 + g.uniform(-14, 14)), collide=False)
    m.col = [bx((0, 0, h / 2), (r * .8, r * .8, h / 2))]
def pillow_heap(m, i): [m.add(CP.cush(k, a, 12), c, R=rotz(r) @ rotx(t), collide=False) for k, a, c, r, t in ((S(i), 40, (0, 0, 7), 12, 0), ('starch', 34, (22, 14, 8), 50, 14), ('fleece', 32, (-20, 12, 9), -30, 18), (S(i), 30, (4, 12, 20), 20, 24))]


OWN = set(REG) - _BEFORE  # what this file made: only put into the package when something uses it
