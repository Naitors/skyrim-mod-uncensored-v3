"""The new nights, played by the same stand-in player as the old ones, with and without somebody in the house helping.
Usage: nights.py [tries per case]"""
import multiprocessing as mp, os, random, sys, time
import world as X, house, play
from bot import Bot
NAMES = {14: 'Collectors', 15: 'Bailiffs', 16: 'Vigil'}; HOME = {14: 2, 15: 3, 16: 6}; USES = {14: 2, 15: 3, 16: 3}
def ask(w, r, who):
    H = w.o['TM_HomeQuest'].sc('tm_home'); n = H.p_nights
    if who == 0: n.p_ribbonon = r.randrange(1, 7)
    if who == 1: n.p_bellasked = True
    if who == 2: n.p_thumb = r.choice((1, 2, 2, 3, 4))   # she tells him: one they pass early
    if who == 3: parts = [s.p_part for s in list(w.night.p_sockets)[:3] if s.p_part >= 0] or [s.p_part for s in w.night.p_sockets if s.p_part >= 0]; n.p_mark = r.choice(parts) if parts else -1
    if who == 4: H.p_redleft = True
    if who == 5: H.p_lidoffwell = True
    if who == 6: n.p_latchup = True
    if who == 7: n.p_post = r.randrange(4)
def night(seed, wave, skill, style='sneaky', helps=None, fights=True, hook=1, dt=.2, parts=True, level=30, quiet=False, limit=1500, tune=None):
    r = random.Random(seed * 7 + wave); w = house.new(seed, level=level); s = house.Life(w, seed); s.open(); H = s.H; m = w.main; m.p_hook = hook
    here = r.sample(range(6), HOME[wave]) if wave < 16 else list(range(6))
    for i in here: H.p_room[i] = 2; s.me(i).m_arrive(); s.me(i).p_hailed = True
    [w.o[f'TM_{q}Quest'].sc(f'tm_{q.lower()}').m_now() for q in ('Lady', 'Guard')]  # the two who were there before any of them
    for i in (6, 7): s.me(i).p_hailed = True
    here += [6, 7]; H.p_opened = len(here) - 2; H.m_dress(); w.run(1); b = Bot(w, skill, style, fights, seed); m.m_allcandles(127); [k.m_restore(True) for k in w.night.p_staff]; w.run(1.)
    s.p.x, s.p.y = -480., 1000.; m.p_things.m_stock(m.m_partsfor())
    if parts: play.set_parts(w, b, min(5, m.m_partsfor()))
    k = USES[wave] if helps is None else helps; asked = r.sample(here, min(k, len(here))); [ask(w, r, i) for i in asked]
    if tune: tune(H.p_nights, wave)
    H.p_nights.p_next = wave; m.p_veraout = m.p_vesnaout = True; m.p_extras.p_nightskept = 3; s.p.x, s.p.y = play.START; w.run(1); w.press('TM_BellRef'); t0 = w.t; n = w.night; tries = m.p_tries; lost = False; got = None
    if quiet: s.p.x, s.p.y = -940., 780.   # touch nothing, keep out of sight, and let her look
    while w.t - t0 < limit:
        w.tick(dt)
        if not quiet: b.tick(dt)
        else: s.p.x, s.p.y = -940., 780.
        if n.p_wave == wave: got = wave
        if w.fell: lost = True; break
        if m.p_tries > tries: lost = True; break
        if w.t - t0 > 10 and n.p_phase in (0, 9): break
    N = H.p_nights; res = dict(seed=seed, wave=wave, won=not lost and w.t - t0 < limit, stuck=w.t - t0 >= limit, came=got == wave, t=round(w.t - t0), asked=sorted(asked), helped=[i for i in range(8) if N.p_helped >> i & 1], blessed=n.p_blessed, why=m.p_whylost if lost else 0, pinches=n.p_pinches, fled=n.p_fleds, kp=n.p_killsplayer, ks=n.p_killsstaff, traps=n.p_trapcount, took=N.p_tookone, errors=w.errors[:3] + [t for t in w.traces if t[2]][:3])
    if not lost: w.run(9); res['after'] = (N.p_ribbonon, N.p_bellasked, N.p_thumb, N.p_mark, H.p_redleft, H.p_lidoffwell, N.p_latchup, N.p_post)
    return res
