"""The twelve paintings as small textures for the castle's one large sheet (tools/sheets.py says where on it each lies, and calls build() here).

Each painting is a file of its own next to this one: TITLE, FRAME, VARIANTS, paint(variant) -> the picture, 0 to 1. Painting one takes half a minute, so they are
painted side by side, and what comes out is kept in build/paintings under the checksum of its file: it is only painted again when its file changes.
Of a second state only the part that differs goes on the sheet. Round its rim it fades into the first state, pixel for pixel, so that no join shows.
The brass plates get their words engraved here, from TITLE: what the plate says is what pointing at the painting says."""
import hashlib, importlib, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__)); FADE = 7; STRONG, HELD = .58, .7  # from how strong a color on the varnish holds it back, and how much of what is above that
def of(name): return importlib.import_module('paintings.' + name)
def _file(out, name, v): return f'{out}/paintings/{name}_{v}-{hashlib.md5(open(f"{HERE}/{name}.py", "rb").read()).hexdigest()[:12]}.png'
def _paint(a):
    out, name, v = a; f = _file(out, name, v); im = np.clip(np.asarray(of(name).paint(v), float), 0, 1); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(f + '.tmp', 'PNG'); os.replace(f + '.tmp', f); return f
def painted(out, name, v=0): return Image.open(_file(out, name, v)).convert('RGB')
def full(out, name, v=0):
    """The picture as it hangs: under an old varnish that holds back what is strong and bright at once, as everything in this house (checks/tone.py). It keeps how light
    each spot is, and only the light of a painted candle is strong enough to be touched by it at all."""
    a = np.asarray(painted(out, name, v)).astype(np.float32); top = a.max(-1, keepdims=True); s = 1 - a.min(-1, keepdims=True) / np.maximum(top, 1); w = np.clip((top / 255 - .36) / .12, 0, 1); w = w * w * (3 - 2 * w)
    k = s - w * np.maximum(s - STRONG, 0) * HELD; return Image.fromarray(np.clip(top - (top - a) * k / np.maximum(s, 1e-6) + .5, 0, 255).astype(np.uint8))
def states(name): import sheets; return 1 + sum(n == name for n, _ in sheets.PATCH)


def build(out):
    import sheets as S
    from textures import dds
    os.makedirs(f'{out}/paintings', exist_ok=True); want = [(out, n, v) for n in S.PAINTINGS for v in range(states(n))]; todo = [a for a in want if not os.path.exists(_file(*a))]; keep = {os.path.basename(_file(*a)) for a in want}
    [os.remove(f'{out}/paintings/{f}') for f in os.listdir(f'{out}/paintings') if f not in keep and f.endswith('.png')]
    if todo:
        from multiprocessing import Pool
        with Pool(min(3, os.cpu_count() or 1), maxtasksperchild=1) as p: [print('painted', os.path.basename(f)) for f in p.imap(_paint, todo, 1)]
    def put(stem, a): Image.fromarray(np.rot90(a, -1) if stem in S.LYING else a).save(f'{out}/png/{stem}.png')  # as it lies on the sheet
    for n in S.PAINTINGS:
        small = [np.asarray(full(out, n, v).resize(S.size(n), Image.LANCZOS)).astype(np.float32) for v in range(states(n))]; put(f'tm_pic_{n}', small[0].astype(np.uint8)); H, W = small[0].shape[:2]
        for v in range(1, len(small)):
            for i, (x, y, w, h) in enumerate(S.PATCH[n, v]):
                far = lambda k, at, lo, hi: np.minimum(np.where(at > 0, np.arange(k) + .5, 99), np.where(at + k < hi, k - np.arange(k) - .5, 99)); d = np.minimum(far(h, y, 0, H)[:, None], far(w, x, 0, W)[None])  # to the nearest rim, but not to the edge of the canvas
                t = np.clip((d - 1) / FADE, 0, 1)[..., None]; box = slice(y, y + h), slice(x, x + w); put(f'tm_pic_{n}_{v}{"ab"[i]}', (small[0][box] * (1 - t) + small[v][box] * t + .5).astype(np.uint8))
    dds(f'{out}/textures/tallowmound/tm_pic_n.dds', np.full((16, 16, 4), (128, 128, 255, 0), np.uint8), 'BC3'); Image.new('RGB', (16, 16), (128, 128, 255)).save(f'{out}/png/tm_pic_n.png')  # cracks and strokes are painted already: the canvas itself is flat, and it does not shine
    for i, n in enumerate(S.PAINTINGS): plate(out, f'tm_plate_{n}', of(n).TITLE, i, f'tm_plate_{n}' in S.LYING)
    bands(out, S.LYING)


