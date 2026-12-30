"""What the armory is made of. Black oak, dull iron, cracked oxblood leather, tarnished brass, midnight blue gone grey. The front faces +y; what stands against a wall has its back at y=0.

What holds his things (stands, racks, cases, cabinet, arrow rack, chest) is the same at every stage, so that nothing of his ever has to be moved."""
import functools, math
import numpy as np
from shapely.geometry import Point, Polygon
import meshlib as M, castle_props as CP
from meshlib import Mesh, rotx, roty, rotz
from props import prop, R as REG
from house_props import rng, cloth, I3, ring, circ, fx
from castle_props import box, beam, cut, peg, boss, chain, candle_, drift_, icicles_, lightline, shard
from place_props import spark, ball, lift
from wonders import bx, hit

_B = set(REG); TAU = 2 * math.pi
# Stuffs of this room's own: names for the drawing only. When a thing is finished, aged() turns them into textures we have, darkened and worn
LEATHER, STAMPED, BLUE, GREY, SHROUD, RUST = 'plaster_r4', 'damask_r4', 'damask_r1', 'damask_r0', 'plaster_r5', 'plaster_r3'
TINT = {LEATHER: ('velvet', 58, .60), STAMPED: ('plaster_r4', 190, .60), BLUE: ('plaster_r1', 170, .66), GREY: ('starch', 44, .25), SHROUD: ('black', 40, .95), RUST: ('copper', 60, .40), 'oak': ('oak', 0, .62), 'oakv': ('oakv', 0, .62),
        'gold': ('gold', 0, .68), 'linen': ('linen', 0, .55), 'wicker': ('wicker', 0, .62), 'honey': ('honey', 0, .56), 'parch': ('parch', 0, .60), 'bone': ('bone', 0, .78), 'steel': ('steel', 0, .66)}
def aged(f):
    "The thing as it was drawn, and then the years: dyed, rubbed and stained, never evenly."
    @functools.wraps(f)
    def g(m, *a, **k):
        f(m, *a, **k)
        for mat in [q for q in m.parts if q in TINT]:
            new, sc, dark = TINT[mat]; L = m.parts.pop(mat)
            for P, N, U, C in L: x, y, z = P[..., 0], P[..., 1], P[..., 2]; w = .84 + .09 * np.sin(.09 * x + .06 * y + 1.6 * np.sin(.05 * z + .04 * x)) + .07 * np.sin(.13 * z - .07 * x + .08 * y + 2); m.parts.setdefault(new, []).append((P, N, M.triplanar(P, sc) if sc else U, C * dark * w))
    return g
disc = lambda x, z, r, n=8: Point(x, z).buffer(r, n)


# ---------------------------------------------------------------- small signs, so that nobody has to read what goes where
def sign(m, k, c, s=1., mat='gold'):
    "What a rack is for, in brass, about 20 high."
    c = np.array(c, float); q = lambda P, t=1.2: cut(m, mat, Polygon([(a * s, b * s) for a, b in P]).buffer(0), t, c, dull=1)
    if k == 0: q([(-1.3, -4), (1.3, -4), (1, 9), (0, 11), (-1, 9)]); q([(-5, -5.6), (5, -5.6), (5, -4), (-5, -4)]); q([(-.8, -10), (.8, -10), (.8, -5.6), (-.8, -5.6)])
    elif k == 1: q([(-.8, -11), (.8, -11), (.8, 9), (-.8, 9)]); [q([(0, 2.4), (e * 5, 0), (e * 7.4, -2), (e * 8, 4), (e * 7.4, 10), (e * 5, 8), (0, 5.6)][::1]) for e in (-1, 1)]
    elif k == 2: P = [(-4 + 8 * math.cos(a), 11 * math.sin(a)) for a in np.linspace(-1.2, 1.2, 9)]; q(P + [(x - 1.4, z * .97) for x, z in P[::-1]]); q([(-1.2, -10.2), (-.7, -10.2), (-.7, 10.2), (-1.2, 10.2)]); q([(-7, -.4), (5, -.4), (5, -1.6), (8, 0), (5, 1.6), (5, .4), (-7, .4)], 1.6)
    elif k == 3: q([(-.8, -11), (.8, -11), (.8, 5), (-.8, 5)]); q(list(disc(0, 7.4, 3.4).exterior.coords)); [q([(0, 4), (e * 4.6, 6), (e * 5.4, 11), (e * 3.4, 7)][::1]) for e in (-1, 1)]
    elif k == 4: q([(-7, 8), (0, 9.6), (7, 8), (6.4, -2), (3.6, -7), (0, -10), (-3.6, -7), (-6.4, -2)])
    else: q([(-.5, -10), (.5, -10), (.5, 7), (2.2, 7), (0, 11), (-2.2, 7), (-.5, 7)]); [q([(0, -5 - e), (3, -8 - e), (3, -6 - e), (0, -3 - e)]) or q([(0, -5 - e), (-3, -8 - e), (-3, -6 - e), (0, -3 - e)]) for e in (0, 2.6)]
def studs(m, P, r=.9, mat='gold', ax='y'): [m.lathe(mat, [(r, 0), (r * .7, r * .5), (.01, r * .7)], 5, c=p, caps=False, R={'y': rotx(-90), 'z': I3}[ax]) for p in P]
def rags(m, mat, xs, y, z, g, lo, hi):
    "Where a cloth has come to an end by itself: strips of all lengths under its last row."
    for a, b in zip(xs, xs[1:]):
        l = g.uniform(lo, hi); c = (a + b) / 2 + g.uniform(-.2, .2) * (b - a); w = (b - a) / 2 * g.uniform(.3, .8); cloth(m, mat, [[(a, y(a), z), (b, y(b), z)], [(c - w, y(c), z - l * .6), (c + w, y(c), z - l * .55)], [(c - w * .3, y(c) + .4, z - l), (c + w * .2, y(c) + .4, z - l * 1.1)]])
def hook(m, x, y, z, l=7., up=3.4, r=.75): m.tube('iron', [(x, y, z), (x, y + l * .7, z - .6), (x, y + l, z + .4), (x, y + l + .5, z + up)], [r * 1.2, r, r, r * .7], 4)
def padded(m, mat, x0, x1, z0, z1, y=0., fat=1.6, n=3):
    "Leather over wool, nailed down at its edges."
    xs, zs = np.linspace(x0, x1, n + 1), np.linspace(z0, z1, n + 1); Y = lambda i, j: y + fat * (math.sin(math.pi * i / n) * math.sin(math.pi * j / n)) ** .6; T = []
    for i in range(n):
        for j in range(n): a, b, c, d = ((xs[p], Y(p, q), zs[q]) for p, q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))); T += [[a, c, b], [a, d, c]]
    T = np.array(T); m.tris(mat, T)


