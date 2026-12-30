"""Dyes an outfit from another mod in the colors of the house its wearer belongs to. For the gaming PC, for that PC only: what it makes
goes into a mod folder of its own, "Tallowmound - local dyes", and never into this repository, the package or anybody else's folder.

  python tools/dye.py see [NAME...]                 what would be dyed, how much of it is cloth, and who else in the game wears it. Changes nothing
  python tools/dye.py make [NAME...] [--for her | everyone]    make the dyed copies
  python tools/dye.py on                            after the install: switch them on in the profile "Tallowmound", and in no other
  python tools/dye.py undo                          take out what this made, and nothing else

NAME: whoever has an outfit with "dye": true or "hem": "frost" in data/wardrobe.json; without a name, all of them. An outfit has to be confirmed first
(tools/wardrobe.py fix --write). Options: --mo2 FOLDER  --profile NAME (the one to read)  --backup FOLDER (default: ~/Tallowmound-backup)

TWO WAYS, and why there are two.
  everyone: the dyed pictures lie in our folder under the very names they have in their own mod, and Mod Organizer lets ours win. Nothing but
            pictures, so nothing can go wrong with it, but whoever else wears that outfit changes color too, the player included.
  her:      the dyed pictures get names of their own, and a small plugin, "Tallowmound - local dyes.esp", holds a second copy of each piece that
            wears them, on the outfit mod's own meshes. Everybody else keeps the old color. The price is one more plugin on that PC. Our own
            plugin gets no new master by it: the outfit is looked up by name while the game runs, as all of them are, and if the local
            plugin is ever gone, she puts her own clothes on.
Without --for it takes the simplest way that touches nobody: "everyone" if no other plugin hands the pieces to anybody, else "her".

HOW IT DYES. Light and dark stay, and with them every thread and fold; hue and strength move to the colors in data/house.json. Then it ages:
a little darker, a little paler, and worn unevenly at the open edges of the garment, which it finds on the mesh. What mirrors (metal),
leather and skin stay as they are, as far as that can be told by their color. Format, size, transparency and the smaller copies inside the
file stay what they were. In the older formats (BC1 to BC3) only the two colors of each little block are changed, so nothing is
squeezed a second time.

FROST ON A HEM. An outfit with "hem": "frost" gets rime from its lower edge up, about a hand and a half, uneven and matte: the shine is taken
off it in the pictures that say what shines. Only where "allowed": true stands with it, because somebody has read on the mod's page that
its author lets people change it for themselves. false: neither frost nor dye, ever. Missing or null: nobody has looked yet, so no frost."""
import argparse, datetime, hashlib, json, os, re, shutil, struct, sys
import numpy as np
from PIL import Image, ImageDraw
import look as K, pc as PC, wardrobe as W
from safety import frost_allowed, no_copies
T = PC.T; NAME = PC.LOCAL; LIST = PC.LIST; ESP = NAME + '.esp'; OWN = 'tallowmound_local'; R = 512   # R: how fine the plan of a picture is, whatever its size
sha = lambda b: hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- the picture files
class Dds:
    "A picture file, taken apart and put together again without touching anything but the colours."
    def __init__(s, b):
        if b[:4] != b'DDS ' or len(b) < 128: raise ValueError('not a DDS picture')
        s.b = b; s.H, s.W = struct.unpack_from('<II', b, 12); s.mips = max(1, struct.unpack_from('<I', b, 28)[0]); fl, cc, bits, *mask = struct.unpack_from('<I4s5I', b, 80); caps2, = struct.unpack_from('<I', b, 112); s.at = 128; s.order = None
        if caps2 & 0x200200: raise ValueError('a cube or a volume, not a flat picture')
        if fl & 4 and cc == b'DX10':
            dx, dim, misc, n = struct.unpack_from('<4I', b, 128); s.at = 148
            if n > 1 or misc & 4: raise ValueError('several pictures in one')
            s.kind = 1 if dx in (70, 71, 72) else 2 if dx in (73, 74, 75) else 3 if dx in (76, 77, 78) else 7 if dx in (97, 98, 99) else 32 if dx in (27, 28, 29, 87, 88, 90, 91, 93) else 0
            if s.kind == 32: s.order = (0, 1, 2) if dx in (27, 28, 29) else (2, 1, 0)
        elif fl & 4: s.kind = {b'DXT1': 1, b'DXT2': 2, b'DXT3': 2, b'DXT4': 3, b'DXT5': 3}.get(cc, 0)
        elif fl & 0x40 and bits in (24, 32) and set(mask[:3]) == {0xFF, 0xFF00, 0xFF0000}: s.kind = bits; s.order = tuple({0xFF: 0, 0xFF00: 1, 0xFF0000: 2}[m] for m in mask[:3])
        else: s.kind = 0
        if not s.kind: raise ValueError(f'a format this does not know ({cc!r}, {bits} bits)')
        s.levels = []; o = s.at
        for k in range(s.mips):
            w, h = max(1, s.W >> k), max(1, s.H >> k); n = (w * s.kind // 8) * h if s.kind > 7 else -(-w // 4) * -(-h // 4) * (8 if s.kind == 1 else 16)
            if o + n > len(b): raise ValueError('the file is cut short')
            s.levels.append((w, h, o, n)); o += n
        s.tail = b[o:]; s.name = {1: 'BC1', 2: 'BC2', 3: 'BC3', 7: 'BC7', 24: '24 bits', 32: '32 bits'}[s.kind]
    def data(s, k): w, h, o, n = s.levels[k]; return s.b[o:o + n]
    def rgba(s, k=0):
        "One of the sizes inside, as numbers from 0 to 255. Blocks are given whole, so small ones come a little larger than they are."
        w, h, o, n = s.levels[k]; d = s.data(k)
        if s.kind > 7:
            a = np.frombuffer(d, np.uint8).reshape(h, w, s.kind // 8); return np.dstack([a[..., list(s.order)], a[..., 3] if s.kind == 32 else np.full((h, w), 255, np.uint8)])
        import io
        w, h = -(-w // 4) * 4, -(-h // 4) * 4; x = s.b[128:148] if s.at == 148 else b''; return np.asarray(Image.open(io.BytesIO(s.b[:12] + struct.pack('<II', h, w) + s.b[20:28] + struct.pack('<I', 1) + s.b[32:128] + x + d)).convert('RGBA'))
    def recolour(s, f):
        """The same file with other colours. f(colours 0 to 1 [rows, columns, n, 3], rows 0 to 1, columns 0 to 1) -> colours. Everything that isn't
        colour is carried over byte for byte, except the transparency of BC7, which shares its bits with the colours and moves by a step or two."""
        out = [s.b[:s.at]]
        for k, (w, h, _, n) in enumerate(s.levels):
            d = np.frombuffer(s.data(k), np.uint8).copy()
            if s.kind > 7:
                a = d.reshape(h, w, s.kind // 8)
                for y in range(0, h, 256): q = a[y:y + 256]; q[..., list(s.order)] = to8(f(q[..., list(s.order)][:, :, None] / np.float32(255), (np.arange(y, y + len(q)) + .5) / h, (np.arange(w) + .5) / w)[:, :, 0])
                out.append(a.tobytes()); continue
            bw, bh = -(-w // 4), -(-h // 4); ys, xs = (np.arange(bh) + .5) / bh, (np.arange(bw) + .5) / bw
            if s.kind == 7:
                import etcpak
                a = s.rgba(k).copy(); old = a.copy()
                for y in range(0, bh * 4, 256): q = a[y:y + 256]; q[..., :3] = to8(f(q[:, :, None, :3] / np.float32(255), (np.arange(y, y + len(q)) + .5) / (bh * 4), (np.arange(bw * 4) + .5) / (bw * 4))[:, :, 0])
                p = etcpak.BC7CompressBlockParams()
                if a[..., 3].min() < 255: p.m_weights = [128, 64, 16, 255]
                new = np.frombuffer(etcpak.compress_bc7(a.tobytes(), bw * 4, bh * 4, p), np.uint8).reshape(-1, 16).copy(); same = (abs(a.astype(np.int16) - old).max(-1).reshape(bh, 4, bw, 4).max((1, 3)) == 0).ravel(); new[same] = d.reshape(-1, 16)[same]; out.append(new.tobytes()); continue
            B = d.reshape(bh, bw, -1); C = B[..., -8:]; c = C[..., :4].copy().view('<u2'); x = C[..., 4:].copy().view('<u4')[..., 0]; four = c[..., 0] > c[..., 1]
            g = c.astype(np.int32); rgb = np.stack([(g >> 11) / np.float32(31), (g >> 5 & 63) / np.float32(63), (g & 31) / np.float32(31)], -1).astype(np.float32); q = np.clip(f(rgb, ys, xs), 0, 1); e = ((q[..., 0] * 31 + .5).astype(np.uint16) << 11) | ((q[..., 1] * 63 + .5).astype(np.uint16) << 5) | (q[..., 2] * 31 + .5).astype(np.uint16)
            if s.kind == 1:   # which of the two is the larger says how the block is read, so that has to stay
                turn = np.where(four, e[..., 0] < e[..., 1], e[..., 0] > e[..., 1]); x = np.where(turn, np.where(four, x ^ np.uint32(0x55555555), x ^ (~(x >> np.uint32(1)) & np.uint32(0x55555555))), x); e = np.where(turn[..., None], e[..., ::-1], e); x = np.where(four & (e[..., 0] == e[..., 1]), np.uint32(0), x)
            C[..., :4] = e.astype('<u2').view(np.uint8).reshape(bh, bw, 4); C[..., 4:] = x.astype('<u4')[..., None].view(np.uint8).reshape(bh, bw, 4); out.append(B.tobytes())
        r = b''.join(out) + s.tail; assert len(r) == len(s.b); return r
    def dim(s, f):
        """The same file with less in its transparency, which in a picture of the relief is how much each spot shines. f(rows 0 to 1, columns 0 to 1) -> how much stays. None if there is nothing of the kind in it."""
        if s.kind not in (3, 7, 32): return None
        out = [s.b[:s.at]]
        for k, (w, h, _, n) in enumerate(s.levels):
            d = np.frombuffer(s.data(k), np.uint8).copy(); bw, bh = (w, h) if s.kind == 32 else (-(-w // 4), -(-h // 4)); m = f((np.arange(bh) + .5) / bh, (np.arange(bw) + .5) / bw)
            if s.kind == 32: a = d.reshape(h, w, 4); a[..., 3] = np.round(a[..., 3] * m); out.append(a.tobytes()); continue
            if s.kind == 3:   # the two ends of each block; which of them is the larger says how it is read, so where they meet all of it is the first
                a = d.reshape(bh, bw, 16); was = a[..., 0] > a[..., 1]; a[..., :2] = np.round(a[..., :2] * m[..., None]); a[..., 2:8][was & (a[..., 0] <= a[..., 1])] = 0; out.append(a.tobytes()); continue
            import etcpak
            a = s.rgba(k).copy(); a[..., 3] = np.round(a[..., 3] * np.repeat(np.repeat(m, 4, 0), 4, 1)); p = etcpak.BC7CompressBlockParams(); p.m_weights = [128, 128, 128, 255]; new = np.frombuffer(etcpak.compress_bc7(a.tobytes(), bw * 4, bh * 4, p), np.uint8).reshape(-1, 16).copy(); same = (m > .995).ravel(); new[same] = d.reshape(-1, 16)[same]; out.append(new.tobytes())
        r = b''.join(out) + s.tail; assert len(r) == len(s.b); return r
def to8(c): return (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)


# ---------------------------------------------------------------- colour
_M = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]], np.float32) / np.array([[.9505], [1], [1.089]], np.float32); _I = np.linalg.inv(_M).astype(np.float32)
def lab(c): c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92) @ _M.T; f = np.where(c > .008856, np.cbrt(c), 7.787 * c + 16 / 116); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1).astype(np.float32)
def unlab(L): y = (L[..., 0] + 16) / 116; f = np.stack([y + L[..., 1] / 500, y, y - L[..., 2] / 200], -1); c = np.where(f > .2069, f ** 3, (f - 16 / 116) / 7.787) @ _I.T; return np.where(c > .0031308, 1.055 * np.clip(c, 1e-6, None) ** (1 / 2.4) - .055, c * 12.92).astype(np.float32)
step = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
def soft(m, k=5): from scipy.ndimage import uniform_filter; return uniform_filter(m, k, mode='wrap')
def noise(name, h, w):
    "Clouds, the same every time for the same picture."
    r = np.random.default_rng(int(sha(name.encode())[:12], 16)); out = np.zeros((h, w), np.float32)
    for n, a in ((6, .5), (17, .3), (45, .2)): g = r.random((n, n)).astype(np.float32); out += a * np.asarray(Image.fromarray(np.pad(g, 1, 'wrap')).resize((w, h), Image.BICUBIC, box=(1, 1, n + 1, n + 1)))
    return np.clip(out, 0, 1)
def lay_out(uses, h, w):
    """Where in the picture there is anything of hers at all, and how near each spot is to an open edge of the garment: that is where clothes wear out."""
    on = Image.new('L', (w, h)); hem = Image.new('F', (w, h)); a, b = ImageDraw.Draw(on), ImageDraw.Draw(hem)
    for q in uses:
        E = PC.edges(q['V'], q['F'])
        if E: from scipy.spatial import cKDTree; d = cKDTree(np.concatenate(E)).query(q['V'])[0]
        else: d = np.full(len(q['V']), 99.)
        u = np.clip(1 - d / 9, 0, 1) ** 1.5; t = q['UV'][q['F']]; t = (t - np.floor(t.min(1, keepdims=True))) * (w, h)
        for p, v in zip(t, u[q['F']].mean(1)): p = [tuple(x) for x in p.tolist()]; a.polygon(p, fill=255, outline=255); b.polygon(p, fill=float(v), outline=float(v))
    return np.asarray(on) > 0, soft(np.asarray(hem, np.float32), 7)


def plan(name, top, uses, palette, body, skin=None, mirror=None):
    """What to do where, for one picture. top: a small copy of it. palette: the house's colours, the main one first. body: it is on the dress itself.
    -> (numbers for every spot, what was found on the used part of it)"""
    h, w = top.shape[:2]; L = lab(top[..., :3] / np.float32(255)); on, hem = lay_out(uses, h, w); on = on & (top[..., 3] > 60) if (on & (top[..., 3] > 60)).any() else on; on = on if on.any() else np.ones((h, w), bool)
    c = np.hypot(L[..., 1], L[..., 2]); hue = np.degrees(np.arctan2(L[..., 2], L[..., 1])); band = lambda x, a, b, s: step(x, a - s, a) * (1 - step(x, b, b + s))
    keep = dict(leather=band(hue, 42, 78, 8) * band(c, 15, 45, 4) * band(L[..., 0], 12, 48, 5)); keep['skin'] = 1 - step(np.linalg.norm((L - lab(np.float32(skin))) * (.4, 1, 1), axis=-1), 4.5, 8.5) if skin is not None else band(hue, 45, 68, 6) * band(c, 16, 36, 3) * band(L[..., 0], 58, 80, 5)
    keep['metal'] = step(np.asarray(Image.fromarray(mirror).resize((w, h)), np.float32) / 255, .35, .7) if mirror is not None else np.zeros((h, w), np.float32)
    found = {k: float(m[on].mean()) for k, m in keep.items()}; whole = [k for k, v in found.items() if body and v > .5]   # what covers more than half of a dress is what the dress is made of, whatever it looks like
    stay = soft(np.clip(np.max([m for k, m in keep.items() if k not in whole] or [np.zeros((h, w), np.float32)], 0), 0, 1), 3); stay = step(stay, .4, .85); found['cloth'] = float(1 - stay[on].mean()); P = L[on & (stay < .3)]
    if len(P) < 30 or found['cloth'] < .2: return None, found
    P = P[:: max(1, len(P) // 20000)]; A, B = P[np.argsort(P[:, 0])[[len(P) // 10, len(P) * 9 // 10]]]   # two colours in it? then the main one takes the house's first colour, the other its second
    for _ in range(12):
        m = np.linalg.norm(P - A, axis=1) <= np.linalg.norm(P - B, axis=1)
        if not m.any() or m.all(): break
        A, B = P[m].mean(0), P[~m].mean(0)
    m = np.linalg.norm(P - A, axis=1) <= np.linalg.norm(P - B, axis=1); G = [P[m].mean(0), P[~m].mean(0)] if m.any() and not m.all() else [P.mean(0)]; n = [m.sum(), (~m).sum()]
    if len(G) == 2 and (np.linalg.norm((G[0] - G[1]) * (.6, 1, 1)) < 14 or min(n) < .12 * len(P) or len(palette) < 2): G = [P.mean(0)]
    elif len(G) == 2 and n[1] > n[0]: G.reverse()
    D = np.stack([((L - g) ** 2).sum(-1) for g in G], -1); D = np.exp(-(D - D.min(-1, keepdims=True)) / 200.); D = np.stack([soft(D[..., i], 3) for i in range(len(G))], -1); D /= D.sum(-1, keepdims=True); to = lab(np.float32(palette) / 255)[:len(G)]
    age = np.array([np.clip((g[0] + t[0]) / 2 / max(g[0], 1.), .80, .93) for g, t in zip(G, to)]); cloud = noise(name, h, w); s = .92 * (1 - stay); worn = np.clip(hem * (.35 + 1.3 * cloud), 0, 1) * (1 - stay); mix = lambda V: D @ np.asarray(V, np.float32)
    dark = (1 - (1 - mix(age)) * (1 - stay)) * (1 - .10 * (cloud - .5) * (1 - stay)) * (1 - .24 * worn); fade = .88 - .30 * worn
    return np.dstack([s, mix(to[:, 1]), mix(to[:, 2]), mix(np.array(G)[:, 1]), mix(np.array(G)[:, 2]), mix(to[:, 0]), dark, fade]).astype(np.float32), dict(found, hers=whole)
def look_at(M, ys, xs):
    "The plan at these rows and columns, in between where need be."
    def cut(n, t): p = np.clip(np.asarray(t, np.float32) * n - .5, 0, n - 1); i = p.astype(int); return i, np.minimum(i + 1, n - 1), (p - i).astype(np.float32)
    a, b, u = cut(M.shape[0], ys); V = M[a] * (1 - u)[:, None, None] + M[b] * u[:, None, None]; a, b, u = cut(M.shape[1], xs); return V[:, a] * (1 - u)[None, :, None] + V[:, b] * u[None, :, None]
def dyer(M):
    def f(c, ys, xs):
        s, ta, tb, ca, cb, tl, dark, fade = np.moveaxis(look_at(M, ys, xs), -1, 0)[:, :, :, None]; L = lab(c); l = L[..., 0] * dark; k = np.clip(np.sqrt(np.maximum(l, 0) / np.maximum(tl, 1)), .35, 1.25)
        return unlab(np.stack([l, (1 - s) * L[..., 1] + s * (ta * k + .3 * (L[..., 1] - ca)) * fade, (1 - s) * L[..., 2] + s * (tb * k + .3 * (L[..., 2] - cb)) * fade], -1))
    return f


# ---------------------------------------------------------------- frost on the hem
FROST = 19.   # how far up it goes, in the game's units: a hand and a half
def hem_of(S):
    "Where the lower edge of her dress is, all round her: a function from places to the height above it. S: every shape of the dress itself."
    V = np.concatenate([q['V'] for q in S]); low = V[:, 2].min(); n = 24; at = lambda V: np.degrees(np.arctan2(V[:, 0], V[:, 1] + 3)) % 360 * n / 360; k = at(V).astype(int) % n; z = np.array([V[k == i, 2].min() if (k == i).any() else np.nan for i in range(n)]); z = np.where(np.isfinite(z), z, low); z = np.minimum(z, low + 14)   # a train or a dip, but no slit
    z = (np.roll(z, 1) + 2 * z + np.roll(z, -1)) / 4; return lambda V: V[:, 2] - np.interp((at(V) - .5) % n, np.arange(n + 1), np.r_[z, z[0]])
def rime(name, uses, above, h, w):
    """How much frost each spot of a picture gets, 0 to 1. -> (that, or None if it would show somewhere else as well; how much of the hem that is)"""
    low = np.full((h, w), np.inf, np.float32); high = Image.new('L', (w, h)); d = ImageDraw.Draw(high)
    for q in uses:
        z = above(q['V']); t = q['UV'][q['F']]; t = (t - np.floor(t.min(1, keepdims=True) + 1e-6)) * (w, h); Z = z[q['F']]
        for p, zz in zip(t, Z):
            if zz.min() > FROST * 1.2: d.polygon([tuple(x) for x in p.tolist()], fill=255, outline=255); continue
            x0, y0 = np.floor(p.min(0)).astype(int); x1, y1 = np.ceil(p.max(0)).astype(int) + 1; x1, y1 = min(x1, x0 + w), min(y1, y0 + h); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); e = p[1] - p[0]; g = p[2] - p[0]; D = e[0] * g[1] - e[1] * g[0]
            if abs(D) < 1e-6: continue
            a = ((X - p[0, 0]) * g[1] - (Y - p[0, 1]) * g[0]) / D; b = ((Y - p[0, 1]) * e[0] - (X - p[0, 0]) * e[1]) / D; m = (a > -.02) & (b > -.02) & (a + b < 1.02); i, j = (Y[m] - .5).astype(int) % h, (X[m] - .5).astype(int) % w; np.minimum.at(low, (i, j), (zz[0] + a[m] * (zz[1] - zz[0]) + b[m] * (zz[2] - zz[0])).astype(np.float32))
    from scipy.ndimage import distance_transform_edt
    c, grain = noise(name + ' rime', h, w), np.random.default_rng(7).random((h, w)).astype(np.float32); here = np.isfinite(low) & (low < FROST * 1.2)
    if not here.any(): return None, 0.
    twice = float((here & (np.asarray(high) > 0) & (low < FROST * .8)).sum() / max((here & (low < FROST * .8)).sum(), 1))
    if twice > .15: return None, twice
    far, at = distance_transform_edt(~here, return_indices=True); z = np.where(here, low, np.where((far < 5) & (np.asarray(high) == 0), low[tuple(at)], np.inf)); s = np.clip(1 - np.maximum(z, 0) / (FROST * (.45 + 1.1 * c)), 0, 1); s = s * s * (3 - 2 * s); return np.where(np.asarray(high) > 0, 0, np.clip(s * (.78 + .3 * soft(grain, 3)), 0, .9)).astype(np.float32), twice
def cut_to(A, ys, xs): return look_at(A[..., None], ys, xs)[..., 0]
def froster(A):
    "Rime: pale, a little blue, and dull. The threads under it still show, faintly."
    def f(c, ys, xs): a = cut_to(A, ys, xs)[:, :, None, None]; L = lab(c); return unlab(L * (1 - a) + np.stack([np.clip(76 + .18 * (L[..., 0] - 50), 60, 84), np.full(L.shape[:2] + L.shape[2:3], -1.5, np.float32), np.full(L.shape[:2] + L.shape[2:3], -4.5, np.float32)], -1) * a)
    return f
def frost(L, j, say):
    "On top of the dye, if there is one. Every picture of the dress that reaches the hem, and the pictures that make it shine there."
    S = [q for d in j['pics'].values() for q in d['uses'] if 32 in q['slot']]; done = 0
    if not S: say('   no cloth of a dress to put frost on'); return
    above = hem_of(S)
    for t, d in sorted(j['pics'].items()):
        if d.get('shine') or not any(above(q['V']).min() < FROST and 32 in q['slot'] for q in d['uses']): continue
        b = d['new'] or L.p.read(t)
        if not b: continue
        try:
            f = Dds(b); k = next((k for k, (w, h, *_ ) in enumerate(f.levels) if max(w, h) <= 2 * R), len(f.levels) - 1); w, h = f.levels[k][:2]; A, twice = rime(t, d['uses'], above, max(h, 4), max(w, 4))
            if A is None: say(f'   {t}: ' + (f'the piece of it at the hem is worn higher up as well ({twice:.0%} of it), so the frost would show there too. Left alone' if twice else 'nothing of it at the hem')); continue
            new = f.recolour(froster(A))
        except (ValueError, NotImplementedError, OSError) as e: say(f'   {t}: {e}. No frost'); continue
        d['src'] = sha(L.p.read(t)); d['new'] = new; done += 1; dull = []
        for q in d['uses']:
            X = q['tex'] + [''] * 8
            for i, x in ((1, X[1]), (5, X[5] if X[4] else ''), (7, X[7])):
                if not x or x in j['pics'] or x.endswith('_msn.dds'): continue
                o = L.p.read(x)
                if not o: continue
                try: g = Dds(o); n = g.dim(lambda ys, xs: 1 - cut_to(A, ys, xs)) if i == 1 else g.recolour(lambda c, ys, xs: c * (1 - cut_to(A, ys, xs)[:, :, None, None]))
                except (ValueError, NotImplementedError, OSError): continue
                if n: dull.append((x, dict(uses=d['uses'], body=False, mirror=None, shine=True, new=n, src=sha(o))))
        j['pics'].update(dull); say(f'   {t}: frost on its hem, {float((A > .3).mean()):.0%} of the picture' + (f'; the shine taken off it there in {len(dull)} more' if dull else '; nothing in it says what shines, so look at it in the headset'))
    if not done: say('   no frost: nothing of the dress could take it')


# ---------------------------------------------------------------- what is to be dyed
def jobs(L, names=None):
    """Everybody with an outfit to dye, as it comes in its own mod: [dict(who, w, house, palette, pieces, person, pics)], and why the others can't be. pics: {picture:
    dict(uses: the shapes that wear it, body: on the dress itself, mirror: where it shines, new: None)}"""
    p = L.p; W_ = W.load(); H = json.load(open(W.HOUSE, encoding='utf-8')); out, why = [], []; order = list(H['people'])
    for who in L.P:
        for w in W_.get(who, []):
            no = lambda t: why.append((who, w['name'], t)); rimy = w.get('hem') == 'frost' and frost_allowed(w)
            if names and who not in names or not (w.get('dye') or w.get('hem')): continue
            if no_copies(w): no('its author allows no changed copies, so it stays as it is'); continue
            if w.get('hem') and not rimy: no('no frost on its hem: nobody has written down yet whether its author allows a changed copy for oneself. PC-FINISH.md, "Dye", says where to look')
            if not (w.get('dye') or rimy): continue
            src = w.get('dyed_from') or w['pieces']
            if not w['confirmed']: no('not confirmed yet. First tools/look.py colours, then tools/wardrobe.py fix --write'); continue
            got = [W.look_up(p, q)[0] for q in src]; bad = [W.loads(p, q['plugin'])['why'] for q in src if not W.loads(p, q['plugin'])['ok']]
            if bad or not all(got): no(bad[0] if bad else 'a piece of it is not there any more'); continue
            house = w.get('colour') or who; me = L.person(L.P[who]['faces'][w['faces'][0]]); pics = {}
            for a in got:
                for q in L.armour(a, me):
                    if K.flesh(q) or q['kind'] in (4, 5, 6) or not (q['tex'] and q['tex'][0]): continue
                    t = pics.setdefault(q['tex'][0], dict(uses=[], body=False, mirror=None)); t['uses'].append(q); t['body'] |= 32 in a['slots']
                    if len(q['tex']) > 5 and q['tex'][4] and q['tex'][5]: t['mirror'] = q['tex'][5]
            out.append(dict(who=who, w=w, src=src, house=house, rimy=rimy, n=order.index(house) + 1 if house in order else 0, palette=H['colours'][house], pieces=got, person=me, pics=pics))
    return out, why
def skin_of(L, me):
    "The colour of the installed body, so that a painted-on neckline can be told from cloth."
    for q in L.bare(me, set()):
        if 32 in q['slot'] and q['tex'] and q['tex'][0]:
            im = L.image(q['tex'][0])
            if im is not None: return K.spots(im, q, np.ones(len(q['V']), bool))
def dye(L, j, say=print):
    "Dye one outfit: fills in 'new' for every picture that is cloth."
    skin = skin_of(L, j['person'])
    for t, d in sorted(j['pics'].items()) if j['w'].get('dye') else ():
        d['new'] = None; b = L.p.read(t)
        if not b: say(f'   {t}: not there, left alone'); continue
        try:
            f = Dds(b); k = next((k for k, (w, h, *_ ) in enumerate(f.levels) if max(w, h) <= R), len(f.levels) - 1); top = f.rgba(k); mirror = None
            if max(top.shape[:2]) > R: top = np.asarray(Image.fromarray(top).resize((max(1, top.shape[1] * R // max(top.shape[:2])), max(1, top.shape[0] * R // max(top.shape[:2]))), Image.BOX))
            if d['mirror']:
                m = L.image(d['mirror'], R); mirror = None if m is None else (m[..., :3].mean(-1) * 255).astype(np.uint8)
            M, found = plan(t, top, d['uses'], j['palette'], d['body'], skin, mirror)
        except (ValueError, NotImplementedError, OSError) as e: say(f'   {t}: {e}. Left alone'); continue
        d['found'] = found; share = ', '.join(f'{k} {found[k]:.0%}' for k in ('cloth', 'leather', 'metal', 'skin')) + (f' ({" and ".join(found["hers"])}-colored all over, so that counts as its cloth)' if found.get('hers') else '')
        if M is None: say(f'   {t}: {share}. Nothing on it to dye, left alone'); continue
        d['new'] = f.recolour(dyer(M)); d['src'] = sha(b); was, now = (middle(Dds(x), d['uses']) for x in (b, d['new'])); d['was'], d['now'] = was, now; say(f'   {t}: {f.W} x {f.H}, {f.name}, {f.mips} sizes; {share}; on her {K.tell(was)} becomes {K.tell(now)}; from the house\'s colors {K.far(was, j["palette"]):.0f} -> {K.far(now, j["palette"]):.0f}')
def work_on(L, j, say=print): [d.update(new=None) for d in j['pics'].values()]; dye(L, j, say); j['rimy'] and frost(L, j, say)   # the colour first, the frost on top of it
def middle(f, uses):
    "The average colour of what she wears of it."
    k = next((k for k, (w, h, *_ ) in enumerate(f.levels) if max(w, h) <= R), len(f.levels) - 1); a = f.rgba(k); on, _ = lay_out(uses, *a.shape[:2]); on &= a[..., 3] > 60; return a[on][:, :3].mean(0) if on.any() else a[..., :3].reshape(-1, 3).mean(0)


def others(p, J):
    """Who else gets to wear these pieces: outfits, lists, chests and people in every plugin that builds on theirs, and rules that hand things out by
    name. Nobody means nobody a plugin says so of; the player can still make or buy them."""
    ids = {(a['plugin'].lower(), int(a['id'], 16)): a['name'] for j in J for a in j['pieces']}; plug = {k[0] for k in ids}; out = []; kinds = ('OTFT', 'LVLI', 'CONT', 'NPC_')
    for m in p.active:
        if m.lower() == ESP.lower(): continue
        h = T.head(p.where[m.lower()][0])
        if not h or not (m.lower() in plug or plug & {x.lower() for x in h['masters']}): continue
        for t, f, F, low in p.records(m, kinds):
            n = [struct.unpack_from('<I', v, i)[0] for v in F.get('INAM', []) if t == 'OTFT' for i in range(0, len(v) - 3, 4)] + [struct.unpack_from('<I', v, 4)[0] for v in F.get('LVLO', []) if len(v) >= 8] + [struct.unpack_from('<I', v)[0] for v in F.get('CNTO', []) if len(v) >= 4]
            hit = {ids[k] for k in (PC.key(PC.link(i, low)) for i in n) if k in ids}
            if hit: out.append(f'{t} {PC.text(F, "EDID") or f[1]} in {m}: {", ".join(sorted(hit))}')
    for n, d in p.homes:
        for k, q in T.ls(d).items():
            if not k.endswith('_distr.ini'): continue
            for l in open(q, encoding='utf-8-sig', errors='replace'):
                l = l.split(';')[0].strip()
                if '=' in l and (any(x in l.lower() for x in plug) or any(len(x) > 7 and W.plain(x) in W.plain(l) for x in ids.values())): out.append(f'a rule in "{n}", {os.path.basename(q)}: {l[:120]}')
    return out


# ---------------------------------------------------------------- the local plugin, for "her"
class Plugin:
    "A small plugin out of nothing: its own copies of a few pieces of clothing. Numbers once given out stay with the thing they were given to."
    def __init__(s, p, ids): s.p = p; s.ids = ids; s.rec = {'TXST': [], 'ARMO': [], 'ARMA': []}; s.done = {}; s.use = set()
    def own(s, e): s.ids.setdefault(e, max([0x7FF, *s.ids.values()]) + 1); return (ESP, s.ids[e])
    def add(s, kind, e, F): s.rec[kind].append((s.own(e), [('EDID', e.encode() + b'\0')] + F)); return s.own(e)
    def there(s, raw, low): return PC.link(struct.unpack('<I', raw)[0], low) if len(raw) == 4 and raw != b'\0\0\0\0' else None   # what a number of theirs points at
    def write(s, light):
        # a number is written as (plugin, digits) until all masters are known
        need = set()
        for k in s.rec:
            for _, F in s.rec[k]: need |= {x[0].lower() for _, v in F for x in (v if isinstance(v, list) else ()) if isinstance(x, tuple)}
        order = [m for m in s.p.active if m.lower() in need | {'skyrim.esm'} and m.lower() != ESP.lower()]; at = {m.lower(): i for i, m in enumerate(order)} | {ESP.lower(): len(order)}; assert need <= set(at), need - set(at); num = lambda f: struct.pack('<I', at[f[0].lower()] << 24 | f[1]); flat = lambda v: v if isinstance(v, bytes) else b''.join(num(x) if isinstance(x, tuple) else x for x in v); sub = lambda t, d: t.encode() + struct.pack('<H', len(d)) + d; n = 0; body = b''
        for k, L in s.rec.items():
            if not L: continue
            g = b''
            for f, F in L: d = b''.join(sub(t, flat(v)) for t, v in F); g += k.encode() + struct.pack('<IIIIHH', len(d), 0, struct.unpack('<I', num(f))[0], 0, 44, 0) + d; n += 1
            body += b'GRUP' + struct.pack('<I4sIII', len(g) + 24, k.encode(), 0, 0, 0) + g; n += 1
        h = sub('HEDR', struct.pack('<fII', 1.7, n, max(s.ids.values()) + 1)) + sub('CNAM', b'tools/dye.py\0') + b''.join(sub('MAST', m.encode('cp1252') + b'\0') + sub('DATA', b'\0' * 8) for m in order); return b'TES4' + struct.pack('<IIIIHH', len(h), 0x200 if light else 0, 0, 0, 44, 0) + h + body
    def picture(s, tex, kind, base):
        "A set of pictures like the ones the shape has, but for the first. The order in a plugin isn't the order in a mesh."
        cut = lambda t: t[len('textures\\'):] if t.startswith('textures\\') else t; t = [cut(x or '') for x in tex] + [''] * (8 - len(tex)); S = [(0, t[0]), (1, t[1]), (2, t[5] or (t[2] if kind != 2 else '')), (3, t[2] if kind == 2 or t[5] else ''), (4, t[3]), (5, t[4]), (6, t[6]), (7, t[7])]; e = f'TML_Pics_{sha("|".join(x for _, x in S).encode())[:10]}'
        if e not in s.done: s.done[e] = s.add('TXST', e, [('OBND', b'\0' * 12)] + [(f'TX0{i}', x.encode('cp1252') + b'\0') for i, x in S if x] + [('DNAM', b'\0\0')])
        return s.done[e]
    def shape(s, L, x, names, house):
        "Their record of how it sits on her, with our pictures for the shapes that are dyed. None if none of them is."
        F, low, by, f = s.p.table('ARMA')[x['key']]; e = f'TML_{house}_{re.sub("[^A-Za-z0-9]", "", x["key"][0][:-4])[:24]}_{x["key"][1]:06X}'
        if e in s.done: return s.done[e]
        S = [q for q in L.p.repaint(PC.shapes(L.p.read(W.mesh(L.p, x['hers']))), x) if q['tex'] and q['tex'][0] in names and not K.flesh(q)]; ours = {q['name'].lower() for q in S}
        if not S: return None
        old = [(n, k, i) for n, i, k in x['swap'] if n.lower() not in ours]; A = [(q['name'], s.picture([names.get(t, t) for t in q['tex']], q['kind'], q), q['at']) for q in S] + [(n, (next(m for m in s.p.active if m.lower() == k[0]), k[1]), i) for n, k, i in old]; one = lambda t: [(t, [s.there(F[t][0], low)])] if t in F and s.there(F[t][0], low) else []; as_is = lambda *T_: [(t, F[t][0]) for t in T_ if t in F]
        swap = [struct.pack('<I', len(A))]
        for n, k, i in A: swap += [struct.pack('<I', len(n) + 1) + n.encode('cp1252') + b'\0', k, struct.pack('<I', i)]
        s.done[e] = s.add('ARMA', e, [('BOD2', bod2(F))] + one('RNAM') + [('DNAM', F.get('DNAM', [struct.pack('<BBBBHBBf', 0, 0, 2, 2, 0, 0, 0, 0.)])[0])] + as_is('MOD2', 'MOD3') + [('MO3S', swap)] + as_is('MOD4', 'MOD5') + sum((one(f'NAM{i}') for i in range(4)), []) + [('MODL', [k]) for v in F.get('MODL', []) for k in [s.there(v, low)] if k] + one('SNDD') + one('ONAM')); return s.done[e]
    def piece(s, L, a, race, names, house):
        "A second copy of a piece that wears the dyed pictures. None if there is nothing dyed on it: then she wears the one there is."
        X = s.p.fits(a, race); new = [s.shape(L, x, names, house) for x in X]
        if not any(new): return None
        F, low, by, f = s.p.armo(a['plugin'], int(a['id'], 16)); e = f'TML_{house}_Piece_{re.sub("[^A-Za-z0-9]", "", a["plugin"][:-4])[:24]}_{a["id"]}'; one = lambda t: [(t, [s.there(F[t][0], low)])] if t in F and s.there(F[t][0], low) else []; back = lambda k: (next(m for m in s.p.active if m.lower() == k[0]), k[1])
        if e in s.done: return s.done[e]
        words = [k for v in F.get('KWDA', []) for i in range(0, len(v) - 3, 4) for k in [s.there(v[i:i + 4], low)] if k]
        s.done[e] = s.add('ARMO', e, [('OBND', F.get('OBND', [b'\0' * 12])[0]), ('FULL', a['name'].encode('cp1252', 'replace') + b'\0')] + [(t, F[t][0]) for t in ('MOD2', 'MOD4') if t in F] + [('BOD2', bod2(F))] + one('YNAM') + one('ZNAM') + one('RNAM') + ([('KSIZ', struct.pack('<I', len(words))), ('KWDA', words)] if words else []) + [('DESC', b'\0')] + [('MODL', [n or back(x['key'])]) for n, x in zip(new, X)] + [('DATA', F.get('DATA', [b'\0' * 8])[0]), ('DNAM', F.get('DNAM', [b'\0' * 4])[0])]); return s.done[e]
def bod2(F):
    if 'BOD2' in F: return F['BOD2'][0]
    v = F['BODT'][0]; return struct.pack('<II', struct.unpack_from('<I', v)[0], struct.unpack_from('<I', v, 8)[0] if len(v) >= 12 else 2)


# ---------------------------------------------------------------- the folder
def closed(p):
    who = T.busy(p.mo)
    if who: raise T.Stop('Close this first, then run it again: ' + ', '.join(who) + '. Nothing was changed.')
def folder(p, name=NAME, L=LIST):
    "Our folder and the list of what is in it. A folder of that name that has no such list isn't ours."
    d = os.path.join(p.mo.mods, name); T._ls.pop(p.mo.mods, None); q = T.ci(p.mo.mods, name); d = q or d
    if not q: return d, None
    f = os.path.join(d, L)
    if not os.path.islink(d) and os.listdir(d) == [L + '.new']: return d, None   # cut off before the very first list was whole
    if os.path.islink(d) or not os.path.exists(f): raise T.Stop(f'{d} is there, and this tool didn\'t make it. Nothing was changed.')
    return d, json.load(open(f, encoding='utf-8'))
def place(d, rel):
    "Where a file of ours goes. Never anywhere but inside our folder."
    q = os.path.join(d, *re.split(r'[\\/]', rel)); up = q
    while not os.path.exists(up): up = os.path.dirname(up)
    if '..' in re.split(r'[\\/]', rel) or os.path.isabs(rel) or ':' in rel or not (T.inside(up, d) or T.inside(d, up)): raise T.Stop(f'{rel} would land outside {d}. Nothing was changed.')
    return q
def put(q, b):
    os.makedirs(os.path.dirname(q), exist_ok=True); t = q + '.new'
    with open(t, 'wb') as f: f.write(b); f.flush(); os.fsync(f.fileno())   # really on the disk before it takes the place of the old one
    os.replace(t, q)
def write(d, name, L, files, was):
    """Our files, and the list of them. The list goes first, with what is about to be there and what was there before: cut off anywhere in the middle, "undo" still knows every file, and "make" goes on from there.
    -> how many files changed"""
    old = (was or {}).get('files', {}); at = {k: sha(open(place(d, k), 'rb').read()) for k in {*old, *files} if os.path.exists(place(d, k))}; ours = lambda k: at.get(k) in (old.get(k), (was or {}).get('before', {}).get(k)); f = os.path.join(d, name); text = lambda L: (json.dumps(L, indent=1, ensure_ascii=False) + '\n').encode()
    if 'meta.ini' in old and 'meta.ini' in at: L['files']['meta.ini'] = old['meta.ini']; files = {k: b for k, b in files.items() if k != 'meta.ini'}   # Mod Organizer writes its own notes into that one
    todo = [k for k in files if at.get(k) != L['files'][k]]; gone = [k for k in old if k not in L['files'] and k in at and ours(k)]
    if todo or gone: put(f, text(dict(L, files={**{k: at[k] for k in gone}, **L['files']}, before={k: at[k] for k in [*todo, *gone] if k in at and k in old and ours(k)})))
    for k in todo: put(place(d, k), files[k])
    for k in gone: os.remove(place(d, k))
    if not os.path.exists(f) or open(f, 'rb').read() != text(L): put(f, text(L)); return len(todo) + len(gone) + 1
    return len(todo) + len(gone)
def tidy(d):
    "Take away the empty folders, ours included."
    for x, _, _ in sorted(os.walk(d), key=lambda t: -len(t[0])):
        if not os.listdir(x): os.rmdir(x)
META = '[General]\r\ngameName=SkyrimVR\r\nmodid=0\r\nversion=1\r\nnewestVersion=\r\ncategory=0\r\ninstallationFile=\r\nrepository=\r\ncomments=Made on this PC by tools/dye.py. Belongs to the profile Tallowmound. Never share it: the pictures are other people\'s work.\r\n'


def see(L, names):
    J, why = jobs(L, names)
    for who, w, t in why: print(f'{who}, {w}: {t}')
    for j in J: print(f'{j["who"]}, {j["w"]["name"]}, ' + (f'in the colors of {j["house"]}: ' + ', '.join(K.tell(c) for c in j['palette']) if j['w'].get('dye') else 'frost on its hem:')); work_on(L, j)
    O = others(L.p, J) if J else []
    if J: print('Who else gets these pieces, as far as any plugin or rule says: ' + ('nobody. "--for everyone" is the simplest and changes nobody else, unless the player wears it himself' if not O else f'{len(O)} places. "--for everyone" would change all of them, so "--for her"')); [print('  ', o) for o in O[:20]]
    if not J and not why: print('Nothing in data/wardrobe.json is to be dyed.')
    return J, O
def make(L, names, way=None):
    p = L.p; closed(p); d, was = folder(p); J, O = see(L, names); J = [j for j in J if any(t['new'] for t in j['pics'].values())]
    if not J: print('Nothing to dye, nothing made.'); return 1
    if names and was and set(map(tuple, was['outfits'])) - {(j['who'], j['w']['name']) for j in J}: raise T.Stop('There are others dyed already. Run it without a name, for all of them. Nothing was changed.')
    way = way or ('her' if O else 'everyone'); print(f'-> for {way}'); files = {'meta.ini': META.encode()}; src = {}; ids = dict((was or {}).get('ids', {})); turned = []; seen = {}
    if way == 'her':
        e = W.support(p)['on']; P = Plugin(p, ids)
        for j in J:
            names_ = {}
            for t, x in j['pics'].items():
                if x['new']: names_[t] = f'textures\\{OWN}\\{j["n"]}\\' + t[len('textures\\'):]; files[names_[t].replace('\\', '/')] = x['new']; src[t] = x['src']
            new = [P.piece(L, a, j['person']['race'], names_, j['n']) for a in j['pieces']]; turned.append((j, [dict(plugin=n[0], item=a['name'], id=f'{n[1]:06X}') if n else q for n, a, q in zip(new, j['pieces'], j['src'])]))
        files[ESP] = P.write(light=e)
    else:
        for j in J:
            for t, x in j['pics'].items():
                if not x['new']: continue
                if t in seen and seen[t] != j['house']: raise T.Stop(f'{t} is worn in two houses with different colors, so one folder can\'t dye it for everyone. Use --for her. Nothing was changed.')
                seen[t] = j['house']; files[t.replace('\\', '/')] = x['new']; src[t] = x['src']
            if j['w'].get('dyed_from'): turned.append((j, None))
    lost = [(o[0], w) for o in (was or {}).get('outfits', []) if o not in [[j['who'], j['w']['name']] for j in J] for w in W.load().get(o[0], []) if w['name'] == o[1] and w.get('dyed_from')]   # dyed once, and not any more
    old = (was or {}).get('files', {}); L_ = dict(_='What tools/dye.py made here. It takes out these files and no others.', way=way, outfits=sorted([j['who'], j['w']['name']] for j in J), files={k: sha(b) for k, b in sorted(files.items())}, dyed_from=src, ids=ids, lists=(was or {}).get('lists', []))
    for k in files:
        q = place(d, k)
        if os.path.exists(q) and k not in old: raise T.Stop(f'{q} is there, and this tool didn\'t make it. Nothing was changed.')
    T.room_for(p.mo.mods, sum(map(len, files.values())), 'the dyed copies'); closed(p); n = write(d, LIST, L_, files, was); tidy(d); T._ls.clear(); now = PC.Pc(p.mo.root, p.mo.current)   # read it back the way the game will
    for j, pieces in turned:
        if pieces:
            seen_ = {t for x in pieces if x['plugin'] == ESP for q in L.__class__.armour(_with(L, now), now.armor(ESP, int(x['id'], 16)), j['person']) for t in q['tex'] if t}; want = {f'textures\\{OWN}\\{j["n"]}\\' + t[len('textures\\'):] for t, x in j['pics'].items() if x['new']}
            if not want <= seen_ or not W.loads(now, ESP)['ok']: raise T.Stop(f'The new plugin doesn\'t show what it should ({want - seen_ or W.loads(now, ESP)["why"]}). data/wardrobe.json was left as it is. Run "dye.py undo", then "--for everyone"')
        n += W.choose(j['who'], j['w']['name'], pieces or j['src'], j['src'] if pieces else None, confirmed=True)
    for who, w in lost: n += W.choose(who, w['name'], w['dyed_from'])
    print(f'{n} files written, in {d}' + (' and data/wardrobe.json' if turned else '') + '. ' + ('Look at it: python tools/look.py pieces ' + ' '.join(sorted({j['who'] for j in J})) + '. After the install: python tools/dye.py on' if n else 'Everything was there already, nothing changed.')); return 0
def _with(L, p): import copy; q = copy.copy(L); q.p = p; return q


# ---------------------------------------------------------------- switching it on, and taking it all back
bare = lambda l: l.lstrip('+-*').strip().lower()
def add_line(path, line, before):
    "One more line in one of Mod Organizer's lists, in front of the first line that 'before' names. If it is in there already, in the wrong place or switched off, it moves. Every other byte stays."
    b = open(path, 'rb').read(); nl = b'\r\n' if b'\r\n' in b else b'\n'; bom = b'\xef\xbb\xbf' * b.startswith(b'\xef\xbb\xbf'); say = lambda l: l.decode('utf-8', 'replace').strip(); L = [l for l in b[len(bom):].splitlines(keepends=True) if bare(say(l)) != bare(line)]; i = next((i for i, l in enumerate(L) if before(say(l))), len(L))
    if i == len(L) and L and not L[-1].endswith(b'\n'): L[-1] += nl
    L.insert(i, line.encode() + nl); return b, bom + b''.join(L)
def wants(was, f, name):
    "Does our line still have to go into this list? Yes if it isn't there, and yes if it is switched off and nobody did that by hand."
    return bool(f) and (not T.listed(f, name) or T.off_in(f, name) and not T.by_hand(was, f, name))
def left_off(was, f, name, back):
    "Somebody has switched it off by hand: then it stays off, and this says so. back: what that means for the game."
    if not T.by_hand(was, f, name): return False
    print(f'!! "{name}" is switched off in {os.path.basename(f)} of the profile "{T.PROFILE}", and it was on before. Somebody did that by hand, so it stays off and nothing was changed. {back} To have it back, tick it in Mod Organizer'); return True
def full_up(p, prof, q, name):
    "Is there still a place for this plugin in that profile? -> None, or a sentence. Over the limit the game doesn't start, or leaves plugins out, and a save made like that can be damaged."
    n = T.plugin_places(p.mo, prof, [q], [name] if not os.path.exists(q) else []); return None if n['taken'] <= T.PLACES else f'there is no place left for {name}: it would be plugin {n["taken"]} of {T.PLACES}'
def on(p, backup):
    closed(p); d, was = folder(p)
    if not was: raise T.Stop('Nothing has been dyed yet: "dye.py make" first.')
    prof = T.ci(p.mo.profiles, T.PROFILE)
    if not prof or not T.mine(prof): raise T.Stop(f'There is no profile "{T.PROFILE}" yet. Install first, then run this again. Nothing was changed.')
    T._ls.clear(); lists = {k: T.ci(prof, k) for k in ('modlist.txt', 'plugins.txt', 'loadorder.txt')}; todo = []
    if left_off(was, lists['modlist.txt'], NAME, 'Whoever wears a dyed piece wears her own clothes then, or the piece in its old color.'): return 1
    q = PC.Pc(p.mo.root, T.PROFILE, local=False); under = {T.MOD.lower()} | {r[0].lower() for t in was['dyed_from'] for r in [q.find(t)] if r and isinstance(r[1], str)}   # above whatever its pictures come from now
    if wants(was, lists['modlist.txt'], NAME): todo.append((lists['modlist.txt'], '+' + NAME, lambda l: l[:1] in ('+', '-', '*') and bare(l) in under))
    if ESP in was['files']:
        M = {m.lower() for m in T.head(os.path.join(d, ESP))['masters']}; left = lambda f: len(M & {bare(l) for l in T.read_list(f)[0]} - {x.lower() for x in PC.BASE})
        for k in ('plugins.txt', 'loadorder.txt'):
            f = lists[k]
            if not wants(was, f, ESP): continue
            star = '*' if k == 'plugins.txt' and any(l.startswith('*') for l in T.read_list(f)[0]) else ''; seen = [0]; n = left(f)
            def here(l, seen=seen, n=n):   # behind everything it builds on, and right before our own plugin if that comes later
                r = seen[0] >= n and bare(l) == T.ESP.lower(); seen[0] += bare(l) in M and bare(l) not in {x.lower() for x in PC.BASE}; return r
            todo.append((f, star + ESP, here))
        if left_off(was, lists['plugins.txt'], ESP, 'Whoever wears a dyed piece wears her own clothes then.'): return 1
    return enter(p, d, was, LIST, todo, backup)
def enter(p, d, was, name, todo, backup):
    "todo: [(list, line, before which line)]. The lists are copied away before anything in them is touched, and what was done goes into our own list, so that it can be undone."
    done = lambda: any(not x.get('on') for x in was['lists']) and ([x.update(on=True) for x in was['lists']], put(os.path.join(d, name), (json.dumps(was, indent=1, ensure_ascii=False) + '\n').encode()))   # last of all: cut off before this, a line that is switched off was not switched off by him
    if not todo: done(); print('It is in the lists already. Nothing changed.'); return 0
    for f, line, _ in todo:
        why = full_up(p, os.path.dirname(f), os.path.join(d, line.lstrip('*')), line.lstrip('*')) if os.path.basename(f).lower() == 'plugins.txt' else None
        if why: raise T.Stop(f'{why[0].upper()}{why[1:]}. The game would not start, or leave one out. Switch off something you can do without in the profile "{T.PROFILE}", or leave this out. Nothing was changed.')
    at = os.path.join(os.path.abspath(backup), datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S') + '-lists')
    while os.path.exists(at): at += '_'
    if any(x and os.path.isdir(x) and T.inside(at, x) for x in (p.mo.root, p.mo.mods, p.mo.profiles)): raise T.Stop('The backup has to lie outside Mod Organizer. Nothing was changed.')
    new = [(f, line, *add_line(f, line, before)) for f, line, before in todo]; os.makedirs(at)
    for f, line, a, b in new:
        c = os.path.join(at, os.path.basename(f)); open(c, 'wb').write(a)
        if open(c, 'rb').read() != a: raise T.Stop('The backup copy is not right. Nothing was changed.')
    was['lists'] = [x for x in was['lists'] if x['file'] not in [f for f, *_ in new]] + [dict(file=f, line=line, before=sha(a), after=sha(b), backup=os.path.join(at, os.path.basename(f))) for f, line, a, b in new]; put(os.path.join(d, name), (json.dumps(was, indent=1, ensure_ascii=False) + '\n').encode())
    for f, line, a, b in new: put(f, b); print(f'{os.path.basename(f)} of the profile "{T.PROFILE}": + {line}')
    done()
    T._ls.clear(); print(f'The lists as they were: {at}'); return 0
def leave(was):
    "Our lines out of Mod Organizer's lists again: the list as it was, or, when he has changed it since, everything but our line. If ours was in the old list already, switched off or in another place, it goes as well: its folder does."
    for x in was['lists']:
        if not os.path.exists(x['file']): continue   # the whole profile has been removed
        b = open(x['file'], 'rb').read()
        old = open(x['backup'], 'rb').read() if sha(b) == x['after'] and os.path.exists(x['backup']) else None; old = old if old is not None and sha(old) == x['before'] else b
        new = b''.join(l for l in old.splitlines(keepends=True) if bare(l.decode('utf-8-sig', 'replace').strip()) != bare(x['line']))
        if new != b: put(x['file'], new)
def undo(p):
    closed(p); d, was = folder(p)
    if not was: print('There is nothing of this tool\'s here.'); return 0
    leave(was); W_ = W.load()
    for who, name in was['outfits']:
        w = next((o for o in W_.get(who, []) if o['name'] == name), None)
        if w and w.get('dyed_from'): W.choose(who, name, w['dyed_from'], confirmed=True)
    left = T.by_list(d, LIST)
    if left: print('Changed by somebody since, so they stay: ' + ', '.join(left))
    T._ls.clear(); print('Taken out: everything this made, and nothing else.' + ('' if not os.path.exists(d) else f' {d} stays, because there are files in it that this didn\'t make.')); return 1 if left else 0


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('what', choices=['see', 'make', 'on', 'undo']); a.add_argument('who', nargs='*'); a.add_argument('--for', dest='way', choices=['her', 'everyone']); a.add_argument('--mo2'); a.add_argument('--profile'); a.add_argument('--backup', default=os.path.join(os.path.expanduser('~'), 'Tallowmound-backup')); a = a.parse_args(argv)
    try:
        T._ls.clear(); p = PC.Pc(T.find_mo2(a.mo2), a.profile, local=False)
        if a.what != 'see':
            with T.alone(p.mo): return work(p, a)
        return work(p, a)
    except T.Stop as e: print('STOPPED:', e); return 2
def work(p, a):
    if a.what == 'on': return on(p, a.backup)
    if a.what == 'undo': return undo(p)
    L = K.Look(p); wrong = [w for w in a.who if w not in L.P]
    if wrong: print(f'Nobody called {wrong}. There are: {", ".join(L.P)}'); return 1
    if a.what == 'see': see(L, a.who); return 0
    return make(L, a.who, a.way)
if __name__ == '__main__': sys.exit(main())
