"""What the six rooms, the garden, the treasury and the tower are furnished with. dress.py explains how: a switch of the room, a prop, a
place, the way it looks. dark0_ is a room that was opened and not lit yet, lit0_ from then on, early0_ until she moves in, home0_ from
then on, fine0_ once the room is whole again. Order: 0 linen, 1 bedchamber, 2 stillroom, 3 smithy, 4 cellar, 5 well."""
import sys
import castle as C
dress = sys.modules['dress']; D = dress.D  # dress.py calls this at its end


def openings(n, s, secret=True):
    "The doorways and windows in one wall of a room: from, to, foot, top."
    r = C.HOUSE[n]; k = 'x0 x1 y0 y1'.split().index(s); o = k ^ 1; lo, hi = (2, 3) if k < 2 else (0, 1); out = [(w['at'] - w['w'] / 2, w['at'] + w['w'] / 2, w['sill'], w['top']) for w in C.WINDOWS if w['n'] == n and w['side'] == s]
    for m, q in C.HOUSE.items():
        if not secret and m[0] in 'QS' and m not in C.ROOM: continue
        if m != n and abs(q[o] - r[k]) < 2 and q[hi] > r[lo] and q[lo] < r[hi] and C.Z0.get(m, 0) < q[4] and q[4] > C.Z0.get(n, 0): out.append((q[lo], q[hi], C.Z0.get(m, 0), q[4]))
    return out
def room(i, panel=112, glass=True):
    "What all six have in common: panelling and painted plaster when she moves in, a painted vault and a crest over the door when the room is whole; and the windows in each of their states."
    n = C.ROOM[i]; r = C.HOUSE[n]; mid = ((r[0] + r[1]) / 2, (r[2] + r[3]) / 2); at = dict(at=n.lower())
    for s in ('x0', 'x1', 'y0', 'y1'):
        on, h, (lo, hi) = dress.side(*r[:4], s); O = openings(n, s); doors = [(a - (16 if b - a < 100 else 3), b + (16 if b - a < 100 else 3)) for a, b, z, t in O if z < 5]; win = [(a - 5, b + 5, z) for a, b, z, t in O if z >= 5]
        for a, b in dress.runs(lo + 13, hi - 13, doors + [w[:2] for w in win if w[2] < panel + 6], 16):
            for k in range(m := max(1, round((b - a) / 240))): u, w = a + (b - a) * (k + .5) / m, (b - a) / m; D(f'home{i}_', ('as_', ('wainscot_', round(w, 1), panel - 34), i), *on(u), 34, h, **at)
        for a, b, z in win:
            if 60 < z < panel + 6: D(f'home{i}_', ('as_', ('wainscot_', round(b - a, 1), z - 38), i), *on((a + b) / 2), 34, h, **at)
        D(f'home{i}_', ('skin_', n, s, i, panel), *mid, 0, 0, **at)
        for a, b, z, t in openings(n, s, False):
            if z < 5 and b - a < 100: D(f'fine{i}_', ('overdoor_', i), *on((a + b) / 2), t + 20, h, **at)
    for w in C.WINDOWS:
        if w['n'] == n and glass:
            on, h, _ = dress.side(*r[:4], w['side'])
            for st, q in ((f'dark{i}_', 'broken'), (f'lit{i}_', 'whole')): D(st, ('glass_', w['w'], w['sill'], w['spring'], w['top'], q), *on(w['at']), 0, h, **at)
    D(f'fine{i}_', ('ceil_', n, i), *mid, 0, 0, **at)
def ruin(i, *more):
    "Snow and fallen stone: prop, x, y, h[, scale]."
    [D(f'dark{i}_', p, x, y, 0, h, *s, at=C.ROOM[i].lower()) for p, x, y, h, *s in more]