# ---------------------------------------------------------------- what holds his things
@prop(floor=0, hav='wood')
@aged
def ar_stand(m):
    "A stand for one suit of armor: a block for the helmet, shoulders, pegs for gloves, a board for boots, a hook on each side, and an old dust cloak behind. From across the room somebody is standing there; from close by it is a post."
    beam(m, 'oakdark', (-27, 24, 3), (27, 24, 3), 40, 6, 1.6); [beam(m, 'oak', (x, 7, 7.4), (x, 41, 7.4), 9, 3, 1) for x in (-10, 10)]; [box(m, 'iron', (s * 24, y, 3), (7, 5, 6.6), .5) for s in (-1, 1) for y in (6, 42)]
    m.lathe('oak', [(5, 6), (5, 9), (3, 12), (2.6, 28), (4.4, 34), (4.8, 38), (3.4, 42), (2.6, 46), (2.6, 70)], 10, c=(0, 24, 0), caps=False)
    t = Mesh(); t.lathe(LEATHER, [(5, 0), (9, 3), (10.6, 12), (12.6, 22), (13, 28), (9, 34), (4, 37)], 12, caps=False); P, N, U, C = t.get(LEATHER); t.parts[LEATHER] = [(P * [1, .62, 1], N, U, C)]; m.add(t, (0, 24, 68), collide=False); studs(m, [(x, 24 + 7.4 * math.sqrt(max(0, 1 - (x / 12.4) ** 2)), 91) for x in (-9, -4.5, 0, 4.5, 9)], .8)
    q = [(-23, 0), (-22, 3.6), (-12, 6.4), (0, 7.6), (12, 6.4), (22, 3.6), (23, 0), (18, -2), (0, 1.6), (-18, -2)]; cut(m, 'oak', q, 7, (0, 24, 101)); [boss(m, 'gold', (s * 21.4, 27.4, 102), 1.8) for s in (-1, 1)]
    h = Mesh(); h.lathe('oak', [(2.6, -14), (2.6, -3), (4.4, -1), (6, 4), (6.9, 10), (6.4, 16), (4, 20.4), (.01, 22)], 11, caps=False); [h.tube('iron', [(r_ * math.cos(a), r_ * math.sin(a), z_) for a in np.linspace(0, TAU, 12)[:-1]], .5, 4, closed=True) for r_, z_ in ((6.8, 13),)]; m.add(h, (0, 24.6, 116), R=rotx(-7), collide=False)
    g = rng(6); zs = [103, 97, 84, 66, 46, 28, 16]; half = [11, 21, 24, 25, 26, 27, 27.6]; yy = [21, 17, 13, 11, 10, 9.6, 9.4]; F = lambda u, k: min(1, k / 3) * 2.2 * math.sin(u * 9 + k * .3)
    cloth(m, SHROUD, [[(w * u, y + F(u, k) + 3.4 * abs(u) ** 3, z) for u in np.linspace(-1, 1, 11)] for k, (z, w, y) in enumerate(zip(zs, half, yy))]); rags(m, SHROUD, np.linspace(-27.6, 27.6, 11), lambda x: 9.4 + F(x / 27.6, 6) + 3.4 * abs(x / 27.6) ** 3, 16, g, 3, 11)
    m.tube('oakdark', [(-17, 26, 62), (0, 27, 62.6), (17, 26, 62)], 1.5, 6); [ball(m, 'gold', (s * 17.4, 26, 62), 2, 7) for s in (-1, 1)]
    for s in (-1, 1): m.tube('iron', [(s * 3, 24, 52), (s * 16, 24, 54), (s * 25, 27, 54), (s * 27, 32, 57)], [1.3, 1.1, 1, .7], 5)
    box(m, 'gold', (0, 44.4, 3.4), (12, .8, 3.6), .3); hit(m, -27, 27, 4, 44, 0, 9); hit(m, -4, 4, 20, 28, 9, 66); hit(m, -13, 13, 16, 32, 66, 132)
def rack(m, k, w, xs, zs, pair=0., low=34., high=196.):
    "A board of dark oak and leather with iron pegs, and in brass at the top what it is for. Where the pegs are: xs across, zs high."
    f = 7.; [beam(m, 'oakdark', (s * (w / 2 - f / 2), 2.4, low), (s * (w / 2 - f / 2), 2.4, high), f, 4.8, .9, up=(0, 1, 0)) for s in (-1, 1)]; [beam(m, 'oakdark', (-w / 2 + f, 2.2, z), (w / 2 - f, 2.2, z), 4.4, f, .8) for z in (low + f / 2, high - f / 2)]
    padded(m, LEATHER, -w / 2 + f, w / 2 - f, low + f, high - f, .8, 1.2, 4); studs(m, [(x, 1.3, z) for z in (low + f + 2, high - f - 2) for x in np.linspace(-w / 2 + f + 5, w / 2 - f - 5, max(4, int(w / 16)))], .8)
    c = [(-w / 2 - 2, 0), (w / 2 + 2, 0), (w / 2 + 2, 4), (w / 2 - 6, 6.4)] + [(x, 6.4 + 17 * max(0, math.cos(x / 26 * math.pi / 2)) ** .8) for x in np.linspace(24, -24, 13)] + [(-w / 2 + 6, 6.4), (-w / 2 - 2, 4)]; cut(m, 'oak', Polygon(c).buffer(0), 5.6, (0, 2.8, high)); sign(m, k, (0, 6, high + 11), .82); beam(m, 'oak', (-w / 2 - 2, 3.6, low - 2.4), (w / 2 + 2, 3.6, low - 2.4), 7.2, 4.8, 1.2)
    for z in zs:
        if pair: beam(m, 'oak', (-w / 2 + f, 3, z), (w / 2 - f, 3, z), 4, 4.6, .9)
        for x in xs: [hook(m, x + e, 4 if pair else 1.6, z, 6.5, 3) for e in ((-pair, pair) if pair else (0,))]
    hit(m, -w / 2, w / 2, 0, 4.4, low - 4, high + 8)
@prop(hav='wood')
@aged
def ar_rack0(m): "For swords and daggers, ten."; rack(m, 0, 116, np.arange(-2, 3) * 20., (176, 104), 3.4)
@prop(hav='wood')
@aged
def ar_rack1(m): "For axes, maces and hammers, eight."; rack(m, 1, 116, (np.arange(4) - 1.5) * 25., (176, 104), 3.4)
@prop(hav='wood')
@aged
def ar_rack2(m): "For bows and crossbows, six."; rack(m, 2, 116, np.arange(-1, 2) * 33., (170, 98))
@prop(hav='wood')
@aged
def ar_rack3(m): "For staves, six."; rack(m, 3, 116, (np.arange(6) - 2.5) * 16.4, (160, 76), 3.)
@prop(hav='wood')
@aged
def ar_rack4(m): "For shields, eight."; rack(m, 4, 172, (np.arange(4) - 1.5) * 40., (166, 106))
@prop(floor=0, hav='wood')
@aged
def ar_case(m):
    "A case, 112 wide: a tray lined with blue cloth at 58, a brass lip, and a glass lid that stands open against the wall."
    w, d, h = 112, 46, 56.; [m.lathe('oak', [(3.4, 0), (2.4, 3), (4, 16), (2.6, 30), (3.6, h - 12), (4.4, h - 9)], 9, c=(x, y, 0), caps=False) for x in (-w / 2 + 6, w / 2 - 6) for y in (6, d - 6)]; beam(m, 'oakdark', (-w / 2 + 6, d / 2, 12), (w / 2 - 6, d / 2, 12), 5, 3.4, .8); [beam(m, 'oakdark', (x, 7, 12), (x, d - 7, 12), 4, 3, .7) for x in (-w / 2 + 6, w / 2 - 6)]
    bx(m, 'oak', -w / 2, w / 2, 0, d, h - 9, h, .9)
    for i in range(4): x = -w / 2 + 14 + i * 28; padded(m, LEATHER, x - 12, x + 12, h - 7.6, h - 1.4, d + .05, .8, 2); studs(m, [(x + e * 11, d + .3, h - 4.5) for e in (-1, 1)], .8)
    [bx(m, 'oakdark', a, b, c, e, h, h + 3.4, .5) for a, b, c, e in ((-w / 2, w / 2, 0, 2.4), (-w / 2, w / 2, d - 2.4, d), (-w / 2, -w / 2 + 2.4, 2.4, d - 2.4), (w / 2 - 2.4, w / 2, 2.4, d - 2.4))]
    xs, ys = np.linspace(-w / 2 + 2.4, w / 2 - 2.4, 9), np.linspace(2.4, d - 2.4, 5); Z = lambda i, j: h + .5 + (1.3 if i % 2 and j % 2 else .3 if (i + j) % 2 else 0) * (0 < i < 8 and 0 < j < 4 or .3); T = []
    for i in range(8):
        for j in range(4): a, b, c, e = ((xs[p], ys[q], Z(p, q)) for p, q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))); T += [[a, b, c], [a, c, e]]
    m.tris(BLUE, np.array(T)); m.tube('gold', [(-w / 2 + 1.2, d - 1.2, h + 3.6), (w / 2 - 1.2, d - 1.2, h + 3.6)], .7, 5)
    L = Mesh(); lid(L, w, d - 2); m.add(L, (0, 2.6, h + 3.6), R=rotx(97), collide=False); [m.tube('gold', [(s * (w / 2 - 1.4), d * .55, h + 3.4), (s * (w / 2 - 1.4), 6, h + 24)], .55, 4) for s in (-1, 1)]
    hit(m, -w / 2, w / 2, 0, d, 0, h); hit(m, -w / 2, w / 2, 0, 2.4, h, h + 40)
