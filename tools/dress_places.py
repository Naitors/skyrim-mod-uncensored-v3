"""The places that belong to nobody in particular: the winter garden, the treasury, the tower with the observatory on top, the balcony,
the low way and the ways nobody tells him about. They follow the four stages of the hall. dress.py explains how things are put down."""
import math, sys
import castle as C
dress = sys.modules['dress']; D = dress.D
ALL = 'house_'  # whatever the stage


def garden():
    W, E, S, N = C.HOUSE['G'][:4]; X = C.HCX; F = X - 12; A = lambda st, p, x, y, z=0, h=0, s=1., **k: D(st, p, x, y, z, h, s, at='g', **k); K = (('s0', 0), ('s1', 1), ('s2', 2), ('s3', 3))
    # ---- at the end of the view: the fall, its basin, and the rock it comes out of
    A(ALL, 'fallrock', F, S); A(ALL, 'pool', F, S); A('s01', 'poolice', F, S); A('s01', 'fallice', F, S); A('s2', 'poolice', F, S); A('s2', 'fallice', F, S); A('s3', 'poolwater', F, S)
    # ---- the old tree, in the middle of everything on the left as one comes in, with a seat round its foot
    tree = (X - 285, 60); A(ALL, 'oldtree', *tree, 14, 40); A('s0', 'treesnow', *tree, 14, 40); A('s2', 'treeleaves', *tree, 14, 40); A('s3', 'treebloom', *tree, 14, 40); A('s3', 'treelights', *tree, 14, 40)
    for st, k in K: A(st, ('bed_', 220, 220, k, 3), *tree)
    A(ALL, 'gardenbench', tree[0] + 150, tree[1], 0, 90)
    # ---- beds along the walls, with something climbing behind each
    for i, (x, y, h, w) in enumerate(((W + 62, -300, 90, 260), (E - 62, -170, 270, 260), (E - 62, 380, 270, 250))):
        for st, k in K: A(st, ('bed_', w, 104, k, 5 + i), x, y, 0, h); A(st, ('trellis_', w - 40, 250 + 14 * i, k, 11 + i), W if x < X else E, y, 24, h)
    for i, (x, y, h, w) in enumerate(((W, 60, 90, 200), (W, 330, 90, 170), (E, 120, 270, 190), (W + 202, N, 180, 174), (E - 250, N, 180, 130))):
        for st, k in K: A(st, ('trellis_', w, 236 + 12 * (i % 3), k, 21 + i), x, y, 126 if i == 3 and k else 0, h)
    # ---- where things are sown; the bees; a table for two under the lamp
    A('s123', 'pottingbench', W + 190, N - 8, 0, 180); A('s23', 'beehive', W + 60, 210, 0, 90); A('s0', 'drift_l', W + 190, N, 0, 180)
    tea = (E - 215, 300); A('s123', 'irontable', *tea); [A('s123', 'ironchair', tea[0], tea[1] + s * 58, 0, h) for s, h in ((-1, 0), (1, 180))]; A('s123', ('rugr_', 2, 130, 210), *tea, .2, 0)
    A(ALL, 'sundial', X + 250, 60)
    # ---- lamps, statues, firs, baskets
    for x, y in ((X - 100, 470), (X + 100, 470), (X + 262, -120), (X - 262, -235)): A('s123', ('gardenlamp_',), x, y); A('s0', ('gardenlamp_', False), x, y)
    A(ALL, 'warden', W, -92, 0, 90); A(ALL, 'warden', E, -370, 0, 270); A('s23', 'wardenlight', W, -92, 0, 90); A('s23', 'wardenlight', E, -370, 0, 270)
    for x, y, h, q in ((W + 40, N - 40, 150, 1), (E - 54, N - 46, 140, 2), (E - 108, S + 165, 170, 3), (W + 48, S + 42, 160, 4)): [A(st, ('fir_', h, b, q), x, y) for st, b in (('s01', True), ('s23', False))]
    for x, y, h in ((W, 200, 90), (W, -130, 90), (E, 255, 270), (E, -20, 270), (X - 230, N, 180), (X + 330, N, 180)): A('s0', ('bracketbasket_', 0), x, y, 330, h); A('s123' if x < X or y < N else 's23', ('bracketbasket_', 2), x, y, 330, h)
    [A('s123', ('lantern_', 300.), X + a, b, 760, 20) for a, b in ((-60, 430), (150, 300), (120, 10), (-260, -270), (230, -210))]
    for k, y in enumerate((-420, -260, -60, 120, 290, 470)): [A('s23', 'railgreen', x, y + 30 * (k % 2), 512, h, 1.15) for x, h in ((W + 4, 90), (E - 4, 270))]
    [A('s23', 'railgreen', X + d, N - 4, 512, 180, 1.15) for d in (-380, -230, 230, 380)]
    # ---- as he finds it
    for p, x, y, h, *s in (('drift_l', W, 60, 90), ('drift_l', E, 130, 270), ('drift_m', E, 290, 270, .8), ('snowmound', X + 260, 300, 40, 1.), ('snowmound', X - 180, 420, 90, .8), ('stones_a', X + 150, 200, 30, .8), ('stones_b', X - 330, 420, 100, .9), ('ribfall', X + 215, 330, 60, .8), ('drift_m', W + 60, 480, 90), ('drift_l', E - 190, N, 180), ('snowflat', X, 330, 30, 1.), ('snowflat', X + 10, 20, 100, .9), ('drift_m', X - 330, S, 0), ('drift_m', X + 330, S, 0), ('stones_b', E - 130, 20, 10, .7)): A('s0', p, x, y, 0, h, *s)
    [A('s0', 'iciclerow', x, y, 505, h, 1.1) for x, y, h in ((W + 8, 40, 90), (E - 8, 40, 270), (W + 8, 420, 90), (E - 8, 420, 270), (W + 8, -330, 90), (E - 8, -330, 270))]
    # ---- somebody is putting it right
    A('s1', 'scaffold', E - 252, N - 60, 0, 0, .72); A('s1', 'timberstack', E - 150, 80, 0, 100, .8); A('s1', 'stoneyard', X - 160, 300, 0, 30, .8); A('s1', 'bucket', X - 215, 372, 0, 0)
    # ---- and then it is right
    for y in (330, 60): [A('s3', 'floorline', X + s * 74, y, 0, 0, .8) for s in (-1, 1)]
    A('s3', 'ghostcandles', X + 40, 260, 560, 30); A('s3', 'ghostcandles', X - 60, -120, 640, 130)
    dress.tea(*tea, 53)