def bedchamber():
    i = 1; W, E, S, N = C.HOUSE['LQ'][:4]; l, e, h, f = 'lit1_', 'early1_', 'home1_', 'fine1_'; A = lambda st, p, *a, **k: D(st, p, *a, at='lq', **k); door, fire = 2702, -1439
    room(i)
    # the first thing he sees: the bed, straight ahead, under a roof of painted night
    A(l, ('fourposter_', i), E - 6, door, 0, 270); A(l, ('rugr_', i, 236, 344), -1490, door, .2, 90); A(l, ('pendant_', i, 180.), fire, 2652, 308)
    # by the window: curtains, books, cushions, something green
    A(l, ('drape_', i, 236, 330), -1266, N - 2, 400, 180); A(l, ('shelves_', i, 126, 214, 6, ('books', 'books', 'cloth', 'books', 'jars', 'books')), E, 2922, 0, 270); A(l, ('pillow_heap', i), -1190, 2966, 0, 160); A(h, ('basket_', i, 'wool'), -1140, 2830, 0, 30, .8); A(h, 'planter', -1310, N - 16, 0, 180, .9)
    # his desk, under the papers that hang on the wall
    A(l, ('as_', 'oak_desk', i), -1465, N - 28, 0, 180); A(l, 'oak_chair_1', -1465, 2922, 0, 4); A(h, ('row_', 'books', 46, 22, 5, i), -1505, N - 6, 52.6, 180)
    # the bath, behind a screen, near the fire
    A(l, ('bath_', i), -1730, 2382, 0, 90); A(l, ('as_', ('screen_', 150, 150), i), -1625, 2385, 0, 90); A(h, ('rugr_', i, 110, 160), -1682, 2395, .25, 0); A(h, ('basket_', i, 'cloth'), -1670, 2500, 0, 70, .9)
    # dressing: the long glass, a cupboard, a stool. The wardrobe opens, so it is a thing of its own
    A(l, ('mirror_', i), -1108, 2376, 0, 310); A(h, 'oak_stool_1', -1190, 2440, 0, 130); A(l, ('cabinet_', i, 120, 92, 34, 3, 'cloth'), -1220, S, 0, 0)
    # the fire
    A(l, ('hearth_', i), fire, S, 0, 0); A(h, ('basket_', i, 'logs'), -1572, 2340, 0, 20); A(l, 'footstool', -1498, 2432, 0, 50)
    # the walls
    A(h, ('hang_', i, 190, 190), W + 9, 2840, 330, 90); [A(f, ('sconce_', i), x, S, 150, 0) for x in (-1582, -1308)]; [A(f, ('sconce_', i), E, y, 170, 270) for y in (2560, 2844)]; [A(e, ('drape_', i, 100, 214, False), W, y, 220, 90) for y in (2420, 2834)]; A(f, 'bust', -1560, N - 22, 0, 180)
    ruin(i, ('drift_l', -1266, N, 180), ('drift_m', -1080, 2510, 270), ('snowmound', -1280, 2880, 30, .8), ('stones_a', -1610, 2860, 40), ('stones_b', -1710, 2420, 100), ('drift_l', W, 2498, 90), ('drift_m', -1530, S, 0), ('drift_m', -1190, S, 0), ('ribfall', -1360, 2490, 70, .8), ('snowmound', -1600, 2570, 0, .7), ('drift_m', E, 2910, 270), ('drift_s', -1780, N, 180), ('drift_m', W, 2850, 90)); A('dark1_', 'iciclerow', -1266, N - 8, 330, 180)


