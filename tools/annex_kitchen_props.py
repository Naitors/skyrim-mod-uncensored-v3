"""The kitchen: a great hearth with a hood, a bread oven, a long table to work at, a dresser full of bone-coloured plates, a stone sink, a pantry and a nook
with two beds. Old, smoked and mended: warm where somebody works or sleeps, dark between and above, and here and there something nobody can quite account for. Most of
it is made for one of the four stages, k: 0 in ruins, 1 swept, 2 and 3 as it ought to be. Same conventions as castle_props.py: the front faces +y, what stands against a wall has its back at y=0, what hangs from above has z=0 at the top. Everything lies on the large sheet (sheets.py), so that the
whole room melts into one piece."""
import math
import numpy as np
from shapely.geometry import Polygon
import meshlib as M, castle_props as CP
from meshlib import Mesh, rotx, roty, rotz
from props import prop, R as REG
from house_props import rng, cloth, I3, heightfield, ring
from castle_props import box, beam, cut, peg, boss, chain, green, leaf, leaves, drift_, icicles_, candle_
from room_props import curtain, valance
from wonders import bx, hit, cell, card
from place_props import lift
import nif

_B = set(REG); TAU = 2 * math.pi; UP = np.array([[-1., 0, 0], [0, 0, 1], [0, 1, 0]])  # what lies flat, stood up against a wall
WHITE, BLUE = 'bone', 'plaster_r1'  # glaze gone the colour of bone, and midnight blue
AGE = {'copper': .85, 'lime': .82, 'parch': .85, 'honey': .8, 'leaf': .9, 'fleece': .85, 'linen': .85, 'steel': .85, 'pine': .8, 'birch': .8, 'ember': .8, 'wax': .9, 'fgold': .85, 'wicker': .85}
def aged(z0=0., tol=0., least=.42, top=160.):
    """Nothing in here is new: every piece a little darker than the next, and darker the nearer it is to the vault, where the smoke goes. z0: how high the thing's own
    foot is. tol: how far off round it may be, for what stands where nobody puts his nose."""
    def d(f):
        def g(m, *a):
            t = Mesh(); was = M.TOL; M.TOL = max(was, tol); f(t, *a); M.TOL = was; m.col += t.col; r = rng(len(t.parts) * 7 + 1)
            for k, L in t.parts.items():
                for P, N, U, C in L: q = 1. if k in M.EFFECT else (1 - (1 - least) * np.clip((P[..., 2] + z0 - top) / 200, 0, 1) ** .8) * r.uniform(.84, 1.04) * AGE.get(k, 1.); m.parts.setdefault(k, []).append((P, N, U, C * q))
        g.__name__, g.__doc__ = f.__name__, f.__doc__; return g
    return d
def worn(m, mat, by=1.9): P, N, U, C = m.parts[mat][-1]; m.parts[mat][-1] = P, N, U, C * by  # where hands or a cloth have kept it bright
def hand(m, mat, c, s=1., turn=0., R=None):
    "The print of a small hand. It lies flat; R stands it up."
    R = rotz(turn) if R is None else R @ rotz(turn); T = []; e = lambda x, y, a, b, w: [np.array([x + (math.cos(q) * a * math.cos(w) - math.sin(q) * b * math.sin(w)), y + (math.cos(q) * a * math.sin(w) + math.sin(q) * b * math.cos(w)), 0.]) for q in np.arange(7) * TAU / 7]
    for x, y, a, b, w in ((0, 0, 2.6, 2.3, 0), (-2.1, 4.6, .55, 1.9, .12), (-.7, 5.3, .58, 2.2, .04), (.8, 5.1, .58, 2.1, -.06), (2.1, 4.1, .5, 1.7, -.2), (3.3, .9, .6, 1.8, -.95)): q = e(x, y, a, b, w); T += [[q[0], q[i], q[i + 1]] for i in range(1, 6)]
    m.tris(mat, np.array(T) * s @ R.T + np.array(c, float))


# ---------------------------------------------------------------- small things
def surf(m, mat, G):
    "A grid of points [rows][round], closed round and smooth."
    G = np.array(G, float); a, n = G.shape[:2]; du = np.roll(G, -1, 1) - np.roll(G, 1, 1); dv = np.gradient(G, axis=0); N = np.cross(du, dv); l = np.linalg.norm(N, axis=2, keepdims=True); c = G.reshape(-1, 3).mean(0); N = np.where(l > 1e-6, N / np.maximum(l, 1e-6), (G - c) / np.maximum(np.linalg.norm(G - c, axis=2, keepdims=True), 1e-6)); T, W = [], []
    for i in range(a - 1):
        for j in range(n):
            q = [(i, j), (i, (j + 1) % n), (i + 1, (j + 1) % n), (i + 1, j)]
            for o in ((0, 1, 2), (0, 2, 3)):
                P = [G[q[k]] for k in o]
                if np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) > 1e-5: T.append(P); W.append([N[q[k]] for k in o])
    m.tris(mat, np.array(T), np.array(W))
def blob(m, mat, c, a, b, h, n=9, k=5, turn=0., R=None, flat=.35):
    "Something soft and round, a by b across and h high from where it lies."
    R = rotz(turn) if R is None else R; G = []
    for t in np.linspace(-math.pi / 2, math.pi / 2, k): z = max(math.sin(t), -flat); G.append([np.array([math.cos(t) * math.cos(u) * a / 2, math.cos(t) * math.sin(u) * b / 2, (z + flat) / (1 + flat) * h]) for u in np.arange(n) * TAU / n])
    surf(m, mat, (np.array(G) @ R.T) + np.array(c, float))
def loaf(m, c, l=15., w=8.5, h=6.5, turn=0., crust='pine', cuts=3):
    blob(m, crust, c, l, w, h, 9, 5, turn); R = rotz(turn)
    for i in range(cuts): x = (i - (cuts - 1) / 2) * l * .24; m.tris('birch', [np.array(p) @ R.T + c for p in ((x - 1.4, -w * .27, h * .93), (x + 1.7, w * .1, h * 1.01), (x + .5, w * .27, h * .93), (x - 1.4, -w * .27, h * .93), (x + .2, -w * .3, h * .92), (x + 1.7, w * .1, h * 1.01))][::1])
def crock(m, c, r=6., h=12., lid=True, n=10, mat=WHITE, band=BLUE, handles=False):
    "Glazed earthenware, white with blue bands."
    m.lathe(mat, [(r * .74, 0), (r * .98, h * .22), (r, h * .55), (r * .82, h * .86), (r * .9, h), *([(r * .74, h), (.01, h * .8)] if not lid else [(.01, h)])], n, c=c, caps=False); m.lathe(band, [(r * .995, h * .36), (r * 1.025, h * .38), (r * 1.03, h * .5), (r * 1.005, h * .52)], n, c=c, caps=False)
    if lid: m.lathe(mat, [(r * .94, h), (r * .8, h + r * .22), (r * .2, h + r * .4), (.01, h + r * .4)], n, c=c, caps=False); m.lathe(band, [(r * .1, h + r * .36), (r * .2, h + r * .6), (.01, h + r * .72)], 6, c=c, caps=False)
    if handles: [m.tube(mat, [np.array(c) + (s * r * .95, 0, h * .74), np.array(c) + (s * r * 1.35, 0, h * .7), np.array(c) + (s * r * .98, 0, h * .46)], .7, 5) for s in (-1, 1)]
def jug(m, c, r=4.6, h=12., turn=0., mat=WHITE, band=BLUE):
    c = np.array(c, float); m.lathe(mat, [(r * .7, 0), (r, h * .25), (r * .96, h * .5), (r * .56, h * .78), (r * .68, h), (r * .5, h), (.01, h * .84)], 11, c=c, caps=False); m.lathe(band, [(r * 1.005, h * .3), (r * 1.03, h * .33), (r * 1.02, h * .44), (r * .985, h * .47)], 11, c=c, caps=False)
    R = rotz(turn); m.tube(mat, [np.array(p) @ R.T + c for p in ((r * .6, 0, h * .9), (r * 1.35, 0, h * .84), (r * 1.4, 0, h * .55), (r * .95, 0, h * .36))], .6, 5); blob(m, mat, np.array((-r * .72, 0, h * .9)) @ R.T + c, 2.6, 2., 1.8, 6, 3, turn)
def bowl(m, c, r=7., h=5.5, mat=WHITE, inside=None, band=BLUE, fill=.7, n=13):
    m.lathe(mat, [(r * .5, 0), (r * .52, .6), (r * .86, h * .55), (r, h), (r * .93, h), (r * .7, h * .4), (.01, h * .22)], n, c=c, caps=False)
    if band: m.lathe(band, [(r * .93, h * .74), (r * 1.0, h * .93)], n, c=np.array(c, float) + (0, 0, .12), caps=False)
    if inside: m.lathe(inside, [(r * (.5 + .45 * fill), h * fill), (r * .3, h * fill + .5), (.01, h * fill + .7)], n, c=c, caps=False)
def cup_(m, c, r=3.2, h=6.5): m.lathe(WHITE, [(r * .8, 0), (r, 1), (r * 1.04, h), (r * .88, h), (.01, h * .7)], 9, c=c, caps=False); m.lathe(BLUE, [(r * 1.03, h * .5), (r * 1.06, h * .72)], 9, c=c, caps=False)
def plate(m, c, r=8.5, lean=78., kind=0, mat=WHITE, turn=0., n=11):
    "A plate on its edge, leaning back; lean 0 lies flat. c: the middle of its foot."
    R = rotz(turn) @ rotx(-lean) if lean else rotz(turn); c = np.array(c, float) + (R @ np.array([0, 0, 0.])) + (np.array([0, 0, r]) if lean else 0); a, b = (mat, BLUE) if kind != 2 else (BLUE, mat)
    m.lathe(a, [(r * .55, .2), (r * .66, .5), (r * .98, 1.5), (r, 1.9)], n, c=c, R=R, caps=False); lean or m.lathe(a, [(r, 0), (r * .5, -.8), (.01, -.8)][::-1], 8, c=c, R=R, caps=False); m.lathe(b if kind else a, [(r * .56, .2), (.01, .26)], n, c=c, R=R, caps=False); m.lathe(b, [(r * .97, 1.7), (r * 1.01, 2.), (r * .9, 1.35)][::1], n, c=c, R=R, caps=False)
    if kind == 1: [m.lathe(a, [(r * .13, .3), (.01, .7)], 6, c=c + R @ np.array([math.cos(q) * r * .3, math.sin(q) * r * .3, 0]), R=R, caps=False) for q in np.arange(5) * TAU / 5]
def pan(m, c, r=9., mat='copper', deep=4., turn=0., l=None, hook=True, inside=None, n=12):
    "A pan hanging by its handle's end from c, its open side to the front."
    was = M.TOL; M.TOL = min(was, .3)
    l = l or r * 1.5; c = np.array(c, float); R = roty(turn); P = c + R @ np.array([0, 0, -l - r]) ; Q = R @ rotx(-90)
    m.lathe(mat, [(.01, 0), (r * .86, 0), (r, deep)], n, c=P, R=Q, caps=False); m.lathe(mat, [(r, deep), (r * 1.02, deep + .5), (r * .94, deep)], n, c=P, R=Q, caps=False); worn(m, mat); m.lathe(inside or mat, [(r * .94, deep), (r * .82, .7), (.01, .6)], n, c=P, R=Q, caps=False)
    m.tube('iron', [c + R @ np.array([0, deep * .6, -.6]), c + R @ np.array([0, deep * .5, -l * .5]), P + R @ np.array([0, deep * .8, r * .96])], [1.0, .75, 1.1], 5)
    M.TOL = was
    if hook: m.tube('iron', [c + (0, -2.4, 1.6), c + (0, 1, .4), c + (0, 3.4, .6), c + (0, 3.8, 2.4)], .5, 4)
def pot(m, c, r=9., h=10., mat='copper', lid=True, turn=0., n=13, arm=True):
    "A pot standing, with a long handle, or with two small ones."
    c = np.array(c, float); m.lathe(mat, [(r * .9, 0), (r, .8), (r, h)], n, c=c, caps=False); m.lathe(mat, [(r, h - .3), (r * 1.06, h + .4), (r * 1.02, h + .5)], n, c=c, caps=False); worn(m, mat); m.lathe(mat, [(r * 1.03, h + .4), (r * .9, h + 1.2), (r * .16, h + 2.4), (r * .16, h + 3.4), (.01, h + 3.8)] if lid else [(r * 1.03, h + .4), (r * .95, h), (r * .92, h * .6), (.01, h * .6)], n, c=c, caps=False); d = np.array([math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0])
    if not arm: [m.tube('iron', [c + s * d * r + (0, 0, h * .84), c + s * d * (r + 2.6) + (0, 0, h * .94), c + s * d * r + (0, 0, h * .6)], .7, 5) for s in (-1, 1)]
    else: m.tube('iron', [c + d * r * .96 + (0, 0, h * .75), c + d * (r + 7) + (0, 0, h * .95), c + d * (r + 15) + (0, 0, h * 1.02)], [.9, .7, .9], 5)
def ladle(m, c, l=26., mat='copper', turn=0., skim=False):
    "Hanging from c."
    c = np.array(c, float); R = roty(turn); m.tube('iron' if mat == 'copper' else mat, [c + R @ np.array(p) for p in ((0, -1.6, .4), (0, 0, 1), (0, .6, -1.6), (0, .6, -l))], [.4, .4, .5, .6], 4)
    if skim: m.lathe(mat, [(.01, 0), (3.4, .2), (4., 1.)], 10, c=c + R @ np.array([0, .4, -l - 3.4]), R=R @ rotx(-90), caps=False); m.lathe(mat, [(4., 1.), (.01, .3)], 10, c=c + R @ np.array([0, .4, -l - 3.4]), R=R @ rotx(-90), caps=False)
    else: m.lathe(mat, [(.01, -3), (2.4, -2.2), (3.6, .4), (3.2, .4), (.01, -2.2)], 10, c=c + R @ np.array([0, 3.2, -l]), R=R, caps=False)