def upper(n, st, sides, panel=0, plaster=196, paint='plaster_red', holes={}):
    "Painted plaster round a room that isn't on the ground."
    r = C.HOUSE[n][:4]; [dress.finish(st, r, s, holes.get(s, []), z=C.Z0[n], panel=panel, plaster=plaster, start=34, paint=paint) for s in sides]


def treasury():
    W, E, S, N = C.HOUSE['T'][:4]; Z = C.DECK; A = lambda st, p, x, y, z=0, h=0, s=1., **k: D(st, p, x, y, Z + z, h, s, at='t', **k); door, X = 818, (W + E) / 2; way = 248
    upper('T', 's23', ('x0', 'x1', 'y0', 'y1'), holes={'x0': [(770, 866)], 'x1': [(200, 296)]}); upper('T', 's1', ('x0', 'y0'), holes={'x0': [(770, 866)], 'x1': [(200, 296)]}, paint='plaster_hall')
    A('s123', 'strongdoor', W + 4, 764, 0, 90); A('s0', 'strongdoor', W + 60, 700, 0, 100, .98)
    # straight ahead from the door: a suit of armour under a great hanging, and what the smith laid by
    A(ALL, 'armour', E - 32, door + 8, 0, 270); A('s23', ('tapestry_', 3, 150, 150), E, door - 4, 380, 270); A('s123', ('shelves_', 5, 126, 200, 5, ('cloth', 'jars', 'cloth', 'books', 'jars')), E, 724, 0, 270); A('s123', 'barrack', W + 82, S, 0, 0)
    # cases along the wall, a place to count, chests
    for k, y in enumerate((590, 440, 290)): A('s123', ('showcase_', k + 1, 110), W, y, 0, 90); A('s23', ('hang_', (3, 4, 1)[k], 92, 110), W, y, 306, 90)
    A(ALL, ('as_', 'oak_desk', 4), X + 68, N - 28, 0, 180); A('s123', 'scales', X + 84, N - 26, 52.6, 180); A('s123', 'oak_chair_4', X + 68, N - 90, 0, 4); A('s23', ('hang_', 4, 130, 110), X + 60, N, 330, 180)
    A('s01', 'coffer_empty', W + 140, N, 0, 180); A('s23', 'coffer_shut', W + 140, N, 0, 180); A('s23', ('rugr_', 4, 190, 270), X - 6, 500, .2, 0)
    [A('s1', 'candelabrum', x, y) for x, y in ((X + 170, 330), (X - 180, 730))]; [A('s23', 'candelabrum', x, y) for x, y in ((X + 226, 330),)]; A('s123', ('lantern_', 150.), X, 500, 400, 20); [A('s23', ('sconce_', 3), *q) for q in ((W, 515, 150, 90), (W, 365, 150, 90), (X - 40, N, 160, 180), (E, 620, 160, 270))]
    # as he finds it: somebody was here before him, a long time ago
    for p, x, y, h, *s in (('stones_b', X + 130, 300, 40, .8), ('drift_m', W, 480, 90, .9), ('drift_m', X, S, 0, 1.), ('drift_s', E, 520, 270, 1.), ('ribfall', W + 96, 330, 80, .6), ('stones_a', X + 200, 640, 80, .7), ('drift_m', E, 690, 270, .8)): A('s0', p, x, y, 0, h, *s)
    A('s0', 'coffer_empty', W + 2, 530, 0, 90); [A('s0', 'iciclerow', *q) for q in ((W, 420, 190, 90), (E, 620, 190, 270), (X, S, 190, 0))]; A('s1', 'bucket', W + 110, 650, 0, 0)
    A(ALL, ('tapestry_', 2, 112, 196), E, way, 204, 270)  # and nothing at all behind it


