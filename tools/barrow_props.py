"""What the dungeon under the castle is made of, in the four states it goes through while he keeps it. Front +y, back at y=0."""
import math
import numpy as np
import meshlib as M, castle_props as CP, place_props as PP
from meshlib import Mesh, rotx, roty, rotz
from props import prop, R as REG
from house_props import rng, I3
from castle_props import bx, box, beam, cut, rect, chain, candle_, drift_, icicles_, lightline, shard, green, sword_, shield_, axe_
from place_props import spark, ball, petals
from wonders import hit

_B = set(REG); TAU = 2 * math.pi


def knot(m, mat, w, z, y, a=5.5, r=1.5, n=None):
    "Two cords wound round each other along a wall: every band of carving down here is made of it."
    n = n or max(2, round(w / 30)); X = np.linspace(-w / 2, w / 2, n * 6 + 1)
    for s in (-1, 1): m.tube(mat, [(x, y + s * .7 * math.cos(TAU * (x + w / 2) / w * n), z + s * a * math.sin(math.pi * (x + w / 2) / w * n)) for x in X], r, 5)
def kerb(m, mat, w, d, z, h, b=1.2): m.box(mat, (0, d / 2, z + h / 2), (w, d, h), b)


# ---------------------------------------------------------------- the shelves the old ones lie on
ROW = 78.
def loculi_(m, w=168, rows=3):
    "Shelves cut for the household of a jarl: rows of deep places between carved posts, 40 deep, 78 to a row, with a gable of stone on top."
    H = rows * ROW + 14; k = max(1, round(w / 90)); m.quad('blocks', [(w / 2 - 4, .8, 0), (-w / 2 + 4, .8, 0), (-w / 2 + 4, .8, H), (w / 2 - 4, .8, H)])
    for i in range(rows + 1): z = 14 + i * ROW; m.box('dressed', (0, 20, z - 5), (w - 8, 40, 10), 1.6); i and i < rows and m.box('trim', (0, 40.4, z - 5), (w - 26, 2.4, 6), .7)
    for i in range(k + 1): x = -w / 2 + 7 + (w - 14) * i / k; m.box('dressed', (x, 21, H / 2), (13, 42, H), 1.6); m.box('trim', (x, 23, 7), (18, 46, 14), 1.6); knot_v(m, x, 42.6, 20, H - 12)
    m.box('trim', (0, 22, H + 5), (w + 8, 48, 12), 2); knot(m, 'trim', w - 6, H + 21, 34, 6.5, 1.8); m.box('dressed', (0, 16, H + 21), (w, 32, 22), 1.5); m.box('trim', (0, 20, H + 36), (w + 10, 44, 9), 2); m.col = [bx((0, 21, H / 2 + 14), (w / 2, 21, H / 2 + 14))]
def knot_v(m, x, y, z0, z1): t = Mesh(); knot(t, 'trim', z1 - z0, 0, 0, 3.4, 1.0); m.add(t, (x, y, (z0 + z1) / 2), R=roty(90), collide=False)
def jar(m, c, h, k, mat='dressed', lid=True, R=None):
    r = h * .34; t = Mesh(); t.lathe(mat, [(r * .55, 0), (r * .95, h * .25), (r, h * .5), (r * .72, h * .78), (r * .45, h * .86), (r * .55, h * .92)] if k % 2 else [(r * .7, 0), (r * .8, h * .1), (r * .74, h * .6), (r * .92, h * .8), (r * .6, h * .92)], 12)
    if lid: t.lathe('trim', [(r * .62, h * .92), (r * .5, h * .98), (r * .12, h * 1.02), (r * .16, h * 1.09), (.01, h * 1.1)], 10)
    m.add(t, c, R=I3 if R is None else R, collide=False)
def bundle(m, x, z, l, g, mat='linen'):
    "Somebody's things, folded in linen and tied: a cloak, a good shirt, a pair of boots."
    m.box(mat, (x, 20, z + 5), (l, 25, 10), 3); m.box(mat, (x + g.uniform(-2, 2), 20, z + 12), (l * .84, 22, 5), 2); [m.box('ember', (x + u * l * .3, 20, z + 8), (1.6, 26, 14.6), .5) for u in (-1, 1)]
def loculi_in_(m, w=168, rows=3, seed=1, st='old'):
    "What lies in them. old: broken jars, dust and snow. clean: swept, mended, folded. fine: with gold on it, and lights."
    g = rng(seed); k = max(1, round(w / 90)); cw = (w - 14) / k
    for i in range(rows):
        for j in range(k):
            z = 14 + i * ROW; x = -w / 2 + 7 + cw * (j + .5); q = int(g.integers(0, 4))
            if st == 'old':
                for _ in range(3): e = g.uniform(-.34, .34) * cw; hh = g.uniform(17, 30); jar(m, (x + e, 20 + g.uniform(-6, 6), z + 6), hh, q, 'dressed', False, rotz(g.uniform(0, 360)) @ rotx(-86)) if g.random() < .5 else [m.add(shard(g, g.uniform(3, 6), 'dressed', .4), (x + e + g.uniform(-9, 9), 20 + g.uniform(-9, 9), z + 1.5), collide=False) for _ in range(4)]
                if i < 2 and g.random() < .7: drift_(m, cw * .9, 38, g.uniform(8, 17), (x, 2, z), seed + i * 7 + j)
                if i and g.random() < .8: icicles_(m, cw * .7, 22, 7, (x, 37, z - 10), seed + i + 3 * j)
                web(m, (x - cw / 2 + 6, 36, z + ROW - 12), (1, 0, 0), (0, 0, -1), g.uniform(20, 34), seed + i * 5 + j)
            else:
                fine = st == 'fine'; jm = 'gold' if fine and q == 0 else 'dressed'
                if q in (0, 1): [jar(m, (x + e * cw * .28, 20, z), hh, q + a, jm if a == 1 else 'dressed') for a, (e, hh) in enumerate(((-1, 34), (0, 46), (1, 30)))]
                elif q == 2: bundle(m, x, z, cw * .62, g, 'linen' if not fine else ('damask_r1', 'linen', 'damask_r3')[(i + j) % 3])
                else: jar(m, (x - cw * .27, 19, z), 40, i, 'dressed'); m.add(REG['book'](), (x + cw * .1, 22, z + .5), rot=20, scale=1.1, collide=False); m.add(REG['book'](), (x + cw * .1, 22, z + 4.6), rot=-14, scale=1., collide=False)
                if fine: [candle_(m, (x + e, 33 + g.uniform(-2, 2), z), g.uniform(1.8, 2.6), g.uniform(5, 13), int(g.integers(0, 99))) for e in (cw * .40, -cw * .06, -cw * .41)[:2 + (i + j) % 2]]


