"""The odd corners, one at a time. Every function here is one question with a yes or a no."""
import math, multiprocessing as mp, os, sys, time, traceback
import world as X, play
from bot import Bot
from story import Tale
def ok(c, t):
    if not c: raise AssertionError(t)
def fresh(wave=0, seed=1, **k): w = X.World(seed, **k); play.ready(w, wave); w.player.x, w.player.y = -480, 1000; w.run(.5); return w
def clean(w): ok(not w.errors, w.errors[:3])

def the_letter_by_console():
    w = X.World(1); w.player.cell = w.away; w.wasin = w.away; w.o['TM_StartQuest' if 'TM_StartQuest' in w.o else 'TM_Start'].fire('oninit'); w.run(1); ok(w.player.items.get(w.form('TM_WardensCandle')) and w.player.items.get(w.form('TM_Letter')) and w.main.p_stage == 10, 'nothing came'); clean(w)
def refusals():
    w = fresh(); p = w.player; w.answer = lambda m: 0; c = w.form('TM_WardensCandle'); p.cell = w.away; w.moved(); w.run(1)
    def wish():
        p.cell = w.away; w.moved(); p.x = p.y = 9.; p.worn.discard(c); p.m_equipitem(c); w.run(3); r = p.cell is w.barrow
        if r: p.cell = w.away; w.moved(); w.run(1)
        return r
    ok(wish(), 'cannot travel at all'); enemy = w.make(X.Obj('wolf', 'Npc'), w.away_spot, actor=True); p.foe = enemy; ok(not wish(), 'travelled during a fight'); p.foe = None; w.controls = False; ok(not wish(), 'travelled out of a cutscene'); w.controls = True; home = w.away.loc
    w.away.loc = X.Obj('jail', 'Location', dict(kw=(w.main.p_jailkeyword.id,))); ok(not wish(), 'walked out of prison'); 
    for l in w.main.p_noleaving: w.away.loc = l; ok(not wish(), f'left {l}')
    w.away.loc = home; type(p).m_isonmount = lambda s: s is p and w.riding; w.riding = True; ok(not wish(), 'took the horse'); w.riding = False; w.answer = lambda m: 1; ok(not wish(), 'travelled without being asked to'); w.answer = lambda m: 0; ok(wish(), 'cannot travel any more'); clean(w)
def the_door_leads_back():
    w = fresh(); p = w.player; w.answer = lambda m: 0; p.cell = w.away; w.moved(); p.x, p.y = 777., 888.; w.run(1); p.m_equipitem(w.form('TM_WardensCandle')); w.run(4); ok(p.cell is w.barrow, 'did not arrive'); w.main.m_pressdoor(); w.run(3); ok(p.cell is w.away and (p.x, p.y) == (777., 888.), f'came out at {p.x},{p.y}'); ok(not w.main.v_inside and not w.main.p_hands.v_running, 'still thinks it is inside'); clean(w)
def nothing_runs_outside():
    w = fresh(3); p = w.player; w.main.p_stage = 100; w.main.p_ending = 1; w.main.p_kethired = True; p.cell = w.away; w.moved(); w.run(220); n0 = len(w.q); before = dict(X.COVER); w.run(900); new = {k: v - before.get(k, 0) for k, v in X.COVER.items() if v != before.get(k, 0)}; ok(sum(new.values()) < 3, f'busy while nobody is there: {new}'); clean(w)
def every_trap_in_every_socket():
    for s in range(5):
        for part in range(5):
            w = fresh(3, seed=s * 5 + part); n = w.night; k = n.p_sockets[s]; k.m_setpart(part, True); staff = [x.form.ref for x in n.p_staff]; w.player.x, w.player.y = -870., 1090.
            w.run(2); n.p_phase = 2; n.p_wave = 3; n.v_spawned = 9; hp = [a.hp for a in staff]; v = w.make(w.form('TM_Merc1'), staff[0], actor=True); v.x, v.y, v.on = k.p_cx, k.p_cy, True; v.ai = False; r = n.p_raiders[0]; r.m_setup(v, 5, 20, 1, 0, True, 0); r.p_x, r.p_y = k.p_cx, k.p_cy; w.player.hp = w.player.maxhp
            for i in range(200): w.tick(.2); w.player.hp = w.player.maxhp
            ok(n.p_trapcount >= 1 and not k.p_firing and not k.p_gatedown and not k.p_armed, f'socket {s} part {part}: fired {n.p_trapcount}, still firing {k.p_firing}, gate down {k.p_gatedown}'); ok(part == 4 or v.hp < v.maxhp, f'socket {s} part {part} did nothing'); ok([a.hp for a in staff] == hp, 'staff got hurt'); n.p_phase = 0; w.press(k); w.run(1); ok(k.p_armed, 'cannot be wound again'); clean(w)
