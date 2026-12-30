"""Textures for the western wing: limewash, boards, cloth in everybody's own colour, ice and sky, and two sheets of cards
(everything flat that somebody wrote or painted). All synthesised here."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi

CARDS = ['chalk_bed', 'chalk_linen', 'chalk_smithy', 'chalk_still', 'chalk_cellar', 'chalk_well', 'sampler', 'map0', 'map1', 'map2', 'sum0', 'sum1', 'sum2', 'sum3', 'shutter', 'crate',
         'contract', 'order', 'register', 'damp', 'donot', 'outlines', 'lease', 'invoice', 'invoice_paid', 'pattern', 'letterbox', 'order_signed', 'contract_signed', 'lease_signed', 'tally', 'rules']


def main(out, T):
    S = 1024; noise, smooth, mix, rgb, save = T.noise, T.smooth, T.mix, T.rgb, T.save; T.S = S; os.makedirs(f'{out}/png', exist_ok=True)
    yy, xx = np.mgrid[0:S, 0:S]
    # limewash over old stone: brushed, chalky, thin on the high places
    d, v = T.masonry([5, 4, 5, 4], 203); _, h, _ = T.stone(d, v, 210, '6f6b64', '26241f', '8f8a80'); br = noise(S, .9, 211, 6, 300, (1, 6)); br2 = noise(S, .9, 212, 6, 300, (6, 1)); n = noise(S, 1.6, 213, 1, 40); f = noise(S, .5, 214, 30, 500)
    c = mix(rgb('c3b79d'), rgb('e6dcc4'), np.clip(.55 + br * .10 + br2 * .08 + n * .14, 0, 1)); thin = smooth(noise(S, 1.3, 215, 2, 90) + ndi.gaussian_filter(h, 3, mode='wrap') * 1.2, 1.7, 3.0); c = mix(c, rgb('857d6e'), thin * .55)
    seam = 1 - smooth(d, 0, 9); c = c * (1 - seam[..., None] * .16) * (1 + f[..., None] * .018); save(out, 'tm_lime', c, ndi.gaussian_filter(h, 4, mode='wrap') * .55 + br * .025 + br2 * .02, .12 + 0 * n, nk=6)
    # wide boards, waxed by feet
    W = S // 4; b = xx // W; off = np.array([0, 410, 190, 700])[b]; y2 = (yy + off) % S; g = noise(S, 1.2, 220, 1, 300, (10, 1)); r = noise(S, .8, 221, 4, 300, (7, 1)); pv = np.random.default_rng(22).random(8)[(b * 2 + (y2 > S // 2 + 60))]
    sd = np.minimum(np.minimum(xx % W, W - xx % W), np.minimum(np.abs(y2 - 8), np.abs(y2 - (S // 2 + 60)))); seam = 1 - smooth(sd, 1, 7); ring = np.sin(g * 6 + pv * 17); c = mix(rgb('5d3f25'), rgb('9a7346'), np.clip(.5 + ring * .16 + (pv - .5) * .55 + r * .08, 0, 1))
    nail = np.zeros((S, S)); [nail.__setitem__((slice(int((a - o) % S), int((a - o) % S) + 9), slice(i * W + k, i * W + k + 9)), 1) for i, o in enumerate((0, 410, 190, 700)) for a in (26, 540, 588, 1000) for k in (40, W - 49)]
    wear = smooth(noise(S, 1.6, 223, 1, 12), .2, 1.6); c = mix(c, rgb('b08a5b'), wear * .3); c = mix(mix(c, rgb('1a110a'), seam * .92), rgb('2b2724'), nail * .8); save(out, 'tm_boards', c, ring * .06 - seam * 1.1 + r * .05 - nail * .3, .3 + wear * .18 - seam * .2, nk=5)
    S2 = 512; T.S = S2; yy, xx = np.mgrid[0:S2, 0:S2]
    # dark ribs, adzed
    g = noise(S2, 1.2, 230, 1, 250, (1, 12)); r = noise(S2, .8, 231, 4, 250, (1, 8)); adze = np.abs(((yy + noise(S2, 1.4, 232, 1, 20) * 9) % 42) - 21) / 21; crack = 1 - smooth(np.abs(noise(S2, 1.4, 233, 2, 60, (1, 9))), 0, .05)
    c = mix(rgb('2c1d12'), rgb('5e432b'), np.clip(.48 + np.sin(g * 5) * .2 + r * .12, 0, 1)) * (.86 + .2 * adze[..., None]); save(out, 'tm_timber', mix(c, rgb('0f0906'), crack * .7), np.sin(g * 5) * .08 + adze * .25 - crack * .5, .2 + r * .04, nk=6)
    # brick
    d, v = T.masonry([1] * 6, 240, minw=.2, maxw=.27); c, h, sp = T.stone(d, v, 241, '5f4236', '2c2622', '7f6150', chips=1.5); save(out, 'tm_brick', mix(c, rgb('8f867a'), (1 - smooth(d, 0, 6)) * .6), h, sp * .5, nk=8)
    # weave in any colour: the wing's people are told apart by it
    def weave(nm, a, b, k=8, st=None, seed=0, gl=.08, slub=.1):
        T.S = 256; y, x = np.mgrid[0:256, 0:256]; w = np.sin(x * 2 * np.pi / k) * .5 + .5; u = np.sin(y * 2 * np.pi / k) * .5 + .5; wv = np.where((x // k + y // k) % 2, w, u); n = noise(256, 1.2, 300 + seed, 1, 60); sl = noise(256, .9, 330 + seed, 3, 100, (1, 8))
        c = mix(rgb(a), rgb(b), np.clip(.5 + n * .16 + sl * slub, 0, 1)); c = c if st is None else np.where(((x // 32) % 4 == 1)[..., None] | ((y // 32) % 4 == 1)[..., None], c * .55 + rgb(st) * .45, c); save(out, nm, c * (.76 + .24 * wv[..., None]), wv * .3 + n * .08, gl + 0 * n, nk=3)
    weave('tm_linen', 'b9ab8c', 'ddd2b6', seed=1); weave('tm_starch', 'd6d6d2', 'f3f2ee', 4, seed=2, slub=.03); weave('tm_velvet', '4a0b14', '7c1826', 4, seed=3, gl=.2, slub=.05); weave('tm_black', '14131a', '2a2832', 4, seed=4, slub=.05); weave('tm_ember', '98420f', 'cc6a22', 8, seed=5)
    weave('tm_honey', '9a6a22', 'd09a3e', 8, seed=6); weave('tm_sea', '1b4a5e', '3a7f8e', 8, seed=7); weave('tm_plaid', '5b4334', '7a5d48', 8, 'b8a27a', seed=8); weave('tm_green', '34452f', '56694a', 8, seed=9)
    # quilt: squares cut from everybody's old clothes, gold thread between
    T.S = S2; pal = [rgb(q) for q in ('b9ab8c', '7c1826', '9a6a22', '1b4a5e', '56694a', '4e3f38', 'd6d0c0', '8c3512', '3b3645', '7d6f58')]; g = np.random.default_rng(41); q = g.integers(0, 10, (8, 8)); q[0] = (q[1] + 3) % 10; c = np.zeros((S2, S2, 3)); hh = np.zeros((S2, S2)); u, w = xx % 64, yy % 64; e = np.minimum(np.minimum(u, 63 - u), np.minimum(w, 63 - w))
    for i in range(8):
        for j in range(8): m = (yy // 64 == i) & (xx // 64 == j); a = pal[q[i, j]]; t = (u > w) if (i * 3 + j) % 3 == 0 else np.zeros_like(u, bool); c[m] = np.where(t[..., None], pal[(q[i, j] + 4) % 10], a)[m]
    n = noise(S2, .9, 251, 3, 250); wv = .85 + .15 * np.sin(xx * 1.57) * np.sin(yy * 1.57); hh = np.minimum(e / 14., 1) ** .5; st = (np.abs(e - 4) < 1.2) & (((xx + yy) // 5) % 2 == 0); c = c * (1 + n[..., None] * .08) * wv[..., None] * (.7 + .3 * hh[..., None]); save(out, 'tm_quilt', np.where(st[..., None], rgb('d9b45c'), c), hh * .9 + n * .05, .08 + st * .5, nk=5)
    # fleece, wicker, moss, horn, jet
    f = noise(S2, .8, 260, 8, 250); f2 = noise(S2, 1.3, 261, 2, 40); save(out, 'tm_fleece', mix(rgb('a99c86'), rgb('e8e0cf'), np.clip(.5 + f * .2 + f2 * .2, 0, 1)), f * .3 + f2 * .5, .05 + 0 * f, nk=6)
    T.S = 256; y, x = np.mgrid[0:256, 0:256]; k = 32; a = np.sin(x * np.pi / k); s = np.where((y // 16) % 2, a, -a); rd = np.sin((y % 16) / 16 * np.pi); hh = s * .5 + rd * .5; n = noise(256, 1, 270, 2, 100); save(out, 'tm_wicker', mix(rgb('4c3316'), rgb('b98f4e'), np.clip(.45 + hh * .5 + n * .1, 0, 1)), hh, .2 + 0 * n, nk=7)
    n = noise(256, .8, 271, 4, 120); m = noise(256, 1.4, 272, 1, 20); save(out, 'tm_moss', mix(rgb('1f2f16'), rgb('6d8a3c'), np.clip(.45 + n * .22 + m * .12, 0, 1)), n * .5, .1 + 0 * n, nk=6)
    n = noise(256, 1.2, 273, 2, 100, (1, 5)); rg = np.sin(y * 2 * np.pi / 16 + n * .8); save(out, 'tm_horn', mix(rgb('1c1613'), rgb('6b5a48'), np.clip(.42 + rg * .16 + n * .12, 0, 1)), rg * .3 + n * .1, .5 + 0 * n, nk=5)
    n = noise(256, 1.4, 274, 1, 60); save(out, 'tm_jet', mix(rgb('08080a'), rgb('1e1d24'), np.clip(.4 + n * .2, 0, 1)), n * .04, .95 + 0 * n, nk=3)
    # ice, frost, water, glass, pearl, honey, wine, coals
    n = noise(256, 1.2, 280, 1, 100); cr = 1 - smooth(np.abs(noise(256, 1.3, 281, 2, 40)), 0, .06); save(out, 'tm_ice', mix(mix(rgb('7fa3b8'), rgb('d5e8f2'), np.clip(.5 + n * .25, 0, 1)), rgb('f2fbff'), cr * .6), n * .1 + cr * .2, .95 + 0 * n, nk=4)
    n = noise(S2, 1.5, 282, 2, 60); save(out, 'tm_water', mix(rgb('0a2c33'), rgb('1f6a70'), np.clip(.45 + n * .2, 0, 1)), n * .12, 1 + 0 * n, nk=3)
    n = noise(256, 1.3, 283, 1, 60); save(out, 'tm_bottle', mix(rgb('101c12'), rgb('2f4a2e'), np.clip(.4 + n * .2, 0, 1)), n * .03, 1 + 0 * n, nk=2); save(out, 'tm_crystal', mix(rgb('a9b6bb'), rgb('eef6f8'), np.clip(.55 + n * .25, 0, 1)), n * .05, 1 + 0 * n, nk=3); save(out, 'tm_amber', mix(rgb('a85e0a'), rgb('f0b03a'), np.clip(.5 + n * .25, 0, 1)), n * .05, .9 + 0 * n, nk=2)
    save(out, 'tm_pearl', mix(rgb('c9c4cf'), rgb('fbf6ee'), np.clip(.6 + n * .2, 0, 1)), n * .02, 1 + 0 * n, nk=1); save(out, 'tm_red', mix(rgb('240305'), rgb('5e0a10'), np.clip(.45 + n * .22, 0, 1)), n * .05, .95 + 0 * n, nk=2); save(out, 'tm_soot', mix(rgb('0c0b0b'), rgb('2a2724'), np.clip(.45 + n * .2, 0, 1)), n * .1, .1 + 0 * n, nk=3)
    rb = np.abs(((np.arctan2(x - 128, 300 - y) * 40) % 6) - 3) / 3; save(out, 'tm_fin', mix(rgb('2b8796'), rgb('a5e3e2'), np.clip(1 - y / 300 + (1 - rb) * .25, 0, 1)), (1 - rb) * .5, .8 + 0 * rb, nk=4)
    n = noise(256, 1.1, 284, 2, 100); ck = np.abs(noise(256, 1.2, 285, 2, 40)); hot = 1 - smooth(ck, .04, .5); save(out, 'tm_coal', mix(rgb('17110e'), rgb('3a2c25'), np.clip(.5 + n * .25, 0, 1)) + hot[..., None] * rgb('c2410c') * .8, n * .4 - hot * .2, .1 + 0 * n, nk=6)
    save(out, 'tm_emberglow', np.clip(hot[..., None] * mix(rgb('ff4a08'), rgb('ffc256'), np.clip(hot, 0, 1)), 0, 1), alpha=hot)
    # ---- sky: a hard white day, and the lights. Cards are added to whatever is behind them
    H, W = 256, 512; y, x = np.mgrid[0:H, 0:W]; T.S = 256; big = noise((H, W), 1.7, 290, 1, 12, (1, 2.5)); c = mix(rgb('aebfbf'), rgb('dfe8e4'), np.clip(1 - y / H * .7 + big * .07, 0, 1)); sea = smooth(y / H, .70, .74); c = mix(c, mix(rgb('5f7678'), rgb('9db1b0'), np.clip(.5 + noise((H, W), 1, 291, 3, 120, (9, 1)) * .2, 0, 1)), sea); floe = (smooth(noise((H, W), 1.2, 292, 3, 60, (6, 1)), .6, 1.0) * sea); save(out, 'tm_winday', mix(c, rgb('e8f1ef'), floe) * .62, alpha=np.ones((H, W)))
    def lights(seed, H, W):
        y, x = np.mgrid[0:H, 0:W]; t = 1 - y / H; c = np.zeros((H, W, 3)); rr = np.random.default_rng(seed)
        for k in range(3):
            base = .30 + k * .17 + .06 * np.sin(x / W * 2 * np.pi * (k + 1) + k * 2) + .03 * np.sin(x / W * 2 * np.pi * (3 + k) + k); ht = .34 + .08 * np.sin(x / W * 2 * np.pi * 2 + k * 1.7); u = (t - base) / ht; ray = np.interp(x[0] % W, np.arange(0, W + 1, 4), np.append(z := ndi.gaussian_filter1d(rr.random(W // 4), 1.1, mode='wrap'), z[0]))[None]
            a = np.where(u < 0, np.exp(-(u / .07) ** 2), np.exp(-u * 2.6)) * (.35 + 1.3 * (ray - .3)) * (.9 - k * .22); a = np.clip(a, 0, 1); hue = np.clip(np.maximum(u, 0) * 1.5, 0, 1); c += a[..., None] * mix(rgb('3dff9a'), rgb('8a4bff'), hue) * (.9)
        return np.clip(c, 0, 1)
    c = lights(29, H, W); st = np.zeros((H, W)); g = np.random.default_rng(30); [st.__setitem__((g.integers(0, 180), g.integers(0, W)), g.uniform(.4, 1)) for _ in range(120)]; st = np.clip(ndi.gaussian_filter(st, .7) * 3, 0, 1); hz = np.where((y / H > .72)[..., None], .25 * c[::-1][(np.clip((y / H - .72) * 2.2, 0, .99) * H).astype(int), x], c)
    save(out, 'tm_winnight', np.clip(hz * .75 + st[..., None] * .5 * (y / H < .7)[..., None] + rgb('06101c') * .9, 0, 1), alpha=np.ones((H, W)))
    H, W = 64, 256; c = lights(33, 256, 256)[60:188:2][:H]; y, x = np.mgrid[0:H, 0:W]; e = np.clip(np.minimum(np.minimum(x, W - 1 - x) / 20, np.minimum(y, H - 1 - y) / 12), 0, 1); c = ndi.zoom(c, (H / c.shape[0], W / c.shape[1], 1), order=1)[:H, :W]; save(out, 'tm_aurora', np.clip(c * 1.5, 0, 1) * e[..., None], alpha=e)
    # frost creeping in from the corners of a pane: feathers, not fog
    H = 256; y, x = np.mgrid[0:H, 0:H]; cd = np.minimum(np.minimum(x, H - 1 - x), np.minimum(y, H - 1 - y)) / H; co = np.minimum.reduce([np.hypot(x - a, y - b) for a in (0, H - 1) for b in (0, H - 1)]) / H; T.S = H; f = noise(H, 1, 295, 3, 120); fe = np.abs(np.sin((np.arctan2(y - H / 2, x - H / 2) * 22 + f * 2.2))); fr = np.clip(1 - co / .42 + f * .16, 0, 1) * .8 + np.clip(1 - cd / .07 + f * .3, 0, 1) * .5; fr = np.clip(fr * (.5 + .6 * fe), 0, 1); save(out, 'tm_frostpane', mix(rgb('16302c'), rgb('cfe6ee'), fr) * (.16 + .75 * fr[..., None]), alpha=np.clip(.12 + fr, 0, 1))
    yy, xx = np.mgrid[0:128, 0:128]; rr = np.hypot(xx - 63.5, yy - 63.5) / 64; g = np.clip(1 - rr, 0, 1) ** 1.8; save(out, 'tm_waterglow', np.ones((128, 128, 3)) * rgb('2fd6c8') * g[..., None] * .7, alpha=g * .5)
    # an unfinished tapestry: the hill, seven sleepers, a door with somebody in it, and bare warp where the rest will go
    H, W = 768, 512; T.S = 512; im = Image.new('RGB', (W, H), (52, 44, 60)); dr = ImageDraw.Draw(im); gold = (206, 164, 78); dr.rectangle([0, 0, W, H], fill=(38, 44, 66))
    for i in range(26): a = np.random.default_rng(i).integers(0, [W, 240]); dr.ellipse([a[0], a[1], a[0] + 4, a[1] + 4], fill=(214, 200, 150))
    dr.ellipse([-120, 190, W + 120, 1000], fill=(84, 92, 66)); dr.ellipse([-60, 240, W + 60, 1000], fill=(104, 82, 58)); dr.rectangle([196, 330, 316, 520], fill=(28, 22, 24)); dr.pieslice([196, 270, 316, 390], 180, 360, fill=(28, 22, 24))
    for i, (x0, h0) in enumerate(((60, 96), (112, 84), (160, 100), (352, 100), (400, 96), (448, 64), (256, 116))): c = [(150, 140, 118), (120, 60, 52), (92, 110, 118), (150, 140, 118), (120, 60, 52), (170, 140, 70), (196, 176, 128)][i]; y0 = 500 if i < 6 else 508; dr.polygon([(x0 - 18, y0), (x0 + 18, y0), (x0 + 9, y0 - h0), (x0 - 9, y0 - h0)], fill=c); dr.ellipse([x0 - 9, y0 - h0 - 18, x0 + 9, y0 - h0 + 2], fill=(206, 190, 160))
    for k in range(0, W, 32): dr.polygon([(k, 0), (k + 16, 18), (k + 32, 0)], fill=gold); 
    dr.rectangle([0, 0, 10, 560], fill=gold); dr.rectangle([W - 10, 0, W, 560], fill=gold); a = np.asarray(im.filter(ImageFilter.GaussianBlur(1)), float) / 255; y, x = np.mgrid[0:H, 0:W]; edge = 560 + 26 * np.sin(x * .021) + 9 * np.sin(x * .09); bare = y > edge; warp = (np.sin(x * 2 * np.pi / 8) * .5 + .5); wv = np.sin(x * 2 * np.pi / 6) * np.sin(y * 2 * np.pi / 6); a = np.where(bare[..., None], rgb('b9ab8c') * (.25 + .75 * warp[..., None] ** 3), a * (.86 + .14 * wv[..., None])); hh = np.where(bare, warp * .8, wv * .3); a, hh = np.clip(ndi.zoom(a, (4 / 3, 1, 1), order=1), 0, 1), ndi.zoom(hh, (4 / 3, 1), order=1); save(out, 'tm_tapestry', a, hh, .08 + 0 * hh, nk=4)


def fnt(px, kind='serif'):
    n = dict(serif=('dejavu/DejaVuSerif', 'freefont/FreeSerif'), bold=('dejavu/DejaVuSerif-Bold', 'freefont/FreeSerifBold'), ital=('freefont/FreeSerifItalic', 'liberation/LiberationSerif-Italic'), sans=('dejavu/DejaVuSans', 'freefont/FreeSans'), obl=('freefont/FreeSansOblique', 'liberation/LiberationSans-Italic'))[kind]
    for f in n:
        if os.path.exists(p := os.environ.get('TM_SHARE', '/usr/share') + f'/fonts/truetype/{f}.ttf'): return ImageFont.truetype(p, px)
    raise FileNotFoundError('fonts-dejavu-core and fonts-freefont-ttf are needed')


def hand(im, text, box, px, fill, kind='obl', jit=1.5, seed=0, line=1.25, align='l'):
    """Lettering with a wobble, so it reads as somebody's hand."""
    g = np.random.default_rng(seed); x0, y0, x1, y1 = box; L = []
    f = fnt(px, kind)
    for para in text.split('\n'):
        w = ''; 
        for t in para.split(' '):
            if f.getlength((w + ' ' + t).strip()) > x1 - x0 and w: L.append(w); w = t
            else: w = (w + ' ' + t).strip()
        L.append(w)
    y = y0
    for l in L:
        x = x0 if align == 'l' else (x0 + x1 - f.getlength(l)) / 2
        for ch in l:
            t = Image.new('L', (px * 2, px * 2)); ImageDraw.Draw(t).text((px * .5, px * .3), ch, 255, font=f); t = t.rotate(g.normal(0, 2.2 * jit), Image.BICUBIC); im.paste(fill, (int(x - px * .5), int(y - px * .3 + g.normal(0, .5 * jit))), t); x += f.getlength(ch)
        y += px * line
    return y


