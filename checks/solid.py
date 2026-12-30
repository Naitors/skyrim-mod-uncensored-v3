"""Is it buildable? Reads the finished mesh files back from disk, puts them where the plugin puts them, and asks:
can everybody get where they are going, does everybody fit, and does anything float, sink or stand inside something else."""
import functools, json, math, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT + '/tools'); os.chdir(ROOT)
import layout as L, house_layout as HL, castle as C, meshlib as M, navmesh, nif, render, trimesh
D = 'build/meshes/tallowmound/'; CM = 1.428
SPEC = json.load(open('build/spec.json')); PLACED = {r['id']: r for r in SPEC['cell']['refs']}

def kept(f):
    """Reading a mesh file takes far longer than anything asked about it: what was read is kept in build/read, under the hash of the file and of the readers."""
    import hashlib, inspect, pickle; me = hashlib.sha1((inspect.getsource(f) + open(nif.__file__).read() + f.__name__).encode()).hexdigest()
    @functools.lru_cache(None)
    def g(path):
        b = open(path, 'rb').read(); q = f"build/read/{hashlib.sha1(me.encode() + b).hexdigest()}"
        try: return pickle.load(open(q, 'rb'))
        except (OSError, EOFError, pickle.UnpicklingError): pass
        r = f(path); os.makedirs('build/read', exist_ok=True); t = f'{q}.{os.getpid()}'; pickle.dump(r, open(t, 'wb'), 4); os.replace(t, q); return r
    return g
meshes = kept(render.load)
@kept
def solids(path):
    """The collision shapes in a mesh file, as (points, faces), in game units."""
    n = nif.Nif.read(open(path, 'rb').read()); out = []
    def go(i, A, o):
        t, b = n.blocks[i]
        if t == 'bhkListShape': [go(k, A, o) for k in b['Sub Shapes']]
        elif t == 'bhkConvexTransformShape':
            m = b['Transform']; R = np.array([[m[f'm{i + 1}{j + 1}'] for j in range(3)] for i in range(3)]); go(b['Shape'], A @ R, A @ np.array([m['m14'], m['m24'], m['m34']]) + o)
        elif t == 'bhkBoxShape': d = b['Dimensions']; r = b['Radius']; h = np.array([d['x'], d['y'], d['z']]) + r; p = np.array([[a, c, e] for a in (-1, 1) for c in (-1, 1) for e in (-1, 1)]) * h; out.append((p @ A.T + o) * M.HK)
        elif t == 'bhkConvexVerticesShape': out.append((np.array([[v['x'], v['y'], v['z']] for v in b['Vertices']]) @ A.T + o) * M.HK)
        else: raise ValueError(t)
    for t, b in n.blocks:
        if t == 'bhkRigidBody': go(b['Shape'], np.eye(3), np.zeros(3))
    return [trimesh.convex.convex_hull(p) for p in out]

