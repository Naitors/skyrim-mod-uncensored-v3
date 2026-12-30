"""The plan of the castle (version 3): which rooms there are, how high, on which level, how they join, and where everything
that stood in the old plan stands now. Numbers only; tools/shell.py builds it, tools/navmesh.py walks it.

Units: 70 to a metre. x east, y north, z up. The way of the raid keeps its old line and lengths; the building grew around it."""
import math

DECK, SLAB = 672, 32            # the gallery floor, and how thick it is
HX0, HX1, HY0, HY1 = -3848, -2168, 717, 2967   # the great hall
HCX = (HX0 + HX1) / 2           # its middle line
BAY = 450; BAYS = 5
MID = [HY0 + BAY * (i + .5) for i in range(BAYS)]             # 942, 1392 (the way in), 1842 (the hearth), 2292, 2742 (the throne)
ROW_E, ROW_W = -2428, -3648     # the two rows of columns under the gallery
N_DECK, S_DECK = 2747, 957       # where the gallery ends, north and south
CROWN = 1540; SPRING = 860

# name: x0, x1, y0, y1, height it ends at, style, navmesh island (1 raiders, 2 nook, 3 house, 0 nobody but him)
DUNGEON = {
    'P2': (-672, -288, -448, -256, 224, 'rough', 1), 'PC': (-288, -150, -448, -256, 224, 'rough', 1), 'P1': (-150, 150, -448, 0, 540, 'rough', 1),
    'A': (-480, 480, 0, 608, 720, 'blocks', 1), 'AB': (-96, 96, 608, 672, 240, 'blocks', 1),
    'B0': (-160, 160, 672, 884, 320, 'blocks', 1), 'B': (-420, 420, 884, 1740, 980, 'blocks', 1), 'B1': (-160, 160, 1740, 1960, 320, 'blocks', 1), 'B2': (-420, 420, 1960, 2208, 980, 'blocks', 1),
    'BC1': (420, 468, 1088, 1216, 208, 'blocks', 1), 'BC2': (420, 468, 1536, 1664, 208, 'blocks', 1), 'C': (468, 1044, 1024, 1728, 288, 'blocks', 1),
    'BE': (-468, -420, 864, 960, 192, 'rough', 2), 'E': (-980, -468, 736, 1216, 224, 'rough', 2),
    'W1': (-916, -820, 1216, 3264, 176, 'rough', 0), 'W2': (-820, -448, 2656, 2752, 176, 'rough', 0), 'W4': (-1012, -916, 2960, 3120, 176, 'rough', 0),
    'BD': (-112, 112, 2208, 2272, 256, 'blocks', 1), 'D1': (-448, 448, 2272, 2400, 384, 'blocks', 1), 'D': (-448, 448, 2400, 3040, 980, 'blocks', 1), 'D2': (-448, 448, 3040, 3168, 384, 'blocks', 1),
    'N1': (-544, -448, 2400, 2528, 224, 'rough', 1), 'N2': (448, 544, 2400, 2528, 224, 'rough', 1), 'N8': (-544, -448, 2912, 3040, 224, 'rough', 1), 'N5': (448, 544, 2912, 3040, 224, 'rough', 1),
    'DF': (-128, 128, 3168, 3264, 288, 'blocks', 1), 'F': (-1050, 1050, 3264, 5364, 1540, 'blocks', 1),
}
HOUSE = {
    'HW': (HX1, -916, 1344, 1440, 208, 'castle', 3), 'H': (HX0, HX1, HY0, HY1, CROWN, 'castle', 3), 'HE': (HX0 - 44, HX0, 1762, 1922, 208, 'castle', 0),
    'HF': (HX1, -2104, 894, 990, 192, 'castle', 3), 'FG': (-2104, -1334, 628, 1328, 490, 'forge', 3),
    'HL': (HX1, -1824, 2654, 2750, 192, 'castle', 3), 'LQ': (-1824, -1054, 2302, 3002, 490, 'chamber', 3), 'MC': (-1728, -1600, 3002, 3162, 176, 'rough', 3),
    # beside the great hearth: the kitchen, a warm nook and a pantry off it, and the hall of those who work there, which has a way of its own to the low way
    'HK': (HX1, -2104, 2056, 2152, 192, 'castle', 3), 'KI': (-2104, -1544, 1580, 2280, 430, 'kitchen', 3), 'KN': (-2084, -1744, 1464, 1580, 216, 'kitchen', 3), 'KP': (-1716, -1560, 1464, 1580, 216, 'kitchen', 3),
    'KV': (-1544, -1520, 1640, 1736, 192, 'castle', 3), 'SV': (-1520, -960, 1464, 2164, 400, 'servants', 3), 'VW': (-1290, -1194, 1440, 1464, 192, 'castle', 3),
    'HS': (-2326, -2230, 600, HY0, 192, 'castle', 3), 'ST': (-2388, -1688, -170, 600, 490, 'chamber', 3),
    'HP': (-3786, -3690, 600, HY0, 192, 'castle', 3), 'WL': (-4328, -3628, -170, 600, 490, 'grotto', 3),
    'HN': (-3200, -3104, HY1, 3031, 192, 'castle', 3), 'SW': (-3604, -2904, 3031, 3801, 490, 'chamber', 3),
    'HC': (-2380, -2284, HY1, 3031, 192, 'castle', 3), 'CR': (-2496, -1796, 3031, 3801, 490, 'cellar', 3),
    'HG': (HCX - 70, HCX + 70, 600, HY0, 230, 'castle', 3), 'G': (HCX - 490, HCX + 490, -520, 600, 980, 'garden', 3),
    # upstairs: nobody who lives here has to go there
    'HT': (HX1, -2104, 770, 866, DECK + 200, 'castle', 0), 'T': (-2104, -1544, 190, 890, DECK + 420, 'vault', 0),
    'HO': (-2380, -2284, HY1, 3031, DECK + 200, 'castle', 0), 'TW': (-2496, -2016, 3031, 3511, 1476, 'castle', 0), 'O': (-2716, -2016, 3031, 3731, 2150, 'observatory', 0),
    'HR': (HX1, -2104, 1794, 1890, DECK + 200, 'castle', 0), 'AR': (-2104, -1404, 1480, 2460, DECK + 470, 'armoury', 0),
    # off the garden, in the rock
    'GB': (-2700, -2604, -560, -520, 208, 'rough', 3), 'BH': (-2846, -2146, -1400, -560, 540, 'bath', 3),
    'GW': (HCX - 130, HCX + 130, 600, HY0, 940, 'castle', 0),   # the window from the landing into the garden
    'BD_': (HX0 - 48, HX0, 1252, 1532, 490, 'castle', 0), 'BA': (-4248, HX0 - 48, 1092, 1692, 700, 'open', 0),
    # the three ways nobody mentions
    'S3a': (-1092, -996, 1280, 1344, 190, 'rough', 0), 'S3': (-1092, -996, 296, 1280, 862, 'rough', 0), 'S3b': (-1544, -996, 200, 296, 862, 'rough', 0),
    'Q1a': (-3068, -2972, -552, -520, 190, 'rough', 0), 'Q1': (-3158, -2878, -793, -552, 210, 'rough', 0), 'Q1b': (-4248, -3158, -733, -637, 180, 'rough', 0), 'Q1c': (-4248, -4152, -637, -170, 180, 'rough', 0),
    'Q2': (-2608, -2512, HY1, 3996, 190, 'rough', 0), 'Q2b': (-2512, -1050, 3900, 3996, 190, 'rough', 0),
}
Z0 = {'HR': DECK, 'AR': DECK, 'HT': DECK, 'T': DECK, 'HO': DECK, 'TW': DECK, 'O': 1500, 'GW': 430, 'S3b': DECK}
SLOPE = {'S3': ('y', 1280, 0, 296, DECK, 190)}                  # a stair with walls: axis, from, z there, to, z there, headroom
OPEN = {'BA'}                                                   # no walls and no roof of its own
# groined vaults: where the bays end, and the height they spring from. The height in the table above is the crown
VAULTS = {
    'H': dict(xs=[HX0, HX1], ys=[HY0 + BAY * i for i in range(BAYS + 1)], spring=SPRING), 'A': dict(xs=[-480, 480], ys=[0, 608], spring=330), 'B': dict(xs=[-420, 420], ys=[884, 1312, 1740], spring=520), 'B2': dict(xs=[-420, 420], ys=[1960, 2208], spring=520),
    'D': dict(xs=[-448, -208, 208, 448], ys=[2400, 2592, 2848, 3040], spring=460), 'F': dict(xs=[-1050, -790, 790, 1050], ys=[3264, 3990, 4638, 5364], spring=800),
    'FG': dict(xs=[-2104, -1334], ys=[628, 1328], spring=230), 'LQ': dict(xs=[-1824, -1054], ys=[2302, 3002], spring=230), 'ST': dict(xs=[-2388, -1688], ys=[-170, 600], spring=230), 'SW': dict(xs=[-3604, -2904], ys=[3031, 3801], spring=230),
    'CR': dict(xs=[-2496, -1796], ys=[3031, 3801], spring=200), 'WL': dict(xs=[-4328, -3628], ys=[-170, 600], spring=220), 'G': dict(xs=[HCX - 490, HCX + 490], ys=[-520, 40, 600], spring=520),
    'KI': dict(xs=[-2104, -1544], ys=[1580, 1930, 2280], spring=220), 'SV': dict(xs=[-1520, -960], ys=[1464, 1814, 2164], spring=210), 'BH': dict(xs=[-2846, -2146], ys=[-1400, -980, -560], spring=250),
    'AR': dict(xs=[-2104, -1404], ys=[1480, 1970, 2460], spring=DECK + 230),
    'T': dict(xs=[-2104, -1544], ys=[190, 890], spring=DECK + 200), 'O': dict(xs=[-2716, -2016], ys=[3031, 3731], spring=1800),
}
STYLE = {  # walls, floor, ceiling, ribs
    'rough': ('rough', 'rough', 'rough', 'trim'), 'blocks': ('blocks', 'slab', 'blocks', 'trim'), 'castle': ('ashlar', 'flags', 'ashlar', 'dressed'), 'forge': ('ashlar', 'slab', 'ashlar', 'dressed'), 'chamber': ('ashlar', 'boards', 'lime', 'dressed'),
    'cellar': ('blocks', 'slab', 'blocks', 'dressed'), 'grotto': ('rough', 'slab', 'rough', 'dressed'), 'garden': ('ashlar', 'flags', 'icepane', 'dressed'), 'vault': ('ashlar', 'flags', 'ashlar', 'dressed'), 'observatory': ('ashlar', 'flags', 'icepane', 'dressed'), 'open': ('ashlar', 'flags', None, None),
    'kitchen': ('ashlar', 'flags', 'lime', 'dressed'), 'servants': ('ashlar', 'boards', 'lime', 'dressed'), 'bath': ('rough', 'slab', 'rough', 'dressed'), 'armoury': ('ashlar', 'boards', 'ashlar', 'dressed'),
}
# windows: region, side, middle along the wall, sill, width, height the arch springs from, top
def win(n, side, at, sill, w, spring, top): return dict(n=n, side=side, at=at, sill=sill, w=w, spring=spring, top=top)
WINDOWS = [win('H', 'x0', MID[i], 96, 236, 440, 600) for i in (0, 3, 4)] + [win('H', 'x0', MID[i], 770, 236, 1120, 1390) for i in range(BAYS)] \
    + [win('H', 'y1', x, 770, w, 1120, t) for x, w, t in ((HCX, 330, 1440), (HCX - 390, 190, 1290), (HCX + 390, 190, 1290))] \
    + [win('SW', 'x0', 3610, 90, 170, 290, 400)] + [win('SW', 'y1', x, 90, 160, 290, 400) for x in (-3440, -3240, -3040)] + [win('LQ', 'y1', -1266, 70, 200, 290, 420)] + [win('BH', 'y0', -2446, 74, 300, 260, 400)] + [win('AR', 'x1', y, DECK + 150, 130, DECK + 300, DECK + 390) for y in (1725, 2215)] + [win('WL', 'x0', 40, 220, 90, 340, 410), win('WL', 'x0', 380, 220, 90, 340, 410)] \
    + [win('O', s, a, 1560, 190, 1850, 1990) for s, a in (('x0', 3206), ('x0', 3556), ('y1', -2560), ('y1', -2366), ('y1', -2172))]
