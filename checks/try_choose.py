"""Who comes tonight: the box at the chain, who is in it, and that a night he asked for is a night like any other and counts for nothing. Every rule there is for it, tried in the simulator."""
import math, multiprocessing as mp, os, sys, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT + '/tools']; os.chdir(ROOT)
import annex_choose as A, house, play, world as X
from bot import Bot
from odds import ok
ASK, MORE, SMALL = 'TM_ChooseMenu', 'TM_ChooseMore', 'TM_HandyMenu'; WAVES = [n for n, _ in A.CREWS]; SAY = 'Not just now.'
WHO = {5: (1, None), 6: (2, None), 7: (3, None), 8: (4, 0), 14: (4, 1), 15: (4, 2)}   # which buttons lead to whom
OWN = {'v_asking', 'v_askedat', 'v_answered'}                                          # what the module may remember of a question


class Home:
    "Somebody at work after the story, with the house open or not, and the chain within reach."
    def __init__(h, seed=5, opened=True, many=0, **k):
        h.w = house.new(seed, **k); h.s = house.Life(h.w, seed); h.p, h.H, h.main, h.N = h.s.p, h.s.H, h.s.main, h.w.night; h.X = h.main.p_extras; h.C = h.H.p_nights; h.it = h.w.o[A.QUEST].sc('tm_choose'); h.during = None; h.asked = h.s.answer; h.w.answer = h.answer
        if opened: h.s.open()
        for i in range(many): h.H.p_room[i] = 2; h.s.me(i).m_arrive(); h.s.me(i).p_hailed = True
        h.H.p_opened = many or h.H.p_opened; h.H.m_dress(); h.want(-1)
        for _ in range(3 if many else 0): h.p.cell = h.w.away; h.w.moved(); h.s.run(3.); h.at(); h.s.run(3.)   # whoever was on her way is there
        h.at(); h.s.run(8.)
    def answer(h, m):
        b = h.asked(m)
        if m.name in (ASK, MORE) and h.during: h.during(m.name)
        return b
    def at(h, x=play.START[0], y=play.START[1]): p = h.p; p.cell = h.w.barrow; p.x, p.y, p.z = float(x), float(y), 0.; h.w.moved()
    def want(h, wave, second=None):
        "-1 whoever comes, -2 not tonight (in the first box, or in the second), otherwise who."
        a, b = {-1: (0, 3), -2: (5, 3)}.get(wave) or WHO[wave]; h.s.want.update({ASK: a if second is None else 4, MORE: 3 if b is None or second is not None else b})
    def pull(h, wave=-1, **k):
        "One pull. What he was asked, what was said to him, and whether the bell went."
        h.at(); h.want(wave, **k); a, b, c = len(h.w.menus), len(h.w.notes), h.N.p_phase; h.w.press('TM_BellRef'); return [m[1] for m in h.w.menus[a:]], [n[1] for n in h.w.notes[b:]], h.N.p_phase == 1 and not c
    def offers(h):
        "Whom he may ask for just now, read from the buttons that are there; None without a box."
        seen = []; h.during = lambda n: seen.append((n, h.w.visible(h.w.form(n)))); more = h.main.p_night.p_phase; m, t, rang = h.pull(-2); h.during = None
        if not m: ok(rang and not more, f'no box and no bell either: {t}'); return None
        ok(m == [ASK] and not rang and not t, f'asked {m}, told {t}, bell {rang}'); v = seen[0][1]; ok(v[0] == 0 and v[-1] == 5, f'no way out of it: {v}'); out = [WAVES[b - 1] for b in v if 1 <= b <= 3]; h.s.run(1.2)
        if 4 in v:
            seen.clear(); h.during = lambda n: seen.append((n, h.w.visible(h.w.form(n)))); m, t, rang = h.pull(-2, second=True); h.during = None; ok(m == [ASK, MORE] and not rang and not t, f'the others: {m} {t}'); v = seen[1][1]; ok(v[-1] == 3 and len(v) > 1, f'the others: {v}'); out += [WAVES[3 + b] for b in v if b < 3]; h.s.run(1.2)
        return out
    def fast(h):
        "The night is won without being played: nobody runs, and nothing is left to chance."
        n = h.N; h.s.until(lambda: n.p_phase != 1, 30.)
        ok(n.p_phase == 2, f'no night to win: {n.p_phase}'); h.s.run(1.); n.m_skin(False); [r.m_wipe() for r in n.p_raiders]; n.m_sweeptorches(); n.m_finish(); h.s.run(9.); ok(n.p_phase == 0 and not h.H.p_sw.p_shut, 'it does not end')
    def run(h):
        "They all turn and run, once the first of them are in."
        h.s.until(lambda: h.N.p_phase != 1, 30.); h.s.run(8.); h.N.m_sendallhome(); h.s.until(lambda: h.N.p_phase == 0, 200.); h.rest(12.)
    def play(h, bot=None, limit=1500., each=None):
        "Until it is over: True if he has kept it."
        n, t0, tries = h.N, h.w.t, h.main.p_tries; k = 0
        while h.w.t - t0 < limit:
            h.w.tick(.2); k += 1
            if bot: bot.tick(.2)
            if each: each(k)
            if h.main.p_tries > tries: break
            if h.w.t - t0 > 10 and n.p_phase == 0: break
        ok(h.w.t - t0 < limit, f'night {n.p_wave} does not end: phase {n.p_phase}'); return h.main.p_tries == tries
    def rest(h, t=9.): h.s.run(t); ok(h.N.p_phase == 0 and not h.H.p_sw.p_shut, f'not quiet again: phase {h.N.p_phase}')
    def beat(h, *waves):
        "Won, all of them, by the way every night goes."
        for v in waves: h.main.m_ring(-1); h.N.p_wave = v; h.fast()
    def ready(h, *waves): h.beat(*waves); h.C.p_next = -1; h.due(-1)
    def due(h, n): h.C.p_next = n
    def clean(h, when=''): ok(not h.w.errors, f'{when}: {h.w.errors[:2]}'); t = [x[1] for x in h.w.traces if x[2]]; ok(not t, f'{when}: noted {t[:2]}')
    def counts(h):
        "Everything that is counted by nights or days, and what it opens."
        H, X_, C, m = h.H, h.X, h.C, h.main; F, K = H.p_folk, h.w.o['TM_HouseholdQuest'].sc('tm_household') if 'TM_HouseholdQuest' in h.w.o else None
        return dict(NightsKept=X_.p_nightskept, OddSeen=X_.v_oddseen if hasattr(X_, 'v_oddseen') else X_.p_oddseen, Regulars=X_.p_regulars, Kept=C.p_kept, Came=C.v_camebits & 63, RaidsWon=H.p_castle.p_raidswon, Below=H.p_castle.m_earnedbelow(), Keys=H.p_keys, Opened=H.p_opened, Step=H.p_step, Dawns=H.p_dawns, Vera=m.p_veraout, Vesna=m.p_vesnaout, Knock=X_.p_caller.p_here, Homes=sum(k.p_here for k in F.p_people), Days=sum(k.p_days for k in F.p_people), Servants=K and sum(map(bool, K.p_here)))
    def everything(h):
        "All there is in the world: every variable of every script, where everybody is, what he carries and what is switched on."
        flat = lambda v: tuple(map(flat, v)) if isinstance(v, (list, tuple)) else v if isinstance(v, (int, float, str, bool, type(None))) else str(getattr(v, 'form', v)); out = {}
        for id, o in h.w.o.items():
            out[id, 'is'] = getattr(o, 'on', None), getattr(o, 'x', None), getattr(o, 'y', None), str(getattr(o, 'value', None)) if not id.startswith('TM_Choose') else None
            for k, i in o.scripts.items():
                for n, v in i.__dict__.items():
                    if n[:2] in ('v_', 'p_') and not (k == 'tm_choose' and n in OWN): out[id, k, n] = flat(v)
        out['pack'] = sorted((f.name, n) for f, n in h.p.items.items()); out['worn'] = sorted(f.name for f in h.p.worn); out['chance'] = h.w.rng.getstate(); out['next'] = len(h.w.q); out['people'] = [(a.x, a.y, a.on, a.hp) for a in h.w.people]; return out