def a_gate_never_lands_on_you():
    w = fresh(3); n = w.night; k = n.p_sockets[0]; k.m_setpart(4, True); g = k.p_gates[0]; w.player.x, w.player.y = g.x, g.y; n.p_phase = 2; n.p_wave = 3; n.v_spawned = 9; n.v_wavet = 0.; k.m_fire(); w.run(5); ok(not k.p_gatedown, 'it came down'); w.run(8); ok(not k.p_firing, 'it waits for ever'); clean(w)
def hats():
    w = fresh(3); w.answer = lambda m: 0; d = w.night.p_staff[0]; kw = [('ArmorHeavy', 'ArmorHelmet'), ('ArmorHelmet',), ('ClothingHead',)]
    for i, ks in enumerate(kw):
        h = X.Obj(f'hat{i}', 'Armor', dict(kw=tuple(w.main.__dict__[{'ArmorHeavy': 'p_kwheavy', 'ArmorHelmet': 'p_kwhelmet', 'ClothingHead': 'p_kwhat'}[k]].id for k in ks))); w.player.items[h] = 1; d.form.fire('onactivate', w.player); w.run(6); ok(w.main.p_hatnow == i + 1 and h not in w.player.items, f'hat {i} not worn: {w.main.p_hatnow}')
    ok(w.main.p_hatbits == 7, 'three hats'); seen = set()
    for _ in range(4): w.main.m_hats(); seen.add(w.main.p_hatnow); ok(sum(s in d.form.ref.spells for s in w.main.p_hatspells) == 1, 'wearing more than one')
    ok(seen == {1, 2, 3}, 'does not take turns'); w.main.m_pressrack(); clean(w)
from safety import callers, ostim_never_gets_the_staff, nobody_starts_a_night_during_a_scene
def gossip():
    w = fresh(3); m = w.main; e = m.p_extras; m.p_stage = 100; p = w.player; w.o['tomb'] = tomb = X.Cell('tomb', X.Obj('loc:tomb', 'Location', dict(kw=(e.p_cryptkeyword.id,)))); p.worn.add(e.p_slippers); p.cell = tomb; got = 0
    for day in range(12): w.day += 2; p.x = p.y = 0.; w.moved(); w.o['TM_MainQuest#0'].fire('onlocationchange', None, tomb.loc); w.run(1); p.x = 4000.; w.run(170); got = sum(o.base is e.p_gossipcandle and o.on for o in w.o.values() if o.kind == 'ref')
    ok(got >= 1, 'no light was ever left'); [o.fire('onload') for o in list(w.o.values()) if o.kind == 'ref' and o.base is e.p_gossipcandle]; w.run(31 * 180); ok(not any(o.on and not o.deleted and o.base is e.p_gossipcandle for o in w.o.values() if o.kind == 'ref'), 'they never burn out'); clean(w)
def courtesy():
    w = fresh(3); s = w.cls['tm_courtesy'](X.Obj('fx', 'effect')); s.p_playerref = w.player; s.p_creak = w.form('TM_SndCreak') or X.Obj('s', 'Sound'); a = w.make(X.Obj('draugr', 'Npc'), w.away_spot, actor=True); a.cell = w.barrow; s.form.scripts['tm_courtesy'] = s
    for i in range(9): a.foe = w.player; s.m_oneffectstart(a, w.player); w.run(3); ok(a.foe is None, 'still fighting'); s.m_oneffectfinish(a, w.player)
    a.base.rec['Configuration'] = dict(Flags='Unique'); a.foe = w.player; s.m_oneffectstart(a, w.player); ok(a.foe is w.player, 'a named one was talked round'); clean(w)
