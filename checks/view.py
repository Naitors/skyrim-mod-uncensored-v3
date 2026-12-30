"""What the headset has to draw. From all over the castle, in every direction, at every one of the four stages: the room he is in, and what can be seen
from there through the openings (tools/rooms.py), cut to what is in front of his eyes. Counted: triangles and draw calls, everybody at home included.
The game asks of every shape whether the ball round it touches the picture, so that is asked here too. And that the rooms are sound: no origin outside all of
them or on the border of one, nothing that reaches far out of its own, an opening wherever one can walk or look through."""
import json, math, os, re, sys
import numpy as np
import walk
from solid import L, World, prop_of, meshes, turn
import castle as C, castle_view as V, house_layout as H, rooms
MOST = 1_000_000, 500
EYE = 118.; WIDEST = rooms.WIDEST
# what nobody here can measure: Skyrim's own things, and people. Generous guesses: triangles, draw calls
GUESS = {'MiscItem': (600, 1), 'Book': (500, 2), 'Ingestible': (900, 1), 'Ingredient': (600, 1), 'Weapon': (2000, 2), 'Armor': (2500, 3), 'Furniture': (2500, 3), 'MoveableStatic': (1200, 4), 'Container': (1500, 2), 'Static': (1500, 2), 'Door': (900, 2), 'Activator': (900, 2), 'Light': (0, 0), 'SoulGem': (400, 1)}; STEP = 40; PERSON = 30000, 10; ASLEEP = 180, 1; CINDER = 8000, 5  # what lies in a bed is a shape of our own, and one of them is a creature of the game's with nothing on
FAR = {'cliff', 'seaday', 'seanight'}
# What a script shows by itself, supper, a crate or a flame that goes before him, is counted at every stage whatever it waits for. Only of these there is never more than one
# at a time, and the dearest one in view counts: which (one of what), and which of them
ONE = [re.compile(q + '$') for q in (r'()(Breakfast|Supper|Meal\d)', r'(Head\d)_(\d)', r'(Moved\d+)_(\d)', r'(Odd\d+)_(\d)', r'(Sea)(Open|Shut)', r'(Latch)(\d)', r'(Sentinel)(\d|Mended\d)', r'(Tally)(\d)', r'(Paper_[a-z]+)((?:_.*)?)', r'(Change\d)_(\d)', r'(Drying)(\d)', r'(Sum)(\d)', r'(Star)(\d+)', r'(Hall)(\d)', r'(Reg)(\d\d)', r'(Pact)(\d)', r'(Bake)(\d)', r'(Puddle)(\d)', r'(Open4)_(\d)', r'(Lid)(Shut|Ajar|Off)', r'(Lid)(On|Half|Lean)', r'(Cauldron)(E|F)', r'(Lady)(Shape|Blank)', r'(LadyPrint)(\d)', r'(?=\w+?(\d)$)(hid|won)\d', r'(?=\w+?(\d)$)(mov|sti)\d', r'()([mn]3)', r'()(?:win|sky|slit)(day|night)', r'TM_(K\d_Set)(\d)', r'TM_(LedgerRef)(\d+)')]
ONLY = {'dark': (0,), 'Plaster0': (), 'Plaster1': (), **{f'Stack{i}': (0, 1, 2) for i in range(6)}}  # sheets over the hall's old furniture, until its fire burns for the first time; the wall before all this, when nothing is there yet; the bricks beside a door until the morning after its room is lit (TM_Home.DressRooms), and the last stage waits for somebody to come to each, a morning later at the earliest (TM_Folk.RoomLit)
WAKE = re.compile(r'Wake\d+$')  # these burn only within so many steps of him, and on his own floor (TM_Haunt.psc)
_M = {}; KNOWN = 'build/view-balls.json'
def same_(k): s = os.stat(k); return [s.st_mtime_ns, s.st_size]
def remember():
    f = f'{KNOWN}{os.getpid()}'; json.dump({k: (same_(k), *(q.tolist() for q in v)) for k, v in _M.items() if k}, open(f, 'w')); os.replace(f, KNOWN)
