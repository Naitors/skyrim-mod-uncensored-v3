"""Heads, head parts, presets and bodies for the pretend gaming PC of checks/pretend.py, all of it made here out of rings and numbers: nothing is from the game or from anybody's mod.
A head has a nose, two eyes that look out between lids, a mouth, brows, hair and an open edge at the neck that meets the body's, and it is written the way RaceMenu writes one. For checks/try_faces.py."""
import functools, json, os, struct
import numpy as np
import pretend as P
from pretend import z, i4, w, FK
import nif, meshlib as M
EZ, EX, HUB = 121., 1.6, 120.3436          # how high her eyes are, how far apart, and where the bone of the head is
num = lambda t, e: FK[t][e][1]
PARTS, HAIR = 'Face Parts.esm', 'Pretend Hair.esp'
SKINTONE, LIPTONE = (196, 158, 134), (168, 104, 96)
WHO = 'NordRace', 'BretonRace', 'ImperialRace', 'RedguardRace', 'DarkElfRace', 'HighElfRace'
A = 'actors\\character\\character assets\\'


# ---------------------------------------------------------------- shapes, standing where they stand on her
def corner(az, r, n=20): a = (az % (2 * np.pi / n)) - np.pi / n; return r * np.cos(np.pi / n) / np.cos(a)   # the edge of the body's neck is a ring of 20 straight pieces, and the head's lies on it
def neck(weight): return 3.4 + .5 * weight / 100
class Skull:
    def __init__(s, weight=40., nose=1.25, fine=1., slip=0., eye=1.): s.weight, s.nose, s.fine, s.slip, s.eye = weight, nose, fine, slip, eye   # eye: how much wider and higher her eyes are open
    def at(s, az, h):
        "The spot on her this many degrees round from the front, her right first, and this high."
        a = np.radians(az); k = lambda *v: np.interp(h, (112, 113.4, 114.8, 116, 118, 121, 124, 127, 129.5, 130.8, 131.4), v); r = neck(s.weight) + s.slip; e = np.pi / 2 - a
        ring = corner(e, r); low = np.clip((h - 112) / 1.4, 0, 1); rx, ry, cy = k(r, r, 3.9, 4.2, 4.5, 4.6, 4.6, 4., 2.5, .8, .02), k(r, r, 4.6, 5.3, 5.8, 5.9, 5.9, 5.1, 3.3, 1., .02), k(-.8, -.8, .2, .5, .4, .2, 0, -.2, -.3, -.3, -.3)
        x, y = np.where(low < 1, ring * (1 - low) + rx * low, rx) * np.sin(a), cy + np.where(low < 1, ring * (1 - low) + ry * low, ry) * np.cos(a); front = np.cos(a) > 0
        y = y + front * (s.nose * np.exp(-(x / .55) ** 2) * np.interp(h, (117.9, 118.35, 118.7, 120.8, 121.6), (0, .85, 1, .25, 0)) + .3 * np.exp(-(x / 1.1) ** 2 - ((h - 116.9) / .5) ** 2) - .35 * np.exp(-((abs(x) - EX) / .8) ** 2 - ((h - EZ) / .7) ** 2)); return np.stack([x, y, np.broadcast_to(h, x.shape)], -1)
    def face(s):
        d = 1 / s.fine; az = np.concatenate([np.arange(-180, -90, 12 * d), np.arange(-90, -36, 6 * d), np.arange(-36, 36, 2.4 * d), np.arange(36, 90, 6 * d), np.arange(90, 180, 12 * d), [180.]]); rows = np.concatenate([[112, 112.7, 113.4, 114.1], np.arange(114.8, 116.6, .4 * d), [116.75, 117.05], np.arange(117.4, 120.2, .3 * d), np.arange(120.4, 121.7, .15 * d), np.arange(122, 125, .6 * d), np.arange(125.6, 131.4, .9 * d), [131.4]])
        V = s.at(*np.meshgrid(az, rows)); n, m = V.shape[:2]; i = np.arange(n * m).reshape(n, m); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); V = V.reshape(-1, 3); c = V[q].mean(1)
        eye = ((abs(c[:, 0]) - EX) / (.85 * s.eye)) ** 2 + ((c[:, 2] - EZ) / (.42 * s.eye)) ** 2 < 1; mouth = (abs(c[:, 0]) < 1.3) & (abs(c[:, 2] - 116.9) < .1); q = q[~((eye | mouth) & (c[:, 1] > 0))]; F = np.concatenate([q[:, [0, 2, 1]], q[:, [0, 3, 2]]]); u, v = np.meshgrid(.5 + az / 360 * .96, 1 - (rows - 111) / 21); return V, F, np.stack([u, v], -1).reshape(-1, 2)
    def eyes(s, k=.55, n=16):
        "Two balls right behind the lids. The picture of an eye is looked at straight from in front."
        V, F, U = [], [], []
        for e in (1, -1):
            f = s.at(np.array(np.degrees(np.arcsin(EX / 4.6))), np.array(EZ))[1] - .05; r = .95 * s.eye; t, p = np.meshgrid(np.linspace(0, np.pi * .48, n), np.linspace(0, 2 * np.pi, 2 * n + 1)); x, h, y = r * np.sin(t) * np.cos(p), r * np.sin(t) * np.sin(p), r * np.cos(t); i = np.arange(x.size).reshape(x.shape) + sum(map(len, V)); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
            V.append(np.stack([x + e * EX, y + f - r, h + EZ], -1).reshape(-1, 3)); F += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; U.append(np.stack([.5 + x / 2 / s.eye, .5 - h / 2 / s.eye], -1).reshape(-1, 2))
        return np.concatenate(V), np.concatenate(F), np.concatenate(U)
    def patch(s, az, rows, out, sides=(1,)):
        "A piece that lies on her skin, a little off it: brows, hair, the edge of the hair."
        V, F, U = [], [], []
        for e in sides:
            a, h = np.meshgrid(az, rows); X = s.at(a * e, h.astype(float)); X[..., :2] += out * np.stack([np.sin(np.radians(a * e)), np.cos(np.radians(a * e))], -1); i = np.arange(a.size).reshape(a.shape) + sum(map(len, V)); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)[:, ::e]; V.append(X.reshape(-1, 3)); F += [q[:, [0, 2, 1]], q[:, [0, 3, 2]]]; U.append(np.stack(np.meshgrid(np.linspace(.02, .98, len(az)), np.linspace(.98, .02, len(rows))), -1).reshape(-1, 2))
        return np.concatenate(V), np.concatenate(F), np.concatenate(U)
    def brows(s): return s.patch(np.linspace(8, 34, 7), np.array([122.3, 122.6, 122.8]), .06, (1, -1))
    def hair(s): return s.patch(np.linspace(52, 308, 25), np.linspace(114, 131.3, 12), .5)
    def hairline(s): return s.patch(np.linspace(-54, 54, 13), np.array([125.5, 126.5, 128, 129.5, 131.3]), .3)
    def mouth(s): x, h = np.meshgrid(np.linspace(-1.3, 1.3, 6), np.linspace(116.2, 117.6, 4)); i = np.arange(x.size).reshape(x.shape); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); return np.stack([x, 5.6 - .2 * x ** 2, h], -1).reshape(-1, 3), np.concatenate([q[:, [0, 2, 1]], q[:, [0, 3, 2]]]), np.stack([.5 + x / 3, .5 - (h - 116.9) / 2], -1).reshape(-1, 2)


