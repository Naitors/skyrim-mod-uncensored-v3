"""Those who work for the residents, against every rule there is for them: whose they are, how many, where they stand, what they wear, when they
come, what they say, what can be asked of whom, a night, and somebody he has brought along."""
import math, os, re, sys, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT + '/tools']; os.chdir(ROOT)
import house, world as X, layout as L, house_layout as HL, castle as C, navmesh, solid, dress, annex_household as A
from odds import ok
import safety
from safety import asking
S, W = A.STAFF, HL.DATA; N = len(S); R = {r['id']: r for r in L.REFS if r['id']}; F = {r['id']: r for r in X.SPEC['records']}
SEATS = [r for r in L.REFS if any(k in r['base'] for k in ('ChairMarker', 'SitMarker', 'SitLedge', 'BenchMarker')) and r['x'] < -900]
def hours(s): u = s['up']; return {h % 24 for a, b in zip(u[::2], u[1::2]) for h in range(a, b)}
def script(s): return s.w.o[A.QUEST].sc('tm_household')
def spot(t): r = R[f'TM_ServSeat{S[t[0]]["seat"]}'] if t[3] == 8 else dict(x=t[5], y=t[6]); return r['x'], r['y']


def who_they_are():
    bad = []; fk = X.FK; six = {f for p in W['people'].values() for f in p['faces']}; per = [sum(s['of'] == i for s in S) for i in range(6)]
    if per[1] or any(not 1 <= n <= 2 for i, n in enumerate(per) if i != 1): bad.append(f'{per} of them each')
    for s in S:
        n = s['id']; safety.who_may_be_asked(s, F, six, bad)
        if len(A.SAYS[n]) > 5: bad.append(f'{n} has {len(A.SAYS[n])} things to say')
        her = {0: 'Eira', 2: 'Maud', 3: 'Gudrun', 4: 'ladyship|her', 5: 'Linn'}[s['of']]
        if sum(bool(re.search(her, q)) for q in A.SAYS[n][1:4]) < (3 if s['of'] != 3 else 1): bad.append(f'{n} does not say whom to ask')
        if any(len(q) > 100 for q in A.SAYS[n]): bad.append(f'{n} talks too much')
    for of, how in (('the lady', r'\b[Tt]he lady\b'), ('the stone one', r'stone one|\bstatue')):  # they all have a view of the two newest
        n = sum(bool(re.search(how, q)) for say in A.SAYS.values() for q in say); n >= 3 or bad.append(f'only {n} of the lines are about {of}')
    al = [q for s in S if s['person'] for q in s['faces']]; len(al) == len(set(al)) or bad.append('two of them share a face')
    for what, rx in (('the lady', r'\b[Tt]he lady\b'), ('the stone one', r'\bstone one\b|\bstatue')):
        k = sum(any(re.search(rx, q) for q in A.SAYS[s['id']]) for s in S); k >= 3 or bad.append(f'only {k} of them have an opinion of {what}')
    safety.no_box(S, F, bad)
    up = [sum(h in hours(s) for s in S) for h in range(24)]
    if max(up) > 5 or min(up) < 1: bad.append(f'up at once, hour by hour: {up}')
    return bad, up


