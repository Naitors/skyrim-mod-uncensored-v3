"""Reads the game as Mod Organizer would show it: which file wins, what is in the archives, what the plugins say.
Only reads. Used on the gaming PC by tools/wardrobe.py, look.py and dye.py, and here by checks/gaming_pc.py on a pretend one."""
import functools, io, mmap, os, re, struct, sys, zlib
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + '/installer'); sys.path.append(ROOT + '/checks')   # the last one for safety.py: every rule and every limit that protects people, his saves and his PC
import tallowmound_setup as T
(LOCAL, LIST), (SHAPES, SHAPELIST), (FACES, FACELIST), (BODIES, BODYLIST) = T.MADE.items()   # the mod folders tools/dye.py, shapes.py, faces.py (with reach.py) and bodies.py make on that PC, and the list of what is in each
BASE = ['Skyrim.esm', 'Update.esm', 'Dawnguard.esm', 'HearthFires.esm', 'Dragonborn.esm', 'SkyrimVR.esm']
SLOTS = {30: 'head', 31: 'hair', 32: 'body', 33: 'hands', 34: 'forearms', 35: 'necklace', 36: 'ring', 37: 'feet', 38: 'calves', 39: 'shield', 40: 'tail', 41: 'long hair', 42: 'circlet', 43: 'ears'}
slots = lambda mask: [i + 30 for i in range(32) if mask >> i & 1]


class Bsa:
    """A Skyrim SE/VR archive (version 105), or an old one (104)."""
    def __init__(s, path):
        s.path = path; s.at = {}; f = open(path, 'rb'); h = f.read(36); s.v = struct.unpack_from('<I', h, 4)[0]
        if h[:4] != b'BSA\0' or s.v not in (104, 105): raise ValueError(f'{path}: not an archive this can read')
        _, _, off, s.flags, nd, nf, _, lf, _ = struct.unpack('<4s8I', h); f.seek(off); rec = '<QIIQ' if s.v == 105 else '<QII'; cnt = [struct.unpack(rec, f.read(struct.calcsize(rec)))[1] for _ in range(nd)]; got = []
        for c in cnt:
            d = f.read(f.read(1)[0]).rstrip(b'\0').decode('cp1252')
            for _ in range(c): _, z, o = struct.unpack('<QII', f.read(16)); got.append((d, z, o))
        for (d, z, o), n in zip(got, f.read(lf).split(b'\0')): s.at[(d + '\\' + n.decode('cp1252')).lower()] = (z, o)
        f.close()
    def read(s, name):
        z, o = s.at[name]; packed = bool(s.flags & 4) != bool(z & 0x40000000); z &= 0x3FFFFFFF
        with open(s.path, 'rb') as f: f.seek(o); b = f.read(z)
        if s.flags & 0x100: b = b[1 + b[0]:]
        if not packed: return b
        n = struct.unpack_from('<I', b)[0]
        if s.v == 104: return zlib.decompress(b[4:])
        import lz4.frame
        b = lz4.frame.decompress(b[4:]); assert len(b) == n, (name, len(b), n); return b


