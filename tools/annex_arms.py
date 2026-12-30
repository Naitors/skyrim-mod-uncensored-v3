"""The armory and training floor, upstairs. Stands, racks and cases of our own for his things, and something to hit that nobody minds.

Everything that can hold something of his stands in the same place at every stage and through every raid; the room heals around it."""
import math, os, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/checks')   # for safety.py: every rule and every limit that protects people, his saves and his PC
import castle as C
from annex_arms_props import STEP, TALLY
from safety import BOUND

QUEST = 'TM_ArmsQuest'
DONE = ['AR']
W, E, S, N = C.HOUSE['AR'][:4]; Z = C.DECK; Y0 = 1970.; CX, CY = -1740., Y0     # the middle of the training circle
MARK = -2000., 1586.                                                                # where he stands or sits to shoot
# kind of holder, prop, x, y, heading. The order is the order of the script's numbers
STANDS = [(E - 6., y, 270. + a) for y, a in ((1716., 9.), (1796., 5.), (1876., 1.), (2064., -6.), (2144., -9.), (2224., -11.))]  # each a little toward the door
RACKS = [('ar_rack0', -1890., N, 180.), ('ar_rack1', -1762., N, 180.), ('ar_rack2', -1634., N, 180.), ('ar_rack3', -1506., N, 180.), ('ar_rack4', W, 2086., 90.)]
CASES = [(x, S + 12.5, 0.) for x in (-1856., -1730., -1604.)]
CABINET, QUIVER, CHEST = (E - 1., 2362., 270.), (-1484., S, 0.), (E - 7., 1586., 270.)
DUMMIES = [(CX, CY + 140.), (CX + 150., CY), (CX, CY - 140.)]
TARGETS = [(-1912., 2084., 180.), (-2060., 2282., 176.), (-1996., N - 34, 180.)]
TALLYBOARD = W, 1622., 90., 128.                                                    # x, y, heading, height of its middle


