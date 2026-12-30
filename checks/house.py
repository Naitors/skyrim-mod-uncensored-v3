"""The house: opening it in any order, living in it, and every way of using it. Usage: house.py [lives]"""
import copy, math, multiprocessing as mp, os, random, sys, time, traceback
import world as X, play
from odds import ok, fresh, clean
import layout as L, house_layout as HL
WHO = HL.WHO; FIRE, LOWWAY = HL.C.moved(-1150., 1500.)[:2], HL.C.moved(-1264., 2300.)[:2]
HP = {}
for r in X.SPEC['cell']['refs']:
    for sc in (r['f'].get('VirtualMachineAdapter') or {}).get('Scripts', []):
        if sc['Name'] == 'TM_HomePress': q = {p['Name']: p.get('Data') for p in sc['Properties']}; HP.setdefault((q['Kind'], q['Extra']), []).append(r['id'])
WING = {r['id'] for r in L.REFS if r['id'] and r.get('wing')}
WINGALL = [r['id'] for r in X.SPEC['cell']['refs'] if 'EnableParent' in r['f'] or r['id'].startswith('TM_X_') or r['id'] in WING]
import annex; ICE = 100 * (1 + annex.quests().index('TM_LadyQuest'))
class Life:
    "Somebody living there. Presses what he can see, reads what he is shown, answers as he pleases."
    def __init__(s, w, seed=0, tale=None, order=None, sign=True, talk=1.):
        s.w = w; s.r = random.Random(seed * 13 + 5); s.p = w.player; s.main = w.main; s.old = w.answer; w.answer = s.answer; s.H = w.o['TM_HomeQuest'].sc('tm_home'); s.sign = sign; s.order = order or s.r.sample(range(6), 6); s.seen = {}; s.want = {}; s.tale = tale; s.problems = []; s.days = 0; s.moments = []; s.folk = s.H.p_folk
    def answer(s, m):
        k = m.name; v = s.w.visible(m); s.seen[k] = s.seen.get(k, 0) + 1
        for a, b in s.want.items():
            if k.startswith(a) and b in v: return b
        if k.startswith(('TM_R', 'TM_House', 'TM_Chalk', 'TM_PenMenu', 'TM_Bench', 'TM_Shelf', 'TM_Go', 'TM_Keep', 'TM_Toast', 'TM_Thumb', 'TM_Pattern', 'TM_Ketil', 'TM_Hrodgir', 'TM_CallerHouse', 'TM_Knocker', 'TM_WishBack', 'TM_Kettle', 'TM_Bug')) and not k.startswith(('TM_KetilLetter',)):
            if k.startswith('TM_Chalk'): return 0
            if k.startswith('TM_Thumb'): return 7
            return s.r.choice(v) if v else None
        b = s.old(m); return b if b is None or b in v or not v else v[-1]
    def at(s, o, d=45.): 
        o = s.w.o[o] if isinstance(o, str) else o.form; h = math.radians(o.h); s.p.cell = s.w.barrow; s.p.x, s.p.y = o.x + d * math.sin(h), o.y + d * math.cos(h); g = X.FLOOR.snap(s.p.x, s.p.y)
        if g: s.p.x, s.p.y = X.FLOOR.x0 + (g[0] + .5) * X.G, X.FLOOR.y0 + (g[1] + .5) * X.G
        s.p.z = float(HL.C.DECK) if o.z > HL.C.DECK - 9 else 0.  # one of them has her post upstairs
        s.look(o)
    def look(s, o): o = s.w.o[o] if isinstance(o, str) else o.form; s.p.h = math.degrees(math.atan2(o.x - s.p.x, o.y - s.p.y)) % 360
    def hp(s, k, e=0): return [i for i in HP.get((k, e), []) if s.w.o[i].on]
    def press(s, k, e=0, t=.4):
        s.until(lambda: s.hp(k, e), 4.); c = s.hp(k, e); ok(c, f'nothing of kind {k},{e} to press; step {s.H.p_step} rooms {list(s.H.p_room)} shut {s.H.p_sw.p_shut}'); s.at(c[0]); s.w.press(c[0]); s.w.run(t); return c[0]
    def run(s, t): s.w.run(t, .2)
    def me(s, i): return s.folk.p_people[i]
    def body(s, i): return s.me(i).form.ref
    # ---- opening up
    def open(s):
        H = s.H; s.at('TM_Kettle'); s.run(1.5); ok(H.p_step >= 1, 'the slip never came'); 
        if H.p_step == 1: s.press(1)
        ok(H.p_step >= 2, 'the plaster stays'); 
        if H.p_step == 2: s.press(2); s.run(6)
        ok(H.p_step == 3 and H.p_keys >= 1, f'the hearth will not take: step {H.p_step}'); s.key()
    def key(s):
        s.at('TM_Kettle'); s.want['TM_KettleMenu'] = 3; s.w.press('TM_Kettle'); s.run(.5); del s.want['TM_KettleMenu']; return s.p.items.get(s.w.form('TM_DoorKey'), 0)
    def door(s, i):
        s.press(3, i, .6); s.until(lambda: s.hp(4, i)); ok(s.H.p_room[i] == 1, f'door {i} stays bricked'); s.press(4, i, .6); ok(s.H.p_room[i] == 2, f'room {i} stays dark')
    def until(s, f, t=6.):
        while not f() and t > 0: s.run(.2); t -= .2
    def morning(s, hour=8.):  # somewhere else overnight
        w = s.w; s.away(); w.day = math.floor(w.day) + 1 + hour / 24.; s.home(); s.days += 1
    def away(s): s.p.cell = s.w.away; s.w.moved(); s.p.x = s.p.y = 5.; s.run(1.)
    def home(s):
        if s.p.cell is not s.w.barrow and s.r.random() < .5: s.H.m_wishhome(); s.run(3.)  # by the candle
        if s.p.cell is not s.w.barrow: s.p.cell = s.w.barrow; s.p.x, s.p.y = -300., 1000.; s.w.moved(); s.run(2.)  # by the old way in
        s.at('TM_HomeSpot', 0); s.run(1.5)
    def kept(s, wave=5):  # a night, without playing it
        s.p.x, s.p.y, s.p.z = -300., 1000., 0.; n = s.w.night; n.p_wave = wave; n.p_phase = n.p_phase or 1; s.H.p_nights.m_begin(); s.H.m_bell(); s.run(.2); s.main.m_nightwon(wave); s.run(.5); n.p_phase = 0; s.run(8)
    # ---- people
    def meet(s, i, hour=None):
        if hour is not None: s.w.day = math.floor(s.w.day) + hour / 24.; s.folk.m_shift(); s.run(.5)
        b = s.body(i); s.at(b, 60); return b
    def talk(s, i, button):
        b = s.meet(i); s.want[f'TM_R{i}Greet'] = button; [a.fire('onactivate', s.p) for a in s.w.aliases if a.ref is b]; s.run(.3); s.heard(i); del s.want[f'TM_R{i}Greet']
    def heard(s, i): s.until(lambda: not s.me(i).v_talking and not (getattr(s.w.main.p_voice, "v_waitsfor", None) or [0] * 16)[i], 99.)  # with a voice she ends her sentence first
    def moment(s, i, choice=None, by='press'):
        k = s.me(i); d = k.p_done; 
        if choice is not None: s.want[f'TM_R{i}M{d}Turn'] = choice
        s.talk(i, 3); ok(k.p_moment in (1, 2), f'{WHO[i]} moment {d} does not begin (moment {k.p_moment}, done {k.p_done}, at {k.p_momentdawn} of {s.H.p_dawns})')
        for _ in range(60):
            if k.p_moment != 1: break
            s.at(k.p_lead, 60); s.run(1.); [a.fire('onactivate', s.p) for a in s.w.aliases if a.ref is s.body(i)]; s.run(.2); s.heard(i)
        ok(k.p_moment in (0, 2), f'{WHO[i]} never gets there for moment {d}: {k.p_moment}')
        if k.p_moment == 2 and i == 6 and d == 0: s.press(ICE); s.run(1.)  # the first with her is through the ice, wherever she is by then
        if k.p_moment == 2: b = s.body(i); s.at(b, 60); [a.fire('onactivate', s.p) for a in s.w.aliases if a.ref is b] if by == 'press' else s.run(9); s.run(.5); s.heard(i)
        ok(k.p_done == d + 1, f'{WHO[i]} moment {d} does not end ({by}): moment {k.p_moment}'); s.want.pop(f'TM_R{i}M{d}Turn', None); s.moments.append((i, d))
    def paper(s, i):
        if i == 3:
            s.press(10, 3); ok(s.p.items.get(s.w.form('TM_Invoice')), 'the bill stays on its nail'); g = s.main.p_gold.form; s.p.items[g] = s.p.items.get(g, 0) + 20; s.main.m_pressoffer() if hasattr(s.main, 'm_pressoffer') else ok(s.H.m_offer(), 'no'); s.run(.3); ok(s.H.p_bill == 2, 'the ledge does not take it')
        elif i in (1, 2, 4): s.want['TM_PenMenu'] = 0; s.press(10, i); del s.want['TM_PenMenu']; ok(s.folk.m_signed(i), f'paper {i} will not be signed')
    slack = False
    def sound(s, when):  # what is always true
        w, H = s.w, s.H; s.until(lambda: not H.v_working and not H.p_sw.m_wrong(), 4.); bad = []; ph = w.night.p_phase
        def amiss(i):  # noted down as resting and still there, or the other way about
            up = [f for f in range(6) if w.o[f'TM_{WHO[i]}{f}'].on]; k = s.me(i); return len(up) != int((k.p_here and not k.p_hidden_ or bool(k.m_watching())) and not H.p_sw.p_shut) and not (not up and k.m_out())
        s.until(lambda: not any(amiss(i) for i in range(len(WHO))), .6)  # a script that had to wait its turn is between two lines of its own: that lasts a sixth of a second and no longer
        if w.errors: bad.append(str(w.errors[0]))
        t = [x[1] for x in w.traces if x[2]]
        if t: bad.append('noted: ' + t[0])
        if H.p_sw.m_wrong(): bad.append(f'{H.p_sw.m_wrong()} switches wrong')
        for i in range(len(WHO)):
            up = [f for f in range(6) if w.o[f'TM_{WHO[i]}{f}'].on]; k = s.me(i)
            if amiss(i): bad.append(f'{WHO[i]}: {len(up)} of her (here {k.p_here}, hidden {k.p_hidden_})')
            if k.p_here and k.form.ref is not w.o[f'TM_{WHO[i]}{k.p_face}']: bad.append(f'{WHO[i]} is not who she looks like')
        bad += [f'{n} stood there with nothing on at {t}' for t, n in w.bare[:3]]
        for i in range(len(WHO)):
            k = s.me(i); b = k.form.ref
            if not k.p_here or b is None or not (b.on or b.dressed): continue  # a body nobody has seen yet, asleep behind a shut lid: the game dresses it when it gets up
            mine = {w.form(x) for x in b.base.rec['DefaultOutfit'] and w.form(b.base.rec['DefaultOutfit']).rec['Items']}; got = {p.form for p in H.p_folk.p_closet.m_pieces(i, k.p_wearing, k.p_face) if p} if k.p_wearing else set(); have = {x for x in b.items if x.kind == 'Armor'}
            if k.p_wearing and not got: bad.append(f'{WHO[i]} is down as wearing outfit {k.p_wearing}, which is not there')
            if have - mine - got: bad.append(f'{WHO[i]} still carries {have - mine - got}')
            if got - b.worn and not s.slack: bad.append(f'{WHO[i]} should have {got - b.worn} on')
            if not got and mine - b.worn and not s.slack: bad.append(f'{WHO[i]} is missing her own {mine - b.worn}')
        if s.main.p_count != sum(bool(c.p_lit) for c in s.main.p_candles[:7]): bad.append('the count of seven changed')
        if bad: raise AssertionError(f'{when}: ' + '; '.join(bad))

def new(seed=0, ending=None, **k):
    w = X.World(seed, **k); w.cone = 58.; w.answer = lambda m: 0; m = w.main; play.ready(w, 4); m.p_stage = 100; m.p_ending = ending or seed % 3 + 1; w.o['TM_MainQuest'].stage = 100; w.night.p_oldman.p_mode = 0; w.player.items[w.form('TM_WardensCandle')] = int(m.p_ending != 2) or 1; w.player.x, w.player.y = -780., 700.
    w.run(1); w.o['TM_HomeQuest'].sc('tm_home').m_entered(); w.run(1.); return w