def real_hands():
    w = fresh(3); w.vrmods = ('HIGGS', 'PLANCK'); m = w.main; m.p_hands.m_begin(); p = w.player; X0 = (m.p_candlex[3], m.p_candley[3], m.p_candlez[3]); p.x, p.y = X0[0] + 60, X0[1]; far = (X0[0] + 60, X0[1], 90.); w.hands = [far, far]; w.run(2); ok(m.p_candles[3].p_lit, 'went out by itself'); w.hands = [X0, far]; w.run(1.2); ok(not m.p_candles[3].p_lit, 'pinching does nothing'); w.run(1.5); w.hands = [far, far]; w.run(2)
    p.worn.add(w.form('TM_WardensCandle')); w.hands = [far, (X0[0], X0[1], X0[2] - m.p_hands.p_tiphigh)]; w.run(1.2); ok(m.p_candles[3].p_lit, 'the flame does not catch'); a = (p.x, p.y); w.run(4); ok((p.x, p.y) != a, 'no candle-walk by hand')
    w.main.p_things.m_puthome(0); s = w.night.p_sockets[1]; o = w.make(w.main.p_things.p_items[0], s); o.x, o.y, o.z = s.x + 5, s.y - 5, s.z + 60; s.p_part >= 0 and s.m_clear(); w.main.p_hands.m_onobjectdropped(o, False); w.run(1); ok(s.p_part == 0, 'a part let go of over a socket does not seat'); clean(w)
def other_mods_cannot_dress_our_people():
    w = fresh(3); n = w.night; hammer = w.make(X.Obj('fk:x1', 'Weapon'), w.away_spot).base; robe = X.Obj('fk:x2', 'Armor'); perk = X.Obj('fk:x3', 'Potion')
    for s in n.p_staff:
        a = s.form.ref; a.items.update({hammer: 2, robe: 1, perk: 1}); before = {k for k in a.items if k.kind == 'Weapon'} - {hammer}
        s.v_hostile = False; s.m_arm(); ok(hammer not in a.items and robe not in a.items and perk in a.items, f'{s.form.name} kept {a.items}'); ok({k for k in a.items if k.kind == 'Weapon'} == before, f'{s.form.name} lost their own')
    w = fresh(0); n = w.night; w.press('TM_BellRef'); a = None
    for i in range(200):
        w.tick(.2)
        for r in n.p_raiders:
            if r.v_me and not r.v_searched: a = r.v_me; a.items[hammer] = 1
    ok(a and hammer not in a.items and any(k.kind == 'Weapon' for k in a.items), f'raider has {a and a.items}'); clean(w)
def twice_at_once():
    "A load can send a second thread through the shelf while the first is still putting something away. In both orders nothing trips, and there is one of each afterwards."
    for i in (0, 3, 6):
        for how in ('m_remove', 'm_puthome'):
            w = fresh(3); T = w.main.p_things; T.m_puthome(i); o = T.v_refs[i]; plain = o.m_disablenowait; f = T.p_items[i]
            def slow(fade=False): del o.m_disablenowait; plain(fade); getattr(T, how)(i)
            o.m_disablenowait = slow; T.m_spend(i) if how == 'm_remove' else T.m_remove(i); w.run(1); clean(w); ok(o.deleted, 'the old one still lies there'); T.m_stock(5); w.run(1)
            n = sum(q.base is f and q.on and not q.deleted for q in w.o.values() if q.kind == 'ref') + w.player.items.get(f, 0) + sum(s.p_part == i for s in w.night.p_sockets); ok(n == 1 or i == 6 and how == 'm_remove' and n == 0, f'{n} of thing {i} after {how}')  # the sixth is used up when it is spent: it has gone into the bait; clean(w)
def without_real_hands():
    w = fresh(3); w.main.p_hands.m_begin(); ok(not w.main.p_hands.p_hashiggs, 'sees things'); w.player.x, w.player.y = w.main.p_candlex[3], w.main.p_candley[3]; w.run(5); ok(w.main.p_candles[3].p_lit, 'ghost fingers'); clean(w)