def lid(m, w, d):
    "Leaded glass in an oak frame, lying down: back edge at y=0. Glass this clean is only seen where it catches the light."
    [bx(m, 'oak', a, b, c, e, 0, 2.6, 0) for a, b, c, e in ((-w / 2, w / 2, 0, 3.4), (-w / 2, w / 2, d - 3.4, d), (-w / 2, -w / 2 + 3.4, 3.4, d - 3.4), (w / 2 - 3.4, w / 2, 3.4, d - 3.4), (-1.7, 1.7, 3.4, d - 3.4))]
    for s in (-1, 1): a, b = sorted((s * 1.7, s * (w / 2 - 3.4))); [m.quad('crystal', [(a + (b - a) * u, 3.4, z), (a + (b - a) * (u + .045), 3.4, z), (a + (b - a) * (u + .245), d - 3.4, z), (a + (b - a) * (u + .2), d - 3.4, z)][::o]) for u in (.3, .4) for z, o in ((1.6, 1), (1.2, -1))]; [m.tube('iron', [(a + (b - a) * u, 3.4, 1.4), (a + (b - a) * v, d - 3.4, 1.4)], .5, 4) for u, v in ((0, .5), (.5, 1), (.5, 0), (1, .5))]
@prop(floor=0, hav='wood')
@aged
def ar_cabinet(m):
    "For rare finds: 104 wide, 200 high, three lined shelves, its glass doors folded back against the wall."
    w, d, H = 104, 40, 196.; bx(m, 'oakdark', -w / 2, w / 2, 0, 2.4, 6, H, .4); [bx(m, 'oak', s * w / 2 - 2.6, s * w / 2 + 2.6, 0, d, 0, H, .8) for s in (-1, 1)]; bx(m, 'oak', -w / 2 - 4, w / 2 + 4, -.01, d + 3, 0, 9, 1.4); bx(m, 'oak', -w / 2, w / 2, 0, d, H - 6, H, .8); bx(m, 'oak', -w / 2 - 5, w / 2 + 5, 0, d + 4, H, H + 5, 1.4)
    c = [(-w / 2 - 3, 0), (w / 2 + 3, 0), (w / 2 + 3, 3)] + [(x, 3 + 15 * math.cos(x / (w / 2) * math.pi / 2) ** 1.4) for x in np.linspace(w / 2, -w / 2, 17)] + [(-w / 2 - 3, 3)]; cut(m, 'oak', Polygon(c).buffer(0), 5, (0, d, H + 5)); boss(m, 'gold', (0, d + 2.4, H + 13), 4.4); bx(m, 'oak', -w / 2, w / 2, 0, d, 9, 42, .8)
    for s in (-1, 1): padded(m, LEATHER, s * 25 - 21, s * 25 + 21, 14, 37, d + .05, 1.4, 3); studs(m, [(s * 25 + a, d + .4, z) for a in (-19, 0, 19) for z in (16, 35)], .9); m.tube('gold', [(s * 6, d + .4, 22), (s * 6, d + 3, 24), (s * 6, d + 3, 28), (s * 6, d + .4, 30)], .7, 5)
    for z in (46, 94, 142):
        bx(m, 'oak', -w / 2 + 2.6, w / 2 - 2.6, 2.4, d - 1, z - 4, z, .6); m.quad(BLUE, [(-w / 2 + 3, 2.6, z + .5), (w / 2 - 3, 2.6, z + .5), (w / 2 - 3, d - 3.4, z + .5), (-w / 2 + 3, d - 3.4, z + .5)], uv=None); bx(m, 'oakdark', -w / 2 + 2.6, w / 2 - 2.6, d - 3.4, d - 1, z, z + 2.4, .5); m.tube('gold', [(-w / 2 + 3, d - 2.2, z + 2.6), (w / 2 - 3, d - 2.2, z + 2.6)], .5, 4)
    m.quad(BLUE, [(w / 2 - 2.6, 2.7, 46), (-w / 2 + 2.6, 2.7, 46), (-w / 2 + 2.6, 2.7, H - 6), (w / 2 - 2.6, 2.7, H - 6)], uv=None)
    for s in (-1, 1): L = Mesh(); lid(L, H - 54, 42); m.add(L, (s * (w / 2 + 5), 3.4, 44 + (H - 54) / 2), R=np.stack([(0, 0, 1.), (s * 1., 0, 0), (0, s * 1., 0)], 1), collide=False)
    hit(m, -w / 2 - 3, w / 2 + 3, 0, 3, 0, H); hit(m, -w / 2, w / 2, 0, d, 0, 46); [hit(m, s * w / 2 - 2.6, s * w / 2 + 2.6, 0, d, 46, H) for s in (-1, 1)]; [hit(m, -w / 2, w / 2, 3, d - 1, z - 4, z) for z in (94, 142)]
@prop(floor=0, hav='wood')
@aged
def ar_quiver(m):
    "For arrows and bolts by the bundle: two rows of five pockets, leather in the bottom of each."
    w, d = 108, 34; [cut(m, 'oakv', [(0, 0), (d, 0), (d, 34), (d - 4, 40), (d * .62, 44), (d * .62, 92), (d * .5, 100), (4, 108), (0, 108)], 4.4, (s * (w / 2 - 2.2), 0, 0), rotz(90)) for s in (-1, 1)]; bx(m, 'oakdark', -w / 2 + 4, w / 2 - 4, 0, 2.4, 6, 104, .6); cut(m, 'oak', [(-w / 2, 0), (w / 2, 0), (w / 2, 4), (16, 7), (10, 20), (-10, 20), (-16, 7), (-w / 2, 4)], 4.6, (0, 2.6, 104)); sign(m, 5, (0, 5.4, 113), .7)
    for z, D_ in ((8, d), (62, d * .62)):
        bx(m, 'oak', -w / 2 + 4, w / 2 - 4, 2, D_ - 1, z - 4, z, .6); bx(m, 'oak', -w / 2 + 4, w / 2 - 4, D_ - 3, D_ - .6, z, z + 22, .7); m.quad(LEATHER, [(-w / 2 + 4, 2, z + .3), (w / 2 - 4, 2, z + .3), (w / 2 - 4, D_ - 3, z + .3), (-w / 2 + 4, D_ - 3, z + .3)], uv=None); [bx(m, 'oakdark', x - 1, x + 1, 2, D_ - 3, z, z + 18, .3) for x in (np.arange(4) - 1.5) * 20]; studs(m, [(x, D_ - .6, z + 11) for x in (np.arange(5) - 2) * 20], 1.4)
    hit(m, -w / 2, w / 2, 0, 3, 0, 110); [hit(m, -w / 2, w / 2, 0, D_, 0 if z < 9 else z - 4, z) for z, D_ in ((8, d), (62, d * .62))]; [hit(m, -w / 2, w / 2, D_ - 3, D_, z, z + 22) for z, D_ in ((8, d), (62, d * .62))]