def smithy():
    i = 3; W, E, S, N = C.HOUSE['FG'][:4]; l, e, h, f = 'lit3_', 'early3_', 'home3_', 'fine3_'; A = lambda st, p, *a, **k: D(st, p, *a, at='fg', **k); door, axis = 942, (W + E) / 2
    room(i)
    # straight ahead: the forge under its hood, the bellows at its side
    A(l, 'forgehood', E, door, 0, 270); A(l, 'bellows', -1424, 1083, 0, 0); A(l, 'hoist', axis + 20, 978, 488, 0); A(l, 'barstock', E, 1262, 0, 270)
    # south: trap bench, wheel, blades, shelves
    A(l, ('shelves_', i, 126, 214, 6, ('tools', 'tools', 'jars', 'tools', 'jars', 'tools')), -1580, S, 0, 0); A(l, 'bladebarrel', -1760, 672, 0, 20); A(l, 'woodpile', -1980, S + 4, 0, 0); A(h, ('basket_', i, 'cloth'), -1764, 640, 0, 0, .7)
    # north: the armourer's side, and a settle for whoever is waiting for something to be mended
    A(l, 'armsrack', -1712, N, 0, 180); A(h, 'armour', -2064, 1284, 0, 135); A(h, 'horsebrasses', W + 6, 1130, 226, 90); A(h, ('rugr_', i, 150, 220), -1976, 1128, .2, 0); A(h, 'oak_side', -2070, 1034, 0, 0); A(h, ('row_', 'jars', 20, 14, 7, i), -2066, 1042, 46, 90); A(h, 'armour', -1440, 1290, 0, 200, .96)
    A(l, 'apron', -1625, door, .2, 90); A(l, ('as_', 'oak_table', i), -1850, 826, 0, 0); A(l, ('row_', 'tools', 60, 16, 5, i), -1884, 832, 52.6, 0); A(h, ('row_', 'tools', 44, 16, 9, i), -1816, 846, 52.6, 0); A(l, 'lantern_h', -1850, 826, 430, 0, .9); A(h, 'oak_stool_3', -1960, 826, 0, 90); A(h, ('basket_', i, 'logs'), -1498, 1100, 0, 0, .9)
    # the walls
    A(h, 'crossed_axes', W + 6, 726, 218, 90); A(h, 'antlers', -1860, N - 6, 232, 180); [A(f, ('sconce_', i), *q) for q in ((W, 1026, 168, 90), (-1950, S, 176, 0), (-1660, S, 176, 0), (E, 1160, 178, 270))]; A(l, ('pendant_', i, 190.), -1964, 1130, 300)
    ruin(i, ('snowmound', -1470, 942, 90, .9), ('drift_m', E, 1190, 270), ('stones_a', -1640, 1080, 30), ('stones_b', -1990, 830, 100), ('drift_m', -1560, S, 0), ('drift_m', -1720, N, 180), ('drift_s', W, 1050, 90), ('stones_b', -1500, 720, 200), ('drift_s', -1376, S, 0), ('snowflat', -1700, 940, 90, .7), ('drift_s', -1560, N, 180))
    A('dark3_', 'iciclerow', E - 156, 942, 174, 270); A('dark3_', 'forgehood', E, door, 0, 270); A('dark3_', 'hoist', axis + 20, 978, 488, 0); A('dark3_', 'drift_l', E, 830, 0, 270, .8); A('dark3_', 'drift_s', E, 1030, 0, 270)


def linen():
    i = 0; W, E, S, N = C.HOUSE['SW'][:4]; l, e, h, f = 'lit0_', 'early0_', 'home0_', 'fine0_'; A = lambda st, p, *a, **k: D(st, p, *a, at='sw', **k); mid = (W + E) / 2
    room(i)
    # straight ahead: the loom against the light, the sea to both sides of it
    A(l, 'loom', -3240, N - 24, 0, 180); [A(l, 'windowbench', x, N, 0, 180, .92) for x in (-3446, -3034)]; [A(l, ('drape_', i, 146, 330), x, N - 2, 404, 180) for x in (-3440, -3240, -3040)]; A(l, ('drape_', i, 176, 330), W + 2, 3614, 404, 90)
    A(l, ('rugr_', i, 210, 330), -3140, 3330, .2, 0); A(l, ('pendant_', i, 170.), mid, 3416, 316)
    # east: cloth, and what it is for
    A(h, ('threadwall_', i, 134, 76), E, 3482, 146, 270); A(l, ('mirror_', i), E - 34, 3640, 0, 258); A(h, 'mannequin', -3000, 3690, 0, 215); A(h, ('basket_', i, 'cloth'), -2950, 3576, 0, 0, .9)
    # west: a chair in the light from the window, a frame with something begun in it
    A(l, 'embroidery', -3452, 3650, 0, 330); A(h, ('basket_', i, 'wool'), -3568, 3700, 0, 0, .9); A(l, 'footstool', -3462, 3560, 0, 100); A(l, ('shelves_', i, 110, 214, 6, ('cloth', 'cloth', 'thread', 'cloth', 'jars', 'cloth')), W, 3446, 0, 90)
    A(e, ('as_', 'oak_settle', i), W, 3170, 0, 90); A(e, ('row_', 'cloth', 90, 40, 8, i), W + 32, 3170, 44, 90)
    # south: silks over a rail, above whoever is standing there
    A(l, ('silkrail_', 190, 104, 3), -3334, S, 246, 0); A(h, ('hang_', i, 170, 170), E - 9, 3190, 350, 270)
    A(f, 'bust', E - 26, 3112, 0, 270); [A(f, ('sconce_', i), *q) for q in ((W, 3240, 176, 90), (E, 3062, 176, 270), (-3060, S, 176, 0), (E, 3560, 176, 270))]
    ruin(i, ('drift_l', -3440, N, 180), ('drift_l', -3060, N, 180), ('drift_m', W, 3610, 90), ('drift_m', W, 3400, 90), ('snowmound', -3230, 3600, 20, .9), ('stones_a', -3060, 3420, 60), ('stones_b', -3480, 3480, 120), ('drift_m', E, 3560, 270), ('drift_m', E, 3230, 270), ('drift_m', -3390, S, 0), ('drift_s', -2990, S, 0), ('snowflat', -3180, 3330, 90, .6))