# ---------------------------------------------------------------- the file, as the game and RaceMenu write it
def _still(o=(0, 0, 0)): return dict(Rotation=dict(m11=1., m12=0., m13=0., m21=0., m22=1., m23=0., m31=0., m32=0., m33=1.), Translation=M.vec(o), Scale=1.)
def nose_out(V, F): n = np.zeros_like(V); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); [np.add.at(n, F[:, k], g) for k in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def file(parts, name='head.nif', where=True, dynamic=True):
    """parts: [(name, (V, F, UV), shader type, pictures, tint, alpha)]. dynamic: with the points in the shape itself and the rest in the part that bends it, on bones, the way a finished head is.
    where: the points once more among the rest; some tools leave them out."""
    n = nif.Nif(); root = n.add('NiNode', Name={'Index': n.string(name)}, Flags=14, **_still()); hold = n.add('NiNode', Name={'Index': n.string('BSFaceGenNiNodeSkinned')}, Flags=14, **_still()); bones = [n.add('NiNode', Name={'Index': n.string(b)}, Flags=14, **_still((0, 0, h))) for b, h in (('NPC Head [Head]', HUB), ('NPC Spine2 [Spn2]', 98.))]; kids = []
    for nm, (V, F, U), kind, tex, tint, alpha in parts:
        X = V - (0, 0, HUB); N = nose_out(V, F); q8 = lambda v: np.clip(np.round((v * .5 + .5) * 255), 0, 255).astype(int); Nq = q8(N); T = np.cross(N, (0, 0, 1.)); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-6); Tq = q8(T); Bq = q8(np.cross(N, T)); h = U.astype(np.float16).view(np.uint16); down = np.clip((114 - V[:, 2]) / 4, 0, .5); W = np.stack([1 - down, down], 1).astype(np.float16).view(np.uint16)
        ts = n.add('BSShaderTextureSet', **{'Num Textures': 9, 'Textures': (list(tex) + [''] * 9)[:9]}); sh = {'Shader Type': kind, 'Shader Flags 1': 2185233153, 'Shader Flags 2': 32769, 'UV Scale': dict(u=1., v=1.), 'Texture Set': ts, 'Glossiness': 80., 'Specular Strength': 1., 'Alpha': 1., 'Specular Color': dict(r=1., g=1., b=1.)}
        if kind == 6: sh['Hair Tint Color'] = dict(zip('rgb', map(float, tint)))
        if kind == 5: sh['Skin Tint Color'] = dict(zip('rgb', map(float, tint or (1, 1, 1))))
        if kind == 16: sh['Eye Cubemap Scale'] = 1.
        s = n.add('BSLightingShaderProperty', **sh); a = n.add('NiAlphaProperty', Flags=4844 if alpha else 236, Threshold=alpha) if alpha else -1; R = float(np.linalg.norm(X, axis=1).max()); tri = [dict(v1=int(p), v2=int(q), v3=int(r)) for p, q, r in F]; attr = (1 if where else 0) | 2 | 8 | 16 | 0x40; at = 4 if where else 0; size = at + 1 + 2 + 3; desc = size | (at << 8) | ((at + 1) << 16) | ((at + 2) << 20) | ((at + 3) << 28) | attr << 44
        rows = [{**({'Vertex': dict(x=float(X[i, 0]), y=float(X[i, 1]), z=float(X[i, 2])), 'Bitangent X': 0.} if where else {}), 'UV': dict(u=int(h[i, 0]), v=int(h[i, 1])), 'Normal': dict(zip('xyz', Nq[i].tolist())), 'Bitangent Y': int(Bq[i, 1]), 'Tangent': dict(zip('xyz', Tq[i].tolist())), 'Bitangent Z': int(Bq[i, 2]), 'Bone Weights': [int(W[i, 0]), int(W[i, 1]), 0, 0], 'Bone Indices': [0, 1, 0, 0]} for i in range(len(V))]
        part = {'Num Vertices': len(V), 'Num Triangles': len(F), 'Num Bones': 2, 'Num Strips': 0, 'Num Weights Per Vertex': 4, 'Bones': [0, 1], 'Has Vertex Map': 1, 'Vertex Map': list(range(len(V))), 'Has Vertex Weights': 0, 'Has Faces': 1, 'Triangles': tri, 'Has Bone Indices': 0, 'LOD Level': 0, 'Global VB': 0, 'Vertex Desc': desc, 'Triangles Copy': tri}
        sp = n.add('NiSkinPartition', **{'Num Partitions': 1, 'Data Size': size * 4 * len(V), 'Vertex Size': size * 4, 'Vertex Desc': desc, 'Vertex Data': rows, 'Partitions': [part]}); bone = lambda o: {'Skin Transform': _still(o), 'Bounding Sphere': dict(Center=M.vec((0, 0, 0)), Radius=R), 'Num Vertices': 0, 'Vertex Weights': []}
        sd = n.add('NiSkinData', **{'Skin Transform': _still((0, 0, 0)), 'Num Bones': 2, 'Has Vertex Weights': 1, 'Bone List': [bone((0, 0, 0)), bone((0, 0, HUB - 98.))]}); si = n.add('BSDismemberSkinInstance', **{'Data': sd, 'Skin Partition': sp, 'Skeleton Root': root, 'Num Bones': 2, 'Bones': bones, 'Num Partitions': 1, 'Partitions': [{'Part Flag': 257, 'Body Part': {6: 131}.get(kind, 230)}]})
        base = dict(Name={'Index': n.string(nm)}, Flags=14, **_still()); base |= {'Bounding Sphere': dict(Center=M.vec((0, 0, 0)), Radius=R), 'Skin': si, 'Shader Property': s, 'Alpha Property': a, 'Vertex Desc': desc, 'Num Triangles': len(F), 'Num Vertices': len(V)}
        if dynamic: kids.append(n.add('BSDynamicTriShape', **base, **{'Data Size': 0, 'Dynamic Data Size': 16 * len(V), 'Vertices': [dict(x=float(p[0]), y=float(p[1]), z=float(p[2]), w=0.) for p in X]}))
        else: kids.append(n.add('BSTriShape', **base, **{'Data Size': size * 4 * len(V) + 6 * len(F), 'Vertex Data': rows, 'Triangles': tri}))
    n.blocks[hold][1].update({'Num Children': len(kids), 'Children': kids}); n.blocks[root][1].update({'Num Children': 1 + len(bones), 'Children': [hold, *bones]}); return n.write()


