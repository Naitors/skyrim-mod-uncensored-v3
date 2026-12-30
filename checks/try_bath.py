"""The bathhouse: can he walk into both waters and out again, is the ice whole at the first stage, where do the three on the edge sit; and the two small kindnesses,
which come after a rest, one at a time, once for each time in the water, and never on a night, in a fight, on the ice or in passing."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import numpy as np
import castle as C, annex_bath as B
from solid import L, World
from house import full, ok
SOAK, DIP = (-2385., -930., -84.), (-2741., -1310., -61.)  # standing in the one, in the other
DRY = (-2700., -840., 0.); BOX = -2900, -2080, -1460, -500


def stands(stage):
    "What is there to stand on in this one room, and what of it can be walked to from its door."
    import walk
    has = lambda r: not r.get('sw') or r['sw'].rstrip('_') == 'house' or r['sw'][0] in 's' and str(stage) in r['sw'][1:]
    w = World(on=lambda r: 'x' in r and BOX[0] < r['x'] < BOX[1] and BOX[2] < r['y'] < BOX[3] and has(r)); f = walk.floors(w, *BOX); return w, *walk.spread(f, [(-2652, -600, 0)])
def water():
    bad = []; line = []; near = lambda P, q, d: np.abs(P[:, :2] - q[:2]).max(1) < d
    for stage in range(4):
        w, P, on = stands(stage); W = P[on]; n = []
        for name, r, mid in (('hot spring', C.POOL, SOAK), ('plunge pool', C.PLUNGE, DIP)):
            i = (W[:, 0] > r[0]) & (W[:, 0] < r[1]) & (W[:, 1] > r[2]) & (W[:, 1] < r[3]); z = W[i, 2]; n.append(int(i.sum()))
            if stage == 0:
                if not len(z) or z.min() < -1.5: bad.append(f'the {name} is frozen, but there is a way into it: {z.min() if len(z) else "nothing"}')
                X, Y = np.meshgrid(np.arange(r[0] + 6, r[1], 9.), np.arange(r[2] + 6, r[3], 9.)); d, _ = w.cast(np.c_[X.ravel(), Y.ravel(), np.full(X.size, 60.)], np.tile([0, 0, -1.], (X.size, 1)))
                if (d > 62).any(): bad.append(f'there are {int((d > 62).sum())} holes in the ice of the {name}')
            else:
                deep = z.min() if len(z) else 0; at = near(W, np.array(mid), 24) & (W[:, 2] < -55)
                if not at.any(): bad.append(f'stage {stage}: he cannot walk to the middle of the {name}; the deepest he gets is {deep:.0f}')
                if deep < -125: bad.append(f'stage {stage}: the {name} is over his head')
        line.append(n)
    return bad, f'places to put a foot in the hot and in the cold water at the four stages: {line}'
def edge():
    S = [next(r for r in L.REFS if r['id'] == f'TM_BathSit{i}') for i in range(3)]; bad = [f'{a["id"]} and {b["id"]} are too close' for i, a in enumerate(S) for b in S[:i] if math.dist((a['x'], a['y']), (b['x'], b['y'])) < 110]
    for s in S:
        h = math.radians(s['h']); x, y = s['x'] + 45 * math.sin(h), s['y'] + 45 * math.cos(h); r = C.POOL
        if not (r[0] < x < r[1] and r[2] < y < r[3]): bad.append(f"{s['id']} doesn't look at the water")
        if B.STAIR[0] - 30 < s['x'] < B.STAIR[1] + 30 and s['y'] > r[3] - 20: bad.append(f"{s['id']} sits on the steps")
    return bad, 'three places at the edge, apart from each other and off the steps'
def rest():
    "Everything the script promises."
    w, s = full(5); H = s.H; q = w.o[B.QUEST].sc('tm_bath'); p = s.p; W, K = w.form('TM_BathWarm'), w.form('TM_BathCold'); have = {}; was = type(p).__dict__.get('m_dispelspell')
    def cast(sp, who, at=None): have[sp.name] = (w.t, have.get(sp.name, (0, 0))[1] + 1); w.casts.append((w.t, sp.name, at))
    Obj, Actor = type(W), type(p); old = Obj.m_cast; Obj.m_cast = cast; Actor.m_dispelspell = lambda a, f: have.pop(f.form.name, None) is not None
    told = lambda: [n for _, n in w.notes if n.startswith(('Warm to the bone', 'Cold, and'))]
    def be(at, t=0.): p.cell = w.barrow; p.x, p.y, p.z = at; s.run(t)
    def splashes(): return sum(n == 'TM_SM_BathStep' for _, n, _ in w.heard)
    try:
        c = H.p_castle; c.p_stage = 2; c.m_put(True); be(DRY, 4.); ok(not have and not told(), 'he has had it before he was in'); ok(splashes() == 0, 'a splash with nobody in the water')
        be(SOAK, 3.); ok(splashes() == 1, f'{splashes()} splashes for one step in'); be(DRY, 12.); ok(not have, 'for passing through')
        be(SOAK, 5.); ok(not have, 'too soon'); s.run(8.); ok(set(have) == {'TM_BathWarm'} and len(told()) == 1, f'after a good rest: {have} {told()}'); s.run(60.); ok(have['TM_BathWarm'][1] == 1 and len(told()) == 1, 'over and over while he sits')
        be(DRY, 3.); be(SOAK, 14.); ok(have['TM_BathWarm'][1] == 1 and len(told()) == 2, f'the second time it stacks, or does not come: {have}')
        be(DIP, 14.); ok(set(have) == {'TM_BathCold'}, f'the cold one does not take the place of the warm one: {have}'); be(DRY, 3.); be(SOAK, 14.); ok(set(have) == {'TM_BathWarm'}, f'nor the other way about: {have}')
        for x in (W, K):
            e = x.rec['Effects']; ok(all(0 < v['Data']['Duration'] <= 600 and v['Data']['Magnitude'] <= 25 for v in e), f'{x.name} is no small thing, or never ends'); ok(x.rec['Type'] == 'Spell' and x.rec['CastType'] == 'FireAndForget', f'{x.name} stays for ever')
        # never in a fight; the rest begins again after it
        be(DRY, 3.); have.clear(); foe = w.make(Obj('draugr', 'Npc'), p, actor=True); foe.cell = None; p.foe = foe; be(SOAK, 14.); ok(not have, 'in the middle of a fight'); p.foe = None; s.run(5.); ok(not have, 'the fight counted as rest'); s.run(6.); ok('TM_BathWarm' in have, 'nothing after the fight')
        # sitting down in it with a press
        be(DRY, 3.); have.clear(); used = []; ch = w.o['TM_BathChair']; keep = type(ch).m_activate; type(ch).m_activate = lambda r, who, only=False: used.append(r.name if hasattr(r, 'name') else r) or keep(r, who, only)
        try: q.m_press(1, 0, w.o['TM_BathTowel'].sc('tm_homepress')); s.run(.5)
        finally: type(ch).m_activate = keep
        ok(len(used) == 1, 'the towel leads nowhere'); be((ch.x, ch.y, ch.z), 14.); ok('TM_BathWarm' in have, 'nothing for him who sits'); ok(C.POOL[0] < ch.x < C.POOL[1] and C.POOL[2] < ch.y < C.POOL[3] and ch.z < -30, 'the bench is not in the water')
        # frozen
        be(DRY, 3.); have.clear(); c.p_stage = 0; c.m_put(True); be(SOAK, 14.); be(DIP, 14.); ok(not have, 'out of the ice'); c.p_stage = 2; c.m_put(True)
        # the bell
        be(DRY, 3.); be(SOAK, 5.); n = splashes(); H.m_bell(); w.night.p_phase = 1; s.run(20.); ok(not have and splashes() == n, 'on a night'); ok(q.form.timer is None, 'it goes on listening on a night'); w.night.p_phase = 0
        ok(q.m_check() == 0, 'its own check complains')
    finally:
        Obj.m_cast = old
        if was is None: del Actor.m_dispelspell
        else: Actor.m_dispelspell = was
    return [], 'a rest in the hot and in the cold water, passing through, a fight, the ice, the bell, a press on the towel'

# ---- paste from here into checks/try_bath.py, after rest()
def middle():
    "In and out of the water, and in the middle of a rest a load, a journey, a wait, a sleep, a bell: the kindness is there at most once, only after a whole rest, and it ends."
    import random
    w, s = full(6); H = s.H; q = w.o[B.QUEST].sc('tm_bath'); p = s.p; R = random.Random(6); on_ = []; most = [0]; given = [0]; LAST = {n: max(v['Data']['Duration'] for v in w.form(n).rec['Effects']) for n in ('TM_BathWarm', 'TM_BathCold')}
    def now(): return [n for n, t in on_ if t > w.t]
    def cast(sp, who, at=None):
        w.casts.append((w.t, sp.name, at))
        if sp.name in LAST: on_.append((sp.name, w.t + LAST[sp.name])); given[0] += 1; most[0] = max(most[0], len(now()))
    def dispel(a, f): had = f.form.name in now(); on_[:] = [x for x in on_ if x[0] != f.form.name]; return had
    Obj, Actor = type(w.form('TM_BathWarm')), type(p); old, was = Obj.m_cast, Actor.__dict__.get('m_dispelspell'); Obj.m_cast = cast; Actor.m_dispelspell = dispel
    def be(at, t=0.): p.cell = w.barrow; p.x, p.y, p.z = at; s.run(t)
    def sleep(h): [f.fire('onsleepstart', w.day, w.day + h / 24.) for f in list(w.sleepers)]; w.day += h / 24.; [f.fire('onsleepstop', False) for f in list(w.sleepers)]
    def bell(): H.m_bell(); w.night.p_phase = 1; s.run(3.); w.night.p_phase = 0; be(DRY, 9.)
    def slow(f):  # the same, with the scripts out of breath
        def g():
            w.fuzz = .8
            try: f()
            finally: w.fuzz = 0.
        return g
    ways = {'a load': (lambda: w.load(), True), 'two loads': (lambda: (w.load(), w.tick(.02), w.load()), True), 'a journey': (lambda: (s.away(), s.home()), True), 'a load far away': (lambda: (s.away(), w.load(), s.run(2.), s.home()), True), 'one step out': (lambda: be(DRY, 1.), True),
            'the other water': (lambda: be(DIP, 1.) if at is SOAK else be(SOAK, 1.), True), 'a bell': (bell, True), 'a wait': (lambda: w.pass_(3), False), 'a sleep': (lambda: sleep(8), False)}
    try:
        H.p_castle.p_stage = 2; H.p_castle.m_put(True); n = 0
        for at, name in ((SOAK, 'TM_BathWarm'), (DIP, 'TM_BathCold')):
            for way, (do, anew) in [*ways.items(), *((k + ', slowly', (slow(f), a)) for k, (f, a) in ways.items())]:
                be(DRY, 4.); on_.clear(); k = given[0]; be(at, 6.); ok(given[0] == k, f'{name}: after six seconds'); do(); ok(given[0] == k, f'{name}: {way} gives it to him'); be(at, 1. if anew else 0.)
                if anew: s.run(5.); ok(given[0] == k, f'{name}: {way}: the rest before it counted')
                s.run(12.); ok(now() == [name] and given[0] == k + 1, f'{name}: {way} in the middle of a rest: {now()}, given {given[0] - k} times')
                # and once more, when he has had it already
                do(); be(at, 14.); ok(now() == [name] and given[0] - k == 1 + anew, f'{name}: {way} afterwards: {now()}, given {given[0] - k} times'); s.run(60.); ok(given[0] - k == 1 + anew, f'{name}: {way}: over and over while he sits'); n += 1
                be(DRY, 20.); on_[:] = [(a, b - LAST[name]) for a, b in on_]; s.run(1.); ok(not now() and given[0] - k == 1 + anew, f'{name}: {way}: it never ends: {now()}')
        # anything in any order
        for i in range(400):
            r = R.random(); at = R.choice((SOAK, DIP)); p.cell is w.barrow or s.home()
            if r < .7: be(R.choice((SOAK, DIP, DRY)), R.choice((.5, 2., 5., 9., 14.)))
            else: R.choice(list(ways.values()))[0]()
            ok(len(now()) < 2, f'both at once: {now()}')
        ok(most[0] == 1, f'{most[0]} at a time'); s.home(); be(DRY, max(LAST.values()) + 2.); ok(not now(), f'and in the end he still has {now()}'); ok(q.form.timer is not None or not q.v_near, 'it says it is listening, and is not')
        k = given[0]; be(SOAK, 12.); ok(given[0] == k + 1 and now() == ['TM_BathWarm'], 'after all that the water gives nothing'); ok(q.m_check() == 0 and not w.errors, w.errors)
    finally:
        Obj.m_cast = old
        if was is None: del Actor.m_dispelspell
        else: Actor.m_dispelspell = was
    return [], f'{n} times something came in the middle of a rest, and 400 things in any order; given {given[0]} times, never two at a time'
# ---- to here


def report():
    out = []
    for n, f in (('the water', water), ('the edge', edge), ('a rest', rest), ('the middle of a rest', middle)):
        try: bad, t = f()
        except AssertionError as e: bad, t = [str(e)], ''
        out.append((f'bath: {n}', bad, t))
    return out
if __name__ == '__main__':
    import time; t = time.time(); [print('ok  ' if not b else 'FAIL', n, b, t_) for n, b, t_ in report()]; print(round(time.time() - t), 's')