def stillroom():
    i = 2; W, E, S, N = C.HOUSE['ST'][:4]; l, e, h, f = 'lit2_', 'early2_', 'home2_', 'fine2_'; A = lambda st, p, *a, **k: D(st, p, *a, at='st', **k); mx, my = (W + E) / 2, (S + N) / 2
    room(i)
    # straight ahead: copper
    A(l, 'still', -2236, S, 0, 0); A(l, 'seedchest', -1900, S, 0, 0); A(h, ('row_', 'jars', 130, 24, 4, i), -1900, S + 22, 156.5, 0)
    # the long table, and what sets above it
    A(l, ('as_', 'oak_long', i), mx, 230, 0, 0); A(l, 'dipbeam', mx, 230, 488, 0); A(l, ('row_', 'jars', 60, 18, 6, i), -2150, 214, 52.6, 0); A(l, ('row_', 'jars', 44, 14, 9, i), -1920, 262, 52.6, 180); A(h, ('basket_', i, 'cloth'), -2020, 236, 52.6, 20, .6)
    [A(st, ('herbrail_', 210, d, q), x, y, z, t) for st, d, q, x, y, z, t in ((l, 116, 2, mx, 60, 484, 90), (h, 116, 5, mx, 420, 484, 90))]
    # west: potions, and the shelf his thumbs are on
    A(l, ('shelves_', i, 112, 214, 6, ('jars', 'jars', 'bottles', 'jars', 'bottles', 'jars')), W, -66, 0, 90)
    # east: her bed behind its curtains, the bees, a stool in the warm
    A(l, ('shelves_', i, 126, 214, 6, ('jars', 'cloth', 'jars', 'jars', 'bottles', 'jars')), E, -60, 0, 270); A(e, ('as_', 'oak_settle', i), E, 480, 0, 270); A(e, ('row_', 'cloth', 90, 40, 5, i), E - 32, 480, 44, 270)
    A(l, ('rugr_', i, 190, 270), -1890, 440, .2, 0); A(h, 'herbtable', -1960, N - 34, 0, 180, .9)
    A(l, ('pendant_', i, 170.), -2190, 420, 330); A(h, ('hang_', i, 150, 150), -1950, N - 9, 330, 180); A(f, 'hangbasket', -1790, 90, 456, 0); [A(f, ('sconce_', i), *q) for q in ((W, 150, 176, 90), (E, 90, 176, 270), (-2060, S, 200, 0))]; A(l, ('sconce_', i), -2090, N, 176, 180)  # by the picture that hangs there (annex_paintings.py)
    ruin(i, ('drift_l', W, 380, 90), ('drift_m', W, 60, 90), ('snowmound', -2050, 320, 30, .8), ('stones_a', -1840, 60, 70), ('stones_b', -2200, 100, 20), ('drift_l', -2010, S, 0), ('drift_m', E, 190, 270), ('drift_m', E, -80, 270), ('drift_m', -1950, N, 180), ('snowflat', -2130, 40, 60, .6), ('drift_s', -2320, S, 0), ('drift_m', -1760, N, 180))


