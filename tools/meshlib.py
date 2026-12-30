"""Triangle-soup modelling kit: primitives, baked ambient occlusion, collision, NIF export.

Units are Skyrim units (1 unit = 1.428 cm). Z is up. Physics values are copied from the real
meshes listed in PROGRESS.md (noblecrate01, dweplatformgear01, steeldagger, spitpotopen01).
"""
import math, struct
import numpy as np
import nif

HK = 69.99125  # Skyrim units per Havok metre
TEX = 'textures\\tallowmound\\'
# Havok material ids from the nif.xml SkyrimHavokMaterial enum
MATERIAL_ENUM = dict(stone='SKY_HAV_MAT_STONE', wood='SKY_HAV_MAT_WOOD', metal='SKY_HAV_MAT_SOLID_METAL', cloth='SKY_HAV_MAT_CLOTH',
                     bone='SKY_HAV_MAT_MATERIAL_BONE', heavystone='SKY_HAV_MAT_HEAVY_STONE', chain='SKY_HAV_MAT_MATERIAL_CHAIN')


def havok_material(k):
    c = nif.schema().const
    n = MATERIAL_ENUM[k]
    if n not in c: raise KeyError(n)
    return c[n]


# material -> (texture stem, uv scale in units per tile, glossiness, specular strength)
MATS = {
    'blocks': ('tm_blocks', 256, 30, .35), 'slab': ('tm_slab', 256, 40, .45), 'rough': ('tm_rough', 256, 20, .2),
    'trim': ('tm_trim', 128, 35, .4), 'carve': ('tm_carve', 256, 40, .5), 'wood': ('tm_wood', 96, 40, .3),
    'iron': ('tm_iron', 64, 90, 1.0), 'gold': ('tm_gold', 48, 120, 1.6), 'wax': ('tm_wax', 40, 60, .5),
    'cloth': ('tm_cloth', 48, 15, .08), 'fur': ('tm_fur', 64, 10, .05), 'bone': ('tm_bone', 48, 45, .4),
    'parch': ('tm_parch', 40, 15, .1), 'leaf': ('tm_leaf', 32, 20, .15), 'tablet': ('tm_tablet', 64, 35, .4),
    'sign': ('tm_sign', 64, 35, .4), 'nameplate': ('tm_nameplate', 64, 35, .4),
    'flame': ('tm_flame', 1, 0, 0), 'glow': ('tm_glow', 1, 0, 0), 'snow': ('tm_snow', 1, 0, 0), 'oil': ('tm_oil', 1, 200, 3),
    'bread': ('tm_bread', 24, 20, .15), 'snowbank': ('tm_snowbank', 128, 25, .3), 'skyglow': ('tm_skyglow', 1, 0, 0),
    # the western wing
    'lime': ('tm_lime', 256, 12, .1), 'boards': ('tm_boards', 224, 45, .35), 'timber': ('tm_timber', 128, 25, .2), 'brick': ('tm_brick', 96, 15, .15), 'linen': ('tm_linen', 40, 12, .06), 'starch': ('tm_starch', 32, 15, .1), 'velvet': ('tm_velvet', 32, 20, .25), 'black': ('tm_black', 32, 15, .1),
    'ember': ('tm_ember', 40, 12, .06), 'honey': ('tm_honey', 40, 14, .1), 'sea': ('tm_sea', 40, 15, .12), 'plaid': ('tm_plaid', 64, 12, .06), 'green': ('tm_green', 40, 12, .06), 'quilt': ('tm_quilt', 104, 14, .2), 'fleece': ('tm_fleece', 64, 8, .04), 'wicker': ('tm_wicker', 28, 25, .2),
    'moss': ('tm_moss', 40, 10, .06), 'horn': ('tm_horn', 16, 60, .5), 'jet': ('tm_jet', 24, 180, 1.8), 'ice': ('tm_ice', 48, 160, 1.6), 'water': ('tm_water', 96, 220, 2.2), 'bottle': ('tm_bottle', 24, 200, 1.8), 'crystal': ('tm_crystal', 24, 200, 2.), 'amber': ('tm_amber', 24, 160, 1.6),
    'pearl': ('tm_pearl', 12, 150, 1.6), 'red': ('tm_red', 32, 180, 1.4), 'char': ('tm_soot', 48, 10, .05), 'fin': ('tm_fin', 1, 90, 1.), 'coal': ('tm_coal', 24, 12, .1), 'tapestry': ('tm_tapestry', 1, 10, .05), 'cards0': ('tm_cards0', 1, 12, .06), 'cards1': ('tm_cards1', 1, 12, .06),
    'emberglow': ('tm_emberglow', 1, 0, 0), 'winday': ('tm_winday', 1, 0, 0), 'winnight': ('tm_winnight', 1, 0, 0), 'aurora': ('tm_aurora', 1, 0, 0), 'frostpane': ('tm_frostpane', 1, 0, 0), 'waterglow': ('tm_waterglow', 1, 0, 0),
}
# the castle
MATS.update({'ashlar': ('tm_ashlar', 320, 25, .3), 'flags': ('tm_flags', 360, 70, .7), 'dressed': ('tm_dressed', 256, 45, .45), 'icepane': ('tm_icepane', 200, 160, 1.4)})
# the furnished castle (hall_textures.py). The grain of oak runs along u; the v kind is the same wood standing up
MATS.update({k + e: (f'tm_{k}{e}', 96, 70, .55) for k in ('oak', 'oakdark', 'walnut') for e in ('', 'v')})
MATS.update({'fold': ('tm_fold', 256, 45, .4), 'plaster_hall': ('tm_plaster_hall', 300, 12, .1), 'plaster_red': ('tm_plaster_red', 300, 12, .1), 'column': ('tm_column', 1, 30, .3), 'border': ('tm_border', 1, 60, .5), 'spines': ('tm_spines', 1, 60, .6), 'banners': ('tm_banners', 1, 40, .5), 'tapestries': ('tm_tapestries', 1, 12, .08), 'map': ('tm_map', 1, 20, .15), 'steel': ('tm_steel', 40, 130, 1.5)})
MATS.update({k: ('tm_' + k, 1, 10, .06) for k in ('rug_hall', 'rug_fire', 'rug_book', 'rug_song', 'rug_map', 'rug_arms')})
MATS.update({k: ('tm_' + k, 1, 0, 0) for k in ('seaday', 'seanight', 'heaven', 'floorlight', 'quarry', 'stained', 'jewel')})
# the six rooms, each in its own colours (room_textures.py). Most of them borrow the relief of the first of their kind
NORMAL = {f'tm_{k}{e}': 'tm_birch' + e for k in ('pine', 'scorch', 'ebony', 'drift') for e in ('', 'v')} | {f'tm_fold_{k}': 'tm_fold' for k in ('walnut', 'birch', 'pine', 'scorch', 'ebony', 'drift')} | {f'tm_{k}_r{i}': f'tm_{k}_r0' for k in ('plaster', 'border', 'damask', 'rug') for i in range(1, 6)} | {f'tm_ceiling_r{i}': 'tm_ceiling_r1' for i in (0, 2, 3, 4, 5)}
MATS.update({k + e: (f'tm_{k}{e}', 96, g, s) for k, g, s in (('birch', 60, .6), ('pine', 60, .5), ('scorch', 40, .4), ('ebony', 130, 1.2), ('drift', 25, .2)) for e in ('', 'v')})
MATS.update({'fold_' + k: ('tm_fold_' + k, 256, 45, .4) for k in ('walnut', 'birch', 'pine', 'scorch', 'ebony', 'drift')})
MATS.update({f'{k}_r{i}': (f'tm_{k}_r{i}', u, g, s) for i in range(6) for k, u, g, s in (('plaster', 300, 12, .1), ('border', 1, 40, .4), ('damask', 90, 50, .45), ('rug', 1, 10, .06), ('ceiling', 420, 12, .1))}); MATS['copper'] = ('tm_copper', 60, 120, 1.4); NORMAL['tm_copper'] = 'tm_steel'; MATS['hangings'] = ('tm_hangings', 1, 12, .08)
# worn close to the face: the same metals and stones, reflecting a small painted room with a fire in it (tm_hearth_e)
MATS.update({'fgold': ('tm_gold', 20, 160, 2.2), 'firon': ('tm_iron', 70, 110, 1.4), 'fjet': ('tm_jet', 24, 220, 2.4), 'fpearl': ('tm_pearl', 1, 160, 1.6), 'fgarnet': ('tm_red', 1, 240, 2.4), 'flens': ('tm_lens', 1, 220, 2.2),
    'hairblack': ('tm_hairblack', 26, 45, .9), 'hairbrown': ('tm_hairbrown', 26, 45, .8), 'hairwheat': ('tm_hairwheat', 26, 40, .7), 'hairred': ('tm_hairred', 26, 40, .7), 'hairsea': ('tm_hairsea', 26, 120, 1.8), 'fhorn': ('tm_fhorn', 1, 90, 1.),
    'riverpearl': ('tm_riverpearl', 1, 160, 1.6), 'fsilver': ('tm_fsilver', 20, 170, 2.), 'wgold': ('tm_wgold', 20, 170, 2.2), 'wgarnet': ('tm_wgarnet', 1, 240, 2.4), 'hairmaud': ('tm_maud', 26, 34, .45), 'fwax': ('tm_fwax', 30, 50, .5), 'gauze': ('tm_gauze', 14, 12, .06), 'fstarch': ('tm_fstarch', 14, 25, .15), 'webbing': ('tm_webbing', 1, 120, 1.4), 'hide': ('tm_hide', 24, 35, .35), 'fember': ('tm_fember', 20, 12, .06)})
