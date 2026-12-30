"""The candle, raised inside: every bell pull, the way back, and how the house should be. Every rule there is for it, tried in the simulator."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT + '/tools']; os.chdir(ROOT)
import annex_indoors as A, castle as C, house, world as X
from odds import ok
WAY = ((0, 0), (1, 0), (3, 1), (4, 0), (4, 2), (2, 0), (3, 0), (3, 2), (4, 1))  # which buttons lead to each bell pull
OURS, FIRST, THEN, BACK, HOW = 'TM_IndoorsMenu', 'TM_PullMenu', 'TM_PullMore', 'TM_WishBackMenu', 'TM_MagicMenu'
ROOMS = {n: ((r[0] + r[1]) / 2, (r[2] + r[3]) / 2, C.Z0.get(n, 0)) for n, r in C.HOUSE.items()}


class Home:
    "Somebody at home with the candle in his pack."
    def __init__(h, seed=6, back=True, days=1, **k):
        h.w, h.s = house.full(seed, days, **k); h.p, h.H, h.main = h.s.p, h.s.H, h.s.main; h.it = h.w.o[A.QUEST].sc('tm_indoors'); h.c = h.w.form('TM_WardensCandle'); h.p.items[h.c] = 1; h.far = h.w.o['TM_ReturnSpot']; h.way(back); [k.m_letgo() for k in h.s.folk.p_people]; h.at(); h.s.run(1.)
    def way(h, on): h.H.p_cangoback = on; f = h.far; f.cell, f.x, f.y, f.z = h.w.away, 777., 888., 9.
    def at(h, x=None, y=None, z=0.): x, y = house.FIRE if x is None else (x, y); p = h.p; p.cell = h.w.barrow; p.x, p.y, p.z = float(x), float(y), float(z); h.w.moved()
    def want(h, **k):
        for a in (OURS, FIRST, THEN + '0', THEN + '1', BACK, HOW, 'TM_HandyMenu', 'TM_WishMenu'): h.s.want.pop(a, None)
        h.s.want.update({OURS: 3, FIRST: 6, HOW: 6, BACK: 1, 'TM_WishMenu': 1}); h.s.want.update({dict(ours=OURS, first=FIRST, then=THEN, back=BACK, how=HOW, small='TM_HandyMenu', out='TM_WishMenu')[a]: b for a, b in k.items()})
    def to(h, k, ours=0): h.want(ours=ours, first=WAY[k][0], then=WAY[k][1])
    def up(h, t=3.):
        "He takes the candle in hand. What was asked of him and said to him since."
        n, m = len(h.w.menus), len(h.w.notes); h.p.worn.discard(h.c); h.p.m_equipitem(h.c); h.s.run(t); return [q[1] for q in h.w.menus[n:]], [q[1] for q in h.w.notes[m:]]
    def ours(h, t): return [q for q in t if any(k in q for k in ('flame', 'come steady', 'wire', 'candle'))]  # the others may talk as much as they like
    def there(h, k): q = h.w.o[f'TM_PullSpot{k}']; p = h.p; return p.cell is h.w.barrow and math.hypot(p.x - q.x, p.y - q.y) < 60 and abs(p.z - q.z) < 60
    def out(h): return h.p.cell is h.w.away and (h.p.x, h.p.y) == (777., 888.)
    def has(h): return h.p.items.get(h.c) == 1 and h.c in h.p.worn
    def spot(h): return h.p.cell, h.p.x, h.p.y, h.p.z


def every_place():
    "From every room, both floors, the tower and both waters, to every bell pull; two boxes at most without a way back, three with one."
    h = Home(); w, H = h.w, h.H; b = w.o['TM_BathQuest'].sc('tm_bath'); mid = lambda q: ((q[0] + q[1]) / 2, (q[2] + q[3]) / 2, b.p_level - 60.); most = {False: 0, True: 0}; n = 0
    starts = {**ROOMS, 'the hot water': mid(b.p_hot), 'the cold water': mid(b.p_chill), **{f'pull {k}': (q.x, q.y, q.z) for k in range(9) for q in [w.o[f'TM_PullSpot{k}']]}}
    for i, (name, at) in enumerate(starts.items()):
        for k in range(9) if name.startswith('pull') or 'water' in name else (i % 9, (i + 4) % 9):
            for back in (False, True):
                h.way(back); h.at(*at); h.to(k); m, t = h.up(2.2); n += 1
                ok(h.there(k), f'from {name} to bell pull {k}: he is at {h.spot()}, asked {m}, told {t}'); ok(m[:1 + back] == [OURS, FIRST][1 - back:] and all(q in (OURS, FIRST) or q.startswith(THEN) for q in m), f'asked {m}'); ok(H.p_cangoback == back and h.far.cell is w.away, 'the way back is lost on the way'); ok(h.has(), 'the candle is lost, or out of his hand'); ok(not h.ours(t), f'told {t}')
                most[back] = max(most[back], len(m)); ok(not h.main.p_walk.p_moving, 'still being moved')
    ok(most == {False: 2, True: 3}, f'boxes: {most}'); h.s.sound('every place'); return f'{len(starts)} places to raise it, {n} walks, {most[False]} boxes at most, {most[True]} with a way back'


def the_way_back():
    "Only when there is one, once, in one box; never lost by looking; and from the pool as well as from the tower."
    h = Home(); H = h.H
    for at in (house.FIRE, ROOMS['O'], ROOMS['BH'], ROOMS['AR']):
        h.at(*at); h.way(True); h.want(ours=1); m, t = h.up(); ok(h.out() and not H.p_cangoback and m == [OURS] and not t, f'back from {at}: {h.spot()}, asked {m}, told {t}'); ok(h.has(), 'the candle stays behind'); h.at()
    h.want(); h.way(True); was = h.spot(); m, t = h.up(); ok(h.spot() == was and H.p_cangoback and m == [OURS] and not t, f'never mind: {m} {t}')
    h.way(False); m, t = h.up(); ok(h.spot() == was and m == [FIRST] and not t, f'without a way back he is asked {m}')
    # the whole round, as he would do it: from outside, home by the candle, about the house, and back
    h.w.player.__class__.m_isininterior = lambda q: q.cell is h.w.barrow; h.s.away(); h.p.x, h.p.y = 431., 77.; h.want(out=2); h.up(4.); ok(h.p.cell is h.w.barrow and H.p_cangoback, 'he does not come home'); h.to(4); h.up(); ok(h.there(4), 'not up the tower'); h.want(ours=1); h.up(); ok(h.p.cell is h.w.away and (h.p.x, h.p.y) == (431., 77.), f'back to {h.spot()}'); h.s.home(); h.s.sound('there and back')
    return 'one box, and he is where he was'


def the_same_as_a_bell_pull():
    "The bell pull and the candle do the same to him, to somebody who is with him and to his hands; nothing else in the world is touched."
    out = []
    for by in ('pull', 'candle'):
        h = Home(9, back=False); w, p = h.w, h.p; mate = w.make(X.Obj('mate', 'Npc', dict(Configuration={}, Factions=[], Packages=[])), p, actor=True); mate.fac.add(w.form('fk:05C84E:Skyrim.esm')); h.at(-2230., 1475.); mate.x, mate.y, mate.z = p.x + 60, p.y, 0.; sword = X.Obj('sword', 'Weapon', {}); p.items[sword] = 1; p.worn |= {sword, h.c}; w.log.clear(); n = len(w.heard)
        h.to(3); w.press('TM_Pull0') if by == 'pull' else h.up(0.); h.s.run(4.); ok(h.there(3), f'{by}: he is not there')
        out.append((h.spot()[1:], (mate.cell.id, mate.x, mate.y, mate.z, mate.moves, mate.on), sorted(f.name for f in p.worn), dict(p.items) and sorted((f.name, k) for f, k in p.items.items()), [q[1] for q in w.log if q[1] == 'fade'], [q[1] for q in w.heard[n:] if 'brass' in q[1] or 'walk' in q[1].lower()]))
    ok(out[0] == out[1], f'not the same: {[(a, b) for a, b in zip(*out) if a != b]}'); return 'the same walk, the same sounds, and whoever is with him is left to the game in both; his hands are as they were'


def refused():
    "Everything a bell pull refuses, and what else would go wrong: one short line, or nothing at all on a raid night."
    h = Home(12); w, s, p, H = h.w, h.s, h.p, h.H; v = h.main.p_voice; lines = set()
    def no(what, say=1, back=(True, False), at=house.FIRE):
        for b in back:
            for ours in (0, 1, 2) if b else (0,):
                h.way(b); h.at(*at); h.to(3, ours); was = h.spot(); m, t = h.up(); t = h.ours(t); ok(h.spot() == was and not m, f'{what}: he is moved, or asked {m}'); ok(len(t) == say, f'{what}: told {t}'); ok(H.p_cangoback == b and h.has(), f'{what}: the way back or the candle is lost'); lines.update(t)
    for ph in (1, 2, 3, 4, 5, 6, 7, 9, 10): w.night.p_phase = ph; h.way(True); h.want(ours=1); was = h.spot(); m, t = h.up(.7); w.night.p_phase = 0; ok(h.spot() == was and not m and not t, f'phase {ph}: {m} {t}')
    s.run(4.); shut = H.p_sw.p_shut; H.p_sw.p_shut = True; m, t = h.up(.7); H.p_sw.p_shut = shut; ok(not m and not t, 'with the bolt on')
    wolf = w.make(X.Obj('wolf', 'Npc', dict(Configuration={}, Factions=[], Packages=[])), w.away_spot, actor=True); p.foe = wolf; no('in a fight'); p.foe = None
    for a in ('sit', 'sleep'): setattr(p, a, 3); no(a); setattr(p, a, 0)
    # what somebody has begun with him holds him only as long as he is near it. From the other end of the house the candle does what a bell pull does
    lead = s.me(0).p_lead.form; keep = lead.cell, lead.x, lead.y, lead.z; b = s.body(0)
    def yes(what, at, how=None):
        for back in (True, False):
            h.way(back); h.at(*at); h.to(3); how and how(); m, t = h.up(); ok(h.there(3) and not h.ours(t), f'{what}: a bell pull would take him, and the candle says {t}')
        h.way(True); h.at(*at); h.want(ours=1); how and how(); m, t = h.up(); ok(h.out() and not h.ours(t), f'{what}: no way back, {t}'); h.at(); s.run(.5)
    def begun(k): lead.cell, lead.x, lead.y, lead.z = b.cell, b.x, b.y, b.z; s.me(0).p_moment = k
    for k in (1, 2): begun(k); no(f'moment {k}', at=(b.x, b.y)); s.me(0).p_moment = 0; yes(f'moment {k}, and he is up in the tower', ROOMS['O'], lambda: begun(k)); s.me(0).p_moment = 0
    lead.cell, lead.x, lead.y, lead.z = keep
    seat = s.folk.p_seats[0].form; H.p_supper = 2; no('the supper', at=(seat.x, seat.y)); H.p_supper = 0
    def laid(): H.p_supper = 1; s.folk.v_sitting = True
    yes('the table is laid, everybody sits there, and he has not come yet', ROOMS['O'], laid); H.p_supper = 0; s.folk.v_sitting = False
    # somebody talks to him; somebody talks at the other end of the hall; nobody talks
    k = s.me(0); mouth = k.p_mouth.form; h.at(); mouth.cell = w.barrow; mouth.x, mouth.y, mouth.z = p.x + 90., p.y, 100.; v.m_keep(k.p_mouth, 99.); no('in the middle of her sentence'); mouth.x += 700.; h.way(False); h.to(3); h.up(); ok(h.there(3), 'he has to wait for people at the other end of the hall'); v.m_hush(); h.at()
    h.way(False); h.to(1); H.p_room[1] = 0; was = h.spot(); m, t = h.up(); ok(h.spot() == was and len(t) == 1 and 'bricked' in t[0], f'into a room that is bricked up: {t}'); H.p_room[1] = 2; lines.update(t)
    # below, on the other side of the curtain, it is as deaf as ever
    for q in ((-300., 1000.), (100., 300.), (-480., 1000.)): h.way(True); h.at(*q); h.want(ours=1); was = h.spot(); m, t = h.up(); ok(h.spot() == was and not m and not t, f'below: {m} {t}')
    # twice at once: one walk
    h.at(); h.way(False); h.to(3); h.up(.8); ok(h.main.p_walk.p_moving, 'he is not on his way'); m, t = h.up(3.); ok(h.there(3) and not m and not t, f'while he is being moved: {m} {t}')
    ok(all(len(q) <= 80 and '!' not in q for q in lines), f'{lines}'); s.sound('all the refusals'); return f'{len(lines)} short lines, nothing at all on a raid night'


def before_the_hearth():
    "The plaster is down and the hearth is cold: a light in his hand, and not one box. And when the story is long over, raising it doesn't begin it again."
    w = house.new(22); s = house.Life(w, 22); H = s.H; h = Home.__new__(Home); h.w, h.s, h.H, h.p, h.main = w, s, H, s.p, s.main; h.it = w.o[A.QUEST].sc('tm_indoors'); h.c = w.form('TM_WardensCandle'); h.p.items[h.c] = 1; h.far = w.o['TM_ReturnSpot']
    s.at('TM_Kettle'); s.run(1.5); H.p_step == 1 and s.press(1); ok(H.p_step == 2, f'step {H.p_step}'); goals = list(w.goals); h.way(False)
    for at in (house.FIRE, ROOMS['H'], ROOMS['G']): h.at(*at); h.to(3); n = len(w.heard); was = h.spot(); m, t = h.up(); ok(not m and not h.ours(t) and h.spot() == was and not [q for q in w.heard[n:] if 'brass' in str(q[1]) or 'pull' in str(q[1]).lower()], f'before the hearth burns: asked {m}, told {t}, heard {w.heard[n:]}')
    s.at('TM_Kettle'); s.press(2); s.run(6.); ok(H.p_step == 3, 'the hearth will not take'); h.at(); h.to(3); h.up(); ok(h.there(3), 'the hearth burns, and it does nothing')
    ok(s.main.p_stage >= 100 and list(w.goals) == goals, f'raised at the end of the story (stage {s.main.p_stage}), it sets him the first task again: {w.goals}'); ok(not w.errors, str(w.errors[:1])); return 'a light in his hand, and no more; and no old task'


def the_bell_in_the_middle():
    "The bell goes while a box is open, while he is being moved, or just before the box: no more boxes, nothing said, and the way back is kept."
    n = 0
    for when in ('before', OURS, FIRST, THEN + '1', 'walk'):
        for ours in (0, 1, 2):
            for back in (True, False):
                if (when == OURS and not back) or (ours and (not back or when in (FIRST, THEN + '1'))): continue
                h = Home(14, back=back, days=0); w, s, H = h.w, h.s, h.H; h.to(3, ours); real = w.answer; seen = []
                def bell(): w.night.p_wave = 5; w.night.p_phase = 1; H.p_nights.m_begin(); H.m_bell(); seen.append((len(w.menus), len(w.notes)))
                def answer(m):
                    if m.name == when and not seen: bell(); seen[0] = (seen[0][0] + 1, seen[0][1])
                    return real(m)
                w.answer = answer; h.at(); was = h.spot(); h.p.worn.discard(h.c); h.p.m_equipitem(h.c); s.run(.3); when == 'before' and bell(); s.run(.5); when == 'walk' and bell(); s.run(3.); w.answer = real; n += 1
                ok(seen, f'{when}: the bell never went'); a, b = seen[0]; mine = [q[1] for q in w.menus[a:] if q[1] in (OURS, FIRST, HOW) or (q[1].startswith(THEN) and when != FIRST)]  # the second of those two boxes belongs to the bell pulls: it comes there, too, and leads nowhere
                ok(not mine, f'bell at {when}, button {ours}: {mine} after it')
                ok(not [q for q in w.notes[b:] if 'flame' in q[1] or 'wire' in q[1]], f'bell at {when}: {w.notes[b:]}')
                if when != 'walk': ok(h.spot() == was and H.p_cangoback == back, f'bell at {when}, button {ours}: he is moved to {h.spot()}')
                ok(h.has() and not h.main.p_walk.p_moving and not w.errors, f'bell at {when}: {w.errors[:1]}')
    return f'{n} bells'


def loaded_and_left():
    "A save and a load between the candle and the box, and on the way; walking out in between; and off and on again across a load."
    h = Home(15); w, s, H = h.w, h.s, h.H
    h.way(False); h.to(4); h.at(); n = len(w.menus); h.up(.3); w.load(); s.run(3.); ok(h.there(4) and [q[1] for q in w.menus[n:]] == [FIRST, THEN + '1'], f'loaded before the box: {w.menus[n:]}')
    h.at(); h.up(.8); ok(h.main.p_walk.p_moving, 'not on his way'); w.load(); s.run(4.); ok(h.there(4) and not h.main.p_walk.p_moving, 'loaded on the way: he never gets there')
    h.at(); h.way(True); h.want(ours=1); h.up(.8); w.load(); s.run(4.); ok(h.out(), 'loaded on the way back')
    h.at(); s.run(1.); h.way(True); h.want(); n = len(w.menus); h.up(.3); s.away(); s.run(3.); m = [q[1] for q in w.menus[n:]]; ok(m == ['TM_WishMenu'], f'he has walked out, and is asked {m}'); s.home()
    h.it.m_flip(); w.load(); s.run(2.); ok(not h.it.p_helps, 'on again after a load'); h.it.m_flip(); w.load(); s.run(2.); ok(h.it.p_helps, 'off again after a load')
    s.sound('loads'); return 'before the box, on the way, on the way back'


def how_the_house_should_be():
    "The settings are the ones there are, by both ways to them; and he can switch the candle off from its own box, and on again."
    h = Home(16); H, s, w = h.H, h.s, h.w; haunt = H.p_haunt
    for back in (True, False):
        for b in (1, 3, 2): h.way(back); h.want(ours=2, first=5, how=b); h.up(); ok(haunt.p_much == b - 1, f'{haunt.p_much} after button {b}')
        still = H.p_castle.p_still; h.want(ours=2, first=5, how=0); h.up(); ok(H.p_castle.p_still != still, 'the moving magic does not listen'); on = h.main.p_voice.p_on; h.want(ours=2, first=5, how=4); h.up(); ok(h.main.p_voice.p_on != on, 'the voices do not listen')
    h.way(True); h.want(ours=2, how=5, small=1); m, t = h.up(); ok(not h.it.p_helps and len(t) == 1 and len(t[0]) <= 80, f'off: {t}'); h.want(ours=2); m, t2 = h.up(); ok(m == [BACK] and not t2, f'switched off he is asked {m}')
    h.way(False); m, t2 = h.up(); ok(not m and not t2, f'switched off, without a way back: {m} {t2}')
    h.s.want.update({FIRST: 5, HOW: 5, 'TM_HandyMenu': 1}); n = len(w.notes); s.press(34, 0); s.run(1.); ok(h.it.p_helps and len(w.notes) == n + 1 and len(w.notes[-1][1]) <= 80, 'not on again from a bell pull'); h.at(); h.to(5); h.up(); ok(h.there(5), 'on again, and it does nothing'); s.sound('settings'); return 'both ways, off and on again'


def switched_off():
    "Off: move for move what the candle did before any of this was there."
    logs = []
    for case in ('off', 'never there'):
        h = Home(21); w, s, H, p = h.w, h.s, h.H, h.p; w.notes.clear()
        if case == 'off': h.it.p_helps = False
        else: H.p_handy[1] = type('Nothing', (), dict(m_wished=lambda q: False))()
        for back in (True, False):
            for b in (0, 1):
                for at in (house.FIRE, ROOMS['O'], ROOMS['BH'], (-300., 1000.)):
                    for how in ('', 'sit', 'moment', 'night', 'load'):
                        h.way(back); h.at(*at); h.want(back=b)
                        if how == 'sit': p.sit = 3
                        if how == 'moment': s.me(0).p_moment = 3
                        if how == 'night': w.night.p_phase = 9
                        h.up(.3); how == 'load' and w.load(gap=0.); s.run(2.); p.sit = 0; s.me(0).p_moment = 0; w.night.p_phase = 0
                        logs.append((case, back, b, at, how, h.spot()[1:], h.p.cell.id, H.p_cangoback, h.has(), h.main.p_walk.p_moving)); h.at(); s.run(.5)
        logs.append((case, w.menus[:], w.notes[:], [q[1] for q in w.heard], round(w.t, 2), w.errors[:]))
    n = len(logs) // 2; d = [(a, b) for a, b in zip(logs[:n], logs[n:]) if a[1:] != b[1:]]; ok(not d, f'switched off is not the same as never there: {str(d[0])[:600]}' if d else ''); ok(not logs[-1][-1], str(logs[-1][-1])[:300]); ok(any(BACK == q[1] for q in logs[-1][1]) and not any(q[1] == OURS for q in logs[-1][1]), 'nothing was tried'); return f'{n - 1} times raised, the same boxes, words, sounds and places'


def drills_and_missing_things():
    "In the middle of a drill nothing opens: the game may put the candle back into his other hand by itself when he changes weapons. And whatever is missing, nothing falls over."
    h = Home(17, back=False); w, s, H = h.w, h.s, h.H; g = s.folk.p_guard; f = g.p_floorspot.form; h.at(f.x, f.y, f.z); g.p_drilling = 10; g.v_wanted = -1; g.v_wait = 99.; g.form.m_registerforsingleupdate(.5) if hasattr(g.form, 'm_registerforsingleupdate') else None
    h.to(0); m, t = h.up(4.); ok(not h.there(0) and not m and h.ours(t), f'a box in the middle of a drill: {m} {t}'); g.m_stopdrill() if hasattr(g, 'm_stopdrill') else setattr(g, 'p_drilling', 0); s.run(1.)
    ask, h.it.p_ask = h.it.p_ask, None; h.at(); h.way(True); h.to(3); h.up(); ok(h.there(3), 'without its box it does nothing'); h.it.p_ask = ask
    v = h.main.p_voice; v.p_mouths = X._Arr([None] * 8); v.p_still = X._Arr([0.] * 7 + [5.]); h.at(); h.way(False); h.up(); ok(h.there(3), 'a mouth that is gone'); v.m_hush()
    h.at(); h.way(True); box = h.it.p_ask.form; box.m_show = lambda *a: -1; was = h.spot(); h.up(); del box.m_show; ok(h.spot() == was and H.p_cangoback, 'a box that closed by itself took him somewhere')
    ok(not w.errors, str(w.errors[:1])); s.sound('missing things'); return 'no box in a drill, a missing box, a missing mouth, a box that closes by itself'


def report():
    out = []
    for name, f in (('every place in the house', every_place), ('the way back', the_way_back), ('the same as a bell pull', the_same_as_a_bell_pull), ('what it refuses', refused), ('before the hearth', before_the_hearth), ('a bell in the middle', the_bell_in_the_middle), ('loads and leaving', loaded_and_left), ('the settings', how_the_house_should_be), ('switched off', switched_off), ('drills, and things that are missing', drills_and_missing_things)):
        try: out.append(('INDOORS: ' + name, [], f()))
        except AssertionError as e: out.append(('INDOORS: ' + name, [str(e)[:500]], ''))
    return out


if __name__ == '__main__':
    for name, bad, line in report(): print('BAD' if bad else 'ok ', name, '-', line); [print('  ', b) for b in bad]
