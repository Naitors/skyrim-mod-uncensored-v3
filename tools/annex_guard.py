"""The last sentinel (expansion-build.md, "Steinvor, the last sentinel"). SPOILERS. Off duty she is one of the statues: a stone, and nobody in it, so she costs nothing to have about.
What only she needs, and where. When: TM_Guard.psc. Nothing here has a named switch; shown() tells the pictures and the checks what is on."""
import math
import castle as C
import annex_arms as AR, guard_texts as T
HELD = ('mosspebble',)                                    # what is only ever in a hand or a pocket
QUEST = 'TM_GuardQuest'; WHO = 7; P_ = T.PERSON; D = C.DECK
# where she has stood: 0 her plinth, on the edge of the nave, facing the way in; 1 across the hall; 2 by the lady's door, for the night; 3 in the garden with her back to the ice
PLINTH = (-2612, 1536); STATUES = [(*PLINTH, 111), (-2560, 930, 60), (-3204, 798, 20), (-2884, -84, 10)]; TURNED = 291
BASE_H = 20.7                                             # her plinth is 22 high, and her feet have worn it down
RACK = (AR.W + 8, 1927, D, 90); BOARD = (-1972, AR.S + 5, D + 133, 0); SLATE = (AR.W, 2400, D + 150, 90)  # next to his own things; over the bench, clear of the panels behind it; and where there are no panels: what is under it is scratched into the wall
DRILL = ('start', 'left', 'middle', 'right', 'near', 'far', 'high', 'block', 'hit', 'blocked', 'miss', 'slow', 'rest', 'stop')
WAYS = ['The front door', 'The second doorway', 'The third', 'The last one']


def furnish(d): pass
def place(k):
    def one(id, base, x, y, z, h, on=False, **q): k.P(id, base, x, y, z, h, 1., on, True, wing=True, **q)
    b = k.base('TM_SentinelBase', 'sentinel', 'ACTI', 'Statue', verb='Look at')
    for i, (x, y, h) in enumerate(STATUES): one(f'TM_Sentinel{i}', b, x, y, BASE_H if i == 0 else 0, h, i == 3, hp=('guard:1', i))
    w = k.base('TM_SentinelWholeBase', 'sentinel_whole', 'ACTI', 'Statue', verb='Look at'); one('TM_SentinelMended0', w, *PLINTH, BASE_H, TURNED, hp=('guard:1', 4)); one('TM_SentinelMended1', w, STATUES[2][0], STATUES[2][1], 0, STATUES[2][2], hp=('guard:1', 5))
    one('TM_SentinelPlinth', 'TM_S_sentbase', *PLINTH, 0, STATUES[0][2], True); k.P('TM_SentinelTurned', k.XH, *PLINTH, BASE_H, TURNED, wing=True)
    one('TM_Halberd', 'TM_S_halberd_rack', *RACK); one('TM_DutyBoard', k.base('TM_DutyBoardBase', 'dutyboard', 'ACTI', 'Duty Board', verb='Read'), *BOARD, True, hp=('guard:0', 0))
    P = pegs(); one('TM_DutyPeg', 'TM_S_dutypeg', *P[-1], BOARD[3], True); [k.P(f'TM_DutySpot{i}', k.XH, *p, BOARD[3], wing=True) for i, p in enumerate(P)]
    one('TM_DutySlate', k.base('TM_DutySlateBook', 'dutyslate', 'BOOK'), *SLATE, True)
    for j in (0, 1): one(f'TM_Tally{j}', f'TM_S_tallywall{j}', SLATE[0], SLATE[1], SLATE[2] - 12, SLATE[3], j == 0)
    one('TM_WarmStone', 'TM_S_warmstone', *STONE)
    k.P('TM_TrainingSpot', k.X, AR.CX, AR.CY, D, wing=True)
    for i, (x, y) in enumerate(DOORWAYS): k.P(f'TM_PostSpot{i}', k.XH, x, y, 0, 180, wing=True)
    for id, p in (('TM_PostStatue', 'sentinel'), ('TM_PostMended', 'sentinel_whole')): k.P(id, 'TM_S_' + p, *DOORWAYS[0], 0, 180, 1., False, True, wing=True)