def web(m, c, u, v, r, seed):
    "A cobweb in the corner between two directions."
    g = rng(seed); c, u, v = (np.array(q, float) for q in (c, u, v)); n = 6; A = [(math.pi / 2) * i / (n - 1) for i in range(n)]; L = [r * g.uniform(.75, 1.1) for _ in A]; at = lambda i, t: c + (u * math.cos(A[i]) + v * math.sin(A[i])) * L[i] * t; w = .16
    def line(a, b): d = b - a; q = np.cross(d, np.cross(u, v)); q = q / max(np.linalg.norm(q), 1e-6) * w; m.quad('starch', [a - q, b - q, b + q, a + q], two=True)
    for i in range(n): line(c, at(i, 1.))
    for t in (.28, .46, .63, .8, .94):
        for i in range(n - 1): a, b = at(i, t), at(i + 1, t); k = (a + b) / 2 * .93 + c * .07; line(a, k); line(k, b)


# ---------------------------------------------------------------- stone coffins, foot towards the room
def coffin_(m, st='whole', seed=1):
    "104 wide, 214 long, 84 high with its lid. broken: the lid has slid and cracked. whole: closed, a sword carved on it. gilt: the same, with gold in the carving."
    g = rng(seed); L, W, H = 206., 92., 58.; m.box('trim', (0, 107, 5), (W + 12, L + 8, 10), 2)
    for x in (-W / 2 + 5, W / 2 - 5): m.box('dressed', (x, 107, 10 + H / 2), (10, L, H), 1.2)
    for y in (107 - L / 2 + 5, 107 + L / 2 - 5): m.box('dressed', (0, y, 10 + H / 2), (W, 10, H), 1.2)
    m.box('rough', (0, 107, 16), (W - 18, L - 18, 5)); G = 'gold' if st == 'gilt' else 'trim'; t = Mesh(); knot(t, G, W - 10, 0, 0, 6.5, 1.6); m.add(t, (0, 107 + L / 2 + .6, 40), collide=False)
    for s in (-1, 1): t = Mesh(); knot(t, 'trim', L - 14, 0, 0, 6.5, 1.6); m.add(t, (s * (W / 2 + .6), 107, 40), R=rotz(90), collide=False)
    def lid(y0, y1):
        t = Mesh(); y, l = (y0 + y1) / 2, y1 - y0; t.box('trim', (0, y, 4), (W + 10, l, 8), 2); t.box('dressed', (0, y, 11), (W - 4, l - (6 if st != 'broken' else 0), 7), 2.5); q = Mesh(); return t
    if st == 'broken':
        a = lid(-L / 2, 14); m.add(a, (7, 107, 68), R=rotz(5), collide=False); b = lid(18, L / 2); m.add(b, (34, 128, 44), R=rotz(-13) @ roty(34), collide=False); drift_(m, 80, 90, 30, (-4, 168, 20), seed, half=False); drift_(m, 170, 120, 24, (0, 190, 0), seed + 1, half=False)
        [m.add(shard(g, g.uniform(4, 9), 'dressed', .5), (g.uniform(30, 74), g.uniform(120, 226), 3), collide=False) for _ in range(7)]
    else:
        m.add(lid(-L / 2, L / 2), (0, 107, 68), collide=False); t = Mesh(); cut(t, G, [(-3.4, 0), (3.4, 0), (3, 104), (0, 120), (-3, 104)], 2.4, dull=1); box(t, G, (0, 0, -3), (30, 3.4, 5), 1); box(t, G, (0, 0, -15), (4, 3, 20), 1); t.lathe(G, [(1, 0), (4, 1), (4, 3), (.01, 4)], 10, c=(0, 0, -29)); m.add(t, (0, 172, 83.4), R=rotx(90), collide=False)
        for s in (-1, 1): q = Mesh(); knot(q, G, L - 30, 0, 0, 4.4, 1.2); m.add(q, (s * (W / 2 - 11), 107, 83.6), R=rotz(90) @ rotx(-90), collide=False)
    m.col = [bx((0, 107, 42), (W / 2 + 6, L / 2 + 4, 42))]
def gravegifts_(m, seed=1):
    "Left on a lid by somebody who comes by: green, a bowl, three candles. Stands at z=0."
    g = rng(seed); green(m, (-24, 0, 2), 11, 9, seed, 34, False, 'moss', 5); m.lathe('dressed', [(3, 0), (7, 2), (9, 6), (8, 6), (5, 2.4)], 14, c=(2, 3, 0)); [ball(m, 'red', (2 + math.cos(a) * 3.4, 3 + math.sin(a) * 3.4, 5.6), 2.5, 7) for a in np.arange(4) * TAU / 4]
    for x, y, h in ((20, -4, 13), (26, 5, 9), (32, -3, 6)): candle_(m, (x, y, 0), 2.6, h * g.uniform(.8, 1.1), int(x) + seed)


