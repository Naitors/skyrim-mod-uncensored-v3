"""Filling his pack from his own chests: every rule there is for it, tried in the simulator. It touches what he owns, so most of this is counting."""
import contextlib, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT + '/tools']; os.chdir(ROOT)
import world as X, house, annex_topup as A
from odds import ok
FIRST, AGAIN = 'TM_TopUpMenu', 'TM_TopUpAgain'
LISTED = ('Ammunition', 'Ingestible', 'SoulGem', 'Scroll'); OTHER = ('Weapon', 'Armor', 'Book', 'Key', 'MiscItem', 'Ingredient')
PACKED, HAD, SHORT, COUNTING, PACKING = 'Packed.', 'You have all of it already.', 'Still short of ', 'Still counting', 'Still packing'


class Home:
    "One house with everybody home, and a pack and chests that a question can fill as it likes."
    def __init__(h, seed, **k):
        h.w, h.s = house.full(seed, **k); h.p = h.w.player; h.H = h.s.H; h.t = h.w.o[A.QUEST].sc('tm_topup'); h.so = h.H.p_sorter; h.chests = [c.form for c in h.so.p_chests]; h.basket = h.w.o['TM_Basket']; h.pick = h.w.form('fk:00000A:Skyrim.esm'); h.pick.rec['Name'] = 'Lockpick'
        h.theirs = [o for o in h.w.o.values() if isinstance(o, X.Ref) and o.base is not None and o.base.kind == 'Container' and o not in (*h.chests, h.basket) and o.id not in ('TM_ArmsTray', 'TM_MarketSack')]; ok({'TM_ArmsChest', 'TM_ChestTreasury'} <= {o.id for o in h.theirs} and len(h.chests) == 13, h.theirs); h.basket.fire('oninit'); h.basket.used = 0; h.n = 0; h.clear()
    def clear(h):
        h.p.items.clear(); h.p.worn.clear(); [c.items.clear() for c in (*h.chests, *h.theirs, h.basket)]
        for i in range(6): h.H.p_room[i] = 2
    def mk(h, kind, name=None, number=None, kw=()):
        h.n += 1; f = X.Obj(f'made up {h.n}', kind, dict(Name=f'Thing {h.n}' if name is None else name, kw=tuple(kw))); f.number = number or 0x05000000 + h.n; f.m_getformid = lambda: f.number - (f.number >> 31 << 32); return f
    def forget(h): t = h.t; t.v_known = 0; t.v_what = t.v_many = t.v_called = None; t.v_job = 0
    def say(h, n): return [t for _, t in h.w.notes[n:]]
    def ours(h, n): return [t for t in h.say(n) if t.startswith((PACKED, HAD, SHORT, COUNTING, PACKING, 'Counted', 'You carry nothing', 'You were gone', 'On.', 'Off.'))]
    def press(h, answer, t=.4):
        "One press on the basket, and what is chosen by its words. What it said, and the boxes that came."
        w = h.w; n = len(w.notes); m = len(w.menus); words = {'in': 'Put things in', 'this': 'This is what I carry', 'top': 'Top me up', 'no': 'Never mind'}[answer]
        def choose(q, old=w.answer):
            if q.name not in (FIRST, AGAIN): return old(q)
            return next(i for i, b in enumerate(q.rec['MenuButtons']) if str(b['Text']).startswith(words))
        w.answer = choose
        try: h.s.press(7, 0, t)
        finally: w.answer = h.s.answer
        return h.ours(n), [x[1] for x in w.menus[m:]]
    def wait(h, t=60.): h.s.until(lambda: h.t.v_job == 0, t); ok(h.t.v_job == 0, f'it never ends: job {h.t.v_job}, at {h.t.v_at}'); h.s.run(.4)
    def do(h, answer): n = len(h.w.notes); h.press(answer); h.wait(); ok(not h.w.errors, h.w.errors[:2]); return h.ours(n)
    def all(h): return [h.p, h.basket, *h.chests, *h.theirs]
    def sums(h):
        out = {}
        for c in h.all():
            for f, n in c.items.items(): out[f] = out.get(f, 0) + n; ok(n >= 0, f'{n} of {f}')
        return {f: n for f, n in out.items() if n and (f is h.pick or f.id.startswith('made up'))}  # nobody else in the house knows these, so nobody else moves them
    def open(h, i): r = h.so.p_chestroom[i]; return r < 0 or h.H.p_room[r] == 2
    def known(h): t = h.t; return {f: n for f, n in zip(t.v_what or [], t.v_many or []) if n}


@contextlib.contextmanager
def watched(h, busy=0., slow=0.):
    """Every single move anybody's script makes, looked at while it is made. busy: how often a script has to wait its turn between two calls, at every call there is.
    slow: how long the game takes to count what has just gone into his pack."""
    w = h.w; R = random.Random(5); moves = []; remove, add, count, at = X.Ref.m_removeitem, X.Ref.m_additem, X.Ref.m_getitemcount, X.Ref.m_getnthform; late = []
    def turn():
        if busy and X.getcurrent() is not w.hub and R.random() < busy: g = X.getcurrent(); w.at(w.t + R.choice((.0, .02, .1, .3)), g.switch); w.hub.switch()
    def m_removeitem(s, f, n=1, q=False, to=None):
        moves.append((s, f.form, n, to.form if to is not None else None, s.items.get(f.form, 0), h.p.items.get(f.form, 0), q))
        if slow and to is not None and to.form is h.p: late.append((w.t + slow, f.form, min(n, s.items.get(f.form, 0))))
        remove(s, f, n, q, to); turn()
    def m_additem(s, f, n=1, q=False): moves.append((None, f.form, n, s, 0, 0, q)); add(s, f, n, q)
    def m_getitemcount(s, f):
        assert f is not None and getattr(f.form, 'number', 1) != 0, 'the game is asked to count nothing'
        turn(); return count(s, f) - (sum(n for t, g, n in late if g is f.form and t > w.t) if s is h.p else 0)
    def m_getnthform(s, i): turn(); L = list(s.items); return L[i] if 0 <= i < len(L) else None
    X.Ref.m_removeitem, X.Ref.m_additem, X.Ref.m_getitemcount, X.Ref.m_getnthform = m_removeitem, m_additem, m_getitemcount, m_getnthform
    try: yield moves
    finally: X.Ref.m_removeitem, X.Ref.m_additem, X.Ref.m_getitemcount, X.Ref.m_getnthform = remove, add, count, at


