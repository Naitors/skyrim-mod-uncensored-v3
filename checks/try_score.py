"""A round of drills that counts: the best is kept, and a good one is worth something on the road. Every rule there is for it, tried in the simulator."""
import json, math, os, random, sys, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT + '/tools']; os.chdir(ROOT)
import world as X, house, annex, annex_score as A, annex_guard as G, annex_arms as AR, castle as C, try_guard as TG
from odds import ok
KIND = 100 * (1 + annex.quests().index(A.QUEST)); MARKS = [f'TM_ScoreMark{n}' for n in range(1, 11)]; OURS = ('The best so far', 'Your best is', 'Nothing on it yet', 'On. Your best', 'Off. A round', 'Your arm is warm'); SPELL = 'TM_ScoreWarm'


class Try:
    "Somebody living there with her in the house, and an account of what is on him: when it began and when it is over."
    def __init__(t, seed=5, down=True):
        t.w, t.s, t.g = TG.there(seed); t.s.g = t.g; t.q = t.w.o[A.QUEST].sc('tm_score'); t.p = t.s.p; t.on = {}; t.given = []; t.r = random.Random(seed); w = t.w; long = w.form(SPELL).rec['Effects'][0]['Data']['Duration']
        def cast(sp, who, at=None):
            w.casts.append((w.t, sp.name, at)); ok(who is not None and at is not None, f'{sp.name} cast by or at nobody')
            if sp.name == SPELL: ok(not t.warm(), 'a second one on top of the first'); t.on[SPELL] = w.day + long / 4320.; t.given.append((w.day, t.s.H.p_dawns, w.t))  # by the clock of the game: it runs down while he waits, too
        t.keep = X.Obj.m_cast; X.Obj.m_cast = cast; X.Actor.m_dispelspell = lambda a, f: t.on.pop(f.form.name, None) is not None
        if down: TG.move_in(t.s); TG.down(t.s); t.up()
    def __enter__(t): return t
    def __exit__(t, *a):
        X.Obj.m_cast = t.keep
        if 'm_dispelspell' in X.Actor.__dict__: del X.Actor.m_dispelspell
    def warm(t): return t.on.get(SPELL, -1) > t.w.day
    def told(t, n=0): return [x for _, x in t.w.notes[n:]]
    def ours(t, n=0): return [x for x in t.told(n) if x.startswith(OURS)]
    def chalk(t):  # what can be read there: None without a board, else how many strokes
        b = t.w.o['TM_ScoreBoard'].on; m = [i + 1 for i, n in enumerate(MARKS) if t.w.o[n].on]; ok(len(m) <= 1, f'two counts at once: {m}'); ok(b or not m, f'{m} strokes on no board'); return (m[0] if m else 0) if b else None
    def floor(t): t.p.cell = t.w.barrow; t.p.x, t.p.y, t.p.z = AR.CX, AR.CY, float(C.DECK)
    def hall(t): t.p.cell = t.w.barrow; t.p.x, t.p.y, t.p.z = -3000., 1500., 0.
    def up(t, days=0):
        "A morning on which she is at work upstairs, and he with her."
        for h in (9., 10., 11.) * 3:
            t.s.morning(h); t.floor(); t.s.run(12.)
            if t.s.body(G.WHO).on and t.s.me(G.WHO).p_place == 1: return
        ok(False, 'she is not up there')
    def wait(t, hours): t.w.day += hours / 24.; t.s.run(1.)
    def round(t, good, between=None):
        "Ten calls, of which he gets so many right. -> (what the module said, everything he was told, everything she said)."
        s, g, w = t.s, t.g, t.w; t.floor(); n, m = len(w.notes), len(w.said); g.m_drill(); ok(g.p_drilling == 10, f'she does not begin: {g.p_drilling}'); D = [w.o[f'TM_ArmsDummy{i}'] for i in range(3)] + [w.o[f'TM_ArmsTarget{i}'] for i in range(3)]; k = 0; left = 200.
        while g.p_drilling and left > 0:
            q = g.p_wanted
            if q >= 0:
                k += 1; i = q if k <= good else (q + 1) % 3 + q // 3 * 3; D[i].fire('onhit', t.p, None, None, False, False, False, False)
                if between: between(k)
            s.run(.5); left -= .5
        s.run(5.); return t.ours(n), [x for x in t.told(n) if not x.startswith('Steinvor:')], TG.words(s, m)
    def fine(t, when): ok(not t.w.errors, f'{when}: {t.w.errors[:1]}'); ok(t.q.m_check() == 0 and t.q.m_check() == 0, f'{when}: its own check complains')


