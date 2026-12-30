"""Where everything in the barrow is. One source for geometry, navmesh, plugin refs, simulator and checks.

x is east, y is north, z is up, units are Skyrim units. Headings are degrees clockwise from north,
the way the game counts them. Raiders walk south to north.
"""
import math
import castle as C

# name: x0, x1, y0, y1, height it ends at, style, navmesh island. The plan itself is in castle.py
REGIONS = {**C.DUNGEON, **C.HOUSE}; WING = C.HOUSE
BIG = {'A', 'B', 'C', 'D', 'F'}  # rooms with plinth, frieze and cornice
# number: (x, y, stand, wick height, light radius, who sleeps by it)
CANDLES = {
    1: (-224, 304, 'candlestand', 88, 480), 2: (-122, 1228, 'candlestand', 88, 560), 3: (980, 1600, 'candlestand', 88, 520), 4: (0, 2480, 'candlestand', 88, 560),
    5: (376, 3096, 'candlestand', 88, 300), 6: (-400, 3520, 'candlestand_tall', 98.8, 470), 7: (196, 4322, 'candlestand_tall', 98.8, 480),
    8: (-376, 3096, 'candlestand', 88, 300), 9: (-976, 3040, 'candlestand', 88, 210),
}
# where the Warden appears when he walks by candlelight, and which way he looks
CANDLE_STAND = {1: (-150, 330, 135), 2: (-60, 1200, 0), 3: (900, 1560, 215), 4: (70, 2560, 0), 5: (300, 3050, 250), 6: (-342, 3560, 55), 7: (190, 4230, 180), 8: (-300, 3050, 110)}
# where the lord stands to reach each wick
LORD_AT = {1: (-168, 336), 2: (-62, 1232), 3: (924, 1560), 4: (58, 2500), 5: (322, 3066), 6: (-344, 3548), 7: (150, 4270)}
LORD_HOME = (0, 4330, 180); LORD_IN = (0, 4480, 180); LORD_WAIT = (60, 4300, 180)

# trap socket: plinth, trap centre, half extents of the trigger, ceiling, dart panel (x, y, heading), gate (x, y, heading, width)
SOCKETS = {
    1: dict(at=(-134, 800, 90), c=(0, 780), half=(156, 84), ceil=320, panel=(160, 780, 270), gates=[(0, 694, 0, 320)]),
    2: dict(at=(-134, 1860, 90), c=(0, 1860), half=(156, 84), ceil=320, panel=(160, 1860, 270), gates=[(0, 1756, 0, 320)]),
    3: dict(at=(494, 1376, 90), c=(788, 1282), half=(136, 84), ceil=288, panel=(1044, 1282, 270), gates=[(444, 1152, 90, 128), (444, 1600, 90, 128)]),
    4: dict(at=(-180, 2300, 0), c=(0, 2342), half=(160, 78), ceil=384, panel=(-448, 2325, 90), gates=[(0, 2240, 0, 224)]),
    5: dict(at=(-190, 3140, 180), c=(0, 3086), half=(170, 78), ceil=384, panel=(-448, 3118, 90), gates=[(0, 3216, 0, 256)]),
}
PEDESTAL = (788, 1376, 74)
BAIT_SPOT = [(740, 1306, 40), (788, 1296, 0), (836, 1306, 320), (720, 1360, 80), (856, 1360, 280), (780, 1450, 180)]

# the walk in: three lanes of waypoints
LANE = (-52, 0, 52)
WAY = {
    1: (0, -150), 2: (0, 300), 3: (0, 640), 4: (0, 800), 5: (0, 1140), 6: (0, 1440), 7: (0, 1860), 8: (0, 2240), 9: (0, 2342), 10: (0, 2720), 11: (0, 3086), 12: (0, 3380), 13: (0, 3800), 14: (0, 4220),
}
WAY_LANE = {10: (-110, 0, 110), 9: (-70, 0, 70), 13: (-120, 0, 120), 2: (-70, 0, 70)}
WAY_AREA = {1: 'P', 2: 'A', 3: 'A', 4: 'B', 5: 'B', 6: 'B', 7: 'B', 8: 'B', 9: 'D', 10: 'D', 11: 'D', 12: 'F', 13: 'F', 14: 'F'}
LID_SPOT = [(-56, 4340, 0), (0, 4334, 0), (56, 4340, 0)]
SPAWN = [(-420, -320, 90), (-420, -390, 90), (-490, -320, 90), (-490, -390, 90), (-560, -320, 90), (-560, -390, 90)]
EXIT = (-600, -352, 270)