class Pc:
    """One Mod Organizer, one profile. The locally dyed clothes and the locally built shapes count as switched on wherever they have been made, because
    the mod's own profile will have them on, and so does the plugin that lets one more face wear a dress; local=False and shapes=False and faces=False leave them out, for whoever wants to see what is there without them."""
    def __init__(s, root, profile=None, local=True, shapes=True, faces=True):
        s.mo = T.MO2(root)
        if profile: s.mo.use(profile)
        if not s.mo.prof: raise SystemExit(f'No profile called {profile or s.mo.current!r} in {s.mo.profiles}')
        s.on = s.mo.enabled(); made = lambda name, L: (lambda d: d if d and T.ci(d, L) else None)(T.ci(s.mo.mods, name)); dyed = local and made(LOCAL, LIST); faces = faces and made(FACES, FACELIST)
        for name, d in ((SHAPES, shapes and made(SHAPES, SHAPELIST)), (LOCAL, dyed), (FACES, faces)):
            if not d: s.on = [(n, q) for n, q in s.on if n.lower() != name.lower()]
            elif name.lower() not in [n.lower() for n, _ in s.on]: s.on.insert(0, (name, d))
        s.homes = [('Overwrite', s.mo.over)] + s.on + [('the game', s.mo.data)]; s.homes = [(n, p) for n, p in s.homes if p and os.path.isdir(p)]
        s.where = {}
        for n, p in reversed(s.homes):
            for k, q in T.ls(p).items():
                if k.endswith(('.esp', '.esm', '.esl')): s.where[k] = (q, n)
        L = [l.strip() for l in T.words(T.ci(s.mo.prof, 'plugins.txt')).splitlines() if l.strip() and l[0] != '#']; act = [l[1:] for l in L if l[0] == '*'] if any(l[0] == '*' for l in L) else L
        for d, n in ((dyed, LOCAL), (faces, FACES)):
            if d and n.lower() + '.esp' in s.where and n.lower() + '.esp' not in map(str.lower, act): act.append(n + '.esp')
        low = {a.lower() for a in act}; s.active = [os.path.basename(s.where[m.lower()][0]) for m in [b for b in BASE if b.lower() not in low] + act if m.lower() in s.where]
        s.esl = bool(s.find('SKSE\\Plugins\\skyrimvresl.dll', loose=True))
    @functools.cached_property
    def archives(s):  # the later one wins
        out = []; data = s.mo.data
        first = [q for k, q in sorted(T.ls(data).items()) if k.endswith('.bsa')] if data else []; names = {os.path.basename(q).lower() for q in first}
        for m in s.active:
            for n in (m[:-4] + '.bsa', m[:-4] + ' - Textures.bsa'):
                if n.lower() in names: continue
                q = next((q for _, p in s.homes for q in [T.ci(p, n)] if q), None)
                if q: first.append(q)
        for q in first:
            try: out.append(Bsa(q))
            except (ValueError, OSError, struct.error) as e: print('  skipped an archive:', e, file=sys.stderr)
        return out
    def find(s, name, loose=False):
        """Where this game file really comes from: ('mod', path) or ('archive', Bsa), or None."""
        name = name.replace('/', '\\').lower().lstrip('\\'); part = name.split('\\')
        for n, p in s.homes:
            q = T.ci(p, *part)
            if q and os.path.isfile(q): return n, q
        if not loose:
            for a in reversed(s.archives):
                if name in a.at: return os.path.basename(a.path), a
    def read(s, name):
        r = s.find(name)
        if not r: return None
        return open(r[1], 'rb').read() if isinstance(r[1], str) else r[1].read(name.replace('/', '\\').lower().lstrip('\\'))

    # ---------------------------------------------------------------- plugins
    @functools.lru_cache(None)
    def strings(s, plugin):
        out = {}
        b = s.read(f'strings\\{plugin[:-4]}_english.strings') or s.read(f'strings\\{plugin[:-4]}_en.strings')
        if b:
            n, _ = struct.unpack_from('<II', b)
            for i in range(n): k, o = struct.unpack_from('<II', b, 8 + 8 * i); o += 8 + 8 * n; out[k] = b[o:b.index(b'\0', o)]
        return out
    @functools.lru_cache(None)
    def records(s, plugin, kinds):
        """[(kind, (plugin it was born in, last six digits), {field: [bytes]})] of these kinds in one plugin."""
        q = s.where[plugin.lower()][0]; h = T.head(q); out = []
        if not h: return out
        with open(q, 'rb') as f: b = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)   # only the groups asked for are ever read
        low = [m for m in h['masters']] + [os.path.basename(q)]; i = 24 + struct.unpack_from('<I', b, 4)[0]; local = h['flags'] & 0x80
        while i + 24 <= len(b) and b[i:i + 4] == b'GRUP':
            k = struct.unpack_from('<I', b, i + 4)[0]; tag = b[i + 8:i + 12].decode('latin-1'); j = i + 24
            while tag in kinds and j + 24 <= i + k:
                z, fl, fid = struct.unpack_from('<III', b, j + 4)
                if b[j:j + 4] == b'GRUP': j += z; continue
                d = b[j + 24:j + 24 + z]; j += 24 + z
                if fl & 0x40000: d = zlib.decompress(d[4:])
                F = {}; p = 0; big = 0
                while p + 6 <= len(d):
                    t, n = d[p:p + 4].decode('latin-1'), struct.unpack_from('<H', d, p + 4)[0]; n = big or n; big = 0; v = d[p + 6:p + 6 + n]; p += 6 + n
                    if t == 'XXXX': big = struct.unpack('<I', v)[0]; continue
                    F.setdefault(t, []).append(v)
                if local and len(F.get('FULL', [b''])[0]) == 4: F['FULL'] = [s.strings(os.path.basename(q)).get(struct.unpack('<I', F['FULL'][0])[0], b'')]
                F['~deleted'] = bool(fl & 0x20); out.append((tag, link(fid, low), F, low))
            if k < 24: break
            i += k
        return out
    @functools.lru_cache(None)
    def table(s, kind):
        """{(plugin, digits): (fields, masters, plugin that wins)} for everything of a kind that is switched on."""
        out = {}
        for m in s.active:
            for t, f, F, low in s.records(m, (kind,)):
                if F['~deleted']: out.pop(key(f), None)
                else: out[key(f)] = (F, low, m, f)
        return out
    def npc(s, plugin, digits): return s.table('NPC_').get((plugin.lower(), digits))
    def race_of(s, F, low): f = link(struct.unpack('<I', F['RNAM'][0])[0], low); return key(f)
    def race_name(s, k): r = s.table('RACE').get(k); return text(r[0], 'EDID') if r else f'{k[0]}:{k[1]:06X}'

    # ---------------------------------------------------------------- clothes
    def armo(s, plugin, digits):
        "Its record, with what it takes from the one it is built on: (fields, whose masters its numbers count in, the plugin that wins, what it is)."
        r = s.table('ARMO').get((plugin.lower(), digits))
        if not r: return None
        F, low, by, f = r; seen = 0
        while 'TNAM' in F and seen < 5:  # built on another one: that has the shapes
            t = s.table('ARMO').get(key(link(struct.unpack('<I', F['TNAM'][0])[0], low))); seen += 1
            if not t: break
            F2, low, _, _ = t; F = {**F2, 'EDID': r[0].get('EDID', [b'']), 'FULL': r[0].get('FULL', [b''])}
            if 'TNAM' not in F2: F.pop('TNAM', None)
        return F, low, by, f
    def armor(s, plugin, digits):
        """What there is to know about a piece of clothing, or None."""
        r = s.armo(plugin, digits)
        if not r: return None
        F, low, by, f = r; shapes = []
        for v in F.get('MODL', []):
            if len(v) != 4: continue
            k = key(link(struct.unpack('<I', v)[0], low)); a = s.table('ARMA').get(k)
            if a: A, al, _, _ = a; shapes.append(dict(key=k, swap=[(n, i, key(link(t, al))) for n, t, i in swaps(A.get('MO3S', [b''])[0])], races={key(link(struct.unpack('<I', x)[0], al)) for x in A.get('RNAM', []) + [m for m in A.get('MODL', []) if len(m) == 4]}, slots=slots(mask(A)), hers=text(A, 'MOD3'), his=text(A, 'MOD2'), id=text(A, 'EDID')))
        return dict(plugin=f[0], id=f'{f[1]:06X}', edid=text(F, 'EDID'), name=text(F, 'FULL'), slots=slots(mask(F)), shapes=shapes, by=by)
    def clothes(s, plugin=None):
        for k, (F, low, by, f) in s.table('ARMO').items():
            if not plugin or k[0] == plugin.lower(): yield s.armor(f[0], f[1])
    def repaint(s, S, x):
        """The same shapes with the pictures one record of clothing hands them. That is how most mods make five colours out of one mesh."""
        out = []
        for q in S:
            for n, i, k in x.get('swap', ()):
                r = s.table('TXST').get(k)
                if r and (n.lower() == q['name'].lower() if n else i == q['at']):
                    t = [('textures\\' + text(r[0], f).replace('/', '\\').lower()).replace('textures\\textures\\', 'textures\\') if text(r[0], f) else None for f in ('TX00', 'TX01', 'TX02', 'TX07')]; old = (q['tex'] + ['', ''])[:max(2, len(q['tex']))]; q = dict(q, tex=[t[0] or old[0], t[1] or old[1]] + [t[2] if i == 5 and o and t[2] else t[3] if i == 7 and o and t[3] else o for i, o in enumerate(old[2:], 2)])   # where it shines and how is numbered differently in a plugin than in a mesh
            out.append(q)
        return out
    def fits(s, a, race):
        """The shapes this race would be drawn in. None at all: a hole."""
        r = s.table('RACE').get(race); also = {race}
        if r and 'RNAM' in r[0] and len(r[0]['RNAM'][0]) == 4: also.add(key(link(struct.unpack('<I', r[0]['RNAM'][0])[0], r[1])))
        return [x for x in a['shapes'] if x['races'] & also and x['hers']]