def mesh(p):
    "Its box, and of every shape in it the ball round it and its triangles. Remembered from one run to the next, as long as the file is the same: reading them all takes most of a minute."
    if '' not in _M: _M[''] = 1; _M.update({k: (np.array(v[0]), np.array(v[1]), np.array(v[2], float).reshape(-1, 5)) for k, (s, *v) in (json.load(open(KNOWN)) if os.path.exists(KNOWN) else {}).items() if os.path.exists(k) and s == same_(k)})
    if p not in _M:
        P = [t[0].reshape(-1, 3) for t in meshes(p)]; mid = [(q.min(0) + q.max(0)) / 2 for q in P]; B = np.array([(*c, np.linalg.norm(q - c, axis=1).max(), len(q) // 3) for c, q in zip(mid, P)], float).reshape(-1, 5); P = np.concatenate(P) if P else np.zeros((1, 3)); _M[p] = P.min(0), P.max(0), B
    return _M[p]
def world(lo, hi, T, s, at): c = np.array([[(lo, hi)[i >> k & 1][k] for k in range(3)] for i in range(8)]) @ T * s + at; return c.min(0), c.max(0)
def everything():
    "Every mesh there is: name, switch, room, where its origin is, box, the balls of its shapes with their triangles. A switch is a name, or None: always."
    out = []; D = 'build/meshes/tallowmound/'; lost = []
    for r in L.REFS:
        p = prop_of(r); at = np.array([r['x'], r['y'], r['z']], float); w = rooms.where(*at); b = r['base']; k = r.get('sw') or (r['id'] or 'TM_')[3:] if r.get('wing') else r['id']
        if p:
            if p == 'blocker': continue
            lo, hi, B = mesh(f'{D}tm_{p}.nif'); B = np.c_[B[:, :3] @ turn(r).T * r['scale'] + at, B[:, 3] * r['scale'], B[:, 4]]; lo, hi = world(lo, hi, turn(r).T, r['scale'], at)
        elif b.startswith('vanilla:'):
            kind = b[8:].split('/')[0]
            if 'Marker' in b: continue
            if kind not in GUESS: lost.append(f'{b}: nobody knows what it costs'); continue
            t, d = GUESS[kind]; a = H.VAN.get(b.split('/')[-1], (12, 12, 20)); a = np.array([max(a[:2]), max(a[:2]), a[2]], float) * r['scale']; lo, hi = at - (a[0], a[1], 0), at + a; B = np.array([(*((lo + hi) / 2), np.linalg.norm(hi - lo) / 2, t / d)] * d).reshape(-1, 5)
        else: continue
        if len(B): out.append((p or b.split('/')[-1], k, w, at, lo, hi, B))
        if len(B) and w is None: lost.append(f'{p or b} at {at.round()} belongs to no room')
    for k, v in json.load(open('build/shell.json')).items():
        lo, hi, B = mesh(f'{D}{k}.nif'); at = np.array(v['pos'], float); w = rooms.where(*at)
        if len(B): out.append((k, v.get('sw'), w, at, lo + at, hi + at, np.c_[B[:, :3] + at, B[:, 3:]]))
        if w is None: lost.append(f'{k} belongs to no room')
    import annex_arms; t, d = GUESS['Weapon']  # all he can put up in the armory
    for x, y, z, *_ in annex_arms.places(): at = np.array([x, y, z], float); out.append(('a weapon of his', None, rooms.where(*at), at, at - 30, at + 30, np.array([(*at, 45, t / d)] * d)))
    remember(); return out, lost
def there(stage):
    "Every switch that can be on at this stage, by day or by night, and those no state knows of: scripts turn them on when they like."
    st = {(k, n): V.state(k, n, rs=k, won=True) | V.below(k) for k in range(4) for n in (False, True)}; return st[stage, False] | st[stage, True], set().union(*st.values())
def people(stage):
    "Everybody at home, where they really are: every place somebody was seen in during some days of the real scripts (checks/where.py), and which of them were there at the same moment."
    import where; of = [q['of'] for q in __import__('annex_household').STAFF]; here = lambda i: i < 2 * stage + 2 if i < 6 else stage > 0 if i < 8 else of[i % 100] < 2 * stage + 1 and stage > 0
    K = [[(*q[1:], 1 if q[0] >= 200 else 2 if q[0] == 104 else 0) for q in k if here(q[0])] for k in where.crowds()]; U = sorted({q for k in K for q in k}); at = {q: i for i, q in enumerate(U)}; M = np.zeros((len(K), max(len(U), 1)), np.int16)
    for i, k in enumerate(K):
        for q in k: M[i, at[q]] += 1
    return np.array(U or [(0, 0, -9e5, 0)], float), np.unique(M, axis=0)
def places(w):
    "Where he stands to look, region by region: spread all over each; in the four corners of the hall, up and down, wherever a body fits, and with his head leaning out from there: from a corner one sees the most."
    import full; import meshlib as M
    for n, r in L.REGIONS.items():
        big = (r[1] - r[0]) * (r[3] - r[2]); most = (34 if n == 'H' else 26 if n == 'F' else 9 if big > 4e5 else 3) * int(os.environ.get('DENSE', 1))
        at = [(C.HX1 - 80, 1392, 0), (C.HCX, 820, 400)] if n == 'H' else [full.START.get(n) or ((*V.VIEWS[n.lower() + '_in'][0][:2], C.Z0.get(n, 0)) if n.lower() + '_in' in V.VIEWS else ((r[0] + r[1]) / 2, (r[2] + r[3]) / 2, C.Z0.get(n, 0)))]
        f = walk.floors(w, r[0] - 5, r[1] + 5, r[2] - 5, r[3] + 5); P, ok = walk.spread(f, at); P = P[ok]
        if not len(P): continue
        Q = [P[0]]; d = np.linalg.norm(P - P[0], axis=1); ends = [(x, y) for x in (r[0], r[1]) for y in (r[2], r[3])]
        for c in [(*q, z) for z in (0, C.DECK) for q in ends] if n == 'H' else [(*q, at[0][2]) for q in ends]: i = int(np.linalg.norm((P - c) * (1, 1, 3), axis=1).argmin()); Q.append(P[i]); d = np.minimum(d, np.linalg.norm(P - P[i], axis=1))
        while len(Q) < most and d.max() > 150: i = int(d.argmax()); Q.append(P[i]); d = np.minimum(d, np.linalg.norm(P - P[i], axis=1))
        eyes = [q + (0, 0, EYE) for q in Q]
        if n == 'H':
            A = np.c_[f[3][f[0]], f[4][f[1]], f[2]]; k = np.zeros(len(A), bool)
            for x, y in ends: k |= (np.abs(A[:, :2] - (x, y)) < 260).all(1)
            k |= A[:, 1] > ends[-1][1] - 230  # and all along the wall at the far end: from there he has the length of it before him, and most of the doors
            A = A[k & (np.abs(A[:, 2:] - (0, C.DECK)) < 70).any(1)] + (0, 0, EYE); t = np.arange(0, 2 * math.pi, math.pi / 4); D = np.stack([np.cos(t), np.sin(t), 0 * t], 1).astype(np.float32)
            free = lambda O, far: (lambda q: (q['primID'] < 0) | (q['tfar'] > far))(w.scene.run(np.repeat(O, 8, 0).astype(np.float32), np.tile(D, (len(O), 1)), output=True)).reshape(-1, 8)
            B = (A[:, None] + D[None] * 36)[free(A, 45)]; B = B[free(B, 9).all(1)]; have = set()
            for q in [*B, *A]:
                if (c := tuple((q // STEP).astype(int))) not in have: have.add(c); eyes.append(q)
        yield n, eyes, len(Q)
def look(stage):
    "One stage, from all over: -> [(triangles, draw calls, where, heading, room, with no rooms at all, people in view, up, without the people)]"
    E, _ = everything(); s, all_ = there(stage); E = [e for e in E if not e[1] or e[1] in s or e[1] not in all_ and stage in ONLY.get(e[1], range(4))]; U, M = people(stage); names = list(rooms.ROOMS); kind = U[:, 3].astype(int); price = np.array([PERSON, ASLEEP, CINDER], np.float32)[kind]; who = np.full((len(M), M.sum(1).max()), len(U)); [who.__setitem__((i, slice(len(q))), q) for i, r in enumerate(M) for q in [np.repeat(np.arange(len(U)), r)]]  # of each crowd, its people
    B = np.concatenate([e[6] for e in E] + [np.c_[U[:, :3] + (0, 0, 64), np.full(len(U), 70), np.zeros(len(U))]]); n0 = len(B) - len(U); of = np.repeat(np.arange(len(E)), [len(e[6]) for e in E]); room = np.array([names.index(e[2]) if e[2] else -1 for e in E])[of]; room = np.r_[room, [names.index(rooms.where(*p)) for p in U[:, :3]]].astype(int); IN = [np.flatnonzero(room == i) for i in range(len(names))]
    # of some there is only one at a time: which[i], the number of this one among all such, and whose[...], the thing it is one of
    m = [next(((j, *q.groups()) for j, g in enumerate(ONE) if (q := g.match(e[1] or ''))), None) for e in E]; ones = sorted({q for q in m if q}); things = sorted({q[:2] for q in ones}); at = {q: i for i, q in enumerate(ones)}; which = np.array([at.get(q, -1) for q in m])[of]; whose = np.array([things.index(q[:2]) for q in ones], int); one = np.flatnonzero(which >= 0); each = which < 0; TE = B[:n0, 4] * each
    wake = np.flatnonzero([bool(WAKE.match(e[1] or '')) for e in E]); wakes = np.array([E[i][3] for i in wake]); W_ = [np.flatnonzero(of == i) for i in wake]; T = B[:, 4]
    w = World(on=lambda r: (r['sw'] in s) if r.get('sw') else r['on'] or bool(r.get('wing'))); out = []
    def cost(vis):
        v = vis[:n0]; t, d = TE @ v, np.count_nonzero(v & each)
        if len(one): o = one[v[one]]; t1, d1 = np.bincount(which[o], T[o], len(ones)), np.bincount(which[o], minlength=len(ones)); t2, d2 = np.zeros(len(things)), np.zeros(len(things)); np.maximum.at(t2, whose, t1); np.maximum.at(d2, whose, d1); t, d = t + t2.sum(), d + d2.sum()
        p = np.r_[price * vis[n0:, None], [(0, 0)]][who].sum(1).max(0); return int(t), int(d), int(t + p[0] + PERSON[0]), int(d + p[1] + PERSON[1])
    def picture(eye, c, R, start, all_=False):
        "Which balls touch the picture: through the openings, and with no rooms at all."
        vis = np.zeros(len(B), bool); touch = lambda k, N: (c[k] @ N.T > -B[k, 3:4]).all(1) & (c[k, 1] > -B[k, 3])
        for m, Q in rooms.through(eye, R, start).items():
            k = IN[names.index(m)]
            for q in Q: vis[k] |= touch(k, q)
        return vis, touch(slice(None), rooms.WHOLE) if all_ else vis
    for n, eyes, spread_ in places(w):
        for i_, eye in enumerate(eyes):
            start = rooms.where(*eye); at = tuple(int(round(float(q))) for q in eye)
            if start is None: out.append((9e9, 0, at, 0, n, (0, 0), 0, 0, (0, 0))); continue
            out_ = [i for i, q in zip(W_, wakes) if math.hypot(*(q[:2] - eye[:2])) > 1050 or abs(q[2] - eye[2]) > 420]; m_ = B[:, :3] - eye
            for up in ((0, 18, 36, 54) if n in ('H', 'F', 'G') else (0, 28)):
                for g in range(24):
                    corner = i_ >= spread_
                    if corner and math.cos(math.radians(g * 15) - math.atan2(C.HCX - eye[0], (C.HY0 + C.HY1) / 2 - eye[1])) < .2: continue  # with the hall behind him
                    R = rooms.looking(g * 15, up); vis, side = picture(eye, m_ @ R.T, R, start, not corner)
                    for i in out_: vis[i] = side[i] = False
                    t, d, t1, d1 = cost(vis); out.append((t1, d1, at, g * 15, n, cost(side)[2:] if not corner else (t1, d1), int(np.r_[vis[n0:] & (kind != 1), False][who].sum(1).max()), up, (t, d)))
    # and round the dearest of them once more, closely: a little to the side, a little higher
    for q in {id(o): o for j in (0, 1) for o in sorted((o for o in out if o[7]), key=lambda o: -o[j])[:25]}.values():
        eye = np.array(q[2], float); start = rooms.where(*eye); out_ = [i for i, p in zip(W_, wakes) if math.hypot(*(p[:2] - eye[:2])) > 1050 or abs(p[2] - eye[2]) > 420]
        for g in (-9, -5, 0, 5, 9):
            for up in (-9, -5, 0, 5, 9):
                if not g and not up: continue
                R = rooms.looking(q[3] + g, q[7] + up); vis, _ = picture(eye, (B[:, :3] - eye) @ R.T, R, start)
                for i in out_: vis[i] = False
                t, d, t1, d1 = cost(vis); out.append((t1, d1, q[2], q[3] + g, q[4], (t1, d1), int(np.r_[vis[n0:] & (kind != 1), False][who].sum(1).max()), q[7] + up, (t, d)))
    return stage, out
class Whose(World):
    "A world that remembers which room each thing in it counts to."
    def __init__(s, **q): s.of = []; super().__init__(**q); H_ = [h for k in s.hulls for h in k]; s.ball = np.array([(*(c := (v.min(0) + v.max(0)) / 2), np.linalg.norm(v - c, axis=1).max()) for v, _ in H_]); s.shape = np.repeat(np.arange(len(H_)), [len(f) for _, f in H_])  # of every triangle its shape, and the ball round that
    def add(s, name, hulls, R, o, sc): s.of.append(rooms.where(*o)); super().add(name, hulls, R, o, sc)
def outdoors(eye, to):
    "Whether that line goes through a window with no room marker behind it: what he sees there is the painted sky of the room he is in, and nothing else is drawn, whatever may stand out there."
    d = to - eye
    for q in C.WINDOWS:
        if (q['n'], q['side']) == ('H', 'x0'): continue
        k = 0 if q['side'][0] == 'x' else 1; at = L.REGIONS[q['n']]['x0 x1 y0 y1'.split().index(q['side'])]; t = (at - eye[k]) / d[k] if abs(d[k]) > 1e-6 else -1; p = eye + d * t
        if 0 < t < 1 and abs(p[1 - k] - q['at']) < q['w'] / 2 + 8 and q['sill'] - 8 < p[2] < q['top'] + 8: return True
    return False
def roof():
    "The hall's vault as it is once it is whole. In the ruin there is a hole in it, and the hole is a window too: whatever the whole vault would hide, he sees sky there instead. No marker leads out of it, and nothing up there is drawn."
    import meshlib as M; P = [t[0].reshape(-1, 3, 3) + np.array(v['pos'], float) for k, v in json.load(open('build/shell.json')).items() if v.get('sw') == 's12' for t in meshes(f'build/meshes/tallowmound/{k}.nif')]; assert P; return M.make_scene(np.concatenate(P))
def lines(stage, eyes=700, each=300):
    "Is the count honest? From everywhere he can stand, along real lines, up and down as well: whatever the line meets has to be among what is counted from there."
    s = V.state(stage, False, rs=stage, won=True) | V.below(stage); on = lambda r: (r['sw'] in s) if r.get('sw') else r['on'] or bool(r.get('wing')); w = Whose(on=on, look='panes'); g = np.random.default_rng(stage + 1); miss = {}; n = 0; up = None if stage else roof()
    P, ok = walk.spread(walk.floors(World(on=on), -4300, -900, -1750, 4000), [(C.HX1 - 80, 1392, 0), (C.HCX, 820, 400)]); P = P[ok]
    for q in P[g.integers(0, len(P), eyes)]:
        eye = q + (*g.uniform(-10, 10, 2), g.uniform(100, 126)); start = rooms.where(*eye)
        if not start: continue
        R = rooms.looking(g.uniform(0, 360), g.choice((-20, 0, 14, 28, 42, 56))); T = rooms.through(eye, R, start); wide = math.tan(math.radians(53)); uv = np.c_[g.uniform(-wide, wide, each), np.ones(each), g.uniform(-wide, wide, each)]  # not the last three degrees: there a door frame can still be in the picture when the opening it frames no longer is, and no headset shows them
        uv /= np.linalg.norm(uv, axis=1)[:, None]
        h = w.scene.run(np.tile(eye, (each, 1)).astype(np.float32), (uv @ R).astype(np.float32), output=True)
        sky = np.full(each, 1e9) if up is None else (lambda q: np.where(q['primID'] >= 0, q['tfar'], 1e9))(up.run(np.tile(eye, (each, 1)).astype(np.float32), (uv @ R).astype(np.float32), output=True))
        for i in np.flatnonzero(h['primID'] >= 0):
            t = h['primID'][i]; k = w.W[t]; r = w.of[k]; b = w.ball[w.shape[t]]; n += 1
            if w.names[k] == 'bed' or r is None or sky[i] < h['tfar'][i] - 60: continue  # behind the roof that isn't there
            if not any((N @ (R @ (b[:3] - eye)) > -b[3]).all() for N in T.get(r, ())) and not outdoors(eye, eye + uv[i] @ R * h['tfar'][i]): miss.setdefault((w.names[k], r), []).append((eye.round().tolist(), (eye + uv[i] @ R * h['tfar'][i]).round().tolist()))
    return n, [f'stage {stage}: {k} in the room {r} is seen and not counted, {len(q)} times, from {q[0][0]} at {q[0][1]}' for (k, r), q in miss.items()]
NEAR = 2.
def sound():
    E, bad = everything(); N = list(rooms.ROOMS.items())
    for i, (a, p) in enumerate(N): bad += [f'the rooms {a} and {b} overlap' for b, q in N[:i] if all(min(p[2 * k + 1], q[2 * k + 1]) - max(p[2 * k], q[2 * k]) > .5 for k in range(3))]
    for n, k, w, at, lo, hi, B in E:
        if w is None: continue
        # an origin on a border can fall to either side, and then the thing is drawn only while the room next door is
        for m, b in N:
            d = [min(abs(at[j] - b[2 * j]), abs(at[j] - b[2 * j + 1])) if b[2 * j] - NEAR < at[j] < b[2 * j + 1] + NEAR else 99 for j in range(3)]
            if max(d) < 99 and min(d) < NEAR: bad.append(f'{n} at {at.round(1).tolist()} has its origin on the border of the room {m}'); break
        if n.split('_')[0] in FAR: continue
        b = rooms.ROOMS[w]; o = max(max(b[2 * k] - lo[k], hi[k] - b[2 * k + 1]) for k in range(3))
        if o > 130: bad.append(f'{n} reaches {o:.0f} out of its room {w}')
    return sorted(set(bad))
def reach(stage):
    "Whether his eyes ever get anywhere from where tools/dress.py doesn't look: what can't be seen from any of its places is left out of the furniture."
    import dress; w = World(on=lambda r: (r['sw'] in V.state(stage, rs=stage)) if r.get('sw') else r['on'] or bool(r.get('wing'))); P, ok = walk.spread(walk.floors(w, -4300, -900, -1750, 4000), [(C.HX1 - 80, 1392, 0), (C.HCX, 820, 400)]); far = {}; have = {n for i in dress.ITEMS for n in dress.rooms_of(i)}
    for x, y, z in P[ok] + (0, 0, EYE):
        n = rooms.where(x, y, z)
        if n in have and not any(b[0] - 24 < x < b[1] + 24 and b[2] - 24 < y < b[3] + 24 and b[4] < z < b[5] for b in dress.eyes(n)[0]): far.setdefault(n, []).append((round(x), round(y), round(z)))
    return [f'stage {stage}: he can stand in {len(q)} places of the room {n} that tools/dress.py never looks from, like {q[0]}' for n, q in far.items()]
def same():
    "The large sheet shows what the small textures show: colour and relief, one by one."
    from PIL import Image; import sheets, meshlib as M; Image.MAX_IMAGE_PIXELS = None; bad = []
    f = lambda q: np.asarray(Image.open(q).convert('RGB')).astype(np.float32); big, rel = f('build/png/tm_sheet.png'), f('build/png/tm_sheet_n.png')
    for k, (_, x, y, w, h) in sheets.LAYOUT.items():
        a, b = big[y:y + h, x:x + w].reshape(-1, 3), f(f'build/png/{k}.png').reshape(-1, 3); c, d = rel[y:y + h, x:x + w].reshape(-1, 3), f(f'build/textures/tallowmound/{M.NORMAL.get(k, k)}_n.dds').reshape(-1, 3)
        if abs(a.mean(0) - b.mean(0)).max() > 3 or abs(a.std(0) - b.std(0)).max() > 12: bad.append(f'{k} has another colour on the sheet')
        if abs(c.mean(0) - [d[:, 0].mean(), 255 - d[:, 1].mean(), d[:, 2].mean()]).max() > 4 or (c.std(0) - d.std(0)).max() > 6: bad.append(f'{k} has another relief on the sheet')
    return bad
def test():
    from multiprocessing import Pool; import where; where.crowds()
    with Pool(4) as p: R = p.map(look, (3, 2, 1, 0), 1)
    return sorted(R, key=lambda q: q[0])
def report():
    from multiprocessing import Pool
    with Pool(2) as p: bad = sound() + same() + sum(p.map(reach, (0, 3)), []); most = []; real = p.map(lines, (0, 3)); bad += sum((q for _, q in real), [])
    for k, out in test():
        t, d = max(out, key=lambda o: o[0]), max(out, key=lambda o: o[1]); most.append(dict(stage=k, triangles=t[0], draws=d[1], at=[t[2], t[3], t[7]], draws_at=[d[2], d[3], d[7]], people=max(o[6] for o in out), by_people={n: [max(o[8][j] for o in out if o[6] == n) for j in (0, 1)] for n in sorted({o[6] for o in out})},  # the castle's own share, by how many of them are in view: tools/look.py cost
             without_rooms=[max(o[5][j] for o in out) for j in (0, 1)], median=[int(np.median([o[j] for o in out])) for j in (0, 1)], views=len(out)))
        bad += [f'stage {k}: {o[0]} triangles, {o[1]} draw calls, {o[6]} of them at home in view, at {o[2]} looking {o[3]}, {o[7]} up' for o in out if o[0] > MOST[0] or o[1] > MOST[1]]
    json.dump(most, open('build/view.json', 'w'), indent=1); n = sum(m['views'] for m in most)
    return bad, f'{n} views, everybody at home and a follower in every one ({sum(q for q, _ in real)} lines of sight, and nothing seen that isn\'t counted): at most {max(m["triangles"] for m in most) / 1e6:.2f} million triangles and {max(m["draws"] for m in most)} draw calls; without the rooms and openings it would be {max(m["without_rooms"][0] for m in most) / 1e6:.1f} million and {max(m["without_rooms"][1] for m in most)}'
if __name__ == '__main__': b, t = report(); print(t); print('\n'.join(b[:40]))
