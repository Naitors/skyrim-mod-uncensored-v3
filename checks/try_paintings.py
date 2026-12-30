"""Twelve paintings: each there exactly once at every stage, the one of the house as the house is, two that change by the strictest rules there are; none of them in anybody's
way or behind anything; and what is on the walls, read back from the finished files, is what was painted, with the title he is told engraved below it, large enough and light enough."""
import functools, json, lzma, math, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT + '/tools', HERE]; os.chdir(ROOT)
import layout as L, house_layout as HL, castle as C, castle_view as CV, dress, sheets, solid, annex, annex_haunt as AH, annex_paintings as A, annex_paintings_props as P
from paintings import sheet as T
NAMES = list(A.PLACES); TALL = 70.  # a meter
SHY = {'pic_' + n: n for n in A.CHANGES}
def hung(on): return [i for i in dress.ITEMS if i['prop'][0] in ('painting', 'wrapped') and i['st'] in on]
def frame(n): x, y, z, h, up, s, _ = A.PLACES[n]; a = math.radians(h); return np.array([x, y, z + up], float), np.array([math.sin(a), math.cos(a), 0]), np.array([math.cos(a), -math.sin(a), 0]), s  # the middle, out of the wall, along it (his left)
def moods():
    "Every state the house can be in: hall and rooms at four stages, the rooms ahead of the hall or behind it, by day, by night, and during a raid."
    for st in range(4):
        for rs in range(4):
            for night in (False, True): yield f'stage {st}, rooms {rs}, {"night" if night else "day"}', st, CV.state(st, night, rs=rs)
        for rs in (0, st): yield f'a raid at stage {st}, rooms {rs}', st, raid(st, rs)
def raid(st, rs): on = CV.state(st, True, rs=rs); return {k for k in on if k not in HL.SW or HL.SW[k]['stay']} | {'dark', 'catch'}  # what the plan says stays when the bell rings (house_layout.py: stay), and no idea of this test's own
def away(n, on, st): q = [k for k, _ in A.states(n) if k[0] == 's' and str(st) in k[1:]]; return 'catch' in on and bool(q) and not any(HL.SW[k]['stay'] for k in q)  # with everything else on that switch, while the bell rings and the house is bolted
def count(on, st, what, moved=None):
    "One frame and one canvas for each, or neither, and a parcel instead."
    bad = []; I = hung(on); moved = moved or {n: [int(f'Moved{AH.CANVAS + k}_{j}' in on) for j in range(3)] for k, n in enumerate(A.CHANGES)}
    for n in NAMES:
        F = [i for i in I if i['prop'][:2] == ('painting', n)]
        if n in A.ROOM and not {f'dark{A.ROOM[n]}_', f'lit{A.ROOM[n]}_'} & on:  # its room is still walled up
            if F: bad.append(f'{what}: {n} hangs in a room nobody has opened')
            continue
        if away(n, on, st):
            if F: bad.append(f'{what}: half of {n} is there')
            continue
        W = [i for i in I if i['prop'] == ('wrapped', n)]; pics = [i['prop'][2] for i in F if i['prop'][2] is not None] + [j % 2 for j, q in enumerate(moved.get(n, ())) if q]; want = int(n in A.SACK and st == 0)
        if len(W) != want or len(F) != 1 - want or len(pics) != 1 - want: bad.append(f'{what}: {n} has {len(F)} frames, {len(pics)} canvases and {len(W)} parcels')
        elif n == 'castle' and pics != [st]: bad.append(f'{what}: the house is painted as at stage {pics[0]}')
    return bad