def bunch(m, c, l, k, seed, n=16, bloom=None):
    "Herbs tied up to dry, upside down."
    g = rng(seed); c = np.array(c, float); m.lathe('hide', [(1.1, -4), (1.4, -2), (1., 0)], 5, c=c, caps=False)
    for i in range(n): a = g.uniform(0, TAU); e = g.uniform(.1, .42); d = np.array([math.cos(a) * e, math.sin(a) * e, -1.]); q = l * g.uniform(.55, 1); leaf(m, k if i % 4 else 'green', c + d * q * .28 + (0, 0, -2), d, np.array([-math.sin(a), math.cos(a), .2]), q * .72, l * .15)
    leaves(m); [m.tube('green', [c + (0, 0, -2), c + np.array([math.cos(a) * l * .14, math.sin(a) * l * .14, -l * .5])], .3, 3) for a in g.uniform(0, TAU, 3)]
    if bloom: [m.lathe(bloom, [(.01, -1.2), (1.5, .2), (.01, 1.2)], 5, c=c + np.array([math.cos(a) * l * e, math.sin(a) * l * e, -l * q]), caps=False) for a, e, q in zip(g.uniform(0, TAU, 11), g.uniform(.08, .26, 11), g.uniform(.55, 1.02, 11))]
def braid(m, c, l, what='garlic', seed=1):
    "Garlic or onions on a braid of straw."
    g = rng(seed); c = np.array(c, float); m.tube('wicker', [c, c + (0, .4, -l * .5), c + (0, 0, -l)], [1., 1.3, .7], 5); mat, r = ('fleece', 2.7) if what == 'garlic' else ('honey', 3.3)
    for i in range(int(l / 3.1)): a = i * 2.2; z = -3 - i * 2.9; p = c + np.array([math.cos(a) * 2.6, 1.6 + abs(math.sin(a)) * 1.9, z]); m.lathe(mat if (i + seed) % 5 else 'red' if what != 'garlic' else mat, [(.01, -r), (r, -r * .1), (r * .16, r * 1.3)] if M.TOL > .3 else [(.01, -r), (r * .8, -r * .6), (r, 0), (r * .6, r * .7), (r * .16, r * 1.3)], 5 if M.TOL > .3 else 7, c=p, R=roty(g.uniform(-30, 30)), caps=False)
def ham(m, c, l=30., seed=1, mat='hide'):
    "Hanging from its bone."
    c = np.array(c, float); m.tube('wicker', [c + (0, 0, 7), c], .4, 3); m.lathe('bone', [(1.6, -6), (1.1, -1), (1.9, .6), (.01, 1.6)], 7, c=c, caps=False); w = l * .27; m.lathe(mat, [(.01, -l), (w * .62, -l * .97), (w * .96, -l * .8), (w, -l * .62), (w * .66, -l * .36), (w * .3, -l * .16), (1.4, -4)], 11, c=c, caps=False); m.lathe('fleece', [(w * .5, -l * .985), (w * .3, -l * 1.0), (.01, -l * 1.0)][::-1], 9, c=c, caps=False)
    [m.tube('parch', [c + np.array([math.cos(a) * w * q, math.sin(a) * w * q, -l * z]) for a in np.linspace(0, TAU, 9)], .35, 3) for q, z in ((.72, .38), (1.02, .66))]
def carrot(m, c, turn, l=11.):
    c = np.array(c, float); R = rotz(turn) @ roty(90); m.lathe('ember', [(.01, -l * .62), (.7, -l * .4), (1.5, l * .24), (1.2, l * .32), (.01, l * .34)], 7, c=c + (0, 0, 1.4), R=R, caps=False); d = np.array([math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0])
    for i in range(5): leaf(m, 'leaf', c + d * l * .33 + (0, 0, 1.4), d + np.array([(i - 2) * .16 * -d[1], (i - 2) * .16 * d[0], .12 * (i % 3)]), np.array([0, 0, 1.]), l * .62, 2.)
    leaves(m)
def leek(m, c, turn, l=20.):
    c = np.array(c, float); d = np.array([math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0]); m.tube('starch', [c + (0, 0, 1.4), c + d * l * .5 + (0, 0, 1.4)], [1.7, 1.4], 7); m.tube('leaf', [c + d * l * .48 + (0, 0, 1.4), c + d * l * .7 + (0, 0, 1.5)], [1.42, 1.7], 6)
    for i in range(3): leaf(m, 'leaf', c + d * l * .66 + (0, 0, 1.5), d + np.array([(i - 1) * .3 * -d[1], (i - 1) * .3 * d[0], .05]), np.array([0, 0, 1.]), l * .5, 3.4)
    leaves(m)
def cabbage(m, c, r=6., seed=1):
    c = np.array(c, float); g = rng(seed); blob(m, 'leaf', c, r * 1.7, r * 1.7, r * 1.55, 9, 5)
    for i in range(6): a = i * TAU / 6 + g.uniform(-.2, .2); d = np.array([math.cos(a) * .5, math.sin(a) * .5, .9]); leaf(m, 'moss' if i % 2 else 'leaf', c + np.array([math.cos(a) * r * .55, math.sin(a) * r * .55, .8]), d, np.array([math.cos(a), math.sin(a), 0]), r * 1.6, r * 1.3)
    leaves(m)
def apple(m, c, r=2.5, mat='red'):
    m.lathe(mat, [(.01, 0), (r, r * .8), (r * .5, r * 1.6), (.01, r * 1.4)] if M.TOL > .3 else [(.01, .2), (r * .7, 0), (r, r * .8), (r * .86, r * 1.4), (r * .3, r * 1.62), (.01, r * 1.36)], 6 if M.TOL > .3 else 8, c=c, caps=False); M.TOL > .3 or m.tube('oakdark', [np.array(c, float) + (0, 0, r * 1.3), np.array(c, float) + (.4, 0, r * 2.1)], .22, 3)
def egg(m, c, turn=0., mat='bone'): t = Mesh(); t.lathe(mat, [(.01, -2.3), (1.4, -1.5), (1.75, -.2), (1.2, 1.5), (.01, 2.5)], 7, caps=False); m.add(t, np.array(c, float) + (0, 0, 1.6), R=rotz(turn) @ rotx(82), collide=False)
def cheese(m, c, r=11., h=6., gone=0., rind='honey', turn=0.):
    "A wheel of it, gone: the slice that is no longer there, in degrees."
    c = np.array(c, float); a = np.radians(np.linspace(gone, 360, 15) + turn); T = lambda z, q: [np.array([math.cos(b) * r * q, math.sin(b) * r * q, z]) + c for b in a]; lo, mi, hi, top = T(0, .96), T(h * .5, 1.02), T(h * .94, .97), T(h, .9); o = c + (0, 0, h)
    for A, B in ((lo, mi), (mi, hi), (hi, top)): [m.quad(rind, [A[i], A[i + 1], B[i + 1], B[i]], uv=None) for i in range(len(a) - 1)]
    m.tris(rind, [[o, top[i], top[i + 1]] for i in range(len(a) - 1)])
    if gone: [m.quad('wax', q if s > 0 else q[::-1], uv=None) for s, q in ((1, [c, lo[0], top[0], o]), (-1, [c, lo[-1], top[-1], o]))]
def tubby(m, c, r, h, mat='oakv', hoop='iron', lid=None, n=14, staves=True):
    "A barrel."
    m.lathe(mat, [(r * .82, 0), (r * .95, h * .2), (r, h * .5), (r * .95, h * .8), (r * .82, h), (r * .74, h), (r * .74, h - 2.4), (.01, h - 2.4)], n, c=c, caps=False); [m.lathe(hoop, [(r * q + .1, h * z - 1.3), (r * q + .8, h * z - 1.1), (r * q + .8, h * z + 1.1), (r * q + .1, h * z + 1.3)], n, c=c, caps=False) for q, z in ((.86, .07), (.955, .24), (.955, .76), (.86, .93))]
    if lid: m.lathe(lid, [(r * .8, h - .6), (r * .8, h + 1.2), (.01, h + 1.4)], n, c=c, caps=False); box(m, 'oakdark', np.array(c, float) + (0, 0, h + 2.4), (r * 1.1, 3.4, 2.2), .5)
def sack(m, c, r=11., h=26., seed=1, mat='linen', open_=None):
    "A sack that has settled where it was put. open_: what one sees in it."
    g = rng(seed); q = g.uniform(0, 6, 4); G = []; n = 9 if M.TOL > .5 else 13
    P = [(.70, 0), (.96, .06), (1.04, .25), (1.0, .5), (.86, .74), (.56, .88)] + ([(.34, .93), (.5, 1.03), (.1, 1.)] if not open_ else [(.72, .92), (.8, .98), (.7, 1.), (.62, .9)])
    for a, z in P: G.append([(a * r * (1 + .10 * math.sin(3 * u + q[0] + z) + .05 * math.sin(5 * u + q[1])) * math.cos(u), a * r * .86 * (1 + .09 * math.sin(2 * u + q[2])) * math.sin(u), z * h * (1 + (.03 * math.sin(2 * u + q[3]) if z > .5 else 0))) for u in np.arange(n) * TAU / n])
    surf(m, mat, np.array(G) + np.array(c, float))
    if open_: m.lathe(open_, [(r * .7, h * .9), (r * .3, h * .95), (.01, h * .98)], 10, c=c, caps=False)
    else: m.lathe('hide', [(r * .36, h * .9), (r * .4, h * .93), (r * .36, h * .96)], 8, c=c, caps=False)
