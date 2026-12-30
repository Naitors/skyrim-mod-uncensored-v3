"""The castle notices him (expansion-build.md, "Haunted and beautiful", 3). What there is for that, and where. When: TM_Haunt.psc.
Nothing here has a named switch: the script turns these on and off itself, and shown() tells the pictures and the checks which are on."""
import math
import castle as C, annex_paintings
QUEST = 'TM_HauntQuest'; X0, X1, S, B, D = C.HX0, C.HX1, C.HY0, C.BAY, C.DECK
WE, WW = C.ROW_E - 35, C.ROW_W + 35
# two unlit candles on a wall plate, from this stage on: x, y, z, heading, the stage
WAKES = [(x, S + B * k, 172, h, 1 if (x, k) in ((WW, 2), (WE, 4)) else 0) for k in range(1, 5) for x, h in ((WE, 270), (WW, 90))] + [(x, y, D + 172, h, 1) for x, h in ((X1 - 1, 270), (X0 + 1, 90)) for y in (1542, 2442)]
# the stone watchers: x, y, z, heading, size, from which stage. The first two stand at the foot of the stairs, the others on their brackets
WATCH = [(C.HCX - 226, 1580, 0, 14, 1., 0), (C.HCX + 226, 1580, 0, -14, 1., 0)] + [(x, S + B * k, 452, h, .98, 2) for k in (1, 3) for x, h in ((C.ROW_E - 60, 270), (C.ROW_W + 60, 90))]
# small things, three places each: x, y, z, heading. The heights were measured
MOVED = {'movequeen': [(-3544, 1840, 45.9, 0), (-3344, 1383, 52.5, 30), (-2925, 1591, .4, 70)],
         'movestub': [(-2439, 2379, 50.2, 40), (-3104, 2545, 33.2, 200), (-3150, 793, 400.4, 90)],
         'movebell': [(-3100, 2624, 33.2, 0), (-3825, 1513, 672.4, 50), (-3310, 1881, 50.2, 120)],
         'movebook': [(-3783, 1620, 673, 260), (-3104, 2512, 33.3, 160), (-2925, 1640, .7, 20)],
         'movespool': [(-3185, 1561, .3, 0), (-3127, 835, 400.8, 80), (-3825, 1545, 672.4, 300)],
         # and one or two in each of the later rooms, with two places each
         'svloose_stool': [(-1186, 2056, 0, 20), (-1165, 1700, 0, 200)], 'svloose_shoes': [(-1368, 1896, 0, 90), (-1180, 1640, 0, 90)], 'svloose_candle': [(-1139, 1850, 52.7, 80), (-1172, 1482, 0, 200)],
         'kstool': [(-1786, 1930, 0, 0), (-1914, 1606, 0, 0)], 'bathslippers': [(-2784, -1016, 0, 100), (-2392, -650, 0, 200)], 'oak_stool': [(-2322, -1322, 0, 10), (-2537, -586, 0, 10)], 'ar_helmet': [(-1415, 2078, 868, 270), (-1415, 2078, 868, 251)]}
# and two paintings in which something small is different: here the second place is another canvas (x, y, z, heading, which, size). TM_Haunt has stricter rules for them
CANVAS = len(MOVED); MOVED |= annex_paintings.moved()
NIGHTLAMPS = annex_paintings.NIGHTLAMPS  # lamps that are out by day, so that the sun has room: nine up in the hall, one in the treasury (house_layout.py), and one by a painting (annex_paintings.py)
FROM = [1] * 5 + [0, 0, 0, 0, 2, 2, 2] + [0, 0]  # from which stage each is there at all. Before the first they lie where they lay
# doors that are on no plan: x, y, z, heading
DOORS = [(-2350, S + 1, D, 0)]
FAR = ('LQ', 'SW', 'CR', 'ST', 'FG', 'WL', 'G', 'T', 'O', 'KI', 'BH', 'AR', 'SV')
def far():
    H = C.HOUSE; out = [((H[n][0] + H[n][1]) / 2, (H[n][2] + H[n][3]) / 2, C.Z0.get(n, 0) + 120) for n in FAR]; return out + [(X1 - 130, S + 300, D + 120), (X0 + 100, C.HY1 - 300, D + 120), (X1 - 130, C.HY1 - 300, 120), (X0 + 130, S + 200, 120)]