@prop(floor=0, hav='wood')
@aged
def ar_chest(m):
    "The chest things go into when they have nowhere else to go. 86 wide, iron corners, a shield on its front."
    bx(m, 'oakdark', -43, 43, 0, 44, 3, 30, 1.); [bx(m, 'iron', x - 3, x + 3, -.4, 44.8, 2.6, 30.4, .5) for x in (-34, 34)]; [bx(m, 'iron', -43.6, 43.6, -.4, 44.7, z, z + 3.6, .5) for z in (2, 27)]; [box(m, 'oak', (x, y, 2), (9, 9, 4), .8) for x in (-37, 37) for y in (6, 38)]
    P = [(22 - 22 * math.cos(a), 13 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]; L = Mesh(); [L.quad('oakdark', [(-43, a[0], a[1]), (43, a[0], a[1]), (43, b[0], b[1]), (-43, b[0], b[1])][::-1]) for a, b in zip(P, P[1:])]; [cut(L, 'oakdark', P, 1.6, (s * 42.4, 0, 0), rotz(90)) for s in (-1, 1)]; [L.tube('iron', [(x, y, z + .3) for y, z in P], 1.3, 4) for x in (-34, 0, 34)]; m.add(L, (0, 0, 30.6), collide=False)
    padded(m, LEATHER, -28, -9, 8, 25, 44.2, 1.2, 2); padded(m, LEATHER, 9, 28, 8, 25, 44.2, 1.2, 2); sign(m, 4, (0, 45, 21), 1.1, 'iron'); boss(m, 'gold', (0, 45.4, 21), 3); hit(m, -43.5, 43.5, 0, 45, 0, 40); lift(m, 1.45)


# ---------------------------------------------------------------- what he can hit
@prop('animated', 'wood', floor=0)
def ar_dummy(m): "For the rim of the circle; all three look at the door. A script tips these about the axes of the world, so it is drawn turned instead of being put down turned."; t = Mesh(); dummy(t); m.add(t, rot=90)
@prop('static', 'metal')
def ar_helmet(m): "The helmet at the end of the ledge."; ar_helm_(m, 1)
@aged
def dummy(m):
    "A sheaf of straw in an old sack, tied to a post with rope; a crossbar with straw on it, and a shield nailed to one end. No head, and nobody's shape. It rocks about its foot."
    m.lathe('oakdark', [(4.6, -2), (4.4, 10), (3.6, 16), (3.4, 60)], 9, caps=False); m.tube('oakdark', [(0, 0, 60), (.6, .4, 124)], 2.6, 7); g = rng(4)
    # the sheaf: straw all round, drawn in where the ropes are
    m.lathe('honey', [(6, 40), (12.6, 47), (12, 54), (9.6, 58), (13, 66), (14.4, 76), (12.6, 86), (10.4, 90), (13, 97), (10.4, 105), (6.8, 109), (9, 114)], 11, caps=False); [ring(m, 'wicker', q, 1.3, z, n=11, k=4) for z, q in ((58, 10.6), (90, 11.2), (109, 7.4))]
    tuft(m, (0, 0, 48), (0, 0, -1), 13, 17, g, 1.3); tuft(m, (0, 0, 111), (0, 0, 1), 9, 18, g, 1.7); tuft(m, (0, 0, 98), (0, 0, 1), 15, 9, g, .8)
    # the sack: hangs loose from the rope to below the lower one, open and frayed at the bottom, sewn up where it has been cut
    n = 12; A = np.linspace(0, TAU, n + 1); rr = [10.8, 14.6, 16.4, 15.4, 13.4, 16.6]; zs = [103, 97, 84, 72, 59, 47]; dent = lambda i, k: 1 + .07 * math.sin(3 * A[i % n] + k * 1.3) + .05 * math.sin(5 * A[i % n] - k); P = [[(q * dent(i, k) * math.cos(A[i]), q * .92 * dent(i, k) * math.sin(A[i]), z + (2.4 * math.sin(i % n * 2.4) if k in (0, 5) else 0)) for i in range(n + 1)] for k, (q, z) in enumerate(zip(rr, zs))]; cloth(m, 'linen', P); ring(m, 'wicker', 14.4, 1.2, 60, n=12, k=4)
    for x, z, a, h in ((-5, 82, 14, 11), (6, 71, -20, 8)): cut(m, LEATHER, [(-4.6, -h / 2), (4.4, -h / 2 + .6), (4.8, h / 2), (-4.2, h / 2 - .4)], .7, (x, 14.6, z), roty(a)); [m.tube('starch', [(x + math.cos(math.radians(a)) * q - 1, 15.6, z + q * .3 + h * .5 - 1), (x + math.cos(math.radians(a)) * q + .6, 15.6, z + q * .3 + h * .5 + 1.6)], .25, 3) for q in (-3, -1, 1, 3)]
    m.tube('oakdark', [(-33, 0, 95), (33, 0, 96)], 2.3, 7)
    for s in (-1, 1): m.lathe('honey', [(3, -8), (5.4, -5), (4.2, 0), (5.6, 5), (3, 8)], 8, c=(s * 23, 0, 95.4), R=roty(90), caps=False); m.tube('wicker', [(s * 23, 4.7 * math.cos(a), 95.4 + 4.7 * math.sin(a)) for a in np.linspace(0, TAU, 8)[:-1]], .9, 4, closed=True); [tuft(m, (s * (23 + o * 6), 0, 95.4), (s * o, 0, 0), 4.6, 9, g, .9) for o in (-1, 1)]
    t = Mesh(); ar_shield_.__wrapped__(t, 1, 14); m.add(t, (-27, 5.4, 90), collide=False); m.lathe('steel', [(3.6, 0), (4.6, 3), (4.4, 6), (3.6, 6.4)], 8, c=(0, 0, 14)); hit(m, -17, 17, -16, 16, 46, 114); hit(m, -33, 33, -5, 5, 88, 102); hit(m, -4, 4, -4, 4, 0, 46)
def tuft(m, c, d, r, n, g, long=1.):
    "A handful of straw, sticking out along d."
    d = np.array(d, float); a = np.cross(d, (0, 1., 0) if abs(d[1]) < .9 else (1., 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); T = []
    for k in range(n): t = k / n * TAU + g.uniform(-.2, .2); u = a * math.cos(t) + b * math.sin(t); v = -a * math.sin(t) + b * math.cos(t); p = np.array(c) + u * r * g.uniform(.3, .9); q = p + d * 9 * long * g.uniform(.7, 1.3) + u * g.uniform(1, 5); T += [[p - v * 1.5, p + v * 1.5, q], [p + v * 1.5, p - v * 1.5, q]]
    m.tris('honey', np.array(T))
@prop('animated', 'wood', floor=0)
@aged
def ar_target(m):
    "A coil of straw on three legs, 64 across, with painted rings. Its middle is 104 high."
    z = 104; [beam(m, 'oakdark', (s * 24, 8, 0), (s * 8, 1, z + 40), 5, 3.4, .8, up=(0, 1, 0)) for s in (-1, 1)]; beam(m, 'oakdark', (0, -24, 0), (0, -1, z + 34), 4.4, 3.4, .8, up=(1, 0, 0)); beam(m, 'oak', (-20, 7, 40), (20, 7, 40), 3, 5, .7); beam(m, 'oak', (-19, 7.6, z - 36), (19, 7.6, z - 36), 5, 4, .7)
    R = rotx(-90); m.lathe('wicker', [(31, 0), (32.4, 3), (32, 9), (30, 11.4), (25, 12.4), (.01, 12.6)], 20, c=(0, 5, z), R=R, caps=True); [m.tube('wicker', [(r * math.cos(a), 5 + y, z + r * math.sin(a)) for a in np.linspace(0, TAU, 21)[:-1]], 1.1, 4, closed=True) for r, y in ((31.6, 9.4), (32.6, 4))]
    for a, b, mat, y in ((28.6, 21, 'linen', 17.9), (21, 13.6, BLUE, 18), (13.6, 6.4, LEATHER, 18.1), (6.4, 0, 'gold', 18.2)):
        n = 20; P = lambda r, i: (r * math.cos(i * TAU / n), y, z + r * math.sin(i * TAU / n)); T = [t for i in range(n) for t in ([[P(a, i), P(b, i + 1), P(a, i + 1)], [P(a, i), P(b, i), P(b, i + 1)]] if b else [[P(a, i), (0, y, z), P(a, i + 1)]])]; m.tris(mat, np.array(T))
    [m.tube('oakv', [(x, 18, w), (x + e, 36, w + 3)], .45, 4) for x, w, e in ((9, z + 5, 2),)]; hit(m, -31, 31, 3, 18, z - 31, z + 31); hit(m, -20, 20, -14, 8, 0, z - 31)
@prop('animated', 'metal')
@aged
def ar_peg(m): "A peg for the tally board, a small brass arrow."; m.lathe('gold', [(1.5, 0), (1.5, 3), (3, 3.6), (3, 6), (.01, 7)], 7, R=rotx(-90)); cut(m, 'gold', [(-2.6, 4), (2.6, 4), (0, 9)], 1.4, (0, 5, 0), dull=1); m.quad('gold', [(1, 6, -8), (-1, 6, -8), (-1, 6, 3), (1, 6, 3)], uv=None)
STEP, TALLY = 6.6, 10  # how far a peg moves for one hit, and after how many it starts again
@aged
def ar_tally_(m):
    "Ten holes for each of three targets; near, far, farthest. 90 wide, its middle at z=0. Whitewashed, with dark holes in pale strips: in the ruin no lamp reaches it."
    box(m, 'oakdark', (0, 2, 0), (92, 4, 62), 1.2); box(m, 'lime', (0, 3, 0), (84, 4, 54), .8); [cut(m, 'lime', [(-30, 0), (30, 0), (20, 6), (0, 10), (-20, 6)], 4, (0, 2.4, 31))]; boss(m, 'gold', (0, 4.4, 35), 2.6)
    for i in range(3):
        z = 17 - i * 17; bx(m, LEATHER, -28.7, 38.7, 4.4, 5.2, z - 5.7, z + 5.7, .2); bx(m, 'lime', -28, 38, 4.6, 5.4, z - 5, z + 5, .2); [m.quad('char', [(x + 1.1, 5.55, z), (x, 5.55, z - 1.1), (x - 1.1, 5.55, z), (x, 5.55, z + 1.1)], uv=None) for x in (-27 + k * STEP for k in range(TALLY + 1))]
        n = 10; r = 6.4 - i * 1.3; [m.lathe(mat, [(r * q, 0), (.01, .1)], n, c=(-35, 5.1 + e, z), R=rotx(-90), caps=False) for q, mat, e in ((1, 'linen', 0), (.66, BLUE, .15), (.34, 'gold', .3))]
@aged
def ar_bell_(m):
    "A brass ship's bell on an iron arm, 26 out from the wall; it hangs from z=0."
    m.tube('iron', [(0, 0, -16), (0, 10, -4), (0, 22, 1), (0, 28, 0), (0, 29, -3)], [1.6, 1.3, 1.2, 1.1, .9], 6); boss(m, 'iron', (0, 0, -16), 3.4); boss(m, 'iron', (0, 0, 1), 2.6); m.tube('iron', [(0, 0, 1), (0, 20, 1)], .9, 5); m.lathe('gold', [(.01, 0), (2.4, -.6), (4.6, -3), (5.4, -8), (7, -13), (9, -16.4), (8.2, -16.6), (5, -10), (.01, -6)][::-1], 14, c=(0, 26, -3)); ball(m, 'iron', (0, 26, -18.6), 2, 6)


# ---------------------------------------------------------------- the floor of it
RIM = 140.
def annulus(m, mat, a, b, z, n=48, u=None):
    T = []; P = lambda r, i: (r * math.cos(i * TAU / n), r * math.sin(i * TAU / n), z); [T.extend(([P(a, i), P(b, i), P(b, i + 1)], [P(a, i), P(b, i + 1), P(a, i + 1)]) if a else ([P(0, i), P(b, i), P(b, i + 1)],)) for i in range(n)]; m.tris(mat, np.array(T, float))
@aged
def ar_circle_(m):
    "The training circle, let into the floor: iron, leather and two kinds of oak, with the eight lines a blade can take."
    annulus(m, 'iron', RIM - 5, RIM, .7); annulus(m, 'oakdark', RIM - 24, RIM - 5, .5); annulus(m, 'gold', RIM - 26.4, RIM - 24, .7); annulus(m, LEATHER, 62, RIM - 26.4, .5); annulus(m, 'iron', 58, 62, .7); annulus(m, 'oak', 0, 58, .5); lift(m, .42, (LEATHER,))
    n = 48; T = [[(RIM * math.cos(i * TAU / n), RIM * math.sin(i * TAU / n), 0), (RIM * math.cos((i + 1) * TAU / n), RIM * math.sin((i + 1) * TAU / n), 0), (RIM * math.cos((i + 1) * TAU / n), RIM * math.sin((i + 1) * TAU / n), .7)] for i in range(n)]; m.tris('iron', np.array(T))
    for k in range(8): a = k * TAU / 8; e = np.array([math.cos(a), math.sin(a)]); s = np.array([-e[1], e[0]]); q = lambda r, w, z=.75: (*(e * r + s * w), z); m.tris('iron', np.array([[q(16, -1.4), q(RIM - 26, -1.4), q(RIM - 26, 1.4)], [q(16, -1.4), q(RIM - 26, 1.4), q(16, 1.4)]])); m.tris('gold', np.array([[q(RIM - 21, -5, .8), q(RIM - 8, 0, .8), q(RIM - 21, 5, .8)]]))
    annulus(m, 'gold', 14, 16.4, .8, 24); studs(m, [((RIM - 14.5) * math.cos(a), (RIM - 14.5) * math.sin(a), .5) for a in (np.arange(24) + .5) * TAU / 24 if abs((a / TAU * 8) % 1 - .5) < .49], 1.6, 'gold', 'z')
@aged
def ar_lines_(m):
    "The same lines, when they have begun to give light."
    [lightline(m, [(r * math.cos(a), r * math.sin(a), 1.3) for a in np.linspace(0, TAU, 49)[:-1]], w, True) for r, w in ((RIM - 2.5, 13), (60, 9))]; [lightline(m, [(r * math.cos(a), r * math.sin(a), 1.2) for r in (24, 60, RIM - 26)], 6) for a in np.arange(8) * TAU / 8]
@aged
def ar_foot_(m):
    "What a dummy stands in: an iron socket and three sandbags."
    m.lathe('iron', [(13, 0), (13, 1.6), (7.4, 3), (6.6, 9), (5.4, 9)], 9, caps=False)
    for k in range(3): a = k * TAU / 3 + .4; t = Mesh(); t.lathe('linen', [(.01, -11), (5.4, -8.6), (6.6, 0), (5.4, 8.6), (.01, 11)], 7, R=rotx(90)); P, N, U, C = t.get('linen'); t.parts['linen'] = [(P * [1, 1, .56], N, U, C)]; m.add(t, (15.5 * math.cos(a), 15.5 * math.sin(a), 3.4), R=rotz(math.degrees(a)), collide=False)
@aged
def ar_mark_(m):
    "Where he stands or sits to shoot: a strip of iron in the floor with a brass arrow in it."
    m.quad('iron', [(-52, -4, .6), (52, -4, .6), (52, 4, .6), (-52, 4, .6)], uv=None); m.tris('gold', np.array([[(-7, 5, .7), (7, 5, .7), (0, 17, .7)]])); studs(m, [(x, 0, .6) for x in (-46, -24, 24, 46)], 1.8, 'gold', 'z')
@aged
def ar_bench_(m):
    "The bench at the mark, 104 wide, leather on it, seat at 34."
    [cut(m, 'oakv', [(-15, 0), (-9, 0), (-5, 6), (0, 8), (5, 6), (9, 0), (15, 0), (13, 16), (14, 30), (-14, 30), (-13, 16)], 5, (s * 42, 16, 0), rotz(90)) for s in (-1, 1)]; beam(m, 'oakdark', (-44, 16, 15), (44, 16, 15), 4, 6, .8); beam(m, 'oak', (-52, 16, 30.6), (52, 16, 30.6), 31, 3.4, 1.2)
    for s in (-1, 1): t = Mesh(); CP.pad(t, LEATHER, (s * 25, 16, 32.2), (48, 28, 3.4), cord=False); m.add(t, collide=False); studs(m, [(s * 25 + x, 30.4, 32) for x in np.linspace(-21, 21, 6)], .9)
    hit(m, -52, 52, 0, 31, 0, 33)
@aged
def ar_mat_(m, w, l):
    "A strip of felt, trodden thin. l along x."
    t = .5; q = lambda mat, a, b, c, e, z: m.quad(mat, [(a, c, z), (b, c, z), (b, e, z), (a, e, z)], uv=None); q(SHROUD, -l / 2, l / 2, -w / 2, w / 2, t); [q(LEATHER, -l / 2, l / 2, s * (w / 2 - 9) - 3, s * (w / 2 - 9) + 3, t + .15) for s in (-1, 1)]; [rags_flat(m, s * l / 2, s, w) for s in (-1, 1)]
def rags_flat(m, x, s, w):
    ys = np.linspace(-w / 2, w / 2, 13); g = rng(int(w) + (s > 0)); T = [[(x, a, .5), (x + s * g.uniform(3, 8), (a + b) / 2, .3), (x, b, .5)][::1 if s < 0 else -1] for a, b in zip(ys, ys[1:])]; m.tris(SHROUD, np.array(T, float))
@aged
def ar_count_(m, n=47):
    "Scratches in the stone, in fives, all by one hand. Somebody was counting something. 100 across, middle at z=0."
    g = rng(12)
    for i in range(n):
        k, j = divmod(i, 5); x, z = -44 + (k % 5) * 21, 24 - (k // 5) * 22 + g.uniform(-2, 2); q = [(-1 + j * 3.4 + g.uniform(-.5, .5), -7 + g.uniform(-1.5, 1.5)), (-.4 + j * 3.4 + g.uniform(-.8, .8), 7 + g.uniform(-1.5, 1.5))] if j < 4 else [(-4, -5), (13.6, 4)]
        a, b = (np.array([x + p, z + r_]) for p, r_ in q); d = (b - a) / np.linalg.norm(b - a); s = np.array([-d[1], d[0]]) * .55; Q = [(*(a - s * .3),), (*(b - s),), (*(b + s),), (*(a + s * .3),)]; Q = [(u, .25, v) for u, v in Q]; m.quad('bone', Q if np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))[1] > 0 else Q[::-1], uv=None)
@aged
def ar_rail_(m, l, n=2):
    "Posts of iron and oak with a chain between, l long along x, 58 high. It keeps the lane clear."
    xs = np.linspace(-l / 2, l / 2, n)
    for x in xs: m.lathe('iron', [(8, 0), (8, 1.6), (4, 3), (2.6, 6)], 8, c=(x, 0, 0), caps=False); m.lathe('oakdark', [(2.6, 5), (2, 9), (3, 24), (2, 40), (2.6, 50)], 8, c=(x, 0, 0), caps=False); m.lathe('iron', [(3.2, 49), (3.4, 54), (2, 55.6)], 8, c=(x, 0, 0), caps=False); ball(m, 'gold', (x, 0, 57), 2.6, 8); hit(m, x - 5, x + 5, -5, 5, 0, 58)
    for a, b in zip(xs, xs[1:]):
        P = [np.array([a + (b - a) * u, 0, 52 - 48 * u * (1 - u)]) for u in np.linspace(.02, .98, 6)]; [chain(m, p, q, 1.6, max(3, int(np.linalg.norm(q - p) / 9.5))) for p, q in zip(P, P[1:])]; m.tube('iron', [(a + (b - a) * u, 0, 28 - 24 * u * (1 - u)) for u in np.linspace(.02, .98, 6)], .8, 4)


# ---------------------------------------------------------------- walls
@aged
def ar_wall_(m, w, h=192, panel=78):
    "Dark oak below, padded leather in iron frames above it, a moulded cap. Back at y=0."
    n = max(1, round(w / 58)); q = w / n; bx(m, 'oakdark', -w / 2, w / 2, 0, 5.4, 0, 9, 1.); beam(m, 'oak', (-w / 2, 3, h - 3), (w / 2, 3, h - 3), 7, 6, 1.4); beam(m, 'oak', (-w / 2, 2.6, panel), (w / 2, 2.6, panel), 5.6, 8, 1.)
    for i in range(n + 1): x = float(np.clip(-w / 2 + i * q, -w / 2 + 3, w / 2 - 3)); beam(m, 'oakdark', (x, 2.2, 8), (x, 2.2, h - 5), 4.4, 6.4, 0, up=(0, 1, 0)); studs(m, [(x, 4.4, panel + 14)], 1.3, 'iron')
    for i in range(n):
        x = -w / 2 + (i + .5) * q; a = q / 2 - 1.2; k = Mesh(); k.quad('fold', [(a, 0, 0), (-a, 0, 0), (-a, 0, panel - 14), (a, 0, panel - 14)], uv=((.5, 1), (0, 1), (0, 0), (.5, 0))); m.add(k, (x, 1.4, 9), collide=False); padded(m, STAMPED, x - a, x + a, panel + 4, h - 6, .8, 1.8, 3)
@aged
def ar_ledge_(m, w):
    "An oak shelf on iron brackets for old helmets to stand on, w long, its top at z=0, 20 deep."
    beam(m, 'oak', (-w / 2, 10, -1.8), (w / 2, 10, -1.8), 20, 3.6, 1.); [m.tube('iron', [(x, .6, -18), (x, 7, -13), (x, 15, -4)], 1.2, 5) for x in np.linspace(-w / 2 + 8, w / 2 - 8, max(2, round(w / 70) + 1))]
@aged
def ar_helm_(m, k=0):
    "An old helmet that belonged to somebody, 24 high. Stands on z=0, looks along +y, empty."
    mat = ('iron', 'steel', RUST, 'iron')[k % 4]; t = Mesh(); N_ = 14; Q = [(9.4, 0), (10.4, 5), (10.6, 10), (9.8, 15), (7, 19.4), (3, 21.6), (.01, 22.2)]; t.lathe(mat, Q, N_, caps=False); P, N, U, C = t.get(mat)
    c = P.mean(1); face = (c[:, 1] > 4) & (np.abs(c[:, 0]) < 6.4) & (c[:, 2] < 12); keep = ~face; t.parts[mat] = [(P[keep], N[keep], U[keep], C[keep])]; m.add(t, collide=False); m.lathe('black', [(8.8, 0), (9.2, 9), (8, 14), (.01, 18)], 9, caps=False)
    m.tube('gold' if k % 2 else mat, [(x, 10.9 * math.sqrt(max(.05, 1 - (x / 10.9) ** 2)), 12.2) for x in np.linspace(-9.6, 9.6, 9)], 1.1, 5); cut(m, 'gold' if k % 2 else mat, [(-1.3, 0), (1.3, 0), (1.6, 11), (-1.6, 11)], 1.4, (0, 10.6, 1.6))
    if k % 3 == 0: [m.tube('bone', [(s * 9, 0, 13), (s * 15, 1, 15), (s * 19, 3, 21), (s * 18, 5, 28)], [2.6, 2.2, 1.5, .2], 6) for s in (-1, 1)]
    elif k % 3 == 1: cut(m, LEATHER, [(-12, 12)] + [(12 * math.cos(a), 12 + 15 * math.sin(a)) for a in np.linspace(math.pi, .35, 11)] + [(8, 14), (6.4, 17), (0, 21), (-7, 19), (-10, 13)], 1.8, (0, 0, .6), rotz(90))
    else: m.lathe('gold', [(2.4, 21), (1.2, 23), (1.8, 25), (.01, 31)], 7, caps=False)
@aged
def ar_helmlight_(m):
    "A cold light inside it, dim and steady, seen where a face would be."
    spark(m, 'cool', (0, 9.4, 6.6), (0, 1, 0), 19); [spark(m, 'cool', (s * 3.6, 10.5, 8.6), (0, 1, 0), 8) for s in (-1, 1)]
@aged
def ar_guards_(m, w=196, h=92):
    "The guards and the parries, drawn on a hide: eight lines from the middle, a blade at the end of each, and arrows for the answers. Its middle at z=0."
    box(m, 'oakdark', (0, 1.6, 0), (w, 3.2, h), 1.); m.quad('parch', [(w / 2 - 5, 3.5, -h / 2 + 5), (-w / 2 + 5, 3.5, -h / 2 + 5), (-w / 2 + 5, 3.5, h / 2 - 5), (w / 2 - 5, 3.5, h / 2 - 5)], uv=None); y = 3.75; [boss(m, 'iron', (sx * (w / 2 - 5), 3, sz * (h / 2 - 5)), 2.4) for sx in (-1, 1) for sz in (-1, 1)]
    def ln(a, b, t=.8, mat='char'): a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]) * t / 2; p = [a - n, b - n, b + n, a + n]; Q = [(q[0], y, q[1]) for q in p]; g = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))[1] > 0; m.quad(mat, Q if g else Q[::-1], uv=None)
    arc = lambda c, r, a, b, n=9, **k: [ln((c[0] + r * math.cos(p), c[1] + r * math.sin(p)), (c[0] + r * math.cos(q), c[1] + r * math.sin(q)), **k) for p, q in zip(np.linspace(a, b, n)[:-1], np.linspace(a, b, n)[1:])]
    def sw(c, a, L=22, mat='char'): e = np.array([math.cos(a), math.sin(a)]); s = np.array([-e[1], e[0]]); c = np.array(c, float); ln(c, c + e * L, 1.6, mat); ln(c - s * 4, c + s * 4, 1.2, mat); ln(c, c - e * 6, 1.1, mat)
    def tip(p, a, mat=LEATHER): e = np.array([math.cos(a), math.sin(a)]); s = np.array([-e[1], e[0]]); p = np.array(p, float); T = [p + e * 4, p + s * 2.4, p - s * 2.4]; Q = [(q[0], y + .05, q[1]) for q in T]; g = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))[1] > 0; m.tris(mat, np.array([Q if g else Q[::-1]]))
    arc((0, 0), 34, 0, TAU, 25, t=1.); arc((0, 0), 6, 0, TAU, 13, t=.8); arc((0, 0), 20, 0, TAU, 21, t=.5, mat=LEATHER)
    for k in range(8): a = k * TAU / 8; ln((6 * math.cos(a), 6 * math.sin(a)), (30 * math.cos(a), 30 * math.sin(a)), .7); tip((30 * math.cos(a), 30 * math.sin(a)), a)
    for s in (-1, 1):
        for i, (x, z, a) in enumerate(((52, 17, 1.2), (80, 15, 2.0), (52, -26, -.5), (80, -26, .6))): sw((s * x, z), a if s > 0 else math.pi - a, 20); arc((s * x, z), 15, *((a + .35, a + 1.5) if s > 0 else (math.pi - a - .35, math.pi - a - 1.5)), 6, t=.8, mat=LEATHER); b = a + 1.5 if s > 0 else math.pi - a - 1.5; tip((s * x + 15 * math.cos(b), z + 15 * math.sin(b)), b + s * math.pi / 2)
    [ln((s * 42, -4 - i * 3), (s * (88 - (i * 13) % 11), -4 - i * 3), .5) for s in (-1, 1) for i in range(3)]
