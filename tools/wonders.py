"""The six surprises, one for each room that is whole again. SPOILERS. Each has a case that is there from then on, a cover (hid) that
goes when he touches it, and what was under it (won). What moves (mov) has a twin that stands still (sti).
Same conventions as room_props.py. Pictures: room_textures.wonders()."""
import math
import numpy as np
from shapely.geometry import Polygon, box as rect2
import meshlib as M, castle_props as CP
from meshlib import Mesh, rotx, roty, rotz
from props import prop, R as REG
from house_props import rng, circ, ring, cloth, heightfield, I3
from castle_props import box, beam, cut, peg, boss, rect, drift_, lightline
from room_props import W, V, F, S, METAL

_B = set(REG); TAU = 2 * math.pi
CELL = ('star', 'warm', 'cool', 'shaft', 'ember', 'motes', 'ring', 'thread')
def cell(k): i = CELL.index(k); u, v = i % 4 / 4, i // 4 / 2; return (u + .004, v + .008, u + .246, v + .492)
def card(m, k, c, w, h, flat=False, down=False, two=False):
    "One small light: a card facing +y, or lying down."
    u0, v0, u1, v1 = cell(k); x, y, z = c; w, h = w / 2, h / 2; q = [(x + w, y, z - h), (x - w, y, z - h), (x - w, y, z + h), (x + w, y, z + h)] if not flat else [(x - w, y - h, z), (x + w, y - h, z), (x + w, y + h, z), (x - w, y + h, z)]
    uv = ((u0, v1), (u1, v1), (u1, v0), (u0, v0))
    if down: q, uv = q[::-1], uv[::-1]
    m.quad('wonder', q, uv=uv, two=two)
def bx(m, mat, x0, x1, y0, y1, z0, z1, b=.4, hide=''): box(m, mat, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), b, hide=hide)
def hit(m, x0, x1, y0, y1, z0, z1): m.col.append(('box', np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]), np.array([(x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2]), I3))  # what a foot stops at and a finger finds
def mirror(t):
    for k in t.parts: t.parts[k] = [((P * [-1, 1, 1])[:, ::-1], (N * [-1, 1, 1])[:, ::-1], U[:, ::-1], c_[:, ::-1] if c_.ndim > 1 else c_) for P, N, U, c_ in t.parts[k]]
def post(m, mat, pts, c, n=12): m.lathe(mat, list(pts) + [(.01, pts[-1][1])], n, c=c)
def pic(m, mat, uv, w, h, c):
    "A picture that gives its own light, facing +y; c: the middle."
    u0, v0, u1, v1 = uv; x, y, z = c; w, h = w / 2, h / 2; m.quad(mat, [(x + w, y, z - h), (x - w, y, z - h), (x - w, y, z + h), (x + w, y, z + h)], uv=((u0, v1), (u1, v1), (u1, v0), (u0, v0)))


# ---------------------------------------------------------------- 0 the hall, small enough to hold
@prop()
def dollcase(m):
    "A cabinet on a stand, 116 wide, its front open."
    hit(m, -58, 58, 0, 45, 0, 170)
    w = W(0); f = F(0); g = 'gold'
    for sx in (-1, 1):
        for y in (6, 40): m.lathe(V(0), [(2.4, 0), (3.6, 3), (2.2, 6), (3., 20), (2., 34), (3.4, 50), (2.6, 58)], 12, c=(sx * 52, y, 0)); boss(m, g, (sx * 52, y + 3, 40), 2.2)
        bx(m, w, sx * 57 - 1.2, sx * 57 + 1.2, 1, 44, 62, 156, .5)
    m.tube(w, [(-52, 23, 12), (0, 23, 16), (52, 23, 12)], 1.5, 8); [m.tube(w, [(s * 52, 6, 12), (s * 52, 40, 12)], 1.5, 8) for s in (-1, 1)]; bx(m, w, -58, 58, 0, 45, 58, 63, .7); bx(m, w, -58, 58, 0, 45, 154, 157, .7); bx(m, w, -57, 57, 0, 2, 62, 156, .3)
    n = 24; top = [(-60 + 120 * i / n, 157 + 15 * math.sin(math.pi * i / n) ** .7 + (5 if i in (0, n) else 0)) for i in range(n + 1)]; cut(m, w, Polygon([(-60, 156)] + top + [(60, 156)]), 3, (0, 44, 0)); m.tube(g, [(x, 45.8, z - 2.2) for x, z in top[1:-1]], .7, 6); boss(m, g, (0, 45.6, 164), 4.4); bx(m, w, -59, 59, 0, 46, 156, 159, .8)