def crate(m, c, w=30., d=22., h=16., what=None, seed=1, mat='pine', turn=0.):
    t = Mesh(); [box(t, mat, (0, s * (d / 2 - .6), 3.4 + i * (h - 3) / 2), (w, 1.2, (h - 3) / 2 - .8), .3) for s in (-1, 1) for i in range(2)]; [box(t, mat, (s * (w / 2 - .6), 0, 3.4 + i * (h - 3) / 2), (1.2, d - 2.4, (h - 3) / 2 - .8), .3) for s in (-1, 1) for i in range(2)]; [box(t, 'oakdark', (s * (w / 2 - 2.2), r * (d / 2 - 2.2), h / 2), (2.2, 2.2, h), .3) for s in (-1, 1) for r in (-1, 1)]; box(t, mat, (0, 0, .8), (w - 2, d - 2, 1.2), 0); g = rng(seed)
    if what: box(t, 'char', (0, 0, h * .55), (w - 3, d - 3, .4), 0)
    n = {'apples': 11, 'roots': 7, 'cabbages': 4, 'onions': 11, 'eggs': 10}.get(what, 0)
    for i in range(n):
        p = (g.uniform(-w / 2 + 4, w / 2 - 4), g.uniform(-d / 2 + 4, d / 2 - 4), h * .56 + g.uniform(0, 2.4))
        if what == 'apples': apple(t, p, 2.6, ('red', 'red', 'moss')[i % 3])
        elif what == 'roots': carrot(t, (p[0] * .5, p[1], p[2]), g.uniform(-20, 20) + 180 * (i % 2), 12)
        elif what == 'onions': t.lathe('honey', [(.01, 0), (2.8, 1.8), (.01, 5.4)], 6, c=p, caps=False)
        elif what == 'eggs': egg(t, p, g.uniform(0, 360), ('bone', 'fleece')[i % 2])
        else: cabbage(t, ((i % 2 - .5) * w * .42, (i // 2 - .5) * d * .4, h * .5), 5.4, i)
    m.add(t, c, turn, collide=False)
def basketful(m, c, r=9., h=8., what='eggs', seed=2):
    c = np.array(c, float); g = rng(seed); m.lathe('wicker', [(r * .78, 0), (r * .98, h * .6), (r, h), (r * 1.08, h + .8), (r * .9, h + .3), (r * .8, h * .5), (.01, h * .45)], 14, c=c, caps=False)
    for i in range(9 if what == 'eggs' else 7):
        a, e = i * 2.4, r * .62 * math.sqrt((i + .3) / 9); p = c + np.array([math.cos(a) * e, math.sin(a) * e, h * .55 + (1.4 if i < 3 else 0)]); egg(m, p, g.uniform(0, 360), ('bone', 'fleece')[i % 2]) if what == 'eggs' else apple(m, p, 2.7, ('red', 'red', 'moss')[i % 3]) if what == 'apples' else loaf(m, p + (0, 0, i % 2), r * .9, r * .5, 4.4, i * 50, cuts=2)
def knife(m, c, turn=0., l=17.): t = Mesh(); cut(t, 'steel', [(0, -1.3), (l * .56, -1.3), (l * .64, .2), (l * .52, .9), (0, .9)], .3); box(t, 'oakdark', (-l * .19, 0, -.1), (l * .38, 1.3, 1.7), .3); m.add(t, np.array(c, float) + (0, 0, .3), R=rotz(turn) @ rotx(90), collide=False)
def pie(m, c, r=9., mat='steel', filling='red', gone=False):
    m.lathe(mat, [(r * .8, 0), (r, 3.), (r * 1.06, 3.2)], 15, c=c, caps=False); m.lathe('pine', [(r * 1.05, 3.1), (r * 1.02, 4.4), (r * .86, 4.3), (r * .8, 3.6)], 15, c=c, caps=False); m.lathe(filling, [(r * .85, 3.7), (.01, 4.2)], 15, c=c, caps=False); c = np.array(c, float)
    for i in range(-2, 3): y = i * r * .34; w = math.sqrt(max(0, .74 * r * r - y * y)); [beam(m, 'pine', c + np.array(p) + (0, 0, 4.5 + .35 * j), c + np.array(q) + (0, 0, 4.5 + .35 * j), 1.7, .7, .2) for j, (p, q) in enumerate((((-w, y, 0), (w, y, 0)), ((y, -w, 0), (y, w, 0))))]
def frost(m, x0, x1, y, z, seed=1, l=15): icicles_(m, x1 - x0, l, max(3, int((x1 - x0) / 11)), ((x0 + x1) / 2, y, z), seed)
def snowcap(m, x0, x1, y0, y1, z, h=5., seed=1):
    "Snow lying on top of something."
    g = rng(seed); a, b = g.uniform(0, 6, 2); X, Y = (x0 + x1) / 2, (y0 + y1) / 2; f = lambda x, y: h * max(0., 1 - (abs(x - X) / (x1 - x0) * 2) ** 4 - (abs(y - Y) / (y1 - y0) * 2) ** 4) ** .5 * (.8 + .3 * math.sin(x * .13 + a) * math.cos(y * .17 + b)) - .2; t = Mesh(); heightfield(t, 'snowbank', np.linspace(x0, x1, max(4, int((x1 - x0) / 9))), np.linspace(y0, y1, max(4, int((y1 - y0) / 9))), f); m.add(t, collide=False)


# ---------------------------------------------------------------- the walls
@aged(34., 0.45)
def ktiles_(m, w=200., h=84., seed=1):
    "Old tiles, bone and midnight blue by turns, cracked, mended, some of them gone, under a rail of black oak."
    n, r = max(1, round(w / 15.4)), max(1, round((h - 5) / 15.4)); a, b = w / n, (h - 5) / r; g = rng(int(w * 7) + seed); m.quad('char', [(w / 2, .9, 0), (-w / 2, .9, 0), (-w / 2, .9, h - 2), (w / 2, .9, h - 2)], uv=None)
    for i in range(n):
        for j in range(r):
            q = g.random()
            if q < .07 + .05 * (j == 0): continue
            x, z = -w / 2 + (i + .5) * a, b * (j + .5); p, t = a / 2 - .35, b / 2 - .35; y = 1.5 + g.uniform(0, .5); e = g.uniform(-.5, .5) * (q > .8); k = BLUE if (i + j) % 2 else WHITE; s = [(x + p, y, z - t + e), (x - p, y, z - t - e), (x - p, y, z + t - e), (x + p, y, z + t + e)]
            m.quad(k, s[:3] + [s[2]] if .07 < q < .1 else s, uv=None); P, N, U, C = m.parts[k][-1]; m.parts[k][-1] = P, N, U, C * g.uniform(.55, 1.) * (.72 + .28 * min(1, j / 2 + .2))
    beam(m, 'oakdark', (-w / 2, 1.8, h - 1.4), (w / 2, 1.8, h - 1.4), 3.6, 3.2, .5)
@aged(34., 0.6)
def kboards_(m, w=200., h=70., seed=1):
    "Plain boards along the foot of a wall."
    n = max(1, round(w / 15)); g = rng(seed); [beam(m, 'timber', (-w / 2 + (i + .5) * w / n, 1., 0), (-w / 2 + (i + .5) * w / n, 1., h - g.uniform(0, 2)), w / n - .7, 2, .3, up=(0, 1, 0)) for i in range(n)]; [beam(m, 'oakdark', (-w / 2, 2.4, z), (w / 2, 2.4, z), 2, 4.4, .4) for z in (7, h - 7)]


def soot(P):
    "How much light a place on the walls or the vault still gives back. In the middle of the room's own numbers: black over the hearth and the oven, black toward the top, and in streaks."
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; f = np.exp(-(((x - 280) / 210) ** 2 + ((y - 175) / 170) ** 2)) + .7 * np.exp(-(((x - 280) / 130) ** 2 + ((y + 62) / 90) ** 2)); s = .5 + .28 * np.sin(x * .031 + y * .043 + 1.3) * np.sin(x * .017 - y * .029 + z * .011) + .22 * np.sin((x + y) * .13 + 2 * np.sin(z * .02))
    return np.clip(1.06 - .38 * np.clip((z - 150) / 210, 0, 1) - .45 * f * np.clip((z - 90) / 110, 0, 1) - .18 * s, .42, 1)
def kskin_(m, side, mat='lime', z0=118., tile=300.):
    "Plaster over a wall, from z0 up to the vault, round its doors, stained by two hundred years of smoke. In the castle's own numbers, from the middle of the room."
    import shell as Sh, layout as L
    from shapely.geometry import box as flat
    ax, i, sg = Sh.SIDES[side]; r = L.REGIONS['KI']; cx, cy = (r[0] + r[1]) / 2, (r[2] + r[3]) / 2; at = r[i] + sg * 1.2; w = Sh.wall('KI', side); u0, _, u1, z1 = w.bounds; f = np.array([sg, 0, 0.] if ax == 'x' else [0, sg, 0.])
    for a in np.linspace(u0, u1, round((u1 - u0) / 80) + 1)[:-1]:
        for z in np.arange(z0, z1, 52):
            for g in Sh.polys(w.intersection(flat(a, z, a + (u1 - u0) / round((u1 - u0) / 80), z + 52))):
                T = Sh.triangles(g, 1e5, False); P = np.stack([np.full(T.shape[:2], at - cx), T[..., 0] - cy, T[..., 1]], -1) if ax == 'x' else np.stack([T[..., 0] - cx, np.full(T.shape[:2], at - cy), T[..., 1]], -1)
                q = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) @ f; P[q < 0] = P[q < 0][:, ::-1]; u = (P[..., 1] if ax == 'x' else -P[..., 0]) * sg; m.tris(mat, P, np.broadcast_to(f, P.shape), np.stack([u / tile, -P[..., 2] / tile], -1)); P_, N, U, C = m.parts[mat][-1]; m.parts[mat][-1] = P_, N, U, C * soot(P_)
def kceil_(m, off=1.4):
    "The underside of the vault, just below the stone, as black as the smoke has left it."
    import shell as Sh, castle as C
    got = []
    class Catch(Sh.Shell):
        def tri(s, n, mat, P, N=None, UV=None): got.append((P, N, UV, mat))
        def rib(s, *a): pass
        def shaft(s, *a, **k): pass
        def chunk(s, *a): return Mesh()
    Catch().vault('KI', 'lime'); r = C.HOUSE['KI']; cx, cy = (r[0] + r[1]) / 2, (r[2] + r[3]) / 2
    for P, N, U, mat in got:
        if N is not None: P, N, U = (np.asarray(q, float) for q in (P, N, U)); P = P + N * off - [cx, cy, 0]; m.tris('lime', P, N, U); Q = m.parts['lime'][-1]; m.parts['lime'][-1] = *Q[:3], Q[3] * soot(P) * .92
@aged(430., 0.6)
def kpatch_(m):
    "The same hole with boards nailed across it."
    g = rng(4); [beam(m, 'pine', (-60 + g.uniform(-6, 6), -48 + i * 16, -2.6 - (i % 2)), (60 + g.uniform(-6, 6), -48 + i * 16, -2.6 - (i % 2)), 14.6, 2, .4) for i in range(7)]; [beam(m, 'timber', (x, -58, -5.6), (x, 58, -5.6), 8, 3.4, .6) for x in (-34, 34)]


# ---------------------------------------------------------------- the hearth
@aged(0., 0.35)
def khearth_(m, k=2):
    """The great hearth: a mouth 190 wide and 128 high under a beam of blackened oak, a plastered hood that narrows up to the vault, two cranes, a spit. 270 wide,
    84 deep with its slab. What burns is in kfire_. The game's own pot stands at (58, 40)."""
    g = rng(3); bx(m, 'slab', -135, 135, 0, 84, 0, 5, 1.2); bx(m, 'brick', -96, 96, 0, 58, 4, 7, .5); m.box('brick', (0, 2, 70), (200, 4, 140), 0); [m.box('brick', (s * 98, 28, 70), (6, 56, 140), 0) for s in (-1, 1)]
    m.quad('char', [(80, 4.3, 7), (-84, 4.3, 7), (-60, 4.3, 128), (66, 4.3, 128)], uv=None); st = 'ashlar' if k == 0 else 'dressed'
    for s in (-1, 1):
        box(m, st, (s * 114, 31, 11), (38, 64, 22), 2); box(m, st, (s * 114, 29, 72), (31, 58, 102), 1.8); box(m, st, (s * 114, 31, 126), (37, 64, 8), 1.6); cut(m, st, [(0, 0), (22, 0), (20, -8), (12, -12), (5, -20), (0, -24)], 26, (s * 114, 58, 122), rotz(90))
    beam(m, 'scorch' if k < 2 else 'oakdark', (-138, 57, 140), (138, 57, 140), 34, 21, 2.2); [boss(m, 'iron', (s * 114, 74, 140), 4.4) for s in (-1, 1)]; bx(m, 'oakdark', -142, 142, 34, 82, 150.5, 154.5, .8)
    # the hood: it leaves the wall wide enough to lean on and is a hand's breadth across where it meets the vault
    P = lambda z: (118 - (z - 152) * .315, 62 - (z - 152) * .15); zs = (152, 212, 272, 332, 400); face = 'lime' if k < 2 else 'parch'; n0 = len(m.parts.get(face, []))
    for a, b in zip(zs[:-1], zs[1:]): (x, y), (u, v) = P(a), P(b); m.quad(face, [(x, y, a), (-x, y, a), (-u, v, b), (u, v, b)], uv=[(q / 170, -z / 170) for q, z in ((x, a), (-x, a), (-u, b), (u, b))]); [m.quad(face, [(s * x, 0, a), (s * x, y, a), (s * u, v, b), (s * u, 0, b)][::s], uv=[(q / 300, -z / 300) for q, z in ((0, a), (y, a), (v, b), (0, b))][::s]) for s in (-1, 1)]
    for i in range(n0, len(m.parts[face])): Q = m.parts[face][i]; z = Q[0][..., 2]; m.parts[face][i] = *Q[:3], Q[3] * (.55 + .45 * np.clip(1 - np.abs(z - 215) / 75, 0, 1)) * (.9 + .1 * np.sin(Q[0][..., 0] * .09))
    if k == 0: [hand(m, 'ice', (x, 62.6 - (z - 152) * .15, z), 1.7, t, rotx(8.5) @ UP) for x, z, t in ((52, 186, 6), (30, 190, -9), (-64, 182, 14))]  # somebody has been warming his hands
    x, y = P(156); bx(m, 'dressed', -x - 3, x + 3, 0, y + 3, 152, 160, 1.2); x, y = P(262); bx(m, 'oakdark', -x - 2.4, x + 2.4, 0, y + 2.4, 259, 266, .8)
    # iron: two cranes that swing out from the jambs, dogs and a spit with a wheel to turn it by
    for s, a, z in ((-1, 34, 108), (1, -12, 112)): e = np.array([s * 92 - s * math.cos(math.radians(a)) * 52, 20 + math.sin(math.radians(a)) * 52, z]); o = np.array([s * 92, 20, z]); m.tube('iron', [(s * 92, 20, 8), (s * 92, 20, z + 8)], 1.7, 6); m.tube('iron', [o, e, e + (0, 0, 3)], 1.4, 6); m.tube('iron', [(s * 92, 20, z - 34), o + (e - o) * .6], 1.1, 5); chain(m, e, e - (0, 0, 22), .8, 4)
    for x in (-86, 6): m.tube('iron', [(x, 54, 7), (x, 54, 13), (x, 50, 48)], 1.6, 6); m.tube('iron', [(x, 52, 11), (x, 12, 11)], 1.5, 5); m.tube('iron', [(x, 50, 48), (x, 54, 52), (x, 53, 56)], 1.1, 5)
    m.tube('iron', [(-104, 52, 50), (16, 52, 50)], 1.05, 6); m.tube('iron', [(17, 52, 50), (17, 52, 58), (23, 52, 58)], .9, 5)
    # the bed of the fire, and wood
    heightfield(m, 'char' if k == 0 else 'coal', np.linspace(-80, 4, 9), np.linspace(12, 50, 5), lambda x, y: 7 + 6 * max(0, 1 - ((x + 38) / 44) ** 2 - ((y - 31) / 21) ** 2) ** .6)
    if k: [m.tube(('scorch', 'timber', 'scorch')[i], [(a, y, z), (b, y + d, z + 1)], [4.2, 3.6], 7) for i, (a, b, y, d, z) in enumerate(((-72, -6, 24, 5, 14), (-66, -12, 38, -4, 15), (-58, -20, 29, 4, 21)))]
    else: [m.tube('scorch', [(-60 + i * 22, 24 + i * 5, 11), (-34 + i * 20, 36 - i * 3, 11)], 3, 6) for i in range(2)]
    if k >= 2:  # a joint on the spit, a kettle over the embers
        blob(m, 'hide', (-36, 52, 43.5), 30, 15, 14, 11, 6); [m.tube('parch', [(-36 + x, 52 + math.cos(a) * 7.4, 50 + math.sin(a) * 7.2) for a in np.linspace(0, TAU, 9)], .4, 3) for x in (-7, 0, 7)]; [leaf(m, 'leaf', np.array([-36 + q, 52., 57.]), np.array([q * .1, .6 - (i % 2) * 1.2, .3]), np.array([0, 0, 1.]), 6, 2.6) for i, q in enumerate((-9, -3, 4, 9))]; leaves(m); e = np.array([-92 + math.cos(math.radians(34)) * 52, 20 + math.sin(math.radians(34)) * 52, 86])
        m.lathe('copper', [(.01, -30), (9, -28), (13, -21), (13, -12), (9, -7), (7, -6), (6, -4.4), (1.4, -3.4), (1.6, -2), (.01, -1)], 16, c=e, caps=False); m.tube('iron', [e + (-12, 0, -10), e + (-8, 0, 0), e + (0, 0, 3), e + (8, 0, 0), e + (12, 0, -10)], .8, 5); m.tube('copper', [e + (0, 11, -20), e + (0, 19, -13), e + (0, 22, -7)], [2.4, 1.6, 1.1], 7)
    if k: m.tube('iron', [(-122, 80, 6), (-117, 63, 96)], .9, 5); m.tube('iron', [(-129, 79, 6), (-124, 63, 92)], .8, 5); box(m, 'iron', (-129, 79, 9), (8, 1.4, 9), .3); ring(m, 'iron', 2.4, .6, 97, (-117, 63), 8, 4)
    # on the shelf, and over it
    if k == 0: snowcap(m, -140, -20, 36, 80, 154.5, 7, 4); frost(m, -132, 60, 80, 151, 5, 26); m.lathe('iron', [(9, 0), (10, 5), (9, 5), (.01, 1)], 12, c=(96, 60, 154.5)); drift_(m, 36, 56, 24, (-141, 6, 0), 12); [ladle(m, (x, 76, 131), 24, 'iron', t) for x, t in ((96, 4),)]
    else:
        L_ = [(-124, 7.6, 1), (-104, 8.6, 0), (96, 8.4, 2), (117, 7.4, 1)] if k > 1 else [(-112, 8, 0), (108, 7.4, 1)]; [plate(m, (x, 66, 155), r, 74, q) for x, r, q in L_]
        crock(m, (-72, 70, 154.5), 6.4, 13); jug(m, (70, 70, 154.5), 5, 13, 60); [candle_(m, (x, 72, 156), 2., 9 + i * 3, i, False) for i, x in enumerate((-50, 50))]; [m.lathe('copper', [(1.2, 0), (5, .4), (5.4, 1.6), (2.4, 1.8), (2.2, 1.6)], 10, c=(x, 72, 154.5), caps=False) for x in (-50, 50)]
        y = 55; R_ = ((-80, 11.5, 0), (-52, 9.5, 0), (-27, 8., 0), (0, 13.5, 0), (28, 8., 0), (52, 9.5, 0), (79, 11.5, 0)); m.tube('iron', [(-94, y + 4, 246), (94, y + 4, 246)], 1.3, 6); [m.tube('iron', [(s * 92, y - 20, 246), (s * 92, y + 4, 246)], 1.2, 5) for s in (-1, 0, 1)]
        for i, (x, r, _) in enumerate(R_):
            if k == 1 and i in (1, 4, 6): continue
            pan(m, (x, y + 4, 245), r, 'copper' if k > 1 or i in (3, 5) else 'iron', 3.6 + (i % 3), 0, r * (1.5 if i != 3 else 1.9))
        for x in (-108, 108): bunch(m, (x, 77, 129), 24, 'leaf' if x < 0 else 'moss', 5) if k > 1 else None
    hit(m, -135, 135, 0, 84, 0, 5); [hit(m, s * 114 - 19, s * 114 + 19, 0, 64, 0, 130) for s in (-1, 1)]; hit(m, -96, 96, 0, 4, 0, 130); hit(m, -142, 142, 0, 82, 128, 156); hit(m, -96, 96, 0, 40, 156, 330); hit(m, -84, 10, 10, 54, 0, 22)
def kfire_(m, k=2):
    "What burns in it: embers, and flames that stand quite still."
    q = (lambda z, a, b: m.quad('emberglow', [(-38 - a, 31 - b, z), (-38 + a, 31 - b, z), (-38 + a, 31 + b, z), (-38 - a, 31 + b, z)], two=False)); q(13.6, 40, 19) if k else None
    for x, y, s in (((58, 34, 7), (49, 38, 5.4), (67, 37, 5.8), (55, 45, 5)) if k else ()):  # under the pot; the great fire is the game's own, see place()
        for a in (10, 100): u, v = math.cos(math.radians(a)) * s * .7, math.sin(math.radians(a)) * s * .7; m.quad('flame', [(x - u, y - v, 9), (x + u, y + v, 9), (x + u, y + v, 10 + s * 2.2), (x - u, y - v, 10 + s * 2.2)], two=True)
    [m.quad('emberglow', [(58 - a, 38 - b, z), (58 + a, 38 - b, z), (58 + a, 38 + b, z), (58 - a, 38 + b, z)]) for a, b, z in ((17, 13, 8.6),)]
    if k: [CP.tongue(m, np.array((x, 72, 156 + 9 + i * 3 + .8)), 3.3) for i, x in enumerate((-50, 50))]


# ---------------------------------------------------------------- the oven
@aged(0., 0.55)
def koven_(m, k=2):
    "The bread oven: a dome on a stone foot with wood kept dry under it, and a sill to put things down on. 152 wide, 133 deep with its sill, whose top is at 64.5."
    st = 'ashlar' if k == 0 else 'dressed'; a = np.linspace(0, math.pi, 11); A = Polygon([(-72, 2), (72, 2), (72, 58), (-72, 58)]).difference(Polygon([(-30, 1), (30, 1), *[(30 * math.cos(t), 24 + 22 * math.sin(t)) for t in a]])); cut(m, st, A, 9, (0, 88, 0)); [bx(m, st, s * 72 - (9 if s > 0 else 0), s * 72 + (9 if s < 0 else 0), 0, 84, 2, 58, .8) for s in (-1, 1)]; bx(m, st, -76, 76, 0, 95, 0, 5, 1.); bx(m, st, -76, 76, 0, 97, 57, 64.5, 1.4); m.box('char', (0, 30, 30), (62, 3, 56), 0); m.box('char', (0, 60, 5.4), (62, 56, .6), 0); [m.box('char', (s * 31, 58, 30), (1, 54, 52), 0) for s in (-1, 1)]
    g = rng(8); [m.lathe('timber', [(.01, 0), (5, 0), (5, 34), (4.4, 34), (.01, 34.2)], 8, c=(-19 + (i % 4) * 12.6 + 6 * (i // 4 % 2), 52, 11 + (i // 4) * 9.4), R=rotx(-90) @ rotz(g.uniform(0, 90)), caps=False) for i in range(11 if k else 3)]; [m.lathe('birch', [(4.2, 34.05), (.01, 34.3)], 8, c=(-19 + (i % 4) * 12.6 + 6 * (i // 4 % 2), 52, 11 + (i // 4) * 9.4), R=rotx(-90), caps=False) for i in range(11 if k else 3)]
    c = (0, 45, 64.5); m.lathe('lime', [(61, 0), (62, 9), (59, 24), (50, 40), (36, 52), (18, 59), (.01, 61)], 24, c=c, caps=False); Q = m.parts['lime'][-1]; m.parts['lime'][-1] = *Q[:3], Q[3] * (.22 + .5 * np.clip(np.linalg.norm(Q[0] - (0, 100, 112), axis=2) / 95, 0, 1) ** 1.6) * (.85 + .15 * np.sin(Q[0][..., 0] * .13 + Q[0][..., 2] * .09)); m.lathe('dressed' if k < 2 else BLUE, [(62.2, 0), (63.6, .4), (63.8, 6), (62.4, 6.6)], 24, c=c, caps=False)
    m.lathe('lime', [(17, 0), (14, 26), (12, 60), (12, 108), (14, 112)], 12, c=(0, 14, 112), caps=False); Q = m.parts['lime'][-1]; m.parts['lime'][-1] = *Q[:3], Q[3] * .5  # the flue
    O = Polygon([(-33, 0), (33, 0), *[(33 * math.cos(t), 26 + 24 * math.sin(t)) for t in a]]); H = Polygon([(-22, -1), (22, -1), *[(22 * math.cos(t), 20 + 17 * math.sin(t)) for t in a]]); cut(m, 'brick', O.difference(H), 26, (0, 95, 64.5)); m.quad('char', [(24, 92, 64.6), (-24, 92, 64.6), (-24, 92, 104), (24, 92, 104)], uv=None)
    bx(m, 'slab' if k == 0 else 'dressed', -48, 53, 96, 133, 58.5, 64.5, 1.4); [cut(m, st, [(0, 0), (30, 0), (27, -7), (14, -12), (6, -22), (0, -26)], 9, (s * 36, 97, 58.5), rotz(90)) for s in (-1, 1)]
    if k == 0: snowcap(m, -58, 10, 16, 74, 112, 12, 7); frost(m, -46, 46, 132, 58.6, 9, 20); m.box('char', (18, 104.2, 103), (.9, .6, 26), 0, R=roty(24)); snowcap(m, -76, -44, 60, 97, 64.5, 6, 3)
    else:
        for x, l, t in ((63, 150, -3), (70, 138, 4))[:1 + (k > 1)]: q = Mesh(); q.tube('birch', [(0, 0, 0), (0, 0, l * .72)], 1.3, 6); cut(q, 'birch', [(-8, 0), (8, 0), (9, 14), (6, 30), (2, 36), (-2, 36), (-6, 30), (-9, 14)], 1., (0, 0, l * .7)); m.add(q, (x + 14, 28 if t < 0 else 20, 0), R=roty(t) @ rotx(9), collide=False)
        for x, r, z in ((-46, 9, 214), (-28, 7, 196), (44, 9, 214), (28, 7, 196)) if k > 1 else ((-44, 8, 206),): q = Mesh(); q.lathe('copper', [(r, 0), (r * .96, 2), (r * .7, 5.4), (r * .3, 7), (.01, 7.2)], 12, caps=False); [q.lathe('copper', [(1.4, 0), (1.2, 1.6), (.01, 2.2)], 5, c=(math.cos(t) * r * .62, math.sin(t) * r * .62, 4.6), caps=False) for t in np.arange(6) * TAU / 6]; m.add(q, (x, .4, z), R=rotx(-90), collide=False)
        crock(m, (-60, 60, 64.5), 5, 11); m.lathe('linen', [(5.6, 0), (6.4, 1.6), (5, 3.4), (.01, 4)], 9, c=(60, 78, 64.5), caps=False)
        if k > 1: basketful(m, (-61, 82, 64.5), 7.4, 6, 'rolls', 4)
    hit(m, -76, 76, 0, 97, 0, 64); hit(m, -50, 50, 0, 100, 64, 112); hit(m, -48, 53, 97, 133, 50, 64)
@aged(64., .3)
def kovendoor_(m):
    "The iron door of the oven, on two hinges, with a ring to pull it by. The middle of its foot is the origin, its back y=0."
    a = np.linspace(0, math.pi, 13); A = Polygon([(-23, 0), (23, 0), *[(23 * math.cos(t), 20 + 18 * math.sin(t)) for t in a]]); cut(m, 'iron', A, 1.6, (0, 1, 0)); cut(m, 'firon', A.buffer(-1.4).difference(A.buffer(-4)), 1., (0, 2.2, 0)); [m.box('firon', (-9, 2.6, z), (30, 1.4, 3.2), .4) for z in (9, 27)]; [m.lathe('firon', [(1.6, 0), (1.6, 6), (.01, 6.4)], 7, c=(-24, 2, z - 3)) for z in (9, 27)]
    [boss(m, 'firon', (x, 3.2, z), 1.1) for z in (9, 27) for x in (-20, -8, 3)]; m.tube('iron', [(15 + 3.6 * math.cos(t), 4.2 + .8 * math.sin(t), 17 + 3.6 * math.sin(t)) for t in np.arange(10) * TAU / 10], .7, 5, closed=True); boss(m, 'firon', (15, 2.6, 21), 2.); [m.box('char', (x, 2.2, 14), (1.6, .5, 7), 0) for x in (-3, 0, 3)]
@prop(floor=None, hav='metal')
def kovendoor(m): "What one presses to bake. The door itself is drawn with the room: nothing here but something to press."; hit(m, -25, 24, -1, 9, -1, 42)
def kovenglow_(m):
    "What shows round its door, and on the sill."
    [m.quad('emberglow', [(x + .9, 110.6, 75), (x - .9, 110.6, 75), (x - .9, 110.6, 82), (x + .9, 110.6, 82)]) for x in (-3, 0, 3)]; m.quad('emberglow', [(-24, 108.4, 65.1), (24, 108.4, 65.1), (24, 111, 65.1), (-24, 111, 65.1)])



# ---------------------------------------------------------------- the table
TABLE = 56.
@aged(0., 0.28)
def ktable_(m, k=2):
    "The long table to work at: 212 by 74, its top scrubbed for two hundred years, at 56. Its front is the side one stands at."
    z = TABLE; n = 5; [beam(m, 'oak' if k else 'drift', (-106, -37 + (i + .5) * 14.8, z - 3), (106, -37 + (i + .5) * 14.8, z - 3), 14.3, 6, 1.) for i in range(n)]
    for x in (-88, 0, 88): [beam(m, 'oakdark', (x, s * 27, 0), (x, s * 27, z - 6), 8, 8, 1.2, up=(0, 1, 0)) for s in (-1, 1)]; beam(m, 'oakdark', (x, -33, z - 9), (x, 33, z - 9), 7, 6, .8)
    [beam(m, 'oakdark', (-98, s * 30, z - 10), (98, s * 30, z - 10), 3.4, 8, .7) for s in (-1, 1)]; [beam(m, 'timber', (-92, -22 + i * 14.7, 15), (92, -22 + i * 14.7, 15), 13.4, 2.6, .5) for i in range(4)]
    jug(m, (56, -12, TABLE), 5., 13.5)
    if k == 0:
        snowcap(m, -104, -10, -36, 34, z, 9, 3); frost(m, -100, 30, 37, z - 6, 6, 18); frost(m, -100, 20, -37, z - 6, 8, 16); bowl(m, (28, -12, z), 8, 6, 'iron', 'ice', None, .9); bowl(m, (70, -22, z), 6.4, 5, WHITE, 'hide'); m.tube('oakdark', [(70, -22, z + 3), (79, -20, z + 7)], [1.3, .5], 5); loaf(m, (88, -12, z), 14, 8, 6, 20); knife(m, (54, -23, z), 90); cup_(m, (62, -10, z)); plate(m, (30, 22, z), 8, 0, 1); [m.lathe('iron', [(10, 0), (11, 9), (10, 9), (.01, 2)], 13, c=(-30 + i * 60, 2, 16.4)) for i in range(2)]; snowcap(m, -90, -40, -20, 20, 16, 6, 9)
    else:
        # what is being made. North is +x: the bread at one end, the greens at the other
        box(m, 'pine', (30, 14, z + 1), (44, 26, 2), .6); knife(m, (44, 9, z + 2), 100); [carrot(m, (22 + i * 5.4, 17 - i * 2, z + 2), 70 + i * 14) for i in range(3 if k > 1 else 2)]
        crock(m, (92, -22, z), 7.6, 17); bowl(m, (-26, 10, z), 9.6, 7, WHITE, 'fleece'); m.lathe('fleece', [(13, .05), (8, .3), (.01, .4)], 13, c=(-78, -12, z), caps=False); hand(m, 'oak', (-78, -10, z + .55), 1.15, 170); m.tube('birch', [(-70, 26, z + 2.4), (-66, 26, z + 2.4), (-65.8, 26, z + 2.4), (-44, 28, z + 2.4), (-43.8, 28, z + 2.4), (-39, 28, z + 2.4)], [1., 1., 2.4, 2.4, 1., 1.], 8); blob(m, 'bone', (-55, 10, z), 17, 15, 6, 10, 5)
        sack(m, (-94, -18, z), 8.4, 17, 4, 'linen', 'fleece'); jug(m, (-14, -20, z), 5.4, 14, 200); basketful(m, (4, -20, z), 8.4, 6, 'eggs')
        if k > 1:
            leek(m, (6, 24, z), -8); leek(m, (5, 20, z), 4); cabbage(m, (62, -16, z), 7, 3); cabbage(m, (74, -4, z), 6, 4); pie(m, (-28, -20, z), 9.4, 'copper'); [loaf(m, (-86 + i * 8, 8 + (i % 2) * 3, z), 16, 7.4, 6, 84 + i * 5) for i in range(3)]; bowl(m, (46, -22, z), 7, 5, 'copper', 'red', None, .8); m.lathe('dressed', [(5, 0), (4.4, 2), (7.4, 9), (6.4, 9), (4, 4), (.01, 3.4)], 12, c=(26, -20, z), caps=False); m.tube('dressed', [(26, -20, z + 4), (31, -17, z + 15)], [1.9, 1.2], 7); cloth(m, 'plaid', [[(x, y, h) for x in (-38, -30, -22, -14)] for y, h in ((30, z + .5), (37.2, z + .4), (37.8, z - 7), (38, z - 15))])
            m.lathe('honey', [(3, 0), (3.6, 2), (3.4, 7), (2.4, 8)], 9, c=(80, -26, z), caps=False); m.lathe('parch', [(2.8, 8), (3, 9.2), (.01, 9.8)], 9, c=(80, -26, z), caps=False); green(m, (-8, -30, z), 5.4, 12, 12, 26, 'copper')
        else: loaf(m, (-86, 8, z), 15, 8, 6, 80); cabbage(m, (66, -14, z), 6, 3)
        # below: what is too heavy to lift twice a day
        pot(m, (-62, -4, 16.4), 14, 16, 'copper' if k > 1 else 'iron', True, 200); pot(m, (-22, 4, 16.4), 10, 11, 'copper' if k > 1 else 'iron', k > 1, 340); crate(m, (22, 0, 16.4), 36, 26, 14, 'onions', 5) if k > 1 else crate(m, (22, 0, 16.4), 36, 26, 14); crock(m, (58, -8, 16.4), 9, 19, handles=True); crock(m, (76, 8, 16.4), 7, 15)
    hit(m, -106, 106, -37, 37, 50, 56); hit(m, -98, 98, -30, 30, 0, 50)
@prop(floor=0, hav='wood')
def kstool(m): "A low stool with three legs."; m.lathe('oak', [(11, 26), (12, 27), (12, 29), (11, 30), (.01, 30)], 14); [m.tube('oakdark', [(math.cos(a) * 6, math.sin(a) * 6, 27), (math.cos(a) * 10.6, math.sin(a) * 10.6, 0)], [1.9, 1.5], 6) for a in np.arange(3) * TAU / 3 + .4]; hit(m, -10, 10, -10, 10, 0, 30)
@aged(56., .15)
def kbook_(m):
    "The recipe book, open on a little stand. The reader stands at +y."
    t = Mesh(); t.box('hide', (0, 0, 0), (31, 21, 1), .3); [t.box('parch', (s * 7.5, 0, 1.5), (14.4, 19.4, 2.2), .6, R=roty(s * 4)) for s in (-1, 1)]; [t.box('char', (s * 7.5 + (-1.2 if i % 3 == 2 else 0), 6.4 - i * 1.9, 2.72), (10 if i % 3 != 2 else 7, .45, .1), 0, R=roty(s * 4)) for s in (-1, 1) for i in range(7)]; t.box('red', (1., -11, 1.4), (1.2, 8, .3), 0); t.lathe('leaf', [(.01, 0), (2.2, .1), (.01, .2)], 6, c=(10, -7, 2.9))
    m.add(t, (0, 0, 9.4), R=rotz(180) @ rotx(32), collide=False); cut(m, 'oakdark', [(-7, 0), (7, 0), (-6, 13)], 2, (-9, 0, 0), rotz(90)); cut(m, 'oakdark', [(-7, 0), (7, 0), (-6, 13)], 2, (9, 0, 0), rotz(90)); box(m, 'oakdark', (0, 8.6, 3), (30, 1.6, 3), .4)
@prop(floor=None, hav='wood')
def kbook(m): "What one presses to read the recipe book. The book itself is drawn with the room."; hit(m, -16, 16, -10, 10, 0, 18)


# ---------------------------------------------------------------- along the walls
@aged(0., 0.5)
def kdresser_(m, k=2):
    "The dresser: cupboards below, plates standing in three rows above, white and blue on a dark blue back. 180 wide, 38 deep, 212 high."
    o, v = 'oakdark', 'oakdarkv'; w = 180; bx(m, o, -87, 87, 2, 34, 0, 7, .8); bx(m, o, -88, 88, 1, 35, 7, 80, .8); bx(m, o, -92, 92, 0, 39, 80, 86, 1.4)
    for i in range(4):
        x = -66 + i * 44
        if k == 0 and i == 2: m.quad('black', [(x + 18, 35.2, 12), (x - 18, 35.2, 12), (x - 18, 35.2, 56), (x + 18, 35.2, 56)], uv=None); continue
        box(m, 'oakv', (x, 35.6, 34), (36, 2.4, 46), .8); box(m, v, (x, 37, 34), (25, 1.4, 35), .9); box(m, 'oak', (x, 35.8, 68.5), (36, 2.6, 15), .8); boss(m, 'copper', (x, 37.2, 68.5), 1.9); boss(m, 'copper', (x + (14 if i % 2 == 0 else -14), 36.8, 40), 1.7)
    zs = (112, 142, 172); bx(m, o, -85, 85, 1, 13.2, 189, 203, 0); m.quad(BLUE if k > 1 else o, [(86, 1.4, 86), (-86, 1.4, 86), (-86, 1.4, 202), (86, 1.4, 202)], uv=None); [beam(m, o, (s * 87, 9, 86), (s * 87, 9, 204), 18, 5, .8, up=(1, 0, 0)) for s in (-1, 1)]
    for i, z in enumerate(zs):
        d = -14 if k == 0 and i == 1 else 0; beam(m, o, (-85, 8.4, z), (85 if not d else 74, 8.4, z + d), 15, 3, .5); d or beam(m, o, (-85, 14.6, z + 4.4), (85, 14.6, z + 4.4), 1.2, 1.2, .2)
    bx(m, o, -93, 93, 0, 22, 202, 208, 1.4); cut(m, o, [(-90, 0), (90, 0), (90, 5), (62, 6), (40, 10), (0, 15), (-40, 10), (-62, 6), (-90, 5)], 3, (0, 18, 208)); [cut(m, o, [(0, 0), (20, 0), (17, -5), (7, -8), (3, -15), (0, -17)], 2.4, (s * 85, 16, 202), roty(0) if s < 0 else rotz(180)) for s in (-1, 1)]; g = rng(5)
    if k == 0:
        [plate(m, (x, 6, z + 1.6), 8, 76, q) for x, z, q in ((-70, 112, 1), (-46, 112, 0), (18, 172, 1))]; plate(m, (30, 24, 86.6), 8, 0, 1); [m.tris(WHITE, [[(x, y, 86.4), (x + 5, y + 1, 86.5), (x + 2, y + 5, 86.4)]]) for x, y in ((46, 20), (52, 28), (40, 30))]; frost(m, -84, 84, 21, 202, 4, 24); snowcap(m, -88, -6, 2, 36, 86, 6, 6); snowcap(m, -88, 60, 0, 21, 208, 8, 2); return hit(m, -92, 92, 0, 39, 0, 208)
    for i, z in enumerate(zs):
        n, r = (9, 8.8) if i < 2 else (7, 10.6)
        for j in range(n):
            if k == 1 and (i * 5 + j * 3) % 4 != 0: continue
            plate(m, (-76 + j * 152 / (n - 1), 6.4, z + 1.6), r, 77, (0, 1, 2, 1)[(i + j) % 4])
    for j in range(8 if k > 1 else 3): x = -73 + j * 21; m.tube('copper', [(x, 15, 110.4), (x, 16.4, 108), (x, 15, 107)], .4, 4); t = Mesh(); t.lathe(WHITE, [(2, 0), (3.1, 1), (3.3, 6), (2.9, 6), (.01, 1)], 9, caps=False); t.lathe(BLUE, [(3.25, 3.4), (3.45, 3.6), (3.42, 5)], 9, caps=False); t.tube(WHITE, [(3, 0, 5), (5.2, 0, 4.4), (4.9, 0, 2), (3, 0, 1.4)], .45, 4); m.add(t, (x, 15.4, 101.4), R=rotz(20 * (j % 3)) @ roty(-76), collide=False)
    if k == 1: crock(m, (-66, 22, 86), 7, 15); jug(m, (-40, 24, 86), 5, 13); [bowl(m, (30 + i * 19, 22, 86), 7, 5) for i in range(2)]
    else:
        crock(m, (-74, 22, 86), 8, 17); crock(m, (-55, 24, 86), 6.4, 13); crock(m, (-40, 23, 86), 5.2, 10); jug(m, (-22, 25, 86), 5.4, 15, 20); [bowl(m, (6, 25, 86 + i * 2.4), 8.4 - i * .2, 5.4) for i in range(3)]; jug(m, (76, 24, 86), 6, 17, 170)
        m.lathe('copper', [(8, 0), (9, 1), (8.4, 9), (5, 13), (2.4, 15), (.01, 15.4)], 14, c=(56, 24, 86), caps=False); m.tube('copper', [(63, 27, 90), (69, 29, 95), (71, 30, 99)], [1.6, 1.2, .9], 6); m.tube('iron', [(49, 22, 95), (49, 22, 105), (63, 25, 105), (63, 25, 95)], .7, 5); [m.lathe('fgold', [(3, 0), (1, 1), (1, 8), (2.4, 9), (.01, 9)], 8, c=(x, 27, 86), caps=False) for x in (30,)]; candle_(m, (30, 27, 94.6), 1.8, 9, 3, False)
        crock(m, (-60, 12, 208), 9, 18, handles=True); [m.lathe('copper', [(r, 0), (r * 1.04, 7), (r * .8, 12), (r * .3, 14), (.01, 14)], 13, c=(x, 11, 208), caps=False) for x, r in ((-30, 8), (62, 9.4))]; jug(m, (34, 11, 211), 6, 15, 30, 'copper', 'copper')
    hit(m, -92, 92, 0, 39, 0, 208); lift(m, 1.6)
@aged(0., 0.5)
def ksink_(m, k=2):
    "A trough cut from one stone, on two feet, with a spout in the wall over it. 108 wide, 50 deep, its rim at 60."
    A = lambda x, y, r=8: Polygon([(-x, -y), (x, -y), (x, y), (-x, y)]); st = 'dressed'; bx(m, st, -54, 54, 2, 50, 34, 39, 1.4); [bx(m, st, *q, 38, 60, 1.2) for q in ((-54, 54, 44, 50), (-54, 54, 2, 7), (-54, -47, 6, 45), (47, 54, 6, 45))]; [bx(m, st, s * 36 - 9, s * 36 + 9, 6, 44, 0, 35, 1.6) for s in (-1, 1)]
    m.quad('ice' if k == 0 else 'jet', [(-47, 7, 55), (47, 7, 55), (47, 44, 55), (-47, 44, 55)], uv=None); m.lathe('dressed', [(13, 0), (13, 3), (10, 5), (.01, 6)], 14, c=(0, 0, 92), R=rotx(-90)); m.tube('copper' if k > 1 else 'iron', [(0, 3, 92), (0, 14, 92), (0, 20, 88), (0, 20, 83)], [2.6, 2.4, 2.2, 2.4], 9); m.tube('copper' if k > 1 else 'iron', [(-6, 10, 97), (6, 10, 97)], .9, 5); m.tube('copper' if k > 1 else 'iron', [(0, 10, 92), (0, 10, 97)], 1., 5)
    m.lathe('oakv', [(9, 0), (11, 15), (10, 15), (.01, 3)], 13, c=(0, 26, 0), caps=False); [m.lathe('iron', [(9.4 + z * .13, z), (9.9 + z * .13, z + .2), (10.1 + z * .13, z + 1.6)], 13, c=(0, 26, 0), caps=False) for z in (3, 11)]
    if k == 0: [m.lathe('ice', [(.01, -l), (r * .5, -l * .5), (r, 0)], 6, c=(x, 20, 83), caps=False) for x, l, r in ((0, 26, 2.2), (2, 14, 1.4))]; frost(m, -50, 50, 50, 40, 3, 22); snowcap(m, -52, 6, 2, 26, 55, 9, 3); blob(m, 'ice', (0, 26, 9), 19, 19, 8, 9, 4); return hit(m, -54, 54, 2, 50, 0, 60)
    m.lathe('crystal', [(1., 55), (.8, 83)], 6, c=(0, 20, 0), caps=False); beam(m, 'oakdark', (-50, 9, 118), (50, 9, 118), 16, 3, .5); beam(m, 'oakdark', (-50, 14, 128), (50, 14, 128), 1.6, 1.6, .3); [cut(m, 'oakdark', [(0, 0), (15, 0), (10, -6), (3, -12), (0, -14)], 3, (s * 44, 1, 117), rotz(90)) for s in (-1, 1)]
    [plate(m, (-38 + i * 12.6, 7, 119.6), 7.6, 76, (1, 0, 2, 1, 0, 1, 2)[i], n=12) for i in range(7) if k > 1 or i % 3 == 0]; m.tube('oak', [(-52, 52, 50), (52, 52, 50)], .9, 6) if 0 else None
    m.lathe('iron', [(.01, 0), (1.2, .2), (1.2, 7), (.01, 7.4)], 6, c=(38, 47, 60), R=roty(90), caps=False); cloth(m, 'linen', [[(x, y, z) for x in (-40, -33, -26, -19)] for y, z in ((44, 60.6), (50.6, 60.4), (51.2, 50), (51., 36))]); crock(m, (-50.4, 25, 60), 3, 6, False) if 0 else None
    if k > 1: cloth(m, 'plaid', [[(x, y, z) for x in (22, 28, 34)] for y, z in ((44, 60.6), (50.6, 60.4), (51.4, 48), (51.2, 40))]); [bunch(m, (x, 14.6, 114), 17, q, i, 12) for i, (x, q) in enumerate(((-20, 'moss'), (22, 'leaf')))]; m.lathe('wicker', [(2.6, 0), (3.2, 1), (1.6, 5), (1.2, 9)], 7, c=(44, 47, 60), caps=False)
    hit(m, -54, 54, 2, 50, 0, 60)
@aged(0., 0.62)
def kwest_(m, k=2):
    "What stands and hangs along the wall across from the oven: bins of flour and roots, a cask, a long shelf, pans on pegs under it. 292 wide, 40 deep."
    w = 292; g = rng(6)
    if k == 0:
        beam(m, 'oakdark', (-146, 9, 128), (40, 9, 128), 18, 4, .7); [cut(m, 'oakdark', [(0, 0), (17, 0), (11, -7), (3, -15), (0, -17)], 3.4, (x, 1, 126), rotz(90)) for x in (-130, -40, 30)]; beam(m, 'oakdark', (60, 14, 5), (138, 22, 58), 18, 4, .7); frost(m, -140, 34, 17, 126, 7, 30); snowcap(m, -120, 0, 1, 17, 130, 6, 5); tubby(m, (-120, 21, 0), 18, 44, 'driftv'); snowcap(m, -136, -104, 6, 36, 41, 5, 1); [pan(m, (x, 6, 116), 9, 'iron', 4, t) for x, t in ((-82, 5), (-20, 0))]; box(m, 'drift', (-62, 20, 11), (52, 34, 22), 1.); hit(m, -146, -36, 0, 38, 0, 44); hit(m, -146, 40, 0, 18, 124, 130); return
    # the bins, with lids that slope
    for x, wd, q in ((-34, 66, 'fleece'), (36, 66, 'fleece')): bx(m, 'oak', x - wd / 2, x + wd / 2, 2, 37, 3, 44, .8); bx(m, 'oakdark', x - wd / 2 - 1, x + wd / 2 + 1, 1, 38, 0, 4, .6); [bx(m, 'oakdark', x + s * (wd / 2 - 3) - 3, x + s * (wd / 2 - 3) + 3, 36, 38.6, 3, 46, .5) for s in (-1, 1)]; beam(m, 'oak', (x - wd / 2 - 1, 20, 47), (x + wd / 2 + 1, 20, 47), 39, 4, .8); box(m, 'copper', (x, 38.4, 36), (12, 1, 5), .3)
    sack(m, (88, 20, 0), 15, 33, 2, 'linen', 'fleece'); sack(m, (119, 18, 0), 14, 37, 3, 'linen'); sack(m, (103, 32, 0), 9, 20, 7, 'wicker', 'honey') if k > 1 else None; tubby(m, (-91, 21, 0), 18, 45, lid='oak'); tubby(m, (-128, 20, 0), 16, 39, lid='oak')
    crate(m, (-36, 20, 49), 40, 26, 13, 'roots', 3); bowl(m, (40, 20, 49), 9, 7, 'copper' if k > 1 else WHITE); jug(m, (62, 22, 49), 5, 14, 40)
    if k > 1: crate(m, (10, 22, 49), 34, 24, 12, 'apples', 4); basketful(m, (-128, 20, 41.6), 10, 7, 'eggs'); [m.lathe('honey', [(.01, 0), (2.6, .8), (3, 2.6), (.6, 5), (.01, 6)], 7, c=(84 + i * 5, 24, 32), caps=False) for i in range(0)]
    # the long shelf and what hangs from it
    beam(m, 'oakdark', (-146, 9, 128), (146, 9, 128), 18, 4, .7); [cut(m, 'oakdark', [(0, 0), (17, 0), (11, -7), (3, -15), (0, -17)], 3.4, (x, 1, 126), rotz(90)) for x in (-130, -44, 44, 130)]; beam(m, 'oakdark', (-146, 1.6, 114), (146, 1.6, 114), 3, 7, .5); x = -140; i = 0
    while x < 134:
        r = g.uniform(4.6, 8.4); q = i % 7
        if k == 1 and i % 2: x += 30; i += 1; continue
        if q in (0, 3, 5): crock(m, (x + r, 9.4, 130), r, r * g.uniform(1.7, 2.3), handles=q == 3)
        elif q == 1: jug(m, (x + r, 9, 130), min(r, 5.6), 15, g.uniform(150, 210))
        elif q == 2: [plate(m, (x + r, 6, 130), 8.6, 77, 1, n=13)]; r = max(r, 8.6)
        elif q == 4: m.lathe('copper', [(r, 0), (r * 1.05, 8), (r * .8, 13), (r * .3, 15), (.01, 15)], 13, c=(x + r, 9, 130), caps=False)
        else: [m.lathe('bottle', [(2.8, 0), (3, 10), (1.1, 14), (1.1, 18), (1.5, 18.4), (.01, 18.4)], 8, c=(x + 3 + 6.6 * j, 9, 130), caps=False) for j in range(2)]
        x += 2 * r + g.uniform(3, 9); i += 1
    H = ((-132, 'ladle'), (-120, 'skim'), (-104, 9), (-78, 11), (-56, 7.4), (-38, 'garlic'), (-22, 'onion'), (-2, 10), (20, 8), (38, 'ladle'), (50, 'skim'), (66, 'garlic'), (86, 11.4), (110, 8.6), (128, 'onion'))
    for i, (x, q) in enumerate(H):
        if k == 1 and i % 2: continue
        m.tube('oakdark', [(x, 2, 114), (x, 6.6, 115.4)], .9, 5)
        if q in ('ladle', 'skim'): ladle(m, (x, 6.2, 114), 24, 'copper' if k > 1 else 'iron', (i % 3 - 1) * 2, q == 'skim')
        elif q in ('garlic', 'onion'): braid(m, (x, 5.4, 113.6), 34 + i % 3 * 5, q, i)
        else: pan(m, (x, 6, 114), q, 'copper' if k > 1 and i % 3 else 'iron', 4, 0, None, False)
    hit(m, -146, 146, 0, 38, 0, 46); hit(m, -146, 146, 0, 18, 124, 132)
@aged(200., 0.6)
def kherbs_(m, k=2, w=250, seed=2):
    "A pole on two irons with whatever has to be dry and out of the way of mice: herbs, garlic, hams. Its back is y=0, the pole is at z=0."
    [m.tube('iron', [(s * w * .44, 0, 12), (s * w * .44, 15, 6), (s * w * .44, 17, -1), (s * w * .44, 14, -3)], 1.1, 5) for s in (-1, 1)]; m.tube('oakdark', [(-w / 2, 16, 0), (w / 2, 16, 0)], 2., 7); n = int(w / 18); g = rng(seed)
    if k == 0: frost(m, -w / 2, w / 2, 16, 0, seed, 22); return bunch(m, (w * .2, 16, -1), 20, 'wicker', 4, 9)
    for i in range(n):
        x = -w / 2 + (i + .5) * w / n; q = (i * 3 + seed) % 8
        if k == 1 and i % 2: continue
        if q in (1, 6): ham(m, (x, 16, -9), 27 + (i % 3) * 5, i)
        elif q == 4: braid(m, (x, 14, -1), 30 + i % 2 * 8, 'garlic', i)
        else: bunch(m, (x, 16, -1), g.uniform(19, 29), ('leaf', 'moss', 'green', 'leaf')[i % 4], seed * 31 + i, 11, {0: 'fleece', 3: 'honey', 7: 'red'}.get(q) if k > 1 else None)
@aged(0., 0.4)
def kblock_(m, k=2):
    "A piece of an oak to chop on, and the cleaver in it."
    m.lathe('timber', [(18, 0), (17, 4), (16.4, 30), (17.2, 42)], 13, caps=False); m.lathe('birch', [(17.2, 42), (15, 43), (.01, 43)], 13, caps=False); [m.lathe('pine', [(r, 43.02), (r - .8, 43.06)], 12, caps=False) for r in (6, 11)]; hit(m, -15, 15, -15, 15, 0, 43)
    if k == 0: return snowcap(m, -13, 13, -13, 13, 42, 6, 2)
    t = Mesh(); cut(t, 'steel', [(-9, 0), (9, 0), (9, 9), (7, 10), (-9, 10)], .5); box(t, 'oakdark', (-15, 0, 8.6), (13, 1.7, 2.4), .4); m.add(t, (2, -3, 42), R=rotz(35) @ roty(-8), collide=False)
@aged(0., 0.6)
def kcorner_(m, k=2):
    "The corner beside the hearth: two casks, a sack, and the brooms. 112 wide, 42 deep."
    tubby(m, (34, 21, 0), 19, 50, lid='oak' if k else None); tubby(m, (-8, 20, 0), 17, 43, lid='oak' if k else None)
    if k == 0: return snowcap(m, 14, 54, 4, 40, 46, 9, 2), hit(m, -26, 54, 0, 42, 0, 46)
    for i, (x, t) in enumerate(((-36, 4), (-46, -3))): q = Mesh(); q.tube('birch', [(0, 0, 24), (0, 0, 122)], 1.1, 6); q.lathe('wicker', [(8.4, 0), (8, 8), (4, 20), (1.8, 26)], 9, caps=False); q.lathe('red', [(4.2, 18.6), (4, 21)], 8, caps=False); m.add(q, (x, 14 + i * 3, 0), R=roty(t) @ rotx(5), collide=False)
    crock(m, (34, 22, 52), 8, 17, handles=True); (bowl(m, (-8, 20, 45), 8, 6, 'copper'), basketful(m, (-8, 20, 45), 9, 7, 'apples')) if k > 1 else None; hit(m, -26, 54, 0, 42, 0, 46)


# ---------------------------------------------------------------- what hangs over the table
def ghost(m, c, s):
    "A low flame of the wrong color, pale blue going to green, that burns nothing."
    c = np.array(c, float); u0, v0, u1, v1 = cell('cool')
    for a in (0, 60, 120): x = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]) * s * .62; m.quad('wonder', [c - x, c + x, c + x + (0, 0, s * 2.1), c - x + (0, 0, s * 2.1)], uv=((u0, v1), (u1, v1), (u1, v0), (u0, v0)), two=True)
    m.quad('wonder', [c + np.array(q) * s * .8 + (0, 0, s * .7) for q in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))], uv=((u0, v1), (u1, v1), (u1, v0), (u0, v0)), two=True)
@aged(120., 0.4)
def khoop_(m, k=2):
    "A hoop of iron on three chains, for pans and ladles. It hangs from z=0; its rim is at -46, its lowest pan at -96. At stage 3 it turns a little by itself, and what grows on it is in flower."
    m.lathe('iron', [(2, -3), (3, -1), (.8, 1), (.01, 3)], 8, caps=False); r, z = 37, -46; [ring(m, 'iron', r, 1.5, z, (0, 0), 24, 5), ring(m, 'iron', r * .5, .9, z, (0, 0), 14, 4)]; [chain(m, (0, 0, -2), (math.cos(a) * r, math.sin(a) * r, z), .8, 5) for a in np.arange(3) * TAU / 3]; [m.tube('iron', [(math.cos(a) * r, math.sin(a) * r, z), (math.cos(a + math.pi) * r, math.sin(a + math.pi) * r, z)], .8, 4) for a in (.5, 2.1)]
    if k == 0: return icicles_(m, 60, 26, 7, (0, 0, z), 3)
    for i in range(10 if k > 1 else 5):
        a = i * TAU / (10 if k > 1 else 5) + .2; t = Mesh(); q = i % 5
        if q in (0, 3): pan(t, (0, 0, 0), 8.6 + (i % 3) * 1.2, 'copper' if k > 1 or i == 3 else 'iron', 4, 0, 15, False, n=14)
        elif q == 1: ladle(t, (0, 0, 0), 25, 'copper' if k > 1 else 'iron')
        elif q == 2: ladle(t, (0, 0, 0), 22, 'copper' if k > 1 else 'iron', skim=True)
        else: t.lathe('copper', [(.01, -24), (7, -22), (8.6, -16), (8.6, -9), (8, -9)], 13, caps=False); t.tube('iron', [(-8.4, 0, -9), (-5, 0, -1), (0, 0, 1), (5, 0, -1), (8.4, 0, -9)], .6, 5)
        m.add(t, (math.cos(a) * r, math.sin(a) * r, z - 1.4), R=rotz(math.degrees(a) - 90), collide=False)
    if k == 2:  # a kettle with its lid on, where the small pot hangs later
        m.tube('iron', [(0, 0, z), (0, 0, z - 14)], .5, 4); m.tube('iron', [(-12, 0, z - 33), (-9, 0, z - 20), (0, 0, z - 14), (9, 0, z - 20), (12, 0, z - 33)], .7, 5); m.lathe('copper', [(.01, z - 63), (9, z - 62.4), (12.6, z - 57), (12.8, z - 38), (11.6, z - 34), (12.2, z - 33), (6, z - 29), (1.4, z - 28), (1.8, z - 26), (.01, z - 25)], 14, caps=False); worn(m, 'copper', 1.5)
    if k > 1: [bunch(m, (math.cos(a) * r * .5, math.sin(a) * r * .5, z), 20 + 3 * (i % 2), ('leaf', 'moss')[i % 2], 40 + i, 14, ('fleece', BLUE, 'bone')[i % 3] if k > 2 else None) for i, a in enumerate(np.arange(4) * TAU / 4)]
    if k > 2:  # the smallest of the pots, and what keeps it warm
        m.tube('iron', [(0, 0, z), (0, 0, z - 14)], .5, 4); m.tube('iron', [(-8, 0, z - 24), (-5, 0, z - 16), (0, 0, z - 14), (5, 0, z - 16), (8, 0, z - 24)], .6, 5); m.lathe('copper', [(.01, z - 38), (6.4, z - 36.4), (8.4, z - 31), (8, z - 23)], 12, caps=False); m.lathe('copper', [(8, z - 23.4), (8.7, z - 22.8), (7.8, z - 22.6)], 12, caps=False); worn(m, 'copper')
    if k > 2: CP.trail(m, [(math.cos(a) * r, math.sin(a) * r, z + 1.4 + math.sin(a * 5)) for a in np.linspace(0, TAU, 25)], 7, 74, 'leaf', 6.4, .4); g = rng(9); [m.lathe(('fleece', BLUE, 'bone')[i % 3], [(.01, -1.4), (1.9, .4), (.01, 1.4)], 6, c=(math.cos(a) * (r + g.uniform(-2, 3)), math.sin(a) * (r + g.uniform(-2, 3)), z + g.uniform(-3, 4)), caps=False) for i, a in enumerate(g.uniform(0, TAU, 30))]
class Turning(Mesh):
    "A thing that turns about its own upright, all of it, a little way and back, as if somebody had just walked past. per: seconds; far: degrees."
    per, far = 47., 9.
    def to_nif(s):
        n = nif.Nif.read(super().to_nif()); root = n.blocks[0][1]; F = -3.4028234663852886e+38; k = (0, .16, .34, .47, .66, .85, 1); K = lambda V, by: {'Num Keys': 7, 'Interpolation': 1, 'Keys': [{'Time': a * s.per, 'Value': math.radians(v * by)} for a, v in zip(k, V)]}
        h = n.add('NiNode', Name={'Index': n.string('Turning')}, Flags=14, Rotation=M.IDENT, Translation=M.vec((0, 0, 0)), **{'Num Children': len(root['Children']), 'Children': root['Children']}); root.update({'Num Children': 1, 'Children': [h]})
        d = n.add('NiTransformData', **{'Num Rotation Keys': 1, 'Rotation Type': 4, 'XYZ Rotations': [K((0, .5, -.4, .6, -.3, -.5, 0), 1), K((0, -.4, .5, .2, -.6, .3, 0), 1), K((0, .7, 1, -.2, -1, -.35, 0), s.far)], 'Translations': {'Num Keys': 0, 'Keys': []}, 'Scales': {'Num Keys': 0, 'Keys': []}})
        i = n.add('NiTransformInterpolator', Transform={'Translation': M.vec((0, 0, 0)), 'Rotation': dict(w=F, x=F, y=F, z=F), 'Scale': F}, Data=d); n.blocks[h][1]['Controller'] = n.add('NiTransformController', **{'Next Controller': -1, 'Flags': 72, 'Frequency': 1., 'Phase': 0., 'Start Time': 0., 'Stop Time': s.per, 'Target': h, 'Interpolator': i}); return n.write()
def khoop(): "The hoop over the table with all its pans, stirring by itself."; m = Turning('TM_khoop'); m.kind = 'effect'; khoop_(m, 3); m.floor = None; return m
REG['khoop'] = khoop
@prop('effect')
def khoop_still(m): "The same, for those who would rather nothing moved."; khoop_(m, 3)
@prop('effect', sway=11.)
def ksteam(m):
    "What rises from the pot while somebody cooks. The pot's mouth is z=0; it starts in the fire."
    u0, v0, u1, v1 = cell('shaft')
    for a, w, h, x in ((20, 15, 46, -2), (80, 13, 58, 3), (140, 15, 38, 0)): e = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]) * w; o = np.array([x, 0, 0.]); m.quad('wonder', [o - e * .6 - (0, 0, 27), o + e * .6 - (0, 0, 27), o + e + (0, 0, h), o - e + (0, 0, h)], uv=((u0, v0), (u1, v0), (u1, v1), (u0, v1)), two=True)