# ---------------------------------------------------------------- pictures cut in stone
def relief_(m, k=0, gilt=False, w=190, h=230):
    "A carved slab in a frame, 12 deep. 0 a ship on the sea, 1 the great tree, 2 the mountain with two moons, 3 shields and spears."
    G = 'gold' if gilt else 'trim'; m.box('dressed', (0, 3, h / 2), (w - 8, 6, h - 8), .6); [m.box('trim', (s * (w / 2 - 7), 6, h / 2), (14, 12, h), 1.6) for s in (-1, 1)]; [m.box('trim', (0, 6, z), (w, 13, 14), 1.6) for z in (7, h - 7)]; knot(m, G, w - 34, h - 24, 7.2, 5, 1.3); knot(m, G, w - 34, 24, 7.2, 5, 1.3)
    c = lambda P, t=4., mat='dressed', y=6.: cut(m, mat, P, t, (0, y, 0), dull=1)
    tube = lambda P, r, mat='dressed': m.tube(mat, [(x, 6.6, z) for x, z in P], r, 6)
    if k == 0:
        for i, z in enumerate((44, 56, 68)): tube([(x, z + 5 * math.sin(x * .13 + i * 2)) for x in np.linspace(-w / 2 + 20, w / 2 - 20, 26)], 2.2)
        c([(-62, 96), (-50, 80), (46, 80), (66, 98), (72, 126), (64, 128), (54, 104), (-46, 102), (-66, 124), (-72, 120)], 7); m.box('dressed', (0, 7, 136), (4, 5, 74)); c([(-40, 122), (40, 122), (46, 142), (42, 168), (-42, 168), (-46, 142)], 5, G); [ball(m, G, (x, 9, 98), 5.6, 9) for x in range(-40, 50, 16)]
    elif k == 1:
        c([(-9, 42), (9, 42), (7, 100), (12, 124), (-12, 124), (-7, 100)], 7); g = rng(8)
        for s in (-1, 1):
            for a, l in ((.15, 62), (.55, 70), (.95, 74), (1.3, 60)): P = [(s * 5 * (1 - t) + s * math.cos(a) * l * t * (1 - .2 * t), 112 + math.sin(a) * l * t + 9 * math.sin(t * 3) * (1 - a)) for t in np.linspace(0, 1, 7)]; tube(P, [3.6 - 2.4 * t for t in np.linspace(0, 1, 7)]); [ball(m, G if (i + int(a * 9)) % 2 else 'dressed', (x + g.uniform(-5, 5), 8, z + g.uniform(-4, 7)), 4.4, 7) for i, (x, z) in enumerate(P[2:])]
            [tube([(s * 6, 48), (s * (18 + 12 * j), 44 - j), (s * (30 + 17 * j), 38 + 3 * j)], 2.4) for j in range(3)]
    elif k == 2:
        c([(-82, 40), (-50, 98), (-36, 86), (0, 160), (26, 108), (40, 122), (82, 40)], 6); c([(-14, 132), (0, 160), (12, 136), (6, 128), (0, 136), (-6, 126)], 9, G); [m.lathe(mat, [(r, 0), (r * .9, 3), (.01, 4)], 20, c=(x, 6, z), R=rotx(-90)) for x, z, r, mat in ((-48, 164, 19, G), (46, 176, 11, 'dressed'))]; [ball(m, G, (x, 7, z), 2, 6) for x, z in ((-72, 130), (-20, 184), (18, 178), (66, 142), (70, 188), (-74, 188))]
    else:
        for s in (-1, 1): R = roty(s * 24); t = Mesh(); t.box('dressed', (0, 7, 0), (5, 5, 176), 1); cut(t, G, [(-7, 0), (0, 26), (7, 0), (0, -5)], 4, (0, 7, 88), dull=1); m.add(t, (0, 0, 112), R=R, collide=False)
        for x, z, r in ((0, 114, 40), (-54, 78, 24), (54, 78, 24)): m.lathe('dressed', [(r, 0), (r * .94, 4), (r * .3, 7), (.01, 8)], 26, c=(x, 6, z), R=rotx(-90)); m.lathe(G, [(r * .3, 6), (r * .24, 11), (.01, 13)], 14, c=(x, 6, z), R=rotx(-90)); [m.box(G, (x + math.cos(a) * r * .62, 12, z + math.sin(a) * r * .62), (r * .5, 2.4, 4), .6, R=roty(-math.degrees(a))) for a in np.arange(4) * TAU / 4]
def reliefice_(m, w=190, seed=1): "Ice that has run down a carving. Hung from z=0."; icicles_(m, w * .9, 120, 13, (0, 10, 0), seed); icicles_(m, w * .5, 60, 8, (w * .1, 15, -2), seed + 1)


# ---------------------------------------------------------------- the ship
def shell(x):
    "Half the width of the hull at the rail, the height of the keel, the height of the rail, x along it from -1 to 1."
    e = abs(x) ** 2.3; return 62 * (1 - e) ** .72 + 2.5, 8 + 58 * abs(x) ** 4.2, 74 + 92 * abs(x) ** 3.2
