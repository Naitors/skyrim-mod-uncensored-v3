"""All textures for the mod, synthesised here (nothing copied). Writes PNG for renders and DDS for the game."""
import os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi

S = 1024


def noise(size, beta=1.0, seed=0, lo=1, hi=1e9, aniso=(1, 1)):
    """Tileable fractal noise, mean 0, sd 1."""
    r = np.random.default_rng(seed); h, w = (size, size) if np.isscalar(size) else size
    fy = np.fft.fftfreq(h)[:, None] * h * aniso[1]; fx = np.fft.rfftfreq(w)[None] * w * aniso[0]; f = np.hypot(fx, fy); f[0, 0] = 1
    a = np.where((f >= lo) & (f <= hi), f ** -beta, 0); a[0, 0] = 0
    z = np.fft.irfft2(a * np.exp(2j * np.pi * r.random(a.shape)), (h, w)); return (z - z.mean()) / z.std()


def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]
def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255


def normal(height, k):
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * k; gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * k
    n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * .5 + .5  # DirectX style green handled below


def masonry(rows, seed, mortar=5, offs=True, minw=.18, maxw=.36):
    """Per-pixel: distance to the block edge, and a random value per block."""
    r = np.random.default_rng(seed); d = np.zeros((S, S)); v = np.zeros((S, S)); y0 = 0; hs = np.array(rows) / sum(rows) * S
    yy, xx = np.mgrid[0:S, 0:S]
    for h in hs:
        y1 = y0 + h; xs = [r.random() * .3]
        while xs[-1] < xs[0] + 1 - minw: xs.append(xs[-1] + r.uniform(minw, maxw))
        if xs[0] + 1 - xs[-1] < minw * .8: xs.pop()
        xs.append(xs[0] + 1); a, b = int(round(y0)), int(round(y1)); band = yy[a:b]; bx = xx[a:b] / S
        for k in range(len(xs) - 1):
            for sh in (-1, 0, 1):
                m = (bx + sh >= xs[k]) & (bx + sh < xs[k + 1])
                if not m.any(): continue
                dx = np.minimum((bx + sh - xs[k]) * S, (xs[k + 1] - bx - sh) * S); dy = np.minimum(band - y0, y1 - band)
                q = np.minimum(dx, dy); rr = 14; c = np.where((dx < rr) & (dy < rr), rr - np.hypot(rr - dx, rr - dy), q)
                d[a:b][m] = c[m]; v[a:b][m] = r.random()
        y0 = y1
    return d, v


def stone(d, v, seed, base, dark, light, chips=1.0, wear=1.0):
    n1 = noise(S, 1.1, seed, 2, 400); n2 = noise(S, .55, seed + 1, 20, 500); n3 = noise(S, 1.5, seed + 2, 1, 40)
    e = d + n1 * 1.3 * chips + n2 * .45 - 1; h = smooth(e, 0, 9) * .8 + (v - .5) * .22
    pits = smooth(noise(S, .7, seed + 3, 30, 200), 2.2, 3.4); h = h + n1 * .045 + n2 * .03 - pits * .12
    col = mix(rgb(base), rgb(light), np.clip(.45 + n3 * .22 + (v - .5) * .5, 0, 1)); col = col * (1 + n2[..., None] * .05 + n1[..., None] * .05)
    seam = 1 - smooth(e, 0, 5.5); grime = smooth(noise(S, 1.5, seed + 4, 1, 30, (1, .35)), .2, 1.8); col = mix(col, rgb(dark), np.clip(seam * .62 + pits * .3 + grime * .28 + (1 - smooth(e, 0, 22)) * .18, 0, 1))
    rim = np.clip(ndi.gaussian_filter(h, 2, mode='wrap') - ndi.gaussian_filter(h, 9, mode='wrap'), 0, 1); col = col * (1 + rim[..., None] * .9 * wear)
    spec = np.clip(.30 + n2 * .06 - seam * .25 + rim * .4, 0, 1); return col, h, spec