# rooms besides the hall where the moon falls in, through the windows of one wall only, and rooms with mist on the floor: where the thing itself stands (tools/haunt_props.py)
MOON = {n.lower(): ((HOUSE[n][0] + HOUSE[n][1]) / 2, (HOUSE[n][2] + HOUSE[n][3]) / 2, Z0.get(n, 0)) for n in ('SW', 'LQ', 'O', 'WL', 'AR')}
MISTY = {n.lower(): ((HOUSE[n][0] + HOUSE[n][1]) / 2, (HOUSE[n][2] + HOUSE[n][3]) / 2, Z0.get(n, 0)) for n in ('G',)}
# floors that hang inside a room: x0, x1, y0, y1, top
DECKS = [('H', ROW_E, HX1, HY0, HY1, DECK), ('H', HX0, ROW_W, HY0, HY1, DECK), ('H', ROW_W, ROW_E, N_DECK, HY1, DECK), ('H', ROW_W, HCX - 580, HY0, S_DECK, DECK), ('H', HCX - 180, HCX + 180, HY0, S_DECK, 400)]
STAIR = 600                                                     # how far the grand stair comes out into the hall
# flights of stairs: region, x0, x1, y0, y1, the way up, z at the foot, z at the top, solid underneath?
FLIGHTS = [
    dict(n='H', b=(HCX - 180, HCX + 180, S_DECK, S_DECK + STAIR), up='S', z=(0, 400), solid=True), dict(n='H', b=(HCX + 180, ROW_E, HY0, S_DECK), up='E', z=(400, DECK), solid=False), dict(n='H', b=(HCX - 580, HCX - 180, HY0, S_DECK), up='W', z=(400, DECK), solid=False),
]
def side_steps(): return max(1, round((DECK - 400) / 11.3))
_t = 110; _x0, _x1, _y0, _y1 = -2496, -2016, 3031, 3511; _r = (1500 - DECK) / 5
FLIGHTS += [dict(n='TW', b=b, up=u, z=(DECK + _r * i, DECK + _r * (i + 1)), solid=False) for i, (b, u) in enumerate((((_x1 - _t, _x1, _y0 + _t, _y1 - _t), 'N'), ((_x0 + _t, _x1 - _t, _y1 - _t, _y1), 'W'), ((_x0, _x0 + _t, _y0 + _t, _y1 - _t), 'S'), ((_x0 + _t, _x1 - _t, _y0, _y0 + _t), 'E'), ((_x1 - _t, _x1, _y0 + _t, _y1 - _t), 'N')))]
LANDINGS = [('TW', a, b, c, d, DECK + _r * k) for k, a, b, c, d in ((1, _x1 - _t, _x1, _y1 - _t, _y1), (2, _x0, _x0 + _t, _y1 - _t, _y1), (3, _x0, _x0 + _t, _y0, _y0 + _t), (4, _x1 - _t, _x1, _y0, _y0 + _t))]
TW_WELL = (_x0 + _t, _x1 - _t, _y0 + _t, _y1 - _t)
POOL = (-2560, -2210, -1180, -760)                              # the hot spring: a hole in the floor. The basin that lines it is a thing (annex_bath_props.py)
PLUNGE = (-2806, -2676, -1340, -1190)                           # and the cold one
HOLES = {'BH': [POOL, PLUNGE], 'O': [(_x1 - _t, _x1, _y0 + 8, _y1 - _t)]}             # in the floor, and in the ceiling of whatever is below it
# masonry that stands in a room: region, x0, x1, y0, y1, z0, z1, what it is made of
BREAST = 90                                                     # how far the chimney of the great hearth stands out
SOLIDS = [('H', HX1 - BREAST, HX1, MID[2] - 195, MID[2] + 195, 0, DECK - SLAB, 'ashlar'),
    ('H', HX0 + 640, HX1 - 640, 2390, 2640, 0, 11, 'dressed'), ('H', HX0 + 680, HX1 - 680, 2430, 2640, 11, 22, 'dressed'), ('H', HX0 + 720, HX1 - 720, 2470, 2640, 22, 33, 'dressed'),   # the dais
    # half-walls that make small rooms inside the big ones, so that everything that hung on a wall still has one
    # the thane's tomb and its twin, free in the passage
    ('B', -264, -224, 1316, 1468, 0, 300, 'blocks'), ('B', -224, -160, 1316, 1344, 0, 300, 'blocks'), ('B', -224, -160, 1440, 1468, 0, 300, 'blocks'), ('B', -224, -160, 1344, 1440, 208, 300, 'blocks'), ('B', 160, 264, 1316, 1468, 0, 300, 'blocks'),
    # the last chamber: the lord's house, and the two guards' against the great piers
    ('F', -200, -96, 4416, 4580, 0, 420, 'blocks'), ('F', 96, 200, 4416, 4580, 0, 420, 'blocks'), ('F', -96, 96, 4544, 4580, 0, 420, 'blocks'), ('F', -96, 96, 4416, 4544, 288, 420, 'blocks'),
    ('F', -330, 330, 3606, 3690, 608, 664, 'trim'), ('F', -330, 330, 3926, 4010, 608, 664, 'trim'), ('F', -330, -246, 3690, 3926, 608, 664, 'trim'), ('F', 246, 330, 3690, 3926, 608, 664, 'trim'),
] + [('F', *sorted((s * a, s * b)), y0, y1, z0, z1, 'blocks') for s in (-1, 1) for a, b, y0, y1, z0, z1 in ((672, 716, 4096, 4288, 0, 330), (576, 672, 4096, 4128, 0, 330), (576, 672, 4256, 4288, 0, 330), (576, 672, 4128, 4256, 224, 330), (576, 604, 3720, 4096, 0, 92))]
# free columns: region, x, y, z0, z1, radius. Those in LOOSE are things of their own, because they lie broken at first
COLUMNS = [('H', x, HY0 + BAY * k, 0, DECK - SLAB, 34) for x in (ROW_E, ROW_W) for k in range(1, BAYS)] + [('H', x, N_DECK, 0, DECK - SLAB, 34) for x in (HCX - 410, HCX + 410)] + [('F', x, y, 0, 800, 60) for x in (-790, 790) for y in (3990, 4638)] + [('D', x, y, 0, 460, 24) for x in (-208, 208) for y in (2592, 2848)] + [('F', x, y, 0, 608, 38) for x in (-288, 288) for y in (3648, 3968)]
LOOSE = {(ROW_W, HY0 + BAY * 2), (ROW_E, HY0 + BAY * 4)}
HEALS = {'H'}                                                   # vaults that are broken at first and a sky at last
def hole(n, x, y):
    "Where the roof has fallen in: a ragged place over the middle of the hall, more to the west."
    u, v = (x - HCX + 130) / 470, (y - 1640) / 640; a = math.atan2(v, u); return math.hypot(u, v) < 1 + .16 * math.sin(3 * a + 1) + .11 * math.sin(7 * a) + .06 * math.sin(13 * a + 2)
