"""Plays the whole tale, start to end, with a stand-in player who gets interrupted, distracted and careless.
Usage: story.py [how many] ; chaos 0 is a polite player, 1 is a menace."""
import collections, math, multiprocessing as mp, os, random, sys, time
import world as X
from bot import Bot
class Stuck(Exception): pass
QUIET = (0, 9)

def n_phase_idle(w): return w.night.p_phase == 0
class Tale:
    def __init__(s, seed=0, ending=1, chaos=0., fuzz=0., lag=0., level=None, courier=True, hook=1, monkey=False, after=6, new=True, vr=False, ostim=False, followers=0, skill=.8, fights=True, data=None):
        s.r = random.Random(seed * 31 + 7); s.w = X.World(seed, data=data, level=level or s.r.choice((1, 8, 15, 30, 60)), fuzz=fuzz, lag=lag); w = s.w; s.ending = ending; s.chaos = chaos; s.monkey = monkey; s.after = after; s.courier = courier; w.answer = s.answer; w.ostim = ostim; w.vrmods = ('HIGGS', 'PLANCK') if vr else (); s.wish = True; s.hits = collections.Counter(); s.skill = skill; s.fights = fights; s.vr = vr
        s.p = w.player; s.p.cell = w.away; w.wasin = w.away; s.bot = Bot(w, skill, 'sneaky', fights, seed); w.main.p_hook = hook; s.nextmess = 1e9; s.seen = set(); s.items = list(w.main.p_things.p_items); s.lost = 0; s.held = None; s.turn = False; s.pending = set(); s.town = X.Obj('loc:town', 'Location', dict(kw=(w.main.p_settledplaces[0].id,))); s.wild = w.away.loc; s.followers = [w.make(X.Obj('follower', 'Npc', {}), w.away_spot, actor=True) for _ in range(followers)]
        w.bad_resurrect = .15 if chaos else 0.
        w.form('fk:03372B:Skyrim.esm').done = not new
    # ---- answers to menus
    def answer(s, m):
        n = len(m.rec.get('MenuButtons', [])); s.seen.add(m.name)
        if m.name == 'TM_WishMenu': return 0 if s.wish else 1
        if m.name == 'TM_PartMenu':
            c = [i for i in range(5) if s.p.items.get(s.items[i])]; return s.r.choice(c + [5]) if s.monkey else s.r.choice(c)
        if m.name == 'TM_GiveCandleMenu': return 0 if s.ending == 2 else 1
        if m.name == 'TM_ChooseMenu':  # who comes tonight? Every other bell he leaves to the house: only the nights nobody asked for count in play() below
            s.turn = not s.turn
            if s.turn: return 0
        if m.name == 'TM_HireMenu': return 0 if s.r.random() < .8 else s.r.randrange(n)
        v = s.w.visible(m) if n else [0]; return s.r.choice(v)
    # ---- time, and what can go wrong in it
    def tick(s, dt=.2):
        w = s.w; w.tick(dt)
        if w.t > s.nextmess: s.nextmess = w.t + s.r.expovariate(1 / 45.) / max(s.chaos, .01) + 1; s.mess()
        if s.r.random() < dt * 2: s.pickup()
        if s.w.fell: s.w.fell = False; s.p.hp = s.p.maxhp; s.hits['died'] += 1; s.away(3)  # carried off by some other mod, rather than a load
    def run(s, t):
        e = s.w.t + t
        while s.w.t < e: s.tick()
    def until(s, f, limit, what):
        e = s.w.t + limit
        while not f():
            s.tick()
            if s.w.t > e: raise Stuck(f'{what}: {s.state()}')
    def state(s): m, n = s.w.main, s.w.night; return f't{s.w.t:.0f} stage {m.p_stage} phase {n.p_phase} wave {n.p_wave} lit {m.p_count} lord {n.p_lord.p_mode} staff {[k.p_mode for k in n.p_staff]} raiders {[r.p_mode for r in n.p_raiders]} moving {m.p_walk.p_moving} old {n.p_oldman.p_mode} visitor {n.p_visitor.p_mode} in {s.p.cell is s.w.barrow}'
    def pickup(s):  # parts lying about end up in the pack sooner or later
        if s.p.cell is not s.w.barrow: return
        for o in list(s.w.o.values()):
            if o.kind == 'ref' and o.id.startswith('new') and o.on and not o.deleted and o.cell is s.p.cell and o.base in s.items and s.r.random() < .5: s.p.items[o.base] = s.p.items.get(o.base, 0) + 1; o.on = False; o.deleted = True; s.hits['picked up'] += 1
    def away(s, t):
        s.p.cell = s.w.away; s.p.x = s.p.y = 0.; s.w.moved(); s.run(t); s.back()
    def back(s):
        w = s.w
        for _ in range(20):
            if s.p.cell is w.barrow: return
            s.wish = True; s.p.worn.discard(w.form('TM_WardensCandle'))
            if not s.p.items.get(w.form('TM_WardensCandle')) and w.main.p_stage < 100: s.p.items[w.form('TM_WardensCandle')] = 1
            if w.main.p_ending == 2: s.p.x, s.p.y, s.p.cell = 0, 60, w.barrow; w.moved(); return
            s.p.m_equipitem(w.form('TM_WardensCandle')); s.run(4)
        raise Stuck('cannot get back in: ' + s.state())
    def at(s, o): o = o.form; s.p.x, s.p.y = o.x + s.r.uniform(-30, 30), o.y + s.r.uniform(-30, 30)
    def mess(s):
        w = s.w; k = s.r.choice(['load', 'load', 'load', 'chain', 'leave', 'leave', 'hurt', 'press', 'press', 'press', 'drop', 'lose', 'candle', 'hit', 'dark', 'stray', 'takedown', 'kill staff', 'fast', 'candleout', 'hands']); s.hits[k] += 1
        if k == 'load': w.load()
        elif k == 'fast': w.load(); w.run(.3); w.load()
        elif s.p.cell is not w.barrow: return
        elif k == 'chain': s.at(w.o['TM_BellRef']); w.press('TM_BellRef')
        elif k == 'leave': s.away(s.r.choice((.4, 2, 30, 200)))
        elif k == 'hurt' and w.night.p_phase in (2, 6): s.p.hp = s.p.maxhp * .1
        elif k == 'press': s.poke()
        elif k == 'drop':
            i = s.r.randrange(8); f = s.items[i]
            if s.p.items.get(f): s.p.m_removeitem(f, 1); o = w.make(f, s.p); o.z = s.r.choice((2., 60., -900.)); w.main.p_hands.m_onobjectdropped(o, False)
        elif k == 'lose':
            for f in s.items: s.p.items.pop(f, None)
        elif k in ('candle', 'candleout'): s.touch(s.r.randint(1, 9), k == 'candle')
        elif k == 'hit': a = s.r.choice(w.night.p_staff).form.ref; a.alias_fire('onhit', s.p, None, None, False, False, False, False)
        elif k == 'dark': [s.touch(n, False) for n in range(1, 8)]
        elif k == 'stray': o = s.r.choice([x for x in w.o.values() if x.kind == 'ref' and x.id.startswith('new') and not isinstance(x, X.Actor)] or [None]); o and (setattr(o, 'z', -500.) if s.r.random() < .5 else o.m_delete())
        elif k in ('takedown', 'kill staff'):
            c = [a for a in w.people if a.on and not a.dead and not a.ghost and (a.m_isincombat() or k == 'takedown')]; c and s.r.choice(c).hurt(1e6, None)
        elif k == 'hands' and s.vr: n = s.r.randint(1, 9); m = w.main; s.p.x, s.p.y = m.p_candlex[n - 1] + 40, m.p_candley[n - 1]; w.hands = [(m.p_candlex[n - 1], m.p_candley[n - 1], m.p_candlez[n - 1])] * 2
    def poke(s):
        w = s.w; c = [o for o in w.o.values() if o.kind == 'ref' and o.on and o.cell is w.barrow and any(hasattr(type(i), 'm_onactivate') for i in o.scripts.values())]; o = s.r.choice(c)
        if o.id == 'TM_DoorL' or o.id == 'TM_DoorR': return
        s.at(o); w.press(o); s.hits['poke ' + o.name] += 1
        for a in s.r.sample(w.aliases, 3):
            if a.ref is not None and a.ref.on and a.ref is not s.p and a.ref.cell is w.barrow: a.fire('onactivate', s.p)
    def touch(s, n, lit):
        c = s.w.main.p_candles[n - 1]
        if bool(c.p_lit) != lit: s.at(s.w.o[f'TM_C{n}_Stand']) if n < 9 else None; s.w.press(f'TM_C{n}_{"Dark" if lit else "Lit"}')
    # ---- the tale
    def play(s):
        w, m = s.w, s.w.main; s.run(3); intro = w.form('fk:03372B:Skyrim.esm')
        if s.courier and not intro.done and w.level < 3: w.o['TM_MainQuest#0'].fire('onlocationchange', None, s.town); s.run(1); s.expect(m.p_stage == 0, 'no letters during the opening scenes'); intro.done = True
        w.o['TM_MainQuest#0'].fire('onlocationchange', None, s.town if s.courier else s.wild); s.run(1)
        if s.courier:
            s.expect(m.p_stage == 10, 'the letter went out'); [s.p.m_additem(f, n) for f, n in w.post]; w.post.clear(); s.expect(s.p.items.get(w.form('TM_WardensCandle')), 'the courier brought a candle')
        else:
            w.form('fk:03372B:Skyrim.esm').done = True; s.until(lambda: s.p.items.get(w.form('TM_WardensCandle')), 48 * 180 + 60 * 60, 'the letter never came')
        s.nextmess = w.t + s.r.expovariate(1 / 30.) if s.chaos else 1e9
        s.p.m_equipitem(w.form('TM_WardensCandle')); s.run(3); s.back(); s.run(1); s.expect(m.p_stage >= 20, 'arriving counts')
        ledger = next(o for o in w.o.values() if o.kind == 'ref' and 'tm_bookread' in o.scripts and o.scripts['tm_bookread'].p_which == 1)
        def learn():
            s.back(); ledger.fire('onactivate', s.p); s.run(1)
            for n in (1, 2, 3): s.touch(n, True); s.run(1)
            s.touch(4, True); s.run(1); s.touch(4, False); s.run(s.r.uniform(1, 9)); s.touch(4, True); s.run(2)
        for _ in range(12):
            if m.p_stage >= 40: break
            learn()
        s.expect(m.p_stage >= 40, 'the lesson can be learned: ' + s.state())
        t0 = w.t
        while m.p_stage < 90:
            if s.nextmess > 1e8 and s.chaos: s.nextmess = w.t + 40
            if w.t - t0 > 5400 + 5400 * s.chaos and n_phase_idle(w): raise Stuck('the tale does not end: ' + s.state())
            before = m.p_stage; s.night()
            if m.p_stage != before: s.tidy(f'after stage {m.p_stage}')
        s.reach90 = w.t; s.run(20); s.tidy('the morning after')
        old = w.night.p_oldman; tries = 0
        while m.p_ending == 0:
            tries += 1; s.back(); s.expect(old.p_mode == 1, 'the old man is there: ' + s.state())
            if s.ending == 2:
                s.p.items[w.form('TM_WardensCandle')] = 1; s.p.worn.add(w.form('TM_WardensCandle')); old.fire('onactivate', s.p)
            elif s.ending == 1: s.touch(8, True)
            else: w.press('TM_BellRef')
            s.run(8)
            if tries > 60: raise Stuck('no ending: ' + s.state())
        s.expect(m.p_stage == 100, 'the end is the end'); s.p.x, s.p.y = 0, 1200; s.until(lambda: old.p_mode in (0, 3), 400, 'the old man stays half way'); s.run(30); s.tidy('the end')
        # after
        s.away(1); w.o['TM_MainQuest'].fire('onupdategametime'); s.run(3); s.back(); k0 = w.night.p_visitor; done = 0; t0 = w.t
        while done < s.after:
            if s.nextmess > 1e8 and s.chaos: s.nextmess = w.t + 40
            before = m.p_extras.p_nightskept; s.night(); done = m.p_extras.p_nightskept
            if done != before: s.tidy('an ordinary night'); m.p_veraout = True; m.p_vesnaout = True
            if s.r.random() < .3: s.away(5)
            if w.t - t0 > 6000: raise Stuck('ordinary nights stop: ' + s.state())
        s.nextmess = 1e9; s.run(140); s.tidy('last look'); return s
    def night(s):
        w, m, n = s.w, s.w.main, s.w.night; s.back(); s.p.hp = s.p.maxhp; s.bot.fights = s.fights and m.p_tries % 6 < 3
        if m.p_tries >= 6 and m.p_hook and n.p_phase in QUIET: w.press('TM_HookBoard')  # anybody would, by then, between the two halves as well
        if n.p_phase == 0:
            for k in s.r.sample(range(1, 8), 7):
                if s.r.random() < .8: s.touch(k, True)
            s.pickup(); s.pickup(); free = [i for i in range(5) if s.p.items.get(s.items[i])]; s.r.shuffle(free)
            for so in s.r.sample(list(n.p_sockets), 5):
                if so.p_part < 0 and any(s.p.items.get(f) for f in s.items[:5]): s.at(so); w.press(so)
                elif so.p_part >= 0 and not so.p_armed: s.at(so); w.press(so)
            if s.p.items.get(s.items[6]) and s.r.random() < .6: w.press('TM_PedestalRef') if 'TM_PedestalRef' in w.o else None
            if s.r.random() < .4: w.press('TM_KettleRef') if 'TM_KettleRef' in w.o else None
            s.run(1.5)
            if n.p_phase == 0 and s.p.cell is w.barrow and not m.p_walk.p_moving: s.p.x, s.p.y = -150, 1050; w.press('TM_BellRef')
        elif n.p_phase == 9:
            if m.p_tries > 2: [s.touch(k, True) for k in range(1, 8) if s.r.random() < .7]  # and he'd try it with other candles
            if s.r.random() < .02: w.press('TM_BellRef')
        t0 = w.t; b = s.bot; b.target = None; b.goal = None; b.next = 0
        while True:
            s.tick(); b.tick(.2) if s.p.cell is w.barrow else None
            if w.t - t0 > 12 and n.p_phase == 0: break
            if n.p_phase == 9 and w.t - t0 > 20 and s.r.random() < .02: break
            if n.p_phase == 1 and s.p.y < 0: s.p.x, s.p.y = -60, 900
            if w.t - t0 > 2000 and s.nextmess < 1e8: s.nextmess = 1e9; s.calm = True  # stop meddling, and it has to come right by itself
            if w.t - t0 > 4000: raise Stuck('a night that never ends: ' + s.state())
            if n.p_oldman.p_mode == 1 and n.p_phase == 5 and w.t - t0 > 5: s.p.y = min(s.p.y, 2600)
    # ---- what must be true when nothing is happening
    def expect(s, ok, what):
        if not ok: raise Stuck('expected: ' + what)
    def tidy(s, when, again=True):
        w, m, n = s.w, s.w.main, s.w.night; s.back()
        if n.p_phase != 0: return
        keep, s.nextmess = s.nextmess, 1e9; s.p.x, s.p.y = -500., 1000.; s.run(36); s.nextmess = keep
        if n.p_phase != 0: return
        bad = []
        def no(c, t):
            if c: bad.append(t)
        no(s.p.ghost, 'player still a ghost'); no(w.form('TM_NightSkin') in s.p.spells, 'night skin left on'); no(any(r.m_stillhere() for r in n.p_raiders), 'a raider left'); no(getattr(w.form('TM_Stillness'), 'on', False) if 'TM_Stillness' in w.d.recs else False, 'silence left on'); no(m.p_count != sum(bool(c.p_lit) for c in m.p_candles[:7]), 'count wrong'); no(not all(t.form.on for t in m.p_tones), 'room tone off'); no(m.p_walk.p_moving, 'still walking'); no(n.p_lord.form.ref.on, 'his lordship is up'); no(abs(w.o['TM_SlabRef'].x - n.p_lord.p_slabshutx) > 1 if 'TM_SlabRef' in w.o else False, 'slab open'); no(m.p_count < 1, 'none lit')
        for i, k in enumerate(n.p_staff):
            a = k.form.ref; lit = m.m_candlelit(k.p_candlenumber); no(a is None or a.deleted or a.dead or not a.on and k.p_mode != 5, f'staff {i} not standing (mode {k.p_mode})'); no(k.p_hostile or a.av['aggression'] > 0 or w.form('TM_AwakeFaction') in a.fac, f'staff {i} still angry'); no(not a.ghost, f'staff {i} can be hurt')
            if i and lit and k.p_mode not in (0, 7, 9): bad.append(f'staff {i} up although candle {k.p_candlenumber} burns (mode {k.p_mode})')
            if i and not lit and k.p_mode not in (3, 9): bad.append(f'staff {i} asleep although candle {k.p_candlenumber} is out (mode {k.p_mode})')
            if i and k.p_mode == 0: no(math.hypot(a.x - k.p_sleepspot.x, a.y - k.p_sleepspot.y) > 14 or a.ai, f'staff {i} not in the niche')
        for c in m.p_candles: no(c.p_headlit.form.on != c.p_lit or c.p_headdark.form.on == c.p_lit or c.p_flame.form.on != c.p_lit or c.p_lightref.form.on != c.p_lit, f'candle {c.p_number} looks wrong')
        th = m.p_things
        if m.p_stage >= 40:
            want = m.m_partsfor(); th.m_stock(want); parts = [i for i in range(5) if th.m_placeof(i) != 0]; no(parts != list(range(want)), f'parts {parts} but should be {want}')
            for i in range(5):
                where = (sum(k.p_part == i for k in n.p_sockets), s.p.items.get(s.items[i], 0), sum(o.base is s.items[i] and o.on and not o.deleted and o.cell is w.barrow and o.z > -40 for o in w.o.values() if o.kind == 'ref' and o.id.startswith('new'))); no(sum(where) != (1 if i < want else 0), f'part {i} exists {where} times')
        no(sum(not o.deleted and not o.dead and o.on and o.kind == 'ref' and isinstance(o, X.Actor) and o.id.startswith('new') and o not in [k.form.ref for k in n.p_staff] and o.cell is w.barrow for o in w.people) > 1, 'strangers left standing')
        if bad and again: return s.tidy(when, False)  # caught somebody in the middle of sitting down, perhaps
        if bad: raise Stuck(f'{when}: ' + '; '.join(bad) + ' :: ' + s.state())