def strakes(m, mat, gone=lambda i, j: False, L=280., n=26, k=7):
    P = lambda i, j: (lambda x, a: (x * L, *(lambda hw, z0, z1: (hw * math.sin(a * math.pi / 2) ** .8, z0 + (z1 - z0) * (1 - math.cos(a * math.pi / 2)) ** .9))(*shell(x))))(-1 + 2 * i / n, j / k)
    T = []; I = []
    for j in range(k):
        for i in range(n):
            if gone(i, j): continue
            a, b, c, d = (np.array(P(*q)) for q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))); o = np.array([0, 1.6, .3]); a, b = a + o, b + o   # each board laps over the one under it
            for s in (1, -1): f = np.array([1, s, 1]); q = [a * f, b * f, c * f, d * f]; q = q if s < 0 else q[::-1]; T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; t = [p - np.array([0, s * 3., -.5]) for p in q][::-1]; I += [[t[0], t[1], t[2]], [t[0], t[2], t[3]]]
    m.tris(mat, np.array(T)); m.tris('oakdark', np.array(I)); return P
def prow(m, s, L, mat, G, head=True):
    P = [(s * (L - 8), 0, 60), (s * (L + 12), 0, 118), (s * (L + 18), 0, 166), (s * (L + 6), 0, 208), (s * (L - 14), 0, 228), (s * (L - 30), 0, 222), (s * (L - 32), 0, 206)]; m.tube(mat, P, [8, 8.6, 8, 7.4, 7, 6, 3.4], 9)
    if head: [m.tube(G, [(s * (L - 22), y, 230), (s * (L - 6), y * 2.4, 244), (s * (L + 8), y * 3, 242)], [2.6, 1.8, .4], 6) for y in (-3, 3)]; [ball(m, G, (s * (L - 26), y, 225), 2.2, 7) for y in (-5.4, 5.4)]; [m.lathe(G, [(9.4, 0), (10, 2), (9.4, 4)], 12, c=(s * (L + 13), 0, z), caps=False) for z in (128, 142, 156)]
def longship_(m, st='ruin'):
    "The ship they meant to bury him in and never did: 600 long, along x. ruin: a wreck in the snow. mend: on trestles, half its boards new. fine: whole, on a cradle, shields along the rail. loft: the same with nothing under it."
    g = rng(12); L = 280.; t = Mesh(); up = dict(ruin=-6, mend=34, fine=30, loft=74)[st]
    if st == 'ruin':
        hole = {(i, j) for i in range(26) for j in range(7) if (j >= 4 and 8 < i < 19 and g.random() < .75) or g.random() < .14 or (i > 20 and j > 2)}; strakes(t, 'drift', lambda i, j: (i, j) in hole); prow(t, -1, L, 'drift', 'drift')
        for x in np.linspace(-.8, .8, 11): hw, z0, z1 = shell(x); t.tube('oakdark', [(x * L, hw * math.sin(a) ** .8 - 4, z0 + (z1 - z0) * (1 - math.cos(a)) ** .9 + 3) if a >= 0 else (x * L, -hw * math.sin(-a) ** .8 + 4, z0 + (z1 - z0) * (1 - math.cos(a)) ** .9 + 3) for a in np.linspace(-1.3 if x < .3 else -.7, 1.4, 9)], 2.6, 5)
        m.add(t, (0, 0, up), R=rotx(7), collide=False); drift_(m, 520, 210, 58, (-30, 20, 0), 4, half=False); drift_(m, 330, 90, 40, (-60, 0, 26), 6, half=False); m.tube('drift', [(60, 10, 40), (150, -96, 12), (196, -150, 6)], 7, 8)
        for i in range(9): beam(m, 'drift', (g.uniform(-240, 260), g.uniform(-140, 130), 3), (g.uniform(-240, 260), g.uniform(-140, 130), 5), 13, 2.4, .4) if i < 5 else m.add(shard(g, g.uniform(6, 12), 'dressed'), (g.uniform(-270, 270), g.uniform(-130, 130), 4), collide=False)
    else:
        new = {(i, j) for i in range(26) for j in range(7) if g.random() < .42}
        if st == 'mend': strakes(t, 'oak', lambda i, j: (i, j) not in new or (j > 4 and 11 < i < 17)); strakes(t, 'drift', lambda i, j: (i, j) in new)
        else: strakes(t, 'oak', lambda i, j: False)
        G = 'gold' if st != 'mend' else 'drift'; prow(t, -1, L, 'oakdark' if st != 'mend' else 'drift', G); st != 'mend' and prow(t, 1, L, 'oakdark', G, False)
        for s in (-1, 1): t.tube('oakdark', [(x * L, s * (shell(x)[0] + 1), shell(x)[2] + 1) for x in np.linspace(-.985, .985, 25)], 3.4, 7); st != 'mend' and t.tube('gold', [(x * L, s * (shell(x)[0] + 3), shell(x)[2] - 8) for x in np.linspace(-.97, .97, 25)], 1.1, 5)
        for x in np.linspace(-.72, .72, 7): hw, _, z1 = shell(x); t.box('oak', (x * L, 0, z1 - 26), (13, hw * 1.72, 4), .8)
        if st != 'mend':
            for i, x in enumerate(np.linspace(-.7, .7, 9)):
                for s in (-1, 1): hw, _, z1 = shell(x); shield_(t, (x * L, s * (hw + 5), z1 - 6), 17, ('red', 'sea', 'ember', 'green')[(i + (s > 0)) % 4], ('gold', 'iron')[i % 2], R=rotz(0 if s > 0 else 180))
            t.tube('oakdark', [(0, 0, 20), (0, 0, 330)], [7, 4.6], 10); t.tube('oakdark', [(-124, 0, 286), (124, 0, 286)], 4, 8); t.lathe('gold', [(5, 0), (8, 4), (8, 8), (3, 14), (.01, 20)], 12, c=(0, 0, 328)); [t.tube('linen', [(0, 0, 316), (s * (L - 24), 0, 170)], .8, 4) for s in (-1, 1)]; [t.tube('linen', [(x, 0, 286), (x * .5, y, 78)], .7, 4) for x in (-110, 110) for y in (-46, 46)]
            for i in range(9): x = -112 + i * 28; t.lathe('red' if i % 2 else 'linen', [(6, -14.4), (8.6, -8), (9.4, 0), (8.6, 8), (6, 14.4)], 9, c=(x, 0, 274), R=roty(90))
        m.add(t, (0, 0, up), collide=False)
        if st in ('mend', 'fine'):
            for x in (-150, 0, 150):
                hw = shell(x / L)[0]
                if st == 'mend': [beam(m, 'timber', (x + a, s * 74, 0), (x - a * .3, s * 26, 58), 9, 9, .6) for s in (-1, 1) for a in (-14, 14)]; m.box('timber', (x, 0, 40), (12, 130, 9), .8)
                else: m.box('dressed', (x, 0, 9), (52, 132, 18), 2); m.box('dressed', (x, 0, 27), (36, 104, 20), 2); [m.box('trim', (x, s * 48, 44), (32, 18, 26), 2) for s in (-1, 1)]
        if st == 'mend': m.tube('oak', [(60, 74, 0), (48, 58, 150)], 2.4, 6); m.tube('oak', [(86, 74, 0), (74, 58, 150)], 2.4, 6); [m.tube('oak', [(60 - 12 * k, 74 - 16 * k, 150 * k), (86 - 12 * k, 74 - 16 * k, 150 * k)], 1.6, 5) for k in np.linspace(.08, .95, 9)]
        if st == 'loft': m.box('dressed', (0, 0, 5), (420, 132, 10), 3); m.box('dressed', (0, 0, 14), (380, 100, 9), 2.4); [(lambda q: m.add(q, (0, s * 50.6, 14.5), R=rotz(0 if s > 0 else 180), collide=False))((lambda q: (knot(q, 'gold', 360, 0, 0, 2.8, .9), q)[1])(Mesh())) for s in (-1, 1)]
    m.col = [bx((0, 0, 60), (250, 62, 60))]
