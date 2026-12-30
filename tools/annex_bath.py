"""The bathhouse, off the winter garden: a hot spring in dark rock, a cold pool, a window onto snow. How the parts work together is in annex.py."""
import castle as C
QUEST = 'TM_BathQuest'
DONE = ['BH']
W, E, S, N = C.HOUSE['BH'][:4]
PX, PY = (C.POOL[0] + C.POOL[1]) / 2, (C.POOL[2] + C.POOL[3]) / 2          # the middle of the hot spring
CX, CY = (C.PLUNGE[0] + C.PLUNGE[1]) / 2, (C.PLUNGE[2] + C.PLUNGE[3]) / 2  # and of the cold one
KW, KN, KS = C.POOL[0], C.POOL[3], C.POOL[2]                               # the edges of the water, where the kerb stands
STAIR = (-2557, -2411)                                                     # between these the kerb is open and the steps go down
SEATS = ((KW - 25, -1096, 90), (-2486, KS - 25, 0), (-2338, KS - 25, 0))   # where the others sit: on the kerb, their feet to the water
BENCH = (-2302, KN - 37, 180)                                              # and where he does: under the water, his back to the north
ALL = 'house_'


def furnish(dress):
    import annex_bath_props  # so that its things have their names before anybody asks for one
    A = lambda st, p, x, y, z=0, h=0, s=1.: dress.D(st, p, x, y, z, h, s, at='bh')
    # ---- the spring: rock behind it, a kerb on three sides, posts where the steps go down
    A(ALL, 'stones_bath', E, PY, 0, 270); A('s0', 'fallice_bath', E, PY, 0, 270)
    A(ALL, ('bathkerb_', 416, 1), KW, -969.5, 0, 270); A(ALL, ('bathkerb_', 326, 2), -2394, KS, 0, 180); A(ALL, ('bathkerb_', 165, 3), -2295.5, KN, 0, 0); [A(ALL, ('bathpier_',), x, KN + 15, 0, 0) for x in (KW - 14, STAIR[1] + 16)]; A(ALL, ('bathpier_', 40), KW - 14, KS - 14)
    # ---- the cold one, in its corner
    A(ALL, ('stones_crag_', 268, 168, 50, 3), W, CY - 14, 0, 90); A(ALL, ('stones_crag_', 230, 132, 56, 6), CX - 6, S, 0, 0); A(ALL, ('stones_boulder_', 24, 6), W + 30, S + 34, 0, 40)
    A(ALL, ('stones_crag_', 170, 210, 46, 8), E, -1318, 0, 270)
    # ---- outside
    A(ALL, 'snowhill_bath', -2446, S); [A(st, ('glass_', 300, 74, 260, 400, q), -2446, S, 0, 0) for st, q in (('s0', 'broken'), ('s1', 'boards'), ('s23', 'whole'))]
    # ---- as he finds it: ice from wall to wall
    A('s0', ('floorice_', C.POOL[1] - KW, KN - KS, 3), PX, PY); A('s0', ('floorice_', C.PLUNGE[1] - C.PLUNGE[0], C.PLUNGE[3] - C.PLUNGE[2], 5), CX, CY)
    A('s0', ('snowtongue_', 330, 214, 66, 3), -2446, S, 0, 0); A('s0', ('drift_', 120, 84, 9, (0, 0, 0), 4, False), -2470, -1090, 0, 20); A('s0', ('drift_', 90, 70, 6, (0, 0, 0), 9, False), -2300, -880, 0, 60)
    A('s0', 'bathbroken', -2400, N, 0, 180); A('s0', 'stones_b', W + 74, -1010, 0, 70, .8); [A('s0', ('snowtongue_', w, d, h_, q), x, y, 0, h) for w, d, h_, q, x, y, h in ((210, 74, 34, 4, W, -850, 90), (130, 60, 26, 5, E, -640, 270), (130, 54, 22, 6, -2776, N, 180), (120, 60, 22, 7, W, -1130, 90), (130, 66, 30, 8, -2212, S, 0))]
    A('s0', ('bathhooks_', 150, 6, 4, False), W, -1066, 150, 90)  # a row of empty hooks
    for x, y, z, h, w in ((W + 5, -770, 246, 90, 1.), (W + 5, -1190, 246, 90, 1.), (-2290, N - 5, 246, 180, 1.), (-2480, N - 5, 246, 180, .7), (-2700, S + 5, 246, 0, .9), (E - 5, -660, 246, 270, .7), (-2446, S + 5, 392, 0, .6), (-2652, N - 5, 206, 180, .5)): A('s0', ('icicles_bath_', 200 * w, 62, int(abs(x + y)) % 97), x, y, z, h)
    for x, y, h, w, q in ((W + .5, -700, 90, 190, 1), (W + .5, -1100, 90, 170, 2), (-2380, N - .5, 180, 240, 3), (-2640, S + .5, 0, 120, 4), (-2240, S + .5, 0, 120, 5)): A('s0', ('hoar_', w, 170, q), x, y, 30, h)
    # ---- swept, plain, and warm water in it for the first time
    A('s1', 'oak_bench', W + 26, -1078, 0, 90); A('s1', ('bathtowels_', 3, 34, 22, 2), W + 26, -1050, 32.2, 92); A('s1', ('bathcandles_', 3, 11, 16), W + 26, -1122, 32.3, 90); A('s1', 'bucket', W + 60, -960, 0, 0); A('s1', 'timberstack', W + 46, -820, 0, 92, .62); A('s1', ('basket_', 3, 'cloth'), W + 34, -690, 0, 0); A('s1', 'oak_bench', -2370, N - 20, 0, 180); A('s1', ('bathtowels_', 4, 34, 22, 4), -2400, N - 20, 32.2, 176); A('s1', 'oak_stool', -2300, N - 28, 0, 0); A('s1', 'bucket', -2456, N - 26, 0, 60)
    A('s1', 'sawhorse', -2520, S + 42, 0, 6, .8); A('s1', 'stoneyard', -2370, S + 44, 0, 4, .55); A('s1', ('bathhooks_', 120, 5, 3), W, -1066, 150, 90)
    A('s1', 'bucket', CX + 92, CY + 30, 0, 20)
    # ---- the bathhouse, as somebody once meant it
    A('s123', 'bathmat', PX - 99, KN + 58, 0, 0); A('s23', 'bathrail', STAIR[0] + 8, KN); [A('s23', 'bathlamp', x, KN + 15, 52, 0) for x in (KW - 14, STAIR[1] + 16)]; A('s1', ('bathcandles_', 3, 5, 14), STAIR[1] + 16, KN + 15, 52); A('s1', ('bathcandles_', 3, 6, 14), KW - 14, KN + 15, 52); A('s23', 'bathlamp', KW - 14, KS - 14, 40, 0)
    A('s23', ('bathtiles_', 414), KW, -969.5, 0, 270); A('s23', ('bathtiles_', 322), -2394, KS, 0, 180); A('s23', ('bathtiles_', 162), -2295.5, KN, 0, 0)
    A('s23', ('floorrim_', C.PLUNGE[1] - C.PLUNGE[0], C.PLUNGE[3] - C.PLUNGE[2]), CX, CY)
    # north: the linen press, where one washes, something green
    A('s23', 'bathpress', -2450, N, 0, 180); A('s23', ('cabinet_', 4, 96, 80, 34), -2330, N, 0, 180); A('s23', 'bathmirror', -2330, N, 142, 180); A('s23', 'bathtrays', -2350, N - 17, 80.4, 180); A('s23', ('bathtowels_', 4, 32, 22, 6), -2308, N - 17, 80.4, 177); A('s23', ('bathpalm_', 15, 150, 4), E - 42, N - 58, 0, 0, .64); A('s1', ('bathpalm_', 7, 70, 5), E - 40, N - 44, 0, 0)
    # west: the corner where one changes, a bench under the hooks, clean water
    A('s23', 'bathscreen', W + 78, -950, 0, 0); A('s23', 'oak_stool_4', W + 32, N - 30, 0, 20); A('s23', ('bathhooks_', 100, 4, 2), -2772, N, 146, 180)
    A('s23', ('bathbench_', 170, 38, 40, 'ebony', (('basket', -42), ('bucket', 34))), W, -1070, 0, 90); A('s23', ('bathhooks_', 150, 6, 4), W, -1066, 150, 90); A('s23', ('bathtowels_', 5, 36, 24, 8), W + 19, -1010, 40.2, 92); A('s23', ('bathtowels_', 3, 36, 24, 12), W + 19, -1050, 40.2, 87); A('s23', 'bathtrays', W + 19, -1098, 40.2, 90); A('s23', 'bathlamp', W + 20, -1141, 40.4, 90)
    A('s23', 'bathcistern', W, -800, 0, 90); A('s23', ('bathpalm_', 11, 104, 7), W + 48, -678, 0, 40, .72); A('s23', ('basket_', 4, 'cloth'), W + 26, -888, 0, 0)
    # south: under the window, with one's back to the snow
    A('s23', ('bathbench_', 250, 38, 40), -2446, S, 0, 0); [A('s23', ('bathtowels_', n, 36, 24, 20 + n), x, S + 19, 40.2, h) for n, x, h in ((5, -2546, 2), (2, -2368, -4))]; A('s23', 'bathtrays', -2412, S + 19, 40.2, 3); A('s23', ('bathpalm_', 15, 160, 9), E - 56, S + 58, 0, 20, .66)
    # what grows on wet rock, and the candles in between
    for x, y, z, h, k in ((E - 46, -820, 62, 270, 1.), (E - 34, -1130, 150, 270, 1.1), (E - 30, -880, 152, 300, 1.), (W + 20, -1210, 118, 60, 1.), (E - 30, -1296, 120, 270, 1.)): A('s23', 'fern', x, y, z, h, k)
    for x, y, z, h in ((E - 44, -1040, 148, 270), (E - 30, -900, 240, 270), (W + 26, -1280, 128, 90), (-2790, S + 30, 104, 0)): A('s123', ('stones_moss_', 74, 80, int(abs(x + z)) % 9), x, y, z, h)
    for x, y, z, h, n in ((E - 56, -1090, 62, 90, 5), (E - 60, -870, 60, 90, 4), (E - 38, -1080, 152, 90, 4), (CX + 10, S + 34, 58, 0, 5), (-2830 + 12, -1190, 66, 90, 3)): A('s23', ('bathcandles_', n, int(abs(x + y)) % 50), x, y, z, h)
    # ---- and then it is awake
    A('s3', 'floorglow_bath', PX, PY); A('s3', 'floorlines_bath', PX, PY)