def dressed():
    "A set of its own for each household, out of the game itself, a piece more for the senior one, a mark each, and no two outlines alike."
    bad = []; P = [s for s in S if s['wear']]; size = lambda s: len(s['wear'] + [q for q in s['head'] if q != 'linen_neck'] + s['more']) + str(s['wear']).count('Hooded')  # a hood is a piece one can see from across the hall; a neck of linen is her, not something she wears
    T = json.load(open('build/props.json')); marks = {}
    for s in P:
        for t in P:
            if s['of'] < t['of'] and s['wear'][0] == t['wear'][0]: bad.append(f"{s['id']} and {t['id']} have the same dress")
            if s['of'] == t['of'] and s.get('senior') and not t.get('senior') and size(s) != size(t) + 1: bad.append(f"{s['id']} is not a piece ahead of {t['id']}")
            if s['of'] == t['of'] and s.get('senior') and not t.get('senior') and size(s) <= size(t): bad.append(f"{s['id']} wears no more than {t['id']}")
        mine = W['people'][A.WHO[s['of']]]
        if s['wear'][0] in str(mine.get('wear')): bad.append(f"{s['id']} wears her mistress's dress")
        got = F[f'TM_Outfit_Srv{s["id"]}']['f']['Items']
        if len(got) != len(s['wear']) or F[f'TM_NpcSrv{s["id"]}']['f']['DefaultOutfit'] != f'TM_Outfit_Srv{s["id"]}': bad.append(f"{s['id']} would come without her clothes")
        m = [q for q in s['head'] + s['more'] if q.startswith('mark_')]
        if len(m) > 1: bad.append(f"{s['id']} wears {m}")
        [marks.setdefault(s['of'], set()).add(q) for q in m]
    if any(len(v) != 1 for v in marks.values()) or len({next(iter(v)) for v in marks.values()}) != len(marks) or set(marks) != {s['of'] for s in P}: bad.append(f'marks: {marks}')
    if 'mark_quintilla' not in str(marks.get(4)): bad.append('no ribbon')
    import annex_household_props as Q, house_people as HP, props, numpy as np
    for q in sorted({q for s in S for q in s['head'] + s['more']}):  # by measurement: nothing inside her, nothing hanging off her
        m = props.R['worn_' + q](); V = np.concatenate([t[0].reshape(-1, 3) for k, a in m.parts.items() if k not in ('wonder', 'ghostflame', 'ghostglow') for t in a] or [np.zeros((1, 3))]) + np.array(HP.BONE[HP.WORN['worn_' + q]])
        if set(m.parts) <= {'wonder'}: continue  # only light
        if q in ('mark_quintilla', 'linen_neck'):
            P_ = V - Q._C; up_ = P_ @ Q._UP; r = np.hypot(P_[:, 0] / Q._A, -(P_ @ Q._BACKWARD) / Q._B)
            if r.min() < 1.03 or r[(up_ > 1) & (up_ < 5)].min() > 1.2 or up_.min() < -4 or up_.max() > 6: bad.append(f'{q}: {r.min():.2f} of the width of her neck, {up_.min():.1f} to {up_.max():.1f} high')
        elif HP.WORN['worn_' + q] == HP.CHEST:
            d = [y - HP.skin(x, z) for x, y, z in V[::3]]
            if min(d) < .5 or min(d) > 2 or max(d) > 7: bad.append(f'{q} is {min(d):.2f} to {max(d):.2f} off her')
    big = {q: T['worn_' + q]['tris'] for s in S for q in s['head'] + s['more']}
    if max(big.values()) > 6000: bad.append(f'too much to draw for something so small: {big}')
    for s in S:
        if not s['wear']: continue
        o = HL.WARDROBE.get(s['id'], [])
        if not 1 <= len(o) <= 2: bad.append(f"{s['id']} has {len(o)} other outfits")
    def n(who): return len(HL.WARDROBE[who][0]['pieces'])
    ahead = [n(a) - n(b) for a, b in (('Hem', 'Tuck'), ('Aslaug', 'Tove'), ('Berrit', 'Halla'))]; new = not any(p.get('id') or p.get('was') for k in ('Hem', 'Aslaug', 'Berrit') for p in HL.WARDROBE[k][0]['pieces'])
    if ahead != [1, 1, 1] if new else min(ahead) < 0: bad.append('the senior one is not a piece ahead in the other clothes')
    want = {'Hem': 152508, 'Tuck': 152508, 'Aslaug': 39198, 'Tove': 39198, 'Berrit': 97185, 'Halla': 97185, 'Drift': 59836}
    if {k: HL.WARDROBE[k][0]['nexus'] for k in want} != want or any(HL.WARDROBE[k][1]['nexus'] != 175341 or 'hat' not in str(HL.WARDROBE[k][1]).lower() for k in ('Aslaug', 'Tove')): bad.append('not the outfits he chose')
    if any('hdt' in p['item'].lower() for k in want for q in HL.WARDROBE[k] for p in q['pieces']) or 'collar' not in str(HL.WARDROBE['Hem'][0]).lower(): bad.append('the wrong skirt, or no collar')
    return bad, big