def the_debug_power():
    for b in range(9):
        w = fresh(1); s = w.cls['tm_debug'](X.Obj('fx', 'effect')); s.p_main, s.p_night, s.p_menu = w.main, w.night, w.form('TM_DebugMenu'); w.answer = lambda m: b if m.name == 'TM_DebugMenu' else 0; s.m_oneffectstart(w.player, w.player); w.run(30)
        if b == 1: ok(w.night.p_phase == 2, 'no night'); w.answer = lambda m: 5; s.m_oneffectstart(w.player, w.player); w.run(150); ok(w.night.p_phase in (0, 7) and w.main.p_stage == 60, f'not won: {w.night.p_phase} {w.main.p_stage}')
        clean(w)
def one_is_a_number():
    w = fresh(3); [w.press(f'TM_C{n}_Lit') or w.run(1) for n in range(1, 8)]; ok(w.main.p_count == 1, f'{w.main.p_count} left'); ok(w.main.p_breaths[2].form.on and not w.main.p_breaths[0].form.on, 'no breathing at one'); clean(w)
def every_mix_of_candles():
    w = fresh(3); n = w.night; m = w.main; w.player.x, w.player.y = -870, 1100
    for bits in list(range(1, 128)): m.m_allcandles(bits); [s.m_candle(m.m_candlelit(s.p_candlenumber)) for s in n.p_staff]; w.run(28); bad = [(i, s.p_mode) for i, s in enumerate(n.p_staff) if i and s.p_mode not in ((0, 7) if m.m_candlelit(s.p_candlenumber) else (3,))]; ok(not bad, f'candles {bits:07b}: {bad}')
    clean(w)
def his_lordship_keeps_his_distance():
    for x, y in ((0, 4000), (0, 3600), (300, 3900), (-300, 4200), (0, 3000)):
        w = fresh(4); n = w.night; n.p_wave = 4; n.p_phase = 2; n.m_startlastdark(); n.m_tick(.5); w.player.x, w.player.y = x, y; near = 1e9
        for i in range(400):
            w.tick(.2); l = n.p_lord.form.ref
            if l.on and near > 1e8: near = l.m_getdistance(w.player)
            if n.p_phase == 6: break
        ok(near >= 560, f'he gets up {near:.0f} units away (8 m is 560)'); ok(n.p_phase == 6, f'he never sets off ({n.p_phase})'); clean(w)
def the_walk(a):
    seed, skill, level = a; w = fresh(4, seed=seed, level=level); n = w.night; n.p_wave = 4; n.p_phase = 2; w.main.m_allcandles(0); n.m_startlastdark(); n.m_tick(.5); w.player.x, w.player.y = 0, 1800; b = Bot(w, skill, 'sneaky', True, seed); t0 = w.t
    while n.p_phase in (4, 5, 6) and w.t - t0 < 1500: w.tick(.2); b.tick(.2)
    clean(w); return n.p_phase == 0 and w.main.p_stage == 90, w.t - t0, w.main.p_tries
def the_walk_can_be_won():
    R = [the_walk((s, k, lv)) for s in range(8) for k in (.2, .6, 1.) for lv in (1, 20)]; ok(all(r[0] for r in R), f'{sum(not r[0] for r in R)} of {len(R)} never ended'); return f'{len(R)} walks, {min(r[1] for r in R):.0f} to {max(r[1] for r in R):.0f} s, middle {sorted(r[1] for r in R)[len(R) // 2]:.0f} s'
def the_walk_ends_even_if_you_do_nothing():
    w = fresh(4); n = w.night; n.p_wave = 4; n.p_phase = 2; w.main.m_allcandles(0); n.m_startlastdark(); n.m_tick(.5); w.player.x, w.player.y = -480, 1000; w.run(1900, .2); ok(n.p_phase == 0, f'phase {n.p_phase} mode {n.p_lord.p_mode} after half an hour'); clean(w)
def every_state_times_out():
    for wave in range(14):
        w = fresh(3, seed=wave); w.main.p_stage = 100; w.player.x, w.player.y = 0., 1000.; w.player.ghost = True; w.night.m_begin(wave); t0 = w.t
        while w.night.p_phase not in (0, 9) and w.t - t0 < 2800: w.tick(.2); w.player.ghost = True; w.player.hp = w.player.maxhp
        ok(w.night.p_phase in (0, 9), f'wave {wave} is still in phase {w.night.p_phase} after {w.t - t0:.0f} s'); clean(w)