def furnish(d):
    for x, y, z, h, st in WAKES: d.D('s123' if st else 'house_', 'wakesconce', x, y, z, h, at=None if z < D else ('ue' if h == 270 else 'uw') + str(int((y - S) // B)))
    for x, y, z, h, s, st in WATCH[:2]: d.D('house_', 'watcher', x, y, z, h, s); d.D('s23', 'wardenlight', x, y, z, h, s)
def place(k):
    H = k.H
    for i, (x, y, z, h, st) in enumerate(WAKES): k.P(f'TM_Wake{i}', k.base('TM_FX_wakeflame', 'wakeflame', 'MSTT'), x, y, z, h, 1., False, True, wing=True)
    for i, (x, y, z, h, s, st) in enumerate(WATCH):
        for j in range(3): k.P(f'TM_Head{i}_{j}', f'TM_S_watcherhead{j}', x, y, z, h, s, j == 1 and st == 0, True, wing=True)
    for i, (n, P) in enumerate(MOVED.items()):
        for j, (x, y, z, h, *q) in enumerate((P * 2)[:3]): what, size = q or (n, 1.); k.P(f'TM_Moved{i}_{j}', 'TM_S_' + what, x, y, z, h, size, False, True, wing=True)
    for i, (x, y, z, h) in enumerate(DOORS):
        for j, n in enumerate(('odddoor', 'odddoor_ajar')): k.P(f'TM_Odd{i}_{j}', k.base('TM_OddBase' + 'BA'[j == 0], n, 'ACTI', 'Small Door', verb='Try' if j == 0 else 'Close'), x, y, z, h, 1., j == 0, True, wing=True, hp=('haunt:0', i))
    for i, (x, y, z) in enumerate(far()): k.P(f'TM_Far{i}_', k.X, x, y, z, 0, 1., True, True, wing=True)
    k.P('TM_Mist0', k.base('TM_FX_mist_hall', 'mist_hall', 'MSTT'), C.HCX, (1060 + C.HY1 - 6) / 2, 0, 0, 1., True, True, wing=True); k.P('TM_Mist1', 'TM_FX_mist_hall', C.HCX, (1060 + C.HY1 - 6) / 2, 9, 180, 1., False, True, wing=True)
    k.P(None, k.base('TM_FX_mist_f', 'mist_f', 'MSTT'), 0, 4314, 0, 0, 1., True, True)


def shown(stage, much=1, night=True):
    "What of this is there at a stage, when nothing has moved yet: names as in house_layout.SW."
    return {f'Head{i}_1' for i, w in enumerate(WATCH) if stage >= w[5]} | ({f'Moved{i}_0' for i in range(len(MOVED)) if stage >= FROM[i]}) | {f'Odd{i}_0' for i in range(len(DOORS))} | {f'Mist{k}' for k in range(much)} | ({f'HighLamp{i}' for i in range(NIGHTLAMPS)} if night and stage > 1 else set())
def things(g): pass
def quests(g):
    import house_spec as HS, layout as L
    M = [f'TM_Moved{i}_{j}' for i, P in enumerate(MOVED.values()) if P for j in range(3)]
    g['quest'](QUEST, 'Tallowmound: the house itself', [g['script']('TM_Haunt', H=HS.HOMEQ, PlayerRef=g['PLAYER'], Main=g['MAIN'], GameHour=g['V']('Global', 'GameHour'), BedSpot='TM_BedSpot', Wakes=[f'TM_Wake{i}' for i in range(len(WAKES))], WakeX=[float(w[0]) for w in WAKES], WakeY=[float(w[1]) for w in WAKES], WakeZ=[float(w[2]) for w in WAKES], WakeFrom=[w[4] for w in WAKES],
        Heads=[f'TM_Head{i}_{j}' for i in range(len(WATCH)) for j in range(3)], HeadFrom=[w[5] for w in WATCH], Moved=M, MovedFrom=FROM, Canvas=CANVAS, Doors=[f'TM_Odd{i}_{j}' for i in range(len(DOORS)) for j in range(2)], Mists=['TM_Mist0', 'TM_Mist1'], HighLamps=[f'TM_HighLamp{i}' for i in range(NIGHTLAMPS)], LightMore='TM_LightMore', LightLess='TM_LightLess', NightAir=[*L.FOG['near'], *L.FOG['far']], DayAir=[*L.FOG_DAY['near'], *L.FOG_DAY['far']], Far=[f'TM_Far{i}_' for i in range(len(far()))], Heard=[g['S'](n) for n in ('farsteps', 'fardoor', 'farbell', 'oversteps', 'whispers', 'humming')], Words=g['S']('farwords'), SndDoor=g['S']('creak'), DoorSay=['It has no keyhole. It doesn\'t mind being tried.', 'You close it. You are nearly sure that it was closed.'])])