def shiplights(m):
    "Under the ship that floats, and along it: cold light coming up out of the stone, and slow bright dust."
    g = rng(3); lightline(m, [(190 * math.cos(a), 50 * math.sin(a), 19.4) for a in np.linspace(0, TAU, 41)[:-1]], 9, True)
    for i in range(30): spark(m, 'cool' if i % 3 else 'star', (g.uniform(-230, 230), g.uniform(-58, 58), g.uniform(24, 88)), (g.uniform(-1, 1), 1, .2), g.uniform(3, 9))
    for x in np.linspace(-.66, .66, 7): spark(m, 'warm', (x * 280, 0, shell(x)[2] + 96), (0, 1, .15), 34)
def shiplamps(m):
    "Small lanterns along the middle of the ship."
    for i, x in enumerate(np.linspace(-.66, .66, 7)): z = shell(x)[2] + 74 - 26 + 4; candle_(m, (x * 280, 0, z), 2.6, 9 + i % 3 * 2, i)


# ---------------------------------------------------------------- the wall of words nobody can read any more
def glyph(g, x, z, s):
    "Three or four strokes, as if somebody had dragged a claw through the stone."
    out = [((x - .1 * s, z + .5 * s), (x + .06 * s, z - .5 * s))]; k = int(g.integers(1, 5))
    for i in range(k): a = g.uniform(-.4, .4) * s; q = g.choice((-1, 1)); out.append(((x, z + a), (x + q * g.uniform(.2, .42) * s, z + a + g.uniform(-.34, .34) * s)))
    return out
def signs(w=560, h=230):
    g = rng(41); out = []
    for r in range(6):
        z = 74 + r * 36; x = -w / 2 + 16
        while x < w / 2 - 12: out += [(p, q, r) for p, q in glyph(g, x, z, 27)] if g.random() < .88 else []; x += g.uniform(21, 29)
    return out
_bend = lambda x: 74 * (x / 330) ** 2
def glyphwall(m):
    "A wall that curves forward at its ends, 660 wide and 380 high, written all over. Two stone birds of prey lean out over it."
    n = 14; X = np.linspace(-330, 330, n + 1); prof = [(30, 0), (30, 16), (22, 22), (18, 40), (14, 46), (14, 300), (20, 308), (34, 322), (38, 340), (30, 356), (12, 372), (0, 380)]
    P = np.array([[(x, y + _bend(x), z) for y, z in prof] for x in X])
    for i in range(n): m.tris('dressed', np.array([t for k in range(len(prof) - 1) for t in ((P[i + 1, k], P[i, k], P[i, k + 1]), (P[i + 1, k], P[i, k + 1], P[i + 1, k + 1]))]))
    [m.box('trim', (s * 334, _bend(330) / 2 + 22, 190), (30, _bend(330) + 60, 384), 4) for s in (-1, 1)]
    for a, b, _ in signs(): d = np.array([b[0] - a[0], b[1] - a[1]]); l = np.linalg.norm(d); x, z = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; y = 14.5 + _bend(x); k = math.degrees(math.atan2(d[0], -d[1])); m.box('soot' if 'soot' in M.MATS else 'char', (x, y, z), (3.2, 1.2, l), .3, R=rotz(math.degrees(math.atan(148 * x / 330 ** 2))) @ roty(-k))
    for x0, x1 in ((-330, 0), (0, 330)): t = Mesh(); knot(t, 'trim', 318, 0, 0, 7, 2); m.add(t, ((x0 + x1) / 2, 38 + _bend((x0 + x1) / 2) + 8, 332), R=rotz(math.degrees(math.atan2(_bend(x1) - _bend(x0), x1 - x0))), collide=False)
    for s in (-1, 1):
        t = Mesh(); t.tube('dressed', [(0, 0, 0), (0, 14, 40), (0, 34, 66), (0, 58, 70)], [26, 24, 18, 13], 10); t.tube('trim', [(0, 62, 72), (0, 78, 66), (0, 84, 52)], [10, 6, 1], 8); [ball(t, 'jet', (q * 9, 66, 78), 2.6, 7) for q in (-1, 1)]
        for q in (-1, 1):
            for j in range(6): t.tube('dressed', [(q * 16, 4 + j * 3, 44 - j * 3), (q * (44 + j * 5), 0 + j * 2, 20 - j * 12), (q * (50 + j * 6), 2, -24 - j * 17)], [7, 7.4, 1.4], 6)
        m.add(t, (s * 214, 20 + _bend(214), 372), collide=False)
    m.col = [bx((x, _bend(x) / 2 + 16, 190), (62, _bend(x) / 2 + 18, 190)) for x in (-270, -160, -54, 54, 160, 270)]