# ---------------------------------------------------------------- pictures
def skin_picture(n=256, lips=True):
    a = np.zeros((n, n, 4), np.uint8); a[...] = (*SKINTONE, 255); a[::8, :, :3] = np.array(SKINTONE) // 2   # striped like the body's
    if lips: y, x = np.mgrid[:n, :n]; m = ((x / n - .5) * 360 / .96 / 14) ** 2 + (((1 - y / n) * 21 + 111 - 116.9) / .42) ** 2 < 1; a[m, :3] = LIPTONE
    return a
def eye_picture(n=128): y, x = np.mgrid[:n, :n]; r = np.hypot(x - n / 2 + .5, y - n / 2 + .5) / n * 2; a = np.full((n, n, 4), 255, np.uint8); a[..., :3] = np.where((r < .16)[..., None], (12, 10, 10), np.where((r < .42)[..., None], (92, 62, 40), (226, 220, 214))); return a
def tint_picture(n=256, tone=(.5, .5, .5), seed=0):
    "Her face picture: her tone, a little life in it, and paint round the eyes as presets have it."
    y, x = np.mgrid[:n, :n]; az = (x / n - .5) * 360 / .96; h = (1 - y / n) * 21 + 111; ex = np.degrees(np.arcsin(EX / 4.6)); k = np.exp(-((abs(az) - ex) / 9) ** 2 - ((h - EZ - .5) / .5) ** 2); g = np.random.default_rng(seed).normal(0, .01, (n, n)); a = np.full((n, n, 4), 255, np.uint8); a[..., :3] = np.clip((np.array(tone) * (1 - .35 * k)[..., None] + (g * np.clip((h - 114) / 2, 0, 1))[..., None]) * 255 + .5, 0, 255); return a