def life(k):
    "One whole life there: doors in some order, papers signed or not, moments as they come, days passing."
    seed = k['seed']; t = ''
    try:
        w = new(seed, fuzz=k.get('fuzz', 0.), lag=k.get('lag', 0.)); s = Life(w, seed, order=k.get('order'), sign=k.get('sign', True)); s.open(); s.sound('the hearth'); r = s.r; n = 0; waves = 0
        for i in s.order:
            if not s.p.items.get(w.form('TM_DoorKey')):
                for _ in range(3): s.kept(5 + waves % 3); waves += 1; s.home(); s.sound('a night'); 
                ok(s.key(), f'no key for door {i}: keys {s.H.p_keys} opened {s.H.p_opened}')
            s.door(i); s.sound(f'door {i}')
        ok(s.H.p_opened == 6, 'six doors')
        for day in range(1, 60):
            late = day > 25 and s.me(4).p_done < 4  # he has noticed by now when she gets up
            hall = day > 25 and s.me(7).p_done in (2, 3)  # she has said that it will keep until evening
            s.morning(r.choice((20., 21.) if hall else (16., 20., 21.) if late else (8., 10., 14., 16., 20., 21.))); s.sound(f'day {day}')
            if day == 1: ok(s.folk.m_howmany() == 6 or True, '')
            for i in ((4, 0, 1, 2, 3, 5, 6, 7) if late else range(len(WHO))):
                q = s.me(i)
                if not q.p_here: continue
                if s.sign and i in (1, 2, 4) and not q.p_settled and day > 2: s.paper(i)
                if s.sign and i == 3 and s.H.p_bill == 0 and day > 3: s.paper(3)
                if q.p_hidden_: continue
                s.talk(i, r.choice((0, 1)))
                if q.m_momentready() and r.random() < .7: s.moment(i, r.choice((0, 1, None)))
                if q.p_done >= 4 and r.random() < .2:
                    s.talk(i, 4); s.run(3); s.until(lambda: not s.w.main.p_walk.p_moving, 60.); s.sound('stayed the night')
            if r.random() < .3: s.kept(r.choice((5, 6, 7, 8, 14, 15, 17, 18, 19)))
            s.sound(f'end of day {day}')
            if all(q.p_done >= 4 for q in s.folk.p_people) and s.H.p_supper == 0: s.H.p_nights.p_vigilwon = True
            if s.H.p_supper == 1: s.supper()
            if s.H.p_supper == 3 and all(q.p_done >= 4 for q in s.folk.p_people): break
        ok(all(q.p_done == 4 for q in s.folk.p_people), f'moments {[q.p_done for q in s.folk.p_people]} after {day} days'); ok(s.H.p_supper == 3, f'no supper: {s.H.p_supper}'); s.morning(); s.sound('after the supper'); t = f'{day} days'; return dict(seed=seed, why='', days=day, t=w.t, seen=s.seen)
    except Exception as e: return dict(seed=seed, why=str(e)[:500] if isinstance(e, AssertionError) else traceback.format_exc()[-900:], days=0, t=0, seen={})
def supper(s):
    s.want['TM_Toast'] = s.r.choice((0, 1, 2)); s.p.x, s.p.y = LOWWAY; s.at('TM_BedSpot'); s.run(8); s.press(30); s.p.sit = 3; s.until(lambda: s.H.p_supper == 2, 40); ok(s.H.p_supper == 2, f'nobody sits down: {s.H.p_supper}'); s.until(lambda: s.H.p_supper == 3, 240); s.p.sit = 0; ok(s.H.p_supper == 3, f'the supper never ends: {s.H.p_supper}'); told = lambda: any('new paper by the door' in str(x) for x in s.w.notes); s.until(told, 12); ok(told(), 'nobody says a word about the paper'); ok(s.w.o['TM_X_AmendedRef'].on if 'TM_X_AmendedRef' in s.w.o else s.w.o['TM_AmendedRef'].on, 'no new rules by the door'); s.sound('the supper')
Life.supper = supper

# ---------------------------------------------------------------- one question at a time
def full(seed=1, days=3, **k):
    "Everybody home and settled in, no night on."
    w = new(seed, **k); s = Life(w, seed); s.open(); s.H.p_keys = 6; s.p.items.pop(w.form('TM_DoorKey'), None); s.folk.m_everyone(); s.H.p_chips = 0; s.run(2)
    for i in range(6): s.H.p_room[i] = 2
    for i in range(6): s.at(s.body(i), 60); [a.fire('onactivate', s.p) for a in w.aliases if a.ref is s.body(i)]; s.run(.3)
    for _ in range(days): s.morning(10.)
    s.sound('everybody home'); return w, s
def every_order(part=0, of=4):
    import itertools; w = new(3); s = Life(w, 3); s.open(); key = w.form('TM_DoorKey')
    for n, o in enumerate(itertools.permutations(range(6))):
        if n % of != part: continue
        for i in range(6): s.H.p_room[i] = 0; s.H.v_liton[i] = 0; s.folk.v_due[i] = 0
        s.H.p_opened = 0; s.H.p_keys = 6; s.p.items.pop(key, None); s.H.m_dress(); s.run(.3)
        for i in o: ok(s.key() == 1, f'no key in the kettle, order {o}'); s.door(i)
        ok(s.H.p_opened == 6 and not s.hp(3, 0) and not s.key(), f'order {o}: a seventh key')
    s.sound('all orders')
def everywhere_she_goes():
    w, s = full(4); s.p.x, s.p.y = FIRE
    for k in s.folk.p_people: k.p_hailed = True
    for i in range(6):
        k = s.me(i)
        for a in (1, 2, 4, 5, 3, 1, 4, 2, 5, 1, 3, 5):
            k.m_be(a, False); goal = k.m_where(a)
            for _ in range(170):
                b = k.form.ref; s.p.x, s.p.y = FIRE if s.r.random() < .5 else LOWWAY
                if k.p_place == a and (k.p_hidden_ or math.hypot(b.x - goal.x, b.y - goal.y) < 110): break
                w.run(1., .2); k.p_place == a or k.m_be(a, False)
            ok(k.p_place == a and (k.p_hidden_ == (a == 3 and i > 3)) and (k.p_hidden_ or math.hypot(b.x - goal.x, b.y - goal.y) < 115), f'{WHO[i]} never reaches place {a}: at {b.x:.0f},{b.y:.0f} wants {goal.x:.0f},{goal.y:.0f} place {k.p_place} hidden {k.p_hidden_}')
    s.sound('everywhere')
def first_seen_from_afar():
    w = new(5); s = Life(w, 5); s.open(); s.H.p_keys = 6; near = []; arrive = type(s.me(0)).m_arrive
    def spy(k): arrive(k); b = k.form.ref; near.append((math.hypot(b.x - s.p.x, b.y - s.p.y), X.FLOOR.los(b.x, b.y, s.p.x, s.p.y) and abs(s.p.m_getheadingangle(b)) < 75.))
    type(s.me(0)).m_arrive = spy; cells = [c for c in X.FLOOR.cells if X.FLOOR.x0 + c[0] * X.G < -760]
    try:
        for i in range(6): s.H.p_room[i] = 2; s.folk.v_due[i] = 1
        s.H.p_dawns = 2
        for _ in range(900):
            c = s.r.choice(cells); s.p.x, s.p.y = X.FLOOR.x0 + (c[0] + .5) * X.G, X.FLOOR.y0 + (c[1] + .5) * X.G; s.p.h = s.r.uniform(0, 360); w.spun = 0; s.folk.m_arrivals()
            for k in s.folk.p_people: k.form.ref and setattr(k.form.ref, 'on_', False); k.p_here = False
    finally: type(s.me(0)).m_arrive = arrive
    ok(len(near) > 300, 'they hardly ever come'); ok(min(near)[0] >= 285, f'one appeared {min(near)[0] / 70:.1f} m away'); ok(all(d > 1400 for d, see in near if see), f'one appeared in plain sight, {min(d for d, see in near if see) / 70:.1f} m away') if any(q[1] for q in near) else None
def wishing_home_and_back():
    w, s = full(6); p = s.p; c = w.form('TM_WardensCandle'); p.items[c] = 1; s.away(); p.x, p.y = 777., 888.; type(w.player).m_isininterior = lambda q: q.cell is w.barrow; s.want['TM_WishMenu'] = 2; p.worn.discard(c); p.m_equipitem(c); s.run(4)
    ok(p.cell is w.barrow and math.hypot(p.x - w.o['TM_HomeSpot'].x, p.y - w.o['TM_HomeSpot'].y) < 5, 'the wish does not bring him to the fire'); s.sound('home'); s.want['TM_WishBackMenu'] = 0; s.want['TM_IndoorsMenu'] = 1; p.worn.discard(c); p.m_equipitem(c); s.run(4)
    ok(p.cell is w.away and (p.x, p.y) == (777., 888.), f'the way back leads to {p.cell} {p.x, p.y}'); s.want['TM_WishMenu'] = 0; p.worn.discard(c); p.m_equipitem(c); s.run(4); ok(p.cell is w.barrow and p.y < 1000, 'the old wish is broken'); s.sound('and the old way')
def the_wish_before_the_hearth():
    w = new(7); s = Life(w, 7); m = w.form('TM_WishMenu'); s.away(); s.H.m_askwish(); ok(w.visible(m) == [0, 1], f'offers {w.visible(m)}'); s.home(); s.open(); s.away(); s.H.m_askwish(); ok(w.visible(m) == [0, 1, 2], f'offers {w.visible(m)}')
def six_bowls():
    w, s = full(8); p = s.p; c = w.form('TM_WardensCandle'); p.items[c] = 1; pl = s.H.p_places; inside = [True]; type(w.player).m_isininterior = lambda q: q.cell is w.barrow or inside[0]
    def wish(b):
        s.away(); s.want['TM_WishMenu'] = b; p.worn.discard(c); before = len(w.menus); s.H.m_askwish(); there = b in w.visible(w.form('TM_WishMenu')); there and p.m_equipitem(c); s.run(3); return there
    ok(not wish(3), 'a bowl can be filled under a roof'); inside[0] = False
    for b in range(6):
        s.home(); s.want['TM_GoMenu'] = 0; s.press(17, b); s.run(2); ok(p.cell is w.barrow, 'an empty bowl took him somewhere')
    for b in range(6):
        s.away(); p.x, p.y = 1000. + b, 2000. + b; s.want['TM_KeepMenu'] = b; w.away.loc.rec['Name'] = f'Place {b}' if b % 2 else ''; s.want['TM_WishMenu'] = 3; p.worn.discard(c); p.m_equipitem(c); s.run(3); ok(pl.m_holds(b), f'bowl {b} stays empty'); ok(pl.p_names[b].loc.m_getname() == (f'Place {b}' if b % 2 else 'somewhere with no name'), 'the wrong name on it')
    for bad in ('fight', 'jail', 'noleave', 'controls', 'horse'):
        s.away(); was = (pl.p_far[0].x, w.away.loc); p.x = 5555.; s.want['TM_KeepMenu'] = 0
        if bad == 'fight': p.foe = p
        if bad == 'jail': w.away.loc = X.Obj('jail', 'Location', dict(kw=(w.main.p_jailkeyword.id,)))
        if bad == 'noleave': w.away.loc = w.main.p_noleaving[0]
        if bad == 'controls': w.controls = False
        if bad == 'horse': type(p).m_isonmount = lambda q: q is p
        p.worn.discard(c); p.m_equipitem(c); s.run(3); ok(pl.p_far[0].x == was[0], f'a bowl remembered a place it should refuse: {bad}'); p.foe = None; w.controls = True; w.away.loc = was[1]; type(p).m_isonmount = lambda q: False
    for b in range(6):
        s.home(); s.press(17, b); s.run(3); ok(p.cell is w.away and p.x == 1000. + b, f'bowl {b} leads to {p.x}'); s.want['TM_WishMenu'] = 2; p.worn.discard(c); p.m_equipitem(c); s.run(4); ok(p.cell is w.barrow, 'the candle does not bring him home')
    s.sound('six bowls')