def cellar():
    i = 4; W, E, S, N = C.HOUSE['CR'][:4]; l, e, h, f = 'lit4_', 'early4_', 'home4_', 'fine4_'; A = lambda st, p, *a, **k: D(st, p, *a, at='cr', **k); door = -2332; mx = (W + E) / 2
    room(i)
    # straight ahead: a wall of bottles with the light behind them, and two casks with gardens on their faces
    A(l, ('bottlewall_', 300, 214, 2, 6), door, N, 0, 180); A(l, ('cask_', 84, i), -2066, N, 0, 180); A(l, ('cask_', 62, i), -1882, N, 0, 180)
    # a table for two, laid
    A(l, ('as_', 'oak_table', i), -2010, 3432, 0, 90); A(l, ('row_', 'bottles', 24, 21, 3, i), -2010, 3432, 52.6, 90); A(l, 'candelabrum', -1960, 3560, 0, 0); A(h, 'tablelife', -2010, 3478, 52.6, 90)
    A(l, ('rugr_', i, 230, 330), -2230, 3390, .2, 0); A(l, ('pendant_', i, 170.), mx, 3416, 330)
    A(h, ('hang_', i, 170, 170), -1900, S + 9, 350, 0); A(h, ('mirror_', i), W + 40, 3660, 0, 60)
    [A(f, ('sconce_', i), *q) for q in ((E, 3206, 180, 270), (E, 3600, 180, 270), (W, 3480, 180, 90), (-2250, S, 176, 0))]
    ruin(i, ('drift_l', W, 3560, 90), ('drift_l', -2100, N, 180), ('snowmound', -2090, 3380, 20, .9), ('stones_a', -2260, 3640, 70), ('stones_b', -1900, 3560, 150), ('drift_m', E, 3650, 270), ('drift_m', E, 3180, 270), ('drift_m', W, 3180, 90), ('drift_l', -2060, S, 0), ('snowflat', -2330, 3240, 80, .6), ('drift_m', -2378, N, 180), ('drift_m', E, 3420, 270))


def well():
    i = 5; W, E, S, N = C.HOUSE['WL'][:4]; l, e, h, f = 'lit5_', 'early5_', 'home5_', 'fine5_'; A = lambda st, p, *a, **k: D(st, p, *a, at='wl', **k); door, mx, my = -3738, (W + E) / 2, (S + N) / 2
    room(i)
    # straight ahead: water out of the wall, shell to shell. In the ruin it is dry
    for st in ('dark5_', l): A(st, 'wallfountain', door, S, 0, 0)
    A(l, 'grotto', W, -76, 0, 90); A(l, 'shellshelf', -3974, S, 0, 0); A(h, ('netdrape_', 210, 120, 4), -3974, S, 224, 0)
    # over the well: a boat, in case
    [A(st, 'rowboat', mx, my, 486, 90) for st in ('dark5_', l)]; A(l, ('pendant_', i, 170.), -3790, 440, 330)
    # west, under the high windows; and north
    A(l, ('shelves_', i, 126, 200, 6, ('shells', 'jars', 'shells', 'cloth', 'shells', 'bottles')), W, 492, 0, 90); A(h, ('basket_', i, 'cloth'), W + 26, 380, 0, 0); A(e, ('as_', 'oak_bench', i), W + 14, 110, 0, 90); A(h, ('netdrape_', 180, 110, 7), -4230, N, 226, 180)
    A(h, 'planter', E - 26, 440, 0, 270, .9); A(h, ('basket_', i, 'cloth'), E - 24, 356, 0, 0); A(h, ('hang_', i, 170, 170), E - 9, 300, 340, 270); A(h, ('rugr_', i, 150, 220), -4150, -76, .2, 0); A(l, ('cabinet_', i, 104, 88, 32, 2, 'shells'), E, 232, 0, 270)
    [A(f, ('sconce_', i), *q) for q in ((W, 130, 176, 90), (-3850, N, 176, 180), (E, 158, 190, 270), (W, 320, 176, 90))]; A(f, 'hangbasket', -4230, 210, 330, 0)
    ruin(i, ('drift_l', W, 380, 90), ('drift_l', W, 40, 90), ('drift_m', -4150, N, 180), ('drift_m', -4010, S, 0), ('stones_a', -3880, 460, 60), ('stones_b', -4090, 470, 110), ('drift_m', E, 330, 270), ('drift_m', E, 80, 270), ('drift_s', -3900, N, 180), ('snowflat', -3730, 330, 90, .6), ('drift_m', -4210, S, 0))
    A('dark5_', 'iciclerow', door, S + 8, 296, 0, .8); [A('dark5_', 'iciclerow', W + 4, y, 226, 90, .5) for y in (40, 380)]


def furnish(): bedchamber(); smithy(); linen(); stillroom(); cellar(); well()