# ---------------------------------------------------------------- head parts, races and bodies
TRI = 'face parts\\'
def tri(count): return b'FRTRI003' + struct.pack('<II', count, 0) + b'\0' * 48
def _part(i, e, kind, mesh, tris=(), set_=None, races=None, extra=False, also=(), sex=4): return ('HDPT', i, [('EDID', z(e)), ('FULL', z(e)), ('MODL', z(mesh)), ('DATA', bytes([sex | (8 if extra else 1)])), ('PNAM', i4(kind))] + [('HNAM', i4(k)) for k in also] + [q for k, f in enumerate(tris) if f for q in (('NAM0', i4(k)), ('NAM1', z(f)))] + ([('TNAM', i4(set_))] if set_ else []) + ([('RNAM', i4(races))] if races else []))
def count(s, what): return len(getattr(s, what)()[0])
SHORT = lambda r: r[:-4]
def parts_mod():
    "One mod with everything a woman has on her head, and the races that say which of it is theirs. On his PC the game itself brings most of that."
    T = 0x01000000; s = Skull(); R = []; f = {}; sets = {0x900: ('actors\\pretend\\femalehead.dds', 'actors\\pretend\\head_n.dds'), 0x901: ('actors\\pretend\\eyebrown.dds', ''), 0x902: ('actors\\pretend\\brows.dds', ''), 0x903: ('actors\\pretend\\mouth.dds', '')}
    for k, (a, b) in sets.items(): R.append(('TXST', T | k, [('EDID', z(f'PretendSet{k:X}')), ('OBND', b'\0' * 12), ('TX00', z(a))] + ([('TX01', z(b))] if b else []) + [('DNAM', b'\0\0')]))
    R.append(('FLST', T | 0x910, [('EDID', z('HeadPartsHumans'))] + [('LNAM', i4(num('Race', r))) for r in WHO if 'Elf' not in r])); R.append(('FLST', T | 0x911, [('EDID', z('HeadPartsElves'))] + [('LNAM', i4(num('Race', r))) for r in WHO if 'Elf' in r])); R.append(('FLST', T | 0x912, [('EDID', z('HeadPartsAll'))] + [('LNAM', i4(num('Race', r))) for r in WHO])); L = {}
    three = lambda n: [TRI + f'{n}races.tri', TRI + f'{n}.tri', TRI + f'{n}chargen.tri']
    for j, r in enumerate(WHO):
        n = SHORT(r); b = 0x800 + 8 * j; own = 0x911 if 'Elf' in r else 0x910; L[r] = [T | b, T | b + 1, T | b + 2, T | 0x920]
        R += [_part(T | b, f'FemaleHead{n}', 1, TRI + 'femalehead.nif', three('femalehead'), T | 0x900, T | own), _part(T | b + 1, f'FemaleEyes{n}', 2, TRI + 'eyesfemale.nif', [None, TRI + 'eyesfemale.tri'], T | 0x901, T | own), _part(T | b + 2, f'FemaleBrows{n}', 6, TRI + 'femalebrows.nif', three('femalebrows'), T | 0x902, T | 0x912)]
    R += [_part(T | 0x920, 'FemaleMouthHumanoidDefault', 0, TRI + 'mouthfemale.nif', [None, TRI + 'mouthfemale.tri'], T | 0x903, T | 0x912), _part(T | 0x921, 'HairLinePretend01', 3, TRI + 'hairline.nif', three('hairline'), None, T | 0x912, True), _part(T | 0x922, 'HairPretend01', 3, TRI + 'hair.nif', three('hair'), None, T | 0x912, False, [T | 0x921]), _part(T | 0x923, 'MaleHeadPretend', 1, TRI + 'femalehead.nif', three('femalehead'), T | 0x900, T | 0x912, sex=2)]
    for r in WHO: R.append(('RACE', num('Race', r), [('EDID', z(r)), ('WNAM', i4(0xE00001)), ('MNAM', b''), ('ANAM', z('skeleton.nif')), ('FNAM', b''), ('ANAM', z('skeleton_female.nif')), ('NAM0', b''), ('MNAM', b''), ('INDX', i4(0)), ('HEAD', i4(T | 0x923)), ('NAM0', b''), ('FNAM', b'')] + [q for k, h in enumerate(L[r]) for q in (('INDX', i4(k)), ('HEAD', i4(h)))]))
    for e in {f for q in json.load(open(P.ROOT + '/data/house.json', encoding='utf-8'))['people'].values() for f in q.get('faces', []) if f != 'true'}:   # the women whose faces are borrowed, whole, as a mod that repairs them has them
        m, i = FK['Npc'][e]; r = next(r for r in P.RACES if r[:-4] in e)
        if m == 'Skyrim.esm': R.append(('NPC_', i, [('EDID', z(e)), ('OBND', b'\0' * 12), ('ACBS', struct.pack('<IHH8H', 0x00000019, 0, 0, 1, 1, 0, 100, 35, 0, 0, 0)), ('VTCK', i4(0x13ADD)), ('RNAM', i4(num('Race', r))), ('AIDT', b'\0' * 20), ('CNAM', i4(0x1326B)), ('FULL', b'Bandit\0'), ('DATA', b''), ('DNAM', b'\0' * 52), *((('PNAM', i4(h))) for h in L.get(r, [])), ('HCLF', i4(0xA0439)), ('NAM5', b'\xff\0'), ('NAM6', struct.pack('<f', 1.)), ('NAM7', struct.pack('<f', 40.)), ('NAM8', i4(2)), ('QNAM', struct.pack('<3f', .5, .5, .5)), ('NAM9', b'\0' * 76), ('NAMA', struct.pack('<4i', 1, -1, 2, 3))]))
    # nif.py, not the game, reads these: a head part's own file only has to have the right pictures in it
    for r in {r for r in WHO} & {next(r for r in P.RACES if r[:-4] in e) for q in json.load(open(P.ROOT + '/data/house.json', encoding='utf-8'))['people'].values() for e in q.get('faces', []) if e != 'true'}:   # and their finished heads, one for each race: grown women, to hold the presets against
        b = preset(r, 40.)
        for e in {e for q in json.load(open(P.ROOT + '/data/house.json', encoding='utf-8'))['people'].values() for e in q.get('faces', []) if e != 'true' and r[:-4] in e}: m, i = FK['Npc'][e]; at = f'actors/character/facegendata/%s/{m.lower()}/{i:08x}'; f['meshes/' + at % 'facegeom' + '.nif'] = b['.nif']; f['textures/' + at % 'facetint' + '.dds'] = b['.dds']
    f['Face Parts.esm'] = P.plugin(('Skyrim.esm',), R, 1); n = {'femalehead': count(s, 'face'), 'eyesfemale': count(s, 'eyes'), 'femalebrows': count(s, 'brows'), 'mouthfemale': count(s, 'mouth'), 'hair': count(s, 'hair'), 'hairline': count(s, 'hairline')}
    for k, c in n.items():
        for e in ('', 'races', 'chargen'): f[f'meshes/face parts/{k}{e}.tri'] = tri(c)
    f['textures/skin/body.dds'] = P.dds(SKINTONE); f['textures/actors/pretend/femalehead.dds'] = P.picture(skin_picture()); f['textures/actors/pretend/tanned.dds'] = P.dds((150, 96, 62)); f['textures/actors/pretend/head_n.dds'] = P.dds((128, 128, 255)); f['textures/actors/pretend/eyebrown.dds'] = P.picture(eye_picture()); g = np.full((32, 32, 4), 200, np.uint8); f['textures/actors/pretend/brows.dds'] = P.picture(g, 'BC3'); f['textures/actors/pretend/mouth.dds'] = P.dds((150, 70, 70)); f['textures/actors/pretend/hair.dds'] = P.picture(P.cloth((190, 190, 190), seed=3), 'BC3'); return f
