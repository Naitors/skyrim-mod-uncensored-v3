"""Is it ever empty? From everywhere he can stand in the home, something to use or look at is within three metres, and no bare wall is
wider than four. At every one of the four stages. In the ruin, snow, ice and fallen stone count. A floor, a wall, a ceiling, the
panelling or the paint on a wall don't count as things: panelling only stops a wall from being bare."""
import json, math, sys
import numpy as np
import walk
from solid import L, World, prop_of
import castle as C, dress, house_layout as H, castle_view as V, annex
NEAR, WALL = 210., 280.
DONE = ['H', 'LQ', 'FG', 'SW', 'ST', 'CR', 'WL', 'G', 'T', 'TW', 'O', 'BA', 'HW', 'Q1', 'Q1b', 'Q1c', 'Q2', 'Q2b', 'S3', 'S3b'] + [r for m in annex.each() for r in getattr(m, 'DONE', [])]  # the rooms that are furnished: all of them, in the end
SURFACE = {'skin_', 'ceil_', 'wainscot_', 'painted_', 'wainscot', 'painted', 'kceil_', 'svwall_', 'outerwall'}; NOT = {'floorline', 'floorring', 'snowflat', 'seaday', 'seanight', 'trailmark'} | {a + b for a in ('seaday_', 'seanight_') for b in ('ba', 'sw', 'lq', 'wl', 'to')}
EMPTY = {k for k, v in json.load(open('build/props.json')).items() if not v['tris']}; SURFACE |= EMPTY; NOT |= EMPTY  # nothing to look at: a place to hear or to press. What is seen there is melted into the room
WALLS = {'BA': [], 'S3': [], 'H': [('x0', 0), ('x1', 0), ('y0', 0), ('y1', 0), ('x0', C.DECK), ('x1', C.DECK), ('y1', C.DECK)]}
START = {'A': (0, 300, 0), 'B0': (0, 780, 0), 'B': (0, 1000, 0), 'B1': (0, 1860, 0), 'B2': (0, 2084, 0), 'C': (700, 1500, 0), 'D1': (0, 2340, 0), 'D': (0, 2700, 0), 'D2': (0, 3100, 0), 'F': (0, 3500, 0), 'BA': (-3930, 1392, 0), 'Q1b': (-3700, -685, 0), 'Q1c': (-4200, -400, 0), 'Q2': (-2560, 3300, 0), 'Q2b': (-1800, 3948, 0), 'S3': (-1044, 1300, 0), 'S3b': (-1300, 248, C.DECK)}
def openings(a, s, z):
    "Doorways, windows and links in one wall of a room, as stretches along it."
    r = L.REGIONS[a]; k = 'x0 x1 y0 y1'.split().index(s); o = k ^ 1; lo, hi = (2, 3) if k < 2 else (0, 1); out = [(w['at'] - w['w'] / 2, w['at'] + w['w'] / 2) for w in C.WINDOWS if w['n'] == a and w['side'] == s and w['top'] > z + 30 and w['sill'] < z + 330]
    for n, q in L.REGIONS.items():
        if n != a and abs(q[o] - r[k]) < 2 and q[hi] > r[lo] and q[lo] < r[hi] and C.Z0.get(n, 0) < z + 150 and q[4] > z + 60: out.append((q[lo], q[hi]))
    return out
DEEP = ['A', 'B0', 'B', 'B1', 'B2', 'C', 'D1', 'D', 'D2', 'F']  # the way below, which heals by itself
def sets(k, rooms): return V.below(k) | {'floors', 'skyday'} if rooms == DEEP else V.state(k) if rooms == ['H'] else V.state(k, rs=k)
def on_at(stage, rooms=['H']): s = sets(stage, rooms); return lambda r: (r['sw'] in s) if r.get('sw') else r['on'] or bool(r.get('wing'))


def named(p): p = p if isinstance(p, str) else p[1] if p[0] == 'as_' else p[0]; return p if isinstance(p, str) else p[0]
def things(stage, on, on_):
    "Everything there to look at or use, as boxes: x0, y0, x1, y1, z0, z1; and whether it only covers a wall."
    out = []
    for i in dress.ITEMS:
        if not dress.there(i['st'], stage, on_): continue
        n = named(i['prop'])
        if n in NOT: continue
        out.append((*dress.footprint(i), n in SURFACE, n))
    for r in L.REFS:
        p = prop_of(r)
        if not on(r) or 'actor' in r: continue
        if p and p != 'blocker' and not p.startswith('d_') and p not in NOT:
            q = dict(prop=p, x=r['x'], y=r['y'], z=r['z'], h=r['h'], s=r['scale']); out.append((*dress.footprint(q), False, p))
        elif (v := r['base'].split('/')[-1]) in H.VAN: a, b, z = H.VAN[v]; w = max(a, b); out.append((r['x'] - w, r['y'] - w, r['x'] + w, r['y'] + w, r['z'], r['z'] + z, False, v))
    return out