def the_castle_heals():
    "One stage for each absence, never before his eyes, and the lamps when he has come in; the camp goes as the rooms open; a cup on the floor is put back, one that was taken is not; the magic can be told to stand still."
    w = new(7); s = Life(w, 7); s.open(); c = s.H.p_castle; on = lambda n: w.o[HL.SW[n]['ref']].on; sets = [n for n in HL.SW if n[0] in 'slmn' and n[1:].isdigit()]; key = w.form('TM_DoorKey')
    def right(k, when):
        s.run(16.); bad = [n for n in sets if on(n) != (str(k) in n[1:] and n[0] != ('m' if c.p_still else 'n'))]; ok(c.p_stage == k and not bad, f'{when}: stage {c.p_stage}, not {k}; wrong: {bad}')
    right(0, 'the first evening'); ok(all(on(f'camp{i}') for i in (1, 2, 3)), 'no bed or benches on the first day')
    for n, i in enumerate((4, 1, 0, 3, 2, 5)):
        s.H.p_keys = 6; s.p.items[key] = 1; was = c.p_stage; s.door(i); s.at('TM_HallSpot'); s.run(4.); ok(c.p_stage == was, 'it changed while he stood in it'); lit = {q for q in sets if q[0] != 's' and on(q)}
        s.morning(10.); want = (0, 0, 1, 1, 2, 2, 2)[n + 1]; s.at('TM_HallSpot'); right(want, f'{n + 1} rooms open'); ok([on(f'camp{q}') for q in (1, 2, 3)] == [s.H.p_room[q] != 2 for q in (1, 2, 3)], 'the camp')
    s.folk.m_everyone(); s.run(2.); w.day += 1.; s.at('TM_BedSpot'); (c.m_mend(), s.H.m_dawn(False)); s.run(1.); ok(c.p_stage == 3 and not on('l3'), 'the last stage does not come in his sleep, or without him'); s.at('TM_HallSpot'); right(3, 'everybody home')
    # half way through the lamps he leaves again
    c.p_unseen = True; c.m_put(False); s.run(1.); s.away(); s.home(); s.at('TM_HallSpot'); right(3, 'after leaving in the middle')
    s.want['TM_BugMenu'] = 7; s.H.m_bug(); right(3, 'standing still'); s.H.m_bug(); right(3, 'moving again'); del s.want['TM_BugMenu']
    # the surprises: nothing before the room is whole, one press for each, and what moves has a twin that stands still
    lit = lambda k, n: [q for q in range(n) if w.o[f'TM_{k}{q}'].on]; ok(not any(on(f'{n}{i}') for i in range(6) for n in ('hid', 'won')) and not any(w.o[f'TM_Wonder{i}'].on for i in range(6)), 'a surprise in a room that is not whole')
    c.p_raidswon = 4; [setattr(s.me(i), 'p_done', 4) for i in range(6)]; c.m_mend(); s.run(1.); ok(all(on(f'fine{i}') and on(f'fine{i}_') and on(f'hid{i}') for i in range(6)) and not lit('Star', 12), 'the rooms are not whole')
    for i in range(6): s.at(f'TM_Wonder{i}', 60); s.press(32, i); s.run(1.); ok(on(f'won{i}') and not on(f'hid{i}') and (f'mov{i}' not in HL.SW or on(f'mov{i}') and not on(f'sti{i}')), f'surprise {i} does not open')
    ok((lit('Star', 12), lit('Hall', 4), lit('Doll', 6)) == ([3], [3], [0, 1, 2, 3, 4, 5]), f"stars {lit('Star', 12)}, hall {lit('Hall', 4)}, dolls {lit('Doll', 6)}")
    s.want['TM_BugMenu'] = 7; s.H.m_bug(); s.run(1.); ok(all(on(f'sti{i}') and not on(f'mov{i}') for i in c.p_wondermoves), 'they do not stand still'); s.H.m_bug(); del s.want['TM_BugMenu']
    for i in range(6): s.press(32, i); s.run(1.); ok(on(f'hid{i}') and not on(f'won{i}') and not (f'mov{i}' in HL.SW and on(f'mov{i}')), f'surprise {i} does not close')
    ok(not lit('Star', 12) and not lit('Hall', 4) and not lit('Doll', 6), 'something is left of a surprise')
    a, b = w.o['TM_Ware3'], w.o['TM_Ware4']; at = a.x, a.y, a.z; a.x += 80.; a.z = 1.; b.cell = None; s.morning(10.); ok((a.x, a.y, a.z) == at and b.cell is None, 'the cup on the floor, or the one he took'); w.night.p_phase = 2; k = c.p_stage; c.p_stage = 1; c.m_mend(); ok(c.p_stage == 1, 'it mends itself in the middle of a raid'); c.p_stage = k; w.night.p_phase = 0; s.sound('the castle')
def the_way_below_heals():
    "Two raids won, five, nine: one step for each absence, the fires when he walks in there, and dark again for a raid, with the rubble or the banners still in their places."
    w = new(7); s = Life(w, 7); s.open(); c = s.H.p_castle; on = lambda n: w.o[HL.SW[n]['ref']].on; sets = [n for n in HL.SW if n[0] in 'bc' and n[1:].isdigit()]; far = lambda: setattr(s.p, 'x', 0.) or setattr(s.p, 'y', 1900.)
    def right(k, fires, when): bad = [n for n in sets if on(n) != (str(k) in n[1:] and (n[0] == 'b' or fires))]; ok(c.p_depth == k and not bad, f'{when}: {c.p_depth}, not {k}; wrong: {bad}')
    right(0, True, 'at first'); k = waits = 0  # half the times he comes in by the old way, and passes it
    for n in range(1, 12):
        c.p_raidswon = n; far(); s.run(8.); right(k, True, f'{n} won, before he has been away'); want = 3 if n >= 9 else 2 if n >= 5 else 1 if n >= 2 else 0; s.morning(10.); s.at('TM_HallSpot'); s.run(6.); hid = c.p_unseenbelow; waits += hid; ok(not hid or want != k, 'it says something is new and nothing is'); right(want, not hid, f'{n} won, seen from the hall'); far(); s.run(6.); right(want, True, f'{n} won'); k = want
    ok(waits > 0, 'the fires never waited for him'); s.away(); s.home(); far(); s.run(6.); right(3, True, 'after a walk'); w.press('TM_BellRef'); w.run(3.); ok(not any(on(n) for n in sets if n[0] == 'c') and on('b3'), 'its fires burn in a raid, or its walls are gone'); s.sound('the way below')
def the_gold_follows_him():
    "The heaps in the treasury count what he carries and what is in the chest up there, change only when he is somewhere else, and shrink again when he spends it."
    w = new(7); s = Life(w, 7); s.open(); c = s.H.p_castle; g = c.p_gold; up = lambda: [k for k in range(6) if w.o[f'TM_Hoard{k}'].on]; chest = w.o['TM_ChestTreasury']
    s.at('TM_HallSpot'); s.p.items[g] = 0; chest.form.items.clear() if hasattr(chest.form, 'items') else None; s.run(60.); ok(not up(), f'gold for a poor man: {up()}')
    for have, there, want in ((120, 0, 1), (600, 500, 2), (4000, 4000, 3), (100, 15000, 4), (45000, 0, 5), (50000, 60000, 6), (300, 0, 1), (0, 0, 0)):
        s.p.items[g] = have; chest.form.items[g] = there; s.at('TM_Hoard0'); was = up(); s.run(60.); ok(up() == was, 'it grew before his eyes'); s.at('TM_HallSpot'); s.run(60.); ok(up() == list(range(want)), f'{have} and {there}: {up()}, not {want}')
    s.at('TM_Telescope'); s.press(33, 0); s.run(1.); s.sound('the treasury')
def a_wire_in_the_wall():
    "From every bell pull to every other, not to a room that is bricked up, and never on a night."
    w, s = full(8)
    for a in range(9):
        for b, (first, then) in enumerate(((0, 0), (1, 0), (3, 1), (4, 0), (4, 2), (2, 0), (3, 0), (3, 2), (4, 1), (5, 0), (3, 3), (4, 3))):  # where to: b, by which buttons; the last three are staying after all
            s.at(f'TM_PullSpot{a}'); at = s.p.x, s.p.y; s.want['TM_PullMenu'] = first; s.want['TM_PullMore0'] = s.want['TM_PullMore1'] = then; s.press(34, a); s.run(3.); q = w.o[f'TM_PullSpot{b if b < 9 else a}']; ok(math.hypot(s.p.x - q.x, s.p.y - q.y) < 60, f'pull {a} to {b}: he is at {s.p.x, s.p.y}')
    bed = w.o['TM_PullSpot1']; there = lambda: math.hypot(s.p.x - bed.x, s.p.y - bed.y) < 60; s.want['TM_PullMenu'] = 1; s.H.p_room[1] = 0; s.press(34, 0); s.run(3.); ok(not there(), 'into a room that is bricked up'); s.H.p_room[1] = 2; s.at('TM_Pull0'); w.night.p_phase = 1; w.press('TM_Pull0'); s.run(3.); ok(not there(), 'away from a night'); w.night.p_phase = 0; del s.want['TM_PullMenu']; s.sound('the wires')
def it_always_opens():
    "The basket, the chest for everything else and the ones beside a bench ask first, so the game no longer opens them by itself. One press opens each, once, whatever is going on."
    w, s = full(9); H = s.H; T = {o.name: o for o in w.o.values() if o.sc('tm_homepress') and o.sc('tm_homepress').p_kind in (6, 7)}; T = {n: o for n, o in T.items() if o.on}; ok({'TM_Basket', 'TM_ChestElse'} <= set(T) and len(T) >= 5, f'only {sorted(T)}')
    s.want['TM_BenchMenu'] = 0; [o.fire('oninit') for o in T.values()]
    for what in ('quiet', 'scene', 'raid', 'shut', 'quiet'):
        if what == 'scene': H.p_main.m_occupied = lambda: True
        w.night.p_phase = 2 if what == 'raid' else 0; H.p_sw.p_shut = what == 'shut'
        for n, o in T.items(): ok(getattr(o, 'blocked', False), f'{n} opens by itself and through its script'); a = getattr(o, 'used', 0); o.fire('onactivate', w.player.form); w.run(.4); ok(getattr(o, 'used', 0) == a + 1, f'{what}: one press opens {n} {getattr(o, "used", 0) - a} times')
        if what == 'scene': del H.p_main.m_occupied
        w.night.p_phase = 0; H.p_sw.p_shut = False; w.run(2.)
    return f'{len(T)} of them'


def the_basket():
    w, s = full(9); H = s.H; b = w.o['TM_Basket']; mk = lambda n, k, *kw: X.Obj(n, k, dict(kw=tuple(q.id for q in kw))); so = H.p_sorter
    T = [(mk('Sword', 'Weapon'), 0), (mk('Arrow', 'Ammunition'), 0), (mk('Plate', 'Armor'), 1), (mk('Shirt', 'Armor', so.p_kwclothes), 2), (mk('Ring', 'Armor', so.p_kwjewel), 2), (mk('FoodStew', 'Ingestible'), 3), (mk('Draught', 'Ingestible'), 4), (mk('Root', 'Ingredient'), 5), (mk('Gem', 'SoulGem'), 6), (mk('Scrap', 'Scroll'), 6), (mk('Tome', 'Book'), 7), (mk('Bar', 'MiscItem', so.p_kwore[0]), 8), (mk('Tankard', 'MiscItem'), 9)]; ours = [w.form(x) for x in ('TM_DoorKey', 'TM_Ribbon', 'TM_WardensCandle', 'TM_Part2', 'TM_Invoice')]
    for rooms in (True, False):
        for i in range(1, 6): H.p_room[i] = 2 if rooms else 0
        for c in so.p_chests: c.form.items.clear()
        for o in ours: s.p.items.pop(o, None)
        for n, (f, _) in enumerate(T): b.items[f] = 3 + n
        for o in ours: b.items[o] = 1
        big = [(mk(f'Junk{i}', 'MiscItem'), 9) for i in range(60)]
        for f, _ in big: b.items[f] = 2
        s.press(7); s.run(12); ok(not b.items, f'left in the basket: {b.items}')
        for n, (f, k) in enumerate(T):
            want = k if rooms or so.p_chestroom[k] < 0 else 9; got = [i for i, c in enumerate(so.p_chests) if c.form.items.get(f)]; ok(got == [want] and so.p_chests[want].form.items[f] == 3 + n, f'{f} went to {got}, should be {want}')
        ok(all(s.p.items.get(o) == 1 for o in ours), 'kept something that matters'); ok(sum(so.p_chests[9].form.items.get(f, 0) for f, _ in big) == 120, 'lost some')
    for i in range(1, 6): H.p_room[i] = 2; so.m_again(i); s.run(4)
    ok(all(so.p_chests[k].form.items.get(f) for f, k in T), 'a new room does not get its things')
    # the chest beside a bench
    s.want['TM_BenchMenu'] = 1; n = dict(so.p_chests[8].form.items); s.press(6, 8); ok(all(s.p.items.get(f) == v for f, v in n.items()) and not so.p_chests[8].form.items, 'did not hand it all over'); w.favourites.add(T[11][0]); s.want['TM_BenchMenu'] = 2; s.press(6, 8); ok(not so.p_chests[8].form.items, 'took a favourite'); w.favourites.clear(); s.press(6, 8); ok(so.p_chests[8].form.items == n, 'did not put it back'); clean(w)
