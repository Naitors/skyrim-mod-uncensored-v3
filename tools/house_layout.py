"""The western wing: where everything in it stands, what switches it on, and where its people sit, work and rest.

Every placed thing hangs on a switch (`sw`): a persistent marker TM_X_<name> it takes its state from, so whole states of a
room change with one call and the wing goes dark as one. A switch written '=' is the thing itself.
Units and axes as in layout.py. Rooms and residents share one order: 0 linen, 1 bedchamber, 2 stillroom, 3 smithy, 4 cellar, 5 well."""
import json, math, os, sys
import numpy as np, castle as C
_D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/data/'; DATA = json.load(open(_D + 'house.json')); WARDROBE = json.load(open(_D + 'wardrobe.json'))
ROOMS = ('linen', 'bed', 'still', 'smithy', 'cellar', 'well')
ROOM_OF = {'linen': ('SW', 'HN'), 'bed': ('LQ', 'MC', 'HL'), 'still': ('ST', 'HS'), 'smithy': ('FG', 'HF'), 'cellar': ('CR', 'HC'), 'well': ('WL', 'HP')}
# vanilla furniture nobody here can measure: half width, half depth, height. CommonChair01 is measured from a public test file; the rest are generous guesses
VAN = {'CommonChair01': (22, 21, 70), 'UpperChair01': (25, 25, 90), 'NobleChair01': (27, 26, 96), 'CommonBed01': (42, 78, 40), 'NobleBedDouble01': (72, 92, 70), 'CraftingCookingPotSm': (28, 28, 78), 'CraftingBlackSmithForge': (84, 74, 104), 'CraftingBlacksmithAnvil': (20, 24, 56),
       'CraftingBlacksmithSharpeningWheel': (24, 42, 78), 'CraftingBlacksmithArmorWorkbench': (60, 32, 74), 'CraftingAlchemyWorkbench': (56, 34, 84), 'CraftingEnchantingWorkbench': (52, 42, 82)}
GLIMMER = {'bedsky', *(f'bedstar{k}' for k in range(len(C.STARS))), 'bellbees', 'bellbees_still', 'rosehearts', 'sunrays', 'sunrays_still', 'whale', 'whale_still'}  # nothing but light
# where candles stand in the hall, one pool to a bay: x, y, z
HALL_POOLS = ((-2496, 880, 150, 1.12), (-2490, 1384, 150, 1.), (-2492, 2300, 150, 1.), (-2504, 2776, 150, 1.), (-3640, 960, 150, 1.19), (-3640, 1345, 150, 1.), (-3524, 1842, 150, 1.), (-3504, 2300, 150, 1.), (-3590, 2745, 150, 1.))
SW = {}  # switch -> dict(ref, on, stay): stay means a raid doesn't touch it
LIGHTS = {'TM_L_Treasure': (310, (1., .70, .36), 2.5), 'TM_L_TreasureFirst': (361, (1., .70, .36), 4.2), 'TM_L_TreasureWall': (190, (1., .70, .36), 4.4), 'TM_L_DimCool': (400, (.40, .54, .78), .87), 'TM_L_Stars': (400, (.28, .50, .62), .93), 'TM_L_StarLamp': (320, (1., .68, .38), 5.47), 'TM_L_TowerLamp': (212, (1., .68, .38), 4.), 'TM_L_Nook': (130, (1., .72, .42), 2.86),
          'TM_L_GardenDay': (594, (.78, .76, .70), 6.5), 'TM_L_GardenNight': (560, (.32, .50, .70), .99), 'TM_L_GardenLamp': (310, (1., .66, .36), 5.38), 'TM_L_GardenLamp2': (260, (1., .66, .36), 4.70),
          'TM_L_HouseHearth': (440, (1., .60, .30), 4.6), 'TM_L_HouseTable': (224, (1., .68, .38), 3.6),
          # the great hall: pools, and dark between them ("Haunted and beautiful", 1)
          'TM_L_Pool': (214, (1., .66, .34), 3.9), 'TM_L_Pool2': (214, (1., .66, .34), 2.7), 'TM_L_PoolWalk': (168, (1., .64, .32), 3.6), 'TM_L_PoolThrone': (278, (1., .62, .30), 3.), 'TM_L_PoolHigh': (166, (1., .66, .34), 3.), 'TM_L_PoolHang': (210, (1., .64, .32), 2.4),
          'TM_L_HallDay': (1200, (.80, .77, .70), 5.2), 'TM_L_HallDayHigh': (560, (.80, .77, .70), 2.4), 'TM_L_HallNight': (420, (.34, .50, .82), .74), 'TM_L_HallMoon': (300, (.34, .50, .82), .80), 'TM_L_HallMoonEnd': (188, (.34, .50, .82), .75), 'TM_L_HallSky': (560, (.24, .58, .56), .60), 'TM_L_HallShaft': (470, (.42, .58, .84), 1.05),
          # daylight: gray-gold, one lamp to a room, wide and rather low, because high up and small it lights nothing but the vault. Where one of them works, stands or sits it stays below the lamp or the fire beside her, which is why it hangs where it does and why no room gets quite twice as bright (checks/glow.py). None of it may reach the old part, or through the wall into what stands in the hall
          'TM_L_RoomDay': (496, (.85, .78, .62), 2.8), 'TM_L_WellDay': (565, (.85, .78, .62), 1.58), 'TM_L_RoomDayBed': (360, (.85, .78, .62), 5.), 'TM_L_RoomDayHigh': (530, (.82, .78, .67), 2.45), 'TM_L_StDay': (505, (.85, .78, .62), 1.8), 'TM_L_FgDay': (365, (.85, .78, .62), 1.98), 'TM_L_CrDay': (353, (.85, .78, .62), 4.), 'TM_L_CrDay2': (398, (.85, .78, .62), 4.), 'TM_L_TDay': (390, (.85, .78, .62), 3.), 'TM_L_TwDay': (267, (.85, .78, .62), 3.), 'TM_L_BalconyDay': (260, (.80, .77, .70), 2.3), 'TM_L_BalconyNight': (260, (.32, .50, .70), 1.1),
          'TM_L_HouseWinDay': (113, (.72, .74, .76), 1.08), 'TM_L_HouseWinNight': (113, (.34, .52, .78), .66), 'TM_L_HouseForge': (342, (1., .52, .22), 3.35), 'TM_L_HouseSmithy2': (260, (1., .62, .34), 4.4),
          'TM_L_HouseLinen': (300, (1., .70, .40), 4.4), 'TM_L_HouseLinen2': (228, (1., .70, .42), 3.5), 'TM_L_HouseStill': (330, (1., .68, .32), 3.6), 'TM_L_HouseStill2': (252, (1., .70, .38), 3.5), 'TM_L_HouseChimney': (430, (1., .62, .33), 3.99), 'TM_L_HouseSea': (330, (.44, .58, .84), .93), 'TM_L_HouseBed': (270, (1., .66, .38), 4.2), 'TM_L_HouseBrazier': (190, (1., .56, .28), 2.64), 'TM_L_HouseEmber': (100, (1., .54, .26), .9),
          'TM_L_HouseCellar': (346, (1., .56, .33), 2.9), 'TM_L_HouseCellarCool': (300, (.46, .40, .74), .98), 'TM_L_HouseCandle': (250, (1., .66, .34), 3.74), 'TM_L_LinenMoon': (200, (.34, .52, .78), .5), 'TM_L_HouseWall': (132, (1., .72, .42), 2.86), 'TM_L_HouseGallery': (80, (1., .66, .36), 3.4), 'TM_L_HouseWater': (262, (.22, .62, .66), 1.4), 'TM_L_HouseWell2': (215, (1., .70, .44), 3.8), 'TM_L_HouseLantern': (300, (1., .68, .38), 3.3), 'TM_L_HouseCool': (400, (.32, .42, .64), .80), 'TM_L_HouseCoolRoom': (310, (.32, .42, .64), .95)}
SEATS = {}   # who -> ids she can sit on
FACE = {}    # who -> (x, y, heading, sitting, light id): where the main light has to flatter her. check 7 measures it
BOARDS = []  # display boards: (id, x, y, heading, width)
CANDLES_H = []  # house candles: (id, switch it hangs on)
CHESTS = ('Weapons', 'Armour', 'Clothes', 'Food', 'Potions', 'Ingredients', 'Souls', 'Books', 'Ore', 'Else', 'Bedside', 'Bottles', 'Larder')
WHO = tuple(DATA['people'])  # the six in the order of their rooms, then the two who came with the castle: tools/annex_lady.py, annex_guard.py
SCALE = tuple(DATA['people'][n]['scale'] for n in WHO)  # differences in height, on each of the six of her: three with a borrowed face, three that wait for one made on his PC
# what he can set something down on or hang something from. A raid leaves these standing, so nothing of his ends up on the floor
TOPS = ('bedside', 'boltshelf', 'bshelf_64', 'bshelf_96', 'bshelf_130', 'house_slabtable', 'house_table', 'sidetable', 'traytable', 'roundtable', 'house_longbox', 'house_bottlerack', 'bottlesill', 'longshelf', 'house_windowseat', 'house_wellkerb', 'house_trapbench', 'sodbench', 'pegboard_100', 'pegboard_168', 'pegboard_232', 'braidrug', 'furrug', 'oak_long', 'oak_settle', 'oak_chair', 'oak_armchair', 'armlow')
TWIN = ('house', 'hall', 'house4', 'house5') + tuple(f'lit{i}' for i in range(6))
BRICKS = {}  # room -> where its bricks are
# what she sits on, where, which way she looks, and from which stage on it is there
CORNER = [('InvisibleChairMarker', -3464, 2621, 250, 2), ('InvisibleChairMarker', -2480, 2410, 90, 1), ('InvisibleChairMarker', -2600, 794, 180, 1), ('InvisibleChairMarker', -2492, 1046, 90, 1), ('InvisibleChairMarker', -2641, 2617, 60, 2), ('InvisibleChairMarkerF', -3818, 966, 90, 1),
          (None, -3262, 2560, 180, 0), (None, -2650, 1610, 111, 0)]  # the seventh's is put down in annex_lady.py, because it can be turned; the eighth doesn't sit