SHINE = {'steel': .4, 'copper': .35, 'fgold': .85, 'firon': .45, 'fjet': .6, 'fpearl': .5, 'riverpearl': .5, 'fsilver': .7, 'wgold': .85, 'wgarnet': .7, 'fgarnet': .7, 'flens': .6}  # how much of the room shows in it
MATS.update({'wonder': ('tm_wonder', 1, 0, 0), 'sunrise': ('tm_sunrise', 1, 0, 0), 'summer': ('tm_summer', 1, 0, 0), 'abyss': ('tm_abyss', 1, 0, 0), 'whale': ('tm_whale', 1, 0, 0), 'fall': ('tm_fall', 60, 0, 0), 'mirror': ('tm_mirror', 130, 220, 2.2)}); SHINE['mirror'] = .8; MATS['rock'] = ('tm_rock', 260, 25, .35); MATS['coins'] = ('tm_coins', 46, 110, 1.8)
MATS.update({'sheet': ('tm_sheet', 1, 55, 1.6), 'lightsheet': ('tm_lightsheet', 1, 0, 0)}); SHINE['sheet'] = .42  # tools/sheets.py: many of the above in one
THIN = {'webbing'}  # light comes through
EFFECT = {'lightsheet', 'flame', 'glow', 'snow', 'skyglow', 'emberglow', 'winday', 'winnight', 'aurora', 'frostpane', 'waterglow', 'seaday', 'seanight', 'heaven', 'floorlight', 'quarry', 'stained', 'jewel', 'wonder', 'sunrise', 'summer', 'abyss', 'whale', 'fall'}
SOLID_FX = {'jewel', 'seaday', 'seanight', 'heaven', 'sunrise', 'summer', 'abyss'}
MATS.update({k: ('tm_' + k, 1, 0, 0) for k in ('mist', 'moonbeams', 'sunbeams', 'ghostflame', 'ghostglow')}); AIR = {'mist', 'moonbeams', 'sunbeams'}; EFFECT |= AIR | {'ghostflame', 'ghostglow'}  # what hangs in the air: thin where its corners say so, and it meets a wall without an edge
VEIL = {'snow', 'whale', 'fall', 'mist'}  # give their own light, and nothing shows through them


TOL = 0.  # how far a round thing may be from round, in units. Set for each thing by how near anyone can come to it (dress.py); 0 leaves everything as fine as it was drawn
def round_enough(n, r):
    "As many sides as it takes for nobody to see them."
    return n if not TOL or n < 6 else min(n, max(5, math.ceil(math.pi / math.acos(max(-1., 1 - TOL / max(r, TOL)))))) if r > TOL else min(n, 4)
