"""A pretend gaming PC: a small Mod Organizer with plugins, archives, shapes and a RaceMenu, all made here. For checks/gaming_pc.py.
Real shapes can be handed in to try the tools on them; none are kept in this project."""
import json, os, re, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT + '/tools', HERE]
z = lambda s: s.encode('cp1252') + b'\0'
FK = json.load(open(ROOT + '/build/fk.json')); H = json.load(open(ROOT + '/data/house.json'))
def w(p, b): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b if isinstance(b, bytes) else b.encode())


def plugin(masters, recs, flags=0, pack=False, version=1.7):
    "recs: [(kind, number with its load order part, [(field, bytes)])]"
    import zlib
    sub = lambda t, d: t.encode() + struct.pack('<H', len(d)) + d if len(d) < 65536 else b'XXXX' + struct.pack('<HI', 4, len(d)) + t.encode() + b'\0\0' + d
    h = sub('HEDR', struct.pack('<fII', version, len(recs), 0x800)) + b''.join(sub('MAST', z(m)) + sub('DATA', b'\0' * 8) for m in masters); out = b'TES4' + struct.pack('<IIIIHH', len(h), flags, 0, 0, 44, 0) + h
    for k in dict.fromkeys(r[0] for r in recs):
        g = b''
        for n, (t, i, F) in enumerate(r for r in recs if r[0] == k):
            b = b''.join(sub(*f) for f in F); fl = 0
            if pack and n % 2: b = struct.pack('<I', len(b)) + zlib.compress(b); fl = 0x40000
            g += t.encode() + struct.pack('<IIIIHH', len(b), fl, i, 0, 44, 0) + b
        out += b'GRUP' + struct.pack('<I4sIII', len(g) + 24, k.encode(), 0, 0, 0) + g
    return out
def archive(files, packed=True, named=True):
    "A version 105 archive with something in it, squeezed or not."
    import lz4.frame
    from collections import defaultdict
    D = defaultdict(list); [D[n.rsplit('\\', 1)[0]].append(n) for n in sorted(files)]; ld = sum(len(d) + 1 for d in D); nm = b''.join(z(n.rsplit('\\', 1)[1]) for d in D for n in D[d]); fl = 3 | (4 if packed else 0) | (0x100 if named else 0)
    head = b'BSA\0' + struct.pack('<8I', 105, 36, fl, len(D), len(files), ld, len(nm), 1); at = 36 + 24 * len(D) + ld + len(D) + 16 * len(files) + len(nm); names = b''; data = b''
    for d in D:
        names += bytes([len(d) + 1]) + z(d)
        for i, n in enumerate(D[d]):
            b = files[n]; own = i % 3 == 2  # some the other way round from the rest
            if packed != own: b = struct.pack('<I', len(b)) + lz4.frame.compress(b)
            if named: b = bytes([len(n)]) + n.encode() + b
            names += struct.pack('<QII', 1, len(b) | (0x40000000 if own else 0), at + len(data)); data += b
    return head + b''.join(struct.pack('<QIIQ', 1, len(D[d]), 0, 0) for d in D) + names + nm + data
def dds(col, n=64):
    import textures, tempfile
    with tempfile.NamedTemporaryFile(suffix='.dds') as f: a = np.zeros((n, n, 4), np.uint8); a[...] = (*col, 255); a[::8, :, :3] = np.array(col) // 2; textures.dds(f.name, a, 'BC1'); return open(f.name, 'rb').read()