@aged(430., 0.6)
def kchain_(m, a=178.): "What the hoop hangs from: a boss on the vault, and a chain."; m.lathe('iron', [(7, 1), (6, -3), (2, -5), (.01, -6)], 10, caps=False); chain(m, (0, 0, -4), (0, 0, -a), 1.1, 12)
@aged(340., 0.4)
def klantern_(m, lit=True, drop=120.):
    "A lantern on a chain: four panes and a roof."
    z = -drop; [m.lathe('iron', [(8, 0), (8.6, 1), (8.6, 2.2), (6.6, 2.8)], 4, c=(0, 0, z + q), R=rotz(45)) for q in (0, 23)]; m.lathe('iron', [(8.6, 0), (5, 6), (2.2, 9), (.6, 11)], 4, c=(0, 0, z + 25), R=rotz(45), caps=False); [m.tube('iron', [(x, y, z + 1), (x, y, z + 25)], .6, 4) for x in (-5.6, 5.6) for y in (-5.6, 5.6)]; candle_(m, (0, 0, z + 2.6), 2.4, 8, 1, lit); chain(m, (0, 0, z + 36), (0, 0, 0), .9, 7)


# ---------------------------------------------------------------- the nook and the pantry
@aged(0., 0.55)
def knook_(m, k=2):
    """The nook round two common beds, head to head: boards to the height of a sleeper's shoulder, a shelf between the heads with a lamp on it, quilts, curtains that can
    be left open. Its middle at the back wall is the origin; 340 wide, 116 deep, open to +y at its whole width."""
    n = 17; [beam(m, 'timber' if k < 1 else 'oakv', (-170 + (i + .5) * 340 / n, 1.2, 0), (-170 + (i + .5) * 340 / n, 1.2, 104), 340 / n - .6, 2.2, .3, up=(0, 1, 0)) for i in range(n)]; [[beam(m, 'timber' if k < 1 else 'oakv', (s * 168.8, 4 + (i + .5) * 13.6, 0), (s * 168.8, 4 + (i + .5) * 13.6, 104), 2.2, 13, .3, up=(0, 1, 0)) for i in range(7)] for s in (-1, 1)]
    beam(m, 'oakdark', (-170, 3.4, 106), (170, 3.4, 106), 8, 4, .7); [beam(m, 'oakdark', (s * 167, 2, 106), (s * 167, 100, 106), 7, 4, .7) for s in (-1, 1)]
    # between the heads: a post of drawers with a shelf, under the lamp
    bx(m, 'oakdark', -9.5, 9.5, 2, 48, 0, 50, .8); bx(m, 'oakdark', -11, 11, 1, 51, 50, 53, .7); [box(m, 'oak', (0, 48.6, z), (16, 1.8, 12), .5) for z in (12, 27, 42)]; [boss(m, 'copper', (0, 49.4, z), 1.3) for z in (12, 27, 42)]
    m.lathe('fgold', [(5, 0), (5.4, 1), (1.6, 2.4), (1.4, 5), (4.2, 7), (4.2, 11), (2, 12), (.01, 12)], 12, c=(0, 22, 53), caps=False); m.lathe('crystal', [(2.4, 12), (4.4, 16), (3.6, 22), (2, 28)], 10, c=(0, 22, 53), caps=False) if k else candle_(m, (0, 22, 65), 1.9, 8, 1, False); bowl(m, (0, 40, 53), 3.6, 5, WHITE, 'crystal', None, .8, 9)
    beam(m, 'oakdark', (-172, 113, 206), (172, 113, 206), 11, 13, 1.4)
    # quilts on both; at first only one of the two is fit to be slept in
    for s, mat in ((1, 'quilt'), (-1, 'quilt' if k else None)):
        if mat: t = Mesh(); heightfield(t, mat, np.linspace(-33, 33, 11), np.linspace(-50, 50, 9), lambda x, y: 2.8 - 7.6 * max(0, (abs(x) - 26) / 7) ** 2 - 1.4 * max(0, (abs(y) - 46) / 4) ** 2 + .5 * math.sin(x * .8) * math.sin(y * .6)); m.add(t, (s * 104, 46, 33), 90, collide=False)
    if k: [m.tube('honey' if s > 0 else 'sea', [(s * 104 + q * 9, 46 - 31, 37 - 1), (s * 104 + q * 9, 46 + 31, 36)], .1, 3) for s in (-1, 1) for q in ()]
    if k == 0:
        cloth(m, 'linen', [[(x, 107 + 2.2 * math.sin(x * .5), z) for x in np.linspace(14, 40, 9)] for z in (198, 120, 40)]); snowcap(m, -164, -96, 6, 90, 38, 6, 3); frost(m, -166, -20, 112, 200, 5, 26); frost(m, -160, -60, 6, 104, 9, 20); bunch(m, (120, 6, 160), 18, 'leaf', 3); blob(m, 'fleece', (136, 46, 38), 22, 34, 7, 9, 4)
        return knooked(m)
    [curtain(m, 'velvet' if k > 1 else 'linen', (s * 168, 106), (s * 122, 106), 199, 6, 4, 4, (.42, .4), 3 + s) for s in (-1, 1)]; valance(m, 'velvet' if k > 1 else 'linen', (-168, 107), (168, 107), 200, 22, 8, 'fgold' if k > 1 else None); [m.tube('fgold' if k > 1 else 'hide', [(s * 168, 107, 88), (s * 152, 110, 86), (s * 150, 103, 88)], 1., 5) for s in (-1, 1)]
    cloth(m, 'plaid', [[(x, 3.4 + 1.1 * math.sin(x * .3 + z * .02), z) for x in np.linspace(-50, 50, 12)] for z in (192, 150, 110)]); m.tube('oakdark', [(-54, 4, 193), (54, 4, 193)], 1.2, 6)
    # a shelf along the back, over the sleepers' feet and not over their heads
    for s in (-1, 1): x0, x1 = sorted((s * 60, s * 160)); beam(m, 'oakdark', (x0, 9, 142), (x1, 9, 142), 15, 3, .5); [cut(m, 'oakdark', [(0, 0), (13, 0), (8, -5), (2, -11), (0, -12)], 2.6, (x, 1.6, 141), rotz(90)) for x in (x0 + 12, x1 - 12)]
    CP.books(m, 62, 96, 15, 143.6, 17, 7, 10., .9); crock(m, (112, 8, 143.6), 5, 10); [m.box(q, (142, 9, 145.8 + i * 4), (24, 13, 3.8), 1.) for i, q in enumerate(('plaid', 'honey', 'sea')[:3 if k > 1 else 1])]; [m.box(q, (-136, 9, 145.8 + i * 4), (26, 13, 3.8), 1.) for i, q in enumerate(('quilt', 'linen')[:2 if k > 1 else 1])]; jug(m, (-104, 8, 143.6), 4.4, 11, 30); m.lathe('copper', [(4, 0), (4.4, 1), (3.8, 8), (3.4, 8), (.01, 1)], 9, c=(-84, 8, 143.6), caps=False)
    for s in (-1, 1): [m.tube('oakdark', [(s * x, 2, 132), (s * x, 8, 133)], .9, 5) for x in (72, 90)]
    bunch(m, (-72, 8, 132), 18, 'leaf', 2, 12, 'fleece' if k > 1 else None); cloth(m, 'plaid' if k > 1 else 'linen', [[(x, y, z) for x, y in zip(np.linspace(66, 98, 7), (6, 9, 7, 9, 6, 9, 7))] for z in (133, 118, 108)]) if k > 1 else None; [blob(m, q, (s * 38, 46, 36), 24, 40, 9, 10, 4) for s, q in ((-1, 'linen'), (1, 'linen'))]
    if k > 1: [blob(m, q, (s * 58, 60, 37), 15, 19, 8, 9, 4, 20 * s) for s, q in ((1, 'honey'), (-1, 'velvet'))]
    knooked(m)