def the_quiet_way_through_the_third_night():
    n = 0
    for s in range(30):
        w = fresh(2, seed=s); w.main.m_allcandles(127); w.run(1); w.player.x, w.player.y = -760., 780.; w.press('TM_BellRef'); t0 = w.t
        while w.t - t0 < 600 and not (w.t - t0 > 8 and w.night.p_phase == 0): w.tick(.2)
        n += bool(w.night.p_blessed and w.main.p_stage == 80); clean(w)
    ok(n >= 28, f'only {n} of 30'); return f'{n} of 30 by leaving every candle lit and keeping out of sight'
def the_third_night_by_nerve():
    R = [play.night(s, 2, .8, 'sneaky', False) for s in range(40)]; n = sum(r['won'] and r['kp'] == 0 and r['fled'] >= 4 and not r['blessed'] for r in R); ok(n >= 8, f'only {n} of 40'); return f'{n} of 40 by frightening them off, without lifting a hand'
def the_third_night_the_hard_way():
    R = [play.night(s, 2, .7, 'fighter', True) for s in range(40)]; n = sum(r['won'] and r['kp'] + r['ks'] + r['kt'] > 0 for r in R); ok(n >= 10, f'only {n} of 40'); return f'{n} of 40 by force'
def the_first_night_three_ways():
    a = sum(play.night(s, 0, .7, 'sneaky', False, parts=False)['won'] for s in range(20)); b = sum(play.night(s, 0, .7, 'fighter', True)['won'] for s in range(20)); c = 0
    for s in range(20):
        w = fresh(0, seed=s); w.night.p_sockets[s % 5].m_setpart(0, True); [w.night.p_sockets[k].m_setpart(q, True) for q, k in ((1, (s + 1) % 5),)] if s % 2 else None; [w.press(f'TM_C{q}_Lit') for q in (2, 5)]; w.player.x, w.player.y = -760., 780.; w.press('TM_BellRef'); t0 = w.t
        while w.t - t0 < 600 and not (w.t - t0 > 8 and w.night.p_phase in (0, 4)): w.tick(.2)
        c += w.main.p_stage == 50
    ok(a >= 14 and b >= 12 and c >= 5, f'dark {a}, force {b}, prepared and hidden {c}, of 20'); return f'dark {a}, force {b}, traps and two dark candles from hiding {c}, of 20 each'
def the_same_night_every_time():
    def path(s):
        w = fresh(0, seed=5); w.rng.seed(5); w.player.x, w.player.y = -760., 780.; w.night.m_begin(0); L = []
        for i in range(300): w.tick(.2); L.append(tuple((r.p_kind, r.p_way, round(r.p_x), round(r.p_y)) for r in w.night.p_raiders if r.p_mode))
        return L
    ok(path(1) == path(2), 'they came another way')
def the_picnic_never_starts_while_watched():
    w = fresh(1); w.main.p_stage = 60; w.main.p_stage = 50; e = w.main.p_extras; w.player.x, w.player.y = e.p_dicespot.x, e.p_dicespot.y - 300; w.run(90); ok(w.night.p_staff[2].p_mode == 0, 'they sat down in front of you'); w.player.x, w.player.y = 0., 300.; w.run(60); ok(w.night.p_staff[2].p_mode == 7, 'they never play'); w.press('TM_BellRef') ; w.run(20); ok(w.night.p_staff[2].p_mode in (0, 4), 'still playing through a raid'); clean(w)
CHECKS = [f for n, f in list(globals().items()) if callable(f) and getattr(f, '__module__', '') in (__name__, 'safety') and n not in ('ok', 'fresh', 'clean', 'the_walk', 'go')]
def go(f):
    t = time.time()
    try: r = f(); return f.__name__, True, r or '', time.time() - t
    except Exception as e: return f.__name__, False, (str(e) or repr(e))[:600] + ('' if isinstance(e, AssertionError) else traceback.format_exc()[-500:]), time.time() - t
def everything():
    with mp.get_context('fork').Pool() as p: return p.map(go, CHECKS, chunksize=1)
if __name__ == '__main__':
    sys.modules.setdefault('odds', sys.modules['__main__'])   # safety.py asks for it by its name
    pick = sys.argv[1:]; R = [go(f) for f in CHECKS if f.__name__ in pick] if pick else everything()
    for n, good, t, s in R: print('ok  ' if good else 'FAIL', n.replace('_', ' '), '-' if t else '', t, f'({s:.0f}s)')