def once():
    "By the lists the build is made from; then in a life that goes from the first evening to the last stage, with a load, a raid and nights away at each."
    import house
    bad = [b for w, st, on in moods() for b in count(on, st, w)]; n = 0; w = house.new(7); s = house.Life(w, 7); s.open(); c = s.H.p_castle; key = w.form('TM_DoorKey'); seen = set(); on_ = set()
    def look(when):
        nonlocal n
        on = {k for k, v in HL.SW.items() if w.o[v['ref']].on}; on_.update(on); n += 1; seen.add(c.p_stage); bad.extend(count(on, c.p_stage, f'{when} at stage {c.p_stage}', {q: [int(w.o[f'TM_Moved{AH.CANVAS + k}_{j}'].on) for j in range(3)] for k, q in enumerate(A.CHANGES)}))
        if {q for q in ('s0', 's1', 's2', 's3') if q in on} != {f's{c.p_stage}'}: bad.append(f'{when}: the hall is at {c.p_stage}, its switches are not')
        for q in A.SACK:
            if w.o[f'TM_Pic_{q}'].on != (c.p_stage > 0): bad.append(f'{when}: {q} can be read and is not there, or the other way round')
        for i in range(len(A.SACK)):
            if w.o[f'TM_PicSack{i}'].on != (c.p_stage == 0): bad.append(f'{when}: parcel {i} is wrong')
    look('the first evening')
    for i in (4, 1, 0, 3, 2, 5, None):
        if i is None: s.folk.m_everyone(); s.run(2.); w.day += 1.
        else: s.H.p_keys = 6; s.p.items[key] = 1; s.door(i)
        s.at('TM_HallSpot'); s.run(2.); look('a door opened'); s.morning(10.); s.at('TM_HallSpot'); s.run(8.); look('a night away'); w.load(); s.run(6.); look('a load')
        s.kept(); s.at('TM_HallSpot'); s.run(6.); look('a raid')
    if not {f'lit{i}_' for i in range(6)} <= on_: bad.append('not every room was opened')
    if seen != {0, 1, 2, 3}: bad.append(f'only stages {sorted(seen)} were seen')
    return bad + [str(e) for e in w.errors[:2]], n


def shy():
    "The two that change: as often as they possibly could, for forty days on each setting, with everything he does noted down."
    import house, try_haunt as H
    bad = []; say = []; N = range(AH.CANVAS, len(AH.MOVED))
    for much, seed in ((0, 41), (1, 42), (2, 43)):
        w, s = house.full(seed); h = H.script(s); p = s.p; h.m_setmuch(much); state = lambda: [[w.o[f'TM_Moved{i}_{j}'].on for j in range(3)] for i in N]; was = state(); log = []; which = lambda q: [int(x[1]) for x in q]
        def note(how, seen=True):
            nonlocal was
            now = state()
            for k, (a, b) in enumerate(zip(was, now)):
                if sum(b) != 1: bad.append(f'{how}: {A.CHANGES[k]} has {sum(b)} canvases')
                if (a[1] != b[1]): log.append((h.p_retouched, how, k, int(b[1])))
            was = now
        for day in range(40):
            s.home(); note('he comes home')
            for i in N:  # he stands before it, near it with his back to it, and far off with it before him
                o = w.o[f'TM_Moved{i}_0']; q, out, _, _ = frame(A.CHANGES[i - AH.CANVAS])
                for d, turn in ((110, 180), (400, 0), (900, 180)):
                    p.cell = w.barrow; p.x, p.y, p.z = q[0] + out[0] * d, q[1] + out[1] * d, 0.; p.h = (o.h + turn) % 360
                    for _ in range(4): h.m_shift(i, False)
                    note(f'he is {d} away and {"looks" if turn else "looks away"}')
            q, out, _, _ = frame(A.CHANGES[day % 2]); p.x, p.y, p.z = q[0] + out[0] * 900, q[1] + out[1] * 900, 0.; p.h = w.o[f'TM_Moved{N[0]}_0'].h if day % 2 == 0 else w.o[f'TM_Moved{N[1]}_0'].h  # far off, his back to one of them
            p.sleep = 3; [h.m_shift(i, False) for i in N]; note('he sleeps'); p.sleep = 0
            b = w.o['TM_BedSpot']; at = p.x, p.y, p.z; p.x, p.y, p.z = b.x, b.y, b.z; h_ = p.h; p.h = 35.; [h.m_shift(i, False) for i in N]; note('he is by his bed'); p.x, p.y, p.z = at; p.h = h_  # with both of them behind him: only the bed itself holds them back
            w.night.p_phase = 2; s.H.p_sw.p_shut = True; h.m_leave(); note('a raid'); w.night.p_phase = 0; s.H.p_sw.p_shut = False
            for _ in range(6): h.m_shift(AH.CANVAS + day % 2, False)
            note('behind his back'); s.away()
            if much: [h.m_shift(i, True) for i in N] if day % 5 == 0 else None
            note('he is out'); w.day = math.floor(w.day) + 1.4
        near = [q for q in log if q[1] not in ('behind his back', 'he is out', 'he comes home')]; gaps = [b[0] - a[0] for a, b in zip(log, log[1:])]
        if near: bad.append(f'setting {much}: it changes when {near[0][1]}')
        if gaps and min(gaps) < 3 - 1e-6: bad.append(f'setting {much}: two changes within {min(gaps):.1f} days')
        if much == 0 and log: bad.append('gentle: a painting changed')
        if much and not {1, 0} <= {q[3] for q in log}: bad.append(f'setting {much}: they never change, or never back')
        if much and not {'behind his back'} <= {q[1] for q in log}: bad.append(f'setting {much}: they never change behind his back')
        say.append(str(len(log)))
        if much == 2:  # and gentle, chosen while one is different: it goes back, one at a time, when he is out
            for k in N: h.p_lies[k] = 1
            h.m_dress(); h.m_setmuch(0); days = []
            for day in range(12): s.home(); s.run(1.); s.away(); w.day = math.floor(w.day) + 1.4; days.append(sum(h.p_lies[k] == 1 for k in N))
            if days[-1] or max(a - b for a, b in zip([2] + days, days)) > 1: bad.append(f'on the gentle setting they go back like this: {days}')
        if w.errors: bad.append(str(w.errors[0]))
    return sorted(set(bad)), say