def furnish(dress):
    A = lambda st, p, x, y, z=0., h=0., s=1.: dress.D(st, p, x, y, Z + z, h, s, at='arx0'); ALL = 'house_'
    # ---- the floor and what belongs to the training
    A(ALL, ('ar_circle_',), CX, CY); A('s3', ('ar_lines_',), CX, CY); [A(ALL, ('ar_foot_',), x, y, 0, 40 * i) for i, (x, y) in enumerate(DUMMIES)]
    A(ALL, ('ar_mark_',), *MARK); A(ALL, ('ar_bench_',), MARK[0], S + 6); A(ALL, ('ar_tally_',), W, TALLYBOARD[1], TALLYBOARD[3], 90); A(ALL, ('ar_bell_',), TARGETS[2][0], N, 206, 180); A('s123', ('ar_fletch_',), W + 30, S + 34, 0, 20)
    # ---- windows
    for w in C.WINDOWS:
        if w['n'] == 'AR':
            on, h, _ = dress.side(W, E, S, N, w['side'])
            for st, q in (('s0', 'broken'), ('s1', 'boards'), ('s23', 'whole')): dress.D(st, ('glass_', w['w'], w['sill'], w['spring'], w['top'], q), *on(w['at']), 0, h, at='arx0')
    # ---- whole again: oak and leather round the walls, colours, light
    for s, holes in (('x0', [(1576, 1898), (Y0 - 15, Y0 + 15), (1998, 2174), (2356, 2460)]), ('x1', [(Y0 - 15, Y0 + 15), (2302, 2460)]), ('y0', [(-1542, -1404)]), ('y1', [(-2020, -1444)])):
        at, h, (lo, hi) = dress.side(W, E, S, N, s); low = s == 'x1'
        for a, b in dress.runs(lo + 4, hi - 4, holes): n = max(1, round((b - a) / 240)); [A('s23', ('ar_wall_', round((b - a) / n, 1), 114 if low else 190, 40 if low else 78), *at(a + (b - a) * (i + .5) / n), 34, h) for i in range(n)]
    A('s23', ('ar_guards_',), -1730, S + 6.4, 168, 0); [A('s23', ('ar_banner_', k, 56, l), E, y, 366, 270) for k, y, l in ((0, 1592, 160), (1, 1862, 112), (1, 2078, 112), (0, 2348, 134))]; A('s23', ('ar_banner_', 2, 70, 170), W, 2240, 372, 90); A('s23', ('ar_banner_', 0, 70, 170), W, 1650, 372, 90)
    for k, x in enumerate((-1890, -1762, -1634, -1506)): A('s23', ('ar_shield_', k, 22), x, N, 262, 180)
    [A('s23', ('ar_shield_', k + 1, 20), x, S, 262, 0) for k, x in enumerate((-1856, -1604, -1730))]
    A('s23', ('ar_crown_', 168.), CX, CY, 462, 11); [A('s23', ('ar_lamp_',), *q) for q in ((-1794, S, 214, 0), (-1666, S, 214, 0), (-1826, N, 246, 180), (-1570, N, 246, 180), (E, 2132, 226, 270), (-2070, S, 178, 0))]; A('s1', ('ar_lamp_',), -2070, S, 178, 0)
    A('s23', ('ar_rail_', 170, 3), -1902, 1684, 0, 90); A('s23', ('ar_rail_', 100, 2), -1902, 1984, 0, 90); A('s23', ('ar_mat_', 74, 372), -1730, S + 96, 0, 0)
    # old helmets, between and beside the windows, over his own stands. In the last of the four stages each has a small light in it
    A('s23', ('ar_ledge_', 100), E, 1890, 196, 270); A('s23', ('ar_ledge_', 100), E, 2050, 196, 270); H = [(E - 11, 1862), (E - 11, 1916), (E - 11, 2024)]  # and a fourth, which is a thing that moves: annex_haunt.py
    for k, (x, y) in enumerate(H): A('s23', ('ar_helm_', k), x, y, 196, 270); A('s3', ('ar_helmlight_',), x, y, 196, 270)
    A('s123', ('ar_oils_',), W, 1560 - 34, 118, 90)
    A('s123', ('ar_foot_',), -2056, 2346, 0, 15)  # one left over, in the corner behind the targets: it is pale, and the floor there is the darkest in the room
    A('s01', ('ar_count_', 47), MARK[0], S, 206, 0)
    # ---- a roof over it, and not much else
    A('s1', ('lantern_', 190.), CX, CY, 462, 20); A('s1', 'sawhorse', -1640, 2262, 0, 12); A('s1', 'bucket', -1700, 2200)
    # ---- as he finds it. Not one flake of it lies on or before anything that holds something
    for p, x, y, h, *s in ((('drift_ar_', 4), CX - 14, CY + 16, 30), ('drift_s', -2030, N, 180, .8), ('drift_m', W, 2200, 90, .6), ('snowmound', -1620, 2230, 20, .5)): A('s0', p, x, y, 0, h, *s)
    A('s0', ('ar_ice_', 2, 92), -1800, 2280, 0, 20); A('s0', ('ar_ice_', 5, 74), -1566, 1690, 0, 70); A('s0', ('ar_fallen_', 3), -1900, 1660, 0, 64); [A('s0', 'iciclerow', *q) for q in ((E, 1725, 334, 270, .6),)]