def honest(h, moves, want):
    "Out of a chest of his in an open room, into his pack, never more than there is, never more than he is short of, and nothing made."
    for src, f, n, to, had, has, quiet in moves:
        ok(src is not None, f'{n} of {f} made out of nothing'); ok(src in h.chests and h.open(h.chests.index(src)), f'{f} out of {src}'); ok(to is h.p, f'{f} goes to {to}'); ok(0 < n <= had, f'{n} of {had} {f}'); ok(has + n <= want.get(f, 0), f'{f}: he has {has}, gets {n}, wants {want.get(f, 0)}'); ok(quiet, 'the game says every arrow by itself')


def expect(h, want):
    "What he should have afterward, and how much he is still short of."
    out, short = dict(h.p.items), {}
    for f, n in want.items():
        need = n - h.p.items.get(f, 0)
        if need > 0:
            there = sum(c.items.get(f, 0) for i, c in enumerate(h.chests) if h.open(i)); out[f] = h.p.items.get(f, 0) + min(need, there)
            if there < need: short[f] = need - there
    return {f: n for f, n in out.items() if n}, short


def told(line, short, moved):
    if not short: ok(line == [PACKED + ' You have all you like to carry.' if moved else HAD], f'nothing is missing, and it says {line}'); return
    ok(len(line) == 1 and line[0].startswith(SHORT) and len(line[0]) <= 80, line); s = sorted(short.values(), reverse=True); named = [f for f in short if f.m_getname() and any(f.m_getname() + e in line[0] for e in ('.', ',', ' and'))]
    ok(1 <= len(named) <= 2 or not any(f.m_getname() for f in short), f'{line}: named {named}'); ok(all(short[f] >= s[min(len(s), len(named)) - 1] for f in named), f'not the most missed: {line}, {short}'); more = len(short) - len(named); ok((f'and {more} more.' in line[0]) == bool(more), f'{more} more: {line}')


# ---------------------------------------------------------------- the questions

def two_hundred():
    "Two hundred random houses: to the last arrow, whatever is where."
    h = Home(1); r = random.Random(7); n = tops = shorts = 0; pool = [h.mk(r.choice(LISTED)) for _ in range(90)] + [h.pick]; junk = [h.mk(k) for k in OTHER for _ in range(4)]
    with watched(h) as moves:
        for turn in range(200):
            h.clear(); h.forget(); carry = r.sample(pool, r.choice((1, 3, 12, 30, 64))); want = {f: r.choice((1, 2, 5, 30, 400, 40000)) for f in carry}; h.p.items.update(want); h.p.items.update({f: r.randint(1, 3) for f in r.sample(junk, 5)})
            t = h.do('this'); ok(h.known() == want and len(t) == 1 and t[0].startswith('Counted'), f'{turn}: it remembers {len(h.known())} of {len(want)}: {t}')
            for f in want:  # days go by
                q = r.random(); h.p.items[f] = 0 if q < .3 else r.randint(0, want[f]) if q < .7 else want[f] * r.choice((1, 1, 2))
                if not h.p.items[f]: del h.p.items[f]
            for i in range(6): h.H.p_room[i] = r.choice((0, 1, 2, 2, 2))
            for f in (*want, *r.sample(pool, 10), *junk):
                for c in r.sample([*h.chests, *h.theirs], r.choice((0, 1, 1, 2, 4))): c.items[f] = r.choice((1, 3, 20, 300, 50000))
            all_, rest = h.sums(), [dict(c.items) for c in h.theirs]; shut = [dict(c.items) for i, c in enumerate(h.chests) if not h.open(i)]; have, short = expect(h, want); moves.clear(); t = h.do('top'); mine = [m for m in moves]
            honest(h, mine, want); ok({f: k for f, k in h.p.items.items() if k} == have, f'{turn}: he has {[(f, h.p.items.get(f, 0), have.get(f, 0)) for f in {*have, *h.p.items} if h.p.items.get(f, 0) != have.get(f, 0)][:4]}'); ok(h.sums() == all_, f'{turn}: something is lost or made'); ok(rest == [dict(c.items) for c in h.theirs], 'it took from what is not his chests'); ok(shut == [dict(c.items) for i, c in enumerate(h.chests) if not h.open(i)], 'it took from a room that is shut')
            told(t, short, bool(mine)); n += len(mine); tops += 1; shorts += bool(short); moves.clear(); t = h.do('top'); ok(not [m for m in moves] and h.sums() == all_, 'a second time, and something moves'); told(t, short, False)
    ok(shorts > 40 and tops - shorts > 5, f'{shorts} short of {tops}'); return f'{tops} houses, {n} moves, {shorts} times something was out; nothing lost, nothing made, nothing too many'