def straighten(P, tol):
    "Which points of a line are needed: the others lie less than tol off it."
    P = np.asarray(P, float); keep = np.zeros(len(P), bool); keep[[0, -1]] = True; todo = [(0, len(P) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2: continue
        d = P[b] - P[a]; l = d @ d; q = P[a + 1:b] - P[a]; t = np.clip(q @ d / l, 0, 1) if l > 1e-12 else np.zeros(len(q)); e = np.linalg.norm(q - t[:, None] * d, axis=1); i = int(e.argmax())
        if e[i] > tol: keep[a + 1 + i] = True; todo += [(a, a + 1 + i), (a + 1 + i, b)]
    return keep


class Mesh:
    def __init__(s, name=''):
        s.name = name; s.parts = {}; s.col = []; s.kind = 'static'; s.mass = 5; s.hav = 'stone'; s.extra = {}

    # ---- soup ----
    def tris(s, mat, P, N=None, UV=None):
        P = np.asarray(P, float).reshape(-1, 3, 3)
        if N is None:
            n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); l = np.linalg.norm(n, axis=1, keepdims=True)
            ok = l[:, 0] > 1e-7; P = P[ok]; n = n[ok] / l[ok]; N = np.repeat(n[:, None], 3, 1)
            if UV is not None: UV = np.asarray(UV, float).reshape(-1, 3, 2)[ok]
        N = np.asarray(N, float).reshape(-1, 3, 3)
        if UV is None: UV = triplanar(P, MATS[mat][1])
        UV = np.asarray(UV, float).reshape(-1, 3, 2)
        s.parts.setdefault(mat, []).append((P, N, UV, np.ones((len(P), 3))))
        return s

    def get(s, mat):
        L = s.parts[mat]
        return tuple(np.concatenate([p[i] for p in L]) for i in range(4))

    def all_tris(s, effects=False):
        a = [p[0] for m, L in s.parts.items() if effects or m not in EFFECT for p in L]
        return np.concatenate(a) if a else np.zeros((0, 3, 3))

    def add(s, o, pos=(0, 0, 0), rot=0, scale=1, R=None, collide=True):
        """Merge another mesh; rot is degrees about z (counter-clockwise from above)."""
        if R is None: R = rotz(rot)
        pos = np.asarray(pos, float)
        for m, L in o.parts.items():
            for P, N, UV, C in L: s.parts.setdefault(m, []).append((P @ R.T * scale + pos, N @ R.T, UV, C.copy()))
        if collide:
            for c in o.col:
                if c[0] == 'box': s.col.append(('box', R @ c[1] * scale + pos, c[2] * scale, R @ c[3]))
                else: s.col.append(('hull', c[1] @ R.T * scale + pos))
        return s

    # ---- primitives ----
    def box(s, mat, c, size, bevel=0.0, R=None, collide=False, faces='xXyYzZ', uvo=None):
        c = np.asarray(c, float); h = np.asarray(size, float) / 2; R = np.eye(3) if R is None else R
        b = min(bevel, h.min() * .9); b = b if b > TOL * 1.5 else 0; P = []
        ax = {'x': (0, -1), 'X': (0, 1), 'y': (1, -1), 'Y': (1, 1), 'z': (2, -1), 'Z': (2, 1)}
        def corner(sx, sy, sz, k):
            v = np.array([sx * h[0], sy * h[1], sz * h[2]]); s_ = (sx, sy, sz)
            for j in range(3):
                if j != k: v[j] -= s_[j] * b
            return v
        for f in faces:
            k, sg = ax[f]; u, w = [(1, 2), (2, 0), (0, 1)][k]; q = []
            for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                t = [0, 0, 0]; t[k] = sg; t[u] = a_; t[w] = b_; q.append(corner(*t, k))
            if sg < 0: q = q[::-1]
            P += [q[0], q[1], q[2], q[0], q[2], q[3]]
        if b > 0 and faces == 'xXyYzZ':
            for k in range(3):  # edge chamfers
                u, w = [(1, 2), (2, 0), (0, 1)][k]
                for a_ in (-1, 1):
                    for b_ in (-1, 1):
                        t0 = [0, 0, 0]; t0[u] = a_; t0[w] = b_; t1 = list(t0); t0[k] = -1; t1[k] = 1
                        q = [corner(*t0, u), corner(*t1, u), corner(*t1, w), corner(*t0, w)]
                        if a_ * b_ > 0: q = q[::-1]
                        P += [q[0], q[1], q[2], q[0], q[2], q[3]]
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        q = [corner(sx, sy, sz, 0), corner(sx, sy, sz, 1), corner(sx, sy, sz, 2)]
                        if sx * sy * sz < 0: q = q[::-1]
                        P += q
        P = np.array(P).reshape(-1, 3, 3)
        uv = triplanar(P + (c if uvo is None else np.asarray(uvo)), MATS[mat][1])
        if mat == 'carve': uv = band(P, h, uv)
        s.tris(mat, P @ R.T + c, UV=uv)
        if collide: s.col.append(('box', c, h, R))
        return s

    def lathe(s, mat, prof, n=16, c=(0, 0, 0), R=None, collide=False, caps=True, uvw=1.0):
        """prof: [(radius, z)...] bottom to top, revolved about z."""
        pr = np.array(prof, float); c = np.asarray(c, float); R = np.eye(3) if R is None else R; pr[pr[:, 0] < .02, 0] = 0  # a point, not a pinhead with a lid on it
        if TOL: pr = pr[straighten(pr, TOL)]; n = round_enough(n, pr[:, 0].max())
        a = np.linspace(0, 2 * math.pi, n + 1); sc = MATS[mat][1]
        d = np.diff(pr, axis=0); fn = np.stack([d[:, 1], -d[:, 0]], 1); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
        vn = np.zeros_like(pr); vn[:-1] += fn; vn[1:] += fn; vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(d, axis=1))]); circ = max(1, round(2 * math.pi * pr[:, 0].max() / sc)) * uvw
        P, N, U = [], [], []
        for i in range(len(pr) - 1):
            sharp = i > 0 and fn[i - 1] @ fn[i] < .6; sharpn = i < len(pr) - 2 and fn[i + 1] @ fn[i] < .6
            na = fn[i] if (sharp or i == 0) else vn[i]; nb = fn[i] if (sharpn or i == len(pr) - 2) else vn[i + 1]
            for j in range(n):
                def V(k, an, nn):
                    return (pr[k, 0] * math.cos(an), pr[k, 0] * math.sin(an), pr[k, 1]), (nn[0] * math.cos(an), nn[0] * math.sin(an), nn[1])
                A, B, C_, D = V(i, a[j], na), V(i, a[j + 1], na), V(i + 1, a[j + 1], nb), V(i + 1, a[j], nb)
                ua, ub = j / n * circ, (j + 1) / n * circ; va, vb = -L[i] / sc, -L[i + 1] / sc
                for q, uv in (((A, B, C_), ((ua, va), (ub, va), (ub, vb))), ((A, C_, D), ((ua, va), (ub, vb), (ua, vb)))):
                    if np.linalg.norm(np.cross(np.subtract(q[1][0], q[0][0]), np.subtract(q[2][0], q[0][0]))) < 1e-7: continue
                    P.append([x[0] for x in q]); N.append([x[1] for x in q]); U.append(uv)
        if not P: return s  # smaller than anyone could see from there
        s.tris(mat, np.array(P) @ R.T + c, np.array(N) @ R.T, U)
        if caps:
            for k, sg in ((0, -1), (len(pr) - 1, 1)):
                if pr[k, 0] < 1e-6: continue
                ring = np.stack([pr[k, 0] * np.cos(a[:-1]), pr[k, 0] * np.sin(a[:-1]), np.full(n, pr[k, 1])], 1)
                T = [[ring[0], ring[j], ring[j + 1]][::sg] for j in range(1, n - 1)]
                T = np.array(T); s.tris(mat, T @ R.T + c, UV=triplanar(T, sc))
        if collide:
            r = pr[:, 0].max(); m = 8; aa = np.arange(m) * 2 * math.pi / m
            pts = np.concatenate([[(r * math.cos(x), r * math.sin(x), z) for x in aa] for z in (pr[:, 1].min(), pr[:, 1].max())])
            s.col.append(('hull', pts @ R.T + c))
        return s

    def tube(s, mat, path, r, n=8, closed=False):
        path = np.asarray(path, float); rr = np.broadcast_to(r, (len(path),)); keep = np.r_[True, np.linalg.norm(np.diff(path, axis=0), axis=1) > 1e-6]
        path, rr = path[keep], rr[keep]
        if TOL and len(path) > 2 and not closed: keep = straighten(np.c_[path, rr], TOL); path, rr = path[keep], rr[keep]
        if TOL: n = round_enough(n, rr.max())
        m = len(path); P, N, U = [], [], []
        T = np.gradient(path, axis=0) if not closed else np.roll(path, -1, 0) - np.roll(path, 1, 0)
        T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.array([0, 0, 1.]) if abs(T[0, 2]) < .9 else np.array([1., 0, 0])
        rings, norms = [], []; a = np.linspace(0, 2 * math.pi, n + 1)
        x = np.cross(T[0], up); x /= np.linalg.norm(x)
        for i in range(m):
            x = x - T[i] * (x @ T[i]); x /= np.linalg.norm(x); y = np.cross(T[i], x)
            nn = np.outer(np.cos(a), x) + np.outer(np.sin(a), y); norms.append(nn); rings.append(path[i] + nn * rr[i])
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]) / MATS[mat][1]
        rng = range(m if closed else m - 1); L = np.append(L, L[-1] + .1)
        for i in rng:
            k = (i + 1) % m
            for j in range(n):
                for q in (((i, j), (i, j + 1), (k, j + 1)), ((i, j), (k, j + 1), (k, j))):
                    P.append([rings[a_][b_] for a_, b_ in q]); N.append([norms[a_][b_] for a_, b_ in q])
                    U.append([(b_ / n, L[i] if a_ == i else L[i + 1]) for a_, b_ in q])
        s.tris(mat, P, N, U)
        if not closed:
            for i, sg in ((0, -1), (m - 1, 1)):
                T_ = np.array([[rings[i][0], rings[i][j], rings[i][j + 1]][::sg] for j in range(1, n - 1)]); s.tris(mat, T_)
        return s

    def quad(s, mat, p, uv=((0, 1), (1, 1), (1, 0), (0, 0)), two=False):
        p = np.asarray(p, float); uv = np.asarray(uv, float) if uv is not None else None
        for order in ([0, 1, 2, 3], [3, 2, 1, 0])[:2 if two else 1]:
            q = p[order]; T = np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]]); u = None
            if uv is not None: v = uv[order]; u = [[v[0], v[1], v[2]], [v[0], v[2], v[3]]]
            s.tris(mat, T, UV=u)
        return s

    def sdf(s, mat, f, lo, hi, step):
        from skimage.measure import marching_cubes
        ax = [np.arange(a, b + step, step) for a, b in zip(lo, hi)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
        V = f(G); v, fa, nn, _ = marching_cubes(V, 0, spacing=(step,) * 3); v = v + np.array([a[0] for a in ax])
        e = step * .5; g = np.stack([f(v + np.eye(3)[k] * e) - f(v - np.eye(3)[k] * e) for k in range(3)], 1)
        g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
        T = v[fa]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); flip = (fn * g[fa].mean(1)).sum(1) < 0
        fa = np.where(flip[:, None], fa[:, ::-1], fa); 
        if TOL:  # no finer than shows
            import meshoptimizer as mo
            ix = fa.astype(np.uint32).ravel(); d = np.zeros_like(ix); k = mo.simplify(d, ix, v.astype(np.float32), target_index_count=0, target_error=TOL * 4, options=mo.SIMPLIFY_ERROR_ABSOLUTE); fa = d[:k].reshape(-1, 3)
        s.tris(mat, v[fa], g[fa]); return s

    def hull(s, pts): s.col.append(('hull', np.asarray(pts, float))); return s

    def bounds(s):
        a = s.all_tris(True).reshape(-1, 3); return a.min(0), a.max(0)

    # ---- ambient occlusion ----
    def bake(s, scene=None, offset=(0, 0, 0), rays=40, dist=160, floor=None, strength=.45):  # a corner may be darker, never black: in a headset that is gray murk
        if scene is None:
            t = s.all_tris()
            if floor is not None: t = np.concatenate([t, np.array([[[-999, -999, floor], [999, -999, floor], [999, 999, floor]], [[-999, -999, floor], [999, 999, floor], [-999, 999, floor]]], float)])
            scene = make_scene(t)
        D = _hemi(rays)
        for m, L in s.parts.items():
            if m in EFFECT: continue
            for i, (P, N, U, C) in enumerate(L):
                p = P.reshape(-1, 3) + offset; n = N.reshape(-1, 3)
                key = np.round(np.concatenate([p * 4, n * 50], 1)).astype(np.int64); _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
                p, n = p[ix], n[ix]; t = np.where(np.abs(n[:, 2:3]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); x = np.cross(t, n); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(n, x)
                d = D[None, :, 0:1] * x[:, None] + D[None, :, 1:2] * y[:, None] + D[None, :, 2:3] * n[:, None]
                o = np.repeat((p + n * .6)[:, None], len(D), 1); dv = d.reshape(-1, 3).astype(np.float32)
                hit = scene.run(o.reshape(-1, 3).astype(np.float32), dv, query='DISTANCE', dists=np.full(len(dv), dist, np.float32))
                ao = 1 - strength * np.clip(1 - np.asarray(hit).reshape(len(p), -1) / dist, 0, 1).mean(1) ** .8
                L[i] = (P, N, U, ao[inv.reshape(-1)].reshape(-1, 3) * C)
        return s

    # ---- export ----
    def on_sheets(s):
        "The same, with everything there is a sheet for fitted to it: drawn in one go."
        import sheets
        o = Mesh(s.name); o.col, o.kind, o.mass, o.hav, o.extra = s.col, s.kind, s.mass, s.hav, s.extra
        many = sum(MATS[m][0] in sheets.LIGHTS for m in s.parts) > 1  # one kind of light is one draw anyway
        for m in s.parts:
            if m in EFFECT and not (many and MATS[m][0] in sheets.LIGHTS) or m in THIN or m not in EFFECT and sheets.TURNED.get(MATS[m][0], MATS[m][0]) not in sheets.LAYOUT: o.parts[m] = s.parts[m]; continue
            P, N, U, C = s.get(m)
            if len(P): n, *q = sheets.fit(MATS[m][0], P, N, U, C); o.parts.setdefault(n, []).append(tuple(q))
        return o
    def to_nif(s):
        n = nif.Nif(); root = n.add('BSFadeNode', Name={'Index': n.string(s.name)}, Flags=14 if s.kind == 'animated' else 524302, Rotation=IDENT)
        extra = []; bsx = {'static': 130, 'animated': 139, 'clutter': 194, 'effect': 1}[s.kind]
        if s.col or s.kind != 'static': extra.append(n.add('BSXFlags', Name={'Index': n.string('BSX')}, **{'Integer Data': bsx if (s.col or s.kind == 'effect') else (9 if s.kind == 'animated' else 0)}))
        if 'prn' in s.extra: extra.append(n.add('NiStringExtraData', Name={'Index': n.string('Prn')}, **{'String Data': {'Index': n.string(s.extra['prn'])}}))
        if 'attacht' in s.extra: extra.append(n.add('NiStringsExtraData', Name={'Index': n.string('AttachT')}, **{'Num Strings': 1, 'Data': [s.extra['attacht']]}))
        col = _collision(n, s, root) if s.col else -1
        kids = []
        for nm, pos in s.extra.get('nodes', {}).items():
            kids.append(n.add('NiNode', Name={'Index': n.string(nm)}, Flags=524302, Translation=vec(pos), Rotation=IDENT))
        if not {'prn', 'attacht'} & set(s.extra): s = s.on_sheets()  # what is worn keeps its own fine materials
        solid = [m for m in s.parts if m not in EFFECT]; fx = [m for m in s.parts if m in EFFECT]
        for m in solid: kids += _shape(n, s, m)
        if fx:
            sway = s.extra.get('sway')  # gentle flame movement: never faster than 1 Hz
            fk = []; holder = n.add('NiBillboardNode' if s.extra.get('billboard') else 'NiNode', Name={'Index': n.string('Flame')}, Flags=14, Rotation=IDENT, Translation=vec(s.extra.get('fxat', (0, 0, 0))),
                                    **({'Billboard Mode': 5} if s.extra.get('billboard') else {}))
            for m in fx: fk += _shape(n, s, m, off=np.array(s.extra.get('fxat', (0, 0, 0)), float))
            n.blocks[holder][1].update({'Num Children': len(fk), 'Children': fk})
            if sway: n.blocks[holder][1]['Controller'] = _sway(n, holder, sway)
            kids.append(holder)
        n.blocks[root][1].update({'Num Extra Data List': len(extra), 'Extra Data List': extra, 'Collision Object': col, 'Num Children': len(kids), 'Children': kids})
        return n.write()


IDENT = dict(m11=1., m22=1., m33=1.)
def lean(parts, err=.2, lock=False, tone=None):
    """The same shape with fewer triangles: flat stretches in one piece, and nothing moved by more than err units, neither the outline nor the picture on it
    nor its shading (tone: how far that may drift. A wall has few corners, all of them in the dark: without them between, all of it goes dark). lock: the rim stays as it is, because something else begins there. Things one sees through are left alone."""
    import ctypes as ct, meshoptimizer as mo
    from meshoptimizer._loader import lib
    f, i, z = ct.POINTER(ct.c_float), ct.POINTER(ct.c_uint), ct.c_size_t
    lib.meshopt_simplifyWithAttributes.argtypes = [i, i, z, f, z, z, f, z, f, z, ct.POINTER(ct.c_ubyte), z, ct.c_float, ct.c_uint, f]; lib.meshopt_simplifyWithAttributes.restype = z  # the package forgets to say this
    out = {}
    for m, L in parts.items():
        P, N, U, K = (np.concatenate([q[j] for q in L]) for j in range(4))
        if m in EFFECT or m in THIN or len(P) < 24: out[m] = L; continue
        a = np.concatenate([P.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2), K.reshape(-1, 1)], 1)
        _, ix, inv = np.unique(np.round(a * [128, 128, 128, 126, 126, 126, 2048, 2048, 255]).astype(np.int64), axis=0, return_index=True, return_inverse=True); V, F = a[ix], inv.reshape(-1, 3)
        F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; p = V[:, :3].astype(np.float32); ext = float((p.max(0) - p.min(0)).max())
        e, u = np.linalg.norm(P[:, 1] - P[:, 0], axis=1), np.linalg.norm(U[:, 1] - U[:, 0], axis=1); ok = u > 1e-6; per = float(np.median(e[ok] / u[ok])) if ok.any() else 1.  # units to one picture
        w = np.array([.8] * 3 + [per] * 2 + [err / tone if tone else 2.], np.float32) / ext; d = np.zeros(F.size, np.uint32)
        k = mo.simplify_with_attributes(d, F.ravel().astype(np.uint32), p, V[:, 3:].astype(np.float32), w, target_index_count=0, target_error=float(err), options=mo.SIMPLIFY_ERROR_ABSOLUTE | (mo.SIMPLIFY_LOCK_BORDER if lock else 0))
        q = V[d[:k].reshape(-1, 3)]; out[m] = [(q[..., :3], q[..., 3:6], q[..., 6:8], q[..., 8])] if len(q) < len(P) else [(P, N, U, K)]
    return out