def hair_mod():
    T = 0x02000000; s = Skull(); return {HAIR: P.plugin(('Skyrim.esm', PARTS), [_part(T | 0x800, 'ZZLongHair07', 3, 'long hair\\hair07.nif', [None, 'long hair\\hair07.tri'], None, 0x01000912, False, [T | 0x801]), _part(T | 0x801, 'ZZLongHair07Line', 3, 'long hair\\line07.nif', [None, 'long hair\\line07.tri'], None, 0x01000912, True)]), 'meshes/long hair/hair07.tri': tri(count(s, 'hair')), 'meshes/long hair/line07.tri': tri(count(s, 'hairline')), 'textures/long hair/hair07.dds': P.picture(P.cloth((180, 180, 180), seed=4), 'BC3')}
def body_mod():
    "Her body as BodySlide built it: a thin one and a full one, whose necks differ as heads made at 0 and at 100 do."
    S = P.shapes(); arm = lambda s: P.tube([(s * 14, -4, 102, 3.6), (s * 20, -3, 90, 3.), (s * 27, 0, 77, 1.9)], P.SKIN, 5); leg = lambda s: P.tube([(s * 7, -4, 66, 6), (s * 8, -4, 40, 4.4), (s * 12, -5, 12, 2.6)], P.SKIN, 5); f = {}
    for k in (0, 1): f[f'meshes/actors/character/character assets/femalebody_{k}.nif'] = P.join(P.tube([(0, -4, 66, 13 + k, .7), (0, -2, 86, 8.5 + k * .5, .8), (0, -1, 98, 12 + k, .7), (0, -1, 107, 6, .8), (0, -.8, 112, neck(100 * k))], P.SKIN, 5), arm(1), arm(-1), leg(1), leg(-1))
    return f