def as_ever():
    "Putting things in does to the last arrow what it does without this help; and off, there is no box at all."
    out = {}; texts = {}
    for how in ('on', 'learned', 'off', 'gone'):
        h = Home(2); w, s, so = h.w, h.s, h.so; T = [h.mk(k) for k in (*LISTED, *OTHER) for _ in range(6)]
        if how == 'learned': h.p.items[T[0]] = 5; h.do('this'); h.p.items.clear()
        if how == 'off': h.t.m_flip()
        if how == 'gone': h.t.m_opened = lambda c: False
        w.notes.clear(); w.menus.clear(); w.heard.clear(); seen = []; used = h.basket.used
        for i in range(4):
            for j, f in enumerate(T): h.basket.items[f] = 1 + (i * 7 + j) % 5
            h.basket.items[w.form('TM_DoorKey')] = 1; h.H.p_room[2] = 0 if i == 2 else 2
            m = len(w.menus); h.press('in'); seen.append([x[1] for x in w.menus[m:]]); s.run(8.); h.p.items.pop(w.form('TM_DoorKey'), None)
        ours = [x for x in w.menus if x[1] in (FIRST, AGAIN)]; k = {f: j for j, f in enumerate(T)}; out[how] = ([{k.get(f, f.id): n for f, n in c.items.items()} for c in h.all()], [t for t in h.say(0) if 'Put away' in t], h.basket.used - used); texts[how] = len(ours)
        ok(texts[how] == (4 if how in ('on', 'learned') else 0), f'{how}: {ours}'); ok(h.basket.used - used == 4, f'{how}: opened {h.basket.used - used} times'); ok(not w.errors, w.errors)
        if how == 'learned': ok({x[1] for x in ours} == {AGAIN} and h.known() == {T[0]: 5}, 'it asks as if it knew nothing')
    ok(out['on'] == out['gone'] and out['learned'] == out['gone'], 'with the help on the basket does something else'); ok(out['off'] == out['gone'], 'switched off, the basket is not what it was')
    h = Home(3); h.p.items[h.mk('Ammunition')] = 3; t, m = h.press('no'); u = h.basket.used; ok(not t and m == [FIRST] and not h.t.v_job and not h.known() and u == 0, f'never mind, and still: {t}'); h.do('this'); t, m = h.press('no'); ok(not t and m == [AGAIN] and not h.t.v_job and h.basket.used == u, f'never mind, and still: {t}'); return f'{len(out["gone"][1])} times put away, the same with it, without it and switched off'


def what_counts():
    "Only what is on the list, the arrows on his back too, and never what is worn, marked, conjured or this house's own."
    h = Home(4); w = h.w; nosale, bound = 'fk:0FF9FB:Skyrim.esm', 'fk:10D501:Skyrim.esm'; ids = [k.form.id for k in h.t.p_never]; ok(ids == [nosale, bound] and h.t.p_conjured.form.kind == 'Ammunition' and h.t.p_lockpick.form is h.pick and h.pick.kind == 'MiscItem', f'the list names the wrong things: {ids}')
    good = [h.mk(k) for k in LISTED for _ in range(2)] + [h.pick]; bad = [h.mk(k) for k in OTHER] + [h.mk('Ingestible', kw=(nosale,)), h.mk('Ammunition', kw=(bound,)), h.t.p_conjured.form, w.form('TM_DoorKey'), w.form('TM_WardensCandle'), w.form('fk:00000F:Skyrim.esm')]
    for i, f in enumerate((*good, *bad)): h.p.items[f] = 3 + i
    h.p.worn |= {good[0], good[1], bad[1]}; mine = h.mk('Ingestible'); ours = w.form('TM_Ours'); ours.rec = dict(ours.rec, Items=[*ours.rec['Items'], mine.id]); h.p.items[mine] = 4; before = dict(h.p.items)
    t = h.do('this'); ok(h.known() == {f: 3 + i for i, f in enumerate(good)}, f'it remembers {h.known()}'); ok(h.p.items == before, 'counting moved something'); ok(t == [f'Counted. {len(good)} kinds of things.'], t)
    for f in (*good, *bad, mine): h.chests[9].items[f] = 500
    h.p.items = {f: n for f, n in before.items() if f not in good}; h.do('top'); ok(h.p.items == before, 'it did not bring exactly what he had')
    # nothing of the kind at all: what it knew is not thrown away for that
    h.p.items = {bad[0]: 1}; t = h.do('this'); ok(t == ['You carry nothing it could keep count of.'] and len(h.known()) == len(good), t); h.forget(); t = h.do('this'); ok(t == ['You carry nothing it could keep count of.'], t); _, m = h.press('no'); ok(m == [FIRST], f'nothing remembered, and it offers to fill his pack: {m}')
    h.p.items = {good[0]: 1}; t = h.do('this'); ok(h.known() == {good[0]: 1} and 'One kind' in t[0], t); h.p.items = {good[1]: 9}; h.do('this'); ok(h.known() == {good[1]: 9}, 'the old list and the new one are mixed'); return f'{len(good)} counted, {len(bad) + 1} left alone'