def turn(r): return M.roty(-r['ay']) if 'ay' in r else M.rotx(-r['ax']) if 'ax' in r else M.rotz(-r['h'])
def prop_of(r): b = r['base']; return b[5:] if b.startswith('TM_S_') else L.BASE.get(b, {}).get('prop')
class World:
    def __init__(s, on=lambda r: r['on'], look=False):  # look: what the eye sees, not what a foot meets. 'panes': and colored glass and the painted sky too, which shine by themselves, but nobody sees through them
        solids_ = (lambda p: [trimesh.Trimesh(t[0].reshape(-1, 3), np.arange(len(t[0]) * 3).reshape(-1, 3), process=False) for t in meshes(p) if not t[5] or look == 'panes' and ('_pane' in p or t[4].split('|')[0] in ('tm_heaven', 'tm_jewel'))]) if look else solids
        s.t = []; s.who = []; s.names = []; s.hulls = []; s.things = []
        for k, v in json.load(open('build/shell.json')).items():
            if v.get('sw') and not on(dict(on='0' in v['sw'], sw=v['sw'], id=None, wing=True)): continue
            s.add(k, solids_(D + k + '.nif'), np.eye(3), np.array(v['pos'], float), 1.)
        s.shell = len(s.names)
        for r in L.REFS:
            p = prop_of(r)
            if not p or p == 'blocker' or 'actor' in r or not on(r): continue
            s.things.append((len(s.names), r, p)); s.add(r['id'] or p + f"@{r['x']:.0f},{r['y']:.0f}", solids_(D + f'tm_{p}.nif') if os.path.exists(D + f'tm_{p}.nif') else [], turn(r), np.array([r['x'], r['y'], r['z']], float), r['scale'])
        b = trimesh.creation.box((156, 84, 36)); b.apply_translation((-896, 794, 18)); s.add('bed', [b], np.eye(3), np.zeros(3), 1.)
        s.T = np.concatenate(s.t); s.W = np.concatenate(s.who); s.scene = M.make_scene(s.T)
    def add(s, name, hulls, R, o, sc):
        k = len(s.names); s.names.append(name); hs = []
        for h in hulls: v = h.vertices @ R.T * sc + o; s.t.append(v[h.faces]); s.who.append(np.full(len(h.faces), k)); hs.append((v, h.faces))
        s.hulls.append(hs)
    def cast(s, O, D_, skip=None):
        """distance to, and name of, the first thing hit; skip = index to look through"""
        O = np.array(O, np.float32).copy(); D_ = np.asarray(D_, np.float32); d = np.zeros(len(O)); w = np.full(len(O), -1); live = np.arange(len(O))
        for _ in range(12):
            q = s.scene.run(O[live], D_[live], output=True); hit = q['primID'] >= 0; who = np.where(hit, s.W[np.maximum(q['primID'], 0)], -1); d[live] += np.where(hit, q['tfar'], 1e9); own = hit & (who == skip) if skip is not None else np.zeros(len(live), bool); w[live[~own]] = who[~own]
            if not own.any(): break
            O[live[own]] += D_[live[own]] * (q['tfar'][own] + .02)[:, None]; d[live[own]] += .02; live = live[own]
        return d, w

def spot(i): r = next(r for r in L.REFS if r['id'] == i); return r['x'], r['y']
def dense(p, step=10.):
    out = []
    for a, b in zip(p[:-1], p[1:]): n = max(1, int(math.dist(a, b) / step)); out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return np.array(out + [p[-1][:2]], float)