def place(k):
    D, F, V, put = k.D, k.F, k.V, k.put
    # what lies under the floor is one piece, with the water in it: at first there is ice over it
    D('floorbath', PX, PY, 0, 0, 1., 'house_', id='TM_BathBelow')
    for i, (x, y, h) in enumerate(SEATS): V('Furniture/SitLedgeMarker', x, y, 34, h, id=f'TM_BathSit{i}', sw_='s123')
    V('Furniture/InvisibleChairMarker', BENCH[0], BENCH[1], -70, BENCH[2], id='TM_BathChair', sw_='s123')
    k.A('TM_BathTowel', 'bathtowel', 'Folded Towel', 'Sit in the water by', -2262, KN + 14, 34.2, 176, 1., 's123', hp=('bath:1', 0, 'TM_BathChair'))
    # outside
    D('seaday_bath', -2446, S, 0, 0, sw_='winday'); D('seanight_bath', -2446, S, 0, 0, sw_='winnight'); F('snowfall_bath', -2446, S, 0, 0, sw_='house'); F('snowfall_bathin', -2446, S, 0, 0, sw_='l0')
    # what moves: water down the rock, steam, and the small lights
    for w in ('l1', 'l23'): F('fallwater_bath', E, PY, 0, 270, sw_=w, id='TM_BathFall' + w[1:])
    F('poolwater_steamthin', PX, PY, 0, 0, sw_='l1'); F('poolwater_steam', PX, PY, 0, 0, sw_='l23'); F('floormist_bath', PX, PY, 0, 0, sw_='house'); F('floorlights_bath', PX, PY, 0, 0, sw_='m3'); F('floorlights_bath_still', PX, PY, 0, 0, sw_='n3')
    # small loose things that may lie elsewhere when he comes back
    # light
    for n, v in dict(Steps=(204, (1., .62, .32), 3.5), Bench=(342, (1., .59, .30), 2.65), Glow=(150, (.26, .60, .58), 1.6), Day=(700, (.78, .77, .72), 2.5), Night=(364, (.30, .44, .66), 1.35), Ice=(330, (.34, .46, .60), .34)).items(): k.L.LIGHTS['TM_L_Bath' + n] = k.H.LIGHTS['TM_L_Bath' + n] = v
    # three on any piece of wall at most, and the garden's two reach the north half: so one light at the steps, and one over the pool for all the lamps round it: it reaches the rock on one side and the bench on the other, weakly
    for w in ('l1', 'l23'): put('TM_BathStepsLight' + w[1:], 'TM_L_BathSteps', -2440, -722, 116, sw_=w); put('TM_BathBenchLight' + w[1:], 'TM_L_BathBench', -2530, -1120, 142, sw_=w)
    put(None, 'TM_L_BathGlow', PX + 10, -1136, 16, sw_='l3'); put(None, 'TM_L_BathIce', PX, PY, 150, sw_='l0')
    put(None, 'TM_L_BathDay', -2446, S + 50, 196, sw_='winday'); put(None, 'TM_L_BathNight', -2446, S + 50, 196, sw_='winnight')
    # and what one hears: the same water as in the garden
    for w in ('l1', 'l23'): put('TM_BathSong' + w[1:], 'TM_SM_FallSong', E - 40, PY + 14, 30, sw_=w)