def vec(p): return dict(x=float(p[0]), y=float(p[1]), z=float(p[2]))
def rotz(d): a = math.radians(d); return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]])
def rotx(d): a = math.radians(d); return np.array([[1., 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
def roty(d): a = math.radians(d); return np.array([[math.cos(a), 0, math.sin(a)], [0, 1., 0], [-math.sin(a), 0, math.cos(a)]])


def triplanar(P, sc):
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); k = np.abs(n).argmax(1); UV = np.zeros(P.shape[:2] + (2,))
    for a, (u, v, su) in enumerate(((1, 2, 1), (0, 2, -1), (0, 1, 1))):
        m = k == a; sg = np.sign(n[m, a])[:, None]
        UV[m, :, 0] = P[m][:, :, u] * (sg * su if a < 2 else 1) / sc; UV[m, :, 1] = -P[m][:, :, v] / sc
    return UV


def band(P, h, uv):
    """Fit exactly one row of the carved braid (half the tile) to the height of a band."""
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); H = 2 * h[2]
    for a, u, sg in ((0, 1, 1), (1, 0, -1)):
        m = np.abs(n[:, a]) > .6; k = np.sign(n[m, a])[:, None] * sg; al, ac = (P[m][:, :, u] * k, P[m][:, :, 2]); W = 2 * h[u]
        if H > 1.5 * W: al, ac, D = ac, al, W  # upright band: run the braid upwards
        else: D = H
        uv[m, :, 0] = al / (2 * D); uv[m, :, 1] = .5 * (D / 2 - ac) / D
    return uv


def _hemi(k):
    i = np.arange(k) + .5; r = np.sqrt(i / k); t = math.pi * (1 + 5 ** .5) * i
    return np.stack([r * np.cos(t), r * np.sin(t), np.sqrt(1 - i / k)], 1)


def make_scene(T):
    import embreex.rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    sc = rs.EmbreeScene()
    v = T.reshape(-1, 3).astype(np.float32); f = np.arange(len(v), dtype=np.int32).reshape(-1, 3); TriangleMesh(sc, v, f); return sc


def _weld(P, N, U, C):
    a = np.concatenate([P.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2), C.reshape(-1, 1)], 1)
    k = np.round(a * [512, 512, 512, 126, 126, 126, 1024, 1024, 255]).astype(np.int64)
    _, ix, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    return a[ix], inv.reshape(-1, 3)