def picture(a, kind='BC1'):
    "A picture file with all its smaller sizes, out of an array of red, green, blue and alpha. BC7 the way newer mods pack them; 'raw' not packed at all."
    import textures, tempfile, etcpak
    if kind in ('BC1', 'BC3'):
        with tempfile.NamedTemporaryFile(suffix='.dds') as f: textures.dds(f.name, a, kind); return open(f.name, 'rb').read()
    out = []; m = a.astype(np.float32); h, w = a.shape[:2]
    while True:
        b = np.clip(m + .5, 0, 255).astype(np.uint8); y, x = b.shape[:2]
        if kind == 'raw': out.append(b[..., [2, 1, 0, 3]].tobytes())
        else: q = np.pad(b, ((0, -y % 4), (0, -x % 4), (0, 0)), 'edge').copy(order='C'); out.append(etcpak.compress_bc7(q.tobytes(), q.shape[1], q.shape[0]))
        if y == x == 1: break
        m = m.reshape(y // 2, 2, x // 2, 2, 4).mean((1, 3))
    fmt = (0x41, b'\0\0\0\0', 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000) if kind == 'raw' else (4, b'DX10', 0, 0, 0, 0, 0)
    return struct.pack('<4sIIIIIII44xII4sIIIIIIIIII', b'DDS ', 124, 0xA1007, h, w, len(out[0]), 0, len(out), 32, *fmt, 0x401008, 0, 0, 0, 0) + (b'' if kind == 'raw' else struct.pack('<5I', 98, 3, 0, 1, 0)) + b''.join(out)
def cloth(col, n=128, seed=1, trim=()):
    "A woven stuff: threads, folds, and whatever else is sewn on, as (first row, last row, colour) in hundredths."
    g = np.random.default_rng(seed); y, x = np.mgrid[:n, :n]; k = 1 + .10 * np.sin(x * np.pi / 2) * np.cos(y * np.pi / 2) + .12 * np.sin(x / n * 6 * np.pi) + g.normal(0, .02, (n, n)); a = np.full((n, n, 4), 255, np.uint8); a[..., :3] = np.clip(np.array(col) * k[..., None], 0, 255)
    for t, b, c in trim: a[n * t // 100:n * b // 100, :, :3] = np.clip(np.array(c) * (1 + (k[n * t // 100:n * b // 100] - 1) * .5)[..., None], 0, 255)
    return a


def shape(rings, tex, kind=0, name='it'):
    "A tube through rings of points: open at both ends, like the parts of a body. In plain space, without bones."
    import nif, meshlib as M
    n = nif.Nif(); G = np.array(rings, float); r, c = G.shape[:2]; V = G.reshape(-1, 3); N = V - np.repeat(G.mean(1), c, 0); N /= np.linalg.norm(N, axis=1, keepdims=True); F = []
    for i in range(r - 1):
        for j in range(c): a, b, d, e = i * c + j, i * c + (j + 1) % c, (i + 1) * c + (j + 1) % c, (i + 1) * c + j; F += [(a, b, d), (a, d, e)]
    m = M.Mesh(name); T = V[F]; U = np.stack([np.tile(np.linspace(0, .98, c), r), np.repeat(np.linspace(.02, .98, r), c)], -1); m.parts['rough'] = [(T, N[F], U[F], np.ones(T.shape[:2]))]; m.kind = 'static'; m.mass = 5; m.extra = {}; m.floor = None; data = m.to_nif(); n = nif.Nif.read(data)
    tex = [tex] if isinstance(tex, str) else tex   # or all of them, in the order a mesh has them: colour, relief, glow, height, what it mirrors, where it mirrors
    for t, b in n.blocks:
        if t == 'BSShaderTextureSet': b['Textures'] = [tex[k] if k < len(tex) else '' for k, _ in enumerate(b['Textures'])]
        if t == 'BSLightingShaderProperty' and kind: b['Shader Type'] = kind; b['Skin Tint Color'] = dict(r=1., g=1., b=1.)
    if any('bhk' in t for t, _ in n.blocks): pass
    return n.write()
def ring(c, r, axis='z', n=20, flat=1.): a = np.linspace(0, 2 * np.pi, n, endpoint=False); q = np.zeros((n, 3)); q[:, 0], q[:, 1] = r * np.cos(a), r * flat * np.sin(a); return q + np.asarray(c, float)
def tube(pts, tex, kind=0): return shape([ring(p[:3], p[3], flat=p[4] if len(p) > 4 else 1.) for p in pts], tex, kind)
def join(*parts):
    "Several of those in one file."
    import nif
    A = nif.Nif.read(parts[0])
    for p in parts[1:]:
        B = nif.Nif.read(p); off = len(A.blocks); i, b = next((i, b) for i, (t, b) in enumerate(B.blocks) if t == 'BSTriShape'); sh = b['Shader Property']; tx = B.blocks[sh][1]['Texture Set']; new = [(B.blocks[i][0], dict(b)), (B.blocks[sh][0], dict(B.blocks[sh][1])), (B.blocks[tx][0], dict(B.blocks[tx][1]))]
        new[0][1].update({'Name': {'Index': A.string('part%d' % off)}, 'Shader Property': off + 1}); new[1][1]['Texture Set'] = off + 2; A.blocks += new; root = A.blocks[0][1]; root['Children'] = list(root['Children']) + [off]; root['Num Children'] = len(root['Children'])
    return A.write()


SKIN = 'textures\\skin\\body.dds'; CLOTH = 'textures\\cloth\\cloth.dds'
def shapes():
    "A woman of tubes: the edges of neck, wrists and ankles meet exactly, as the game's do."
    arm = lambda s: tube([(s * 14, -4, 102, 3.6), (s * 20, -3, 90, 3.), (s * 27, 0, 77, 1.9)], SKIN, 5); leg = lambda s: tube([(s * 7, -4, 66, 6), (s * 8, -4, 40, 4.4), (s * 12, -5, 12, 2.6)], SKIN, 5)
    return dict(body=join(tube([(0, -4, 66, 14, .7), (0, -2, 86, 9, .8), (0, -1, 98, 13, .7), (0, -1, 107, 6, .8), (0, -.8, 112, 3.9)], SKIN, 5), arm(1), arm(-1), leg(1), leg(-1)), hands=join(*(tube([(s * 27, 0, 77, 1.9), (s * 28, 1, 72, 2.2), (s * 29, 2, 66, .4)], 'textures\\skin\\hands.dds', 5) for s in (1, -1))), feet=join(*(tube([(s * 12, -5, 12, 2.6), (s * 12, -2, 5, 3.6), (s * 12, 2, .5, 3.)], SKIN, 5) for s in (1, -1))),
                head=tube([(0, -.8, 112, 3.9), (0, 0, 116, 5.4), (0, .5, 122, 7.6), (0, 0, 128, 6.6), (0, 0, 131.8, .6)], 'textures\\skin\\head.dds', 4),
                gown=join(tube([(0, -4, 2, 26), (0, -3, 60, 16, .8), (0, -2, 86, 10.5, .8), (0, -1, 98, 15, .8), (0, -1, 107, 7, .9), (0, -.8, 113, 4.3)], CLOTH), *(tube([(s * 13, -4, 103, 4.2), (s * 20, -3, 90, 3.8), (s * 27.2, 0, 76.4, 2.6)], CLOTH) for s in (1, -1))),
                low=join(tube([(0, -4, 2, 26), (0, -3, 60, 16, .8), (0, -2, 86, 10.5, .8), (0, -1, 98, 15, .8)], CLOTH), *(tube([(s * 13, -4, 98, 4.2), (s * 20, -3, 90, 3.8)], CLOTH) for s in (1, -1))),   # stops at the arms, and brings no skin of its own: a hole at the neck
                boots=join(*(tube([(s * 11, -4, 24, 4.4), (s * 12, -5, 11, 3.6), (s * 12, 2, .1, 4.2)], CLOTH) for s in (1, -1))), gloves=join(*(tube([(s * 25, -1, 80, 3.), (s * 27, 0, 77, 2.4), (s * 29, 2, 65, .5)], CLOTH) for s in (1, -1))))


# ---------------------------------------------------------------- the same woman of tubes on bones, for how she walks and sits
_B = {'NPC Pelvis [Pelv]': ('NPC Root [Root]', (0, 0, 68.9)), 'NPC Spine2 [Spn2]': ('NPC Pelvis [Pelv]', (0, -5.9, 91.2)), 'NPC Neck [Neck]': ('NPC Spine2 [Spn2]', (0, -3, 113.1)), 'NPC Head [Head]': ('NPC Neck [Neck]', (0, -1.5, 120.3)), 'Skirt': ('NPC Pelvis [Pelv]', (0, 0, 68.9)),
      **{f'NPC {k} {n} [{t}]': (f'NPC {u[0]} [{u[1]}]' if u[1] == 'Pelv' else f'NPC {k} {u[0]} [{u[1]}]' if u[0] != 'Spine2' else 'NPC Spine2 [Spn2]', (s * x, y, h)) for k, s in (('L', -1), ('R', 1)) for n, t, u, x, y, h in (('Thigh', k + 'Thg', ('Pelvis', 'Pelv'), 6.6, 0, 68.9), ('Calf', k + 'Clf', ('Thigh', k + 'Thg'), 10.1, -1.3, 33.5), ('Foot', k + 'ft ', ('Calf', k + 'Clf'), 12.7, -6, 6.1), ('Hand', k + 'Hnd', ('Spine2', 'Spn2'), 28.9, 1.8, 72.8))}}
_LOOSE = {f'Cloth {f}{k}{j}': ('', (s * 7, y, h)) for k, s in (('L', -1), ('R', 1)) for f, y in (('F', 10), ('B', -14)) for j, h in enumerate((62, 46, 30, 12))}   # a skirt's own bones, which no skeleton has
def _node(n, name, o, kids=()): return n.add('NiNode', Name={'Index': n.string(name)}, Flags=14, Rotation=dict(m11=1., m12=0., m13=0., m21=0., m22=1., m23=0., m31=0., m32=0., m33=1.), Translation=dict(zip('xyz', map(float, o))), Scale=1., **({'Num Children': len(kids), 'Children': list(kids)} if kids else {}))
def skeleton(without=()):
    "Where a woman's bones are when she stands. without: names left out."
    import nif
    n = nif.Nif(); root = _node(n, 'NPC Root [Root]', (0, 0, 0)); at = {'NPC Root [Root]': (root, (0, 0, 0))}; kids = {}
    for k, (up, o) in _B.items():
        if k in without or up not in at: continue
        at[k] = _node(n, k, np.subtract(o, at[up][1])), o; kids.setdefault(up, []).append(at[k][0])
    for up, c in kids.items(): n.blocks[at[up][0]][1].update({'Num Children': len(c), 'Children': c})
    return n.write()
def _legs(V, both=False, hip=(62, 74), knee=(30, 37)):
    "How much each corner goes with pelvis, thighs and calves: left and right by its side of her, up and down by its height. both: it goes with both legs alike, wherever it is."
    step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); r = np.full(len(V), .5) if both else step(V[:, 0], -3, 3); up = step(V[:, 2], *hip); low = 1 - step(V[:, 2], *knee); k = 'NPC {0} Thigh [{0}Thg]', 'NPC {0} Calf [{0}Clf]'
    return {'NPC Pelvis [Pelv]': up, **{b.format(q): (1 - up) * w * (low if 'Calf' in b else 1 - low) for q, w in (('L', 1 - r), ('R', r)) for b in k}}
def _hangs(V):
    "Each corner on the nearest of the skirt's own bones, and above the hip on her."
    D = {k: 1 / (np.linalg.norm((V - o) * (1, 1, .7), axis=1) + 1.) ** 4 for k, (_, o) in _LOOSE.items()}; t = sum(D.values()); up = np.clip((V[:, 2] - 60) / 12, 0, 1); return {'NPC Pelvis [Pelv]': up, **{k: v / t * (1 - up) for k, v in D.items()}}
def on_bones(*parts):
    "parts: (a file of tubes, corners -> {bone: how much}). Everything in one file, on bones. The rings of a tube are as far apart as it is given: a leg that bends needs many."
    import nif, pc as PC
    n = nif.Nif(); root = _node(n, 'worn', (0, 0, 0)); nb = {}; kids = []; still = dict(Rotation=dict(m11=1., m12=0., m13=0., m21=0., m22=1., m23=0., m31=0., m32=0., m33=1.), Translation=dict(x=0., y=0., z=0.), Scale=1.)
    for data, how in parts:
        for q in PC.shapes(data):
            V, F, N = q['V'], q['F'], q['N']; W_ = how(V); B = list(W_); T = np.array([W_[b] for b in B]).T; best = np.argsort(-T, 1)[:, :4]; w4 = np.take_along_axis(T, best, 1); w4 = np.pad(w4, ((0, 0), (0, 4 - w4.shape[1]))); best = np.pad(best, ((0, 0), (0, 4 - best.shape[1]))); w4 = (w4 / w4.sum(1, keepdims=True)).astype(np.float16).view(np.uint16)
            for b in B: nb.setdefault(b, None); nb[b] = _node(n, b, (_B | _LOOSE)[b][1]) if nb[b] is None else nb[b]
            Nq = np.clip(np.round((N * .5 + .5) * 255), 0, 255).astype(int); h = q['UV'].astype(np.float16).view(np.uint16); R = float(np.linalg.norm(V, axis=1).max()); tri = [dict(v1=int(a), v2=int(b), v3=int(c)) for a, b, c in F]; size = 10; desc = size | 4 << 8 | 5 << 16 | 6 << 20 | 7 << 28 | 0x5b << 44
            rows = [{'Vertex': dict(zip('xyz', map(float, V[i]))), 'Bitangent X': 0., 'UV': dict(u=int(h[i, 0]), v=int(h[i, 1])), 'Normal': dict(zip('xyz', Nq[i].tolist())), 'Bitangent Y': 128, 'Tangent': dict(x=255, y=128, z=128), 'Bitangent Z': 128, 'Bone Weights': w4[i].tolist(), 'Bone Indices': best[i].tolist()} for i in range(len(V))]
            ts = n.add('BSShaderTextureSet', **{'Num Textures': 9, 'Textures': (list(q['tex']) + [''] * 9)[:9]}); sh = {'Shader Type': q['kind'], 'Shader Flags 1': 2185233153, 'Shader Flags 2': 32769, 'UV Scale': dict(u=1., v=1.), 'Texture Set': ts, 'Glossiness': 80., 'Specular Strength': 1., 'Alpha': 1., 'Specular Color': dict(r=1., g=1., b=1.), **({'Skin Tint Color': dict(r=1., g=1., b=1.)} if q['kind'] == 5 else {})}
            part = {'Num Vertices': len(V), 'Num Triangles': len(F), 'Num Bones': len(B), 'Num Strips': 0, 'Num Weights Per Vertex': 4, 'Bones': list(range(len(B))), 'Has Vertex Map': 1, 'Vertex Map': list(range(len(V))), 'Has Vertex Weights': 0, 'Has Faces': 1, 'Triangles': tri, 'Has Bone Indices': 0, 'LOD Level': 0, 'Global VB': 0, 'Vertex Desc': desc, 'Triangles Copy': tri}
            s = n.add('BSLightingShaderProperty', **sh); sp = n.add('NiSkinPartition', **{'Num Partitions': 1, 'Data Size': size * 4 * len(V), 'Vertex Size': size * 4, 'Vertex Desc': desc, 'Vertex Data': rows, 'Partitions': [part]})
            sd = n.add('NiSkinData', **{'Skin Transform': still, 'Num Bones': len(B), 'Has Vertex Weights': 1, 'Bone List': [{'Skin Transform': dict(still, Translation=dict(zip('xyz', (-float(x) for x in (_B | _LOOSE)[b][1])))), 'Bounding Sphere': dict(Center=dict(x=0., y=0., z=0.), Radius=R), 'Num Vertices': 0, 'Vertex Weights': []} for b in B]})
            si = n.add('BSDismemberSkinInstance', **{'Data': sd, 'Skin Partition': sp, 'Skeleton Root': root, 'Num Bones': len(B), 'Bones': [nb[b] for b in B], 'Num Partitions': 1, 'Partitions': [{'Part Flag': 257, 'Body Part': 32}]})
            kids.append(n.add('BSTriShape', Name={'Index': n.string(q['name'])}, Flags=14, **still, **{'Bounding Sphere': dict(Center=dict(x=0., y=0., z=0.), Radius=R), 'Skin': si, 'Shader Property': s, 'Alpha Property': -1, 'Vertex Desc': desc, 'Num Triangles': len(F), 'Num Vertices': len(V), 'Data Size': size * 4 * len(V) + 6 * len(F), 'Vertex Data': rows, 'Triangles': tri}))
    kids += list(nb.values()); n.blocks[root][1].update({'Num Children': len(kids), 'Children': kids}); return n.write()
def fine(pts, tex, kind=0, step=2.):
    "A tube with a ring every so often."
    P_ = np.array([(*p, 1.)[:5] for p in pts], float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_[:, :3], axis=0), axis=1))]; t = np.linspace(0, s[-1], max(2, int(s[-1] / step) + 1)); return tube([tuple(np.interp(x, s, P_[:, k]) for k in range(5)) for x in t], tex, kind)