def knooked(m): hit(m, -9.5, 9.5, 2, 50, 0, 53); hit(m, -170, 170, 0, 3, 0, 108); [hit(m, s * 169 - 2, s * 169 + 2, 0, 100, 0, 108) for s in (-1, 1)]
def klamp_(m, k=2): "The flame of the lamp in the nook."; CP.tongue(m, np.array((0, 22, 53 + (13.6 if k else 21.6))), 3.6)
def kglow_(m, k):
    "All that burns or glows in here, but for the game's own fires: in one piece, as it stands in the room."
    from annex_kitchen import HEARTH, OVEN, LANTERN, NOOK, LARDER, TABLE as T_, MID
    def at(f, x, y, h, *a): t = Mesh(); f(t, *a); m.add(t, (x - MID[0], y - MID[1], 0), R=rotz(-h), collide=False)
    at(kfire_, *HEARTH, k); at(klamp_, *NOOK, 0, k); at(lambda t: CP.tongue(t, np.array((-60, 30, 105.5 + 9.8)), 3.), *LARDER, 0); at(lambda t: CP.tongue(t, np.array((0, 0, 430 - LANTERN[2] + 11.4)), 3.2), *LANTERN[:2], 0)
    if k: at(kovenglow_, *OVEN)
    if k == 2: at(lambda t: ghost(t, (0, 0, 252 - 46 - 60), 10.), *T_[:2], 0)  # at stage 2 the kettle hides it