def best():
    "Seven, then eight, then ten: what is kept, what is said, and what stands on the board."
    with Try() as t:
        q, s, w = t.q, t.s, t.w; ok(t.chalk() == 0, f'no empty board: {t.chalk()}'); n = len(w.notes); s.press(KIND); ok(t.told(n) == ['Nothing on it yet. It is waiting for the best round of ten.'], f'an empty board says {t.told(n)}'); ok(not t.given, 'something for nothing')
        o, told, said = t.round(7); ok(q.p_best == 7 and t.chalk() == 7 and len(o) == 1 and not t.given, f'seven: best {q.p_best}, strokes {t.chalk()}, told {o}, given {t.given}'); ok(told == ['7 of ten.'] + o, f'and besides: {told}')
        o, told, said = t.round(7); ok(told == ['7 of ten.'] and t.chalk() == 7, f'the same again, and he is told {told}'); o, told, said = t.round(3); ok(told == ['3 of ten.'] and q.p_best == 7 and t.chalk() == 7, f'a worse one: {told} {q.p_best}')
        n = len(w.notes); s.press(KIND); a = t.told(n); ok(len(a) == 1 and '7 of ten' in a[0] and 'today' in a[0], f'the board says {a}')
        o, told, said = t.round(8); ok(q.p_best == 8 and t.chalk() == 8 and len(o) == 1 and 'warm' in o[0] and len(t.given) == 1 and t.warm(), f'eight: {q.p_best} {t.chalk()} {o} {t.given}')
        n = len(w.notes); s.press(KIND); a = t.told(n); ok(len(a) == 1 and '8 of ten' in a[0] and "night's sleep" in a[0], f'the board says {a}')
        o, told, said = t.round(8); ok(told == ['8 of ten.'] and len(t.given) == 1, f'the same good one again: {told} {t.given}'); o, told, said = t.round(10); ok(q.p_best == 10 and t.chalk() == 10 and len(o) == 1 and 'warm' not in o[0] and len(t.given) == 1, f'ten: {q.p_best} {t.chalk()} {o} {t.given}')
        s.run(1300.); ok(not t.warm(), 'it never ends'); s.away(); s.home(); s.run(2.); ok(t.chalk() == 10, 'the next day nobody knows'); t.up(); o, told, said = t.round(9); ok(told == ['9 of ten.', 'Your arm is warm for the road.'] and len(t.given) == 2 and t.chalk() == 10, f'a good one the next morning, and no better: {told} {t.given}'); t.fine('five rounds'); s.sound('five rounds')
        return 'seven, seven, three, eight, eight, ten and nine: one line for each better one, no word more for any other, one count on the board'