def save(out, name, col, h=None, spec=None, nk=6., alpha=None, fmt=None):
    import etcpak, aged
    col = np.clip(np.broadcast_to(col, col.shape[:2] + (3,)), 0, 1); col = aged.old(name, col, noise); H, W = col.shape[:2]
    a = np.ones((H, W)) if alpha is None else np.clip(alpha, 0, 1)
    im = (np.dstack([col, a]) * 255 + .5).astype(np.uint8); Image.fromarray(im).save(f'{out}/png/{name}.png'); dds(f'{out}/textures/tallowmound/{name}.dds', im, 'BC1' if alpha is None else 'BC3')
    if h is None: return
    n = normal(h, nk); png = (np.dstack([n]) * 255 + .5).astype(np.uint8); Image.fromarray(png).save(f'{out}/png/{name}_n.png')
    n[..., 1] = 1 - n[..., 1]  # the game reads green pointing down the texture
    dds(f'{out}/textures/tallowmound/{name}_n.dds', (np.dstack([n, np.clip(spec, 0, 1)]) * 255 + .5).astype(np.uint8), 'BC3')


def cube(path, faces):
    "Six pictures of a room, for things that shine."
    packs = [_mips(f, 'BC1') for f in faces]; H, W = faces[0].shape[:2]
    open(path, 'wb').write(struct.pack('<4sIIIIIII44xII4sIIIIIIIIII', b'DDS ', 124, 0xA1007, H, W, len(packs[0][0]), 0, len(packs[0]), 32, 4, b'DXT1', 0, 0, 0, 0, 0, 0x401008, 0xFE00, 0, 0, 0) + b''.join(b''.join(p) for p in packs))


def dds(path, im, fmt):
    p2 = [2 ** int(np.ceil(np.log2(q))) for q in im.shape[1::-1]]
    if p2 != [*im.shape[1::-1]]: im = np.asarray(Image.fromarray(im).resize(p2, Image.LANCZOS))  # the game wants powers of two; the picture is stretched, the mesh squeezes it back
    H, W = im.shape[:2]; mips = _mips(im, fmt)
    cc = {'BC1': b'DXT1', 'BC3': b'DXT5'}[fmt]
    hd = struct.pack('<4sIIIIIII44xII4sIIIIIIIIII', b'DDS ', 124, 0xA1007, H, W, len(mips[0]), 0, len(mips), 32, 4, cc, 0, 0, 0, 0, 0, 0x401008, 0, 0, 0, 0)
    open(path, 'wb').write(hd + b''.join(mips))


def _mips(im, fmt):
    import etcpak
    mips = []; m = im.astype(np.float32)
    while True:
        b = np.clip(m + .5, 0, 255).astype(np.uint8); h, w = b.shape[:2]
        pb = np.pad(b, ((0, -h % 4), (0, -w % 4), (0, 0)), 'edge') if h % 4 or w % 4 else b
        raw = pb.copy(order='C'); f = (etcpak.compress_bc1 if fmt == 'BC1' else etcpak.compress_bc3)
        mips.append(f(raw.tobytes(), pb.shape[1], pb.shape[0]))
        if h == 1 and w == 1: return mips
        m = m[:h - h % 2 or 1, :w - w % 2 or 1]
        m = (m if h == 1 else (m[::2] + m[1::2]) / 2); m = (m if w == 1 else (m[:, ::2] + m[:, 1::2]) / 2)


def braid(w, h, strands=3, periods=4, width=.085):
    """Over-under interlace band. Returns height (0..1) and mask."""
    x = np.linspace(0, 1, w, endpoint=False)[None]; y = np.linspace(0, 1, h)[:, None]; H = np.zeros((h, w)); 
    for k in range(strands):
        ph = 2 * np.pi * (x * periods + k / strands); c = .5 + .30 * np.sin(ph); sl = .30 * np.cos(ph) * 2 * np.pi * periods * h / w
        d = np.abs(y - c) / np.sqrt(1 + sl ** 2 * .9); z = .62 + .38 * np.sin(ph * 1.5 + k * 2.1) ; prof = np.sqrt(np.clip(1 - (d / width) ** 2, 0, 1)); groove = 1 - .35 * np.exp(-(d / (width * .28)) ** 2)
        s = np.where(prof > 0, prof * groove * (.55 + .45 * z), 0); H = np.maximum(H, s)
    return H


def font(px):
    for p in (os.environ.get('TM_SHARE', '/usr/share') + f'/fonts/truetype/dejavu/{f}.ttf' for f in ('DejaVuSerif-Bold', 'DejaVuSans-Bold')):
        if os.path.exists(p): return ImageFont.truetype(p, px)
    import matplotlib
    return ImageFont.truetype(os.path.join(matplotlib.get_data_path(), 'fonts/ttf/DejaVuSerif-Bold.ttf'), px)


