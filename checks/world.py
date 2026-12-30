"""A pretend Skyrim: just enough of one to run the mod's own scripts, records and floor plan at a few hundred times speed.
It moves people along the real navmesh, picks their packages by the real conditions, and keeps time.
It is not the game. It finds rules that break, people who get stuck and nights that can't be won; it can't tell anyone how it feels."""
import heapq, json, math, os, random, sys
import numpy as np
from greenlet import greenlet, getcurrent
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT + '/tools')
import layout as L, castle as C, papyrus

TUNE = json.load(open(ROOT + '/data/tuning.json')); FK = json.load(open(ROOT + '/build/fk.json')); NAMES = {f'fk:{i:06X}:{m}': e for d in FK.values() for e, (m, i) in d.items()}
class Data:  # one version of the mod: its records, its scripts and its numbers
    def __init__(d, spec, scripts, ids): d.spec = spec; d.recs = {r['id']: r for r in spec['records']}; d.refs = {r['id']: r for r in spec['cell']['refs']}; d.scr, py = papyrus.load(scripts); d.code = compile(py, 'papyrus', 'exec'); d.numbered = {n: k for k, n in ids.items() if not k.startswith('~')}
_ids = json.load(open(ROOT + '/data/formids.json'))
NOW = Data(json.load(open(ROOT + '/build/spec.json')), ROOT + '/src/papyrus', _ids); SPEC = NOW.spec
KINDS = {f'fk:{i:06X}:{m}': t for t, d in FK.items() for m, i in d.values()}
COVER = {}

