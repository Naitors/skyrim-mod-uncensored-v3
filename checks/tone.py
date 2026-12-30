"""Haunted and beautiful (expansion-build.md, section 5): dark, with warm places in it; deep, aged colors; and warm where he sleeps, sits by the fire and eats."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT + '/tools', HERE]; os.chdir(ROOT)
import aged, castle as C, castle_view as CV, glow, layout as L, house_layout as HL
LIGHT = {'parch', 'wax', 'bread', 'coins', 'gold', 'cards0', 'cards1', 'map', 'snowbank', 'pearl', 'starch', 'linen', 'ice', 'icepane', 'crystal', 'frostpane'}  # what is allowed to be pale: bone, wax, snow, paper


def colors():
    from PIL import Image
    bad = []; n = 0; most = (0, ''); d = 'build/png'
    for f in sorted(os.listdir(d)):
        k = f[3:-4]
        if not f.startswith('tm_') or not f.endswith('.png') or k in aged.FRESH or k in aged.GLOWS or k.endswith(('_n', '_m', '_s')) or k.startswith(('worn', 'tint', 'f', 'sheet', 'lightsheet', 'face', 'hair')): continue
        im = np.asarray(Image.open(f'{d}/{f}').convert('RGB').resize((96, 96))).reshape(-1, 3) / 255.; h, s, v = aged._hsv(im); n += 1
        loud = float(((s > .62) & (v > .52)).mean()); m = float(v.mean())
        if loud > most[0]: most = (loud, k)
        if loud > .10 and k not in LIGHT: bad.append(f'{k} is loud: {loud:.0%} of it is strong and bright')
        if m > .52 and k not in LIGHT: bad.append(f'{k} is too light: {m:.2f}')
    return bad, f'{n} surfaces, the loudest is {most[1]} ({most[0]:.0%})'


def light(p, on, Ls): W = [(glow.at(p, l), l) for l in Ls if l['sw'] in on]; cold = sum(a for a, l in W if l['base'] in glow.COLD); return sum(a for a, _ in W) - cold, cold


def dark():
    bad = []; Ls = glow.lights(); say = []
    if sum(L.AMBIENT) > .92: bad.append(f'the dark is too light: {L.AMBIENT}')
    if max(L.FOG['near'] + L.FOG['far']) > 40: bad.append('the fog glows')
    r = L.REGIONS['H']; G = [np.array([x, y, 110.]) for x in np.arange(r[0] + 60, r[1], 70) for y in np.arange(r[2] + 60, r[3], 70)]
    for st in range(4):
        for night in (False, True):
            on = CV.state(st, night, rooms=range(6)); V = np.array([sum(light(p, on, Ls)) for p in G]); lo, hi = float((V < .15).mean()), float((V > 1.5).mean())
            if night: say.append(f'{lo:.0%}/{hi:.0%}')
            if night and lo < .18: bad.append(f'the hall has no dark in it after nightfall at stage {st}: only {lo:.0%}')
            if hi > (.34 if night else .65): bad.append(f'the hall is too bright at stage {st}, {"night" if night else "day"}: {hi:.0%} of it')
        on = CV.state(st, True, rooms=range(6)); ref = {q['id']: q for q in L.REFS if q['id']}
        safe = [(f'seat {i} at the long table', ref[f'TM_Seat{i}']['x'], ref[f'TM_Seat{i}']['y']) for i in range(6)] + [('the fireside', -2450., 1842.), ('the bed', ref['TM_BedSpot']['x'], ref['TM_BedSpot']['y'])]
        for n, x, y in safe:
            w, c = light(np.array([x, y, 90.]), on, Ls)
            if w < .45 or c > .4 * w: bad.append(f'{n} is not a warm place at stage {st}: {w:.2f} warm, {c:.2f} cold')
    return bad, 'the hall after dark, how much of it is dark and how much bright, stage by stage: ' + ', '.join(say)



OWN = {'LQ'}  # his own room is as warm as he likes it
def pools():
    "And so is every other room: pools, and real darkness between them. Small rooms with a fire in them may be a little lighter than the hall; a passage or a niche is not a room."
    bad = []; Ls = glow.lights(); say = []
    for n, r in C.HOUSE.items():
        if n == 'H' or n in OWN or (r[1] - r[0]) * (r[3] - r[2]) < 2e5: continue
        z = C.Z0.get(n, 0) + 110.; G = [np.array([x, y, z]) for x in np.arange(r[0] + 60, r[1] - 50, 40) for y in np.arange(r[2] + 60, r[3] - 50, 40)]
        for st in range(4):
            on = CV.state(st, True, rs=st); V = np.array([sum(light(p, on, Ls)) for p in G]); lo, hi = float((V < .15).mean()), float((V > 1.5).mean())
            if st == 2: say.append(f'{n} {lo:.0%}/{hi:.0%}')
            if lo < .15: bad.append(f'{n} has no dark in it after nightfall at stage {st}: only {lo:.0%}')
            if hi > .45: bad.append(f'{n} is too bright after nightfall at stage {st}: {hi:.0%} of it')
    return bad, 'the other rooms after dark: ' + ', '.join(say)


LUMA = np.array([.299, .587, .114]); LEAST = .05
LAMP = 'the lamp or fire by her must stay stronger than the daylight on her face (glow.py)'
SAME = {'KI': (1.2, 'the walls round its hearth are reached by three fires already (its own, that of the great hall and that of the bedchamber), so daylight only gets into the other half')} | {'LQ': (1.45, 'any stronger and the daylight, not the fire, makes the brightest spot on its walls'), 'FG': (1.5, LAMP)}  # rooms that can't get twice as bright by day, by how much they do, and why
def days():
    "As they are lived in, and as he finds them."
    a, s = _days(2); b, t = _days(0, 2.5); return a + b, 'the rooms by day against the night: ' + s + '; before anything is mended: ' + t
def _days(stage, most=2.4):
    "By day each room of the home is about twice as bright as after dark, seen from its corners and its door, and no room is glaring. Passages have no window and no lamp, and stay as they are."
    bad = []; m = {}; sc = {n: CV.scene(stage, n, rs=stage) for n in (True, False)}; say = []
    for n in (*CV.R_, 'BA'):
        k = n.lower()
        a = {q: np.array([(np.asarray(sc[q].view(*CV.VIEWS[v], w=96, h=60), float) / 255) @ LUMA for v in (('ba_in', 'ba_n', 'ba_s') if n == 'BA' else (f'{k}_in', f'{k}_ne', f'{k}_nw', f'{k}_se', f'{k}_sw'))]) for q in sc}; x = a[False].mean() / a[True].mean(); glare = float(((a[False] > .75) & (a[True] < .75)).mean()); say.append(f'{n} {x:.2f}'); least = SAME.get(n, (1.6,))[0]
        if not (0 if stage < 2 else least) <= x <= most: bad.append(f'stage {stage}: {n} is {x:.2f} times as bright by day as after dark, not twice')
        if glare > .03: bad.append(f'stage {stage}: {n} glares by day: {glare:.1%} of what is seen turns nearly white')
    return bad, ', '.join(say) + ('; ' + '; '.join(f'{n} no more, because {w}' for n, (_, w) in SAME.items()) if stage else '')
def _look(sc, O, D):  # what those rays bring back, the air between left out
    g = sc.game; sc.game = (g[0] * 0, g[1] * 0, 1e8, 2e8, 1, 0); fx, sc.scx = sc.scx, None; sc.px = .003; c, d = sc.shade(O, D); sc.game, sc.scx = g, fx; return np.clip(c, 0, 1) @ LUMA, d
def _spots():
    "Everywhere a foot can go, a step apart: the walking mesh, stairs and all."
    nav = json.load(open('build/navmesh.json')); out = []
    for k, v in nav.items():
        V = np.array(v['v'], float)
        for t in v['t']:
            a, b, c = V[t[:3]]; n = max(1, round(np.linalg.norm(np.cross(b - a, c - a)) / 2 / 90 ** 2)); g = np.random.default_rng(int(abs(a.sum()))); u = g.random((n, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); out += list(a + u[:, :1] * (b - a) + u[:, 1:] * (c - a))
    return np.array(out)
def _uses():
    "Everything he can press, sit on, sleep in or go through: where it is and which way it looks."
    out = {}
    for r in L.REFS:
        b = L.BASE.get(r['base'], {}); van = r['base'].split('/')[-1]
        if b.get('prop') == 'mouth': assert not r.get('hp'); continue  # a model with nothing in it (tools/props.py): it can't be seen or pressed, only the scripts open what hangs on it
        if r.get('hp') or r['base'].startswith('TM_Door') or b.get('kind') in ('CONT', 'DOOR', 'FURN', 'BOOK') or van in HL.VAN: out[r['id'] or f"{r['base']}@{r['x']:.0f},{r['y']:.0f}"] = r
    return out
def _feet(sc, below_, most=False):
    "How light the floor is, everywhere he can walk, averaged over a pace. A spot where fewer than four of nine looks find the floor (the edge of a step, a gap between two things) counts as light; most: how many of those there are, and whether what was seen of them is dark."
    P = _spots(); g = np.random.default_rng(3); R = L.REGIONS
    inside = lambda p: any(r[0] - 1 < p[0] < r[1] + 1 and r[2] - 1 < p[1] < r[3] + 1 and C.Z0.get(n, 0) - 40 < p[2] < C.Z0.get(n, 0) + r[4] for n, r in R.items() if (n in C.HOUSE) != below_)
    P = P[[inside(p) for p in P]]; k = 9; J = g.uniform(-34, 34, (len(P), k, 2)); O = np.repeat(P[:, None], k, 1).copy(); O[..., :2] += J; O[..., 2] += 64; l, d = _look(sc, O.reshape(-1, 3), np.tile([0., 0., -1.], (len(P) * k, 1))); l, d = l.reshape(-1, k), d.reshape(-1, k); ok = d < 200; v = np.where(ok, l, 0).sum(1) / np.maximum(ok.sum(1), 1); few = ok.sum(1) < 4; w = v.copy(); v[few] = 1; return (P, v, few & ((w < LEAST) & (ok.sum(1) > 0)), few) if most else (P, v)
HID = {'TM_HatStore': 'a box under the floor that only the scripts open'}  # things nobody can look at, by name, and why
READ = ('ar_tally_', 'ar_count_', 'svbell_board_', 'painting')  # boards that hang there and can only be read, and paintings: melted into the room, so nothing in the list of things stands for them
def _boards(on):
    import dress; out = {}
    for i in dress.ITEMS:
        if i['prop'][0] in READ and i['st'] in on:
            V = dress.mesh(i['prop']).all_tris().reshape(-1, 3); dress_boxes[str(i['prop'])] = V.min(0), V.max(0); out[f"{i['prop'][0]}@{i['x']:.0f},{i['y']:.0f}"] = dict(id=None, base='TM_S_', prop=str(i['prop']), x=i['x'], y=i['y'], z=i['z'], h=i['h'], scale=i['s'], wing=True, sw=i['st'], front=True)
    return out
def _murk(a):
    stage, below_ = a; sc = CV.scene(stage, True, barrow=True) if below_ else CV.scene(stage, True, rs=stage); bad = []; g = np.random.default_rng(3); P, v, thin, few = _feet(sc, below_, True); low = v < LEAST
    for i in np.flatnonzero(low):  # nine looks can all fall into the joints between the boards: where they say dark, four hundred decide
        O = np.tile(P[i], (400, 1)); O[:, :2] += np.random.default_rng(4).uniform(-34, 34, (400, 2)); O[:, 2] += 64; l, d = _look(sc, O, np.tile([0., 0., -1.], (400, 1))); v[i] = l[d < 200].mean()
    low = v < LEAST
    if low.any(): q = np.argsort(v)[:3]; bad.append(f'stage {stage}: {low.mean():.1%} of the floor {"below" if below_ else "in the home"} is murk, worst ' + ', '.join(f'{v[i]:.3f} at {P[i].round().astype(int).tolist()}' for i in q))
    if thin.any(): q = np.flatnonzero(thin)[:4]; bad.append(f'stage {stage}: {thin.sum()} narrow places {"below" if below_ else "in the home"} are murk where they can be seen at all: ' + ', '.join(str(P[i].round().astype(int).tolist()) for i in q))
    worst = [float(v.min())]; unseen = []; seen = 0; on = CV.below(stage) if below_ else CV.state(stage, True, rs=stage); things = _uses() | ({} if below_ else _boards(on))
    for n, r in things.items():
        if bool(r.get('wing')) == below_ or (r.get('wing') and (r.get('sw') or (r['id'] or '')[3:]) not in on): continue
        p = r.get('prop') or L.BASE.get(r['base'], {}).get('prop') or r['base'][5:]
        if p in dress_boxes: lo, hi = dress_boxes[p]
        elif (w := HL.VAN.get(r['base'].split('/')[-1])): lo, hi = np.array([-w[0], -w[1], 0.]), np.array([w[0], w[1], w[2]])
        elif 'InvisibleChairMarker' in r['base']: lo, hi = np.array([-26., -26, 0]), np.array([26., 26, 90])  # the marker of a seat: the chair that stands there
        else: unseen.append(n + ' (no size)'); continue
        h = math.radians(r['h']); f, s_ = np.array([math.sin(h), math.cos(h), 0]), np.array([math.cos(h), -math.sin(h), 0]); c = np.array([r['x'], r['y'], r['z']]) + (s_ * (lo[0] + hi[0]) / 2 + f * (lo[1] + hi[1]) / 2 + [0, 0, (lo[2] + hi[2]) / 2]) * r['scale']; best = 0
        for q in (f,) if r.get('front') else (f, -f, s_, -s_):  # from whichever side he can stand on. What hangs on a wall has only one: from any other, a look that goes through the wall would count
            e = c + q * (110 + np.abs(hi - lo)[:2].max() / 2); e[2] = max(r['z'], C.Z0.get('H', 0)) + 112 if abs(c[2] - 60) < 120 else c[2] + 30; e[2] = c[2] if r.get('front') else e[2]; T = c + g.uniform(-.42, .42, (30, 3)) @ np.diag(np.maximum(hi - lo, 4)) @ np.stack([s_, f, [0, 0, 1]]) * r['scale']; D = T - e; Q = np.linalg.norm(D, axis=1); l, d = _look(sc, np.tile(e, (30, 1)), D / Q[:, None]); hit = np.abs(d - Q) < (14 if r.get('front') else 26 + np.abs(hi - lo).max() / 2)
            if hit.sum() > 7: best = max(best, float(l[hit].mean()))
        if 0 < best < LEAST: bad.append(f'stage {stage}: {n} can hardly be seen: {best:.3f}')
        if best: worst.append(best); seen += 1
        else: unseen.append(n)
    return bad, min(worst), seen, unseen, int(few.sum()), len(P)
def murk(stages=(0, 1, 2, 3)):
    "Near-black is gray murk in a headset. No floor he walks on, no stair, no door, nothing he can use is darker than a twentieth, at any stage, after dark, by the normal setting."
    from multiprocessing import Pool
    global dress_boxes
    info = json.load(open('build/props.json')); dress_boxes = {k: (np.array(v['lo']), np.array(v['hi'])) for k, v in info.items()}
    import preview; [preview.standin(n) for n in HL.VAN]; [preview.ware(v) for v in preview.CP.WARE]
    with Pool(2) as p: R = p.map(_murk, [(k, b) for k in stages for b in (False, True)], 1)
    lost = sorted({n for r in R for n in r[3]}); bad = [b for r in R for b in r[0]] + [f'{n} could not be looked at from any side' for n in lost if not any(n.startswith(k) for k in HID)]; low = min(r[1] for r in R)
    return bad, f'no floor, stair, door or thing to use after dark is below {LEAST:.0%}: the darkest is {low:.1%} (by the strong setting {low * L.STEP[1]:.1%}); {sum(r[2] for r in R)} looks at things, {len(lost)} never seen from outside ({", ".join(lost)}); {sum(r[4] for r in R)} of {sum(r[5] for r in R)} spots of floor too narrow to judge'
def pictures():
    "The hall from the three places the pictures are taken from: twice as bright by day, and never much of it black."
    m = {}
    for night in (True, False):
        sc = CV.scene(2, night); q = []
        for v in ('long', 'throne', 'fire'): a = np.asarray(sc.view(*CV.VIEWS[v], w=320, h=180), float) / 255 @ LUMA; q.append((a.mean(), (a < .04).mean()))
        m[night] = np.array(q)
    n, d = m[True].mean(0), m[False].mean(0); k = d[0] / n[0]; bad = []
    if not 1.7 <= k <= 2.4: bad.append(f'by day the hall is {k:.2f} times as bright as at night, not twice')
    if (m[False][:, 0] / m[True][:, 0]).min() < 1.55: bad.append(f'one of the three views hardly changes by day: {(m[False][:, 0] / m[True][:, 0]).round(2).tolist()}')
    if n[0] > .135: bad.append(f'the night has grown bright: {n[0]:.3f}')
    if m[True][:, 1].max() > .15: bad.append(f'too much of the night is black: {m[True][:, 1].round(2).tolist()}')
    if d[1] > .03: bad.append(f'{d[1]:.0%} of the day is black')
    return bad, f'the hall is {k:.2f} times as bright by day ({d[0]:.0%} against {n[0]:.0%}), {n[1]:.0%} of the night picture below 4%'


def report():
    a, u = colors(); b, v = dark(); e, y = pools(); c, w = pictures(); f, z = days(); d, x = murk(); return a + b + e + c + f + d, '; '.join((u, v, y, w, z, x))
def _where(a):
    stage, below_ = a; sc = CV.scene(stage, True, barrow=True) if below_ else CV.scene(stage, True, rs=stage); P, v = _feet(sc, below_); out = []
    for n, r in L.REGIONS.items():
        if (n in C.HOUSE) == below_: continue
        i = [r[0] - 1 < p[0] < r[1] + 1 and r[2] - 1 < p[1] < r[3] + 1 and C.Z0.get(n, 0) - 40 < p[2] < C.Z0.get(n, 0) + r[4] for p in P]; q, w = P[i], v[i]
        if len(w) and w.min() < LEAST: out.append(f'  {n:4} {(w < LEAST).mean():5.0%} of it, darkest {w.min():.3f}, middle {np.median(w):.3f}: ' + ' '.join(str(p.round().astype(int).tolist()) for p in q[np.argsort(w)[:4]]))
    return f'stage {stage} {"below" if below_ else "home"}\n' + '\n'.join(out)
if __name__ == '__main__' and 'where' in sys.argv:  # which rooms are too dark underfoot
    import preview; [preview.standin(n) for n in HL.VAN]; [preview.ware(v) for v in preview.CP.WARE]
    from multiprocessing import Pool
    with Pool(2) as p: [print(x) for x in p.imap(_where, [(k, False) for k in range(4)] + [(0, True), (3, True)], 1)]
elif __name__ == '__main__':
    b, t = report(); print(t); [print('  ', x) for x in b[:60]]
