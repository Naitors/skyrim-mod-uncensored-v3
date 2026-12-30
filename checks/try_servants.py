"""The servants' hall: eight beds, somebody's place beside each, something asleep in each; a table to sit at; nobody in anybody's way in the
doorways; nothing silver; nothing burning once the bell has rung; and no more to draw than was agreed."""
import re, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT + '/tools', HERE]; os.chdir(ROOT)
import layout as L, house_layout as HL, castle as C, dress, navmesh, solid, annex_servants as S, annex_servants_props as Q
MOST, DRAWS, ROOM, MB = 80000, 20, 'SV', 2.5
def inside(r): b = C.HOUSE[ROOM]; return b[0] - 14 <= r['x'] <= b[1] + 14 and b[2] - 14 <= r['y'] <= b[3] + 14 and r['z'] < b[4]
def box(prop, x, y, z, h): x0, y0, x1, y1, z0, z1 = dress.footprint(dict(prop=prop, x=x, y=y, z=z, h=h, s=1.)); return np.array([x0, y0, z0]), np.array([x1, y1, z1])
def off_line(x, y): "How far from the middle line of the nearer doorway, however far into the room one stands."; return min(abs(y - S.KDOOR), abs(x - S.LDOOR))


def sleeping(R, home):
    bad = []; start = solid.spot('TM_HomeSpot'); beds = [(k, i) for i in dress.ITEMS for k in range(8) if i['st'] in ('house_', 's123') and not isinstance(i['prop'], str) and (i['prop'] == ('svbed_', k) or i['prop'][0] == {3: 'svbed_drawer_', 4: 'svbed_cradle_', 7: 'svbed_tub_'}.get(k))]
    if sorted(k for k, _ in beds) != list(range(8)): bad.append(f'beds: {sorted(k for k, _ in beds)}, not one each for eight')
    bed = dict(beds); B = {k: dress.footprint(i) for k, i in bed.items()}
    for a in B:
        for b in B:
            if a < b and min(B[a][2], B[b][2]) - max(B[a][0], B[b][0]) > 0 and min(B[a][3], B[b][3]) - max(B[a][1], B[b][1]) > 0: bad.append(f'beds {a} and {b} stand in each other')
    for k in range(8):
        r, n = R.get(f'TM_ServBed{k}'), R.get(f'TM_ServNap{k}')
        if not r or not n: bad.append(f'no place or no sleeping shape for bed {k}'); continue
        x0, y0, x1, y1 = B[k][:4]; d = math.hypot(max(x0 - r['x'], 0, r['x'] - x1), max(y0 - r['y'], 0, r['y'] - y1))
        if not 12 <= d <= 60: bad.append(f'who gets up from bed {k} stands {d:.0f} away from it')
        if n['on'] or n.get('sw') or not n.get('wing'): bad.append(f'the shape in bed {k} is there by itself')
        lo, hi = box(solid.prop_of(n), n['x'], n['y'], n['z'], n['h'])
        if not all(solid.prop_of(n) in v for v in [Q.OWN]) or solid.prop_of(n) != f'svbed_nap{k}': bad.append(f'the wrong shape in bed {k}: {solid.prop_of(n)}')
        if k not in (4, 7) and (lo[0] < x0 - 1 or lo[1] < y0 - 1 or hi[0] > x1 + 1 or hi[1] > y1 + 1) or not (x0 < (lo[0] + hi[0]) / 2 < x1 and y0 < (lo[1] + hi[1]) / 2 < y1): bad.append(f'the shape in bed {k} hangs out of it')
        m = Q.REG[f'svbed_nap{k}']()
        if k in (4, 7): P = np.concatenate([p[0] for l in m.parts.values() for p in l]).reshape(-1, 3); bad += [f'what glows in bed {k} is {P[:, 2].min():.0f} to {P[:, 2].max():.0f} high'] if P[:, 2].min() < -6 or P[:, 2].max() > 60 else []
    # free beside it: a strip 60 wide somewhere along one side or the foot of each, with nothing of the room's standing in it
    T = [(dress.footprint(i), i['prop']) for i in dress.ITEMS if i['st'] in ('house_', 's123') and i['cell'].startswith('svx') and dress.footprint(i)[4] < 60 and i['prop'] not in [q['prop'] for q in bed.values()] and not str(i['prop'][0]).startswith(('tframe', 'svware_lit', 'svshade_glow'))]
    for k, (x0, y0, x1, y1, *_) in B.items():
        near = [(x0, y0 - 60, x1, y0), (x0, y1, x1, y1 + 60), (x0 - 60, y0, x0, y1), (x1, y0, x1 + 60, y1)]; best = 0
        for a, b, c, d in near:
            long_, axis = ((c - a, 0) if c - a >= d - b else (d - b, 1)); free = np.ones(int(long_), bool)
            for (u0, v0, u1, v1, *_), p in T + [(b_, 'bed') for j, b_ in B.items() if j != k]:
                if min(c, u1) - max(a, u0) > 2 and min(d, v1) - max(b, v0) > 2: lo, hi = ((u0 - a, u1 - a) if axis == 0 else (v0 - b, v1 - b)); free[max(0, int(lo)):max(0, int(hi) + 1)] = False
            r = C.HOUSE[ROOM]
            if a < r[0] - 1 or b < r[2] - 1 or c > r[1] + 1 or d > r[3] + 1: continue
            run = max(len(s) for s in ''.join('1' if f else ' ' for f in free).split(' ')); best = max(best, run)
        if best < 50: bad.append(f'only {best} of free floor, 60 wide, beside bed {k}')
    return bad