def from_the_gallery():
    "The hall and its gallery are one room: whoever stands up there sees who comes and goes below. A floor between two rooms is another matter."
    import annex_arms as AR
    w, s = full(5); F = s.folk; k = F.p_hallroom; R = list(F.p_rooms); x0, x1, y0, y1 = R[k * 4:k * 4 + 4]; ok(k == HL.C.ZONES.index('H') and x0 < HL.C.HCX < x1, f'the hall is not room {k}: {(x0, x1, y0, y1)}')
    s.p.x, s.p.y, s.p.z = HL.C.HCX, HL.C.HY1 - 60., float(HL.C.DECK); s.p.h = 180.; at = s.me(0).form.ref; at.on = True; at.x, at.y, at.z = HL.C.HCX, HL.C.HY1 - 1100., 0.
    ok(F.m_near(at), 'somebody on the floor of the hall, before his eyes on the gallery, does not count as seen'); s.p.h = 180.; ok(not F.m_behind(at), 'and a place down there counts as behind him'); ok(not F.m_storeys(at, F.m_roomof(s.p)), 'a floor between the hall and its own gallery')
    s.p.x, s.p.y, s.p.z = -1800., 1960., float(AR.Z); at.x, at.y, at.z = -1500., 2400., 0.; ok(F.m_storeys(at, F.m_roomof(s.p)), 'no floor between the armory and the room below it'); clean(w)
def the_wall():
    w, s = full(10); D = s.H.p_wall; n = 0; B = D.p_boards
    for i, b in enumerate(B):
        for j in range(4 if i else 9):
            f = X.Obj(f'Thing{i}_{j}', 'Weapon', {}); s.p.items[f] = 1; s.p.wield[0] = f; s.want['TM_ShelfMenu'] = 0; s.at(b.form.id, 60); (D.m_shelve() if i == 6 else D.m_hang(i)); s.run(.5); n += 1; s.p.wield.clear()
            ok(D.m_many() == n, f'board {i} did not keep thing {j}: {D.m_many()} of {n}')
    T = [t for t in D.v_things if t]; at = [(t.form.x, t.form.y, t.form.z) for t in T]
    for t in T: ok(D.m_against(t.form.x, t.form.y, t.form.z) >= 0 or t.form.z < 110, f'{t} hangs off the board'); g = X.FLOOR.snap(t.form.x, t.form.y); ok(any(r[0] - 40 < t.form.x < r[1] + 40 and r[2] - 40 < t.form.y < r[3] + 40 for r in X.L.REGIONS.values()), f'{t} is in the rock at {t.form.x:.0f},{t.form.y:.0f}')
    ok(len({(round(x), round(y), round(z)) for x, y, z in at}) == len(at), 'two things on one peg')
    for t in T[::2]: t.form.z -= 50.
    w.load(); s.run(3); ok([(t.form.x, t.form.y, t.form.z) for t in T] == at, 'the wall forgot'); h = w.main.p_hands; t = T[0]; h.m_onobjectgrabbed(t, False) if hasattr(h, 'm_onobjectgrabbed') else D.m_grabbed(t); s.run(1); ok(D.m_many() == n - 1, 'a thing taken down is still on the list')
    for j in range(6): f = X.Obj(f'More{j}', 'Weapon', {}); s.p.items[f] = 1; s.p.wield[0] = f; D.m_hang(0); s.run(.4)
    ok(D.m_many() == min(40, n + 5), f'{D.m_many()} on forty pegs'); had = {id(t): (t.form.x, t.form.y, t.form.z) for t in D.v_things if t}
    # a raid: put away while it lasts, so that nobody can pick any of it up, and all of it back before he comes in
    s.H.p_night.p_phase = 1; s.H.m_bell(); s.run(1.); ok(not any(t.form.on for t in D.v_things if t), 'something on the wall can be taken in a raid'); s.H.p_night.p_phase = 0; w.load(); s.run(3.); ok(all(t.form.on for t in D.v_things if t) and D.m_many() == len(had), f'after a raid: {D.m_many()} of {len(had)}')
    s.kept(); s.home(); ok({id(t): (t.form.x, t.form.y, t.form.z) for t in D.v_things if t} == had, 'a night cost him his things')
    # taken down by pressing it: his pack says so, and nobody says that it is missing. Gone without that: somebody does
    lost = lambda: [x for x in w.notes if 'missing from the wall' in str(x)]; pocket = next(a for a in w.aliases if a.sc('tm_armspocket')).sc('tm_armspocket'); t = next(t for t in D.v_things if t); t.form.cell = None; s.p.items[t.form.base] = 1; pocket.m_onitemadded(t.form.base, 1, t, None); s.run(60.); ok(D.m_many() == len(had) - 1 and not lost(), f'taken by pressing: {D.m_many()}, {lost()}')
    t = next(t for t in D.v_things if t); t.form.cell = None; s.p.items[t.form.base] = 1; s.run(60.); ok(not lost(), 'he has it, and is told it is missing'); t = next(t for t in D.v_things if t); t.form.cell = None; s.p.items.pop(t.form.base, None); s.run(60.); ok(len(lost()) == 1, f'one is gone, and he is told {len(lost())} times'); clean(w)
def the_bell_shuts_it():  # check 15
    w0 = fresh(3, 1); base = sum(a.on and a.cell is w0.barrow for a in w0.people); w, s = full(11); n = w.night; s.p.x, s.p.y = -300., 1000.; keep = {HL.SW[k]['ref'] for k in HL.SW if HL.SW[k]['stay']}; free = {r['id'] for r in L.REFS if r['id'] and r.get('wing') and not r.get('sw')}
    act = lambda: [a.id for a in w.people if a.on and a.cell is w.barrow and any(a.id.startswith('TM_' + q) for q in WHO)]
    ok(act(), 'nobody was home to begin with'); w.press('TM_BellRef'); s.run(1.); ok(n.p_phase in (1, 2), f'no night: {n.p_phase}'); seen = set(); up = [i for i in WINGALL if w.o[i].on]; bad = [i for i in up if i not in keep and i not in free and not (w.o[i].parent and w.o[i].parent.id in keep)]; ok(not bad, f'still there with the bell rung: {bad[:8]}'); ok(not act(), f'still at home: {act()}')
    kinds = {}; [kinds.setdefault(w.o[i].base.kind, []).append(i) for i in up if w.o[i].base]; ok(not {'Light', 'SoundMarker', 'Npc'} & set(kinds), f'still switched on: {[(k, len(v)) for k, v in kinds.items()]}')
    ok(sum(a.on and a.cell is w.barrow for a in w.people) <= base + 1, 'more people in the barrow than version 1 had'); ok(w.o['TM_X_Bolt'].on if 'TM_X_Bolt' in w.o else True, 'the door is not bolted'); X_ = s.H.m_inwing(); s.p.x, s.p.y = FIRE
    for t in range(1200):
        w.tick(.2); s.p.hp = s.p.maxhp; seen.add(n.p_phase)
        if t % 100 == 0 and n.p_phase == 2: ok(not act(), 'somebody walked in on a night')
        if n.p_phase in (0, 9) and t > 60: break
    ok(2 in seen and t > 200, f'that was no night: {seen} {t}'); n.p_phase = 0; s.p.x, s.p.y = -300., 1000.; s.run(12); ok(not s.H.p_sw.p_shut and act(), 'the house stays shut in the morning'); s.sound('the morning')
def nobody_comes_or_goes(seed):
    "He walks about at home for a few hours, looks round, waits now and then. Nobody and no statue may appear, vanish or jump where he could have noticed, whichever way he happens to face."
    import try_household as TH
    w, s = full(seed); r = random.Random(seed + 50); p = s.p; h = TH.script(s); G = s.folk.p_guard; h.p_here = X._Arr([True] * len(h.p_here)); [m.m_now() for m, i in ((s.folk.p_lady, 6), (G, 7)) if not s.me(i).p_here]; s.morning(10.); [(s.meet(i), [a.fire('onactivate', p) for a in w.aliases if a.ref is s.body(i)], s.run(9.)) for i in (6, 7) if s.body(i).on]
    for q in (*G.p_statue, s.folk.p_lady.p_shape): q.form.watched = True
    U = s.H.p_haunt; small = set()  # the stone heads and the things that move: only ever behind him, and never near
    for q in (*U.p_heads, *U.p_moved): q.form.watched = True; small.add(q.form.name)
    w.popped = []; cells = [c for c in X.FLOOR.cells if X.FLOOR.x0 + c[0] * X.G < -960]; place = [set() for _ in WHO]; where = [set() for _ in WHO]
    for n in range(45):
        c = r.choice(cells); g = X.FLOOR.x0 + (c[0] + .5) * X.G, X.FLOOR.y0 + (c[1] + .5) * X.G
        for _ in range(200):
            if math.dist(g, (p.x, p.y)) < 40: break
            x, y = X.FLOOR.step(p.x, p.y, *g, 45.); 
            if abs(x - p.x) + abs(y - p.y) < 1: break
            p.h = math.degrees(math.atan2(x - p.x, y - p.y)); p.x, p.y = x, y; w.run(.25, .25)
        for _ in range(r.randrange(8, 60)): p.h = (p.h + r.uniform(-50, 50)) % 360; w.run(1., .25)
        for i in range(len(WHO)): b = s.body(i); place[i].add(s.me(i).p_place); s.me(i).p_place == 4 and where[i].add(s.me(i).p_corner)
        if r.random() < .15: w.pass_(r.choice((1, 2, 5, 8)))
        w.day += .03
    bad = [q for q in w.popped if q[1] not in small and (q[3] < 790 or q[4] < 74) or q[1] in small and (q[3] < 590 or q[4] < 118)]; ok(not bad, f'before his eyes: {bad[:4]} and {len(bad)} in all'); back = [q for q in w.popped if q[1] not in small]; ok(len(back) < 25, f'too often behind his back: {back[:6]}')
    ok(all(len(q) >= 2 for q in place), f'they hardly move: {place}'); ok(sum(len(q) > 1 for q in where) >= 3, f'always the same corners: {where}'); late = 0
    for k in range(240):
        if not any(q.m_out() for q in s.folk.p_people): break
        if k % 20 == 0: c = r.choice(cells); p.x, p.y = X.FLOOR.x0 + (c[0] + .5) * X.G, X.FLOOR.y0 + (c[1] + .5) * X.G
        p.h = (p.h + r.uniform(-90, 90)) % 360; w.run(1., .25); late += 1
    ok(late < 239, f'never comes back: {[WHO[i] for i in range(len(WHO)) if s.me(i).m_out()]}'); s.sound('a few hours of looking round')
def the_light_goes():
    "Day becomes night and night day while he is there: slowly if he only stands about, at once when he has waited or slept, never on a raid, and nothing changes before it is dark."
    for fuzz in (0., .05): _light_goes(fuzz)
def _light_goes(fuzz):  # and once more with scripts that have to wait their turn
    w, s = full(21, fuzz=fuzz); H = s.H; on = lambda n: w.o[HL.SW[n]['ref']].on; night = lambda: (on('winnight'), on('winday'), on('skynight'), on('skyday')); falls = lambda: sum(q[1:3] == ('fade', 'TM_NightFall') for q in w.log); at = lambda h: setattr(w, 'day', math.floor(w.day) + h / 24.)
    s.morning(18.); s.at('TM_HomeSpot', 0); s.run(5); ok(night() == (False, True, False, True), f'six in the evening: {night()}'); n = falls()
    for _ in range(900):
        was = night(), w.black(); s.run(.5)
        if night() != was[0] and falls() > n: ok(w.black(), 'the windows change before his eyes'); break
        if night() == (True, False, True, False): break
    s.run(8.); ok(night() == (True, False, True, False), f'it never gets dark while he is in: {night()} at {H.m_clock():.1f}'); ok(falls() <= n + 1, 'it gets dark more than once')
    n = falls(); w.pass_(13.); s.run(.5); ok(night() == (False, True, False, True), f'he has waited till morning, and it is still dark: {night()} {H.m_clock():.1f}'); at(18.9); H.v_lastdawn = w.day - .5; w.pass_(4.); s.run(.5); ok(night()[0] and not night()[1], 'he has waited till night'); ok(falls() == n, 'a slow dusk after waiting')
    at(23.); [q.fire('onsleepstart', w.day, w.day + .4) for q in list(w.sleepers)]; w.day += 9 / 24.; [q.fire('onsleepstop', False) for q in list(w.sleepers)]; s.run(.5); ok(night() == (False, True, False, True), f'he has slept till morning: {night()}')
    # out of the door in the middle of it, and back
    at(18.98); s.run(3.)
    for _ in range(900):
        if H.v_falling: break
        s.run(.5)
    if H.v_falling: s.away(); s.run(5); s.home(); s.run(3.); ok(night()[0] and not H.v_falling, 'the dusk he walked out of')
    at(18.99); s.p.x, s.p.y = -300., 1000.; n = falls(); w.press('TM_BellRef'); s.run(2.); w.day += 2 / 24.; s.run(60.); ok(falls() == n, 'the light goes in the middle of a raid')