# ---------------------------------------------------------------- the plates, and what is carved on the frames
CAP = 20  # how high a capital is, in pixels. A plate is 25.6 units long and 512 pixels, so that is one unit: 14 mm
def face(cap=CAP):
    "The engraver's letters, so large that a capital is that high."
    from house_textures import fnt
    px = cap
    while fnt(px).getbbox('H')[3] - fnt(px).getbbox('H')[1] < cap: px += 1
    return fnt(px)
def words(text, w, h):
    "Where the letters are, 0 to 1, and how far they reach from side to side."
    from PIL import ImageDraw
    f = face(); q = 1.; wide = lambda: sum(f.getlength(c) + q for c in text) - q; im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); x = (w - wide()) / 2; a = f.getbbox('H'); y = (h - (a[3] - a[1])) / 2 - a[1]
    for c in text: d.text((x, y), c, 255, font=f); x += f.getlength(c) + q
    return np.asarray(im) / 255., wide()
def relief(n, turned):
    "A relief for a picture that lies on its side: what was a slope to the right is one downwards now."
    return np.stack([np.rot90(n[..., 1], -1), 1 - np.rot90(n[..., 0], -1), np.rot90(n[..., 2], -1)], -1) if turned else n
def lay(out, stem, col, high, shine, nk, turned, like=None):
    "Like textures.save, but it may lie on its side. like: what it ages like."
    import aged
    from textures import dds, noise, normal
    col = np.clip(aged.old(like or stem, col, noise), 0, 1); n = relief(normal(high, nk), turned); s = np.broadcast_to(np.clip(shine, 0, 1), high.shape); col, s = (np.rot90(col, -1), np.rot90(s, -1)) if turned else (col, s)
    b = lambda a: (np.asarray(a) * 255 + .5).astype(np.uint8); Image.fromarray(b(col)).save(f'{out}/png/{stem}.png'); Image.fromarray(b(n)).save(f'{out}/png/{stem}_n.png'); n = n.copy(); n[..., 1] = 1 - n[..., 1]; dds(f'{out}/textures/tallowmound/{stem}_n.dds', b(np.dstack([n, s])), 'BC3')
def plate(out, stem, text, seed, turned):
    "A strip of old brass, held by two screws, a fine line round it and the title in the middle. The letters are cut deep and hold the dark."
    import sheets
    from textures import mix, noise, rgb, smooth
    w, h = sheets.SMALL; y, x = np.mgrid[0:h, 0:w] + .5; n, m = (noise(512, b, 90 + seed, 1 if b < 2 else 6, 60 if b < 2 else 160)[:h, :w] for b in (1.6, 1.1)); L, wide = words(text, w, h); assert wide < w - 76, text
    rim = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)); line = np.exp(-((rim - 7) / 1.1) ** 2); hole = np.minimum(np.hypot(x - 20, y - h / 2), np.hypot(x - w + 20, y - h / 2)); a = np.radians(35 + 50 * (x > w / 2) + seed * 31); slot = np.abs((x - np.where(x < w / 2, 20, w - 20)) * np.sin(a) + (y - h / 2) * np.cos(a))
    screw = smooth(hole, 7.2, 6.2); cut = screw * smooth(slot, 1.7, 1.); dark = ndi.gaussian_filter(L, 2.2); rubbed = np.exp(-((y - h / 2) / (h * .33)) ** 2)
    c = mix(rgb('a9843c'), rgb('e6bf6e'), np.clip(.42 + .3 * rubbed + n * .16 + m * .07, 0, 1)); old = np.clip(.5 * smooth(rim, 9, 0) + .55 * dark * (1 - L) + .35 * np.exp(-((hole - 8) / 2.) ** 2) + np.clip(n - .9, 0, 1) * .3, 0, .8); c = mix(c, rgb('4a3a1c'), old); c = mix(c, rgb('5a4724'), line * .75); c = mix(c, rgb('b99a5a'), screw * .5)
    c = mix(c, rgb('150f07'), np.clip(L * 1.08 + cut, 0, 1)); lay(out, stem, c, smooth(rim, 0, 4) * .9 - L * .8 - line * .3 + screw * .5 - cut * .7 + m * .02, .55 * (1 - L) * (1 - old * .7) * (.85 + .1 * m), 5, turned, 'tm_gold')