def where_they_stand():
    bad = []; home = navmesh.load()['house']; start = solid.spot('TM_HomeSpot'); near = 1e9; T = [t for t in A.TASKS if t[3] != 8]
    for t in A.TASKS:
        x, y = spot(t); who = S[t[0]]['id']
        if t[3] == 8:
            if S[t[0]]['seat'] is None: bad.append(f'{who} has no place to sit')
            continue
        if home.find(x, y) < 0 or home.path(start, (x, y)) is None: bad.append(f'{who} cannot get to {x},{y}')
        d = min((math.hypot(q['x'] - x, q['y'] - y), q['id'] or q['base']) for q in SEATS if abs(q['z']) < 100); near = min(near, d[0])
        if d[0] < 60: bad.append(f'{who} at {x},{y} stands on {d[1]}')
        for (dx, dy, wide) in DOORS:
            if math.hypot(dx - x, dy - y) < 90: bad.append(f'{who} at {x},{y} stands in the doorway at {dx:.0f},{dy:.0f}')
        for k in ('TM_BedSpot', 'TM_HomeSpot', 'TM_Hearth'):
            if k in R and math.hypot(R[k]['x'] - x, R[k]['y'] - y) < 90: bad.append(f'{who} at {x},{y} stands at {k}')
    hx, hy = R['TM_HomeSpot']['x'], R['TM_HomeSpot']['y']  # where he lands when he wishes himself home: nobody within four meters
    close = [(round(math.hypot(q['x'] - hx, q['y'] - hy)), q['id'] or q['base']) for q in L.REFS if abs(q['z']) < 100 and math.hypot(q['x'] - hx, q['y'] - hy) < 285 and (q in SEATS or 'XMarkerHeading' in q['base'] and re.search(r'_(visit|corner\d|stand|first|work)$|Corner\d|SrvTask|CookSpot|TM_M\d', q['id'] or ''))]
    if close: bad.append(f'somebody may stand where he lands: {close}')
    for i, a in enumerate(T):
        for b in T[:i]:
            if a[0] != b[0] and math.dist(spot(a), spot(b)) < 60 and max(a[1], b[1]) < min(a[2], b[2]): bad.append(f"{S[a[0]]['id']} and {S[b[0]]['id']} at the same time in one spot: {spot(a)}")
    for i, s in enumerate(S):
        for h in sorted(hours(s)):
            can = [t for t in A.TASKS if t[0] == i and any(t[1] <= h + q < t[2] for q in (0, 24)) and t[4] in (-1, s['of'])]
            if not can: bad.append(f"{s['id']} has nothing to do at {h}")
    # each household's work is its own
    for i, s in enumerate(S):
        did = {t[3] for t in A.TASKS if t[0] == i} - {8}
        if not did <= A.KINDS[s['of']]['work']: bad.append(f"{s['id']} does somebody else's work: {did - A.KINDS[s['of']]['work']}")
    if any(sum(t[0] == i for t in A.TASKS) < 3 for i in range(N)): bad.append('too short a round')
    # what the six sit on at the long table is nobody else's
    if any('TM_Seat' in str(t) for t in A.TASKS): bad.append('one of them sits at the long table')
    return bad, near
DOORS = []
def openings():
    "The middle of every doorway on the ground floor of the home."
    import rooms
    DOORS[:] = [((at, (u0 + u1) / 2) if k == 0 else ((u0 + u1) / 2, at)) + (u1 - u0,) for a, b, k, at, (u0, u1), (z0, z1) in rooms.portals() if z0 < 100 and u1 - u0 < 420]; DOORS[:] = [d for d in DOORS if d[0] < -900]
    ok(len(DOORS) >= 11, f'only {len(DOORS)} doorways')


def no_two_alike():
    "No two households are the same thing, do the same work, go at the same pace, have the same habit or carry the same light; and the light shows from across the hall."
    import colorsys, annex_household_props as Q, props
    bad = []; K = A.KINDS; sp = sorted(k['speed'] for k in K.values())
    if set(K) != {s['of'] for s in S} or len({k['kind'] for k in K.values()}) != len(K) or len({k['habit'] for k in K.values()}) != len(K): bad.append('two households are the same thing, or have the same habit')
    if any(a['work'] & b['work'] for i, a in K.items() for j, b in K.items() if i < j): bad.append('two households do the same work')
    if any(b / a < 1.13 for a, b in zip(sp, sp[1:])): bad.append(f'the pace of two households is too close: {sp}')
    if len({s['person'] and s['id'] not in ('Drift',) and K[s['of']]['kind'] in ('living', 'thrall') for s in S}) < 2: bad.append('all of them human')
    for s in S:
        f = F[f'TM_NpcSrv{s["id"]}']['f']
        if f['Configuration']['SpeedMultiplier'] != K[s['of']]['speed']: bad.append(f"{s['id']} goes at {f['Configuration']['SpeedMultiplier']}")
    # the light each of them carries: big enough to see twenty meters off, and of a color no other household has
    hue = {}; wears = {i: {q for s in S if s['of'] == i for q in s['head'] + s['more']} for i in K}
    for i, k in K.items():
        if k['kind'] == 'fire': hue[i] = (.07, 1.); continue
        lit = [m for q in wears[i] for m in [props.R['worn_' + q]()] if 'tint' in m.extra]
        if len(lit) != 1: bad.append(f'{k["kind"]}: {len(lit)} lights'); continue
        t = lit[0].extra['tint']; q = colorsys.rgb_to_hsv(*t); hue[i] = q[:2]; V = [a[0].reshape(-1, 3) for m, a_ in lit[0].parts.items() if m in ('wonder', 'ghostglow') for a in a_]
        if max(float(max(v.max(0) - v.min(0))) for v in V) < 5: bad.append(f'{k["kind"]}: too small a light')
    for i in hue:
        for j in hue:
            if i < j:
                a, b = hue[i], hue[j]; d = min(abs(a[0] - b[0]), 1 - abs(a[0] - b[0])) * min(a[1], b[1]) + abs(a[1] - b[1]) * .3
                if d < .05: bad.append(f'{K[i]["kind"]} and {K[j]["kind"]} are the same color in the dark: {d:.2f}')
    return bad, hue