def doors_(m, a):
    for s in (-1, 1):
        t = Mesh(); bx(t, W(0), 0, 57, 0, 2.2, -46, 46, .5); bx(t, F(0), 5, 52, 1.9, 2.7, -41, 41, .2); t.tube('gold', [(5, 2.8, -41), (52, 2.8, -41), (52, 2.8, 41), (5, 2.8, 41), (5, 2.8, -41)], .5, 5); boss(t, 'gold', (53.5, 2.9, 0), 1.5); a_ = a * s; R = rotz(a_)
        if s > 0: mirror(t)  # hung on the right, opening outwards
        m.add(t, (s * 57.4, 44.4, 109), R=R, collide=False)
@prop()
def dollroom(m):
    "What every state of the small hall has: its floor, its back wall with the windows, the stair and the hearth."
    bx(m, 'slab', -55, 55, 3, 42, 63.2, 66, .3); cut(m, 'lime', rect2(-55, 66, 55, 153).difference(Polygon([(-37, 84), (-37, 118), (-32, 128), (-27, 118), (-27, 84)])).difference(Polygon([(-5, 84), (-5, 118), (0, 128), (5, 118), (5, 84)])).difference(Polygon([(27, 84), (27, 118), (32, 128), (37, 118), (37, 84)])), 1.4, (0, 5, 0))
    [pic(m, 'seanight', (.30 + i * .05, .2, .34 + i * .05, .8), 11, 46, (x, 3, 106)) for i, x in enumerate((-32, 0, 32))]
    for k in range(9): bx(m, 'dressed', -14 + k * .5, 14 - k * .5, 8, 24 - k * 1.9, 66 + k * 1.6, 67.6 + k * 1.6, .1)
    bx(m, 'dressed', 44, 55, 12, 34, 66, 84, .4); bx(m, 'black', 43.6, 46, 16, 30, 66.2, 78, .1); cut(m, 'dressed', Polygon([(-12, 84), (12, 84), (7, 104), (7, 150), (-7, 150), (-7, 104)]), 10, (50, 23, 0), rotz(90)); m.box('ember', (44, 23, 67.4), (2, 10, 2.4), .5)
def pillars(m, broken=(), wood='dressed'):
    for i, x in enumerate((-40, -20, 20, 40)):
        for y in (13, 33):
            h = 62 if (i, y) not in broken else 16; m.lathe(wood, [(2.6, 0), (2.6, 2), (1.5, 3), (1.4, h - 4), (2.4, h), (.01, h)], 12, c=(x, y, 66))
            if h > 20: [m.tube(wood, [(x, y, 126), (x + s * 5, y, 138), (x + s * 10, y, 144)], .8, 6) for s in (-1, 1)]
def candles_(m, n, seed, lo, hi):
    g = rng(seed)
    for _ in range(n): x, y, z = g.uniform(-48, 48), g.uniform(10, 36), g.uniform(lo, hi); m.lathe('wax', [(.35, 0), (.35, 2.4), (.01, 2.5)], 6, c=(x, y, z)); card(m, 'warm', (x, y + .3, z + 3.2), 3.6, 4.2)
@prop()
def dollhall_0(m):
    pillars(m, {(0, 33), (2, 13), (1, 33)}); [drift_(m, sx, sy, h, (x, y, 66), sd, False) for x, y, sx, sy, h, sd in ((-30, 28, 15, 9, 5, 3), (24, 16, 12, 7, 4, 5), (-46, 12, 9, 8, 6, 7), (36, 35, 13, 5, 3, 9))]; g = rng(3); [m.box('dressed', (x, y, 67), (g.uniform(1.5, 4), g.uniform(1.5, 4), 2), .3, rotz(g.uniform(0, 90))) for x, y in zip(g.uniform(-46, 46, 26), g.uniform(9, 38, 26))]
    m.lathe('dressed', [(1.5, 0), (1.4, 30), (.01, 30)], 12, c=(-22, 36, 67.4), R=roty(78)); card(m, 'warm', (43, 23, 70), 12, 12)
@prop()
def dollhall_1(m):
    pillars(m); [m.tube('pine', [(x, y, 66), (x, y, 132)], .45, 6) for x in (-30, -12) for y in (15, 30)]; [bx(m, 'pine', -31, -11, 14, 31, z, z + .7, .1) for z in (92, 116)]; m.tube('pine', [(-30, 30, 66), (-12, 30, 92)], .4, 6); bx(m, 'pine', 16, 34, 20, 27, 71, 72, .2); [m.tube('pine', [(x, y, 66), (x, y, 71)], .4, 5) for x in (17, 33) for y in (21, 26)]; card(m, 'warm', (43, 23, 70), 16, 16); [card(m, 'warm', (x, 7, 96), 7, 8) for x in (-20, 20)]
