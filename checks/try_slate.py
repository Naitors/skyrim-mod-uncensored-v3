"""A slate by the door that says what is waiting for him. Every rule there is for it, tried in the simulator."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT + '/tools']; os.chdir(ROOT)
import house, annex, annex_slate as A, annex_kitchen, house_layout as HL
from odds import ok
KIND = 100 * (1 + annex.quests().index(A.QUEST)); NOW = 8.5  # how it is pressed, and how long the last answer stands
OURS = {'v_readat', 'v_lastquiet', 'v_badwas'}  # all that reading may change


def home(seed, **k):
    w, s = house.full(seed, **k); s.slate = w.o[A.QUEST].sc('tm_slate'); s.K = w.o[annex_kitchen.QUEST].sc('tm_kitchen'); s.run(1.); return w, s
def clean(s):
    "Nothing waiting for him at all."
    H, F = s.H, s.H.p_folk; H.p_chips = 0; s.w.o['TM_HomeQuest'].sc('tm_home').p_supper = 0; s.K.p_out = 0; s.K.p_baking = -1; s.K.p_done = False; H.p_castle.p_unseen = H.p_castle.p_unseenbelow = False
    if H.m_keywaiting(): s.key()
    if H.m_servants(): H.m_servants().p_fresh = -1
    F.p_guard.p_remark = -1; hers(s)
    for k in F.p_people: k.p_giftready = k.p_famed = False; k.v_queuedn = 0; k.p_momentdawn = H.p_dawns; k.p_met = True; k.p_hidden_ = False; k.p_place = 1 if k.p_place == 3 else k.p_place
def hers(s):
    "The one who has a remark for every repair: all of them made."
    H = s.H; l = H.p_folk.p_lady; l.v_saidstage = 99; l.v_saidrooms = 63; l.v_saidbelow = 99; l.v_saidmore = 99
def said(w, n): return [t for _, t in w.notes[n:]]
def read(w, s, t=1.):
    "One press, and what it says."
    s.slate.v_readat = -100.; n = len(w.notes); s.slate.m_press(0, 0, w.o['TM_Slate'].sc('tm_homepress')); L = said(w, n); s.run(t); return L
def freeze(w):
    "Everything every script remembers, everything that stands or doesn't, all he carries. Not what the clock moves."
    out = {}
    for n, o in [*w.o.items(), *((f'alias {i}', a) for i, a in enumerate(w.aliases))]:
        out[n, 'on'] = getattr(o, 'on', None)
        for k, c in getattr(o, 'scripts', {}).items():
            for a, v in vars(c).items():
                if a[:2] in ('v_', 'p_') and not (k == 'tm_slate' and a in OURS): out[n, k, a] = repr(list(v) if isinstance(v, list) else v)
    out['items'] = sorted((f.id, q) for f, q in w.player.items.items()); return out


def lines():
    "Whoever and whatever is waiting, in every combination of names: under 80 letters, and only so many lines."
    w, s = home(1); h = s.slate; most = 0; n = 0
    for ends in (A.GIFT, A.WORD, A.LATER):
        for m in range(1, 512):
            who = [bool(m >> i & 1) for i in range(9)]
            if ends is A.GIFT and (who[1] or who[4]) or ends is not A.GIFT and who[8]: continue
            for d in (0, 1):
                s.H.p_dawns = d; t = h.m_line(type(h.p_names)(who), type(h.p_names)(ends)); n += 1; most = max(most, len(t)); ok(len(t) < 80, f'{len(t)}: {t}')
                k = sum(who); ok(k > 7 or all((h.p_names[i] in t) == who[i] for i in range(9)), f'{t}: not those {who}'); ok(t.endswith('.') and '  ' not in t, t)
    for t in A.TABLE + A.NEWS + A.QUIET + [f'{q} is waiting for you.' for q in HL.WHO]: most = max(most, len(t)); ok(len(t) < 80, t)
    ok(len(A.TABLE) == 9 and len(A.NEWS) == 3 and len(A.GIFT) == len(A.WORD) == len(A.LATER) == 5 and len(set(A.QUIET)) == len(A.QUIET) >= 6, 'a text is missing'); return f'{n} sentences, the longest {most} letters'


def tells():
    "Each thing by itself is told, and nothing is told that isn't so."
    w, s = home(2); H, F, h, K = s.H, s.H.p_folk, s.slate, s.K; P = F.p_people; clean(s); q = read(w, s); ok(len(q) == 1 and q[0] in A.QUIET, f'nothing is waiting, and it says {q}')
    ok(w.o['TM_Slate'].on, 'it does not hang there')
    def one(put, *has, lines=1):
        clean(s); put(); t = read(w, s); ok(len(t) == lines and all(any(a in b for b in t) for a in has), f'{has} is not told: {t}'); return t
    for i in range(8):
        n = HL.WHO[i]; one(lambda: setattr(P[i], 'p_giftready', True), n + ' ')
        one(lambda: setattr(P[i], 'p_famed', True), n); one(lambda: setattr(P[i], 'v_queuedn', 2), n)
        def before(): P[i].p_done = 2; P[i].p_momentdawn = H.p_dawns - 1
        if i != 7: one(before, n)
        def asleep(): before(); P[i].p_hidden_ = True
        t = one(asleep, n); ok(t[0].endswith(tuple(A.LATER)), f'she is asleep, and it says {t}')
        def lead(): P[i].p_moment = 2; P[0 if i else 1].p_famed = True
        t = one(lead, n + ' is waiting for you.'); P[i].p_moment = 0
        def stranger(): P[i].p_met = False; P[i].p_giftready = P[i].p_famed = True; before()
        t = one(stranger, 'have not met'); ok(not any(x in str(t) for x in HL.WHO), f'somebody he never met is named: {t}')
        def nobody(): stranger(); P[i].p_here = False
        t = one(nobody); ok(t[0] in A.QUIET, f'somebody who is not here yet is told of: {t}'); P[i].p_here = True
        for k in P: k.p_done = 4
    clean(s); g = P[7]; b = w.o[f'TM_{HL.WHO[7]}{g.p_face}']; g.p_done = 0; g.p_momentdawn = H.p_dawns - 1; z = g.p_momentspots[0].form.z
    was = b.z; b.z = z; t = read(w, s); ok(t[0].endswith(tuple(A.WORD)), f'she is on the right floor, and it says {t}'); b.z = z + 600; t = read(w, s); ok(t[0].endswith(tuple(A.LATER)), f'she is on the wrong floor, and it says {t}'); b.z = was; g.p_done = 4
    one(lambda: setattr(F.p_guard, 'p_remark', 3), HL.WHO[7]); l = F.p_lady; H.p_dawns += 1
    for a, v in (('v_saidstage', 0), ('v_saidrooms', 62), ('v_saidbelow', 0), ('v_saidmore', 0)):   # what she has to say of a stage, a room, a step below, and refactored
        if a == 'v_saidrooms': H.p_room[0] = 2
        if a == 'v_saidbelow': deep = H.p_castle.p_depth; H.p_castle.p_depth = 2
        one(lambda: setattr(l, a, v), HL.WHO[6])
        if a == 'v_saidbelow': H.p_castle.p_depth = deep
    n = 0; clean(s); l.v_saidstage = l.v_saidrooms = l.v_saidbelow = l.v_saidmore = 0; l.v_moredawn = H.p_dawns
    while n < 40 and l.m_hasremark(): n += 1; ok(l.m_remark(), 'she is said to have a remark, and has none'); s.heard(6)
    ok(3 <= n < 40 and not l.m_remark(), f'{n} remarks, and then another one'); s.heard(6)
    def chip(): H.p_chips = 1; H.p_keys = 1
    if (chip(), H.m_keywaiting())[1]: one(chip, 'kettle')
    for k in (1, 2, 3):
        def meal(): K.p_out = k; K.v_had[k - 1] = 0
        one(meal, A.TABLE[k - 1])
        def baked(): meal(); K.p_baking = 0; K.p_done = True
        one(baked, A.TABLE[3 + k])
        def eaten(): meal(); K.v_had[k - 1] = math.floor(w.day) + 1
        ok(one(eaten)[0] in A.QUIET, 'a meal he has had')
    def oven(): K.p_baking = 0; K.p_since = w.day - .001; K.p_done = False
    ok(one(oven)[0] in A.QUIET, 'the bread is told of before it is done')
    def through(): K.p_baking = 0; K.p_since = w.day - .2; K.p_done = False
    one(through, 'oven')
    def supper(): H.p_supper = 1; through()
    one(supper, A.TABLE[8]); H.p_supper = 0
    for m in range(1, 4):
        def news(): H.p_castle.p_unseenbelow = bool(m & 1); P[2].p_met = not m & 2
        one(news, A.NEWS[m - 1])
    st = H.m_servants()
    if st:
        def fresh(): st.p_fresh = 0; st.p_staff[0].p_up = True
        up = st.p_staff[0].p_up; one(fresh, 'have not met'); st.p_staff[0].p_up = up; st.p_fresh = -1
    def all_(): [setattr(k, a, True) for k in P for a in ('p_giftready', 'p_famed')]; meal(); news(); P[2].p_met = False; P[3].p_hidden_ = True
    k = 1; t = one(all_, lines=4); ok(t[0].endswith(A.GIFT[4]) and t[1].endswith(tuple(A.WORD)) and t[2] == A.NEWS[2] and t[3] == A.TABLE[0], f'not the most useful first: {t}')
    ok(not w.errors, w.errors); return 'gifts, words, moments, strangers, repairs, meals and the oven'


def looks():
    "Reading it changes nothing, whatever is waiting: what is there before is there afterward, and does what it always did."
    n = 0
    for seed in (3, 4):
        w, s = home(seed); H = s.H; P = H.p_folk.p_people; s.at('TM_Slate'); H.p_castle.p_unseen = True; H.p_folk.p_guard.p_remark = 2
        for k in P: k.p_giftready = k.p_famed = True; k.p_momentdawn = min(k.p_momentdawn, H.p_dawns - 1); k.p_done = min(k.p_done, 3)
        s.K.p_out = 1; s.K.p_baking = 1; s.K.p_done = True; s.run(1.)
        for _ in range(3):
            h = s.slate; s.run(NOW); was = freeze(w); rng = w.rng.getstate() if hasattr(w.rng, 'getstate') else None; T = w.t; notes = len(w.notes); h.m_reading(); now = freeze(w)
            d = [a for a in was if was[a] != now.get(a)] + [a for a in now if a not in was]; ok(not d, f'reading changed {d[:5]}'); ok(len(w.notes) == notes, 'reading says something by itself'); n += len(was)
    w, s = home(5); i = 2; k = s.me(i); clean(s); k.p_giftready = True; [read(w, s) for _ in range(4)]; ok(k.p_giftready, 'the gift is gone'); return f'{n} things looked at before and after'


def quiet():
    "Nothing waiting is never said twice the same way running."
    w, s = home(6); clean(s); L = []
    for _ in range(40): clean(s); t = read(w, s, .5); ok(len(t) == 1, t); L += t
    ok(all(a != b for a, b in zip(L, L[1:])), 'the same words twice running'); ok(len(set(L)) >= 6, f'only {len(set(L))} ways of saying it'); return f'{len(set(L))} ways of saying there is nothing'


def off():
    "Switched off there is no trace of it, through a save, a morning and a night; and on again it hangs there."
    w, s = home(7); H, h = s.H, s.slate; o = w.o['TM_Slate']; ok(o.on and h.p_helps, 'it is off from the start')
    def flip(): s.want['TM_BugMenu'] = 7; s.want['TM_MagicMenu'] = 5; s.want['TM_HandyMenu'] = list(H.p_handy).index(h); n = len(w.notes); H.m_bug(); s.run(1.); [s.want.pop(q) for q in ('TM_BugMenu', 'TM_MagicMenu', 'TM_HandyMenu')]; return said(w, n)
    t = flip(); ok(not h.p_helps and not o.on, 'switched off, it hangs there still'); ok(len(t) == 1 and len(t[0]) < 80, t)
    for k in s.H.p_folk.p_people: k.p_giftready = True
    s.at('TM_HomeSpot'); s.w.press('TM_Slate'); ok(not read(w, s), 'switched off, it still speaks'); H.m_dress(); s.run(1.); ok(not o.on, 'back by itself')
    w.load(); s.run(2.); ok(not o.on and not h.p_helps, 'back after a load'); s.morning(10.); ok(not o.on, 'back in the morning'); s.kept(5); s.home(); s.run(2.); ok(not o.on, 'back after a night'); ok(h.m_check() == 0 and h.m_check() == 0, 'it finds itself wrong when it is off'); N = w.night; N.p_phase = 1; h.p_helps = True; t = (flip(), flip())[1]; ok('when the house is quiet' in t[0] and not o.on, f'on again in a raid: {t}'); h.p_helps = False; N.p_phase = 0
    s.sound('without the slate'); t = flip(); ok(h.p_helps and o.on and len(t) == 1 and len(t[0]) < 80, f'not back: {t}'); ok(read(w, s), 'on again, and silent'); s.sound('with it again'); return 'gone, silent, and back when he wants it'


def raid():
    "The bell: gone at once, whatever he was doing, and not one word more. Back when he is."
    w, s = home(8); H, h = s.H, s.slate; o = w.o['TM_Slate']; N = w.night; ok(o.on, 'not there')
    for k in H.p_folk.p_people: k.p_giftready = True
    s.at('TM_Slate'); s.run(NOW); s.p.x, s.p.y = -300., 1000.; N.p_wave = 5; H.p_nights.m_begin(); H.m_bell(); s.run(.4); ok(not o.on, 'it hangs there in a raid'); ok(H.p_sw.p_shut, 'the house is open')
    N.p_phase = 1; slow = o.m_isdisabled; o.m_isdisabled = lambda: False; ok([h.m_check() for _ in range(3)] == [0, 0, 0], 'it calls itself wrong while the game is still putting it away'); o.m_isdisabled = slow
    n = len(w.notes); it = o.sc('tm_homepress'); h.m_press(0, 0, it); s.run(3.); N.p_phase = 3; h.m_press(0, 0, it); h.m_dress(); H.m_dress(); s.run(2.); ok(not o.on and not [t for t in said(w, n) if t in A.QUIET or 'something for you' in t or 'something put by' in t], 'it speaks in a raid')
    w.load(); s.run(2.); ok(not o.on, 'a load in a raid brings it back'); w.main.m_nightwon(5); s.run(.5); N.p_phase = 0; s.run(8.); s.home(); s.run(2.); ok(o.on, 'gone for good after a raid'); ok(read(w, s), 'silent after a raid')
    # the bell between the press and the first word
    n = len(w.notes); s.run(NOW); real = h.m_reading; 
    def late(): r = real(); N.p_phase = 1; return r
    object.__setattr__(h, 'm_reading', late); h.m_press(0, 0, it); s.run(1.); ok(not [t for t in said(w, n) if 'for you' in t], 'it speaks over the bell'); object.__delattr__(h, 'm_reading'); N.p_phase = 0
    ok(not w.errors, w.errors); return 'gone with the bell, back with him'


def middle():
    "A save, a load, a press too many, leaving in the middle, and before the hall is even open."
    w, s = home(9); H, h = s.H, s.slate; o = w.o['TM_Slate']; clean(s); s.me(0).p_giftready = True; t = read(w, s); it = o.sc('tm_homepress'); n = len(w.notes); h.m_press(0, 0, it); h.m_press(0, 0, it); ok(not said(w, n), 'the same answer twice in a second')
    w.load(); s.run(2.); ok(o.on and read(w, s), 'silent after a load'); h.v_readat = 1e6; ok(read(w, s) and h.v_readat < 1e6, 'a clock that began again silences it')
    s.run(NOW); s.at('TM_Slate'); w.press(o); s.away(); s.run(3.); s.home(); ok(o.on and read(w, s), 'gone after he left in the middle')
    s.run(NOW); n = len(w.notes); s.press(KIND); s.run(1.); ok([t for t in said(w, n) if t], 'pressed with a hand, it says nothing')
    real = H.m_servants; object.__setattr__(H, 'm_servants', lambda: None); ok(read(w, s), 'nobody to serve, and it is silent'); object.__delattr__(H, 'm_servants')
    had = s.K.v_had; s.K.v_had = None; s.K.p_out = 1; ok(read(w, s), 'silent before the kitchen has begun'); s.K.v_had = had; ok(not w.errors, w.errors)
    w = house.new(10); q = w.o['TM_Slate']; ok(not q.on, 'it hangs behind the bricks before the hearth is lit'); s = house.Life(w, 10); s.open(); s.run(2.); ok(q.on, 'the hearth is lit, and no slate')
    s.run(NOW); n = len(w.notes); s.press(KIND); s.run(1.); ok(said(w, n), 'on the first day it says nothing'); ok(not any(p in str(said(w, n)) for p in HL.WHO if not s.me(HL.WHO.index(p)).p_met), 'it names a stranger'); ok(not w.errors, w.errors)
    return 'loads, leaving, a second press, the first day'


def true_(w, s, t):
    "Every line held against the house itself, by doing what it says or by looking where it points. What isn't so, or is no longer so, is a fault."
    H, F, K = s.H, s.H.p_folk, s.K; who = lambda x: [i for i, p in enumerate(HL.WHO) if p in x]; ends = lambda x, E: x.endswith(tuple(E))
    for x in t:
        if ends(x, ['is waiting for you.']): ok(all(s.me(i).p_moment in (1, 2) for i in who(x)), f'{x} She is not'); continue
        if ends(x, A.GIFT):
            ok(('kettle' in x.lower()) == bool(H.m_keywaiting()) or x.startswith('Everybody'), f'{x} Keys: {H.m_keywaiting()}')
            for i in who(x): ok(s.me(i).p_here and s.body(i).on and s.me(i).p_giftready, f'{x} {HL.WHO[i]} has nothing, or is nowhere')
        elif ends(x, A.WORD):
            for i in who(x): k = s.me(i); ok(s.body(i).on and (k.v_queuedn > 0 or k.p_famed or k.p_giftready or i == 6 and F.p_lady.m_hasremark() or i == 7 and F.p_guard.p_remark >= 0 or F.m_anymoment() or F.m_attable() or k.m_momentready()), f'{x} {HL.WHO[i]} has none')
        elif x in A.NEWS:
            new = [i for i in range(8) if s.me(i).p_here and not s.me(i).p_met]; st = H.m_servants(); ok(('new' in x or 'not met' in x) == bool(new or st and st.p_fresh >= 0 and st.p_staff[st.p_fresh].p_up), f'{x} New: {new}'); ok(('below' in x) == bool(H.p_castle.p_unseenbelow), f'{x} Below')
        elif x in A.TABLE:
            n = A.TABLE.index(x); meal = n if n < 3 else n - 4 if 3 < n < 7 else -1; ok(meal < 0 or K.p_out == meal + 1 and K.v_had[meal] != math.floor(w.day) + 1, f'{x} On the table: {K.p_out}'); ok(n < 7 or H.p_supper in (1, 2), f'{x} There is no supper')


def life():
    "Weeks of living there, reading it every day: never more than four lines, never one too long, no stranger named, every line true; and what the first line says can be done, and is gone then."
    n = 0; most = 0; did = [0, 0]
    for seed, new in ((11, True), (12, False), (13, False)):   # one who is only beginning, and two with everybody long at home
        if new: w = house.new(seed); s = house.Life(w, seed); s.open(); s.H.p_keys = 6
        else: w, s = home(seed)
        s.slate = w.o[A.QUEST].sc('tm_slate'); s.K = w.o[annex_kitchen.QUEST].sc('tm_kitchen')
        for d in range(16):
            s.morning([8., 13., 20., 2.][d % 4])
            if new and d == 5: s.H.p_folk.m_everyone(); [s.H.p_room.__setitem__(i, 2) for i in range(6)]
            if d % 5 == 4: s.kept(5); s.home()
            t = read(w, s); n += 1; most = max(most, len(t)); ok(1 <= len(t) <= 4 and all(len(x) < 80 for x in t), t); ok(not [p for i, p in enumerate(HL.WHO) if p in ' '.join(t) and not s.me(i).p_met], f'a stranger is named: {t}'); true_(w, s, t); ok(not w.errors, w.errors); s.sound(f'day {d}')
            if new or d % 2: continue
            for k, E in enumerate((A.GIFT, A.WORD)):   # he goes and does it, with the first of them who is named, and it is gone from that line
                i = next((i for x in t if x.endswith(tuple(E)) for i, p in enumerate(HL.WHO) if p in x and not s.me(i).p_hidden_), None)
                if i is None: continue
                k_ = s.me(i); had = lambda: k_.p_giftready if E is A.GIFT else k_.m_hasword() or k_.p_giftready or i == 6 and s.H.p_folk.p_lady.m_hasremark() or i == 7 and s.H.p_folk.p_guard.p_remark >= 0
                if not had(): continue   # she wants to sit with him, and that is asked for by another button
                for _ in range(45):
                    if not had(): break
                    s.talk(i, 0)
                ok(not had(), f'day {d}: {HL.WHO[i]} is asked 45 times, and it is still there'); did[k] += 1; t = read(w, s); x = [x for x in t if x.endswith(tuple(E)) and HL.WHO[i] in x]; ok(not x or E is A.WORD and k_.p_done < 4, f'done, and it still says {x}'); true_(w, s, t); ok(not w.errors, w.errors)
    ok(did[0] and did[1], f'nothing was ever done: {did}'); return f'{n} readings, at most {most} lines, every one true; {did[0]} things fetched and {did[1]} words heard, and gone from it'


def report():
    out = []
    for f in (lines, tells, looks, quiet, off, raid, middle, life):
        try: bad, line = [], f()
        except AssertionError as e: bad, line = [str(e)[:500]], ''
        out.append((f.__name__, bad, line))
    return out


if __name__ == '__main__':
    R = report()
    for name, bad, line in R: print(name, '-', line); [print('  ', b) for b in bad]
    sys.exit(any(b for _, b, _ in R))
