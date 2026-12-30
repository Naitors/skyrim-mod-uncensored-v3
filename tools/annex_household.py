"""Those who work for the residents: who they are, whose they are, when they are up, where they go and what they say.
SPOILERS. Rules (expansion-build.md, "The household"): plainly staff; never at the long table; never more than five up; not there on a night;
one new face a morning at most, after her mistress has settled in; they refer him to their mistress; nobody is asked anything who isn't living, grown and free.
No two households alike: what they are, their work, how they move, one odd habit and a light of their own that shows in the dark (KINDS).
What they wear is in data/house.json ("staff") and data/wardrobe.json: a set of its own for each household, one piece more for the senior one."""
import math
import castle as C, house_layout as HL
QUEST = 'TM_HouseholdQuest'; WHO = list(HL.DATA['people']); D = {n: p for n, p in HL.DATA['staff'].items() if n != '_'}
# comes after whom, came in by a window, shifts, can be asked, seat at the servants' table
_S = dict(Hem=dict(after=-1, up=(5, 13)), Aslaug=dict(after=-1, up=(6, 14), ask=True, seat=0), Tove=dict(after=1, up=(14, 21), ask=True, seat=1), Tuck=dict(after=0, up=(11, 19)),
          Cinder=dict(after=-1, up=(5, 12, 17, 23)), Berrit=dict(after=-1, up=(17, 25), caught=True, seat=2), Halla=dict(after=5, up=(19, 27), caught=True, seat=3), Drift=dict(after=-1, up=(21, 29)))
# no two households alike. By mistress: what they are; how fast they go, out of a hundred; the work that is theirs and nobody else's (numbers as below); their one odd habit; and the light that is always on them
KINDS = {0: dict(kind='sewn', speed=84, work={3, 11}, habit='stops dead when he looks at her, as if put down, and goes on when he has finished', light='two white points where her buttons are'),
         2: dict(kind='living', speed=114, work={4, 5, 9}, habit='bows to every candlestick she passes', light='one green flame, in her hair'),
         3: dict(kind='fire', speed=132, work={0}, habit='leaves an ember where she has stood', light='all of her, orange'),
         4: dict(kind='thrall', speed=70, work={1, 10}, habit='her head is always turned to wherever her mistress is', light='a red drop at the throat'),
         5: dict(kind='drowned', speed=56, work={2, 6}, habit='leaves wet footprints, which dry', light='blue, and one can see through her')}