@prop('effect', floor=None)
def flame_ki0(m): "What burns in the ruin."; kglow_(m, 0)
@prop('effect', floor=None)
def flame_ki1(m): "What burns under the first roof."; kglow_(m, 1)
@prop('effect', floor=None)
def flame_ki2(m): "What burns from then on."; kglow_(m, 2)
@aged(0., 0.75)
def kpantry_(m, k=2):
    "The pantry: shelves round three sides over the food chest, cheeses, jars, hams on hooks, crates either side of the way in. 152 wide, 112 deep; the chest stands in the middle at the back."
    o = 'oakdark'; g = rng(11); Z = (72, 104, 136, 168)
    for i, z in enumerate(Z):
        if k == 0 and i == 2: beam(m, o, (-74, 12, z - 20), (62, 12, z), 24, 3, .5); continue
        beam(m, o, (-76, 12, z), (76, 12, z), 24, 3, .5)
        if i and not (k == 0 and i == 3): [beam(m, o, (s * 67, 24, z), (s * 67, 96, z), 18, 3, .5) for s in (-1, 1)]
    [beam(m, o, (x, 22, 58 if abs(x) < 70 else 0), (x, 22, 200), 4, 4, .5, up=(0, 1, 0)) for x in (-74, 74)]; [beam(m, o, (s * 74, 94, 0), (s * 74, 94, 200), 4, 4, .5, up=(0, 1, 0)) for s in (-1, 1)]; candle_(m, (-60, 30, 105.5), 1.9, 9, 2, False)
    if k == 0: snowcap(m, -74, 0, 2, 23, 73.5, 5, 3); frost(m, -72, 72, 23, 168, 4, 20); crock(m, (40, 12, 73.5), 6, 13); crock(m, (56, 13, 73.5), 5, 10); cheese(m, (-20, 12, 105.5), 10, 6); crate(m, (-58, 74, 0), 32, 26, 17); crock(m, (54, 11, 105.5), 6, 12); return kpantried(m)
    for i, z in enumerate(Z):
        x = -70
        while x < 62:
            q = int(g.integers(6)); r = g.uniform(4.4, 6.6)
            if k == 1 and g.random() < .66: x += 16; continue
            if k > 1 and g.random() < (.14, .14, .2, .5)[i]: x += 15; continue
            if i == 1 and q < 4 or i == 3 and q < 2: r = g.uniform(8, 10.4); cheese(m, (x + r, 12.6, z + 1.5), r, g.uniform(4.6, 7), (0, 48, 0)[q % 3], ('honey', 'ember', 'wax')[q % 3], 60); (q == 2 and cheese(m, (x + r, 12.6, z + 8.6), r * .8, 4.6, 0, 'wax'))
            elif q < 3: crock(m, (x + r, 13, z + 1.5), r, r * g.uniform(1.8, 2.4), n=8)
            else: h = g.uniform(11, 17); c = (x + r, 13, z + 1.5); m.lathe(('amber', 'red', 'honey', 'bottle')[(i + q) % 4], [(r * .84, 0), (r, h * .14), (r, h * .72), (r * .7, h * .9)], 8, c=c, caps=False); m.lathe(('linen', 'plaid', 'sea')[q % 3], [(r * 1.0, h * .82), (r * .72, h + 1), (.01, h + 1.6)], 8, c=c, caps=False)
            x += 2 * r + g.uniform(2, 9)
        if i:
            for s in (-1, 1):
                y = 34
                while y < 88:
                    r = g.uniform(5, 7.4)
                    if k == 1 and g.random() < .66: y += 17; continue
                    crock(m, (s * 67, y + r, z + 1.5), r, r * 1.9, n=8) if g.random() < .5 else cheese(m, (s * 67, y + r, z + 1.5), r, 5.6, 0, 'honey') if g.random() < .5 else sack(m, (s * 67, y + r, z + 1.5), r, 15, int(y), 'linen')
                    y += 2 * r + g.uniform(3, 14)
    [crate(m, (s * 58, 74, 0), 32, 38, 19, q, 3 + s, turn=0) for s, q in ((-1, 'cabbages'), (1, 'onions'))]; crate(m, (-58, 72, 20), 30, 30, 15, 'apples', 8) if k > 1 else None; sack(m, (60, 40, 0), 11, 27, 9, 'linen'); [ham(m, (x, 60, 194), 30, i) for i, x in enumerate((-30, 4, 34)[:3 if k > 1 else 1])]; m.tube('iron', [(-74, 60, 203), (74, 60, 203)], 1.2, 5); [braid(m, (x, 60, 202), 34, q, 3) for x, q in ((-52, 'garlic'), (54, 'onion'))]; kpantried(m)