def glyphlight(m):
    "The writing, awake."
    for a, b, r in signs():
        d = np.array([b[0] - a[0], b[1] - a[1]]); l = np.linalg.norm(d); n = np.array([-d[1], d[0]]) / l * 4.4; y = lambda x: 16.6 + _bend(x); f = lambda p, s: (p[0] + n[0] * s, y(p[0]), p[1] + n[1] * s); q = [f(a, -1), f(b, -1), f(b, 1), f(a, 1)]; m.quad('floorlight', q, uv=((0, 1), (.4, 1), (.4, 0), (0, 0)), two=True)
    g = rng(6)
    for _ in range(26): x = g.uniform(-300, 300); spark(m, ('star', 'cool', 'motes')[_ % 3], (x, 30 + _bend(x) + g.uniform(0, 50), g.uniform(60, 330)), (0, 1, 0), g.uniform(3, 10))


# ---------------------------------------------------------------- fire, cold and warm
def firebowl_(m, st='cold'):
    "An iron bowl on a carved stone foot, 112 high. cold: snow in it. lit: coals and flame. blue: a light that burns nothing."
    m.box('trim', (0, 0, 5), (44, 44, 10), 1.6); m.lathe('dressed', [(17, 10), (17, 15), (12, 20), (10.6, 50), (12, 74), (17, 82), (20, 86)], 12)
    for i in range(8): a = i * TAU / 8; m.tube('trim', [(math.cos(a) * 11.6, math.sin(a) * 11.6, 22), (math.cos(a + .8) * 11.4, math.sin(a + .8) * 11.4, 48), (math.cos(a + 1.6) * 12.6, math.sin(a + 1.6) * 12.6, 74)], 1.2, 5)
    m.lathe('iron', [(.01, 86), (12, 88), (24, 97), (29, 111), (31, 112), (31, 108), (27, 98), (14, 84.5), (.01, 83)], 20); [m.lathe('iron' if st == 'cold' else 'gold', [(1.2, 0), (3.4, 1.4), (.01, 4)], 7, c=(math.cos(a) * 29, math.sin(a) * 29, 107), R=rotz(math.degrees(a) - 90) @ rotx(-90)) for a in np.arange(8) * TAU / 8]
    if st == 'cold': drift_(m, 56, 56, 12, (0, 0, 101), 5, half=False); m.lathe('coal', [(24, 98), (24, 100), (.01, 103)], 12)
    else: g = rng(4); m.lathe('coal', [(26, 100), (18, 106), (.01, 110)], 14); [m.add(shard(g, g.uniform(3, 5), 'coal'), (math.cos(a) * r, math.sin(a) * r, 106 + (18 - r) * .3), collide=False) for a, r in zip(g.uniform(0, TAU, 16), g.uniform(2, 20, 16))]
    if st == 'lit':
        for i in range(7): a = i * TAU / 6; r = 0 if i == 6 else 12; CP.tongue(m, (math.cos(a) * r, math.sin(a) * r, 108), 3.6 if i == 6 else 2.5)
    m.col = [bx((0, 0, 56), (22, 22, 56))]
def bluefire(m):
    "What stands in the bowl when nobody lights it: a tall pale flame that moves no more than breath."
    g = rng(2)
    for i in range(3): spark(m, 'cool', (0, 0, 128 + i * 15), (math.cos(i), math.sin(i), 0), 62 - i * 14)
    for i in range(9): spark(m, 'star' if i % 2 else 'motes', (g.uniform(-22, 22), g.uniform(-22, 22), g.uniform(120, 190)), (g.uniform(-1, 1), g.uniform(-1, 1), 0), g.uniform(4, 9))
def gravecandles_(m, n=11, seed=1, w=110, d=36):
    "Years of candles, one set in the wax of another, on the floor along a wall."
    g = rng(seed); P = []
    for _ in range(300):
        q = (g.uniform(-w / 2, w / 2), g.uniform(6, d))
        if all(math.dist(p, q) > 7.4 for p in P): P.append(q)
        if len(P) == n: break
    for i, (x, y) in enumerate(P): h = g.uniform(5, 24) * (1.2 - y / d * .6); m.lathe('wax', [(g.uniform(5, 8), 0), (4, 1.2), (2.8, 2)], 9, c=(x, y, 0)); candle_(m, (x, y, 0), g.uniform(2.1, 3.2), h, i + seed)
    hit(m, -w / 2, w / 2, 2, d, 0, 16)
def incense(m):
    "A brass bowl on three legs with a thin blue thread of smoke."
    for i in range(3): a = i * TAU / 3; m.tube('gold', [(math.cos(a) * 17, math.sin(a) * 17, 0), (math.cos(a) * 9, math.sin(a) * 9, 34), (math.cos(a) * 12, math.sin(a) * 12, 62)], 1.5, 6)
    m.lathe('gold', [(5, 56), (12, 60), (14, 68), (12, 69), (.01, 65)], 16); m.lathe('gold', [(12, 69), (10, 76), (4, 82), (2, 88), (.01, 89)], 14); m.col = [bx((0, 0, 44), (13, 13, 44))]