def cards(out, T):
    N = 512; g = np.random.default_rng(77); T.S = N; noise, smooth, mix, rgb = T.noise, T.smooth, T.mix, T.rgb; I = {}
    def paper(seed=0, a='b89c69', b='dcc79a'): n = noise(N, 1.3, 400 + seed, 1, 200); y, x = np.mgrid[0:N, 0:N]; e = np.minimum(np.minimum(x, N - 1 - x), np.minimum(y, N - 1 - y)); c = mix(rgb(a), rgb(b), np.clip(.55 + n * .2, 0, 1)); c = mix(c, rgb('6b4f2a'), np.clip(1 - e / 26 + n * .1, 0, 1) * .5); return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))
    def plaster(seed): n = noise(N, 1.3, 430 + seed, 1, 200); f = noise(N, .7, 440 + seed, 10, 250); return Image.fromarray((np.clip(mix(rgb('4b443c'), rgb('6d6459'), np.clip(.5 + n * .22 + f * .06, 0, 1)), 0, 1) * 255).astype(np.uint8))
    def chalky(im, base, seed):  # break the strokes up, as chalk on a rough wall does
        a, b = np.asarray(im, float), np.asarray(base, float); n = noise(N, .5, 460 + seed, 20, 250); k = np.clip(.72 + n * .3, .15, 1)[..., None]; return Image.fromarray((b + (a - b) * k).astype(np.uint8))
    W, S_ = (232, 228, 214), (196, 190, 176)
    for i, (k, big, small) in enumerate((('chalk_bed', 'BEDCHAMBER.\nNot needed.\nI have a bed.', 'If opened, she comes with it.\nRead the small print. I didn\'t.'), ('chalk_linen', 'LINEN.\nShe asked me\nto shut it.', 'She had a backlog.'), ('chalk_smithy', 'SMITHY.\nCold since before\nthe roads.', 'She\'ll want paying.'),
            ('chalk_still', 'STILLROOM.\nSmells of bees.', 'Leave the crate at the door,\nsame as ever.'), ('chalk_cellar', 'CELLAR.\nLet to a tenant. Paid up.\nDon\'t knock.', 'Don\'t open the long box. She said\nso herself and I\'ve no cause to think\nshe\'s stopped meaning it.'), ('chalk_well', 'WELL.\nSweet water,\nnever drawn.', 'Something in it sings on wet nights.\nI leave the lid a finger open.\nDon\'t lean over.'))):
        b = plaster(i); im = b.copy(); px = 58 if max(len(l) for l in big.split('\n')) < 15 else 40; y = hand(im, big, (34, 40, 490, 500), px, W, 'sans', 2.2, i); hand(im, small, (38, y + 22, 490, 500), 27, S_, 'obl', 1.6, i + 50); I[k] = chalky(im, b, i)
    # Eira's sampler, in cross stitch
    im = Image.new('RGB', (N, N), (205, 193, 164)); d = ImageDraw.Draw(im)
    t = Image.new('L', (64, 64)); q = ImageDraw.Draw(t)
    for j, l in enumerate(('FINISHED,', 'NOT UN-', 'COMFORT-', 'ABLE')): q.text((32, 9 + j * 12), l, 255, font=fnt(10, 'sans'), anchor='ma')
    a = np.asarray(t) > 110
    for y in range(64):
        for x in range(64):
            c = (158, 34, 40) if a[y, x] else (188, 148, 62) if (y in (3, 60) or x in (2, 61)) and (x + y) % 2 else (70, 96, 66) if (y in (5, 58) and x % 4 < 2) else None
            if c: X, Y = x * 8, y * 8; d.line([X + 1, Y + 1, X + 6, Y + 6], c, 2); d.line([X + 6, Y + 1, X + 1, Y + 6], c, 2)
    I['sampler'] = im
    # Azhkarra's campaign map of the wing. The dust advances, is thrown back, regroups
    import layout as L
    wing = {k: r for k, r in L.REGIONS.items() if r[6] == 3}; X = lambda x: 24 + (x + 2180) / 1450 * 464; Y = lambda y: 470 - (y - 730) / 2160 * 440
    for k in range(3):
        im = paper(k); d = ImageDraw.Draw(im); [d.rectangle([X(r[0]), Y(r[3]), X(r[1]), Y(r[2])], outline=(52, 38, 26), width=3) for r in wing.values()]; r = np.random.default_rng(90 + k); red = (150, 24, 20)
        for (x, y), n in (((-1150, 1850), (3, 1, 2)[k]), ((-1000, 2300), (2, 0, 1)[k]), ((-1700, 1500), (4, 2, 3)[k]), ((-2050, 1100), (6, 6, 7)[k]), ((-1300, 2300), (2, 1, 2)[k])): [d.ellipse([X(x) + a - 5, Y(y) + b - 5, X(x) + a + 5, Y(y) + b + 5], fill=red) for a, b in r.integers(-26, 26, (n, 2))]
        for (a, b), (c, e) in ((((-930, 2430), (-1100, 1900)), ((-1100, 1700), (-1450, 1500)), ((-1200, 1500), (-1300, 1000))) if k == 1 else (((-1700, 1200), (-1300, 1450)), ((-1650, 1700), (-1350, 1700))) if k == 2 else (((-930, 2430), (-1100, 2000)),)): p, q = np.array([X(a), Y(b)]), np.array([X(c), Y(e)]); u = (q - p) / np.linalg.norm(q - p); w = np.array([-u[1], u[0]]); d.line([*p, *q], (30, 40, 90) if k < 2 else red, 5); d.polygon([tuple(q + u * 10), tuple(q - u * 8 + w * 9), tuple(q - u * 8 - w * 9)], fill=(30, 40, 90) if k < 2 else red)
        hand(im, ('THE DUST HOLDS THE NORTH', 'DRIVEN BACK. IT WILL REGROUP.', 'IT HAS REGROUPED.')[k], (24, 14, 500, 60), 22, (40, 26, 18), 'bold', .4, k); I[f'map{k}'] = im
    # Gudrun's sum, on the wall by the forge
    for k, (a, b, c) in enumerate((('9 septims', '+ interest', '= 41,776\nand a goat'), ('9 septims', '+ interest', '= 41,777\nand a goat'), ('9 septims', '+ interest', '= STILL\nand a goat'))): bs = plaster(20 + k); im = bs.copy(); y = hand(im, a + '\n' + b, (50, 60, 480, 300), 58, W, 'sans', 2.4, 30 + k); d = ImageDraw.Draw(im); d.line([50, y + 6, 430, y + 12], W, 7); hand(im, c, (50, y + 34, 480, 500), 62, W, 'bold', 2.2, 40 + k); I[f'sum{k}'] = chalky(im, bs, 20 + k)
    bs = plaster(25); im = bs.copy(); d = ImageDraw.Draw(im); [d.line([40, y, 470, y + g.integers(-20, 20)], (112, 104, 94), 46) for y in range(60, 480, 52)]; hand(im, 'PAID.', (60, 190, 480, 400), 130, W, 'bold', 2, 44); I['sum3'] = chalky(im, bs, 25)
    # a shutter somebody painted a view on. It is a view of a wall
    im = Image.new('RGB', (N, N), (92, 88, 80)); d = ImageDraw.Draw(im)
    for r in range(7):
        for c in range(-1, 5): x = c * 118 + (r % 2) * 58; q = g.integers(-12, 12); d.rounded_rectangle([x + 4, r * 74 + 5, x + 112, r * 74 + 70], 8, fill=(122 + q, 116 + q, 104 + q))
    d.rectangle([0, 0, N, 26], fill=(64, 92, 110)); d.rectangle([0, 0, 30, N], fill=(86, 62, 40)); d.rectangle([N - 30, 0, N, N], fill=(86, 62, 40)); d.rectangle([0, N - 30, N, N], fill=(86, 62, 40)); d.rectangle([244, 0, 268, N], fill=(86, 62, 40)); d.line([90, 480, 96, 400, 84, 360], (58, 92, 48), 5); [d.ellipse([x - 9, y - 7, x + 9, y + 7], fill=(66, 110, 54)) for x, y in ((90, 400), (78, 372), (100, 380), (86, 352))]; I['shutter'] = im.filter(ImageFilter.GaussianBlur(1.1))
    w = plaster(70); q = np.asarray(w, float) * [1.3, .95, .62]; w = Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)); im = w.copy(); hand(im, 'SALLOW\n& DAUGHTER', (30, 150, 490, 400), 76, (26, 14, 8), 'bold', .5, 3, align='c'); d = ImageDraw.Draw(im); [d.ellipse([256 - r, 90 - r, 256 + r, 90 + r], outline=(26, 14, 8), width=6) for r in (44, 30)]; I['crate'] = im
    ink, sharp = (44, 30, 20), (30, 18, 40)
    def doc(k, head, body, seed, tail=None, tailc=sharp, px=20, sign=None): im = paper(seed); y = hand(im, head, (40, 30, 474, 110), 25, ink, 'bold', .4, seed, align='c'); y = hand(im, body, (42, y + 12, 474, 480), px, ink, 'ital', .5, seed + 1); y = hand(im, tail, (42, y + 8, 474, 500), px + 1, tailc, 'obl', 1.2, seed + 2) if tail else y; sign and ImageDraw.Draw(im).line([(sign + a, y + b - 12) for a, b in ((0, 0), (18, -24), (28, 4), (50, -18), (64, -2), (110, -10))], (20, 20, 60), 4); I[k] = im; return im
    con = 'One. The Servant shall keep the Warden\'s chambers in good order until they are clean.\nTwo. "Clean" shall mean free of dust.\nThree. The chambers are in a barrow.\nFour. No blood within the house.\nFive. Not to be touched, thanked or tipped.\nNine. A seemly mortal aspect.\nEleven. Adequate quarters.'
    doc('contract', 'SUMMONS AND TERMS', con, 1, 'IT IS A CUPBOARD. I HAVE MEASURED IT.\nDismissed with thanks: ________'); im = doc('contract_signed', 'SUMMONS AND TERMS', con, 1, 'IT IS A CUPBOARD. I HAVE MEASURED IT.\nDismissed with thanks: ________', sign=280)
    od = 'For: the Warden, Tallowmound.\nSeven tallow, slow, monthly. Leave the crate at the door. Do not go in.\nTwo for the Warden\'s own use.\nOne, plain, for the cellar step.\nAccount: never once paid late. Never once paid.\nTerms: in kind.'
    doc('order', 'SALLOW & DAUGHTER', od, 5, 'And one for the house. M.S.\nAgreed: ________'); doc('order_signed', 'SALLOW & DAUGHTER', od, 5, 'And one for the house. M.S.\nAgreed: ________', sign=130)
    doc('register', 'THE REGISTER', 'HAKKELD, Jarl. Nine days. Surprised.\nSIGGA. Twice. The long seam, redone.\nHALDREK. The neck. (Nine times.)\nBRUNN. Considerable.\nBRUNN. See above.\nTHE LITTLE THANE. Declined.\nHONOR GUARD, two. None.\nE. GOLDSEAM. Own work.', 9, '__________________________', ink)
    n = noise(N, 1.5, 480, 1, 30); im = paper(12, '9aa08c', 'c6cbb6'); a = np.asarray(im, float); a = a * (.82 + .12 * np.clip(n, -1, 1)[..., None]); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); [hand(im, 'mm nun mmu nm unm', (60, y, 460, y + 40), 24, (128, 138, 136), 'ital', 3, y) for y in range(110, 420, 48)]; I['damp'] = im.filter(ImageFilter.GaussianBlur(5))
    c, h, sp = T.stone(np.full((N, N), 60.), np.full((N, N), .5), 490, '5a5a5c', '2a2a2c', '7a7a7c'); a, dep = T.carved('DO NOT', N, 256, 118); f = np.zeros((N, N)); f[128:384] = dep; I['donot'] = Image.fromarray((np.clip(mix(c, rgb('101012'), np.clip(f, 0, 1) * .85), 0, 1) * 255).astype(np.uint8))
    im = plaster(60); d = ImageDraw.Draw(im); W2 = (206, 200, 186)
    for i, x in enumerate(range(40, 480, 74)): y = 60 + (i % 2) * 20; d.rounded_rectangle([x + 10, y + 60, x + 22, y + 330], 6, outline=W2, width=5); [lambda: d.rounded_rectangle([x - 14, y, x + 46, y + 62], 10, outline=W2, width=5), lambda: d.ellipse([x - 10, y - 4, x + 42, y + 62], outline=W2, width=5), lambda: d.polygon([(x - 6, y + 60), (x + 16, y - 20), (x + 38, y + 60)], outline=W2, width=5)][i % 3]()
    I['outlines'] = im
    ls = 'Between the WARDEN OF TALLOWMOUND, the Landlord, and the LADY QUINTILLA, of the Order, the Tenant.\nQuiet enjoyment of the cellar and of the long box therein for ninety-nine years, twice renewable.\nRent: one bottle yearly.\nThe Landlord shall not knock.\nThe Landlord shall not open the long box, nor ask.'
    doc('lease', 'A LEASE, 3E 389', ls, 14, 'And the use of the hall fire, evenings. Q.\nAgreed: ________', (80, 80, 84)); doc('lease_signed', 'A LEASE, 3E 389', ls, 14, 'And the use of the hall fire, evenings. Q.\nAgreed: ________', (80, 80, 84), sign=130)
    iv = 'To: HAKKELD, JARL. From: GUDRUN, smith.\nOne swinging blade. Delivered.\nOne bed of spears. Delivered.\nOne wall of darts. Delivered.\nOne oil-fall, with lamp. Delivered.\nOne dropping gate. Delivered.\nOne knocker. Not begun.\nOWED: nine septims and a goat.\nPAID:'
    doc('invoice', 'INVOICE', iv, 18, 'They gave the goat a statue.'); im = doc('invoice_paid', 'INVOICE', iv, 18, 'They gave the goat a statue.'); hand(im, 'PAID. H.', (50, 230, 500, 400), 84, (60, 8, 8), 'bold', 2.5, 5)
    im = paper(22); d = ImageDraw.Draw(im); hand(im, 'PATTERNS', (40, 24, 470, 80), 30, ink, 'bold', .4, 6, align='c'); d.polygon([(120, 110), (230, 110), (260, 200), (232, 210), (236, 400), (114, 400), (118, 210), (90, 200)], outline=ink, width=4); d.line([175, 110, 175, 400], ink, 3); d.polygon([(320, 110), (430, 110), (440, 220), (400, 240), (410, 330), (340, 330), (350, 240), (310, 220)], outline=ink, width=4); [d.line([x, 420, x + 10, 420], (150, 30, 30), 4) for x in range(90, 440, 18)]; I['pattern'] = im
    im = paper(26, 'c4b28a', 'e6d8b4'); d = ImageDraw.Draw(im); d.line([20, 60, 256, 270, 492, 60], (120, 96, 60), 5); d.ellipse([216, 226, 296, 306], fill=(120, 18, 26)); I['letterbox'] = im
    im = plaster(62); d = ImageDraw.Draw(im); [d.line([40 + (i % 12) * 36 + (i % 6) * 3, 50 + i // 12 * 60, 44 + (i % 12) * 36, 90 + i // 12 * 60], W, 5) for i in range(84)]; I['tally'] = chalky(im, plaster(62), 62)
    im = paper(31); y = hand(im, 'RULES OF THE HOUSE,\nAS AMENDED', (40, 26, 474, 110), 27, ink, 'bold', .4, 31, align='c'); y = hand(im, 'One to Five. As before. See the Ledger.\nSix. Wipe your feet. A.\nSeven. Bring thread. E.\nEight. Mind what you do by candlelight. M.\nNine. Pay the smith. G.\nTen. Knock. Q.\nEleven. Leave the lid off. L.', (46, y + 12, 474, 430), 22, ink, 'ital', .5, 32)
    d = ImageDraw.Draw(im); hand(im, 'Twelve. Come home.', (110, 432, 474, 474), 26, (150, 104, 22), 'obl', .6, 33); [d.line([(96 + k * 11, 476 + (k % 2) * 2), (102 + k * 11, 475)], (176, 128, 40), 3) for k in range(29)]; I['rules'] = im
    for s in range(2):
        A = Image.new('RGB', (2048, 2048))
        for i, k in enumerate(CARDS[s * 16:s * 16 + 16]): A.paste(I[k], (i % 4 * N, i // 4 * N))
        a = np.asarray(A, float) / 255; T.save(out, f'tm_cards{s}', a, a.mean(-1) * .12, .1 + 0 * a[..., 0], nk=3)