ARRIVE = (0, 520, 180)       # candle travel puts the player here, looking down the porch at the doorman
NOOK_WAKE = (-830, 1000, 60)  # waking in the chair after a night that went poorly
LEDGER_DESK = (-720, 1160)

STAFF = {  # sleep spot, first step out, guard post
    'Haldrek': dict(sleep=(118, 70, 200), front=(0, 78, 0), guard=(118, 70, 200)),
    'Thane': dict(sleep=(-192, 1392, 90), front=(-108, 1392, 90), guard=(0, 1392, 180)),
    'BrunnW': dict(sleep=(-508, 2464, 90), front=(-400, 2464, 90), guard=(-396, 2464, 130)),
    'BrunnE': dict(sleep=(508, 2464, 270), front=(400, 2464, 270), guard=(396, 2464, 230)),
    'Sigga': dict(sleep=(508, 2976, 270), front=(390, 2976, 270), guard=(180, 2960, 200)),
    'GuardW': dict(sleep=(-636, 4192, 90), front=(-520, 4192, 90), guard=(-150, 4130, 160)),
    'GuardE': dict(sleep=(636, 4192, 270), front=(520, 4192, 270), guard=(150, 4130, 200)),
}
SLEEPS_BY = {1: ['Haldrek'], 2: ['Thane'], 3: [], 4: ['BrunnW', 'BrunnE'], 5: ['Sigga'], 6: ['GuardW'], 7: ['GuardE']}
DICE = {'BrunnW': (-376, 2612, 90), 'BrunnE': (-284, 2612, 270)}; DICE_TABLE = (-330, 2612)
SOUP_AT = (420, 2874, 70); PLINTH = (-138, 1560); GOAT = (-140, 1618); SKULL_REST = (146, 1392, 34.8)
FLOWERS_AT = (424, 2862, 70)

REFS = []  # filled below: dict(id, base, x, y, z, h, scale, on, keep)
def put(id, base, x, y, z=0, h=0, scale=1., on=True, keep=False, new=True, **k):
    if not new: x, y, h = C.moved(x, y, h)  # the house's rooms were measured in the first plan, and moved whole
    r = dict(id=id, base=base, x=x, y=y, z=z, h=h, scale=scale, on=on, keep=keep or bool(id)); r.update(k); REFS.append(r); return r
_n = 0
def deco(prop, x, y, z=0, h=0, scale=1., **k): return put(None, 'TM_S_' + prop, x, y, z, h, scale, **k)

# base record edid -> prop mesh, for everything that has one of our meshes
BASE = {}
def base(edid, prop, kind, name=None, **k): BASE[edid] = dict(prop=prop, kind=kind, name=name, **k); return edid