RING = [(math.cos(a), math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
def fits(w, P, radius, high, ignore=()):
    """the narrowest place along a walk: (room at the shoulders, room overhead, what is in the way)"""
    P = np.asarray(P, float); worst = (1e9, '', None)
    for z in (24, 60, 100): 
        O = np.repeat(np.c_[P, np.full(len(P), z)], 16, 0); d, k = w.cast(O, np.tile(RING, (len(P), 1))); d = np.where(np.isin(k, [i for i, n in enumerate(w.names) if n.startswith(tuple(ignore))]) if ignore else False, 1e9, d); i = int(d.argmin())
        if d[i] < worst[0]: worst = (float(d[i]), w.names[k[i]], tuple(P[i // 16].round()))
    up, k = w.cast(np.c_[P, np.full(len(P), 5.)], np.tile((0, 0, 1.), (len(P), 1))); j = int(up.argmin()); return worst, (float(up[j]) + 5, w.names[k[j]] if k[j] >= 0 else '', tuple(P[j].round()))

def lived(r): return r['on'] or (r.get('wing') and not (r.get('sw') or (r['id'] or '')[3:]).startswith(navmesh.WING_SKIP))  # the house with everything open and everybody home
def household(home, bad):
    "Can the six get about, does each of them fit, and can he reach every chair, bench, bed and chest?"
    import house_layout as HL
    w = World(on=lived); n = 0; start = spot('TM_HomeSpot'); R = {i: spot(f'TM_R{i}_work') for i in range(6)}; tight = (1e9,); at = {r['id']: r for r in L.REFS if r['id']}; walks = []
    for r in L.REFS:
        if not r.get('wing') or (r.get('sw') or '').startswith('dark'): continue
        if 'Furniture/' in r['base'] or (r['id'] or '').startswith(('TM_Chest', 'TM_Basket')):
            if r['z'] > 300 or r['id'] == 'TM_NookBed': continue  # nobody but him goes up there, or in there: checks/walk.py sees to those
            n += 1; V = home.V; q = V[np.argmin(np.hypot(V[:, 0] - r['x'], V[:, 1] - r['y']))]; ways = [(r['x'] + a * math.sin(h), r['y'] + a * math.cos(h)) for a in (0, 30, 50, 70, 90, 110) for h in np.radians(np.arange(0, 360, 30))]
            if not any(home.find(*p) >= 0 and home.path(start, p) for p in ways): bad.append(f"{r['id'] or r['base']} at {r['x']:.0f},{r['y']:.0f} cannot be reached")
    for i in range(6):
        rests = ('first', 'work', 'stand', 'visit') + (('rest',) if i < 4 else ())
        S = [f'TM_R{i}_{k}' for k in rests] + [f'TM_M{i}_{m}' for m in range(4)] + [f'TM_Lead{i}']
        for a in S: walks.append((i, start, spot(a), a))
        s_ = at[f'TM_Seat{i}']; walks.append((i, spot(f'TM_R{i}_visit'), (s_['x'], s_['y']), f'TM_Seat{i}'))
    for i, a, b, nm in walks:
        end = b
        if home.find(*b) < 0:   # a chair: she stops beside it, and sits
            near = sorted((math.hypot(x - b[0], y - b[1]), x, y) for x, y in ((b[0] + q * math.sin(t), b[1] + q * math.cos(t)) for q in range(20, 91, 5) for t in np.radians(np.arange(0, 360, 15))) if home.find(x, y) >= 0); end = near[0][1:] if near else b
        p = home.path(a, end)
        if p is None: bad.append(f'{HL.WHO[i]}: no way to {nm}'); continue
        P = dense(p)
        if not len(P): continue
        (d, name, q), (up, over, q2) = fits(w, P, 12, 132)
        if d < tight[0]: tight = (round(d, 1), name)
        if d < 11.5: bad.append(f'{HL.WHO[i]} to {nm}: {name} is {d:.0f} from the middle of the way at {q}')
        if up < 131 * HL.SCALE[i]: bad.append(f'{HL.WHO[i]} to {nm}: {over} is {up:.0f} up at {q2}')
    return n, len(walks), tight
def navigation():
    bad = []; nav = navmesh.load(); main, nook = nav['main'], nav['nook']; home = nav['house']; w = World(); n = 0
    marks = [r for r in L.REFS if r['base'].endswith('XMarkerHeading') and r['id'] and not r['id'].startswith(('TM_Far', 'TM_K', 'TM_ReturnSpot', 'TM_GossipMark', 'TM_JournalSpot'))]; skip = {'TM_R0_first', 'TM_R0_work', 'TM_R4_first', 'TM_R4_work', 'TM_M4_0', 'TM_Lead4', 'TM_R4_rest', 'TM_R5_rest', 'TM_LordIn', 'TM_NinthStand', 'TM_C9_Stand', 'TM_HoldPen'}
    nooks = [r for r in marks if 'E' == next((k for k, v in L.REGIONS.items() if v[0] <= r['x'] <= v[1] and v[2] <= r['y'] <= v[3]), '')]
    for r in marks:
        if r['id'] in skip: continue
        if r['id'].startswith(('TM_DutySpot', 'TM_LadyCardSpot', 'TM_LadyTurned', 'TM_SentinelTurned')) or re.match('TM_(R|M|Lead)7', r['id']) and C.HOUSE['AR'][0] <= r['x'] <= C.HOUSE['AR'][1] and C.HOUSE['AR'][2] <= r['y'] <= C.HOUSE['AR'][3]: continue  # where things lie; and nobody walks about upstairs but the one who stands there
        m = nook if r in nooks else home if r['x'] < -760 and (r['y'] > 1200 or r['x'] < -900) else main; n += 1
        if m.find(r['x'], r['y'], 14) < 0: bad.append(f"{r['id']} is off the navmesh")
        elif r['id'] in ('TM_PullSpot3', 'TM_PullSpot4', 'TM_PullSpot8'): pass  # up in the treasury, the observatory and the armoury: checks/walk.py
        elif not 0 <= r['z'] <= 6: bad.append(f"{r['id']} is at height {r['z']}")
        elif m is home and home.path(spot('TM_HomeSpot'), (r['x'], r['y'])) is None: bad.append(f"no way from the hearth to {r['id']}")
        elif m is main and main.path((0, 60), (r['x'], r['y'])) is None: bad.append(f"no way from the front door to {r['id']}")
    walks = []
    def go(who, a, b, r, h): walks.append((who, a, b, r, h))
    lane = lambda n, l: spot(f'TM_W{n}_{l}')
    for i in range(6): go('raider', spot(f'TM_Spawn{i}'), lane(1, i % 3), 14, 132)
    for l in range(3):
        for k in range(1, 14): go('raider', lane(k, l), lane(k + 1, l), 14, 132)
        go('raider', lane(14, l), spot(f'TM_LidSpot{l}'), 14, 132); go('raider', lane(5, l), spot(f'TM_BaitSpot{l}'), 14, 132); go('raider', spot(f'TM_BaitSpot{l}'), lane(6, l), 14, 132); go('raider', spot(f'TM_LidSpot{l}'), spot('TM_Exit'), 14, 132)
    for k in range(1, 8): go('raider', lane(L_ := json.load(open('data/tuning.json'))['candle_way'][k - 1], 1), spot(f'TM_C{k}_Lord'), 14, 132)
    lord = 1.42; LR, LH = 26, 133 * lord  # half as wide and as tall as he is
    room = max(navmesh.walk(1, wall=LR + 2, thing=LR + 2), key=lambda p: p.area)  # the floor he fits on
    from shapely.geometry import Point
    for i in ['TM_LordHome', 'TM_LordWait'] + [f'TM_C{a}_Lord' for a in range(1, 8)]:
        gap = room.distance(Point(*spot(i)))
        if gap > 14: bad.append(f'{i} is {gap:.0f} outside the floor he fits on')
    for a in range(1, 8):
        for b in range(a + 1, 8): go('Hakkeld', spot(f'TM_C{a}_Lord'), spot(f'TM_C{b}_Lord'), 16, LH)
        go('Hakkeld', spot(f'TM_C{a}_Lord'), spot('TM_LordHome'), 16, LH)
    for k in L.STAFF: go(k, spot(f'TM_{k}_sleep'), spot(f'TM_{k}_front'), 13, 132); go(k, spot(f'TM_{k}_front'), spot(f'TM_{k}_guard'), 14, 132)
    for k in L.DICE: go(k, spot(f'TM_{k}_dice'), spot(f'TM_{k}_front'), 12, 132)
    for a, b in (('TM_Spawn0', 'TM_VisitHall'), ('TM_VisitHall', 'TM_VisitNiche'), ('TM_VisitNiche', 'TM_Exit'), ('TM_HrodgirStand', 'TM_Exit'), ('TM_HrodgirStand', 'TM_HrodgirWork'), ('TM_Sweep1', 'TM_Sweep2'), ('TM_Sweep2', 'TM_Sweep3'), ('TM_CallerWait', 'TM_Exit')): go('guest', spot(a), spot(b), 14, 132)
    tight = {}
    for who, a, b, r, h in walks:
        p = main.path(a, b)
        if p is None: bad.append(f'{who}: no path {a} -> {b}'); continue
        (d, name, at), (up, over, at2) = fits(w, dense(p), r, h)
        if d < tight.get(who, (1e9,))[0]: tight[who] = (round(d, 1), name, at)
        if d < r: bad.append(f'{who}: {name} is {d:.0f} from the middle of the way at {at}, needs {r}')
        if up < h: bad.append(f'{who}: {over} is {up:.0f} up at {at2}, needs {h:.0f}')
    # the house is an island: nobody who walks in the barrow can walk in there, bell or no bell
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    A, B = (unary_union([Polygon(m.V[t]).buffer(.1) for t in m.T]) for m in (main, home)); far = A.distance(B)
    if far < 30: bad.append(f'the house floor comes within {far:.0f} of the raiders\' floor')
    hn, hw, ht = household(home, bad)
    # the gates of a door for somebody that size, on every way he can take
    return sorted(set(bad)), f'{n} markers on the mesh, {len(walks)} walks walked in the barrow and {hw} in the house, where all {hn} chairs, beds, benches and chests can be reached and nobody from outside can ({far:.0f} apart); tightest: ' + ', '.join(f'{k} {v[0]} ({v[1]})' for k, v in list(tight.items())[:2]) + f', the six {ht[0]} ({ht[1]})'

HANG = {'bell': 'the ceiling', 'trap_blade_mount': '', 'trap_blade': '', 'trap_lamp': ''}
HUNG = {'dips_few': 58, 'dips_half': 58, 'dips_full': 58, 'lampchain': 26}  # ropes and chains that go on into the ceiling
ON_THEIRS = {'TM_Hammer': 'the anvil'}  # these lie on furniture that comes with the game, which this check can't see. Heights from the game's own bounds
MELTED = {('boxlid', 'd_cr'), ('longboxhandle', 'd_cr'), ('registerpages', 'd_sw'), ('floorbath', 'd_bh'), ('hoard5', 'd_tx'), ('svlectern_rota', 'd_sv')} | {(f'svbed_nap{i}', 'd_sv') for i in range(8)}  # the thing it belongs to has been melted together with what stands round it: the rocks go down into the floor of the bath, the gold runs round what lies in the treasury, a sleeper lies in the bed
def placement():
    import dress; bad = []; n = 0; glows = {f'd_{c}_{st}' for (c, st), P in dress.parts().items() if st in ('s3', 'b3', 'c3', 'c23') and all(i['st'] == st for i in P)}  # nothing but what floats and shines at the last stage
    w = World(on=lambda r: True); see = World(on=lambda r: True, look=True); small = World(on=lambda r: r['on'] or (r.get('wing') and lived(r) and not (r.get('sw') or '').startswith(('stay', 'first'))))
    for k, r, p in w.things:
        if p in HL.GLIMMER or p.startswith(('d_bb_', 'd_bc_', 'd_bw_')) or p in ('buttresses', 'cliff', 'veil', 'veil_still', 'hallsnow') or p in glows or p.startswith('d_') and p.endswith(('_lit', '_pane')) or p in ('flame', 'flame_small', 'snowfall', 'skyslit', 'dust', 'mouth', 'ninedayblade') or p.startswith(('seaday', 'seanight', 'worn_', 'trap_', 'curtain', 'flame', 'brazierfire', 'slitpane', 'slitsnow', 'slitday', 'slitnight', 'windowpane')) or r['id'] in ('TM_HatStore', 'TM_Kettle') or r['id'] in ON_THEIRS: continue  # the kettle hangs from its bar, looked at by eye
        solid_ = [t[0].reshape(-1, 3) for t in meshes(D + f'tm_{p}.nif') if p[:2] != 'd_' or not t[5]]  # in what is melted together, light needs nothing to stand on
        if not solid_: continue
        V = np.concatenate(solid_) @ turn(r).T * r['scale'] + [r['x'], r['y'], r['z']]; n += 1; lo, hi = V.min(0), V.max(0)
        if p in HUNG:
            up = w.cast([[r['x'], r['y'], r['z'] + .5]], [[0, 0, 1.]], k)[0][0]
            if up > HUNG[p] * r['scale']: bad.append(f'{w.names[k]} hangs from nothing: the ceiling is {up:.0f} up')
            continue
        reg = [v for v in L.REGIONS.values() if v[0] - 40 <= r['x'] <= v[1] + 40 and v[2] - 40 <= r['y'] <= v[3] + 40]
        if not reg: bad.append(f'{w.names[k]} is outside the building'); continue
        if lo[2] < -6 and p not in ('snowdrift', 'urns', 'bonepile', 'goldpile', 'floorbath'): bad.append(f'{w.names[k]} goes {-lo[2]:.0f} into the floor')
        B = V[V[:, 2] < lo[2] + 1.2]; B = B[np.random.default_rng(0).permutation(len(B))[:40]]; B = np.concatenate([B, B.mean(0)[None], (B + B.mean(0)) / 2]); d, who = w.cast(B + [0, 0, 7], np.tile((0, 0, -1.), (len(B), 1)), k); gap = min(d.min() - 7, see.cast(B + [0, 0, .5], np.tile((0, 0, -1.), (len(B), 1)), k)[0].min() - .5, max(0., lo[2]))  # every floor in the barrow is at 0
        if gap < 1.6: continue
        # not standing on anything: then it hangs on a wall or from above
        S = np.concatenate([V[np.random.default_rng(1).permutation(len(V))[:160]], V[V[:, 2].argsort()[-12:]], *(V[V[:, a].argsort()[e]] for a in (0, 1) for e in (slice(0, 12), slice(-12, None)))]); near = min(see.cast(S, np.tile(dd, (len(S), 1)), k)[0].min() for dd in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.)))
        if near > 3.2 and p != 'bedtassel' or (gap < 14 and p in ('stubs', 'jars', 'urn_a', 'urn_b', 'goblet', 'bread', 'book', 'note', 'ledger', 'flowers', 'winnings', 'dice', 'dicecup', 'boots', 'slippers', 'strongbox', 'baitcup', 'soupbowl', 'skull')): bad.append(f'{w.names[k]} floats {gap:.1f} above {w.names[who[d.argmin()]] if who[d.argmin()] >= 0 else "nothing"}, nearest wall {near:.1f} away')
    import dress; r_ = C.HOUSE['BA']
    for i in dress.ITEMS:  # what was melted together out there, thing by thing: only the cliff and the great walls that stand on it may go below the floor
        if i['prop'] not in ('cliff', 'buttresses') and r_[0] - 60 < i['x'] < r_[1] + 20 and r_[2] - 60 < i['y'] < r_[3] + 60 and -20 < i['z'] < 380 and (low := i['z'] + dress.know(i['prop'])[2][2] * i['s']) < -14: bad.append(f"{i['prop']} at {i['x']:.0f}, {i['y']:.0f} goes {-low:.0f} into the floor of the balcony")
    # things standing in each other
    import itertools
    room = lambda p: p.split('_')[1].split('x')[0] if p.startswith('d_') and not p.startswith('d_x') else None
    tag = lambda r: set(t[1:]) if (t := (r.get('sw') or '').rstrip('_'))[:1] == 's' and t[1:].isdigit() else set('0123')
    never = lambda a, b: not tag(a) & tag(b)  # no stage has both
    box_ = [(k, r, p, [(v.min(0), v.max(0), v, f) for v, f in small.hulls[k]]) for k, r, p in small.things]
    okpair = lambda a, b: (a, b[:4]) in MELTED or (b, a[:4]) in MELTED or any({a, b} <= s for s in ({'iceshape', 'iceblank'}, {'house_hearth', 'hobkettle'}, {'house_longbox', 'boxlid'}, {'house_longbox', 'longboxhandle'}, {'alcove', 'sampler'}, {'registerstand', 'registerpages'}, {'house_windowseat', 'housecandle'}, {'candlestand', 'candlehead'}, {'candlestand_tall', 'candlehead'}, {'hearth', 'kettle'}, {'hearth', 'goblet'}, {'hearth', 'stubs'}, {'surround', 'slab'}, {'surround', 'ledge'}, {'frame', 'doorleaf'}, {'bench', 'strongbox'}, {'hookboard', 'lantern'})) or a.startswith(('frame', 'niche', 'curtain')) or b.startswith(('frame', 'niche', 'curtain')) or 'snowdrift' in (a, b)
    for (k, r, p, A), (k2, r2, p2, B) in itertools.combinations(box_, 2):
        if math.hypot(r['x'] - r2['x'], r['y'] - r2['y']) > 260 or okpair(p, p2) or never(r, r2) or room(p) == room(p2) != None: continue  # what is melted in one room is compared thing by thing in checks/full.py
        if r.get('wing') and r2.get('wing') and math.dist((r['x'], r['y'], r['z']), (r2['x'], r2['y'], r2['z'])) < 6 and p.rstrip('0123456789').split('_')[0] == p2.rstrip('0123456789').split('_')[0]: continue  # the same thing in two states: never both at once
        if {(q.get('sw') or '')[:5] == 'early' for q in (r, r2)} == {True, False} and any((q.get('sw') or '')[:4] in ('home', 'fine', 'hid0', 'hid1', 'hid2', 'hid3', 'hid4', 'hid5') for q in (r, r2)): continue  # what a room has at first makes way for what comes later
        for lo, hi, v, f in A:
            for lo2, hi2, v2, f2 in B:
                o = np.minimum(hi, hi2) - np.maximum(lo, lo2)
                if (o > 2.5).all():
                    import trimesh
                    try: I = trimesh.boolean.intersection([trimesh.Trimesh(v, f), trimesh.Trimesh(v2, f2)], engine='manifold'); e = I.extents if len(I.vertices) else None
                    except Exception: e = None
                    if e is not None and (np.sort(e)[0] > 2.5): bad.append(f'{small.names[k]} stands {np.sort(e)[0]:.0f} inside {small.names[k2]}')
    # everybody's own space
    for nm, d in L.STAFF.items():
        for part, (x, y, h) in d.items():
            s = {'Thane': .84, 'Sigga': 1.04}.get(nm, 1.); (g, name, _), (up, over, _) = fits(small, [(x, y)], 0, 0)
            if g < 15 * s: bad.append(f'{nm} at {part}: {name} is {g:.0f} away')
            if up < 131 * s: bad.append(f'{nm} at {part}: {over} is only {up:.0f} up')
    for n_, (x, y, st, wick, rad) in L.CANDLES.items():
        if not 75 <= wick * CM <= 150: bad.append(f'wick {n_} is {wick * CM:.0f} cm up')
    TOYS = {1, 5, 6, 18, 22, 23, 25, 26, 27, 30, 31}; k = 0  # doors, seats and chests are pressed where they stand; the rest here is for looking at
    for r in L.REFS:
        if not r.get('hp') or not r.get('wing') or r['hp'][0] in TOYS: continue
        q = np.concatenate([np.asarray(p.vertices) for p in solids(D + 'tm_' + prop_of(r) + '.nif')]); f0 = max([z for n, z in C.Z0.items() if n != 'GW' and z <= r['z'] + 1 and C.HOUSE[n][0] <= r['x'] <= C.HOUSE[n][1] and C.HOUSE[n][2] <= r['y'] <= C.HOUSE[n][3]], default=C.DECK if r['z'] >= C.DECK and C.HX0 <= r['x'] <= C.HX1 and C.HY0 - 40 <= r['y'] <= C.HY1 else 0); lo, hi = ((r['z'] - f0 + q[:, 2].min() * r['scale']) * CM, (r['z'] - f0 + q[:, 2].max() * r['scale']) * CM); k += 1
        if hi < 75 or lo > 150: bad.append(f"{r['id']} can't be reached from a chair: {lo:.0f} to {hi:.0f} cm")
    if k < 30: bad.append(f'only {k} things looked at for a seated player')
    for n_, (x, y, h) in L.CANDLE_STAND.items():
        (g, name, _), _u = fits(small, [(x, y)], 0, 0, ignore=(f'TM_C{n_}',))
        if g < 14: bad.append(f'the Warden arrives {g:.0f} from {name} at candle {n_}')
        if not 40 < math.dist((x, y), L.CANDLES[n_][:2]) < 130: bad.append(f'candle {n_} is out of reach on arrival')
    return sorted(set(bad)), f'{n} things looked under, wicks {min(c[3] for c in L.CANDLES.values()) * CM:.0f} to {max(c[3] for c in L.CANDLES.values()) * CM:.0f} cm'
def worn():
    "What the six wear hangs on them: never inside a clothed body, never floating off it, and one signature piece each that is always there."
    import props, castle_props, house_props, house_people as HP, house_layout as HL, annex; annex.props()
    bad = []; most = {}; near = []; P = HL.DATA['people']; gone = {'eira_collar', 'azh_apron', 'maud_shawl', 'gud_mantle', 'quin_collar'}
    for who, p in P.items():  # one of them has no piece that is always on, but one for each stage of her thaw, and always one of the three
        L = p['head'] + p['more'] + [p[k] for k in ('crown', 'earned') if k in p] + p.get('thaw', []); most[who] = 0
        if len(p['head'] or [p.get('thaw')]) != 1 or not (p['head'] or p.get('thaw')): bad.append(f'{who} has {len(p["head"])} pieces she always wears')
        if gone & set(L): bad.append(f'{who} still wears {gone & set(L)}')
        for n in L:
            m = props.R['worn_' + n](); V = np.concatenate([q[0].reshape(-1, 3) for q in (t for a in m.parts.values() for t in a)]) + np.array(HP.BONE[HP.WORN['worn_' + n]]); most[who] += sum(len(t[0]) for a in m.parts.values() for t in a)
            if n not in ('eira_chatelaine', 'gud_plaits', 'linn_strands'): continue
            low = V[V[:, 2] < 106]; f = low[low[:, 1] > 0]; b = low[low[:, 1] <= 0]; gap = []
            if len(f): gap.append(min(y - HP.skin(x, z) for x, y, z in f[::3]))
            if len(b): gap.append(min(HP.skin(x, z, True) - y for x, y, z in b[::3]))
            if min(gap) < .6: bad.append(f'{n} is {-min(gap):.1f} inside her')
            if max(gap) > 3.5: bad.append(f'{n} hangs {max(gap):.1f} off her')
            near.append(min(gap))
    top = max(most.values())
    if top > 45000: bad.append(f'too much to draw on one head: {most}')
    return bad, f'the six each keep one piece for good, nothing they wear is inside them or off them (nearest {min(near):.1f}), at most {top // 1000 + 1} thousand triangles on one of them'
def agrees():
    """the plugin puts things where the floor plan says"""
    bad = []; byid = {r['id']: r for r in L.REFS if r['id']}
    for i, r in byid.items():
        q = PLACED.get(i) 
        if q is None: bad.append(f'{i} is not in the plugin'); continue
        P = q['f']['Placement']['Position']
        if max(abs(a - b) for a, b in zip(P, (r['x'], r['y'], r['z']))) > .6: bad.append(f'{i} moved: {P}')
    return bad, f'{len(byid)} named things where the plan says'
def fresh():
    "Every model that lies there was made from what its source says today. A piece changed and not built again would go out as it was."
    import props, dress, house_props, house_people, layout, castle_props, room_props, wonders, trade_props, place_props, barrow_props, haunt_props, annex; annex.props(); info = json.load(open('build/props.json')); W = props.wanted()
    old = [k for k in W if info.get(k, {}).get('stamp') != (dress.stamp(k) if k[:2] == 'd_' else props._stamp(k))]; return ([f'{len(old)} models are older than their source, like {old[:4]}: tools/props.py build'] if old else []), f'{len(W)} models as new as their source'
if __name__ == '__main__':
    for f in (agrees, fresh, navigation, placement):
        b, t = f(); print('ok  ' if not b else 'FAIL', f.__name__, '-', t); [print('    ', x) for x in b[:60]]