# ---------------------------------------------------------------- a preset, as RaceMenu saves and exports it
@functools.lru_cache(None)
def _face_picture(n, tone, seed, kind): return P.picture(tint_picture(n, tone, seed), kind)
@functools.lru_cache(None)
def _head(race, weight=40., hair='HairPretend01', drop=(), nose=1.25, slip=0., eye=1., where=True, dynamic=True, rename=(), skin=None, second=None, fine=1.):
    s = Skull(weight, nose, fine, slip, eye); e = SHORT(race); rename = dict(rename); T = 'textures\\actors\\pretend\\'; ks = hair.startswith('ZZ'); h = ('textures\\long hair\\hair07.dds',) if ks else (T + 'hair.dds',); line = hair + 'Line' if ks else 'HairLinePretend01'
    parts = [(f'FemaleHead{e}', s.face(), 4, (skin or 'data\\' + T + 'femalehead.dds', T + 'head_n.dds', '', '', '', '', 'textures\\actors\\character\\facegendata\\facetint\\someone.dds'), None, 0), (f'FemaleEyes{e}', s.eyes(), 16, (T + 'eyebrown.dds',), None, 0), (f'FemaleBrows{e}', s.brows(), 6, (T + 'brows.dds',), (.3, .2, .15), 128), ('FemaleMouthHumanoidDefault', s.mouth(), 0, (T + 'mouth.dds',), None, 0)] + [(hair, s.hair(), 6, h, (.5, .4, .3), 128), (line, s.hairline(), 6, h, (.5, .4, .3), 128)] + ([(second, s.hair(), 6, h, (.5, .4, .3), 128)] if second else [])
    return file([(rename.get(p[0], p[0]), *p[1:]) for p in parts if p[0] not in drop], 'x.nif', where, dynamic)
def preset(race, weight=40., hair='HairPretend01', tone=(.5, .5, .5), seed=0, said=True, version=3, kind='BC7', n=256, plug=None, spoil=None, **wrong):
    "-> {'.nif': bytes, '.dds': bytes, '.jslot': bytes}. said: the settings say at which weight she was made. plug: the mod her hair is said to come from. spoil: what went wrong with her face picture. wrong: what _head can get wrong."
    ks = hair.startswith('ZZ'); j = WHO.index(race); form = lambda m, i: f'{m}|{i:06X}'; hp = [(1, form(PARTS, 0x800 + 8 * j)), (2, form(PARTS, 0x801 + 8 * j)), (6, form(PARTS, 0x802 + 8 * j)), (0, form(PARTS, 0x920)), (3, form(plug or HAIR, 0x800) if ks or plug else form(PARTS, 0x922))]
    J = dict(actor=dict(hairColor=5651482, headTexture=form(PARTS, 0x900), **(dict(weight=weight) if said is True else dict(weight=said) if said is not False else {})), headParts=[dict(formId=1, formIdentifier=f, type=t) for t, f in hp], modNames=['Skyrim.esm', PARTS, HAIR], mods=[dict(index=i, name=x) for i, x in enumerate(('Skyrim.esm', PARTS, HAIR))], morphs=dict(default=dict(morphs=[0.] * 19, presets=[0] * 4), custom=[], sculptDivisor=32767, sculpt=[]), tintInfo=[], **(dict(version=dict(signature=1397441363, formatVersion=version, runtimeVersion=17105936, skseVersion=33554528)) if version is not None else {}))
    return {'.nif': _head(race, weight, hair, **wrong), '.dds': P.picture(np.dstack([np.clip(spoil(tint_picture(n, tone, seed)[..., :3] / 255.) * 255, 0, 255), np.full((n, n), 255.)]).astype(np.uint8), kind) if spoil else _face_picture(n, tone, seed, kind), '.jslot': json.dumps(J, indent=1).encode()}


# ---------------------------------------------------------------- our own mod, as it is installed
def our_plugin(change=None, reach=True):
    "Everything of ours this tool looks at: six records for each resident, and the list that says how many made faces she has. change: something else than now, as after an update."
    H = json.load(open(P.ROOT + '/data/house.json', encoding='utf-8'))['people']; R = []; T = 0x03000000; at = {'Skyrim.esm': 0, 'Dawnguard.esm': 1 << 24, 'Dragonborn.esm': 2 << 24}; i = 0xD00; n = 0
    for who, q in H.items():
        if not q.get('faces'): continue
        F = q['faces']; real = [f for f in F if f != 'true']
        for k in range(6):
            f = F[k] if k < 3 else F[k - 3] if F[k - 3] != 'true' else real[0]; own = f == 'true'; m, d = FK['Npc'][f] if not own else (None, 0); n += 1
            R.append(('NPC_', T | i, [('EDID', z(f'TM_Npc{who}{k}')), ('OBND', b'\0' * 12), ('ACBS', struct.pack('<IHH8H', 0xA00000B3, 0, 0, 1000, 60, 60, 100, 35, 0, 0 if own else 1, 0))] + ([] if own else [('TPLT', i4(at[m] | d))]) + [('RNAM', i4(num('Race', 'NordRace')))] + ([('SPCT', i4(1)), ('SPLO', i4(0x12FCC))] if change is None else []) + [('AIDT', b'\0' * 20), ('PKID', i4(T | 0x500)), ('PKID', i4(T | 0x501)), ('CNAM', i4(num('Class', 'Citizen') if 'Citizen' in FK.get('Class', {}) else 0x1326B)), ('FULL', z(who)), ('DATA', b''), ('DNAM', b'\0' * 52), ('NAM5', b'\0\0'), ('NAM6', struct.pack('<f', 1.)), ('NAM7', struct.pack('<f', 0.)), ('NAM8', i4(3)), ('DOFT', i4(T | 0x600))])); i += 1
        R.append(('FLST', T | i, [('EDID', z(f'TM_Made{who}'))])); i += 1
    if reach: R.append(('FLST', T | i, [('EDID', z('TM_MadeReach'))]))
    return P.plugin(('Skyrim.esm', 'Dawnguard.esm', 'Dragonborn.esm'), R)