def same(a, b, what):
    d = [(k, a.get(k), b.get(k)) for k in {**a, **b} if a.get(k) != b.get(k)]; ok(not d, f'{what}: {len(d)} things differ, {str(d[:3])[:400]}')


def who():
    "Every number from 0 to 19: beaten or not, only those are ever in the box who come back by themselves, and there is none before two of them are."
    h = Home(4, many=4); ever = set()
    for k in range(20):
        for base in ((), (5,), (6,), (5, 6)):
            h.it.p_beaten = 0; h.C.v_camebits = 0; h.C.p_next = -1
            for v in (*base, k): h.w.night.p_chosen = False; h.H.m_nightover(v); h.H.p_nights.p_next = -1
            want = sorted({v for v in (*base, k) if 5 <= v <= 8}); got = h.offers(); ok((got or []) == (want if len(want) > 1 else []), f'after {base} and {k}: he may ask for {got}, not {want}'); ever |= set(got or [])
            if got is None: h.fast(); h.C.p_next = -1
    h.it.p_beaten = 0; h.C.v_camebits = 0
    for v in range(20): h.H.m_nightover(v)
    h.C.p_next = -1; got = h.offers(); ok(got == WAVES, f'with everybody beaten: {got}')
    for one in (14, 15):   # one of the two alone, and the other is still a first time
        h.it.p_beaten = 3; h.C.v_camebits = 1 << one - 14; ok(h.offers() == [5, 6], f'{one} alone is enough'); h.it.p_beaten = 1; ok(h.offers() is None, f'5 and {one} make a box'); h.fast(); h.C.p_next = -1
    h.it.p_beaten = 0; h.C.v_camebits = 3; ok(h.offers() == [14, 15], 'only the two of the house'); h.C.v_camebits = 0; h.it.p_beaten = 0
    h.H.m_nightover(99); h.H.m_nightover(5); h.C.p_next = -1; ok(h.offers() is None, 'a night his lordship ended counts as one of them'); h.clean('who'); return f'only {", ".join(map(str, WAVES))}; the last two once both have been'


def not_before():
    "Before the end of the story, with somebody due, in the wing, outside, in a fight: no box, and the chain does what it does today."
    n = 0
    for stage, wave in ((40, 0), (50, 1), (70, 2), (80, 3), (85, 3), (90, None)):
        w = X.World(3); play.ready(w, 0); w.answer = lambda m: 0; m = w.main; m.p_stage = stage; w.o['TM_MainQuest'].stage = stage; it = w.o[A.QUEST].sc('tm_choose'); it.p_beaten = 15; w.o['TM_HomeQuest'].sc('tm_home').p_nights.v_camebits = 3; w.player.x, w.player.y = play.START; w.press('TM_BellRef'); ok(not [q for q in w.menus if q[1].startswith('TM_Choose')], f'a box at stage {stage}'); ok(it.m_pulled() is False, f'stage {stage}: it takes the chain'); ok(not w.night.p_chosen, 'asked for'); n += 1
        if wave is not None: ok(w.night.p_phase == 1 and w.night.p_wave in (wave, 4), f'stage {stage}: {w.night.p_wave} comes')
        ok(not w.errors, w.errors[:2])
    h = Home(6, many=4); h.ready(5, 6)
    for due in range(14, 20):
        h.due(due); m, t, rang = h.pull(); ok(rang and not m and h.N.p_wave == due and not h.N.p_chosen, f'{due} is due: asked {m}, {h.N.p_wave} comes'); h.fast(); n += 1
    h.due(-1); wolf = h.w.make(X.Obj('wolf', 'Npc', dict(Configuration={}, Factions=[], Packages=[])), h.w.away_spot, actor=True); h.p.foe = wolf; m, t, rang = h.pull(); h.p.foe = None; ok(rang and not m, f'in a fight: {m} {t}'); h.fast(); h.due(-1)
    h.at(*house.FIRE); k = h.X.p_nightskept; a = len(h.w.menus); h.main.p_night.m_chain(); ok(len(h.w.menus) == a and h.N.p_phase == 0 and h.X.p_nightskept == k + 1, 'from the house side it is not as it was'); h.at(); h.due(-1)
    h.p.cell = h.w.away; ok(h.it.m_pulled() is False, 'a box somewhere else in the world'); h.at(); h.s.run(1.)
    m, t, rang = h.pull(-2); ok(m == [ASK], 'and then never again'); h.clean('not before'); return f'{n + 3} times no box, and the bell went as it always has'