def _in_order(V, F):
    "Triangles next to each other in the list are next to each other on the thing, and corners come in the order they are used: quicker to draw, and half the size to download."
    if len(F) < 2: return V, F
    import meshoptimizer as mo
    i = np.zeros(F.size, np.uint32); mo.optimize_vertex_cache(i, F.ravel().astype(np.uint32), vertex_count=len(V)); assert (np.bincount(i, minlength=len(V)) == np.bincount(F.ravel(), minlength=len(V))).all(); _, first = np.unique(i, return_index=True); o = i[np.sort(first)]; at = np.zeros(len(V), int); at[o] = np.arange(len(o)); return V[o], at[i].reshape(-1, 3)
def _shape(n, s, m, off=None):
    P, N, U, C = s.get(m); out = []
    if off is not None: P = P - off
    lo, no_ = 0, 0
    while lo < len(P):
        many = 60000  # as much in one as 65535 corners allow
        while True:
            V, F = _weld(P[lo:lo + many], N[lo:lo + many], U[lo:lo + many], C[lo:lo + many])
            if len(V) < 65000: break
            many = many * 3 // 4
        lo += many; no_ += 1; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        if m not in EFFECT and m not in THIN: V, F = _in_order(V, F)
        p, no, uv, c = np.round(V[:, :3] * 128) / 128, V[:, 3:6], V[:, 6:8], V[:, 8]
        no = no / np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9)
        t, b = _tangents(p, no, uv, F); q = lambda x: int(round((max(-1, min(1, x)) * .5 + .5) * 255)); hf = np.float16; Q = lambda x: min(255, q(x) + 2 >> 2 << 2)  # the two that only turn the relief: in steps of four of 255 the package is two megabytes smaller, and a turn of a degree can't be seen
        sheet = m in ('sheet', 'lightsheet'); uv = uv - np.floor(uv.min(0)) if m not in EFFECT and not sheet else uv
        h = uv.astype(hf).view(np.uint16); g = np.clip(c * 255, 0, 255).astype(int); vd = []
        fxa = g if m in AIR else [255] * len(p); g = [255] * len(p) if m in AIR else g
        for i in range(len(p)):
            vd.append({'Vertex': vec(p[i]), 'Bitangent X': round(float(b[i, 0]) * 32) / 32, 'UV': {'u': int(h[i, 0]), 'v': int(h[i, 1])},
                       'Normal': {'x': q(no[i, 0]), 'y': q(no[i, 1]), 'z': q(no[i, 2])}, 'Bitangent Y': Q(b[i, 1]),
                       'Tangent': {'x': Q(t[i, 0]), 'y': Q(t[i, 1]), 'z': Q(t[i, 2])}, 'Bitangent Z': Q(b[i, 2]),
                       'Vertex Colors': {'r': int(g[i]), 'g': int(g[i]), 'b': int(g[i]), 'a': fxa[i]}})
        ctr = (p.min(0) + p.max(0)) / 2; alpha = -1; stem, _, gl, sp = MATS[m]
        if m in EFFECT:
            sh = n.add('BSEffectShaderProperty', **{'Shader Flags 1': 2147483656 | (1 << 30 if m in AIR else 0), 'Shader Flags 2': 48, 'UV Offset': dict(u=.5, v=.5) if sheet else dict(u=0., v=0.), 'UV Scale': dict(u=.5, v=.5) if sheet else dict(u=1., v=1.),
                       'Source Texture': TEX + stem + '.dds', 'Texture Clamp Mode': 3, 'Lighting Influence': 0, 'Env Map Min LOD': 0, 'Falloff Start Angle': 1., 'Falloff Stop Angle': 1.,
                       'Falloff Start Opacity': 1., 'Falloff Stop Opacity': 1., 'Base Color': dict(zip('rgba', (*map(float, s.extra.get('tint', (1, 1, 1))), 1.))), 'Base Color Scale': s.extra.get('fxscale', 1.0), 'Soft Falloff Depth': 40. if m in AIR else 20.})
            if m in s.extra.get('flow', {}): n.blocks[sh][1]['Controller'] = _flow(n, sh, *s.extra['flow'][m])
            if m not in SOLID_FX: alpha = n.add('NiAlphaProperty', Flags=4333 if m in VEIL else 4109, Threshold=0)  # additive, no depth sort trouble
        else:
            env = SHINE.get(m); ts = n.add('BSShaderTextureSet', **{'Num Textures': 9, 'Textures': [TEX + stem + '.dds', TEX + NORMAL.get(stem, stem) + '_n.dds', '', ''] + ([TEX + 'tm_hearth_e.dds', TEX + (stem + '_m.dds' if sheet else 'tm_hearth_m.dds')] if env else ['', '']) + [''] * 3})
            if m in THIN: alpha = n.add('NiAlphaProperty', Flags=237, Threshold=0)
            sh = n.add('BSLightingShaderProperty', **({'Environment Map Scale': env} if env else {}), **{'Shader Type': 1 if env else 0, 'Shader Flags 1': 2185233153 | (128 if env else 0), 'Shader Flags 2': 32801, 'UV Offset': dict(u=.5, v=.5) if sheet else dict(u=0., v=0.), 'UV Scale': dict(u=.5, v=.5) if sheet else dict(u=1., v=1.), 'Texture Set': ts,
                       'Emissive Multiple': 1., 'Texture Clamp Mode': 3, 'Alpha': 1., 'Glossiness': float(gl), 'Specular Color': dict(r=1., g=1., b=1.), 'Specular Strength': float(sp),
                       'Lighting Effect 1': .3, 'Lighting Effect 2': 2.})
        out.append(n.add('BSTriShape', Name={'Index': n.string(f'{s.name}:{m}{no_ if no_ > 1 else ""}')}, Flags=524302, Rotation=IDENT, Scale=1.,
                         **{'Bounding Sphere': {'Center': vec(ctr), 'Radius': float(np.linalg.norm(p - ctr, axis=1).max())}, 'Shader Property': sh, 'Alpha Property': alpha,
                            'Vertex Desc': 1037939100681224, 'Num Triangles': len(F), 'Num Vertices': len(p), 'Data Size': len(p) * 32 + len(F) * 6, 'Vertex Data': vd,
                            'Triangles': [{'v1': int(a), 'v2': int(b_), 'v3': int(c_)} for a, b_, c_ in F], 'Particle Data Size': 0}))
    return out