def link(fid, low): i = fid >> 24; return low[min(i, len(low) - 1)], fid & 0xFFFFFF
key = lambda f: (f[0].lower(), f[1])
def swaps(b):
    "The other pictures in a clothing record: [(the shape's name, texture set, the shape's place in the mesh)]"
    out = []; o = 4
    for _ in range(struct.unpack_from('<I', b)[0] if len(b) >= 4 else 0):
        n = struct.unpack_from('<I', b, o)[0]; out.append((b[o + 4:o + 4 + n].rstrip(b'\0').decode('cp1252', 'replace'), *struct.unpack_from('<II', b, o + 4 + n))); o += 12 + n
    return out
def text(F, k): return F.get(k, [b''])[0].split(b'\0')[0].decode('utf-8', 'replace') if _utf(F.get(k, [b''])[0]) else F[k][0].split(b'\0')[0].decode('cp1252', 'replace')
def _utf(b):
    try: b.decode('utf-8'); return True
    except UnicodeDecodeError: return False
def mask(F): v = F.get('BOD2') or F.get('BODT'); return struct.unpack_from('<I', v[0])[0] if v else 0


# ---------------------------------------------------------------- shapes on a body
def _mat(t):
    r, o = t['Rotation'], t['Translation']; M = np.eye(4); M[:3, :3] = np.array([[r[f'm{j}{i}'] for j in (1, 2, 3)] for i in (1, 2, 3)]) * (t.get('Scale') or 1.); M[:3, 3] = o['x'], o['y'], o['z']; return M