def stage(a):
    "-> [what is empty], how many places were tried"
    k, rooms = a; on = on_at(k, rooms); w = World(on=on); T = things(k, on, sets(k, rooms)); bad = []; n = 0; far_ = 0.
    B = np.array([t[:6] for t in T if not t[6]]); names = [t[7] for t in T if not t[6]]
    for a in rooms:
        r = L.REGIONS[a]; f = walk.floors(w, r[0] - 60, r[1] + 60, r[2] - 60, r[3] + 60); P, ok = walk.spread(f, [(C.HX1 - 80, 1392, 0), (C.HCX, 820, 400)] if a == 'H' else [START.get(a) or (*V.VIEWS[a.lower() + '_in'][0][:2], C.Z0.get(a, 0))]); P = P[ok]
        P = P[(P[:, 0] > r[0]) & (P[:, 0] < r[1]) & (P[:, 1] > r[2]) & (P[:, 1] < r[3])]; n += len(P); d = np.full(len(P), 1e9)
        for b in B:
            if b[2] < r[0] - 60 or b[0] > r[1] + 60 or b[3] < r[2] - 60 or b[1] > r[3] + 60: continue
            z = (b[4] < P[:, 2] + 330) & (b[5] > P[:, 2] - 40); q = np.hypot(np.maximum(np.maximum(b[0] - P[:, 0], P[:, 0] - b[2]), 0), np.maximum(np.maximum(b[1] - P[:, 1], P[:, 1] - b[3]), 0)); d = np.where(z, np.minimum(d, q), d)
        far_ = max(far_, d.max() if len(d) else 0); e = P[d > NEAR]
        while len(e): c = e[0]; m = np.linalg.norm(e - c, axis=1) < 160; bad.append(f'stage {k}: {a} is empty round {e[m].mean(0).round()} ({m.sum()} places)'); e = e[~m]
        for s, z in WALLS.get(a, [(s, C.Z0.get(a, 0)) for s in ('x0', 'x1', 'y0', 'y1')]):
            v = r['x0 x1 y0 y1'.split().index(s)]; j = 0 if s[0] == 'x' else 1; lo, hi = (r[2], r[3]) if j == 0 else (r[0], r[1])
            cover = [(o[0], o[1]) for o in openings(a, s, z)]
            for t in T:
                if t[5] < z + 30 or t[4] > z + 330: continue
                g = 100 if t[7] == 'greathearth' else 45  # it stands before the chimney breast
                if (t[j] - g < v < t[j + 2] + g): cover.append((t[1 - j], t[3 - j]))
            cover = [(max(x, lo), min(y, hi)) for x, y in cover if y > lo and x < hi]
            u = lo
            for x, y in sorted(cover) + [(hi, hi)]:
                if x - u > WALL: bad.append(f'stage {k}: {a}, wall {s} at height {z}: bare from {u:.0f} to {x:.0f}')
                u = max(u, y)
    return bad, n, far_