@aged
def ar_banner_(m, k=0, w=62, h=170):
    "Deep blue and iron grey, off an iron bar 10 out from the wall, hung from z=0; a device in brass."
    a, b = ((BLUE, GREY), (GREY, SHROUD), (BLUE, LEATHER))[k % 3]; m.tube('iron', [(-w / 2 - 6, 10, 2), (w / 2 + 6, 10, 2)], 1.6, 6); [ball(m, 'gold', (s * (w / 2 + 7), 10, 2), 2.6, 7) for s in (-1, 1)]; [m.tube('iron', [(s * w * .36, 0, 5), (s * w * .36, 6, 6), (s * w * .36, 10, 3.4)], 1., 5) for s in (-1, 1)]; g = rng(k + 3); ph = g.uniform(0, 6)
    Y = lambda x, z: 10 + 2.6 * (math.sin(x * .13 + ph) * min(1, -z / 60)); xs, zs = np.linspace(-w / 2, w / 2, 6), np.linspace(0, -h * .84, 6)
    cloth(m, a, [[(x, Y(x, z), z) for x in xs] for z in zs]); rags(m, a, np.linspace(-w / 2, w / 2, 9), lambda x: Y(x, zs[-1]), zs[-1], g, h * .05, h * .2)
    for s in (-1, 1): cloth(m, b, [[(s * (w / 2 - e), Y(s * (w / 2 - e), z) + .5, z) for e in ((9, 0) if s > 0 else (0, 9))] for z in zs[:-1 - (s > 0)]])
    sign(m, (0, 4, 1)[k % 3], (0, 13.4, -h * .38), 1.8)