def place():
    # ------------------------------------------------ door and passage
    for s, sx in (('L', -1), ('R', 1)): put(f'TM_Door{s}', base('TM_DoorLeaf', 'doorleaf', 'ACTI', 'Barrow Door', verb='Leave', press=1), sx * 70.5, -12, 0, 0 if sx < 0 else 180, open=(sx * 226, -12, 0))
    put('TM_DoorBlock', base('TM_Blocker', 'blocker', 'STAT'), 0, -12)
    deco('frame_280_490', 0, 0, h=0); deco('frame_280_490', 0, -26, h=180)
    deco('snowdrift', 0, -448, h=0, scale=1.); deco('snowdrift', -30, -446, h=0, scale=.8); deco('snowdrift', 96, -330, h=270, scale=.7)
    put('TM_SkySlitRef', base('TM_SkySlit', 'skyslit', 'MSTT'), 0, -447.5, 178)
    put('TM_Snow1', base('TM_Snowfall', 'snowfall', 'MSTT'), 0, -390, 0); deco('snowdrift', 60, 14, h=0, scale=.28)
    # ------------------------------------------------ A porch
    put('TM_Sign', base('TM_SignBase', 'sign', 'ACTI', 'Carved Sign', verb='Read', press=9), -262, 0, 112, 0)
    deco('bench', -480, 470, h=90); put('TM_Bench', 'TM_S_bench', 480, 470, h=270)
    put('TM_WagesBox', base('TM_WagesChest', 'strongbox', 'CONT', 'Lost Property'), 463, 470, 34.5, 270)
    put('TM_HatRack', base('TM_HatRackBase', 'hatrack', 'ACTI', "Doorman's Hat Rack", verb='Look at', press=10), 428, 200)
    deco('urns', -442, 60, h=25); deco('urn_a', 445, 575, scale=1.5); deco('urn_b', 417, 592, scale=.9); deco('urns', -446, 574, h=200)
    put('TM_Broom', 'TM_S_broom', 460, 330, h=270)
    for i, (r, w, h, x, y, a) in enumerate((('A', 192, 240, 0, 608, 180), ('B', 192, 240, 0, 672, 0), ('B', 224, 256, 0, 2208, 180), ('D', 224, 256, 0, 2272, 0), ('D', 256, 288, 0, 3168, 180), ('F', 256, 288, 0, 3264, 0),
            ('B', 128, 208, 420, 1152, 270), ('C', 128, 208, 468, 1152, 90), ('B', 128, 208, 420, 1600, 270), ('C', 128, 208, 468, 1600, 90), ('B', 96, 192, -420, 912, 90), ('E', 96, 192, -468, 912, 270),
            ('E', 96, 176, -868, 1216, 180), ('D', 96, 176, -448, 2704, 90), ('F', 96, 176, -868, 3264, 0))): deco(f'frame_{w}_{h}', x, y, h=a)
    # ------------------------------------------------ B hall
    deco('nicheframe_t', -160, 1392, h=90); put('TM_ThanePlinth', base('TM_ThanePlinthBase', 'thaneplinth', 'ACTI', "The Thane's Plinth", verb='Set the skull on', press=3), *PLINTH, 0, 90)
    put('TM_Goat', base('TM_GoatBase', 'goat', 'ACTI', 'Stone Goat', verb='Pat', press=11), *GOAT, 0, 100)
    put('TM_BonePile', 'TM_S_bonepile', -118, 1400, h=30, on=False)
    deco('urns', -122, 2150, h=60); deco('urn_a', 126, 2160, scale=1.3); put('TM_SkullBench', 'TM_S_bench', 160, 1392, h=270)
    # ------------------------------------------------ C offering room
    put('TM_Pedestal', base('TM_PedestalBase', 'pedestal', 'ACTI', 'Offering Pedestal', verb='Set the cup on', press=4), PEDESTAL[0], PEDESTAL[1], 0, 180)
    deco('urns', 1000, 1070, h=300); deco('urns', 510, 1690, h=100); deco('urn_a', 1022, 1696, scale=1.4); deco('urn_b', 510, 1062, scale=1.3); deco('goldpile', 790, 1690, h=180, scale=.55); deco('bench', 1044, 1420, h=270); deco('bench', 756, 1024, h=0)
    deco('goblet', 1030, 1390, 34.5); deco('goblet', 1025, 1440, 34.5, 40, .85)
    # ------------------------------------------------ D gallery
    for sx in (-1, 1):
        deco('nicheframe_g', sx * 448, 2464, h=90 if sx < 0 else 270); deco('nicheframe_g', sx * 448, 2976, h=90 if sx < 0 else 270)
    for nm, x, y, h in (('BrunnW', -448, 2374 - 24, 90), ('BrunnE', 448, 2374 - 24, 270), ('Sigga', 448, 3084, 270), ('Empty', -448, 3084, 90)):
        if nm in ('BrunnE', 'Sigga'): deco('plaque', x, y, 112, h)
    put('TM_BlankPlaque', 'TM_S_plaque', -448, 2866, 112, 90, scale=1.0, on=False); put('TM_NamePlate', 'TM_S_nameplate', -448, 2866, 112, 90, on=False)
    put('TM_Ledge', base('TM_LedgeBase', 'ledge', 'ACTI', 'Stone Ledge', verb='Leave the bowl on', press=5), 448, 2866, 0, 270)
    put('TM_DiceTable', base('TM_DiceTableBase', 'dicetable', 'ACTI', 'Bone Dice', verb='Look at', press=13), *DICE_TABLE); put('TM_Dice1', 'TM_S_dice', DICE_TABLE[0], DICE_TABLE[1], 46, 20, on=False); put('TM_Dice2', 'TM_S_dice', DICE_TABLE[0] + 9, DICE_TABLE[1] - 11, 46, 130, on=False)
    put('TM_DiceCup', 'TM_S_dicecup', DICE_TABLE[0] - 16, DICE_TABLE[1] + 14, 46, on=False); put('TM_Winnings', 'TM_S_winnings', DICE_TABLE[0] + 18, DICE_TABLE[1] + 15, 46, on=False); put('TM_Winnings2', 'TM_S_winnings', DICE_TABLE[0] + 20, DICE_TABLE[1] - 2, 46, 80, on=False)
    deco('urns', 410, 2310, h=20); deco('urn_a', 418, 2650, scale=1.4); deco('urn_b', 420, 2690, scale=1.2)
    put('TM_Blanket', 'TM_S_blanket', -500, 2976, 0, 90, on=False)
    # ------------------------------------------------ F the lord's chamber
    for sx in (-1, 1):
        deco('nicheframe_g', sx * 576, 4192, h=90 if sx < 0 else 270)
    deco('surround', 0, 4416, h=180); put('TM_Slab', base('TM_SlabBase', 'slab', 'ACTI', 'Sarcophagus of Hakkeld the Brief', verb='Regard', press=12), 0, 4427, 0, 180, open=(186, 4427, 0))
    deco('statue', 400, 3520, h=250); deco('bench', 576, 4010, h=270); [put(f'TM_NineDayRef{i}', base(f'TM_NineDayBlade{i}', 'ninedayblade', 'WEAP'), 560, 3975, 37, 0, ax=90, on=False) for i in range(3)]; deco('goldpile', -236, 4372, h=190, scale=1.25); deco('goldpile', 318, 4376, h=170, scale=1.1); deco('goldpile', -330, 4384, h=200, scale=.8)
    for x, y, h, sc in ((-520, 3320, 40, 1.4), (520, 3320, 320, 1.4), (-530, 4360, 130, 1.3), (530, 4350, 200, 1.4)): deco('urns', x, y, h=h, scale=sc)
    for i in range(3): put(f'TM_TabletRef{i}', base(f'TM_Tablet{i}', 'tablet', 'BOOK'), -124, 4375, 0, 180, on=False)
    put('TM_Offering', base('TM_OfferingSpot', 'ledge', 'ACTI', 'Offering Ledge', verb='Leave an offering on', press=7), 116, 4399, 3, 180, .8)
    # ------------------------------------------------ E the nook
    deco('hearth', -980, 980, h=90); put('TM_NookFire', 'vanilla:MoveableStatic/FireplaceWood01Burning', -953, 980, 7, 90)
    put('TM_Kettle', base('TM_KettleBase', 'kettle', 'ACTI', 'Soup Kettle', verb='Ladle a bowl from', press=6), -953, 980, 27, 90, scale=.9)
    put('TM_Bed', 'vanilla:Furniture/CommonBed01', -896, 794, 0, 90); put('TM_NookChairSeat', 'TM_S_chair', -868, 1098, 0, 200)
    put('TM_PartShelf', 'TM_S_shelf', -582, 736, 0, 0); deco('bookshelf', -572, 1216, 0, 180); deco('lectern', LEDGER_DESK[0], LEDGER_DESK[1] + 28, 0, 0)
    put('TM_HookBoard', base('TM_HookBoardBase', 'hookboard', 'ACTI', 'Lantern Hooks', verb='Move the lantern on', press=8), -468, 1030, 100, 270); put('TM_BellRef', base('TM_BellBase', 'bell', 'ACTI', 'Bell Chain', verb='Pull', press=2), -498, 1120, 224, 180)
    deco('table', -740, 764, 0, 0); deco('stool', -740, 812); deco('bread', -770, 764, 52, 30); deco('stubs', -716, 752, 52); deco('goblet', -700, 772, 52, scale=.8); deco('urn_b', -956, 1190, scale=1.2)
    deco('stubs', -534, 1204, 90, 0, .7); deco('curtain_96_188', -444, 912, 0, 90); deco('curtain_96_172', -868, 1236, 0, 0); deco('curtain_96_172', -470, 2704, 0, 90); deco('curtain_96_172', -868, 3242, 0, 0)
    put('TM_Slippers', base('TM_SlippersItem', 'slippers', 'ARMO', 'Felt Slippers'), -740, 812, 32.5, 160)
    put('TM_BookAmongst', 'vanilla:Book/Book3ValuableAmongstTheDraugr', -566, 1204, 53, 0) ; put('TM_BookNote', base('TM_NoteAmongst', 'note', 'BOOK'), -546, 1203, 53, 20)
    deco('rug', -780, 985, .3, 90); deco('woodpile', -980, 1096, 0, 90); deco('cloak', -510, 1216, 122, 180); deco('herbs', -680, 1216, 132, 180); deco('herbs', -650, 736, 158, 0); deco('jars', -530, 752, 120); deco('jars', -620, 752, 120, 180, .9)
    deco('boots', -956, 1052, 0, 70); deco('jars', -572, 1204, 116, 180, .9); deco('book', -790, 752, 52, 25); deco('book', -789, 753, 56, 60, .9); deco('book', -786, 751, 59.6, 5, .8)
    deco('stubs', -953, 922, 122, 40, .55); deco('goblet', -954, 1036, 121, 70, .8); deco('rug', -896, 872, .2, 90, .42); [deco('book', -842 + i % 2, 1062 + i, 4.15 * i, a) for i, a in enumerate((20, 60, 35))]
    # ------------------------------------------------ candles
    for n, (x, y, st, wick, rad) in CANDLES.items():
        put(f'TM_C{n}', base('TM_CandleStand' if st == 'candlestand' else 'TM_CandleStandTall', st, 'ACTI', 'Candle Stand', verb='Walk the lights from'), x, y, 0, (n * 37) % 90 - 45, candle=n)
        put(f'TM_C{n}_Lit', base('TM_CandleLit', 'candlehead', 'ACTI', 'Candle', verb='Pinch out'), x, y, wick - 15.2, n * 50 % 360, on=False)
        put(f'TM_C{n}_Dark', base('TM_CandleDark', 'candlehead', 'ACTI', 'Candle', verb='Light'), x, y, wick - 15.2, n * 50 % 360, on=True)
        put(f'TM_C{n}_Flame', base('TM_FlameBase', 'flame', 'MSTT'), x, y, wick, n * 31 % 60, on=False)
        put(f'TM_C{n}_Light', f'TM_L_Candle{rad}', x, y, wick + 14, 0, on=False); put(f'TM_C{n}_Hum', 'TM_SM_Flame', x, y, wick, 0, on=False)
        if n in CANDLE_STAND: a, b, h = CANDLE_STAND[n]; put(f'TM_C{n}_Stand', 'vanilla:Static/XMarkerHeading', a, b, 2, h)
        if n in LORD_AT: a, b = LORD_AT[n]; put(f'TM_C{n}_Lord', 'vanilla:Static/XMarkerHeading', a, b, 2, round(math.degrees(math.atan2(x - a, y - b)) % 360, 1))
    # ------------------------------------------------ sockets and all their traps, hidden until set
    for n, s in SOCKETS.items():
        cx, cy = s['c']; x, y, h = s['at']
        put(f'TM_Sock{n}', base('TM_SocketBase', 'socket', 'ACTI', 'Stone Socket', verb='Set a part in'), x, y, 0, h, socket=n)
        put(f'TM_K{n}_Mount', 'TM_S_trap_blade_mount', cx, cy, 272, on=False); put(f'TM_K{n}_Blade', base('TM_TrapBlade', 'trap_blade', 'ACTI'), cx - 20, cy, 272, 0, ay=34, on=False)
        put(f'TM_K{n}_Plate', 'TM_S_trap_spearplate', cx, cy, 0, on=False); put(f'TM_K{n}_Spears', base('TM_TrapSpears', 'trap_spears', 'ACTI'), cx, cy, -118, on=False)
        px, py, ph = s['panel']; put(f'TM_K{n}_Panel', 'TM_S_trap_dartpanel', px, py, 84, ph, on=False); f = (math.sin(math.radians(ph)), math.cos(math.radians(ph)))
        for i in range(3): o = (i - 1) * 28; put(f'TM_K{n}_Dart{i + 1}', base('TM_TrapDart', 'trap_dart', 'ACTI'), px + f[0] * 2 + f[1] * o, py + f[1] * 2 - f[0] * o, 84 + (i - 1) * 13, ph, on=False)
        put(f'TM_K{n}_Pool', 'TM_S_trap_oilpool', cx, cy, .6, on=False); put(f'TM_K{n}_Lamp', base('TM_TrapLamp', 'trap_lamp', 'ACTI'), cx, cy, s['ceil'] - 150, on=False)
        for i, (dx, dy) in enumerate(((-34, 10), (30, -16))): put(f'TM_K{n}_Fire{i + 1}', 'vanilla:MoveableStatic/Campfire01Burning', cx + dx, cy + dy, 0, i * 70, on=False)
        for i, (gx, gy, gh, gw) in enumerate(s['gates']): put(f'TM_K{n}_Gate{i + 1}', base(f'TM_TrapGate{gw}', f'trap_gate_{gw}', 'ACTI'), gx, gy, {1: 320, 2: 320, 3: 208, 4: 256, 5: 288}[n] - 14, gh, on=False)
        put(f'TM_K{n}_Center', 'vanilla:Static/XMarker', cx, cy, 40)
    # ------------------------------------------------ markers
    X = 'vanilla:Static/XMarkerHeading'
    for n, (x, y) in WAY.items():
        for l in range(3): put(f'TM_W{n}_{l}', X, x + WAY_LANE.get(n, LANE)[l], y, 2, 0)
    for i, (x, y, h) in enumerate(SPAWN): put(f'TM_Spawn{i}', X, x, y, 4, h)
    for i, (x, y, h) in enumerate(BAIT_SPOT[:3]): put(f'TM_BaitSpot{i}', X, x, y, 2, h)
    for i, (x, y, h) in enumerate(LID_SPOT): put(f'TM_LidSpot{i}', X, x, y, 2, h)
    for nm, d in STAFF.items():
        for k, v in d.items(): put(f'TM_{nm}_{k}', X, v[0], v[1], 2, v[2])
    for nm, v in DICE.items(): put(f'TM_{nm}_dice', X, v[0], v[1], 2, v[2])
    for nm, v in (('TM_Exit', EXIT), ('TM_Arrive', ARRIVE), ('TM_NookWake', NOOK_WAKE), ('TM_LordHome', LORD_HOME), ('TM_LordIn', LORD_IN), ('TM_LordWait', LORD_WAIT),
                  ('TM_VisitNiche', (396, 2930, 80)), ('TM_VisitHall', (0, 760, 0)), ('TM_HrodgirSit', (-492, 2976, 90)), ('TM_HrodgirStand', (-400, 2976, 90)), ('TM_Sweep1', (60, 250, 40)), ('TM_Sweep2', (170, 430, 300)), ('TM_Sweep3', (-60, 480, 200)),
                  ('TM_BlessSpot', (0, 2760, 0)), ('TM_BowFar', (0, 78, 0)), ('TM_ReturnFallback', (0, 520, 180)), ('TM_GuestSpot', (-770, 1090, 130)), ('TM_HoldPen', (-640, -300, 90))): put(nm, X, v[0], v[1], 2, v[2])
    for nm, x, y, z in (('TM_SlabSound', 0, 4400, 60), ('TM_BreathSpot', 0, 4440, 120), ('TM_DoorSound', 0, 20, 100), ('TM_BellSpot', -498, 1120, 180), ('TM_VoiceSpot', 0, 520, 60), ('TM_DiceSound', *DICE_TABLE, 50)): put(nm, 'vanilla:Static/XMarker', x, y, z)
    [put(f'TM_Breath{i + 1}', f'TM_SM_Breath{i + 1}', 0, 4440, 120, on=False) for i in range(3)]; put('TM_Wind', 'TM_SM_Wind', 0, -300, 120); put('TM_WindOpen', 'TM_SM_WindOpen', 0, -40, 120, on=False); put('TM_RoomTone1', 'TM_SM_Tone', 0, 1440, 200); put('TM_RoomTone2', 'TM_SM_Tone', 0, 2720, 240); put('TM_RoomTone3', 'TM_SM_Tone', 0, 3840, 300); put('TM_NookHum', 'TM_SM_Kettle', -940, 980, 30)
    # ------------------------------------------------ lights that never change: cool, low, so dark reads as blue-grey
    for i, (b, x, y, z) in enumerate((('TM_L_Day', 0, -380, 170), ('TM_L_DayDoor', 0, 90, 190), ('TM_L_DaySide', -480, -352, 160), ('TM_L_CoolB', 0, 1312, 300), ('TM_L_CoolB2', 0, 2084, 300), ('TM_L_CoolC', 780, 1380, 200), ('TM_L_CoolD', 0, 2740, 420),
            ('TM_L_CoolF', 0, 3800, 560), ('TM_L_CoolF1', 0, 4960, 480), ('TM_L_CoolS', -900, 3560, 280), ('TM_L_CoolS', 900, 3560, 280), ('TM_L_CoolS', -900, 4710, 280), ('TM_L_CoolS', 900, 4710, 280), ('TM_L_CoolWay', -868, 1560, 130), ('TM_L_CoolWay', -868, 2010, 130), ('TM_L_CoolWay', -868, 2460, 130), ('TM_L_CoolWay', -868, 2900, 130))): put(f'TM_Fill{i}', b, x, y, z)
    put('TM_HearthLight', 'TM_L_Hearth', -915, 980, 62); put('TM_NookGlow', 'TM_L_NookGlow', -660, 960, 150)
    for i in range(3): put(f'TM_LanternLight{i}', 'TM_L_Lantern', -488, 1002 + 28 * i, 84, on=(i == 1)); put(f'TM_Lantern{i}', 'TM_S_lantern', -479.5, 1002 + 28 * i, 103, 270, on=(i == 1))
    # parts on the shelf: blade, spear, dart, oil, gate
    for i, (p, dx, z) in enumerate((('blade', -52, 88.2), ('spear', -12, 88.2), ('dart', 40, 88.2), ('oil', -44, 40.2), ('gate', 40, 40.2))): put(f'TM_Part{i + 1}_Home', 'vanilla:Static/XMarker', -582 + dx, 752, z)
    # ------------------------------------------------ things that move about, starting hidden
    put('TM_CupHome', 'vanilla:Static/XMarker', -724, 770, 52.3); put('TM_CupSet', 'vanilla:Static/XMarker', PEDESTAL[0], PEDESTAL[1], 74.6); put('TM_BowlSet', 'vanilla:Static/XMarker', 434, 2866, 70.4); put('TM_SkullSet', 'vanilla:Static/XMarker', PLINTH[0], PLINTH[1], 76.4); put('TM_SkullLoose', 'vanilla:Static/XMarker', 146, 1392, 34.8)
    put('TM_FlowersRef', 'TM_S_flowers', 434, 2847, 70.4, 90, on=False); put('TM_VisitNote', base('TM_VisitNoteBook', 'note', 'BOOK'), 435, 2883, 70.1, 100, on=False)
    x, y = LEDGER_DESK; y += 28
    for i in range(16): put(f'TM_LedgerRef{i}', base(f'TM_Ledger{i}', 'ledger', 'BOOK'), x, y + 1.25, 71.5, 0, ax=-28, on=(i == 0))
    put('TM_SecondCandle', base('TM_WardensCandle', 'wardencandle', 'LIGH'), x - 16, y + 12, 87.2, 30, on=False)
    put('TM_CupShown', 'TM_S_baitcup', PEDESTAL[0], PEDESTAL[1], 75, 15, on=False); put('TM_BowlShown', 'TM_S_soupbowl', 434, 2866, 70.1, 120, on=False); put('TM_SkullShown', 'TM_S_skull', PLINTH[0], PLINTH[1], 77, 90, on=False)
    put('TM_OfferSpot', 'vanilla:Ingestible/FoodSweetroll', 116, 4389, 59.4, on=False)
    for i, (h, dx, dy) in enumerate((('iron', -13, 0), ('fur', 0, -13), ('straw', 13, 0))): put(f'TM_RackHat{i}', 'TM_S_hat_' + h, 428 + dx, 200 + dy, 82.5, 60 * i, on=False)
    put('TM_HatStore', base('TM_HatStoreBase', 'strongbox', 'CONT', 'Hats'), 428, 200, -200, on=False); put('TM_NinthNoteRef', base('TM_NinthNote', 'note', 'BOOK'), -952, 3064, .1, 70); put('TM_SlipperNoteRef', base('TM_SlipperNote', 'note', 'BOOK'), -758, 806, 32.4, 40)
    put('TM_Tidy1', 'TM_S_flowers', -786, 776, 52.4, 20, on=False); put('TM_Tidy2', 'TM_S_stubs', -463, 440, 34.6, 10, .8, on=False); put('TM_Tidy3', 'TM_S_jars', 1030, 1466, 34.5, 270, on=False)
    put('TM_OldSeat', 'vanilla:Furniture/SitCrossLeggedMarker', -492, 2976, 1, 90)
    for nm, x, y, z, h in (('TM_JournalSpot', 468, 518, 37, 200), ('TM_ReturnSpot', 0, 520, 4, 180), ('TM_GossipMark', 0, 520, 4, 0), ('TM_GalleryDoor', 0, 3330, 4, 0), ('TM_NookSpot', -830, 1070, 2, 130), ('TM_NookStand', -770, 1010, 2, 320), ('TM_CallerWait', 60, 470, 2, 180), ('TM_NinthStand', -896, 3040, 2, 270), ('TM_HrodgirWork', 40, 1830, 2, 0)): put(nm, 'vanilla:Static/XMarkerHeading', x, y, z, h)
    put('TM_CallerGift0', 'vanilla:Ingestible/FoodWineBottle02', 452, 470, 37, on=False); put('TM_CallerGift1', 'vanilla:MiscItem/Lockpick', 456, 540, 37, 40, on=False)
    # what goes in the recess, and where the darts start and stop
    for n, s in SOCKETS.items():
        x, y, h = s['at']
        for i, (p, sc) in enumerate((('blade', .95), ('spear', .95), ('dart', .66), ('oil', .95), ('gate', 1.))): put(f'TM_K{n}_Set{i + 1}', 'TM_S_part_' + p, x, y, 58.4, h, sc, on=False)
        px, py, ph = s['panel']; f = (math.sin(math.radians(ph)), math.cos(math.radians(ph))); far = {1: 304, 2: 304, 3: 560, 4: 880, 5: 880}[n]
        for i in range(3):
            o = (i - 1) * 28; z = 84 + (i - 1) * 13
            for e, d in (('A', 2), ('B', far)): put(f'TM_K{n}_Dart{i + 1}{e}', 'vanilla:Static/XMarkerHeading', px + f[0] * d + f[1] * o, py + f[1] * d - f[0] * o, z, ph)
    for i, nm in enumerate(('Aldous', 'Vero', 'Hildrun', 'Hrodgir')): put(f'TM_Mouth{nm}', base(f'TM_Voice{nm}', 'mouth', 'TACT'), 20 * i, 4470, 200)
    # everybody who lives here or drops by; the raiders are made fresh each night
    for nm, (x, y, h) in {**{k: v['sleep'] for k, v in STAFF.items()}, 'Hakkeld': LORD_IN, 'Hildrun': SPAWN[0], 'Hrodgir': (-492, 2976, 90), 'KetilJob': SPAWN[1], 'VeroCaller': SPAWN[2], 'VesnaCaller': SPAWN[3]}.items():
        put(f'TM_{nm}', f'TM_Npc{nm}', x, y, 2, h, {'Hakkeld': 1.42, 'Thane': .84, 'Sigga': 1.04}.get(nm, 1.), on=nm in STAFF, actor=True)