def tower():
    W, E, S, N = C.HOUSE['TW'][:4]; Z = C.DECK; A = lambda st, p, x, y, z=0, h=0, s=1., **k: D(st, p, x, y, Z + z, h, s, at='tw', **k); X, Y, r = (W + E) / 2, (S + N) / 2, (1500 - Z) / 5
    A(ALL, 'warden', X, Y + 30, 0, 180, 1.1); A('s23', 'wardenlight', X, Y + 30, 0, 180, 1.1); [A('s23', ('lantern_', d), X + x, Y + y, 803, 0) for d, x, y in ((130., 60, 50), (330., -60, 40), (520., 0, -60))]; A('s1', ('lantern_', 420.), X, Y - 40, 803, 0)
    A('s123', ('shelves_', 1, 126, 190, 5, ('books', 'books', 'jars', 'books', 'cloth')), W, Y, 0, 90); A('s123', 'bookcase_low', X, N, 0, 180); A('s123', ('rugr_', 1, 150, 210), X, Y - 10, .2, 0); A('s23', 'planter', W + 70, S, 0, 0, .9); A('s23', ('hang_', 1, 80, 150), E - 30, S, 320, 0)
    # up along the walls: a light and something to look at on every flight and every landing
    for k, (x, y, h) in enumerate(((E, Y, 270), (X, N, 180), (W, Y, 90), (X, S, 0))):
        z = r * (k + .5); d = math.radians(h); u = (math.cos(d), -math.sin(d)); A('s23', ('sconce_', 1), x + u[0] * 62, y + u[1] * 62, z + 150, h); A('s0', 'iciclerow', x, y, z + 210, h)
        A('s123', ('hang_', (1, 0, 2, 5)[k], 104, 120 if k < 3 else 100), x - u[0] * 30, y - u[1] * 30, z + (250 if k < 3 else 205), h)
    for k, (x, y, h) in enumerate(((E - 55, N, 180), (W, N - 55, 90), (W + 55, S, 0), (E, S + 55, 270))): A('s123', ('hang_', (4, 3, 1, 0)[k], 60, 110), x, y, r * (k + 1) + (240 if k < 3 else 130), h)
    for p, x, y, h, *s in (('drift_m', W, 3330, 90, .9), ('drift_s', X, N, 180, 1.), ('stones_a', X - 100, Y + 90, 20, .7), ('snowmound', X - 110, Y - 60, 60, .7), ('drift_s', E - 40, S, 0, .8), ('drift_m', W + 90, N, 180, .9)): A('s0', p, x, y, 0, h, *s)
    [A('s0', 'drift_s', *q) for q in ((E - 2, N - 60, r, 270, .7), (W + 2, N - 52, 2 * r, 90, .7), (W + 2, S + 56, 3 * r, 90, .7), (E - 2, S + 60, 4 * r, 270, .7))]; A('s1', 'timberstack', W + 50, 3160, 0, 90, .7)