@aged
def ar_shield_(m, k=0, r=22):
    "A painted shield, hung by its middle at z=0. The paint has been to war."
    a, b = ((BLUE, 'iron'), (LEATHER, 'gold'), ('bone', BLUE), (GREY, LEATHER), (SHROUD, 'bone'))[k % 5]; n = 18; R = rotx(-90); dome = lambda q: 5.6 * (1 - (q / r) ** 2)
    m.lathe(a, [(r * .97, dome(r * .97) + 1), (r * .6, dome(r * .6) + 1), (r * .28, dome(r * .28) + 1)], n, R=R, caps=False); m.lathe('oakdark' if k % 2 else 'iron', [(r * .9, .2), (r + .8, .6), (r + .8, 2.4), (r * .94, dome(r * .94) + 1.7)], n, R=R, caps=False); m.lathe('iron', [(r * .3, dome(r * .3) + 1), (r * .27, dome(r * .3) + 2.4), (r * .14, dome(0) + 5), (.01, dome(0) + 5.8)], 10, R=R, caps=False)
    for i in ((0, 2) if k % 2 else (1, 3)):
        t = np.linspace(i * TAU / 4 + .1, (i + 1) * TAU / 4 - .1, 5); q = [[(u * math.cos(x), dome(u) + 1.35, u * math.sin(x)) for x in t] for u in (r * .32, r * .62, r * .9)]; m.tris(b, np.array([T for v in range(2) for j in range(4) for T in ([q[v][j], q[v][j + 1], q[v + 1][j + 1]], [q[v][j], q[v + 1][j + 1], q[v + 1][j]])]))
    [boss(m, 'gold' if k % 2 else 'iron', (r * .8 * math.cos(x), dome(r * .8) + 1, r * .8 * math.sin(x)), 1.5) for x in (np.arange(4) + .5) * TAU / 4 + TAU / 8]


