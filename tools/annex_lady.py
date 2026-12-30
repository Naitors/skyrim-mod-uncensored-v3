"""The one who came with the castle (expansion-build.md, "Isveig, the lady of the castle"). SPOILERS. She has no room of her own: this is what only she needs, and where. When: TM_Lady.psc.
Nothing here has a named switch: her script turns these on and off, and shown() tells the pictures and the checks which are on."""
import math
import castle as C
import lady_texts as T
QUEST = 'TM_LadyQuest'; WHO = 6; P_ = T.PERSON
F = C.HCX - 12                                            # the middle of the fall
ICE = (F - 156, C.HOUSE['G'][2] + 46, 0, 0)               # the slab beside it: x, y, z, heading. One can stand 40 in front of it, behind the pool
CHAIR = (-3262, 2560, 0, 180); TURNED = 73                # and afterwards it faces his
DOOR = (C.HX0, 1392, 0, 90)
CUP = (-4237, 1400, 62, 270)                              # on the balustrade
CARD = [(CHAIR[0], CHAIR[1], 36.6, 165), (C.HCX - 33, 2606, 111.4, 176)]  # on her chair, and after that on the arm of his
KINDS = ('ice', 'stages', 'rooms', 'more', 'below', 'mend', 'stay')


def behind(h): return CHAIR[0] - 17 * math.sin(math.radians(h)), CHAIR[1] - 17 * math.cos(math.radians(h))  # a chair stands that much behind whoever sits in it
def furnish(d): pass
def place(k):
    B = lambda id, prop, *a: k.base(id, prop, 'ACTI', *a[:1], **({'verb': a[1]} if len(a) > 1 else {})); X, Y, Z, H = ICE
    def one(id, base, x, y, z, h, on=False, **q): k.P(id, base, x, y, z, h, 1., on, True, wing=True, **q)
    one('TM_LadyShape', B('TM_LadyShapeBase', 'iceshape', 'The Ice', 'Listen at'), X, Y, Z, H, True, hp=('lady:0', 0)); one('TM_LadyBlank', B('TM_LadyBlankBase', 'iceblank', 'The Ice', 'Listen at'), X, Y, Z, H, hp=('lady:0', 1))
    one('TM_LadyPrint0', 'TM_S_iceprint', X + PALM[0], Y + PALM[1], Z + PALM[2], H); one('TM_LadyPrint1', k.base('TM_FX_glassprint', 'glassprint', 'MSTT'), *GLASS)
    one('TM_LadyChair', 'TM_S_ladychair', *behind(CHAIR[3]), 0, CHAIR[3], True); k.P('TM_LadyTurned', k.XH, *CHAIR[:3], TURNED, wing=True)
    k.V('Furniture/InvisibleChairMarker', *CHAIR[:3], CHAIR[3], sw_='hall', id='TM_Corner6')
    one('TM_LadyCup', 'TM_S_icecup', *CUP)
    x, y, _, h = DOOR; one('TM_SeaOpen', 'TM_S_sealeaf_open', x, y, 0, h); one('TM_SeaShut', B('TM_SeaShutBase', 'sealeaf_shut', 'Balcony Door', 'Open'), x, y, 0, h, hp=('lady:2', 0))
    for j, p in enumerate(('balclatch', 'balclatch_up')): one(f'TM_Latch{j}', B(f'TM_LatchBase{j}', p, 'Latch', 'Lift' if j == 0 else 'Drop'), x - 19.5, y - 72.5, 108, h, j == 0, hp=('lady:1', j))
    [k.P(f'TM_RaidSnow{i}', 'TM_Snowfall', (-120, 110, 0)[i], 1740 - 260 * i, 0, 40 * i, 1.9, False, True, wing=True) for i in range(3)]
    one('TM_LadyCard', k.base('TM_LadyCardBook', 'ladycard', 'BOOK'), *CARD[0], True); k.P('TM_LadyCardSpot', k.XH, *CARD[1], wing=True)


PALM = (-20.2, 12.4, 118.)                                    # where on the slab his own hand goes
GLASS = (C.HX0 - 21.8, 1010, 120, 90)                     # later on: in the window next to the balcony door, on the inside of the glass
def shown(stage, much=1, night=True):
    return ({'LadyShape'} if stage == 0 else {'LadyBlank'} if stage < 3 else set()) | {'LadyChair', 'LadyCard', 'Latch0'} | ({'SeaOpen'} if stage else set())


LINES = []
def spoken():
    "-> (every line that only she has a use for, where each kind of them begins)"
    m = P_['mend']; L = [P_['ice'], m['stages'], m['rooms'], m['more'], m['below'], [m['ice']], [P_['stay']]]; at = [0]; [at.append(at[-1] + len(q)) for q in L]; assert len(m['stages']) == 3 and len(m['rooms']) == 6 and len(m['below']) == 3 and len(P_['notices']) == 4
    return [t for q in L for t in q], at
def things(g):
    g['SND']['IceCreak'] = g['snd']('IceCreak', vanilla='AMBrIceWallCrackingSD')
    g['T'].msg('TM_LadyIceMenu', "It is taller than you are, and very old. Somebody is standing in it.", 'Listen', 'Put your hand on it', 'Leave it', conds={1: ('on', 'TM_SitG')})
def voices(g):
    import house_spec as HS
    LINES[:] = [HS.LINE[0](WHO, t) for t in spoken()[0]]
def quests(g):
    import house_layout as HL, house_spec as HS
    V, S, at = g['V'], g['S'], spoken()[1]; see = lambda *p: HL.seen_from(*p); r = HL.C.HOUSE
    g['quest'](QUEST, 'Tallowmound: the lady of the castle', [g['script']('TM_Lady', H=HS.HOMEQ, Main=g['MAIN'], PlayerRef=g['PLAYER'], Her=f'{HS.FOLKQ}#{WHO}', Chip='TM_ChipRef14', Shape='TM_LadyShape', Blank='TM_LadyBlank', ShapeSeen=see((ICE[0], ICE[1] + 30)), IceMenu='TM_LadyIceMenu',
        Lines=LINES, Texts=[f'{HS.WHO[WHO]}: {t}' for t in spoken()[0]], At=at, Notices=P_['notices'], Prints=['TM_LadyPrint0', 'TM_LadyPrint1'], Leaves=['TM_SeaOpen', 'TM_SeaShut'], DoorSeen=see((DOOR[0] + 20, DOOR[1]), (DOOR[0] - 60, DOOR[1])), Chair='TM_LadyChair', ChairSeat='TM_Corner6', ChairTurned='TM_LadyTurned', ChairSeen=see(CHAIR[:2], (C.HCX, 2606)),
        Card='TM_LadyCard', CardSpot='TM_LadyCardSpot', Cup='TM_LadyCup', Latch=['TM_Latch0', 'TM_Latch1'], Finds=[V('Ingredient', x) for x in ('FrostSalts', 'Snowberry', 'MountainFlower01Blue')], Fork=V('MiscItem', 'BasicFork01'), SndLatch=S('peg'), SndIce=S('IceCreak'))])