def natural():
    "Nobody sets anything: nights rung and won one after another in a house that opens as it does. The box comes with the second of them, and has in it who has been."
    out = []
    for seed in (3, 8):
        h = Home(seed, opened=seed != 8); beaten = set(); first = None; h.want(-1); s = h.s
        for k in range(34):
            a = h.C.p_next; know = sorted(v for v in beaten if v in WAVES[:4]) + ([14, 15] if {14, 15} <= beaten else []); want = a == -1 and len(know) > 1
            if want: ok(h.offers() == know, f'night {k}: he may ask for {h.offers()}, beaten are {know}'); first = first or k
            m, t, rang = h.pull(-1); ok(rang and m == [ASK] * want, f'night {k}: asked {m}, due {a}, beaten {know}, bell {rang}'); beaten.add(h.N.p_wave); h.run() if k % 3 == 1 else h.fast()
            if h.H.p_step >= 3 and h.s.key(): i = next(i for i in range(6) if h.H.p_room[i] == 0); s.door(i); s.home(); s.morning(); h.at(); s.run(2.)
        h.clean('natural'); out.append(f'{first}'); ok(first and len(beaten & set(WAVES)) >= (4 if seed == 8 else 6), f'who came: {sorted(beaten)}')
    return f'first asked before night {" and ".join(out)} after the story, once with the house shut'


def one(a):
    "The same seed, the same night: once it is their turn, once he asks for them. Everything that happens until it is over, in order."
    wave, seed, style, skill, fights = a; runs = []
    try:
        for asked in (False, True):
            h = Home(seed, many=4, level=30); h.it.p_beaten = 15; h.C.v_camebits = 3; m, X_ = h.main, h.X; X_.p_regulars, X_.p_nightskept = {5: (2, 0), 6: (0, 0), 7: (0, 1), 8: (0, 3)}.get(wave, (0, 0)); h.due(-1 if asked or wave < 9 else wave); b = Bot(h.w, skill, style, fights, seed)
            m.m_allcandles(127); [k.m_restore(True) for k in h.N.p_staff]; h.w.run(1.); m.p_things.m_stock(m.m_partsfor()); play.set_parts(h.w, b, 5); [setattr(h.C, k, v) for k, v in (('p_ribbonon', 1 + seed % 6), ('p_bellasked', True), ('p_thumb', 2), ('p_mark', seed % 5))]; h.H.p_lidoffwell = seed % 2 == 0; h.at(); h.w.run(1.)
            film = []; w0 = m.p_wagesbox.form.items.get(m.p_gold.form, 0); q, t, rang = h.pull(wave if asked else -1); ok(rang and h.N.p_wave == wave and h.N.p_chosen == asked, f'{wave}, asked for {asked}: {q}, {h.N.p_wave} comes'); t0 = h.w.t; n = h.N; heard = len(h.w.heard); told = len(h.w.notes)
            def shot(k): film.append((n.p_phase, h.p.x, h.p.y, h.p.hp, m.m_candlebits(), len(h.w.heard) - heard, len(h.w.notes) - told, *[(i.p_kind, i.p_mode, i.p_x, i.p_y, i.form.ref and i.form.ref.hp) for i in n.p_raiders], *[i.p_mode for i in n.p_staff], *[(i.p_part, i.p_armed) for i in n.p_sockets])) if n.p_phase else None
            won = h.play(b, each=shot)
            runs.append((won, round(h.w.t - t0, 2), film, n.p_pinches, n.p_fleds, n.p_killsplayer, n.p_killsstaff, n.p_killstrap, n.p_trapcount, h.C.p_helped, min(75, m.p_wagesbox.form.items.get(m.p_gold.form, 0) - w0), h.p.hp)); h.rest(15.); h.clean(f'{wave}'); h.s.sound(f'after {wave}')
            ok(not (won and (h.C.p_ribbonon, h.C.p_bellasked, h.C.p_thumb, h.C.p_mark, h.H.p_lidoffwell) != (-1, False, 0, -1, False)) or h.C.p_ribbonon in (-1, 0), f'{wave}: what was asked for is not used up')
        a, b = runs
        for k, (p, q) in enumerate(zip(a, b)):
            ok(p == q, f'{wave}, seed {seed}: not the same night ({k}): {str([(x, y) for x, y in zip(p, q) if x != y][:2] if isinstance(p, list) else (p, q))[:300]}')
        return None, a[0], a[1], wave, len(a[2])
    except AssertionError as e: return str(e)[:500], 0, 0, wave, 0
    except Exception: return traceback.format_exc()[-500:], 0, 0, wave, 0
def the_same_night(n=6):
    "Whoever is asked for comes, does what they would have done, and goes; played by the stand-in player, won and lost."
    J = [(w, i, *(('sneaky', .5, True), ('fighter', .5, True), ('sneaky', .95, False))[i % 3]) for w in WAVES for i in range(n)]
    with mp.get_context('fork').Pool() as p: R = p.map(one, J, chunksize=1)
    bad = [r[0] for r in R if r[0]]; ok(not bad, '; '.join(bad[:3])); won = sum(r[1] for r in R); ok(0 < won < len(R), f'all the same end: {won} of {len(R)}'); return f'{len(R)} nights twice over, {won} kept and {len(R) - won} lost, the same in every one of {sum(r[4] for r in R)} looks at everybody, everything set and every flame'


def whoever():
    "The first button, the help switched off, and a mod without it: the same nights in the same order, and the same afterwards."
    runs = []
    for how in ('first', 'off', 'without'):
        h = Home(9, many=3); h.beat(5, 6); L = []
        if how == 'off': h.s.want.update({'TM_MagicMenu': 5, SMALL: 5}); h.H.m_settings(); ok(not h.it.p_helps, 'no switch for it')
        if how == 'without': h.H.p_handy[5] = h.H.p_handy[0]
        asked = 0
        for k in range(16):
            m, t, rang = h.pull(-1); ok(rang and not t, f'{how}: {t}'); asked += len(m); ok(how == 'first' or not m, f'{how}: asked {m}'); L.append(h.N.p_wave); ok(not h.N.p_chosen, 'counts as asked for'); h.fast()
        w = h.w; got = h.everything(); got = {k: v for k, v in got.items() if k[0] != A.QUEST and k != ('TM_HomeQuest', 'tm_home', 'p_handy')}; runs.append((L, h.counts(), [(x[0], *map(str, x[1:])) for x in w.log if x[1] != 'menu'], got, asked)); h.clean(how)
    a = runs[0]; ok(a[4] > 5, f'hardly asked: {a[4]}')
    for b, how in zip(runs[1:], ('off', 'without')):
        ok(a[0] == b[0], f'{how}: {a[0]} and {b[0]}'); same(a[1], b[1], how); ok(a[2] == b[2], f'{how}: not the same story'); same(a[3], b[3], how)
    return f'{len(a[0])} nights three ways, {a[4]} boxes in the first and none in the others, not one difference in {len(a[3])} things'