def observatory():
    W, E, S, N = C.HOUSE['O'][:4]; Z = 1500; A = lambda st, p, x, y, z=0, h=0, s=1., **k: D(st, p, x, y, Z + z, h, s, at='o', **k); X, Y = (W + E) / 2, (S + N) / 2; G = C.WINDOWS
    for w in G:
        if w['n'] == 'O': on, h, _ = dress.side(W, E, S, N, w['side']); [D(st, ('glass_', w['w'], w['sill'], w['spring'], w['top'], q), *on(w['at']), 0, h, at='o') for st, q in (('s0', 'broken'), ('s123', 'whole'))]
    # the sky first: the telescope at the corner window, and the planets over a round of carpet
    A('s123', ('rugr_', 1, 250, 360), X - 20, Y - 10, .2, 0); A('s23', 'orrery', X, Y, 640, 0); A('s3', 'orrerylight', X, Y, 640, 0); A('s1', ('lantern_', 330.), X, Y, 640, 0)
    # charts
    A('s123', ('as_', 'oak_table', 1), X - 10, Y + 10, 0, 0); A('s123', 'armillary', X + 200, N - 80, 0, 20); A('s123', ('row_', 'books', 40, 20, 3, 1), X - 50, Y + 26, 52.6, 160); A('s123', 'candlecluster', X + 34, Y + 14, 52.7, 0, .8)
    A('s123', 'chartchest', E, 3600, 0, 270); A('s123', 'starglobe', E - 60, 3480, 0, 0)
    # the warm corner under the stairs' far side: a stove, two deep chairs, books within reach
    A('s123', 'stove', W + 200, S, 0, 0); A('s123', 'stoveglow', W + 200, S, 0, 0); A('s123', ('basket_', 1, 'logs'), W + 262, S + 30, 0, 30); A('s123', ('shelves_', 1, 126, 214, 6, ('books', 'cloth', 'books', 'books', 'jars', 'books')), X + 60, S, 0, 0); A('s123', ('bigbooks_',), W + 44, 3292, 0, 20); A('s23', ('rugr_', 1, 110, 160), W + 140, S + 140, .3, 0)
    A('s123', ('shelves_', 1, 126, 200, 5, ('books', 'jars', 'books', 'cloth', 'books')), W, 3381, 0, 90); A('s123', ('hang_', 1, 90, 130), W, S + 62, 280, 90); A('s23', ('hang_', 1, 110, 170), E, 3640, 290, 270); A('s123', 'windowbench', X + 96, N, 0, 180, .8)
    [A('s23', ('sconce_', 1), *q) for q in ((X - 60, S, 160, 0), (E, 3440, 160, 270), (X + 160, S, 160, 0))]; [A('s23', 'planter', W + 24, 3206, 0, 90, .8)]
    A('s123', ('hang_', 1, 180, 200), E, 3240, 330, 270); A('s0', 'iciclerow', E, 3240, 300, 270); A('s0', 'iciclerow', E, 3120, 300, 270)
    # as he finds it
    for p, x, y, h, *s in (('drift_l', X - 6, N, 180, 1.), ('drift_l', W, 3206, 90, .8), ('drift_m', W, 3400, 90), ('snowflat', X - 40, Y + 40, 30, .8), ('snowmound', X - 90, Y - 90, 20, .8), ('stones_a', X + 130, Y + 130, 60, .8), ('ribfall', X - 120, S + 120, 80, .7), ('drift_m', E, 3600, 270), ('drift_m', X, S, 0), ('drift_s', X + 150, S, 0)): A('s0', p, x, y, 0, h, *s)
    [A('s0', 'iciclerow', *q) for q in ((X, N, 340, 180), (X + 200, N, 340, 180), (W, 3381, 330, 90), (E, 3560, 300, 270), (X - 20, S, 300, 0))]
    A('s3', 'floorring', X, Y, 0, 0, 1.) ; A('s3', 'ghostcandles', X, Y, 330, 40, .7)