LOOSE = ('sunbeams', 'moonbeams', 'sun_', 'moon_', 'mist_', 'wakeflame', 'wisps_', 'shaft', 'glyphlight', 'nightvault_', 'shiplights', 'gravecandles_', 'gravegifts_', 'reliefice_', 'rootflowers_', 'roots_', 'litter_', 'stones_', 'runner_', 'hallsnow', 'veil', 'rug_', 'drift_', 'snow', 'icicle', 'tablerunner', 'stairrunner_', 'stairsnow_', 'railgreen', 'trail', 'floor', 'furrug', 'braidrug', 'flame', 'sheet', 'quilt', 'gilding_', 'floatcandles', 'ghostcandles', 'watcherhead', 'move', 'seaday', 'seanight', 'tarp', 'glowcaps', 'stoveglow', 'orrerylight', 'treelights', 'treesnow', 'treeleaves', 'treebloom', 'fallice', 'fallwater', 'poolice', 'poolwater', 'kmeal', 'kbake', 'kbook', 'ksteam')
MEANT = {frozenset(q) for q in (('bathslippers', 'bathmat'), ('shiplamps', 'longship_'), ('wardenlight', 'watcher'), ('greathearth', 'basket_'), ('slab', 'surround'), ('goldpile', 'heap_'), ('hat_fine', 'hatrack'), ('ledge', 'nicheframe_g'), ('pool', 'fallrock'), ('trellis_', 'bed_'), ('trellis_', 'pottingbench'), ('trellis_', 'bracketbasket_'), ('buttresses', 'cliff'), ('hoard4', 'hoard5'), ('hoard2', 'hoard3'), *((n, 'oldtree') for n in ('bed_', 'pool', 'gardenlamp_', 'gardenbench', 'lantern_')),  # its branches are over all of these
    ('plasterfall', 'house_plaster'), ('bolteddoor', 'house_plaster'), ('bolteddoor', 'plasterfall'), ('armlow', 'chesstable'), ('coalglow', 'house_bloomery'), ('registerpages', 'registerstand'), ('row_', 'oak_settle'), ('boxlid', 'boxlid'), ('boxlid', 'house_longbox'), ('brazier', 'brazierfire'), ('dipbeam', 'dips_full'), ('dipbeam', 'dips_half'), ('dipbeam', 'dips_few'), ('row_', 'seedchest'), ('cords', 'wonkies'), ('bellcloth', 'bellstand'), ('fountainfall', 'wallfountain'), ('welllid', 'welllid'), ('shells', 'welllid'), ('letters0', 'house_dressingtable'), ('letters1', 'house_dressingtable'), ('letters2', 'house_dressingtable'), ('wineglass', 'bottlesill'), ('emptybottle', 'bottlesill'), ('redbottle', 'bottlesill'), ('wonkies', 'wonky0'), ('wonkies', 'wonky1'), ('wonkies', 'wonky2'), ('brickdoor_bed', 'tframe_96_192'), ('brickdoor_smithy', 'tframe_96_192'), ('brickstack', 'winerack'), ('hobkettle', 'greathearth'), ('pothooks', 'greathearth'), ('oak_armchair', 'oak_long'), ('settlequilt', 'oak_settle'), ('stormpane', 'house_windowseat'), ('supper', 'breakfast'), ('supper', 'housecandle'), ('supper', 'nodrip'), ('supper', 'candlecluster'), ('tapestry3', 'winerack'), ('wardenlight', 'warden'),
    ('sealeaf_shut', 'seadoors'), ('iceshape', 'fallrock'), ('iceblank', 'fallrock'), ('iceblank', 'iceshape'),  # the leaf hangs in its frame; what is frozen in there is in the rock, and is there with a shape or without one, never both
    ('ringhandle', 'welllid'),  # the ring is on the lid, wherever the lid is
    ('sentinel', 'frame_280_490'), ('sentinel_whole', 'frame_280_490'))}  # looked at one by one: a chair under a table, a quilt on its settle, a bird over a rack, a stone guard in the opening of the front door, which is 280 wide
APART = {'buttresses'}  # several things far from each other in one mesh: each is looked at by itself, or the empty air between them would count as full
def bodies(i):
    "The one thing it is, or the several, each with its own outline."
    if i['prop'] not in APART: return [i]
    V = np.asarray(dress.mesh(i['prop']).all_tris(), float).reshape(-1, 3); V = V[V[:, 0].argsort()]; return [dict(i, box=(v.min(0), v.max(0))) for v in np.split(V, np.flatnonzero(np.diff(V[:, 0]) > 40) + 1)]
def corners(i):
    lo, hi = i.get('box') or dress.know(i['prop'])[2:]
    if i.get('lean'):  # it leans on something: what counts is the room it takes up like that, not lying flat
        import solid
        Q = np.array([(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], float) @ (np.linalg.inv(solid.turn(dict(h=i['h']))) @ solid.turn(dict(h=i['h'], **i['lean']))).T; lo, hi = Q.min(0), Q.max(0)
    a = math.radians(i['h']); s = i['s']; return np.array([(i['x'] + s * (x * math.cos(a) + y * math.sin(a)), i['y'] + s * (y * math.cos(a) - x * math.sin(a))) for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))]), i['z'] + lo[2] * s, i['z'] + hi[2] * s
