"""Questions for the armory: is anything he puts there ever lost, and does the training floor teach anybody anything.

The pretend game knows little about things that lie about, so while this runs its objects learn more: how a thing is turned, whether it is held still (which
no save keeps), how many are in one heap, what happens when it is picked up. All of that is put back at the end."""
import contextlib, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT + '/tools']
import world as X, house, annex, annex_arms as A

PO3 = "powerofthree's Papyrus Extender"
KIND = 100 * (1 + annex.NAMES.index('arms')); ITEMS = ('Weapon', 'Armor', 'Ammunition', 'MiscItem', 'Book', 'Ingestible', 'Ingredient', 'SoulGem', 'Key', 'Scroll', 'Light')
HOLD = A.holders(); COUNT = [len(q[-1]) for q in HOLD]; NAME = [q[0] for q in HOLD]


@contextlib.contextmanager
def real():
    "Things that behave more like things."
    old = []
    def put(c, n, f): old.append((c, n, c.__dict__.get(n))); setattr(c, n, f)
    def picked(s, r, who, most=99999):  # a thing goes into somebody's pack, all that lies there of it. A script gets one, and the rest is gone: so it is in the real game
        f, n = r.base, min(most, getattr(r, 'heap', 1)); s.items[f] = s.items.get(f, 0) + n; r.cell = None; r.on_ = False; r.heap = n
        if most == 1 and f.rec.get('Text') is None and f.kind == 'Book': s.W.opened.append(f)
        if s is s.W.player: s.alias_fire('onitemadded', f, n, r if s.W.rng.random() < .5 else None, None)  # whether the game names the thing itself can't be relied on
    def additem(s, f, n=1, q=False):
        s.W.spend(); f = f.form
        if isinstance(f, X.Ref):
            if n != 1: s.W.errors.append(f'{f.base.name}: {n} of one thing put into a pack')
            s.W.stubborn or picked(s, f, s); return
        s.items[f] = s.items.get(f, 0) + n
        if s is s.W.player: s.alias_fire('onitemadded', f, n, None, None)
    def drop(s, f, n=1):
        s.W.spend(.02); f = f.form; have = s.items.get(f, 0); n = min(n, have)
        if n <= 0 or f in s.W.nodrop: return None
        s.items[f] = have - n
        if not s.items[f]: del s.items[f]; getattr(s, 'worn', set()).discard(f)
        r = s.W.make(f, s); r.heap = n; r.aliases_ = int(f in s.W.quest_things); r.motion = 1; r.ax = r.ay = 0.
        if s.form is s.W.player: r.x, r.y, r.z = s.x + 20., s.y, s.z
        if f in s.W.unsaid: return None  # it lies there, and the game says nothing
        if f in s.W.scripted: d = s.W.make(f, s); d.cell = None; d.on_ = False; d.deleted = False; d.dead = True; return d  # something comes back that answers nothing
        return r
    def activate(s, who, only=False):
        if s.base is not None and s.base.kind in ITEMS: picked(who.form, s, who, 1); return True
        if s.id == 'TM_ArmsTray': s.W.window(s); return True
        return old_activate(s, who, only)
    old_activate = X.Ref.m_activate; old_unequip = X.Actor.m_unequipitem
    def unequip(s, f, *a):
        f = f.form; old_unequip(s, f, *a)
        if s is s.W.player:
            for d in (s.wield, s.__dict__.get('wearing_', {})):
                for k in [k for k, v in d.items() if v is f]: del d[k]
    def angle(s, x, y, z): s.ax, s.ay, s.h = x, y, z % 360
    def motion(s, t, *a): s.W.spend(); s.motion = t
    def translate(s, x, y, z, ax=0., ay=0., az=None, *a): s.W.spend(); s.x, s.y, s.z = x, y, z; s.ax, s.ay = ax, ay; s.h = s.h if az is None else az % 360; s.went = getattr(s, 'went', []); s.went.append((s.W.t, x, y, ax, ay))
    def closest(g, f, who, far):
        w = who.form.W; w.spend(); c = [o for o in w.o.values() if isinstance(o, X.Ref) and o.base is f.form and o.cell is who.form.cell and o.on and not o.deleted and math.dist((o.x, o.y, o.z), (who.form.x, who.form.y, who.form.z)) <= far]
        return min(c, key=lambda o: math.dist((o.x, o.y, o.z), (who.form.x, who.form.y, who.form.z)), default=None)
    X.Ref.ax = X.Ref.ay = 0.; X.Ref.motion = 1; X.Ref.heap = 1; X.Ref.aliases_ = 0; X.World.nodrop = X.World.quest_things = X.World.scripted = X.World.unsaid = frozenset(); X.World.opened = []; X.World.pick = lambda w, t: picked(w.player, t, w.player); X.World.stubborn = False; X.World.window = lambda w, t: None; X.World.inmenu = False
    for c, n, f in ((X.Ref, 'm_additem', additem), (X.Ref, 'm_dropobject', drop), (X.Actor, 'm_dropobject', drop), (X.Ref, 'm_activate', activate), (X.Actor, 'm_unequipitem', unequip), (X.Ref, 'm_setangle', angle), (X.Ref, 'm_setmotiontype', motion), (X.Ref, 'm_translateto', translate),
                    (X.Ref, 'm_getanglex', lambda s: s.ax), (X.Ref, 'm_getangley', lambda s: s.ay), (X.Ref, 'm_getnumreferencealiases', lambda s: s.aliases_), (X.Ref, 'm_enable', lambda s, *a: s.m_enablenowait()), (X.Obj, 'm_isplayable', lambda s: not s.rec.get('hidden')),
                    (X.Util, 'm_getrefcount', lambda u, r: r.form.heap if PO3 in u.w.vrmods else 0), (X.Util, 'm_findclosestreferenceoftypefromref', closest), (X.Actor, 'm_isweapondrawn', lambda s: getattr(s, 'drawn', False)), (X.Util, 'm_isinmenumode', lambda u: u.w.inmenu)): put(c, n, f)
    try: yield
    finally:
        for c, n, f in reversed(old): delattr(c, n) if f is None else setattr(c, n, f)
        for n in ('ax', 'ay', 'motion', 'heap', 'aliases_'): delattr(X.Ref, n)
        for n in ('nodrop', 'quest_things', 'scripted', 'unsaid', 'opened', 'pick', 'stubborn', 'window', 'inmenu'): delattr(X.World, n)