def balcony():
    W, E, S, N = C.HOUSE['BA'][:4]; A = lambda st, p, x, y, z=0, h=0, s=1., **k: D(st, p, x, y, z, h, s, at='ba', **k); X, Y = (W + E) / 2, (S + N) / 2
    [A(ALL, 'warden', W + 40, y, 0, 270) for y in (S + 52, N - 52)]; [A('s23', 'wardenlight', W + 40, y, 0, 270) for y in (S + 52, N - 52)]
    A('s123', 'brazier', X - 40, Y + 170, 0, 0); A('s0', 'snowmound', X - 40, Y + 170, 0, 0, .8); A(ALL, 'gardenbench', X + 42, N - 60, 0, 180, .9); A(ALL, 'gardenbench', X + 22, S + 66, 0, 0, .9)
    for st, b in (('s01', True), ('s23', False)): A(st, ('fir_', 150, True, 7), E - 34, S + 90); A(st, ('fir_', 160, True, 8), E - 34, N - 90)
    A('s0', ('gardenlamp_', False), W + 50, Y - 110); A('s123', ('gardenlamp_',), W + 50, Y - 110); A('s123', ('rugr_', 5, 110, 160), X + 40, Y - 190, .3, 90)
    for p, x, y, h, *s in (('drift_m', E, S + 200, 270, .8), ('drift_m', E, N - 200, 270, .8), ('snowflat', X, Y, 40, .6)): A('s0', p, x, y, 0, h, *s)
    [A('s123', 'drift_s', x, y, 0, h, .8) for x, y, h in ((E, S + 190, 270), (E, N - 180, 270))]


def low_way():
    x0, x1, S, N = C.HOUSE['HW'][:4]; A = lambda st, p, x, y, z=0, h=0, s=1., **k: D(st, p, x, y, z, h, s, at='hw', **k); Y = (S + N) / 2
    A('s123', ('runner_', 74, 1000), (x0 + x1) / 2 - 40, Y, .2, 90); A(ALL, ('tapestry_', 1, 112, 196), -1044, S, 200, 0); A('s123', ('tapestry_', 0, 150, 130), -1416, N, 180, 180); A('s123', ('hang_', 3, 90, 120), -1100, N, 180, 180); A('s23', ('sconce_', 3), -1018, N, 140, 180)
    for p, x, y, h, *s in (('drift_s', -1080, N, 180, .9), ('drift_s', -1420, S, 0, .9), ('drift_s', -2060, N, 180, .8), ('drift_s', -1760, S, 0, .8)): A('s0', p, x, y, 0, h, *s)
    [A('s0', 'iciclerow', x, y, 200, h, .6) for x, y, h in ((-1390, N, 180), (-1130, N, 180), (-1700, S, 0), (-1950, N, 180))]