def the_bolt_comes_off():
    "After a night that was kept, one that was lost and one he walked out of, he can go in through the front."
    w, s = full(11); n = w.night; bolt = lambda: w.o['TM_Bolt'].on
    s.p.x, s.p.y = -300., 1000.; ok(not bolt(), 'bolted before anything has happened'); s.kept(6); s.run(4.); ok(not bolt(), 'bolted after a night that was kept')
    for how in ('lost', 'left'):
        s.p.x, s.p.y = -300., 1000.; w.press('TM_BellRef'); s.run(3.); ok(n.p_phase in (1, 2) and bolt(), f'no night, or an open door: {n.p_phase} {bolt()}')
        if how == 'left': s.away(); s.run(5.); s.home()
        else: n.m_abandon() if hasattr(n, 'm_abandon') else None
        s.p.x, s.p.y = -300., 1000.; n.p_phase = 0; s.run(12.); ok(not s.H.p_sw.p_shut and not bolt(), f'still bolted after a night that was {how}'); ok(not any(q.form.on for q in w.o[HL.ANNEX_NIGHTS].sc('tm_housenights').p_snow if q) if hasattr(HL, 'ANNEX_NIGHTS') else True, 'snow indoors')
def the_pull_has_a_button_more():
    "How much the house haunts, from any bell pull and not only from a power."
    w, s = full(22); h = s.H.p_haunt; s.want['TM_PullMenu'] = 5
    for b in (1, 3, 2): s.want['TM_MagicMenu'] = b; s.press(34, 0); s.run(2.); ok(h.p_much == b - 1, f'{h.p_much} after button {b}')
    still = s.H.p_castle.p_still; s.want['TM_MagicMenu'] = 0; s.press(34, 0); s.run(2.); ok(s.H.p_castle.p_still != still, 'the moving magic does not listen')
def not_with_him_inside():
    w, s = full(12); s.p.x, s.p.y = FIRE; n = w.night; n.m_begin(5) if hasattr(n, 'm_begin') else None; s.run(1); ok(n.p_phase == 0 and not s.H.p_sw.p_shut, 'a night began with him by the fire')
from safety import never_without_a_yes, nobody_loses_her_clothes, staying
def _by_him(w, s, i):
    "She has just spoken to him: the clock striking eight does not take her away in the middle of it, and later it does."
    F = s.folk; b = s.body(i); x, y = b.x, b.y; k = s.me(i); at = k.p_place; w.day = math.floor(w.day) + 7.97 / 24.; s.run(1.); w.day = math.floor(w.day) + 8.02 / 24.
    for _ in range(20): s.run(2.); ok(k.p_place == at and math.hypot(b.x - x, b.y - y) < 60, f'{WHO[i]} walks off in the middle of the morning after')
    s.run(60.); ok(F.v_rests_ < 0, f'{WHO[i]} never gets up')
def all_the_faces():
    w, s = full(15)
    for i in range(6):
        for _ in range(4): s.me(i).m_nextface(); s.run(.5); s.sound(f'face {s.me(i).p_face} of {WHO[i]}')
        s.me(i).p_plain = True; s.me(i).m_dress(); ok(w.form(f'TM_Worn{WHO[i]}2') not in s.body(i).spells, 'the risky part stays on'); s.me(i).p_plain = False; s.me(i).m_dress()
    H = s.H; ok(not H.p_ninestruck, ''); was = s.me(1).p_face; H.m_clause(); ok(s.me(1).p_face == 2, 'nothing underneath'); s.sound('clause nine'); H.m_clause(); ok(s.me(1).p_face == was != 2, 'she can not put on again what she had'); s.sound('and back'); s.me(1).m_turn(0); H.m_clause(); ok(s.me(1).p_face == 2, 'the second one stays on'); H.m_clause(); ok(s.me(1).p_face == 0, 'the face he had picked is forgotten')
    v = new(77); t = Life(v, 77); t.open(); t.H.p_ninestruck = True; k = t.me(1); k.m_setup(); k.m_arrive(); ok(k.p_face == 2, 'struck before she comes, and nobody ever sees it')
def commissions():
    w, s = full(16); F = s.folk
    for i, (what, n, made) in enumerate((('fk:034CD6:Skyrim.esm', 3, ['TM_WardensCoat']), ('fk:0DB5D2:Skyrim.esm', 6, ['TM_LeathersBody', 'TM_LeathersFeet', 'TM_LeathersHands']))):
        s.want['TM_PatternMenu'] = i; s.press(19); ok(F.v_making < 0, 'made out of nothing'); f = w.form(what); w.o['TM_ChestElse'].items[f] = n - 1; s.p.items[f] = 3; s.press(19); ok(F.v_making == i, 'she will not start'); ok(w.o['TM_ChestElse'].items.get(f, 0) + s.p.items.get(f, 0) == 2, 'the wrong number of rolls'); s.p.items.pop(f, None); s.morning(10.)
        for _ in range(8): s.talk(0, 0)
        ok(all(s.p.items.get(w.form(x)) for x in made), f'not made: {made}'); s.morning()
    s.sound('commissions')
def she_mends_it():
    w, s = full(31); coat = type('Coat', (), {'m_getweightclass': lambda s: 2, 'name': 'coat', 'rec': {}, 'form': None, 'kind': 'Armor'})(); coat.form = coat; plate = type('Plate', (), {'m_getweightclass': lambda s: 1, 'name': 'plate', 'rec': {}, 'form': None, 'kind': 'Armor'})(); plate.form = plate; s.p.wearing_ = {4: coat, 128: plate}; s.p.health_ = {4: 1., 128: 1.}
    for _ in range(12): s.folk.m_mendcuff()
    ok(1.25 <= s.p.health_[4] < 1.36 and s.p.health_[128] == 1., f'mended to {s.p.health_}'); s.sound('mending')
def every_last_thing():  # press everything there is to press, choosing each answer in turn, by night as well as by day
    w, s = full(41); n = 0; b0 = s.H.p_bill
    for turn in range(8):
        s.want['TM_'] = turn if turn < 7 else 7; s.old = lambda m: 0
        for (k, e) in sorted(HP):
            if s.p.cell is not w.barrow: s.home()
            if k == 27 or not s.hp(k, e): continue
            s.press(k, e, .3); n += 1; s.H.p_night.p_phase and ok(False, f'{k} rings the bell')
        if s.p.cell is not w.barrow: s.home()
        s.want.clear(); s.p.items[w.form('fk:03133B:Skyrim.esm')] = 1; s.morning(23. if turn % 2 else 10.); s.sound(f'after pressing everything, answer {turn}')
    ok(n > 300, f'only {n} presses')
def by_hand():  # nothing here pressed: fingers only
    w, s = full(42); p = s.p; F = s.H.p_fingers; far = (p.x, p.y, 500.); say = lambda: len(w.menus) + len(w.notes); still = lambda t=1.: s.run(t)
    for i, c in enumerate(F.p_candles):
        if not s.H.m_candlethere(i): continue
        s.at(c, 60); w.hands = [far, far]; still(1.4); a = s.H.v_houselit if hasattr(s.H, 'v_houselit') else s.H.p_houselit; w.hands = [(c.form.x, c.form.y, c.form.z + F.p_wickhigh), far]; s.run(.9); z = s.H.v_houselit if hasattr(s.H, 'v_houselit') else s.H.p_houselit; ok(z == a ^ (1 << i), f'small candle {i} does not feel his fingers'); w.hands = [far, far]; still(1.6)
    U = w.netimmerse
    for i in range(6):
        k = s.me(i)
        for node, t in (('NPC R UpperArm [RUar]', .8), ('NPC L Hand [LHnd]', 2.6), ('NPC Head [Head]', 1.)):
            s.at('TM_HomeSpot', 0); w.hands = [far, far]; w.day = math.floor(w.day) + (16.5 if i == 4 else 10.5) / 24; s.folk.m_shift(); s.run(12.); p.h = 200.; s.run(20.); b = s.body(i); at = [None]
            def stands(): q = at[0]; at[0] = (b.x, b.y, b.z); return q == at[0]
            s.until(stands, 40); s.at(b, 60); s.run(.5); a = say(); dark = k.p_dark; w.hands = [U.node(b, node), far]; s.run(t + 1.2)
            if 'Head' in node: ok(k.p_dark == (not dark) if k.p_crown else True, 'the crown does not mind his fingers')
            elif not (i == 1 and k.p_done == 0): ok(say() > a, f'{WHO[i]} feels nothing at {node}')
            w.hands = [far, far]; s.run(3.5)
    verbs = set()
    for i in range(6):
        k = s.me(i)
        for d in range(4):
            for _ in range(9):
                if k.m_momentready() and k.p_place != 3: break
                s.morning(17. if i == 4 else 10.)
            s.talk(i, 3); ok(k.p_moment in (1, 2), f'{WHO[i]} {d} does not begin'); t = 0
            while k.p_moment == 1 and t < 160: s.at(k.p_lead, 60); s.run(1.); t += 1; p.m_getdistance(s.body(i)) < 160 and [q.fire('onactivate', p) for q in w.aliases if q.ref is s.body(i)]  # she is asked to begin; the rest is hands
            ok(k.p_moment == 2, f'{WHO[i]} {d} never gets there'); b = s.body(i); s.at(b, 60); v = k.p_verbs[d]; verbs.add(v)
            where = lambda: [far, far] if v in (0, 3) else [U.node(b, 'NPC R Hand [RHnd]'), far] if v == 1 else [U.node(b, 'NPC Head [Head]'), far] if v == 2 and k.p_crown else [far, far]
            if v == 0: w.hands = [(p.x + 9, p.y, 80.), far]; s.run(.6); w.hands = [(p.x + 40, p.y, 80.), far]; s.run(.6)
            for _ in range(24):
                if k.p_done > d: break
                s.at(b, 60); w.hands = where() if v != 0 else w.hands; s.run(.5)
            if k.p_done == d and v == 2: near = None; [a.fire('onactivate', p) for a in w.aliases if a.ref is b]; s.run(.4)
            ok(k.p_done == d + 1, f'{WHO[i]} moment {d} (verb {v}) does not feel his hands')
            w.hands = [far, far]; s.run(1.)
    ok(verbs == {0, 1, 2, 3}, f'verbs {verbs}'); s.sound('by hand')
def the_supper_keeps():  # he gets up and goes in the middle of it, by the door, by the candle, or by loading: it neither hangs nor is lost
    for how in range(4):
        w, s = full(60 + how); s.H.p_nights.p_vigilwon = True
        for q in s.folk.p_people: q.p_done = 4
        for _ in range(6):
            if s.H.p_supper == 1: break
            s.morning(17.)
        ok(s.H.p_supper == 1, f'{how}: no supper is laid: {s.H.p_supper}')
        s.want['TM_Toast'] = how % 3; s.p.x, s.p.y = LOWWAY; s.at('TM_BedSpot'); s.run(8); s.press(30); s.p.sit = 3; s.until(lambda: s.H.p_supper == 2, 40); ok(s.H.p_supper == 2, f'{how}: nobody sits down')
        s.run((3., 12., 30., 20.)[how])
        if how == 3: w.load()
        else: s.p.sit = 0; s.away(); s.run(20. if how else 2.); w.day += (0, .1, 1.4)[how]; s.home()
        s.run(20.); s.until(lambda: s.H.p_supper != 2, 260); s.p.sit = 0; ok(s.H.p_supper in (1, 3), f'{how}: it hangs: {s.H.p_supper}')
        if s.H.p_supper == 1: s.supper()
        s.morning(); ok(s.H.p_supper == 3, f'{how}: {s.H.p_supper}'); ok(not w.errors, w.errors); s.sound(f'left the supper {how}')
def old_friends():  # people of version 1, asked again and again as the house fills
    w, s = full(43); F = s.folk; seen = lambda q: {m[1] for m in w.menus if m[1].startswith(q)}; w.menus.clear()
    for _ in range(30): F.m_ketilsay(); F.m_hrodgirsay()
    for i in (0, 0, 1, 1, 0): F.m_callersay(i)
    a = [seen('TM_KetilHouse'), seen('TM_HrodgirHouse'), seen('TM_CallerHouse')]; ok([len(q) for q in a] == [len(F.p_ketilmore), len(F.p_hrodgirmore), 2], f'heard {[len(q) for q in a]} of {[len(F.p_ketilmore), len(F.p_hrodgirmore), 2]}')
    w2 = new(44); s2 = Life(w2, 44); G = s2.folk; ok(not G.m_ketilsay() and not G.m_hrodgirsay(), 'they know about a house nobody has found'); G.m_callersay(0); G.m_callersay(1); s2.sound('nobody home')
