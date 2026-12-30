"""The western wing's furniture. Same conventions as props.py: front faces +y, wall things have their back at y=0, floors at z=0.
A name that starts with house_ is big and fixed, and shades the walls round it."""
import math
import numpy as np
import meshlib as M, props as P
from meshlib import Mesh, rotx, roty, rotz
from props import prop, candle_on, drips
import house_textures as HT

I3 = np.eye(3)
def bx(c, h, R=I3): return ('box', np.array(c, float), np.array(h, float), R)
def rng(n): return np.random.default_rng(n)
def circ(r, n=12, z=0., c=(0, 0), ph=0.): return [(c[0] + math.cos(a) * r, c[1] + math.sin(a) * r, z) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + ph]
def ring(m, mat, r, t, z=0., c=(0, 0), n=16, k=6): k = min(k, 3 if t < .45 else 4 if t < 3 else 5) if M.TOL else k; m.tube(mat, circ(r, M.round_enough(n, r), z, c), t * (1.08 if k < 5 else 1), k, closed=True)
def card(m, name, w, h, c=(0, 0, 0), R=None, thick=0.):
    """One of the written or painted things, standing in the xz plane and looking along +y, centred at c."""
    i = HT.CARDS.index(name); mat = f'cards{i // 16}'; i %= 16; u, v = (i % 4) / 4, (i // 4) / 4; e = .004; R = I3 if R is None else R; c = np.array(c, float)
    q = [(w / 2, 0, -h / 2), (-w / 2, 0, -h / 2), (-w / 2, 0, h / 2), (w / 2, 0, h / 2)]; m.quad(mat, [R @ np.array(p) + c for p in q], uv=((u + e, v + .25 - e), (u + .25 - e, v + .25 - e), (u + .25 - e, v + e), (u + e, v + e)))
    if thick: m.box('parch', c - R @ np.array([0, thick / 2 + .02, 0]), (w, thick, h), 0, R=R)
def fx(m, mat, w, h, c, two=False, uv=((0, 1), (1, 1), (1, 0), (0, 0))): m.quad(mat, [(c[0] + w / 2, c[1], c[2] - h / 2), (c[0] - w / 2, c[1], c[2] - h / 2), (c[0] - w / 2, c[1], c[2] + h / 2), (c[0] + w / 2, c[1], c[2] + h / 2)], uv=uv, two=two)
def heightfield(m, mat, xs, ys, f, sc=None):
    Q = []; g = [[(x, y, f(x, y)) for y in ys] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1): q = [g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]]; Q += [q[0], q[1], q[2], q[0], q[2], q[3]]
    Q = np.array(Q, float).reshape(-1, 3, 3); k = np.linalg.norm(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]), axis=1) > .02; m.tris(mat, Q[k], UV=None if sc is None else (Q[k][:, :, :2] / sc))
def cloth(m, mat, pts):
    """A grid of points [rows][cols] as a two-sided piece of cloth: its folds are round, and only a real crease (more than 65 degrees) stays sharp."""
    G = np.array(pts, float); sc = M.MATS[mat][1]; U = np.cumsum(np.concatenate([np.zeros((len(G), 1)), np.linalg.norm(np.diff(G, axis=1), axis=2)], 1), 1) / sc; V = np.cumsum(np.concatenate([np.zeros((1, G.shape[1])), np.linalg.norm(np.diff(G, axis=0), axis=2)], 0), 0) / sc; T, W, N = [], [], []; F = np.cross(G[1:, 1:] - G[:-1, :-1], G[1:, :-1] - G[:-1, 1:]); f = F / np.maximum(np.linalg.norm(F, axis=2, keepdims=True), 1e-9); r_, c_ = F.shape[:2]; round_ = np.allclose(G[:, 0], G[:, -1], atol=.01)
    def nn(i, j, a, b):
        "At corner a, b of piece i, j: with the pieces next to it, as far as they go on smoothly."
        n = np.zeros(3)
        for y in (a - 1, a):
            for x in (b - 1, b):
                x = x % c_ if round_ else x
                if 0 <= y < r_ and 0 <= x < c_ and f[y, x] @ f[i, j] > .42: n = n + F[y, x]
        l = np.linalg.norm(n); return n / l if l > 1e-9 else f[i, j]
    for i in range(r_):
        for j in range(c_):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; w = [nn(i, j, *k) for k in q]
            for t in ((0, 1, 2), (0, 2, 3)): T.append([G[q[k]] for k in t]); W.append([(U[q[k]], V[q[k]]) for k in t]); N.append([w[k] for k in t])
    T, W, N = np.array(T), np.array(W), np.array(N); d = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(d, axis=1) > .01; N[(N.mean(1) * d).sum(1) < 0] *= -1; T, W, N = T[ok], W[ok], N[ok]; m.tris(mat, T, N, W); m.tris(mat, T[:, ::-1], -N[:, ::-1], W[:, ::-1])
def drape(m, mat, w, h, z0=4, pole=True, amp=2.6, x0=0., gather=1.):
    n = round(w * gather / 3.74); xs = np.linspace(-w / 2, w / 2, n + 1); zs = np.linspace(h, z0, 5)  # four to each fold
    if pole: m.tube('timber', [(-w / 2 - 6, 0, h + 1), (w / 2 + 6, 0, h + 1)], 1.7, 6)
    cloth(m, mat, [[(x0 + x * (1 + .03 * math.sin(z * .05)), (amp * math.sin(x * .42 * gather) + amp * .45 * math.sin(x * .19 * gather + 1)) * (1.2 - .35 * z / h), z) for x in xs] for z in zs])