STAFF = [{**dict(ask=False, seat=None), **q, 'id': n, **{**D[n], 'of': WHO.index(D[n]['of'])}} for n, q in _S.items()]; assert list(D) == list(_S)
for _s in STAFF: _s['kind'] = list(KINDS).index(_s['of']); _s['person'] = 'race' not in _s
# where each of them can be sent: who, from hour, to hour, what she does there (0 stands, 1 sweeps, 2 wipes, 3 brings a basket, 4 a tray, 5 cups a candle, 6 a bucket, 7 looks about,
# 8 sits down to eat with the others, 9 stirs, 10 stands with her hands behind her back, 11 studies a seam), whose room it is, x, y, z, heading. Worked out from the walking paths: clear of every seat, doorway and of each other (checks/try_household.py)
TASKS = [(0, 5, 9, 11, -1, -1031, 2084, 0, 90),
         (0, 7, 10, 3, -1, -2830, 1685, 0, 40),
         (0, 9, 13, 3, 0, -3130, 3480, 0, 256),
         (0, 10, 13, 11, 0, -3513, 2768, 0, 199),
         (0, 8, 12, 3, 1, -1297, 2400, 0, 270),
         (1, 6, 14, 9, -1, -1830, 2035, 0, 188),
         (1, 7, 10, 4, -1, -2596, 1622, 0, 335),
         (1, 11, 14, 4, -1, -2845, 1951, 0, 127),
         (1, 8, 12, 5, 2, -2192, -45, 0, 199),
         (1, 12, 14, 5, -1, -2560, 2130, 0, 81),
         (1, 11, 13, 8, -1, 0, 0, 0, 0),
         (2, 14, 20, 9, -1, -1926, 1968, 0, 136),
         (2, 16, 18, 4, -1, -1957, 1770, 0, 42),
         (2, 18, 21, 4, -1, -2528, 1590, 0, 326),
         (2, 14, 18, 5, 2, -2118, -53, 0, 225),
         (2, 19, 21, 5, -1, -2526, 2060, 0, 18),
         (2, 15, 20, 5, -1, -2382, 1083, 0, 191),
         (2, 17, 19, 8, -1, 0, 0, 0, 0),
         (3, 11, 19, 11, 0, -3480, 3480, 0, 336),
         (3, 13, 17, 11, -1, -1031, 2084, 0, 90),
         (3, 15, 19, 3, 1, -1620, 2560, 0, 143),
         (3, 11, 16, 3, -1, -3108, 2680, 0, 180),
         (3, 14, 19, 3, -1, -2543, 1200, 0, 310),
         (4, 5, 10, 0, -1, -2310, 1606, 0, 25),
         (4, 6, 12, 0, 3, -1513, 1154, 0, 140),
         (4, 17, 23, 0, -1, -2310, 1606, 0, 25),
         (4, 17, 22, 0, -1, -1646, 2025, 0, 52),
         (4, 8, 12, 0, -1, -1234, 2067, 0, 355),
         (4, 18, 23, 0, -1, -1234, 2067, 0, 355),
         (5, 17, 21, 1, -1, -2378, 1254, 0, 275),
         (5, 19, 25, 10, 4, -2200, 3240, 0, 308),
         (5, 20, 25, 10, -1, -3640, 2330, 0, 270),
         (5, 22, 25, 10, -1, -3629, 1006, 0, 269),
         (5, 18, 23, 1, -1, -3410, 2435, 0, 184),
         (5, 17, 23, 8, -1, 0, 0, 0, 0),
         (6, 19, 27, 1, -1, -2361, 1542, 0, 28),
         (6, 20, 27, 10, 4, -2050, 3230, 0, 11),
         (6, 19, 27, 10, -1, -3640, 2250, 0, 270),
         (6, 21, 27, 10, -1, -3640, 900, 0, 270),
         (6, 22, 27, 1, -1, -2518, 1126, 0, 294),
         (6, 20, 24, 8, -1, 0, 0, 0, 0),
         (7, 21, 26, 6, -1, -2440, -640, 0, 353),
         (7, 22, 29, 2, -1, -2665, -1069, 0, 69),
         (7, 23, 29, 6, 5, -3956, 362, 0, 185),
         (7, 24, 29, 2, -1, -2845, -394, 0, 234),
         (7, 21, 24, 6, -1, -1352, 1557, 0, 180)]
MEET = (-2753, 2560, 0, 149)
# five for each and no more: 0 when he first sees her, 1 to 3 when he asks her something, 4 the day after a night he has won. In brackets: what she does, for those who don't speak
from servant_texts import SAYS, NEWS, OFFER, NOT  # five lines each: 0 the first time, 1 to 3 ask my mistress, 4 the morning after a night he has won


def speaks(s): return SAYS[s['id']][0][0] != '('
TRAILS = {2: (3, 'srvember'), 4: (4, 'srvprint')}  # what two of the kinds leave behind them: how many there can be, and what it looks like
def stands():
    "Where candles stand on the hall's ground floor that can be passed, once it is whole again: every one of them, so that she has something to bow to on each of her ways."
    import dress; return [(i['x'], i['y']) for i in dress.ITEMS if i['prop'] in ('candelabrum', 'candlecluster', 'candletree') and i['st'] in ('s23', 'hall_') and i['z'] < 60 and C.HOUSE['H'][0] < i['x'] < C.HOUSE['H'][1]]
def furnish(d): pass
def place(k):
    import annex_servants as SV
    for i, (who, a, b, do, room, x, y, z, h) in enumerate(TASKS):
        if do != 8: k.P(f'TM_SrvTask{i}', k.XH, x, y, z + 2, h, wing=True)
    for i, (x, y) in enumerate(stands()): k.P(f'TM_SrvStand{i}', k.X, x, y, 2, wing=True)
    k.P('TM_SrvMeet', k.XH, MEET[0], MEET[1], MEET[2] + 2, MEET[3], wing=True)
    for i, s in enumerate(STAFF):
        x, y, h = SV.BEDS[i][1]; k.P(f'TM_SrvGo{i}', k.XH, x, y, 2, h, wing=True); k.P(f'TM_Srv{s["id"]}', f'TM_NpcSrv{s["id"]}', x, y, 2, h, s['scale'], False, True, wing=True, actor=True)
        for j in range(TRAILS.get(s['kind'], (0,))[0]): k.P(f'TM_SrvTrail{i}_{j}', 'TM_S_' + TRAILS[s['kind']][1], x, y, 1, 0, 1., False, True, wing=True)
        if speaks(s): k.P(f'TM_MouthSrv{s["id"]}', f'TM_VoiceSrv{s["id"]}', x, y, 60, 0, wing=True)