def kpantried(m): hit(m, -76, 76, 0, 24, 68, 205); [hit(m, s * 67 - 10, s * 67 + 10, 24, 96, 0, 205) for s in (-1, 1)]


# ---------------------------------------------------------------- as he finds it
def khole_(m, r=52.):
    "A hole in the vault, seen from below: the night or the cloud beyond it, broken edges, ice. It hangs a little under the ceiling. z=0 is the ceiling."
    g = rng(14); n = 17; a = np.arange(n) * TAU / n; R_ = r * (1 + g.uniform(-.24, .24, n)); P = [(math.cos(t) * q, math.sin(t) * q) for t, q in zip(a, R_)]; m.tris('black', [[(0, 0, -.8), (*P[(i + 1) % n], -.8), (*P[i], -.8)] for i in range(n)])
    for i in range(n): x, y = P[i]; t = Mesh(); s = g.uniform(6, 12); t.lathe('lime' if i % 3 else 'dressed', [(s * .7, -s * .4), (s, 0), (s * .6, s * .4), (.01, s * .5)], 5, caps=False); m.add(t, (x * 1.06, y * 1.06, -2.5), R=rotz(g.uniform(0, 360)) @ rotx(g.uniform(-50, 50)), collide=False)
    m.quad('snowbank', [(-20, -30, -1.4), (24, -26, -1.2), (30, 14, -1.2), (-12, 20, -1.4)][::-1], uv=None); [icicles_(m, 22, 40, 3, (P[i][0], P[i][1], -3), i) for i in range(0, n, 3)]