class Room:
    def __init__(r, seed, **k):
        r.w, r.s = house.full(seed, **k); r.p = r.w.player; r.arms = r.w.o['TM_ArmsQuest'].sc('tm_arms'); r.bad = []; r.used = set(); r.w.errors.clear(); r.upstairs()
        for n in ('Weapon', 'Armor', 'Ammunition', 'MiscItem', 'Ingredient', 'Book'): setattr(r, n.lower(), iter(sorted(k for k, v in X.KINDS.items() if v == n and 'Skyrim' in k and not X.NAMES[k].lower().startswith(('bound', 'dummy', 'fxs', 'skin')))))
    def ok(r, c, t): c or r.bad.append(t) if len(r.bad) < 14 else None
    def upstairs(r): r.p.cell = r.w.barrow; r.p.x, r.p.y, r.p.z = -1800., 1960., A.Z
    def new(r, kind, **rec): f = r.w.form(next(getattr(r, kind))); f.rec = dict(rec, Name=f.name); return f
    def press(r, i, answer=None):
        for m in ('TM_ArmsStandMenu', 'TM_ArmsRackMenu', 'TM_ArmsArrowMenu'): r.s.want[m] = answer if answer is not None else 3
        r.upstairs(); r.w.press(NAME[i]); r.settle()
        for m in ('TM_ArmsStandMenu', 'TM_ArmsRackMenu', 'TM_ArmsArrowMenu'): del r.s.want[m]
    def settle(r, most=30.):
        r.w.run(1.5)
        while r.arms.v_busytill > r.w.t + r.w.t0 and most > 0: r.w.run(.5); most -= .5
    def pack(r, i, *what):  # chosen from his pack, in the game's own window
        def window(tray):
            for f, n in what: r.p.items[f] -= n; tray.items[f] = tray.items.get(f, 0) + n; r.p.items[f] or r.p.items.pop(f)
        r.w.window = window; r.press(i, 0 if i == 15 else 1); r.w.window = lambda t: None; r.settle()
    def give(r, f, n=1): r.p.items[f] = r.p.items.get(f, 0) + n
    def shown(r): return {k: (t.form, r.arms.v_base[k].form, r.arms.v_many[k]) for k, t in enumerate(r.arms.v_things) if t is not None}
    def standing(r, f): return [o for o in r.w.o.values() if isinstance(o, X.Ref) and o.base is f and o.cell is r.w.barrow and o.on and not o.deleted]
    def by_hand(r, i, f, k=0, n=1, off=(0., 0., 0.)):  # held against it, and let go
        r.upstairs(); t = r.w.make(f, r.p); t.heap = n; t.aliases_ = int(f in r.w.quest_things); x, y, z, *_ = A.places()[sum(COUNT[:i]) + k]; t.x, t.y, t.z = x + off[0], y + off[1], z + off[2]; t.ax, t.ay, t.h = 12., 34., 56.; r.arms.m_onobjectdropped(t, False); r.settle(); return t
    def trouble(r, when): r.ok(not r.w.errors, f'{when}: {r.w.errors[:2]}'); r.w.errors.clear()