# ---------------------------------------------------------------- lamps, small things
@aged
def ar_crown_(m, drop=170., r=58):
    "A wheel of wrought iron over the circle, eight candles on it, hung from z=0 on three chains."
    z = -drop; ring(m, 'iron', r, 2., z, n=28, k=5); ring(m, 'iron', r * .52, 1.3, z + 1, n=20, k=4); ring(m, 'gold', r + .2, .8, z + 3, n=28, k=3)
    for i in range(8):
        a = i * TAU / 8; e = np.array([math.cos(a), math.sin(a), 0]); m.tube('iron', [e * r * .1 + [0, 0, z + 1], e * r * .5 + [0, 0, z + 5], e * r + [0, 0, z + 1], e * (r + 8) + [0, 0, z - 1], e * (r + 9) + [0, 0, z + 7]], [1.2, 1.2, 1.3, 1.1, 1.1], 4); m.lathe('gold', [(1, 0), (5, 2), (2, 1.8)], 7, c=e * (r + 9) + [0, 0, z + 7], caps=False); candle_(m, e * (r + 9) + [0, 0, z + 8.6], 2.2, 9 + i % 3 * 2, i)
        b = a + TAU / 16; f = np.array([math.cos(b), math.sin(b)]); cut(m, 'iron', [(-1.4, 0), (1.4, 0), (1, 13), (0, 16), (-1, 13)], .8, (f[0] * r, f[1] * r, z - 16), rotz(math.degrees(b) - 90)); cut(m, 'gold', [(-4, 0), (4, 0), (4, 1.4), (-4, 1.4)], 1.2, (f[0] * r, f[1] * r, z - 2), rotz(math.degrees(b) - 90))
    [chain(m, (r * .52 * math.cos(a), r * .52 * math.sin(a), z + 2), (0, 0, z + 78), 1.2) for a in np.arange(3) * TAU / 3 + .3]; ball(m, 'iron', (0, 0, z + 80), 3.4, 8); chain(m, (0, 0, z + 82), (0, 0, 0), 1.5)