def things(g):
    "Her mark, as something worn, and the two boxes for those who can be asked."
    rec, V, value, mgef, spell, look, T = (g[k] for k in 'rec V value mgef spell look T'.split()); quiet = 'Recover, NoDuration, NoArea, HideInUI, FXPersist'
    def fx(p): rec('ArtObject', f'TM_Art_{p}', {**look('worn_' + p), 'Type': 'MagicHitEffect'}); return mgef(f'TM_FxWorn_{p}', 'Dressed', value('Health'), quiet, HitEffectArt=f'TM_Art_{p}')
    made = {p: fx(p) for p in dict.fromkeys(q for s in STAFF for q in s['head'] + s['more'])}
    for s in STAFF:
        if s['head'] + s['more']: spell(f'TM_WornSrv{s["id"]}', 'Dressed', 'Ability', [(made[p], 1, 0, 0, []) for p in s['head'] + s['more']])
        if s['ask']: on = {0: ('on', 'TM_OStimHere')}; T.msg(f'TM_Srv{s["id"]}Asks', OFFER[s['id']], 'Yes', 'Not tonight', 'No, and thank you', conds=on); T.msg(f'TM_Srv{s["id"]}Choice', f'"{s["name"]}?"', 'Would you like company?', 'Nothing, thank you', conds=on)


def people(g):
    "Each with a borrowed face, her own clothes piece by piece, and nothing anybody could take, hurt or anger."
    npc, travel, sit, OUTFIT, outfit, SKY, V, REC = (g[k] for k in 'npc travel sit OUTFIT outfit SKY V REC'.split())
    for i, s in enumerate(STAFF):
        n = s['id']; OUTFIT['Srv' + n] = outfit('Srv' + n, *SKY('Armor', *s['wear'])) if s['wear'] else OUTFIT['none']
        pk = [travel(f'TM_PkSrv{n}{q}', f'TM_SrvGo{i}', q, flags=g['CALMLY'], chat=False, radius=8) for q in (1, 2)] + ([sit(f'TM_PkSrv{n}Eat', f'TM_ServSeat{s["seat"]}', 3)] if s['seat'] is not None else []) + ['TM_PkStayQuiet']
        sp = ([f'TM_WornSrv{n}'] if s['head'] + s['more'] else []) + [V('Spell', q) for q in s.get('always', [])]
        npc(f'TM_NpcSrv{n}', s['name'], s['faces'][0], 'Resident', pk=pk, outfit='Srv' + n if s['wear'] else 'none', flags='Unique, Essential, IsGhost, Invulnerable' + ', Female' * s['person'], cls='Citizen', ai=g['KIND_AI'], speed=KINDS[s['of']]['speed'], spells=sp)
        if 'race' in s: next(r for r in REC if r['id'] == f'TM_NpcSrv{n}')['f']['Race'] = V('Race', s['race'])


LINES = {}
def voices(g):
    rec, look, HT = g['rec'], g['look'], __import__('house_texts')
    for s in STAFF:
        if not speaks(s): continue
        n = s['id']; v = f'TM_VoxSrv{n}'; rec('VoiceType', v, {'Flags': 'Female'}); rec('TalkingActivator', f'TM_VoiceSrv{n}', {**look('mouth'), 'Name': s['name'], 'Voice': v, 'PNAM': 0, 'FNAM': 0}); LINES[n] = []
        for k, t in enumerate(SAYS[n]):
            tid = 'TMSay' + ('S' + n + 'XXXXXXX')[:7] + f'{k:03d}'; rec('DialogTopic', tid, {'Quest': g['VOICE'], 'Priority': 50, 'Category': 'Topic', 'Subtype': 'Custom'}); LINES[n].append(tid)
            rec('DialogResponses', f'~{tid}', {'Flags': {'ResetHours': 0}, 'FavorLevel': 'None', 'Responses': [{'Emotion': 'Neutral', 'EmotionValue': 50, 'ResponseNumber': 1, 'Text': t, 'ScriptNotes': '', 'Edits': '', 'Flags': 0}]}, topic=tid); g['VOICED'].append((f'~{tid}', v, tid, HT.secs(t)))