# ---------------------------------------------------------------- what the cold and the years have done
def icestal_(m, h=150, n=7, seed=1):
    "Ice that has grown up from the floor."
    g = rng(seed)
    for i in range(n): a, r = g.uniform(0, TAU), (0 if i == 0 else g.uniform(14, 40)); H = h * (1 if i == 0 else g.uniform(.2, .65)); w = H * .1 + 5; m.lathe('ice', [(w * 1.6, 0), (w, H * .12), (w * .8, H * .4), (w * .62, H * .45), (w * .5, H * .75), (w * .24, H * .93), (.01, H)], 9, c=(math.cos(a) * r, math.sin(a) * r, 0))
    drift_(m, 110, 110, 12, (0, 0, 0), seed, half=False); m.col = [bx((0, 0, h * .35), (24, 24, h * .35))]
def roots_(m, w=200, l=260, seed=1, n=9):
    "Roots that found a way in between the stones. Hung from z=0, along the wall."
    g = rng(seed)
    for i in range(n):
        x = g.uniform(-w / 2, w / 2); L = l * g.uniform(.35, 1); P = [(x, 3, 0)]; y = 3.
        for k in range(7): x += g.uniform(-13, 13); y = min(22, max(3, y + g.uniform(-4, 6))); P.append((x, y, -L * (k + 1) / 7))
        r = g.uniform(1.8, 4.2); m.tube('timber', P, [r * (1 - .86 * k / 7) for k in range(8)], 5)
        for k in (2, 4, 5): q = np.array(P[k]); s = g.choice((-1, 1)); m.tube('timber', [q, q + [s * 11, 3, -18], q + [s * 16, 5, -44]], [r * .5, r * .34, .3], 4)
def rootflowers_(m, w=200, l=260, seed=1):
    "And what grows on them once it is warm: small pale bells."
    g = rng(seed + 9)
    for _ in range(26): x, z = g.uniform(-w / 2, w / 2), -g.uniform(20, l * .8); petals(m, ('starch', 'sea', 'starch')[_ % 3], (x, 16 + g.uniform(-5, 7), z), g.uniform(3, 5.4), (g.uniform(-.5, .5), 1, -.4), 5)
def litter_(m, w=300, l=420, seed=1, snow=.5):
    "What nobody has swept: gravel, splinters, leaves, thin snow. Nothing high enough to trip over."
    g = rng(seed)
    for _ in range(int(w * l / 2600)): m.add(shard(g, g.uniform(1.2, 3.4), 'dressed' if g.random() < .7 else 'drift', .5), (g.uniform(-w / 2, w / 2), g.uniform(-l / 2, l / 2), .7), collide=False)
    for _ in range(int(w * l / 9000)): x, y, a = g.uniform(-w / 2, w / 2), g.uniform(-l / 2, l / 2), g.uniform(0, TAU); beam(m, 'drift', (x, y, .8), (x + math.cos(a) * 16, y + math.sin(a) * 16, .8), 2, 1, .2)
    for _ in range(int(w * l * snow / 16000) + (snow > 0)): drift_(m, g.uniform(80, 170), g.uniform(60, 120), g.uniform(2.4, 4.4), (g.uniform(-w / 2 + 60, w / 2 - 60) if w > 130 else 0, g.uniform(-l / 2 + 50, l / 2 - 50), 0), int(g.integers(0, 999)), half=False)
def duckboards_(m, w=110, l=400, seed=1):
    "Boards laid along the way while the work goes on."
    g = rng(seed); n = round(l / 100)
    for i in range(n):
        for j in range(5): beam(m, 'boards', (-w / 2 + w * (j + .5) / 5, -l / 2 + l * i / n + g.uniform(1, 5), 1.1), (-w / 2 + w * (j + .5) / 5 + g.uniform(-2, 2), -l / 2 + l * (i + 1) / n - g.uniform(1, 5), 1.1), w / 5 - 2, 1.6, .3)
def swag_(m, l=300, drop=60, mat='damask_r4', w=60):
    "A long cloth hung in a bow between two points, its ends at z=0, along x."
    X = np.linspace(-1, 1, 21); T, U = [], []; P = lambda x, k: (x * l / 2, (k - .5) * w * (1 - .55 * abs(x) ** 3), -drop * (1 - x * x) - 7 * math.sin(k * math.pi) * (1 - abs(x)) - 3 * math.sin(k * 9 + x * 5))
    for a, b in zip(X, X[1:]):
        for k in range(6): q = [P(a, k / 6), P(b, k / 6), P(b, (k + 1) / 6), P(a, (k + 1) / 6)]; T += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    T = np.array(T); m.tris(mat, T); m.tris(mat, T[:, ::-1]); [m.lathe('gold', [(1, 0), (4, 2), (4, 6), (.01, 9)], 9, c=(s * l / 2, 0, -3)) for s in (-1, 1)]
def nightvault_(m, w=700, d=700, n=70, seed=1, drop=120):
    "Stars under the vault, some of them joined by a thread of light. Its top at z=0."
    g = rng(seed); P = [(g.uniform(-w / 2, w / 2), g.uniform(-d / 2, d / 2), -g.uniform(0, drop)) for _ in range(n)]
    for i, p in enumerate(P): spark(m, 'star' if i % 4 else 'cool', p, (g.uniform(-.3, .3), g.uniform(-.3, .3), -1), (30 if i % 9 == 0 else g.uniform(9, 19)))
    for k in range(0, n - 6, 6):
        for a, b in zip(sorted(P[k:k + 5]), sorted(P[k:k + 5])[1:]):
            a, b = np.array(a), np.array(b)
            if np.linalg.norm(b - a) < max(w, d) * .5: d_ = (b - a) / np.linalg.norm(b - a); s = np.cross(d_, [0, 0, 1.]); s = s / np.linalg.norm(s) * .8; m.quad('floorlight', [a - s, b - s, b + s, a + s], uv=((0, 1), (.2, 1), (.2, 0), (0, 0)), two=True)