DOORWAYS = [(0, 0), (0, 640), (0, 2240), (0, 3216)]    # of the way below, first to last
PEGS = [(33., 0.), (24.42, 0.), (2.98, 0.), (-10.1, 0.), (34., -21.)]  # across and up from the middle of the board: one to a doorway, and the last for nobody
def pegs(): x, y, z, h = BOARD; c, s = math.cos(math.radians(h)), math.sin(math.radians(h)); return [(x + a * c + 3 * s, y - a * s + 3 * c, z + u) for a, u in PEGS]
STONE = (-1324, 2702, 26.8, 0)                            # by day on the chest at the foot of his bed. At night it is in it
def shown(stage, much=1, night=True): return {'Sentinel3' if stage == 0 else 'Sentinel0', 'SentinelPlinth', 'DutyBoard', 'DutyPeg', 'DutySlate', 'Tally0'}


LINES = []
def spoken():
    d = P_['drill']; L = [d[k] for k in DRILL] + [P_['score'], P_['raid'], [P_['stay']]]; at = [0]; [at.append(at[-1] + len(q)) for q in L]; assert len(at) == 18 and len(P_['score']) == 5 and len(P_['raid']) == 9 and set(d) == {*DRILL, 'offer'}
    return [t for q in L for t in q], at
def things(g):
    g['SND']['StoneSlide'] = g['snd']('StoneSlide', vanilla='DRSStoneSecretSlideOpen')
    rec, V, value, mgef, spell, T_ = (g[k] for k in 'rec V value mgef spell T'.split())
    import house_layout as HL
    rec('GlobalShort', 'TM_CarvedG', {'MajorFlags': 'Constant', 'Data': int(HL.DATA['watch'] == 'carving')})
    T_.msg('TM_DutyBoardMenu', 'The way below, painted by somebody with a ruler. Four doorways, and one peg.', *WAYS, 'Nobody tonight'); T_.msg('TM_DrillOffer', P_['drill']['offer'], 'Feet apart', 'Not now')
    rec('MiscItem', 'TM_Pebble', {**g['look']('mosspebble'), 'Name': 'A Pebble', 'Value': 0, 'Weight': 0.1})
def voices(g):
    import house_spec as HS
    LINES[:] = [HS.LINE[0](WHO, t) for t in spoken()[0]]
def quests(g):
    import house_layout as HL, house_spec as HS
    V, S, at = g['V'], g['S'], spoken()[1]; see = lambda *p: HL.seen_from(*p)
    g['quest'](QUEST, 'Tallowmound: the last sentinel', [g['script']('TM_Guard', H=HS.HOMEQ, Main=g['MAIN'], PlayerRef=g['PLAYER'], Her=f'{HS.FOLKQ}#{WHO}', CarvedG='TM_CarvedG', Chip='TM_ChipRef15', Statue=[f'TM_Sentinel{i}' for i in range(4)], StatueSeen=[see(p[:2]) for p in STATUES], PlinthTurned='TM_SentinelTurned', Mended=['TM_SentinelMended0', 'TM_SentinelMended1', 'TM_PostMended'], Watch=P_['watch'], Notices=P_['notices'], SaluteIdle=g['V']('IdleAnimation', 'IdleSalute'),
        Lines=LINES, Texts=[f'{HS.WHO[WHO]}: {t}' for t in spoken()[0]], At=at, FloorSpot='TM_TrainingSpot', FloorHalfX=(AR.E - AR.W) / 2, FloorHalfY=(AR.N - AR.S) / 2, DrillG='TM_DrillG', Offer='TM_DrillOffer', BoardMenu='TM_DutyBoardMenu', Peg='TM_DutyPeg', PegSpots=[f'TM_DutySpot{i}' for i in range(5)], Halberd='TM_Halberd', WarmStone='TM_WarmStone', Tally=['TM_Tally0', 'TM_Tally1'],
        Pebble='TM_Pebble', Arrows=[V('Ammunition', x) for x in ('SteelArrow', 'DLC2NordicArrow', 'NordHeroArrow')], Edge='TM_HoneGift', SndPeg=S('peg'))])