def clock(w, hour):
    "Forward to that hour: never back, because in the game the clock never runs back, and whoever has just gone to bed would have done so tomorrow."
    d = math.floor(w.day) + hour / 24.
    if d > w.day or w.day - d > .02: w.day = d if d > w.day else d + 1  # half an hour past it is that hour


def habits(w, s, h):
    "Each household's odd habit, seen happening, and none of it near him or for long."
    bad = []; T = h.p_staff; p = s.p; n = {}; s.home()
    for i, q in enumerate(S):
        t = T[i]; b = t.p_body.form; [o.m_sleep_(False) for o in T]; clock(w, S[i]['up'][0] % 24 + .3); s.folk.m_shift(); s.at('TM_HomeSpot', 0)
        if not t.p_up: t.m_rise(w.o[f'TM_ServBed{i}'])
        w.idles = getattr(w, 'idles', []); w.idles.clear(); kind = A.KINDS[q['of']]['kind']; first = len(w.trace) if hasattr(w, 'trace') else 0; log = []; trail = list(t.p_trail); her = h.m_mistressof(i)
        goals = [(x[5], x[6]) for x in A.TASKS if x[0] == i and x[3] != 8]
        for k in range(150):
            if kind == 'sewn' and k == 10: p.x, p.y = b.x + 500, b.y  # he comes and looks
            if kind == 'sewn' and k > 10 and t.v_held <= 0 and not t.p_there and not X.FLOOR.los(p.x, p.y, b.x, b.y): p.x, p.y = b.x + 300, b.y
            s.look(b)
            w.run(2., .25); on = [r for r in trail if r.form.on] if trail else []; log.append((b.x, b.y, t.v_held, t.p_there, len(on)))
            for r in on:
                if len(on) >= len(trail): bad.append(f"{q['id']} leaves too much behind"); break
        if kind in ('sewn', 'living') and not any(l[2] > 0 for l in log): bad.append(f"{q['id']} never stops: {A.KINDS[q['of']]['habit']}")
        if kind == 'living' and not any(getattr(x, 'id', str(x)).endswith('IdleSilentBow') or 'Bow' in str(x) for x in w.idles): bad.append(f"{q['id']} never bows")
        if kind in ('sewn', 'living') and sum(l[2] > 0 for l in log) > 90: bad.append(f"{q['id']} stands still most of the time")
        if kind == 'thrall' and her and b.look is not her.form: bad.append(f"{q['id']} looks at {b.look}, not at her mistress")
        if kind in ('fire', 'drowned') and not any(l[4] for l in log): bad.append(f"{q['id']} leaves nothing behind")
        n[q['id']] = sum(l[2] > 0 or l[4] > 0 for l in log); clock(w, S[i]['up'][1] % 24 + .3); s.folk.m_shift(); t.m_sleep_(False); w.run(4., .5)  # at an hour when nobody gets her up again
        if any(r.form.on for r in trail): bad.append(f"{q['id']} has gone to bed and what she left is still there")
    return bad, n