def fill(r):
    "A hundred and twenty different things, on every kind of holder, in every way there is."
    out = {}; want = lambda f, n=1: out.__setitem__(f, n)
    for i in range(6):  # a suit he is wearing on four of them, two from his pack
        suit = [r.new('armor', slots=q) for q in (4, 4098 if i % 2 else 2, 8, 128, 512)]; w = r.new('weapon'); [r.give(f) for f in (*suit, w)]; [want(f) for f in (*suit, w)]
        if i < 4: r.p.wearing_ = dict(zip((4, 4096 if i % 2 else 2, 8, 128), suit)); r.p.wield = {0: w, 2: suit[4]}; r.press(i, 0); r.ok(not r.p.wearing_ and not r.p.wield, f'stand {i}: he is still wearing {r.p.wearing_} {r.p.wield}')
        else: r.pack(i, *[(f, 1) for f in (*suit, w)])
        r.ok(len(r.shown()) == 6 * (i + 1), f'{len(r.shown())} pieces after stand {i}')
    for i in range(6, 11):  # drawn and pressed, asked, from the pack, by hand
        for k in range(COUNT[i]):
            f = r.new('armor', slots=512) if i == 10 else r.new('weapon'); want(f); how = k % 4
            if how == 3: r.by_hand(i, f, COUNT[i] - 1 - k // 4, off=(2., -1., 3.)); continue
            r.give(f)
            if how == 2: r.pack(i, (f, 1)); continue
            r.p.wield = {2 if i == 10 else k % 2: f}; r.p.drawn = how == 0; r.press(i, 0); r.p.drawn = False; r.ok(not r.p.wield, f'{NAME[i]}: still in his hand')
    for i in range(11, 15):  # rare finds, some of them in heaps
        for k in range(COUNT[i]):
            f = r.new(('miscitem', 'ingredient', 'book', 'armor')[k % 4], **({'slots': 64} if k % 4 == 3 else {})); n = 1 if k % 4 > 1 else 1 + k; want(f, n)
            if k % 3 == 2: r.by_hand(i, f, COUNT[i] - 1 - k // 3, n, off=(1., 1., 2.)); continue
            r.give(f, n); r.pack(i, (f, n))
    for k in range(10): f = r.new('ammunition'); r.give(f, 11 * k + 1); want(f, 11 * k + 1); r.pack(15, (f, 11 * k + 1))
    return out


def all_there(r, out, when, was=None):
    S = r.shown(); r.ok(len(S) == len(out), f'{when}: {len(S)} on show, {len(out)} were put there'); T = [t for t, _, _ in S.values()]; r.ok(len(set(map(id, T))) == len(T), f'{when}: a thing in two places')
    for f, n in out.items():
        t = r.standing(f); r.ok(len(t) == 1 and t[0].heap == n, f'{when}: {f.name}: {len(t)} of them in the room, {[q.heap for q in t]} instead of {n}'); r.ok(not r.p.items.get(f), f'{when}: {f.name} is in his pack as well')
    for k, (t, f, n) in S.items():
        r.ok(t.base is f and t.motion == 4, f'{when}: place {k} is not held still ({t.motion})'); at = [r.arms.__dict__['v_' + q][k] for q in ('px', 'py', 'pz', 'ax', 'ay', 'az')]
        r.ok(math.dist(at[:3], (t.x, t.y, t.z)) < .6 and max(abs((a - b + 180) % 360 - 180) for a, b in zip(at[3:], (t.ax, t.ay, t.h))) < 2.1, f'{when}: place {k} is not as he left it: {(t.x, t.y, t.z, t.ax, t.ay, t.h)}, {at}')
    now = {k: (t.x, t.y, t.z, t.ax, t.ay, t.h) for k, (t, _, _) in S.items()}; r.ok(was is None or all(max(abs(a - b) for a, b in zip(now[k], was[k])) < 2.1 for k in was if k in now), f'{when}: something hangs differently'); r.ok(not r.w.o['TM_ArmsTray'].items, f'{when}: things left where nobody sees them'); r.trouble(when); return now


def lost(seed=11, **k_):
    r = Room(seed, **k_); w, s = r.w, r.s; out = fill(r); R = w.rng; notes = len(w.notes); was = all_there(r, out, 'all put up')
    r.ok(len({round(q[0]) * 10000 + round(q[1]) + round(q[2]) / 1000 for q in was.values()}) > 110, 'things hang in the same place')
    # full holders say so, and he keeps what he has
    for i in (0, 6, 10, 12, 15):
        f = r.new('ammunition') if i == 15 else r.new('weapon'); r.give(f, 5 if i == 15 else 1); n = len(w.notes)
        if i in (6, 10): r.p.wield = {0: f}; r.p.drawn = True; r.press(i); r.p.drawn = False; r.p.wield = {}
        else: r.pack(i, (f, r.p.items[f]))
        r.ok(r.p.items.get(f) == (5 if i == 15 else 1) and len(w.notes) > n and not r.standing(f), f'{NAME[i]} full: he has {r.p.items.get(f)}, was told {w.notes[n:]}'); r.p.items.pop(f, None)
    f = r.new('weapon'); t = r.by_hand(7, f, 1); r.ok(not r.p.items.get(f) and t.cell is w.barrow and t.motion == 1, 'a full rack, by hand: the thing does not simply lie there'); t.cell = None; f = r.new('ammunition'); t = r.by_hand(7, f, 1, 40); r.ok(t.cell is w.barrow and t.heap == 40 and t.motion == 1 and not r.p.items.get(f), 'a full rack, by hand: a heap goes through a script'); t.cell = None; all_there(r, out, 'full', was)
    def load(when):
        for o in w.o.values():
            if isinstance(o, X.Ref): o.motion = 1
        for t, _, _ in R.sample(list(r.shown().values()), 30):  # what falls, slides or is switched off before anybody looks
            k = R.random()
            if k < .5: t.z -= R.uniform(3, 90); t.ax = R.uniform(0, 360)
            elif k < .8: t.x += R.uniform(-60, 60)
            else: t.on = False
        w.load(); r.upstairs(); s.run(18. if k_ else 4.); all_there(r, out, when, was)
    for k in range(10): load(f'load {k + 1}')
    c = s.H.p_castle
    for k in (0, 1, 2, 3, 2, 0, 3): c.p_stage = k; c.m_put(False); s.run(1.); r.upstairs(); s.run(9. if k_ else 1.); all_there(r, out, f'stage {k}', was); [r.ok(w.o[n].on, f'{n} is not there at stage {k}') for n in NAME + ['TM_ArmsChest']]
    H = s.H; w.night.p_wave = 5; H.p_nights.m_begin(); H.m_bell(); s.run(1.); [r.ok(w.o[n].on, f'{n} goes when the bell goes') for n in NAME + ['TM_ArmsChest']]
    # what hangs here is put away for the night: nobody can take it, whoever he is, and nothing of it is missing
    def away(when): up = [t for t, _, _ in r.shown().values() if t.on]; r.ok(len(r.shown()) == len(out) and not up and not w.o['TM_ArmsChest'].items, f'{when}: {len(r.shown())} written down, {len(up)} can be taken'); r.trouble(when)
    away('the bell has rung')
    n = len(w.menus); held = r.new('weapon'); r.give(held); r.p.wield = {0: held}; r.p.drawn = True; w.night.p_phase = 2; [r.press(i, 0) for i in range(16)]; r.p.drawn = False; r.p.wield = {}; r.ok(len(w.menus) == n and r.p.items.get(held) == 1, 'pressing did something in the middle of a night'); r.p.items.pop(held, None); away('pressed at night')
    r.p.hp = 0; w.fell = False; r.p.hp = r.p.maxhp; w.load(); r.upstairs(); s.run(18. if k_ else 4.); away('dead, and loaded again'); w.night.p_phase = 0; s.kept(5); s.at('TM_HomeSpot', 0); r.upstairs(); s.run(15. if k_ else 3.); all_there(r, out, 'a night kept', was)
    for k in range(3): s.morning(); r.upstairs(); s.run(15. if k_ else 3.); all_there(r, out, f'morning {k + 1}', was)
    # a thing the game has lost comes back; if it can't, one like it is in the chest
    S = r.shown(); gone = R.sample([k for k in S if k < 110], 6) + [115]
    for k in gone: t = S[k][0]; R.random() < .5 and t.m_delete(); t.cell = None
    n = len(w.notes); s.run(200.); chest = w.o['TM_ArmsChest'].items; r.ok(not any(k in r.shown() for k in gone), 'something is made again where a thing vanished')
    for k in gone:  # once, by name, however long he stays: a heap nobody ever counted comes back as one
        t, f, m = S[k]; out.pop(f); r.ok(chest.pop(f, 0) == max(1, m) and not r.standing(f) and sum(f.name in q[1] for q in w.notes[n:]) == 1, f'{f.name} vanished: {chest.get(f)} more in the chest, {len(r.standing(f))} in the room, told {w.notes[n:]}')
    r.ok(not chest, f'in the chest and not missed: {chest}'); all_there(r, out, 'seven things vanished', was)
    # he picks one up himself, by pressing the thing: it is his, once, and nobody makes another
    k = next(k for k in r.shown() if k > 40); t, f, _ = r.shown()[k]; n = out.pop(f); w.pick(t); s.run(80.); r.ok(r.p.items.get(f) == n and k not in r.shown() and not r.standing(f), f'taken by hand: {r.p.items.get(f)} in his pack, {len(r.standing(f))} still up'); r.p.items.pop(f)
    # and everything comes down again, to the last arrow
    heaps = {f.form for _, f, m in r.shown().values() if m < 1}; r.ok(len(heaps) > 3 and max(out[f] for f in heaps) > 3, f'heaps laid by hand: {[out[f] for f in heaps]}'); n = len(w.notes)
    for i in range(16): r.press(i, 1 if i == 15 else 2)
    r.ok({f for _, f, _ in r.shown().values()} == heaps and any('heaps' in q[1] for q in w.notes[n:]), 'a heap nobody has counted is taken down by a script, or he is not told about it')
    for t, f, _ in list(r.shown().values()): w.pick(t); s.run(.4)
    s.run(80.)
    for f, n in out.items(): r.ok(r.p.items.get(f) == n and not r.standing(f), f'taken back: {f.name}: {r.p.items.get(f)} in his pack instead of {n}, {len(r.standing(f))} still in the room')
    r.ok(not r.shown() and not any(b is not None for b in r.arms.v_base), 'a place is still taken'); r.ok(not w.o['TM_ArmsChest'].items and not w.o['TM_ArmsTray'].items, 'something stayed behind'); s.run(80.); r.ok(all(r.p.items.get(f) == n for f, n in out.items()), 'the count changes afterward'); r.trouble('taking it all back')
    n = len(w.notes); r.press(3, 2); r.ok(len(w.notes) == n + 1, 'an empty stand says nothing'); w.night.p_phase = 0; return r.bad


def refused(seed=12, **k):
    r = Room(seed, **k); w, s = r.w, r.s; b = [w.form(q) for q in w.form('TM_ArmsBound').rec['Items']]; r.ok(len(b) == len(A.BOUND) + 1, 'the list of bound blades is short'); candle = w.form('TM_WardensCandle'); r.p.items[candle] = 1
    q, hidden, stuck = r.new('weapon'), r.new('weapon', hidden=True), r.new('weapon'); w.quest_things = {q}; w.nodrop = {stuck}
    for f in (*b, candle, q, hidden, stuck):
        r.p.items[f] = 1
        for how in range(3):
            i, n = (6, 12, 14)[how], len(w.notes)
            if how == 0: r.p.wield = {0: f}; r.p.drawn = True; r.press(i); r.p.drawn = False; r.p.wield = {}
            else: r.pack(i, (f, 1))
            r.ok(r.p.items.get(f) == 1 and not r.shown() and not r.standing(f) and len(w.notes) > n, f'{f.name} at {NAME[i]}: {r.p.items.get(f)} in his pack, {len(r.shown())} shown, told {w.notes[n:]}')
    r.p.items.pop(q); t = r.by_hand(6, q); r.ok(not r.p.items.get(q) and t.cell is w.barrow and t.motion == 1 and not r.shown(), 'a thing he needs, laid by hand'); t.cell = None
    # wrong places: a pot on a sword rack, a sword among the arrows, a boot on a boot
    pot, sword, boot, boot2 = r.new('miscitem'), r.new('weapon'), r.new('armor', slots=128), r.new('armor', slots=128); [r.give(f) for f in (pot, sword, boot, boot2)]; r.pack(7, (pot, 1)); r.pack(15, (sword, 1)); r.pack(2, (boot, 1), (boot2, 1)); r.ok(all(r.p.items.get(f) == 1 for f in (pot, sword)) and r.p.items.get(boot, 0) + r.p.items.get(boot2, 0) == 1 and len(r.shown()) == 1, f'wrong places: {len(r.shown())} up')
    # if the game will not take a thing back into his pack, he gets one like it, and there are not two
    w.stubborn = True; r.press(2, 2); w.stubborn = False; up = r.standing(boot) + r.standing(boot2); r.ok(len(up) == 1 and sum(r.p.items.get(f, 0) for f in (boot, boot2)) == 1 and math.dist((up[0].x, up[0].y), (r.p.x, r.p.y)) < 60 and up[0].motion == 1 and not r.shown(), 'a stubborn boot is not at his feet'); w.pick(up[0]); s.run(1.)
    # the window is closed late, or he leaves with it open: nothing stays in the tray
    f = r.new('weapon'); r.give(f); r.press(8, 1); r.p.items.pop(f); w.o['TM_ArmsTray'].items[f] = 1; s.run(6.); r.ok(len(r.standing(f)) == 1 and not w.o['TM_ArmsTray'].items, 'something waited in the tray'); g = r.new('miscitem'); w.o['TM_ArmsTray'].items[g] = 3; r.arms.m_bell(); s.run(1.); r.ok(r.p.items.get(g) == 3, 'the bell went, and three things are still in the tray')
    # straightened by hand: the same place, exactly as he leaves it; carried off: his
    k, (t, _, n) = next(iter(r.shown().items())); r.arms.m_onobjectgrabbed(t, False); r.ok(not r.shown() and t.motion == 1, 'taken down, and still counted'); t.x += 4.; t.z += 6.; t.ax, t.ay, t.h = 20., 80., 111.; r.arms.m_onobjectdropped(t, False); s.run(2.); w.load(); s.run(3.); q = r.shown(); r.ok(list(q) == [k] and (round(t.ax), round(t.ay), round(t.h)) == (20, 80, 111) and t.motion == 4 and q[k][2] == n, f'straightened: {list(q)} instead of {k}, {t.ax} {t.ay} {t.h}')
    r.arms.m_onobjectgrabbed(t, False); t.x, t.y = -1740., 1970.; r.arms.m_onobjectdropped(t, False); s.run(80.); r.ok(not r.shown() and t.motion == 1 and len(r.standing(t.base)) == 1, 'put down on the floor, and it is not his'); r.trouble('refused'); return r.bad


def artifacts(seed=14, **k_):
    "Things with a script of their own, and things a quest once laid somewhere: the game drops them and hands back nothing, or something that answers nothing."
    r = Room(seed, **k_); w, s = r.w, r.s; seen = {}
    for q, mark in enumerate(('scripted', 'unsaid')):
        for i, kind, slots in ((0, 'armor', 4), (6, 'weapon', 0), (10, 'armor', 512), (12, 'miscitem', 0), (13, 'weapon', 0)):
            f = r.new(kind, **({'slots': slots} if slots else {})); r.give(f); setattr(w, mark, {f}); n = len(w.notes)
            if i == 6: r.p.wield = {0: f}; r.p.drawn = True; r.press(6 + q); r.p.drawn = False
            else: r.pack(i + (q if i == 0 else 0), (f, 1))
            s.run(3.); up = r.standing(f); mine = [t for t, b, _ in r.shown().values() if b is f]; r.ok(len(up) == 1 and mine == up and not r.p.items.get(f) and not w.o['TM_ArmsTray'].items, f'{mark}, holder {i}: {len(up)} in the room, {len(mine)} written down, {r.p.items.get(f)} in his pack, told {w.notes[n:]}'); seen[f] = up and up[0]
    s.run(300.); w.load(); r.upstairs(); s.run(100.); r.ok(all(len(r.standing(f)) == 1 and r.standing(f)[0] is t for f, t in seen.items()), 'one of them is there twice, or is another one'); r.ok(not w.o['TM_ArmsChest'].items, 'one went into the chest')
    w.scripted = w.unsaid = frozenset(); [r.press(i, 2) for i in (0, 1, 6, 7, 10, 12, 13)]; r.ok(all(r.p.items.get(f) == 1 and t.cell is None and not r.standing(f) for f, t in seen.items()), f'taken back: {[r.p.items.get(f) for f in seen]}')
    # what the game will not find again either: once in the chest, never a second one in the room
    f = r.new('weapon'); r.give(f); w.scripted = {f}; r.pack(8, (f, 1)); 
    for t in r.standing(f): t.cell = w.away
    s.run(400.); r.ok(w.o['TM_ArmsChest'].items == {f: 1} and not r.standing(f), f'{w.o["TM_ArmsChest"].items} in the chest and {len(r.standing(f))} in the room'); w.o['TM_ArmsChest'].items.clear()
    # two alike: he says which, and nothing goes up by itself
    w.scripted = frozenset(); f = r.new('weapon'); r.give(f, 2); r.p.wield = {0: f}; r.p.drawn = True; r.press(8); r.p.drawn = False; r.p.wield = {}; s.run(2.); r.ok(r.p.items.get(f) == 2 and not r.standing(f), 'one of two goes up, and nobody asked which')
    # a heap by hand where there is no room, and a book: nothing is taken into his pack, nothing opens
    for i, kind, many in ((6, 'ammunition', 40), (15, 'book', 1), (12, 'miscitem', 40), (13, 'book', 1)):
        f = r.new(kind); t = r.by_hand(i, f, 0, many); r.ok(t.cell is w.barrow and t.heap == many and not r.p.items.get(f), f'{many} of {f.name} laid by hand at {NAME[i]}: {t.heap} left'); r.ok(any(q is t for q, _, _ in r.shown().values()), f'{f.name} at {NAME[i]}: not written down')
    w.vrmods = {*w.vrmods, PO3}; f = r.new('ammunition'); r.by_hand(15, f, 1, 40); r.press(15, 1); r.ok(r.p.items.get(f) == 40 and not r.standing(f), f'a heap that can be counted: {r.p.items.get(f)} came back'); w.vrmods = w.vrmods - {PO3}
    r.ok(not w.opened, 'a book opens in his face'); f = w.form('TM_DoorKey'); r.give(f); r.pack(12, (f, 1)); r.ok(r.p.items.get(f) >= 1, 'the house gives away its own key')
    # taken while he walks out: the news comes when he has gone
    f = r.new('weapon'); r.give(f); r.pack(9, (f, 1)); t = r.standing(f)[0]; t.cell = None; r.p.items[f] = 1; r.p.cell = w.away; r.arms.m_took(f, t); r.upstairs(); s.run(200.); r.ok(r.p.items.get(f) == 1 and not r.standing(f) and not w.o['TM_ArmsChest'].items, 'taken on the way out, and one more turns up')
    r.trouble('artifacts'); return r.bad


def mistaken():
    "What the second reading found: one like it picked up elsewhere, half a heap, a window left open, two hands at one place."
    r = Room(15); w, s = r.w, r.s; T = w.o['TM_ArmsTray']; C = w.o['TM_ArmsChest'].items
    # the real one is carried off by somebody else; he picks up one like it from the floor, which the game names. That one says nothing about his
    for named in range(12):
        f = r.new('weapon'); r.give(f); r.pack(8, (f, 1)); t = r.standing(f)[0]; t.cell = None; q = w.make(f, r.p); r.p.items[f] = 1; q.cell = None; r.arms.m_took(f, q); s.run(200.); r.ok(C.get(f) == 1 and r.p.items.get(f) == 1, f'one like it picked up: {C.get(f)} in the chest, {r.p.items.get(f)} in his pack'); C.clear()
    # only part of a heap comes out of the tray
    old = X.Ref.m_dropobject
    def part(q, f, n=1): return old(q, f, max(1, n * 3 // 10) if q.form is T and n > 1 else n)
    X.Ref.m_dropobject = part
    try: f = r.new('ammunition'); r.give(f, 40); r.pack(15, (f, 40)); s.run(3.); here = sum(t.heap for t in r.standing(f)); r.ok(here + r.p.items.get(f, 0) + T.items.get(f, 0) == 40, f'half a heap: {here} up, {r.p.items.get(f)} back')
    finally: X.Ref.m_dropobject = old
    r.press(15, 1); r.ok(r.p.items.get(f) == 40 and not r.standing(f), f'half a heap, taken back: {r.p.items.get(f)} arrows out of 40')
    # he picks something out and is gone before the window's news arrives
    f = r.new('weapon'); T.items[f] = 1; w.inmenu = True; s.run(1.); w.inmenu = False; r.arms.m_leave(); s.run(.5); r.ok(r.p.items.get(f) == 1 and not T.items, 'he leaves, and something stays in the tray')
    # what lies there switched off, or hangs on the boards in the hall, is not what was lost here
    f = r.new('weapon'); r.give(f); r.pack(8, (f, 1)); t = r.standing(f)[0]; t.cell = None; q = w.make(f, r.p); q.x, q.y, q.z = r.p.x, r.p.y, r.p.z; H = s.H.p_wall; k = next(i for i, x in enumerate(H.v_things) if x is None); H.v_things[k] = q; s.run(200.); r.ok(C.get(f) == 1 and all(x is not q for x, _, _ in r.shown().values()), 'the armory takes what hangs in the hall'); H.v_things[k] = None
    r.trouble('mistaken'); return r.bad


def hits():
    r = Room(13); w, s = r.w, r.s; T = [w.o[f'TM_Arms{n}{i}'] for n in ('Dummy', 'Target') for i in range(3)]; P = r.p; home = {t.id: (t.x, t.y, t.z, t.h) for t in T}; things = len(w.o); before = dict(P.av), dict(P.items)
    for t in T:
        t.went = []; hitter = {}
        for q in range(200):
            a = q * .7; P.x, P.y, P.z = t.x + 90 * math.cos(a), t.y + 90 * math.sin(a), A.Z; n = len(t.went); t.fire('onhit', P, None, None, False, False, False, False); hitter.update({k: (P.x, P.y) for k in range(n, len(t.went))}); q % 10 == 9 and w.run(.1, .1)
        s.run(6.); r.ok(t.timer is None and max(abs(a - b) for a, b in zip((t.x, t.y, t.z, t.h), home[t.id])) < .01 and abs(t.ax) + abs(t.ay) < .01, f'{t.id} does not settle: {(t.x, t.y, t.ax, t.ay)}')
        g = [b[0] - a[0] for a, b in zip(t.went, t.went[1:])]; r.ok(len(g) > 4 and min(g) > .2, f'{t.id} moves again after {min(g or [0]):.2f}'); who = None; r.ok(len(t.went) < 60, f'{t.id} moves {len(t.went)} times in two seconds and six')
        for k, (_, x, y, ax, ay) in enumerate(t.went):  # which way its top goes, and its foot
            who = hitter.get(k, who); X0, Y0 = home[t.id][:2]; u = X0 - who[0], Y0 - who[1]
            if 'Dummy' in t.id: r.ok(-ay * u[0] + ax * u[1] >= -1e-6 and (x - X0) * u[0] + (y - Y0) * u[1] >= -1e-6, f'{t.id} leans toward him: {ax:.1f} {ay:.1f}, he is at {who}')
    r.ok(len(w.o) == things, f'{len(w.o) - things} things more than before'); r.ok((P.av, P.items) == before, 'he has learned something, or found something'); H = r.arms.p_hits; r.ok(min(H) > 0, f'the board has counted {list(H)}')
    for i in range(3): r.arms.m_setpeg(i); y = A.pegs()[i][1] - A.STEP * (H[i] % (A.TALLY + 1)); r.ok(abs(w.o[f'TM_ArmsPeg{i}'].y - y) < .3 and y > A.TALLYBOARD[1] - 45, f'peg {i} is at {w.o[f"TM_ArmsPeg{i}"].y}, not at {y}')
    # a raid in the middle of it: everything stands straight
    T[0].fire('onhit', P, None, None, False, False, False, False); T[4].fire('onhit', P, None, None, False, False, False, False); w.run(.1, .1); r.arms.m_bell(); r.ok(all(t.timer is None and abs(t.ax) + abs(t.ay) < .01 for t in T), 'the bell finds one leaning'); r.trouble('hits')
    # nothing here is a person, and nothing here teaches
    src = {f: open(f'{ROOT}/src/papyrus/{f}').read() for f in sorted(os.listdir(ROOT + '/src/papyrus')) if f.startswith('TM_Arms')}
    for f, t in src.items(): [r.bad.append(f'{f}: {m}') for m in re.findall(r'(?i)\b(?:advanceskill|incrementskill\w*|modskill\w*|setplayerexperience|addperkpoints|addskill\w*|\w*experience\w*\s*\(|modactorvalue|setactorvalue|forceactorvalue|placeactoratme|placeatme)', re.sub(r'(?s)\{.*?\}|;[^\n]*', '', t))]
    for k, q in X.NOW.refs.items():
        if k.startswith('TM_Arms'): r.ok(q['t'] == 'PlacedObject' and (X.NOW.recs.get(q['f']['Base'], {}).get('t') or 'Furniture') in ('Activator', 'Container', 'Static', 'Furniture', 'MoveableStatic'), f'{k} is a {q["t"]} of {q["f"]["Base"]}')
    return r.bad


def report():
    with real():
        out = []
        for n, f, t in (('arms: nothing is ever lost', lost, '120 different things on 16 holders, worn, drawn, asked for, from the pack and by hand; ten loads with things fallen, moved and switched off; every stage, the bell, a night, a death, three mornings; what vanishes is in the chest once and by name, and all the rest goes back into his pack, heaps and all'),
                        ('arms: the same, with scripts that have to wait their turn', lambda: [f'{x} (seed {q})' for q in (21, 24) for x in lost(q, fuzz=.15, lag=.2)], 'the whole of it twice more, every call of the script kept waiting now and then'),
                        ('arms: things the game will not name', artifacts, 'ten things with scripts or from quests, on every kind of holder: the real one is found, held and handed back; what is truly gone is in the chest once; two alike are asked about; heaps and books laid by hand are never put through his pack'),
                        ('arms: what is refused stays his', refused, 'bound blades, the candle, what is needed elsewhere, what can not be dropped, wrong and full holders, a stubborn pack, a forgotten tray, straightening by hand'),
                        ('arms: what a second reading found', mistaken, 'one like it picked up elsewhere, half a heap, a window left open, what hangs in the hall'),
                        ('arms: the training floor', hits, '200 fast hits on each of three dummies and three targets: one timer each, nothing new in the room, nothing learned, everything settles, never toward him')):
            try: out.append((n, f(), t))
            except Exception as e: import traceback; out.append((n, [f'{type(e).__name__}: {e}', traceback.format_exc()[-700:]], t))
        return out


if __name__ == '__main__':
    import time; t = time.time()
    for n, b, d in report(): print('FAIL' if b else 'ok  ', n, '-', d); [print('      ', x) for x in b[:14]]
    print(round(time.time() - t, 1), 's')