def splendid(m):
    pillars(m); bx(m, 'oak', 18, 38, 20, 28, 71, 72.4, .3); [post(m, 'oak', [(.6, 0), (1, 3), (.6, 5)], (x, y, 66), 8) for x in (20, 36) for y in (22, 26)]; bx(m, 'velvet', -14, 14, 25, 40, 66, 66.5, .1); m.box('gold', (0, 9.6, 88), (6, 3, 14), .6); m.box('velvet', (0, 11.4, 86), (4.6, .6, 9), .2)
    for i, x in enumerate((-46, -20, 20, 46)): rect(m, 'hangings', ((i % 4) / 4 + .002, .002, i % 4 / 4 + .248, .498), 9, 30, (x, 6.6, 108), nx=3, nz=4, wave=.3, seed=i)
    for x in (-30, 0, 30): m.tube('gold', [(x, 23, 150), (x, 23, 132)], .25, 5); m.add(ring_('gold', 6, .5), (x, 23, 131)); [card(m, 'warm', (x + 6 * math.cos(a), 23 + 6 * math.sin(a), 133.4), 3.4, 4) for a in np.linspace(0, TAU, 7)[:-1]]
    card(m, 'warm', (43, 23, 72), 20, 20)
def ring_(mat, r, w): t = Mesh(); t.tube(mat, [(r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(0, TAU, 25)], w, 6); return t
@prop()
def dollhall_2(m): splendid(m); [bx(m, 'lime', -55, 55, 4, 42, 152, 153.4, .1)]
@prop()
def dollhall_3(m):
    splendid(m); candles_(m, 22, 5, 100, 142); m.quad('heaven', [(-55, 42, 152.6), (55, 42, 152.6), (55, 4, 152.6), (-55, 4, 152.6)], uv=((0, 0), (.6, 0), (.6, .25), (0, .25))); lightline(m, [(9 * math.cos(a), 32 + 6 * math.sin(a), 66.9) for a in np.linspace(0, TAU, 25)[:-1]], 1.2, True); [lightline(m, [(s * 30, y, 66.7) for y in (9, 22, 36)], 1.) for s in (-1, 1)]
DOLLS = (('starch', 'gold', 'honey'), ('black', 'starch', 'black'), ('green', 'honey', 'red'), ('red', 'iron', 'red'), ('velvet', 'fgold', 'black'), ('sea', 'fpearl', 'sea'))
SPOT = ((-6, 34), (28, 31.5), (-31, 22), (38, 14), (6, 15), (-44, 35))
def doll(i):
    a, b, hair = DOLLS[i]; a = a if a in M.MATS else 'cloth'; hair = hair if hair in M.MATS else 'black'
    def f(m):
        c = (*SPOT[i], 66.6); m.lathe(a, [(2.6, 0), (2.3, 2), (1.2, 5.4), (1.4, 7.4), (.5, 8.2), (.01, 8.3)], 12, c=c); m.lathe('starch', [(.01, 8), (.8, 8.4), (1, 9.4), (.7, 10.3), (.01, 10.5)], 10, c=c); m.lathe(hair, [(.01, 10.9), (.8, 10.6), (1.12, 9.7), (.9, 9.1)], 10, c=(c[0], c[1] - .25, c[2])); m.add(ring_(b, 1.3, .22), (c[0], c[1], c[2] + 5.4)); [m.tube(a, [(c[0] + s * 1.2, c[1], c[2] + 7.3), (c[0] + s * 1.9, c[1] + .8, c[2] + 5.6), (c[0] + s * .8, c[1] + 1.6, c[2] + 5)], .4, 5) for s in (-1, 1)]
    f.__name__ = f'doll_{i}'; prop()(f)
[doll(i) for i in range(6)]
@prop()
def dolldoors_shut(m): doors_(m, 0)
@prop()
def dolldoors_open(m): doors_(m, 104)


# ---------------------------------------------------------------- 1 a tassel, and what the roof of the bed does
@prop()
def bedtassel(m):
    "Hangs from the post at the foot of the bed; the knot is at z=0, it is 34 long."
    m.tube('steel', [(0, 0, 4), (0, 0, 0)], .5, 6); m.tube('sea', [(0, 0, 0), (.4, 0, -10), (0, 0, -18)], .55, 6); m.lathe('steel', [(.01, 0), (1.6, 1), (1.9, 3), (1.2, 4.6), (.01, 5)], 12, c=(0, 0, -22)); g = rng(5)
    for a in np.linspace(0, TAU, 27)[:-1]: r = 1.5; m.tube('sea', [(r * .6 * math.cos(a), r * .6 * math.sin(a), -21.6), (r * 1.2 * math.cos(a), r * 1.2 * math.sin(a), -28), (r * 1.25 * math.cos(a), r * 1.25 * math.sin(a), -34 + g.uniform(-.6, .6))], [.22, .2, .14], 5)
    m.col.append(('box', np.array([0, 0, -20.]), np.array([3., 3, 14]), I3))
STARS = __import__('castle').STARS
@prop('effect')
def bedsky(m):
    "The threads between the stars, and a little light behind them. Seen from below, z=0 is just under the cloth."
    P = [(x, y - 36, 0) for x, y in STARS]; card(m, 'cool', (0, 4, .4), 190, 150, flat=True, down=True)
    for a, b in list(zip(P, P[1:])) + [(P[8], P[2]), (P[5], P[7])]:
        q = Mesh(); lightline(q, [a, b], 3.4); T, _, U, _ = q.get('floorlight'); m.tris('floorlight', T[:, ::-1], UV=U[:, ::-1])
def stars_(n):
    def f(m):
        for x, y in STARS[:n + 1]: card(m, 'star', (x, y - 36, 0), 26, 26, flat=True, down=True); card(m, 'warm', (x, y - 36, .2), 11, 11, flat=True, down=True)
    f.__name__ = f'bedstar{n}'; f.__doc__ = 'Her stars, one for each time: as many as there are by then, in one drawing.'; prop('effect')(f)
for i in range(len(STARS)): stars_(i)


# ---------------------------------------------------------------- 2 a summer under glass
@prop()
def bellstand(m):
    "A small table of its own, 72 high, with a brass-bound foot for the glass."
    hit(m, -24, 24, 4, 52, 0, 122)
    post(m, V(2), [(4, 0), (6, 4), (3, 9), (4.4, 24), (2.6, 38), (5, 54), (3.6, 64), (6, 67)], (0, 28, 0), 16); [m.tube(W(2), [(0, 28, 12), (13 * math.cos(a), 28 + 13 * math.sin(a), 7), (21 * math.cos(a), 28 + 21 * math.sin(a), 1.4)], [2.6, 2., 2.4], 8) for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
    m.lathe(W(2), [(.01, 66), (24, 66), (26, 68), (25, 70.5), (.01, 70.5)], 40, c=(0, 28, 0)); m.lathe('gold', [(23.4, 70.4), (24, 72), (23, 73.6), (22, 73)], 40, c=(0, 28, 0)); m.lathe('pine', [(22, 73), (.01, 73)], 32, c=(0, 28, 0))
@prop()
def bellcloth(m):
    "The cloth over it: it has been washed as often as an altar cloth."
    n = 48; R_ = [(.01, 127), (8, 126), (17, 120), (23, 108), (25.4, 90), (26.6, 78), (28, 66), (28.6, 56)]; G = [[(r * (1 + (.0 if j < 4 else .05 * (j - 3) * math.cos(i / n * TAU * 9))) * math.cos(i / n * TAU), 28 + r * (1 + (.0 if j < 4 else .05 * (j - 3) * math.cos(i / n * TAU * 9))) * math.sin(i / n * TAU), z + (3 * math.cos(i / n * TAU * 4) if j == 7 else 0)) for i in range(n + 1)] for j, (r, z) in enumerate(R_)]; cloth(m, S(2), G)
@prop()
def bellmeadow(m):
    "Noon in the first week of summer: thirty across, and it goes on for ever."
    n = 36; c = (0, 28); m.tris('summer', *[np.array([[(0, 28, 76.5), (21.6 * math.cos(a), 28 + 21.6 * math.sin(a), 74), (21.6 * math.cos(b), 28 + 21.6 * math.sin(b), 74)] for a, b in zip(np.linspace(0, TAU, n + 1)[:-1], np.linspace(0, TAU, n + 1)[1:])])], UV=np.array([[(.5, .77), (.5 + .45 * math.cos(a), .77 + .21 * math.sin(a)), (.5 + .45 * math.cos(b), .77 + .21 * math.sin(b))] for a, b in zip(np.linspace(0, TAU, n + 1)[:-1], np.linspace(0, TAU, n + 1)[1:])]))
    A = np.linspace(math.radians(188), math.radians(352), 19); Q, U = [], []  # the sky stands behind it, bent like the glass
    for k, (a, b) in enumerate(zip(A, A[1:])):
        for j in range(6):
            z = lambda j: 74 + 46 * j / 6; r = lambda j: 21.4 * math.sqrt(max(.03, 1 - max(0, (z(j) - 92) / 30) ** 2)); p = lambda a, j: (r(j) * math.cos(a), 28 + r(j) * math.sin(a), z(j)); u = lambda k_: 1 - k_ / 18; v = lambda j: .5 - .5 * j / 6; q = [p(a, j), p(a, j + 1), p(b, j + 1), p(b, j)]; w = [(u(k), v(j)), (u(k), v(j + 1)), (u(k + 1), v(j + 1)), (u(k + 1), v(j))]
            for o in ((0, 1, 2), (0, 2, 3)): Q.append([q[i] for i in o]); U.append([w[i] for i in o])
    m.tris('summer', np.array(Q), UV=np.array(U)); g = rng(21)
    m.tube('timber', [(-8, 24, 75), (-8.6, 24, 81), (-7.4, 24.4, 87)], [1.4, 1., .7], 8); [m.lathe('green', [(.01, -s), (s * .8, -s * .6), (s, 0), (s * .7, s * .7), (.01, s)], 10, c=(-8 + x, 24 + y, 90 + z)) for x, y, z, s in ((0, 0, 2, 6), (-5, 1, -1, 4.4), (5, 0, -1, 4.6), (1, 3, 5, 4))]
    m.lathe('honey', [(2.6, 0), (2.9, 1.6), (2.4, 3.2), (1.5, 4.4), (.01, 4.9)], 12, c=(7, 27, 75.6)); m.box('black', (7, 29.8, 76.8), (1, .5, .8), 0)
    for _ in range(46):
        a, r = g.uniform(0, TAU), 20 * math.sqrt(g.uniform(.02, 1)); x, y = r * math.cos(a), 28 + r * math.sin(a); z = 76.5 - 2.5 * r / 21.6; h = g.uniform(1.6, 4.4); m.tube('green', [(x, y, z - .3), (x + g.uniform(-.5, .5), y, z + h)], .12, 4); m.lathe(('red', 'honey', 'starch', 'quilt', 'gold')[int(g.integers(5))], [(.01, -.3), (.8, .1), (.5, .5), (.01, .4)], 7, c=(x, y, z + h))
    for a in (20, 62, 118, 163): a = math.radians(a); [m.quad('wonder', [(q * math.cos(a) * r0, 28 + q * math.sin(a) * r0, z0), (q * math.cos(a + .05) * r0, 28 + q * math.sin(a + .05) * r0, z0), (q * math.cos(a + .05) * r1, 28 + q * math.sin(a + .05) * r1, z1), (q * math.cos(a) * r1, 28 + q * math.sin(a) * r1, z1)], uv=((.8, .74), (.8, .77), (.95, .77), (.95, .74)), two=True) for q in (22.8,) for (r0, z0), (r1, z1) in (((1, 74), (1, 98)), ((1, 98), (.8, 112)), ((.8, 112), (.4, 119)))]
    m.lathe('gold', [(.01, 0), (2.2, .4), (1, 2), (1.8, 4), (.01, 5.4)], 14, c=(0, 28, 119.6)); card(m, 'shaft', (3, 27, 97), 34, 44)
def bees_(m, k):
    g = rng(4)
    for _ in range(13): a, r, z = g.uniform(0, TAU), g.uniform(3, 17), g.uniform(80, 100); card(m, 'warm', (r * math.cos(a), 28 + r * math.sin(a), z), 1.6, 1.6, two=True)
    card(m, 'motes', (0, 32, 92), 30, 32)
@prop('effect', sway=5.7, fxat=(0, 28, 92))
def bellbees(m): bees_(m, 0)
@prop('effect')
def bellbees_still(m): bees_(m, 0)


# ---------------------------------------------------------------- 3 iron that flowers
def rose(m, c, s, R, seed):
    "An iron rose, about 2*s across, looking along +y."
    t = Mesh(); g = rng(seed); t.lathe('iron', [(.01, s * .2), (s * .17, s * .3), (s * .15, s * .66), (.01, s * .8)], 8, R=rotx(-90))
    for l, (n, r, up) in enumerate(((3, .36, .78), (4, .60, .66), (5, .84, .46), (6, 1.04, .22))):
        for k in range(n):
            a = k / n * TAU + l * .7 + g.uniform(-.08, .08); w = math.pi / n * 1.42; G = []
            for q, hq, out in ((0, 0, .22), (.45, .62, .66), (.82, 1., .92), (1, .90, 1.10)):  # up from the heart, out, and the lip turned over
                row = []
                for i in range(5): u = (i / 4 - .5) * 2; rr = s * r * out * (1 - .10 * u * u * q); b = a + u * w * (.5 + .5 * q ** .6); row.append((rr * math.cos(b), s * (up * hq * (1 - .22 * u * u * q) + .05), rr * math.sin(b)))
                G.append(row)
            cloth(t, 'iron', G)
    [t.tube('iron', [(0, -s * .1, 0), (s * 1.3 * math.cos(a), s * .05, s * 1.3 * math.sin(a))], [.5, .1], 4) for a in (.4, 2.5, 4.6)]; m.add(t, c, R=R, collide=False)
ROSES = [(-44, 38, 9), (-20, 62, 10), (14, 50, 9), (42, 74, 10), (-36, 92, 11), (-4, 104, 12), (30, 116, 10), (-50, 132, 9), (-18, 146, 11), (16, 158, 10), (46, 150, 9), (-34, 172, 8), (4, 26, 8)]
@prop()
def rosetrellis(m):
    "A niche lined with soot-black stone, 130 x 190, and an iron trellis in it with thirteen roses."
    hit(m, -74, 74, 0, 19, 0, 210)
    bx(m, 'black', -65, 65, 0, 1.5, 6, 196, .2)
    for s in (-1, 1): bx(m, 'dressed', s * 69 - 5, s * 69 + 5, 0, 18, 0, 200, .8)
    bx(m, 'dressed', -76, 76, 0, 20, 200, 210, 1.); bx(m, 'dressed', -74, 74, 0, 22, 0, 6, .8); [m.tube('iron', [(x, 5, 6), (x, 5, 200)], .9, 6) for x in (-56, -28, 0, 28, 56)]; [m.tube('iron', [(-64, 5.8, z), (64, 5.8, z)], .8, 6) for z in (30, 70, 110, 150, 188)]
    g = rng(8)
    for i, (x, z, s) in enumerate(ROSES): rose(m, (x, 9, z), s, rotx(g.uniform(-14, 14)) @ rotz(g.uniform(-18, 18)), i)
    for k, x0 in enumerate((-50, -8, 36)):  # three stems winding up through all of it, with leaves
        P = [(x0 + 17 * math.sin(z * .05 + k * 2), 7 + 1.4 * math.sin(z * .11), z) for z in range(6, 192, 9)]; m.tube('iron', P, [2. - 1.2 * i / len(P) for i in range(len(P))], 7)
        for i, p in enumerate(P[2::2]): s = 1 if i % 2 else -1; q = np.array(p); m.tris('iron', np.array([[q, q + (s * 6, 3, 4), q + (s * 11, 1, 1)], [q, q + (s * 11, 1, 1), q + (s * 5, 3, -3)], [q + (s * 6, 3, 4), q, q + (s * 11, 1, 1)], [q + (s * 11, 1, 1), q, q + (s * 5, 3, -3)]], float))
def leaves_(m, a):
    for s in (-1, 1):
        t = Mesh(); bx(t, 'scorch', 0, 63.5, 0, 2.6, -95, 95, .6); [bx(t, 'iron', 1, 62, 2.4, 3.6, z - 2, z + 2, .3) for z in (-80, 0, 80)]; [t.tube('iron', [(6, 3.2, z), (30, 3.8, z + 16), (54, 3.2, z)], .9, 6) for z in (-60, 20)]; boss(t, 'iron', (57, 3.4, -14), 3)
        if s > 0: mirror(t)
        m.add(t, (s * 64, 18.4, 102), R=rotz(-a * s), collide=False)  # into the room
@prop()
def roseleaves_shut(m): leaves_(m, 0)
@prop()
def roseleaves_open(m): leaves_(m, 112)
@prop('effect')
def rosehearts(m): [(card(m, 'ember', (x, 9 + s * .72, z), s * 1.5, s * 1.5), card(m, 'ember', (x, 4, z), s * 5, s * 5)) for x, z, s in ROSES]


# ---------------------------------------------------------------- 4 a morning in a box
@prop()
def sunbox(m):
    "A small theatre on a stand: ebony, 92 wide, with a crank on its right side and gilt round the opening."
    hit(m, -46, 46, 0, 41, 0, 150)
    w = W(4)
    for sx in (-1, 1):
        for y in (6, 34): post(m, V(4), [(2.6, 0), (3.4, 3), (2., 7), (3., 30), (2, 52), (3.4, 66), (2.8, 70)], (sx * 40, y, 0), 12)
        bx(m, w, sx * 44 - 2, sx * 44 + 2, 0, 40, 72, 142, .5)
    bx(m, w, -47, 47, 0, 41, 70, 74, .7); bx(m, w, -47, 47, 0, 41, 140, 144, .7); bx(m, w, -46, 46, 0, 1.6, 72, 142, .3); hole = Polygon([(-35, 80), (-35, 118)] + [(35 * math.cos(a), 118 + 16 * math.sin(a)) for a in np.linspace(math.pi, 0, 17)] + [(35, 118), (35, 80)])
    cut(m, w, rect2(-46, 72, 46, 142).difference(hole), 2, (0, 39, 0)); m.tube('fgold', [(x, 41.2, z) for x, z in hole.exterior.coords], .9, 6); n = 20; top = [(-48 + 96 * i / n, 144 + 13 * math.sin(math.pi * i / n) ** 1.3) for i in range(n + 1)]; cut(m, w, Polygon([(-48, 143)] + top + [(48, 143)]), 2.4, (0, 39, 0)); [m.tube('fgold', [(0, 41.4, 145), (18 * math.cos(a), 41.4, 145 + 9 * math.sin(a))], [.7, .2], 5) for a in np.linspace(.25, math.pi - .25, 9)]; boss(m, 'fgold', (0, 41.2, 146), 3.4)
    m.tube('fgold', [(46, 22, 104), (53, 22, 104), (53, 22, 114), (59, 22, 114)], .9, 7); m.lathe(V(4), [(1, 0), (1.9, 2), (1.5, 5), (.01, 6)], 10, c=(55, 22, 114), R=roty(90))
@prop()
def suncurtain(m): cloth(m, S(4), [[(-35.5 + 71 * i / 60, 36.6 + 1.5 * math.sin(i / 60 * TAU * 11), z) for i in range(61)] for z in (134, 118, 100, 79.4)]); m.tube('fgold', [(-36, 37, 80.4), (36, 37, 80.4)], .5, 5)
@prop()
def sunscene(m):
    "The painted morning, in four depths: sky, sun, two rows of hills."
    pic(m, 'sunrise', (0, .0, 1, .64), 88, 64, (0, 3, 110)); g = rng(6)
    for y, z0, a, v in ((13, 92, 4, .80), (22, 86, 4, .88)):
        xs = np.linspace(-44, 44, 23); top = [z0 + a * math.sin(x * .07 + y) + a * .5 * math.sin(x * .19 + y * 2) for x in xs]
        for i in range(22): U = lambda i, q: (i / 22, v + .1 * q); m.quad('sunrise', [(xs[i + 1], y, 74), (xs[i], y, 74), (xs[i], y, top[i]), (xs[i + 1], y, top[i + 1])], uv=(U(i + 1, 1), U(i, 1), U(i, 0), U(i + 1, 0)))
    for s in (-1, 1): cloth(m, S(4), [[(s * (35.6 - (11 - 5 * q) * i / 12), 37 + 1.2 * math.sin(i / 12 * TAU * 2.5), z) for i in range(13)] for q, z in ((0, 134), (.7, 112), (1, 98), (.6, 79.4))])
    card(m, 'warm', (0, 8, 106), 70, 60)
def rays_(m):
    for k in range(9): a = math.pi * (k + .5) / 9; u0, v0, u1, v1 = cell('shaft'); d = np.array([math.cos(a), 0, math.sin(a)]); n = np.array([-d[2], 0, d[0]]); b = np.array([0, 0, 0.]); q = [b + d * 8 - n * 1.4, b + d * 8 + n * 1.4, b + d * 40 + n * 6, b + d * 40 - n * 6]; m.quad('wonder', q[::-1], uv=((u1, v1), (u0, v1), (u0, v0), (u1, v0)), two=True)
    card(m, 'motes', (0, 12, 6), 66, 44)
@prop('effect', sway=13., fxat=(0, 0, 0))
def sunrays(m): "Placed where the painted sun is."; rays_(m)
@prop('effect')
def sunrays_still(m): rays_(m)


# ---------------------------------------------------------------- 5 a window a long way down
def ringed(m, mat, P, n):
    "A moulding bent into a ring round y, open in the middle. P: radius, y; the outside on the left."
    A = np.linspace(0, TAU, n + 1); sc = M.MATS[mat][1]; T, U = [], []; l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(P, float), axis=0).T))])
    for a, b in zip(A, A[1:]):
        for (r0, y0), (r1, y1), l0, l1 in zip(P, P[1:], l, l[1:]):
            q = [(r0 * math.cos(a), y0, r0 * math.sin(a)), (r1 * math.cos(a), y1, r1 * math.sin(a)), (r1 * math.cos(b), y1, r1 * math.sin(b)), (r0 * math.cos(b), y0, r0 * math.sin(b))]; u = [(a * 55 / sc, l0 / sc), (a * 55 / sc, l1 / sc), (b * 55 / sc, l1 / sc), (b * 55 / sc, l0 / sc)]
            for o in ((0, 2, 1), (0, 3, 2)): T.append([q[i] for i in o]); U.append([u[i] for i in o])
    m.tris(mat, np.array(T), UV=np.array(U)); [m.col.append(('box', np.array([56 * math.cos(a), 15, 56 * math.sin(a)]), np.array([11., 15, 8]), roty(-math.degrees(a)))) for a in A[:-1:4]]