def arriving(seed):
    "From an empty servants' hall to a full one, morning by morning, and every first meeting."
    w, s = house.full(seed); h = script(s); bad = []; came = []; meets = []; p = s.p; st = s.H.p_castle
    if any(h.p_here): bad.append(f'somebody was there before anybody had settled in: {list(h.p_here)}')
    meet = w.o['TM_SrvMeet']; won = 0
    for day in range(46):
        was = list(h.p_here)
        if day in SIGN: s.paper(SIGN[day])  # four of the six settle in when he has signed something
        if day in (12, 24, 38): s.kept(5 + day % 3); won += 1; s.home()  # the last one for the times when the first of the two was late: the second needs a night won after that
        s.morning(s.r.choice((8., 11., 15., 18., 21.))); now = list(h.p_here); fresh = [i for i in range(N) if now[i] and not was[i]]
        if len(fresh) > 1: bad.append(f'{len(fresh)} in one morning')
        for i in fresh:
            k = s.me(S[i]['of']); came.append(S[i]['id'])
            if not (k.p_settled and k.p_here): bad.append(f"{S[i]['id']} came before {A.WHO[S[i]['of']]} had settled in")
            a = S[i]['after']
            if a >= 0 and not was[a]: bad.append(f"{S[i]['id']} came before {S[a]['id']}")
            if S[i]['id'] == 'Halla' and not won: bad.append('nobody had been caught yet')
        if h.p_fresh >= 0:
            i = h.p_fresh; b = h.p_staff[i].p_body.form
            # he sleeps, then comes from his bed or the kitchen into the hall
            for x, y in ((-1500., 2650.), (-1900., 2000.), (-2300., 1500.), (-2560., 1900.), (-2700., 2200.)):
                p.cell = w.barrow; p.x, p.y, p.z = x, y, 0.; on = b.on; was_at = (b.x, b.y); s.look(b); p.h = (p.h + s.r.choice((0, 0, 100, 180))) % 360; s.run(3.); d = math.hypot(b.x - p.x, b.y - p.y)
                if b.on and not on and (d < 700 or X.FLOOR.los(p.x, p.y, b.x, b.y) and d < 1500): bad.append(f"{S[i]['id']} appears {d:.0f} from him")
                if b.on and h.p_fresh == i and on and math.dist(was_at, (b.x, b.y)) > 60: bad.append(f"{S[i]['id']} walks about before he has seen her")
            notes = [n for n in w.notes if A.NEWS[S[i]['id']] in str(n)]
            if notes: meets.append(S[i]['id'])
            s.run(14.)
        try: s.sound(f'day {day}')
        except AssertionError as e: bad.append(str(e))
    if set(came) != {s_['id'] for s_ in S}: bad.append(f'came: {came}')
    if len(set(meets)) < N: bad.append(f'never seen for a first time: {sorted({s_["id"] for s_ in S} - set(meets))}')
    return w, s, h, bad, came


SIGN = {3: 2, 8: 4, 13: 3, 16: 1}
def crowd(w, s): return [a for a in w.people if a.on and a.cell is w.barrow and a is not w.player and a.x < -900]
def a_day(w, s, h, step=2., seed=5):
    "One of his days at home, with everybody watched every second."
    bad = []; most = up = 0; p = s.p; r = random.Random(seed); T = h.p_staff; walks = [(-2560., 1300.), (-2560., 2100.), (-2800., 2600.), (-1800., 2000.), (-1250., 1800.), (-2900., 300.), (-2500., -640.), (-1500., 2600.), (-2600., 1650.)]; seen = set(); sat = 0; did = set()
    for hour in range(24):
        clock(w, hour + .24); s.folk.m_shift(); q = walks[hour % len(walks)]; p.cell = w.barrow; p.x, p.y, p.z = q[0], q[1], 0.; s.run(1.)
        for k in range(90):  # three minutes to the hour, as the game has it
            p.h = (p.h + r.uniform(-60, 60)) % 360; before = [(t.p_body.form.on, t.p_nap.form.on, t.p_body.form.x, t.p_body.form.y) for t in T]; was = [t.p_body.form.on for t in T]
            for _ in range(round(step / .25)):  # who comes or goes is looked at in the moment she does, and not where she has walked to since
                w.run(.25, .25)
                for i, t in enumerate(T):
                    b = t.p_body.form
                    if b.on == was[i]: continue
                    was[i] = b.on; d = math.hypot(b.x - p.x, b.y - p.y)
                    if d < 420 or d < 900 and X.FLOOR.los(p.x, p.y, b.x, b.y): bad.append(f'{S[i]["id"]} is {"there" if b.on else "gone"} all at once, {d:.0f} from him, {hour}h')
            for i, t in enumerate(T):
                b = t.p_body.form; n = S[i]['id']; d = math.hypot(b.x - p.x, b.y - p.y); see = X.FLOOR.los(p.x, p.y, b.x, b.y)
                if b.on and before[i][0] and math.dist((b.x, b.y), before[i][2:]) > 400 and (d < 420 or see and d < 900): bad.append(f'{n} jumps')
                if h.p_here[i] and i != h.p_fresh and b.on and t.p_nap.form.on: bad.append(f'{n} is up and in bed at once')
                if b.on and t.p_there:
                    did.add((n, t.p_doing))
                    if t.p_doing == 8: sat += 1
                    elif min(math.hypot(q_['x'] - b.x, q_['y'] - b.y) for q_ in SEATS if abs(q_['z']) < 100) < 45: bad.append(f'{n} stands on a seat')
                    if any(math.hypot(x - b.x, y - b.y) < 70 for x, y, _ in DOORS): bad.append(f'{n} stands in a doorway, {b.x:.0f},{b.y:.0f}')
                if b.on and b.foe: bad.append(f'{n} fights')
            n = sum(t.p_body.form.on for t in T); up = max(up, n); most = max(most, len(crowd(w, s)))
    if up > 5: bad.append(f'{up} of them up at once')
    if most > 13: bad.append(f'{most} people about')
    for i, t in enumerate(T):
        if not any(n == S[i]['id'] for n, _ in did): bad.append(f"{S[i]['id']} was never at work all day")
    if w.errors: bad.append(str(w.errors[0]))
    if w.bare: bad.append(f'nothing on: {w.bare[:2]}')
    return sorted(set(bad)), up, most, sat, did