def _tangents(p, n, uv, F):
    t = np.zeros_like(p); b = np.zeros_like(p); e1 = p[F[:, 1]] - p[F[:, 0]]; e2 = p[F[:, 2]] - p[F[:, 0]]; d1 = uv[F[:, 1]] - uv[F[:, 0]]; d2 = uv[F[:, 2]] - uv[F[:, 0]]
    r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; r = np.where(np.abs(r) < 1e-10, 1e-10, r)[:, None]
    ft = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / r; fb = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / r
    for k in range(3): np.add.at(t, F[:, k], ft); np.add.at(b, F[:, k], fb)
    t -= n * (t * n).sum(1, keepdims=True); l = np.linalg.norm(t, axis=1, keepdims=True); alt = np.cross(n, [[0.3, 0.9, 0.31]]); t = np.where(l > 1e-6, t / np.maximum(l, 1e-9), alt / np.linalg.norm(alt, axis=1, keepdims=True))
    b2 = np.cross(n, t); sg = np.sign((b2 * b).sum(1, keepdims=True)); sg[sg == 0] = 1; return t, b2 * sg


PROP0 = {'Data': 0, 'Size': 0, 'Capacity and Flags': 2147483648}


def hull_planes(pts):
    from scipy.spatial import ConvexHull
    h = ConvexHull(pts); eq = np.unique(np.round(h.equations, 4), axis=0); return pts[h.vertices], eq, h.volume