def floorsigns_(m, r=150, seed=1):
    "Two rings of light in the stone with the old writing between them."
    g = rng(seed); [lightline(m, [(q * math.cos(a), q * math.sin(a), .7) for a in np.linspace(0, TAU, 49)[:-1]], 8, True) for q in (r, r * .74)]; n = max(8, int(r / 9))
    for i in range(n):
        a = TAU * i / n; c, s = math.cos(a), math.sin(a)
        for p, q in glyph(g, 0, 0, r * .17): f = lambda u: (c * (r * .87 + u[1]) - s * u[0], s * (r * .87 + u[1]) + c * u[0], .7); lightline(m, [f(p), f(q)], 5)
def statuebase(m): "Something for a statue to stand on, 60 high."; m.box('trim', (0, 0, 6), (92, 84, 12), 2.5); m.box('dressed', (0, 0, 32), (76, 68, 44), 2); m.box('trim', (0, 0, 56), (90, 82, 9), 2); [(lambda t: m.add(t, (0, 0, 32), R=rotz(a), collide=False))((lambda t: (knot(t, 'trim', w, 0, 34.6 if w > 62 else 38.6, 6, 1.6), t)[1])(Mesh())) for a, w in ((0, 66), (180, 66), (90, 58), (270, 58))]; m.col = [bx((0, 0, 30), (45, 41, 30))]
def oldguard(m):
    "One of the first household, in stone: a helmeted woman leaning on a long sword, 210 high."
    def f(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; w = 21 + 9 * np.exp(-(z / 34) ** 2) + 9 * np.exp(-((z - 146) / 22) ** 2) - 2 * np.exp(-((z - 108) / 14) ** 2); a = np.arctan2(y, x); fold = 1.7 * np.sin(a * 9 + z * .01) * np.clip((96 - z) / 40, 0, 1); body = (np.hypot(x, y / .7) - w - fold) * .8; body = np.maximum(np.maximum(body, z - 166), -z)
        head = np.linalg.norm((p - [0, 3, 182]) / [11.5, 13, 16], axis=-1) * 11.5 - 11.5; helm = np.maximum(np.linalg.norm((p - [0, 1, 188]) / [13.6, 15, 19], axis=-1) * 13.6 - 13.6, 184 - z); d = np.inf
        for s in (-1, 1):
            for A, B, r0, r1 in (((s * 30, 0, 156), (s * 36, 10, 124), 9.4, 8.4), ((s * 36, 10, 124), (s * 8, 30, 116), 8, 5.6), ((s * 8, 9, 170), (s * 15, 20, 134), 4, 2.6)): A, B = np.array(A, float), np.array(B, float); t = np.clip(((p - A) @ (B - A)) / ((B - A) @ (B - A)), 0, 1); d = np.minimum(d, np.linalg.norm(p - A - t[..., None] * (B - A), axis=-1) - r0 - (r1 - r0) * t)
        k = 4.; return -k * np.log(sum(np.exp(-np.clip(q, -40, 60) / k) for q in (body, d, head, helm)))
    m.sdf('dressed', f, (-50, -36, -1), (50, 44, 220), 3.4); m.tube('dressed', [(0, 17, 190), (0, 14, 203), (0, 2, 209), (0, -12, 203), (0, -15, 188)], [1.6, 2.4, 2.8, 2.4, 1.6], 6); m.lathe('trim', [(14.4, 183), (15, 185), (14.4, 187)], 18, c=(0, 1, 0), caps=False); m.box('dressed', (0, 30, 58), (8, 4, 116), 1.4); m.box('dressed', (0, 30, 112), (34, 5, 6), 1.4); m.lathe('dressed', [(3, 0), (5, 3), (3, 7), (.01, 8)], 10, c=(0, 30, 122)); m.box('dressed', (0, 6, 2), (76, 78, 5), 1.5); m.col = [bx((0, 6, 100), (32, 32, 100))]
def wisps_(m, n=10, w=600, d=600, seed=1):
    "Small cold lights that have come to look at who is here. Between the knee and the shoulder."
    g = rng(seed)
    for _ in range(n): x, y, z = g.uniform(-w / 2, w / 2), g.uniform(-d / 2, d / 2), g.uniform(60, 170); [spark(m, 'cool', (x, y, z), (math.cos(q), math.sin(q), 0), 15) for q in (0, 2.1)]; spark(m, 'star', (x, y, z), (1, 1, 0), 7); spark(m, 'motes', (x, y, z - 16), (1, -1, 0), 22)
def shaft(m):
    "Pale light through a crack in the vault, 1100 high."
    for q in (0, 1.05, 2.1): spark(m, 'shaft', (0, 0, 520), (math.cos(q), math.sin(q), 0), 1060)


for _n in ('glyphwall', 'glyphlight', 'shiplights', 'shiplamps', 'bluefire', 'incense', 'statuebase', 'oldguard', 'shaft'): prop('effect' if _n in ('glyphlight', 'shiplights', 'bluefire', 'shaft') else 'static', floor=None if _n in ('glyphlight', 'shiplights', 'bluefire', 'shaft') else 0)(globals()[_n])
OWN = [k for k in REG if k not in _B]