def installed(c, plug=None):
    "Our mod and its profile, as the installer leaves them, in this pretend PC."
    import shutil, pc as PC
    T = PC.T; m = c.m; w(f'{m}/mods/{T.MOD}/{T.ESP}', plug or our_plugin()); w(f'{m}/mods/{T.MOD}/{T.MARK}', json.dumps(dict(by='tallowmound_setup.py', what='mod'))); pr = f'{m}/profiles/{T.PROFILE}'; shutil.rmtree(pr, ignore_errors=True); shutil.copytree(c.pr, pr); w(f'{pr}/{T.MARK}', json.dumps(dict(by='tallowmound_setup.py', what='profile')))
    b = open(f'{pr}/modlist.txt', newline='').read(); h, r = b.split('\r\n', 1); w(f'{pr}/modlist.txt', f'{h}\r\n+{T.MOD}\r\n{r}'); L = [l.lstrip('*') for l in open(f'{pr}/plugins.txt').read().split()] ; b = open(f'{pr}/plugins.txt', newline='').read() + f'*{T.ESP}\r\n'; w(f'{pr}/plugins.txt', b); w(f'{pr}/loadorder.txt', '# made by hand\r\n' + ''.join(f'{x}\r\n' for x in PC.BASE) + b.replace('*', '')); T._ls.clear(); return pr
def edit(b, kind, change):
    "The same plugin with every record of a kind changed. change: the fields -> the fields"
    import faces as F, tempfile
    with tempfile.NamedTemporaryFile(suffix='.esp') as f:
        f.write(b); f.flush(); KINDS = ('TXST', 'ARMO', 'ARMA', 'NPC_', 'FLST', 'HDPT', 'RACE'); M, R = F.raw(f.name, KINDS)
    return P.plugin(M, [(t, i, change(F_) if t == kind else F_) for i, (t, _, F_, _) in R.items()])