def bands(out, LYING):
    "Three strips that run round the frames: laurel in gilded plaster, oak leaves cut into oak, and a gold line painted on black. Each runs on from end to end."
    from textures import mix, noise, rgb, smooth
    w, h = 512, 64; y, x = np.mgrid[0:h, 0:w] + .5; n, m = (np.asarray(noise(512, b, 70, 2, 90))[:h] for b in (1.5, .9)); v = (y - h / 2) / (h / 2); ends = np.minimum(y, h - y)
    def leaf(cx, cy, a, l, b, wrap=w):
        dx = (x - cx + wrap / 2) % wrap - wrap / 2; dy = y - cy; p, q = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a); t = np.clip(p / l, 0, 1); half = b * np.sin(np.pi * t ** .8) ** .9; inside = (p > 0) & (p < l); r = np.where(inside, np.clip(1 - np.abs(q) / np.maximum(half, 1e-3), 0, 1), 0)
        return np.sqrt(r) * (.6 + .4 * t) * (1 - .45 * np.exp(-(q / 1.5) ** 2))
    # laurel: pairs of leaves one behind the other, a berry between them, a row of beads along the inner edge
    H = np.zeros((h, w)); k = 16
    for i in range(k):
        for s in (-1, 1): H = np.maximum(H, leaf(i * w / k, 27, s * .5, 46, 9.5) * (.9 + .1 * (i % 2)))
        r = np.hypot((x - i * w / k - 30 + w / 2) % w - w / 2, y - 27); H = np.maximum(H, .8 * np.sqrt(np.clip(1 - (r / 4.6) ** 2, 0, 1)))
    bead = np.sqrt(np.clip(1 - (np.hypot((x + 8) % 16 - 8, y - 55) / 6.4) ** 2, 0, 1)); H = np.maximum(H, bead * .8); low = smooth(H, .5, .08); worn_ = np.clip(.5 + n * .5, 0, 1) * smooth(H, .72, .95)
    c = mix(rgb('a67c2c'), rgb('dfb45a'), np.clip(H * .8 + m * .08, 0, 1)); c = mix(c, rgb('4a2c18'), low * .75); c = mix(c, rgb('7a4a2c'), worn_ * .28); lay(out, 'tm_gilt', c, H + m * .02, .7 * (1 - low * .8), 9, 'tm_gilt' in LYING, 'tm_gold')
    # oak leaves and acorns on a wandering stem
    H = np.zeros((h, w)); yy = 32 + 9 * np.sin(x / w * 2 * np.pi * 4); H = np.maximum(H, .55 * np.sqrt(np.clip(1 - (np.abs(y - yy) / 3.2) ** 2, 0, 1)))
    for i in range(8):
        cx = (i + .1) * w / 8; s = 1 if i % 2 else -1; cy = 32 + 9 * np.sin(cx / w * 2 * np.pi * 4)
        for d, a, l, b in ((0, .62, 40, 7.5), (9, 1.05, 20, 5), (15, .15, 24, 5), (24, .95, 15, 4.5)): H = np.maximum(H, leaf(cx + d, cy + s * d * .45, s * a, l, b))
        ax, ay = cx + 44, 32 - s * 13; e = np.hypot(((x - ax + w / 2) % w - w / 2) / 7.5, (y - ay) / 5); H = np.maximum(H, .85 * np.sqrt(np.clip(1 - e ** 2, 0, 1)))
    edge = smooth(ends, 3.5, 6.5) * smooth(ends, 0, 1.5); lip = smooth(ends, 6, 3); H = np.maximum(H * edge, lip * .7); low = smooth(H, .45, .05); grain = .5 + .5 * np.sin(y * .9 + 3 * n + np.sin(x / w * 2 * np.pi) * 2)
    c = mix(rgb('5e3f22'), rgb('8f6638'), np.clip(H * .75 + grain * .16 + m * .06, 0, 1)); c = mix(c, rgb('24160b'), low * .8); lay(out, 'tm_oakleaf', c, H + grain * .03, .35 * (1 - low * .8), 9, 'tm_oakleaf' in LYING)
    # black lacquer, a running wave in leaf gold between two lines, rubbed through in places
    wave = 32 + 8 * np.sin(x / w * 2 * np.pi * 8); d = np.abs(y - wave) / np.sqrt(1 + (8 * 2 * np.pi * 8 / w * np.cos(x / w * 2 * np.pi * 8)) ** 2); g = smooth(d, 2.1, 1.); g = np.maximum(g, smooth(np.abs(ends - 9), 1.8, .9))
    for i in range(16): g = np.maximum(g, smooth(np.hypot((x - (i + .5) * w / 16 + w / 2) % w - w / 2, y - 32 + (5 if i % 2 == 0 else -5)), 2.9, 1.9))
    g = g * np.clip(1.15 - .5 * np.clip(n, 0, 2), 0, 1); c = mix(rgb('2a2224'), rgb('3a3032'), np.clip(.5 + m * .4, 0, 1)); c = mix(c, rgb('d3a64c'), g * .92); lay(out, 'tm_lacquer', c, g * .35 + m * .03, .3 + .4 * g, 5, 'tm_lacquer' in LYING)


if __name__ == '__main__':
    import sys; sys.path.insert(0, os.path.dirname(HERE)); build(sys.argv[1] if len(sys.argv) > 1 else 'build')