@aged
def ar_lamp_(m):
    "A lantern on a wrought arm, 30 out from the wall, 0 at the arm."
    boss(m, 'iron', (0, 0, 0), 5.4); m.tube('iron', [(0, 2, 0), (0, 14, 5), (0, 28, 7), (0, 34, 3), (0, 30, 0)], [1.6, 1.4, 1.2, 1., .7], 5); m.tube('iron', [(0, 1, -16), (0, 9, -12), (0, 17, 4)], 1., 4); c = np.array([0, 30, -26.]); m.tube('iron', [(0, 30, 3), (0, 30, -6)], .5, 4)
    [m.lathe('iron', [(6.4, 0), (7, .8), (7, 1.8), (5, 2.4)], 6, c=c + [0, 0, e]) for e in (0, 14)]; m.lathe('iron', [(7, 0), (4, 3.4), (1, 5)], 6, c=c + [0, 0, 16.2], caps=False); [m.tube('iron', [c + [6 * math.cos(a), 6 * math.sin(a), 1], c + [6 * math.cos(a), 6 * math.sin(a), 15]], .6, 4) for a in np.arange(6) * TAU / 6]
    for i in range(6): a, b = i * TAU / 6, (i + 1) * TAU / 6; p, q = c + [5.8 * math.cos(a), 5.8 * math.sin(a), 0], c + [5.8 * math.cos(b), 5.8 * math.sin(b), 0]; m.quad('emberglow', [p + [0, 0, 2], q + [0, 0, 2], q + [0, 0, 14], p + [0, 0, 14]])
@aged
def ar_fletch_(m):
    "A block for fletching beside the bench, 40 across: feathers, thread, a knife, wax, and a book left open."
    m.lathe('oak', [(19, 0), (20, 4), (18, 10), (18.6, 34), (20, 38)], 12); m.lathe('iron', [(18.7, 26), (19.3, 27), (19.3, 30), (18.7, 31)], 14, caps=False); z = 38.; g = rng(8)
    for i in range(5): a = -.5 + i * .12; p = np.array([-6 + i * 2.6, 9 - i * .4, z + .7]); d = np.array([math.cos(a), math.sin(a), 0]); m.tube('oakv', [p - d * 13, p + d * 13], .4, 4); m.quad(('bone', LEATHER, 'bone', 'black', GREY)[i], [p - d * 12, p - d * 6, p - d * 6 + [0, 0, 1.6], p - d * 12 + [0, 0, 1.6]], uv=None, two=True)
    [m.box('parch', (6 + s * 4.6, -8, z + 1), (9, 13, 1.6), .5, R=rotz(12) @ roty(s * 5)) for s in (-1, 1)]; [m.box('char', (6 + s * 4.6 + .2 * q, -3.6 - q * 2, z + 2.1), (6 if q % 3 else 4, .4, .1), 0, R=rotz(12) @ roty(s * 5)) for s in (-1, 1) for q in range(5)]
    m.lathe('red', [(2.4, 0), (2.4, 3.4)], 8, c=(-10, -4, z)); m.lathe('oak', [(3.2, 0), (3.2, .8), (1.6, 1), (1.6, 3.6), (3.2, 3.8), (3.2, 4.6)], 9, c=(-10, -4, z)); m.lathe('wax', [(3, 0), (2.8, 2), (.01, 2.2)], 9, c=(-12, 5, z)); cut(m, 'steel', [(-.9, 0), (.9, 0), (.7, 7), (0, 9)], .3, (-2, -13, z + .6), rotz(60) @ rotx(-90)); m.tube('hide', [(-2, -13, z + .6), (2.8, -15.8, z + .8)], .8, 5); hit(m, -19, 19, -19, 19, 0, 38)
@aged
def ar_oils_(m):
    "Oil, a rag, a whetstone and a strap on a small shelf, 56 wide, its top at z=0."
    beam(m, 'oak', (-28, 7, -1.6), (28, 7, -1.6), 14, 3.2, .8); [m.tube('iron', [(x, .4, -12), (x, 8, -4)], .9, 5) for x in (-21, 21)]; m.lathe('bottle', [(3.4, 0), (3.6, 6), (1.4, 9), (1.2, 12), (1.8, 12.4)], 9, c=(-20, 7, 0)); m.lathe('copper', [(3, 0), (3.6, 3), (3.2, 5), (1, 6.4), (.6, 9)], 9, c=(-11, 8, 0)); m.box('slab', (2, 7, 1.4), (13, 5, 2.8), .4, R=rotz(8)); cloth(m, 'linen', [[(x, 14.6 if z < 0 else 6 + 8 * (1 - i), z) for x in (12, 16, 20, 24)] for i, z in ((0, .4), (1, .4))]); cloth(m, 'linen', [[(x, 14.4 + .6 * math.sin(x), z) for x in (12, 15, 18, 21, 24)] for z in (.4, -5, -12)]); m.tube(LEATHER, [(26, 13.8, 0), (26.4, 14.6, -8), (25.4, 14.4, -22)], 1.1, 5)


# ---------------------------------------------------------------- as he finds it
@aged
def ar_ice_(m, seed=1, w=90):
    "A swell of ice with blades in it that will never come out."
    g = rng(seed); drift_(m, w, w * .7, 17, (0, 0, 0), seed, half=False, mat='ice'); [m.add(shard(g, 12, 'ice'), (x * w, y * w, 6), collide=False) for x, y in ((-.22, .08), (.17, -.1), (.02, .16))]
    for i in range(6):
        t = Mesh(); L = g.uniform(38, 62); cut(t, RUST, [(-2.6, 0), (2.6, 0), (2.2, L * .5), (1.2, L * .62), (1.8, L * .8), (0, L), (-1.4, L * .86), (-2, L * .4)], .9)
        if i % 2: cut(t, 'iron', [(-8, -2), (8, -2), (7, 1), (-7, 1)], 2.2); t.tube('hide', [(0, 0, -2), (0, 0, -13)], 1.3, 5); t.lathe('iron', [(1, 0), (2.4, 1), (.01, 3)], 6, c=(0, 0, -16))
        m.add(t, ((i / 5 - .5) * w * .72, g.uniform(-.2, .2) * w, 34 if i % 2 else -6), R=rotz(g.uniform(0, 360)) @ rotx(150 + g.uniform(-14, 14) if i % 2 else g.uniform(-26, 26)), collide=False)
@aged
def drift_ar_(m, seed=1, w=230, d=190): "What the wind has left in the middle of the floor."; drift_(m, w, d, 8, (0, 0, 0), seed, half=False)
@aged
def ar_fallen_(m, seed=1):
    "What is left of the old racks: two boards, a leaning post, pegs with nothing on them, and some shafts. 120 across, 40 high."
    g = rng(seed); beam(m, 'timber', (-56, 10, 3), (40, -8, 5), 12, 3, .6); beam(m, 'timber', (-30, -22, 3), (52, 12, 16), 11, 3, .6); beam(m, 'timber', (-48, 26, 2), (-34, 8, 38), 6, 6, .8, up=(1, 0, 0)); beam(m, 'timber', (20, 24, 3), (56, -14, 3), 8, 3, .5)
    [m.tube('iron', [p, np.add(p, (0, 2, 6)), np.add(p, (0, 5, 7))], .8, 4) for p in ((-40, 7, 4), (-20, 3, 4.6), (0, 0, 5), (22, -4, 6))]; [m.tube('timber', [(g.uniform(-50, -10), g.uniform(-30, 30), 2), (g.uniform(10, 56), g.uniform(-30, 30), g.uniform(2, 9))], 1.3, 5) for _ in range(4)]; CP.shield_(m, (34, 16, 9), 17, 'timber', RUST, rotz(20) @ rotx(-64)); drift_(m, 118, 74, 9, (4, 0, 0), seed + 5, half=False)
@prop('effect')
@aged
def seaday_ar(m): "What there is to see beyond the two windows by day: white weather. Placed between them, on the outer side of the wall."; [fx(m, 'winday', 190, 280, (s * 245, 0, 262), uv=((.05 + .5 * k, .95), (.45 + .5 * k, .95), (.45 + .5 * k, .02), (.05 + .5 * k, .02))) for k, s in enumerate((-1, 1))]
@prop('effect')
@aged
def seanight_ar(m): "And by night."; [fx(m, 'winnight', 190, 280, (s * 245, 0, 262), uv=((.05 + .5 * k, .95), (.45 + .5 * k, .95), (.45 + .5 * k, .02), (.05 + .5 * k, .02))) for k, s in enumerate((-1, 1))]


OWN = [n for n in REG if n not in _B]