def once_a_day():
    "Whatever he does with the clock: once to a day of the house's, once to a day of the calendar, never within eight hours, never two at a time."
    with Try(7) as t:
        q, s, w = t.q, t.s, t.w; w.day = math.floor(w.day) + 10 / 24.; q.m_scored(8); ok(len(t.given) == 1, 'nothing for the first'); again = lambda why: (q.m_scored(10), s.run(.2), ok(len(t.given) == 1, f'and again {why}'))
        again('at once'); t.wait(1); again('an hour later'); w.load(); s.run(2.); again('after a load'); ok(SPELL in t.on, 'a load takes it away'); s.H.m_dawn(True); again('because a night was kept'); t.wait(10); s.H.m_dawn(True); again('the same evening')
        w.day = math.floor(w.day) + 23.9 / 24.; t.wait(.3); ok(len(t.given) == 1, 'by itself'); w.day = t.given[0][0]; q.m_flip(); q.m_flip(); again('by switching it off and on')
        # late in the evening, and an hour on it is another day
        t.on.clear(); w.day = math.floor(w.day) + 1 + 23.5 / 24.; s.H.m_dawn(True); q.m_scored(9); ok(len(t.given) == 2, 'nothing the next day'); t.wait(1.); s.H.m_dawn(True); q.m_scored(9); ok(len(t.given) == 2, 'twice round midnight'); t.wait(6.); q.m_scored(9); ok(len(t.given) == 2, 'after seven hours'); t.wait(1.2); q.m_scored(9); ok(len(t.given) == 3, 'not after a night')
        # another day outside, and not yet one in the house: nobody has slept
        w.day = math.floor(w.day) + 1 + 20 / 24.; s.H.m_dawn(True); q.m_scored(9); ok(len(t.given) == 4, 'nothing in the evening'); t.wait(12.); q.m_scored(9); ok(len(t.given) == 4, 'before the house has had its morning'); s.H.m_dawn(True); q.m_scored(9); ok(len(t.given) == 5, 'and not after it')
        # somebody who does nothing else for forty days
        R = t.r; n0 = len(t.given); tried = 0
        for _ in range(400):
            k = R.random(); t.floor()
            if k < .35: t.wait(R.choice((.3, 1., 1., 2., 5.)))
            elif k < .5: w.load(); s.run(1.)
            elif k < .6: s.H.m_dawn(True)
            elif k < .65: s.away(); s.home()
            elif k < .7: q.m_flip(); q.m_flip()
            q.m_scored(R.choice((8, 9, 10))); tried += 1; s.run(R.uniform(.2, 40.))
        L = t.given; days = w.day - L[n0][0]; ok(len({math.floor(a) for a, _, _ in L}) == len(L), 'twice in one day of the calendar'); ok(len({d for _, d, _ in L}) == len(L), "twice in one of the house's days"); ok(min(b[0] - a[0] for a, b in zip(L, L[1:])) >= .333, 'twice within eight hours'); ok(len(L) - n0 <= days + 2, f'{len(L) - n0} in {days:.0f} days'); ok(len(L) - n0 > 5, f'only {len(L) - n0} in {days:.0f} days'); t.fine('forty days')
        return f'{tried} good rounds in {days:.0f} days, with waits, loads, nights and the switch between them: {len(L) - n0} counted, never two at once'


def off():
    "Switched off it was never there: the same round, word for word, with and without it. On again it still knows."
    def go(how, seed=9):
        with Try(seed) as t:
            if how: t.q.m_flip()
            t.s.run(.5)
            n = len(t.w.notes); t.w.rng.seed(4); out = [t.round(k)[1:] for k in (8, 5, 10)]; ok(not t.w.errors, str(t.w.errors[:1])); return out, t.chalk(), len(t.given), t.q.p_best, [x[1] for x in t.w.casts if x[1] == SPELL]
    with_, without = go(False), go(True); ok(without[1:] == (None, 0, 0, []), f'something of it is left: {without[1:]}'); strip = lambda L: [([x for x in a if not x.startswith(OURS)], b) for a, b in L]; ok(without[0] == strip(without[0]), 'it still talks'); ok(strip(with_[0]) == without[0], f'the drill itself is not the same: {strip(with_[0])} and {without[0]}')
    with Try(11) as t:
        q, s, w = t.q, t.s, t.w; t.round(9); ok(t.warm() and t.chalk() == 9, 'nothing to switch off'); n = len(w.notes); q.m_flip(); s.run(.3); ok(len(t.told(n)) == 1 and t.told(n)[0].startswith('Off.'), f'told {t.told(n)}'); ok(t.chalk() is None and not t.warm(), f'left behind: {t.chalk()} {t.on}'); ok(not s.hp(KIND), 'there is still something to press')
        for f in (q.m_dress, q.m_enter, q.m_leave, q.m_dawn, s.H.m_dress, lambda: q.m_tick(1.), lambda: q.m_scored(10), lambda: q.m_press(0, 0, None)): f(); s.run(.3); ok(t.chalk() is None and not t.on and len(t.told(n)) == 1, f'it comes back by itself: {t.chalk()} {t.told(n)}')
        s.away(); s.home(); w.load(); s.run(2.); ok(t.chalk() is None, 'and after a load'); t.up(); t.round(10); ok(q.p_best == 9 and t.chalk() is None and len(t.given) == 1, 'it counts in secret'); s.kept(6); s.run(4.); ok(t.chalk() is None, 'a night brings it back')
        n = len(w.notes); q.m_flip(); s.run(.3); ok(len(t.told(n)) == 1 and t.told(n)[0].startswith('On.') and t.chalk() == 9, f'on again: {t.told(n)} {t.chalk()}'); t.up(); t.round(8); ok(len(t.given) == 2 and q.p_best == 9, 'on again, and it does not work')
        # in the middle of a round
        t.up(); o, told, said = t.round(8, lambda k: k == 5 and q.m_flip()); ok(len(t.given) == 2 and t.chalk() is None and [x for x in told if ' of ten.' in x] == ['8 of ten.'], f'off in the middle: {told} {t.given}'); t.round(8, lambda k: k == 5 and q.m_flip()); ok(len(t.given) == 3, 'on in the middle'); q.m_flip(); q.m_flip(); t.round(10); ok(len(t.given) == 3, 'off and on is a second one'); t.fine('off and on')
        # and from the menu itself
        s.want.update({'TM_MagicMenu': 5, 'TM_HandyMenu': 2}); s.H.m_settings(); ok(not q.p_helps and t.chalk() is None, 'the menu means another one'); s.H.m_settings(); ok(q.p_helps and t.chalk() == 10, 'and back')
    return 'three rounds word for word as they were without it; nothing standing, nothing cast, nothing to press; the best is known when it is on again'