STANDS = [((-3420, 1740, 300), (-3610, 2800, 40)), ((-3310, 2340, 270), (-2570, 1280, 270)), ((-2476, 1960, 60), (-3740, 1196, 270)), ((-2560, 1700, 60), (-2600, 1100, 270)), ((-2880, 2350, 330), (-2560, 2230, 215)), ((-3488, 1134, 250), (-3780, 1392, 270)), ((-2870, 2680, 160), (-2970, 2766, 190)), ((-3182, 2704, 185), (-2630, 880, 10))]
# where they stand in the six rooms, in the numbers of the new plan. first: where she is first seen; work, stand, rest; M: where she tells her four moments
ROOMSPOTS = [('R5_first', -3978, 107, 0), ('R5_work', -3978, 107, 0), ('R5_stand', -4098, 60, 52), ('R5_rest', -3978, 85, 0), ('M5_0', -3978, 107, 0), ('M5_1', -3978, 107, 0), ('M5_2', -3978, 107, 0), ('M5_3', -3868, 60, 310),
             ('R2_first', -2068, 54, 160), ('R2_work', -2068, 54, 160), ('R2_stand', -1880, 90, 250), ('R2_rest', -1836, 508, 90), ('M2_0', -2050, 14, 60), ('M2_1', -1960, 0, 190), ('M2_2', -1976, -10, 170), ('M2_3', -1950, -60, 200),
             ('R4_first', -2298, 3316, 270), ('R4_work', -2298, 3316, 270), ('R4_stand', -2150, 3330, 325), ('R4_rest', -2350, 3322, 90), ('M4_0', -2276, 3360, 60), ('M4_1', -2190, 3390, 40), ('M4_2', -2346, 3310, 90),
             ('R0_work', -3268, 3446, 270), ('R0_stand', -3252, 3556, 215), ('R0_rest', -3440, 3270, 90), ('M0_0', -3288, 3344, 20), ('M0_1', -3222, 3496, 200), ('M0_2', -3288, 3338, 20), ('M0_3', -3252, 3340, 130),
             ('R1_visit', -2262, 2606, 245), ('R1_first', -1360, 2820, 250), ('R1_work', -1305, 2806, 120), ('R1_stand', -1465, 2890, 20), ('M1_0', -1470, 2880, 20), ('M1_1', -1320, 2560, 60), ('M1_2', -1320, 2500, 30),
             ('R3_first', -1564, 880, 348), ('R3_work', -1564, 880, 348), ('R3_stand', -1730, 930, 60), ('R3_rest', -1452, 762, 120), ('M3_0', -1640, 930, 330), ('M3_1', -1545, 870, 330), ('M3_2', -1570, 1000, 200), ('M3_3', -1600, 990, 160),
             # by the fall, on the balcony, and before the door to it. At rest she is in the ice, or as good as
             ('R6_first', -3276, -412, 25), ('R6_work', -3270, -350, 40), ('R6_stand', -4085, 1462, 270), ('R6_rest', -3180, -440, 0), ('R6_visit', -2970, 2766, 190), ('M6_0', -3180, -404, 180), ('M6_1', -3216, 2520, 60), ('M6_2', -4120, 1392, 270), ('M6_3', -3764, 1330, 300),
             # the armory is upstairs, and there are no paths there: where she works is where she stays. The rest is in the hall
             ('R7_first', -2600, 990, 330), ('R7_work', -1590, 2130, 240, 674), ('R7_stand', -1590, 2130, 80, 674), ('R7_rest', -2650, 1610, 111), ('R7_visit', -2650, 1610, 111), ('M7_0', -1590, 2130, 240, 674), ('M7_1', -1590, 2130, 240, 674), ('M7_2', -2650, 1610, 111), ('M7_3', -2950, 2290, 180)]
STANDING = [(6, -2872, 2000, 130), (7, -2880, 1750, 90)]  # at the long table, for the two who don't sit down to eat
SPOTS = {}   # named marker -> (x, y, heading)
UP = {}      # ... and how high its floor lies, for those that aren't on the ground floor
WARE_FOOT = json.load(open(_D + 'tableware.json'))['foot']  # how far the middle of each of the game's own plates and cups is above what it stands on
FIRST = {}   # who -> marker she is first seen at


