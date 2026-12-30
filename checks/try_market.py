"""The market: does anything ever leave him that he hasn't said yes to, and does what he has said yes to bring exactly what he was told.

The pretend game only counts things, so while this runs its boxes learn more. A piece can be a special one (sharpened, enchanted, named, half used up, stolen): it
goes along when all of its kind go, and when only some of them go nobody knows which. Nothing gets from one box to another while he is somewhere else: the real
game may lose it then. Whatever is made anew, whatever is gone for good and every number a box shows is written down. All of that is put back at the end."""
import contextlib, functools, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT + '/tools']; os.chdir(ROOT)
import world as X, house, annex, annex_market as A, annex_household as AH
from odds import ok
MENU, PACKED, ASK, PURSE = 'TM_MarketMenu', 'TM_MarketPacked', 'TM_MarketAsk', 750
OPEN, OUT, NEVER = 0, 1, 2; AGAIN, SORRY, LEAVE = 1, 2, 3; NO, YES = 0, 1
WORDS = ('market', 'in the chest', 'You have it back', 'You have them back', 'stays with you', 'already gone', 'stays as it was', 'before morning')
KINDS = ('Weapon', 'Armor', 'Ammunition', 'MiscItem', 'Book', 'Ingestible', 'Ingredient', 'SoulGem', 'Scroll'); APART = ('Weapon', 'Armor', 'SoulGem')