def cup(m, mat, c, r=3.4, h=6., inner=None, n=14, fill=.8):
    n = min(n, 10) if M.TOL else n
    m.lathe(mat, [(r * .8, 0), (r, .6), (r * 1.05, h * .6), (r, h), (r * .86, h), (r * .84, h * fill - .2), (.01, h * fill - .3)], n, c=c, caps=not M.TOL)
    if inner: m.lathe(inner, [(r * .86, h * fill), (.01, h * fill + .02)], n, c=c, caps=False)
def handle(m, mat, c, r, h, a=0., t=.55): x, y, z = c; m.tube(mat, [(x + math.cos(a) * (r + d), y + math.sin(a) * (r + d), z + k * h) for d, k in ((-.2, .82), (2.4, .74), (2.8, .42), (-.1, .2))], t, 4 if M.TOL else 6)
def bottle(m, c, seed=0, mat='bottle', s=1., cork=True, tip=None):
    g = rng(seed); r = 2.9 * s * g.uniform(.92, 1.1); h = 19 * s * g.uniform(.94, 1.08); t = Mesh(); t.lathe(mat, [(r * .92, 0), (r, h * .05), (r, h * .55), (r * .7, h * .66), (r * .33, h * .74), (r * .32, h * .92), (r * .44, h * .95), (0, h * .98)], 7, caps=False)
    if cork: t.lathe('parch', [(r * .28, h * .97), (0, h * 1.03)], 4, caps=False)
    m.add(t, c, R=tip, collide=False)
def book_(m, c, w, d, h, mat, a=0.): t = Mesh(); t.box(mat, (0, 0, h / 2), (w, d, h), .4); t.box('parch', (.5, 0, h / 2), (w - .3, d - .9, h - .9), 0); m.add(t, c, a)
def plank(m, mat, a, b, w, t, up=(0, 0, 1)):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); x = (b - a) / L; y = np.cross(np.array(up, float), x); y = y / np.linalg.norm(y); z = np.cross(x, y); m.box(mat, (a + b) / 2, (L, w, t), min(w, t) * .12, R=np.stack([x, y, z], 1))


# ---------------------------------------------------------------- the way in
@prop(floor=0, hav='stone')
def house_plaster(m):
    "The newer piece of wall, 96 x 176, back at y=-9. A hairline crack down it."
    n = 12; xs, zs = np.linspace(-48, 48, n + 1), np.linspace(0, 176, 2 * n + 1); g = rng(3); D = g.normal(0, .35, (n + 1, 2 * n + 1)); D[0] = D[-1] = 0; Q = []
    for i in range(n):
        for j in range(2 * n): q = [(xs[a], 1 + D[a, b], zs[b]) for a, b in ((i + 1, j), (i, j), (i, j + 1), (i + 1, j + 1))]; Q += [q[0], q[1], q[2], q[0], q[2], q[3]]
    m.tris('lime', np.array(Q, float).reshape(-1, 3, 3)); m.box('lime', (0, -5, 88), (96, 8, 176), 0)
    p = [(-14, 1.5, 172)]; 
    while p[-1][2] > 26: p.append((p[-1][0] + g.normal(1.2, 4), 1.6, p[-1][2] - g.uniform(6, 12)))
    m.tube('char', p, [.12 + .5 * math.sin(math.pi * i / len(p)) for i in range(len(p))], 4)
    for i in (4, 7, 9): b = p[i]; m.tube('char', [b, (b[0] + g.uniform(5, 14) * (-1) ** i, 1.6, b[2] - 9), (b[0] + g.uniform(12, 22) * (-1) ** i, 1.6, b[2] - 12)], [.4, .25, .1], 4)
    m.col = [bx((0, -4, 88), (48, 5, 88))]


@prop(floor=0)
def plasterfall(m):
    "What is left of it, swept to the two sides."
    g = rng(4)
    for i in range(46): s = 1 if i % 2 else -1; x = s * (44 - abs(g.normal(0, 7))); y = g.uniform(-16, 14); k = g.uniform(2, 9); m.box('lime', (x, y, k * .2), (k * g.uniform(.8, 1.6), k, g.uniform(.8, 2.6)), .3, R=rotz(g.uniform(0, 180)) @ rotx(g.uniform(-25, 25)))
    heightfield(m, 'lime', np.linspace(-48, 48, 33), np.linspace(-18, 18, 9), lambda x, y: 2.4 * max(0, (abs(x) - 26) / 22) ** 1.5 * (1 - (y / 18) ** 2) + .05)


@prop(floor=0, hav='cloth')
def quiltcurtain(m): "Heavy quilted curtain behind the plaster, 96 x 172. No collision."; drape(m, 'quilt', 92, 168, 3, amp=2.2, gather=.7)


@prop(floor=0, hav='wood')
def bolteddoor(m):
    "The house's own door, shut while there is a raid on. 96 x 176, planks and three iron straps, bolt drawn."
    for i in range(6): m.box('boards', (-40 + i * 16, 0, 88), (15.4, 7, 174), .6)
    for z in (28, 88, 150): m.box('iron', (0, 4.2, z), (92, 1.2, 7), .3); [m.lathe('iron', [(1.5, 0), (1.2, .8), (.01, 1.1)], 7, c=(x, 4.8, z), R=rotx(-90)) for x in range(-40, 41, 16)]
    m.tube('iron', [(6, 7, 104), (44, 7, 104)], 1.8, 8); [m.box('iron', (x, 5.6, 104), (3, 4, 7), .4) for x in (12, 30, 43)]; ring(m, 'iron', 4, .7, 0, n=12); m.col = [bx((0, 0, 88), (48, 5, 88))]


def tframe(m, w, h):
    for s in (-1, 1): m.box('timber', (s * (w / 2 + 6), 3, h / 2), (13, 8, h), 1)
    m.box('timber', (0, 3.6, h + 7), (w + 34, 10, 15), 1.2); m.box('timber', (0, 6, h + 16), (w + 40, 13, 4), .8)