def not_tonight():
    "Nothing at all changes: not in any script, not on him, not in what chance has in store."
    h = Home(12, many=4); h.ready(5, 6, 7, 8, 14, 15)
    for k, second in ((0, None), (1, True), (2, None)):
        h.at(); a = h.everything(); q, t, rang = h.pull(-2, second=second); b = h.everything(); ok(q == ([ASK, MORE] if second else [ASK]) and not t and not rang, f'{q} {t} {rang}')
        for z in (a, b): [z.pop(i) for i in [i for i in z if i[0] == 'TM_MainQuest' and i[1:2] == ('tm_hands',)]]
        same(a, b, 'not tonight'); h.s.run(1.5)
    h.clean('not tonight'); return f'{len(a)} things as they were'


def fold(c): return {k: v for k, v in c.items() if k not in ('Dawns', 'Days')}
def counts_for_nothing():
    "Thirty nights he asked for, one after another within one day: kept, lost and ended by his lordship. Nothing that counts nights has moved, there is no key, no knock and no letter."
    h = Home(14, many=4); h.ready(5, 6, 7, 8, 14, 15); h.H.p_keys = 1; h.H.p_opened = 1; h.X.p_nightskept = 2 + 4 * 3; h.X.p_regulars = 3; h.main.p_veraout = h.main.p_vesnaout = True; h.rest(); day = h.w.day; h.H.m_dawn(True); h.due(-1); h.s.run(2.); a = h.counts(); books = lambda: sum(1 for o in h.w.o.values() if getattr(o, 'base', None) is not None and getattr(o.base, 'kind', '') == 'Book' and not o.deleted); p0 = books(); ends = {'kept': 0, 'lost': 0, 'lord': 0}; pay = 0
    for k in range(30):
        wave = WAVES[k % 6]; q, t, rang = h.pull(wave); ok(rang and h.N.p_wave == wave and h.N.p_chosen, f'night {k}: {q} {t}, {h.N.p_wave}'); g = h.main.p_wagesbox.form.items.get(h.main.p_gold.form, 0); how = ('kept', 'kept', 'lost', 'kept', 'lord', 'kept', 'ran')[k % 7]
        if how == 'kept': h.fast()
        else:
            while h.N.p_phase == 1: h.w.tick(.2)
            h.s.run(3.)
            if how == 'lost': h.N.m_gutter()
            elif how == 'ran': h.s.run(8.); h.N.m_sendallhome()
            else: h.N.m_skin(False); [r.m_wipe() for r in h.N.p_raiders]; h.N.p_phase = 0; h.main.m_lordliesdown()
            h.s.until(lambda: h.N.p_phase == 0, 200.); h.rest(12.)
        now = h.main.p_wagesbox.form.items.get(h.main.p_gold.form, 0) - g; ok((now > 0) == (how in ('kept', 'ran')) and now <= 200, f'{how}: {now} in wages'); pay += now; ends[how if how in ends else 'kept'] += 1; c = h.counts(); ok(c == a, f'night {k} ({wave}, {how}): {[(i, a[i], c[i]) for i in a if a[i] != c[i]]}'); ok(h.C.p_next == -1, 'somebody is due now')
    ok(h.w.day - day < 1 / 3., 'too long a day for this'); ok(books() == p0, f'{books() - p0} letters'); h.clean('counts'); h.s.sound('thirty nights')
    k = h.X.p_nightskept; h.pull(-1); ok(h.X.p_nightskept == k + 1 and not h.N.p_chosen, 'the next one is not counted'); h.fast(); ok(books() == p0 + 1, f'{books() - p0} letters after that one'); c = h.counts(); ok(c['RaidsWon'] == a['RaidsWon'] + 1 and c['Kept'] == a['Kept'] + 1 and c['Keys'] == a['Keys'] + 1 and c['Dawns'] == a['Dawns'] + 1, f'the next one counts for {c}, before that {a}')
    return f'{ends["kept"]} kept, {ends["lost"]} lost, {ends["lord"]} ended by his lordship; the one after that counts as one'