def _inside(T, lo, hi):
    "The part of some triangles that is inside a box: its least and its greatest corner, or None."
    lo, hi = np.array(lo, float), np.array(hi, float); T = T[(T.max(1) > lo).all(1) & (T.min(1) < hi).all(1)]; out = []
    for t in T:
        P = list(t)
        for k in range(3):
            for s, e in ((1, lo[k]), (-1, -hi[k])):
                Q = []
                for a, b in zip(P, P[1:] + P[:1]):
                    u, v = s * a[k] - e, s * b[k] - e
                    if u >= 0: Q.append(a)
                    if (u >= 0) != (v >= 0): Q.append(a + (b - a) * u / (u - v))
                P = Q
                if not P: break
            if not P: break
        out += P
    return (np.min(out, 0), np.max(out, 0)) if out else None
SOFT = ('painted_', 'wainscot_', 'skin_', 'svwall_', 'ar_wall_')  # what lies on a wall: it may be behind a painting, but not reach as far out as its back
def places():
    "On a bare wall, seen straight on from a meter and a half and from further off, clear of doors, lamps and furniture; room for him to stand a meter and a half away, or a little further where something low stands below it; nothing between it and his eyes; at the height of his eyes; and never two of a kind next to each other."
    import full
    bad = []; say = {}; ahead = {}; info = json.load(open('build/props.json')); refs = [r for r in L.REFS if r.get('wing') and 'actor' not in r and (p := solid.prop_of(r)) and info.get(p, {}).get('tris') and not p.startswith(('d_', 'pic', 'mist'))]
    worlds = {st: solid.World(on=lambda r, on=CV.state(st, True, rs=st): r['sw'] in on if r.get('sw') else r['on'] or bool(r.get('wing'))) for st in (0, 3)}
    eyes = {st: solid.World(on=lambda r, on=CV.state(st, True, rs=st): r['sw'] in on if r.get('sw') else r['on'] or bool(r.get('wing')), look=True) for st in range(4)}
    for n in NAMES:
        c, f, l, s = frame(n); a, b = (q * s for q in P.outer(n)); x, y, z = A.PLACES[n][:3]
        if not 112 <= A.PLACES[n][4] <= 130: bad.append(f'{n} hangs {A.PLACES[n][4]} high')
        if not 70 <= 2 * P.half(n)[P.sheets.size(n)[0] < P.sheets.size(n)[1]] * s <= 112: bad.append(f'{n} is {2 * P.half(n)[0] * s / TALL:.2f} m wide')
        room = next(k for k, r in C.HOUSE.items() if r[0] - 1 <= (c + f * 20)[0] <= r[1] + 1 and r[2] - 1 <= (c + f * 20)[1] <= r[3] + 1 and C.Z0.get(k, 0) - 5 <= c[2] <= r[4]); r = C.HOUSE[room]; side = min(range(4), key=lambda k: abs(r[k] - (c[0] if k < 2 else c[1])) + 1e4 * (abs(f[0]) > .5) * (k > 1) + 1e4 * (abs(f[1]) > .5) * (k < 2)); u = c[1] if side < 2 else c[0]
        for lo, hi in full.openings(room, 'x0 x1 y0 y1'.split()[side], z):
            if min(hi, u + a) - max(lo, u - a) > -12: bad.append(f'{n} is {-(min(hi, u + a) - max(lo, u - a)):.0f} from an opening at {lo:.0f} to {hi:.0f}')
        if min(abs(u - r[2 if side < 2 else 0]), abs(u - r[3 if side < 2 else 1])) < a + 8: bad.append(f'{n} reaches into a corner')
        for st in range(4):  # what stands or hangs before it, within a pace, or touches it
            on = CV.state(st, True, rs=st); near = [(full.named(i['prop']), dress.footprint(i), i) for i in dress.ITEMS if dress.there(i['st'], st, on)] + [(p_, dress.footprint(dict(prop=p_, x=q['x'], y=q['y'], z=q['z'], h=q['h'], s=q['scale'])), q) for q in refs if (q.get('sw') or (q['id'] or '')[3:]) in on for p_ in [solid.prop_of(q)]]
            if n in A.SACK and not st: continue
            back = next(i['prop'][3] for i in hung(on) if i['prop'][:2] == ('painting', n))
            for what, B, i in near:
                if i.get('prop') and i['prop'][:2] == ('painting', n): continue
                q = np.array([(X - c[0], Y - c[1]) for X in (B[0], B[2]) for Y in (B[1], B[3])]); o, w = q @ f[:2], q @ l[:2]
                if o.max() < .5 or o.min() > 60 or w.min() > a or w.max() < -a or B[4] > c[2] + b or B[5] < c[2] - b: continue
                t = np.asarray(dress.mesh(i['prop']).all_tris() if 'prop' in i else np.concatenate([t[0].reshape(-1, 3, 3) for t in solid.meshes(f'build/meshes/tallowmound/tm_{what}.nif')]), float); s_ = i.get('s', i.get('scale')); d = (t * s_) @ np.asarray(solid.turn(dict(h=i['h']))).T + [i['x'], i['y'], i['z']] - c
                got = _inside(np.stack([d @ l, d @ f, d[..., 2]], -1), (-a, .5, -b), (a, 60, b))
                if got is not None and not (what in SOFT and got[1][1] < back): bad.append(f'{n} at stage {st}: {what} is before it, from {got[0].round().tolist()} to {got[1].round().tolist()} (along, out, up)')
        for st, w in worlds.items():  # a floor under his feet, and nothing at his knees, his belt or his shoulders
            for k, q in [(k, q) for k in (105, 120, 90, 140, 165) for q in (0, -20, 20, -40, 40)]:
                p = c + f * k + l * q; d, _ = w.cast([[p[0], p[1], z + 70]], [[0, 0, -1.]]); u = [p[0], p[1], z + 70 - d[0]]
                if abs(u[2] - z) < 60 and w.cast(np.repeat([[u[0], u[1], u[2] + e] for e in (30, 60, 100)], 16, 0), np.tile(solid.RING, (3, 1)))[0].min() > 15: break
            else: bad.append(f'{n} at stage {st}: nowhere to stand a meter and a half from it')
        for st, w in eyes.items():  # and nothing at all between his eyes and it: the walls themselves have columns and arches
            G = np.stack(np.meshgrid(np.linspace(-.92, .92, 9), np.linspace(-.92, .92, 9)), -1).reshape(-1, 2); w_, h_ = P.half(n)
            if n in A.SACK and not st: continue
            for k, W_ in ((110, (0,)), (165, (0, 60, -60)), (230, (0, 60, -60, 120, -120))):  # close by from straight ahead; from further off, from somewhere in front of it. How it is from straight ahead is said for each
                best = (9., set())
                for e in W_:
                    o = np.array([*(c + f * k + l * e)[:2], z + 118.]); t = c + f * 3 + G[:, :1] * w_ * s * l + G[:, 1:] * h_ * s * np.array([0, 0, 1.]); v = t - o; r = np.linalg.norm(v, axis=1); d, who = w.cast(np.repeat([o], len(G), 0), v / r[:, None]); hid = d < r - 14; best = min(best, (hid.mean(), sorted({w.names[q] for q in who[hid]})), key=lambda q: q[0])
                    if e == 0 and abs(w.cast([[o[0], o[1], z + 70]], [[0, 0, -1.]])[0][0] - 70) < 60: ahead.setdefault(n, []).append((k / TALL, st, float(hid.mean()), sorted({w.names[q] for q in who[hid]})))
                if best[0] > 0: bad.append(f'{n} at stage {st}: from {k / TALL:.1f} m he does not see {best[0]:.0%} of it for {best[1]}')
        say.setdefault(room, []).append(n)
    for a, b in (('frozensea', 'stormsea'), ('castle', 'stag')):
        if (d := np.linalg.norm(frame(a)[0] - frame(b)[0])) < 600: bad.append(f'{a} and {b} are {d:.0f} apart')
    if len({tuple(frame(n)[0]) for n in NAMES}) != 12: bad.append('two in one place')
    for n, q in ahead.items():
        for m, st, hid, who in q:
            if hid > .5: bad.append(f'{n} at stage {st}: from {m:.1f} m straight ahead {hid:.0%} of it is behind {who}')
    part = [f'{n} not whole from {sum(q[2] > 0 for q in v)} of {len(v)}' + f' (at most {max(q[2] for q in v):.0%} hidden, by {next(q[3] for q in v if q[2] == max(r[2] for r in v))[0]})' for n, v in ahead.items() if any(q[2] > 0 for q in v)]
    return bad, ', '.join(f'{len(v)} in {k}' for k, v in say.items()) + f'; straight on from 1.6, 2.4 and 3.3 m, wherever there is a floor to stand on, at every stage: {len(ahead) - len(part)} are seen whole from all of those places' + ''.join('; ' + q for q in part)


