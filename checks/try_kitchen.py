"""The kitchen, tried out: what works on the first day, every bake through everything that can happen to it, the meals by the hour, and the room itself."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT + '/tools', HERE]; os.chdir(ROOT)
import numpy as np
import house, world as X, annex, annex_kitchen as A, annex_kitchen_props as KP, layout as L, house_layout as HL, castle as C, dress
from odds import ok
KIND = 100 * (1 + [m.__name__[6:] for m in annex.each() if hasattr(m, 'QUEST')].index('kitchen')); OVEN, PLATE, BAKE = KIND + 1, KIND + 2, KIND + 3
FK = json.load(open('build/fk.json')); HOUR = 1 / 24.
# what the game itself asks for these, as far as anybody here remembers: nobody has the game to look it up
WORTH = {'Wheat': 5, 'SaltPile': 2, 'BirdEgg03': 2, 'FoodHoney': 2, 'FoodApple': 3, 'FoodPotato': 1, 'FoodBread01A': 2, 'FoodSweetroll': 2, 'FoodPie': 5, 'FoodHoneyNutTreat': 2, 'FoodPotatoesBaked': 2}
FAR = (-1620., 1640.)            # in the kitchen, by the pantry, where the long table is out of sight; and other places he goes
PLACES = [FAR, (-1700., 1960.), (-2700., 1560.), (-2400., 1842.), (-3930., 1400.), (-1914., 1650.), (-300., 1000.), (-2580., 2000.), (-1824., 1000.)]
def form(w, t): k, n = t.split('/'); m, i = FK[k][n]; return w.form(f'fk:{i:06X}:{m}')
def script(w): return w.o['TM_KitchenQuest'].sc('tm_kitchen')
def start(seed=1, stage=2, old=False):
    "Somebody home. old: the one who lays the old breakfast is there as well."
    w, s = house.full(seed); s.H.p_castle.p_stage = stage; [setattr(q, 'p_settled', True) for q in s.folk.p_people]  # whoever is still unpacking doesn't cook
    if not old: s.me(1).p_here = False
    s.H.m_dress(); s.run(.5); return w, s, script(w)
def go(s, p): s.p.cell = s.w.barrow; g = X.FLOOR.snap(*p); s.p.x, s.p.y = X.FLOOR.x0 + (g[0] + .5) * X.G, X.FLOOR.y0 + (g[1] + .5) * X.G; s.p.z = 0.
def clock(s, h, day=None): s.w.day = (math.floor(s.w.day) if day is None else day) + h / 24.
def on(w, what): return [i for i in range(10) if f'{what}{i}' in w.o and w.o[f'{what}{i}'].on]
def due(h): return 1 if 7 <= h < 9 else 2 if 12 <= h < 14 else 3 if 18 <= h < 21 else 0
def served(h): return due(h) if due(h) and due(h - 1) == due(h) else 0
def sees(s): return any(X.FLOOR.los(s.p.x, s.p.y, x, y) for x, y in [(A.LONG[0], A.LONG[1] + d) for d in (-100, 0, 100)] + [(s.w.o[f'TM_{q}'].x, s.w.o[f'TM_{q}'].y) for q in ('HeadSeat', 'Seat0', 'Seat1')])


def day_one():
    w = house.new(5); s = house.Life(w, 5); s.open(); K = script(w); ok(s.H.p_castle.p_stage == 0, 'the hall is not in ruins on the first day')
    for i in ('TM_KitchenPot', 'TM_ChestFood', 'TM_FollowerBed0', 'TM_FollowerBed1', 'TM_Oven', 'TM_Recipes'): ok(w.o[i].on, f'{i} is not there on the first day')
    go(s, (-2400., 1842.)); s.run(30); ok(w.o['TM_KitchenEmbers'].on and w.o['TM_KitchenLight0'].on, 'no fire under the pot when he comes through the hall')
    for i in ('TM_KitchenPot', 'TM_ChestFood', 'TM_FollowerBed0', 'TM_FollowerBed1', 'TM_CookSpot0', 'TM_CookSpot1', 'TM_Oven', 'TM_Recipes', 'TM_Pull6'):
        r = w.o[i]; g = X.FLOOR.snap(r.x, r.y); ok(g and math.hypot(X.FLOOR.x0 + (g[0] + .5) * X.G - r.x, X.FLOOR.y0 + (g[1] + .5) * X.G - r.y) < 130, f'nobody can stand near {i}'); ok(X.FLOOR.dist(-2400, 2104, r.x, r.y) < 2500, f'nobody can walk to {i}')
    n = len(w.notes); s.at('TM_Oven'); s.w.press('TM_Oven'); s.run(.5); ok(K.p_baking == -1 and len(w.notes) == n + 1 and 'snow' in str(w.notes[-1]), 'the oven bakes with snow in it'); ok(not w.errors, w.errors); return 'pot, chest and both beds on the first day'


def bakes():
    tried = 0; ways = {'waiting': lambda s: None, 'a load': lambda s: s.w.load(), 'a raid': lambda s: s.kept(), 'going away': lambda s: (s.away(), s.run(3), s.home()), 'a night away': lambda s: s.morning(9.), 'sleeping': lambda s: setattr(s.w, 'day', s.w.day + .4), 'pressing again': lambda s: [s.press(OVEN) for _ in range(3)],
                       'everything at once': lambda s: (s.w.load(), s.kept(), s.w.load(), s.away(), s.w.load(), s.home())}
    for i, (name, button, need, (what, many)) in enumerate(A.BAKES):
        ok(len(button) <= 44 and all(str(n) in button for _, n, _ in need), f'the button "{button}" does not say what goes in'); worth = sum(WORTH[t.split('/')[1]] * n for t, n, _ in need); ok(worth >= WORTH[what.split('/')[1]] * many, f'{name}: {worth} in, {WORTH[what.split("/")[1]] * many} out')
        for k, (way, do) in enumerate(ways.items()):
            w, s, K = start(i * 10 + k); I = s.p.items; out = form(w, what); F = [form(w, t) for t, *_ in need]; s.want['TM_OvenMenu'] = i; [I.pop(f, None) for f in {*F, out}]
            # with nothing, and with one thing missing at a time
            for miss in [None, *range(len(need))]:
                for j, (t, n, _) in enumerate(need): I[F[j]] = 0 if miss is None else n - (j == miss)
                n0 = len(w.notes); had = dict(I); s.press(OVEN); said = str(w.notes[-1]) if len(w.notes) > n0 else ''
                ok(K.p_baking == -1 and all(I.get(f, 0) == had.get(f, 0) for f in F), f'{name}: baked without {need}'); [ok((word in said) == (miss is None or j == miss), f'{name}, {miss} missing: "{said}"') for j, (*_, word) in enumerate(need)]
            for j, (t, n, _) in enumerate(need): I[F[j]] = n + 2
            before = dict(I); s.press(OVEN); ok(K.p_baking == i, f'{name}: nothing went in'); ok(all(I.get(f, 0) == before[f] - n for f, (_, n, _) in zip(F, need)) and all(I.get(f, 0) == q for f, q in before.items() if f not in F), f'{name}: did not take exactly what it says'); after = dict(I)
            s.run(3); ok(not K.p_done and not on(w, 'TM_Bake'), f'{name}: done at once'); do(s); s.run(1); go(s, (-2700., 1560.)); s.run(3)
            if not K.p_done: w.day += 1.05 * HOUR; s.run(4)
            ok(K.p_done and K.p_baking == i, f'{name}: {way}: lost'); ok(on(w, 'TM_Bake') == [i], f'{name}: {way}: {on(w, "TM_Bake")} on the sill')
            w.load(); s.run(2); ok(on(w, 'TM_Bake') == [i], f'{name}: {way}: gone from the sill after a load'); s.press(OVEN); ok(K.p_baking == i and all(I.get(f, 0) == after.get(f, 0) for f in F), f'{name}: a second went in on top of it')
            s.press(BAKE, i); ok(I.get(out, 0) == after.get(out, 0) + many, f'{name}: {way}: {I.get(out, 0) - after.get(out, 0)} came out, not {many}'); w.press(f'TM_Bake{i}'); s.run(1); ok(I.get(out, 0) == after.get(out, 0) + many and K.p_baking == -1 and not on(w, 'TM_Bake'), f'{name}: {way}: twice'); w.load(); s.run(5); ok(not on(w, 'TM_Bake'), f'{name}: it came back')
            ok(not w.errors, w.errors); ok(not K.m_check(), 'the self-check is not content'); tried += 1
    # closing the menu, and watching the sill
    w, s, K = start(77); s.want['TM_OvenMenu'] = len(A.BAKES); s.press(OVEN); ok(K.p_baking == -1, 'he said nothing today'); s.want['TM_OvenMenu'] = 0; [s.p.items.__setitem__(form(w, t), n) for t, n, _ in A.BAKES[0][2]]; s.press(OVEN); w.day += 1.1 * HOUR; s.at('TM_Oven'); s.run(5); ok(not on(w, 'TM_Bake'), 'it appeared on the sill before his eyes'); s.press(OVEN); ok(on(w, 'TM_Bake') == [0], 'he opens the door and nothing comes out'); return f'{len(A.BAKES)} bakes, each {len(ways)} ways ({tried} in all)'


def hours():
    w, s, K = start(3); n = 0; I = s.p.items; plates = [form(w, p) for _, p in A.MEALS]
    for d in range(2):
        for q in range(0, 96):
            h = q / 4 + .1; clock(s, h, math.floor(w.day) if q else math.floor(w.day) + 1); go(s, FAR if q % 3 else (-300., 1000.)); s.run(3); seen = sees(s); ok(not seen, f'he stands where he sees the table: {s.p.x}, {s.p.y}')
            ok(K.p_meal == due(h), f'at {h} it is meal {K.p_meal}'); ok(bool(K.m_cooking()) == (due(h) and not served(h)), f'at {h} cooking is {K.m_cooking()}'); ok(w.o['TM_PotSteam'].on == bool(K.m_cooking()), f'the steam at {h}'); ok(on(w, 'TM_Meal') == ([served(h)] if served(h) else []), f'at {h} on the table: {on(w, "TM_Meal")}'); n += 1
            if served(h):
                m = served(h) - 1; a = I.get(plates[m], 0); first = q % 4 == 0 and served(h - .25) == 0; s.at(f'TM_Meal{m + 1}', 50); w.press(f'TM_Meal{m + 1}'); s.run(.4); w.press(f'TM_Meal{m + 1}'); s.run(.4); w.load(); s.run(1); w.press(f'TM_Meal{m + 1}'); s.run(.4); ok(I.get(plates[m], 0) - a == (1 if first else 0), f'{I.get(plates[m], 0) - a} plates at {h}')
    # he watches: nothing comes, nothing goes
    for a, b in ((7.5, 8.5), (8.5, 9.5), (12.5, 13.5), (13.5, 14.5), (18.5, 19.5), (20.5, 21.5)):
        clock(s, a); go(s, FAR); s.run(3); was = on(w, 'TM_Meal'); s.at('TM_HeadSeat', 0); creep(s, b - a); ok(on(w, 'TM_Meal') == was, f'from {a} to {b} it changed before his eyes'); go(s, FAR); s.run(3); ok(on(w, 'TM_Meal') == ([served(b)] if served(b) else []), f'and not behind his back, {b}')
    # wandering about, an hour like any other: whatever changes, he is not where he could see it
    was = K.p_out; changes = 0
    for q in range(400):
        clock(s, (q * .37) % 24, 200 + q * .37 // 24); go(s, PLACES[s.r.randrange(len(PLACES))]); s.look('TM_Meal1'); s.run(2.4); ok(len(on(w, 'TM_Meal')) < 2, 'two meals at once')
        if K.p_out != was: changes += 1; ok(not sees(s) or math.hypot(s.p.x - A.LONG[0], s.p.y - A.LONG[1]) > 3600, f'{was} became {K.p_out} while he stood at {s.p.x:.0f}, {s.p.y:.0f}'); was = K.p_out
    ok(changes > 20, f'only {changes} changes'); ok(not w.errors, w.errors); return f'{n} quarter hours, {changes} changes behind his back'


# ---- paste from here into checks/try_kitchen.py, after hours()
def creep(s, hours, turn=None):
    "Time as it passes when he does not wait: nobody's clock ever jumps by more than twenty minutes between two looks of the script."
    for i in range(int(round(hours / .3))): s.w.day += .3 * HOUR; turn and turn(i); s.run(2.4)
def around(near=560, far=1500):
    "Places to stand from which the long table is in plain view: close to it, and across the hall."
    out = []; T = [(A.LONG[0] + x, A.LONG[1] + y) for x, y in KP.AT]
    for j in range(0, X.FLOOR.ny, 5):
        for i in range(0, X.FLOOR.nx, 5):
            if not X.FLOOR.ok[j, i]: continue
            x, y = X.FLOOR.x0 + (i + .5) * X.G, X.FLOOR.y0 + (j + .5) * X.G; d = math.hypot(x - A.LONG[0], y - A.LONG[1])
            if d < far and any(X.FLOOR.los(x, y, *t) for t in T): out.append((x, y, d))
    return [p for p in out if p[2] <= near], [p for p in out if p[2] > near]
def sleep(s, hours):
    [q.fire('onsleepstart', s.w.day, s.w.day + hours * HOUR) for q in list(s.w.sleepers)]; s.w.pass_(hours); [q.fire('onsleepstop', False) for q in list(s.w.sleepers)]
def stand(s, p, back=False): go(s, p[:2]); s.look('TM_Meal1'); s.p.h = (s.p.h + 180 * back) % 360


def waited():
    "He waits or sleeps with the table before his eyes: afterwards there is on it what the hour asks for, and one plate of it."
    w, s, K = start(11); I = s.p.items; plates = [form(w, p) for _, p in A.MEALS]; near, across = around(); n = 0; late = 0; ok(len(near) > 20 and len(across) > 10, f'{len(near)} and {len(across)} places'); day = math.floor(w.day) + 1
    for a in (7.4, 8.4, 9.4, 12.4, 13.4, 18.4, 19.4, 20.4, 23.4, 3.4):
        for k in (1, 2, 5, 8, 11, 12, 16, 23, 24):
            day += 3; clock(s, a, day); go(s, FAR); s.run(3); ok(on(w, 'TM_Meal') == ([served(a)] if served(a) else []), f'at {a}, before: {on(w, "TM_Meal")}')
            stand(s, (near if n % 3 else across)[s.r.randrange(len(near if n % 3 else across))]); s.run(2.4); h = (a + k) % 24
            sleep(s, k) if n % 4 == 3 else w.pass_(k)
            t0 = w.t; want = [served(h)] if served(h) else []
            while on(w, 'TM_Meal') != want and w.t - t0 < 2.6: s.run(.2)
            late = max(late, w.t - t0); ok(on(w, 'TM_Meal') == want, f'from {a}, {k} hours later, he stands at {s.p.x:.0f}, {s.p.y:.0f}: on the table is {on(w, "TM_Meal")}, not {want}')
            s.run(5); ok(on(w, 'TM_Meal') == want, f'from {a}, {k} hours later: it changes again'); n += 1
            if want: m = want[0] - 1; had = I.get(plates[m], 0); s.at(f'TM_Meal{m + 1}', 50); [(w.press(f'TM_Meal{m + 1}'), s.run(.4)) for _ in range(2)]; ok(I.get(plates[m], 0) == had + 1, f'after waiting {k} hours from {a}: {I.get(plates[m], 0) - had} plates')
    ok(not w.errors, w.errors); return f'{n} times waited or slept in sight of the table; the longest anything stale stayed there was {late:.1f} s'


def unwaited():
    "He does not wait. As long as he is near the table, or looks at it, nothing comes and nothing goes, whichever way he faces and whatever else happens."
    w, s, K = start(12); near, across = around(); bad = []
    for p in near: stand(s, p, True); K.m_watched() or bad.append((round(p[0]), round(p[1]), round(p[2])))
    ok(not bad, f'{len(bad)} of {len(near)} places right by the table where the script thinks he would not notice: {bad[:8]}')
    for p in across: stand(s, p); K.m_watched() or bad.append((round(p[0]), round(p[1]), round(p[2])))
    ok(not bad, f'{len(bad)} of {len(across)} places across the hall, looking at the table, where the script thinks he does not see it: {bad[:8]}')
    changes = 0; pick = s.r.sample(near, 8) + s.r.sample(across, 4)
    for q, p in enumerate(pick):
        clock(s, (6.2, 11.2, 17.2, 7.6, 12.6, 19.9)[q % 6], math.floor(w.day) + 2); go(s, FAR); s.run(3); was = on(w, 'TM_Meal'); back = p in near and q % 2; stand(s, p, back); s.run(.1)
        was = [was]; told = lambda: sum('You were looking straight at it' in n[1] for n in w.notes); n0 = [told()]
        def turn(i):
            if on(w, 'TM_Meal') != was[0] and not was[0]: s.run(1.)  # the word about it comes a breath later
            if on(w, 'TM_Meal') != was[0] and (told() == n0[0] + 1 or any(e[1:3] == ('fade', 'TM_NightFall') and w.t - e[0] < 11 for e in w.log[-40:])): was[0] = on(w, 'TM_Meal'); n0[0] = told()  # he has waited for it long enough, or it was dark
            ok(on(w, 'TM_Meal') == was[0], f'{was[0]} became {on(w, "TM_Meal")} at {w.day % 1 * 24:.1f} while he stood at {p[0]:.0f}, {p[1]:.0f}, {p[2]:.0f} from it'); q % 3 == 1 and i % 7 == 3 and w.load(); q % 3 == 2 and i % 5 == 2 and s.w.press('TM_Meal3')
        creep(s, 16, turn); turn(0); h = w.day % 1 * 24; go(s, FAR); s.run(3); now = on(w, 'TM_Meal'); ok(now == ([served(h)] if served(h) else []), f'and once he has gone, at {h:.1f}: {now}'); changes += now != was[0]
    ok(not w.errors, w.errors); return f'{len(near)} places by the table and {len(across)} across the hall; {len(pick)} times 16 hours of standing there'


def dayturn():
    "He has not left, waited or slept since yesterday, everybody is home and the vigil is won: the new day may lay the great supper, but not before his eyes."
    w, s, K = start(21); H = s.H; near, across = around(); n = 0
    for p in s.r.sample(near, 3) + s.r.sample(across, 2):
        H.p_supper = 0; H.p_nights.p_vigilwon = True; [setattr(q, 'p_here', True) for q in s.folk.p_people[:6]]; clock(s, 19.1, math.floor(w.day) + 2); H.v_lastdawn = w.day - 23.4 * HOUR; H.m_dress(); go(s, FAR); s.run(3); ok(on(w, 'TM_Meal') == [3] and H.p_supper == 0, f'before: {on(w, "TM_Meal")}, {H.p_supper}'); stand(s, p); s.run(2.4); was = H.p_dawns
        came = [on(w, 'TM_Meal') == [3] and not w.o['TM_Supper'].on]
        def turn(i):  # if it comes while he is there, then in the dark
            for _ in range(48):
                b = w.black(); w.run(.05, .05); new = w.o['TM_Supper'].on
                if new and came[0]: came[0] = False; ok(b, f'the great supper comes before his eyes at {w.day % 1 * 24:.1f}'); s.run(3.)
            ok((on(w, 'TM_Meal') == [3]) == came[0] and w.o['TM_Supper'].on != came[0], f'at {w.day % 1 * 24:.1f} one table and not the other: {on(w, "TM_Meal")}, {p[2]:.0f} units in front of him')
        creep(s, 4, turn); turn(0); go(s, (-300., 1000.)); s.run(5); ok(H.p_supper == 1 and H.p_dawns == was + 1 and w.o['TM_Supper'].on and not on(w, 'TM_Meal'), f'and it does not come when he has gone: supper {H.p_supper}, {H.p_dawns - was} new days'); n += 1
    ok(not w.errors, w.errors); return f'{n} times the day turned while he stood at the laid table'


def once():
    "What is on the sill is his exactly once: pressed twice at once, with a load in between, with the scripts out of breath. And the oven works afterwards."
    w, s, K = start(13); I = s.p.items; n = 0; O = form(w, A.BAKES[0][3][0]); every = lambda: {form(w, t) for b in A.BAKES for t, *_ in (*b[2], (b[3][0], 0, 0))}
    ways = {'twice at once': lambda b: (b(), b()), 'twice, a moment apart': lambda b: (b(), s.run(.1), b()), 'a load between': lambda b: (b(), w.load(), b()), 'a load, a moment later': lambda b: (b(), w.tick(.02), w.load(), w.tick(.02), b()),
            'a load first': lambda b: (w.load(), b(), b()), 'the clock looks in': lambda b: (b(), w.tick(.01), K.m_look(), b(), K.m_look()), 'a load, and the clock looks in': lambda b: (b(), w.tick(.01), w.load(), w.tick(.01), w.spawn(K.m_look), b()), 'he leaves with it': lambda b: (b(), s.away(), s.home(), b())}
    for r in range(3):
        for i, (name, _, need, (what, many)) in enumerate(A.BAKES):
            for way, do in ways.items():
                out = form(w, what); at = f'{name}, {way}, round {r}'
                for f in every(): I[f] = 20
                before = dict(I); s.want['TM_OvenMenu'] = i; w.fuzz = 0. if r == 0 else .9; s.at('TM_Oven'); do(lambda: w.press('TM_Oven')); s.run(4); w.fuzz = 0.
                eaten = {form(w, t): q for t, q, _ in need}; ok(all(I.get(f, 0) == before[f] - eaten.get(f, 0) for f in every()), f'{at}: into the oven went {({f.name: before[f] - I.get(f, 0) for f in every() if before[f] != I.get(f, 0)})}'); ok(K.p_baking == i, f'{at}: {K.p_baking} is in the oven')
                w.day += 1.1 * HOUR; go(s, (-2700., 1560.)); s.run(5); ok(on(w, 'TM_Bake') == [i] and K.p_done, f'{at}: on the sill: {on(w, "TM_Bake")}, done {K.p_done}'); before = dict(I)
                s.at(f'TM_Bake{i}'); s.p.h = (s.p.h + 180 * (r == 2)) % 360; w.fuzz = 0. if r == 0 else .9; do(lambda: w.press(f'TM_Bake{i}')); s.run(4); w.fuzz = 0.; s.run(3)
                ok(I.get(out, 0) == before[out] + many, f'{at}: {I.get(out, 0) - before[out]} came out, not {many}'); ok(all(I.get(f, 0) == before[f] for f in every() if f is not out), f'{at}: something else went with it')
                ok(K.p_baking == -1 and not K.p_done and not K.v_onsill and not K.v_busy, f'{at}: afterwards baking {K.p_baking}, done {K.p_done}, on the sill {K.v_onsill}, busy {K.v_busy}'); ok(not on(w, 'TM_Bake'), f'{at}: it is still lying there'); n += 1
    ok(K.m_check() == 0 and not w.errors, w.errors); return f'{n} bakes, {len(ways)} ways of pressing twice'


def between():
    "A save made in the very moment the loaf leaves the sill: on loading, the script takes its hands off and looks round before the old press goes on."
    w, s, K = start(22); I = s.p.items; b = w.o['TM_Bake1']; Ref = X.Ref; real = Ref.m_disablenowait; did = []
    def bake(i): [I.__setitem__(form(w, t), 20) for t, *_ in A.BAKES[i][2]]; s.want['TM_OvenMenu'] = i; s.press(OVEN); w.day += 1.1 * HOUR; go(s, (-2700., 1560.)); s.run(5)
    def slow(r, *a): real(r, *a); r is b and not did and (did.append(1), go(s, (-2700., 1560.)), K.m_setup(), K.m_look())
    bake(1); ok(on(w, 'TM_Bake') == [1], 'nothing on the sill'); out = form(w, A.BAKES[1][3][0]); had = I.get(out, 0); Ref.m_disablenowait = slow
    try: K.m_press(3, 1, None); s.run(3)
    finally: Ref.m_disablenowait = real
    ok(did and I.get(out, 0) == had + A.BAKES[1][3][1], f'{I.get(out, 0) - had} came out'); ok(not on(w, 'TM_Bake') and not K.v_onsill and K.p_baking == -1, f'a loaf nobody can take: on the sill {on(w, "TM_Bake")}, baking {K.p_baking}')
    bake(0); ok(on(w, 'TM_Bake') == [0], f'and the next one: {on(w, "TM_Bake")}'); s.press(BAKE, 0); ok(K.p_baking == -1 and not on(w, 'TM_Bake') and not w.errors, 'it stays'); return 'a load in the very middle of taking it'


def basket():
    "What the basket does with everything the game calls an ingredient: what a cook wants to the food, the rest to the stillroom, and not a pinch lost."
    w, s, K = start(14); S = w.o['TM_SortQuest'].sc('tm_sort'); I = s.p.items; cook = {form(w, t) for t in (*A.DRY, 'Ingredient/SaltPile', 'Ingredient/Wheat', 'Ingredient/BirdEgg03', 'Ingredient/Garlic')}; cook |= {f.form for f in K.p_dry}; fresh = {f.form for f in K.p_fresh}
    every = [form(w, 'Ingredient/' + n) for n in FK['Ingredient']]; ok(cook <= set(every) and len(every) > 20, f'{len(every)} ingredients'); C_ = [c.form for c in S.p_chests]; food, still, rest = C_[3], C_[5], C_[9]; ok((food.id, still.id) == ('TM_ChestFood', 'TM_ChestIngredients'), f'{food.id}, {still.id}'); B = S.p_basket.form
    def put(what):
        for c in (*C_, B): c.items.clear()
        for j, f in enumerate(what): B.items[f] = 1 + j % 7
        s.press(7); s.until(lambda: not S.p_busy, 60.); ok(not B.items, f'{len(B.items)} things stay in the basket')
    all_ = [*every, *fresh]; put(all_)
    for j, f in enumerate(all_):
        want = food if f in cook or f in fresh else still; got = {c.id: c.items[f] for c in C_ if c.items.get(f)}; ok(got == {want.id: 1 + j % 7}, f'{f.name}: {got}, and it belongs in {want.id}')
    # and at the chests themselves: handed over at the pantry, put back from his pockets
    put(cook); [I.pop(f, None) for f in cook]; S.m_handover(food); s.run(.3); ok(all(I.get(f, 0) for f in cook) and not food.items, 'the pantry does not hand over what the oven takes'); S.m_putback(5, still); s.run(.3); ok(not any(f in still.items for f in cook), 'the stillroom takes the salt back'); S.m_putback(3, food); s.run(.3); ok(all(f in food.items and not I.get(f) for f in cook), 'the pantry does not take back what it gave')
    # with the stillroom still bricked up: the rest waits in the hall, the salt does not
    r = S.p_chestroom[5]; keep = s.H.p_room[r]; s.H.p_room[r] = 1; put(all_); ok(all(food.items.get(f) for f in cook) and all(rest.items.get(f) for f in every if f not in cook) and not still.items, 'with that door still bricked up'); s.H.p_room[r] = keep
    S.m_again(r); s.until(lambda: not S.p_busy, 60.); ok(all(still.items.get(f) == 1 + j % 7 for j, f in enumerate(all_) if f in every and f not in cook) and not rest.items, 'it does not go down when the room is lit'); ok(not w.errors, w.errors)
    return f'{len(cook)} of {len(every)} ingredients to the pantry'
# ---- to here


def never():
    "Nobody home, no roof, a night, the old breakfast, the great supper."
    w, s, K = start(4); clock(s, 19.5); go(s, FAR); s.run(3); ok(on(w, 'TM_Meal') == [3], 'no evening meal')
    s.H.p_nights.m_begin(); s.H.m_bell(); s.run(.3); ok(not on(w, 'TM_Meal') and not on(w, 'TM_Bake') and not w.o['TM_PotSteam'].on, 'the bell goes and the table stays laid'); a = dict(s.p.items); [w.press(f'TM_Meal{i}') for i in (1, 2, 3)]; w.press('TM_Oven'); s.run(2); ok(s.p.items == a and K.p_meal == 0 and not on(w, 'TM_Meal'), 'something happens in the middle of a raid')
    w.night.p_wave = 5; s.main.m_nightwon(5); s.run(.5); w.night.p_phase = 0; s.run(8); clock(s, 19.5); go(s, FAR); s.run(4); ok(on(w, 'TM_Meal') == [3], 'nothing after the night')
    s.H.p_castle.p_stage = 0; s.run(4); ok(not on(w, 'TM_Meal'), 'dinner in the ruin'); s.H.p_castle.p_stage = 1; s.run(4); ok(on(w, 'TM_Meal') == [3], 'no dinner under the first roof')
    for p in s.folk.p_people: p.p_here = False
    s.run(4); ok(not on(w, 'TM_Meal') and K.p_meal == 0 and not K.m_cooking(), 'nobody home, and dinner is served'); clock(s, 18.2); s.run(4); ok(not w.o['TM_PotSteam'].on, 'nobody home, and the pot steams')
    s.me(0).p_here = True; clock(s, 19.5); s.run(4); ok(on(w, 'TM_Meal') == [3], 'one at home is enough')
    # she lays her own breakfast: ours stay away, all day
    s.me(1).p_here = True; s.H.p_castle.p_stage = 0; s.H.m_dress(); s.run(4); ok(w.o['TM_Breakfast'].on and not on(w, 'TM_Meal'), 'no breakfast in the ruin, or two meals on one table'); s.H.p_castle.p_stage = 1; s.H.m_dress(); s.run(4); ok(not w.o['TM_Breakfast'].on and on(w, 'TM_Meal') == [3], 'her breakfast is still there when there is a kitchen')
    s.H.p_castle.p_stage = 0; s.H.m_dress()
    for h in (8.5, 13.5, 19.5): clock(s, h); s.run(4); ok(not on(w, 'TM_Meal'), f'ours beside hers at {h}')
    s.H.p_castle.p_stage = 1; clock(s, 19.5); s.me(1).p_here = False; s.H.m_dress(); s.run(4); ok(on(w, 'TM_Meal') == [3], 'ours do not come back')
    for q in (1, 2, 3):
        s.H.p_supper = q; s.H.m_dress(); ok(w.o['TM_Supper'].on == (q < 3) and not (w.o['TM_Supper'].on and on(w, 'TM_Meal')), f'both suppers, {q}')
        if q == 2: s.H.p_supper = 1; s.run(3); ok(not on(w, 'TM_Meal'), 'ours on top of the great supper'); s.H.p_supper = 2
        if q == 2: s.H.p_supper = 3; s.H.m_dress()
    s.run(4); ok(on(w, 'TM_Meal') == [3], 'no dinner ever again after the great supper'); s.away(); s.run(4); ok(not on(w, 'TM_Meal'), 'the table stays laid when he has gone'); ok(not w.errors, w.errors)
    for i in ('TM_Meal1', 'TM_PotSteam', 'TM_Bake2'): w.o[i].on_ = True  # something else has meddled
    s.home(); clock(s, 3.); go(s, FAR); s.run(3); ok(K.m_check() == 0 and not on(w, 'TM_Meal') and not on(w, 'TM_Bake') and not w.o['TM_PotSteam'].on, 'the self-check leaves things standing about'); return 'not on a night, not in the ruin, not with nobody home, not beside another meal'


# how far what lies on the table reaches from its middle: guesses on the safe side, as nobody here has the game
WIDE = {'Plate': 10, 'Platter': 13, 'Bowl': 7.5, 'Cup': 4.5, 'Goblet': 4.5, 'Jug': 6.5, 'CandleStick': 5, 'Pot': 7, 'Fork': 2, 'Knife': 2}; LONG_ = {'Fork': 9, 'Knife': 10}
def table():
    "Every dish against everything that ever lies on the long table."
    import props; annex.props(); bad = []; near = 1e9; T = [(A.LONG[0] + x, A.LONG[1] + y) for x, y in KP.AT]
    for i in (1, 2, 3):
        m = props.R[f'kmeal{i}'](); P = np.concatenate([q[0].reshape(-1, 3) for k in m.parts for q in m.parts[k]]); r = np.hypot(P[:, None, 0] - [x for x, _ in KP.AT], P[:, None, 1] - [y for _, y in KP.AT]).min(1).max(); ok(r < 14.3, f'kmeal{i} reaches {r:.1f} from its place'); ok(P[:, 2].min() > -.05, f'kmeal{i} goes into the table')
    def there(n, box):
        nonlocal near
        for x, y in T: d = math.hypot(max(box[0] - x, x - box[1], 0), max(box[2] - y, y - box[3], 0)) - 14; near = min(near, d); d < .5 and bad.append(f'a dish touches {n} ({d:.1f})')
    seen = 0
    for i in dress.ITEMS:
        f = dress.footprint(i)
        if 40 < i['z'] < 90 and f[2] > A.LONG[0] - 60 and f[0] < A.LONG[0] + 60 and f[3] > A.LONG[1] - 220 and f[1] < A.LONG[1] + 220: there(i['prop'], (f[0], f[2], f[1], f[3])); seen += 1
    for r in L.REFS:
        if not (abs(r['x'] - A.LONG[0]) < 60 and abs(r['y'] - A.LONG[1]) < 220 and 45 < r['z'] < 80) or (r['id'] or '').startswith('TM_Meal'): continue
        n = r['base'].split('/')[-1]
        if r['base'].startswith('vanilla:MiscItem') or r['base'].startswith('vanilla:Ingestible'):
            w = next((v for k, v in WIDE.items() if k in n), 8); l = next((v for k, v in LONG_.items() if k in n), w); s_, c_ = abs(math.sin(math.radians(r['h']))), abs(math.cos(math.radians(r['h']))); a, b = max(w * c_, l * s_, 2), max(w * s_, l * c_, 2); there(n, (r['x'] - a, r['x'] + a, r['y'] - b, r['y'] + b)); seen += 1
        elif (r['base'].startswith('TM_S_') or r['base'] in L.BASE) and 'Voice' not in r['base']: p = r['base'][5:] if r['base'].startswith('TM_S_') else L.BASE[r['base']]['prop']; f = dress.footprint(dict(prop=p, x=r['x'], y=r['y'], z=r['z'], h=r['h'], s=r['scale'])); there(p, (f[0], f[2], f[1], f[3])); seen += 1
    ok(seen > 60, f'only {seen} things on the table'); ok(not bad, '; '.join(sorted(set(bad))[:6])); return f'{seen} things on the long table, none nearer than {near:.0f} to a dish'


def room():
    "Room to stand and work in, light on whoever cooks, and what it costs to draw."
    import full, glow, solid, view, castle_view as CV
    out = []; most = (0, 0); R = {r['id']: r for r in L.REFS if r['id']}; Ls = glow.lights()
    for k in range(4):
        w = solid.World(on=full.on_at(k, ['KI']))
        for i in (0, 1):
            r = R[f'TM_CookSpot{i}']; (d, who, _), up = solid.fits(w, [(r['x'], r['y'])], 45, 130); ok(d >= 45, f'stage {k}: cook spot {i} has {d:.0f} to {who}')
            on_ = CV.state(k, False, rooms=range(6)); h = r['h']; p = np.array([r['x'] + 6 * math.sin(math.radians(h)), r['y'] + 6 * math.cos(math.radians(h)), glow.STAND]); W = sorted(((glow.at(p, l), l) for l in Ls if l['sw'] in on_), key=lambda q: -q[0]); g, l = W[0]; e = l['p'] - p
            up = math.degrees(math.atan2(e[2], math.hypot(e[0], e[1]))); side = abs((math.degrees(math.atan2(e[0], e[1])) - h + 180) % 360 - 180); cold = sum(a for a, q in W if q['base'] in glow.COLD or q['base'] == 'TM_L_DimCool'); all_ = sum(a for a, _ in W)
            ok(25 <= side <= 115 and -50 <= up <= 45 and g > .4 and cold < .45 * all_, f'stage {k}: at cook spot {i} the {l["base"]} light, {g:.2f} strong, comes from {side:.0f} degrees aside and {up:.0f} up')
            if k == 2: out.append(f'{side:.0f}')
        sets = CV.state(k, False, rooms=range(6)); tris = draws = 0; who_ = []
        for r in L.REFS:
            if not (C.HOUSE['KI'][0] - 5 <= r['x'] <= -1544 + 5 and 1464 - 5 <= r['y'] <= 2280 + 5 and -5 <= r['z'] < 432): 
                if not (r['base'].startswith('TM_S_d_kix')): continue
            if not ((r['sw'] in sets) if r.get('sw') else r['on'] or r['id'] in ('TM_PotSteam', 'TM_Bake1')) or 'actor' in r or r['base'] in L.LIGHTS or r['id'] == 'TM_Pull6' or 'tframe' in r['base']: continue  # the frame in the doorway and the bell pull were there before
            p = solid.prop_of(r)
            if not p:
                if not r['base'].startswith('vanilla:') or 'Marker' in r['base']: continue
                t, d = view.GUESS.get(r['base'][8:].split('/')[0], (0, 0))
            else: t, d = TD(p)
            tris += t; draws += d; who_.append((r['id'] or r['base'], t, d))
        ok(tris <= 90000 and draws <= 22, f'stage {k}: {tris} triangles and {draws} draw calls: {who_}'); most = max(most, (tris, draws))
    return f'light on whoever cooks from {" and ".join(out)} degrees aside; at most {most[0]} triangles and {most[1]} draw calls with everything out'
def TD(p):
    import nif
    n = nif.Nif.read(open(f'build/meshes/tallowmound/tm_{p}.nif', 'rb').read()); S = [b for t, b in n.blocks if t == 'BSTriShape']; return sum(b['Num Triangles'] for b in S), len(S)


def who_cooks():  # two at every meal, never the one with views on food, and another hour with their feet in the warm water: nobody in anybody's place
    w, s = house.full(31); F = s.folk; H = s.H; H.p_castle.p_stage = 3; cooks = set(); wet = set(); pairs = set()
    for k in F.p_people: k.p_hailed = k.p_settled = True
    s.p.x, s.p.y = -3400., 2700.
    for d in range(12):
        H.p_dawns += 1; w.day = math.floor(w.day) + 1
        for h in range(24):
            w.day = math.floor(w.day) + (h + .3) * HOUR; C_ = [F.m_chore(i) for i in range(8)]; C_[6:] == [0, 0] or ok(False, f'{h}: the last two have chores: {C_}')
            pot, table, sit = ([i for i in range(8) if C_[i] == q] for q in (3, 4, 5))
            if h in (7, 12, 18): ok(len(pot) == len(table) == 1 and not sit, f'day {d}, {h}: {C_}'); cooks |= {*pot, *table}; pairs.add((h, *pot, *table))
            elif h in (10, 11, 15, 16): ok(len(sit) == 2 and not pot and not table and len({i % 3 for i in sit}) == 2, f'day {d}, {h}: {C_}'); wet |= set(sit)
            else: ok(not any(C_), f'day {d}, {h}: {C_}')
    ok(cooks == {0, 1, 2, 3, 5} and wet == set(range(6)) and len(pairs) >= 12, f'cooks {cooks}, bathers {wet}, {len(pairs)} ways'); s.sound('a fortnight of chores')
    H.p_castle.p_stage = 0; ok(not any(F.m_chore(i) == 5 for h in range(24) for i in range(8) if [setattr(w, 'day', math.floor(w.day) + (h + .3) * HOUR)]), 'they bathe in ice'); H.p_castle.p_stage = 3
    F.p_people[2].p_settled = False; ok(not any(F.m_chore(2) for h in range(24) if [setattr(w, 'day', math.floor(w.day) + (h + .3) * HOUR)]), 'a guest is put to work'); F.p_people[2].p_settled = True
    # and they really go, on their own feet
    there = [0, 0]
    for h in (12, 18, 10, 15, 7):
        w.day = math.floor(w.day) + 1 + (h + .02) * HOUR; H.p_dawns += 1; H.v_lastdawn = w.day; want = {i: F.m_chore(i) for i in range(6) if F.m_chore(i)}
        for i in want: s.me(i).m_be(4, False)
        s.run(110)
        for i, c in want.items():
            k = s.me(i); b = k.form.ref; g = w.o[f'TM_CookSpot{c - 3}' if c < 5 else f'TM_BathSit{i % 3}']; at = math.hypot(b.x - g.x, b.y - g.y); ok(k.p_corner == c and at < 130, f'{h}: {house.WHO[i]} is {at:.0f} units from where she cooks or bathes ({k.p_corner} for {c})'); there[c == 5] += 1
    s.sound('chores done'); return f'{len(cooks)} of them take turns at the pot and the table, {len(wet)} at the pool, no two in one place; walked there {there[0]} times to cook and {there[1]} to bathe'


def report():
    out = []
    for name, f in (('the first day', day_one), ('every bake', bakes), ('meals by the hour', hours), ('waiting at the table', waited), ('standing at the table', unwaited), ('the day turns at the table', dayturn), ('the oven, exactly once', once), ('a load in the middle of taking it', between), ('the basket', basket), ('when there is no meal', never), ('the long table', table), ('who cooks, who bathes', who_cooks), ('the room itself', room)):
        try: out.append((f'kitchen: {name}', [], f()))
        except AssertionError as e: out.append((f'kitchen: {name}', [str(e)[:1500]], ''))
        except Exception as e:
            import traceback; out.append((f'kitchen: {name}', [traceback.format_exc()[-900:]], ''))
    return out
if __name__ == '__main__':
    import time; t = time.time()
    for n, b, say in report(): print('ok  ' if not b else 'FAIL', n, '-', say or b[0])
    print(round(time.time() - t, 1), 's')