def walks():
    """What she wears on bones, for world(mesh=...), and six dresses. good: goes with her legs. stiff: a narrow skirt that goes with both legs alike, so it is right when she stands and when she sits, and a leg comes through as soon as she walks.
    short: a wide coat that hangs from the hip alone; it covers her standing and walking, and when she sits her legs come out of it. loose: a skirt on bones of its own. wide: a farthingale, whose cloth is an arm's length from her legs. hollow: it stops at her chest and brings no skin, so above it there is nothing at all."""
    S = shapes(); arm = [(s, *q) for s in (1, -1) for q in (((14, -4, 102, 3.6), (20, -3, 90, 3.), (27, 0, 77, 1.9)),)]; still = lambda V: {'NPC Spine2 [Spn2]': np.ones(len(V))}; foot = lambda V: {k: v for k, v in _legs(V).items() if 'Calf' in k}
    skin = [(fine([(0, -3, 66, 13, .7), (0, -2, 86, 9, .8), (0, -1, 98, 13, .7), (0, -1, 107, 6, .8), (0, -.8, 112, 3.9)], SKIN, 5), lambda V: _legs(V))] + [(fine([(s * x, y, z, r) for x, y, z, r in q], SKIN, 5), still) for s, *q in arm] + [(fine([(s * 7, -1, 67, 5.8), (s * 10, -1.3, 36, 4.2), (s * 12, -5, 12, 2.6)], SKIN, 5), _legs) for s in (1, -1)]
    top = [(0, -2, 86, 10.5, .8), (0, -1, 98, 15, .8), (0, -1, 107, 7, .9), (0, -.8, 113, 4.3)]; sleeve = [(tube([(s * 13, -4, 103, 4.2), (s * 20, -3, 90, 3.8), (s * 27.2, 0, 76.4, 2.6)], CLOTH), still) for s in (1, -1)]
    dress = lambda low, how: on_bones((fine([*low, *top], CLOTH), how), *sleeve, *skin); leg = [(0, -4, 8, 21, .75), (0, -2, 36, 19, .7), (0, -2, 60, 17.5, .75)]
    trousers = on_bones((fine([(0, -2, 60, 15.5, .8), *top], CLOTH), _legs), *[(fine([(s * 7, -1, 70, 7.4), (s * 10, -1.3, 36, 5.6), (s * 12, -5, 10, 4.2)], CLOTH), _legs) for s in (1, -1)], *sleeve, *skin)
    return dict(body=on_bones(*skin), hands=on_bones((S['hands'], still)), feet=on_bones(*[(fine([(s * 12, -5, 12, 2.6), (s * 12, -2, 5, 3.6), (s * 12, 2, .5, 3.)], SKIN, 5), foot) for s in (1, -1)]), boots=on_bones(*[(fine([(s * 11, -4, 24, 4.4), (s * 12, -5, 11, 3.6), (s * 12, 2, .1, 4.2)], CLOTH), foot) for s in (1, -1)]), gown=trousers), dict(good=trousers, hollow=on_bones((fine([(0, -2, 60, 15.5, .8), *top[:2]], CLOTH), _legs), *[(fine([(s * 7, -1, 70, 7.4), (s * 10, -1.3, 36, 5.6), (s * 12, -5, 10, 4.2)], CLOTH), _legs) for s in (1, -1)]), stiff=dress(leg, lambda V: _legs(V, both=True)), wide=dress([(0, -2, 4, 48, .8), (0, -2, 45, 40, .7), (0, -2, 62, 34, .65), (0, -2, 72, 20, .7)], _legs), short=dress([(0, 0, 36, 21, .98), (0, -.5, 62, 19.5, .88)], lambda V: {'NPC Pelvis [Pelv]': np.ones(len(V))}), loose=dress(leg, _hangs))