def one(k):
    s = Tale(**k); why = ''
    try: s.play()
    except Stuck as e: why = str(e)
    except Exception as e: import traceback; why = 'CRASH ' + repr(e) + traceback.format_exc()[-600:]
    probs = [t for t in s.w.traces if t[2]]; return dict(k=k, why=why, t=s.w.t, errors=s.w.errors[:6], problems=[p[1] for p in probs][:4], hits=s.hits, stage=s.w.main.p_stage, cover=dict(X.COVER), menus=s.seen, tries=s.w.main.p_tries)
def many(jobs):
    with mp.get_context('fork').Pool() as p: return p.map(one, jobs, chunksize=1)
def report(R):
    bad = [r for r in R if r['why'] or r['errors']]; print(f"{len(R)} tales, {len(R) - len(bad)} clean, {sum(r['t'] for r in R) / 3600:.0f} hours of play"); return bad
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 24; chaos = float(sys.argv[2]) if len(sys.argv) > 2 else 0.; t = time.time()
    R = many([dict(seed=i, ending=i % 3 + 1, chaos=chaos, fuzz=.05 if chaos and i % 2 else 0., lag=.3 if i % 2 else 0., courier=i % 4 != 3, hook=(1, 1, 0, 2)[i % 4], new=i % 2 == 0, monkey=chaos > 0, vr=i % 5 == 0, ostim=i % 7 == 0) for i in range(n)])
    c = collections.Counter(); ex = {}
    for r in report(R):
        for w in ([r['why']] if r['why'] else []) + [f'{e[1]} {e[2]} @ {e[3]}' for e in r['errors']]: k = w.split('::')[0].split(': t')[0][:150]; c[k] += 1; ex.setdefault(k, (r['k']['seed'], w))
    for k, v in c.most_common(25): print(v, 'seed', ex[k][0], ex[k][1][:520])
    print(round(time.time() - t), 'seconds'); P = collections.Counter(p for r in R for p in r['problems']); print(P.most_common(6))