# ---------------------------------------------------------------- the floor
G = 24.
class Floor:
    def __init__(s):
        nav = json.load(open(ROOT + '/build/navmesh.json')); s.x0, s.y0, s.nx, s.ny = -4704., -2016., 260, 342; s.ok = np.zeros((s.ny, s.nx), bool)
        for n in nav.values():
            V = np.array(n['v'])[:, :2]; Z = np.array(n['v'])[:, 2]
            for t in n['t']:
                if Z[t].max() > 60: continue  # the upper floors: nobody who is played here goes there
                a, b, c = V[t]; lo = np.floor((np.minimum(np.minimum(a, b), c) - (s.x0, s.y0)) / G).astype(int); hi = np.ceil((np.maximum(np.maximum(a, b), c) - (s.x0, s.y0)) / G).astype(int)
                for j in range(max(lo[1], 0), min(hi[1] + 1, s.ny)):
                    for i in range(max(lo[0], 0), min(hi[0] + 1, s.nx)):
                        p = np.array([s.x0 + (i + .5) * G, s.y0 + (j + .5) * G]); d = [(q[0] - r[0]) * (p[1] - r[1]) - (q[1] - r[1]) * (p[0] - r[0]) for r, q in ((a, b), (b, c), (c, a))]
                        if all(x >= -60 for x in d) or all(x <= 60 for x in d): s.ok[j, i] = True
        s.table(); s.rooms = [(r[0] - 6, r[1] + 6, r[2] - 6, r[3] + 6) for n, r in L.REGIONS.items() if C.Z0.get(n, 0) < 60]  # a room on the next floor is not a way to look
        s.open = np.zeros((s.ny * 2, s.nx * 2), bool)
        for a, b, c, d in s.rooms: s.open[max(0, int((c - s.y0) / 12)):int((d - s.y0) / 12) + 1, max(0, int((a - s.x0) / 12)):int((b - s.x0) / 12) + 1] = True
        for n, a, b, c, d, z0, z1, _ in C.SOLIDS:  # and what stands in the way
            if z0 < 60 and z1 > 130: s.open[int((c - s.y0) / 12) + 1:int((d - s.y0) / 12), int((a - s.x0) / 12) + 1:int((b - s.x0) / 12)] = False
        s.los_c = {}
    def cell(s, x, y): return min(max(int((x - s.x0) / G), 0), s.nx - 1), min(max(int((y - s.y0) / G), 0), s.ny - 1)
    def snap(s, x, y):
        i, j = s.cell(x, y)
        if s.ok[j, i]: return i, j
        for r in range(1, 14):
            c = [(abs(a - i) + abs(b - j), a, b) for a in range(max(0, i - r), min(s.nx, i + r + 1)) for b in range(max(0, j - r), min(s.ny, j + r + 1)) if s.ok[b, a]]
            if c: return min(c)[1:]
        return None
    def table(s):  # how far it is from everywhere to one place: worked out when somebody first goes there, and kept beside the floor plan for the next run
        import hashlib; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        s.num = np.full((s.ny + 2, s.nx + 2), -1, int); J, I = np.nonzero(s.ok); s.num[J + 1, I + 1] = np.arange(len(J)); s.cells = list(zip(I.tolist(), J.tolist())); a, b, d = [], [], []
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if not (di or dj): continue
                t = s.num[J + 1 + dj, I + 1 + di]; good = (t >= 0) & (s.num[J + 1, I + 1 + di] >= 0) & (s.num[J + 1 + dj, I + 1] >= 0); a.append(np.arange(len(J))[good]); b.append(t[good]); d.append(np.full(good.sum(), G * math.hypot(di, dj)))
        s.next = [[] for _ in s.cells]; a, b, d = (np.concatenate(q) for q in (a, b, d))
        for p, q in zip(a.tolist(), b.tolist()): s.next[p].append(q)
        m = coo_matrix((d, (a, b)), shape=(len(J), len(J))).tocsr(); k, part = connected_components(m, False); s.part = part.tolist(); s.local = np.zeros(len(J), int); s.graph = []
        few = np.bincount(part) <= 40; s.ok[J[few[part]], I[few[part]]] = False  # crumbs between two pieces of furniture: nobody is sent there
        for i in range(k): q = np.flatnonzero(part == i); s.local[q] = np.arange(len(q)); s.graph.append(m[q][:, q] if len(q) > 40 else None)
        s.dir = f"{ROOT}/build/walk-{hashlib.sha1(s.ok.tobytes()).hexdigest()[:10]}"; os.makedirs(s.dir, exist_ok=True); s.local = s.local.tolist(); s.rows = {}; s.snaps = {}
    def node(s, x, y):
        k = (int(x // 8), int(y // 8)); r = s.snaps.get(k)
        if r is None: c = s.snap(k[0] * 8 + 4., k[1] * 8 + 4.); r = s.snaps[k] = -1 if c is None else int(s.num[c[1] + 1, c[0] + 1])
        return r
    def field(s, x, y):
        g = s.node(x, y); r = s.rows.get(g)
        if r is None:
            f = f'{s.dir}/{g}'
            if g < 0 or s.graph[s.part[g]] is None: r = None
            else:
                try: r = np.fromfile(f, np.uint16)
                except FileNotFoundError:
                    from scipy.sparse.csgraph import dijkstra
                    r = np.minimum(dijkstra(s.graph[s.part[g]], indices=s.local[g]), 65000).astype(np.uint16); r.tofile(f + f'.{os.getpid()}'); os.replace(f + f'.{os.getpid()}', f)
            r = s.rows[g] = (-1, None) if r is None else (s.part[g], memoryview(r))
        return r
    def step(s, x, y, gx, gy, far):
        d = math.hypot(gx - x, gy - y)
        if d < 60 or d <= far: f = min(1, far / max(d, .01)); return x + (gx - x) * f, y + (gy - y) * f
        k, D = s.field(gx, gy); c = s.node(x, y)
        if c < 0 or s.part[c] != k: return x, y
        for _ in range(3 if far > 20 else 2): c = min(s.next[c] + [c], key=lambda q: D[s.local[q]])
        i, j = s.cells[c]; tx, ty = s.x0 + (i + .5) * G, s.y0 + (j + .5) * G; d = math.hypot(tx - x, ty - y) or 1; f = min(1, far / d); return x + (tx - x) * f, y + (ty - y) * f
    def dist(s, x, y, gx, gy): c = s.node(x, y); k, D = s.field(gx, gy); return 1e9 if c < 0 or s.part[c] != k else D[s.local[c]]
    def los(s, ax, ay, bx, by):
        k = (int(ax // 24), int(ay // 24), int(bx // 24), int(by // 24)); r = s.los_c.get(k)
        if r is None:
            ax, ay, bx, by = (q * 24 + 12. for q in k); n = max(2, int(math.hypot(bx - ax, by - ay) / 14)); u = np.linspace(0, 1, n); r = s.los_c[k] = bool(s.open[np.clip(((ay + (by - ay) * u - s.y0) / 12).astype(int), 0, s.ny * 2 - 1), np.clip(((ax + (bx - ax) * u - s.x0) / 12).astype(int), 0, s.nx * 2 - 1)].all())
        return r
FLOOR = Floor()

class Trouble(Exception): pass
NEWQ = {'TM_HomeQuest', 'TM_FolkQuest', 'TM_HouseNightQuest', 'TM_SortQuest', 'TM_WallQuest', 'TM_TouchQuest', 'TM_PlacesQuest'}
class _Arr(list):
    def __getitem__(s, i):
        if isinstance(i, slice): return list.__getitem__(s, i)
        if not 0 <= i < len(s): raise Trouble(f'array index {i} of {len(s)}')
        return list.__getitem__(s, i)
    def __setitem__(s, i, v):
        if not 0 <= i < len(s): raise Trouble(f'array index {i} of {len(s)}')
        list.__setitem__(s, i, v)
def _find(s, v, start=0):
    low = v.lower() if isinstance(v, str) else None
    for i in range(start, len(s)):
        if (s[i].lower() == low) if low is not None else (s[i] == v): return i
    return -1
_Arr.m_find = _find
def _int(x): return int(x)
def _div(a, b):
    if b == 0: raise Trouble('division by zero')
    return int(a / b) if type(a) is int and type(b) is int else a / b
def _cat(a, b): return f'{a}{b}'

MASTERS = ('Skyrim.esm', 'Dawnguard.esm', 'Dragonborn.esm')
FOLK = ('Eira', 'Azhkarra', 'Maud', 'Gudrun', 'Quintilla', 'Linn', 'Isveig', 'Steinvor')
def slots(f):  # what a piece of clothing covers: 4 the body, 8 the hands, 128 the feet, 2 the head
    n = f.name.lower(); return f.rec.get('slots') or (128 if 'boot' in n or 'shoe' in n or 'sandal' in n else 8 if 'glove' in n or 'wrap' in n or 'gauntlet' in n else 6 if 'hooded' in n and 'robe' in n else 2 if 'hat' in n or 'hood' in n else 4)
class Obj:  # anything with a FormID
    W = None
    def m_getslotmask(s): return slots(s)
    def m_getformid(s): return int(s.id[3:9], 16) if s.id[:3] == 'fk:' else 0x29000000 + next(i for i, n in s.W.d.numbered.items() if n == s.id)  # ours, wherever the plugin happens to be in the load order
    def m_getvoicetype(s):  # who borrows a face borrows the voice behind it. Which one isn't known here, only that there is one
        v = s.__dict__.get('voice_', s.rec.get('Voice'))
        if v is None and s.rec.get('Template'): t = s.rec['Template']; v = s.W.__dict__.setdefault('borrowed', {}).setdefault(t, Obj('voice:' + t, 'VoiceType', {}))
        return s.W.form(v) if isinstance(v, str) else v
    def m_setvoicetype(s, v): s.voice_ = v.form if v is not None else None
    def m_getnumparts(s): return len(s.rec.get('Items', ()))
    def m_getsize(s): return len(s.rec.get('Items', ()))
    def m_getoutfit(s, asleep=False): o = s.rec.get('DefaultOutfit'); return s.W.form(o) if o else None   # what is inside one of the game's own isn't known here: it has no parts
    def m_getnthpart(s, i): return s.W.form(s.rec['Items'][i])
    def m_dispel(s): pass
    def m_hasform(s, f): return f is not None and f.form.id in s.rec['Items']
    def __init__(s, id, kind, rec=None): s.id = id; s.kind = kind; s.rec = rec or {}; s.scripts = {}; s.timer = None; s.gtimer = None; s.name = NAMES.get(id, id); s.lat = 0
    def __repr__(s): return f'<{s.kind} {s.name}>'
    def sc(s, k): return s.scripts.get(k)
    def fire(s, ev, *a, wait=0.):
        for i in list(s.scripts.values()):
            f = getattr(type(i), 'm_' + ev, None)
            if f: s.W.spawn(lambda i=i, f=f: f(i, *a), wait)
    # ---- every form
    def m_registerforsingleupdate(s, t): s.W.timer(s, 'timer', 'onupdate', max(t, .017), 1.)
    def m_registerforsingleupdategametime(s, h): s.W.timer(s, 'gtimer', 'onupdategametime', max(h, .05) * 180., 1.)
    def m_unregisterforupdate(s): s.timer = None
    def m_haskeyword(s, k): return k is not None and k.id in s.keywords()
    def keywords(s): return s.rec.get('kw', ())
    def m_ischild(s, *a): return False
    # sounds, messages, fades, globals, spells
    def m_play(s, at): assert at is not None, f'{s} played at nothing'; s.W.heard.append((s.W.t, s.name, at)); s.W.spend(); return 1
    def m_show(s, *a): return s.W.menu(s)
    def m_apply(s, *a): s.W.log.append((s.W.t, 'fade', s.name)); s.W.tints.add(s.name)
    def m_applycrossfade(s, t):  # one at a time: the last one takes the place of the one before
        w = s.W; w.tints.discard(w.__dict__.get('crossed')); w.crossed = s.name; w.tints.add(s.name)
    def m_setvalueint(s, v): s.value = int(v)
    def m_getvalueint(s): return int(getattr(s, 'value', 0))
    def m_setvalue(s, v):
        if s.name == 'GameHour': s.W.day = int(s.W.day) + v / 24.
        else: s.value = v
    def m_getvalue(s): return s.W.day % 1 * 24. if s.name == 'GameHour' else float(getattr(s, 'value', 0))
    def m_cast(s, who, at=None): s.W.casts.append((s.W.t, s.name, at))
    def m_dispelspell(s, f): return False  # nobody keeps count here of what is on whom: a check that wants to know puts its own in this place
    def m_isfood(s): return s.kind == 'Ingestible' and s.name.startswith('Food')
    def m_getname(s): return s.rec.get('Name', '')
    def m_registerforsleep(s): s.W.sleepers.add(s)
    def m_unregisterforsleep(s): s.W.sleepers.discard(s)
    def m_registerformenu(s, n): s.W.closes.add((s, n))
    def m_unregisterformenu(s, n): s.W.closes.discard((s, n))
    def m_add(s): s.on = True
    def m_remove(s, *a): s.on = False; s.W.tints.discard(s.name)
    # quests
    def m_getstage(s): return getattr(s, 'stage', 0)
    def m_setstage(s, n): assert n >= 100 or n in s.stages(), f'{s} has no stage {n}'; s.stage = n; return True
    def stages(s): return [x['Index'] for x in s.rec['Stages']]
    def m_iscompleted(s): return getattr(s, 'done', False)
    def m_isrunning(s): return getattr(s, 'going', True)
    def m_start(s):
        if not s.m_isrunning(): s.going = True; s.W.begin(s)
        return True
    def m_isunique(s): return 'Unique' in s.rec.get('Configuration', {}).get('Flags', '')
    def m_stop(s): pass
    def m_setobjectivedisplayed(s, i, on=True, force=False): assert i in [o['Index'] for o in s.rec['Objectives']], f'no objective {i}'; s.W.goals.append(i)
    def m_setobjectivecompleted(s, i, on=True): assert i in [o['Index'] for o in s.rec['Objectives']], f'no objective {i}'
    def m_completeallobjectives(s): pass
    def m_additemtocontainer(s, what, n=1): s.W.post.append((what, n))

def rot(o, h): o.h = h % 360
class Ref(Obj):
    def __init__(s, id, base, pos, h, on, cell): Obj.__init__(s, id, 'ref'); s.parent = None; s.base = base; s.x, s.y, s.z = pos; s.h = h; s.home = (*pos, h, cell); s.on_ = on; s.cell = cell; s.items = {}; s.deleted = False; s.moves = 0
    @property
    def on(s): return s.on_ if s.parent is None else s.parent.on_   # its own switch does nothing while it hangs on somebody else's
    @on.setter
    def on(s, v): s.on_ = v
    watched = False
    def seen(s, what):  # somebody who is suddenly there, or not, or elsewhere: could he have noticed? Also behind his back, because he turns round
        w = s.W; p = w.player
        if w.cone is None or w.blind or not s.watched or s is p or not s.on_ and what != 'comes' or p.cell is not s.cell or w.black(): return
        d = math.hypot(s.x - p.x, s.y - p.y); a = abs(p.m_getheadingangle(s))  # in front of him at any distance, behind him nearer by
        if math.hypot(d, s.z - p.z) < 280 or d < (1350 if a > 75 else 4500) and abs(s.z - p.z) < 200 and FLOOR.los(p.x, p.y, s.x, s.y): w.popped.append((round(w.t, 1), s.name, what, round(d), round(a)))
    def m_enablenowait(s, fade=False): s.W.spend(); assert s.parent is None, f'{s} enabled, but it hangs on {s.parent}'; was = s.on_; s.on_ = True; was or s.seen('comes')
    m_enable = m_enablenowait  # the one that waits until it is there; here that is always at once
    def m_disablenowait(s, fade=False): s.W.spend(); assert s.parent is None, f'{s} disabled, but it hangs on {s.parent}'; s.seen('goes'); s.on_ and s.W.left.append((s.W.t, s, s.W.night.p_phase if getattr(s.W, 'night', None) is not None else 0, s.W.curtain)); s.on_ = False
    def m_disable(s, fade=False): s.m_disablenowait(fade)  # the one that waits until it is gone
    def m_isenabled(s): return s.on
    def m_activate(s, who, only=False):
        if only: s.used = getattr(s, 'used', 0) + 1  # what the thing does by itself, and nothing sent to its script
        else: s.W.press(s, who)
        return True
    def m_setmotiontype(s, *a): s.W.spend()
    def m_getanglex(s): return 0.
    def m_getangley(s): return 0.
    def m_delete(s): s.deleted = True; s.on = False; s.m_unregisterforupdate()
    def m_isdisabled(s): return not s.on
    def m_isdeleted(s): return s.deleted
    def m_is3dloaded(s): return s.on
    def m_getpositionx(s): return s.x
    def m_getpositiony(s): return s.y
    def m_getpositionz(s): return s.z
    def m_getanglez(s): return s.h
    def m_setposition(s, x, y, z): s.x, s.y, s.z = x, y, z
    def m_setangle(s, *a): pass
    def m_translateto(s, x, y, z, *a): s.W.spend(); s.x, s.y, s.z = x, y, z
    def m_translatetoref(s, r, *a): r = r.form; s.x, s.y, s.z = r.x, r.y, r.z
    def m_stoptranslation(s): s.W.spend()
    def m_moveto(s, r, dx=0., dy=0., dz=0., *a):
        assert r is not None, f'{s} moved to nothing'; r = r.form; s.seen('is taken away'); s.x, s.y, s.z, s.h, s.cell = r.x + dx, r.y + dy, r.z + dz, r.h, r.cell; s.moves += 1; s.W.spend(.05); s.seen('is put there')
        if s is s.W.player: s.W.moved()
    def m_movetomyeditorlocation(s): s.x, s.y, s.z, s.h, s.cell = s.home; s.moves += 1; s.W.spend(.05)
    def m_getdistance(s, r): assert r is not None, f'distance from {s} to nothing'; r = r.form; return 1e9 if r.cell is not s.cell else math.sqrt((s.x - r.x) ** 2 + (s.y - r.y) ** 2 + (s.z - r.z) ** 2)
    def m_getparentcell(s): return s.cell
    def m_getworldspace(s): return None if s.cell is s.W.barrow or s.cell is None else s.W.outside
    def m_getbaseobject(s): return s.base
    def m_blockactivation(s, on=True): s.blocked = on
    def m_getitemcount(s, f): return s.items.get(f.form, 0)
    def m_additem(s, f, n=1, q=False): s.W.spend(); f = f.form; s.items[f] = s.items.get(f, 0) + n
    def m_removeitem(s, f, n=1, q=False, to=None):
        f = f.form; k = min(n, s.items.get(f, 0)); s.items[f] = s.items.get(f, 0) - k; s.W.spend()
        if to is not None: to.form.items[f] = to.form.items.get(f, 0) + k
        if not s.items[f]: del s.items[f]; getattr(s, 'worn', set()).discard(f); getattr(s, 'dressed', False) and s.decent()
    def m_removeallitems(s, to=None, *a):
        for f, n in s.items.items(): to.form.items[f] = to.form.items.get(f, 0) + n
        s.items = {}
    def m_getnumitems(s): return len(s.items)
    def m_getnthform(s, i): return list(s.items)[i]
    def m_placeatme(s, f, n=1, keep=False, off=False): s.W.spend(.03); return s.W.make(f.form, s, on=not off)
    def m_placeactoratme(s, f, lv=4, zone=None): s.W.spend(.05); return s.W.make(f.form, s, actor=True)
    def m_say(s, topic, who=None, *a):
        s.W.said.append((s.W.t, topic.name)); assert s.on or isinstance(s, Actor); v = (who.form if who is not None else s).m_getvoicetype(); s.W.files.append((s.W.t, topic.name, v.name if v is not None else None, s, who.form if who is not None else None))  # which file the game goes looking for
    def m_getvoicetype(s): return s.base.m_getvoicetype()
    def m_getcurrentlocation(s): return s.W.barrow.loc if s.cell is s.W.barrow else s.cell.loc
    p_x, p_y, p_z = (property(lambda s, k=k: float(getattr(s, k))) for k in 'xyz')
    def m_getheadingangle(s, r): r = r.form; return (math.degrees(math.atan2(r.x - s.x, r.y - s.y)) - s.h + 180) % 360 - 180
    def m_haslos(s, r): r = r.form; return (s is not s.W.player or s.W.cone is None or abs(s.m_getheadingangle(r)) < s.W.cone) and r.cell is s.cell and r.on and FLOOR.los(s.x, s.y, r.x, r.y) and s.m_getdistance(r) < 4000

FADES = {'TM_WalkFade': (.39, .9), 'TM_NightFall': (4.2, 7.1)}  # when it is black
RUN = {'Walk': 80., 'Jog': 180., 'Run': 330., 'FastWalk': 130.}
class Actor(Ref):
    watched = True
    def m_dispelspell(s, f): return False  # nothing here lasts: try_bath.py keeps count for itself
    def __init__(s, *a):
        Ref.__init__(s, *a); c = s.base.rec.get('Configuration', {}); fl = c.get('Flags', ''); ai = s.base.rec.get('AIData', {}); lv = c.get('Level', {}).get('LevelMult', 1); me = max(lv * s.W.level, c.get('CalcMinLevel', 1)); me = min(me, c.get('CalcMaxLevel', 99)) if c else s.W.level
        s.might = me / max(s.W.level, 5); s.maxhp = 100. * s.might + c.get('HealthOffset', 0) * .5; s.hp = s.maxhp; s.av = {'variable01': 0, 'variable02': 0, 'aggression': {'Unaggressive': 0, 'Aggressive': 1}.get(ai.get('Aggression'), 0), 'confidence': 4 if ai.get('Confidence') == 'Foolhardy' else 0, 'speedmult': 100.}
        s.essential = 'Essential' in fl; s.unique = 'Unique' in fl; s.ghost = 'IsGhost' in fl; s.ai = True; s.dead = False; s.fac = {link(f['Faction']) for f in s.base.rec.get('Factions', [])}; s.foe = None; s.pk = None; s.worn = set(); s.spells = set(); s.look = None; s.swing = 0.; s.calm = 0.; s.mate = None; s.stuckfor = 0.; s.sit = 0; s.sleep = 0; s.wield = {}
        s.packs = [(p['Conditions'][0]['ComparisonValue'] if p['Conditions'] else None, p['Data']['0']['Location'], p.get('PreferredSpeed'), p['Flags']) for p in (s.W.d.recs[k]['f'] for k in s.base.rec.get('Packages', []))]
        for it in s.base.rec.get('Items', []): s.items[link(it['Item']['Item'])] = it['Item']['Count']
        if s.base.name[6:].rstrip('012') in FOLK or s.base.name.startswith('TM_NpcSrv') and s.base.rec['DefaultOutfit'] != 'TM_Outfit_None': s.dressed = True; s.redress()
    def m_getactorbase(s): return s.base
    def m_getleveledactorbase(s): return s.base
    def m_isunique(s): return s.unique
    def m_setactorvalue(s, n, v): s.W.spend(); s.av[n.lower()] = v
    def m_getactorvalue(s, n): return s.hp if n.lower() == 'health' else float(s.av.get(n.lower(), 0))
    def m_getbaseactorvalue(s, n): return s.maxhp
    def m_modactorvalue(s, n, v): pass
    def m_getactorvaluepercentage(s, n): return s.hp / s.maxhp
    def m_restoreactorvalue(s, n, v): s.hp = min(s.maxhp, s.hp + v)
    def m_damageactorvalue(s, n, v): s.hurt(v, None)
    def m_evaluatepackage(s): s.W.spend(); s.think()
    def think(s):
        v = s.av['variable01']; s.pk = next((p for p in s.packs if p[0] is None or p[0] == v), None)
    def goal(s):
        if not s.pk or not s.pk[1]: return None
        t = s.pk[1]['Target']; return s.W.o[t['Link']] if t['$'] == 'LocationTarget' else None
    def m_enableai(s, on=True): s.ai = on
    def m_isaienabled(s): return s.ai
    restrained = False
    def m_setrestrained(s, on=True): s.restrained = on
    def m_setdisplayname(s, n, force=False): s.shown_as = n; return True
    def m_isdead(s): return s.dead
    def m_setghost(s, on=True): s.ghost = on
    def m_isghost(s): return s.ghost
    def m_stopcombat(s): s.foe = None; s.calm = .8
    def m_stopcombatalarm(s): 
        for a in s.W.people:
            if a.foe is s: a.foe = None; a.calm = 3.
    def m_isincombat(s): return s.foe is not None
    def m_getcombattarget(s): return s.foe
    def m_addtofaction(s, f): s.fac.add(f)
    def m_removefromfaction(s, f): s.fac.discard(f)
    def m_setlookat(s, r, p=False): assert r is not None, f'{s} told to look at nothing'; s.look = r.form
    def m_clearlookat(s): s.look = None
    def m_playidle(s, i): s.W.idles.append((s.W.t, s.name, i.name)); return True
    def m_equipitem(s, f, *a):
        f = f.form if hasattr(f, 'form') else f
        if s.dressed:  # what goes on pushes off whatever was in its place
            assert s.items.get(f), f'{s} puts on {f}, which she has not got'
            s.worn -= {x for x in s.worn if x.kind == 'Armor' and f.kind == 'Armor' and x is not f and slots(x) & slots(f)}
        s.worn.add(f); (s is s.W.player) and s.W.equipped(f); s.decent()
    def m_unequipitem(s, f, *a): s.worn.discard(f.form if hasattr(f, 'form') else f); s.decent()
    dressed = False
    def decent(s):  # nothing on, even for a moment, with him there to see it
        if s.dressed and s.on and not any(slots(x) & 4 for x in s.worn if x.kind == 'Armor') and s.cell is s.W.player.cell: s.W.bare.append((round(s.W.t, 2), s.name))
    def redress(s):  # the game puts people back into what their record gives them: after a load, a fight, or for no reason at all
        own = [s.W.form(i) for i in s.W.form(s.base.rec['DefaultOutfit']).rec['Items']] if s.base.rec.get('DefaultOutfit') in s.W.d.recs else []
        for f in own: s.items.setdefault(f, 1); s.worn -= {x for x in s.worn if x.kind == 'Armor' and x is not f and slots(x) & slots(f)}; s.worn.add(f)
    def m_isequipped(s, f): return f in s.worn
    def m_getequippeditemtype(s, h): return s.__dict__['holds'] if s.__dict__.get('holds') and h == 1 else 11 if any('CanBeCarried' in f.rec.get('Flags', '') for f in s.worn) else 0
    def m_getwornform(s, slot): return next((x for x in s.worn if x.kind == 'Armor' and slots(x) & slot), None) if s.dressed else s.W.hat if s.W.hat in s.worn and slot == 2 else s.__dict__.get('wearing_', {}).get(slot)
    def m_getweightclass(s): return 2
    def m_dropobject(s, f, n=1): s.items.pop(f, None); return s.W.make(f, s)
    def m_addspell(s, f, v=False): s.spells.add(f); return True
    def m_removespell(s, f): s.spells.discard(f)
    def m_hasspell(s, f): return f in s.spells
    def m_ignorefriendlyhits(s, on=True): pass
    def m_isdetectedby(s, who): return s.W.detects(who.form)
    def m_processtraphit(s, *a): s.stuckfor = .7
    def m_resurrect(s): s.dead = False; s.hp = s.maxhp; s.dead = s.W.rng.random() < s.W.bad_resurrect
    def m_getlevel(s): return s.W.level
    def m_isonmount(s): return False
    def m_getsitstate(s): return s.sit
    def m_getsleepstate(s): return s.sleep
    def m_getequippedweapon(s, left=False): return s.wield.get(int(left))
    def m_getequippedshield(s): return s.wield.get(2)
    def m_getcurrentscene(s): return None
    def m_isininterior(s): return True
    def m_dispel(s): pass
    def hurt(s, v, by):
        if s.dead or v <= 0: return
        s.hp -= v; pl = s.W.player
        if by is not None and s is not pl: s.alias_fire('onhit', by, None, None, False, False, False, False)
        if s.hp <= 0:
            if s is pl: s.hp = 0; s.W.fell = True
            elif s.essential: s.hp = 1; s.foe = None; s.alias_fire('onenterbleedout')
            else: s.dead = True; s.foe = None; s.pk = None; s.alias_fire('ondeath', by)
    def alias_fire(s, ev, *a):
        for al in s.W.aliases:
            if al.ref is s: al.fire(ev, *a, wait=s.W.lag())

class PlaceAlias(Obj):  # an alias that is only a name
    def __init__(s, id, q): Obj.__init__(s, id, 'alias'); s.quest = q; s.loc = None; s.lat = 1
    def m_getlocation(s): return s.loc
    def m_forcelocationto(s, l): assert l is not None; s.loc = l.form
    def m_clear(s): s.loc = None

class Alias(Obj):
    def __init__(s, id, q): Obj.__init__(s, id, 'alias'); s.quest = q; s.ref = None; s.lat = 1
    def m_getreference(s): return s.ref
    def m_getactorreference(s): return s.ref
    def m_forcerefto(s, r): assert r is not None; s.ref = r.form
    def m_clear(s): s.ref = None

OBJ = {}
def link(x): return Obj.W.form(x)

class _Script:
    def __init__(s, form): s.form = form; s.reset()
    def __getattr__(s, n):
        if n[0] == '_' or n == 'form': raise AttributeError(n)
        return getattr(s.form, n)
    def __repr__(s): return f'<{s.key} {s.form.name}>'
    def __eq__(s, o): return s is o or (o is not None and getattr(o, 'form', None) is s.form)
    def __hash__(s): return hash(s.form)
Obj.form = property(lambda s: s)
Obj.__eq__ = lambda s, o: s is o or (o is not None and getattr(o, 'form', None) is s); Obj.__hash__ = lambda s: id(s)

class Util:
    def __init__(u, w): u.w = w
    def m_getcurrentrealtime(u): return u.w.t + u.w.t0
    def m_getcurrentgametime(u): return u.w.day
    def m_randomfloat(u, a=0., b=1.): return u.w.rng.uniform(a, b)
    def m_randomint(u, a, b): return u.w.rng.randint(a, b)
    def m_notification(u, s): u.w.notes.append((round(u.w.t, 1), s))
    def m_trace(u, s, lv=0): u.w.traces.append((round(u.w.t, 1), s, lv))
    def m_abs(u, x): return abs(x)
    def m_sin(s, d): return math.sin(math.radians(d))
    def m_cos(s, d): return math.cos(math.radians(d))
    def m_sqrt(u, x): return math.sqrt(x)
    def m_logicaland(u, a, b): return a & b
    def m_leftshift(u, a, b): return a << b
    def m_logicalor(u, a, b): return a | b
    def m_logicalxor(u, a, b): return a ^ b
    def m_floor(u, x): return math.floor(x)
    def m_wait(u, s):
        g = getcurrent()
        if g is not u.w.hub: u.w.at(u.w.t + s, g.switch); u.w.hub.switch()
    def m_getlength(u, s): return len(s)
    def m_find(u, s, t, at=0): return s.lower().find(t.lower(), at)
    def m_substring(u, s, at, n=0): return s[at:at + n] if n else s[at:]
    def m_getformfromfile(u, i, f):
        if f == 'Tallowmound.esp': return u.w.numbered(i)
        if f in MASTERS: return u.w.form(f'fk:{i:06X}:{f}')
        if f not in u.w.mods: u.w.__dict__.setdefault('missed', []).append(f)  # a line in his log
        return u.w.mods.get(f, {}).get(i)  # nothing if the plugin or the number isn't there, as in the game
    def m_isinmenumode(u): return getattr(u.w, 'inmenu', False)
    def m_isobjectfavorited(u, f): return f.form in u.w.favourites
    def m_registerforgrabevent(u, f): pass
    def m_removecrossfade(u, t=1.): u.w.tints.discard(u.w.__dict__.pop('crossed', None))
    def m_getinibool(u, s): return False
    def m_ismovementcontrolsenabled(u): return u.w.controls
    m_isactivatecontrolsenabled = m_ismenucontrolsenabled = m_ismovementcontrolsenabled
    def m_shakecontroller(u, *a): pass
    def m_getmodbyname(u, n): return 255 if n in u.w.__dict__.get('unknown', ()) else MASTERS.index(n) if n in MASTERS else 41 + list(u.w.mods).index(n) if n in u.w.mods else 40 if u.w.ostim and n == 'OStim.esp' else 255
    def m_getitemhealthpercent(u, a, hand, slot): return a.__dict__.get('health_', {}).get(slot, 1.)
    def m_setitemhealthpercent(u, a, hand, slot, h): a.__dict__.setdefault('health_', {})[slot] = h
    def m_getpluginversion(u, n): return 1 if n in u.w.vrmods else -1
    # RaceMenu's layers of paint: {who: {layer: {(what, which): value}}}. Asking for them when it isn't there is a mistake
    def _skee(u, a=None): assert 'skee' in u.w.vrmods, 'RaceMenu asked, and it is not there'; return u.w.paint.setdefault(a.form.name, {}) if a is not None else None
    def m_getnumbodyoverlays(u): u._skee(); return 6
    def m_getnumhandoverlays(u): u._skee(); return 3
    m_getnumfeetoverlays = m_getnumhandoverlays
    def m_hasoverlays(u, a): u._skee(a); return a.form.name in u.w.layered
    def m_addoverlays(u, a): u._skee(a); u.w.layered.add(a.form.name)
    def m_addnodeoverridestring(u, a, her, node, k, i, v, keep): assert her and not node.startswith('Face') and k in (7, 8, 9) and (i == 0) == (k == 9), (k, i); u._skee(a); keep and u.w.paint[a.form.name].setdefault(node, {}).__setitem__(k, v)
    m_addnodeoverrideint = m_addnodeoverridefloat = m_addnodeoverridestring
    def m_removenodeoverride(u, a, her, node, k, i): p = u._skee(a).get(node, {}); p.pop(k, None); p or u.w.paint[a.form.name].pop(node, None)
    def m_registerfordropevent(u, f): pass
    def m_addignoredactor(u, a): assert a is not None
    m_addaggressionignoredactor = m_addragdollcollisionignoredactor = m_addignoredactor
    def m_getthreadcount(u): return len(u.w.threads)
    def m_getactors(u, i): return _Arr(u.w.threads[i]) if i < len(u.w.threads) and u.w.threads[i] else None
    def m_stop(u, i): u.w.threads[i] = []
    def m_quickstart(u, a, s='', f=None): u.w.threads.append(list(a)); return 0
    def m_hasnode(u, *a): return True
    def node(u, r, n):
        if r is u.w.player: return u.w.hands[0 if 'R Hand' in n else 1]
        side, up = (0, 116.) if 'Head' in n else (22 if ' R ' in n else -22, 64. if 'Hand' in n else 98.); h = math.radians(r.h); return (r.x + side * math.cos(h), r.y - side * math.sin(h), r.z + up)
    def m_getnodeworldpositionx(u, r, n, f): return u.node(r, n)[0]
    def m_getnodeworldpositiony(u, r, n, f): return u.node(r, n)[1]
    def m_getnodeworldpositionz(u, r, n, f): return u.node(r, n)[2]

class Cell(Obj):
    def __init__(s, id, loc): Obj.__init__(s, id, 'cell'); s.loc = loc; s.fog = None
    def m_setfogcolor(s, *c): assert len(c) == 6 and all(isinstance(q, int) and 0 <= q < 256 for q in c), c; s.fog = c; s.fogs = getattr(s, 'fogs', []) + [c]

class World:
    def __init__(w, seed=0, level=15, fuzz=0., lag=0., data=None):
        w.d = data or NOW; w.rng = random.Random(seed); w.rng2 = random.Random(seed + 999); w.level = level; w.fuzz = fuzz; w.lagmax = lag; Obj.W = w; w.t = 0.; w.t0 = 1000.; w.day = 1.; w.q = []; w.n = 0; w.o = {}; w.casts = []; w.files = []; w.left = []; w.curtain = -9.; w.sleepers = set(); w.closes = set(); w.cone = None; w.popped = []; w.blind = False; w.curtain = -9.; w.favourites = set(); w.people = []; w.aliases = []; w.heard = []; w.notes = []; w.traces = []; w.log = []; w.said = []; w.idles = []; w.goals = []; w.post = []; w.menus = []; w.fell = False; w.controls = True; w.ostim = False; w.vrmods = (); w.threads = []; w.hands = [(0., 0., 0.), (0., 0., 0.)]; w.errors = []; w.answer = lambda m: 0; w.bad_resurrect = 0.; w.spun = 0; w.noticed = 0.; w.sneak = True; w.eyes = 1.; w.pdps = 1.; w.hub = getcurrent()
        for n in ('utility', 'game', 'debug', 'math', 'imagespacemodifier', 'netimmerse', 'higgsvr', 'planck', 'othread', 'skse', 'stringutil', 'wornobject', 'po3_sksefunctions', 'nioverride'): setattr(w, n, Util(w))
        w.compile()
        w.mods = {}; w.tints = set(); w.bare = []; w.paint = {}; w.layered = set(); w.outside = Obj('outside', 'world'); w.barrow = Cell('TM_Barrow', None); w.away = Cell('away', None); w.o['TM_Barrow'] = w.barrow; w.barrow.loc = w.form('TM_Location'); w.away.loc = Obj('loc:away', 'Location', dict(kw=()))
        w.player = w.o['fk:000014:Skyrim.esm'] = Actor('fk:000014:Skyrim.esm', Obj('player', 'Npc'), (100., 300., 2.), 0., True, w.barrow); w.player.maxhp = w.player.hp = 100. * w.player.might * 1.6; w.hat = None
        for r in w.d.refs.values(): w.place(r)
        for q, r in w.d.recs.items():
            if r['t'] == 'Quest': w.form(q)
        w.away_spot = Ref('away_spot', None, (0., 0., 0.), 0., True, w.away)
        for o in list(w.o.values()):
            w.hang(o)
        for o in list(w.o.values()): w.bind(o)
        w.main = w.o['TM_MainQuest'].sc('tm_main'); w.night = w.o['TM_NightQuest'].sc('tm_night')
        w.form('fk:03372B:Skyrim.esm').done = True
        for o in list(w.o.values()):
            if o.kind == 'Quest' and 'StartGameEnabled' in o.rec.get('Flags', ''): o.fire('oninit')
        for a in w.aliases:
            if 'StartGameEnabled' in a.quest.rec.get('Flags', ''): a.fire('oninit')
        w.run(.2)
    def compile(w):
        g = dict(W=w, _Script=_Script, _Arr=_Arr, _int=_int, _div=_div, _cat=_cat, _as=w.cast, _Static=w.static, _enter=lambda s: None, _hit=w.hit, _spin=w.spin); exec(w.d.code, g); w.cls = {k: g[s.name] for k, s in w.d.scr.items()}
    # ---- making things
    def form(w, x):
        if x is None or x == '': return None
        if x in w.o: return w.o[x]
        q, _, a = x.partition('#')
        if a: w.form(q); return w.o[x]
        r = w.d.recs.get(x); o = w.o[x] = Obj(x, r['t'] if r else KINDS.get(x, 'vanilla') if KINDS.get(x) in ('Weapon', 'Armor', 'Ammunition', 'Book', 'Ingestible', 'Ingredient', 'SoulGem', 'MiscItem', 'Key', 'Scroll') else 'vanilla', r['f'] if r else {})
        if r: o.rec = dict(o.rec, kw=tuple(o.rec.get('Keywords', ())))
        if x.startswith('fk:039F82'): o.scripts['wicourierscript'] = type('C', (_Script,), dict(key='wicourierscript', reset=lambda s: None))(o)
        if o.kind == 'Quest':
            for al in o.rec.get('Aliases', ()):
                k = f"{x}#{al['ID']}"; z = w.o[k] = (PlaceAlias if al['Type'] == 'Location' else Alias)(k, o); z.name = al['Name']
                if al['Type'] == 'Location': z.loc = w.form(al['SpecificLocation'])
                else: w.aliases.append(z); z.ref = w.o.get(al.get('ForcedReference'))
        return o
    def place(w, r):
        f = r['f']; b = w.form(f['Base']); p = f['Placement']; o = (Actor if r['t'] == 'PlacedNpc' else Ref)(r['id'], b, tuple(map(float, p['Position'])), math.degrees(p['Rotation'][2]), 0x800 not in r['flags'], w.barrow); w.o[r['id']] = o
        if isinstance(o, Actor): w.people.append(o); o.think()
        return o
    def make(w, base, at, on=True, actor=False):
        actor = actor or base.kind == 'Npc'; w.n += 1; o = (Actor if actor else Ref)(f'new{w.n}', base, (at.x, at.y, at.z), at.h, on, at.cell); o.name = f'{base.name}~{w.n}'; w.o[o.id] = o
        if actor: w.people.append(o); o.think()
        w.bind(o); return o
    def bind(w, o):
        va = None
        if isinstance(o, Ref) and o.id in w.d.refs: va = w.d.refs[o.id]['f'].get('VirtualMachineAdapter')
        sets = [(o, x) for x in (va or {}).get('Scripts', [])]
        if isinstance(o, Ref) and o.base is not None: sets += [(o, x) for x in (o.base.rec.get('VirtualMachineAdapter') or {}).get('Scripts', [])]
        if o.kind == 'Quest':
            v = o.rec.get('VirtualMachineAdapter', {}); sets += [(o, x) for x in v.get('Scripts', [])]
            for al in v.get('Aliases', []): sets += [(w.o[f"{o.id}#{al['Property']['Alias']}"], x) for x in al['Scripts']]
        todo = []
        for ob, x in sets:
            k = x['Name'].lower()
            if k not in ob.scripts: ob.scripts[k] = w.cls[k](ob); todo.append((ob, k, x))
            elif getattr(ob.scripts[k], 'empty', None):
                m = ob.scripts[k].empty; ob.scripts[k].empty = None; todo.append((ob, k, dict(x, Properties=[p for p in x['Properties'] if p['Name'].lower() in m and w.rng.random() < .5])))
        for ob, k, x in todo:
            i = ob.scripts[k]; decl = w.d.scr[k].props; seen = set()
            for p in x['Properties']:
                n = p['Name'].lower(); t = decl[n][0]; seen.add(n)
                if 'Data' in p: v = _Arr(p['Data']) if isinstance(p['Data'], list) else p['Data']
                elif 'Objects' in p: v = _Arr(w.prop(q, t[:-2]) for q in p['Objects'])
                else: v = w.prop(p, t)
                setattr(i, 'p_' + n, v)
    def prop(w, p, t):
        k = p['Object'] + (f"#{p['Alias']}" if p['Alias'] >= 0 else ''); o = w.form(k); assert o is not None, k
        if t in w.d.scr:
            if t not in o.scripts: w.bind(o if o.kind != 'alias' else o.quest)
            return o.scripts[t] if t in o.scripts else next(i for k, i in o.scripts.items() if k in w.d.scr and w.d.scr[k].ext == t)
        return o
    def cast(w, x, t):
        if x is None: return None
        if t in w.cls or t == 'wicourierscript': return x.form.scripts.get(t)
        f = x.form; return x if {'actor': isinstance(f, Actor), 'armor': f.kind == 'Armor' or f is w.hat, 'objectreference': isinstance(f, Ref), 'weapon': f.kind == 'Weapon', 'book': f.kind == 'Book', 'potion': f.kind == 'Ingestible', 'ingredient': f.kind == 'Ingredient', 'soulgem': f.kind == 'SoulGem', 'miscobject': f.kind == 'MiscItem', 'key': f.kind == 'Key', 'scroll': f.kind == 'Scroll', 'formlist': f.kind == 'FormList', 'ammo': f.kind == 'Ammunition'}[t] else None
    def hang(w, o):
        if isinstance(o, Ref) and o.id in w.d.refs and w.d.refs[o.id]['f'].get('EnableParent'): o.parent = w.o[w.d.refs[o.id]['f']['EnableParent']['Reference']]
    def static(w, k):
        i = w.cls[k].__new__(w.cls[k]); object.__setattr__(i, 'form', None); return i
    def numbered(w, i): return w.o.get(w.d.numbered.get(i))
    def begin(w, q): q.fire('oninit')
    # ---- time
    def hit(w, s, n): COVER[(s, n)] = COVER.get((s, n), 0) + 1
    def spin(w):
        w.spun += 1
        if w.spun > 200000: raise Trouble('a loop that never ends')
    def at(w, t, f): w.n += 1; heapq.heappush(w.q, (t, w.n, f))
    def timer(w, o, slot, ev, s, _):
        tok = object(); setattr(o, slot, tok)
        def go():
            if getattr(o, slot) is tok: setattr(o, slot, None); o.fire(ev)
        w.at(w.t + s + (w.lag() if not isinstance(o, _Script) and not hasattr(o, 'form') or getattr(o, 'form', o).id not in NEWQ else w.rng2.random() * w.lagmax), go)  # the new quests have dice of their own, so the old nights can be compared throw for throw
    def lag(w): return w.rng.random() * w.lagmax
    def spawn(w, f, wait=0.):
        def go():
            w.spun = 0
            def run():
                try: f()
                except Exception as e:
                    import traceback; tb = traceback.extract_tb(e.__traceback__); w.errors.append((round(w.t, 2), type(e).__name__, str(e)[:160], ' < '.join(x.name for x in reversed(tb[2:]))[:300]))
            greenlet(run, w.hub).switch()
        w.at(w.t + wait, go) if wait > 0 or getcurrent() is not w.hub else go()
    def spend(w, extra=0.):  # a script waiting its turn: only when we are testing for that
        if w.fuzz and getcurrent() is not w.hub and w.rng.random() < w.fuzz:
            g = getcurrent(); w.at(w.t + w.rng.choice((.0, .02, .05, .15)) + extra, g.switch); w.hub.switch()
    def true(w, c):  # a condition on a button
        d = c['Data']; op = {'EqualTo': lambda a, b: a == b, 'GreaterThanOrEqualTo': lambda a, b: a >= b}[c['CompareOperator']]; k = d['$'][:-13]
        v = w.form(d['Global']).m_getvalue() if k == 'GetGlobalValue' else w.player.items.get(w.form(d['ItemOrList']), 0); return op(v, c['ComparisonValue'])
    def visible(w, m): return [i for i, b in enumerate(m.rec['MenuButtons']) if all(w.true(c) for c in b.get('Conditions', ()))]
    def menu(w, m):
        n = len(m.rec['MenuButtons']); b = w.answer(m); assert b is None or not n or b in w.visible(m), f'{m} answered with a button that is not there: {b} of {w.visible(m)}'
        if m.name == 'TM_PartMenu' or b is None: b = b if b is not None else n - 1
        assert 0 <= b < max(n, 1); w.menus.append((round(w.t, 1), m.name, b)); return b
    def run(w, s, dt=.1):
        end = w.t + s
        while w.t < end - 1e-6: w.tick(dt)
    def tick(w, dt=.1):
        w.t += dt; w.day += dt / 4320.
        while w.q and w.q[0][0] <= w.t: _, _, f = heapq.heappop(w.q); f()
        for a in w.people:
            if a.on and not a.dead and a.cell is w.barrow: w.live(a, dt)
        w.people = [a for a in w.people if not a.deleted]
    # ---- bodies
    def hostile(w, a, b):
        if a.ghost or b.ghost or b.dead or not b.on or a.av['aggression'] < 1: return False
        R, K, V = w.form('TM_RaiderFaction'), w.form('TM_AwakeFaction'), w.form('TM_RivalFaction')
        if b is w.player: return R in a.fac or V in a.fac
        return (R in a.fac and (K in b.fac or V in b.fac)) or (K in a.fac and (R in b.fac or V in b.fac)) or (V in a.fac and (K in b.fac or R in b.fac))
    def lit(w, x, y):  # how bright is it here, roughly, 0 to 1
        s = .06
        for i in range(7):
            if w.main.p_candles[i].p_lit: d = math.hypot(w.main.p_candlex[i] - x, w.main.p_candley[i] - y); s += max(0, 1 - d / 640) ** 1.3 * (1 if FLOOR.los(x, y, w.main.p_candlex[i], w.main.p_candley[i]) else 0)
        for a in w.people:
            if a.on and any(f.name == 'Torch01' for f in a.worn): d = math.hypot(a.x - x, a.y - y); s += max(0, 1 - d / 420) * .8
        return min(1, s)
    def detects(w, a):
        p = w.player; d = a.m_getdistance(p)
        if d > 1500 or p.ghost or not FLOOR.los(a.x, a.y, p.x, p.y): return False
        g = a.goal(); ang = math.atan2(p.x - a.x, p.y - a.y) - math.radians(a.h); front = math.cos(ang) > .1 or a.foe is p
        lit = w.lit(p.x, p.y); reach = (140 + 950 * lit) if w.sneak else (330 + 1150 * lit)
        return d < reach * (1 if front else .3) * w.eyes
    def live(w, a, dt):
        if a.stuckfor > 0: a.stuckfor -= dt; return
        a.calm = max(0, a.calm - dt)
        if a.foe is not None and (not w.hostile(a, a.foe) or a.m_getdistance(a.foe) > 1700): a.foe = None
        if a.foe is None and a.calm <= 0 and a.ai and a.av['aggression'] >= 1 and a.av['confidence'] > 0 and w.rng.random() < dt * 3:
            c = [(a.m_getdistance(b), i, b) for i, b in enumerate(w.people) if b is not a and w.hostile(a, b)]; c = [x for x in c if x[0] < 620 and FLOOR.los(a.x, a.y, x[2].x, x[2].y)]
            if w.hostile(a, w.player) and w.detects(a): c.append((a.m_getdistance(w.player), -1, w.player)); w.noticed += 1
            if c:
                a.foe = min(c)[2]
                if a.foe is not w.player and a.foe.foe is None and w.hostile(a.foe, a): a.foe.foe = a
        sp = a.av['speedmult'] / 100.; undead = 'Draugr' in str(a.base.rec.get('CombatStyle')) or a.base.name.startswith('TM_Npc')
        if a.foe is not None and a.ai:
            b = a.foe; bow = any('Bow' in f.name for f in a.items); d = a.m_getdistance(b); reach = 900 if bow else 110
            if d > reach: w.go(a, b.x, b.y, (230 if not undead else 130) * sp * dt)
            else:
                a.swing -= dt; a.h = math.degrees(math.atan2(b.x - a.x, b.y - a.y))
                if a.swing <= 0:
                    a.swing = w.rng.uniform(1.2, 2.2) if not bow else w.rng.uniform(2.2, 3.6)
                    if w.rng.random() < (.6 if b is not w.player else .5) * (.6 if bow else 1): b.hurt(15.5 * a.might * (1.35 if bow else 1) * (w.shield if b is w.player else 1), a)
            return
        if not a.ai or a.restrained: return
        g = a.goal()
        if g is not None and g.cell is a.cell:
            r = a.pk[1]['Radius']; d = math.hypot(g.x - a.x, g.y - a.y)
            if d > max(r * .5, 10): w.go(a, g.x, g.y, RUN[a.pk[2]] * (.8 if undead else 1) * sp * dt)
            elif d > 0: a.h = g.h
    shield = .6
    def go(w, a, gx, gy, far):
        x, y = FLOOR.step(a.x, a.y, gx, gy, far)
        for i in range(5):  # a closed gate is a closed gate
            k = w.night.p_sockets[i]
            if k.p_gatedown and a is not w.player:
                if i == 2:
                    if (a.x > 444) != (x > 444) and abs(a.y - 1560) < 400: return
                elif (a.y > k.p_gateline) != (y > k.p_gateline): return
        if abs(x - a.x) + abs(y - a.y) > .01: a.h = math.degrees(math.atan2(x - a.x, y - a.y))
        a.x, a.y = x, y
    # ---- the player's doings
    def press(w, o, who=None): o = w.o[o] if isinstance(o, str) else o.form; o.on and o.fire('onactivate', (who or w.player).form)
    def black(w):  # is there anything to see at all just now?
        if w.t - w.curtain < 2.5: return True
        for t, k, *r in reversed(w.log):
            if w.t - t > 10: return False
            if k == 'fade' and r[0] in FADES and FADES[r[0]][0] <= w.t - t <= FADES[r[0]][1]: return True
        return False
    def pass_(w, hours):  # he waits, or sleeps where the game lets him: a menu opens, the clock jumps, and it closes
        [s.fire('onmenuopen', n) for s, n in list(w.closes)]; w.day += hours / 24.; [s.fire('onmenuclose', n) for s, n in list(w.closes)]
    def moved(w):
        c = w.player.cell
        if c is not getattr(w, 'wasin', w.barrow): w.wasin = c; w.curtain = w.t; w.o['TM_MainQuest#0'].fire('onlocationchange', None, c.loc)
    def equipped(w, f): w.o['TM_MainQuest#0'].fire('onobjectequipped', f, None)
    # ---- a save made with one version, opened with another
    def update(w, data, chance=.5):
        """What a save keeps and what it doesn't. Kept: where things are, what is switched on, every script variable and every
        property that was ever filled. Not kept: the code. New on an old script: a variable starts at nothing; a property comes
        filled or doesn't, and nobody may count on it. New quests may not have started by themselves."""
        old = w.d; w.d = data; w.compile(); R = w.rng; had = set(w.o)
        for id, o in w.o.items():   # the records are read again from the new file
            r = data.recs.get(id)
            if r and not isinstance(o, Ref): o.rec = dict(r['f'], kw=tuple(r['f'].get('Keywords', ())))
        new = [r for k, r in data.refs.items() if k not in had]; [w.place(r) for r in new]
        for q, r in data.recs.items():
            if r['t'] == 'Quest': w.form(q)
        fresh = [o for k, o in w.o.items() if k not in had]
        for o in fresh:
            if o.kind == 'Quest': o.going = R.random() < chance if 'StartGameEnabled' in o.rec.get('Flags', '') else False
        [w.hang(o) for o in fresh]
        for o in [o for k, o in list(w.o.items()) if k in had]:
            for k, i in list(o.scripts.items()):
                if k not in w.cls: continue
                n = w.cls[k](o); keep = i.__dict__
                was = old.scr.get(k); now = data.scr[k]
                for v, (t, d) in now.vars.items():   # the same name and kind stays; a new one starts at nothing or at what the source says
                    if v in was.vars and was.vars[v][0] == t: n.__dict__['v_' + v] = keep['v_' + v]
                    elif R.random() < .5: n.__dict__['v_' + v] = {'int': 0, 'float': 0., 'bool': False, 'string': ''}.get(t)
                missing = []
                for v, (t, d, fl) in now.props.items():
                    if v in was.props and was.props[v][0] == t: n.__dict__['p_' + v] = keep['p_' + v]
                    elif 'hidden' in fl and R.random() < .5: n.__dict__['p_' + v] = {'int': 0, 'float': 0., 'bool': False, 'string': ''}.get(t)
                    elif 'hidden' not in fl: missing.append(v)
                n.empty = missing; i.__dict__ = n.__dict__; o.scripts[k] = n   # anything half way through an old line of code finishes it, on the same memory
        w.swap(); [w.bind(o) for o in list(w.o.values())]
        w.main = w.o['TM_MainQuest'].sc('tm_main'); w.night = w.o['TM_NightQuest'].sc('tm_night')
        for o in fresh:
            if o.kind == 'Quest' and o.going: o.fire('oninit')
        return fresh
    def swap(w):  # every old reference to a script now means the new one
        def fix(x): return x.form.scripts.get(x.key, x) if isinstance(x, _Script) and x.__dict__.get('form') is not None else x
        for o in list(w.o.values()):
            for i in o.scripts.values():
                for k, v in list(i.__dict__.items()):
                    if isinstance(v, _Script): i.__dict__[k] = fix(v)
                    elif isinstance(v, _Arr):
                        for n, x in enumerate(v): list.__setitem__(v, n, fix(x))
    def load(w, gap=None): w.curtain = w.t; w.t0 = w.rng.uniform(1, 5) - w.t if gap is None else w.t0 + gap; w.o['TM_MainQuest#0'].fire('onplayerloadgame')