def days_(w, s, h):
    "Three of them, on three different walks. Each of them works every day, and within the three everybody gets round to everything she has to do: the house is full, so they take turns, and one kind of work can wait for tomorrow."
    R = [a_day(w, s, h, seed=q) for q in (5, 8, 11)]; did = set().union(*(r[4] for r in R)); want = {(S[t[0]]["id"], t[3]) for t in A.TASKS}
    return sorted({b for r in R for b in r[0]} | {f"{n} never got round to {d} in three days" for n, d in want - did}), *(max(r[k] for r in R) for k in (1, 2, 3)), len(did)


def a_night(w, s, h):
    bad = []; T = h.p_staff; s.home(); s.run(3.); h.m_bell(); 
    s.H.m_bell(); s.run(2.)
    on = [S[i]['id'] for i, t in enumerate(T) if t.p_body.form.on or t.p_nap.form.on]
    if on: bad.append(f'still there when the bell has rung: {on}')
    w.night.p_phase = 2; s.run(20.); on = [S[i]['id'] for i, t in enumerate(T) if t.p_body.form.on or t.p_nap.form.on]
    if on: bad.append(f'came back in the middle of a night: {on}')
    w.night.p_phase = 0; s.kept(6); s.home(); s.run(20.); clock(w, 10.2); s.away(); s.home(); s.run(20.)
    if not any(t.p_body.form.on for t in T): bad.append('nobody comes back after a night')
    for i, t in enumerate(T):  # and each has one thing to say about it, once
        if not t.p_up or not A.speaks(S[i]) and not S[i]['person']: continue
        n0 = len(w.said) + len(w.notes); 
    try: s.sound('after a night')
    except AssertionError as e: bad.append(str(e))
    return bad




def other_clothes():
    "With the outfit mods, without them, with half an outfit, and with something else under the same number: never without her own, and never without anything."
    import copy, house_spec
    d = copy.deepcopy(HL.WARDROBE); num = 0xA00; bad = []; n = 0; P = [(i, s) for i, s in enumerate(S) if s['wear']]
    for i, s in P:
        for o in d[s['id']]:
            o.pop('measured', None)  # as it is once his PC has measured it
            for p in o['pieces']: p['plugin'] = f"Pretend{o['nexus']}.esp"; p['id'] = f'{num:06X}'; num += 1
    was, house_spec.HL.WARDROBE = house_spec.HL.WARDROBE, d
    try: got = house_spec.wardrobe(X.FK)
    finally: house_spec.HL.WARDROBE = was
    game = {}
    for i, s in P:
        for o in d[s['id']]:
            for p in o['pieces']: f = X.Obj(f"{p['plugin']}:{p['id']}", 'Armor', dict(Name=p['item'], slots=house.covers(p['item']))); f.name = p['item']; game.setdefault(p['plugin'], {})[int(p['id'], 16)] = f
    names = sorted(game)
    for m in range(2 ** len(names)):
        w, s = house.full(70 + m); h = script(s); c = s.folk.p_closet; house.carry(w, got); w.mods = {k: game[k] for b, k in enumerate(names) if m >> b & 1}; w.load(); s.run(2.); s.morning(12.); w.bare.clear()
        for i, q in P:
            t = h.p_staff[i]; t.p_behind = False; b = t.p_body.form; own = {w.form(x) for x in F[f'TM_Outfit_Srv{q["id"]}']['f']['Items']}; t.m_rise(w.o[f'TM_ServBed{i}']); s.at(b, 60); O = [k for k, o in enumerate(d[q['id']], 1) if all(p['plugin'] in w.mods for p in o['pieces'])]; first = O[0] if O else 0; seen = []
            if t.p_wearing != first: bad.append(f"{q['id']} puts on {t.p_wearing}, not {first}, with {sorted(w.mods)}")
            for _ in range(len(O) + 1):
                seen.append(t.p_wearing); near = h.m_nearest(); far = [(k.form.ref, k.form.ref.x) for k in s.folk.p_people if k.m_about()]; [setattr(r, 'x', 9000.) for r, _ in far]  # nobody else about
                if near is not t: bad.append(f"{q['id']} is not the nearest")
                s.want['TM_BugMenu'] = 2; s.H.m_bug(); s.want = {}; [setattr(r, 'x', x) for r, x in far]; s.run(.5); n += 1
                if not own <= set(b.items): bad.append(f"{q['id']} lost {own - set(b.items)}")
                if not any(X.slots(x) & 4 for x in b.worn if x.kind == 'Armor'): bad.append(f"{q['id']} has nothing on, {sorted(w.mods)}")
            if set(seen) != {0, *O}: bad.append(f"{q['id']} went through {seen}, of {O}")
            junk = X.Obj('junk', 'Armor', dict(Name='junk', slots=0x80)); junk.name = 'junk'; b.items[junk] = 1; t.m_clothe(); b.redress(); t.m_clothe(); w.main.m_ownthings(b, True); t.m_clothe(); s.run(1.)
            if junk in b.items: bad.append(f"{q['id']} keeps what a rule handed her")
            if not own <= set(b.items): bad.append(f"{q['id']} lost her own after a clear-out")
            b.worn.clear(); w.bare.clear(); s.run(3.)
            if t.p_up and not any(X.slots(x) & 4 for x in b.worn if x.kind == 'Armor'): bad.append(f"{q['id']} is left standing there with nothing on")
            w.bare.clear(); t.m_sleep_(False)
        if w.errors: bad.append(str(w.errors[0]))
        s.sound(f'with {sorted(w.mods)}')
    return sorted(set(bad)), n, 2 ** len(names)


