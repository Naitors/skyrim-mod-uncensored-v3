"""Many small textures on one large sheet, so that a mesh made of twenty materials is drawn in one go instead of twenty.

LAYOUT says where each texture lies. Meshes are fitted to it when they are written (meshlib.to_nif): every patch of a surface is moved to where it
lies whole on its texture, and only what is larger than one tile is cut along the tiles. How metal shines is on a small sheet of its own. What gives light
of its own (panes, flames, embers, glowing lines) has a sheet too, used by whatever has more than one kind of it."""
import random, sys
import numpy as np
import meshlib as M

N = 4096; SIDE = 2 * N  # a quarter of the sheet, and the sheet
# what lies in which quarter, by the size it is kept at. 1: stone, wood, metal, wax and cloth. 2: the six rooms. 3: pictures, books and carpets
BIG = {1: {1024: 'oak oakdark walnut dressed ashlar flags plaster_hall fold', 512: 'trim timber wood boards iron gold wax bone fur fleece parch leaf brick lime', 256: 'moss green starch linen red velvet honey bottle ember amber sea crystal steel copper hide wicker jet plaid coal soot ice black pearl fin quilt snowbank slab carve'},
       2: {1024: 'birch pine scorch ebony drift', 768: ' '.join(f'plaster_r{i}' for i in range(6)), 512: ' '.join(f'damask_r{i}' for i in range(6)) + ' fold_walnut fold_birch fold_pine fold_scorch fold_ebony fold_drift', (1024, 128): ' '.join(f'border_r{i}' for i in range(6))},
       3: {(1408, 704): 'hangings', 1024: 'tapestries banners column map', 832: 'rug_fire rug_book rug_song rug_map rug_arms', (1024, 512): 'spines', (448, 896): 'tapestry rug_hall ' + ' '.join(f'rug_r{i}' for i in range(6)), (1024, 256): 'border', 512: 'coins rock'},
       4: {1024: 'plaster_red ' + ' '.join(f'ceiling_r{i}' for i in range(6))}}
SHINE = {'steel': 1., 'copper': .85, 'gold': .55, 'iron': .12, 'jet': .4, 'crystal': .5, 'bottle': .35, 'ice': .4, 'pearl': .4, 'red': .3, 'amber': .3}  # how much of the room shows in it, of the most
MOST = .42, 55., 1.6  # reflection, gloss and strength of highlights, the same for a whole sheet
MASK = 1024; PAD = 16  # as much of the texture again, all round, so that nothing of its neighbours shows from afar
def _lay(L):
    out = {}; free = [(0, 0, N, N)]
    for k, w, h in L:
        W, H = w + 2 * PAD, h + 2 * PAD; at = [(y, x) for x, y, a, b in free if a >= W and b >= H]
        if not at: return None
        y, x = min(at); out['tm_' + k] = (x + PAD, y + PAD, w, h); new = []
        for a in free:  # every free rectangle is cut by the one just taken
            X, Y, A, B = a
            if x >= X + A or x + W <= X or y >= Y + B or y + H <= Y: new.append(a); continue
            if x > X: new.append((X, Y, x - X, B))
            if x + W < X + A: new.append((x + W, Y, X + A - x - W, B))
            if y > Y: new.append((X, Y, A, y - Y))
            if y + H < Y + B: new.append((X, y + H, A, Y + B - y - H))
        free = [a for i, a in enumerate(new) if not any(j != i and b[0] <= a[0] and b[1] <= a[1] and b[0] + b[2] >= a[0] + a[2] and b[1] + b[3] >= a[1] + a[3] and (b != a or j < i) for j, b in enumerate(new))]
    return out
def _pack():
    "Largest first, each in the lowest place it fits; in several orders, until all of them fit."
    out = {}
    for n, by in BIG.items():
        L = [(k, *((s, s) if isinstance(s, int) else s)) for s, names in by.items() for k in names.split()]; r = random.Random(4)
        for t in range(400):
            o = sorted(L, key=lambda q: ((-q[2], -q[1], q[0]) if t == 0 else (-q[1] * q[2] * (1 + (r.random() - .5) * .8 * (t > 1)), q[0]))); q = _lay(o)
            if q: break
        else: raise SystemExit(f'sheet {n} is too full')
        out.update({k: (n, *v) for k, v in q.items()})
    return out