_xyz = lambda v: (v['x'], v['y'], v['z'])
_half = lambda a: np.array(a, np.uint16).view(np.float16).astype(float)
def open_nif(data):
    import nif
    v = struct.unpack_from('<I', data, data.index(b'\n') + 1 + 4 + 1 + 4 + 4)[0]
    if v not in (83, 100): raise ValueError(f'a mesh for another game (stream {v})')
    if nif.BSVER != v: nif.BSVER = v; nif.schema().fields.clear()
    try: return nif.Nif.read(data)
    finally:
        if nif.BSVER != 100: nif.BSVER = 100; nif.schema().fields.clear()
def bones(data, kin=None):
    """Where every bone of a skeleton is when it stands still: {name: 4x4}. kin: a dictionary that gets {name: all that it hangs on}."""
    n = open_nif(data); out = {}
    def walk(i, M, up=()):
        t, b = n.blocks[i]
        if 'Translation' not in b or 'Children' not in b: return
        M = M @ _mat(b); k = name(n, b); out[k] = M; up = (*up, k)
        if kin is not None: kin[k] = up
        for c in b['Children']:
            if c >= 0: walk(c, M, up)
    for r in n.roots: walk(r, np.eye(4))
    return out
def name(n, b): i = b['Name']; i = i.get('Index', i) if isinstance(i, dict) else i; return n.strings[i] if isinstance(i, int) and 0 <= i < len(n.strings) else ''
@functools.lru_cache(48)
def _raw(data):
    "What of that doesn't depend on where her bones are. Reading a mesh takes a hundred times as long as moving it."
    n = open_nif(data); out = []; up = {}
    def walk(i, M):
        t, b = n.blocks[i]
        if 'Children' in b:
            M = M @ _mat(b); up[i] = M
            for c in b['Children']:
                if c >= 0: walk(c, M)
        elif 'TriShape' in t or 'TriStrips' in t: out.append((i, M @ _mat(b)))
    for r in n.roots: walk(r, np.eye(4))
    res = []
    for at, (i, M) in enumerate(out):
        t, b = n.blocks[i]; V = N = UV = None; W = None; F = []; sk = b.get('Skin', b.get('Skin Instance', -1)); parts = []; hid = bool((b.get('Flags') or 0) & 1)
        inst = n.blocks[sk][1] if sk is not None and sk >= 0 else None; pt = n.blocks[inst['Skin Partition']][1] if inst and inst.get('Skin Partition', -1) >= 0 else None
        if 'Vertex Data' in b or 'Vertices' in b or 'Vertex Desc' in b:
            vd = b.get('Vertex Data') or (pt or {}).get('Vertex Data') or []; F = [(f['v1'], f['v2'], f['v3']) for f in b.get('Triangles') or []]
            if not vd: continue
            V = np.array([_xyz(q) for q in (b['Vertices'] if t == 'BSDynamicTriShape' else [q['Vertex'] for q in vd])], float); UV = np.array([_half([q['UV']['u'], q['UV']['v']]) for q in vd]) if 'UV' in vd[0] else np.zeros((len(V), 2)); N = np.array([_xyz(q['Normal']) for q in vd]) / 127.5 - 1 if 'Normal' in vd[0] else None
            if inst and 'Bone Weights' in vd[0]: W = np.array([_half(q['Bone Weights']) for q in vd]), np.array([q['Bone Indices'] for q in vd])
            if pt and not F: F = [(f['v1'], f['v2'], f['v3']) for p in pt['Partitions'] for f in (p.get('Triangles Copy') or [])]
        else:
            D = n.blocks[b['Data']][1]; V = np.array([_xyz(q) for q in D['Vertices']], float); N = np.array([_xyz(q) for q in D['Normals']], float) if D.get('Normals') else None; u = D.get('UV Sets') or []; UV = np.array([(q['u'], q['v']) for q in u[0]], float) if u else np.zeros((len(V), 2)); F = [(f['v1'], f['v2'], f['v3']) for f in D.get('Triangles') or []]
            if not F:
                for s in D.get('Points') or []: F += [(s[k], s[k + 1], s[k + 2]) if k % 2 == 0 else (s[k + 1], s[k], s[k + 2]) for k in range(len(s) - 2) if len({s[k], s[k + 1], s[k + 2]}) == 3]
            if inst:
                w, ix = np.zeros((len(V), 8)), np.zeros((len(V), 8), int); c = np.zeros(len(V), int)
                for k, q in enumerate(n.blocks[inst['Data']][1]['Bone List']):
                    for x in q.get('Vertex Weights') or []:
                        j = x['Index']
                        if c[j] < 8: w[j, c[j]], ix[j, c[j]] = x['Weight'], k; c[j] += 1
                W = w, ix
        F = np.array(F, int).reshape(-1, 3); skin = None
        if inst and W is not None: d = n.blocks[inst['Data']][1]; skin = W, [up.get(k) for k in inst['Bones']], [name(n, n.blocks[k][1]) for k in inst['Bones']], [_mat(q['Skin Transform']) for q in d['Bone List']]; parts = [int(p.get('Body Part', 0)) for p in inst.get('Partitions') or []]
        x = b.get('Shader Property', -1); sh = n.blocks[x] if x is not None and x >= 0 else ('', {}); tx = sh[1].get('Texture Set', -1); tx = [_s(q) for q in n.blocks[tx][1]['Textures']] if tx is not None and tx >= 0 else [_s(sh[1].get('Source Texture', ''))]
        ti = sh[1].get('Skin Tint Color') or sh[1].get('Hair Tint Color'); al = b.get('Alpha Property', -1); al = n.blocks[al][1] if al is not None and al >= 0 else None
        res.append(dict(name=name(n, b), at=at, V=V, N=N, UV=UV, F=F, M=M, skin=skin, tex=tx, tint=(ti['r'], ti['g'], ti['b']) if ti else None, kind=sh[1].get('Shader Type', sh[1].get('Skyrim Shader Type', 0)), alpha=None if al is None else (int(al['Flags']) if not isinstance(al['Flags'], dict) else 237, al.get('Threshold', 128)), part=parts, hidden=hid))
    return res