LEVEL = -11.  # how high the water stands (annex_bath_props.WATER)


def things(g):
    mgef, spell, value = g['mgef'], g['spell'], g['value']
    # two small, short kindnesses: the script takes one away before it gives the other, and each runs out by itself
    mgef('TM_FxBathWarmth', 'Warm to the Bone', value('HealRateMult'), 'Recover, NoArea', 'FireAndForget', desc='The hot water stays with you: health comes back <mag>% faster.'); mgef('TM_FxBathBreath', 'Warm to the Bone', value('StaminaRateMult'), 'Recover, NoArea', 'FireAndForget', desc='The hot water stays with you: stamina comes back <mag>% faster.')
    spell('TM_BathWarm', 'Warm to the Bone', 'Spell', [('TM_FxBathWarmth', 25, 0, 600, []), ('TM_FxBathBreath', 20, 0, 600, [])], 'FireAndForget')
    mgef('TM_FxBathAwake', 'Wide Awake', value('Stamina'), 'Recover, NoArea', 'FireAndForget', desc='The cold water has woken you up: <mag> more stamina.'); mgef('TM_FxBathFrost', 'Wide Awake', value('ResistFrost'), 'Recover, NoArea', 'FireAndForget', desc='After that, a little frost is nothing: <mag>% less of it reaches you.')
    spell('TM_BathCold', 'Wide Awake', 'Spell', [('TM_FxBathAwake', 15, 0, 300, []), ('TM_FxBathFrost', 10, 0, 300, [])], 'FireAndForget')
    g['snd']('BathStep', vanilla='FSTPlayerWaterPuddleWalk')


def quests(g):
    import house_spec as HS
    g['quest'](QUEST, 'Tallowmound: the bathhouse', [g['script']('TM_Bath', H=HS.HOMEQ, Warm='TM_BathWarm', Cold='TM_BathCold', SndStep='TM_SM_BathStep', Chair='TM_BathChair', Hot=[float(v) for v in C.POOL], Chill=[float(v) for v in C.PLUNGE], Level=LEVEL - 3)])