RAIL = 62                                                       # how high the balustrades are. Behind each is something he can't see and can't jump over
_a, _b, _z = 10, S_DECK - 10, [DECK + _r * i for i in range(6)]; _u, _v, _s, _w = _x1 - _t + 8, _x0 + _t - 8, _y0 + _t - 8, _y1 - _t + 8
RAILS = [('H', [(HCX + 170, S_DECK + STAIR, 0), (HCX + 170, _b, 400), (ROW_E + _a, _b, DECK), (ROW_E + _a, N_DECK + _a, DECK), (ROW_W - _a, N_DECK + _a, DECK), (ROW_W - _a, _b, DECK), (HCX - 580, _b, DECK), (HCX - 170, _b, 400), (HCX - 170, S_DECK + STAIR, 0)]),
    ('BA', [(HX0 - 50, 1102, 0), (-4238, 1102, 0), (-4238, 1682, 0), (HX0 - 50, 1682, 0)]), ('TW', [(_u, _y0 + _t, _z[0]), (_u, _w, _z[1]), (_v, _w, _z[2]), (_v, _s, _z[3]), (_u, _s, _z[4]), (_u, _y1 - _t, _z[5])]),
    ('O', [(_x1 - _t - 8, _y1 - _t, 1500), (_x1 - _t - 8, _y0 + 10, 1500)])]