def too_much():
    "A very full pack: the 64 kinds he has most of, and it says so. And rows that move while it looks."
    h = Home(5); r = random.Random(3); told_ = 0
    for n in (63, 64, 65, 200, 500):
        h.clear(); h.forget(); L = [h.mk(r.choice(LISTED)) for _ in range(n)]
        for i, f in enumerate(L): h.p.items[f] = r.choice((1, 7, 50, 3000)) * 10 + r.randint(0, 9)
        for _ in range(n): h.p.items[h.mk(r.choice(OTHER))] = 1
        t = h.do('this'); k = h.known(); ok(len(k) == min(n, 64) and all(h.p.items[f] == q for f, q in k.items()), f'{n}: {len(k)}'); left = [h.p.items[f] for f in L if f not in k]; ok(not left or max(left) <= min(k.values()), f'{n}: it kept {min(k.values())} and left out {max(left or [0])}'); ok(('the 64 kinds you have most of' in t[0]) == (n > 64) and len(t) == 1, t)
        for f in L: h.chests[0].items[f] = 50000; h.p.items.pop(f)
        h.do('top'); ok({f: h.p.items.get(f, 0) for f in L if h.p.items.get(f)} == k, 'not what it remembers')
    # while it looks he picks things up, drinks the last of one, and the game puts new rows first or last as it likes
    for turn in range(60):
        h.clear(); h.forget(); L = [h.mk(r.choice(LISTED)) for _ in range(50)]; O = [h.mk('MiscItem') for _ in range(150)]; rows = L + O; r.shuffle(rows); h.p.items.update({f: 5 for f in rows}); h.press('this', .1); gone = set(); k = 0
        while h.t.v_job == 1 and k < 200:
            k += 1; h.s.run(.2)
            if k < 9 and r.random() < .7:
                f = r.choice(rows); rows.remove(f); h.p.items.pop(f); gone.add(f); new = h.mk('MiscItem'); h.p.items = {new: 1, **h.p.items} if r.random() < .5 else {**h.p.items, new: 1}; h.p.items = dict([*{h.mk('MiscItem'): 1}.items(), *h.p.items.items()]) if r.random() < .5 else h.p.items
        got = h.known(); ok(all(f in got for f in L if f not in gone), f'{turn}: {sum(f not in got for f in L if f not in gone)} kinds slipped past while the rows moved'); ok(set(got) <= set(L), 'something else is on the list'); ok(not h.w.errors, h.w.errors)
    return 'up to 500 kinds; 60 packs that changed under its hands'


def no_longer():
    "A mod taken out, a brew drunk to the last bottle, another brew under the same number: skipped, said once, forgotten."
    h = Home(6); t = h.t; n = 0
    for how in ('None', 'missing', 'forgotten', 'another', 'the same brew'):
        for loaded in (False, True):
            h.clear(); h.forget(); brew = h.mk('Ingestible', 'Tonic of Bears', 0xFF000A31); arrow = h.mk('Ammunition', 'Long Arrow', 0x8C000801); light = h.mk('Ammunition', 'Short Arrow', 0xFE012801); h.p.items.update({brew: 6, arrow: 20, light: 8}); h.do('this'); h.p.items.clear(); h.chests[4].items[brew] = 9; h.chests[0].items.update({arrow: 50, light: 50})
            if how in ('None', 'missing', 'forgotten'): h.chests[4].items.clear()
            if how == 'None': t.v_what[t.v_what.index(brew)] = None
            elif how == 'missing': t.v_what[t.v_what.index(brew)] = (none := h.mk('nothing', '')); none.number = 0
            elif how == 'forgotten': brew.number = 0; brew.rec['Name'] = ''
            elif how == 'another': brew.rec['Name'] = 'Tonic of Wolves'
            if loaded: h.w.load(); h.s.run(2.)
            all_ = h.sums()
            with watched(h) as moves: said = h.do('top')
            ok(h.sums() == all_, 'something is lost or made')
            if how == 'the same brew': ok(h.p.items[brew] == 6 and said == ['Packed. You have all you like to carry.'], f'his own brew is not brought: {said}'); n += 1; continue
            ok(not h.p.items.get(brew) and h.p.items[arrow] == 20 and h.p.items[light] == 8, f'{how}: {h.p.items}'); ok(said == ['Still short of Tonic of Bears.'], f'{how}: {said}'); ok(h.known() == {arrow: 20, light: 8} and t.v_known == 2, f'{how}: it is still on the list'); said = h.do('top'); ok(said == [HAD], f'{how}: said again: {said}'); n += 1
    # everything on the list has gone: then there is nothing to ask for, and the first box comes back
    h.clear(); h.forget(); L = [h.mk('Scroll') for _ in range(3)]; h.p.items.update({f: 2 for f in L}); h.do('this'); h.p.items.clear()
    for f in L: f.number = 0
    said = h.do('top'); ok(said[0].startswith(SHORT) and t.v_known == 0, said); _, m = h.press('no'); ok(m == [FIRST], f'nothing left to bring, and it offers: {m}'); h.p.items[h.mk('Scroll')] = 2; h.do('this'); ok(t.v_known == 1, 'and it learns nothing new'); return f'{n} of them, with a load and without'