# ---------------------------------------------------------------- what is put on the table in the hall, and what lies on the sill
AT = ((32, -52), (-32, -52), (32, 52), (-32, 52))  # the free places between the plates, from the middle of the table, each 14 across the half: checks/try_kitchen.py measures them
def board(m, c): m.lathe('oak', [(13.4, 0), (14, .5), (13.6, 1.5), (.01, 1.5)], 16, c=c, caps=False)
def mealhull(m): [m.hull([(x + 14 * math.cos(t), y + 14 * math.sin(t), z) for t in np.arange(8) * TAU / 8 for z in (0, 3)]) for x, y in AT]
def meal(f):
    def g(m): t = Mesh(); f(t, *[(x, y, 0.) for x, y in AT]); aged()(lambda q: q.add(t))(m); mealhull(m)
    g.__name__, g.__doc__ = f.__name__, f.__doc__; return prop(floor=0, hav='wood')(g)
@meal
def kmeal1(m, a, b, c, d):
    "Breakfast: porridge in a copper pot, loaves, apples, eggs."
    pot(m, a, 10.5, 9, 'copper', False, 0, arm=False); m.lathe('bone', [(9.6, 5.6), (5, 6.3), (.01, 6.5)], 12, c=a, caps=False); m.tube('birch', [(a[0] - 3, a[1] - 2, 5), (a[0] + 6, a[1] + 4, 15)], [1.6, .8], 6)
    board(m, b); loaf(m, (b[0] - 1, b[1] - 5, 1.5), 18, 8.2, 7, 6); loaf(m, (b[0], b[1] + 5, 1.5), 16, 7.6, 6.4, -10); bowl(m, c, 11, 7, WHITE, None, n=14); [apple(m, (c[0] + math.cos(q * 2.2) * 5.4 * (q > 0), c[1] + math.sin(q * 2.2) * 5.4 * (q > 0), 3.4 + 2.6 * (q == 0)), 2.8, ('red', 'moss', 'red')[q % 3]) for q in range(5)]; basketful(m, d, 9.6, 7, 'eggs', 5)
@meal
def kmeal2(m, a, b, c, d):
    "Midday: soup in the old tureen, a pie, cheese and bread on a board, greens."
    crock(m, a, 9.6, 12, handles=True, n=15); pie(m, b, 11.6, 'copper', 'honey'); board(m, c); cheese(m, (c[0] - 1, c[1] - 5, 1.5), 7.6, 5.6, 60, 'honey', 20); loaf(m, (c[0], c[1] + 7, 1.5), 15, 7.4, 6, 4); bowl(m, d, 11.6, 7, WHITE, 'leaf', n=14)
    g = rng(3); [leaf(m, ('leaf', 'moss', 'green')[i % 3], np.array([d[0] + math.cos(q) * 4, d[1] + math.sin(q) * 4, 5.]), np.array([math.cos(q) * .7, math.sin(q) * .7, .8]), np.array([0, 0, 1.]), 6.4, 4.4) for i, q in enumerate(g.uniform(0, TAU, 16))]; leaves(m)
@meal
def kmeal3(m, a, b, c, d):
    "The evening: a roast bird on a dish of herbs, a stew in copper, a dark loaf, roots."
    m.lathe(WHITE, [(9, 0), (13.4, 1.6), (13.9, 2.4), (.01, 1.2)], 16, c=a, caps=False); m.lathe(BLUE, [(12.4, 1.75), (13.7, 2.55)], 16, c=a, caps=False); [leaf(m, 'leaf' if i % 2 else 'moss', np.array([a[0] + math.cos(q) * 6, a[1] + math.sin(q) * 6, 2.2]), np.array([math.cos(q), math.sin(q), .25]), np.array([0, 0, 1.]), 6.6, 3.6) for i, q in enumerate(np.arange(12) * TAU / 12)]; leaves(m)
    blob(m, 'pine', (a[0], a[1] + 1, 2.2), 15, 19, 11, 12, 6); [blob(m, 'hide', (a[0] + s * 6.4, a[1] - 5, 3), 6, 10, 7, 8, 4, s * 18) for s in (-1, 1)]; [m.tube('bone', [(a[0] + s * 5.4, a[1] - 8, 6), (a[0] + s * 4, a[1] - 12.4, 8.4)], [1, .8], 5) for s in (-1, 1)]; [blob(m, 'pine', (a[0] + s * 7.8, a[1] + 4, 5), 4, 11, 5, 7, 4) for s in (-1, 1)]
    pot(m, b, 10.8, 10, 'copper', False, 0, arm=False); m.lathe('hide', [(9.8, 6.4), (.01, 7)], 12, c=b, caps=False); [m.lathe(q, [(.01, 0), (1.7, .8), (.01, 1.5)], 6, c=(b[0] + x, b[1] + y, 6.6), caps=False) for x, y, q in ((3, 2, 'ember'), (-4, 3, 'fleece'), (0, -5, 'ember'), (5, -3, 'leaf'), (-3, -3, 'ember'))]
    board(m, c); loaf(m, (c[0], c[1], 1.5), 22, 12, 9, 80, 'hide', 4); bowl(m, d, 11.4, 6.6, WHITE, None, n=14); [carrot(m, (d[0] + (i % 3 - 1) * 3, d[1] + (i - 2) * 2, 3.4 + i % 2), 70 + 24 * i, 8) for i in range(5)]
def baked(f):
    "What came out of the oven, with something round it that is easy to point at."
    def g(m): f(m); m.hull([(x, y, z) for x in (-13, 13) for y in (-10, 10) for z in (0, 15)])
    g.__name__, g.__doc__ = f.__name__, f.__doc__; return prop(floor=0, hav='wood')(g)
@baked
def kbake0(m): "Two loaves."; m.lathe('linen', [(12, 0), (12.4, .4), (.01, .7)], 12, caps=False); loaf(m, (-3, -3, .6), 17, 9, 7.4, 12); loaf(m, (4, 5, .6), 16, 8.4, 7, -8)
@baked
def kbake1(m):
    "Three sweetrolls on a plate."
    m.lathe(WHITE, [(7, 0), (11.6, 1.4), (12, 2), (.01, 1)], 15, caps=False)
    for x, y in ((-5, -3), (5, -3), (0, 5)): m.lathe('pine', [(3.6, 1), (4.6, 4), (4.7, 6), (2.8, 7.4), (.01, 6)], 11, c=(x, y, .6), caps=False); m.lathe('fleece', [(4.9, 5), (4.6, 7), (2.8, 8), (.01, 6.6)], 11, c=(x, y, .6), caps=False); [m.lathe('fleece', [(.01, -1.6), (.9, 0), (1., 1.6)], 5, c=(x + math.cos(a) * 4.3, y + math.sin(a) * 4.3, 5.5), caps=False) for a in np.arange(4) * TAU / 4 + x]
@baked
def kbake2(m): "An apple pie."; pie(m, (0, 0, 0), 9.6, 'copper', 'red')
@baked
def kbake3(m): "Honey nut treats, on a stick."; m.lathe(WHITE, [(6, 0), (10.6, 1.4), (11, 2), (.01, 1)], 15, caps=False); [(m.tube('birch', [(-9, y, 2.4 + i % 2), (11, y, 3.2)], .4, 4), [m.lathe('amber', [(.01, -2), (2.1, -.8), (2.1, .8), (.01, 2)], 7, c=(-5 + j * 4, y, 3.2 + i % 2), caps=False) for j in range(3)]) for i, y in enumerate((-4.4, 0, 4.4))]
@baked
def kbake4(m): "Potatoes, baked in the ash end."; bowl(m, (0, 0, 0), 10, 6.4, WHITE, None); [blob(m, 'timber' if i % 2 else 'hide', (math.cos(i * 1.6) * 4.6 * (i > 0), math.sin(i * 1.6) * 4.6 * (i > 0), 2.8 + 2 * (i == 0)), 7.4, 5.4, 4.6, 8, 4, 40 * i) for i in range(5)]


OWN = [n for n in REG if n not in _B]