def one(k): return night(**k)
def many(J):
    with mp.get_context('fork').Pool() as p: return p.map(one, J, chunksize=2)
CASES = (('average, with help', dict(skill=.5)), ('average, no help', dict(skill=.5, helps=0)), ('clever, no help', dict(skill=.95, helps=0)), ('careless, all help', dict(skill=.1, helps=8)), ('never fights', dict(skill=.6, fights=False)))
def the_ribbon():
    "Whoever wears it goes down once, gets up once, and stays down the second time. Nobody else gets up at all."
    good = 0
    for seed in range(12):
        w = house.new(seed, level=30); s = house.Life(w, seed); s.open(); H = s.H; m = w.main; H.p_room[0] = 2; s.me(0).m_arrive(); s.me(0).p_hailed = True; H.p_opened = 1; H.m_dress(); m.m_allcandles(127); [k.m_restore(True) for k in w.night.p_staff]; w.run(1.)
        who = 1 + seed % 6; asked = seed % 3 != 2; H.p_nights.p_ribbonon = who if asked else -1; H.p_nights.p_next = 14; s.p.x, s.p.y = -940., 780.; s.p.ghost = True; w.press('TM_BellRef'); n = w.night
        while n.p_phase != 2: w.tick(.2)
        w.run(3); st = n.p_staff[who]; [m.p_candles[k].m_setlit(False, 0) for k in range(7) if m.p_candles[k].p_lit and k != 6]; w.run(5); a = st.m_getactorreference().form
        if st.p_mode not in (2, 3, 5): continue
        a.hurt(99999., None); w.run(2); down = st.p_mode; t = w.t
        while w.t - t < 30 and n.p_phase == 2 and st.p_mode == down: w.tick(.2)
        up = st.p_mode != down; took = w.t - t
        if n.p_phase != 2: continue
        assert up == asked, f'seed {seed}: staff {who} was {"" if asked else "not "}asked for and {"got up" if up else "stayed down"}'
        if asked: assert 16 < took < 25, f'after {took:.0f} s'; good += 1
        if up:
            w.run(3); a = st.m_getactorreference().form; a.hurt(99999., None); w.run(2); d = st.p_mode; w.run(28); assert n.p_phase != 2 or st.p_mode == d, 'got up twice'
    return good
def idle(wave):
    "He does nothing at all and can't be hurt: does it still end, and does the morning come?"
    w = house.new(wave, level=30); s = house.Life(w, wave); s.open(); w.main.m_allcandles(127); s.H.p_nights.p_next = wave; s.p.x, s.p.y = -940., 780.; w.press('TM_BellRef'); t0 = w.t; seen = 0
    while w.t - t0 < 2400:
        w.tick(.2); s.p.ghost = True; s.p.hp = s.p.maxhp; seen |= w.night.p_wave == wave
        if w.t - t0 > 10 and w.night.p_phase in (0, 9): break
    return wave, seen and w.night.p_phase == 0, w.t - t0, w.errors[:2]