MEANT |= {frozenset(('lantern', 'lampchain'))}  # its ring hangs in the last link
HOLD = {'bshelf_64', 'bshelf_96', 'bshelf_130', 'alcove', 'dollcase', 'boltshelf'}  # made to have things in them
def stem(p): return p.rstrip('0123456789').split('_')[0]
def deep(P, Q):
    "How far two leaning rectangles stand in each other."
    m = 1e9
    for R in (P, Q):
        for k in (0, 1): e = R[k + 1] - R[k]; n = np.array([-e[1], e[0]]) / max(np.linalg.norm(e), 1e-9); a, b = P @ n, Q @ n; m = min(m, min(a.max(), b.max()) - max(a.min(), b.min()))
    return m
def jumble(a, least=7.):
    "Furniture standing in other furniture, at one stage."
    k, rooms = a; on = on_at(k, rooms); on_ = sets(k, rooms); A = []; R = [L.REGIONS[n] for n in rooms]; in_ = lambda x, y, z: any(r[0] - 50 < x < r[1] + 5 and r[2] - (n != 'H') * 5 < y < r[3] + (n != 'H') * 5 and C.Z0.get(n, 0) - 20 < z < r[4] for n, r in zip(rooms, R))
    for i in dress.ITEMS:
        if dress.there(i['st'], k, on_) and in_(i['x'], i['y'], i['z']): A.append(i)
    for r in L.REFS:
        p = prop_of(r)
        if not k and 'H' not in rooms and not r.get('sw') and p not in ('welllid', None): continue  # what the script brings later is not in a room nobody has lit
        if p and p != 'blocker' and not p.startswith('d_') and on(r) and 'actor' not in r and in_(r['x'], r['y'], r['z']): A.append(dict(prop=p, x=r['x'], y=r['y'], z=r['z'], h=r['h'], s=r['scale'], lean={q: r[q] for q in ('ax', 'ay') if r.get(q)}))
    A = [q for i in A for q in bodies(i)]; n = lambda i: named(i['prop']); A = [i for i in A if n(i) not in SURFACE and not n(i).startswith(LOOSE)]; X = [corners(i) for i in A]; bad = []
    for a in range(len(A)):
        for b in range(a):
            z = min(X[a][2], X[b][2]) - max(X[a][1], X[b][1])
            if z < 3 or np.hypot(A[a]['x'] - A[b]['x'], A[a]['y'] - A[b]['y']) > 900: continue
            d = deep(X[a][0], X[b][0]); flat = min(np.ptp(X[a][0], 0).min(), np.ptp(X[b][0], 0).min())
            if frozenset((n(A[a]), n(A[b]))) in MEANT or (n(A[a]) in HOLD) != (n(A[b]) in HOLD): continue
            if z > 3 and math.dist([A[a][q] for q in 'xyz'], [A[b][q] for q in 'xyz']) < 6 and stem(n(A[a])) == stem(n(A[b])): continue  # one thing in several states, never two of them at once
            if d > least and d > .3 * min(flat, 24): bad.append(f"stage {k}: {n(A[a])} at {A[a]['x']:.0f}, {A[a]['y']:.0f} stands {d:.0f} in {n(A[b])} at {A[b]['x']:.0f}, {A[b]['y']:.0f}")
    return bad
def everything(stages=(0, 1, 2, 3)):
    from multiprocessing import Pool
    more = [n for n in DONE if n != 'H']; T = [(k, q) for q in (['H'], more, DEEP) if q for k in stages]
    with Pool(4) as p: R = p.map(stage, T, 1); J = p.map(jumble, T, 1)
    dress.remember(); return [b for r in R for b in r[0]] + [b for r in J for b in r], f"from {sum(sorted(r[1] for r in R)[:len(R) // 4])} to {sum(sorted(r[1] for r in R)[-(len(R) // 4):])} places to stand in {len(DONE)} furnished rooms and {len(DEEP)} places below, at four stages: something within {max(r[2] for r in R) / 70:.1f} m of every one, no bare wall wider than 4 m, nothing standing in anything else"
if __name__ == '__main__' and 'jumble' in sys.argv:
    s = {}; [s.setdefault(b.split(': ', 1)[1], []).append(k) for q_ in (['H'], [n for n in DONE if n != 'H'], DEEP) if 'below' not in sys.argv or q_ is DEEP for k in range(4) for b in jumble((k, q_))]; dress.remember(); [print(v, q) for q, v in sorted(s.items())]
elif __name__ == '__main__': b, t = everything(); print(t); print('\n'.join(b))