def shapes(data, skel=None, move=None):
    """Everything drawable in a mesh, standing on that skeleton: [dict(name, V, N, UV, F, tex, tint, kind, alpha, part)].
    move(name of a bone, where it is, whether the skeleton has it) -> where it is in another posture. R is then where each corner was before."""
    res = []
    for q in _raw(bytes(data)):
        V, N, F, M = q['V'], q['N'], q['F'].copy(), q['M']; lost = []; R = None
        if q['skin']:
            (w, ix), own, nm, K = q['skin']; B = []; A = []
            for k, K_ in enumerate(K):
                G = (skel or {}).get(nm[k])
                if G is None:
                    G = own[k]
                    if skel is not None: lost.append(nm[k])
                A.append(G @ K_); B.append(move(nm[k], G, nm[k] in (skel or {})) @ K_ if move else A[-1])
            B, A = np.array(B), np.array(A); w = w / np.maximum(w.sum(1, keepdims=True), 1e-6)
            if move: R = np.einsum('vk,vkij,vj->vi', w, A[np.minimum(ix, len(A) - 1)], np.c_[V, np.ones(len(V))])[:, :3]
            T4 = np.einsum('vk,vkij->vij', w, B[np.minimum(ix, len(B) - 1)]); V = np.einsum('vij,vj->vi', T4, np.c_[V, np.ones(len(V))])[:, :3]
            if N is not None: N = np.einsum('vij,vj->vi', T4[:, :3, :3], N)
        else:
            V = V @ M[:3, :3].T + M[:3, 3]
            if N is not None: N = N @ M[:3, :3].T
        if N is None and len(F):  # none stored: work them out, sharing across seams in the picture
            g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); _, same = np.unique(np.round(V, 3), axis=0, return_inverse=True); same = same.ravel(); A = np.zeros((same.max() + 1, 3)); [np.add.at(A, same[F[:, k]], g) for k in range(3)]; N = A[same]
        if N is not None: N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        res.append(dict({k: v for k, v in q.items() if k not in ('M', 'skin')}, V=V, N=N, UV=q['UV'].copy(), F=F, tex=list(q['tex']), part=list(q['part']), lost=sorted(set(lost)), R=V if R is None else R))
    return res
def _s(q):
    q = q.get('Value', q) if isinstance(q, dict) else q
    q = (q or '').replace('/', '\\').strip('\0').lower(); return q[q.rfind('textures\\'):] if 'textures\\' in q else ('textures\\' + q if q else '')
def edges(V, F, P=None):
    """Rings of open edge: where one mesh stops and the next has to begin. [points of a ring, longest first]. P: the same corners somewhere else; the rings are then found in V and given in P."""
    _, same = np.unique(np.round(V, 2), axis=0, return_inverse=True); same = same.ravel(); G = same[F]; G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]; E = np.sort(np.concatenate([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]), 1); u, c = np.unique(E, axis=0, return_counts=True); E = u[c == 1]
    if not len(E): return []
    par = {}
    def top(a):
        while par.setdefault(a, a) != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b in E: par[top(int(a))] = top(int(b))
    at = np.zeros((same.max() + 1, 3)); at[same] = V if P is None else P; R = {}
    for a in np.unique(E): R.setdefault(top(int(a)), []).append(at[a])
    return sorted((np.array(r) for r in R.values() if len(r) > 5), key=lambda r: -len(r))
def picture(data):
    from PIL import Image
    return Image.open(io.BytesIO(data)).convert('RGBA')