def report(n=100):
    import json
    bad = []; want = json.load(open('data/house.json'))['wins']; J = [dict(seed=i, wave=w, skill=.5) for w in NAMES for i in range(n)]; k = max(24, n // 4)
    J += [dict(seed=1000 + i, wave=w, skill=.95, helps=0) for w in NAMES for i in range(k)] + [dict(seed=2000 + i, wave=16, skill=.1, helps=8) for i in range(k)] + [dict(seed=3000 + i, wave=w, skill=.6, fights=False, helps=8) for w in NAMES for i in range(k)] + [dict(seed=4000 + i, wave=16, skill=.6, helps=0, parts=False, quiet=True) for i in range(k)]
    R = many(J); first = {}
    for i, w in enumerate(NAMES):
        Q = R[i * n:i * n + n]; first[w] = sum(r['won'] for r in Q) / n
        if abs(first[w] - want[NAMES[w]]) > .09: bad.append(f'{NAMES[w]}: {first[w]:.0%} won at the first try, wanted {want[NAMES[w]]:.0%}')
        c = sum(r['won'] for r in R[3 * n + i * k:3 * n + i * k + k]) / k
        if c < .4: bad.append(f'{NAMES[w]}: a clever player alone wins only {c:.0%}')
    c = sum(r['won'] for r in R[3 * n + 3 * k:3 * n + 4 * k]) / k; q = sum(bool(r['blessed']) and r['won'] and not r['kp'] + r['ks'] for r in R[-k:])
    if c > .6: bad.append(f'a careless player with every help wins the last of them {c:.0%} of the time')
    if q < k * .9: bad.append(f'the bloodless way works {q} times in {k}')
    bad += [f"seed {r['seed']} wave {r['wave']}: {w}" for r in R for w in (['never ends'] if r['stuck'] else []) + ([] if r['came'] else ['somebody else came']) + ([f"{set(r['helped']) - set(r['asked'])} helped without being asked"] if set(r['helped']) - set(r['asked']) else []) + r['errors'] + ([f"favours left over in the morning: {r['after']}"] if r.get('after') and any(r['after'][j] not in (0, -1, False) for j in range(8)) else [])][:12]
    with mp.get_context('fork').Pool() as p: bad += [f'nobody does anything on night {a}: after {t:.0f} s {e or "still going"}' for a, good, t, e in p.map(idle, range(14, 20)) if not good or e]
    ups = the_ribbon()
    if ups < 3: bad.append(f'the ribbon was seen to work only {ups} times')
    given = [sum(i in r['helped'] for r in R) for i in range(8)]
    if min(given[1:]) == 0: bad.append(f'a help that never comes: {given}')
    return bad, f"{len(R)} new nights, none stuck; first-try wins " + ', '.join(f'{NAMES[w].lower()} {first[w]:.0%}' for w in NAMES) + f'; bloodless way {q} of {k}; a careless player with every help {c:.0%}; helps given {given[1:]}, none unasked, and the ribbon {ups} times when somebody was made to fall'
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 24; t = time.time(); J = [(w, c, dict(seed=i, wave=w, **k)) for w in NAMES for c, k in CASES for i in range(n)]; R = many([j for *_, j in J]); C = {}
    for (w, c, _), r in zip(J, R): C.setdefault((w, c), []).append(r)
    for (w, c), Q in C.items():
        a = lambda k: sum(r[k] for r in Q) / len(Q); print(f"{NAMES[w]:11s}{c:20s} won {a('won'):4.0%} {a('t'):4.0f}s stuck {sum(r['stuck'] for r in Q)} other {sum(not r['came'] for r in Q)} blessed {sum(bool(r['blessed']) for r in Q)} pinch {a('pinches'):.1f} fled {a('fled'):.1f} down: you {a('kp'):.1f} staff {a('ks'):.1f} traps {a('traps'):.1f} helped/asked {sum(len(r['helped']) for r in Q) / len(Q):.1f}/{sum(len(r['asked']) for r in Q) / len(Q):.1f} why {[sum(r['why'] == q for r in Q) for q in (1, 2, 3)]} err {sum(bool(r['errors']) for r in Q)}")
    e = [r for r in R if r['errors']]; e and print(e[0]['seed'], e[0]['wave'], e[0]['errors'][:2]); H = {}
    for r in R:
        for i in r['asked']: H.setdefault((r['wave'], i), []).append(i in r['helped'])
    print('help given when asked:', {f'{NAMES[w][:3]}{i}': f'{sum(v) / len(v):.0%}' for (w, i), v in sorted(H.items())}); print(round(time.time() - t), 's')