def place(k):
    L = k.H.LIGHTS; F_ = k.F; z = Z
    for n, v in dict(Ring=(328, (1., .61, .31), 3.), Pool=(430, (1., .58, .29), 3.3), Seat=(128, (1., .58, .29), 2.6), Work=(440, (1., .60, .32), 1.6), Day=(468, (.85, .78, .62), 3.55), Moon=(400, (.36, .50, .76), 1.27)).items(): k.L.LIGHTS['TM_L_Arms' + n] = L['TM_L_Arms' + n] = v
    P = lambda n, x, y, h, st: k.put(None, 'TM_L_Arms' + n, x, y, z + h, sw_=st)
    F_('seaday_ar', E + 34, Y0, Z, 270, sw_='winday'); F_('seanight_ar', E + 34, Y0, Z, 270, sw_='winnight'); P('Day', -1636, 1761, 231, 'winday')
    # pools of warm light and real darkness between them: the racks; the circle, the stands and the cases; and the lantern in the corner by the duty board, small and close. The lamp out on the gallery reaches these walls too, and three is the most,
    # so once the room is whole the moon is only what falls in at the windows. Before that there is more of it
    P('Ring', -1570, 2325, 258, 'l23'); P('Pool', -1645, 1825, 213, 'l23'); P('Work', -1640, 1806, 214, 'l1'); [P('Seat', -2000, 1530, h, w) for h, w in ((154, 'l1'), (155, 'l23'))]
    P('Moon', -1540, 1770, 168, 's0'); P('Moon', -1720, 2345, 221, 's0'); P('Moon', -1500, 2380, 263, 'l1')


    # ---- what holds his things: at every stage, through every raid. Nothing here has a switch that goes off
    for i, (x, y, h) in enumerate(STANDS): k.A(f'TM_ArmsStand{i}', 'ar_stand', 'Armor Stand', 'Dress', x, y, z, h, 1., 'house_', hp=('arms:0', i))
    for i, (p, x, y, h) in enumerate(RACKS): k.A(f'TM_ArmsRack{i}', p, ('Sword Rack', 'Axe Rack', 'Bow Rack', 'Staff Rack', 'Shield Rack')[i], 'Hang', x, y, z, h, 1., 'house_', hp=('arms:1', i))
    for i, (x, y, h) in enumerate(CASES): k.A(f'TM_ArmsCase{i}', 'ar_case', 'Case', 'Lay', x, y, z, h, 1., 'house_', hp=('arms:2', i))
    k.A('TM_ArmsCabinet', 'ar_cabinet', 'Cabinet', 'Open', *CABINET[:2], z, CABINET[2], 1., 'house_', hp=('arms:2', 3)); k.A('TM_ArmsQuiver', 'ar_quiver', 'Arrow Rack', 'Put', *QUIVER[:2], z, QUIVER[2], 1., 'house_', hp=('arms:3', 0))
    k.put('TM_ArmsChest', k.base('TM_ArmsChestBase', 'ar_chest', 'CONT', 'Armory Chest'), *CHEST[:2], z, CHEST[2], sw_='house_'); k.put('TM_ArmsTray', k.base('TM_ArmsTrayBase', 'mouth', 'CONT', 'To Be Put Up'), E - 60, 1586, z + 50, 0, sw_='house_')
    k.V('Furniture/InvisibleChairMarker', MARK[0], S + 28, z, 0, sw_='house', id='TM_ArmsSeat')


    # ---- what he can hit. Things, every one of them, and no people: nobody learns a skill from a thing
    script = lambda n, **q: lambda g: g['script'](n, **q)
    for i, (x, y) in enumerate(DUMMIES): k.put(f'TM_ArmsDummy{i}', k.base('TM_ArmsDummyBase', 'ar_dummy', 'ACTI'), x, y, z, 0, sw_='house_', vm=script('TM_ArmsDummy', Arms=QUEST, Number=i, SndHit='TM_SM_ArmsStraw', HomeX=x, HomeY=y, HomeZ=z, Lean=LEAN))
    for i, (x, y, h) in enumerate(TARGETS): k.put(f'TM_ArmsTarget{i}', k.base('TM_ArmsTargetBase', 'ar_target', 'ACTI'), x, y, z, h, sw_='house_', vm=script('TM_ArmsTarget', Arms=QUEST, Number=i, SndHit='TM_SM_ArmsThud', HomeX=x, HomeY=y, HomeZ=z, Turn=h % 360, BackX=round(-math.sin(math.radians(h)), 4), BackY=round(-math.cos(math.radians(h)), 4), Shiver=SHIVER))
    for i, (x, y, q) in enumerate(pegs()): k.put(f'TM_ArmsPeg{i}', 'TM_S_ar_peg', x, y, q, 90, sw_='house_')


# ---------------------------------------------------------------- the places, as the script wants them
LEAN = [8., 1.5, 5., 1., 2.5, 0.]                  # degrees, always away from him
SHIVER = [1.4, -1., .7, -.4, 0.]                   # units, to and fro
def pegs(): x, y, _, h = TALLYBOARD; return [(x + 5.5, y + 27., Z + h + 17 - i * 17) for i in range(3)]
def holders():
    """[(id, x, y, heading, half its width, depth, low, high, [places])]. A place: across, out, up, and how the thing is turned: 'up' as it lies in the game,
    'wall' with its back to the board, 'tray' lying down with its end to him. The same turns the pegboards of the hall use (TM_Display)."""
    grid = lambda xs, zs, y, how: [(float(x), y, float(q), how) for q in zs for x in xs]; row = lambda n, d: [(i - (n - 1) / 2) * d for i in range(n)]
    stand = [(0., 25., 119., 'up'), (0., 35., 88., 'up'), (0., 41., 63., 'up'), (0., 30., 12., 'up'), (-27., 34., 57., 'wall'), (27., 34., 57., 'wall')]
    racks = [grid(row(5, 20.), (172, 100), 10., 'wall'), grid(row(4, 25.), (172, 100), 10., 'wall'), grid(row(3, 33.), (164, 92), 10., 'wall'), grid(row(6, 16.4), (120,), 10., 'wall'), grid(row(4, 40.), (164, 104), 10., 'wall')]
    case = [(x, y, 60., 'tray') for y in (33., 15.) for x in row(4, 26.)]; cab = [(x, 20., q + 4., 'tray') for q in (142., 94., 46.) for x in row(4, 24.)]; quiver = [(x, y, q, 'wall') for y, q in ((11., 88.), (18., 34.)) for x in row(5, 20.)]
    return [(f'TM_ArmsStand{i}', *q, 33., 52., 0., 152., stand) for i, q in enumerate(STANDS)] + [(f'TM_ArmsRack{i}', x, y, h, 86. if i == 4 else 58., 34., 28., 216., racks[i]) for i, (_, x, y, h) in enumerate(RACKS)] + \
        [(f'TM_ArmsCase{i}', *q, 56., 48., 52., 100., case) for i, q in enumerate(CASES)] + [('TM_ArmsCabinet', *CABINET, 52., 42., 43., 194., cab), ('TM_ArmsQuiver', *QUIVER, 54., 42., 4., 132., quiver)]