def loads():
    "A load at any moment of either, also when what was going on goes on by itself: nothing twice, nothing left out."
    n = 0; h = Home(7); r = random.Random(11); w = h.w
    for turn in range(60):
        busy, slow = r.choice((0., .3, .7)), r.choice((0., 0., .2)); h.clear(); h.forget(); L = [h.mk(r.choice(LISTED)) for _ in range(r.choice((5, 30, 64)))]; want = {f: r.randint(1, 90) for f in L}; h.p.items.update(want); h.p.items.update({h.mk('MiscItem'): 1 for _ in range(40)})
        with watched(h, busy, slow) as moves:
            h.press('this', .1); t = 0
            while h.t.v_job and t < 400:
                t += 1; h.s.run(.2)
                if r.random() < .3 and t < 30: w.load(); n += 1
            h.s.run(3.); ok(h.known() == want, f'{turn}: after a load while it counts it knows {len(h.known())} of {len(want)}')
            for f in L: h.p.items[f] = r.randint(0, want[f]); h.chests[r.randrange(13)].items[f] = r.randint(0, 120); h.chests[r.randrange(13)].items[f] = r.randint(0, 120)
            all_ = h.sums(); have, short = expect(h, want); moves.clear(); m = len(w.notes); h.press('top', .1); t = 0
            while h.t.v_job and t < 400:
                t += 1; h.s.run(.2)
                if r.random() < .3 and t < 30: w.load(); n += 1
            h.s.run(3.); mine = [q for q in moves if q[1] in want]; ok(all(q[0] in h.chests and q[3] is h.p for q in mine), 'something went another way'); ok(h.sums() == all_, f'{turn}: something is lost or made'); ok(all(h.p.items.get(f, 0) <= max(want[f], have.get(f, 0)) for f in L), f'{turn}: too much of something'); ok(all(h.p.items.get(f, 0) == have.get(f, 0) for f in L), f'{turn}: busy {busy} slow {slow}: {[(f, h.p.items.get(f, 0), have.get(f, 0)) for f in L if h.p.items.get(f, 0) != have.get(f, 0)][:3]}'); said = h.ours(m); ok(len(said) == 1, f'{turn}: said {said}'); told(said, short, bool(mine)); ok(not w.errors, w.errors)
    # a save in the middle whose clock never ran again, and one that was made in the middle and opened somewhere else
    f = h.mk('Ammunition'); h.clear(); h.forget(); h.p.items[f] = 9; h.do('this'); h.p.items.clear(); h.chests[0].items[f] = 99; h.press('top', .1); h.t.form.timer = None; w.load(); h.wait(); ok(h.p.items.get(f) == 9, 'a clock that stopped is never wound again')
    h.p.items.clear(); h.press('top', .1); h.s.away(); w.load(); h.s.run(2.); ok(h.t.v_job == 0 and not h.p.items.get(f), 'it brings him things out in the snow'); h.s.home(); h.s.run(3.); ok(not h.p.items.get(f), 'and it begins again when he comes home')
    # the clock is lost and nothing was loaded: the basket is his all the same
    h.press('top', .1); h.t.form.timer = None; h.s.run(1.); t, m = h.press('in'); ok(t and t[0].startswith(PACKING) and not m, f'{t} {m}'); h.s.run(31.); t, m = h.press('in'); ok(m == [AGAIN] and not t, f'the basket stays shut: {t}'); return f'{n} loads in the middle'


def the_bell():
    "The bell, the door, the switch: it stops where it stands, says nothing more, and what has moved has moved. The bell's own rules for the basket are as they were."
    h = Home(8); w, s, H = h.w, h.s, h.H; n = 0
    for how in ('bell', 'phase', 'leaving', 'shut', 'off'):
        for job in ('this', 'top'):
            h.clear(); h.forget(); L = [h.mk('Ammunition') for _ in range(64)]; O = {h.mk('Book'): 1 for _ in range(150)}; want = {f: 10 for f in L}; h.p.items.update(want); h.p.items.update(O); ok(len(h.do('this')) == 1 and h.known() == want, 'it did not learn')
            if job == 'top': [h.p.items.pop(f) for f in L]; [h.chests[12].items.__setitem__(f, 30) for f in L]
            else: h.p.items[h.mk('Scroll')] = 7
            all_ = h.sums(); m = len(w.notes); h.press(job, .1); s.run(.5); ok(h.t.v_job, 'over before it could be stopped'); some = sum(h.p.items.get(f, 0) for f in L); ok(job == 'this' or 0 < some < 640, f'{some} moved'); k = len(h.ours(m))
            if how == 'bell': s.p.x, s.p.y = -300., 1000.; w.night.p_wave = 5; w.night.p_phase = 1; H.p_nights.m_begin(); H.m_bell()
            elif how == 'phase': w.night.p_phase = 2
            elif how == 'leaving': s.away()
            elif how == 'shut': H.p_sw.p_shut = True
            else: h.t.m_flip(); k += 1
            if how == 'leaving': s.run(.6); ok(h.ours(m)[k:] == [f"You were gone before it had finished {'counting' if job == 'this' else 'packing'}."], f'he has left, and it says {h.ours(m)[k:]}'); k += 1  # or he believes he is packed
            s.run(.4); some = sum(h.p.items.get(f, 0) for f in L); s.run(6.); ok(h.t.v_job == 0, f'{how}: it goes on'); ok(sum(h.p.items.get(f, 0) for f in L) == some, f'{how}: it still brings things'); ok(h.sums() == all_, f'{how}: something is lost or made'); ok(len(h.ours(m)) == k, f'{how}: it speaks: {h.ours(m)}'); ok(h.known() == want, f'{how}: half a list'); n += 1
            # and then, on the night: the basket opens, nothing asks, nothing is said
            if how == 'shut': H.p_sw.p_shut = True  # the house has opened by itself again meanwhile
            if how in ('bell', 'phase', 'shut') and h.basket.on: q = len(w.menus); u = h.basket.used; h.basket.fire('onactivate', w.player); s.run(1.); ok(len(w.menus) == q and h.basket.used == u + 1, f'{how}: a box in a raid')
            if how == 'bell': w.main.m_nightwon(5); s.run(.5); w.night.p_phase = 0; s.run(8.); s.home(); s.run(2.)
            elif how == 'phase': w.night.p_phase = 0
            elif how == 'leaving': s.home()
            elif how == 'shut': H.p_sw.p_shut = False
            else: q = len(w.menus); h.press('in'); ok(len(w.menus) == q, 'switched off, and a box comes'); h.t.m_flip()
            s.run(3.); ok(h.t.v_job == 0 and h.known() == want, f'{how}: afterward {h.t.v_job}')
            if job == 'top': h.do('top'); ok(all(h.p.items.get(f) == 10 for f in L) and h.sums() == all_, f'{how}: the next time it does not finish')
    # somebody asks for him, or somebody attacks: the basket just opens
    for how in ('scene', 'fight', 'menu'):
        if how == 'scene': H.p_main.m_occupied = lambda: True
        if how == 'fight': h.p.foe = w.o['TM_Basket']
        if how == 'menu': w.inmenu = True
        q = len(w.menus); u = h.basket.used; h.basket.fire('onactivate', w.player); s.run(.4); ok(len(w.menus) == q and h.basket.used == u + 1, f'{how}: {w.menus[q:]}')
        if how == 'scene': del H.p_main.m_occupied
        h.p.foe = None; w.inmenu = False; s.run(1.)
    # the box is open, and by the time he has chosen everything is different
    for how in ('bell', 'gone', 'fight', 'scene'):
        for b in range(4):
            [h.p.items.pop(f, None) for f in L]; known = h.known(); u = h.basket.used; m = len(w.notes)
            def late(q):
                if q.name != AGAIN: return s.answer(q)
                if how == 'bell': w.night.p_phase = 1
                elif how == 'gone': h.p.cell = w.away
                elif how == 'fight': h.p.foe = h.basket
                else: H.p_main.m_occupied = lambda: True
                return b
            w.answer = late; w.press('TM_Basket'); w.answer = s.answer; s.run(3.); ok(h.basket.used == u + (b == 0), f'{how}, {b}: opened {h.basket.used - u} times'); ok(not any(h.p.items.get(f) for f in L) and h.known() == known and not h.ours(m) and not h.t.v_job, f'{how}: he chose {b}, and it was done all the same')
            w.night.p_phase = 0; h.p.cell = w.barrow; h.p.foe = None
            if how == 'scene': del H.p_main.m_occupied
    ok(not w.errors, w.errors); return f'{n} times stopped in the middle, and 16 boxes answered too late'