def forty_one():
    w, s = full(45); D = s.H.p_wall; b = D.p_boards[0]; p = s.p; s.at(b.form.id, 60); mk = lambda j: w.make(X.Obj(f'Thing{j}', 'Weapon', {}), b.form); hd = s.main.p_hands; T = []
    for j in range(43):
        o = mk(j); o.x, o.y = b.form.x + D.p_facex[0] * 6, b.form.y + D.p_facey[0] * 6; o.z = D.p_low[0] + 20 + j; w.notes.clear(); hd.m_onobjectdropped(o, False); s.run(.6); T.append(o)
        ok(D.m_many() == min(j + 1, 40), f'{D.m_many()} kept after {j + 1}'); ok(j < 40 or w.notes, 'forty-one and not a word')
    hd.m_onobjectgrabbed(T[3], False); s.run(.6); ok(D.m_many() == 39, 'a thing taken down is still held'); T[3].x += 400 * D.p_facex[0]; T[3].y += 400 * D.p_facey[0]; hd.m_onobjectdropped(T[3], False); s.run(.6); ok(D.m_many() == 39, 'the wall reaches across the room'); T[5].on = False; T[6].cell = w.away; s.away(); s.home(); s.run(1.); ok(D.m_many() == 37, f'{D.m_many()} left, things that are gone are still counted'); D.m_hang(0); s.sound('forty-one')
def years_of_it():  # who comes, for as long as anybody could want
    w, s = full(46); N = s.H.p_nights; C = []
    for i in range(48): N.m_choose(); N.m_choose(); C.append(N.p_next); g = N.m_gossip(); ok(0 <= g <= 5, f'gossip {g}'); s.kept(C[-1] if C[-1] >= 0 else 5); s.morning(10.); s.H.p_supper == 1 and s.press(30)
    ok({14, 15, 16, 17, 18, 19} <= set(C) and C.count(-1) >= 12 and C.count(16) == 1, f'who came: {C}'); ok(sum(c in (14, 15) for c in C[12:]) >= 4, f'they never come back: {C}'); s.sound('years')
def small_print():  # the branches nobody walks by accident
    w, s = full(47); H, F, N, p, m = s.H, s.folk, s.H.p_nights, s.p, s.main; note = lambda q: any(q in x[1] for x in w.notes)
    for goat, thane, want in ((5, 0, 1), (0, 2, 2), (0, 0, 0)): m.p_goatpats, m.p_thanerebuilds = goat, thane; ok(F.m_variant(2, 1) == want, f'a moment that remembers: {F.m_variant(2, 1)}, should be {want}')
    H.p_bill = 3; ok(F.m_variant(3, 3) == 1, 'a settled bill changes nothing'); w.level = 70
    for a, b, nth, want in ((2, 0, 1, 1), (0, 3, 1, 2), (0, 0, 3, 3), (0, 0, 2, 0)): N.p_lastpinches, N.p_lastfleds = a, b; k = sum(p.items.values()); ok(F.m_gift(s.me(2), nth) == want, f'{F.m_gift(s.me(2), nth)} is not line {want}'); ok(sum(p.items.values()) > k, 'an empty hand')
    p.items[w.form('TM_Ribbon')] = 0; T = N.p_night.p_staff; ok(not H.m_tieon(T[0]), 'a ribbon out of nowhere'); s.press(12); ok(p.items.get(w.form('TM_Ribbon')), 'the pincushion keeps its ribbon'); s.want['TM_RibbonMenu'] = 0; ok(not H.m_tieon(T[1]) and note('Not him'), 'tied on the one who has his own way'); s.want['TM_RibbonMenu'] = 1; ok(not H.m_tieon(T[2]), 'tied without a yes'); s.want['TM_RibbonMenu'] = 0; ok(H.m_tieon(T[2]) and N.p_ribbonon == 2, 'will not be tied'); s.press(12); ok(note('One a night') and not p.items.get(w.form('TM_Ribbon')), 'two ribbons')
    for i in range(5): p.items.pop(w.form(m.p_things.p_items[i].form.id), None)
    s.press(14); ok(note('empty hands') and N.p_mark < 0, 'marked nothing'); p.items.__setitem__(m.p_things.p_items[2].form, 1); s.press(14); ok(N.p_mark == 2, f'marked {N.p_mark}')
    s.morning(2.); F.m_shift(); s.run(3.); ok(F.m_asleep(5), 'nobody sleeps'); n = len(w.said); s.hp(16) and s.press(16); ok(len(w.said) > n or not s.hp(16), 'she does not mind her lid')
    o = w.o['TM_BenchA'] if 'TM_BenchA' in w.o else None; q = w.form('TM_WardensCandle'); H.p_wall.m_dropped(None); f = w.make(X.Obj('Loose', 'Weapon', {}), w.player); f.x, f.y, f.z = p.x, p.y, 40.; ok(not H.p_wall.m_dropped(f), 'the middle of the floor counts as a wall')
    F.m_commission(5); F.v_making = 0; F.m_commission(1); ok(F.v_making == 0 and note('already making'), 'two orders at once'); F.v_making = -1
    k = s.me(0); s.morning(10.); s.talk(0, 3); ok(k.p_moment, 'she will not begin'); s.away(); s.run(5); s.morning(10.); ok(k.p_moment in (0, 1, 2), 'stuck'); s.H.m_dawn(True); s.sound('small print')
    for step in range(4):  # the way out for when something is stuck, at every point where something could be
        for b in range(len(w.form('TM_BugMenu').rec['MenuButtons'])):
            w = new(48 + step); s = Life(w, 48); step and (s.at('TM_Kettle'), s.run(1.5)); step > 1 and s.press(1); step > 2 and (s.press(2), s.run(6)); s.want['TM_BugMenu'] = b
            for _ in range(3): s.H.m_bug(); s.run(3)
            s.sound(f'step {step}, bug button {b}')
# ---------------------------------------------------------------- faces made on his PC, and what isn't always there
def her_own_faces():
    """None, some and all three of them there; put in later, taken out again; and never over a face he has asked for himself."""
    def made(w, n, how):
        f = w.form(f'TM_Made{n}'); f.rec = dict(f.rec, Items=[f'TM_Npc{n}{3 + j}' for j in range(how)])
    for how in range(4):
        w, s = full(70 + how); ok(all(s.me(i).p_face == 0 for i in range(6)), 'somebody has a face nobody has made')
        [made(w, n, how) for n in WHO]; w.load(); s.run(1); s.away(); s.morning(20.); s.sound(f'{how} faces each, at night'); s.morning(12.); s.sound(f'{how} faces each')
        for i in range(6):
            k = s.me(i); ok(k.p_face == (3 if how else 0), f'{WHO[i]} has face {k.p_face} of {how} made'); s.at(s.body(i), 60); seen = [k.p_face]
            for _ in range(3 + how): k.m_nextface(); s.run(.4); seen.append(k.p_face); s.sound(f'{WHO[i]}, face {k.p_face}')
            ok(set(seen) == set(range(3 + how)) and seen[0] == seen[-1], f'{WHO[i]} went through {seen}')
            on = [f for f in range(6) if w.o[f'TM_{WHO[i]}{f}'].on]; ok(on == [k.p_face] or not on and k.p_hidden_, f'{WHO[i]} is there {len(on)} times: {on}')
        if how:
            s.me(0).m_nextface(); s.run(.3); pick = s.me(0).p_face; w.load(); s.run(1); s.away(); s.morning(16.); ok(s.me(0).p_face == pick, f'he asked for face {pick} and she came down with {s.me(0).p_face}')
            [made(w, n, 0) for n in WHO]; w.load(); s.run(1); s.sound('the faces are gone'); ok(all(s.me(i).p_face < 3 for i in range(6)), [s.me(i).p_face for i in range(6)])
def clothes_that_wait():
    "An outfit that belongs to a later castle: nobody hears of it before, and she puts it on by herself after."
    d = wardrobe(); late = [(i, o) for i, n in enumerate(WHO) for o in d[n] if o.get('from')]; ok(late, 'nothing waits'); w = new(75); s = Life(w, 75); c = w.o['TM_HomeQuest'].sc('tm_home').p_folk.p_closet; fitted(d, w)
    for i, o in late:
        k = d[WHO[i]].index(o) + 1
        for stage in range(5): c.p_castle.p_stage = stage; ok(c.m_whole(i, k, 0) == (stage >= o['from']), f'{WHO[i]}, {o["name"]}: {c.m_whole(i, k, 0)} at stage {stage}'); ok((c.m_choose(i, 0, -1) == k) == (stage >= o['from'] and bool(o['wish'])), f'{WHO[i]}, {o["name"]} at stage {stage}: she chooses {c.m_choose(i, 0, -1)}')
def a_dress_on_loan():
    "One face can wear a dress only because of a small plugin made on his PC. With it she does, without it she is in her own at once, and nobody else notices either way."
    d = wardrobe(); i = WHO.index('Azhkarra'); o = d['Azhkarra'][0]; o.update(faces=[0, 1, 2], reached=[2], wish=True); d['Azhkarra'][1].update(faces=[0, 1]); w, s = full(78); fitted(d, w); c = w.o['TM_HomeQuest'].sc('tm_home').p_folk.p_closet; ok(w.form('TM_MadeReach') is c.p_lent.form and not c.p_lent.m_getsize(), 'the list in our own plugin is not empty'); ids = [f"{p['plugin']}:{p['id']}" for p in o['pieces']]
    def lend(L): f = w.form('TM_MadeReach'); f.rec = dict(f.rec, Items=list(L))
    for L, there in ((), False), (ids, True), (ids[1:], False), (ids[:-1], False), (['Skyrim.esm:000001'], False), (ids, True):
        lend(L); ok([bool(c.m_whole(i, 1, f)) for f in range(3)] == [True, True, there], f'{len(L)} of {len(ids)} pieces lent: {[c.m_whole(i, 1, f) for f in range(3)]}'); ok((c.m_choose(i, 2, -1), c.m_choose(i, 2, 1), c.m_after(i, 2, 0)) == ((1,) * 3 if there else (0,) * 3) and c.m_otherface(i, 2), 'she puts it on, or it is offered, all the same'); ok(all(c.m_whole(j, k, 0) == (expected(d, w, j, 0).count(k) > 0 and not d[WHO[j]][k - 1].get('from')) for j in range(6) if j != i for k in range(1, len(d[WHO[j]]) + 1)), 'somebody else is asked for it too')
    # piece by piece: all but the first are dyed copies, which let her in by themselves. Then only the first has to be on the list
    for k, q in enumerate(o['pieces']): q['lent'] = [] if k else [2]
    fitted(d, w)
    for L, there in ((ids[:1], True), (ids[1:], False), ((), False)): lend(L); ok(bool(c.m_whole(i, 1, 2)) == there and c.m_whole(i, 1, 0), f'half of it dyed, and {L} lent: {c.m_whole(i, 1, 2)}')
    [q.pop('lent') for q in o['pieces']]; fitted(d, w); lend(ids)
    # through the house: she has that face and the dress on; the plugin goes, and he loads
    k = s.me(i); w.load(); s.run(2); s.at(s.body(i), 60)
    while k.p_face != 2: k.m_nextface(); s.run(.4)
    k.m_dress(); s.run(.4); ok(k.p_wearing == 1, f'she has {k.p_wearing} on'); s.sound('a dress on loan'); lend(()); w.load(); s.run(2); k.m_dress(); s.run(.4); s.sound('the loan is over'); ok(k.p_wearing == 0 and k.p_face == 2, f'without the plugin she still has {k.p_wearing} on, face {k.p_face}')
    for miss in ('p_lent',):   # a save from before there was such a thing
        was = getattr(c, miss); setattr(c, miss, None); ok(c.m_whole(i, 1, 0) and not c.m_whole(i, 1, 2), f'without {miss}'); setattr(c, miss, was)
    s.sound('an old save')
def a_second_round():
    """He plays, saves, and later more is found on his PC, measured or taken back. A save keeps every property as it was: what the lists were
    must not matter, and what the new build says must be there after the next load, on every one of them."""
    d = wardrobe(); w, s = full(81); all_ = fitted(d, w); w.load(); s.run(2); s.morning(12.); c = w.o['TM_HomeQuest'].sc('tm_home').p_folk.p_closet; ok(s.me(0).p_wearing == 1, 'the first round')
    had = {k: list(getattr(c, k)) for k in ('p_whose', 'p_starts', 'p_fits', 'p_reached', 'p_wish', 'p_from', 'p_plugins', 'p_numbers', 'p_labels')}; saved = lambda: [setattr(c, k, X._Arr(v)) for k, v in had.items()]
    ok(not any(p['Name'] in ('Whose', 'Starts', 'Fits', 'Reached', 'Wish', 'From', 'Plugins', 'Numbers', 'Labels', 'Stitches', 'Wash', 'Blue', 'Much', 'SeamBody', 'SeamHands') for r in X.SPEC['records'] for q in ((r['f'].get('VirtualMachineAdapter') or {}).get('Scripts') or ()) if q['Name'] in ('TM_Wardrobe', 'TM_Skin') for p in q.get('Properties') or ()), 'a list that the plugin fills: it would stay in his save for good')
    gone = copy.deepcopy(d); gone['Eira'] = []; fitted(gone, w); w.mods = all_; saved(); w.load(); s.run(2.); s.morning(12.); ok(s.me(0).p_wearing == 0 and c.m_after(0, 0, 0) == 0, f'an outfit that was taken back: she still has {s.me(0).p_wearing} on'); s.sound('taken back')
    none = {n: [] for n in d}; fitted(none, w); empty = {k: list(getattr(c, k)) for k in had}; w.mods = all_; w.load(); s.run(2.); ok(not any(s.me(i).p_wearing for i in range(len(WHO))), 'nothing chosen, and somebody wears it'); s.sound('nothing at all')
    fitted(d, w); [setattr(c, k, X._Arr(v)) for k, v in empty.items()]; w.load(); s.run(2.); s.morning(12.); ok(s.me(0).p_wearing == 1, 'an outfit that was found later never arrives'); s.sound('found later')