@prop()
def seaeye(m):
    "A round window in a carved ring, 124 across, 30 deep; its middle is at z=0, its back against the wall."
    n = 48; ringed(m, 'dressed', [(48, 0), (48, 26), (52, 30), (58, 30), (62, 24), (62, 0)], n); m.tube('fpearl', [(50.4 * math.cos(a), 29.8, 50.4 * math.sin(a)) for a in np.linspace(0, TAU, n + 1)], 1.3, 6)
    for k in range(16):
        a = k / 16 * TAU; t = Mesh()  # shells round it
        for j in range(7): b = (j - 3) * .22; t.tube('starch' if k % 2 else 'bone', [(0, 0, -4), (5.4 * math.sin(b), 1.4, -4 + 9 * math.cos(b))], [1.2, .7], 6)
        m.add(t, (55 * math.cos(a), 30, 55 * math.sin(a)), R=roty(90 - math.degrees(a)), collide=False)
@prop()
def seaeye_shut(m):
    "Nine leaves of green bronze, closed like a sleepy eye."
    for k in range(9):
        a = k / 9 * TAU; p = [(47.6 * math.cos(a + j * .175), 47.6 * math.sin(a + j * .175)) for j in range(9)]; q = (5 * math.cos(a + 2.4), 5 * math.sin(a + 2.4)); cut(m, 'gold' if k % 2 else 'copper', Polygon(p + [q]).buffer(.6), 1.2, (0, 21 + k % 3 * 1.1, 0)); m.tube('gold', [(p[0][0], 23.4 + k % 3, p[0][1]), (p[0][0] * .5 + q[0] * .5 + 4 * math.sin(a), 24, p[0][1] * .5 + q[1] * .5 - 4 * math.cos(a)), (q[0], 24, q[1])], .5, 5)
    boss(m, 'fpearl', (0, 25, 0), 5)
