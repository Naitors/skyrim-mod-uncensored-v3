"""A stand-in for somebody playing the mod: imperfect, a bit slow, with a plan that is only roughly right.
`skill` 0 is a stranger on a bad evening, .5 an ordinary first try, 1 somebody who has done this before."""
import math, random
import world as X
from world import FLOOR
CX = [None]; CY = [None]

class Bot:
    def __init__(b, w, skill=.5, style='sneaky', fights=True, seed=0):
        b.w = w; b.p = w.player; b.skill = skill; b.style = style; b.fights = fights; b.r = random.Random(seed * 7919 + 13); b.next = 0.; b.goal = None; b.do = None; b.busy = 0.; b.speed = 110.; b.target = None; b.x = [0] + list(w.main.p_candlex); b.y = [0] + list(w.main.p_candley); b.st = {n: w.o[f'TM_C{n}_Stand'] for n in range(1, 9)}; b.swing = 0.; b.first = b.r.choice((1, 2, 2, 4)); b.used = set(); b.wait = 0.; b.did = []; b.lastkeep = 7
    def raiders(b): return [r for r in b.w.night.p_raiders if r.p_mode in (1, 2, 3, 6)]
    def near(b, n, reach=640): return [r for r in b.raiders() if abs(r.p_x - b.x[n]) < reach and abs(r.p_y - b.y[n]) < reach]
    def lit(b, n): return b.w.main.p_candles[n - 1].p_lit
    def go(b, x, y, fast=False): b.goal = (x, y); b.speed = 300. if fast else 120.; b.w.sneak = not fast
    def tick(b, dt):
        w, p = b.w, b.p
        if p.cell is not w.barrow or w.main.p_walk.p_moving: return
        if b.busy > 0:
            b.busy -= dt
            if b.busy <= 0 and b.do: f, b.do = b.do, None; f()
            return
        if b.target is not None: b.fight(dt); return
        if b.goal:
            d = math.hypot(b.goal[0] - p.x, b.goal[1] - p.y)
            if d > 22: p.x, p.y = FLOOR.step(p.x, p.y, *b.goal, b.speed * dt)
            else: b.goal = None
        if w.t >= b.next: b.next = w.t + b.r.uniform(.35, 1.6 - b.skill); b.think()
    def fight(b, dt):
        w, p, t = b.w, b.p, b.target
        if t.dead or not t.on or t.m_getdistance(p) > 1500 or p.hp < p.maxhp * (.45 - .2 * b.skill) or t.ghost: b.target = None; b.did.append('broke off'); b.retreat(); return
        d = t.m_getdistance(p); w.sneak = False
        if d > 115: p.x, p.y = FLOOR.step(p.x, p.y, t.x, t.y, 300 * dt)
        else:
            b.swing -= dt
            if b.swing <= 0: b.swing = b.r.uniform(.7, 1.2); t.hurt(13. * (.7 + .6 * b.skill) * p.might * w.pdps * (b.r.random() < .8), p); (t.foe is None) and not t.ghost and w.hostile(t, p) and setattr(t, 'foe', p)
    def retreat(b):
        far = [(FLOOR.dist(b.p.x, b.p.y, b.x[n], b.y[n]) + 900 * len(b.near(n, 800)) + 500 * b.lit(n) * b.skill, n) for n in range(1, 8)]; n = min(far)[1]; s = b.st[n]; b.go(s.x, s.y, True)
    def reach(b, n): s = b.st[n]; return math.hypot(s.x - b.p.x, s.y - b.p.y) < 60
    def pinch(b, n):
        def f():
            if b.lit(n): b.w.press(f'TM_C{n}_Lit'); b.did.append(f'pinch {n}'); b.used.add(n); b.wait = 0
        b.do = f; b.busy = b.r.uniform(.6, 1.6)
    def think(b):
        w, m, nt = b.w, b.w.main, b.w.night; ph = nt.p_phase
        if ph == 6: b.lord(); return
        if ph == 7: return
        if ph == 8: b.keep(); return
        if ph != 2 and ph != 1: return
        R = b.raiders()
        if not R:
            if ph == 1 and not b.goal: s = b.st[b.first]; b.go(s.x, s.y, True)
            return
        me = [a for a in w.people if a.foe is b.p]; lead = max(r.p_y for r in R)
        if b.fights and (me or b.style == 'fighter') and b.p.hp > b.p.maxhp * .55:
            c = sorted(me or [r.form.ref for r in R if r.form.ref.on], key=lambda a: a.m_getdistance(b.p)); b.target = c[0]; b.did.append('fight'); return
        if me and not b.goal: b.retreat(); return
        lid = [r for r in R if r.p_mode == 3]
        if lid and b.fights and b.r.random() < .35 + .5 * b.skill: b.target = lid[0].form.ref; b.did.append('defend lid'); return
        if b.style == 'fighter' or b.style == 'idle': return
        # the plan: be at a candle before they are, wait, and take it away from them when they are close
        lits = [n for n in range(1, 8) if b.lit(n)]
        if len(lits) <= (1 if b.r.random() < .5 + .5 * b.skill else 2): return b.lurk(lead)
        best = None
        for n in lits:
            here = len(b.near(n)); soon = len([r for r in R if b.y[n] - 1500 < r.p_y < b.y[n] - 100]); way = math.hypot(b.st[n].x - b.p.x, b.st[n].y - b.p.y)
            v = 3.0 * here + 1.2 * soon - way / 700. + b.r.gauss(0, 1.6 * (1 - b.skill)) - (2.5 if here and not b.reach(n) and b.skill > .4 else 0)
            if best is None or v > best[0]: best = (v, n)
        n = best[1]
        if b.reach(n):
            here = b.near(n, b.r.uniform(420, 760)); b.wait += 1
            if here or (b.wait > 26 and b.r.random() < .3): b.pinch(n)
        else: s = b.st[n]; b.go(s.x, s.y, not b.near(n, 900) or b.r.random() > b.skill)
    def lurk(b, lead):
        if not b.goal and b.r.random() < .3: b.retreat()
    def light(b, n):
        def f():
            if not b.lit(n): b.w.press(f'TM_C{n}_Dark'); b.did.append(f'light {n}')
        b.do = f; b.busy = b.r.uniform(.7, 1.8)
    def keep(b):
        out = [n for n in range(1, 8) if not b.lit(n)]
        if out and not b.goal:
            n = min(out, key=lambda n: FLOOR.dist(b.p.x, b.p.y, b.x[n], b.y[n]))
            if b.reach(n): b.light(n)
            else: s = b.st[n]; b.go(s.x, s.y, True)
    def lord(b):  # light them all, but the last one isn't his: find out
        w, l = b.w, b.w.night.p_lord; me = l.form.ref; d = me.m_getdistance(b.p)
        if l.p_mode in (5, 6, 7):
            if l.p_mode == 5 and not b.lit(7):
                if b.reach(7): b.light(7)
                else: s = b.st[7]; b.go(s.x, s.y)
            return
        out = [n for n in range(1, 8) if not b.lit(n)]
        if d < 330 and b.r.random() < .75 + .25 * b.skill:
            c = [n for n in range(1, 8) if math.hypot(b.st[n].x - me.x, b.st[n].y - me.y) > 700]; n = min(c, key=lambda n: FLOOR.dist(b.p.x, b.p.y, b.st[n].x, b.st[n].y) + b.r.uniform(0, 300)); s = b.st[n]; b.go(s.x, s.y, True); return
        if b.skill < .3 and b.r.random() < .5: want = out
        else: want = [n for n in out if n != 7] or []
        if not want: return
        n = min(want, key=lambda n: FLOOR.dist(b.p.x, b.p.y, b.st[n].x, b.st[n].y) - .55 * b.skill * FLOOR.dist(me.x, me.y, b.st[n].x, b.st[n].y) + b.r.uniform(0, 200))
        if b.reach(n): b.light(n)
        elif not b.goal or b.r.random() < .25: s = b.st[n]; b.go(s.x, s.y, True)