def raid():
    "The bell takes it from him before anybody comes, and nothing of it is up, said or given until the morning."
    with Try(13) as t:
        q, s, w = t.q, t.s, t.w; N = w.night; t.round(9); ok(t.warm(), 'nothing to take'); n = len(w.notes)
        def night(): t.p.x, t.p.y, t.p.z = -300., 1000., 0.; N.p_wave = 6; s.H.p_nights.m_begin(); s.H.m_bell()
        def morning(): s.main.m_nightwon(6); s.run(.5); N.p_phase = 0; s.run(8)
        night(); ok(not t.on, 'he goes into the raid with it'); N.p_phase = max(N.p_phase, 2); s.run(1.); ok(t.chalk() is None, 'the board is up on a night')
        for f in (q.m_dress, q.m_enter, s.H.m_dress, lambda: q.m_scored(10), lambda: w.load(), q.m_check, lambda: (q.m_flip(), q.m_flip())): f(); s.run(.6); ok(not t.on and t.chalk() is None, f'something of it comes up in the middle of a night: {t.on} {t.chalk()}')
        ok([x for x in t.ours(n) if not x.startswith(('On.', 'Off.'))] == [] and q.p_best == 9, f'it talks on a night: {t.ours(n)}'); morning(); s.run(4.); ok(t.chalk() == 9 and not t.warm(), f'in the morning: {t.chalk()} {t.on}'); ok(q.m_fresh() is False, 'the bell makes it fresh'); s.sound('the morning after')
        # as a night really begins: it looks round first, and only then comes the bell. Three in one sitting, with no load and no way out between them
        for k in range(3): n = len(w.said) + len(w.notes); t.p.x, t.p.y, t.p.z = -300., 1000., 0.; N.m_begin(6); s.run(1.); ok(t.chalk() is None, f'the board is up in raid {k + 1}'); N.p_phase = max(N.p_phase, 2); morning(); s.run(4.); ok(t.chalk() == 9, f'and gone after raid {k + 1}')
        s.sound('three nights in one sitting')
        # in the middle of a round
        t.up(); k0 = len(t.given); t.floor(); t.g.m_drill(); s.run(6.); night(); s.run(1.); N.p_phase = 2; s.run(6.); ok(t.g.p_drilling == 0 and len(t.given) == k0 and t.chalk() is None, 'the round goes on'); morning(); s.run(4.); ok(t.chalk() == 9, 'no board after it'); t.fine('two nights')
    # every raid there is begins at that bell: nothing else calls anybody
    src = open('src/papyrus/TM_Main.psc').read(); ok(src.count('h.Bell()') == 1 and 'Occasion()' in src, 'the bell has moved'); return 'gone at the bell, with a round going on or without; so nothing that was measured about any raid can be another number'


def between():
    "Loads and leavings in the middle, and days with nothing hit at all."
    with Try(17) as t:
        q, s, w = t.q, t.s, t.w; o, told, said = t.round(0); ok(not o and told == ['0 of ten.'] and t.chalk() == 0 and not t.given and q.p_best == 0, f'nothing hit, and it says {o}')
        o, told, said = t.round(8, lambda k: k == 5 and w.load()); ok(q.p_best >= 8 and t.chalk() == q.p_best and len(t.given) == 1, f'a load in the middle: {q.p_best} {t.chalk()} {t.given}'); left = t.on[SPELL]; w.load(); s.run(2.); ok(t.on.get(SPELL) == left and t.chalk() == q.p_best, 'a load afterward')
        t.up(); n = len(w.notes); b = q.p_best; k0 = len(t.given); t.floor(); t.g.m_drill(); s.run(7.); s.away(); s.run(20.); ok(not t.ours(n) and q.p_best == b and len(t.given) == k0, 'he left in the middle, and it counts'); s.home(); s.run(2.); ok(t.chalk() == b, 'and the board is gone')
        t.up(); t.floor(); t.g.m_drill(); s.run(7.); t.hall(); s.run(4.); ok(not t.ours(n), 'off the floor in the middle'); s.run(3.)
        t.up(); t.round(9); s.away(); s.run(30.); ok(t.warm(), 'it does not go out of the door with him, and that is what it is for'); s.run(1300.); ok(not t.warm(), 'it never ends'); t.fine('comings and goings'); return 'a load, a leaving, a step off the floor; nothing hit is nothing said'