def carved(text, w, h, px, line=1.3):
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); L = text.split('\n')
    while max(font(px).getlength(t) for t in L) > w * .84: px -= 2
    f = font(px); y = h / 2 - len(L) * px * line / 2 + px * (line - 1) / 2
    for t in L: d.text((w / 2, y), t, 255, font=f, anchor='ma'); y += px * line
    a = np.asarray(im) / 255.; dist = ndi.distance_transform_edt(a > .5); return a, np.minimum(dist / (px * .07), 1)


def main(out):
    global S; S = 1024  # the other parts leave their own size here when the same worker had them before
    os.makedirs(f'{out}/png', exist_ok=True); os.makedirs(f'{out}/textures/tallowmound', exist_ok=True)
    d, v = masonry([5, 4, 5, 4], 3); save(out, 'tm_blocks', *stone(d, v, 10, '6f6b64', '26241f', '8f8a80'), nk=9)
    d, v = masonry([1, 1, 1], 8, minw=.26, maxw=.42); save(out, 'tm_slab', *stone(d, v, 20, '67645e', '24221e', '87827a', wear=.6), nk=7)
    d, v = masonry([7, 6, 8, 6, 7], 12, minw=.14, maxw=.3); c, h, sp = stone(d, v, 30, '5a5751', '1c1b18', '77736b', chips=1.9); save(out, 'tm_rough', c * .92, h + noise(S, 1.6, 33, 3, 80) * .1, sp * .7, nk=10)
    c, h, sp = stone(np.full((S, S), 60.), np.full((S, S), .5), 40, '7a766d', '3a372f', '989287'); save(out, 'tm_trim', c, h, sp, nk=6)
    # carved frieze: one braid per half tile, with ruled borders
    b = np.zeros((S, S)); H = S // 2
    for k in range(2):
        z = braid(S, H - 120, 3, 4); b[k * H + 60:k * H + H - 60] = z
        for y in (22, 38, H - 40, H - 24): b[k * H + y:k * H + y + 8] = np.maximum(b[k * H + y:k * H + y + 8], .55)
    b = ndi.gaussian_filter(b, 1.2, mode='wrap'); c, h, sp = stone(np.full((S, S), 60.), np.full((S, S), .5), 50, '757167', '2f2c26', '9a9488')
    save(out, 'tm_carve', mix(c * (.55 + .55 * b[..., None]), rgb('1e1c18'), (1 - smooth(b, 0, .3)) * .35), h * .5 + b * 1.1, sp + b * .15, nk=9)
    S = 512
    g = noise(S, 1.2, 60, 1, 250, (1, 14)); r = noise(S, .8, 61, 4, 250, (1, 8)); y = np.mgrid[0:S, 0:S][0]; x = np.mgrid[0:S, 0:S][1]; pl = np.minimum(x % 128, 128 - x % 128); seam = 1 - smooth(pl, 1, 5); pv = np.random.default_rng(5).random(4)[x // 128]
    ring = np.sin(g * 5 + pv * 9 + x * .1); c = mix(rgb('4b3420'), rgb('7a5a38'), np.clip(.5 + ring * .22 + (pv - .5) * .5 + r * .1, 0, 1)); save(out, 'tm_wood', mix(c, rgb('140d08'), seam * .9), ring * .12 - seam * 1. + r * .06, .25 + r * .05, nk=5)
    n = noise(S, 1.1, 70, 2, 250); m = noise(S, .5, 71, 10, 250); rust = smooth(noise(S, 1.4, 72, 1, 60), .3, 1.6); save(out, 'tm_iron', mix(mix(rgb('3b3b3d'), rgb('5b5a59'), np.clip(.5 + n * .25, 0, 1)), rgb('5a3420'), rust * .7), n * .12 + m * .05, .65 - rust * .5 + m * .06, nk=5)
    save(out, 'tm_gold', mix(rgb('8a6a24'), rgb('c99f45'), np.clip(.5 + n * .3, 0, 1)), n * .07 + m * .03, .8 + m * .06, nk=4)
    n = noise(S, 1.5, 80, 1, 60); yy = np.mgrid[0:S, 0:S][0] / S; drip = noise(S, 1.2, 81, 3, 60, (1, .12)); save(out, 'tm_wax', mix(rgb('cdb98c'), rgb('efe2bd'), np.clip(.55 + n * .18 + drip * .12, 0, 1)), drip * .35, .5 + n * .05, nk=5)
    w = np.sin(x * 2 * np.pi / 8) * .5 + .5; u = np.sin(y * 2 * np.pi / 8) * .5 + .5; chk = ((x // 8 + y // 8) % 2); wv = np.where(chk, w, u); n = noise(S, 1.2, 90, 1, 100); st = (y // 64 % 4 == 1) | (y // 16 % 16 == 11)
    c = np.where(st[..., None], rgb('7d6f58'), rgb('4e3f38')) * (1 + n[..., None] * .1) * (.72 + .28 * wv[..., None]); save(out, 'tm_cloth', c, wv * .35 + n * .1, .08 + 0 * n, nk=3)
    f = noise(S, .75, 100, 6, 250, (1, 9)); f2 = noise(S, 1.4, 101, 1, 20); save(out, 'tm_fur', mix(rgb('34281d'), rgb('7a644a'), np.clip(.5 + f * .28 + f2 * .15, 0, 1)), f * .4, .06 + 0 * f, nk=5)
    n = noise(S, 1.2, 110, 2, 200); cr = np.abs(noise(S, 1.3, 111, 2, 60)); ck = 1 - smooth(cr, 0, .05); save(out, 'tm_bone', mix(mix(rgb('9d8f70'), rgb('cfc3a2'), np.clip(.55 + n * .25, 0, 1)), rgb('4d4230'), ck * .6), n * .1 - ck * .3, .4 + n * .05, nk=5)
    n = noise(S, 1.3, 120, 1, 200); save(out, 'tm_parch', mix(rgb('b89c69'), rgb('dcc79a'), np.clip(.55 + n * .2, 0, 1)), n * .06, .1 + 0 * n, nk=3)
    n = noise(S, 1.1, 130, 2, 200); vein = np.abs(((x + y * .5) % 64) - 32) < 1.5; save(out, 'tm_leaf', mix(rgb('32452a'), rgb('6f8246'), np.clip(.45 + n * .25 + vein * .3, 0, 1)), n * .1 + vein * .2, .15 + 0 * n, nk=4)
    n = noise(S, 1.2, 135, 2, 200); save(out, 'tm_bread', mix(rgb('8a4f1e'), rgb('d99a4e'), np.clip(.5 + n * .3, 0, 1)), n * .15, .2 + 0 * n, nk=4)
    S = 1024
    for nm, tx, px, seed in (('tm_sign', 'CLOSE THE DOOR.\nTHE DEAD FEEL IT.', 98, 140), ('tm_nameplate', 'HRODGIR\nTALLOW-HAND', 128, 150)):
        c, h, sp = stone(np.full((S, S), 60.), np.full((S, S), .5), seed, '7a766d', '3a372f', '989287'); c, h, sp = c[:512], h[:512], sp[:512]
        a, dep = carved(tx, S, 512, px); fr = np.zeros((512, S)); 
        for k, wd in ((18, 8), (34, 4)): fr[k:k + wd, k:-k] = 1; fr[-k - wd:-k, k:-k] = 1; fr[k:-k, k:k + wd] = 1; fr[k:-k, -k - wd:-k] = 1
        dep = np.maximum(dep, fr); save(out, nm, mix(c, rgb('1b1915'), np.clip(dep * .8, 0, 1)), h * .5 - ndi.gaussian_filter(dep, 1.2) * 1.0, sp, nk=6)
    # tablet: many ruled lines of small scratched runes (unreadable on purpose; the words are in the message)
    c, h, sp = stone(np.full((S, S), 60.), np.full((S, S), .5), 160, '77736a', '3a372f', '959085'); r = np.random.default_rng(7); im = Image.new('L', (S, S)); dr = ImageDraw.Draw(im)
    for row in range(17):
        yb = 90 + row * 52; xb = 80
        while xb < 930:
            if r.random() < .14: xb += 22; continue
            for _ in range(r.integers(2, 4)):
                p, q = r.integers(0, 3, 2), r.integers(0, 3, 2); dr.line([xb + p[0] * 8, yb + p[1] * 15, xb + q[0] * 8, yb + q[1] * 15], 255, 4)
            dr.line([xb + 4, yb, xb + 4, yb + 30], 255, 4); xb += 27
    a = ndi.gaussian_filter(np.asarray(im) / 255., 1); save(out, 'tm_tablet', mix(c, rgb('211f1a'), np.clip(a, 0, 1) * .75), h * .5 - a * .9, sp, nk=6)
    # effects
    H, W = 256, 128; yy, xx = np.mgrid[0:H, 0:W]; t = 1 - yy / H; cx = (xx / W - .5) * 2; wd = .62 * np.sqrt(np.clip(t, 0, 1)) * (1 - t) ** .75 * 1.75 + .02; core = np.clip(1 - np.abs(cx) / np.maximum(wd, 1e-3), 0, 1) * smooth(t, 0, .06) * (1 - smooth(t, .82, .98))
    hot = core ** .8; c = mix(rgb('ff7a1c'), rgb('fff1c4'), smooth(hot, .1, .8)); blue = np.exp(-((t - .06) / .05) ** 2) * core; c = mix(c, rgb('5a7bff'), np.clip(blue * .8, 0, 1)); save(out, 'tm_flame', c * smooth(hot, 0, .5)[..., None], alpha=smooth(hot, 0, .45))
    yy, xx = np.mgrid[0:128, 0:128]; rr = np.hypot(xx - 63.5, yy - 63.5) / 64; g = np.clip(1 - rr, 0, 1) ** 2.4; save(out, 'tm_glow', np.ones((128, 128, 3)) * rgb('ffb765') * g[..., None], alpha=g * .5)
    r = np.random.default_rng(9); a = np.zeros((256, 256))
    for _ in range(130): a[r.integers(0, 256), r.integers(0, 256)] += r.uniform(.5, 1)
    a = ndi.gaussian_filter(a, 1.4, mode='wrap'); a = np.clip(a / a.max() * 1.6, 0, 1); save(out, 'tm_snow', np.ones((256, 256, 3)) * rgb('dfe8f2'), alpha=a * .8)
    n = noise(256, 1.6, 180, 1, 60); save(out, 'tm_snowbank', mix(rgb('a9b6c8'), rgb('e6ecf4'), np.clip(.6 + n * .2, 0, 1)), n * .2, .3 + 0 * n, nk=4)
    yy, xx = np.mgrid[0:64, 0:128]; e = np.clip(np.minimum(np.minimum(xx, 127 - xx) / 10, np.minimum(yy, 63 - yy) / 10), 0, 1); save(out, 'tm_skyglow', np.ones((64, 128, 3)) * rgb('b9cfe8') * (e * (.75 + .25 * yy / 63))[..., None], alpha=e)
    n = noise(256, 1.4, 170, 1, 60); save(out, 'tm_oil', mix(rgb('0a0806'), rgb('1a140c'), np.clip(.5 + n * .3, 0, 1)), n * .05, .95 + 0 * n, nk=2)


def _part(a):
    k, o = a; import house_textures as W; T = sys.modules[main.__module__]; {'old': lambda: main(o), 'wing': lambda: W.main(o, T), 'cards': lambda: W.cards(o, T), 'worn': lambda: __import__('worn_textures').main(o, T), 'castle': lambda: __import__('castle_textures').main(o, T), 'hall': lambda: __import__('hall_textures').main(o, T), 'rooms': lambda: __import__('room_textures').main(o, T), 'roompics': lambda: __import__('room_textures').pictures(o, T), 'wonders': lambda: __import__('room_textures').wonders(o, T), 'pictures': lambda: __import__('hall_textures').pictures(o, T), 'sky': lambda: __import__('hall_textures').sky(o, T), 'haunt': lambda: __import__('haunt_textures').main(o, T)}[k]()


OWN = dict(wing=('house',), cards=('house',), worn=('worn',), castle=('castle',), hall=('hall',), rooms=('room',), roompics=('room',), wonders=('room',), pictures=('hall',), sky=('hall',), haunt=('haunt',)); OWN['old'] = ()  # whose file each part is made by, besides this one


if __name__ == '__main__':
    import hashlib, json
    from multiprocessing import Pool
    o = sys.argv[1] if len(sys.argv) > 1 else 'build'; h = os.path.dirname(os.path.abspath(__file__)); kf = f'{o}/textures.json'; was = json.load(open(kf)) if os.path.exists(kf) and os.path.isdir(f'{o}/textures/tallowmound') else {}
    now = {k: hashlib.sha256(b''.join(open(f'{h}/{f}', 'rb').read() for f in ('textures.py', 'aged.py', 'layout.py', *(q + '_textures.py' for q in OWN[k])))).hexdigest() for k in OWN}; todo = [k for k in OWN if was.get(k) != now[k]]
    if not todo: print('textures unchanged'); sys.exit()
    os.makedirs(f'{o}/png', exist_ok=True); os.makedirs(f'{o}/textures/tallowmound', exist_ok=True)
    with Pool(4) as p: p.map(_part, [(k, o) for k in todo], chunksize=1)
    json.dump(now, open(kf, 'w')); open(f'{o}/textures.key', 'w').write(''.join(now.values())); print('textures made:', *todo)