def the_turn(a=(21, 40)):
    "With and without nights he asks for in between, the others come in the same order, at the same count, and the house opens at the same one."
    seed, n = a; runs = []
    for mixed in (False, True):
        h = Home(seed); L = []; r = h.s.r.__class__(seed); extra = 0
        for k in range(n):
            if mixed:
                for _ in range(r.randrange(3)):
                    who = h.offers() if h.C.p_next == -1 and bin(h.it.p_beaten).count('1') > 1 else None
                    if who: c = h.counts(); h.pull(r.choice(who)); ok(h.N.p_chosen, 'not asked for'); h.fast(); ok(fold(h.counts()) == fold(c), f'{fold(c)} {fold(h.counts())}'); extra += 1
            h.pull(-1); L.append((h.N.p_wave, h.X.p_nightskept, h.H.p_castle.p_raidswon, h.H.p_keys)); h.fast()
            if h.s.key(): i = next(i for i in range(6) if h.H.p_room[i] == 0); h.s.door(i); h.s.home()
            h.w.day = math.floor(h.w.day) + 1.4; h.at(); h.H.m_dawn(False); h.s.run(2.)
        runs.append((L, h.counts())); h.clean('the turn'); ok(not mixed or extra > n // 3, f'only {extra} asked for')
    a, b = runs; d = [(k, x, y) for k, (x, y) in enumerate(zip(a[0], b[0])) if x != y]; ok(not d, f'the others come differently: {d[:3]}'); same(a[1], b[1], 'afterwards'); return f'{n} others with {extra} in between: {len({x[0] for x in a[0]})} kinds of night in the same order'


def never_sooner():
    "The same evenings and as many bells: in one house he always asks for somebody, in the other never. At no time is the first one ahead in anything."
    runs = []
    for asks in (False, True):
        h = Home(31); h.beat(5, 6); h.at(); h.s.run(2.); L = []; n = 0
        for k in range(45):
            know = h.offers() if asks and h.C.p_next == -1 else None; h.pull(know[k % len(know)] if know else -1); ok(h.N.p_chosen == bool(know), f'bell {k}'); n += bool(know); h.fast()
            if h.s.key(): d = next(j for j in range(6) if h.H.p_room[j] == 0); h.s.door(d); h.s.home()
            h.w.day = math.floor(h.w.day * 4 + 1.3) / 4.; h.at(); h.s.run(3.)
            if k % 3 == 2: h.s.away(); h.w.day = math.floor(h.w.day) + 1.35; h.s.home(); [h.s.meet(j) for j in range(8) if h.s.me(j).p_here]; h.at(); h.s.run(2.)
            L.append(h.counts())
        h.clean('never sooner'); runs.append((L, n))
    (A_, _), (B_, n) = runs; ahead = [(k, c, a[c], b[c]) for k, (a, b) in enumerate(zip(A_, B_)) for c in a if c not in ('Vera', 'Vesna', 'OddSeen', 'Came') and (b[c] or 0) > (a[c] or 0)]; ok(not ahead, f'ahead by asking: {ahead[:4]}'); ok(n > 20, f'asked only {n} times'); a, b = A_[-1], B_[-1]
    return f'45 bells each, {n} of them for somebody: doors open {a["Opened"]} to {b["Opened"]}, further down {a["Below"]} to {b["Below"]}, at home {a["Homes"]} to {b["Homes"]}, servants {a["Servants"]} to {b["Servants"]}, days {a["Dawns"]} to {b["Dawns"]}'


def loads():
    "Saved and loaded with the box open, between the box and the bell, and at every point of a night he asked for."
    n = 0
    for wave in (5, 8, 14):
        for when in ('open', 'between', .3, 2., 5., 9., 20., 45., 'end', 'after'):
            h = Home(17, many=4); h.it.p_beaten = 15; h.C.v_camebits = 3; h.due(-1); a = h.counts(); b = Bot(h.w, .7, 'sneaky', True, 3); w = h.w
            if when == 'open': h.during = lambda name: w.load()
            if when == 'between':
                ring = h.main.__class__.m_ring
                def late(m, k): m.__class__.m_ring = ring; w.load(); h.it.m_setup(); return ring(m, k)
                h.main.__class__.m_ring = late
            q, t, rang = h.pull(wave); h.during = None; ok(rang and q[0] == ASK and len(q) == 1 + (wave > 7), f'{when}: asked {q}, told {t}, bell {rang}'); t0 = w.t; done = []
            def each(k):
                if isinstance(when, float) and not done and w.t - t0 >= when: done.append(1); w.load()
                ok(h.N.p_phase == 0 or h.N.p_chosen and h.N.p_wave == wave, f'{when}: it is another night now')
            won = h.play(b, each=each)
            if when == 'end': w.load(); w.run(.2); w.load()
            h.rest(12.); 
            if when == 'after': w.load(); h.s.run(3.)
            c = h.counts(); ok(fold(c) == fold(a), f'{wave}, loaded {when}, {"kept" if won else "lost"}: {[(i, a[i], c[i]) for i in a if a[i] != c[i]]}'); h.clean(f'loaded {when}'); m, t, rang = h.pull(-2); ok(m == [ASK] and not rang and not t, f'loaded {when}: afterwards asked {m}, told {t}'); n += 1
    return f'{n} loads, and it was the night he had asked for every time'


def twice():
    "Two quick pulls, and three: with the box on its way, on the screen, just gone, and with the bell already going. There is one box."
    n = 0
    for wave in (-1, -2, 6, 15):
        h = Home(19, many=4); h.it.p_beaten = 15; h.C.v_camebits = 3; h.due(-1); w = h.w
        def again(name):
            for k in range(2): w.press('TM_BellRef')
            if name and len(w.menus) < 40: ok(h.main.m_pullchain() is None and h.it.m_pulled() is True, 'the open question lets another pull past')   # these two come through while the box is still there
        h.during = again; k = h.X.p_nightskept; q, t, rang = h.pull(wave); h.during = None; ok(q == [ASK] + [MORE] * (wave == 15) and not t and rang == (wave != -2), f'{wave}: {q} {t}'); ok(h.X.p_nightskept == k + (wave == -1), 'two nights at once'); again(None); ok(len([m for m in w.menus if m[1] == ASK]) == 1, 'and again right after it'); n += 1
        if wave == -2: ok(h.N.p_phase == 0, 'the second pull has rung'); h.s.run(1.1); q, t, rang = h.pull(-2); ok(q == [ASK] and not t, 'and then never again')
        else: h.fast(); q, t, rang = h.pull(-2); ok(q == ([ASK] if h.C.p_next == -1 else []), f'after that night: {q}')
        h.clean('twice')
    # the first pull has only just taken hold of the script when the second one comes: before there is even a time for it
    h = Home(20, many=2); h.ready(5, 6); real = X.Util.m_getcurrentrealtime; got = []
    def slow(*a):
        if not got: got.append(0); got[0] = h.it.m_pulled()
        return real(*a)
    X.Util.m_getcurrentrealtime = slow
    try: q, t, rang = h.pull(-2)
    finally: X.Util.m_getcurrentrealtime = real
    ok(got == [True] and q == [ASK], f'both of them ask: {got} {q}')
    # a question that got lost doesn't hold the chain for ever, and one from before the game was started again doesn't either
    h.s.run(2.); h.it.v_asking = True; h.it.v_askedat = h.w.t + h.w.t0 - 601.; ok(h.pull(-2)[0] == [ASK], 'the chain hangs on a lost question'); h.s.run(2.); h.it.v_asking = True; h.it.v_askedat = h.w.t + h.w.t0 + 5000.; h.it.v_answered = h.it.v_askedat; ok(h.pull(-2)[0] == [ASK], 'the chain hangs on a question from another day'); h.clean('twice')
    # the same with scripts that lose their turn at any call to somebody else, as the game's do
    for seed in range(60):
        h = Home(seed, fuzz=.5, lag=.15); h.it.p_beaten = 15; h.due(-1); h.want((-1, -2, 7)[seed % 3]); h.at(); k = h.X.p_nightskept; m = len(h.w.menus)
        for i in range(3): h.w.press('TM_BellRef'); h.s.run((0., .1, .3)[seed // 3 % 3])
        h.s.run(2.); q = [i[1] for i in h.w.menus[m:]]; ok(q == [ASK] and h.X.p_nightskept == k + (seed % 3 == 0) and (h.N.p_phase == 0) == (seed % 3 == 1) and h.N.p_chosen == (seed % 3 == 2), f'three pulls at once, {seed}: {q}, {h.X.p_nightskept - k} nights, phase {h.N.p_phase}'); h.clean('three pulls'); n += 1
    return f'one box each time, {n} answers'


def meanwhile():
    "With a mod that lets the world run on behind a menu: he walks away, leaves, is attacked, the bell goes, somebody is announced, the help is switched off. Then nobody is rung for."
    h = Home(23, many=4); h.it.p_beaten = 15; h.C.v_camebits = 3; h.due(-1); w, p, H, N = h.w, h.p, h.H, h.N; wolf = w.make(X.Obj('wolf', 'Npc', dict(Configuration={}, Factions=[], Packages=[])), w.away_spot, actor=True); n = 0
    def walk(): p.x += 260.
    def leave(): p.cell = w.away
    def wing(): p.x, p.y = house.FIRE
    def fight(): p.foe = wolf
    def shut(): H.p_sw.p_shut = True
    def moving(): h.main.p_walk.p_moving = True
    def off(): h.it.p_helps = False
    def announced(): h.C.p_next = 14
    def bell(): N.p_phase = 2
    for f in (walk, leave, wing, fight, shut, moving, off, announced, bell):
        for wave in (-1, 7, 14):
            if f is announced and wave == -1: continue
            h.s.run(1.2); a = h.counts(); h.during = lambda name: f() if name == (MORE if wave == 14 else ASK) else None; ph = N.p_phase; q, t, rang = h.pull(wave); h.during = None; got = N.p_phase; p.foe = None; H.p_sw.p_shut = False; h.main.p_walk.p_moving = False; h.C.p_next = -1; h.it.p_helps = True; N.p_phase = 0; h.at()
            ok(got == (2 if f is bell else 0) and h.counts() == a and not N.p_chosen, f'{f.__name__}, {wave}: phase {got}, {t}'); ok(t == ([] if f is bell else [SAY]), f'{f.__name__}: told {t}'); n += 1
    h.s.run(1.2); h.during = lambda name: setattr(p, 'x', p.x + 90.); q, t, rang = h.pull(7); h.during = None; ok(rang and N.p_wave == 7, 'a step to the side, and nobody comes'); h.fast()
    # what the engine says when there was no box after all
    keep = w.answer; show = type(h.it.p_ask).__dict__.get('m_show'); a = h.counts(); w.menu, old = (lambda m: -1), w.menu
    try: q, t, rang = h.pull(7); ok(not rang and not t and h.counts() == a, 'rung for without an answer')
    finally: w.menu = old
    h.clean('meanwhile'); return f'{n} times, and he hears it in one line, or not at all when the bell has gone'


def leaving():
    "He walks out of it, is carried out of it, switches the help off in the middle of it: it ends as every night does and counts for nothing, and the next one counts."
    n = 0
    for wave in WAVES:
        for how in ('out', 'off', 'off and on', 'his lordship'):
            h = Home(25, many=4); h.it.p_beaten = 15; h.C.v_camebits = 3; h.due(-1); a = h.counts(); h.pull(wave); ok(h.N.p_chosen, '')
            while h.N.p_phase == 1: h.w.tick(.2)
            h.s.run(4. + n % 5)
            if how == 'out': h.p.cell = h.w.away; h.w.moved(); h.s.run(4.); ok(h.N.p_phase == 0, 'it goes on without him'); h.at(); h.s.run(9.)
            elif how == 'his lordship':   # who gets up, is left standing, and is still at it when he comes back
                h.main.m_allcandles(0); h.N.m_startlastdark(); h.s.until(lambda: h.N.p_phase == 6, 90.); ok(h.N.p_phase == 6, f'he never sets off: {h.N.p_phase}'); h.p.cell = h.w.away; h.w.moved(); h.s.run(4.); ok(h.N.p_phase == 0 and h.main.p_lordpending, 'he does not wait'); h.w.load(); h.s.run(1.); h.at(); h.s.until(lambda: h.N.p_phase == 6, 20.); ok(h.N.p_phase == 6, 'it does not go on'); h.s.run(5.); h.N.p_lord.p_done = True; h.s.until(lambda: h.N.p_phase == 0, 20.); h.rest(12.); h.main.m_allcandles(127)
            else:
                h.it.m_flip(); h.s.run(1.)
                if how == 'off and on': h.it.m_flip()
                h.fast()
            c = h.counts(); ok(fold(c) == fold(a), f'{wave}, {how}: {[(i, a[i], c[i]) for i in a if a[i] != c[i]]}'); q, t, rang = h.pull(-1); ok(rang and q == ([] if how == 'off' else [ASK]) and h.X.p_nightskept == a['NightsKept'] + 1 and not h.N.p_chosen, f'the next one after {how}: {q} {t}'); h.fast(); ok(h.H.p_castle.p_raidswon == a['RaidsWon'] + 1, 'the next one does not count'); h.clean(how); n += 1
    return f'{n} nights'


def off():
    "Switched off it asks nothing, but still knows afterwards who has been beaten; switched on again it asks at once."
    h = Home(27, many=4); h.s.want.update({'TM_MagicMenu': 5, SMALL: 5}); h.H.m_settings(); ok(not h.it.p_helps, 'the switch does nothing'); h.beat(5, 7); h.due(-1); q, t, rang = h.pull(-1); ok(rang and not q and not t, f'off: {q} {t}'); h.fast(); h.due(-1); h.H.m_settings(); ok(h.it.p_helps, 'not on again'); got = h.offers(); ok({5, 7} <= set(got or ()), f'on again: {got}'); ok(h.it.m_check() == 0, 'its own check complains'); h.s.sound('off and on'); return 'no box, and nothing forgotten'


def just_over():
    "The moment after a night he asked for, while the house is still counting, the chain waits; after any other night it rings as it does today."
    h = Home(29, many=4); h.ready(5, 6); h.pull(5); n = h.N
    while n.p_phase == 1: h.w.tick(.2)
    a = h.counts(); n.m_skin(False); [r.m_wipe() for r in n.p_raiders]; n.m_finish(); ok(h.H.p_sw.p_shut, 'the bolt is off at once'); q, t, rang = h.pull(-1); ok(not q and t == [SAY] and not rang, f'{q} {t} {rang}'); h.rest(); ok(fold(h.counts()) == fold(a), 'counted'); q, t, rang = h.pull(-1); ok(q == [ASK] and rang, f'{q} {t}')
    while n.p_phase == 1: h.w.tick(.2)
    n.m_skin(False); [r.m_wipe() for r in n.p_raiders]; n.m_finish(); q, t, rang = h.pull(-1); ok(not q and not t and rang, f'after an ordinary one: {q} {t} {rang}'); h.fast(); h.clean('just over'); return 'one line, and the next pull asks again'


def the_sill():
    "What is left on the sill on such a night isn't lost: the next new day finds it, whatever comes in between."
    h = Home(33, many=5); h.ready(5, 6); h.H.m_dawn(True); h.due(-1); h.pull(5)
    while h.N.p_phase == 1: h.w.tick(.2)
    h.C.p_tookone = True; h.fast(); d = h.H.p_dawns; ok(h.H.v_redwas, 'forgotten at once'); h.pull(6); h.fast(); ok(h.H.v_redwas and h.H.p_dawns == d, 'forgotten after the next one'); h.pull(-1); h.fast(); ok(h.H.p_dawns == d + 1 and h.H.p_stockfull and not h.H.v_redwas, 'the new day has not found it'); h.due(-1); h.pull(-1); h.fast(); ok(not h.H.p_stockfull, 'and it stays full for ever'); h.clean('the sill'); return 'kept until the next new day, and used once'


def used_up():
    "What he had asked the house for is put away again after such a night, though no new day comes with it: the same as after any other."
    seen = []
    for asked in (False, True):
        h = Home(39, many=6); h.ready(5, 6); h.H.m_dawn(True); h.s.run(3.); h.due(-1); d = h.H.p_dawns; look = lambda: {n for n, o in h.w.o.items() if isinstance(o, X.Ref) and not isinstance(o, X.Actor) and o.on}; a = look(); h.H.p_lidoffwell = True; h.C.p_latchup = True; h.C.p_ribbonon = 3; h.H.m_dress(); h.s.run(2.); b = look(); ok(a ^ b, 'nothing to be seen of it'); h.pull(6 if asked else -1); h.N.p_wave = 6; h.fast(); c = look(); ok(h.H.p_dawns == d + (not asked), 'a day'); ok(not (a ^ b) & (c ^ a), f'asked for {asked}: still as he had it: {sorted((a ^ b) & (c ^ a))[:5]}'); h.s.sound('used up'); h.clean('used up'); seen.append(sorted(a ^ b))
    ok(seen[0] == seen[1], ''); return ', '.join(seen[0])


def days():
    "Such a night brings a new day only when eight hours are over since the last one, like every coming home."
    h = Home(35, many=4); h.ready(5, 6); h.H.m_dawn(True); h.due(-1); d = h.H.p_dawns
    for _ in range(4): h.pull(5); h.fast(); ok(h.H.p_dawns == d, 'a day for a night he asked for')
    h.w.day += .34; h.due(-1); h.pull(5); h.fast(); ok(h.H.p_dawns == d + 1, f'no day after eight hours: {h.H.p_dawns - d}'); h.clean('days'); return 'four in one day, and a new one after eight hours'


def slowly():
    "The house is still counting the last night when the bolt comes off, and he answers the next box: each night keeps its own rule. And it says what it pays."
    from greenlet import getcurrent; got = []
    for first, second in ((5, -1), (-1, 5)):
        for slow in (0., 8.):
            h = Home(14, many=4); h.ready(5, 6, 7, 8); h.H.p_keys = 1; h.rest(); h.H.m_dawn(True); h.due(-1); h.s.run(2.); w = h.w; a = h.counts(); C = h.H.__class__; name = 'm_dress' if first >= 0 else 'm_nightover'; real = getattr(C, name); armed = [slow]
            def wait():
                if armed[0] and getcurrent() is not w.hub: armed[0] = 0.; g = getcurrent(); w.at(w.t + slow, g.switch); w.hub.switch()
            m = h.main; pay = m.p_wagesbox.form.items; w0 = pay.get(m.p_gold.form, 0); m.p_tries = 0; ok(h.pull(first)[2], 'no bell')
            setattr(C, name, (lambda s: (h.N.p_phase == 0 and wait(), real(s))[1]) if first >= 0 else (lambda s, x: (real(s, x), wait())[0]))
            try:
                h.s.until(lambda: h.N.p_phase != 1, 30.); h.s.run(8.); h.N.m_sendallhome(); h.s.until(lambda: h.N.p_phase == 0, 200.); h.s.until(lambda: not h.H.p_sw.p_shut, 20.); paid = pay.get(m.p_gold.form, 0) - w0; h.pull(second); h.s.run(slow + 1.); c = h.counts()
            finally: setattr(C, name, real)
            ok(c['Dawns'] - a['Dawns'] == (first < 0), f'{first} and then {second}, {slow} s late: {c["Dawns"] - a["Dawns"]} new days'); ok(paid == (75 if first >= 0 else 200), f'{first}: {paid} gold'); got.append(paid)
    h = Home(15); h.ready(5, 6); h.it.v_asking = True; h.w.load(); h.it.v_askedat = h.w.t + h.w.t0 - 1. if h.it.v_asking else -1.; h.s.run(1.); q, _, _ = h.pull(-2); ok(q == [ASK], f'a question that was lost in a load, and the chain hangs on it: {q}')
    a, b = [(h.w.notes.clear(), h.it.m_flip(), [t for _, t in h.w.notes], h.it.p_helps)[2:] for _ in range(2)]; ok(len(a[0]) == len(b[0]) == 1 and not a[1] and b[1] and a[0] != b[0], f'the switch says {a} {b}')
    return f'{len(got)} times one night on the heels of the other; asked for pays {got[0]}, unasked {got[-1]}'


def missing():
    "Without any one of the things it is given, and with none of them, the chain rings as it does today."
    h = Home(37, many=4); h.it.p_beaten = 15; h.C.v_camebits = 3; n = 0
    for gone in (['p_ask'], ['p_askmore'], ['p_knowng'], ['p_moreg'], ['p_h'], ['p_ask', 'p_askmore', 'p_knowng', 'p_moreg']):
        h.due(-1); keep = {k: getattr(h.it, k) for k in gone}; [setattr(h.it, k, None) for k in gone]; k = h.X.p_nightskept
        q, t, rang = h.pull(-1); ok(rang and not q and not t and h.X.p_nightskept == k + 1, f'without {gone}: {q} {t} {rang}'); [setattr(h.it, k, v) for k, v in keep.items()]; ok(not h.w.errors, f'without {gone}: {h.w.errors[:1]}'); h.fast(); n += 1
    return f'{n} times'


def a_life(a):
    "Sixty days of somebody who rings when he likes, for whom he likes, wins, loses, walks out, saves, sleeps and opens doors."
    seed, fuzz = a
    try:
        h = Home(seed, fuzz=fuzz, lag=.2 if fuzz else 0.); s, r = h.s, h.s.r; asked = whoever_ = no = 0; most = h.counts()
        for day in range(60):
            for _ in range(r.randrange(3)):
                h.at(); s.run(2.); c = h.counts(); h.s.want.pop(ASK, None); h.s.want.pop(MORE, None); seen = {}
                def pick(m, old=h.asked):
                    if m.name in (ASK, MORE): v = h.w.visible(m); seen[m.name] = b = r.choice(v); return b
                    return old(m)
                h.w.answer = pick; h.w.press('TM_BellRef'); s.run(1. if fuzz else 0.); h.w.answer = h.answer; rang = h.N.p_phase == 1; b = seen.get(ASK)
                if b is None and rang or b == 0: whoever_ += 1; ok(rang and not h.N.p_chosen, f'day {day}: whoever, and {h.N.p_phase}')
                elif seen.get(MORE, b) == (3 if MORE in seen else 5): no += 1; ok(not rang and h.counts() == c, f'day {day}: not tonight, and it rings')
                elif seen: asked += 1; ok(rang and h.N.p_chosen and h.N.p_wave == (WAVES[b - 1] if b < 4 else WAVES[3 + seen[MORE]]), f'day {day}: {seen}, {h.N.p_wave} comes')
                if not rang: continue
                mine, how = h.N.p_chosen, r.random()
                if how < .2:
                    while h.N.p_phase == 1: h.w.tick(.2)
                    s.run(r.uniform(1, 9)); h.w.load(); s.run(1.); h.fast() if h.N.p_phase == 2 else (s.until(lambda: h.N.p_phase == 0, 60.), h.rest(12.))   # nobody at all is soon gone
                elif how < .3: s.run(r.uniform(1, 12)); h.p.cell = h.w.away; h.w.moved(); s.run(3.); h.at(); s.run(9.)
                elif how < .4: h.play(Bot(h.w, .7, 'sneaky', True, day)); s.until(lambda: h.N.p_phase == 0, 60.); s.run(12.)
                else: h.fast()
                if mine: ok(fold(h.counts()) == fold(c) or h.H.p_dawns > c['Dawns'], f'day {day}: {[(k, c[k], v) for k, v in h.counts().items() if c[k] != v]}'); n = h.counts(); ok(all(n[k] == c[k] for k in ('NightsKept', 'OddSeen', 'Regulars', 'Kept', 'Came', 'RaidsWon', 'Keys', 'Knock')), f'day {day}: {n} {c}')
            if r.random() < .1: h.it.m_flip()
            if s.key(): i = next(i for i in range(6) if h.H.p_room[i] == 0); s.door(i)
            s.morning(r.choice((8., 14., 20.))); s.sound(f'day {day}'); [s.meet(i) for i in range(8) if s.me(i).p_here and r.random() < .5]; h.clean(f'day {day}')
            if r.random() < .15: h.w.load(); s.run(2.)
        return None, asked, whoever_, no, h.H.p_opened
    except AssertionError as e: return f'seed {seed}: {str(e)[:500]}', 0, 0, 0, 0
    except Exception: return f'seed {seed}: {traceback.format_exc()[-600:]}', 0, 0, 0, 0
def lives(n=8):
    "Whole lives with it."
    with mp.get_context('fork').Pool() as p: R = p.map(a_life, [(100 + i, .05 if i % 4 == 3 else 0.) for i in range(n)], chunksize=1)
    bad = [r[0] for r in R if r[0]]; ok(not bad, '; '.join(bad[:2])); ok(sum(r[1] for r in R) > 5 * n, f'hardly ever asked for anybody: {R}'); return f'{n} of sixty days: {sum(r[1] for r in R)} nights asked for, {sum(r[2] for r in R)} others, {sum(r[3] for r in R)} times not tonight'


def texts():
    "Names he has seen on them, buttons that fit, and one line."
    import re; R = {q['id']: q for q in X.SPEC['records']}; bad = []; names = {str(q['f'].get('Name')) for q in X.SPEC['records'] if q['t'] == 'Npc'}; M = [R[ASK]['f'], R[MORE]['f']]; B = [[b['Text'] for b in m['MenuButtons']] for m in M]; src = open('src/papyrus/TM_Choose.psc').read()
    for (n, t), known in zip(A.CREWS, (('Tomb Robber',), ('Grave Broker',), ('Hired Blade',), ('Tomb Robber', 'Hired Blade'), ('The Antiquarian',), ('Bailiff of the Pale',))): bad += [f'nobody is called {k}' for k in known if k not in names] + [f'{t} does not say {k}' for k in known if k.lower().split()[-1] not in t.lower()]
    if B != [['Whoever comes', *[t for _, t in A.CREWS[:3]], 'Somebody else...', 'Not tonight'], [*[t for _, t in A.CREWS[3:]], 'Not tonight']]: bad.append(f'buttons: {B}')
    for t in [m['Description'] for m in M] + sum(B, []) + re.findall(r'Notification\("(.*)"\)', src): bad += [f'{t}: {what}' for what, k in (('too long', len(t) > (120 if t == M[0]['Description'] else 80)), ('loud', '!' in t)) if k]
    if any(k in src for k in ('Utility.Wait', 'RegisterFor', 'AddItem', 'OnUpdate')): bad.append('something that waits, or runs by itself')
    got = [X.World(1).o[A.QUEST].sc('tm_choose').m_waveof(i) for i in range(6)]; bad += [f'the script means {got}'] if got != WAVES else []
    return bad, f'{len(M)} boxes of {len(B[0])} and {len(B[1])} buttons at most, the longest {max(len(x) for b in B for x in b)} letters'


def report():
    out = []
    for f in (who, not_before, natural, the_same_night, whoever, not_tonight, counts_for_nothing, the_turn, never_sooner, loads, twice, meanwhile, leaving, off, just_over, the_sill, used_up, days, slowly, missing, lives):
        try: t = f(); out.append((f'who comes: {f.__name__}', [], t))
        except AssertionError as e: out.append((f'who comes: {f.__name__}', [str(e)[:700]], ''))
        except Exception: out.append((f'who comes: {f.__name__}', [traceback.format_exc()[-900:]], ''))
    b, t = texts(); return out + [('who comes: texts', b, t)]


if __name__ == '__main__':
    import time
    if len(sys.argv) > 1:
        for n in sys.argv[1:]: t = time.time(); r = globals()[n](); print(n, r, f'{time.time() - t:.0f} s')
    else:
        for name, bad, line in report(): print('ok  ' if not bad else 'FAIL', name, '-', line); [print('    ', b) for b in bad]