def standing(R, home):
    bad = []; start = solid.spot('TM_HomeSpot'); ids = [f'TM_ServBed{k}' for k in range(8)] + ['TM_ServWork0', 'TM_ServWork1'] + [f'TM_ServSeat{k}' for k in range(5)]; at = {}
    for i in ids:
        r = R.get(i)
        if not r: bad.append(f'no {i}'); continue
        x, y = r['x'], r['y']; at[i] = x, y
        if off_line(x, y) < 90: bad.append(f'{i} is {off_line(x, y):.0f} from the middle line of a doorway')
        near = [(math.hypot(a - x, b - y), a, b) for q in ([0] if 'Seat' not in i else range(0, 91, 5)) for t in np.radians(np.arange(0, 360, 15)) for a, b in [(x + q * math.sin(t), y + q * math.cos(t))] if home.find(a, b) >= 0]
        if not near: bad.append(f'{i} is off the walking path'); continue
        if home.path(start, min(near)[1:]) is None: bad.append(f'nobody can walk to {i}')
    seats = [R[i] for i in ids[10:] if i in R]; x0, y0, x1, y1 = dress.footprint(next(i for i in dress.ITEMS if i['prop'] == ('svtable_',)))[:4]
    for r in seats:
        h = math.radians(r['h']); a, b = r['x'] + 34 * math.sin(h), r['y'] + 34 * math.cos(h)
        if not (x0 < a < x1 and y0 < b < y1): bad.append(f"{r['id']} doesn't look at the table")
        if x0 < r['x'] < x1 and y0 < r['y'] < y1: bad.append(f"{r['id']} sits in the table")
        if r['base'] != 'vanilla:Furniture/InvisibleChairMarker' or r.get('sw') != 's123': bad.append(f"{r['id']} is not the seat that was agreed")
    P = [(r['x'], r['y']) for r in seats]; d = min(math.dist(a, b) for i, a in enumerate(P) for b in P[:i])
    if d < 50: bad.append(f'two at the table sit {d:.0f} apart')
    Z = [(i, *p) for i, p in at.items() if 'Seat' not in i]; e = min((math.dist(a[1:], b[1:]), a[0], b[0]) for i, a in enumerate(Z) for b in Z[:i])
    if e[0] < 50: bad.append(f'{e[1]} and {e[2]} are {e[0]:.0f} apart')
    return bad, d, e[0]


def room(refs):
    bad = []; T = json.load(open('build/props.json')); had = {}
    for r in refs:
        s = (r['base'] + ' ' + str(solid.prop_of(r))).lower()
        if 'silver' in s: bad.append(f'silver: {s}')
        if not (r['id'] or r.get('sw')): bad.append(f'{s} can never be switched off')
    stay = lambda r: not r.get('sw') or HL.SW[r['sw']]['stay']
    for r in refs:
        if stay(r) and (r['base'].startswith(('TM_L_', 'TM_FX_', 'vanilla:Sound')) or 'Npc' in r['base'] and r['on']) and not (r['id'] or '').startswith('TM_ServNap'): bad.append(f"{r['base']} stays on when the bell rings")
    import castle_view as CV
    for st in range(4):
        for still in (False, True):
            on = CV.state(st); on = {('n' + s[1:] if still and s[0] == 'm' else s) for s in on}; tris = n = 0; what = []
            for r in refs:
                p = solid.prop_of(r)
                if not p or p in ('srvember', 'srvprint') or r['base'].startswith('TM_L_') or not (r['sw'] in on if r.get('sw') else True): continue
                m = Q.REG[p]() if not p.startswith('d_') else None; tris += T[p]['tris']; n += len(m.on_sheets().parts) * (2 if p == 'svhelp' else 1) if m else 1; what.append(p)
            had[st] = max(had.get(st, (0, 0)), (n, tris))
            if tris > MOST or n > DRAWS: bad.append(f'stage {st}: {tris} triangles in {n} pieces: {what}')
    names = {p for r in refs if (p := solid.prop_of(r)) and (p.startswith('d_svx') or p in Q.OWN)}; mb = sum(os.path.getsize(f'build/meshes/tallowmound/tm_{p}.nif') for p in names) / 1e6
    if mb > MB: bad.append(f'{mb:.2f} MB of meshes')
    return bad, had, mb


def rota():
    t = S.ROTA.replace('[pagebreak]', ' '); w = [q for q in t.replace('\n', ' ').split(' ') if q]; bad = [f'{len(w)} words on the rota'] if len(w) >= 120 else []
    r = next((r for r in json.load(open('build/spec.json'))['records'] if r['id'] == 'TM_Rota'), None); bad += [] if r and r['f'].get('BookText') else ['no rota to read']; names = {n for n in HL.WHO} & set(t.replace('.', ' ').replace(',', ' ').split()); return bad + [f'a name on the rota: {names}'] * bool(names), len(w)
def report():
    # what moves about has three places and is only ever in one of them
    refs = [r for r in L.REFS if inside(r) and not (r['id'] or '').startswith('TM_X_') and not re.match(r'TM_Moved\w*_[12]$', r['id'] or '')]; R = {r['id']: r for r in L.REFS if r['id']}; home = navmesh.load()['house']
    a = sleeping(R, home); b, d, e = standing(R, home); c, had, mb = room(refs); f, words = rota()
    return [("servants' hall", a + b + c + f, f'eight beds with a place beside each and something to lie in it, none there by itself; ten places to stand, {e:.0f} apart or more, and five seats, {d:.0f} apart, all to be walked to and none in line with a door; ' + ', '.join(f'stage {k}: {v[1]} triangles in {v[0]} pieces' for k, v in had.items()) + f'; {mb:.2f} MB; a rota of {words} words')]
if __name__ == '__main__':
    for n, b, t in report(): print(n, '-', t); [print('  ', x) for x in b]