for _w, _h in ((96, 192), (96, 176), (96, 208)):
    def _g(m, w=_w, h=_h): "A timber door frame standing proud of the wall it is on."; tframe(m, w, h)
    _g.__name__ = f'tframe_{_w}_{_h}'; prop(floor=0, hav='wood')(_g)


for _mat, _nm in (('plaid', 'plaid'), ('fur', 'fur'), ('green', 'green')):
    def _g(m, mat=_mat):
        "A heavy hanging, tied back to the left of its doorway, with a pelmet. 96 wide, for a 192 door."
        m.tube('timber', [(-56, 7, 188), (56, 7, 188)], 1.8, 6); zs = (186, 158, 126, 104, 92, 80, 48, 4)
        def row(z): t = (186 - z) / 182; k = abs(z - 92) / 92; w = 12 + 22 * min(1, k) ** .8 if z < 186 else 34; x0 = -48; return [(x0 + w * u, 7 + (2.8, 2.8, -2.8, -2.8)[(j + 1) % 4] * (.5 + .5 * min(1, k + .2)), z) for j, u in enumerate(np.linspace(0, 1, 15))]
        cloth(m, mat, [row(z) for z in zs]); m.tube('timber', [(-52, 4, 92), (-40, 12, 90), (-34, 7, 92)], 1.1, 4)
        cloth(m, mat, [[(x, 9 + 1.6 * math.sin(x * .32), z) for x in np.linspace(-52, 52, 27)] for z in (190, 166)])
    _g.__name__ = 'hanging_' + _nm; prop(floor=0, hav='cloth')(_g)