def twice():
    "The same press twice, a press while it works, a menu opened in the middle, and the basket not yet empty."
    h = Home(9); w, s = h.w, h.s; L = [h.mk('Ingestible') for _ in range(64)]; h.p.items.update({f: 4 for f in L}); h.p.items.update({h.mk('Book'): 1 for _ in range(200)}); h.press('this', .1); m = len(w.menus); t, q = h.press('this', .2); ok(not q and t == ['Still counting. Hold on.'], f'{t} {q}'); h.wait(); ok(len(h.known()) == 64, 'the second press spoiled the first')
    [h.p.items.pop(f) for f in L]; [h.chests[4].items.__setitem__(f, 7) for f in L]; h.press('top', .1); u = h.basket.used
    for b in ('top', 'in', 'this'): t, q = h.press(b, .1); ok(not q and t == ['Still packing. Hold on.'] and h.basket.used == u, f'{b}: {t} {q}')
    h.wait(); ok(all(h.p.items.get(f) == 4 and h.chests[4].items[f] == 3 for f in L), 'not what he carries')
    # two presses in one breath, as a hand does that shakes: one box. Here the first is still open when the second comes
    boxes = []
    def slow(q):
        if q.name == AGAIN: boxes.append(q); w.inmenu = paused; g = X.getcurrent(); w.at(w.t + .5, g.switch); w.hub.switch(); w.inmenu = False; return 0
        return s.answer(q)
    for paused in (False, True):  # whether a box counts as a menu, nobody could tell us for certain
        boxes.clear(); v = h.basket.used; w.answer = slow; [h.basket.fire('onactivate', w.player) for _ in range(3)]; w.at(w.t + .1, lambda: h.basket.fire('onactivate', w.player)); s.run(2.); w.answer = s.answer; ok(len(boxes) == 1 and h.basket.used == v + 1, f'{len(boxes)} boxes, opened {h.basket.used - v} times, paused {paused}')
    u = h.basket.used; h.t.v_asking = True; h.t.v_askedat = w.utility.m_getcurrentrealtime() - 5.; t, q = h.press('no'); ok(q == [AGAIN], 'a box that was never answered locks the basket')
    # he opens his pack while it works: it waits for him, and goes on
    [h.p.items.pop(f) for f in L]; h.chests[4].items.update({f: 9 for f in L}); h.press('top', .1); s.run(.3); w.inmenu = True; s.run(.4); some = sum(h.p.items.get(f, 0) for f in L); s.run(5.); ok(sum(h.p.items.get(f, 0) for f in L) == some < 256, 'things move while a menu is open'); w.inmenu = False; h.wait(); ok(all(h.p.items.get(f) == 4 for f in L), 'and then it forgets the rest')
    # the same between two of the kinds, with a script that has to wait at every call it makes
    [h.p.items.pop(f) for f in L]; h.chests[4].items.update({f: 9 for f in L})
    with watched(h, 1.):
        h.press('top', .1); s.run(3.); w.inmenu = True; s.run(1.5); some = sum(h.p.items.get(f, 0) for f in L); ok(0 < some < 200, f'{some} moved already'); s.run(6.); ok(sum(h.p.items.get(f, 0) for f in L) == some, 'it goes on in the middle of a menu'); w.inmenu = False; h.wait(200.)
    ok(all(h.p.items.get(f) == 4 for f in L), 'and then it forgets the rest')
    # the box does not come up: the game says so with a number under nought
    u = h.basket.used; q = w.form(AGAIN); q.m_show = lambda *a: -1; w.press('TM_Basket'); s.run(1.); del q.m_show; ok(h.basket.used == u + 1 and not h.t.v_job, 'no box, and no basket'); s.run(2.)
    # what he has only just put in the basket is not missed: it waits until it is where it belongs
    for c in h.chests: c.items.clear()
    [h.p.items.pop(f) for f in L]; h.basket.items.update({f: 6 for f in L}); h.basket.items.update({h.mk('Book'): 2 for _ in range(60)}); all_ = h.sums(); h.press('in', .1); said = h.do('top'); ok(all(h.p.items.get(f) == 4 for f in L) and h.sums() == all_ and said == ['Packed. You have all you like to carry.'], f'{said}: {sum(h.p.items.get(f, 0) for f in L)}'); ok(not h.basket.items, 'the basket is not empty')
    [h.p.items.pop(f) for f in L]; h.basket.items[L[0]] = 4; said = h.do('top'); ok(h.p.items.get(L[0]) == 4, f'left in the basket from before, and missed: {said}')
    # a room has just been lit, and its things go down to it out of the same chest that he is filled from
    rr = random.Random(8)
    for turn in range(30):
        h.clear(); want = {f: 4 for f in L}; h.chests[9].items.update({f: rr.randint(1, 9) for f in L}); all_ = h.sums(); have, _ = expect(h, want)
        with watched(h, .5) as moves: h.press('top', .1); s.run(rr.choice((.1, .5, 2.))); h.so.m_again(2); h.wait(200.); s.run(12.)
        ok(h.sums() == all_ and not [q for q in moves if q[3] is None], f'{turn}: something is lost or made'); ok(all(h.p.items.get(f, 0) <= 4 for f in L), f'{turn}: too much'); n = sum(h.p.items.get(f, 0) != have.get(f, 0) for f in L); ok(n == 0, f'{turn}: {n} kinds missed while they were on their way')
    h.clear(); h.chests[4].items.update({f: 9 for f in L})
    none = {None: 1}; h.basket.items = none; [h.p.items.pop(f, None) for f in L]; h.chests[4].items.update({f: 9 for f in L}); t0 = w.t; said = h.do('top'); ok(said == ['Packed. You have all you like to carry.'] and w.t - t0 < 20., f'something nobody knows lies in the basket, and it waits for ever: {said}'); h.basket.items = {}; ok(not w.errors, w.errors); return 'one box to a press, and nothing at cross purposes'