def _collision(n, s, root):
    mat = {'Material': havok_material(s.hav)}; subs = []
    for c in s.col:
        if c[0] == 'box':
            half = np.maximum(c[2], .4) / HK; r = min(.01, half.min() * .4); d = half - r
            b = n.add('bhkBoxShape', Material=mat, Radius=float(r), Dimensions=vec(d), **{'Unused Float': float(r)})
            R, t = c[3], np.asarray(c[1]) / HK
            subs.append(n.add('bhkConvexTransformShape', Shape=b, Material=mat, Radius=float(r), Transform={**{f'm{i+1}{j+1}': float(R[i, j]) for i in range(3) for j in range(3)}, 'm14': float(t[0]), 'm24': float(t[1]), 'm34': float(t[2]), 'm44': 0.}))
        else:
            v, eq, _ = hull_planes(c[1] / HK)
            subs.append(n.add('bhkConvexVerticesShape', Material=mat, Radius=.0, **{'Vertices Property': PROP0, 'Normals Property': PROP0, 'Num Vertices': len(v), 'Vertices': [dict(vec(x), w=0.) for x in v],
                              'Num Normals': len(eq), 'Normals': [dict(vec(e), w=float(e[3])) for e in eq]}))
    if len(subs) == 1 and s.col[0][0] == 'hull': shape = subs[0]
    else: shape = n.add('bhkListShape', **{'Num Sub Shapes': len(subs), 'Sub Shapes': subs, 'Material': mat, 'Child Shape Property': PROP0, 'Child Filter Property': PROP0, 'Num Filters': len(subs), 'Filters': [{'Layer': 0, 'Flags': 0, 'Group': 0}] * len(subs)})
    lay, mot, dea, sol, q, mass, vmax, amax = {'static': (1, 5, 1, 1, 0, 0., 104.4, 31.57), 'effect': (1, 5, 1, 1, 0, 0., 104.4, 31.57), 'animated': (2, 4, 1, 2, 1, 0., 1000002., 1000002.), 'clutter': (4, 3, 1, 2, 4, float(s.mass), 104.4, 31.57)}[s.kind]
    inert, ctr = dict(m11=0., m22=0., m33=0.), (0, 0, 0)
    if s.kind == 'clutter':
        lo, hi = s.bounds(); e = (hi - lo) / HK; ctr = (lo + hi) / 2 / HK; k = mass / 12 * 1.5
        inert = dict(m11=float(k * (e[1] ** 2 + e[2] ** 2)), m22=float(k * (e[0] ** 2 + e[2] ** 2)), m33=float(k * (e[0] ** 2 + e[1] ** 2)))
    fl = {'Layer': lay, 'Flags': 0, 'Group': 0}
    body = n.add('bhkRigidBody', **{'Shape': shape, 'Havok Filter': fl, 'World Object Info': {'Broad Phase Type': 1, 'Property': PROP0},
        'Entity Info': {'Collision Response': 1, 'Process Contact Callback Delay': 65535},
        'Rigid Body Info': {'Havok Filter': fl, 'Unknown Int 1': 0, 'Collision Response': 1, 'Process Contact Callback Delay': 65535, 'Translation': dict(x=0., y=0., z=0., w=0.), 'Rotation': dict(x=0., y=0., z=0., w=1.),
            'Linear Velocity': dict(x=0., y=0., z=0., w=0.), 'Angular Velocity': dict(x=0., y=0., z=0., w=0.),
            'Inertia Tensor': inert, 'Center': dict(vec(ctr), w=0.), 'Mass': mass, 'Linear Damping': 0.099609375, 'Angular Damping': 0.0498046875, 'Time Factor': 1., 'Gravity Factor': 1., 'Friction': .5, 'Rolling Friction Multiplier': 0., 'Restitution': .4,
            'Max Linear Velocity': vmax, 'Max Angular Velocity': amax, 'Penetration Depth': .05, 'Motion System': mot, 'Deactivator Type': dea, 'Solver Deactivation': sol, 'Quality Type': q, 'Num Shape Keys in Contact Point': 3}})
    return n.add('bhkCollisionObject', Target=root, Flags=137 if s.kind == 'animated' else 129, Body=body)