@prop()
def seaeye_open(m):
    n = 40; A = np.linspace(0, TAU, n + 1); P = [[(0, 2, 0), (48.4 * math.cos(b), 2, 48.4 * math.sin(b)), (48.4 * math.cos(a), 2, 48.4 * math.sin(a))] for a, b in zip(A, A[1:])]; m.tris('abyss', np.array(P), UV=np.array([[(.5 - x / 98, .5 - z / 98) for x, y, z in t] for t in P])); g = rng(9)
    for k in range(9): x = -34 + k * 8.5 + g.uniform(-2, 2); z0 = -math.sqrt(48 ** 2 - x * x); m.tube('green', [(x, 9 + k % 3 * 4, z0), (x + 3, 9 + k % 3 * 4, z0 + g.uniform(8, 14)), (x - 1, 10 + k % 3 * 4, z0 + g.uniform(16, 27))], [1, .8, .15], 5)
    card(m, 'motes', (0, 18, 0), 62, 62)
    for k in range(4): a = .7 + k * .32; m.quad('wonder', [(46.6 * math.cos(a), 25, 46.6 * math.sin(a)), (42 * math.cos(a), 25, 42 * math.sin(a)), (42 * math.cos(a + .3), 25, 42 * math.sin(a + .3)), (46.6 * math.cos(a + .3), 25, 46.6 * math.sin(a + .3))], uv=((.8, .74), (.8, .77), (.95, .77), (.95, .74)), two=True)  # light on the curve of the glass
def whale_(m, u):
    w, h = 88, 34; pic(m, 'whale', (u, 0, u + .55, 1), w, h, (0, 6, 5))
@prop('effect', flow={'whale': ('u', 1, 64)})
def whale(m): "Once a minute, if he sits still."; whale_(m, .0)
@prop('effect')
def whale_still(m): whale_(m, .32)


OWN = [n for n in REG if n not in _B]
