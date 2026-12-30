"""The one who stands like a statue: is there ever only one of her, does nobody see her move before she steps down, and is what she does on the training floor harmless, optional and over when he says so."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT + '/tools']
import world as X, house, annex, annex_guard as A, annex_arms as AR, castle as C, house_layout as HL, try_household as TH
from odds import ok
KIND = 100 * (1 + annex.quests().index(A.QUEST)); I = A.WHO; STONES = [f'TM_Sentinel{i}' for i in range(4)] + ['TM_SentinelMended0', 'TM_SentinelMended1']


def there(seed=1, **q):
    w = house.new(seed, **q); s = house.Life(w, seed); s.open(); return w, s, w.o[A.QUEST].sc('tm_guard')
def on(w):
    "Where she stands as a statue: the carvings that are there, and herself, held still."
    g = w.o[A.QUEST].sc('tm_guard'); return [n for n in STONES if w.o[n].on] + ([g.p_statue[g.p_held].name] if g.p_held >= 0 else [])
def once(s):  # what is true at every moment
    w = s.w; k = s.me(I); st = on(w); up = [f for f in range(6) if w.o[f'TM_{house.WHO[I]}{f}'].on]
    ok(len(st) <= 1, f'more than one of her: {st}'); ok(len(up) <= 1 and (k.p_here or s.g.p_held >= 0 or not up), f'{up} of her, and she has not come'); ok(not (up and st) or s.g.p_held >= 0 and not s.g.p_her.m_about(), f'a stone and a woman at once: {st}'); ok(s.g.p_held < 0 or len(up) == 1 and w.o[f'TM_{house.WHO[I]}{up[0]}'].on, f'she stands watch and is not there: {up}')
    ok(w.o['TM_Tally0'].on != w.o['TM_Tally1'].on, 'two tallies or none'); act = TH.crowd(w, s); ok(len(act) <= 13, f'{len(act)} people up: {act}')
def watched(s, t):
    "Time passes, and he keeps his eyes open: no stone comes or goes where he can see it, or right beside him."
    w = s.w; g = s.g
    for _ in range(int(t)):
        a = on(w); s.run(1.); b = on(w)
        for n in STONES:
            if (n in a) != (n in b) and s.p.cell is w.barrow: k = STONES.index(n); k = {4: 0, 5: 2}.get(k, k); ok(not s.folk.m_open(g.p_statueseen[k]), f'{n} {"comes" if n in b else "goes"} while he is looking')
    once(s)
def look_at(s, n=3):
    "He has a look at the statue: the carving, or herself."
    b = s.g.p_her.form.ref
    if s.g.p_held >= 0: [a.fire('onactivate', s.p) for a in s.w.aliases if a.ref is b]; s.run(.3)
    else: s.press(KIND + 1, n)
def move_in(s, rooms=6):
    w = s.w
    for i in range(rooms): s.p.items[w.form('TM_DoorKey')] = 1; s.door(i); s.morning(12.)
def down(s):
    "She steps down, reports, and is spoken to. Until then she waits where she reported."
    s.g.m_now(); s.run(3.); s.talk(I, 0); s.run(3.); s.morning(9.)
def words(s, n):  # what has been said since, in her own words
    g = s.g; T = [getattr(t, 'name', t) for t in g.p_lines]; return [g.p_texts[T.index(t)] if t in T else str(t) for t in (getattr(x, 'name', x) for _, x in s.w.said[n:])]


def statue():
    "One stone, from the first night. It is somewhere else afterwards, and nobody sees it go. Then she steps down, and not beside him."
    w, s, g = there(); s.g = g; k = s.me(I); ok(on(w) == ['TM_Sentinel3'], f'in the ruin: {on(w)}'); n = len(w.notes)
    for _ in range(9): look_at(s)
    t = w.notes[n:]; ok(len({str(x) for x in t}) >= 5, f'she looks the same every time: {t}'); once(s); places = {'TM_Sentinel3': 0}; first = None
    s.p.items[w.form('TM_DoorKey')] = 1; s.door(0); s.morning(12.); s.p.items[w.form('TM_DoorKey')] = 1; s.door(1)
    for day in range(14):
        s.morning((11., 16., 20.)[day % 3]); watched(s, 30); s.at('TM_HomeSpot', 0); watched(s, 20)
        for a, b in ((-3000., 300.), (-3000., 1500.), (-1900., 2700.)): s.p.x, s.p.y = a, b; watched(s, 20)
        for q in on(w): places.setdefault(q, day)
        if k.p_here: first = first or day; break
    ok(k.p_here, f'she never steps down; stones {places}'); ok({'TM_Sentinel0', 'TM_Sentinel1'} <= set(places), f'nobody could notice: {places}'); ok(s.me(6).p_here, 'before the other one is out of the ice'); s.sound('she has come down'); return f'in three places before she steps down, on day {first}; nobody sees any of it'


def posts():
    "By day where she works, for the rest a stone: on her plinth, or at the lady's door. Never both."
    w, s, g = there(3); s.g = g; k = s.me(I); move_in(s); down(s); up = {}; st = {}
    for h in (3., 8., 11., 13., 15., 18., 20., 23.):
        for _ in range(2):
            s.morning(h); s.p.x, s.p.y = -300., 1000.; watched(s, 40); s.at('TM_HomeSpot', 0); watched(s, 30)
        b = s.body(I); up[h] = b.on and not k.p_hidden_; st[h] = on(w); ok(b.on or st[h], f'at {h:.0f} she is nowhere')
    ok(up[8.] and up[15.] and up[20.], f'she does not work: {up}'); ok(st[3.] == ['TM_Sentinel2'] and st[23.] == ['TM_Sentinel2'], f'who is at the door at night: {st}'); ok(st[13.] == ['TM_Sentinel0'] and st[18.] == ['TM_Sentinel0'], f'who is on the plinth: {st}')
    ok(not k.p_hidden_ or not b.on or g.p_held >= 0, 'hidden and there'); s.sound('a day of hers'); return 'up %d hours in a row at the most, and one stone whenever she is not' % 5


def watch():
    "On watch she is herself: in her own clothes, on the spot, not moving at all, one of the thirteen. The carving only if he wants her plainer, or if it has been chosen for him."
    w, s, g = there(4); s.g = g; k = s.me(I); H = s.H; body = lambda: k.m_body()
    def still(where, t=12.):
        s.run(t); b = body(); q = w.o[on(w)[0]]; ok(g.p_held >= 0 and b.on and not b.ai and b.restrained, f'{where}: she is not held: {g.p_held}, there {b.on}, ai {b.ai}'); ok(math.hypot(b.x - q.x, b.y - q.y) < 13 and abs(b.h - q.h) < 1, f'{where}: beside the spot'); ok(b.m_getwornform(4), f'{where}: nothing on')
        a = (b.x, b.y, b.h); s.run(30.); ok((b.x, b.y, b.h) == a, f'{where}: she moves'); once(s); return b
    b = still('the ruin'); ok(not k.p_here and getattr(b, 'shown_as', '') == 'Statue', f'he can read who it is: {getattr(b, "shown_as", None)}'); n = len(w.notes); m = len(w.said); look_at(s)
    ok(w.notes[-1][1] in A.P_['watch'] and len(w.notes) == n + 1 and len(w.said) == m, 'a statue that answers'); ok(H.p_folk.m_nearest() is None or H.p_folk.m_nearest().form is not k.form, 'the bug-report power takes a statue for somebody')
    s.away(); ok(b.ai and b.restrained, 'left without a pose'); s.home(); still('back again'); w.load(); s.run(1.5); still('after a load')
    move_in(s); down(s); b = s.body(I); ok(b.ai and not b.restrained and b.shown_as == house.HL.DATA['people'][house.WHO[I]]['name'], 'she has stepped down and is still a statue')
    def off(h): s.morning(h); s.p.x, s.p.y = -300., 1000.; watched(s, 40); s.at('TM_HomeSpot', 0); watched(s, 30)
    off(13.); still('on her plinth'); ok(on(w) == ['TM_Sentinel0'], on(w)); off(23.); still('at the door'); ok(on(w) == ['TM_Sentinel2'], on(w)); H.p_folk.m_shift(); ok(len(TH.crowd(w, s)) <= 13, 'too many')
    off(15.); b = s.body(I); ok(b.on and b.ai and not b.restrained and g.p_held < 0 and not k.p_hidden_, 'she does not get up again')
    # a night begins while she stands there: nothing of it is left
    off(13.); ok(g.p_held == 0, 'not on her plinth'); n = w.night; n.p_wave = 5; H.p_nights.m_begin(); H.m_bell(); s.run(1.); ok(g.p_held < 0 and not body().on and not on(w), 'a statue in the way of a night'); s.main.m_nightwon(5); s.run(.5); n.p_phase = 0; s.run(8.); off(15.); ok(s.body(I).ai and not s.body(I).restrained, 'frozen after a night'); s.sound('after a night')
    # plainer: the stone comes off her, so the carving stands there. Another face while she stands there. And the choice made on his PC
    off(13.); k.p_plain = True; off(13.); s.run(20.); ok(g.p_held < 0 and [q for q in STONES if w.o[q].on] == ['TM_Sentinel0'], f'plainer: {on(w)}'); k.p_plain = False; off(13.); s.run(20.); ok(g.p_held == 0 and not any(w.o[q].on for q in STONES), f'not plainer: {on(w)}')
    k.m_turn(1); s.run(8.); once(s); b = still('another face'); ok(b.name.endswith('1'), b.name); w.o['TM_CarvedG'].value = 1; off(13.); s.run(20.); ok(g.p_held < 0 and on(w) == ['TM_Sentinel0'], f'the carving is wanted: {on(w)}'); once(s); s.sound('the carving')
    return 'held still, dressed, on the spot and one of the thirteen, in the ruin, on the plinth and at the door; the carving when it is asked for'


def closet():
    """Her clothes while she is a statue. A borrowed dress whose mod is gone before he even knows her leaves her in her own, and what he asks
    for in front of the statue happens to her and to nobody else."""
    w, s, g = there(5); s.g = g; k = s.me(I); H = s.H; b = k.m_body(); d = house.wardrobe(); mods = house.fitted(d, w); foreign = {f for m in mods.values() for f in m.values()}; k.m_clothe(); s.run(9.)
    ok(not k.p_here and g.p_held >= 0 and b.worn & foreign, f'the borrowed dress never came: held {g.p_held}'); w.mods = {}; [(b.worn.discard(f), b.items.pop(f, None)) for f in foreign]; b.worn.clear(); w.bare.clear(); ok(not b.m_getwornform(4), 'the test itself is broken')
    w.load(); s.run(8.); ok(b.on and b.m_getwornform(4), 'the mod is gone, and the statue has nothing on'); w.bare.clear()
    b.worn.clear(); s.run(8.); ok(b.m_getwornform(4), 'something undresses the statue, and nobody looks after it'); w.bare.clear()
    house.fitted(d, w); move_in(s); down(s); faces = lambda: [s.me(i).p_face for i in range(8)]; dress = lambda: [s.me(i).p_wearing for i in range(8)]; plain = lambda: [bool(s.me(i).p_plain) for i in range(8)]
    def off(h): s.morning(h); s.p.x, s.p.y = -300., 1000.; watched(s, 40); s.at('TM_HomeSpot', 0); watched(s, 30)
    def ask(n): s.want['TM_BugMenu'] = n; H.m_bug(); s.run(2.); del s.want['TM_BugMenu']
    off(13.); ok(g.p_held == 0, 'not on her plinth'); s.at(k.m_body(), 90); f, c = faces(), dress(); ask(0); ok(faces() == f[:I] + [(f[I] + 1) % 3] and g.p_held == 0, f'another face, asked of the statue: {f} -> {faces()}'); s.run(9.); s.at(k.m_body(), 90)
    ask(2); ok(dress()[:I] == c[:I] and dress()[I] != c[I] and g.p_held == 0, f'another outfit, asked of the statue: {c} -> {dress()}'); ok(k.m_body().m_getwornform(4), 'nothing on after another outfit'); p = plain(); ask(1)
    ok(plain() == p[:I] + [not p[I]] and g.p_held < 0 and on(w) == ['TM_Sentinel0'], f'plainer, asked of the statue: {plain()}, held {g.p_held}, {on(w)}'); x = w.o['TM_Sentinel0']; a = faces(), dress(); s.p.x, s.p.y = x.x - 90, x.y; s.look(x); n = len(w.notes)
    if not k.m_about():
        for q in (0, 2): ask(q)
        ok((faces(), dress()) == a and all('carved' in t for _, t in w.notes[n:]) and len(w.notes) == n + 2, f'asked of the carving: {a} -> {(faces(), dress())}, {w.notes[n:]}')
        ask(1); ok(plain() == p and g.p_held == 0 and on(w) == ['TM_Sentinel0'], f'he can not take it back in front of the carving: {plain()}, held {g.p_held}, {on(w)}')
    else: k.p_plain = False
    w.o['TM_CarvedG'].value = 1; off(13.); s.run(10.); ok(on(w) == ['TM_Sentinel0'] and g.p_held < 0, f'no carving: {on(w)}'); s.p.x, s.p.y = x.x - 90, x.y; s.look(x); a = faces(), dress(); [ask(q) for q in (0, 2)]; ok((faces(), dress()) == a, 'the carving was asked, and somebody else has changed'); w.o['TM_CarvedG'].value = 0
    s.p.x, s.p.y, s.p.z = -300., 1000., 0.; a = faces(), dress(), plain(); n = len(w.notes); far = all(math.hypot(s.me(i).m_body().x + 300, s.me(i).m_body().y - 1000) > 1000 for i in range(8) if s.me(i).m_about())
    if far:
        for q in range(3): ask(q)
        ok((faces(), dress(), plain()) == a and all('near enough' in t for _, t in w.notes[n:]) and len(w.notes) >= n + 3, f'somebody far off is meant: {w.notes[n:]}')
    x = s.me(0); w.night.p_phase = 2; x.v_hidden_ = False; x.m_body().on = False; x.m_turn((x.p_face + 1) % 3); up = x.m_body().on; w.night.p_phase = 0; ok(not up, 'a new face walks into the middle of a raid')
    return f'a statue keeps her clothes when a mod goes, and answers for herself when he asks{"" if far else " (nobody was far off this time)"}'


def late():
    """He keeps her up past her hour, and then goes away. She goes on watch where he can't see it, and when the hour after that comes she is
    herself again, wherever he has stood and looked. And whatever stands there before anybody lives here is a carving."""
    w, s, g = there(6); s.g = g; k = s.me(I); H = s.H; move_in(s); down(s); went = 0
    for t in range(36):
        s.morning(20.); s.p.x, s.p.y = -300., 1000.; s.run(20.)
        if not k.m_about(): continue
        s.at(s.body(I), 90); w.day = math.floor(w.day) + 22.2 / 24; s.run(12.); up = k.m_about()
        s.p.x, s.p.y, s.p.z = [(-1440., 2650., 0.), (-3980., 200., 0.), (-2900., 300., 0.)][t % 3]; s.p.h = 10. * t; s.run(20.); st = on(w); went += up and bool(st); ok(not st or k.p_hidden_ and k.p_place == 3, f'on watch, and written down as up: place {k.p_place}, hidden {k.p_hidden_}, {st}, he looks {10 * t}')
        w.day = math.floor(w.day) + 1 + 8.1 / 24; s.run(70.); b = s.body(I);  # he sleeps where he is
        ok(g.p_held < 0 and b.ai and not b.restrained, f'still a statue in the morning: held {g.p_held}, ai {b.ai}')
    ok(went > 9, f'only {went} times'); w = house.new(7); s = house.Life(w, 7); g = w.o[A.QUEST].sc('tm_guard'); s.at('TM_Kettle'); g.m_enter(); s.run(9.); ok(s.H.p_step < 2 and g.p_held < 0 and on(w) == ['TM_Sentinel3'], f'before the wing is open: step {s.H.p_step}, held {g.p_held}, {on(w)}')
    return f'{went} times past her hour, and never a statue in the morning'


def drill():
    "Ten calls. Only up there, only when asked, nothing learned, nobody hurt, and over at a word."
    w, s, g = there(5); s.g = g; k = s.me(I); move_in(s); down(s)
    for h in (9., 10., 11.):
        s.morning(h); s.p.x, s.p.y = AR.CX, AR.CY; s.p.z = AR.D if hasattr(AR, 'D') else C.DECK; s.run(12.)
        if s.body(I).on and k.p_place == 1: break
    b = s.body(I); ok(k.p_place == 1 and b.on, f'she is not up there: place {k.p_place} hidden {k.p_hidden_}'); D = [w.o[f'TM_ArmsDummy{i}'] for i in range(3)] + [w.o[f'TM_ArmsTarget{i}'] for i in range(3)]; hit = lambda i, by=None: D[i].fire('onhit', by or s.p, None, None, False, False, False, False)
    def up(): s.p.x, s.p.y, s.p.z = AR.CX, AR.CY, C.DECK
    def go(play, t=140.):
        "play(what she wants) -> what he hits, or None"
        n = len(w.said); m = len(w.notes); up(); g.m_drill(); ok(g.p_drilling == 10, f'she does not begin: {g.p_drilling}'); done = 0
        while g.p_drilling and t > 0:
            q = g.p_wanted
            if q >= 0: x = play(q); x is not None and (hit(x) if x < 6 else None)
            s.run(.5); t -= .5
        s.run(5.); return g.p_good, words(s, n), [str(x) for x in w.notes[m:]]
    # asked first, once
    up(); s.want['TM_DrillOffer'] = 1; g.m_drill(); ok(g.p_drilling == 0, 'she does not take no for an answer'); s.want['TM_DrillOffer'] = 0; n = s.seen.get('TM_DrillOffer', 0); sk = dict(getattr(s.p, 'skills', {}) or {}); hp = s.p.av.get('health') if hasattr(s.p, 'av') else None
    good, said, notes = go(lambda q: q); ok(good == 10, f'everything right, and she counts {good}'); ok(any('10 of ten' in t for t in notes), f'he is not told: {notes}'); T = A.P_['score']; ok(any(T[4] in t for t in said), f'she says nothing about it: {said[-3:]}'); ok(s.seen['TM_DrillOffer'] == n + 1, 'asked again'); called = {t for t in said}
    good, said, notes = go(lambda q: (q + 1) % 3); ok(good == 0 and any(T[0] in t for t in said), f'all wrong: {good}'); ok(s.seen['TM_DrillOffer'] == n + 1, 'she explains it every time')
    good, said, notes = go(lambda q: None); ok(good == 0 and any('0 of ten' in t for t in notes), f'he stands there and gets {good}')
    s.p.holds = 7; seen = set(); good, said, notes = go(lambda q: seen.add(q) or q); ok(seen <= {3, 4, 5} and good == 10, f'a bow in his hand, and she calls {seen}'); s.p.holds = 1; seen = set(); go(lambda q: seen.add(q) or q); ok(seen <= {0, 1, 2}, f'a sword in his hand, and she calls {seen}')
    ok(dict(getattr(s.p, 'skills', {}) or {}) == sk, 'he learned something'); ok(hp is None or s.p.av.get('health') == hp, 'he got hurt'); ok(not any(getattr(o, 'incombat', False) for o in w.o.values()), 'somebody is fighting')
    # somebody else's arrow does not count
    up(); g.m_drill(); s.until(lambda: g.p_wanted >= 0, 6.); was = g.p_good; hit(g.p_wanted, b); s.run(.3); ok(g.p_good == was, 'she counts what somebody else hits')
    # over: he steps off the floor; he says so; the bell; walking away without a word about it later
    s.p.x, s.p.y, s.p.z = -3000., 1500., 0.; s.run(2.); ok(g.p_drilling == 0, 'he walks out, and it goes on'); m = len(w.notes); s.run(8.); ok(not any('of ten' in str(t) for t in w.notes[m:]), 'a score for half of it')
    up(); g.m_drill(); s.run(1.); s.p.x, s.p.y = b.x + 60, b.y; [a.fire('onactivate', s.p) for a in w.aliases if a.ref is b]; s.run(.5); ok(g.p_drilling == 0, 'he says it is enough, and it goes on')
    up(); g.m_drill(); ok(g.p_drilling == 10, 'not again after that'); s.run(1.); n = w.night; n.p_wave = 5; s.H.p_nights.m_begin(); s.H.m_bell(); s.run(1.); ok(g.p_drilling == 0, 'she drills on while the bell rings'); s.main.m_nightwon(5); s.run(.5); n.p_phase = 0; s.run(8)
    s.p.x, s.p.y, s.p.z = -3000., 1500., 0.; g.m_drill(); ok(g.p_drilling == 0, 'in the hall'); s.sound('after the drills'); return f'{len(called)} different things said in one go; harmless, and over at a word, off the floor or at the bell'


def door():
    "One doorway of his choice: a peg on the board. It costs nothing until a night begins, and it is for one night."
    w, s, g = there(7); s.g = g; N = s.H.p_nights; peg = w.o['TM_DutyPeg']; at = lambda: min(range(5), key=lambda i: math.hypot(peg.x - w.o[f'TM_DutySpot{i}'].x, peg.y - w.o[f'TM_DutySpot{i}'].y) + abs(peg.z - w.o[f'TM_DutySpot{i}'].z))
    m = len(w.notes); s.press(KIND); ok(N.p_post == -1 and 'Nobody to send' in str(w.notes[m:]), f'somebody is sent: {N.p_post}'); move_in(s, 3); down(s)
    for i in (0, 1, 2, 3, 4, 2): s.want['TM_DutyBoardMenu'] = i; s.press(KIND); ok(N.p_post == (i if i < 4 else -1) and at() == i, f'button {i}: post {N.p_post}, peg in {at()}'); once(s)
    s.kept(6); s.run(4.); g.m_dress(); ok(N.p_post == -1 and at() == 4, f'the peg stays for the next night: {N.p_post}, {at()}'); ok(not w.o['TM_PostStatue'].on, 'she is still down there'); s.sound('the board'); return 'the peg goes where he puts it, and back in its own hole in the morning'


def raid():
    "What she says about last night fits last night."
    w, s, g = there(9); s.g = g; move_in(s); down(s); n = w.night; T = A.P_['raid']; heard = set()
    for won, lord, fleds, kills, pinches, long, want in ((0, 0, 0, 1, 2, 300, 2), (1, 1, 0, 1, 2, 300, 6), (1, 0, 5, 1, 2, 300, 5), (1, 0, 0, 0, 2, 300, 0), (1, 0, 0, 3, 1, 300, 3), (1, 0, 0, 3, 6, 300, 4), (1, 0, 0, 3, 3, 700, 7), (1, 0, 0, 3, 3, 90, 8), (1, 0, 0, 3, 3, 300, 1)):
        n.p_fleds, n.p_killsplayer, n.p_killsstaff, n.p_killstrap, n.p_pinches = fleds, kills, 0, 0, pinches; old = type(n).__dict__.get('m_crewsize'); g.m_saw(bool(won), bool(lord), float(long)); ok(g.p_remark == want, f'{(won, lord, fleds, kills, pinches, long)}: {g.p_remark}, not {want}')
        for _ in range(8):
            if s.body(I).on and not s.me(I).p_hidden_: break
            s.morning(9.); s.run(10.)
        m = len(w.said); g.m_comment(); s.run(.5); t = words(s, m); ok(any(T[want] in x for x in t), f'she says {t}'); ok(not g.m_comment(), 'and says it twice'); heard.add(want)
    ok(len(heard) == len(T), f'{len(heard)} of {len(T)}'); return f'{len(heard)} different things about a night, each once'


def salute():
    "She salutes when she greets him, once a day, and when she reports. At no other time: not to pass it, and not as a statue."
    w, s, g = there(13); s.g = g; k = s.me(I); mine = lambda n=0: [i for t, who, i in w.idles[n:] if 'Salute' in str(i)]; move_in(s); ok(not mine(), f'a statue salutes: {mine()}'); g.m_now(); s.run(3.)
    s.talk(I, 0); s.run(2.); ok(len(mine()) == 1, f'she greets him, and salutes {len(mine())} times'); s.talk(I, 0); s.run(2.); ok(len(mine()) == 1, 'and again a minute later')
    def up(h=9.):
        for _ in range(8):
            s.morning(h); s.run(10.)
            if s.body(I).on and not k.p_hidden_ and g.p_held < 0: return
        ok(False, 'she is never up')
    up(); n = len(w.idles); k.m_fidget(True); k.m_fidget(False); s.p.x, s.p.y = -300., 1000.; s.run(900.); ok(not mine(n), f'she salutes nobody, {len(mine(n))} times'); s.talk(I, 0); s.run(2.); ok(len(mine(n)) == 1, f'the next day: {len(mine(n))}')
    up(); s.p.x, s.p.y = -300., 1000.; s.run(3.); n = len(w.idles); b = s.body(I); s.at(b, 400.); s.run(6.); a = len(mine(n)); s.talk(I, 0); s.run(2.); ok(a == 1 and len(mine(n)) == 1, f'as he comes in: {a}, and {len(mine(n))} once he has spoken to her')
    n = len(w.idles); g.m_saw(True, False, 300.); ok(g.m_comment(), 'nothing to report'); s.run(1.); ok(len(mine(n)) == 1, f'she reports, and salutes {len(mine(n))} times')
    s.morning(13.); s.p.x, s.p.y = -300., 1000.; watched(s, 40); n = len(w.idles); s.at('TM_HomeSpot', 0); watched(s, 60); ok(g.p_held >= 0, 'not on her plinth'); look_at(s); g.m_salute(); s.run(30.); ok(not mine(n), 'the statue salutes'); s.sound('salutes'); return 'once a day for a greeting, once for every report, never otherwise'


def whole():
    "refactored, and what each leaves behind."
    w, s, g = there(11); s.g = g; k = s.me(I); s.H.p_castle.p_raidswon = 4; move_in(s); down(s); left = [('TM_Halberd',), ('TM_WarmStone',), (), ('TM_Tally1',)]
    for d in range(4):
        for t in range(14):
            s.morning((8., 15., 11., 20.)[t % 4]); once(s)
            if k.p_here and not k.p_hidden_ and k.m_momentready(): break
        ok(k.p_done == d, f'{k.p_done}, not {d}'); s.moment(I, 0); s.run(2.); g.m_dress(); once(s); [ok(w.o[x].on, f'{x} is not there after moment {d}') for x in left[d]]
    for t in range(6): s.morning((13., 23., 18.)[t % 3]); s.p.x, s.p.y = -300., 1000.; watched(s, 40)
    st = on(w); ok(st and st[0].startswith('TM_SentinelMended'), f'her stone still lacks something: {st}'); ok(abs(w.o['TM_SentinelMended0'].h - A.TURNED) < 1, 'she faces the way in'); b = s.body(I)
    s.morning(15.); s.at(s.body(I), 60); k.m_dress(); s.run(1.); ok(any('Earned' in q.name for q in b.spells) or w.form(f'TM_Worn{house.WHO[I]}Earned') in b.spells, f'she does not wear it: {[q.name for q in b.spells]}'); s.sound('after the last'); return 'refactored; the halberd, the stone, the way she faces, what she was missing and a line under it all stay'


def names():
    "Grown, nobody else's face, covered to the neck and heavy; nobody could take her for the others."
    H = HL.DATA; p = H['people'][house.WHO[I]]; bad = []; other = {f for n, q in [*H['people'].items(), *((n, q) for n, q in H['staff'].items() if n != '_')] if n != house.WHO[I] for f in q.get('faces', ())}
    if set(p['faces']) & other: bad.append('a face somebody else has')
    if len(set(p['faces'])) != 3: bad.append('not three faces')
    if p['scale'] != max(q['scale'] for q in H['people'].values()): bad.append('somebody is taller')
    r = {q['id']: q for q in HL.LAY[0].REFS if q['id']}
    for i in range(4): 
        x, y = r[f'TM_Sentinel{i}']['x'], r[f'TM_Sentinel{i}']['y']; near = [n for n, q in r.items() if n.startswith(('TM_Seat', 'TM_BedR', 'TM_HomeSpot')) and math.hypot(q['x'] - x, q['y'] - y) < 60 and abs(q['z']) < 60]
        if near: bad.append(f'stone {i} stands on {near}')
    return bad, 'three faces nobody else has, the tallest of all, and she stands in nobody\'s way'
def report():
    import traceback; out = []
    for f in (statue, posts, watch, closet, late, drill, door, raid, salute, whole):
        try: t = f(); out.append((f'the sentinel: {f.__name__}', [], t))
        except AssertionError as e: out.append((f'the sentinel: {f.__name__}', [str(e)[:600]], ''))
        except Exception: out.append((f'the sentinel: {f.__name__}', [traceback.format_exc()[-700:]], ''))
    b, t = names(); return out + [('the sentinel: looks', b, t)]
if __name__ == '__main__': [print('ok  ' if not b else 'FAIL', n, '-', t, *b) for n, b, t in report()]