def seen():
    "The finished meshes and the finished sheet, read back: on every canvas, at every stage, what is where, against the painting itself; and the plate against its title."
    S = Image.open('build/png/tm_sheet.png'); S.load(); A_ = np.asarray(S.convert('RGB')).astype(np.float32); bad = []; worst = 0.; least = 99.; n_ = 0; G = np.stack(np.meshgrid(np.linspace(.03, .97, 41), np.linspace(.03, .97, 41)), -1).reshape(-1, 2)
    @functools.cache
    def pics(name): return [np.asarray(T.painted('build', name, v).resize(sheets.size(name), Image.LANCZOS)).astype(np.float32) for v in range(T.states(name))]
    @functools.cache
    def apart(name, a, b):
        "Points where two states of one painting are clearly different: at most 400 of them, from the parts that are cut out for either."
        D = np.abs(pics(name)[a] - pics(name)[b]).max(-1); M = np.zeros(D.shape, bool)
        for v in (a, b):
            for x, y, w, h in sheets.PATCH.get((name, v), []): M[y:y + h, x:x + w] = True
        y, x = np.nonzero(M & (D > 14)); k = np.random.default_rng(5).permutation(len(x))[:400]; return (np.stack([x[k], y[k]], 1) + .5) / sheets.size(name)
    def look(tris, at, R, name, state, off):
        "What is wrong with a canvas in the finished meshes. It has to be like the painting, and wherever two of its states differ, like its own and not like the other."
        nonlocal worst, n_, least
        w, h = (2 * q for q in P.half(name)); own = pics(name)[state]; others = [v for v in range(len(pics(name))) if v != state]; parts = [G] + [apart(name, state, v) for v in others]; U = np.concatenate(parts)
        X = np.stack([(.5 - U[:, 0]) * w, np.zeros(len(U)), (.5 - U[:, 1]) * h], 1); got = np.full((len(U), 3), np.nan)
        for q, uv in tris:
            v = (q - at) @ R; ok = (np.abs(v[..., 1] - off).max(1) < .3) & (np.abs(v[..., 0]).max(1) < w / 2 + .3) & (np.abs(v[..., 2]).max(1) < h / 2 + .3)
            for a, t in zip(v[ok], uv[ok]):
                E = np.stack([a[1] - a[0], a[2] - a[0]], 1)[[0, 2]]
                if abs(np.linalg.det(E)) < 1e-6: continue
                k = np.linalg.solve(E, (X - a[0])[:, [0, 2]].T).T; ins = (k > -1e-3).all(1) & (k.sum(1) < 1.001)
                if ins.any(): m = t[0] + k[ins, :1] * (t[1] - t[0]) + k[ins, 1:] * (t[2] - t[0]); px = np.clip((m * sheets.SIDE).astype(int), 1, sheets.SIDE - 2); got[ins] = np.mean([A_[px[:, 1] + j, px[:, 0] + i] for i in (-1, 0, 1) for j in (-1, 0, 1)], 0)
        n_ += 1; px = np.clip((U * sheets.size(name)).astype(int), 1, np.array(sheets.size(name)) - 2); of_ = lambda im: np.mean([im[px[:, 1] + j, px[:, 0] + i] for i in (-1, 0, 1) for j in (-1, 0, 1)], 0)
        if np.isnan(got).any(): return f'{np.isnan(got[:, 0]).mean():.0%} of it is missing'
        d = np.abs(got - of_(own)).mean(1); e = float(d[:len(G)].mean()); worst = max(worst, e); n = len(G)
        if e >= 4: return f'it shows something else (off by {e:.0f} of 255)'
        for v, q in zip(others, parts[1:]):
            if len(q) < 40: return f'nobody could tell state {state} from state {v}: only {len(q)} points differ'
            a, b = float(d[n:n + len(q)].mean()), float(np.abs(got - of_(pics(name)[v])).mean(1)[n:n + len(q)].mean()); n += len(q); least = min(least, b / max(a, .5))
            if a * 2 > b: return f'it should show state {state}: where that differs from state {v} it is {a:.0f} of 255 off its own and {b:.0f} off the other'
        return ''
    info = {(c, st): f'd_{c}_{st}' for c, st, b in dress.names() if not b}
    for (c, st), I in dress.parts(0).items():
        for i in I:
            if i['prop'][0] != 'painting' or i['prop'][2] is None: continue
            _, name, state, off, foot, roll = i['prop']; q = [(t[0], t[2]) for t in solid.meshes(f'build/meshes/tallowmound/tm_{info[c, st]}.nif')]; s = i['s']; R = dress_R(i['h'], roll, name) if roll else (np.eye(3), np.zeros(3)); W = np.asarray(solid.turn(dict(h=i['h'])))
            at = np.array([i['x'], i['y'], i['z']]) - np.array(dress.origin(c)); b = look([((t[0] - at) @ W / s, t[1]) for t in q], R[1], R[0], name, state, off + P.CANVAS_Y)
            if b: bad.append(f'{name}, {st}: {b}')
    for n in A.CHANGES:
        for j in (0, 1):
            b = look([(t[0] - [P.ASIDE * j, 0, 0], t[2]) for t in solid.meshes(f'build/meshes/tallowmound/tm_pic_{n}{j}.nif')], np.zeros(3), np.eye(3), n, j, P.CANVAS_Y)
            if b: bad.append(f'{n}, canvas {j}: {b}')
    names = {r['id']: r['f'] for r in json.load(open('build/spec.json'))['records']}; W, H = sheets.SMALL; right = 1.
    lines = {n: T.words(T.of(n).TITLE, W, H)[0] for n in NAMES}
    for n in NAMES:
        x, y, w, h = sheets.LAYOUT[f'tm_plate_{n}'][1:]; q = 255 - A_[y:y + h, x:x + w].mean(-1); q = np.rot90(q, 1) if f'tm_plate_{n}' in sheets.LYING else q; k = {m: np.corrcoef(q[10:-10, 40:-40].ravel(), v[10:-10, 40:-40].ravel())[0, 1] for m, v in lines.items()}; right = min(right, k[n])
        if max(k, key=k.get) != n or k[n] < .6: bad.append(f'the plate of {n} reads like that of {max(k, key=k.get)} ({k[n]:.2f})')
        f = names.get(f'TM_PicBase_{n}', {}); shown = f.get('Name', f.get('FULL')); shown = shown.get('TargetLanguage', shown) if isinstance(shown, dict) else shown
        if (shown.get('Value') if isinstance(shown, dict) else shown) != T.of(n).TITLE: bad.append(f'he is told that {n} is called {shown}')
        cap = P.letter() * A.PLACES[n][5]; say = cap * 1000 / TALL
        if cap < .63: bad.append(f'{n}: the letters are {say:.0f} mm high')
    return bad, f'{n_} canvases in the finished meshes, off by at most {worst:.1f} of 255, and where two states of one differ, {least:.0f} times nearer to its own or more; twelve plates read back (alike {right:.2f} at least), capitals {min(P.letter() * A.PLACES[n][5] for n in NAMES) * 1000 / TALL:.0f} mm high or more'