@contextlib.contextmanager
def real():
    "Boxes that behave more like boxes."
    old = []
    def put(c, n, f): old.append((c, n, c.__dict__.get(n))); setattr(c, n, f)
    odd = lambda r: r.__dict__.setdefault('odd', {})
    def here(r, to=None):
        w = r.W
        if w.player.cell is not w.barrow and (r.id in w.boxes or to is not None and to.id in w.boxes): w.errors.append(f'{r.name}: something is moved while he is somewhere else')
    def hand(r, f, k, to):  # so many of one kind out of one box and into another, or nowhere
        have = r.items.get(f, 0); k = min(k, have); some = odd(r).get(f, [])
        if k <= 0: return
        went = list(some) if k == have else [some[i] for i in range(len(some)) if i in set(r.W.rng.sample(range(have), k))]
        r.items[f] = have - k; left = [q for q in some if q not in went]; odd(r)[f] = left
        if not left: del odd(r)[f]
        if not r.items[f]: del r.items[f]; getattr(r, 'worn', set()).discard(f)
        if to is None: r.id in r.W.boxes and r.W.gone.append((r.W.t, f, k, went, r.W.chest.items.get(r.W.coin, 0))); return
        to.items[f] = to.items.get(f, 0) + k
        if went: odd(to).setdefault(f, []).extend(went)
    def remove(r, f, n=1, q=False, to=None):
        r.W.spend(); to = to.form if to is not None else None; here(r, to)
        if r is r.W.sack and r.W.part and n > 1: n = max(1, n // 2)   # some of a heap are stolen, say, and only the others go
        hand(r, f.form, n, to)
    def everything(r, to=None, keep=False, quest=False):
        r.W.spend(); to = to.form if to is not None else None; here(r, to)
        if r is r.W.sack and r.W.stuck: return   # the real game doesn't always do it at once
        for f in list(r.items):
            if not keep: odd(r)[f] = [q for q in odd(r).get(f, []) if 'stolen' not in q]
            hand(r, f, r.items[f], to)
    def add(r, f, n=1, q=False):
        r.W.spend(); here(r); f = f.form; r.items[f] = r.items.get(f, 0) + n
        if f is not r.W.coin and r.id in r.W.boxes: r.W.made.append((f, n))
    def activate(r, who, only=False):
        if only and r is r.W.sack: here(r); r.used = getattr(r, 'used', 0) + 1; r.W.window(r); return True
        return old_activate(r, who, only)
    old_activate = X.Ref.m_activate
    def show(m, *a): m.W.shown.append((m.name, a)); return m.W.menu(m)
    def number(f): return 0x29000000 + next(i for i, n in f.W.d.numbered.items() if n == f.id) if f.id in f.W.own else f.rec.get('number', 0x0001397D)
    for n, v in (('boxes', ()), ('gone', []), ('made', []), ('shown', []), ('part', False), ('stuck', False), ('window', lambda w, t: None), ('inmenu', False), ('sack', None), ('chest', None), ('coin', None), ('own', ())): put(X.World, n, v)
    for c, n, f in ((X.Ref, 'm_removeitem', remove), (X.Ref, 'm_removeallitems', everything), (X.Ref, 'm_additem', add), (X.Ref, 'm_activate', activate), (X.Obj, 'm_show', show), (X.Obj, 'm_getformid', number),
                    (X.Obj, 'm_getgoldvalue', lambda f: f.rec.get('gold', -1)), (X.Obj, 'm_isplayable', lambda f: not f.rec.get('hidden')), (X.Util, 'm_isinmenumode', lambda u: u.w.inmenu)): put(c, n, f)
    try: yield
    finally:
        for c, n, f in reversed(old): delattr(c, n) if f is None else setattr(c, n, f)


class Stall:
    "Somebody at home with a pack full of things."
    def __init__(h, seed=1, days=1, who=(0, 1), **k):
        h.w, h.s = house.full(seed, days, **k); w = h.w; h.H = h.s.H; h.p = w.player; h.m = w.o[A.QUEST].sc('tm_market'); h.so = h.H.p_sorter; h.st = h.H.m_servants(); h.n = 0
        w.gone, w.made, w.shown = [], [], []; w.sack = h.sack = w.o['TM_MarketSack']; w.chest = h.chest = w.o[A.CHEST]; w.coin = h.coin = w.main.p_gold.form; h.coin.rec = dict(h.coin.rec, gold=1); w.own = set(w.d.numbered.values())   # a coin is worth one
        h.all = [h.p, h.sack, w.o['TM_Basket'], *[c.form for c in h.so.p_chests]]; w.boxes = {h.sack.id, h.chest.id}; h.stay(*who); h.s.run(1.); w.errors.clear(); h.p.items.clear(); h.p.worn.clear()
    def stay(h, *who):
        for k, i in enumerate(A.WHO): h.st.p_here[i] = k in who; h.st.p_came[i] = 1
        h.st.p_agreed = -1; h.st.p_fresh = h.st.p_fresh if h.st.p_fresh not in A.WHO else -1
    def new(h, kind='MiscItem', gold=30, **rec): h.n += 1; kw = tuple(h.w.form(A_(q)).id for q in rec.pop('kw', ())); return X.Obj(f'thing{h.n}', kind, dict(rec, gold=gold, kw=kw, Name=f'Thing {h.n}'))
    def give(h, f, n=1, *odd, to=None):
        to = to or h.p; to.items[f] = to.items.get(f, 0) + n
        if odd: to.__dict__.setdefault('odd', {}).setdefault(f, []).extend(f'{f.name}: {q}' for q in odd)
        return f
    def fill(h, *what, slow=0., steps=0.):
        "What he does in the window: things from his pack into the sack, or out again with a number below nothing. slow: it comes late. steps: it doesn't stop the clock."
        def go(sack):
            def one(f, n):
                a, b = (h.p, sack) if n > 0 else (sack, h.p); have = a.items.get(f, 0); k = min(abs(n), have); some = a.__dict__.setdefault('odd', {}).get(f, [])
                if f in h.quest: return   # the game's own window won't
                if not k: return
                went = some[:k]; a.odd[f] = some[k:]; a.items[f] = have - k
                if not a.items[f]: del a.items[f]; getattr(a, 'worn', set()).discard(f)
                if went: b.__dict__.setdefault('odd', {}).setdefault(f, []).extend(went)
                b.items[f] = b.items.get(f, 0) + k; h.w.favourites.discard(f)
            def now():
                if steps:
                    h.m.form.fire('onmenuopen', 'ContainerMenu')
                    for i, (f, n) in enumerate(what): h.w.at(h.w.t + steps * (i + 1), lambda f=f, n=n: one(f, n))
                    h.w.at(h.w.t + steps * (len(what) + 1), lambda: h.m.form.fire('onmenuclose', 'ContainerMenu'))
                else: [one(f, n) for f, n in what]
            h.w.at(h.w.t + slow, now) if slow else now()
        h.w.window = go
    quest = frozenset()
    def press(h, menu=None, packed=None, ask=None, t=5.):
        "One press on the chest for everything else, and what comes of it: the boxes with their numbers, what is said, and how often the chest itself opened."
        for k, v in ((MENU, menu), (PACKED, packed), (ASK, ask)):
            if v is not None: h.s.want[k] = v
        a, b, c = len(h.w.shown), len(h.w.notes), getattr(h.chest, 'used', 0); h.s.at(A.CHEST); h.w.press(A.CHEST); h.s.run(t); [h.s.want.pop(k, None) for k in (MENU, PACKED, ASK)]
        return [q for q in h.w.shown[a:] if 'Market' in q[0]], ours(h.w.notes[b:]), getattr(h.chest, 'used', 0) - c
    def send(h, *what, ask=YES, t=5., **k):
        "The whole way: he asks for it, puts these in, and answers."
        h.fill(*what, **k); r = h.press(menu=OUT, ask=ask, t=t); h.w.window = lambda s: None; return r
    def count(h): return {f: n for f in {f for b in h.all for f in b.items} if f is not h.coin for n in [sum(b.items.get(f, 0) for b in h.all)]}
    def odds(h): return sorted(q for b in h.all for v in b.__dict__.get('odd', {}).values() for q in v)
    def lost(h, was, odd=None):
        "Everything that was there is there, or has been sold. Nothing is there twice, and each special piece is still what it was."
        now = h.count(); sold = {}
        for _, f, n, _, _ in h.w.gone: sold[f] = sold.get(f, 0) + n
        for f in {*was, *now, *sold}: ok(now.get(f, 0) + sold.get(f, 0) == was.get(f, 0), f'{f}: {was.get(f, 0)} before, {now.get(f, 0)} now, {sold.get(f, 0)} sold')
        if odd is not None: ok(sorted(h.odds() + [q for g in h.w.gone for q in g[3]]) == odd, f'special pieces: {odd} before, {h.odds()} now')
        ok(not h.w.made, f'made anew: {h.w.made}')
    def fine(h, when=''): ok(not h.w.errors, f'{when}: {h.w.errors[:2]}'); return True
    def morning(h, hour=10., wait=4.): n = len(h.w.notes); h.s.morning(hour); h.s.run(wait); return ours(h.w.notes[n:])
    def gold(h): return h.chest.items.get(h.coin, 0)
    def ring(h): h.w.night.p_wave = 5; h.w.night.p_phase = 1; h.H.p_nights.m_begin(); h.H.m_bell()
    def bell(h): h.p.x, h.p.y, h.p.z = -300., 1000., 0.; h.ring(); h.s.run(.4)
    def over(h): h.w.day += .5; h.w.main.m_nightwon(5); h.s.run(.5); h.w.night.p_phase = 0; h.s.run(8.); h.s.home(); h.s.run(4.)


def dawn(h, it=None): h.w.day += 1; it.m_dawn() if it else h.H.m_dawn(True)   # another day, by the clock too
def A_(q): return f'fk:{X.FK["Keyword"][q][1]:06X}:{X.FK["Keyword"][q][0]}'
def ours(N): return [t for _, t in N if any(q in t for q in WORDS)]
def tried(f):  # every question is asked with the better boxes
    @functools.wraps(f)
    def g(*a):
        with real(): return f(*a)
    return g


def heap(h, R):
    "What somebody might want to be rid of: a few kinds or very many, cheap and dear, some of it special."
    out = []
    for _ in range(R.choice((1, 3, 8, 20, 60)) if R.random() < .97 else 140):
        k = R.choice(KINDS); v = R.choice((0, 1, 2, 3, 5, 10, 25, 45, 90, 135, 400, 1300, 2250, 2251, 2253, 5000, 10 ** 6)) if R.random() < .7 else R.randint(0, 300); n = R.choice((1, 1, 1, 2, 3, 7, 40)) if k in APART else R.choice((1, 2, 5, 40, 300, 40000 if R.random() < .05 else 12))
        f = h.new(k, v); have = n + (R.random() < .2) * R.randint(1, 4); h.give(f, have, *[f'{q} {i}' for i in range(min(n, 3)) for q in [R.choice(('sharpened', 'enchanted', 'named', 'half used up', 'stolen'))] if R.random() < (.5 if k in APART else .1)]); out.append((f, n))
    return out


@tried
def sums():
    "Three hundred sacks: what the box said, what is gone and what lies in the chest are the same number, and not one thing is missing."
    n = kinds = most = 0; h = Stall(2)
    for r in range(300):
        w = h.w; R = h.s.r; w.gone.clear(); [b.items.clear() or b.__dict__.setdefault('odd', {}).clear() for b in h.all]; T = heap(h, R)
        for f, _ in R.sample(T, min(len(T), 3)): h.give(f, R.randint(1, 3), to=h.chest)   # the chest has some of the same already
        was, odd, mine = h.count(), h.odds(), dict(h.chest.items); p = dict(h.p.items); m, t, _ = h.send(*T); asked = [q for q in m if q[0].startswith(ASK)]; ok(len(asked) <= 1 and m[0][0] == MENU, m)
        ok(not w.gone, 'something is gone before the night is over'); h.lost(was, odd); n += 1
        if not asked:
            ok(not h.sack.items and not h.gold(), 'nothing is asked, and something waits to go'); h.morning(); ok(not w.gone, 'gone, and nobody asked'); continue
        i, (things, gold, over) = int(asked[0][0][-1]), asked[0][1]; bag = dict(h.sack.items); ok(sum(bag.values()) == things and 0 < gold <= PURSE, f'{things} things said, {sum(bag.values())} in the sack, {gold} gold')
        ok(gold == sum(k * f.rec['gold'] // 3 for f, k in bag.items()), f'{gold} gold said for {bag}'); ok((i % 2 == 1) == any(f.kind in APART for f in bag) and (i > 1) == (over > 0), f'the wrong box: {i} for {bag}, {over} over'); ok(len(bag) <= 128, 'more kinds than anybody writes down')
        put = dict(T); stay = {f: q - mine.get(f, 0) for f, q in h.chest.items.items() if q != mine.get(f, 0)}; ok(sum(stay.values()) == over and min(stay.values(), default=1) > 0, f'{over} said to stay, {stay} came into the chest')
        for f, k in bag.items():
            v = f.rec['gold']; ok(k <= put.get(f, 0), f'{k} of {f} go, {put.get(f, 0)} were put there'); ok(k * v // 3 > 0, f'{f} is given away'); ok(f.kind not in APART or k == put[f], 'some blades of a kind go and some stay'); ok(k == put[f] or f.kind == 'Book' or (k + 1) * v > 3 * (PURSE - gold + k * v // 3), f'one more of {f} would have fitted')
        for f in stay: ok(f in bag or f.kind == 'Book' or len(bag) == 128 or put[f] * f.rec['gold'] // 3 > PURSE - gold, f'{f} would have fitted, and stays')
        for f, q in put.items(): ok(f.rec['gold'] > 0 or f not in bag, 'something without a price goes'); ok(h.p.items.get(f, 0) + stay.get(f, 0) + bag.get(f, 0) == p[f], f'{f} is nowhere')
        t = h.morning(); ok(h.gold() == gold and not h.sack.items, f'{h.gold()} gold instead of {gold}, left behind: {h.sack.items}'); ok({(f, k) for _, f, k, _, _ in w.gone} == set(bag.items()), 'something else is gone than what he said yes to'); ok(all(g[4] == gold for g in w.gone), 'things are gone before the gold is there')
        ok(len(t) == 1 and f' {gold} gold' in t[0] and t[0].startswith(tuple(h.m.p_names)) and len(t[0]) < 80, t); h.lost(was, odd); ok(all(h.chest.items.get(f, 0) >= q for f, q in mine.items()), 'something he never put out has left the chest'); h.fine(f'sack {r}'); kinds += len(bag); most = max(most, gold)
    ok(most == PURSE, f'never more than {most}'); return f'{n} sacks, {kinds} kinds sold, at most {most} gold a dawn'


@tried
def never():
    "What may never go, one by one and all together: it is back in his pack, he is told why, and the rest goes."
    h = Stall(3); w = h.w; junk = lambda n=3: h.give(h.new(gold=30), n)
    def one(f, n=1, word='', left=None, has=None):
        j = junk(); had = h.p.items.get(f, 0); w.gone.clear(); was, odd = h.count(), h.odds(); m, t, _ = h.send((f, n), (j, 3)); a = [q for q in m if q[0].startswith(ASK)]
        ok(len(a) == 1 and a[0][1][0] == 3 + (n - (left if left is not None else n)), f'{f}: asked {a}'); ok(h.p.items.get(f, 0) == (had if left is None else had - n + left) and any(word in q for q in t), f'{f}: {h.p.items.get(f)} in his pack, told {t}'); h.morning(); h.lost(was, odd); ok(not any(g[1] is f for g in w.gone) or left is not None, f'{f} is sold'); h.fine(f)
    one(h.give(h.new('Key')), word='Keys'); [one(h.give(w.form(q)), word='house') for q in ('TM_DoorKey', 'TM_Ribbon', 'TM_WardensCandle', 'TM_Part2', 'TM_Invoice', 'TM_WardensCoat', 'TM_NineDayBlade0', 'TM_AzkaKnife', 'TM_RecipeBook')]
    own = [q['id'] for q in w.d.spec['records'] if q['t'] in ('Weapon', 'Armor', 'Book', 'MiscItem', 'Key', 'Ingestible')]; j = junk(); T = [h.give(w.form(q), 2) for q in own]; had = dict(h.p.items); m, t, _ = h.send(*[(f, 2) for f in T], (j, 3)); ok(h.sack.items == {j: 3} and all(h.p.items[f] == had[f] for f in T), 'one of the house\'s own goes'); h.morning(); [h.p.items.pop(f, None) for f in T]
    c = h.coin; h.p.items[c] = 500; j = junk(); m, t, _ = h.send((c, 500), (j, 3)); ok(h.p.items[c] == 500 and h.sack.items == {j: 3}, 'gold for gold'); h.morning(); g0 = h.gold(); ok(h.p.items[c] == 500, 'his own gold is gone'); h.p.items.pop(c)
    [one(h.give(h.new(k, v), 2), 2, 'coin') for k in KINDS for v in (0, -1)]; one(h.give(h.new(gold=1), 2), 2, 'coin'); one(h.give(h.new(gold=2)), 1, 'coin'); one(h.give(h.new('Armor', 80, hidden=True)), word='coin')
    for q in A.RARE: one(h.give(h.new('Weapon', 900, kw=(q,)), 1, 'sharpened'), word='only one')
    # marked, or worn: by the kind, because nobody can tell two of a kind apart. The mark itself is gone as soon as the thing has left his pack
    for i in range(3):
        f = h.give(h.new('Weapon', 60), 2, 'sharpened'); w.favourites.add(f) if i < 2 else h.p.worn.add(f); one(f, 1 + i % 2, 'marked'); w.favourites.discard(f); h.p.worn.discard(f)
    f = h.give(h.new('Ammunition', 9), 40); h.p.worn.add(f); m, t, _ = h.send((f, 40)); ok(h.sack.items == {f: 40}, 'the arrows he has on the string: one is like the other'); h.morning(); F = [h.give(h.new(gold=9)) for _ in range(130)]; w.favourites.update(F); j = junk(); m, t, _ = h.send((j, 3)); ok(not h.sack.items and h.p.items[j] == 3 and len(m) == 1 and 'stays as it was' in t[0], f'more marks than anybody can write down: {t}'); w.favourites.clear(); [h.p.items.pop(f) for f in F]
    # the last of a book stays, wherever the other one is
    b = lambda n: h.give(h.new('Book', 60), n)
    f = b(1); one(f, 1, 'only copy'); f = b(3); one(f, 3, 'only copy', left=1); f = b(2); m, t, _ = h.send((f, 1)); ok(h.sack.items == {f: 1} and h.p.items[f] == 1, 'one of two books'); h.morning()
    for c in h.so.p_chests: f = b(2); h.give(f, 1, to=c.form); m, t, _ = h.send((f, 2)); ok(h.sack.items == {f: 2} and c.form.items[f] == 1, f'the other one is in {c.form}'); h.morning(); ok(c.form.items[f] == 1, 'the wrong one is gone')
    # what a quest still wants can't be put there at all
    f = h.give(h.new(gold=500)); h.quest = {f}; m, t, _ = h.send((f, 1)); ok(h.p.items[f] == 1 and len(m) == 1 and not t, 'a thing a quest needs'); h.quest = frozenset()
    # all at once: one line, not five
    T = [(h.give(h.new('Key')), 1), (h.give(h.new(gold=0)), 1), (h.give(h.new('Book', 50)), 1), (h.give(h.new('Weapon', 50, kw=('DaedricArtifact',))), 1)]; m, t, _ = h.send(*T); ok(len(m) == 1 and t == ["Some of that isn't for the market. You have it back."] and all(h.p.items[f] == 1 for f, _ in T), f'nothing of it can go: {m} {t}')
    ok(w.menus[-1][1] == MENU, 'he is asked about nothing'); h.fine(); return f'{len(own)} things of the house\'s own, keys, gold, marks, last copies, and what has no price'


@tried
def not_his_word():
    "The chest is never searched: what the basket sorts in there, what waits for a room and what he laid in there himself stays, whatever he sells."
    h = Stall(4); w = h.w; R = h.s.r
    for i in range(1, 6): h.H.p_room[i] = 0
    for _ in range(12):
        T = heap(h, R); b = w.o['TM_Basket']
        for f, n in T: h.p.items.pop(f, None); h.p.__dict__.setdefault('odd', {}).pop(f, None); h.give(f, n, to=R.choice((b, h.chest)))
        j = h.give(h.new(gold=60), 2); h.s.press(7); h.s.run(12); was = dict(h.chest.items); was.pop(h.coin, None); ok(not b.items, 'the basket is not empty'); m, t, _ = h.send((j, 2)); w.gone.clear()
        ok(h.sack.items == {j: 2}, h.sack.items); h.morning(); now = dict(h.chest.items); now.pop(h.coin); ok(now == was and [g[1:3] for g in w.gone] == [(j, 2)], 'something out of the chest is gone'); h.fine()
    for i in range(1, 6): h.H.p_room[i] = 2; h.so.m_again(i); h.s.run(4)
    ok(h.gold() == 12 * 40, f'{h.gold()} gold after a room was lit'); return '12 full chests, and not one thing out of them'


@tried
def one_chest():
    "Only the chest for everything else asks. Every other one, and the basket, is what it was, with somebody to send and with things on their way."
    h = Stall(12); w = h.w; T = [o for o in w.o.values() if o.sc('tm_homepress') and o.sc('tm_homepress').p_kind in (6, 7) and o is not h.chest and o.on]; ok(len(T) >= 4 and w.o['TM_Basket'] in T, f'only {T}'); f = h.give(h.new(), 3)
    for yes in (False, True):
        if yes: h.send((f, 3)); ok(h.m.v_far == 2, 'not on its way')
        for o in T: n, a, b = len(w.shown), getattr(o, 'used', 0), getattr(h.chest, 'used', 0); h.s.want['TM_BenchMenu'] = 0; h.s.at(o); o.fire('onactivate', h.p.form); h.s.run(2.); ok(not any('Market' in q[0] for q in w.shown[n:]) and getattr(o, 'used', 0) == a + 1 and getattr(h.chest, 'used', 0) == b, f'{o}: asked {w.shown[n:]}, opened {getattr(o, "used", 0) - a} times')
    n = len(w.shown); h.press(); ok(len(w.shown) == n + 1, 'and this one does not ask'); h.fine(); return f'{len(T)} others'


@tried
def back():
    "No is no, and yes can be taken back until the dawn: every piece, as it was."
    h = Stall(5); w = h.w; R = h.s.r
    for r in range(40):
        T = heap(h, R); was, odd, had = h.count(), h.odds(), dict(h.p.items); how = r % 5; m, t, _ = h.send(*T, ask=NO if how == 0 else YES); bag = dict(h.sack.items)
        if how == 0: ok(not bag, 'he said no'); ok(len(m) < 2 or any(q == 'All of it is in the chest.' for q in t), t)
        elif bag:
            if how < 3: m, t, _ = h.press(packed=SORRY); ok(m[0][0] == PACKED and m[0][1] == (sum(bag.values()), sum(k * f.rec['gold'] // 3 for f, k in bag.items())), f'the box says {m}'); ok(t == ['All of it is back in the chest.'], t)
            elif how == 3: h.fill(*[(f, -n) for f, n in bag.items()]); m, t, _ = h.press(packed=AGAIN, ask=YES); ok([q[0] for q in m] == [PACKED], f'he has taken all of it out again: {m}'); ok(all(h.p.items.get(f, 0) >= n for f, n in bag.items()), 'and hasn\'t got it')
            else: f = next(iter(bag)); h.fill((f, -bag[f])); m, t, _ = h.press(packed=AGAIN, ask=NO); ok(not h.sack.items and h.p.items[f] >= bag[f], 'half of it back, and then no')
        ok(not h.sack.items, f'something is still in the sack: {h.sack.items}'); h.morning(); ok(not w.gone and not h.gold() and h.p.items.get(h.coin, 0) == 0, 'something is sold all the same'); h.lost(was, odd); h.fine(r)
        if r % 5 == 4: [b.items.clear() or b.__dict__.setdefault('odd', {}).clear() for b in h.all]
    # looking through it again: something more, something less, and only the last yes counts
    a, b, c = (h.give(h.new(gold=90), 3) for _ in range(3)); h.send((a, 3), (b, 3)); h.fill((a, -3), (c, 2)); m, t, _ = h.press(packed=AGAIN, ask=YES); ok(m[1][1][:2] == (5, 150) and h.sack.items == {b: 3, c: 2} and h.p.items[a] == 3, f'{m} {h.sack.items}'); h.morning(); ok(h.gold() == 150 and {g[1] for g in w.gone} == {b, c}, 'the wrong things are sold')
    m, t, u = h.press(menu=NEVER); ok(len(m) == 1 and not t and not u, 'never mind'); h.send((a, 1)); m, t, u = h.press(packed=OPEN); ok(u == 1 and h.sack.items == {a: 1}, 'the chest does not open'); m, t, u = h.press(packed=LEAVE); ok(not u and not t and h.sack.items == {a: 1}, 'never mind changes something'); h.fine(); return '40 sacks brought back, and a second look'


@tried
def somebody():
    "Only the two who are living and paid, once he has met them, and not when one of them has said yes to something else today. Otherwise the chest just opens."
    ok(all(AH.STAFF[i]['person'] and AH.STAFF[i]['ask'] for i in A.WHO) and len(A.WHO) == 2, 'who is that'); h = Stall(6, who=()); f = h.give(h.new(), 9)
    def closed(why): m, t, u = h.press(menu=OUT); ok(not m and not t and u == 1 and h.p.items[f] >= 1, f'{why}: {m} {t} {u}')
    closed('nobody lives here'); [h.st.p_here.__setitem__(i, True) for i in range(8) if i not in A.WHO]; closed('the others can\'t be sent'); h.stay(0); h.st.p_fresh = A.WHO[0]; closed('he hasn\'t met her'); h.st.p_fresh = -1; h.st.p_agreed = A.WHO[0]; closed('she has said yes to something else'); h.st.p_agreed = -1
    m, t, _ = h.send((f, 1)); ok(t[0].startswith('Aslaug') and 'before morning' in t[0], t); t = h.morning(); ok(t[0].startswith('Aslaug'), t); h.stay(1); m, t, _ = h.send((f, 1)); ok(t[0].startswith('Tove'), t); h.morning(); h.stay(0, 1); who = []
    for _ in range(4): m, t, _ = h.send((f, 1)); q = h.morning(); ok(q[0].split()[0] == t[0].split()[0], 'one goes, and another comes back'); who.append(q[0].split()[0])
    ok(len(set(who)) == 2, f'always the same one: {who}'); g = h.give(h.new(), 1)
    # she is asked for something else while he is looking through his pack: nobody to send, and nothing of his is on the way
    h.fill((g, 1)); w0 = h.w.window; h.w.window = lambda s: (w0(s), h.stay()); m, t, _ = h.press(menu=OUT, ask=YES); ok(not h.sack.items and h.chest.items[g] == 1 and 'nobody to send' in t[-1], f'{t}'); h.stay(0); h.send((f, 1)); h.stay(); m, t, _ = h.press(packed=SORRY); ok(m[0][0] == PACKED and h.chest.items[f] == 1, 'nobody is there, and he can\'t have it back')
    real_ = h.H.m_servants; object.__setattr__(h.H, 'm_servants', lambda: None); closed('nobody to ask'); object.__delattr__(h.H, 'm_servants'); h.fine(); return 'neither, not met, spoken for, one, the other, and both in turn'


@tried
def loads():
    "A save, and a load, at every step there is: before the question, after the yes, between the dawn and the gold, in the middle of the counting. Also with scripts that have to wait their turn."
    n = said = 0
    for fuzz in (0., .5):
        h = Stall(7, fuzz=fuzz, lag=.2 if fuzz else 0.); w = h.w; h.s.slack = bool(fuzz); wait = 12. if fuzz else 4.; again = lambda: w.load(gap=0. if step // 4 % 3 == 2 else None)   # a game loaded in the same sitting doesn't start the clock again
        for step in range(60 if fuzz else 40):
            w.gone.clear(); [b.items.clear() or b.__dict__.setdefault('odd', {}).clear() for b in h.all]; T = [(h.give(h.new(k, v), q, 'sharpened') if k in APART else h.give(h.new(k, v), q), q) for k, v, q in (('Weapon', 45, 2), ('Ammunition', 5, 60), ('MiscItem', 90, 3), ('Key', 5, 1), ('Ingestible', 400, 9), ('Armor', 900, 1))]; was, odd = h.count(), h.odds(); yes = None
            if step % 4 < 2:   # somewhere between the press and the answer, or a moment after it
                h.fill(*T); h.s.want.update({MENU: OUT, ASK: YES}); h.s.at(A.CHEST); w.press(A.CHEST); h.s.w.run(.05 + .05 * (step // 2 % 14), .05); again(); h.s.run(wait + 2.); h.s.want.clear(); w.window = lambda s: None
            else:
                h.send(*T, t=wait + 1.)
                if step % 4 == 2: again(); h.s.run(wait + 2.)
            yes = h.m.v_far == 2; said += yes; bag = dict(h.sack.items); due = h.m.v_due; h.lost(was, odd); ok(yes or not bag, f'step {step}: something is in the sack, and nobody has said yes: {bag}'); ok(not yes or due == sum(k * f.rec['gold'] // 3 for f, k in bag.items()), f'step {step}: {due} for {bag}')
            if step % 4 == 3: h.s.away(); dawn(h); ok(h.m.v_far == (3 if yes else 0) and not w.gone, f'step {step}: moved from afar, {h.m.v_far} {w.gone}'); again(); h.s.home(); h.s.run(wait + 2.)
            else: h.morning(wait=wait)
            ok(h.gold() == (due if yes else 0) and not h.sack.items, f'step {step}: {h.gold()} gold, {due} promised, {h.sack.items} left'); ok(sorted((f.name, k) for f, k in bag.items()) == sorted((g[1].name, g[2]) for g in w.gone), f'step {step}: sold {w.gone}'); h.lost(was, odd); again(); h.s.run(wait); ok(h.gold() == (due if yes else 0), 'paid again after a load'); h.fine(step); n += 1
    ok(n - 10 > said > n // 2, f'{said} of {n}'); return f'{n} sacks and a load at every step, {said} of them after a yes'


@tried
def slowly():
    "On a machine that is slow with scripts everything takes its turn: he is still asked every time, and paid every time, to the coin."
    most = [0., 0.]; n = 0
    for seed in range(6):
        h = Stall(100 + seed, fuzz=.5, lag=.2); w = h.w; h.s.slack = True
        for _ in range(8):
            w.gone.clear(); [b.items.clear() or b.__dict__.setdefault('odd', {}).clear() for b in h.all]; T = heap(h, h.s.r)[:8] + [(h.give(h.new('Weapon', 45), 2, 'sharpened'), 2)]; was, odd = h.count(), h.odds(); t0 = w.t; h.fill(*T); h.s.want.update({MENU: OUT, ASK: YES}); h.s.at(A.CHEST); w.press(A.CHEST)
            while h.m.v_far != 2 and w.t - t0 < 40.: h.s.run(.5)
            most[0] = max(most[0], w.t - t0); ok(h.m.v_far == 2, f'seed {seed}: never asked'); h.s.run(8.); h.s.want.clear(); w.window = lambda s: None; bag, due = dict(h.sack.items), h.m.v_due; h.lost(was, odd); h.s.morning(10.); t0 = w.t
            while h.m.v_far and w.t - t0 < 40.: h.s.run(.5)
            most[1] = max(most[1], w.t - t0); h.s.run(3.); ok(h.gold() == due == sum(k * f.rec['gold'] // 3 for f, k in bag.items()) and sorted((f.name, k) for f, k in bag.items()) == sorted((g[1].name, g[2]) for g in w.gone), f'seed {seed}: {h.gold()} gold, {due} promised, {w.gone}'); h.lost(was, odd); h.fine(seed); n += 1
    # a press while his pack is still being turned out: he hears that it is, and nothing begins twice
    h = Stall(9); w = h.w; now = w.utility.m_getcurrentrealtime(); m = h.m; m.v_choosing = True; m.v_since = now - .1; m.v_pressed = now - 3.; k = m.v_turn; b, c = len(w.notes), len(w.shown); h.s.at(A.CHEST); w.press(A.CHEST); ok([t for _, t in w.notes[b:]] == ['Hold on. One thing after the other.'] and len(w.shown) == c and m.v_turn == k and not getattr(h.chest, 'used', 0), f'a press in the middle: {w.notes[b:]} {w.shown[c:]}')
    m.v_choosing = True; m.v_since = now = w.utility.m_getcurrentrealtime(); m.v_pressed = now; b = len(w.notes); w.press(A.CHEST); ok(not w.notes[b:], 'twice in one breath, and it scolds'); m.v_choosing = False
    return f'{n} times, asked after {most[0]:.0f} s at most, paid {most[1]:.0f} s after coming home'


@tried
def dawns():
    "Paid once, whatever the dawns do; not before one comes; never while he is away; and seven hundred and fifty is all there is for one of them."
    h = Stall(8); w = h.w; f = h.give(h.new(gold=90), 400); h.send((f, 10)); h.s.run(60.); ok(not w.gone and not h.gold(), 'gone before the dawn'); dawn(h); dawn(h); h.s.run(5.); ok(h.gold() == 300 and sum(g[2] for g in w.gone) == 10, f'two dawns at once: {h.gold()}'); dawn(h); h.s.run(5.); ok(h.gold() == 300, 'paid again')
    h.send((f, 10)); h.s.away(); w.day += 7; h.s.run(5.); ok(h.gold() == 300 and len(w.gone) == 1, 'she went while he was away for a week'); h.s.home(); h.s.run(5.); ok(h.gold() == 600 and len(w.gone) == 2, 'a week later')
    # out at the dawn: nothing moves until he is there, and it is quiet
    h.send((f, 10)); h.s.away(); dawn(h); dawn(h); h.s.run(20.); ok(len(w.gone) == 2 and h.gold() == 600 and h.sack.items == {f: 10}, 'it happens while he is away'); n = len(w.notes); h.s.home(); h.s.run(5.); ok(len(w.gone) == 3 and h.gold() == 900 and len(ours(w.notes[n:])) == 1, 'not when he comes home')
    # pressed in the very moment between the dawn and the gold: paid first, then the box
    h.send((f, 10)); dawn(h, h.m); m, t, u = h.press(menu=OPEN); ok(h.gold() == 1200 and u == 1 and m[0][0] == MENU, f'{m} {t}'); h.send((f, 10)); h.s.want[PACKED] = SORRY; answer = w.answer; w.answer = lambda m: (dawn(h, h.m) if m.name == PACKED else None, answer(m))[1]; m, t, _ = h.press(); w.answer = answer; h.s.want.clear(); ok('already gone' in t[0] and h.gold() == 1500 and not h.sack.items, f'too late: {t} {h.gold()}')
    # the dawn comes while he is only just turning out his pack to look through it again: she has gone, and it is paid for. With the bell on top of that, too
    for rung in (False, True):
        g0 = h.gold(); h.send((f, 10)); look = h.p.m_getnumitems; object.__setattr__(h.p, 'm_getnumitems', lambda: (dawn(h, h.m), rung and h.ring(), look())[2]); n = len(w.gone); m, t, _ = h.press(packed=AGAIN, ask=NO); object.__delattr__(h.p, 'm_getnumitems')
        if rung: ok(h.gold() == g0 and len(w.gone) == n and not t, f'in a raid: {t}'); w.night.p_phase = 1; h.over()
        else: ok('already gone' in t[0], t)
        ok(h.gold() == g0 + 300 and len(w.gone) == n + 1 and w.gone[-1][2] == 10 and not h.sack.items, f'gone, and {h.gold() - g0} gold for it: {w.gone[n:]}')
    # the most there is, day after day
    g0 = h.gold()
    for d in range(1, 4): m, t, _ = h.send((f, 60)); ok(m[1][0] == ASK + '2' and m[1][1] == (25, 750, 35), m); m, _, _ = h.press(packed=LEAVE); ok(m[0][1] == (25, 750), m); h.morning(); ok(h.gold() == g0 + d * PURSE, 'more than there is')
    x = h.give(h.new('Armor', 2253)); m, t, _ = h.send((x, 1)); ok(len(m) == 1 and h.chest.items[x] == 1 and 'more than the market can pay' in t[0], f'too dear for the market: {m} {t}'); x = h.give(h.new('Armor', 2252)); m, t, _ = h.send((x, 1)); ok(m[1][1] == (1, 750, 0), m); h.fine(); return 'twice, thrice, a week late, from afar, and in between'


@tried
def morning_():
    "He can have it back until the next morning by the clock, whatever the house calls a dawn; then the gold is there; and there is one market a day."
    def sleep(n): [q.fire('onsleepstart', w.day, w.day + n / 24.) for q in list(w.sleepers)]; w.day += n / 24.; [q.fire('onsleepstop', False) for q in list(w.sleepers)]; h.s.run(6.)
    for start, sale, nap, there in ((8., 17., 1.5, False), (20., 21., 7., False), (20., 21., 9., True), (23., 23.2, 7.2, True), (2., 2.5, 5., True)):
        h = Stall(3); w = h.w; h.morning(start); f = h.give(h.new('Weapon', 90)); w.day = int(w.day) + sale / 24.; h.send((f, 1)); sleep(nap); ok((h.gold() == 30) == there and bool(h.sack.items) != there, f'home at {start}, yes at {sale}, {nap} hours of sleep: {h.gold()} gold')
        if not there: m, t, _ = h.press(packed=SORRY); ok(h.chest.items.get(f) == 1 and t == ['All of it is back in the chest.'], t)
    h = Stall(3); w = h.w; h.morning(8.); f = h.give(h.new('Weapon', 90)); w.day = int(w.day) + 17 / 24.; h.send((f, 1)); h.s.away(); w.day += .01; h.s.home(); h.s.run(5.); ok(h.sack.items == {f: 1}, 'out for a moment, and it is gone'); h.fine()
    h = Stall(3); w = h.w; h.morning(6.); f = h.give(h.new(gold=90), 400); d = w.day
    for _ in range(9): h.send((f, 60)); sleep(8.4)
    ok(h.gold() <= PURSE * (int(w.day - .2083) - int(d - .2083)), f'{h.gold()} in {w.day - d:.1f} days'); return 'a nap, a night, a moment outside, and three sleeps a day'


@tried
def bell():
    "The bell at every step: nothing is said, nothing is shown and nothing moves until the night is over. What he hadn't said yes to is in the chest then, and what he had is paid for at the dawn that follows."
    n = 0
    for step in range(12):
        h = Stall(20 + step); w = h.w; f = h.give(h.new('Weapon', 60), 3, 'sharpened', 'named'); k = h.give(h.new('Key')); was, odd = h.count(), h.odds(); h.fill((f, 3), (k, 1)); h.s.want.update({MENU: OUT, ASK: YES}); answer = w.answer
        if step == 0: w.answer = lambda m: (h.ring() if m.name == MENU else None, answer(m))[1]     # while the first box is up
        if step == 1: w.answer = lambda m: (h.ring() if m.name.startswith(ASK) else None, answer(m))[1]   # while the second one is
        h.s.at(A.CHEST); w.press(A.CHEST); w.run(3. if step < 2 else .1 + .1 * step if step < 11 else 6.); ok(step > 1 or h.H.p_sw.p_shut, 'it never rang'); a, b, c = len(w.shown), len(w.notes), dict(h.sack.items); step > 1 and h.bell(); h.s.want.clear(); w.answer = answer; u = getattr(h.chest, 'used', 0); yes = h.m.v_far == 2
        h.chest.fire('onactivate', h.p.form); h.s.run(1.); ok(getattr(h.chest, 'used', 0) == u + 1, 'the chest does not open in a raid'); h.s.run(20.); w.load(); h.s.run(5.); ok(len(w.shown) == a and not ours(w.notes[b:]) and h.sack.items == c and not w.gone, f'step {step}: in the raid he is told {ours(w.notes[b:])}, shown {w.shown[a:]}')
        h.over(); h.w.day += .5; h.s.run(5.); t = ours(w.notes[b:]); h.lost(was, odd)
        if yes: ok(h.gold() == 60 and [g[2] for g in w.gone] == [3] and len(t) == 1, f'step {step}: a night kept, and {h.gold()} gold; {t}')
        else: ok(not h.gold() and not w.gone and not h.sack.items and len(t) == bool(c), f'step {step}: {t}'); ok(h.chest.items.get(f, 0) + h.p.items.get(f, 0) == 3, 'where is it')
        h.fine(step); n += yes
    ok(0 < n < 12, n); return f'12 bells, {n} of them after the yes'


@tried
def middle():
    "He leaves, or switches it off, at every step; and on again. From afar as well, by the power that can be used anywhere."
    n = 0
    for step in range(26):
        h = Stall(40 + step); w = h.w; f = h.give(h.new('Weapon', 60), 3, 'sharpened', 'named'); j = h.give(h.new(gold=1300), 4); k = h.give(h.new('Key')); was, odd = h.count(), h.odds(); h.fill((k, 1), (f, 3), (j, 4)); h.s.want.update({MENU: OUT, ASK: YES}); h.s.at(A.CHEST); w.press(A.CHEST); w.run(.1 + .1 * (step // 2) if step < 24 else 6.); yes = h.m.v_far == 2
        if step % 2: h.s.away(); h.s.want.clear(); h.s.run(3.); ok(not w.gone, 'gone with him'); h.s.home(); h.s.run(5.); due = h.m.v_due; ok(yes == (h.m.v_far == 2) and yes == bool(h.sack.items), f'step {step}: {h.sack.items}')
        else:
            if step == 24: h.s.away()
            b = len(w.notes); h.m.m_flip(); h.s.want.clear(); h.s.run(4.); t = ours(w.notes[b:]); ok(not h.m.p_helps and len(t) == 1 and len(t[0]) < 80, t)
            if step == 24: ok(h.sack.items, 'moved from afar'); h.s.home(); h.s.run(5.); ok(not ours(w.notes[b:])[1:], 'switched off, it still talks')
            due = 0; ok(not h.sack.items, f'step {step}: switched off, and something is still in the sack'); m, t, u = h.press(menu=OUT, packed=SORRY, ask=YES); ok(not m and not t and u == 1, f'switched off: {m} {t} {u}')
        h.lost(was, odd); h.morning(); ok(h.gold() == due, f'step {step}: {h.gold()} gold, {due} promised'); h.lost(was, odd)
        if not step % 2: b = len(w.notes); h.m.m_flip(); h.s.run(2.); ok(h.m.p_helps and len(ours(w.notes[b:])) == 1 and all(len(q) < 80 for q in ours(w.notes[b:])), 'on again'); x = h.give(h.new(gold=30)); h.send((x, 1)); g = h.gold(); h.morning(); ok(h.gold() == g + 10, 'on again, and nobody goes')
        h.fine(step); n += yes
    # off between the dawn and the gold: everything is his again
    h = Stall(70); f = h.give(h.new(gold=60), 3); h.send((f, 3)); dawn(h, h.m); h.m.m_flip(); h.s.run(4.); ok(h.chest.items == {f: 3} and not h.w.gone, h.chest.items); return f'26 steps, {n} of them after the yes'


@tried
def off():
    "Switched off, the house is the one it would be if this had never been built: the same presses, the same words, the same things in the same places, to the last number."
    def one(gone):
        h = Stall(9); w = h.w; H = h.H; h.m.p_helps = False; h.s.want.update({'TM_': 0})
        if gone: object.__setattr__(h.m, 'm_opened', lambda k: False); [object.__setattr__(h.m, 'm_' + q, lambda *a: None) for q in ('enter', 'leave', 'bell', 'dawn', 'tick', 'dress', 'setup')]; object.__setattr__(h.m, 'm_check', lambda: 0)
        f = h.give(h.new('Weapon', 60), 3, 'sharpened'); h.give(f, 2, to=h.chest); h.chest.items[h.new(gold=99)] = 4; b = w.o['TM_Basket']; b.items[h.new(gold=5)] = 7; h.s.press(7); h.s.run(5.); log = []
        for d in range(6):
            for k in range(3): h.s.at(A.CHEST); w.press(A.CHEST); h.s.run(1.)
            if d == 2: h.bell(); w.press(A.CHEST); h.over()
            if d == 3: w.load(); h.s.run(3.)
            h.s.morning((8., 15., 21.)[d % 3]); h.s.sound(f'day {d}'); log.append((round(w.day, 3), h.p.x, h.p.y, H.p_dawns))
        names = lambda q: sorted((f.name, n) for f, n in q.items()); state = {(n, k, a): repr([getattr(q, 'name', q) for q in v] if isinstance(v, list) else getattr(v, 'name', v)) for n, o in w.o.items() for k, c in o.scripts.items() if k != 'tm_market' for a, v in vars(c).items() if a[:2] in ('v_', 'p_')}
        h.fine(); return dict(log=log, notes=w.notes, menus=w.menus, shown=w.shown, heard=[(a, b) for a, b, _ in w.heard], used=h.chest.used, sack=getattr(h.sack, 'used', 0), chest=names(h.chest.items), pack=names(h.p.items), on={n: getattr(o, 'on', None) for n, o in w.o.items()}, state=state, keys=w.closes)
    a, b = one(False), one(True); a['keys'], b['keys'] = [sorted((s.name, n) for s, n in q['keys']) for q in (a, b)]
    for k in a: ok(a[k] == b[k], f'{k}: ' + str([(x, a[k][x], b[k].get(x)) for x in a[k] if a[k][x] != b[k].get(x)][:3] if isinstance(a[k], dict) else (a[k], b[k]))[:400])
    ok(a['used'] == 18 and not a['sack'] and not any('Market' in q[1] for q in a['menus']) and not ours(a['notes']), 'there is a trace of it'); return f'{len(a["state"])} things every script remembers, {len(a["notes"])} lines, 18 presses'


@tried
def odd_boxes():
    "What the real game may do: the window comes late, or doesn't stop the clock; a heap goes only in part; a box that isn't emptied at once; a mod that puts things into every box; a mod that is gone; no pack, no marks, nobody."
    h = Stall(10); w = h.w
    def goods(): w.gone.clear(); [b.items.clear() or b.__dict__.setdefault('odd', {}).clear() for b in h.all]; T = [(h.give(h.new('Weapon', 45), 2, 'sharpened'), 2), (h.give(h.new('Ammunition', 5), 60), 60), (h.give(h.new('Key', 5)), 1), (h.give(h.new(gold=90), 40), 40)]; return T, h.count(), h.odds()
    for slow in (.2, .7, 1.3, 2.9, 6.): T, was, odd = goods(); m, t, _ = h.send(*T, slow=slow, t=12.); ok(len(m) == 2 and h.m.v_far == 2 and h.p.items == {T[2][0]: 1}, f'the window comes after {slow} s: {m} {t} {h.sack.items}'); h.lost(was, odd); h.morning(); ok(h.gold() == h.w.shown[-1][1][1], 'paid'); h.lost(was, odd)
    for steps in (.3, 1., 4.): T, was, odd = goods(); n = len(w.shown); m, t, _ = h.send(*T, steps=steps, t=5 * steps - .1); ok(len(m) == 1, f'asked while he is still choosing: {m}'); h.s.want[ASK] = YES; h.s.run(6.); h.s.want.clear(); ok(len(w.shown) == n + 2 and h.m.v_far == 2, 'and then not at all'); h.lost(was, odd); h.morning(); h.lost(was, odd); ok(h.gold() == w.shown[-1][1][1] and not h.sack.items, 'paid')
    # the window never says that it is shut: pressed again it is all in the chest, and the box comes
    T, was, odd = goods(); h.send(*T, steps=1., t=1.); h.m.form.fire('onmenuopen', 'ContainerMenu'); h.s.run(6.); h.m.m_onmenuopen('ContainerMenu'); h.m.v_choosing = True; m, t, u = h.press(menu=NEVER); ok(not m and not u, 'pressed while he is choosing'); h.s.run(32.); m, t, _ = h.press(menu=NEVER); ok(m and not h.sack.items and not w.gone, 'it hangs'); h.lost(was, odd)
    w.part = True; T, was, odd = goods(); m, t, _ = h.send(*T); h.morning(); w.part = False; h.s.run(4.); h.lost(was, odd); ok(h.gold() == m[1][1][1] and not h.sack.items, f'only half of a heap goes: {h.gold()} {h.sack.items}')
    for by_kind in (True, False):   # not at once, or not at all for a while: it is tried again, and it is never forgotten
        T, was, odd = goods(); w.stuck = True; keep = X.Ref.m_removeitem
        if not by_kind: X.Ref.m_removeitem = lambda r, f, n=1, q=False, to=None: None if r is h.sack and to is not None and to.form is h.chest else keep(r, f, n, q, to)
        try: m, t, _ = h.send(*T, ask=NO); h.s.run(5.); ok(bool(h.sack.items) != by_kind, 'stuck'); m, t, u = h.press(menu=OPEN); ok(u == 1, 'and the chest does not open')
        finally: X.Ref.m_removeitem = keep; w.stuck = False
        h.s.run(4.); ok(not h.sack.items and not w.gone, h.sack.items); h.lost(was, odd)
    # a mod that fills every box: before the yes, after it, and with nobody asking
    T, was, odd = goods(); x = h.new(gold=60); f = T[3][0]; h.send(*T); bag = dict(h.sack.items); there = h.chest.items.get(f, 0); h.give(x, 5, to=h.sack); h.give(f, 1, to=h.sack); due = h.m.v_due; h.morning(); ok(h.gold() == due and {g[1]: g[2] for g in w.gone} == bag and h.chest.items[x] == 5 and h.chest.items[f] == there + 1, f'something is sold that nobody said yes to: {w.gone}'); w.gone.clear(); h.give(x, 5, to=h.sack); h.s.run(5.); ok(not h.sack.items and h.chest.items[x] == 10 and not w.gone, 'it stays in there'); j = h.give(h.new(gold=60)); h.give(x, 5, to=h.sack); m, t, _ = h.send((j, 1)); ok(h.sack.items == {j: 1} and h.chest.items[x] == 15 and m[1][1][0] == 1, f'put there a moment before he pressed, and it goes with the rest: {m} {h.sack.items}'); h.morning(); ok(h.m.m_check() == 0, 'wrong')
    # somebody was carrying when the game stopped, and never came back: the next one waits a while, and then does it
    for load in (False, True):
        T, was, odd = goods(); m, t, _ = h.send(*T); h.m.v_busy = True; h.m.v_busysince = h.m.v_since; h.morning(); ok(not w.gone and not h.gold() and h.sack.items, 'two carry at once'); load and w.load(); h.s.run(5. if load else 22.); h.lost(was, odd); ok(h.gold() == m[1][1][1] and not h.sack.items, f'nobody carries any more: {h.gold()}')
    # a mod that is gone: the game takes the thing, and leaves nothing where it was written down
    T, was, odd = goods(); T = T[:2]; h.send(*T); due = h.m.v_due; ok(due == 130, due); k = next(i for i, q in enumerate(h.m.v_what) if q is not None and q.form is T[1][0]); h.sack.items.pop(T[1][0]); h.m.v_what[k] = None; w.load(); h.s.run(3.); m, t, _ = h.press(packed=LEAVE); ok(m and m[0][1][1] == due, m); h.morning(); ok(h.gold() == due and not h.sack.items and [g[1] for g in w.gone] == [T[0][0]], f'{h.gold()} {w.gone}')
    T, was, odd = goods(); h.fill(*T); go = w.window; none = h.sack.m_getnthform; w.window = lambda s: (go(s), object.__setattr__(h.sack, 'm_getnthform', lambda i: None if i == 0 else none(i))); m, t, _ = h.press(menu=OUT, ask=YES); object.__delattr__(h.sack, 'm_getnthform'); w.window = lambda s: None; h.morning(); h.lost(was, odd); ok(not h.sack.items and [g[1] for g in w.gone] == [T[3][0]] and h.chest.items[T[0][0]] == 2, f'a thing nobody knows: {w.gone}')
    # twice in a row, by an impatient hand
    T, was, odd = goods(); h.fill(*T); h.s.want.update({MENU: OUT, ASK: YES}); n = len(w.shown); h.s.at(A.CHEST); [(w.press(A.CHEST), w.run(.1)) for _ in range(4)]; h.s.run(6.); h.s.want.clear(); ok([q[0][:11] for q in w.shown[n:]] == [MENU[:11], ASK[:11]], f'{w.shown[n:]}'); h.lost(was, odd); h.morning(); h.lost(was, odd)
    # numbers of a potion he made himself, and of things of a mod far down the list: never taken for the house's own
    for v in (0xFF000A12 - 2 ** 32, 0xFE012800 - 2 ** 32, 0x8C000800 - 2 ** 32, 0x28FFFFFF, 0x2A000800): T, was, odd = goods(); f = h.give(h.new('Ingestible', 90, number=v), 2); m, t, _ = h.send((f, 2)); ok(h.sack.items == {f: 2}, f'{v:x} does not go'); h.morning()
    f = h.give(h.new('MiscItem', 90, number=0x29000001)); h.send((f, 1)); ok(h.p.items[f] == 1, 'one of our own, and on no list'); h.fine()
    # nothing filled in yet, or not any more
    for a in ('p_menu', 'p_packed', 'p_ask', 'p_goes', 'p_names', 'p_rare', 'v_marked', 'v_what', 'v_many'):
        h = Stall(11); f = h.give(h.new(gold=60), 3); was = h.count()
        if a in ('p_packed', 'v_what', 'v_many'): h.send((f, 3))
        setattr(h.m, a, None if not isinstance(getattr(h.m, a), list) or a[0] == 'v' else X._Arr()); h.send((f, 3)); h.press(packed=SORRY); w.load(); h.s.run(4.); h.morning(); now = h.count(); gone = sum(g[2] for g in h.w.gone); ok(now.get(f, 0) + gone == 3 and (not gone or h.gold() == 60), f'without {a}: {now} {gone} {h.gold()}')
    return 'late, unstopped and stuck windows, half heaps, other mods, and every list empty'


def shift(h, hour): h.w.day = int(h.w.day) + hour / 24.


@tried
def life():
    "A whole month there, from the first door on, selling something every day: nobody to send until one of them has come by herself and he has met her; and at the end every single thing is where it belongs, or was paid for."
    out = [0, 0, 0]
    for seed in (31, 32):
        w = house.new(seed); s = house.Life(w, seed); s.open(); h = Stall.__new__(Stall); h.w, h.s, h.H, h.p, h.n = w, s, s.H, w.player, 0; h.m = w.o[A.QUEST].sc('tm_market'); h.so = h.H.p_sorter; h.st = h.H.m_servants(); w.gone, w.made, w.shown = [], [], []; w.sack = h.sack = w.o['TM_MarketSack']; w.chest = h.chest = w.o[A.CHEST]; w.coin = h.coin = w.main.p_gold.form; w.own = set(w.d.numbered.values()); w.boxes = {h.sack.id, h.chest.id}; h.all = [h.p, h.sack, w.o['TM_Basket'], *[c.form for c in h.so.p_chests]]
        for i in s.order:
            while not s.p.items.get(w.form('TM_DoorKey')): s.kept(5); s.home(); s.key()
            s.door(i)
        paid = 0; mine = {}; first = None
        for d in range(34):
            s.morning(s.r.choice((8., 11., 15., 20.))); s.run(4.); s.sound(f'day {d}')
            if h.st.p_fresh >= 0: b = h.st.p_staff[h.st.p_fresh].p_body.form; b.on and (s.at(b, 400), s.run(14.))
            for i in (1, 2, 4):
                if s.me(i).p_here and not s.me(i).p_settled and d > 2: s.paper(i)
            for i in range(8):
                if s.me(i).p_here and not s.me(i).p_hidden_ and s.r.random() < .4: s.talk(i, 0)
            may = any(h.st.p_here[i] and h.st.p_fresh != i for i in A.WHO); T = heap(h, s.r)
            for f, _ in T: mine[f] = mine.get(f, 0) + h.p.items[f]
            m, t, u = h.send(*T, ask=s.r.choice((YES, YES, YES, NO))); ok(bool(m) == may and (may or u == 1 and not t), f'day {d}: {m} {t}, she is here: {may}'); first = d if may and first is None else first
            if h.m.v_far == 2 and s.r.random() < .2: h.press(packed=SORRY); out[2] += 1
            paid += h.m.v_due if h.m.v_far == 2 else 0; out[0] += h.m.v_far == 2
            if d % 6 == 5: s.kept(5); s.home()
            if s.r.random() < .3: w.load(); s.run(3.)
            for b in h.all:
                if b is not h.sack: [b.items.pop(h.p) for _ in ()]
        s.morning(); s.run(4.); now = h.count(); sold = {}
        for g in w.gone: sold[g[1]] = sold.get(g[1], 0) + g[2]
        for f, n in mine.items(): ok(now.get(f, 0) + sold.get(f, 0) == n, f'{f}: {n} brought home, {now.get(f, 0)} there, {sold.get(f, 0)} sold')
        ok(all(f in mine for f in sold), f'sold, and not his to sell: {[f for f in sold if f not in mine]}'); ok(h.gold() == paid and first and first > 1, f'{h.gold()} gold, {paid} promised; the first of them after {first} days'); ok(not w.made and not h.sack.items, w.made); h.fine(seed); s.sound('the end'); out[1] += paid
    return f'68 days, {out[0]} times to market, {out[1]} gold, {out[2]} times taken back'


def words():
    "What he reads: short enough for the place it is read in, the numbers in the right order, and the first button never sends."
    M = {r['id']: r['f'] for r in X.SPEC['records'] if r['id'].startswith('TM_Market') and r['t'] == 'Message'}; ok(len(M) == 6, M.keys())
    for k, f in M.items():
        t = f['Description']; b = [str(q['Text']) for q in f['MenuButtons']]; ok(len(t) < 460, f'{k}: {len(t)} letters'); ok('market' not in b[0] and b[0] != 'Send it to market', b); ok(k != MENU or b[0] == 'Open the chest', b)
        if k.startswith(ASK): i = int(k[-1]); ok(b[1] == 'Send it to market' and len(b) == 2 and t.count('%.0f') == 2 + i // 2 and ('plain one' in t) == bool(i % 2) and t.count('%') == t.count('%.0f'), f'{k}: {t}')
    r = X.NOW.recs['TM_MarketSackBase']['f']; q = X.NOW.refs['TM_MarketSack']; c = X.NOW.refs[A.CHEST]['f']['Placement']['Position']; p = q['f']['Placement']['Position']; ok('Respawn' not in str(r.get('Flags')) and not r.get('Items') and q['persistent'] and q['f']['EnableParent']['Reference'] == 'TM_X_house_' and p[:2] == c[:2] and 'mouth' in r['Model']['File'], f'the sack: {r} {q}'); return f'{len(M)} boxes, the longest {max(len(f["Description"]) for f in M.values())} letters'


def report():
    out = []
    for f in (words, sums, never, not_his_word, one_chest, back, somebody, loads, slowly, dawns, morning_, bell, middle, off, odd_boxes, life):
        try: bad, line = [], f()
        except AssertionError as e: bad, line = [str(e)[:600]], ''
        out.append(('market: ' + f.__name__.replace('_', ' '), bad, line))
    return out


if __name__ == '__main__':
    R = report()
    for name, bad, line in R: print(name, '-', line); [print('  ', b) for b in bad]
    sys.exit(any(b for _, b, _ in R))