# The outfits on the pretend PC. Those who live there have the same ones here whatever data/wardrobe.json holds by now: each mod below in world() has something of its own to stumble over, and the questions are about that. The outfits that are really chosen
# get mods of their own in checks/gaming_pc.py, every_outfit_there_is. Those who work there have the ones out of the file, as they are before anybody has looked. Nothing here says "measured": whether that is asked for is a question by itself
_P = lambda plugin, *items: [dict(plugin=plugin, item=i, id=n) for i, n in items]; _V = lambda *items, plugin='Skyrim.esm': [dict(plugin=plugin, item=i) for i in items]
def _fit(name, pieces, wish=False, faces=(0, 1, 2), **k): return dict(name=name, wish=wish, confirmed=all('id' not in q for q in pieces), faces=list(faces), **k, pieces=pieces)
def _residents():
    return {'Eira': [_fit('black gown, gold lace', _P('Kozakowy1660Gown.esp', ('Gown Black', '001D8E'), ('Lace Collar Gold', '00332C')), True), _fit('fine clothes', _V('ClothesFineClothes01Variant'))],
            'Azhkarra': [_fit("black maid's outfit", _P('zzMaidOutfits.esp', ('Maid Outfit Black', '000D7D')), True, (0, 1)), _fit("cook's whites", _V('ClothesChef', 'ClothesChefShoes'))],
            'Maud': [_fit('wild witch', _P(None, *((q, None) for q in ('robes', 'cape', 'bracers', 'boots'))), True, look='wild witch'), _fit('plain robes', _V('ClothesMonkRobes'))],
            'Gudrun': [_fit("smith's apron", _P('ralfetas-deze-clothing.esp', ("Blacksmith's Apron", '000BCE'), ('Gloves', '000BD0'), ('Crafter Boots', '000BD2')), True), _fit('another apron', _V('ClothesBlackSmithVariant'))],
            'Quintilla': [_fit('red leathers', _V('DLC1ArmorVampireArmorRed', plugin='Dawnguard.esm'))], 'Linn': [_fit('blue robe', _P('Mage Clothing Expansion.esp', (None, None)), True, look='blue')],
            'Isveig': [_fit('robes, folded away since', _V('ClothesRobesBlue', 'ClothesWeddingSandals'))], 'Steinvor': [_fit('steel plate', _V('ArmorSteelPlateCuirass', 'ArmorSteelPlateBoots', 'ArmorSteelPlateGauntlets'))]}