def the_market():
    "What is under way to the market isn't his to be filled from, and what somebody else threw into that sack is: it goes into the chest for everything else first, and from there to him."
    h = Home(16); w, s = h.w, h.s; m = w.o['TM_MarketQuest'].sc('tm_market'); sack = w.o['TM_MarketSack']; a, b = h.mk('Ammunition'), h.mk('Ingestible'); h.p.items.update({a: 30, b: 4}); h.do('this'); h.p.items.clear()
    m.v_what = [a] + [None] * 127; m.v_many = [50] + [0] * 127; m.v_kinds = 1; m.v_count = 50; m.v_due = 100; m.v_who = 0; m.v_saidon = m.m_today(); m.v_far = 2; sack.items.update({a: 50}); h.chests[9].items[b] = 9
    said = h.do('top'); ok(sack.items == {a: 50} and h.p.items == {b: 4} and said[0].startswith(SHORT), f'on its way to market, and he is filled from it: {said} {h.p.items}'); m.m_flip(); s.run(6.); ok(h.chests[9].items.get(a) == 50 and not sack.items, 'the market is off, and it is not his again'); h.do('top'); ok(h.p.items == {a: 30, b: 4} and h.chests[9].items[a] == 20, h.p.items); m.m_flip()
    h.p.items.clear(); h.chests[9].items.clear(); sack.items[a] = 40; s.run(6.); h.do('top'); ok(h.p.items == {a: 30} and h.chests[9].items.get(a) == 10 and not w.errors, f'thrown in by somebody else: {h.p.items}'); return 'nothing out of the sack, and all of it once it is in the chest again'


def words():
    "The line at the end: the two most missed by name, how many more, and never too long for the headset. Every text of it."
    h = Home(10); t = h.t; most = 0; n = 0
    for a in ('Iron Arrow', 'Potion of Extreme Healing', 'A' * 40, 'B' * 61, 'C' * 90, ''):
        for b in ('Lockpick', 'Elixir of the Defender of the Faith', 'D' * 70, ''):
            for k in range(1, 65):
                if k == 1 and b or not a and b: continue
                s = SHORT + t.m_names(a, b, k) + '.'; most = max(most, len(s)); n += 1; ok(len(s) <= 80, f'{len(s)}: {s}'); named = [x for x in (a, b) if x and x in s]; more = k - len(named); ok(not named or (f'and {more} more.' in s) == (more > 0), f'{k}: {s}'); ok(named or k == 1 and 'one thing' in s or f'{k} things' in s, s)
    ok(t.m_names('Iron Arrow', 'Lockpick', 2) == 'Iron Arrow and Lockpick' and t.m_names('Iron Arrow', 'Lockpick', 5) == 'Iron Arrow, Lockpick and 3 more' and t.m_names('Iron Arrow', '', 1) == 'Iron Arrow', 'not said as people say it')
    L = [h.mk('Ammunition', x) for x in ('Oak Arrow', 'Ash Arrow', 'Elm Arrow', 'Yew Arrow')]; h.p.items.update({f: 50 for f in L}); h.do('this'); h.p.items.clear(); [h.chests[0].items.__setitem__(f, q) for f, q in zip(L, (45, 10, 50, 30))]; said = h.do('top'); ok(said == ['Still short of Ash Arrow, Yew Arrow and 1 more.'], said)
    G = [h.mk('SoulGem', 'Grand Soul Gem') for _ in range(2)]; h.p.items.clear(); h.p.items.update({G[0]: 9, G[1]: 8, L[0]: 5}); h.do('this'); h.p.items.clear(); [c.items.clear() for c in h.chests]; said = h.do('top'); ok(said == ['Still short of Grand Soul Gem, Oak Arrow and 1 more.'], f'the same name twice: {said}'); h.p.items.update({f: 5 for f in L}); h.do('this')
    src = open('src/papyrus/TM_TopUp.psc').read(); import re
    for q in re.findall(r'Notification\("([^"]*)', src): most = max(most, len(q)); ok(len(q) <= 80 and '!' not in q, q)
    for m in (FIRST, AGAIN): b = [str(x['Text']) for x in h.w.form(m).rec['MenuButtons']]; ok(b[0] == 'Put things in' and b[-1] == 'Never mind' and ('Top me up' in b) == (m == AGAIN), b)
    def flip(): s = h.s; s.want.update({'TM_BugMenu': 7, 'TM_MagicMenu': 5, 'TM_HandyMenu': 3}); q = len(h.w.notes); h.H.m_bug(); s.run(.5); [s.want.pop(x) for x in ('TM_BugMenu', 'TM_MagicMenu', 'TM_HandyMenu')]; return h.say(q)
    a, b = flip(), t.p_helps; c, d = flip(), t.p_helps; ok(not b and d and len(a) == len(c) == 1 and a[0].startswith('Off.') and c[0].startswith('On.'), f'the menu means another one: {a} {c}'); ok(len(h.known()) == 4, 'switched off and on, it has forgotten everything'); return f'{n} lines, the longest {most} letters'