place()

# light base -> radius, colour (0-1), fade
LIGHTS = {**{f'TM_L_Candle{r}': (r, (1.0, .70, .40), 1.35) for r in sorted({c[4] for c in CANDLES.values()})},
          'TM_L_Day': (520, (.50, .62, .82), 1.1), 'TM_L_DayDoor': (480, (.46, .57, .78), .8), 'TM_L_DaySide': (310, (.50, .62, .82), 1.), 'TM_L_CoolB': (470, (.34, .44, .66), .85), 'TM_L_CoolB2': (320, (.34, .44, .66), .8), 'TM_L_CoolC': (320, (.34, .44, .66), .6),
          'TM_L_CoolD': (480, (.32, .42, .66), .85), 'TM_L_CoolF': (510, (.30, .40, .66), .9), 'TM_L_CoolF1': (520, (.30, .40, .66), .9), 'TM_L_CoolS': (330, (.32, .42, .66), 1.2), 'TM_L_CoolWay': (300, (.36, .44, .62), .6), 'TM_L_DeepA': (470, (1., .72, .42), 1.3), 'TM_L_DeepB': (600, (1., .72, .42), 1.35), 'TM_L_DeepC': (300, (1., .70, .40), 1.2),
          'TM_L_DeepD': (460, (1., .72, .42), 1.35), 'TM_L_DeepF': (560, (1., .72, .42), 1.4), 'TM_L_DeepS': (400, (1., .70, .40), 1.6), 'TM_L_DeepGate': (320, (1., .66, .36), 1.8), 'TM_L_DeepStar': (320, (.36, .62, .92), .9), 'TM_L_Hearth': (420, (1., .62, .32), 1.5), 'TM_L_NookGlow': (300, (1., .70, .44), .7), 'TM_L_Lantern': (300, (1., .74, .46), .8), 'TM_L_LordEyes': (420, (.36, .56, 1.), 1.1)}
AMBIENT = (.268, .288, .340)  # what the dark looks like on whatever stands upright: in a headset, less than this is gray murk
AMBIENT_UP, AMBIENT_DOWN = (.363, .389, .462), (.243, .261, .309)  # on whatever looks up: floors, steps, table tops, so that he sees where he puts his feet; and on whatever looks down
STEP = (1.25, .82)  # the gentle setting is one step lighter, the strong one a step darker
FOG = dict(near=(13, 18, 26), far=(9, 14, 23), a=120, b=5200, power=.75, most=.62)  # cold, and thick enough at the far end of the great hall that the end is guessed rather than seen
FOG_DAY = dict(FOG, near=(66, 62, 53), far=(76, 71, 60))  # by day, in the home: gray-gold daylight hanging in the air. TM_Haunt changes one into the other, slowly

import house_layout, sys; house_layout.install(sys.modules[__name__])