SEEN_FROM = {'ba': (-4000, 1842, 0), 'sw': (-3254, 3416, 0), 'lq': (-1439, 2652, 0), 'wl': (-3978, 215, 0), 'to': (-2366, 3271, 1700)}  # the same picture once more for each room it is seen from: what lies in a room that is not drawn, is not drawn

# ---------------------------------------------------------------- where the old things went
# first match wins: old x0, x1, y0, y1 -> turn (clockwise), old point, new point
MOVES = [
    ((-840, -700, 1340, 1445), 0, (0, 0), (-180, 0)),                                   # the wall between the servants' passage and the low way
    # the great hall, out of the old one
    ((-1210, -860, 1262, 1530), 270, (-1080, 1280), (HX1 - BREAST, MID[2])),            # the hearth and who sits by it
    ((-832.7, -832, 1300, 1330), 0, (-832, 1312), (HX1, 1262)),                         # the amended rules
    ((-935, -825, 1470, 1665), 0, (-832, 1586), (HX1, 1548)),                           # basket, pegs, boots: beyond the way in
    ((-935, -825, 1666, 1910), 0, (-832, 1848), (HX1, 1262)),                           # chests: this side of it
    ((-1480, -1382, 1400, 1625), 180, (-1472, 1500), (HX1, 2470)),                      # the other wall
    ((-1530, -1400, 1700, 1900), 0, (-1516, 1808), (HX0 - 44, MID[2])),                 # the seat in the storm window
    ((-1400, -1000, 1836, 1925), 90, (-1128, 1920), (HX1, 2876)),                       # board, long shelf
    ((-1475, -830, 1278, 1925), 0, (-1150, 1675), (-2700, MID[2])),                     # table, and everything loose
    # the low way, out of the way to the well
    ((-1316, -1212, 1925, 2430), 90, (-1264, 1920), (-2008, 1392)),
    # the six rooms
    ((-1445, -955, 730, 1220), 0, (-960, 736), (-1334, 628)),
    ((-1000, -860, 2369, 2532), 0, (-992, 2368), (-1728, 3002)),
    ((-1156, -828, 1980, 2372), 270, (-832, 1984), (-1054, 3002)),
    ((-1764, -1372, 1980, 2372), 180, (-1376, 1984), (-2188, 600)),
    ((-1924, -1532, 1468, 1860), 0, (-1920, 1472), (-3604, 3031)),
    ((-1690, -1480, 1300, 1420), 0, (-1640, 1360), (-2332, 3130)),
    ((-2180, -1700, 955, 1412), 0, (-1728, 960), (-1796, 3031)),
    ((-1401, -1399, 2430, 2434), 180, (-1400, 2432), (-3948, 600)),                    # the damp sheet: its old place is a doorway now
    ((-1508, -1052, 2430, 2884), 180, (-1504, 2432), (-3628, 600)),
]
ROOM = ('SW', 'LQ', 'ST', 'FG', 'CR', 'WL')  # the six rooms in the order of who lives there
def room_sets(i, k):
    "The switches of one room in one of its states: 0 open but not lit, 1 lit, 2 somebody lives there, 3 healed. Those with a _ stay when the house goes dark."
    s = [f'dark{i}'] if k == 0 else [f'lit{i}'] + ([f'early{i}'] if k == 1 else []) + ([f'home{i}'] if k >= 2 else []) + ([f'fine{i}', f'hid{i}'] if k == 3 else [])
    return {n + e for n in s for e in ('', '_')}