LAYOUT = {k: (n, x + N * ((n - 1) % 2), y + N * ((n - 1) // 2), w, h) for k, (n, x, y, w, h) in _pack().items()}
LIGHTS = {'tm_' + k: (0, x + 8, y + 8, w, h) for k, x, y, w, h in (('wonder', 0, 0, 1024, 512), ('quarry', 0, 528, 512, 512), ('stained', 528, 528, 512, 512), ('floorlight', 0, 1056, 512, 64), ('emberglow', 1056, 528, 256, 256), ('flame', 1056, 800, 128, 256), ('ghostflame', 1200, 800, 128, 256), ('glow', 1344, 528, 128, 128), ('ghostglow', 1344, 672, 128, 128))}; FX = 2048
# The twelve paintings (tools/paintings/sheet.py makes them, tools/annex_paintings_props.py hangs them) get what the rest leaves over in all four quarters: the
# canvases, all at one size and lying on their side where that fits better; then the parts of a canvas that differ once it has changed; then the brass plates and
# the ornament on the frames. In pixels of the canvas as it hangs, and even ones: a place on so large a sheet is kept no finer than two of them
CANVAS = 912, 670; UPRIGHT = {'aurora', 'constellations', 'emptythrone', 'ownchoice', 'stag', 'winterforest'}; EDGE = 8  # how much of its own color goes round each
PAINTINGS = ('castle', 'iceship', 'longtable', 'stag', 'winterforest', 'aurora', 'constellations', 'emptythrone', 'frozensea', 'northmap', 'ownchoice', 'stormsea')
PATCH = {('castle', 1): [(290, 96, 614, 292), (366, 388, 274, 152)], ('castle', 2): [(284, 26, 620, 362), (298, 388, 550, 252)], ('castle', 3): [(282, 0, 630, 394), (296, 394, 616, 250)],
         ('longtable', 1): [(202, 82, 390, 448)], ('winterforest', 1): [(384, 480, 234, 74)]}
SMALL = 512, 64; BANDS = 'gilt', 'oakleaf', 'lacquer'
def size(name): return CANVAS[::-1] if name in UPRIGHT else CANVAS
def _hang():
    L = [(f'pic_{n}', *size(n)) for n in PAINTINGS] + sorted(((f'pic_{n}_{v}{"ab"[i]}', *r[2:]) for (n, v), R in PATCH.items() for i, r in enumerate(R)), key=lambda q: -q[1] * q[2]) + [(k, *SMALL) for k in (*BANDS, *(f'plate_{n}' for n in PAINTINGS))]
    def cut(free, x, y, W, H):
        new = []
        for a in free:
            X, Y, A, B = a
            if x >= X + A or x + W <= X or y >= Y + B or y + H <= Y: new.append(a); continue
            new += [q for q in ((X, Y, x - X, B), (x + W, Y, X + A - x - W, B), (X, Y, A, y - Y), (X, y + H, A, Y + B - y - H)) if q[2] > 0 and q[3] > 0]
        return [a for i, a in enumerate(new) if not any(j != i and b[0] <= a[0] and b[1] <= a[1] and b[0] + b[2] >= a[0] + a[2] and b[1] + b[3] >= a[1] + a[3] and (b != a or j < i) for j, b in enumerate(new))]
    free = [(N * (q % 2), N * (q // 2), N, N) for q in range(4)]
    for _, x, y, w, h in LAYOUT.values(): free = cut(free, x - PAD, y - PAD, w + 2 * PAD, h + 2 * PAD)
    for k, w, h in L:
        fits = [(min(A - a, B - b), max(A - a, B - b), X, Y, lies, a, b) for lies, (a, b) in enumerate(((w + 2 * EDGE, h + 2 * EDGE), (h + 2 * EDGE, w + 2 * EDGE))) for X, Y, A, B in free if A >= a and B >= b]
        if not fits: raise SystemExit(f'no room left on the sheet for {k}')
        *_, x, y, lies, a, b = min(fits); free = cut(free, x, y, a, b); LAYOUT['tm_' + k] = (1 + x // N + 2 * (y // N), x + EDGE, y + EDGE, a - 2 * EDGE, b - 2 * EDGE)
        if lies: LYING.add('tm_' + k)
LYING = set(); HUNG = set(LAYOUT); _hang(); HUNG = set(LAYOUT) - HUNG
M.MATS.update({k[3:]: (k, 1, *((0, 0) if k[3:6] == 'pic' else (60, .5) if k[3:8] == 'plate' else (60, .8))) for k in HUNG}); M.NORMAL.update({k: 'tm_pic' for k in HUNG if k[3:6] == 'pic'})  # varnish that shone would slide over the picture with every move of his head
def place(stem, U):
    "Where on its small texture a point of the picture is (0 to 1, from its upper left): the other way round for those that lie on their side."
    U = np.asarray(U, float); return np.stack([1 - U[..., 1], U[..., 0]], -1) if stem in LYING else U
LAID = {*BANDS, 'ashlar', 'flags', 'plaster', 'damask', 'border', 'brick', 'lime', 'boards', 'trim', 'carve'}
GRAIN = {'oak', 'oakdark', 'walnut', 'birch', 'pine', 'scorch', 'ebony', 'drift'}  # along the grain wood can be stretched further than across it
PLAIN = {f'tm_{k}' for k in 'iron gold wax red velvet bottle amber crystal steel copper jet ice black pearl fin char soot'.split()}  # nobody can tell when these are stretched, so they are never cut
TURNED = {f'tm_{k}v': f'tm_{k}' for k in 'oak oakdark walnut birch pine scorch ebony drift'.split()}  # the same wood, standing up


# ---------------------------------------------------------------- fitting a mesh to them
def _cut(A, ax, k):
    "Triangles A (n, 3 corners, numbers), each cut where column ax is k (one k each)."
    s = A[:, :, ax] - k[:, None]; s[np.abs(s) < 1e-5] = 0; up, dn = s > 0, s < 0; out = [A[~(up.any(1) & dn.any(1))]]; m = up.any(1) & dn.any(1); A, s = A[m], s[m]
    if not len(A): return out[0]
    # turn each so that the corner alone on its side comes first
    up, dn = s > 0, s < 0; alone = np.where((up.sum(1) == 1)[:, None], up, dn); flat = (s == 0).any(1); alone = np.where(flat[:, None], s == 0, alone); r = alone.argmax(1); ix = (np.arange(3)[None] + r[:, None]) % 3; A = np.take_along_axis(A, ix[:, :, None], 1); s = np.take_along_axis(s, ix, 1)
    a, b, c = A[:, 0], A[:, 1], A[:, 2]
    def mid(p, q, i, j): t = (s[:, i] / (s[:, i] - s[:, j]))[:, None]; return p + t * (q - p)
    with np.errstate(divide='ignore', invalid='ignore'): ab, ac, bc = mid(a, b, 0, 1), mid(a, c, 0, 2), mid(b, c, 1, 2)
    f = flat; t = lambda *q: np.stack(q, 1)
    return np.concatenate(out + [t(a[f], b[f], bc[f]), t(a[f], bc[f], c[f]), t(a[~f], ab[~f], ac[~f]), t(ab[~f], b[~f], c[~f]), t(ab[~f], c[~f], ac[~f])])
def _patches(P, U):
    "Which patch of the surface each triangle belongs to: those that share an edge and its place on the texture."
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    k = np.round(np.concatenate([P, U], 2).reshape(-1, 5) * [64, 64, 64, 512, 512]).astype(np.int64); _, v = np.unique(k, axis=0, return_inverse=True); v = v.reshape(-1, 3); n = v.max() + 1
    i = np.concatenate([v[:, 0], v[:, 1]]); j = np.concatenate([v[:, 1], v[:, 2]]); _, c = connected_components(coo_matrix((np.ones(len(i), np.int8), (i, j)), (n, n)), False); return c[v[:, 0]]
def fit(stem, P, N_, U, C):
    "-> (what it is on, corners, normals, places on the sheet from -1 to 1, shade)"
    if stem in TURNED: stem = TURNED[stem]; U = U[:, :, ::-1]
    n, x, y, w, h = LAYOUT.get(stem) or LIGHTS[stem]; size = SIDE if n else FX; g = _patches(P, U); lo = np.full((g.max() + 1, 2), 1e9); hi = -lo; U = U.copy()
    for k in range(3): np.minimum.at(lo, g, U[:, k]); np.maximum.at(hi, g, U[:, k])
    if stem[3:].split('_')[0] in LAID: base = np.floor(lo + 1e-4)  # joints and patterns run on from one piece of wall to the next: nothing is moved, only cut
    else:
        ext = hi - lo; most = 1e9 if stem in PLAIN else np.array([2.6, 1.35]) if stem[3:] in GRAIN else 1.35; tiles = np.where(ext > 1, np.where(ext > 12, 1, np.ceil(ext / most - 1e-6)), ext)  # stretched a little if that saves a cut; a picture laid on by mistake a hundred times is laid on once
        k = tiles * .9995 / np.maximum(ext, 1e-9); k = np.where(ext > 1, k, 1.); U = (U - lo[g][:, None]) * k[g][:, None] + np.where(k != 1, 0, lo)[g][:, None]; lo = np.where(k != 1, 0, lo); hi = lo + ext * k
        base = np.floor(lo + 1e-4); over = (hi - base) > 1.0001; fits = (hi - lo) <= 1.  # a patch that crosses a tile's edge but would fit on one is moved
        base = np.where(over & fits, lo, base)
    U -= base[g][:, None]; A = np.concatenate([P, N_, U, C[..., None] if C.ndim == 2 else C], 2)
    for ax in (6, 7):
        done = []
        while len(A):
            a, b = A[:, :, ax].min(1), A[:, :, ax].max(1); k = np.floor(a + 1e-4) + 1; m = b > k + 1e-4; done.append(A[~m])
            if not m.any(): break
            A = _cut(A[m], ax, k[m])
        A = np.concatenate(done)
    f = np.floor(A[:, :, 6:8].mean(1) + 1e-6)[:, None]; q = np.clip(A[:, :, 6:8] - f, 0, 1); uv = (q * [w, h] + [x, y]) / size * 2 - 1
    l = np.linalg.norm(A[:, :, 3:6], axis=2, keepdims=True); return 'sheet' if n else 'lightsheet', A[:, :, :3], A[:, :, 3:6] / np.maximum(l, 1e-9), uv, A[:, :, 8:]


# ---------------------------------------------------------------- the sheets themselves
def build(out):
    from PIL import Image
    from textures import save, dds
    import textures
    from paintings import sheet; sheet.build(out)
    N_ = SIDE; C, H = np.full((N_, N_, 3), 90, np.uint8), np.zeros((N_, N_, 4), np.uint8); H[:] = (128, 128, 255, 0); K = np.zeros((MASK, MASK, 4), np.uint8); K[..., 3] = 255; e = N_ // MASK; p = PAD
    def lay(im, w, h, p):  # each channel by itself: resized together, the shine would be mixed into the relief
        im = im if im.size == (w, h) else Image.merge(im.mode, [c.resize((w, h), Image.LANCZOS) for c in im.split()]); return np.pad(np.asarray(im), ((p, p), (p, p), (0, 0)), how)
    for stem, (_, x, y, w, h) in LAYOUT.items():
        p, how = (PAD, 'wrap') if stem not in HUNG else (EDGE, 'wrap' if stem[3:] in BANDS else 'edge')
        box = slice(y - p, y + h + p), slice(x - p, x + w + p); C[box] = lay(Image.open(f'{out}/png/{stem}.png').convert('RGB'), w, h, p)
        gl, sp = next(v[2:] for v in M.MATS.values() if v[0] == stem); q = np.asarray(Image.open(f'{out}/textures/tallowmound/{M.NORMAL.get(stem, stem)}_n.dds').convert('RGBA')).astype(float); q[..., 3] *= min(1, sp / MOST[2])
        H[box] = lay(Image.fromarray(q.astype(np.uint8), 'RGBA'), w, h, p); K[(y - p) // e:(y + h + p) // e, (x - p) // e:(x + w + p) // e, :3] = round(255 * SHINE.get(stem[3:], 0))
    T = f'{out}/textures/tallowmound/tm_sheet'; Image.fromarray(C).save(f'{out}/png/tm_sheet.png'); dds(T + '.dds', np.dstack([C, np.full((N_, N_), 255, np.uint8)]), 'BC1'); g = H[..., :3].copy(); g[..., 1] = 255 - g[..., 1]; Image.fromarray(g).save(f'{out}/png/tm_sheet_n.png'); dds(T + '_n.dds', H, 'BC3')
    Image.fromarray(K[..., :3]).save(f'{out}/png/tm_sheet_m.png'); dds(T + '_m.dds', K, 'BC1')
    L = np.zeros((FX, FX, 4), np.uint8); L[..., 3] = 255; how = 'wrap'
    for stem, (_, x, y, w, h) in LIGHTS.items(): L[y - 8:y + h + 8, x - 8:x + w + 8, :3] = lay(Image.open(f'{out}/png/{stem}.png').convert('RGB'), w, h, 8)
    Image.fromarray(L[..., :3]).save(f'{out}/png/tm_lightsheet.png'); dds(f'{out}/textures/tallowmound/tm_lightsheet.dds', L, 'BC1')
    print(f'{len(LAYOUT)} textures on one sheet, {len(LIGHTS)} lights on another')
if __name__ == '__main__': build(sys.argv[2] if len(sys.argv) > 2 else 'build')