def secrets():
    "Three ways that aren't on any plan. A cloth or a curtain of water over each end, and something small to find in each."
    A = lambda st, p, x, y, z=0, h=0, s=1., at='q1', **k: D(st, p, x, y, z, h, s, at=at, **k); r = C.HOUSE
    # behind the fall
    q = r['Q1']; X = (q[0] + q[1]) / 2; A(ALL, ('pillow_heap', 1), q[0] + 60, q[2] + 60, 0, 40); A(ALL, ('basket_', 1, 'books'), q[1] - 40, q[2] + 40, 0, 0) ; A(ALL, ('rugr_', 2, 150, 200), X, (q[2] + q[3]) / 2, .2, 90); A(ALL, 'candlecluster', q[1] - 60, q[2] + 90, 0, 0, .9); A(ALL, 'glowcaps', q[1], q[3] - 60, 0, 270, 1.4); A(ALL, 'glowcapslight', q[1], q[3] - 60, 0, 270, 1.4); A(ALL, 'glowcaps', X - 104, q[2], 90, 0, 1.2); A(ALL, ('tapestry_', 2, 130, 120), X + 20, q[2], 190, 0)
    def along(n, at, lo, hi, axis, z=lambda u: 0., skip=()):
        "Mushrooms down both sides of a passage, never further apart than a stride or three."
        a = r[n]; m = max(1, math.ceil((hi - lo) / 230))
        for side in (0, 1):
            for k in range(m):
                u = lo + (hi - lo) * (k + .5) / m + (28 if side else -28); x, y, h = (u, a[2 + side], 180 * side) if axis == 'x' else (a[side], u, 90 + 180 * side)
                if any(abs(u - b) < 70 and side == c for b, c in skip): continue
                v = z(u) + (0, 62, 104, 30)[(k * 2 + side) % 4]; A(ALL, 'glowcaps', x, y, v, h, 1.2, at=at); A(ALL, 'glowcapslight', x, y, v, h, 1.2, at=at)
    along('Q1b', 'q1b', -4140, -3170, 'x'); along('Q1c', 'q1c', -630, -230, 'y'); A(ALL, ('hang_', 5, 116, 196), -4200, r['WL'][2], 204, 0, at='wl')
    # up to the treasury from below, inside the wall
    q = r['S3']; up = lambda y: C.DECK * (q[3] - y) / (q[3] - q[2])
    along('S3', 's3', 310, 1330, 'y', lambda u: max(0., min(C.DECK, up(u))))
    A(ALL, ('mirror_', 4), q[1], 248, C.DECK, 270, .8, at='s3b'); along('S3b', 's3b', -1530, -1100, 'x', lambda u: C.DECK)
    # from beside the throne to the far end of everything: whoever used it hung a coat there and never came back for it
    q = r['Q2']; A(ALL, ('tapestry_', 3, 116, 196), -2560, C.HY1, 204, 180, at='he4'); A(ALL, 'pegs6', q[1], 3300, 120, 270, 1., at='q2'); A(ALL, 'peg_cloak', q[1] - 1, 3282, 120, 270, 1., at='q2'); A(ALL, 'shoes_gud', q[1] - 18, 3330, 0, 250, .9, at='q2')
    along('Q2', 'q2', 2990, 3880, 'y', skip=((3300, 1),)); along('Q2b', 'q2b', -2500, -1080, 'x')
    A(ALL, ('tapestry_', 1, 116, 196), r['Q2b'][1], 3948, 204, 90, at='xfw0')  # it hangs in the last chamber, over the way out, so it is drawn with that


def furnish(): garden(); treasury(); tower(); observatory(); balcony(); low_way(); secrets()