def dress_R(h, roll, name):
    "Where the middle of a crooked one is, and how it is turned."
    from meshlib import roty
    c = np.array([0, 0, P.outer(name)[1]]); G = roty(roll); return G, c - G @ c


LUMA = np.array([.299, .587, .114])
def light():
    "How light each picture is where it hangs, on the average and in its darkest and its lightest part: after dark and by day, at every stage, on all three settings. Lamps count as far as they reach and as they fall on it."
    import glow
    bad = []; Ls = glow.lights(); N = {}; most = 0.; six = [np.array(q) for q in (L.AMBIENT_UP, L.AMBIENT, L.AMBIENT_DOWN)]; amb = six[1]
    for n in NAMES:
        c, f, l, s = frame(n); im = np.asarray(T.full('build', n, 0).resize((60, 60), Image.BOX)).astype(float) / 255; w, h = P.half(n)
        X = np.array([[c + f * 5 + l * (.5 - (i + .5) / 6) * 2 * w * s + np.array([0, 0, (.5 - (j + .5) / 6) * 2 * h * s]) for i in range(6)] for j in range(6)]); t = im.reshape(6, 10, 6, 10, 3).mean((1, 3))
        for st in range(4):
            if n in A.SACK and not st: continue
            for night in (True, False):
                on = CV.state(st, night, rs=st); E = np.tile(amb, (6, 6, 1)).astype(float)
                for q in Ls:
                    if q['sw'] not in on: continue
                    d = q['p'] - X; r = np.linalg.norm(d, axis=-1); E += (q['f'] * np.clip(1 - (r / q['r']) ** 2, 0, None) * np.clip(d @ f / r, 0, None))[..., None] * q['c']
                v = np.clip(t * E, 0, 1) @ LUMA; k = v.mean() * min(L.STEP) if night else v.mean(); most = max(most, v.mean() * max(L.STEP))
                if night: N[n] = min(N.get(n, 9), k)
                if k < .05: bad.append(f'{n} at stage {st} {"after dark" if night else "by day"}: {k:.3f}')
                pale = float((np.asarray(im) * np.kron(E, np.ones((10, 10, 1))) * max(L.STEP) @ LUMA >= 1).mean())  # where nothing is left of the picture but white
                if v.mean() * max(L.STEP) > .6 or pale > .05: bad.append(f'{n} at stage {st} {"after dark" if night else "by day"} glares: {v.mean():.2f}, and {pale:.0%} of it is washed out')
    return bad, 'after dark, on the strong setting, at its darkest stage: ' + ', '.join(f'{k} {v:.3f}' for k, v in sorted(N.items(), key=lambda q: q[1])) + f'; the lightest anywhere {most:.2f}'