for _i, _k in enumerate(('linen', 'bed', 'still', 'smithy', 'cellar', 'well')):
    def _g(m, k=_k):
        "A doorway bricked across, with Hrodgir's chalk on a smear of plaster. 96 wide; slides into the floor when it gives."
        h = {'cellar': 176, 'well': 208}.get(k, 192); m.box('brick', (0, -2, h / 2), (96, 16, h), 0); g = rng(len(k)); 
        for i in range(26): x, z = g.uniform(-42, 42), g.uniform(6, h - 6); (abs(x) < 36 and 66 < z < 142) or m.box('brick', (x // 16 * 16 + 8, 6.2, z // 8 * 8 + 4), (15, 1.6, 7), .4)
        m.sdf('lime', lambda p: np.sqrt((p[..., 0] / 37) ** 4 + ((p[..., 2] - 104) / 40) ** 4) ** .5 * 6 - 6 + np.abs(p[..., 1] - 6) * 2.2 + .5 * np.sin(p[..., 0] * .4) * np.sin(p[..., 2] * .3), (-44, 2, 60), (44, 11, 148), 2.2); card(m, 'chalk_' + k, 64, 64, (0, 9.6, 104)); m.col = [bx((0, -1, h / 2), (48, 8, h / 2))]
    _g.__name__ = 'brickdoor_' + _k; prop(floor=0, hav='stone')(_g)


@prop(floor=0)
def brickstack(m):
    "The same bricks, stacked by somebody tidy. Back at y=0."
    g = rng(6)
    for z in range(5):
        for i in range(4 - (z == 4)): m.box('brick', (-24 + i * 16 + (z % 2) * 4, 9, 4 + z * 7.6), (15, 16, 7.2), .5, R=rotz(g.uniform(-2, 2)))
    m.col = [bx((0, 9, 19), (34, 9, 19))]


# ---------------------------------------------------------------- the hearth hall
@prop(floor=0)
def house_hearth(m):
    "The big cooking hearth: 200 wide, 66 deep, mouth 140 x 104. Fire sits at (0,34,8). Hood to the ceiling at 288."
    m.box('slab', (0, 42, 3), (216, 84, 6), 1.5); m.box('brick', (0, 4, 70), (190, 8, 128), 0)
    for s in (-1, 1): m.box('blocks', (s * 85, 33, 58), (30, 66, 104), 2); m.box('trim', (s * 85, 35, 9), (36, 72, 14), 1.5); m.box('trim', (s * 85, 35, 107), (36, 72, 9), 1.5); m.box('brick', (s * 69, 26, 56), (4, 44, 100), 0)
    m.box('timber', (0, 37, 122), (212, 76, 20), 2); m.box('timber', (0, 40, 134), (222, 84, 5), 1); m.box('char', (0, 5.2, 60), (110, 5, 90), 1)
    P_ = []; prof = [(98, 62, 137), (84, 56, 190), (62, 44, 240), (54, 40, 290)]  # hood, narrowing upwards
    for (a, d, z), (b, e, y) in zip(prof[:-1], prof[1:]): P_ += [[(a, d, z), (-a, d, z), (-b, e, y), (b, e, y)], [(-a, d, z), (-a, 0, z), (-b, 0, y), (-b, e, y)], [(a, 0, z), (a, d, z), (b, e, y), (b, 0, y)]]
    T = np.array([[q[k] for k in t] for q in P_ for t in ((0, 1, 2), (0, 2, 3))], float); m.tris('lime', T)
    m.tube('iron', [(-66, 34, 96), (66, 34, 96)], 1.6, 8); m.tube('iron', [(-62, 18, 10), (-62, 18, 84), (-20, 34, 84)], 1.4, 7)
    m.col = [bx((s * 85, 33, 58), (16, 33, 58)) for s in (-1, 1)] + [bx((0, 37, 124), (106, 38, 13)), bx((0, 28, 214), (80, 28, 76)), bx((0, 4, 60), (96, 5, 60)), bx((0, 42, 3), (108, 42, 3))]


@prop(floor=0, hav='wood')
def kindling(m):
    "Laid and never lit: logs, sticks and a twist of straw on two firedogs. Generous hull, for reaching at."
    g = rng(7)
    for s in (-1, 1): m.box('iron', (s * 26, 0, 6), (3, 34, 3), .5); m.tube('iron', [(s * 26, 16, 6), (s * 26, 17, 18)], 1.4, 6)
    for i in range(4): m.tube('timber', [(-36 + g.uniform(-3, 3), -9 + i * 6.4, 11 + (i % 2) * 5), (36 + g.uniform(-3, 3), -9 + i * 6.4 + g.uniform(-3, 3), 11 + (i % 2) * 5)], 4.4, 7)
    for i in range(16): a = g.uniform(-1, 1); m.tube('parch', [(g.uniform(-20, 20), -12, 17 + g.uniform(0, 5)), (g.uniform(-20, 20), 14, 19 + g.uniform(0, 6))], .5, 4)
    m.hull([(x, y, z) for x in (-40, 40) for y in (-18, 22) for z in (0, 34)]); m.hull([(x, y, z) for x in (-34, 34) for y in (-14, 14) for z in (34, 66)])  # and something to point at from a chair


@prop(floor=0, hav='wood')
def house_table(m):
    "The long table, 220 x 66, top at z=52, on two trestles."
    for i in range(4): m.box('boards', (0, -24.4 + i * 16.3, 50), (220, 15.8, 4.4), .7)
    for s in (-1, 1): m.box('timber', (s * 78, 0, 45), (10, 58, 6), 1); m.box('timber', (s * 78, 0, 3), (10, 52, 6), 1); [plank(m, 'timber', (s * 78, t * 20, 5), (s * 78, t * 14, 43), 8, 7, up=(1, 0, 0)) for t in (-1, 1)]
    m.box('timber', (0, 0, 14), (150, 5, 8), .8); m.col = [bx((0, 0, 50), (110, 33, 3))] + [bx((s * 78, 0, 24), (6, 26, 22)) for s in (-1, 1)]


@prop(floor=0, hav='wood')
def house_settle(m):
    "High-backed settle, 128 wide, seat at z=34. Keeps the draught off."
    m.box('timber', (0, 20, 32), (124, 40, 4), .8); m.box('timber', (0, 38, 16), (124, 3, 30), .6)
    for i in range(7): m.box('boards', (-52.5 + i * 17.5, 3, 70), (16.8, 4, 104), .6)
    m.box('timber', (0, 4, 123), (130, 8, 6), 1.2)
    for s in (-1, 1): m.box('timber', (s * 62, 20, 30), (5, 42, 60), 1); m.box('timber', (s * 62, 12, 86), (5, 22, 72), 1); m.box('timber', (s * 62, 24, 60), (7, 38, 4), 1)
    m.box('fur', (0, 21, 36), (112, 34, 4), 1.6); m.col = [bx((0, 20, 18), (62, 20, 18)), bx((0, 3, 80), (64, 4, 46)), *[bx((s * 62, 18, 32), (4, 20, 32)) for s in (-1, 1)]]


@prop(floor=0, hav='wood')
def housechest(m):
    "A household chest, 84 x 42 x 46, iron at the corners and a brass plate for the name."
    for i in range(3): m.box('boards', (0, 21, 7 + i * 10), (80, 38, 9.6), .5)
    for s in (-1, 1): m.box('timber', (s * 38, 21, 17), (6, 41, 34), .8); m.box('iron', (s * 38, 41.6, 17), (7, 1, 30), .2)
    a = np.linspace(0, math.pi, 9); L = [(21 - math.cos(t) * 20, 33 + math.sin(t) * 12) for t in a]
    for (y0, z0), (y1, z1) in zip(L[:-1], L[1:]): m.quad('timber', [(-41, y0, z0), (-41, y1, z1), (41, y1, z1), (41, y0, z0)][::-1], uv=None); [m.quad('iron', [(x - 3, y0, z0 + .5), (x - 3, y1, z1 + .5), (x + 3, y1, z1 + .5), (x + 3, y0, z0 + .5)][::-1], uv=None) for x in (-38, 38)]
    for s in (-1, 1): T = [[(s * 41, 21, 33), (s * 41, *L[i]), (s * 41, *L[i + 1])][::-s] for i in range(8)]; m.tris('timber', T)
    m.box('gold', (0, 40.6, 26), (22, 1.2, 9), .3); m.box('iron', (0, 41.6, 36), (8, 2, 9), .4); m.box('timber', (0, 21, 1.5), (84, 42, 3), .6); m.col = [bx((0, 21, 22), (42, 21, 22))]


@prop(floor=0, hav='wood')
def basket(m):
    "The sorting basket: a wicker hamper, 54 x 40 x 36, lid propped open against the wall."
    for i in range(6): z = i * 5.6; k = 1 + i * .02; m.box('wicker', (0, 21, 3 + z), (50 * k, 36 * k, 5.4), 1.4)
    m.box('char', (0, 21, 33.6), (46, 32, .6), 0); [m.tube('wicker', [(x0, y0, 34.6), (x1, y1, 34.6)], 1.7, 7) for x0, y0, x1, y1 in ((-27, 2, 27, 2), (27, 2, 27, 40), (27, 40, -27, 40), (-27, 40, -27, 2))]
    m.box('wicker', (0, 3, 50), (53, 3, 34), 1.2, R=rotx(4)); [m.tube('fur', [(s * 27, 12, 24), (s * 31, 16, 29), (s * 31, 26, 29), (s * 27, 30, 24)], 1.1, 6) for s in (-1, 1)]; cloth(m, 'linen', [[(x, 40.4 + .8 * math.sin(x * .5), z) for x in np.linspace(-20, 20, 12)] for z in (35.5, 28, 24)]); m.col = [bx((0, 21, 17), (27, 20, 17)), bx((0, 2.5, 50), (26, 2.5, 17))]


def pegboard(m, w, z0=66, z1=170):
    n = round(w / 20)
    for i in range(n): m.box('boards', (-w / 2 + (i + .5) * w / n, 1.6, (z0 + z1) / 2), (w / n - .5, 3, z1 - z0), .4)
    for z in (z0 - 2, z1 + 2): m.box('timber', (0, 2.6, z), (w + 8, 5.4, 6), .8)
    for i in range(int(w // 22)):
        for j, z in enumerate(np.arange(z0 + 14, z1 - 6, 26)): x = -w / 2 + 12 + i * 22 + (j % 2) * 10; x < w / 2 - 5 and m.tube('timber', [(x, 3, z), (x, 9, z + 2.4)], 1.05, 6)
    m.col = [bx((0, 1.6, (z0 + z1) / 2), (w / 2, 1.8, (z1 - z0) / 2))]
for _w in (100, 168, 232):
    def _g(m, w=_w): "A display wall: boards and pegs. Hold anything against it and let go."; pegboard(m, w)
    _g.__name__ = f'pegboard_{_w}'; prop(floor=0, hav='wood')(_g)


@prop(floor=0, hav='wood')
def longshelf(m):
    "The long shelf under the board: 168 long, 24 deep, top at z=56, with a lip."
    m.box('boards', (0, 12, 54), (168, 24, 4), .7); m.box('timber', (0, 23.4, 57), (168, 2, 5), .5); [m.box('timber', (s * 83, 12, 57), (2, 24, 5), .5) for s in (-1, 1)]
    for x in (-66, 0, 66): plank(m, 'timber', (x, 1.5, 30), (x, 21, 51), 5, 4, up=(1, 0, 0)); m.box('timber', (x, 1.6, 40), (5, 3, 26), .5)
    m.col = [bx((0, 12, 54), (84, 12, 2)), bx((0, 23.4, 58), (84, 1.2, 3))]


def sheet(m, w, d, h, seed, mat='linen', top=None):
    """Something under a dust sheet: a soft box with folds that spread at the floor."""
    g = rng(seed); ph = g.uniform(0, 6, 4); n = 40; lev = [(1., 0), (1.02, .06), (.98, .3), (.96, .7), (.93, .92), (.80, 1.), (.45, 1.02), (.01, 1.02)]; G = []
    for k, z in lev:
        r = []
        for i in range(n + 1):
            a = 2 * math.pi * i / n; e = 4.; c, s = math.cos(a), math.sin(a); q = (abs(c) ** e + abs(s) ** e) ** (-1 / e); f = 1 + (1 - z) * .085 * math.sin(a * 9 + ph[0]) + (1 - z) * .05 * math.sin(a * 17 + ph[1]); r.append((c * q * w / 2 * k * f, s * q * d / 2 * k * f, max(.2, z * h + (1.6 * math.sin(a * 3 + ph[2]) if z > .85 else 0))))
        G.append(r)
    cloth(m, mat, G); m.col = [bx((0, 0, h / 2), (w * .42, d * .42, h / 2))]
for _nm, _a in (('table', (222, 70, 56, 1)), ('settle', (130, 44, 122, 2)), ('chair', (40, 40, 78, 3)), ('chest', (86, 46, 50, 4)), ('tall', (90, 42, 146, 5)), ('bench', (150, 74, 78, 6)), ('bed', (170, 130, 62, 7)), ('low', (110, 60, 40, 8))):
    def _g(m, a=_a): "Under a sheet."; sheet(m, *a)
    _g.__name__ = 'sheet_' + _nm; prop(floor=0, hav='cloth')(_g)


@prop(floor=0, hav='cloth')
def sheet_person(m):
    "One of four shapes along a wall, under a sheet. Shoulders, a head, nothing else. It does not move."
    n = 36; G = []; g = rng(11); ph = g.uniform(0, 6, 3)
    for z, w, d in ((0, 19, 14), (6, 18, 13.4), (40, 15.6, 11), (80, 16, 10), (98, 18, 9.6), (106, 16, 9), (110, 9.4, 8.4), (114, 8.2, 8.6), (124, 8.4, 9), (131, 6.4, 7), (134, 2.6, 3), (134.6, .01, .01)):
        G.append([(math.cos(a) * w * (1 + .10 * (1 - z / 134) * math.sin(a * 8 + ph[0])), math.sin(a) * d * (1 + .10 * (1 - z / 134) * math.sin(a * 11 + ph[1])), z + .1) for a in np.linspace(0, 2 * math.pi, n + 1)])
    cloth(m, 'linen', G); m.col = [bx((0, 0, 66), (15, 10, 66))]


@prop(floor=0, hav='cloth')
def sheet_folded(m):
    "The fourth sheet, folded, on the floor where somebody was."
    for i in range(4): m.box('linen', (0, 0, 1.3 + i * 2.4), (38 - i * .6, 26 - i * .5, 2.5), 1)


@prop('static', 'cloth')
def furrug(m):
    "A pelt, about 150 x 104, with legs. Lies a finger thick."
    def edge(a): return (62 + 13 * abs(math.cos(a * 2 + .78)) ** 3 + 4 * math.sin(a * 5) , 40 + 14 * abs(math.cos(a * 2 + .78)) ** 3)
    a = np.linspace(0, 2 * math.pi, 49); T = []
    for a0, a1 in zip(a[:-1], a[1:]):
        P0, P1 = [(math.cos(t) * edge(t)[0] * k, math.sin(t) * edge(t)[1] * k) for t in (a0,) for k in (1, .93, .6, 0)], [(math.cos(t) * edge(t)[0] * k, math.sin(t) * edge(t)[1] * k) for t in (a1,) for k in (1, .93, .6, 0)]; Z = (.1, 1.5, 1.9, 1.7)
        for i in range(3): q = [(*P0[i], Z[i]), (*P1[i], Z[i]), (*P1[i + 1], Z[i + 1]), (*P0[i + 1], Z[i + 1])]; T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    T = np.array(T, float); ok = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > .01; m.tris('fur', T[ok])


@prop('static', 'cloth')
def braidrug(m):
    "A round rug plaited from rags, 120 across."
    for i in range(12): r = 4 + i * 4.9; m.tube(('plaid', 'linen', 'green', 'velvet', 'honey', 'black')[i % 6], circ(r, max(10, int(r * .7)), .9), 2.2, 5, closed=True)


@prop(floor=0, hav='cloth')
def snowboots(m):
    "A pair of tall boots just taken off, with the snow still on them."
    m.add(P.boots(), collide=False)
    for s in (-1, 1): [m.sdf('snowbank', lambda p, c=c, r=r: np.sqrt(((p[..., 0] - c[0]) / 1.2) ** 2 + (p[..., 1] - c[1]) ** 2 + ((p[..., 2] - c[2]) * 1.9) ** 2) - r + .3 * np.sin(p[..., 0] * 2 + p[..., 1]), np.array(c) - r - 2, np.array(c) + r + 2, .8) for c, r in (((s * 8, 10, 7), 3.6), ((s * 7, 2, 9), 2.6), ((s * 7, 12, 1), 4.2))]


for _i, (_k, _mat, _s, _tall) in enumerate((('linn', None, 0, 0), ('maud', 'honey', .80, 8), ('eira', 'black', .88, 12), ('quin', 'velvet', .92, 26), ('azh', 'char', 1., 22), ('gud', 'fur', 1.16, 18))):
    def _g(m, mat=_mat, s=_s, tall=_tall):
        "One of the row by the door, in order of size."
        for q in (-1, 1):
            if mat is None: m.lathe('water', [(3.4, 0), (3.2, .12), (.01, .16)], 12, c=(q * 5, -4, .05)); m.lathe('water', [(4.2, 0), (3.9, .12), (.01, .16)], 12, c=(q * 5.4, 5, .05)); [m.lathe('water', [(1., 0), (.01, .14)], 7, c=(q * 5.4 + (i - 2) * 1.9, 11 - abs(i - 1.4) * .9, .05), caps=False) for i in range(5)]; continue
            t = Mesh(); t.sdf(mat, lambda p: np.minimum(np.maximum(np.sqrt((p[..., 0] / 4.) ** 2 + ((p[..., 1] + 4) / 4.6) ** 2) * 4 - 4, np.maximum(-p[..., 2], p[..., 2] - max(5, tall))), (np.sqrt((p[..., 0] / 4.) ** 2 + ((p[..., 1] - 3) / 9.6) ** 2 + ((p[..., 2] - 2) / 5) ** 2) - 1) * 4 + 20 * (p[..., 2] < 0)), (-5.4, -10, -.6), (5.4, 14, max(8, tall + 2)), 1.1); m.add(t, (q * 6, 0, 0), q * -7, s)
    _g.__name__ = 'shoes_' + _k; prop(floor=0, hav='cloth')(_g)


@prop(hav='wood')
def pegs6(m):
    "Six pegs on a board, 112 wide, for six people. Pegs at z=0, x = -45, -27, ... 45."
    m.box('timber', (0, 1.6, 0), (116, 3.2, 9), .8); [m.tube('timber', [(x, 3, 0), (x, 9, 2.6)], 1.2, 7) for x in range(-45, 46, 18)]


def garment(m, mat, L, w0, w1, trim=None, seed=0):
    n = 14; g = rng(seed); ph = g.uniform(0, 6); G = []
    for z in np.linspace(3, -L, 8): t = (3 - z) / (L + 3); w = w0 + (w1 - w0) * t ** .7; G.append([(u * w, 7 + 3.4 * (1 - u * u) + 1.5 * math.sin(u * 9 + ph) * t, z) for u in np.linspace(-1, 1, n)])
    cloth(m, mat, G)
    if trim: cloth(m, trim, [[(p[0] * 1.005, p[1] + .25, p[2] + d) for p in G[-1]] for d in (3.5, 0)])
for _nm, _a in (('apron', ('starch', 58, 6, 15, None, 1)), ('shawl', ('honey', 34, 7, 16, 'fur', 2)), ('leather', ('fur', 62, 6, 14, None, 3)), ('cloak', ('velvet', 84, 7, 17, 'black', 4)), ('robe', ('black', 80, 6, 13, 'gold', 5))):
    def _g(m, a=_a): "On its owner's peg. Hangs from the origin, back at y=0."; garment(m, *a)
    _g.__name__ = 'peg_' + _nm; prop('static', 'cloth')(_g)


def pool(m, r, seed, mat='water', sq=.7, z=.12):
    g = rng(seed); a = np.linspace(0, 2 * math.pi, 27)[:-1]; R = r * (1 + .16 * np.sin(a * 2 + g.uniform(0, 6)) + .10 * np.sin(a * 5 + g.uniform(0, 6))); p = [(math.cos(t) * q, math.sin(t) * q * sq, z) for t, q in zip(a, R)]; m.tris(mat, [[(0, 0, z + .06), p[i], p[(i + 1) % 26]] for i in range(26)])
for _i in range(3):
    def _g(m, i=_i): "A puddle, where she stood."; pool(m, (16, 11, 20)[i], 20 + i); i and pool(m, 4, 30 + i, z=.1)
    _g.__name__ = f'puddle{_i}'; prop('static', 'stone')(_g)


@prop('static', 'stone')
def footprints(m):
    "Six wet steps of bare feet, going +y. 200 long."
    for i in range(6):
        t = Mesh(); s = 1 if i % 2 else -1; t.lathe('water', [(2.9, 0), (.01, .12)], 12, c=(0, -5, .05), caps=False); t.lathe('water', [(3.7, 0), (.01, .12)], 12, c=(0, 3.6, .05), caps=False); [t.lathe('water', [(.95, 0), (.01, .1)], 6, c=((k - 2) * 1.7, 9.2 - abs(k - (2.6 - s * 1.2)) * .8, .05), caps=False) for k in range(5)]; m.add(t, (s * 6, -84 + i * 34, 0), -s * 6)


@prop(floor=0, hav='metal')
def hobkettle(m):
    "A fat iron kettle that is kept near the boil. Handle over the top."
    m.lathe('iron', [(8, 0), (9.6, 2), (10.6, 7), (9, 12.4), (5.4, 14.6), (5.2, 15.4), (3, 16.4), (1, 16.8), (1.2, 18), (.01, 18.8)], 18); m.tube('iron', [(9, 0, 7), (14, 0, 10), (16.4, 0, 14)], [2, 1.4, 1], 8); m.tube('iron', [(-8.4, 0, 12), (-9, 0, 20), (0, 0, 25), (9, 0, 20), (8.4, 0, 12)], .7, 6); m.hull([(x, y, z) for x in (-11, 14) for y in (-10, 10) for z in (0, 18)])


@prop(floor=0)
def candlecluster(m):
    "Three fat candles on a pewter dish, for the middle of the long table. Wicks at (0,0,14.8), (-6,3,10.8), (6,2,8.8)."
    m.lathe('iron', [(13, 0), (13.6, 1), (13.4, 1.6), (12, .9), (0, .9)], 18, caps=False)
    for c, h, s in (((0, 0), 13, 1), ((-6, 3), 9, 2), ((6, 2), 7, 3)): P.candle(m, .8, 3, h, s, c)


def flames(pts, k=1.):
    def f(m):
        "Candle flames, all of one piece."
        for x, y, z in pts:
            for a in (0, 90): c, s = math.cos(math.radians(a)) * 3.4 * k, math.sin(math.radians(a)) * 3.4 * k; m.quad('flame', [(x - c, y - s, z - 1.2 * k), (x + c, y + s, z - 1.2 * k), (x + c, y + s, z + 9.4 * k), (x - c, y - s, z + 9.4 * k)], two=True)
            fx(m, 'glow', 16 * k, 16 * k, (x, y, z + 3 * k), two=True); m.quad('glow', [(x, y - 8 * k, z - 5 * k), (x, y + 8 * k, z - 5 * k), (x, y + 8 * k, z + 11 * k), (x, y - 8 * k, z + 11 * k)], two=True)
    return f
def fl(name, pts, k=1., sway=5.1): f = flames(pts, k); f.__name__ = name; prop('effect', sway=sway)(f)
fl('flames_cluster', [(0, 0, 15.6), (-6, 3, 11.6), (6, 2, 9.6)])


@prop(floor=0, hav='metal')
def candletree(m):
    "A standing candle tree, 118 tall, five arms. Wicks listed in TREE."
    m.lathe('iron', [(15, 0), (15, 1.4), (5, 4), (1.8, 10), (1.6, 92), (3, 95), (1.4, 99.2)], 9, caps=False)
    for i, (x, y, z) in enumerate(TREE): (x or y) and m.tube('iron', [(0, 0, 84), (x * .5, y * .5, 82), (x, y, z - 13)], .9, 4); m.lathe('iron', [(0, z - 13.6), (4.5, z - 11.4), (0, z - 11.4)], 9, caps=False, c=(x, y, 0)); P.candle(m, z - 11.4, 2.2, 9.6, i, (x, y))
    m.col = [bx((0, 0, 50), (5, 5, 50))]
TREE = [(0, 0, 112)] + [(math.cos(a) * 15, math.sin(a) * 15, 104) for a in np.arange(4) * math.pi / 2 + .5]
fl('flames_tree', [(x, y, z + .6) for x, y, z in TREE], .9, 6.2)


# ---- the storm window. Local frame: x along the wall, y out into the hall, back wall of the embrasure at y=0
@prop(floor=0)
def house_windowseat(m):
    "Fills the embrasure (160 wide, 44 deep): two seats facing each other across a footwell, a fur on each, the sill between them and the glass."
    m.box('blocks', (0, 7, 33), (160, 14, 66), 0); m.box('trim', (0, 8.6, 68), (160, 18, 5), 1)
    for s in (-1, 1): m.box('timber', (s * 56, 31, 16), (48, 38, 30), 1); m.box('boards', (s * 56, 31, 33), (50, 41, 4), 1); m.box('fur', (s * 56, 31, 36.4), (46, 37, 4.4), 1.8); m.box('timber', (s * 78, 32, 74), (5, 40, 76), 1); m.box('quilt', (s * 73, 31, 56), (7, 30, 32), 3, R=roty(s * 9)); m.box('timber', (s * 74, 51, 100), (14, 8, 200), 1.2)
    m.box('timber', (0, 31, 5), (64, 38, 10), .8); m.box('fur', (0, 31, 11), (62, 36, 3), 1.4); m.box('timber', (0, 51, 203), (166, 9, 12), 1.2)
    m.col = [bx((s * 56, 31, 18), (25, 20, 18)) for s in (-1, 1)] + [bx((0, 31, 6), (32, 19, 6)), bx((0, 7, 34), (80, 8, 34)), *[bx((s * 78, 32, 100), (4, 20, 100)) for s in (-1, 1)]]


def mullions(m, w, h, z, y, nx, nz, t=2.4):
    for i in range(nx + 1): x = -w / 2 + i * w / nx; m.box('iron' if 0 < i < nx else 'timber', (x, y, z), ((1.4 if 0 < i < nx else 7), 3 if 0 < i < nx else 8, h + 8), .4)
    for j in range(nz + 1): q = z - h / 2 + j * h / nz; m.box('iron' if 0 < j < nz else 'timber', (0, y, q), (w + 10, 3 if 0 < j < nz else 8, 1.4 if 0 < j < nz else 7), .4)
@prop('effect')
def stormpane(m):
    "The glass: thick, greenish, frost in the corners, in an iron grid. 124 x 112, middle at z=128. Sits 9 in front of the back wall."
    mullions(m, 124, 112, 128, 12, 4, 3); [fx(m, 'frostpane', 60, 110, (s * 31, 10, 128), uv=((0, 1), (1, 1), (1, 0), (0, 0))) for s in (-1, 1)]; g = rng(31)
    for i in range(18): x = g.uniform(-58, 58); m.box('ice', (x, 14, 73 + g.uniform(0, 1.5)), (g.uniform(4, 11), g.uniform(3, 6), g.uniform(1.5, 4)), 1)
@prop('effect', sway=6.5)
def windowsnow(m):
    "Snow blowing past between the glass and the light behind it."
    for y, u in ((3.2, 0.), (4.4, .37), (5.8, .7)): m.quad('snow', [(66, y, 66), (-66, y, 66), (-66, y, 190), (66, y, 190)], uv=((u, 1.1), (u + 1, 1.3), (u + 1, .1), (u, -.1)))
@prop('effect')
def windowday(m): "Grey light over the ice, seen from a cliff."; fx(m, 'winday', 130, 118, (0, 1.4, 128))
@prop('effect', sway=47)
def windownight(m): "The same sky after dark. It drifts; it never flickers."; fx(m, 'winnight', 136, 124, (0, 1.4, 128))
@prop(floor=0)
def slitwindow(m):
    "A slit window for a bedchamber: 34 x 92 of glass, middle at z=112, in a stone surround that stands 12 off the wall."
    for s in (-1, 1): m.box('trim', (s * 25, 7, 112), (14, 14, 118), 1.4)
    m.box('trim', (0, 7, 176), (72, 15, 14), 1.4); m.box('trim', (0, 9, 56), (76, 19, 10), 1.4); m.box('fur', (0, 11, 62.4), (46, 13, 3), 1.2); m.col = [bx((0, 6, 112), (33, 7, 66))]
@prop('effect')
def slitpane(m):
    mullions(m, 36, 96, 112, 9, 2, 4); fx(m, 'frostpane', 35, 95, (0, 7.4, 112))
@prop('effect', sway=6.8)
def slitsnow(m): [m.quad('snow', [(18, y, 62), (-18, y, 62), (-18, y, 162), (18, y, 162)], uv=((u, 1), (u + .3, 1.1), (u + .3, .1), (u, 0))) for y, u in ((3, .1), (4.6, .55))]
@prop('effect')
def slitday(m): fx(m, 'winday', 38, 98, (0, 1.4, 112), uv=((.3, 1), (.6, 1), (.6, 0), (.3, 0)))
@prop('effect', sway=53)
def slitnight(m): fx(m, 'winnight', 38, 98, (0, 1.4, 112), uv=((.2, 1), (.55, 1), (.55, 0), (.2, 0)))


# ---- the porch in the far north
@prop('static', 'stone')
def icicles(m):
    "Icicles along a lintel, 186 wide. Hang from the origin."
    g = rng(40); x = -90
    while x < 90: L = g.uniform(5, 15) * (1.7 if g.random() < .16 else 1); r = 1.1 + L * .07; y = g.uniform(1, 6); m.tube('ice', [(x, y, 1), (x + .2, y, -L * .5), (x + g.uniform(-.4, .4), y, -L)], [r, r * .62, .08], 6); x += g.uniform(3, 8)
@prop('static', 'stone')
def rime(m):
    "Rime creeping in over the first floor stones, 180 wide, 120 deep. Starts at y=0."
    g = rng(41); ph = g.uniform(0, 6, 6); f = lambda x, y: .9 * max(0, 1 - y / (92 + 22 * math.sin(x * .05 + ph[0]) + 12 * math.sin(x * .13 + ph[1]))) ** .6 * (.75 + .25 * math.sin(x * .21 + y * .17 + ph[2])) - .06
    heightfield(m, 'snowbank', np.linspace(-90, 90, 41), np.linspace(0, 120, 25), f)
    for i in range(60): x, y = g.uniform(-88, 88), 100 * g.random() ** 1.6; f(x, y) > .1 and m.box('ice', (x, y, .6), (g.uniform(1, 5), g.uniform(1, 4), .9), .3, R=rotz(g.uniform(0, 180)))
@prop('static', 'stone')
def rimewall(m):
    "Frost feathers on a wall by the door, 70 wide, 90 high. Back at y=0."
    g = rng(42)
    for i in range(26): x, z = g.uniform(-30, 30), 90 * g.random() ** 1.7; [m.tube('ice', [(x, .3, z), (x + math.cos(a) * L * .5, .5, z + math.sin(a) * L * .5), (x + math.cos(a) * L, .2, z + math.sin(a) * L)], [.35, .5, .05], 4) for a in np.linspace(.2, 2.9, 5) for L in (g.uniform(4, 11),)]
@prop('static', 'cloth')
def bigdrift(m): "A much deeper drift, 190 wide, 90 deep, 46 high. Back at y=0."; m.add(P.snowdrift(), collide=False); t = m.parts['snowbank'][0]; m.parts['snowbank'][0] = (t[0] * [1, 1.45, 1.8], *t[1:])
@prop('effect')
def skyday(m): "The sky slit by day: a hard white."; fx(m, 'skyglow', 90, 20, (0, .7, 0)); fx(m, 'skyglow', 84, 15, (0, .9, 0))
@prop('effect', sway=61)
def skyaurora(m): "The sky slit by night."; fx(m, 'aurora', 96, 21, (0, .7, 0)); fx(m, 'aurora', 90, 18, (0, 1.2, 0), uv=((1, 1), (.2, 1), (.2, 0), (1, 0)))


import house_rooms  # the six rooms' own things