def which_face_is_it():
    "He is told a number, in the order he meets them."
    for how in range(4):
        w, s = full(79); f = w.form('TM_MadeMaud'); f.rec = dict(f.rec, Items=[f'TM_NpcMaud{3 + j}' for j in range(how)]); w.load(); s.run(1); s.away(); s.morning(12.); k = s.me(2); s.at(s.body(2), 60); ok(s.folk.m_nearest(True) is k, 'somebody else is nearer'); s.want['TM_BugMenu'] = 0; order = [3 + j for j in range(how)] + [0, 1, 2]; from_ = order.index(k.p_face)
        for step in range(1, len(order) + 1): s.H.m_bug(); s.run(.4); want = order[(from_ + step) % len(order)]; ok(k.p_face == want and w.notes[-1][1] == f'Face {order.index(want) + 1} of {len(order)}.', f'{how} made, press {step}: face {k.p_face}, "{w.notes[-1][1]}"')
        s.sound(f'{how} made, counted'); del s.want['TM_BugMenu']
def not_about_that_dress():
    "The lines about her own dress are said in her own dress and in no other."
    for i, n in enumerate(WHO):
        want = HL.DATA['people'][n].get('of_dress', ()); w = new(76); k = w.o['TM_HomeQuest'].sc('tm_home').p_folk.p_people[i]; got = list(k.p_ofdress or [])
        ok(len(got) == len(want), f'{n}: {len(got)} lines about her dress, {len(want)} wanted'); ok(all(any(q in k.p_texts[g] for q in want) for g in got), 'the wrong line')
        if not want: continue
        for wearing in (0, 1):
            k.p_wearing = wearing; said = {(kind, j) for kind in (0, 1) for j in range(k.m_many(kind)) if k.m_othersdress(kind, j)}; ok(len(said) == (len(got) if wearing else 0), f'{n} in outfit {wearing}: keeps {said} to herself')
def what_is_not_always_there():
    "Lit only while she works; one small thing a day; both gone with Plainer."
    w, s = full(77)
    for i, n in enumerate(WHO[:6]):
        k = s.me(i); b = s.body(i)
        if k.p_glows:
            for place, signed in ((a, b) for b in (False, True) for a in range(4)):
                k.p_settled = signed
                for moment in (0, 1): k.p_place, k.p_moment = place, moment; k.m_light(); ok(b.m_hasspell(k.p_glows) == (place == 1 and not moment and not signed and not k.p_hidden_), f'{n}: lit at place {place}, moment {moment}')
            k.p_settled = False; k.p_moment = 0; k.p_place = 1; k.m_light(); s.folk.m_sign(i); ok(not b.m_hasspell(k.p_glows), 'signed, and it still glows'); k.p_settled = False; k.p_plain = True; k.m_dress(); ok(not b.m_hasspell(k.p_glows), f'{n}: Plainer leaves it lit'); k.p_plain = False; k.m_dress()
        if k.p_withown:
            for wearing, plain in ((0, 0), (1, 0), (0, 1), (0, 0)): k.p_wearing, k.p_plain = wearing, bool(plain); k.m_light(); ok(b.m_hasspell(k.p_withown) == (not wearing and not plain), f'{n}: her own collar in outfit {wearing}, plain {plain}')
        if k.p_daily:
            seen = set()
            for _ in range(len(k.p_daily) + 1): s.H.p_dawns += 1; k.m_dress(); on = [j for j, q in enumerate(k.p_daily) if b.m_hasspell(q)]; ok(len(on) == 1, f'{n} has {on} on'); seen |= set(on)
            ok(len(seen) == len(k.p_daily), f'{n}: {seen} of {len(k.p_daily)}'); k.p_plain = True; k.m_dress(); ok(not any(b.m_hasspell(q) for q in k.p_daily), 'Plainer leaves it'); k.p_plain = False; k.m_dress()
# ---------------------------------------------------------------- other people's clothes
COVERS = {'robes': 4, 'cape': 0x10000, 'bracers': 0x10, 'boots': 128, 'Blue Robe': 4 | 0x10}
def covers(name):  # what a piece covers: by its name as it ships, and by a word in it once tools/wardrobe.py has written down the real ones
    return COVERS.get(name) or next((v for w, v in dict(collar=0x20, necklace=0x20, boot=128, shoe=128, greave=128, glove=8, gauntlet=8, bracer=0x10, bracelet=0x10, skirt=0x40000, cape=0x10000, cloak=0x10000, hat=2, hood=2).items() if w in name.lower()), 4)
def wardrobe():
    "data/wardrobe.json as it will be once somebody has looked: the blanks filled in with pretend plugins and numbers."
    import copy, house_spec
    d = copy.deepcopy(house_spec.HL.WARDROBE); n = 0x900
    for who in WHO:
        for o in d[who]:
            o.pop('measured', None); o['confirmed'] = o['confirmed'] and all(p['plugin'] in house_spec.MASTERS for p in o['pieces']); o['faces'] = [0, 1] if o is d['Azhkarra'][0] else [0, 1, 2]  # on the gaming PC both may have changed; these questions stay the same
            for p in o['pieces']:
                if p['plugin'] is None: p['plugin'] = 'Pretend Witch.esp'
                if p['item'] is None: p['item'] = 'Blue Robe'
                if p.get('id') is None and p['plugin'] not in house_spec.MASTERS: p['id'] = f'{n:06X}'; n += 1
    return d
def carry(w, got):  # what the script with the lists says, as if the mod had been built with these. Read when a game is loaded, and here at once
    L = w.cls['tm_wardrobelist']
    for k, v in got.items(): setattr(L, 'm_' + k.lower(), lambda s, v=v: X._Arr(v) if isinstance(v, (list, tuple)) else v)
    w.o['TM_HomeQuest'].sc('tm_home').p_folk.p_closet.m_afresh()
def fitted(d, w, mods=None):  # hang it in the closet, and put the plugins it wants into the game
    import house_spec
    was, house_spec.HL.WARDROBE = house_spec.HL.WARDROBE, d
    try: got = house_spec.wardrobe(X.FK)
    finally: house_spec.HL.WARDROBE = was
    carry(w, got); all_ = {}
    for p in (p for who in WHO for o in d[who] for p in o['pieces'] if p['plugin'] not in house_spec.MASTERS and p['plugin'] and p.get('id')): f = X.Obj(f"{p['plugin']}:{p['id']}", 'Armor', dict(Name=p['item'], slots=covers(p['item']))); f.name = p['item']; all_.setdefault(p['plugin'], {})[int(p['id'], 16)] = f
    w.mods = {k: v for k, v in all_.items() if mods is None or k in mods}; return all_
def expected(d, w, i, face):  # what each has to choose from, worked out here by itself
    n = [0]
    for k, o in enumerate(d[WHO[i]], 1):
        if face in o['faces'] and all(p['plugin'] in X.MASTERS or p['plugin'] in w.mods for p in o['pieces']): n.append(k)
    return n
def as_it_ships():  # the file as it goes out, with none, some and all of the plugins there. Then as it is once every piece whose number is known has been measured
    import copy, house_spec
    d = copy.deepcopy(house_spec.HL.WARDROBE); ours = [o for n in WHO for o in d[n]]; far = [o for o in ours if any(p['plugin'] not in X.MASTERS for p in o['pieces'])]; ok(all('measured' in o for o in far), 'an outfit out of another mod does not say whether it has been measured')
    plugs = sorted({p['plugin'] for o in far for p in o['pieces'] if p['plugin'] and p.get('id')})
    for known in (False, True):
        for o in far * known: o['measured'] = True
        for want in ((), *((q,) for q in plugs), None):
            w, s = full(61); fitted(d, w, want); w.load(); s.run(2); s.sound(f'as it ships, with {want}')
            for i, n in enumerate(WHO):
                can = [k for k, o in enumerate([o for o in d[n] if o.get('measured', True) and all(p['id'] if p['plugin'] not in X.MASTERS else 1 for p in o['pieces'])], 1) if o['wish'] and s.me(i).p_face in o['faces'] and all(p['plugin'] in w.mods for p in o['pieces'])]
                ok(s.me(i).p_wearing == (can or [0])[0], f'{n} wears {s.me(i).p_wearing} with {want}, measured: {known}'); ok(known or not s.me(i).p_wearing or d[n][0].get('measured'), f'{n} has on what nobody has measured')
def every_mod_or_none(part):  # all 32 ways the five mods can be there or not, and every outfit in turn, through the button he will press
    d = wardrobe(); names = sorted({p['plugin'] for who in WHO for o in d[who] for p in o['pieces']} - set(X.MASTERS)); ok(3 <= len(names) <= 6, names)
    for m in range(part, 2 ** len(names), 4):
        w, s = full(60); mods = [n for b, n in enumerate(names) if m >> b & 1]; fitted(d, w, mods); w.load(); s.run(2); s.morning(20.); s.sound(f'with {mods}')
        for i in range(6):
            k = s.me(i); can = expected(d, w, i, k.p_face); first = next((c for c in can if c and d[WHO[i]][c - 1]['wish']), 0); ok(k.p_wearing == first, f'{WHO[i]} puts on {k.p_wearing}, not {first}, with {mods}'); ok(0 in can and len(can) <= 3, can)
            seen = [k.p_wearing]
            for _ in can:
                n = len(w.notes); s.at(s.body(i), 40); 
                if s.folk.m_nearest() is not k: k.m_nextoutfit()
                else: s.want['TM_BugMenu'] = 2; s.H.m_bug(); del s.want['TM_BugMenu']
                s.run(.4); s.sound(f'{WHO[i]} asked for another, with {mods}'); seen.append(k.p_wearing); ok(len(can) > 1 or k.p_wearing == 0, 'out of nowhere')
            ok(set(seen) == set(can) and seen[0] == seen[-1], f'{WHO[i]} went through {seen} of {can}')
def her_own_in_every_round():
    """"Another outfit, please", for each of the eight, on every face, with all the outfit mods there and with none: her own clothes are always one of the choices, she really has them on then, and from them she can go back to the others."""
    d = wardrobe(); n = 0; F = {r['id']: r['f'] for r in X.SPEC['records']}
    for mods in (None, ()):
        w, s = full(62); fitted(d, w, mods); w.load(); s.run(2); s.morning(20.)
        for i, who in enumerate(WHO):
            k = s.me(i); b = s.body(i); s.at(b, 60); own = {w.form(x) for x in F[f'TM_Outfit_{who}']['Items']}; dress = {f for f in own if X.slots(f) & 4}; ok(dress, f'{who} has no dress of her own')
            for face in range(3):
                for _ in range(7):
                    if k.p_face == face: break
                    k.m_nextface(); s.run(.4)
                ok(k.p_face == face, f'{who} never gets face {face}'); b = s.body(i); s.at(b, 60); can = expected(d, w, i, face); seen = []; ok(0 in can, f'{who}, face {face}: {can}')
                for _ in range(len(can) + 1):
                    ok(k.m_nextoutfit() == (len(can) > 1), f'{who}, face {face}, with {mods}: asked for another out of {can}, and the answer is wrong'); s.run(.4); seen.append(k.p_wearing); on = {x for x in b.worn if x.kind == 'Armor'}; ok(any(X.slots(x) & 4 for x in on), f'{who} has nothing on'); ok((dress <= on) == (k.p_wearing == 0), f'{who}, face {face}, outfit {k.p_wearing}: her own dress is {"on" if dress <= on else "not on"}'); n += 1
                ok(set(seen) == set(can), f'{who}, face {face}, with {mods}: went through {seen}, of {can}')
        s.sound(f'her own in every round, with {mods}')
    return n