def quests(g):
    import house_spec as HS, annex_servants as SV
    V, script, alias = g['V'], g['script'], g['alias']; idle = lambda n: V('IdleAnimation', n); n = len(STAFF); up = [(*s['up'], 0, 0)[:4] for s in STAFF]
    at = lambda i, t: f'TM_ServSeat{STAFF[t[0]]["seat"]}' if t[3] == 8 else f'TM_SrvTask{i}'; R = {r['id']: r for r in HL.LAY[0].REFS if r['id']}; see = lambda id: HL.seen_from((R[id]['x'], R[id]['y']))
    does = ['IdleForceDefaultState', 'IdleLooseSweepingStart', 'BarCounterWipe', 'OffsetCarryBasketStart', 'OffsetCarryMQ201DrinkTray', 'IdleWarmHandsStanding', 'OffsetCarryBasketStart', 'IdleLookAround', 'IdleForceDefaultState', 'IdleCraftingCookingPotAddIngredient', 'IdleHandsBehindBack', 'IdleStudy']
    al = [alias(QUEST, i, 'Srv' + s['id'], f'TM_Srv{s["id"]}', [script('TM_Servant', HH=QUEST, PlayerRef=g['PLAYER'], Who=i, Body=f'TM_Srv{s["id"]}', Goal=f'TM_SrvGo{i}', Bed=f'TM_ServBed{i}', Nap=f'TM_ServNap{i}', Mouth=f'TM_MouthSrv{s["id"]}' if speaks(s) else None, Person=s['person'], Kind=s['kind'], Trail=[f'TM_SrvTrail{i}_{j}' for j in range(TRAILS.get(s['kind'], (0,))[0])], Stands=[f'TM_SrvStand{j}' for j in range(len(stands()))] if s['kind'] == 1 else [],
            Behind=any(o['wish'] for o in HL.WARDROBE.get(HS.WHO[s['of']], [])), Own=f'TM_Outfit_Srv{s["id"]}' if s['wear'] else None, Closet=HS.FOLKQ, Lines=LINES.get(s['id'], []), Texts=SAYS[s['id']] if not speaks(s) else [f'{s["name"]}: {t}' for t in SAYS[s['id']]], Does=[idle(q) for q in does], Still=idle('OffsetStop'), Bow=idle('IdleSilentBow'))]) for i, s in enumerate(STAFF)]
    g['quest'](QUEST, 'Tallowmound: the household', [script('TM_Household', H=HS.HOMEQ, Main=g['MAIN'], PlayerRef=g['PLAYER'], Staff=[f'{QUEST}#{i}' for i in range(n)], Mistress=[s['of'] for s in STAFF], After=[s['after'] for s in STAFF], Caught=[bool(s.get('caught')) for s in STAFF],
        FromHour=[u[q] for u in up for q in (0, 2)], ToHour=[u[q] for u in up for q in (1, 3)], TaskAt=[at(i, t) for i, t in enumerate(TASKS)], TaskWho=[t[0] for t in TASKS], TaskFrom=[t[1] for t in TASKS], TaskTo=[t[2] for t in TASKS], TaskDo=[t[3] for t in TASKS], TaskRoom=[t[4] for t in TASKS],
        TaskSeen=[see(at(i, t)) for i, t in enumerate(TASKS)], BedSeen=[see(f'TM_ServBed{i}') for i in range(n)], Meet='TM_SrvMeet', MeetSeen=see('TM_SrvMeet'), News=[NEWS[s['id']] for s in STAFF],
        Asks=[sum(q['ask'] for q in STAFF[:i]) if s['ask'] else -1 for i, s in enumerate(STAFF)], Offers=[f'TM_Srv{s["id"]}Asks' for s in STAFF if s['ask']], Choices=[f'TM_Srv{s["id"]}Choice' for s in STAFF if s['ask']], NotTonight=[NOT.get(s['id'], '') for s in STAFF])], al)