def unseen():
    "The board is hung while he is not there to see it, and not before there is somebody to drill him."
    with Try(19, down=False) as t:
        q, s, w = t.q, t.s, t.w; TG.move_in(s, 3); q.m_dress(); q.m_enter(); s.run(1.); ok(t.chalk() is None, 'a board, and nobody who drills'); q.m_scored(10); s.run(.3); ok(t.chalk() is None, 'a board, and nobody who drills'); q.p_best = 0; q.p_warmdawn = -1; q.p_warmat = -9.; t.on.clear(); t.given.clear()
        t.floor(); k = s.me(G.WHO); k.p_here = True; [f() or s.run(.2) for f in (q.m_dress, q.m_enter, s.H.m_dress)]; ok(t.chalk() is None, 'it is hung before his eyes'); t.hall(); q.m_dress(); s.run(.2); ok(t.chalk() == 0, 'it never comes'); ok(not w.errors, str(w.errors[:1]))
    with Try(21) as t:  # he saw nothing of it until his first round was over
        q, s, w = t.q, t.s, t.w; [setattr(w.o[n], 'on', False) for n in MARKS + ['TM_ScoreBoard']]; q.m_enter(); s.run(.2); ok(t.chalk() is None, 'before his eyes'); t.round(6); ok(t.chalk() == 6, 'a best round, and nowhere to read it'); t.fine('the first round'); return 'not before she is there, not while he is on the floor; at the latest with his first round'


def missing():
    "None where something should be, numbers nobody can score, two counts at once."
    with Try(23) as t:
        q, s, w = t.q, t.s, t.w; full = {k: getattr(q, k) for k in ('p_guard', 'p_board', 'p_marks', 'p_warmth')}; pr = w.o['TM_ScoreBoard'].sc('tm_homepress'); E = lambda: [e for e in w.errors]
        for gone in [('p_guard',), ('p_board',), ('p_warmth',), ('p_guard', 'p_board', 'p_warmth')]:
            for k in gone: setattr(q, k, None)
            for f in (q.m_setup, q.m_dress, q.m_enter, lambda: q.m_scored(9), lambda: q.m_press(0, 0, pr), q.m_leave, q.m_bell, q.m_dawn, q.m_flip, q.m_flip, q.m_check): f(); s.run(.1)
            ok(not E(), f'{gone} missing: {E()[:1]}'); [setattr(q, k, full[k]) for k in full]; q.p_best = 0; q.p_warmdawn = -1; q.p_warmat = -9.; t.on.clear()
        q.p_marks = X._Arr([m if i % 3 else None for i, m in enumerate(full['p_marks'])]); [(setattr(q, 'p_best', 0), q.m_scored(k), s.run(.1)) for k in range(12)]; q.m_dress(); q.p_marks = full['p_marks']; ok(not E(), f'marks missing: {E()[:1]}'); q.m_enter(); q.m_dress()
        for k in (-3, 0, 11, 99): q.m_scored(k); s.run(.1); ok(0 <= q.p_best <= 10, f'{k} good ones, and his best is {q.p_best}')
        t.hall(); w.o[MARKS[2]].on = True; q.m_check(); s.run(.2); ok(t.chalk() == 10, 'two counts stay'); w.o[MARKS[9]].on = False; q.m_enter(); s.run(.2); ok(t.chalk() == 10, 'a lost count stays lost'); q.m_flip(); w.o['TM_ScoreBoard'].on = True; q.m_check(); s.run(.2); ok(t.chalk() is None, 'a board that should not be'); q.m_flip(); t.fine('afterward')
        return 'without her, the board, the spell or some of the strokes; minus three and ninety-nine of ten'