# ---------------------------------------------------------------- a body with sliders, as BodySlide builds one with "Build Morphs". For checks/try_bodies.py: only ever measured, never drawn
def _tube(at, n=40, row=1.):
    "A pipe through (x, y, z, how wide, how deep), smooth, open at both ends."
    at = np.array(at, float); long = np.r_[0, np.cumsum(np.linalg.norm(np.diff(at[:, :3], axis=0), axis=1))]; t = np.linspace(0, long[-1], int(long[-1] / row) + 2); C = np.stack([np.interp(t, long, at[:, k]) for k in range(5)], 1); a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    V = np.stack([C[:, :1] + C[:, 3:4] * np.cos(a), C[:, 1:2] + C[:, 4:] * np.sin(a), np.repeat(C[:, 2:3], n, 1)], -1); i = np.arange(V.size // 3).reshape(V.shape[:2]); q = np.stack([i[:-1], np.roll(i[:-1], -1, 1), np.roll(i[1:], -1, 1), i[1:]], -1).reshape(-1, 4); return V.reshape(-1, 3), np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def woman(full=0., straight=0.):
    "The points of a grown woman made of pipes, between neck, wrists and ankles. straight: how much of her outline is taken away."
    k = 1 + .06 * full; w = lambda a, b: (a + straight * (12.5 - a)) * k if b else a * k; T_ = [(0, -4, 63, 8, 7), (0, -4, 66, 12, 8.6), (0, -4, 70, w(13.6, 1), 9.2), (0, -3.4, 77, w(11.4, 1), 8.), (0, -2.6, 84, w(9.2, 1), 6.6), (0, -2, 91, w(10.4, 1), 6.9), (0, -1.2, 97, w(11.8, 1), 7.6), (0, -1, 103, 12.5 * k, 6.4), (0, -1, 107, 6.4, 5), (0, -.8, 112, neck(100 * full), neck(100 * full))]
    A_ = lambda s: [(s * 13, -2.5, 104, 3.6 * k, 3.6 * k), (s * 17, -3, 96, 3.3 * k, 3.3 * k), (s * 20.5, -3, 89, 2.9 * k, 2.9 * k), (s * 27, 0, 77, 1.9, 1.9)]; L_ = lambda s: [(s * 5.8, -4, 65, 6.4 * k, 6.8 * k), (s * 6.6, -4, 52, 5.6 * k, 6. * k), (s * 8, -4, 38, 3.9 * k, 4. * k), (s * 9, -5, 29, 3.9 * k, 4.4 * k), (s * 12, -5, 12, 2.6, 2.6)]; V, F_ = [], []
    for part in (T_, A_(1), A_(-1), L_(1), L_(-1)): v, f = _tube(part); F_.append(f + sum(map(len, V))); V.append(v)
    V, F_ = np.concatenate(V), np.concatenate(F_); arm = np.zeros(len(V), bool); n = len(_tube(T_)[0]); m = len(_tube(A_(1))[0]); arm[n:n + 2 * m] = True; torso = np.arange(len(V)) < n
    V[:, 1] += (1 - straight) * torso * (V[:, 1] > -1) * 2.6 * np.exp(-((abs(V[:, 0]) - 4) / 3.2) ** 2 - ((V[:, 2] - 96.5) / 3.) ** 2); return V, F_, torso, arm
def sliders(V, torso, arm):
    "What each of them moves, all the way up. Some make her broader and some narrower, one moves her ankles, one nothing that counts, and one is none of our business."
    z, g = V[:, 2], lambda c, w: np.exp(-((V[:, 2] - c) / w) ** 2); leg = ~torso & ~arm; X = np.zeros_like(V); mid = X.copy(); mid[torso, 1] = -3; s = np.sign(V[:, 0]); line = np.interp(z, [12, 29, 38, 52, 65], [12, 9, 8, 6.6, 5.8]); mid[leg] = np.stack([s * line, X[:, 0] - 4.4, z], 1)[leg]
    al = np.clip((104 - z) / 27, 0, 1); mid[arm] = np.stack([s * np.interp(z, [77, 89, 96, 104], [27, 20.5, 17, 13]), np.interp(z, [77, 89, 104], [0, -3, -2.5]), z], 1)[arm]; out = V - mid; out[:, 2] = 0; o = lambda k: out * k[:, None]; ax = lambda k, a: np.stack([k if a == i else 0 * k for i in range(3)], 1)
    return {'Arms': o(.2 * arm * np.clip((z - 80) / 6, 0, 1)), 'ShoulderWidth': ax(.9 * s * np.clip(abs(V[:, 0]) / 8 - .5, 0, 1) * np.clip((z - 98) / 4, 0, 1), 0), 'BigTorso': o(.14 * torso * g(94, 7)), 'Waist': o(-.16 * torso * g(84, 7)), 'ChubbyWaist': o(.2 * torso * g(82, 8)), 'Belly': ax(2.2 * torso * (V[:, 1] > -2) * g(77, 6), 1), 'Hips': ax(1.7 * s * torso * g(69, 6), 0), 'Butt': ax(-2.2 * torso * (V[:, 1] < -5) * g(69, 5), 1), 'Thighs': o(.2 * leg * g(56, 9)), 'SlimThighs': o(-.2 * leg * g(56, 9)),
            'CalfSize': o(.22 * leg * g(29, 6)), 'Breasts': ax(1.8 * torso * (V[:, 1] > 0) * g(96.5, 4), 1), 'BreastsSmall': ax(-1.6 * torso * (V[:, 1] > 0) * g(96.5, 4), 1), 'Legs': o(.15 * leg), 'ChestDepth': ax(.02 * torso * g(110, 1), 1), 'MuscleArms': o(.06 * arm * np.clip((z - 80) / 6, 0, 1)), 'AnkleSize': o(.3 * leg * g(12, 4)), 'NippleSize': ax(.1 * torso * g(96.5, 1), 1)}
def tri_file(shape_, S):
    out = [b'PIRT', struct.pack('<H', 1), bytes([len(shape_)]) + shape_.encode(), struct.pack('<H', len(S))]
    for k, D in S.items(): i = np.flatnonzero(abs(D).max(1) > 1e-4); f = max(abs(D).max(), 1e-6) / 32000; q = np.zeros((len(i), 4), '<i2'); q[:, 0], q[:, 1:] = i, np.round(D[i] / f); out.append(bytes([len(k)]) + k.encode() + struct.pack('<fH', f, len(i)) + q.tobytes())
    return b''.join(out) + struct.pack('<H', 0)
def slider_body(full=(0., 0.), straight=0., name='3BA', only=None):
    "That body at both ends and its slider file. full: how full the thin one and the full one are; the same for both is how a body for OBody is built."
    f = {}
    for k in (0, 1): V, F_, torso, arm = woman(full[k], straight); f[f'meshes/actors/character/character assets/femalebody_{k}.nif'] = file([(name, (V, F_, np.zeros((len(V), 2)) + .5), 5, ['textures\\skin\\body.dds'], None, None)], f'femalebody_{k}.nif', dynamic=False)
    V, F_, torso, arm = woman(0., straight); S = sliders(V, torso, arm); f['meshes/actors/character/character assets/femalebody.tri'] = tri_file(name, {k: v for k, v in S.items() if not only or k in only}); return f
