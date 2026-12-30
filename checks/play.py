"""Plays nights with a stand-in player and counts. Usage: play.py [tries per case]"""
import json, multiprocessing as mp, os, sys, time
import world as X
from bot import Bot
START = (-150, 1050); STAGE = {0: 40, 1: 50, 2: 70, 3: 80, 4: 85}; PARTS = {0: 1, 1: 3, 2: 4, 3: 5, 4: 5}

def ready(w, wave):  # as if the story had got this far
    m = w.main; w.player.items[w.form('TM_WardensCandle')] = 1; w.player.x, w.player.y = 100, 300; m.m_enter(); w.run(.3); m.p_stage = STAGE[wave]; w.o['TM_MainQuest'].stage = STAGE[wave]; m.p_goal = 45; m.m_allcandles(127); [k.m_restore(True) for k in w.night.p_staff]; m.p_things.m_stock(m.m_partsfor()); w.run(3)
def set_parts(w, b, n):
    order = [0, 1, 2, 3, 4]; socks = b.r.sample(range(5), n)
    for p, s in zip(order, socks): w.main.p_things.m_spend(p); w.night.p_sockets[s].m_setpart(p, True)
def night(seed, wave, skill, style, fights=True, hook=1, parts=True, dt=.2, level=15, prepare=None, **kw):
    w = X.World(seed, level=level, **kw); ready(w, wave); w.main.p_hook = hook; b = Bot(w, skill, style, fights, seed)
    if parts: set_parts(w, b, min(PARTS[wave], w.main.m_partsfor()))
    if wave == 1 and seed % 2 and parts: w.main.m_setbait()
    w.player.x, w.player.y = START; w.run(1)
    if wave == 4: w.night.p_phase = 9; w.night.m_begin(4)
    else: w.press('TM_BellRef')
    t0 = w.t; lord = None; tries = w.main.p_tries
    while w.t - t0 < 1500:
        w.tick(dt); b.tick(dt)
        if w.fell: break
        if w.night.p_phase == 6 and lord is None: lord = w.t
        if w.main.p_tries > tries and w.night.p_phase in (0, 9): break
        if w.night.p_phase == 6 and w.main.p_tries > tries: break
        if w.t - t0 > 8 and (w.night.p_phase == 0 or (wave == 3 and w.night.p_phase == 9)): break
    n = w.night; lost = w.fell or w.main.p_tries > tries
    if wave == 4 and not lost: lost = w.main.p_stage < 90
    r = dict(seed=seed, wave=wave, won=not lost, why=9 if w.fell else w.main.p_whylost if lost else 0, t=round(w.t - t0), pinches=n.p_pinches, seen=n.p_timesseen, fled=n.p_fleds, kp=n.p_killsplayer, ks=n.p_killsstaff, kt=n.p_killstrap, traps=n.p_trapcount, bait=n.p_baittaken, lid=n.p_lidpeak, lord=round((lord or 0) - t0) if lord else 0, blessed=n.p_blessed, errors=w.errors, cover=0)
    return r
def one(a): return night(**a)
def many(jobs, n=None):
    with mp.get_context('fork').Pool(n or os.cpu_count()) as p: return p.map(one, jobs, chunksize=2)
def show(tag, R):
    n = len(R); av = lambda k: sum(r[k] for r in R) / n; why = {k: sum(r['why'] == k for r in R) for k in (1, 2, 3, 9)}
    print(f"{tag:26s} won {100 * av('won'):3.0f}%  {av('t'):4.0f}s  pinch {av('pinches'):.1f} seen {av('seen'):.1f} fled {av('fled'):.1f} down: you {av('kp'):.1f} staff {av('ks'):.1f} traps {av('kt'):.1f} fired {av('traps'):.1f} lid {av('lid'):.0f} lost by lid/none/hurt/dead {why[1]}/{why[2]}/{why[3]}/{why[9]} lord@{av('lord'):.0f} errors {sum(len(r['errors']) for r in R)}")
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 12; t = time.time(); cases = []
    for wave in range(5):
        for tag, k in [x for x in (('average', dict(skill=.5, style='sneaky')), ('clumsy', dict(skill=.1, style='sneaky')), ('good', dict(skill=.95, style='sneaky')), ('never fights', dict(skill=.6, style='sneaky', fights=False)), ('only fights', dict(skill=.5, style='fighter')), ('does nothing', dict(skill=.5, style='idle', fights=False))) if len(sys.argv) < 3 or x[0] in sys.argv[2].split(',')]: cases.append((f'wave {wave} {tag}', [dict(seed=i, wave=wave, **k) for i in range(n)]))
    R = many([j for _, js in cases for j in js]); i = 0; errs = {}
    for tag, js in cases: r = R[i:i + len(js)]; i += len(js); show(tag, r); [errs.setdefault(e[1:], e[0]) for x in r for e in x['errors']]
    print(round(time.time() - t), 'seconds'); [print(e) for e in list(errs.items())[:20]]