from castle import MOON as HP_MOON, MISTY as HP_MIST
def install(L):
    LAY[:] = [L]
    new = [False]  # are the numbers that follow the new plan's?
    def P(*a, **k): k.setdefault('new', new[0]); return L.put(*a, **k)  # numbers below are the first plan's; castle.MOVES says where each group went
    X, XH = 'vanilla:Static/XMarker', 'vanilla:Static/XMarkerHeading'; base = L.base
    L.LIGHTS.update(LIGHTS)
    M = lambda x, y, h=0.: (x, y, h % 360) if new[0] else C.moved(x, y, h)
    def sw(n, on=False, stay=False):
        if n not in SW: SW[n] = dict(ref=f'TM_X_{n}', on=on, stay=stay); P(f'TM_X_{n}', X, -3060 + 6 * (len(SW) % 18), 1560 + 6 * (len(SW) // 18), 20, on=on, wing=True, xm=True, new=True)
        return n
    def put(id, b, x, y, z=0, h=0, s=1., sw_='house', on=False, stay=False, **k):
        if sw_ == '=': SW[id[3:]] = dict(ref=id, on=on, stay=stay); return P(id, b, x, y, z, h, s, on, True, wing=True, **k)
        if sw_ in TWIN and (b[5:] if b.startswith('TM_S_') else L.BASE.get(b, {}).get('prop')) in TOPS: sw_ += '_'
        return P(id, b, x, y, z, h, s, SW[sw(sw_, stay=sw_.endswith('_'))]['on'], sw=sw_, wing=True, **k)
    import dress, re; dress.fresh()
    def D(prop, x, y, z=0, h=0, s=1., sw_='house', **k):
        "A thing that only stands there. If it is as plain as that, it is melted together with what stands round it (dress.py), and stays in a raid."
        if re.fullmatch(r'(house|hall|house[45]|(dark|lit|home|fine)\d)_?', sw_) and not set(k) - {'new', 'at'} and dress.plain(prop):
            x, y, h = (x, y, h) if k.get('new', new[0]) else C.moved(x, y, h)
            if dress.whose(x, y, z): return dress.D(sw_.rstrip('_') + '_', prop, x, y, z, h, s, at=k.get('at'))
        k.pop('at', None); return put(k.pop('id', None), 'TM_S_' + prop, x, y, z, h, s, sw_, **k)
    def F(prop, x, y, z=0, h=0, s=1., sw_='house', id=None, **k): return put(id, base('TM_FX_' + prop, prop, 'MSTT'), x, y, z, h, s, sw_, **k)
    def V(t, x, y, z=0, h=0, s=1., sw_='house', id=None, **k): return put(id, 'vanilla:' + t, x, y, z, h, s, sw_, **k)
    def A(id, prop, name, verb, x, y, z=0, h=0, s=1., sw_='house', b=None, kind='ACTI', **k): return put(id, base(b or id + 'Base', prop, kind, name, verb=verb), x, y, z, h, s, sw_, **k)
    def board(i, w, x, y, h, s, sw_): BOARDS.append((f'TM_Board{i}', *M(x, y, h), w * s)); A(f'TM_Board{i}', f'pegboard_{w}', 'Pegs and Brackets', 'Hang something on', x, y, 0, h, s, sw_, b=f'TM_BoardBase{w}', hp=(28, i))
    def spot(n, x, y, h, z=2): SPOTS[n] = M(x, y, h); P('TM_' + n, XH, x, y, z, h, wing=True)
    # always there from the first load: the wall. The switches a raid leaves alone come first
    for n, on, stay in (('floors', False, True), ('house', False, False), ('dark', False, False), ('hall', False, False), ('winday', False, False), ('winnight', False, False), ('skyday', True, True), ('skynight', False, True), ('Slip', False, True), ('PorchPlate', False, True)): sw(n, on, stay)
    for n in TWIN: sw(n + '_', stay=True)
    for i in range(6):
        for n in ('home', 'fine'): sw(f'{n}{i}'); sw(f'{n}{i}_', stay=True)
        sw(f'dark{i}_', stay=True); sw(f'early{i}_', stay=True)
    put('TM_Plaster0', 'TM_S_house_plaster', -736.6, 1392, 0, 90, sw_='=', on=True, stay=True)
    put('TM_Plaster1', base('TM_PlasterBase', 'house_plaster', 'ACTI', 'Newer Wall', verb='Lean on'), -736.6, 1392, 0, 90, sw_='=', stay=True, hp=(1, 0)); put('TM_Crumbs', 'TM_S_plasterfall', -752, 1392, 0, 90, sw_='=', stay=True)
    put('TM_Bolt', base('TM_BoltBase', 'bolteddoor', 'ACTI', 'Bolted Door', verb='Try'), -742, 1392, 0, 90, sw_='=', stay=True, hp=(27, 0)); put('TM_PlasterSpot', X, -730, 1392, 90, sw_='floors')

    # ------------------------------------------------ doorways
    D('quiltcurtain', -752, 1392, 0, 90)
    for x, y, h, hang, room in C.DOORS:
        f = (math.sin(math.radians(h)), math.cos(math.radians(h))); w = 208 if room is None else 192; g = {208: 252 if h in (90, 270) else 64, 192: 64}[w]
        D(f'tframe_96_{w}', x, y, 0, h, at=dress.cell(x + f[0] * 9, y + f[1] * 9, 0), new=True); D('hanging_' + hang, x + f[0] * 6.2, y + f[1] * 6.2, 0, h, {192: 1., 208: 1.08}[w], new=True); None if room is None else D(f'tframe_96_{w}', x - f[0] * g, y - f[1] * g, 0, h + 180, at=dress.cell(x - f[0] * (g + 9), y - f[1] * (g + 9), 0), new=True)  # each frame counts to the side it is on, not to the passage between
        if room in (None, -1): continue
        s = (f[1], -f[0]); k = ROOMS[room]; X3 = (x + f[0] * 3, y + f[1] * 3)
        put(f'TM_Brick{room}', base(f'TM_BrickBase{room}', 'brickdoor_' + k, 'ACTI', 'Bricked Door', verb='Read the chalk on'), *X3, 0, h, sw_='=', hp=(3, room), new=True); BRICKS[room] = X3
        put(f'TM_Stack{room}', 'TM_S_brickstack', x + f[0] * 14 + s[0] * 92, y + f[1] * 14 + s[1] * 92, 0, h, .62, sw_='=', new=True)

    # ------------------------------------------------ the hearth hall
    D('greathearth', -1080, 1280); put('TM_Kindling', base('TM_KindlingBase', 'kindling', 'ACTI', 'Cold Hearth', verb='Light'), -1080, 1314, 1.6, 0, sw_='dark', hp=(2, 0))
    put(None, 'TM_L_HouseCool', -1150, 1600, 200, sw_='dark')
    for p, x, y, h in (('table', -1150, 1675, 90), ('settle', -1150, 1425, 90), ('chair', -1078, 1470, 12), ('chair', -1020, 1452, 40), ('chair', -1205, 1605, 5), ('chair', -1095, 1745, 80), ('chair', -1206, 1742, 0), ('chest', -858, 1684, 90), ('chest', -858, 1780, 90), ('tall', -1454, 1490, 90), ('low', -1130, 1885, 0)): D('sheet_' + p, x, y, 0, h, sw_='dark')
    V('MoveableStatic/FireplaceWood01Burning', -1080, 1314, 7, 0, 1.25, sw_='hall', id='TM_HallFire'); V('MoveableStatic/FireplaceWood01Burning', -1128, 1310, 7, 20, .9, sw_='hall'); put('TM_HearthLightH', 'TM_L_HouseHearth', -1080, 1352, 104, sw_='hall'); V('Furniture/CraftingCookingPotSm', -1134, 1340, 0, 0, sw_='hall', id='TM_CookPot')
    A('TM_Settle', 'oak_settle', 'Settle', 'Sit on', -1183, 1444, 0, 90, sw_='hall_', hp=(5, 0, 'TM_SettleSeat')); V('Furniture/InvisibleChairMarkerF', -1159, 1459, 0, 90, sw_='hall', id='TM_SettleSeat')
    def seat(id, prop, x, y, h, deep, w='hall', kind='InvisibleChairMarker', z=0, **k):  # a chair of ours, and in it the game's own invisible place to sit. x, y: where one sits
        f = (math.sin(math.radians(h)), math.cos(math.radians(h))); D(prop, x - f[0] * deep, y - f[1] * deep, z, h, sw_=w, new=k.get('new', new[0])); V('Furniture/' + kind, x, y, z, h, sw_=w, id=id, **k)
    for i, (x, y, h) in enumerate(((-1086, 1486, 176), (-1006, 1462, 214))): seat(f'TM_FireChair{i}', 'armlow', x, y, h, 26)
    D('hobkettle', -1002, 1330, 6, 60, 1., 'hall')
    D('oak_long', -1150, 1675, 0, 90, 1., 'hall'); D('candlecluster', -1150, 1680, 52.7, 0, 1., 'hall'); F('flames_cluster', -1150, 1680, 52.7, 0, 1., 'hall'); put('TM_TableLight', 'TM_L_HouseTable', -1150, 1675, 100, sw_='hall')
    for i, (x, y, h) in enumerate(((-1091, 1571, 270), (-1209, 1571, 90), (-1091, 1675, 270), (-1209, 1779, 90), (-1209, 1675, 90), (-1091, 1779, 270))): seat(f'TM_Seat{i}', 'oak_chair', x, y, h, 17); SEATS[i] = f'TM_Seat{i}'
    seat('TM_HeadSeat', 'oak_armchair', -2700, 2037, 180, 20, hp=(30, 0), new=True)
    E_ = (C.HX1 - 3,)
    chest = lambda n, nm, x, y, h, s, w, bench=-1: (put('TM_Chest' + n, base('TM_ChestBase' + n, 'housechest', 'CONT', nm), x, y, 0, h, s, w, hp=(6, CHESTS.index(n)) if bench >= 0 or n == 'Else' else None, new=x < -2000 or n == 'Food' or new[0]))
    chest('Weapons', 'Weapons and Arrows', -835, 1684, 270, .92, 'hall'); chest('Armour', 'Armour', -835, 1766, 270, .92, 'hall'); chest('Books', 'Books', -835, 1848, 270, .92, 'hall'); chest('Else', 'Everything Else', -1469, 1500, 90, .92, 'hall'); chest('Food', 'Food and Drink', -1638, 1466, 0, .92, 'hall', 0)
    A('TM_Basket', 'basket', 'Sorting Basket', 'Open', -835, 1657, 0, 270, .84, 'hall', kind='CONT', hp=(7, 0)); D('snowboots', -858, 1524, 0, 250, .8, 'hall')
    D('bshelf_64', -832, 1766, 112, 270, 1., 'hall'); D('candlecluster', -842, 1766, 112, 0, .8, 'hall'); F('flames_cluster', -842, 1766, 112, 0, .8, 'hall'); 
    D('pegs6', -832, 1586, 120, 270, 1., 'hall'); D('candletree', -1452, 1428, 0, 20, 1., 'hall'); F('flames_tree', -1452, 1428, 0, 20, 1., 'hall')
    for i, (w, g) in enumerate(((2, 'shawl'), (0, 'robe'), (1, 'apron'), (3, 'leather'), (4, 'cloak'))): x = (-45, -27, -9, 9, 27, 45)[i]; D('peg_' + g, -832 - 1, 1586 + x, 120, 270, 1., f'home{w}')  # and the sixth peg is bare, with a puddle under it
    D('puddle1', -846, 1631, .15, 0, .8, 'home5')
    for i, (w, g) in enumerate(((5, 'linn'), (2, 'maud'), (0, 'eira'), (4, 'quin'), (1, 'azh'), (3, 'gud'))): D('shoes_' + g, -850, 1534 + i * 17, 0, 270, .72, f'home{w}')
    board(0, 168, -1128, 1920, 180, 1., 'hall'); A('TM_Shelf', 'longshelf', 'Long Shelf', 'Put something on', -1128, 1917, 0, 180, 1., 'hall', hp=(29, 0))
    D('bshelf_96', -1472, 1500, 84, 90, 1., 'hall'); D('jars', -1463, 1530, 84, 90, .8, 'hall'); D('goodglasses', -1463, 1478, 84, 90, .85, 'home4'); D('nodrip', -1150, 1640, 52.3, 0, 1., 'home2'); D('pothooks', -900, 1282, 118, 0, .9, 'home3'); D('settlequilt', -1180, 1436, 123.6 + 2.6, 90, 1., 'home0')
    for w, nm in enumerate(('eira', 'azh', 'maud', 'gud', 'quin', 'linn')):
        x, y, h = [(q['x'], q['y'], q['h']) for q in L.REFS if q['id'] == f'TM_Seat{w}'][0]; D('cup_' + nm, x + (38 if h == 90 else -38), y + (-21 if h == 90 else 21), 52.7, h + 180, 1., f'home{w}', new=True)
    V('Ingestible/FoodBread01A', -1152, 1757, 57, 30, sw_='hall'); V('Ingestible/FoodCheeseWheel01A', -1150, 1589, 56, 0, sw_='hall'); put('TM_BreakfastSpot', X, -2700, 1986, 56, sw_='hall', new=True); put('TM_Breakfast', 'TM_S_breakfast', -2700, 1986, 52.7, 0, sw_='=', new=True)
    for i in range(3): F(f'puddle{i}', *((-1120, 1545, .2), (-1330, 1745, .2), (-1264, 2200, .2))[i], 40 * i, 1., '=', id=f'TM_Puddle{i}')
    put('TM_StepsA', 'TM_S_footprints', -1264, 2300, .2, 180, sw_='='); put('TM_StepsB', 'TM_S_footprints', -1200, 1520, .2, 200, sw_='=')
    # the storm window: embrasure on the west wall, two seats in it
    A('TM_WindowSeat', 'house_windowseat', 'Window Seat', 'Sit in', -1516, 1808, 0, 90, hp=(24, 0, 'TM_WindowChair')); F('stormpane', -1516, 1808, 0, 90); F('windowsnow', -1516, 1808, 0, 90); F('windowday', -1516, 1808, 0, 90, sw_='winday'); F('windownight', -1516, 1808, 0, 90, sw_='winnight')
    V('Furniture/InvisibleChairMarkerF', -1486, 1862, 0, 180, id='TM_WindowChair'); V('Furniture/InvisibleChairMarkerF', -1486, 1754, 0, 0, id='TM_WindowChairB'); put(None, 'TM_L_HouseWinDay', -1412, 1822, 120, sw_='winday'); put(None, 'TM_L_HouseWinNight', -1412, 1822, 120, sw_='winnight')

    # ------------------------------------------------ everything that comes and goes with the four stages, melted together by part of the hall
    def furnished():
        for n, x, y, z, w in dress.register():
            if not w: L.put(None, 'TM_S_' + n, x, y, z); continue  # below, and always there
            if w[0] in 'bc' and w[1:].isdigit(): sw(w, on=w == 'b0', stay=w[0] == 'b'); put(None, 'TM_S_' + n, x, y, z, 0, sw_=w, new=True, below=True); continue
            sw(w, on=w[0] == 's' and w[1:].isdigit() and '0' in w, stay=w[-1] == '_' or w[0] == 's' and w[1:].isdigit()); put(None, 'TM_S_' + n, x, y, z, 0, sw_=w, new=True)
    # the fires below that are lit again once it has been mended, and the light that comes last of all
    for b, x, y, z, w in (('A', 0, 340, 460, 'c23'), ('B', 0, 1312, 560, 'c23'), ('D', 0, 2720, 560, 'c23'), ('F', 0, 3800, 800, 'c23'), ('S', -800, 4240, 400, 'c23'), ('S', 800, 4240, 400, 'c23'), ('Gate', 420, 4880, 150, 'c23'), ('Gate', -420, 4880, 150, 'c23'), ('C', 620, 1480, 200, 'c23'), ('Star', 0, 5190, 330, 'c3')):
        put(None, 'TM_L_Deep' + b, x, y, z, sw_=w, new=True, below=True)
    for w in ('s0', 's01', 's12', 's23', 's3', 's123', 'l0', 'l1', 'l23'): sw(w, on='0' in w, stay=w[0] == 's')  # the building's own pieces and the tableware use these as well
    at = {r['id']: r for r in L.REFS if r['id']}; dress.tableware([tuple(at[f'TM_Seat{i}'][k] for k in 'xyh') for i in range(6)], 52.3, tuple(at['TM_HeadSeat'][k] for k in 'xyh'))
    for i, (w, n, x, y, z, h, who) in enumerate(dress.WARE): V('MiscItem/' + n, x, y, z + WARE_FOOT.get(n, 0.), h, sw_=w, id=f'TM_Ware{i}', new=True, ware=True)
    # Pools of light and real dark between them. Never more than three on a piece of the building (checks/glow.py), so a pool keeps to its own bay, and what the moon does is done with few lights and long shafts
    for w, d in (('l1', 0), ('l23', 1)):
        for x, y, z, k in HALL_POOLS: put(None, 'TM_L_Pool' if d else 'TM_L_Pool2', x, y, z + d, 0, k, sw_=w, new=True)
        put(None, 'TM_L_PoolThrone', C.HCX, 2560, 150 + d, sw_=w, new=True); put(None, 'TM_L_PoolWalk', C.HCX, 1345, 330 + d, 0, .89, sw_=w, new=True); put(None, 'TM_L_PoolWalk', C.HCX, 930, 500 + d, sw_=w, new=True)
    high = []
    for x, y in ((C.HX1 - 60, C.HY0 + C.BAY), (C.HX1 - 60, C.HY0 + 3 * C.BAY), (C.HX0 + 60, C.HY0 + 2 * C.BAY + 78), (C.HX0 + 60, C.HY0 + 4 * C.BAY + 78)): high.append(('TM_L_PoolHigh', x, y, C.DECK + 158, 1.))
    for i, z in enumerate((1010, 800, 660, 640, 1030)): high.append(('TM_L_PoolHang', C.HCX, C.MID[i], z + 20, .62))
    for i, (b, x, y, z, k) in enumerate(high): L.put(f'TM_HighLamp{i}', b, x, y, z, 0, k, False, True, wing=True, new=True)  # nobody needs these by day, and then the sun has room: TM_Haunt sees to them
    put(None, 'TM_L_HallSky', C.HCX, 1842, 1470, sw_='l3', new=True); put(None, 'TM_L_HallShaft', C.HCX - 200, 1700, 640, sw_='l0', new=True)
    put(None, 'TM_L_HallDay', -3350, 1842, 800, sw_='winday', new=True); put(None, 'TM_L_HallDayHigh', C.HCX, 1842, 1150, sw_='winday', new=True); put(None, 'TM_L_HallMoonEnd', C.HCX, 2780, 960, sw_='winnight', new=True)  # one wide low sun by day. By night the moon, window by window
    for y in (1050, 2517): put(None, 'TM_L_HallNight', C.HX0 + 200, y, 230, sw_='winnight', new=True)
    for y in (1150, 2534): put(None, 'TM_L_HallMoon', C.HX0 + 180, y, 1050, sw_='winnight', new=True)
    F('sunbeams', C.HCX, 1842, 0, 0, sw_='winday', new=True); F('moonbeams', C.HCX, 1842, 0, 0, sw_='winnight', new=True); F('ribmoon', C.HCX, 1842, 0, 0, sw_='winnight', new=True)
    D('seaday', C.HCX, 1842, 0, 0, sw_='winday', new=True); D('seanight', C.HCX, 1842, 0, 0, sw_='winnight', new=True)
    for n, at in HP_MOON.items(): F('moon_' + n, *at, 0, sw_='winnight', new=True); F('sun_' + n, *at, 0, sw_='winday', new=True)
    for n, at in HP_MIST.items(): F('mist_' + n, *at, 0, sw_='house', new=True)
    for n, at in C.SEEN_FROM.items(): D('seaday_' + n, *at, 0, sw_='winday', new=True); D('seanight_' + n, *at, 0, sw_='winnight', new=True)
    F('hallsnow', C.HCX - 130, 1640, 4, 0, sw_='l0', new=True); F('veil', C.HCX, 1842, 0, 0, sw_='m3', new=True); F('veil_still', C.HCX, 1842, 0, 0, sw_='n3', new=True)
    # the winter garden: daylight through the roof, a lamp by the table, one by the tree
    G = (C.HCX, -90); put(None, 'TM_L_GardenDay', C.HCX, 60, 430, sw_='winday', new=True); put(None, 'TM_L_GardenNight', *G, 430, sw_='winnight', new=True)
    for w, z in (('l1', 189), ('l23', 190)): put(None, 'TM_L_GardenLamp', C.HCX + 190, 300, z, sw_=w, new=True); put(None, 'TM_L_GardenLamp2', C.HCX - 262, -235, z, sw_=w, new=True)
    F('fallwater', C.HCX - 12, -520, 0, 0, sw_='m3', new=True); F('fallwater_still', C.HCX - 12, -520, 0, 0, sw_='n3', new=True)
    V('Furniture/InvisibleChairMarker', C.HCX - 116, 60, 0, 90, id='TM_TreeSeat', new=True); [V('Furniture/InvisibleChairMarker', -2733, 300 + s_ * 54, 0, h_, sw_='s123', id=f'TM_TeaSeat{k_}', new=True) for k_, s_, h_ in ((0, -1, 0), (1, 1, 180))]
    # the treasury: a chest of his own for gold, and heaps that TM_Castle shows as he gets richer. It counts what he carries and what is in that chest
    T_ = C.HOUSE['T']; Z_ = C.DECK; put('TM_ChestTreasury', base('TM_ChestBaseTreasury', 'coffer_shut', 'CONT', 'Treasury Chest'), T_[0] + 240, T_[3] - 1, Z_, 180, sw_='house_', new=True)
    for k, (x, y, z, h, s_) in enumerate(((T_[0] + 316, 860, 52.6, 200, 1.), (T_[1] - 150, 800, 0, 0, .8), (-1700, 192, 0, 0, 1.), (-1850, 192, 0, 0, 1.), (-1836, 500, 0, 30, 1.), (T_[1] - 2, 520, 0, 270, 1.))): put(f'TM_Hoard{k}', f'TM_S_hoard{k}', x, y, Z_ + z, h, s_, sw_='=', new=True)
    put(None, 'TM_L_DimCool', -1790, 500, Z_ + 260, sw_='s0', new=True); put(None, 'TM_L_TreasureFirst', -1760, 470, Z_ + 263, sw_='l1', new=True); put(None, 'TM_L_TDay', -1780, 500, Z_ + 228, sw_='winday', new=True)
    # the great lamp, and a pool on the wall behind each of two of the small ones. The second is out by day: annex_haunt.NIGHTLAMPS
    put(None, 'TM_L_Treasure', -1824, 500, Z_ + 198, sw_='l23', new=True); put(None, 'TM_L_TreasureWall', -1995, 440, Z_ + 168, sw_='l23', new=True); L.put('TM_HighLamp9', 'TM_L_TreasureWall', -1625, 425, Z_ + 132, 0, 1., False, True, wing=True, new=True)
    # the tower and the room on top of it
    put(None, 'TM_L_DimCool', -2256, 3271, Z_ + 480, sw_='s0', new=True); [put(None, 'TM_L_TowerLamp', -2256, 3271, Z_ + z, sw_=w, new=True) for w, z in (('l1', 147), ('l23', 148), ('l1', 559), ('l23', 560))]; put(None, 'TM_L_TwDay', -2256, 3290, Z_ + 116, sw_='winday', new=True)
    O_ = C.HOUSE['O']; put(None, 'TM_L_Stars', -2440, 3480, 1905, sw_='winnight', new=True); put(None, 'TM_L_RoomDayHigh', -2380, 3500, 1760, sw_='winday', new=True); [put(None, 'TM_L_StarLamp', -2380, 3384, z, sw_=w, new=True) for w, z in (('l1', 1729), ('l23', 1730))]
    seat('TM_StarChair0', 'armlow_1', O_[0] + 96, 3170, 60, 26, 's123', z=1500, new=True); seat('TM_StarChair1', 'oak_armchair_1', O_[0] + 330, 3150, 320, 20, 's123', z=1500, new=True)
    A('TM_Telescope', 'telescope', 'Telescope', 'Look through', O_[0] + 150, O_[3] - 150, 1500, 315, sw_='house_', hp=(33, 0), new=True); A('TM_Telescope2', 'telescope', 'Telescope', 'Look through', C.HOUSE['BA'][0] + 64, 1462, 0, 270, .72, sw_='house_', b='TM_TelescopeBase', hp=(33, 0), new=True)
    # nine bell pulls: the house brings him from any of them to any other (TM_Castle.Pull)
    for k, (x, y, z, h) in enumerate(((C.HX1, 1475, 0, 270), (C.HOUSE['LQ'][0], 2498, 0, 90), (C.HCX + 100, 600, 0, 180), (-2050, T_[3], Z_, 180), (-2160, O_[2], 1500, 0), (-990, 1440, 0, 180), (C.HOUSE['KI'][0], 1960, 0, 90), (-2560, C.HOUSE['BH'][3], 0, 180), (C.HOUSE['AR'][0], 1730, Z_, 90))):
        A(f'TM_Pull{k}', 'bellpull', 'Bell Pull', 'Pull', x, y, z, h, sw_='house', b='TM_PullBase', hp=(34, k), new=True); f_ = math.sin(math.radians(h)), math.cos(math.radians(h)); P(f'TM_PullSpot{k}', XH, x + f_[0] * 62, y + f_[1] * 62, z + 2, h, wing=True, new=True)
    # the balcony
    D('cliff', C.HOUSE['BA'][1], 1392, 0, 270, sw_='house_', new=True, at='bc_'); D('buttresses', C.HOUSE['BA'][1], 1391, 0, 270, sw_='house_', new=True, at='bb_')  # and one so that nobody sees the back of the well room
    D('outerwall', C.HOUSE['BA'][1], C.MID[1], 0, 270, sw_='house_', new=True, at='bw_')  # the hall from outside, with its windows
    for w, z in (('l1', 159), ('l23', 160)): put(None, 'TM_L_Nook', -4110, 1562, z, sw_=w, new=True)
    put(None, 'TM_L_BalconyNight', -4185, 1360, 190, sw_='winnight', new=True); put(None, 'TM_L_BalconyDay', -4185, 1360, 190, sw_='winday', new=True)  # the moon on the balcony, and the gray day
    V('Furniture/InvisibleChairMarker', -4030, 1618, 0, 180, id='TM_SeaSeat0', new=True); V('Furniture/InvisibleChairMarker', -4050, 1172, 0, 0, id='TM_SeaSeat1', new=True)
    # and a small warm place behind the water
    q_ = C.HOUSE['Q1']; put(None, 'TM_L_Nook', q_[1] - 124, q_[2] + 90, 70, sw_='house', new=True); V('Furniture/BedrollGround', q_[0] + 150, q_[2] + 90, 1, 90, sw_='house_', id='TM_NookBed', new=True)
    # the first days: something to sleep on by the fire, and the benches, standing in the hall until the room they belong in is open
    D('pallet', -2214, 2262, 0, 0, sw_='camp1', new=True); V('Furniture/BedrollGround', -2214, 2262, 14, 0, sw_='camp1', id='TM_CampBed', new=True)
    for t, x, y, h, w, id in (('CraftingAlchemyWorkbench', -2836, 2926, 180, 'camp2', 'Alchemy'), ('CraftingEnchantingWorkbench', -2700, 2918, 180, 'camp2', 'Enchanting'), ('CraftingBlacksmithArmorWorkbench', -2968, 2928, 180, 'camp3', 'Bench'), ('CraftingBlacksmithAnvil', -3052, 2790, 40, 'camp3', 'Anvil'), ('CraftingBlacksmithSharpeningWheel', -2640, 2784, 90, 'camp3', 'Wheel')): V('Furniture/' + t, x, y, 0, h, sw_=w, id='TM_Camp' + id, new=True)

    def wonder(i, x, y, h, case, name, verb, shut, opened, moves=None, s=1., z=0):
        "A room's surprise: a case he can touch, its cover, what is under the cover, and the part that moves with its twin. A piece may stand a little way off: (prop, right, forward, up)."
        [sw(f'{n}{i}') for n in ('hid', 'won')]; A(f'TM_Wonder{i}', case, name, verb, x, y, z, h, s, f'fine{i}', hp=(32, i), new=True); c_, s_ = math.cos(math.radians(h)), math.sin(math.radians(h))
        for w, ps in ((f'hid{i}', shut), (f'won{i}', opened), (f'mov{i}', moves), (f'sti{i}', moves and (moves[0] + '_still', *moves[1:]))):
            for p in ps if isinstance(ps, list) else [ps] if ps else []: p, a, b, c = p if isinstance(p, tuple) else (p, 0, 0, 0); (F if p in GLIMMER else D)(p, x + (a * c_ + b * s_) * s, y + (b * c_ - a * s_) * s, z + c * s, h, s, w, new=True)
    def one(id, prop, x, y, z, h, s=1.): P('TM_' + id, base('TM_FX_' + prop, prop, 'MSTT') if prop in GLIMMER else 'TM_S_' + prop, x, y, z, h, s, False, True, wing=True, new=True)  # shown by its own name, not by a switch
    wonder(0, -2904, 3330, 270, 'dollcase', 'White Cabinet', 'Open', ['dolldoors_shut'], ['dolldoors_open', 'dollroom'])
    for k in range(4): one(f'Hall{k}', f'dollhall_{k}', -2904, 3330, 0, 270)
    for k in range(6): one(f'Doll{k}', f'doll_{k}', -2904, 3330, 0, 270)
    wonder(2, -2388, 60, 90, 'bellstand', 'Something under a Cloth', 'Lift', ['bellcloth'], ['bellmeadow'], ('bellbees', 0, 0, 0))
    wonder(3, -1560, 1328, 180, 'rosetrellis', 'Iron-bound Doors', 'Open', ['roseleaves_shut'], ['roseleaves_open', 'rosehearts'])
    wonder(4, -1796, 3300, 270, 'sunbox', 'Box with a Crank', 'Turn', ['suncurtain'], ['sunscene'], ('sunrays', 0, 7, 94))
    wonder(5, -3628, 60, 270, 'seaeye', 'Round Window', 'Open', ['seaeye_shut'], ['seaeye_open'], ('whale', 0, 0, 0), z=138)
    # ------------------------------------------------ 3 the smithy
    w = 'lit3'; d = 'dark3_'; p = 'home3'; new[0] = True; W, E, S_, N = C.HOUSE['FG'][:4]
    A('TM_Lamp3', 'kindling', 'Cold Forge', 'Light', -1559, 942, 0, 90, .8, d, hp=(4, 3)); put(None, 'TM_L_HouseCoolRoom', -1719, 978, 230, sw_=d); D('sheet_bed', -1452, 942, 0, 90, 1., d); D('sheet_bench', -1860, 1274, 0, 0, .9, d); D('sheet_chair', -1690, 790, 0, 0, .8, d); D('sheet_low', -1860, 668, 0, 0, .95, d); D('sheet_settle', -2076, 1130, 0, 90, .95, d)
    V('Furniture/CraftingBlackSmithForge', -1459, 942, 0, 270, sw_=w, id='TM_Forge'); put('TM_ForgeLight', 'TM_L_HouseForge', -1486, 954, 92, sw_=w); put(None, 'TM_L_HouseSmithy2', -1880, 930, 200, sw_=w); put(None, 'TM_L_FgDay', -1733, 978, 160, sw_='winday')
    V('Furniture/CraftingBlacksmithAnvil', -1690, 1000, 0, 0, sw_=w, id='TM_Anvil'); V('Furniture/CraftingBlacksmithSharpeningWheel', -1690, 770, 0, 90, sw_=w, id='TM_Wheel'); V('Furniture/CraftingBlacksmithArmorWorkbench', -1860, 1262, 0, 180, sw_=w, id='TM_ArmourBench')
    A('TM_Smelter', 'house_bloomery', 'Smelter', 'Use', -2098, 726, 0, 90, 1., w, hp=(5, 1, 'TM_SmelterMark')); V('Furniture/CraftingSmelterMarker1', -2000, 726, 0, 270, sw_=w, id='TM_SmelterMark'); F('coalglow', -2023, 726, 40, 90, .8, w)
    chest('Ore', 'Ore, Ingots and Hides', -1985, 1326, 180, .92, w, 1); D('coalheap', -1376, 815, 0, 0, 1., w); D('quenchtrough', -1560, 1078, 0, 24, .8, w)
    A('TM_TrapBench', 'house_trapbench', "The Smith's Bench", 'Lay a part on', -1860, 632, 0, 0, 1., w, hp=(14, 0)); D('toolwall', -1860, 634, 150, 0, 1., w)
    seat('TM_SettleSmith', 'oak_settle_3', W + 28, 1130, 90, 24, w)
    # her corner, south-east: she sleeps where it is warmest
    D('pallet', -1374, 704, 0, 0, 1., p); D('bshelf_64', -1400, 634, 122, 0, 1.1, p); [put(f'TM_Model{i}', base(f'TM_Trapmodel{i}', f'trapmodel{i}', 'MISC', nm), -1426 + i * 13, 643, 122.4, 0, .82, p) for i, nm in enumerate(('A Very Small Blade', 'A Very Small Bed of Spears', 'A Very Small Wall of Darts', 'A Very Small Oil-Fall', 'A Very Small Gate'))]
    D('bshelf_64', -1341, 766, 122, 270, 1., p); D('trapmodel5', -1350, 784, 122, 270, 1., p); D('stool', -1440, 668, 0, 0, 1.1, p); V('MiscItem/BasicTankard01', -1446, 668, 38, 0, sw_=p); V('Ingestible/FoodBread01A', -1433, 670, 38, 0, sw_=p)
    for k in range(4): put(f'TM_Sum{k}', f'TM_S_sum{k}', -1337.4, 688, 154, 270, .92, sw_='=')
    A('TM_Hammer', 'mallet', 'The Hammer', 'Pick up', -1690, 1000, 60, 40, 1., 'hammer', hp=(25, 3))
    for nm in ('invoice', 'invoice_paid'): put(f'TM_Paper_{nm}', base(f'TM_Book_{nm}', 'paper_' + nm, 'BOOK'), -2101, 850, 112, 90, sw_='=')
    A('TM_Pen3', 'penhook', 'The Nail', 'Take the invoice off', -2101, 816, 104, 90, 1., '=', hp=(10, 3))

    # ------------------------------------------------ 1 the bedchamber, and the cupboard off it
    w = 'lit1'; d = 'dark1_'; new[0] = True
    A('TM_Lamp1', 'kindling', 'Cold Hearth', 'Light', -1439, 2336, 4, 0, .8, d, hp=(4, 1)); put(None, 'TM_L_HouseCoolRoom', -1410, 2670, 260, sw_=d); D('sheet_bed', -1160, 2702, 0, 90, 1.05, d); D('sheet_tall', -1100, 2470, 0, 270, 1., d); D('sheet_chair', -1510, 2450, 0, 330, 1., d); D('sheet_low', -1465, 2970, 0, 180, .9, d)
    V('MoveableStatic/FireplaceWood01Burning', -1439, 2330, 13, 0, .9, sw_=w, id='TM_BedFire'); put(None, 'TM_L_HouseChimney', -1439, 2396, 96, sw_=w); put(None, 'TM_L_HouseSea', -1330, 2930, 190, 0, .72, sw_='winnight'); put(None, 'TM_L_RoomDayBed', -1681, 2673, 243, sw_='winday')
    V('Furniture/NobleBedDouble01', -1160, 2702, 0, 90, sw_=w, id='TM_GreatBed'); chest('Clothes', 'Clothes and Jewellery', -1058, 2494, 270, 1., w); L.BASE['TM_ChestBaseClothes']['prop'] = 'house_wardrobe'; chest('Bedside', 'Bedside', -1310, 2702, 270, .6, w)
    for y in (2580, 2824): D('bedside', -1070, y, 0, 270, .9, w)
    put('TM_BedLight', 'TM_L_HouseBed', -1250, 2830, 104, sw_=w); D('candletree', -1220, 2866, 0, 0, .9, w); F('flames_tree', -1220, 2866, 0, 0, .9, w)
    seat('TM_ReadChair', 'armlow_1', -1532, 2472, 140, 26, w); seat('TM_AzhChair', 'armlow_1', -1342, 2472, 222, 26, w); D('furrug', -1439, 2410, .2, 0, 1., w); D('traytable', -1804, 2560, 0, 90, .95, w); board(1, 100, -1821, 2560, 90, 1., w)
    F('slitsnow', -1266, 3002, 0, 180, 1., w); D('shutterview', -1821, 2950, 122, 90, .95, w); A('TM_Bell2', 'brassbell', 'Brass Bell', 'Ring', -1821, 2626, 124, 90, 1., w, hp=(11, 0))
    D('polishedboots', -1320, 2624, 0, 70, .95, 'stay1_1'); seat('TM_SecondChair', 'oak_armchair_1', -1384, 2922, 200, 20, 'stay1_2'); D('bestquilt', -1160, 2702, 40, 270, 1.25, 'stay0_3'); put('TM_StepsC', 'TM_S_footprints', -1705, 2510, .3, 20, sw_='stay5_2')
    wonder(1, -1278, 2617, 270, 'bedtassel', 'Silk Tassel', 'Pull', [], [('bedsky', 85, -114, 108)], z=130)
    for k in range(len(C.STARS)): one(f'Star{k}', f'bedstar{k}', -1164, 2702, 237.4, 270)  # only ever one of them: the first so many
    new[0] = False; p = 'home1'; D('cot', -928, 2496, 0, 90, .97, p); put(None, 'TM_L_HouseEmber', -928, 2500, 84, sw_=p); D('knives', -992, 2420, 104, 90, .8, p); D('lengthrack', -864, 2418, 0, 270, 1., p); D('bshelf_64', -992, 2420, 62, 90, .95, p); D('coaldish', -983, 2408, 62, 0, .8, p); V('MiscItem/BlacksmithTongs01', -983, 2436, 64, 0, sw_=p); D('foldedarmour', -978, 2456, 0, 90, .62, p)
    [put(f'TM_Change1_{k}', f'TM_S_warmap{k}', -928, 2527.5, 104, 180, .9, sw_='=') for k in range(3)]

    # ------------------------------------------------ 2 the stillroom
    w = 'lit2'; d = 'dark2_'; p = 'home2'; new[0] = True; W, E, S_, N = C.HOUSE['ST'][:4]
    A('TM_Lamp2', 'workcandle', 'Cold Work Candle', 'Light', -2010, 50, 0, 0, 1., d, hp=(4, 2)); put(None, 'TM_L_HouseCoolRoom', -2038, 215, 230, sw_=d); D('sheet_table', -2060, 224, 0, 0, .95, d); D('sheet_tall', -1890, S_ + 26, 0, 0, 1., d); D('sheet_bed', -1750, 480, 0, 0, .9, d); D('sheet_low', -2340, 230, 0, 90, 1., d); D('sheet_bench', -2230, -110, 0, 0, 1., d)
    V('Furniture/CraftingAlchemyWorkbench', W + 60, 230, 0, 90, sw_=w, id='TM_Alchemy'); V('Furniture/CraftingEnchantingWorkbench', E - 72, 190, 0, 270, sw_=w, id='TM_Enchanting'); chest('Ingredients', 'Ingredients', W + 2, 350, 90, .88, w, 2); chest('Potions', 'Potions', W + 2, 424, 90, .88, w); chest('Souls', 'Soul Gems and Scrolls', -2140, N - 2, 180, .88, w, 3)
    D('house_waxstove', -2060, S_ + 2, 0, 0, 1., w); D('workcandle', -2010, 50, 0, 0, 1., w); F('flame_one', -2009, 50, 92.6, 0, 1.4, w); put('TM_StillLight', 'TM_L_HouseStill', -2010, 50, 104, sw_=w); put(None, 'TM_L_HouseStill2', -2230, 345, 235, sw_=w); put(None, 'TM_L_StDay', -1967, 97, 166, sw_='winday'); D('bshelf_64', W, 388, 100, 90, 1.1, w)
    D('dips_full', -2140, 230, 194, 0, 1., w); D('dips_half', -1936, 230, 194, 0, 1., w)
    # her bed in the corner behind the door, its curtains, and the bees at its foot
    V('Furniture/CommonBed01', -1740, 508, 0, 0, sw_=p, id='TM_MaudBed'); D('boxbedframe', -1738, 508, 0, 0, 1., p); D('motherswreath', -1738, 425, 116, 180, 1., p); D('dipcurtain', -1788, 536, 0, 90, .98, p); D('skeps', E - 2, 340, 0, 270, .92, p); D('stool', -1786, 404, 0, 0, 1., p)
    D('bshelf_96', E, 334, 122, 270, 1., p); D('wonkies', E, 334, 122, 270, 1., p); [put(f'TM_Change2_{k}', f'TM_S_wonky{k}', E - 8, 294, 122, 270, 1., sw_='=') for k in range(3)]; D('cords', E, 334, 214, 270, 1., p); D('roundtable', -1860, 440, 0, 0, 1., p); D('nodrip', -1865, 448, 46.4, 0, 1., p); F('flame_one', -1865, 448, 71.4, 0, 1., p); V('Ingestible/FoodHoney', -1853, 432, 49, 0, sw_=p); V('Ingredient/BeeHoneyComb', -1867, 430, 49, 0, sw_=p); V('Ingestible/FoodBread01A', -1849, 446, 49, 60, sw_=p)
    [put(f'TM_Drying{k}', 'TM_S_dips_' + n, -2038, 230, 194, 0, 1., sw_='=') for k, n in enumerate(('few', 'half', 'full'))]
    A('TM_ThumbDish', 'thumbdish', 'Dish of Wax Thumbs', 'Take from', W + 9, 372, 100, 0, .9, p, hp=(13, 0)); put('TM_GiftSpot2', X, W + 9, 408, 104, sw_=p)
    D('stillpost', -2204, N, 0, 180, 1., w)
    for nm in ('order', 'order_signed'): put(f'TM_Paper_{nm}', base(f'TM_Book_{nm}', 'paper_' + nm, 'BOOK'), -2203.6, N - 8, 118, 180, sw_='=')
    A('TM_Pen2', 'penhook', 'A Pen on a String', 'Take', -2203.6, N - 8, 86, 180, .92, '=', hp=(10, 2))
    new[0] = False; put('TM_Crate', base('TM_CrateBase', 'candlecrate', 'ACTI', 'Crate of Candles', verb='Look at'), -2206, 2600, 0, 290, sw_='=', hp=(26, 0), new=True)

    # ------------------------------------------------ 3
    w = 'lit0'; d = 'dark0_'; p = 'home0'; new[0] = True; W, E, S_, N = C.HOUSE['SW'][:4]
    A('TM_Lamp0', 'candletree', 'Cold Candle Tree', 'Light', -3338, 3564, 0, 0, 1., d, hp=(4, 0)); put(None, 'TM_L_HouseCoolRoom', -3254, 3416, 230, sw_=d); D('sheet_table', -3330, 3448, 0, 90, .85, d); D('sheet_bed', -3546, 3128, 0, 0, 1., d); D('sheet_tall', E - 28, 3470, 0, 270, 1., d); D('sheet_bench', -3240, N - 60, 0, 0, 1., d)
    D('house_slabtable', -3330, 3440, 0, 90, .92, w); D('candletree', -3338, 3564, 0, 0, 1., w); F('flames_tree', -3338, 3564, 0, 0, 1., w); put('TM_LinenLight', 'TM_L_HouseLinen', -3338, 3554, 100, sw_=w); put(None, 'TM_L_HouseLinen2', -3070, 3300, 225, sw_=w); put(None, 'TM_L_RoomDay', -3256, 3484, 285, sw_='winday'); put(None, 'TM_L_LinenMoon', -2975, 3700, 140, sw_='winnight')
    V('Furniture/CommonChair01', -3268, 3446, 0, 270, sw_=w, id='TM_EiraChair'); D('boltshelf', E - 1, 3480, 0, 270, .92, w); A('TM_Tanning', 'house_tanframe', 'Tanning Frame', 'Use', E - 1, 3190, 0, 270, .86, w, hp=(5, 2, 'TM_TanMark')); V('Furniture/CraftingTanningRackMarker', E - 48, 3190, 0, 90, sw_=w, id='TM_TanMark')
    seat('TM_SewChair', 'armlow_0', -3530, 3590, 100, 26, w)
    D('registerstand', -3046, 3070, 0, 0, 1., w); D('mendbasket', -3260, 3520, 0, 0, .9, w); D('candlecluster', -3338, 3386, 53.6, 0, .9, w); F('flames_cluster', -3338, 3386, 53.6, 0, .9, w); [V('MiscItem/' + n, x, y, 56, h, sw_=w) for n, x, y, h in (('RuinsLinenPile01', -3338, 3496, 0), ('RuinsScissor', -3316, 3468, 40), ('RuinsEmbalmingPick', -3312, 3424, 100))]
    for i in range(4): put(f'TM_Shape{i}', 'TM_S_sheet_person', -3398 + i * 42, 3064, 0, (4, -6, 3, 8)[i], (.97, 1., .96, 1.02)[i], sw_='=')
    put('TM_Folded', 'TM_S_sheet_folded', -3398, 3066, 0, 90, sw_='='); [D(f'dressform{i}', -3356 + i * 42, 3064, 0, (-8, 10, 0)[i], 1., 'forms') for i in range(3)]
    D('tapestrycurtain', -3474, 3150, 0, 90, 1., p); V('Furniture/CommonBed01', -3550, 3126, 0, 0, sw_=p, id='TM_EiraBed'); D('alcove', -3550, 3126, 0, 0, .98, p); D('bestquilt', -3550, 3114, 33, 0, 1., p); D('sampler', W + 3, 3126, 104, 90, .9, p); D('feltslippers', -3500, 3238, 0, 90, .9, p)
    D('house_stonecoffin', -3564, 3304, 0, 0, .9, p); D('bshelf_130', W, 3308, 92, 90, 1., p); D('littlestaff', W, 3308, 92, 90, 1., p); D('bshelf_130', W, 3308, 68, 90, 1., p)
    for i, nm in enumerate(('eira', 'azh', 'maud', 'gud', 'quin', 'linn')): D('doll_' + nm, W + 9, 3256 + i * 15, 68, 90, .95, f'home{i}')
    D('doll_him', W + 9, 3350, 68, 90, 1., 'stay0_1'); D('hotcup', -3300, 3402, 53.6, 60, 1., p); D('hotcup', -3302, 3382, 53.6, 200, 1., 'stay0_1'); D('bshelf_64', -2960, S_, 122, 0, 1., p); D('eirathings', -2960, S_ + 1, 122, 0, .68, p)
    A('TM_Pincushion', 'pincushion', 'Pincushion', 'Take the ribbon from', -3312, 3488, 53.6, 0, .9, p, hp=(12, 0)); D('ribbon', -3312, 3488, 58, 40, .7, 'ribbon'); A('TM_PatternBook', 'patternbook', 'Pattern Book', 'Look through', -3348, 3420, 53.6, 270, .62, p, hp=(19, 0))
    D('bshelf_64', E, 3190, 158, 270, .8, 'Stoat'); D('stoatthing', E - 5, 3190, 158, 82, 1., 'Stoat')
    [put(f'TM_Change0_{k}', 'TM_S_work_' + n, -3310, 3446, 53.6, 90, .9, sw_='=') for k, n in enumerate(('sleeve', 'glove', 'hat'))]
    new[0] = False

    # ------------------------------------------------ 4 the cellar
    w = 'lit4'; d = 'dark4_'; p = 'home4'; new[0] = True; W, E, S_, N = C.HOUSE['CR'][:4]
    A('TM_Lamp4', 'brazier', 'Cold Brazier', 'Light', -2338, 3440, 0, 0, .9, d, hp=(4, 4)); put(None, 'TM_L_HouseCoolRoom', -2146, 3416, 230, sw_=d); D('sheet_low', -2010, 3432, 0, 90, 1., d); D('sheet_settle', -2190, S_ + 28, 0, 0, .9, d); D('sheet_tall', -2140, N - 30, 0, 0, 1., d)
    for x, y, h in ((-1942, S_, 0), (-1845, S_, 0), (E, 3176, 270), (W, 3110, 90)): D('house_bottlerack', x, y, 0, h, 1., 'house4')
    A('TM_Sill', 'bottlesill', 'The Sill', 'Leave something on', E, 3532, 0, 270, 1., 'house4', hp=(15, 0)); put(None, 'TM_L_HouseCellarCool', -1960, 3500, 170, sw_='winnight'); put(None, 'TM_L_HouseCandle', -2332, 3720, 150, sw_='winnight'); put(None, 'TM_L_CrDay', -2323, 3591, 290, sw_='winday'); put(None, 'TM_L_CrDay2', -1947, 3588, 249, sw_='winday'); D('brazier', -2338, 3440, 0, 0, .9, w); F('brazierfire', -2338, 3440, 61, 0, .65, w)
    chest('Bottles', 'Bottles', E, 3410, 270, .92, w); put('TM_ChestLarder', base('TM_ChestBaseLarder', 'larderrack', 'CONT', 'Larder'), E, 3668, 0, 270, .9, w)
    D('house_longbox', -2412, 3320, 0, 0, 1., 'house4'); put('TM_LidShut', 'TM_S_boxlid', -2412, 3320, 52, 0, sw_='='); put('TM_LidAjar', 'TM_S_boxlid', -2398, 3320, 52, 4, sw_='='); put('TM_LidOff', 'TM_S_boxlid', -2458, 3320, 40, 0, .98, sw_='=', ay=78); A('TM_LongBox', 'longboxhandle', 'The Long Box', 'Consider', -2412, 3320, 0, 0, 1., 'house4', hp=(26, 4))
    V('Furniture/UpperChair01', -2298, 3316, 0, 270, sw_=w, id='TM_QuinChair'); put('TM_CellarLight', 'TM_L_HouseCellar', -2336, 3418, 92, sw_=w); D('emptybottle', E - 15, 3540, 58, 0, 1., 'first4')
    [seat(f'TM_TasteChair{k}', 'oak_armchair_4', x, 3432, h, 20, w) for k, (x, h) in enumerate(((-2070, 90), (-1950, 270)))]
    D('house_dressingtable', W, 3560, 0, 90, .95, p); D('cleansquare', W - 1.8, 3560, 112, 90, .9, p); D('house_chaise', -2196, S_ + 1, 0, 0, .92, p); D('velvetwall', W, 3320, 0, 90, 1., p); D('turnedportrait', -2196, S_, 178, 0, 1., p); D('gowntrunk', -2064, S_ + 12, 0, 0, .9, p)
    A('TM_CauldronE', 'cauldron_empty', 'The Stock', 'Consider', -2246, 3530, 0, 20, 1., '=', hp=(26, 1)); A('TM_CauldronF', 'cauldron_full', 'The Stock', 'Consider', -2246, 3530, 0, 20, 1., '=', hp=(26, 2)); D('sidetable', -2262, 3268, 0, 0, 1., p); D('sidetable', -2194, 3544, 0, 20, .8, p); V('MiscItem/WoodenLadle01', -2200, 3546, 41, 30, sw_=p); V('MiscItem/DLC1SilverGobletBlood01', -2186, 3538, 43, 0, sw_=p)
    [put(f'TM_Change4_{k}', f'TM_S_letters{k}', W + 14, 3528, 51.4, 100, .9, sw_='=') for k in range(3)]; [put(f'TM_Open4_{k}', f'TM_S_openbottle{k}', -2276, 3281, 48.4, 20 * k, .9, sw_='=') for k in range(3)]; D('wineglass', E - 15, 3520, 58, 0, 1., 'stay4_1'); D('wineglass', E - 15, 3556, 58, 0, 1., p)
    for nm in ('lease', 'lease_signed'): put(f'TM_Paper_{nm}', base(f'TM_Book_{nm}', 'leaseflat' + nm[5:], 'BOOK'), -2270, 3258, 48.2, 262, .74, sw_='=')
    A('TM_Pen4', 'quillpot', 'Pen and Ink', 'Take', -2246, 3272, 48.2, 30, 1., '=', hp=(10, 4)); new[0] = False; put('TM_Paper_lease_framed', base('TM_Book_lease_framed', 'paper_lease_framed', 'BOOK'), -1471.6, 1556, 116, 90, .9, sw_='=')

    # ------------------------------------------------ 5 the gallery and the well
    w = 'lit5'; d = 'dark5_'
    for i, (x, y, h) in enumerate(((-1312, 2050, 90), (-1312, 2292, 90), (-1216, 2050, 270), (-1216, 2292, 270))): board(i + 2, 232, x, y, h, .98, 'house5')
    for y in (2048, 2334): D('lantern', -1264, y, 185, 0, 1., 'house5'); D('lampchain', -1264, y, 183.4, 0, 1., 'house5'); put(None, 'TM_L_HouseGallery', -1287, y, 150, sw_='house5')
    new[0] = True; W, E, S_, N = C.HOUSE['WL'][:4]; wx, wy = -3978, 215; p = 'home5'  # the well, and what goes with it
    D('house_wellkerb', wx, wy, 0, 180, 1., 'house5'); F('wellwater', wx, wy, 0, 180, 1., 'house5'); F('wellglow', wx, wy, 0, 180, 1., w); put(None, 'TM_L_HouseWater', wx, wy, 90, sw_='winnight'); put(None, 'TM_L_WellDay', -4100, 190, 280, sw_='winday'); put(None, 'TM_L_HouseCoolRoom', wx, wy + 60, 240, sw_=d); F('fountainfall', -3738, S_, 0, 0, 1., w)
    put('TM_LidOn', 'TM_S_welllid', wx, wy, 37, 195, sw_='='); put('TM_LidHalf', 'TM_S_welllid', wx - 44, wy + 54, 37, 210, sw_='='); put('TM_LidLean', 'TM_S_welllid', -4060, N - 26, 78, 180, .86, sw_='=', ax=-78)
    A('TM_LidRing', 'ringhandle', 'The Lid', 'Lift', wx - 44, wy + 54, 37, 210, 1., '=', hp=(16, 0)); put(None, 'TM_L_HouseWell2', -3800, 430, 215, sw_=w); A('TM_Lamp5', 'lanternlow', 'Cold Lantern', 'Light', -4178, 159, 0, 180, 1., d, hp=(4, 5))
    for i, (x, y, h) in enumerate(((-3780, 315, 270), (-3780, 211, 270), (-3780, 107, 270), (-4176, 315, 90), (-4176, 211, 90), (-4176, 107, 90))):
        A(f'TM_Bowl{i}', 'house_plinthbowl', 'Stone Bowl', 'Touch the water in', x, y, 0, h, 1., 'house5', b='TM_BowlBase', hp=(17, i)); i or (F('bowlwater', -3978, 211, 0, 0, 1., w), F('bowlglow', -3978, 211, 0, 0, 1., w)); put(f'TM_Far{i}', XH, -3994, 440 + i, 4, 0, 1., 'floors')
    put('TM_LanternLight', 'TM_L_HouseLantern', -4160, 165, 113, sw_=w); D('lanternlow', -4178, 159, 0, 180, 1., w); F('flame_one', -4178, 159, 78, 0, 1.3, w); seat('TM_GrottoSeat', 'mosspatch', W + 42, -76, 90, 0, w)
    for x, y, h, z in ((-4260, 280, 20, .7), (-3700, 420, 80, .7), (-4010, 20, 140, .8)): D('mosspatch', x, y, 0, h, z, 'house5')
    D('mosswall', W, 300, 210, 90, 1.3, 'house5'); D('mosswall', E, 420, 230, 270, 1.4, 'house5')
    for x, y, h, z in ((-4082, S_ + 14, 0, .8), (-3872, S_ + 14, 50, .7), (-4300, 330, 90, .7)): D('fern', x, y, 0, h, z, 'house5')
    D('sodbench', -4080, 24, 0, 180, .8, w); D('towelrail', E, 366, 116, 270, .9, p); D('bshelf_130', W, 215, 122, 90, 1., p); D('foundrow', W + 9, 213, 122, 90, .8, p); V('MiscItem/DwarvenCog', W + 9, 235, 126, 0, sw_=p); [put(f'TM_Change5_{k}', f'TM_S_found{k}', W + 9, 163, 122, 90, .8, sw_='=') for k in range(3)]
    D('shells', -3913, 130, 37, 220, .9, p); V('Ingestible/FoodClamMeat', -3932, 121, 40, 0, sw_=p); V('Ingestible/FoodSalmon', -4026, 123, 40, 60, sw_=p); put('TM_Paper_damp', base('TM_PaperBase_damp', 'paper_damp', 'ACTI', 'A Damp Sheet', verb='Read'), -3920, N - .4, 112, 180, sw_='=', hp=(22, 0)); A('TM_WellCup', 'wellcup', 'A Full Cup', 'Drink from', -4052, 287, 37, 0, 1., 'stay5_1', hp=(23, 0)); D('liveshere', -3870, N - 4.4, 150, 180, 1.2, 'stay5_4'); D('crossstitch', -3870, N - 4.4, 150, 180, 1.2, 'stay5_4')
    new[0] = False

    # ------------------------------------------------ candles in the house that are only toys
    def hc(x, y, z, s): i = len(CANDLES_H); put(f'TM_HC{i}', base('TM_HouseCandleBase', 'housecandle', 'ACTI', 'House Candle', verb='Pinch or light'), x, y, z, 31 * i % 360, 1., s, hp=(18, i)); put(f'TM_HF{i}', base('TM_FX_flame_one', 'flame_one', 'MSTT'), x, y, z + 17.4, 0, sw_='='); CANDLES_H.append((f'TM_HC{i}', s))
    hc(-1150, 1625, 52.3, 'home2'); new[0] = True; hc(-1079, 2578, 41.6, 'lit1'); hc(-1079, 2822, 41.6, 'stay2_4'); hc(-3338, 3366, 53.6, 'lit0'); new[0] = False; new[0] = True; hc(-2379, 390, 100, 'lit2'); new[0] = False; hc(-1716, 1322, 0, 'home2'); hc(-1494, 1882, 71, 'order'); new[0] = True; hc(-1802, 2558, 52, 'order'); new[0] = False; hc(-1463, 1552, 84.2, 'order')

    # ------------------------------------------------ on the walls: rules, chips, knocker, the northern porch
    A('TM_Heights', 'heightboard', 'Notched Plank', 'Look at', -1472, 1584, 0, 90, 1., '=', hp=(26, 5))
    put('TM_AmendedRef', base('TM_Amended', 'rules_amended', 'BOOK'), -832.6, 1312, 112, 270, sw_='=')
    for i in range(14): a = i % 7; b = i // 7; put(f'TM_ChipRef{i}', base(f'TM_Chip{i}', 'chipstone', 'BOOK'), -146 - a * 15 + b * 7, 4330 - b * 20 - (a % 2) * 4, 0, 172 + (i * 37) % 21, sw_='=', stay=True)
    for i in (14, 15): P(f'TM_ChipRef{i}', base(f'TM_Chip{i}', 'chipstone', 'BOOK'), -153 - (i - 14) * 22, 4290 - (i - 14) * 5, 0, 176 + i, on=False, wing=True)  # these two without a switch of their own
    A('TM_Knocker', 'knocker', 'A Sour Face', 'Knock with', -44, -20.5, 104, 180, .8, '=', stay=True, hp=(31, 0))
    for r in (('bigdrift', 0, -447.6, 0, 0, 1.), ('bigdrift', -96, -250, 0, 90, .8), ('bigdrift', 96, -170, 0, 270, .62), ('iciclerow', 0, -40, 489, 180, 1.35), ('rime', 0, 4, .1, 0, 1.), ('rimewall', -142, .5, 0, 0, 1.), ('rimewall', 140, .5, 0, 0, .85), ('bigdrift', -70, 14, 0, 0, .3)): P(None, 'TM_S_' + r[0], *r[1:4], r[4], r[5], north=True)
    put(None, base('TM_FX_skyday', 'skyday', 'MSTT'), 0, -447.4, 178, sw_='skyday', north=True); put(None, base('TM_FX_skyaurora', 'skyaurora', 'MSTT'), 0, -447.4, 178, sw_='skynight', north=True); P('TM_PackIce', 'TM_SM_PackIce', 0, -430, -60, north=True)

    # ------------------------------------------------ what is added to the first rooms, and small things with switches of their own
    put('TM_SlipRef', base('TM_Slip', 'slipnote', 'BOOK'), -710.5, 1186.2, 75.1, 0, ax=-28, sw_='Slip', new=True)
    F('coalglow', -1080, 1312, 12, 0, .8, 'catch'); put(None, 'TM_L_HouseEmber', -1080, 1352, 40, sw_='catch')
    put('TM_LetterRef', base('TM_LetterHouse', 'letterfold', 'BOOK'), -1087, 2592, 41.8, 270, .9, sw_='Letter', hr=1, new=True)
    for a in range(1, 4):
        for w_ in range(5): put(f'TM_Reg{a}{w_}', base(f'TM_Register{a}{w_}', 'registerpages', 'BOOK'), -3046, 3070, 0, 0, sw_='=', new=True)
    for i in range(8): put(f'TM_Pact{i}', base(f'TM_Contract{i}', 'paper_contract_signed' if i & 1 else 'paper_contract', 'BOOK'), -1445, 3001.5, 116, 180, sw_='=', new=True)
    A('TM_Pen1', 'penhook', 'A Pen on a String', 'Take', -1410, 3001.5, 104, 180, 1., '=', hp=(10, 1), new=True)
    put('TM_Supper', 'TM_S_supper', -1150, 1675, 52.3, 90, sw_='='); put('TM_PlateLeft', 'TM_S_placesetting', -205, 4350, .2, 170, .9, sw_='PorchPlate')
    A('TM_LidEdge', 'ringhandle', 'The Lid', 'Look along', -4060, 574, 78, 180, 1., '=', ax=-78, hp=(16, 1), new=True); D('nodrip', -1150, 1600, 52.3, 0, .9, 'stay2_2'); F('flame_one', -1150, 1600, 52.3 + 22.6, 0, 1., 'stay2_2')
    D('redbottle', -1811, 3500, 58, 200, 1., 'Bottle', new=True); P('TM_ThumbRef', 'TM_S_waxthumb', -2379, 356, 100, on=False, wing=True, new=True); P('TM_HatShown', 'TM_S_hat_fine', 428, 213, 82.5, 20, on=False, wing=True)
    for i, (x, y) in sorted(BRICKS.items()): P(f'TM_BrickSpot{i}', X, x, y, 90, wing=True, new=True)
    for i, (x, y, z, *n) in enumerate(((-3338, 3564, 100, True), (-1719, 1936, 60, True), (-2010, 50, 92, True), (-1486, 954, 60, True), (-2338, 3440, 60, True), (-4178, 159, 78, True))): P(f'TM_LampSpot{i}', X, x, y, z, wing=True, new=bool(n))
    for n, x, y, z in (('PorchSpot', 0, -440, 178), ('HearthSpot', -1080, 1330, 40), ('WindowSpot', -1508, 1808, 120), ('HallSpot', -1120, 1600, 60)): P('TM_' + n, X, x, y, z, 0, wing=True)
    P('TM_SongSpot', X, -3978, 215, 20, wing=True, new=True); P('TM_BedSpot', X, -1500, 2400, 4, 315, wing=True, new=True); P('TM_SlitSpot', X, -1546, 2584, 130, wing=True, new=True)
    put('TM_HearthHum', 'TM_SM_Hearth', -1080, 1320, 30, sw_='hall'); put('TM_WindowHum', 'TM_SM_WindowMutter', -1500, 1808, 120, sw_='hall'); put('TM_BeeHum', 'TM_SM_Bees', -1720, 340, 60, sw_='home2', new=True); put('TM_ForgeHum', 'TM_SM_ForgeHum', -1459, 942, 60, sw_='lit3', new=True); put('TM_WellHum', 'TM_SM_WellHum', -3978, 215, 0, sw_='house5', new=True); put('TM_FallHum', 'TM_SM_FallSong', C.HCX - 12, -330, 40, sw_='l3', new=True); put('TM_SeaHum', 'TM_SM_SeaSong', C.HX0 - 330, 1392, -60, sw_='house', new=True)

    # ------------------------------------------------ where he lands, and where they are. Headings are where they look
    # her own places in the hall, besides the one by the fire: first a seat, then two to stand. dress.py puts the furniture there
    for i, (kind, x, y, h, _) in enumerate(CORNER):
        if kind: V('Furniture/' + kind, x, y, 0, h, sw_='hall', id=f'TM_Corner{i}', new=True)
        elif i == 7: P(f'TM_Corner{i}', XH, x, y, 2, h, wing=True, new=True)
    for i, x, y, h in STANDING: SPOTS[f'Seat{i}'] = (x, y, h); P(f'TM_Seat{i}', XH, x, y, 2, h, wing=True, new=True)
    for i, two in enumerate(STANDS):
        for k, (x, y, h) in enumerate(two): SPOTS[f'R{i}_corner{k + 1}'] = (x, y, h); P(f'TM_R{i}_corner{k + 1}', XH, x, y, 2, h, wing=True, new=True)
    SPOTS['HomeSpot'] = (-2200, 2160, 199); P('TM_HomeSpot', XH, -2200, 2160, 2, 199, wing=True, new=True)  # four meters clear of every place where somebody may stand or sit: checks/try_household.py
    spot('PorchBack', 0, 520, 180)
    for n, x, y, h in (('R0_first', -1095, 1605, 270), ('R0_visit', -1300, 1600, 90),
                       ('R1_rest', -928, 2432, 180),
                       ('R2_visit', -940, 1480, 225),
                       ('R3_visit', -1000, 1540, 200),
                       ('R4_visit', -1390, 1470, 100),
                       ('R5_visit', -1330, 1700, 120)): spot(n, x, y, h)
    for n, x, y, h in (('M1_3', -928, 2396, 180),
                       
                       ('M4_3', -1060, 1440, 350)): spot(n, x, y, h)
    for n, x, y, h, *z in ROOMSPOTS: SPOTS[n] = (x, y, h); UP.update({n: z[0]} if z else {}); P('TM_' + n, XH, x, y, *(z or [2]), h, wing=True, new=True)
    for i in range(len(WHO)): P(f'TM_Lead{i}', XH, *SPOTS[f'M{i}_0'][:2], UP.get(f'M{i}_0', 2), 0, wing=True, new=True)
    V('Furniture/SitLedgeMarker', -3978, 113, 34, 0, sw_='floors', id='TM_LinnLedge', new=True); V('Furniture/BedrollGround', -1374, 704, 14, 0, sw_='home3', id='TM_GudrunPallet', new=True)
    for nm in WHO: P(f'TM_Mouth{nm}', base(f'TM_Voice{nm}', 'mouth', 'TACT'), -1150, 1600, 100, wing=True)
    P('TM_MouthRavenna', base('TM_VoiceRavenna', 'mouth', 'TACT'), 100, 4470, 200)
    for i, nm in enumerate(WHO):
        for f in range(2 * 3): P(f'TM_{nm}{f}', f'TM_Npc{nm}{f}', *[SPOTS[f'R{i}_first'][k] for k in (0, 1)], 2, SPOTS[f'R{i}_first'][2], SCALE[i], on=False, actor=True, wing=True, new=True)
    FACE.update({i: (*SPOTS[f'R{i}_work'], sit, light) for i, (sit, light) in enumerate(((True, 'TM_LinenLight'), (False, 'TM_BedLight'), (False, 'TM_StillLight'), (False, 'TM_ForgeLight'), (True, 'TM_CellarLight'), (True, 'TM_LanternLight')))})
    FIRST.update({i: f'R{i}_first' for i in range(len(WHO))})
    # ------------------------------------------------ the rooms that came later, each with a file of its own (annex.py). All in the new plan's numbers
    import annex; from types import SimpleNamespace
    new[0] = True; annex.call('place', SimpleNamespace(L=L, H=sys.modules[__name__], C=C, put=put, P=P, D=D, F=F, V=V, A=A, seat=seat, chest=chest, base=base, sw=sw, spot=spot, X=X, XH=XH)); new[0] = False; furnished()


# ---------------------------------------------------------------- who can see what, by the floor plan
_OPEN = {}; LAY = []  # the layout itself, once it has called install
def seen_from(*points, far=3600):
    "Every part of the place from which one of these points could be in view, one bit each as in bits(). Errs toward yes."
    R = LAY[0].REGIONS
    if not _OPEN:
        G = _OPEN['g'] = np.zeros((760, 830), bool)
        for n, r in R.items():
            if n not in C.Z0: G[int((r[0] - 14 + 4700) // 10):int((r[1] + 14 + 4700) // 10) + 1, int((r[2] - 14 + 2000) // 10):int((r[3] + 14 + 2000) // 10) + 1] = True
    out = 0; G = _OPEN['g']
    for b, n in zip(bits(), C.ZONES):
        r = R[n]; st = 24 if min(r[1] - r[0], r[3] - r[2]) < 700 else 48; X, Y = (q.ravel() for q in np.meshgrid(np.arange(r[0] + 6, r[1], st), np.arange(r[2] + 6, r[3], st)))
        for px, py in points:
            d = np.hypot(px - X, py - Y); ok = d < far
            if not ok.any(): continue
            x, y, m = X[ok], Y[ok], max(1, int(d[ok].max() / 9)); t = np.linspace(0, 1, m + 1)[:, None]
            if G[((x + (px - x) * t + 4700) // 10).astype(int), ((y + (py - y) * t + 2000) // 10).astype(int)].all(0).any(): out |= b; break
    return out
def seen_spot(*ids):
    "The same for things that are already there, by name. Upstairs, over other rooms: from below nobody sees them, and he counts as being in whatever room is under him."
    out = 0
    for id in ids:
        r = next(q for q in LAY[0].REFS if q['id'] == id)
        if r['z'] < C.DECK - 100: out |= seen_from((r['x'], r['y'])); continue
        n = next(n for n in C.Z0 if C.HOUSE[n][0] <= r['x'] <= C.HOUSE[n][1] and C.HOUSE[n][2] <= r['y'] <= C.HOUSE[n][3] and C.Z0[n] < r['z'] + 40); a = C.HOUSE[n]
        for b, m in zip(bits(), C.ZONES):
            q = LAY[0].REGIONS[m]
            if m == 'H' or q[0] < a[1] and q[1] > a[0] and q[2] < a[3] and q[3] > a[2]: out |= b
    return out
def rooms(): return [float(q) for n in C.ZONES for q in LAY[0].REGIONS[n][:4]]
def bits(): return [1 << i for i in range(len(C.ZONES))]