def _flow(n, sh, axis, by, per):
    """The picture on a card slides along itself and comes round again: axis 'u' or 'v', by a whole number of pictures, in per seconds. Falling snow, falling water, northern lights."""
    data = n.add('NiFloatData', Data={'Num Keys': 2, 'Interpolation': 1, 'Keys': [{'Time': 0., 'Value': 0.}, {'Time': float(per), 'Value': float(by)}]})
    it = n.add('NiFloatInterpolator', Value=-3.4028234663852886e+38, Data=data)
    return n.add('BSEffectShaderPropertyFloatController', **{'Next Controller': -1, 'Flags': 72, 'Frequency': 1., 'Phase': 0., 'Start Time': 0., 'Stop Time': float(per), 'Target': sh, 'Interpolator': it, 'Controlled Variable': {'u': 6, 'v': 8}[axis]})
def _sway(n, target, per):
    """A slow, small rock and stretch, looping. per = seconds."""
    k = [0, .22, .41, .63, .8, 1]; rx = [0, .05, -.03, .04, -.05, 0]; ry = [0, -.04, .05, .03, -.03, 0]; sc = [1, 1.05, .97, 1.04, .98, 1]
    mk = lambda v: {'Num Keys': 6, 'Interpolation': 1, 'Keys': [{'Time': a * per, 'Value': float(b)} for a, b in zip(k, v)]}
    data = n.add('NiTransformData', **{'Num Rotation Keys': 1, 'Rotation Type': 4, 'XYZ Rotations': [mk(rx), mk(ry), mk([0] * 6)], 'Translations': {'Num Keys': 0, 'Keys': []}, 'Scales': mk(sc)})
    F = -3.4028234663852886e+38
    t = n.blocks[target][1].get('Translation', {})
    it = n.add('NiTransformInterpolator', Transform={'Translation': t, 'Rotation': dict(w=F, x=F, y=F, z=F), 'Scale': F}, Data=data)
    return n.add('NiTransformController', **{'Next Controller': -1, 'Flags': 72, 'Frequency': 1., 'Phase': 0., 'Start Time': 0., 'Stop Time': float(per), 'Target': target, 'Interpolator': it})