STARS = ((-62, 52), (-40, 66), (-14, 58), (8, 70), (34, 56), (58, 66), (62, 34), (40, 22), (12, 30), (-16, 18), (-44, 28), (-66, 12))  # over the bed, one for each time: across, and along less 36
def moved(x, y, h=0.):
    for (a, b, c, d), t, p, q in MOVES:
        if a <= x <= b and c <= y <= d: r = math.radians(t); u, v = x - p[0], y - p[1]; s, k = round(math.sin(r)), round(math.cos(r)); return q[0] + u * k + v * s, q[1] - u * s + v * k, (h + t) % 360
    if x > -640: return x, y, h  # the barrow's own things are where they are
    raise ValueError(f'nothing says where {x}, {y} went')


DOORS = [  # low doorways: x, y, heading of the side you see, name of what hangs in it, which room (None: always open, -1: the kitchen's, always open too)
    (HX1, 1392, 270, 'plaid', None), (-3152, HY1, 180, 'plaid', 0), (HX1, 2702, 270, 'plaid', 1), (HX1, 2104, 270, 'green', -1), (-2278, HY0, 0, 'green', 2), (HX1, 942, 270, 'fur', 3), (-2332, HY1, 180, 'fur', 4), (-3738, HY0, 0, 'green', 5)]

# the parts of the place that matter for who can see whom: at most 31, because each is a bit
ZONES = ('P2', 'P1', 'A', 'B0', 'B', 'B1', 'B2', 'C', 'E', 'W1', 'W2', 'W4', 'D1', 'D', 'D2', 'F', 'HW', 'H', 'FG', 'LQ', 'MC', 'ST', 'WL', 'SW', 'CR', 'G', 'BA', 'KI', 'SV', 'BH')