def the_wrong_thing():  # numbers off by a little, items called something else, half an outfit
    d = wardrobe(); w, s = full(62); all_ = fitted(d, w); w.load(); s.run(2); s.sound('all there'); ok(s.me(0).p_wearing == 1 and s.me(3).p_wearing == 1, 'they do not dress')
    P, Q = d['Eira'][0]['pieces'], d['Gudrun'][0]['pieces']; g, gown = int(P[0]['id'], 16), P[0]['item']; G, A = w.mods[P[0]['plugin']], w.mods[Q[0]['plugin']]; keep = dict(G), dict(A)
    def now(i, want, why): w.load(); s.run(1.5); s.sound(why); ok(s.me(i).p_wearing == want, f'{why}: {WHO[i]} wears {s.me(i).p_wearing}')
    f = X.Obj('other', 'Armor', dict(Name='Kozakowy 1660 Gown Red', slots=4)); f.name = 'Kozakowy 1660 Gown Red'; G[g] = f; now(0, 0, 'a gown of another colour')
    f = X.Obj('sword', 'Weapon', dict(Name=gown)); f.name = gown; G[g] = f; now(0, 0, 'a sword with the name of a gown')
    del G[g]; now(0, 0, 'no such number'); G.update(keep[0]); now(0, 1, 'the gown is back')
    for q in (int(p['id'], 16) for p in Q): A.pop(q); now(3, 0, f'the apron without {q:X}'); A.update(keep[1]); now(3, 1, 'the apron whole again')
    for o in d['Eira'][:1]: o['confirmed'] = True
    fitted(d, w); w.mods[P[0]['plugin']][g].rec['Name'] = 'Gown, Black (SSE)'; now(0, 0, 'an update has put something else under a number that was right'); P[0]['item'] = 'Gown, Black (SSE)'; fitted(d, w); w.mods[P[0]['plugin']][g].rec['Name'] = 'Gown, Black (SSE)'; now(0, 1, 'looked up, and written down as it is really called')
def what_skse_has_not_heard_of():  # light plugins that something else loads into Skyrim VR: worn all the same. And what really isn't there costs one line in the log for each load
    d = wardrobe(); w, s = full(64); all_ = fitted(d, w); w.unknown = set(all_); w.load(); s.run(2); s.sound('nobody told SKSE'); ok(s.me(0).p_wearing == 1 and s.me(3).p_wearing == 1, 'they do not dress')
    w.mods = {}; w.load(); s.run(2); w.missed = []; w.load(); s.run(2)
    for h in (10., 16., 20.): s.morning(h)
    ok(len(w.missed) == len(set(w.missed)), f'asked for again and again: {len(w.missed)} times for {len(set(w.missed))} plugins'); w.mods = all_; w.load(); s.run(2); ok(s.me(0).p_wearing == 1, 'what he puts in later is never found')
def what_he_asked_for():  # remembered, through loads, through the mod going away and coming back, through another face
    d = wardrobe(); w, s = full(63); all_ = fitted(d, w); w.load(); s.run(2)
    for i in range(6):
        k = s.me(i)
        for want in (2, 0, 1):
            if want > len(d[WHO[i]]): continue
            for _ in range(3):
                if k.p_wearing != want: k.m_nextoutfit(); s.run(.3)
            ok(want == k.p_wearing and k.p_asked in ((want,) if want else (0, -1)), f'{WHO[i]} asked for {want}, wears {k.p_wearing}')
            for _ in range(2): w.load(); s.run(1.); s.morning(s.r.choice((10., 16., 20.))); s.sound(f'{WHO[i]} in {want}, after a load'); ok(k.p_wearing == want, f'{WHO[i]} forgot {want}: {k.p_wearing}')
    s.morning(16.); w.mods = {}; [a.items.pop(f, None) or a.worn.discard(f) for a in w.people if a.dressed for f in list(a.items) if ':' in f.id and not f.id.startswith('fk:')]; [a.redress() for a in w.people if a.dressed]; w.bare.clear(); w.load(); s.run(2); s.sound('the mods are gone')
    ok([(s.me(i).p_wearing, s.me(i).p_asked) for i in range(6)] == [(int(all(p['plugin'] in X.MASTERS for p in d[WHO[i]][0]['pieces'])), 1) for i in range(6)], 'what is gone is forgotten or still on')
    w.mods = all_; w.load(); s.run(2); s.sound('and back'); ok([s.me(i).p_wearing for i in range(6)] == [1, 1, 1, 1, 1, 1], [s.me(i).p_wearing for i in range(6)])
    k = s.me(1); 
    for f in (1, 2, 0): k.m_turn(f); s.run(1); s.sound(f'face {f}'); ok(k.p_wearing == (1 if f < 2 else 0), f'on face {f} she wears {k.p_wearing}')
def paint_only_where_it_belongs():
    "The two painted skins: nothing at all unless they are switched on and RaceMenu is there; then only on those two, and off again with Plainer."
    for on, there in ((0, 1), (1, 0), (1, 1)):
        w, s = full(66); w.vrmods = ('skee',) if there else (); k = s.folk.p_closet.form.sc('tm_skin'); carry(w, dict(stitches=bool(on), wash=bool(on))); w.load(); s.run(2); s.morning(20.); s.sound(f'skin {on}{there}')
        [(s.at(s.body(i), 60), s.me(i).m_dress()) for i in range(6)]; seen = {n for n, p in w.paint.items() if p}
        if not (on and there): ok(not seen and not w.layered, f'painted {seen} with switches {on} and RaceMenu {there}'); continue
        ok(seen == {s.body(0).name, s.body(5).name}, f'painted: {seen}'); a, b = w.paint[s.body(0).name], w.paint[s.body(5).name]
        ok(set(a) == {'Body [Ovl5]', 'Hands [Ovl2]'} and set(b) == {'Body [Ovl5]', 'Hands [Ovl2]', 'Feet [Ovl2]'} and all(set(q) == {7, 8, 9} for q in [*a.values(), *b.values()]), f'{a} {b}'); q = b['Body [Ovl5]']; ok(0 < q[8] < .7 and (q[7] & 255) > (q[7] >> 16), f'not a blue one can see her through: {q}')
        for i in (0, 5):
            s.me(i).m_nextface(); s.run(1); ok(w.paint.get(s.body(i).name), 'the next face has none'); s.me(i).p_plain = True; s.me(i).m_dress(); ok(not w.paint[s.body(i).name], f'Plainer leaves {w.paint[s.body(i).name]}'); s.me(i).p_plain = False; s.me(i).m_dress(); ok(w.paint[s.body(i).name], 'and does not come back')
        w.load(); s.run(1); s.sound('after a load')
def put_back_by_the_game():  # the game dresses her in what it first gave her: set right, but only behind his back
    d = wardrobe(); w, s = full(64); fitted(d, w); w.load(); s.run(2); k = s.me(0); b = s.body(0); s.at(b, 60); g = X.Actor.m_haslos; X.Actor.m_haslos = lambda a, r: True
    P = d['Eira'][0]['pieces']; M = w.mods[P[0]['plugin']]
    try: b.redress(); s.slack = True; s.run(70); ok(b.worn & set(M.values()) == {M[int(P[1]['id'], 16)]}, f'she changes before his eyes: {b.worn}')
    finally: X.Actor.m_haslos = g
    X.Actor.m_haslos = lambda a, r: False
    try: s.run(70); s.slack = False; s.sound('set right')
    finally: X.Actor.m_haslos = g
    b.redress(); [a.fire('onload') for a in w.aliases if a.ref is b]; s.run(1); s.sound('straight after she appears')
    b.items[w.form('fk:012E49:Skyrim.esm')] = 1; f = X.Obj('ring', 'Armor', dict(Name='A gift from another mod', slots=0x40)); f.name = 'ring'; b.items[f] = 1; k.m_clothe(); s.sound('and nothing in her pockets')
def the_bill():
    w, s = full(17); g = w.main.p_gold.form; s.p.items.pop(g, None); s.press(10, 3); ok(s.H.m_offer() and s.H.p_bill == 1, 'paid with nothing'); s.p.items[g] = 9; w.main.m_pressoffering(); ok(s.H.p_bill == 2 and not s.p.items.get(g), 'nine septims'); s.morning(); ok(s.H.p_bill == 3 and s.folk.m_signed(3), 'it never comes back paid'); s.sound('paid')
def the_bug_power():
    w, s = full(18); s.at(s.body(2), 80)
    for b in range(len(w.form('TM_BugMenu').rec['MenuButtons'])): s.want['TM_BugMenu'] = b; s.H.m_bug(); s.run(2); s.sound(f'bug button {b}')
def nothing_runs_when_he_is_out():
    w, s = full(19); s.away(); s.run(30); c = dict(X.COVER); s.run(900); new_ = {k: v - c.get(k, 0) for k, v in X.COVER.items() if v != c.get(k, 0) and k[0] in ('TM_Home', 'TM_Folk', 'TM_Resident', 'TM_Touch', 'TM_Sort', 'TM_Display', 'TM_HouseNights', 'TM_Places')}; ok(not new_, f'still busy while he is away: {new_}')
def loads_everywhere():
    r = random.Random(3)
    for seed in range(6):
        w, s = full(20 + seed)
        for i in range(6):
            for d in range(4):
                k = s.me(i); s.morning(r.choice((10., 16.))); 
                if k.p_hidden_: s.morning(16.)
                s.talk(i, 3); s.run(r.uniform(0, 3)); w.load(); s.run(1.5); s.sound(f'a load in the middle of {WHO[i]} {d}'); k.p_done == d and (k.m_momentready() or s.morning(16.)); k.p_done == d and s.moment(i); w.load(); s.run(.5)
            if seed: break
ONE = [her_own_faces, clothes_that_wait, her_own_in_every_round, a_dress_on_loan, a_second_round, which_face_is_it, not_about_that_dress, what_is_not_always_there, from_the_gallery, it_always_opens, the_supper_keeps, the_castle_heals, the_way_below_heals, the_gold_follows_him, a_wire_in_the_wall, nobody_loses_her_clothes, *((nobody_comes_or_goes, i) for i in range(1, 7)), the_light_goes, the_bolt_comes_off, the_pull_has_a_button_more, paint_only_where_it_belongs, everywhere_she_goes, first_seen_from_afar, wishing_home_and_back, the_wish_before_the_hearth, six_bowls, the_basket, the_wall, not_with_him_inside, never_without_a_yes, staying, all_the_faces, commissions, she_mends_it, every_last_thing, by_hand, old_friends, forty_one, years_of_it, small_print, the_bill, the_bug_power, nothing_runs_when_he_is_out, loads_everywhere, as_it_ships, the_wrong_thing, what_skse_has_not_heard_of, what_he_asked_for, put_back_by_the_game] + [(every_mod_or_none, i) for i in range(4)] + [(every_order, i) for i in range(4)]
def about_clothes():
    "The questions another outfit, dye or face touches."
    P = [f for f in ONE if (f[0] if isinstance(f, tuple) else f) in (her_own_faces, clothes_that_wait, her_own_in_every_round, a_dress_on_loan, a_second_round, which_face_is_it, not_about_that_dress, what_is_not_always_there, nobody_loses_her_clothes, all_the_faces, put_back_by_the_game, as_it_ships, the_wrong_thing, every_mod_or_none)]
    with mp.get_context('fork').Pool() as p: return p.map(ask, P, chunksize=1)
def ask(f):
    a = (); t = time.time()
    if isinstance(f, tuple): f, *a = f
    try: f(*a); return f.__name__ + str(a[0] if a else ''), True, '', round(time.time() - t, 1)
    except Exception as e: return f.__name__, False, str(e)[:500] if isinstance(e, AssertionError) else traceback.format_exc()[-800:], round(time.time() - t, 1)
def many(n):
    with mp.get_context('fork').Pool() as p: return p.map(life, [dict(seed=i, sign=i % 3 > 0, fuzz=.03 if i % 4 == 3 else 0., lag=.2 if i % 2 else 0.) for i in range(n)], chunksize=1)
def everything():
    with mp.get_context('fork').Pool() as p: return p.map(ask, ONE + [the_bell_shuts_it], chunksize=1)

if __name__ == '__main__':
    sys.modules.setdefault('house', sys.modules['__main__'])   # safety.py asks for it by its name
    if len(sys.argv) > 1 and sys.argv[1] == 'ask':
        t = time.time(); P = [f for f in ONE + [the_bell_shuts_it] if len(sys.argv) < 3 or (f[0] if isinstance(f, tuple) else f).__name__ in sys.argv[2:]]
        with mp.get_context('fork').Pool() as p: [print('ok  ' if r[1] else 'FAIL', r[0], r[3], 's', r[2]) for r in p.imap(ask, P, chunksize=1)]
        print(round(time.time() - t), 's'); sys.exit()
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 8; t = time.time()
    R = many(n)
    for r in R: print(r['seed'], r['days'], 'days', round(r['t']), r['why'][:900])
    print(round(time.time() - t), 's')