def looks():
    "Small, cheap, legible from three meters, and nobody else's place."
    import annex_score_props as P, layout as L; bad = []; i = json.load(open('build/props.json')); r = {q['id']: q for q in L.REFS if q['id']}; b = r['TM_ScoreBoard']; M = [i[f'scoremark{n}']['tris'] for n in range(1, 11)]; import view
    draws = [len(view.mesh(f'build/meshes/tallowmound/tm_{p}.nif')[2]) for p in ['scoreboard'] + [f'scoremark{n}' for n in range(1, 11)]]; tris = i['scoreboard']['tris'] + max(M)
    if draws != [1] * 11: bad.append(f'draw calls {draws}')
    if tris > 1500: bad.append(f'{tris} triangles')
    if sorted(M) != M or len(set(M)) != 10: bad.append(f'strokes: {M}')
    S = P.strokes(); w = 2 * .8; far = 210.; deg = math.degrees(w / far); gap = min(abs((a[0] + b_[0]) / 2 - (c[0] + d[0]) / 2) for (a, b_), (c, d) in zip(S[:3] + S[5:8], S[1:4] + S[6:9])); 
    if deg < .35 or gap < 2 * w: bad.append(f'a stroke is {deg:.2f} degrees wide from three meters, and the next one {gap:.1f} away')
    if any(abs(x) > P.W / 2 - 2 or abs(z) > P.H / 2 - 2 for s in S for x, z in s): bad.append('chalk on the frame')
    if not (AR.W < b['x'] - 23 and AR.S < b['y'] < AR.S + 8 and 75 < (b['z'] - AR.Z + i['scoreboard']['lo'][2]) * 1.428 < 150): bad.append('it hangs nowhere, or too high for a hand from a chair')
    if any(q['id'] != 'TM_ScoreBoard' and not q['id'].startswith('TM_ScoreMark') and abs(q['x'] - b['x']) < 40 and abs(q['y'] - b['y']) < 30 and abs(q['z'] - b['z']) < 60 for q in r.values()): bad.append('in front of something else')
    if math.dist((b['x'], b['y']), (AR.MARK[0], AR.S + 28)) > 105: bad.append('out of reach from the bench')
    import glow, castle_view as CV, numpy as np; p = np.array([b[k] for k in 'xyz'], float)
    for st in (2, 3):
        if not any(np.linalg.norm(p - l['p']) < .8 * l['r'] for l in glow.lights() if l['sw'] in CV.state(st, True, rs=st)): bad.append(f'stage {st}: no light reaches the board')
    e = {q['id']: q['f'] for q in X.SPEC['records']}; sp, fx = e[SPELL], e['TM_FxScoreWarm']; d = sp['Effects'][0]['Data']
    if len(sp['Effects']) != 1 or not 0 < d['Magnitude'] <= .05 or not 0 < d['Duration'] < 8 * 180 or sp['Type'] != 'Spell' or sp['CastType'] != 'FireAndForget' or fx['MagicSkill'] != 'None' or fx['SkillUsageMultiplier'] or 'Recover' not in fx['Flags']: bad.append(f'no small thing that ends by itself: {d} {fx["Flags"]}')
    if any(k in open('src/papyrus/TM_Score.psc').read() for k in ('AddItem', 'AdvanceSkill', 'IncrementSkill', 'ModActorValue', 'Utility.Wait', 'RegisterFor')): bad.append('gold, a skill, or something that runs by itself')
    import re; T = [x.replace('" + Best + "', '10').replace('" + Enough + "', '8') for x in re.findall(r'Notification\("(.*)"\)', open('src/papyrus/TM_Score.psc').read())]; bad += [f'too long to be read ({len(x)}): {x}' for x in T if len(x) > 80 or '!' in x]
    return bad, f'board and strokes together {tris} triangles in two draw calls at the most, in that room only; a stroke is {deg:.1f} degrees wide from three meters; a twentieth, for {d["Duration"] / 60:.0f} minutes'


def report():
    out = []
    for f in (best, once_a_day, off, raid, between, unseen, missing):
        try: t = f(); out.append((f'the score: {f.__name__}', [], t))
        except AssertionError as e: out.append((f'the score: {f.__name__}', [str(e)[:600]], ''))
        except Exception: out.append((f'the score: {f.__name__}', [traceback.format_exc()[-700:]], ''))
    b, t = looks(); return out + [('the score: looks', b, t)]


if __name__ == '__main__':
    for name, bad, line in report(): print('ok  ' if not bad else 'FAIL', name, '-', line); [print('    ', b) for b in bad]