def places():
    "Every one of the hundred and twenty: (x, y, z, ax, ay, az) in the world."
    out = []
    for _, x, y, h, *_, P in holders():
        c, s = math.cos(math.radians(h)), math.sin(math.radians(h))
        for a, o, q, how in P: out.append((x + a * c + o * s, y - a * s + o * c, Z + q, *{'up': (0., 0., h % 360), 'wall': (0., 90., h % 360), 'tray': (0., 0., (h + 90) % 360)}[how]))
    return out


def things(g):
    rec, V, snd = g['rec'], g['V'], g['snd']; snd('ArmsStraw', vanilla='WPNImpactBluntVsDirtSD'); snd('ArmsThud', vanilla='WPNImpactArrowStickSD')
    rec('FormList', 'TM_ArmsBound', {'Items': [V('Weapon', w) for w in BOUND] + [V('Ammunition', 'boundArrow')]})
    menu = lambda id, text, *b: rec('Message', id, {'Description': text, 'Flags': 'MessageBox', 'MenuButtons': [{'Text': t, 'Conditions': []} for t in b]})
    menu('TM_ArmsStandMenu', 'A stand for one suit of armor, with a hook on each side. From the door it looks like somebody. It is a post.', 'Hang up what I am wearing', 'Something from my pack', 'Take everything back', 'Leave it')
    menu('TM_ArmsRackMenu', 'What is put here stays here, exactly as it was left.', 'Put up what I have at my side', 'Something from my pack', 'Take everything back', 'Leave it')
    menu('TM_ArmsArrowMenu', 'Ten pockets, for ten bundles.', 'Something from my pack', 'Take everything back', 'Leave it')


def quests(g):
    H, P = holders(), places(); first = [0]; [first.append(first[-1] + len(q[-1])) for q in H]; assert len(P) == first[-1] == 120, len(P); T = pegs(); S_ = g['S']; r = lambda v: round(float(v), 2); HS = g['HS']
    g['quest'](QUEST, 'Tallowmound: the armory', [g['script']('TM_Arms', Guard='TM_GuardQuest', H=HS.HOMEQ, Main=g['MAIN'], PlayerRef=g['PLAYER'], Holders=[q[0] for q in H], First=first, FaceX=[round(math.sin(math.radians(q[3])), 4) for q in H], FaceY=[round(math.cos(math.radians(q[3])), 4) for q in H], HalfWide=[q[4] for q in H], Deep=[q[5] for q in H], Low=[Z + q[6] for q in H], High=[Z + q[7] for q in H],
        AtX=[r(q[0]) for q in P], AtY=[r(q[1]) for q in P], AtZ=[r(q[2]) for q in P], TurnX=[r(q[3]) for q in P], TurnY=[r(q[4]) for q in P], TurnZ=[r(q[5]) for q in P], Tray='TM_ArmsTray', Safe='TM_ArmsChest', Bound='TM_ArmsBound', WardensCandle='TM_WardensCandle',
        StandMenu='TM_ArmsStandMenu', RackMenu='TM_ArmsRackMenu', ArrowMenu='TM_ArmsArrowMenu', Pegs=[f'TM_ArmsPeg{i}' for i in range(3)], PegX=[r(q[0]) for q in T], PegY=[r(q[1]) for q in T], PegZ=[r(q[2]) for q in T], PegStep=STEP, PegHoles=TALLY,
        Dummies=[f'TM_ArmsDummy{i}' for i in range(3)], Targets=[f'TM_ArmsTarget{i}' for i in range(3)], SndPeg=S_('peg'), SndBell=S_('brass'))],
        [g['alias'](QUEST, 0, 'Warden', g['PLAYER'], [g['script']('TM_ArmsPocket', Arms=QUEST)])])