def weight():
    "What they add to the package: the squares of the sheet they lie on, packed by themselves."
    out = []; n = 0
    for f, size in (('tm_sheet', 8), ('tm_sheet_n', 16)):
        b = np.frombuffer(open(f'build/textures/tallowmound/{f}.dds', 'rb').read()[128:], np.uint8); k = sheets.SIDE // 4; b = b[-(len(b) - (len(b) % size)):] if len(b) % size else b; g = b[:k * k * size].reshape(k, k, size); q = b''.join(g[(y - 8) // 4:-(-(y + h + 8) // 4), (x - 8) // 4:-(-(x + w + 8) // 4)].tobytes() for s in sheets.HUNG for _, x, y, w, h in [sheets.LAYOUT[s]]); n += len(q); out.append(len(lzma.compress(q, preset=6)) * 4 / 3 / 1e6)
    return [f'they add {sum(out):.1f} MB'] if sum(out) > 6 else [], f'the paintings, plates and frames are {n / 1e6:.1f} MB of the sheet, about {out[0]:.1f} + {out[1]:.1f} MB packed'


def report():
    b, n = once(); out = [('PAINTINGS: each is there once, and the house is painted as it is', b, f'{len(list(moods()))} states of the house and {n} looks in one life, with loads, raids and nights away')]
    b, n = shy(); out.append(('PAINTINGS: two change behind his back, seldom, and never on the gentle setting', b, f'{" / ".join(n)} changes in forty days when tried at every chance (gentle, normal, strong), never two within three days'))
    out.append(('PAINTINGS: bare walls, nothing before them, room to stand', *places())); out.append(('PAINTINGS: what hangs there is what was painted, and the plate says what he is told', *seen())); out.append(('PAINTINGS: light enough to see', *light())); out.append(('PAINTINGS: what they weigh', *weight())); return out


if __name__ == '__main__':
    for n, b, t in report(): print('ok ' if not b else 'BAD', n, '|', t); [print('    ', x) for x in b[:14]]