def rank():
    "The mistress always has the finest version: if the mod her own dress is from isn't there, her servants wear plain clothes too. What somebody takes off a servant comes back: boots, gloves and all. A number that means something else now is never put on, looked at before or not."
    import copy, house_spec
    d = copy.deepcopy(HL.WARDROBE); bad = []; num = 0xA00; game = {}; P = [(i, s) for i, s in enumerate(S) if s['wear']]
    for who in [*A.WHO, *(s['id'] for _, s in P)]:
        for o in d.get(who, []):
            o.pop('measured', None)
            for p in o['pieces']:
                if p['plugin'] in house_spec.MASTERS: continue
                p['item'] = p['item'] or f'Dress {num}'; p['plugin'] = f"Of{who}.esp"; p['id'] = f'{num:06X}'; f = X.Obj(f"{p['plugin']}:{p['id']}", 'Armor', dict(Name=p['item'], slots=house.covers(p['item']))); f.name = p['item']; game.setdefault(p['plugin'], {})[num] = f; num += 1
            o['confirmed'] = True
    was, house_spec.HL.WARDROBE = house_spec.HL.WARDROBE, d
    try: got = house_spec.wardrobe(X.FK)
    finally: house_spec.HL.WARDROBE = was
    for m, mods in enumerate((game, {k: v for k, v in game.items() if k[2:-4] not in A.WHO})):
        w, s = house.full(90 + m); h = script(s); c = s.folk.p_closet; house.carry(w, got); w.mods = mods; w.load(); s.run(2.); s.morning(12.)
        for i, q in P:
            t = h.p_staff[i]; boss = s.folk.p_people[q['of']]; boss.m_clothe() if hasattr(boss, 'm_clothe') else None; t.m_rise(w.o[f'TM_ServBed{i}']); t.m_ready(); choice = any(o['wish'] for o in d.get(A.WHO[q['of']], []))
            if choice and t.p_wearing and not boss.p_wearing: bad.append(f"{q['id']} is dressed finer than {A.WHO[q['of']]}")
            if not m and not t.p_wearing: bad.append(f"{q['id']} wears her own with everything there, and {A.WHO[q['of']]} wears {boss.p_wearing}")
            b = t.p_body.form; on = set(b.worn); [b.worn.discard(x) for x in list(b.worn) if x is not t.p_body and not X.slots(x) & 4]; s.at('TM_HomeSpot', 0); w.main.p_playerref.form.sees = False; t.m_straighten()
            if {x for x in on if x.kind == 'Armor'} - set(b.worn): bad.append(f"{q['id']} goes without {[str(x) for x in on - set(b.worn)]}")
            t.m_sleep_(False)
        if w.errors: bad.append(str(w.errors[0]))
    for v in game.values():
        for f in v.values(): f.name = f.rec['Name'] = 'Something else entirely'
    w, s = house.full(95); h = script(s); c = s.folk.p_closet; house.carry(w, got); w.mods = game; w.load(); s.run(2.); s.morning(12.)
    for i, q in P:
        t = h.p_staff[i]; t.p_behind = False; t.m_rise(w.o[f'TM_ServBed{i}']); t.m_ready()
        if t.p_wearing: bad.append(f"{q['id']} puts on something else that has the number now")
    for r in s.folk.p_people:
        if r.p_wearing: bad.append('a resident puts on something else that has the number now')
    return sorted(set(bad))