def nothing_there():
    "Every one of its own things missing, one at a time: the basket opens, and nothing breaks."
    for miss in ('ask', 'askagain', 'lockpick', 'conjured', 'never', 'in never'):
        h = Home(11); f = h.mk('Ammunition'); g = h.mk('Potion'); t = h.t
        if miss == 'in never': t.p_never[0] = None
        else: setattr(t, 'p_' + miss, X._Arr([]) if miss == 'never' else None)
        h.p.items[f] = 5; h.p.items[h.pick] = 2; u = h.basket.used
        if miss == 'ask': _, m = h.press('in'); ok(not m and h.basket.used == u + 1, 'no box, and the basket stays shut'); continue
        h.do('this'); h.p.items.clear(); h.chests[0].items[f] = 9; ok(h.known() == ({f: 5} if miss == 'lockpick' else {f: 5, h.pick: 2}), f'{miss}: {h.known()}'); _, m = h.press('in'); ok(h.basket.used == u + 1 and len(m) == 1, f'{miss}: {m}')
        if miss != 'askagain': h.do('top'); ok(h.p.items.get(f) == 5, miss)
        ok(not h.w.errors, h.w.errors)
    h = Home(12); h.so.p_chests[3] = None; f = h.mk('Scroll'); h.p.items[f] = 3; h.do('this'); h.p.items.clear(); h.chests[12].items[f] = 3; h.do('top'); ok(h.p.items.get(f) == 3, 'a chest that is not there'); return 'seven of them'


def weeks():
    "Living with it: he goes out, comes back with less and with other things, empties his hands into the basket and fills up again. Nights, mornings and moods between."
    tops = 0
    for seed, how in ((13, {}), (14, dict(fuzz=.03, lag=.2))):
        h = Home(seed, **how); w, s = h.w, h.s; r = random.Random(4); L = [h.mk(k) for k in LISTED for _ in range(9)]; J = [h.mk(k) for k in OTHER for _ in range(3)]; stock = {f: r.randint(0, 400) for f in L}
        for f, n in stock.items(): h.chests[r.randrange(13)].items[f] = n
        want = {f: r.randint(1, 40) for f in r.sample(L, 20)}; h.p.items.update(want); h.do('this')
        for day in range(24):
            s.away(); used = {f: r.randint(0, h.p.items.get(f, 0)) for f in L}
            for f, n in used.items(): h.p.items[f] = h.p.items.get(f, 0) - n; h.p.items[f] or h.p.items.pop(f)
            for f in r.sample(L + J, 8): h.p.items[f] = h.p.items.get(f, 0) + r.randint(1, 60)
            s.morning(r.choice((8., 14., 20., 23.))); had = {f: h.sums().get(f, 0) for f in L + J}
            if day % 3 == 0: [h.basket.items.__setitem__(f, h.p.items.pop(f)) for f in J if f in h.p.items]; h.press('in'); s.run(r.choice((.2, 1., 9.)))
            if day % 7 == 6: want = {f: n for f, n in h.p.items.items() if f in L or f is h.pick}; h.do('this'); ok({f: n for f, n in h.known().items() if f in L} == {f: n for f, n in want.items() if f in L}, f'day {day}: {h.known()}'); want = h.known()
            if day % 5 == 4: s.kept(5); s.home(); s.run(2.)
            have, short = expect(h, want); m = len(w.notes); h.press('top'); h.wait(); said = h.ours(m); ok({f: h.p.items.get(f, 0) for f in L} == {f: have.get(f, 0) for f in L}, f'day {day}: not what he should have'); ok({f: h.sums().get(f, 0) for f in L + J} == had, f'day {day}: something is lost or made'); ok(len(said) == 1 and said[0].startswith(SHORT) == bool(short), f'day {day}: {said} {len(short)}'); tops += 1; ok(not w.errors, w.errors); s.sound(f'day {day}')
    return f'{tops} days of it, half of them with scripts that wait their turn'


def report():
    out = []
    for f in (two_hundred, as_ever, what_counts, too_much, no_longer, loads, the_bell, twice, the_market, words, nothing_there, weeks):
        if len(sys.argv) > 1 and sys.argv[0].endswith('try_topup.py') and f.__name__ not in sys.argv[1:]: continue
        try: bad, line = [], f()
        except AssertionError as e: bad, line = [str(e)[:600]], ''
        out.append(('topup: ' + f.__name__, bad, line))
    return out


if __name__ == '__main__':
    R = report()
    for name, bad, line in R: print(name, '-', line); [print('  ', b) for b in bad]
    sys.exit(any(b for _, b, _ in R))