_OPEN = {'merchantress, with its collar': 'dress collar boots gloves', "alchemist's vestments": 'robes boots gloves', 'novice witch, with the hat': 'dress hat boots gloves', 'vampire clothing': 'dress boots gloves', "fisher's outfit": 'dress boots'}
def wardrobe_as_it_ships(to, of=ROOT + '/data/wardrobe.json'):
    "The pretend PC's data/wardrobe.json, with nothing chosen, corrected or decided yet."
    d = json.load(open(of, encoding='utf-8')); R = _residents(); d = {k: R.get(k, v) for k, v in d.items()}
    for who, fits in d.items():
        for w in fits if who[0] != '_' and who not in R else ():
            items = [q for q in _OPEN.get(w['name'], '').split() if q != 'gloves' or who not in ('Tove', 'Tuck', 'Halla')]
            [w.pop(k, None) for k in ('dyed_from', 'keep_own', 'measured', 'unfit', 'misfit', 'warn', 'reached', 'made', 'seen') + (() if w['name'] == "fisher's outfit" else ('dye',))]
            if items: w.update(confirmed=False, faces=[0], pieces=_P(None, *((i, None) for i in items)))
    json.dump(d, open(to, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(to, 'a').write('\n')

RACES = ['DefaultRace', 'BretonRace', 'DarkElfRace', 'NordRace', 'ImperialRace', 'RedguardRace', 'HighElfRace', 'DremoraRace']
bit = lambda *s: struct.pack('<II', sum(1 << (x - 30) for x in s), 0)
i4 = lambda n: struct.pack('<I', n)
def tailor(items, sets=(), flags=0, version=1.7, first=0xF00, more=(), masters=(), races=None, bare=False):
    """An outfit mod's plugin. items: (number, name, slots, mesh, the picture set it hands to the mesh, or None); sets: number -> its pictures.
    more: whole records besides."""
    own = (1 + len(masters)) << 24; num = lambda t, e: FK[t][e][1]; R = [('TXST', own | n, [('EDID', z(f'Set{n:X}')), ('OBND', b'\0' * 12)] + [(f'TX0{i}', z(x)) for i, x in enumerate(t) if x] + [('DNAM', b'\0\0')]) for n, t in dict(sets).items()]
    for i, (n, nm, sl, ms, st) in enumerate(items):
        swap = [('MO3S', i4(3) + b''.join(i4(len(q) + 1) + z(q) + i4(own | st) + i4(k) for k, q in enumerate(('it:rough', 'part4', 'part7'))))] if st else []   # what the tubes in join() are called
        R += [('ARMA', own | first + i, [('EDID', z(f'AA{i}')), ('BOD2', bit(*sl)), ('RNAM', i4(num('Race', 'DefaultRace'))), ('DNAM', bytes((0, 0, 2, 2, 0, 0, 0, 0)) + bytes(4)), ('MOD2', z(ms.replace('.nif', 'm.nif'))), ('MOD3', z(ms))] + swap + [('MODL', i4(num('Race', r))) for r in races or RACES[1:]]),
              ('ARMO', own | n, [('EDID', z(f'It{n:X}')), ('OBND', b'\0' * 12), ('FULL', z(nm)), ('BOD2', bit(*sl)), ('RNAM', i4(num('Race', 'DefaultRace'))), ('KSIZ', i4(1)), ('KWDA', i4(num('Keyword', 'ArmorClothing'))), ('DESC', b'\0'), ('MODL', i4(own | first + i)), ('DATA', struct.pack('<If', 40, 1.)), ('DNAM', i4(0))])]
    return plugin(('Skyrim.esm', *masters), R + list(more), flags, pack=True, version=version)
FISHER = [(0x810, "Baitspinner's Garb", (32,), 'kr\\garb_1.nif', None), (0x811, "Baitspinner's Boots", (37,), 'kr\\boots_1.nif', None), (0x812, "Baitspinner's Gloves", (33,), 'kr\\gloves_1.nif', None), (0x813, "Baitspinner's Hat", (31, 42), 'kr\\hat_1.nif', None)]
def tailored_for(J, also=()):
    """A pretend mod for every outfit in this data/wardrobe.json that comes out of one, with the numbers and names it says, or names that its words for searching ought to find where it says none. J gets nothing.
    -> ({mod: (number, {file: bytes}, plugins)}, {(who, which outfit, which piece): (plugin, item, number)})"""
    S = shapes(); role = lambda t: next((k for k, w in ((33, 'glove|gauntlet|bracer|bracelet'), (37, 'boot|shoe|greave|sandal'), (45, 'collar'), (46, 'cape'), (31, 'hood|hat')) if re.search(w, t.lower())), 32)
    mesh = {32: S['gown'], 33: S['gloves'], 37: S['boots'], 45: tube([(0, -1, 106, 7.4, .9), (0, -.8, 112.4, 4.8)], CLOTH), 46: tube([(0, -4, 40, 25), (0, -1, 104, 17, .8)], CLOTH), 31: tube([(0, 0, 116, 9.), (0, 0, 134, 3.)], CLOTH)}; T_, goods, pick = {}, {}, {}
    for who, fits in J.items():
        for i, o in enumerate(fits if who[0] != '_' else ()):
            for j, q in enumerate(o.get('dyed_from', o['pieces'])):
                if q['plugin'] in ('Skyrim.esm', 'Dawnguard.esm', 'Dragonborn.esm'): continue
                key = o.get('nexus') or q['plugin']; pl = q['plugin'] or f'Mod {key}.esp'; it = goods.setdefault((key, pl), {}); word = o.get('look', '').split('|')[0].title()
                nm = q['item'] if q['plugin'] and q['item'] else f'{word} {(q["item"] or "robe").title()}'
                n = int(q.get('id') or q.get('was') or '0', 16) or next((n for n, (t, *_) in it.items() if t == nm), 0x801 + len(it)); it[n] = nm, role(q['item'] or 'robe'), [r for r in RACES[1:] if r != 'DremoraRace' or len(o['faces']) != 2]; pick[who, i, j] = pl, nm, f'{n:06X}'
            for n in o.get('needs', []) + [n for n in [o.get('build')] if n]: T_[f'What {n} brings'] = (n, {f'textures/more/{n}.dds': dds((90, 80, 70))}, [])
    for (key, pl), it in goods.items():
        rows = [(n, t, (s, 42) if s == 31 else (s,), f'x{len(T_)}\\{s}_1.nif', None) for n, (t, s, _) in it.items()]; T_[f'Clothes {key}'] = (key if isinstance(key, int) else 0, {pl: tailor(rows, races=next(iter(it.values()))[2]), **{'meshes/' + r[3].replace('\\', '/'): mesh[r[2][0]] for r in rows}, 'textures/cloth/cloth.dds': dds((70, 60, 90))}, [pl])
    return T_, pick
LINEN, LEATHER, FLESH, STEEL = (176, 164, 138), (92, 62, 36), (196, 158, 134), (120, 122, 126)
def household():
    """What the people who work there could wear: their mods, each with something of its own to stumble over. -> {mod: (its number, {file: bytes}, plugins)}"""
    P = shapes(); T = 'textures\\'; C = {'Black': (34, 30, 30), 'Red': (120, 34, 30), 'Green': (52, 84, 46), 'Blue': (40, 60, 110), 'White': (196, 190, 180)}; hanging = lambda b: _named(b, 'HDT Skinned Mesh Physics Object'); like = lambda b, t: _painted(b, t)
    body = [(i + 1, f'Merchantress Dress {c}', (32,), 'mct\\dress_1.nif', 0x20 + i if i else None) for i, c in enumerate(C)]; mct = tailor(body + [(0x10, 'Merchantress Dress Black HDT', (32,), 'mct\\hdt_1.nif', None), (0x11, 'Merchantress Coat Black (Male)', (32,), 'mct\\dress_1.nif', None), (0x12, 'Merchantress Collar White', (45,), 'mct\\collar_1.nif', 0x24), (0x13, 'Merchantress Collar Black', (45,), 'mct\\collar_1.nif', None), (0x14, 'Merchantress Boots Red', (37,), 'mct\\boots_1.nif', 0x21), (0x15, 'Merchantress Boots Black', (37,), 'mct\\boots_1.nif', None), (0x16, 'Merchantress Gloves Black', (33,), 'mct\\gloves_1.nif', None)], {0x20 + i: [f'mct\\{c.lower()}.dds'] for i, c in enumerate(C)}, 0x200, 1.71, first=0x100)
    neck = tube([(0, -1, 106, 7.4, .9), (0, -.8, 112.4, 4.8)], CLOTH); pic = {c: picture(cloth(v, seed=i), 'BC7' if i % 2 else 'BC1') for i, (c, v) in enumerate(C.items())}; b = T + 'mct\\black.dds'
    alch = [(0x801, "Alchemist's Vestments Robes", (32,), 'al\\robes_1.nif', None), (0x802, "Alchemist's Vestments Boots", (37,), 'al\\boots_1.nif', None), (0x803, "Alchemist's Vestments Gloves", (33,), 'al\\gloves_1.nif', None)]; nw = [(0x801, 'Novice Witch Dress', (32,), 'nw\\dress_1.nif', None), (0x802, 'Novice Witch Hat', (31, 42), 'nw\\hat_1.nif', None), (0x803, 'Novice Witch Boots', (37,), 'nw\\boots_1.nif', None), (0x804, 'Novice Witch Gloves', (33,), 'nw\\gloves_1.nif', None)]
    vc = [(0x801, 'Vampire Clothing Red', (32,), 'vc\\dress_1.nif', None), (0x802, 'Vampire Clothing Grey', (32,), 'vc\\dress_1.nif', 0x820), (0x803, 'Vampire Clothing Male Red', (32,), 'vc\\dress_1.nif', None), (0x804, 'Vampire Clothing Boots', (37,), 'vc\\boots_1.nif', None), (0x805, 'Vampire Clothing Gloves', (33,), 'vc\\gloves_1.nif', None)]
    top = cloth(LINEN, 256, 5, [(40, 47, LEATHER), (60, 64, STEEL), (88, 98, FLESH)]); top[..., 3] = np.clip(np.linspace(150, 330, 256), 0, 255)[None]; shine = np.zeros((64, 64, 4), np.uint8); shine[..., 3] = 255; shine[64 * 60 // 100:64 * 64 // 100 + 1, :, :3] = 230
    fish = {f'meshes/kr/{k}_1.nif': like(P[v], [T + f'kr\\{k}.dds'] + (['', '', '', T + 'cubemaps\\shine.dds', T + 'kr\\garb_m.dds'] if k == 'garb' else [])) for k, v in (('garb', 'gown'), ('boots', 'boots'), ('gloves', 'gloves'), ('hat', 'gown'))}
    return {'KCO - Merchantress': (152508, {'KCO_Merchantress.esp': mct, 'KCO_Merchantress - Textures.bsa': archive({T + f'mct\\{c.lower()}.dds': pic[c] for c in ('Red', 'Green', 'Blue')}), 'textures/mct/black.dds': pic['Black'], 'textures/mct/white.dds': pic['White'], 'meshes/mct/dress_1.nif': like(P['gown'], [b]), 'meshes/mct/hdt_1.nif': hanging(like(P['gown'], [b])), 'meshes/mct/collar_1.nif': like(neck, [b]), 'meshes/mct/boots_1.nif': like(P['boots'], [b]), 'meshes/mct/gloves_1.nif': like(P['gloves'], [b])}, ['KCO_Merchantress.esp']),
            'Vampire Clothing Expansion': (97185, {'VampireClothingExpansion.esp': tailor(vc, {0x820: ['vc\\grey.dds']}), 'textures/vc/red.dds': picture(cloth((74, 26, 28), seed=8)), 'textures/vc/grey.dds': picture(cloth((120, 120, 118), seed=9)), **{f'meshes/vc/{k}_1.nif': like(P[v], [T + 'vc\\red.dds']) for k, v in (('dress', 'gown'), ('boots', 'boots'), ('gloves', 'gloves'))}}, ['VampireClothingExpansion.esp']),
            'Vampire Clothing Expansion - 3BA': (98772, {f'meshes/vc/{k}_1.nif': like(P[v], [T + 'vc\\red.dds']) for k, v in (('dress', 'gown'), ('boots', 'boots'), ('gloves', 'gloves'))}, []),
            "The Alchemist's Vestments": (37589, {'AlchemistsVestments.esp': tailor([]), 'textures/al/robes.dds': picture(cloth((66, 72, 48), seed=10))}, ['AlchemistsVestments.esp']),
            "The Alchemist's Vestments - CBBE BodySlide": (39198, {'AlchemistsVestments CBBE.esp': tailor(alch, masters=('AlchemistsVestments.esp',)), **{f'meshes/al/{k}_1.nif': like(P[v], [T + 'al\\robes.dds']) for k, v in (('robes', 'gown'), ('boots', 'boots'), ('gloves', 'gloves'))}}, ['AlchemistsVestments CBBE.esp']),
            'Novice Witch': (175341, {'NoviceWitch.esp': tailor(nw, flags=0x200), 'textures/nw/dress.dds': picture(cloth((70, 60, 40), seed=11)), **{f'meshes/nw/{k}_1.nif': like(P[v], [T + 'nw\\dress.dds']) for k, v in (('dress', 'gown'), ('boots', 'boots'), ('gloves', 'gloves'), ('hat', 'gown'))}}, ['NoviceWitch.esp']),
            'Craftsmen Outfits - Disciple of Light': (59836, {'KreisteCraftsmen.esp': tailor(FISHER, flags=0x200), **fish, 'textures/kr/garb.dds': picture(top, 'BC3'), 'textures/kr/garb_m.dds': picture(shine), 'textures/kr/boots.dds': picture(cloth(LEATHER, seed=12)), 'textures/kr/gloves.dds': picture(cloth(LINEN, seed=13), 'BC7'), 'textures/kr/hat.dds': picture(cloth(LINEN, seed=14))}, ['KreisteCraftsmen.esp']),
            'Common Clothing Expansion': (134088, {'CommonClothing.esp': tailor([(0x801, 'Belted Tunic', (32,), 'vc\\dress_1.nif', None)])}, ['CommonClothing.esp'])}
def _named(b, word): import nif; n = nif.Nif.read(b); n.string(word); return n.write()
def _painted(b, tex):
    import nif
    n = nif.Nif.read(b)
    for t, q in n.blocks:
        if t == 'BSShaderTextureSet': q['Textures'] = [tex[k] if k < len(tex) else '' for k, _ in enumerate(q['Textures'])]
    return n.write()
class Closet:
    "That pretend PC with the household's mods in it. Every one can be switched on and off, and the lists are written anew each time."
    def __init__(s, root, mods=None, **k): s.m = world(root, **k); s.pr = next(f'{s.m}/profiles/{x}' for x in os.listdir(f'{s.m}/profiles')); s.was = open(f'{s.pr}/modlist.txt', newline='').read(), open(f'{s.pr}/plugins.txt', newline='').read(); s.mods = {}; [s.bring(k, *v) for k, v in (mods or household()).items()]
    def bring(s, name, number, files, plugins): s.mods[name] = plugins; [w(f'{s.m}/mods/{name}/{k}', v) for k, v in files.items()]; w(f'{s.m}/mods/{name}/meta.ini', f'[General]\r\nmodid={number}\r\n') if number else None
    def pc(s, off=(), out=(), **k):
        "off: mods switched off. out: mods that aren't in the list at all."
        import pc as PC
        L, P_ = s.was; on = [n for n in s.mods if n not in off and n not in out]; esl = 'Skyrim VR ESL Support'; L = L.replace(f'+{esl}\r\n', '' if esl in out else f'-{esl}\r\n' if esl in off else f'+{esl}\r\n')
        w(f'{s.pr}/modlist.txt', L + ''.join(('+' if n in on else '-') + n + '\r\n' for n in s.mods if n not in out)); w(f'{s.pr}/plugins.txt', P_ + ''.join(f'*{q}\r\n' for n in on for q in s.mods[n])); PC.T._ls.clear(); return PC.Pc(s.m, **k)


def world(root, mesh=None, skeleton=None, version='3.8.8.1', stocked=True):
    """Everything. mesh: real shapes instead of the tubes. stocked: with the clothes of the residents. -> the folder with ModOrganizer.ini"""
    P = shapes() | (mesh or {}); m = f'{root}/MGO'; g = f'{m}/Stock Game/Data'; num = lambda t, e: FK[t][e][1]; home = lambda t, e: FK[t][e][0]; i4 = lambda n: struct.pack('<I', n)
    S = {}; loc = lambda s: S.setdefault(s, len(S) + 1) and i4(S[s]); people = [f for n, p in [*H['people'].items(), *H.get('staff', {}).items()] if n != '_' and p['wear'] for f in p['faces'] if f != 'true'] + ['EncBandit01Melee1HBretonF', 'EncBandit02MagicBretonF']; people = [f for f in dict.fromkeys(people) if f in FK['Npc']]
    race = lambda e: next(r for r in RACES if r[:-4] in e); N = 0xE00000; both = {'Skyrim.esm': [], 'Dawnguard.esm': [], 'Dragonborn.esm': []}; geo = {}
    A = lambda e, *slots, mesh_, over=(), main='DefaultRace', his=False: (['ARMA'], e, slots, mesh_, over, main)
    addon = lambda i, e, slots, path, races, main='DefaultRace', top=0: ('ARMA', i, [('EDID', z(e)), ('BOD2', bit(*slots)), ('RNAM', i4(num('Race', main) | top)), ('MOD2', z(path.replace('.nif', 'm.nif'))), ('MOD3', z(path))] + [('MODL', i4(num('Race', r) | top)) for r in races])
    armo = lambda i, e, full, slots, parts, top=0: ('ARMO', i, [('EDID', z(e)), ('FULL', full), ('BOD2', bit(*slots)), ('RNAM', i4(num('Race', 'DefaultRace') | top))] + [('MODL', i4(p)) for p in parts])
    sky = both['Skyrim.esm']; playable = [r for r in RACES[1:] if r != 'DremoraRace']
    for r in RACES: sky.append(('RACE', num('Race', r), [('EDID', z(r)), ('FULL', loc(r)), ('WNAM', i4(N + 1))]))
    every = RACES[1:]; sky += [addon(N + 2, 'NakedTorso', (32, 34, 38), 'actors\\character\\character assets\\femalebody_1.nif', every), addon(N + 3, 'NakedHands', (33,), 'actors\\character\\character assets\\femalehands_1.nif', every), addon(N + 4, 'NakedFeet', (37,), 'actors\\character\\character assets\\femalefeet_1.nif', every), armo(N + 1, 'SkinNaked', loc(''), (32, 33, 37), [N + 2, N + 3, N + 4])]
    folk = [*H['people'].values(), *(p for n, p in H.get('staff', {}).items() if n != '_')]; clothes = {e for p in folk for e in p['wear'] + p.get('or', [])} | {q['item'] for n, o in [*json.load(open(ROOT + '/data/wardrobe.json')).items(), *_residents().items()] if n[0] != '_' for x in o for q in x['pieces'] if q['plugin'] in both}; k = N + 16
    for e in sorted(clothes):
        sl = (37,) if 'Boots' in e or 'Shoes' in e else (33,) if 'Wraps' in e or 'Gloves' in e else (32,); path = 'clothes\\' + {37: 'boots', 33: 'gloves', 32: 'gown'}[sl[0]] + '_1.nif'; f = home('Armor', e); top = 0; k += 2
        rs = playable if e.startswith('ClothesChef') else every  # the cook's whites were never made for that one race
        if f == 'Skyrim.esm': sky += [addon(k, e + 'AA', sl, path, rs), armo(num('Armor', e), e, loc(e), sl, [k])]
        else: both[f] += [addon(0x01000000 | k, e + 'AA', sl, path, rs), armo(0x01000000 | num('Armor', e), e, z(e), sl, [0x01000000 | k])]
    for e in people:
        f = home('Npc', e); top = 0 if f == 'Skyrim.esm' else 0x01000000; i = num('Npc', e); both[f].append(('NPC_', top | i, [('EDID', z(e)), ('ACBS', struct.pack('<I', 1) + b'\0' * 20), ('RNAM', i4(num('Race', race(e)))), ('NAM7', struct.pack('<f', 40.)), ('QNAM', struct.pack('<3f', .5, .5, .5))])); geo[f'meshes\\actors\\character\\facegendata\\facegeom\\{f.lower()}\\{i:08x}.nif'] = P['head']
    for h in H['true_face']['parts']: k += 1; sky.append(('HDPT', num('HeadPart', h) if h in FK.get('HeadPart', {}) else k, [('EDID', z(h)), ('MODL', z('actors\\character\\character assets\\headdremora.nif'))]))
    ware = sorted(json.load(open(ROOT + '/data/tableware.json'))['foot'])  # one with its origin at the foot, one with it in the middle, one without a mesh
    for j, e in enumerate(ware[:3]): sky.append(('MISC', num('MiscItem', e), [('EDID', z(e)), ('FULL', loc(e)), ('MODL', z(('t\\foot.nif', 't\\middle.nif', 't\\nowhere.nif')[j]))]))
    strings = b''; tab = b''
    for s, n in S.items(): tab += struct.pack('<II', n, len(strings)); strings += z(s)
    w(f'{g}/Skyrim.esm', plugin((), sky, 0x81, pack=True))
    for f in ('Dawnguard.esm', 'Dragonborn.esm'): w(f'{g}/{f}', plugin(('Skyrim.esm',), both[f], 1))
    for f in ('Update.esm', 'HearthFires.esm', 'SkyrimVR.esm'): w(f'{g}/{f}', plugin(('Skyrim.esm',), [], 1))
    C = 'meshes\\actors\\character\\character assets\\'; files = {C + 'femalebody_1.nif': P['body'], C + 'femalehands_1.nif': P['hands'], C + 'femalefeet_1.nif': P['feet'], C + 'headdremora.nif': P['head'], 'meshes\\clothes\\gown_1.nif': P['gown'], 'meshes\\clothes\\boots_1.nif': P['boots'], 'meshes\\clothes\\gloves_1.nif': P['gloves'], **geo}
    files['meshes\\t\\foot.nif'] = tube([(0, 0, 0, 4.), (0, 0, 9, 5.)], CLOTH); files['meshes\\t\\middle.nif'] = tube([(0, 0, -4.5, 4.), (0, 0, 4.5, 5.)], CLOTH)
    if skeleton: files['meshes\\actors\\character\\character assets female\\skeleton_female.nif'] = skeleton
    w(f'{g}/Skyrim - Meshes0.bsa', archive(files)); w(f'{g}/Skyrim - Textures0.bsa', archive({SKIN: dds((196, 158, 134)), 'textures\\skin\\hands.dds': dds((190, 150, 128)), 'textures\\skin\\head.dds': dds((200, 164, 140)), CLOTH: dds((70, 60, 90))}, named=False)); w(f'{g}/Skyrim - Interface.bsa', archive({'strings\\skyrim_english.strings': struct.pack('<II', len(S), len(strings)) + tab + strings}, packed=False)); w(f'{g}/../SkyrimVR.exe', b'MZ')
    # the outfit mods. The first has the right numbers, the others don't, each in its own way
    T = 0x01000000; dr = every
    def outfit(items, races=dr, flags=0, path=None):
        R = []
        for i, (n, nm, sl, ms) in enumerate(items): R += [addon(T | 0xF00 + i, f'AA{i}', sl, ms, races), armo(T | n, 'It%d' % i, z(nm), sl, [T | 0xF00 + i])]
        return plugin(('Skyrim.esm',), R, flags, pack=True)
    mods = {'1660 Gown by Kozakowy': {'Kozakowy1660Gown.esp': outfit([(0x1D8E, 'Gown Black', (32,), 'k\\gown_1.nif'), (0x1D90, 'Gown Red', (32,), 'k\\gown_1.nif'), (0x332C, 'Lace Collar Gold', (45,), 'k\\collar_1.nif')]), 'meshes/k/gown_1.nif': P['gown'], 'meshes/k/collar_1.nif': tube([(0, -1, 106, 7.4, .9), (0, -.8, 112.4, 4.8)], CLOTH), 'textures/cloth/cloth.dds': dds((30, 28, 34))},
            'Maid Outfits': {'zzMaidOutfits.esp': outfit([(0xD99, 'Maid Outfit Black', (32, 37), 'maid\\one_1.nif'), (0xD7D, 'Maid Outfit White', (32, 37), 'maid\\one_1.nif')], playable), 'meshes/maid/one_1.nif': join(P['low'], tube([(s, -5, 20, 3.) for s in (12,)] + [(12, 1, .2, 4.)], CLOTH)) if not mesh else P['gown']},   # moved numbers, no shape for one of her faces, and a neck that shows
            'Ralfetas Deze Clothing SE': {'ralfetas-deze-clothing.esp': outfit([(0xBCE, "Blacksmith's Apron", (32,), 'r\\apron_1.nif'), (0xBD0, 'Gloves', (33,), 'r\\gloves_1.nif'), (0xBD1, 'Gloves', (33,), 'r\\gloves_1.nif'), (0xBD2, 'Crafter Boots', (37,), 'r\\boots_1.nif')], flags=0x200), 'meshes/r/apron_1.nif': P['gown'], 'meshes/r/gloves_1.nif': P['gloves'], 'meshes/r/boots_1.nif': P['boots']},
            'Wild Witch Outfit CBBE': {'WildWitch.esp': outfit([(0x801, 'Wild Witch Robes', (32,), 'w\\robes_1.nif'), (0x802, 'Wild Witch Cape', (46,), 'w\\robes_1.nif'), (0x803, 'Wild Witch Bracers', (33,), 'w\\gloves_1.nif'), (0x804, 'Wild Witch Boots', (37,), 'w\\boots_1.nif'), (0x805, 'Wild Witch Hat', (31, 42), 'w\\robes_1.nif')], flags=0x200), 'meshes/w/robes_1.nif': P['gown'], 'meshes/w/gloves_1.nif': P['gloves'], 'meshes/w/boots_1.nif': P['boots']},
            'Mage Clothing Expansion': {'Mage Clothing Expansion.esp': outfit([(0x900, 'Blue Court Robes', (32,), 'm\\robes_1.nif'), (0x901, 'Red Court Robes', (32,), 'm\\robes_1.nif'), (0x902, 'Blue Hood', (31,), 'm\\robes_1.nif')])},   # its shapes are nowhere
            'RaceMenu VR': {'SKSE/Plugins/skeevr.dll': b'x', 'SKSE/Plugins/skeevr.ini': '[Features]\nbEnableOverlays=1\nbEnableFaceOverlays=1\n[Overlays/Body]\niNumOverlays=6\n[Overlays/Hands]\niNumOverlays=3\n'}, 'Skyrim VR ESL Support': {'SKSE/Plugins/skyrimvresl.dll': b'x'}, 'Switched off': {'textures/skin/body.dds': dds((0, 255, 0))}}
    if not stocked: mods = {n: f for n, f in mods.items() if not any(k.endswith('.esp') for k in f)}
    for n, fs in mods.items(): [w(f'{m}/mods/{n}/{k}', v) for k, v in fs.items()]
    pr = f'{m}/profiles/Mad God Overhaul {version}'; w(f'{pr}/modlist.txt', '# made by hand\r\n' + ''.join(('-' if n == 'Switched off' else '+') + n + '\r\n' for n in mods)); w(f'{pr}/plugins.txt', ''.join(f'*{q}\r\n' for q in ('Kozakowy1660Gown.esp', 'zzMaidOutfits.esp', 'ralfetas-deze-clothing.esp', 'WildWitch.esp', 'Mage Clothing Expansion.esp') if stocked)); os.makedirs(f'{m}/overwrite', exist_ok=True)
    w(f'{m}/ModOrganizer.ini', f'[General]\r\ngameName=Skyrim VR\r\nselected_profile=@ByteArray(Mad God Overhaul {version})\r\ngamePath=@ByteArray(Z:' + f'{m}/Stock Game'.replace('/', '\\\\') + ')\r\n'); return m