def coming_home(w, s, h):
    "He comes home at any hour, alone or with two followers: never more than thirteen people, from the first moment."
    bad = []; F_ = [w.make(X.Obj(f'mate{i}', 'Npc', dict(Configuration={}, Factions=[], Packages=[])), w.player, actor=True) for i in range(2)]
    for f in F_: f.fac.add(w.form('fk:05C84E:Skyrim.esm'))
    for hour in (7, 11, 14, 17, 18, 19, 20, 21, 22, 23):
        s.away(); w.day = math.floor(w.day) + 1 + hour / 24.; s.home()
        for f in F_: f.x, f.y, f.cell = s.p.x + 60, s.p.y, w.barrow
        n = len(crowd(w, s)); s.run(1.); n = max(n, len(crowd(w, s)))
        if n > 13: bad.append(f'{n} people about on coming home at {hour}h with two followers')
    for f in F_: setattr(f, 'on', False)
    return bad


def somebody_with_him(w, s, h):
    "Two followers with him: they get their beds, nobody of ours is in their way, and everything goes on."
    bad = []; F_ = [w.make(X.Obj(f'friend{i}', 'Npc', dict(Configuration={}, Factions=[], Packages=[])), w.player, actor=True) for i in range(2)]
    for f in F_: f.fac.add(w.form('fk:05C84E:Skyrim.esm'))
    for hour in (7, 12, 18, 21):
        clock(w, hour); s.folk.m_shift(); s.at('TM_HomeSpot', 0)
        for f in F_: f.x, f.y, f.cell = s.p.x + 60, s.p.y, w.barrow
        s.run(20.); n = len(crowd(w, s))
        if n > 13: bad.append(f'{n} people about with two followers at {hour}h')
        if any(not f.on or f.dead for f in F_): bad.append('a follower is gone')
        for i, t in enumerate(h.p_staff):
            if t.p_body.form in F_: bad.append('one of them took his follower for one of ours')
    try: s.sound('with followers')
    except AssertionError as e: bad.append(str(e))
    for f in F_: f.m_disable() if hasattr(f, 'm_disable') else setattr(f, 'on', False)
    return bad


def report():
    openings(); a, up = who_they_are(); b, big = dressed(); c, near = where_they_stand(); w, s, h, d, came = arriving(31); e, most_up, most, sat, did = days_(w, s, h); f = somebody_with_him(w, s, h); g = a_night(w, s, h); k, asked = asking(w, s, h); al, _ = no_two_alike(); hb, odd = habits(w, s, h); m, changes, ways = other_clothes(); m += rank(); f += coming_home(w, s, h)
    return [('who works here', a + b + c, f'{N} of them, none for the one who runs it, at most {max(up)} up at once by the clock; every one can say five things and refers him to her mistress; {len(A.TASKS)} things to do, none nearer than {near:.0f} to a seat or in a doorway; a different set of clothes for each household, a mark each of at most {max(big.values())} triangles'),
            ('how they come and go', d + e + f + g, f'they come one morning at a time, after their mistress has settled in, and each is seen first from afar, standing still: {len(came)} of {N}; three whole days watched second by second: {most_up} up at once, {most} people about at most, {did} kinds of work, {sat // 30} minutes at their own table, two followers in nobody\'s way, and thirteen people at most from the first moment, at whatever hour he comes home; off with the bell, back in the morning'),
            ('no two households alike', al + hb, f'five households, five kinds, five paces ({", ".join(str(q["speed"]) for q in A.KINDS.values())}), nobody does another household\'s work, five odd habits seen happening, five colors of light in the dark'),
            ('what can be asked of them', k, f'{asked} askings with the other mod there and not there: only two can be asked at all, both living and free, after their mistress\'s own story, by their own offer, with a no for him and for her; everybody else is protected from every mod'),
            ('what they have on', m, f'{changes} changes of clothes with {ways} ways the outfit mods can be there or missing: always something on, always her own to go back to, never finer than her mistress; boots and gloves come back; a number that means something else after an update is not put on')]
if __name__ == '__main__':
    sys.modules.setdefault('try_household', sys.modules['__main__'])   # safety.py asks for it by its name
    for n, b, t in report(): print(n, '-', t); [print('  ', x) for x in b[:20]]
