"""What the castle is furnished with, piece by piece, and in which of its four stages each piece is there.

Hundreds of small things would mean hundreds of draw calls, so everything in one part of a room that comes and goes together is
melted into one mesh. ITEMS keeps the single things, for the checks that ask what stands where.

A thing in one of the six rooms has a switch of that room instead: dark0_, lit0_, early0_ (until she moves in), home0_, fine0_
(castle.room_sets says when). A stage set is written like s23: there when the place is Restored (2) and Enchanted (3). 0 Ruin, 1 Sheltered. What burns in a set
s23 goes into a mesh of its own on the switch l23, which is also off when the house has gone dark for a raid."""
import math, sys
import numpy as np, castle as C, annex

ITEMS = []; HX0, HX1, HY0, HY1, HCX, MID, DECK = C.HX0, C.HX1, C.HY0, C.HY1, C.HCX, C.MID, C.DECK
BURNS = {'flame', 'emberglow', 'ghostflame'}
PANES = {'quarry', 'stained', 'floorlight', 'wonder'}  # these shine by themselves, raid or no raid: in the hall, colored windows and lines of light in the floor are one drawing
SIDE = C.side_steps()  # how many steps the two side flights have
DOOR = 64      # a low door with its frame takes this much to each side of its middle


QUARTERS = {*C.ROOM, 'T', 'G', 'O', 'KI', 'SV', 'BH', 'AR'}
def quarter(n, x, y): r = C.HOUSE[n]; return n.lower() + (f'x{int(2 * x > r[0] + r[1]) + 2 * int(2 * y > r[2] + r[3])}' if n in QUARTERS else '')
def cell(x, y, z):
    "Which part of which room a thing belongs to. A room is in four quarters, so that through its door only what lies in line with it is drawn."
    for n, r in C.HOUSE.items():
        if n not in ('H', 'GW') and r[0] <= x <= r[1] and r[2] <= y <= r[3] and C.Z0.get(n, 0) - 5 <= z <= r[4] and (n, x) != ('BD_', r[0]): return quarter(n, x, y)  # what is outside the last door counts to the balcony, not to the doorway: it is drawn with the room its mesh has its middle in
    i = int(np.clip((y - HY0) // C.BAY, 0, 4)); s = 'e' if x > C.HCX + 175 else 'w' if x < C.HCX - 175 else 'm'; return f'h{s}{i}' if z < 380 else f'u{s}{i}'
def D(st, prop, x, y, z=0., h=0., s=1., at=None, **k):
    "Put a thing down. prop: its name, or (function, numbers...) for one made to measure. at: whose part it counts to."
    at = quarter(at.upper(), x, y) if at and at.upper() in QUARTERS else at or cell(x, y, z)
    ITEMS.append(dict(st=st, prop=prop, x=float(x), y=float(y), z=float(z), h=float(h) % 360, s=float(s), cell=at, **k)); return ITEMS[-1]


def there(st, stage, sets=()):
    "Is it there? stage: of the hall. sets: the switches of the rooms that are on."
    return str(stage) in st[1:] if st[0] in 'slmnbc' and st[1:].isdigit() else st in sets
def burns(st): return {'s': 'l', 'b': 'c'}[st[0]] + st[1:] if st[0] in 'sb' and st[1:].isdigit() else st.rstrip('_')


_M = {}
def mesh(prop, tol=0.):
    "The thing itself, once. tol: how far it may be from round where nobody can come near enough to see it."
    import props, castle_props as CP, room_props as RP, wonders, trade_props, place_props, barrow_props, haunt_props, annex, meshlib as M; annex.props()
    if (prop, tol) not in _M:
        M.TOL = tol
        if isinstance(prop, str): m = props.R[prop]()
        else: m = M.Mesh(prop[0]); m.kind = 'static'; getattr(next(q for q in (RP, trade_props, place_props, barrow_props, CP, *annex.props()) if hasattr(q, prop[0])), prop[0])(m, *prop[1:])
        _M[prop, tol] = m; M.TOL = 0.
    return _M[prop, tol]


_E = {}
# Where a room goes on beyond what he can walk on, down to the water, up a hill outside the window or into the vault: how far his eyes really get there. checks/view.py asks
REACH = {'BA': (-4252, -3848, 1088, 1698, 8, 190), 'BH': (-2866, -2120, -1420, -496, -96, 218), 'G': (-3530, -2490, -556, 640, 8, 210), 'WL': (-4390, -3600, -204, 640, 8, 192), 'TO': (-2760, -1990, 2996, 3780, 680, 1692), 'SV': (-1554, -936, 1428, 2180, 8, 232)}
def eyes(room):
    """Where his eyes can be: [(least corner, greatest)] in the room itself, and the openings others look in through. What one sees through an opening has a
    straight line from the thing to a point of the opening, so the opening stands for everywhere beyond it."""
    import rooms
    if room not in _E:
        b = rooms.ROOMS[room]; lo, hi = 8, 190; Z = C.Z0; E, W = C.ROW_E, C.ROW_W
        if room == 'H': own = [(HX0, HX1, HY0, HY1, lo, hi), (E, HX1, HY0, HY1, DECK + lo, DECK + hi), (HX0, W, HY0, HY1, DECK + lo, DECK + hi), (W, E, C.N_DECK, HY1, DECK + lo, DECK + hi), (W, E, HY0, C.S_DECK + 40, 200, DECK + hi), (HCX - 190, HCX + 190, C.S_DECK, C.S_DECK + C.STAIR, lo, 400 + hi)]
        elif room in REACH: own = [REACH[room]]
        elif room in ('S3', 'S3b', 'F'): own = [(*b[:4], -40, b[5] - 60)]  # stairs: anywhere
        else: own = [(*b[:4], b[4] + 260 + lo if b[4] < 0 else DECK + lo, b[4] + 260 + hi if b[4] < 0 else DECK + hi)]
        out = []
        for a, c, k, at, (u0, u1), (z0, z1) in rooms.portals():
            if room not in (a, c): continue
            if (a, c) == ('BA', 'H'): out.append((-5200, at, 610, 3020, lo, hi) if room == 'H' else (at, at + 1, 610, 3020, lo, DECK + hi)); continue
            out.append((at, at, u0, u1, z0, z1) if k == 0 else (u0, u1, at, at, z0, z1))
        _E[room] = own, [np.array([(q[i >> 2 & 1], q[2 + (i >> 1 & 1)], q[4 + (i & 1)]) for i in range(8)], float) for q in own + out]
    return _E[room]
def named(c):
    "The room a cell lies in, spelled as in the plan: q2b is Q2b, ki is KI."
    import rooms; n = c.split('x')[0].upper(); return next((k for k in (*rooms.ROOMS, *C.HOUSE) if k.upper() == n), n)
def rooms_of(i):
    "The rooms it can be looked at from inside: the one it counts to, and those its middle, its foot and its head are in, wherever its own zero may be: the windows of the tower have theirs on the floor of the hall. What hangs on a wall has its own place right on the line between two."
    import rooms
    n = named(i['cell']); b = footprint(i); return sorted({n if n in rooms.ROOMS else 'H' if n[:1] in ('H', 'U') else None, *(rooms.where((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, b[4] * (1 - t) + b[5] * t) for t in (.1, .5, .9))} - {None}) or ['H']
FINE = .1, .2, .35, .6, .9
def fineness(i):
    "How fine a thing has to be: about a point and a half of the headset's screen from the nearest place to look at it."
    x0, y0, x1, y1, z0, z1 = footprint(i); lo, hi = np.array([x0, y0, z0]), np.array([x1, y1, z1])
    d = min(np.linalg.norm(np.maximum(np.maximum((q[0], q[2], q[4]) - hi, lo - (q[1], q[3], q[5])), 0)) for n in rooms_of(i) for q in eyes(n)[0])
    return max([t for t in FINE if t <= d * .002] or [FINE[0]])
def in_sight(P, where):
    "Which triangles have their front to any place from which anyone could look at them."
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); d = (n * P[:, 0]).sum(1); return np.max([(n @ q.T).max(1) for room in where for q in eyes(room)[1]], axis=0) > d + .02
# Parts of the hall that are drawn together: every one saved is a draw call saved, but the engine gives a thing no more than seven lights, and which ones it leaves
# out changes as he walks. So these are the fewest in which no piece is reached by more, at any stage (checks/glow.py). Of um1 to um3 there is only what hangs
BLOCK = {c: L[0] for L in (('he0',), ('he1', 'he2'), ('he3', 'he4', 'hm2', 'hm3'), ('hw0', 'hw1', 'hm0', 'hm1'), ('hw2', 'hw3', 'hw4'), ('hm4',), ('ue0', 'ue1', 'ue3'), ('ue2', 'um2'), ('uw0', 'uw1', 'uw2'), ('uw3', 'um3'), ('um4', 'ue4', 'uw4'), ('um0',), ('um1',)) for c in L}
def in_hall(c): return c[0] in 'hu' and c[1:2] in 'ewm' and c[2:].isdigit()
CALL = 5000  # triangles one draw call is worth here. By the limits it would be 2000 (a million of the ones, 500 of the others), but the draw calls run out first
FEW = {('ki', 's'): 4, ('sv', 's'): 1, ('sv', 'house_'): 2}  # rooms with a limit of their own (checks/try_kitchen.py, checks/try_servants.py): no more pieces than this
def looks():
    """Where the hall is dearest to look at, with everything beyond its doors in line: its four corners, from the floor and from the gallery, and the middle of
    every room. -> [(how much it counts, room -> the pieces of the picture it shows through, eye, turned how)]"""
    import rooms
    out = []; mx, my = (HX0 + HX1) / 2, (HY0 + HY1) / 2
    for x, y, z, w in ((HX0, HY1, 0, 1.), (HX0, HY0, 0, .5), (HX1, HY1, 0, .3), (HX1, HY0, 0, .3), (HX0, HY1, DECK, .15), (HX1, HY1, DECK, .15)):
        for a, b in ((30, 30), (30, 110), (110, 30), (80, 80), (190, 190), (30, 230), (230, 30)):
            e = np.array([x + math.copysign(a, mx - x), y + math.copysign(b, my - y), z + 118.]); g = math.degrees(math.atan2(mx - e[0], my - e[1])); out += [(w, e, g + d) for d in (-18, 0, 18)]
    for n, r in C.HOUSE.items():
        e = np.array([(r[0] + r[1]) / 2, (r[2] + r[3]) / 2, C.Z0.get(n, 0) + 118.]); out += [(.02, e, g) for g in range(0, 360, 45)] if rooms.where(*e) else []
    return [(w, rooms.seen(e, rooms.looking(g, 14), rooms.where(*e)), e, rooms.looking(g, 14)) for w, e, g in out]
def together(L, T, W, room, V, few=None):
    """Which things of a room to melt into one: always the two that make those views the cheapest, as long as any two do. What is in line with a door goes together, and what
    is off to the side goes by itself and isn't drawn. The game asks of a piece only whether the ball round it touches the picture. L: things, T: their triangles
    at each stage, W: what each stage counts, few: this many pieces at most. -> a number for each"""
    n, d, w = [], [], []
    for a, S, e, R in V:
        for q in S.get(room, ()): N = np.array([(1, -q[2], 0), (-1, q[0], 0), (0, -q[3], 1), (0, q[1], -1), (0, -1, 0)]); N = N / np.linalg.norm(N, axis=1, keepdims=True) @ R; n.append(N); d.append(N @ e); w.append(a)
    if not n: return [0] * len(L)
    n, d, w = np.array(n), np.array(d), np.array(w); F = np.array([footprint(i) for i in L]); lo, hi = F[:, [0, 1, 4]], F[:, [2, 3, 5]]; T = np.array(T, float); W = np.array(W); N = len(L)
    def price(lo, hi, T): c = (lo + hi) / 2; r = np.linalg.norm(hi - lo, axis=1) / 2; return ((np.einsum('vki,mi->mvk', n, c) - d).max(2) < r[:, None]) @ w * ((T + CALL * (T > 0)) @ W) + 30
    def gain(a, B): return cost[a] + cost[B] - price(np.minimum(lo[a], lo[B]), np.maximum(hi[a], hi[B]), T[a] + T[B])
    cost = price(lo, hi, T); of = list(range(N)); G = np.full((N, N), -1e18); live = np.ones(N, bool)
    for a in range(N - 1): G[a, a + 1:] = gain(a, np.arange(a + 1, N))
    while N > 1:
        a, b = divmod(int(G.argmax()), N)
        if G[a, b] <= 0 and live.sum() <= (few or N): break
        of = [a if q == b else q for q in of]; live[b] = False; lo[a], hi[a], T[a] = np.minimum(lo[a], lo[b]), np.maximum(hi[a], hi[b]), T[a] + T[b]; cost[a] = price(lo[a:a + 1], hi[a:a + 1], T[a:a + 1])[0]; G[b, :] = G[:, b] = G[a, :] = G[:, a] = -1e18
        B = np.flatnonzero(live); B = B[B != a]
        for q, g in zip(B, gain(a, B)): G[min(a, q), max(a, q)] = g
    return [sorted(set(of)).index(q) for q in of]
def lots():
    "Gives every thing the piece of its room it goes into. The hall, which he sees all of, is in fixed blocks; and the way below stays as it is."
    import hashlib, inspect, rooms
    S = {}
    for i in ITEMS:
        i['lot'] = ''; c = BLOCK.get(i['cell'], i['cell']).split('x')[0] if i['cell'][0] != 'x' else ''
        if c and c[0] not in 'hu' and c != 'stair' and know(i['prop'])[1]: S.setdefault(c, []).append(i)
    V = []; src = [inspect.getsource(f) for f in (looks, together, lots, footprint, rooms.seen, rooms.flat)], rooms.ROOMS, rooms.portals(), CALL, FEW
    for c, L in S.items():
        k = hashlib.md5(repr((src, [(i['st'], key(i['prop']), i['x'], i['y'], i['z'], i['h'], i['s']) for i in L])).encode()).hexdigest()
        if _K.get('lots:' + c, [0])[0] != k:
            V = V or looks(); P = {}; staged = c != 'sv' and any(i['st'][0] == 's' and i['st'][1:].isdigit() for i in L); o = _from(c, [(i['x'], i['y']) for i in L]); out = [''] * len(L); m = 0
            for j, i in enumerate(L):  # which are there together, and at which stages
                st = i['st']; d = st[1:]
                if st[0] == 's' and d.isdigit() or st == 'house_' and staged: q = 's', [w * (str(z) in d or st == 'house_') for z, w in enumerate((1, 1, 1, 1))], (.1, .1, .1, .7)
                elif c.upper() in C.ROOM and (st == 'house_' or st[-1] == '_' and st[:-2] in ('dark', 'early', 'lit', 'home')): q = 'r', [st[:4] in ('dark', 'hous'), st[:4] in ('earl', 'lit' + st[3:4], 'hous'), st[:4] in ('home', 'lit' + st[3:4], 'hous')], (.1, .1, .8)
                else: q = st, [1], (1.,)
                P.setdefault((q[0], q[2]), []).append((j, [weight(i['prop']) * int(z) for z in q[1]]))
            for (q, w), Q in sorted(P.items()):
                n = together([L[j] for j, _ in Q], [t for _, t in Q], w, rooms.where(*o), V, FEW.get((c, q)))
                for (j, _), a in zip(Q, n): out[j] = chr(97 + (m + a) // 26) + chr(97 + (m + a) % 26)
                m += max(n) + 1
            _K['lots:' + c] = [k, out]; _K['new'] = True
        for i, a in zip(L, _K['lots:' + c][1]): i['lot'] = a
def part(i, burning):
    c = BLOCK.get(i['cell'], i['cell'])
    if burning == 2: return 'hm0'
    if burning and (in_hall(i['cell']) or i['cell'] == 'stair'): return 'um0' if i['st'] == 's3' and i['cell'][0] == 'u' else 'hm0'  # flames need no light: the hall's are two pieces, what always burns and what floats up there in the end
    if not burning and in_hall(i['cell']) and i['st'][:4] in ('home', 'hall'): return 'hm0'  # what each of the six has lying about in the hall, and what stood there from the first day
    if c[0] == 'x' or not (i['lot'] or burning): return c
    c = c.split('x')[0]; return c + ('x' + i['lot'] if not burning else '')
_P = {}
def has(i, burning):
    "Has a thing something of that sort: 0 what lamps shine on, 1 what burns, 2 a pane of the hall's."
    a, b = know(i['prop'])[:2]
    if burning == 1 or not in_hall(i['cell']): return (b, a, False)[burning]
    k = 'panes:' + key(i['prop'])
    if k not in _K: q = set(mesh(i['prop']).parts) - BURNS; _K[k] = [bool(q & PANES), bool(q - PANES)]; _K['new'] = True
    return _K[k][burning != 2]
def parts(burning=0):
    """What is melted together: {(cell, set): [things]}. A thing that is there at several stages goes into the mesh of each, so that at any one stage there is
    one mesh for the sort, not three: s0, s1 and s23; and where something is there at only one of the last two, s2 and s3 instead. What a room has once it is lit
    is in the mesh of its first days and in that of the days after. What burns is sorted apart (1: burns), because it goes out in a raid, and so are the hall's panes (2)."""
    if _P.get('n') != len(ITEMS): _P.clear(); lots(); _P['n'] = len(ITEMS)
    if burning in _P: return _P[burning]
    out = {}; I = [(i, part(i, burning)) for i in ITEMS if has(i, burning)]; digits = lambda st: st[1:] if st[0] == 's' and st[1:].isdigit() else ''
    staged = {c for i, c in I if digits(i['st'])}; apart = set() if burning == 1 else {c for i, c in I if ('2' in digits(i['st'])) != ('3' in digits(i['st'])) and not (c[:2] == 'sv' and not weight(i['prop']))}  # one cold light over the servants' bells is no reason to have all of their hall twice
    for i, c in I:
        st = i['st']; d = digits(st) or ('0123' if st == 'house_' and c in staged and not burning else '')
        if d: to = [f's{k}' for k in '01' if k in d] + (['s23'] if '2' in d and '3' in d and c not in apart else [f's{k}' for k in '23' if k in d])
        elif st[:3] == 'lit' and st[-1] == '_' and burning != 1: to = ['early' + st[3:], 'home' + st[3:]]
        elif st == 'house_' and i['cell'].split('x')[0].upper() in C.ROOM and not burning: q = C.ROOM.index(i['cell'].split('x')[0].upper()); to = [f'dark{q}_', f'early{q}_', f'home{q}_']  # one of the three is always on
        else: to = [st]
        for t in to: out.setdefault((c, t), []).append(i)
    _P[burning] = out; return out
def names(): return sorted((*k, b) for b in (0, 1, 2) for k in parts(b))
def origin(c):
    if c not in _O:
        P = [(i['x'], i['y']) for i in ITEMS if BLOCK.get(i['cell'], i['cell']) == c] or [(i['x'], i['y']) for i in ITEMS if part(i, False) == c] or [(i['x'], i['y']) for i in ITEMS if i['cell'].split('x')[0] == c]; _O[c] = _from(c, P)
    return _O[c]
_O = {}
def _from(c, P):
    n = named(c); r = C.HOUSE.get(n); z = DECK if c[0] == 'u' else C.Z0.get(n, 0) if r else 0
    x, y = (round(sum(p[k] for p in P) / len(P) / 10) * 10. for k in (0, 1))
    import rooms; b = rooms.ROOMS.get(n)
    if b and n != 'H': x, y = min(max(x, b[0] + 4), b[1] - 4), min(max(y, b[2] + 4), b[3] - 4)  # what hangs on its wall is still its own, not the doorway's
    return x, y, float(z)


def somewhere(P, g):
    "A point on each triangle, another one every time: a large front behind drawers has gaps between them, and no fixed points find those."
    u = g.random((len(P), 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]; return P[:, 0] + (P[:, 1] - P[:, 0]) * u[:, :1] + (P[:, 2] - P[:, 0]) * u[:, 1:]
def touching(P, all_):
    "Which triangles lie against something, everywhere: the bottom of a book on a shelf, the end of a beam in a post. Nobody will ever see them. Asked at one place for every 10 square units."
    import meshlib as M
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); l = np.linalg.norm(n, axis=1); n /= np.maximum(l[:, None], 1e-9); t = np.where(np.abs(n[:, 2:3]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); x = np.cross(t, n); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(n, x)
    W = np.array([(1, 1, 1), (.9, .05, .05), (.05, .9, .05), (.05, .05, .9)]); W = W / W.sum(1, keepdims=True); D_ = M._hemi(14); D_[:, 2] = np.maximum(D_[:, 2], .12); sc = M.make_scene(all_); hid = np.ones(len(P), bool); need = np.maximum(8, l / 20); g = np.random.default_rng(2)
    for k in range(int(need.max()) + 1 if len(P) else 0):
        for d in D_:
            i = np.flatnonzero(hid & (need > k))
            if not len(i): break
            r = (d[0] * x[i] + d[1] * y[i] + d[2] * n[i]).astype(np.float32); o = ((np.einsum('k,nkj->nj', W[k], P[i]) if k < 4 else somewhere(P[i], g)) + n[i] * .05).astype(np.float32); hit = np.asarray(sc.run(o, r, query='DISTANCE', dists=np.full(len(i), 5., np.float32))); hid[i[hit > 4.99]] = False
    return hid
def unseen(P, all_, where, rounds=1000):
    """Which triangles nobody can ever see, wherever he stands, sits, crouches or looks in from: the inside of a drawer, the back of a leg behind another. Tried from
    hundreds of places, half of them close by, each time at another point of it, and hidden only by what is in the same drawing and so always there with it. A large one
    needs more tries: one for every 10 square units, each from in front of it, or it stays. P, all_: in the castle's own numbers."""
    import meshlib as M
    B = [(np.maximum(c.min(0), -9e3), c.max(0)) for r in where for c in eyes(r)[1]]; own = [(np.array(q[::2], float), np.array(q[1::2], float)) for r in where for q in eyes(r)[0]]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); l = np.linalg.norm(n, axis=1); n /= np.maximum(l[:, None], 1e-9); sc = M.make_scene(all_); g = np.random.default_rng(1); hid = np.ones(len(P), bool); need = l / 20; tried = np.zeros(len(P))
    for k in range(rounds * 3):
        i = np.flatnonzero(hid if k < rounds else hid & (tried < need))
        if not len(i): break
        o = somewhere(P[i], g) + n[i] * .06
        if k % 2: lo, hi = own[k // 2 % len(own)]; e = np.clip(o + g.normal(0, 40 if k % 4 == 1 else 130, o.shape), lo, hi)  # from close by
        else: lo, hi = B[k // 2 % len(B)]; e = g.uniform(lo, np.maximum(hi, lo + .01), o.shape)
        d = e - o; q = np.linalg.norm(d, axis=1); d /= np.maximum(q, 1e-6)[:, None]; front = (d * n[i]).sum(1) > 0; tried[i[front]] += 1; hit = np.asarray(sc.run(o.astype(np.float32), d.astype(np.float32), query='DISTANCE', dists=q.astype(np.float32))); hid[i[front & (hit >= q - .5)]] = False
    return hid & ((tried >= need) | (l < 400))
HALO = {'flame': ('glow', .6), 'ghostflame': ('ghostglow', .6)}
POOL = {'candelabrum': (0, 135, .42), 'sconce': (1, 78, .5), 'wardenlight': (0, 90, .3)}  # lies on the floor (0) or on the wall behind (1), how wide, how strong
def pool(wall, w, a):
    "The warm patch a candle lays on what is next to it. It costs nothing to draw: it is in the same mesh as the flames."
    import meshlib as M
    g = M.Mesh(); g.quad('glow', [(-w, 1.6, 16 - w * .8), (w, 1.6, 16 - w * .8), (w, 1.6, 16 + w * 1.2), (-w, 1.6, 16 + w * 1.2)] if wall else [(-w, -w, 2.6), (w, -w, 2.6), (w, w, 2.6), (-w, w, 2.6)], two=wall); return [(P, N, U, np.full_like(C, a)) for P, N, U, C in g.parts['glow']]
def halos(P, c):
    "The air round a flame, lit by it: crossed cards round every bunch of flames that belong together."
    import meshlib as M
    X = P.mean(1); left = np.ones(len(X), bool); g = M.Mesh()
    while left.any():
        i = np.flatnonzero(left)[0]; w = left & (np.linalg.norm(X - X[i], axis=1) < 46); o = X[w].mean(0); r = 24 + .9 * np.linalg.norm(X[w] - o, axis=1).max(); left &= ~w
        for a in (0, 60, 120): u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]) * r; v = np.array([0, 0, r]); g.quad(c[0], [o - u - v, o + u - v, o + u + v, o - u + v], two=True)
    return [(P, N, U, np.full_like(C, c[1])) for P, N, U, C in g.parts[c[0]]]
def melt(c, st, burning):
    import meshlib as M
    m = M.Mesh(f'TM_d_{c}_{st}'); o = np.array(origin(c))
    for i in parts(burning)[c, st]:
        g = mesh(i['prop'], fineness(i)); t = M.Mesh(); at, R = np.array([i['x'], i['y'], i['z']]), M.rotz(-i['h']); room = rooms_of(i)
        for k, L in g.parts.items():
            if (1 if k in BURNS else 2 if k in PANES and in_hall(i['cell']) else 0) != burning: continue
            q = [np.concatenate([w[j] for w in L]) for j in range(4)]
            if k not in M.EFFECT and k not in M.THIN: see = in_sight(q[0] @ R.T * i['s'] + at, room); q = [w[see] for w in q]
            if len(q[0]): t.parts[k] = [tuple(q)]
            if len(q[0]) and k in HALO: t.parts.setdefault(HALO[k][0], []).extend(halos(q[0], HALO[k]))
        if burning == 1 and t.parts and (f := POOL.get(i['prop'])) and (f[0] or i['z'] in (0, 33, DECK)): t.parts.setdefault('glow', []).extend(pool(*f))
        t.col = [] if burning else mesh(i['prop']).col; m.add(t, at - o, R=R, scale=i['s'])
    for k, L in m.parts.items(): m.parts[k] = [tuple(np.concatenate([q[j] for q in L]) for j in range(4))]
    if m.parts and not burning:
        A = m.all_tris(); where = sorted({r for i in parts(burning)[c, st] for r in rooms_of(i)})
        for k, L in m.parts.items():
            if k not in M.EFFECT and k not in M.THIN and len(A): see = ~touching(L[0][0], A); see[see] = ~unseen(L[0][0][see] + o, A + o, where); m.parts[k] = [tuple(w[see] for w in L[0])]
        m.parts = {k: L for k, L in m.parts.items() if len(L[0][0])}
    return m
_K = {}; _MADE = {}
def know(prop):
    "[has it something burning, has it anything else, its least corner, its greatest]. Remembered between runs: making them all takes seconds."
    import hashlib, json, os
    d = os.path.dirname(os.path.abspath(__file__)); f = d + '/../build/dress-cache.json'
    if not _K:
        _K['_'] = hashlib.md5(b''.join(open(f'{d}/{q}.py', 'rb').read() for q in ('castle_props', 'room_props', 'wonders', 'trade_props', 'place_props', 'barrow_props', 'castle', 'shell', 'meshlib', 'props', 'house_props'))).hexdigest(); old = json.load(open(f)) if os.path.exists(f) else {}
        if old.get('_') == _K['_']: _K.update(old)
        for q in annex.FILES + ['haunt_props']: s = open(f'{d}/{q}.py').read().replace("prop()(ghostly('", 'def ghost_'); _MADE.update(dict.fromkeys(__import__('re').findall(r'(?m)^def (\w+)\(', s), '@' + hashlib.md5(s.encode()).hexdigest()[:8]))  # a later room's own things: only they are made again when its file changes
    k = key(prop)
    if k not in _K:
        m = mesh(prop); lo, hi = m.bounds(); _K[k] = [bool(BURNS & set(m.parts)), bool(set(m.parts) - BURNS), [round(float(q), 1) for q in lo], [round(float(q), 1) for q in hi]]; _K['new'] = True
    return _K[k]
def weight(prop):
    "How many triangles it has."
    know(prop); k = 'weight:' + key(prop)
    if k not in _K: _K[k] = len(mesh(prop).all_tris()); _K['new'] = True
    return _K[k]
def key(prop):
    n = prop
    while not isinstance(n, str): n = n[1] if n[0] == 'as_' else n[0]
    return str(prop) + _MADE.get(n, '')
def remember():
    import json, os
    if _K.pop('new', None): f = os.path.dirname(os.path.abspath(__file__)) + '/../build/dress-cache.json'; os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(_K, open(f + str(os.getpid()), 'w')); os.replace(f + str(os.getpid()), f)
def plain(prop):
    "Is it nothing but a thing that stands there: no light of its own, no movement, nothing one sees through, nothing the game has to be told about it?"
    import meshlib as M
    know(prop); k = 'plain:' + key(prop)
    if k not in _K: m = mesh(prop); _K[k] = m.kind == 'static' and not m.extra and not (M.EFFECT | M.THIN) & set(m.parts); _K['new'] = True
    return _K[k]
def whose(x, y, z):
    "Is it in a room at all? (cell() counts what is nowhere to the hall.)"
    return any(r[0] <= x <= r[1] and r[2] <= y <= r[3] and C.Z0.get(n, 0) - 5 <= z <= r[4] for n, r in C.HOUSE.items())
def fresh(): assert "_N" in globals(), "import layout before dress: half of the furniture is not there yet"; del ITEMS[_N:]; _P.clear(); _O.clear()
def stamp(name):
    "Everything a melted piece is made from, in one word: as long as it is the same, the piece needn't be made again."
    import hashlib, inspect, os
    c, st, burning = _OF[name]; know('book'); d = os.path.dirname(os.path.abspath(__file__)); P = parts(burning)[c, st]
    if 'src' not in _OF: _OF['src'] = [_K['_'], REACH] + [inspect.getsource(f) for f in (mesh, eyes, named, footprint, rooms_of, fineness, in_sight, somewhere, touching, unseen, looks, together, lots, part, has, parts, melt)] + [open(f'{d}/{q}.py').read() for q in ('rooms', 'sheets', 'nif')]
    return hashlib.md5(repr((_OF['src'], (HALO, POOL, inspect.getsource(halos), inspect.getsource(pool)) if burning else 0, origin(c), st, burning, [(sorted((k, str(v)) for k, v in i.items()), key(i['prop'])) for i in P])).encode()).hexdigest()
_OF = {}
def footprint(i):
    "The box on the floor plan a thing takes up: x0, y0, x1, y1, z0, z1."
    _, _, lo, hi = know(i['prop']); R = np.array([[math.cos(math.radians(i['h'])), math.sin(math.radians(i['h']))], [-math.sin(math.radians(i['h'])), math.cos(math.radians(i['h']))]]) * i['s']
    P = np.array([(x, y) for x in (lo[0], hi[0]) for y in (lo[1], hi[1])]) @ R.T + (i['x'], i['y']); return (*P.min(0), *P.max(0), i['z'] + lo[2] * i['s'], i['z'] + hi[2] * i['s'])


def register():
    "Makes a prop of every melted group, and says where each goes: [(prop, x, y, z, switch)]"
    import props
    out = []
    for c, st, burning in names():
        n = f'd_{c}_{st}' + ('', '_lit', '_pane')[burning]; _OF[n] = c, st, burning
        def f(m, a=(c, st, burning)): g = melt(*a); m.parts = g.parts; m.col = g.col
        f.__name__ = n; f.__doc__ = 'Furnishing.'; props.prop('effect' if burning else 'static', floor=None if burning else 0, hav='wood')(f)
        if st[0] == 'b' and not burning and len(st) > 2: out += [(n, *origin(c), w) for w in ([''] if st == 'b0123' else ['b' + d for d in st[1:]])]; continue  # below, the same mesh is there once for each state: switches are few
        out.append((n, *origin(c), burns(st) if burning == 1 else st))
    remember(); return out


# ---------------------------------------------------------------- walls
def side(x0, x1, y0, y1, s):
    "A wall: a point on it from how far along, the heading of what hangs on it."
    return {'x0': (lambda u: (x0, u), 90, (y0, y1)), 'x1': (lambda u: (x1, u), 270, (y0, y1)), 'y0': (lambda u: (u, y0), 0, (x0, x1)), 'y1': (lambda u: (u, y1), 180, (x0, x1))}[s]
def runs(lo, hi, holes, least=40):
    out = []; u = lo
    for a, b in sorted(holes) + [(hi, hi)]:
        if a - u > least: out.append((u, a))
        u = max(u, b)
    return out
def finish(st, box, s, holes, z=0., panel=112, plaster=300, start=34, least=40, paint='plaster_hall', low=(), high=0):
    "Panelling and painted plaster along a wall, between its doors and windows. low: the doors that have wall over them."
    at, h, (lo, hi) = side(*box, s)
    for a, b in runs(lo + 4, hi - 4, holes, least):
        n = max(1, round((b - a) / 240))
        for i in range(n):
            u, w = a + (b - a) * (i + .5) / n, (b - a) / n
            if panel: D(st, ('wainscot_', round(w, 1), panel - start), *at(u), z + start, h)
            if plaster: D(st, ('painted_', round(w, 1), plaster - panel, paint), *at(u), z + panel, h)
            if high: D(st, ('painted_', round(w, 1), high - 350., paint), *at(u), z + 350, h)
    for u, w in low:
        D(st, ('painted_', w, plaster - 214., paint), *at(u), z + 214, h)
        if high: D(st, ('painted_', w, high - 350., paint), *at(u), z + 350, h)


# ---------------------------------------------------------------- the great hall
def hall():
    E, W, N, S = HX1, HX0, HY1, HY0; A = 's23'; B = 's123'; box = (W, E, S, N); w_ = 134
    # ---- the walls under the gallery. Doors first: which stretch of wall each takes up
    dE = [(942 - DOOR, 942 + DOOR), (1392 - 72, 1392 + 72), (MID[2] - 197, MID[2] + 197), (2104 - DOOR, 2104 + DOOR), (2702 - DOOR, 2702 + DOOR)]; dW = [(MID[1] - 156, MID[1] + 156), (MID[2] - 96, MID[2] + 96)] + [(MID[i] - w_, MID[i] + w_) for i in (0, 3, 4)]
    dN = [(-3152 - DOOR, -3152 + DOOR), (-2332 - DOOR, -2332 + DOOR), (-2560 - 52, -2560 + 52)]; dS = [(-2278 - DOOR, -2278 + DOOR), (-3738 - DOOR, -3738 + DOOR), (HCX - 86, HCX + 86)]
    finish(A, box, 'x1', dE, low=((942, 128), (1392, 144), (2104, 128), (2702, 128)), high=612); finish(A, box, 'x0', dW, low=((MID[2], 192),), high=612); finish(A, box, 'y1', dN, low=((-3152, 128), (-2332, 128), (-2560, 104)), high=612); finish(A, box, 'y0', dS, low=((-2278, 128), (-3738, 128)), high=612)
    for i in (0, 3, 4): D(A, ('wainscot_', 2 * w_ - 8., 56), W, MID[i], 34, 90)
    for i in range(5): D(A, ('wainscot_', 440., 88), W, MID[i], DECK, 90)
    finish(A, box, 'x1', [(818 - DOOR, 818 + DOOR), (1842 - DOOR, 1842 + DOOR)], DECK, start=0, plaster=0); finish(A, box, 'y1', [(-2332 - DOOR, -2332 + DOOR)], DECK, start=0, panel=94, plaster=0); D(A, ('painted_', 330., 188.), E, 1070, DECK + 112, 270); [D(A, ('painted_', 440., 188.), E, MID[i], DECK + 112, 270) for i in (1, 3, 4)]; [D(A, ('painted_', 152., 188.), E, 1842 + s * 144, DECK + 112, 270) for s in (-1, 1)]; D(A, ('painted_', 136., 86.), E, 1842, DECK + 214, 270)

    # ---- windows, and the garden door's fanlight
    for i in (0, 3, 4): D(A, ('glass_', 236, 96, 440, 600), W, MID[i], 0, 90, at=f'hw{i}'); D('s0', ('glass_', 236, 96, 440, 600, 'broken'), W, MID[i], 0, 90, at=f'hw{i}'); D('s1', ('glass_', 236, 96, 440, 600, 'boards'), W, MID[i], 0, 90, at=f'hw{i}')
    for i in range(5): D(A, ('glass_', 236, 770, 1120, 1390), W, MID[i], 0, 90, at=f'uw{i}'); D('s0', ('glass_', 236, 770, 1120, 1390, 'broken'), W, MID[i], 0, 90, at=f'uw{i}'); D('s1', ('glass_', 236, 770, 1120, 1390, 'boards'), W, MID[i], 0, 90, at=f'uw{i}')
    for x, w, t, c in ((HCX, 330, 1440, 'um4'), (HCX - 390, 190, 1290, 'uw4')): D(A, ('glass_', w, 770, 1120, t), x, N, 0, 180, at=c); D('s0', ('glass_', w, 770, 1120, t, 'broken'), x, N, 0, 180, at=c); D('s1', ('glass_', w, 770, 1120, t, 'boards'), x, N, 0, 180, at=c)
    for st, q in (('s0', 'jewel0'), ('s1', 'jewel1'), (A, 'jewel')): D(st, ('glass_', 190, 770, 1120, 1290, q), HCX + 390, N, 0, 180, at='ue4')  # the tower stands behind this one, so it brings its own light

    D(B, 'seadoors', W, MID[1], 0, 90)

    # ---- the middle: carpet, chandeliers, the seat at the end
    D(A, ('stairrunner_', 190), HCX, S + 240 + C.STAIR, 0, 180, at='hm1'); D(A, 'rug_hall_', HCX, 1822, .2, 0, .86); D('s2', 'rug_hall_', HCX, 2204, .2, 0, .84)
    for i, z in enumerate((1010, 800, 660, 640, 1030)): D(A, ('chandelier_', C.CROWN - z - 20.), HCX, MID[i], z, i * 17, at=f'um{max(1, i)}')
    D(B, 'throne', HCX, 2638, 33, 180); [D(A, 'candelabrum', HCX + s * 100, 2606, 33, 40 * s) for s in (-1, 1)]; [D(A, ('banner_', b, 94, 470), HCX + s * 236, 2743, DECK - 8, 180, at='hm4') for s, b in ((-1, 0), (1, 3))]; D(A, ('banner_', 2, 94, 420), HCX, 2743, DECK - 8, 180, at='hm4')
    D(A, 'tapestry1', -2850, N, 318, 180, at='hm4')
    [D(A, ('stairrunner_', 130, 400., 272., SIDE), HCX + s * 180, S + 120, 400, 90 * s, at='um0') for s in (-1, 1)]
    for s in (-1, 1): D(A, 'bust', HCX + s * 148, 742, 400, 20); D(A, 'candelabrum', HCX + s * 148, 930, 400, 0)

    # ---- east 0: arms, and a bench where one of them mends them. Under the steps, candles are dipped
    D(A, 'rug_arms_', -2630, 1078, .2, 0); D(B, 'armsrack', -2826, 1066, 0, 90); D(A, 'crossed', -2827, 1066, 238, 90); D(A, 'crossed_axes', -2827, 1212, 176, 90, .86); [D(A, 'armour', -2794, y, 0, 90) for y in (972, 1166)]
    D(B, 'mendbench', -2446, 1046, 0, 270); D(B, 'oak_stool', -2492, 1046, 0, 10); D(A, 'antlers', -2428 - 36, 1167, 300, 270)
    D(B, 'waxbench', -2620, 744, 0, 0); D(B, 'herbtable', -2468, 742, 0, 0); D(B, 'oak_stool', -2600, 794, 0, 40); D(A, 'candelabrum', -2716, 746, 0, 0); D(A, 'planter', -2806, 860, 0, 90, .8)
    # ---- east 1: the way in. A game, somewhere to sit down and take one's boots off
    D(A, 'rug_hall_', -2370, 1392, .2, 90, .8); D(B, 'chesstable', -2640, 1280, 0, 0); D(B, 'armlow', -2640, 1206, 0, 0); D(B, 'armlow', -2640, 1354, 0, 180); D(A, 'candelabrum', -2720, 1230, 0, 0); D(B, 'oak_bench', -2478, 1490, 0, 270); D(A, 'planter', -2796, 1420, 0, 90, .8); D(A, 'planter', -2470, 1262, 0, 90, .8)
    # ---- east 2: the fire. (The chairs and the long table are things of their own: people sit on them)
    D(A, 'rug_fire_', -2400, 1842, .2, 90); D(A, 'rug_hall_', -2700, 1842, .2, 0, .98); D(B, ('basket_', 1, 'logs'), E - 128, 1662, 0, 270); D('s01', 'furrug', -2400, 1842, .2, 90, 1.1); D(A, 'tablerunner', -2700, 1842, 52.3, 90)
    [D(A, 'warden', E - 26, y, 0, 270) for y in ()]; D(A, ('tapestry_', 2, 300, 300), E - 90, MID[2], 584, 270)
    # ---- east 3: music, and a desk where everything is square to everything
    D(A, 'planter', -3794, 2913, 0, 135)  # winter green across the bare corner
    D(A, 'rug_song_', -2626, 2272, .2, 0); D(A, 'harp', -2560, 2404, 0, 210); D(A, 'oak_stool', -2606, 2368, 0, 0); D(A, 'lutestand', -2476, 2216, 0, 280); D(A, 'drum', -2744, 2384, 0, 0); D(A, 'musicstand', -2640, 2252, 0, 190); D(B, 'oak_bench', -2786, 2230, 0, 90); D(A, 'candelabrum', -2500, 2140, 0, 0)
    D(B, 'desk_exact', -2446, 2410, 0, 90, at='he3'); D(B, 'oak_chair', -2497, 2410, 0, 90, at='he3'); D(A, 'screen_150', -2700, 2517, 0, 0, at='he3')
    # ---- east 4: his own wall of things, and wine for somebody who is particular about it
    D(A, 'rug_book_', -2590, 2660, .2, 90, .8); D(A, 'armlow', -2664, 2604, 0, 60); D(A, 'armlow', -2528, 2604, 0, 300); D(A, 'oak_side', -2596, 2668, 0, 0); D(B, 'winerack', -2458, N, 0, 180, .86); D(A, 'tapestry3', -2560, N, 262, 180, 1.1); D(A, 'candelabrum', -2690, 2700, 0, 0); None
    # ---- west 0: water, plants, somewhere low to lie
    D(B, 'windowbench', W, MID[0], 0, 90); D(A, 'basin', -3470, 1062, 0, 0); D(A, 'pillows', -3300, 1080, 0, 200); D(A, 'pillows', -3250, 992, 0, 60, .9); D(A, 'rug_fire_', -3420, 1062, .2, 0, .92); D(B, 'shellshelf', -3420, S, 0, 0); D(A, 'planter', -3570, 740, 0, 0, .8); D(A, 'bust', -3240, 750, 0, 0); D(A, 'hangbasket', W + 96, 1120, 560, 0); D(A, 'screen_150', -3500, 1190, 0, 0, at='hw0')
    # ---- west 1: the way out over the sea, a table for breakfast in front of it
    D(B, 'oak_table', -3410, 1392, 0, 0); [D(B, 'oak_chair', -3410 + a, 1392 + b, 0, h) for a, b, h in ((-38, 70, 180), (38, 70, 180), (-38, -70, 0), (38, -70, 0))]; D(A, 'rug_map_', -3410, 1392, .2, 0, .94); D(A, 'planter', W + 24, MID[1] - 196, 0, 90, .8); [D(A, 'hangbasket', W + 100, MID[1] + s * 196, 600, 0) for s in (-1, 1)]
    # ---- west 2: books, round the window with the storm in it
    [D(B, k, W, y, 0, 90) for k, y in (('bookcase', 1672), ('bookcase_b', 2012))]; D(B, 'bookcase_b', -3520, 1632, 0, 0, at='hw2'); D(B, 'bookcase', -3392, 1632, 0, 0, at='hw2'); D(B, 'bookcase', -3520, 1608, 0, 180, at='hw1'); D(B, 'bookcase_b', -3392, 1608, 0, 180, at='hw1'); D(B, 'bookcase', -3520, 2050, 0, 180, at='hw2'); D(B, 'bookcase_b', -3392, 2050, 0, 180, at='hw2'); D(A, ('tapestry_', 1, 230, 176), -3456, 2052, 196, 0, at='hw3'); D(A, 'ladder', -3560, 1658, 0, 0, at='hw2')
    D(A, 'rug_book_', -3450, 1842, .2, 90); D(B, 'readdesk', -3300, 1842, 0, 270); D(B, 'armlow', -3500, 1762, 0, 25); D(B, 'armlow', -3500, 1922, 0, 155); D(B, 'oak_side', -3540, 1842, 0, 0); D(A, 'candelabrum', -3330, 1750, 0, 0); D(A, 'armillary', -3290, 1974, 0, 0)
    # ---- west 3: the coast, painted on a table
    D(A, 'rug_map_', -3420, 2300, .2, 90, 1.05); D(A, 'maptable', -3420, 2300, 0, 90); [D(B, 'oak_stool', -3420 + a, 2300 + b, 0, 20 * a) for a, b in ((-92, -40), (-92, 44), (92, 10))]; D(B, 'chartchest', -3500, 2076, 0, 0, at='hw3'); D(B, 'windowbench', W, MID[3], 0, 90); D(A, 'candelabrum', -3330, 2150, 0, 0); D(A, 'antlers', -3648 + 36, 2517, 300, 90)
    # ---- west 4: a frame, a figure, a chair in the light
    D(B, 'windowbench', W, MID[4], 0, 90); D(A, 'embroidery', -3540, 2690, 0, 60); D(A, 'mannequin', -3560, 2860, 0, 120); D(A, ('mannequin_', 'sea'), -3488, 2892, 0, 160); D(A, 'armlow', -3440, 2630, 0, 250); D(A, 'rug_song_', -3510, 2740, .2, 45, .82); D(A, 'candelabrum', -3390, 2560, 0, 0); D(A, 'screen_190', -3520, 2517, 0, 0, at='hw4'); D(A, 'tapestry0', -3420, N, 318, 180, at='hw4')

    # ---- under the gallery: lanterns; on the columns: watchers on brackets
    for i in range(5):
        D(A, ('lantern_', 190.), (C.ROW_E + E) / 2, MID[i], DECK - C.SLAB, 10 * i); D(A, ('lantern_', 190.), (C.ROW_W + W) / 2, MID[i], DECK - C.SLAB, 25 * i)
    for k in range(1, 5):
        for x, h in ((C.ROW_E - 30, 270), (C.ROW_W + 30, 90)): y = S + C.BAY * k; q = -30 if h == 270 else 30; D(A, 'corbel', x, y, 452, h, at='u' + ('e' if h == 270 else 'w') + str(k - 1)); D(A, 'watcher', x + q, y, 452, h, .98, at='u' + ('e' if h == 270 else 'w') + str(k - 1)); [D(A, 'watcherhead1', x + q, y, 452, h, .98, at='u' + ('e' if h == 270 else 'w') + str(k - 1)) for _ in 'x' if k in (2, 4)]; D(A, 'wardenlight', x + q, y, 452, h, .98, at='u' + ('e' if h == 270 else 'w') + str(k - 1))
    for g, x, y, z0, z1, r in C.COLUMNS:
        if g == 'H': D(A, ('gilding_',), x, y, 0, 0)
    # ---- the way up, marked: a small lantern on every tenth step, two more on the landing and on the turns
    for st, Y in (('s1', (2, 24)), (A, (2, 12, 22, 32))):
        for i in Y: [D(st, 'raillight', HCX + s * 146, C.S_DECK + C.STAIR - (i + .5) * C.STAIR / 35, (i + 1) * 400 / 35, 15 * i, at='stair') for s in (-1, 1)]
    for s in (-1, 1): D(A, 'raillight', HCX + s * 60, C.HY0 + 22, 400, 0, at='stair')
    # ---- the gallery: green and little lights on the balustrade, books and benches along the wall, long banners over them
    for i in range(5):
        if i: D(A, 'railgreen', C.ROW_E + 17, MID[i], DECK + C.RAIL + 6, 270, at=f'ue{i}')
        if i: D(A, 'railgreen', C.ROW_W - 17, MID[i], DECK + C.RAIL + 6, 90, at=f'uw{i}')
        for u in (-150, 150):
            if i: [D(A, 'raillight', x, MID[i] + u, DECK + C.RAIL, 0, at=c + str(i)) for x, c in ((C.ROW_E + 10, 'ue'), (C.ROW_W - 10, 'uw'))]
        D(A, ('banner_', (1, 4, 0, 5, 3)[i], 94, 470), E, MID[i], 1420, 270, at=f'ue{i}'); D(A, 'windowbench', W, MID[i], DECK, 90, at=f'uw{i}')
        if i: D(A, 'planter', W + 24, S + C.BAY * i, DECK, 90, .9, at=f'uw{i}'); D(A, 'candelabrum', W + 30, S + C.BAY * i + 78, DECK, 0, at=f'uw{i}'); D(A, 'candelabrum', E - 30, S + C.BAY * i, DECK, 0, at=f'ue{i}')
    for i in (1, 3): D(A, 'bookcase', E, MID[i] - 64, DECK, 270); D(A, 'bookcase_b', E, MID[i] + 64, DECK, 270); D(A, 'armlow', E - 30, MID[i] - 176, DECK, 300); D(A, 'oak_side', E - 40, MID[i] + 170, DECK, 0)
    [D(A, 'planter', E - 22, MID[2] + s * 140, DECK, 270, .9) for s in (-1, 1)]; D(A, 'chartchest', E, MID[4] - 40, DECK, 270); D(A, 'armour', E - 26, MID[4] + 90, DECK, 270); D(A, 'planter', E - 22, 1010, DECK, 270); D(A, 'armour', E - 26, 900, DECK, 270)
    D(A, 'windowbench', HCX, N, DECK, 180); [D(A, 'windowbench', HCX + s * 390, N, DECK, 180, .9) for s in (-1, 1)]; [D(A, 'candelabrum', HCX + s * 190, N - 30, DECK, 0) for s in (-1, 1)]; [D(A, 'railgreen', HCX + s * 200, 2747 + 17, DECK + C.RAIL + 6, 0, at='um4') for s in (-1, 1)]; [D(A, 'raillight', HCX + x, 2757, DECK + C.RAIL, 0, at='um4') for x in (-330, 0, 330)]
    [D(A, ('banner_', b, 94, 470), HCX + s * 232, N, 1340, 180, at='um4') for s, b in ((-1, 2), (1, 5))]; [D(A, ('banner_', b, 94, 470), HCX + s * 330, S, 1330, 0, at='um0') for s, b in ((-1, 4), (1, 1))]; [D(A, ('tapestry_', t, 260, 260), HCX + s * 560, S, 1130, 0, at='u' + 'we'[s > 0] + '0') for s, t in ((-1, 3), (1, 0))]; [D(A, ('banner_', b, 94, 300), HCX + s * 210, S, 390, 0, at='hm0') for s, b in ()]
    D(A, 'planter', C.ROW_W + 26, 800, DECK, 90, .8, at='uw0')
    # ---- long carpets: along both aisles, and all the way round the gallery
    for x, y0, y1, k, r in (((C.ROW_E + E) / 2 + 2, 940, 1320, 'he0', 'rug_arms'), ((C.ROW_E + E) / 2 + 2, 2140, 2860, 'he3', 'rug_song'), ((C.ROW_W + W) / 2, 800, 1230, 'hw0', 'rug_map'), ((C.ROW_W + W) / 2, 1560, 2860, 'hw2', 'rug_map')): D(A, ('runner_', 92, y1 - y0, r), x, (y0 + y1) / 2, .2, 0, at=k)
    for i in range(1, 5): D(A, ('runner_', 104, 444, 'rug_hall'), (C.ROW_E + E) / 2 - 6, MID[i], DECK + .2, 0, at=f'ue{i}'); D(A, ('runner_', 104, 444, 'rug_hall'), (C.ROW_W + W) / 2 + 6, MID[i], DECK + .2, 0, at=f'uw{i}')
    D(A, ('runner_', 104, 1030, 'rug_hall'), HCX, 2858, DECK + .2, 90, at='um4')


def hall_ruin():
    "The hall as he finds it: open to the sky over the middle, snow where it could get in, one fire."
    E, W, N, S = HX1, HX0, HY1, HY0; R = 's0'; U = (C.ROW_E + E) / 2; V = (C.ROW_W + W) / 2
    # ---- what has come down. The two columns lie along lines where furniture stands later, so no way through is ever lost
    D(R, 'drums', C.ROW_W, 1617, 0, 72, at='hw2'); D(R, 'drums', C.ROW_E, 2517, 0, 250, .85, at='he3')
    for p, x, y, h, s in (('ribfall', -3440, 2300, 35, 1), ('stones_a', -3262, 2130, 80, .7), ('stones_b', -3560, 2210, 10, 1), ('stones_a', -3480, 1062, 200, 1), ('stones_b', -3270, 960, 50, 1), ('stones_a', -2650, 1262, 15, .8), ('stones_b', -2752, 1086, 120, 1), ('stones_a', -2600, 2660, 95, .9), ('stones_b', -2480, 2860, 200, 1), ('ribfall', -3500, 2690, 120, .9), ('stones_b', -3410, 2880, 300, 1), ('stones_b', -3390, 1880, 40, .9), ('stones_a', -3540, 1410, 75, .7), ('stones_b', -2610, 2300, 160, .9)): D(R, p, x, y, 0, h, s)
    # ---- snow: under the hole, along the walls, under every window
    for p, x, y, h, s in (('snowflat', HCX - 40, 1790, 0, 1), ('snowflat', HCX - 90, 2110, 90, 1), ('snowflat', -3400, 1690, 20, .9), ('snowflat', -3380, 2090, 70, .9), ('snowmound', -3260, 1720, 20, 1), ('snowmound', -3420, 1250, 80, .9), ('snowflat', -3300, 1290, 0, .8), ('snowflat', -2610, 1050, 30, .8), ('snowflat', -2560, 2480, 10, .8), ('snowmound', -2700, 2200, 100, .7), ('snowflat', -3440, 2560, 40, .9), ('snowmound', -3250, 2480, 10, .8)): D(R, p, x, y, 0, h, s)
    for i in (0, 3, 4): D(R, 'drift_l', W, MID[i], 0, 90)
    for p, x, y, h, s in (('drift_m', W, 1210, 90, 1), ('drift_m', W, 1580, 90, .9), ('drift_l', -3480, S, 0, .8), ('drift_m', -3188, 1100, 270, 1), ('drift_m', -3188, 1360, 270, .8), ('drift_m', -2828, 1080, 90, 1), ('drift_m', -2828, 1340, 90, .8), ('drift_m', -2600, S, 0, .9), ('drift_m', E, 1130, 270, .8), ('drift_s', E, 2490, 270, 1), ('drift_m', -3480, N, 180, 1.1), ('drift_m', -2760, N, 180, .8), ('drift_s', -2440, N, 180, 1), ('drift_m', E, 2330, 270, 1)): D(R, p, x, y, 0, h, s)
    D(R, 'frozenbooks', W, 1672, 0, 90); D(R, 'frozenbooks', W, 2012, 0, 90); D(R, 'frozenbooks', -2790, 2230, 0, 90, .8)
    D(R, 'sapling', -3215, 1905, 0, 0, 1.15); D(R, 'throne', HCX, 2638, 33, 180, at='hm4'); D(R, 'drift_m', HCX + 60, 2640, 33, 190, .8, at='hm4'); D(R, 'drift_s', HCX - 90, 2640, 33, 170, 1, at='hm4')
    # ---- what still hangs, and ice wherever water ran
    for s in (-1, 1): D(R, 'tatter', HCX + s * 236, 2743, DECK - 8, 180, at='hm4')
    D(R, 'tatter', E, MID[1], 1420, 270, at='ue1'); D(R, 'tatter', E, MID[3], 1400, 270, at='ue3'); D(R, 'tatter', HCX + 330, S, 1330, 0, at='um0')
    for i in range(5):
        for x, h, c in ((C.ROW_W + 17, 90, 'hw'), (C.ROW_E - 17, 270, 'he')):
            for q in ((-90, 96) if i % 2 == 0 or c == 'hw' else (60,)): D(R, 'iciclerow', x, MID[i] + q, DECK - C.SLAB, h, 1. + .12 * math.sin(i * 5 + q), at=f'{c}{i}')
    [D(R, 'iciclerow', HCX + x, 2747 - 1, DECK - C.SLAB, 0, 1.1, at='hm4') for x in (-330, 40, 350)]; [D(R, 'iciclerow', W + 26, MID[i], 440, 90, .9, at=f'hw{i}') for i in (0, 3, 4)]; D(R, 'iciclerow', W + 26, MID[1], 486, 90, 1.2, at='hw1')
    # ---- the stairs, and a chandelier nobody has lit for a long time
    D(R, ('stairsnow_', 350), HCX, S + 240 + C.STAIR, 0, 180, at='hm1'); D(R, ('stairsnow_', 200, 400., 272., SIDE, 5, .7), HCX + 180, S + 120, 400, 90, at='um0'); D(R, ('stairsnow_', 200, 400., 272., SIDE, 8, .7), HCX - 180, S + 120, 400, 270, at='um0')
    D(R, ('chandelier_', 1120., False), HCX + 20, MID[3] - 40, 400, 20, at='hm3'); D(R, 'tatter', -2630, S, 900, 0, .9, at='um0'); D(R, 'tatter', -3400, S, 900, 0, .8, at='um0'); D(R, 'drift_m', -3690, N, DECK, 180, 1.1, at='uw4'); D(R, 'drift_m', E, 1590, DECK, 270, 1, at='ue1'); D(R, 'drift_m', E, 2500, DECK, 270, .9, at='ue3');
    # ---- upstairs
    for i in range(5):
        D(R, 'drift_l', W, MID[i] + 10, DECK, 90, .8, at=f'uw{i}'); D(R, 'drift_m', E, MID[i] + (-90 if i % 2 else 80) + (70 if i == 0 else 94 if i == 2 else 0), DECK, 270, .9, at=f'ue{i}')
        if i: D(R, ('stones_b', 'snowmound')[i % 2], V - 10, S + C.BAY * i, DECK, 70 * i, .7, at=f'uw{i}'); D(R, ('snowmound', 'stones_b')[i % 2], U + 40, S + C.BAY * i + 20, DECK, 40 * i, .7, at=f'ue{i}')
    [D(R, 'drift_m', x, N, DECK, 180, 1, at='um4') for x in (HCX - 330, HCX - 20, HCX + 300)]; D(R, 'stones_b', HCX - 170, 2850, DECK, 30, .7, at='um4'); D(R, 'drift_m', HCX - 135, S, 400, 0, .5, at='um0'); D(R, 'drift_m', HCX + 130, S, 400, 0, .5, at='um0'); D(R, 'drift_s', HCX - 130, S, 0, 0, .8, at='hm0'); D(R, 'drift_s', HCX + 130, S, 0, 0, .8, at='hm0'); D(R, 'drift_m', E - 78, S, DECK, 0, .9, at='ue0'); D(R, 'snowmound', HCX + 30, 2290, 0, 0, .5, at='hm3')
def hall_sheltered():
    "The roof is shut and somebody has been busy: poles, planks, a saw left in its cut, a few lanterns."
    E, W, N, S = HX1, HX0, HY1, HY0; R = 's1'
    D(R, 'scaffold', -2590, 2650, 0, 0, at='he4'); D(R, 'scaffold', -3530, 2690, 0, 90, at='hw4'); D(R, 'scaffold', -3530, 1040, 0, 0, at='hw0')
    D(R, 'timberstack', -2700, 2210, 0, 70); D(R, 'sawhorse', -2620, 2376, 0, 185, .9); D(R, 'stoneyard', -3270, 940, 0, 100); D(R, 'stoneyard', -3420, 2300, 0, 100); D(R, 'timberstack', -3400, 2850, 0, 95); D(R, 'tarp', E - 34, 1230, 540, 270, at='he1'); D(R, 'tarp', -3390, N - 6, 560, 180, at='hw4')
    for x, i in ((-2300, 0), (-2300, 1), (-2300, 3), (-2300, 4), (-3748, 0), (-3748, 2), (-3748, 4)): D(R, ('lantern_', 230.), x, MID[i] + 40, DECK - C.SLAB, 15 * i)
    [D(R, 'candelabrum', x, y, z, 0) for x, y, z in ((HCX - 100, 2606, 33), (HCX + 100, 2606, 33), (-2720, 1230, 0), (-3330, 1750, 0), (-3290, 2430, 0), (-3230, 1240, 0))]
    for i in range(5): D(R, ('timberstack', 'stoneyard')[i % 2], C.HX0 + 58, MID[i] + 60, DECK, 90, .8, at=f'uw{i}'); i == 2 or D(R, ('stoneyard', 'timberstack')[i % 2], E - 56, MID[i] + (90 if i == 0 else 30), DECK, 90, .8, at=f'ue{i}')
    for y, z, c in ((837, 640, 0), (1130, 520, 0), (1420, 330, 1), (1760, 280, 2), (2190, 280, 3), (2560, 330, 4)): D(R, ('lantern_', C.CROWN - 2. - z), HCX, y, C.CROWN - 2, y % 60, at=f'hm{c}')
    [D(R, 'candelabrum', HCX + s * 148, 742, 400, 0) for s in (-1, 1)]; D(R, 'stoneyard', -3620, N - 60, DECK, 180, at='uw4'); D(R, 'timberstack', E - 58, 2080, DECK, 90, .8, at='ue2'); D(R, 'stoneyard', E - 48, 1690, DECK, 90, .6, at='ue2'); D(R, 'tarp', -2850, N - 6, 560, 180, at='hm4'); D(R, 'tarp', -3690, N - 6, 330, 180, at='hw4'); [D(R, 'candelabrum', HCX + s * 130, 790, 0, 0, at='hm0') for s in (-1, 1)]; [D(R, ('lantern_', 420.), HCX + s * 350, S + 110, 1190, 0, at='um0') for s in (-1, 1)]; D(R, 'candelabrum', E - 40, 760, DECK, 0, at='ue0'); D(R, 'candelabrum', W + 60, 760, DECK, 0, at='uw0'); [D(R, 'candelabrum', HCX + s * 340, S + 26, 400 + 11.33 * 11, 0, at='um0') for s in ()]; [D(R, ('lantern_', 420.), HCX + s * 560, S + 120, 1390, 0, at='um0') for s in (-1, 1)]
    D(R, 'scaffold', HCX - 40, N - 62, DECK, 0, .9, at='um4'); [D(R, ('lantern_', 200.), HCX + x, 742, 880, 0, at='um0') for x in ()]
def hall_enchanted():
    "Everything that glows of its own accord. It drifts; it never flickers."
    R = 's3'
    for i, (x, y, z) in enumerate(((0, 1180, 1120), (-30, 1610, 860), (40, 2060, 930), (-20, 2480, 1080), (-420, 1390, 1010), (430, 1840, 1050), (-430, 2290, 1000), (420, 2480, 1090))): D(R, 'ghostcandles', HCX + x, y, z, 77 * i, at=('um1', 'um1', 'um1', 'um1', 'uw0', 'um2', 'um3', 'um4')[i])
    D(R, 'floorstar', HCX, 2186, 0, 0, .74, at='hm3')
    for s in (-1, 1):
        for y in (1392 + 380, 2160): D(R, 'floorline', HCX + s * 206, y, 0, 0, .86, at='hm3')
    for g, x, y, z0, z1, r in C.COLUMNS:
        if g == 'H': D(R, 'floorring', x, y, 0, 0, at=cell(x + (20 if x > HCX else -20), y - 4, 0))


# ---------------------------------------------------------------- what is on the table: Skyrim's own silver and glazed ware
# (switch, name of the piece, x, y, z of what it stands on, heading, whose place). Every one is a thing of its own, so a hand can take it.
WARE = []
def lay(st, x, y, z, h, ware, who):
    "One place: x, y is where the person sits, h where they look, at a table edge 9 in front of them."
    f = math.radians(h); fx, fy, rx, ry = math.sin(f), math.cos(f), math.cos(f), -math.sin(f)
    for n, r, d, t in ware:
        at = x + fx * d + rx * r, y + fy * d + ry * r
        if n[:5] == 'Basic' and who != 6: D(st, 'table' + n[5:-2].lower(), *at, z + .1, (h + t) % 360)  # knives and forks are ours, and part of the table: two dozen loose ones cost as much to draw as three people. Not at his own seat
        else: WARE.append((st, n, *at, z, (h + t) % 360, who))
PLACE = {  # to the right, away from the person, turned
    'silver': (('SilverPlate01', 0, 23, 0), ('SilverBowl01', -21, 34, 0), ('SilverGoblet01', 13, 38, 0), ('BasicFork01', -13, 22, 0), ('BasicKnife01', 13, 22, 0)),
    'glaze': (('GlazedPlate01', 0, 23, 0), ('GlazedBowl01', -21, 34, 0), ('GlazedCup01', 13, 38, 0), ('BasicFork01', -13, 22, 0), ('BasicKnife01', 13, 22, 0)),
    0: (('SilverPlate01', 0, 23, 0), ('GlazedBowl02', -21, 34, 0), ('SilverGoblet02', 13, 38, 0), ('BasicFork01', -13, 22, 0), ('BasicKnife01', 13, 22, 0)),                     # fine, and one piece that doesn't match because it was a present
    1: (('SilverPlate01', 0, 23, 0), ('SilverBowl02', -21, 34, 0), ('SilverGoblet01', 13, 38, 0), ('BasicFork01', -13, 22, 0), ('BasicKnife01', 13, 22, 0), ('BasicKnife01', 16.5, 22, 0)),   # everything, and square
    2: (('GlazedPlate01', 0, 23, 0), ('GlazedBowl01', -21, 34, 0), ('GlazedCup01', 13, 38, 0), ('BasicFork01', -13, 22, 14), ('BasicKnife01', 13, 22, -9)),                       # earthenware, a little crooked
    3: (('GlazedPlate01', 0, 23, 0), ('GlazedBowl02', -21, 34, 0), ('GlazedGoblet01', 13, 38, 0), ('BasicFork01', -13, 22, 0), ('BasicKnife01', 13, 22, 0)),
    4: (('SilverPlate01', 0, 23, 0), ('SilverBowl01', -21, 34, 0), ('SilverGoblet02', 12, 39, 0), ('SilverGoblet01', 5, 44, 0), ('BasicFork01', -13, 22, 0), ('BasicKnife01', 13, 22, 0)),  # two goblets. One is for the look of the thing
    5: (('GlazedPlate01', 0, 23, 0), ('GlazedBowl01', -21, 34, 0), ('GlazedCup01', 13, 38, 0), ('BasicFork01', -13, 22, 0), ('BasicKnife01', 13, 22, 0))}
def tableware(seats, top, head):
    "seats: x, y, heading of the six places in the order of who sits there."
    for i, (x, y, h) in enumerate(seats): lay('s01', x, y, top, h, PLACE['glaze'], i); lay('s23', x, y, top, h, PLACE[i], i)
    lay('s01', *head[:2], top, head[2], PLACE['glaze'], 6); lay('s23', *head[:2], top, head[2], PLACE['silver'], 6); cx, cy = head[0], head[1] - 195
    for n, x, y, h in (('SilverPlatter01', 0, 70, 90), ('SilverJug01', -4, 120, 200), ('SilverCandleStick02Off', 0, 100, 0), ('SilverPlatter01', 0, -86, 90), ('SilverJug01', 5, -122, 20), ('SilverCandleStick02Off', 0, -58, 0), ('SilverCandleStick01Off', 0, -152, 0), ('SilverBowl02', 0, -170, 0)): WARE.append(('s23', n, cx + x, cy + y, top + .5, float(h), -1))
    for n, x, y, h in (('GlazedJugLarge01', -5, 90, 200), ('GlazedPot01', 3, -84, 0), ('GlazedJugSmall01', 5, -122, 20)): WARE.append(('s01', n, cx + x, cy + y, top, float(h), -1))
def breakfast(x, y, top):
    for a, b, h in ((-38, 53, 180), (38, 53, 180), (-38, -53, 0), (38, -53, 0)): lay('s123', x + a, y + b, top, h, PLACE['glaze'][:3] + PLACE['glaze'][3:], -1)
    for n, a, b, h in (('GlazedJugLarge01Nordic', 0, 5, 40), ('GlazedJugSmall01Nordic', 9, -8, 300), ('GlazedPot02', -62, 0, 0)): WARE.append(('s123', n, x + a, y + b, top, float(h), -1))

def tea(x, y, top):
    "A table for two in the garden."
    for s in (-1, 1): h = 0 if s < 0 else 180; q = lambda n, a, b, t, z=0: WARE.append(('s123', n, x + a, y + s * b, top + z, float(t), -1)); q('GlazedPlate01', 0, 13, h); q('GlazedCup01', s * 11, 9, 40 * s)
    for n, a, b, h in (('GlazedJugSmall01', -13, 0, 220), ('GlazedBowl01', 12, 1, 0)): WARE.append(('s123', n, x + a, y + b, top, float(h), -1))


hall(); hall_ruin(); hall_sheltered(); hall_enchanted(); breakfast(-3410, 1392, 52.3)
import dress_rooms
dress_rooms.furnish()
import dress_places
dress_places.furnish()
import dress_below
dress_below.furnish()
annex.call('furnish', sys.modules[__name__])
_N = len(ITEMS)  # what comes after is put down by house_layout.py
