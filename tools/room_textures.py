"""What each of the six rooms is made of, in the colours of whoever lives there: its wood, its painted plaster, a border, a figured
silk, a carpet, a hanging and a painted ceiling. Drawn here from numbers; nothing is taken from anywhere.
Order as everywhere: 0 linen, 1 bedchamber, 2 stillroom, 3 smithy, 4 cellar, 5 well."""
import math
import numpy as np
from PIL import Image, ImageDraw
import hall_textures as HT

WOOD = {'walnut': ('4a2f1f', '20130c', '7c5535'), 'birch': ('d3c6a8', '9a865f', 'f0e6cd'), 'pine': ('96682f', '5a3917', 'c79a56'), 'scorch': ('30251e', '110c09', '574334'), 'ebony': ('1f1516', '080506', '40282a'), 'drift': ('95a29d', '5f6d6a', 'cad4cd')}
PLASTER = (('dcd6c8', '7f93ab', 0), ('2a3754', 'b4c0d2', 1), ('cbc89c', '557a38', 2), ('ab7e5e', '4a2216', 3), ('5b1922', 'b48d4a', 4), ('b9d2cd', '2b7883', 5))
BORDER = (('8296ad', 'c9a050'), ('131c2f', 'b9c4d6'), ('3b5a2e', 'd6b352'), ('2a2422', 'd0732c'), ('110b0f', 'c39c50'), ('1c5b68', 'dbe9e2'))
DAMASK = (('93a5b9', 'cbd4dc', 'c9a050'), ('1a2646', '35497a', 'b4bccb'), ('4b6638', '7a955a', 'd0ad4c'), ('63290f', '98502a', '2a1c18'), ('470c17', '7a1d2e', 'b08a48'), ('2a7680', '5fabaa', 'dce8e2'))
CARPET = (('8fa0b4', 'cbb68a', '5a6b80', 'b98c3e', 'f0e8d4'), ('1a2540', '3f5480', '0d1424', 'aab4c6', 'dfe4ea'), ('4d6a3a', 'a8702a', '2c3f22', 'd0a848', 'e8dfb8'), ('7a3418', '2c2a2c', '3a1c10', 'c88038', 'd8b890'), ('5a0f1c', '1a1014', '2c0a10', 'b8914c', 'd8c2a8'), ('2a7a86', '8fc0b8', '164a56', 'c8d8c8', 'eef4ee'))


def grain(T, S=1024):
    noise, smooth = T.noise, T.smooth; yy, xx = np.mgrid[0:S, 0:S]; fig = noise(S, 2.0, 1401, 1, 30, (7, 1)); y2 = yy.astype(float)
    for kx, ky, r in ((330, 200, 56), (700, 640, 40), (120, 850, 30)): d = np.hypot((xx - kx) * .30, yy - ky); y2 += np.sign(yy - ky) * r * np.exp(-(d / r) ** 2) * .5
    ring = .5 + .5 * np.sin(2 * math.pi * (y2 / S * 11 + fig * 1.3)); return ring, noise(S, .8, 1403, 20, 400, (26, 1)), smooth(noise(S, .5, 1404, 60, 500, (22, 1)), .9, 2.2) * (.3 + .7 * ring)


def motif(k, a, b, r, t, smooth, q):
    "One stencil in the middle of its square, 0..1. a, b: from the middle; r, t: the same as distance and angle."
    s = lambda d, w=4.: smooth(-d, -w, 0)
    if k == 0:   # a rose sewn from one thread, and the thread going on to the next
        p = s(np.abs(r - 30 - 9 * np.cos(5 * t))- 2.5); p = np.maximum(p, s(np.abs(r - 15 - 4 * np.cos(5 * t + 2)) - 2)); return np.maximum(p, s(np.abs(b - 34 * np.sin(a / q * 2 * math.pi)) - 1.6) * (r > 46))
    if k == 1: return np.maximum(s(r - 11 - 20 * np.abs(np.cos(2 * t)) ** 9), np.maximum(s(np.hypot(np.abs(a) - q * .25, np.abs(b) - q * .2) - 4), s(np.hypot(a - q * .36, b + 26) - 3)))  # stars, a big one and small ones
    if k == 2:   # a sprig with leaves to both sides
        p = s(np.abs(a - 7 * np.sin(b * .05)) - 2.) * (np.abs(b) < 62)
        for j in range(-2, 3):
            for sg in (-1, 1): u, v = a - sg * 19, b - j * 25 + 8; c_, s_ = math.cos(.6), math.sin(.6) * sg; p = np.maximum(p, s(np.hypot((u * c_ + v * s_) / 1., (v * c_ - u * s_) * 2.1) - 15))
        return p
    if k == 3:   # a knot of four rings
        p = 0.
        for x0, y0 in ((-17, 0), (17, 0), (0, -17), (0, 17)): p = np.maximum(p, s(np.abs(np.hypot(a - x0, b - y0) - 21) - 3.))
        return np.maximum(p, s(np.abs(np.abs(a) + np.abs(b) - 62) - 2.5))
    if k == 4:   # a lily in a lozenge
        p = s(np.hypot(a / .55, (b + 14) / 1.4) - 17); p = np.maximum(p, s(np.abs(np.hypot(np.abs(a) - 20, b + 8) - 15) - 4.) * (b < 4)); p = np.maximum(p, s(np.maximum(np.abs(a) - 22, np.abs(b - 8) - 3.5))); p = np.maximum(p, s(np.maximum(np.abs(a) * 1.2 + (b - 34) * .5 - 6, np.abs(b - 22) - 14)))
        return np.maximum(p, s(np.abs(np.abs(a) / (q / 2) + np.abs(b) / (q / 2) - 1) * q / 2.9 - 1.6))
    y = b + 13 * np.cos(a / q * 4 * math.pi); return np.maximum(s(np.abs(y - 40) - 2.4), np.maximum(s(np.abs(y - 56) - 1.4), s(np.abs(np.hypot(a, b + 22) - 20) - 2.2) * (b < -14)))  # waves, with a shell riding on them


def main(out, T):
    noise, smooth, mix, rgb, save = T.noise, T.smooth, T.mix, T.rgb, T.save; S = T.S = 1024; yy, xx = np.mgrid[0:S, 0:S]
    ring, fine, pore = grain(T); h = -pore * .10 + ring * .03 + fine * .015
    for n, (nm, (a, b, c_)) in enumerate(WOOD.items()):
        k = {'birch': .5, 'drift': 1.3, 'ebony': .45}.get(nm, 1.); c = mix(rgb(a) * np.ones((S, S, 1)), rgb(c_), np.clip((ring ** 2 * .42 + .1 + fine * .09), 0, 1)); c = mix(c, rgb(b), np.clip((pore * .75 + (1 - ring) ** 4 * .28) * k, 0, 1)); sp = np.clip((.35 + ring * .2 - pore * .25) * {'drift': .4, 'ebony': 1.9, 'birch': 1.2}.get(nm, 1.), 0, 1)
        if nm == 'scorch': c = mix(c, rgb('0b0807'), smooth(noise(S, 1.5, 1410, 1, 24), .4, 1.6) * .7)
        if nm == 'drift': c = mix(c, rgb('e6ebe4'), smooth(noise(S, 1.5, 1411, 1, 30, (5, 1)), .5, 1.5) * .55)
        if nm not in ('walnut', 'birch'): save(out, 'tm_' + nm, c); save(out, f'tm_{nm}v', c.transpose(1, 0, 2))
        if nm == 'birch': save(out, 'tm_birch', c, h, sp, nk=5); save(out, 'tm_birchv', c.transpose(1, 0, 2), h.T, sp.T, nk=5)
        # folded panels, one for each wood
        u = (xx / S * 4) % 1; v = yy / S; f = np.abs(np.sin(u * math.pi * 3)) ** .6 * (1 - .8 * (np.abs(u - .5) > .46)); tip = .06 + .03 * np.sin(u * math.pi * 3) ** 2; inside = smooth(np.minimum(v, 1 - v), tip - .012, tip); f = f * inside
        c = mix(rgb(a) * np.ones((S, S, 1)), rgb(c_), np.clip(f * .8 + fine.T * .08, 0, 1)); c = mix(c, rgb(b), np.clip((1 - f) * inside * .5 + pore.T * .3 * k + (1 - inside) * .2, 0, 1)); save(out, 'tm_fold_' + nm, c.reshape(512, 2, 512, 2, 3).mean((1, 3)))
    K = T.S = 256; br = noise((K, K), .9, 1460, 4, 120, (1, 9)); pat = noise((K, K), 1.7, 1461, 1, 20); c = mix(rgb('8a4a2a') * np.ones((K, K, 1)), rgb('c97f52'), np.clip(.45 + br * .2 + pat * .12, 0, 1)); save(out, 'tm_copper', mix(c, rgb('5a7a64'), smooth(pat, 1.3, 2.4) * .5)); T.S = S
    # ---- painted plaster: an old colour, one stencil each, rubbed thin where shoulders pass
    q = 256; a, b = (xx + (yy // q % 2) * q // 2) % q - q / 2, yy % q - q / 2; r, t = np.hypot(a, b), np.arctan2(b, a); gr = noise(S, 1.6, 1425, 1, 60); crack = 1 - smooth(np.abs(noise(S, 1.4, 1429, 1, 40)), 0, .010); worn = smooth(noise(S, 1.5, 1420, 1, 90), -1.1, .5); blot = noise(S, 2.0, 1431, 1, 9)
    for i, (base, ink, k) in enumerate(PLASTER):
        a_, b_ = (a, b) if k not in (0, 5) else (xx % q - q / 2., b); r_, t_ = np.hypot(a_, b_), np.arctan2(b_, a_)
        p = motif(k, a_, b_, r_, t_, smooth, q); c = mix(rgb(base) * (1 + gr[..., None] * .035 + blot[..., None] * .03), rgb(ink), p * worn * .8); c = mix(c, rgb(base) * .45, crack * .35)
        if i == 0: save(out, 'tm_plaster_r0', c, gr * .05 - crack * .08, np.full((S, S), .12), nk=4)
        else: save(out, f'tm_plaster_r{i}', c)
    # ---- borders: a running vine for some, a wave or a chain for others
    H = 128; y, x = np.mgrid[0:H, 0:S]; T.S = S; gn = noise((H, S), 1.6, 1433, 1, 60)
    for i, (g_, f_) in enumerate(BORDER):
        k = 64; m = (x % k) - k / 2.; v = y - 64.; e = smooth(-np.abs(np.minimum(y, H - 1 - y) - 9.), -4, -2)
        p = {0: lambda: np.maximum(smooth(-np.abs(v - 24 * np.sin(x / S * 2 * math.pi * 16)), -4, -2), smooth(-(np.hypot(m, np.abs(v) - 24 * 0) - 7), -2, 0)), 1: lambda: smooth(-(np.hypot(m, v) - 6 - 22 * np.abs(np.cos(2 * np.arctan2(v, m))) ** 8), -3, 0), 2: lambda: np.maximum(smooth(-np.abs(v), -4, -2), smooth(-(np.hypot((np.abs(v) - 18) * .8, m - 4 * np.sign(v)) - 13), -3, 0)),
             3: lambda: np.maximum(smooth(-np.abs(np.abs(v) - 26 * np.abs(np.cos(x / k * math.pi))), -5, -3), smooth(-(np.hypot(m, v) - 7), -2, 0)), 4: lambda: smooth(-np.abs(np.abs(m) / 32 + np.abs(v) / 34 - .8) * 32, -5, -3) + smooth(-(np.hypot(m, v) - 8), -2, 0), 5: lambda: np.maximum(smooth(-np.abs(v - 16 * np.cos(x / k * 2 * math.pi) + 8), -5, -3), smooth(-np.abs(v - 16 * np.cos(x / k * 2 * math.pi) - 10), -3, -1))}[i]()
        p = np.clip(np.maximum(p, e), 0, 1); c = mix(rgb(g_) * (1 + gn[..., None] * .06), rgb(f_), p)
        if i == 0: save(out, 'tm_border_r0', c, gn * .03, .2 + p * .4, nk=4)
        else: save(out, f'tm_border_r{i}', c)
    # ---- figured silk: an ogee net with a fruit in every mesh. The figure lies the other way to the ground, so it shines differently
    K = 512; T.S = K; y, x = np.mgrid[0:K, 0:K]; w_, h_ = 256, 256
    def ogee(x0, y0): a, b = (x + x0) % w_ - w_ / 2, (y + y0) % h_ - h_ / 2; return a, b
    p = np.zeros((K, K)); line = np.zeros((K, K))
    for x0, y0 in ((0, 0), (128, 128)):
        a, b = ogee(x0, y0); e = np.abs(a) - 64 * (1 + np.cos(b / h_ * 2 * math.pi)) ; line = np.maximum(line, smooth(-np.abs(e), -9, -5) * (np.abs(b) < 128)); r, t = np.hypot(a, b * .8), np.arctan2(b * .8, a)
        p = np.maximum(p, smooth(-(r - 26 - 9 * np.cos(6 * t)), -3, 0)); p = np.maximum(p, smooth(-np.abs(r - 48 - 10 * np.cos(6 * t + 3.1)), -5, -2)); p = np.minimum(p, 1 - smooth(-(r - 12), -2, 0) * .9)
        for sg in (-1, 1): p = np.maximum(p, smooth(-(np.hypot(a * 1.6, b - sg * 78) - 14), -3, 0))
    sat = np.sin((x + y) * math.pi / 3) * .5 + .5; twill = np.sin((x - y) * math.pi / 3) * .5 + .5; gn = noise(K, 1.7, 1441, 1, 40)
    for i, (g_, f_, m_) in enumerate(DAMASK):
        c = mix(rgb(g_) * (.93 + .1 * twill)[..., None], rgb(f_) * (.95 + .08 * sat)[..., None], p); c = mix(c, rgb(m_), line * .75) * (1 + gn[..., None] * .05)
        if i == 0: save(out, 'tm_damask_r0', c, p * .10 + line * .12 + gn * .02, .10 + .22 * p + .2 * line, nk=4)
        else: save(out, f'tm_damask_r{i}', c)
    # ---- carpets
    for i, pal in enumerate(CARPET):
        w, h_ = 88, 128; k = HT.rug(pal, (w, h_), 200 + i * 7); W, H = 512, 768; W, H = 512, 1024; y, x = np.mgrid[0:H, 0:W]; fy, fx = y / H * h_, x / W * w; iy, ix = np.minimum(fy.astype(int), h_ - 1), np.minimum(fx.astype(int), w - 1); P = np.array([rgb(p_) for p_ in pal]); g = np.random.default_rng(300 + i)
        tone = 1 + g.normal(0, .05, (h_, w, 1)) + np.repeat(g.normal(0, .035, (h_, 1, 1)), w, 1); n = np.abs(np.sin(fy * math.pi)) ** .5 * np.abs(np.sin(fx * math.pi)) ** .35; c = (P[k] * tone)[iy, ix] * (.74 + .32 * n)[..., None] * (1 + noise((H, W), 1.7, 1450 + i, 1, 14)[..., None] * .05)
        if i == 0: save(out, 'tm_rug_r0', c, n * .22, np.full((H, W), .06), nk=4)
        else: save(out, f'tm_rug_r{i}', c)


def pictures(out, T):
    "One hanging for each room, in one sheet of four by two; and painted ceilings."
    noise, smooth, mix, rgb, save = T.noise, T.smooth, T.mix, T.rgb, T.save; N = 1024; T.S = N; y, x = np.mgrid[0:N, 0:N]; one = np.ones((N, N, 1)); g = np.random.default_rng(19)
    def hills(c, base, amp, seed, light, col, k=2.): h = base + amp * noise((1, N), k, seed, 1, 30, (1, 1))[0]; m = y > h[None]; return mix(c, mix(rgb(light) * one, rgb(col), np.clip((y - h[None]) / 170, 0, 1)), m * 1.)
    def draw(c, f): i = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); f(ImageDraw.Draw(i)); return np.asarray(i) / 255.
    def stars(d, n, y1, col): [d.ellipse((a - s, b - s, a + s, b + s), fill=col) for a, b, s in zip(g.integers(80, 940, n), g.integers(80, y1, n), g.choice([2, 3, 3, 5], n))]
    P = []
    # 0: the moon is a spool, and its thread is sewn into the hills as fields and roads
    c = mix(rgb('c9d2dc') * one, rgb('8296ad'), np.clip(1 - y / 620, 0, 1)); c = hills(c, 560, 50, 1461, 'e8dfc8', 'b5a888'); c = hills(c, 700, 40, 1463, 'dfe4e4', '93a6a4'); c = hills(c, 840, 30, 1465, 'f2ead6', 'c0ae84')
    def spool(d):
        d.ellipse((400, 150, 640, 390), fill=(244, 236, 214)); [d.arc((400 + k * 9, 150 + k * 3, 640 - k * 9, 390 - k * 3), 20, 200, fill=(201, 160, 80), width=4) for k in range(12)]; pts = [(640, 270)]
        for k in range(90): u = k / 89; pts.append((640 + 240 * math.sin(u * 5.2) * (1 - u * .2) - 260 * u, 270 + 640 * u))
        d.line(pts, fill=(190, 142, 58), width=8)
        for k in range(0, 1024, 38): b = 610 + 26 * math.sin(k * .01); d.line([(k, b + 60), (k + 20, b + 60)], fill=(190, 142, 58), width=5); d.line([(k + 8, b + 170), (k + 28, b + 164)], fill=(96, 118, 142), width=5)
        d.line([(300, 960), (470, 770)], fill=(120, 124, 132), width=11); d.polygon([(470, 770), (484, 742), (462, 758)], fill=(120, 124, 132)); d.arc((276, 940, 316, 980), 0, 360, fill=(120, 124, 132), width=6)
        [(d.ellipse((a - 13, b - 13, a + 13, b + 13), fill=(176, 84, 92)), d.ellipse((a - 5, b - 5, a + 5, b + 5), fill=(240, 220, 170))) for a, b in zip(g.integers(80, 940, 26), g.integers(880, 960, 26))]
    P.append(draw(c, spool))
    # 1: a fjord at night with a stag of stars over it
    c = mix(rgb('0f1a36') * one, rgb('35507e'), np.clip(y / 640, 0, 1) ** 2); c = hills(c, 590, 70, 1467, '4d6288', '1d2a48', 1.7); c = mix(c, rgb('16233f') * (1 + .14 * np.sin(y * .2 + 3 * np.sin(x * .012)))[..., None], (y > 700) * 1.)
    def sky(d):
        stars(d, 170, 560, (206, 214, 230)); L = [(330, 430), (420, 360), (560, 350), (660, 300), (720, 210), (790, 240), (720, 210), (690, 130), (640, 90), (690, 130), (760, 90)]; d.line(L, fill=(140, 156, 190), width=3); d.line([(420, 360), (390, 500)], fill=(140, 156, 190), width=3); d.line([(560, 350), (600, 490)], fill=(140, 156, 190), width=3); d.line([(330, 430), (300, 520)], fill=(140, 156, 190), width=3)
        for a, b in L + [(390, 500), (600, 490), (300, 520)]: [d.polygon([(a + math.cos(t) * r, b + math.sin(t) * r) for t, r in ((k * math.pi / 4, 15 if k % 2 == 0 else 4) for k in range(8))], fill=(240, 244, 250))]
        d.polygon([(430, 830), (620, 830), (590, 872), (460, 872)], fill=(30, 26, 34)); d.polygon([(522, 820), (522, 690), (610, 810)], fill=(214, 220, 230)); [d.line([(440 + 12 * (k % 3), 890 + k * 16), (600 - 14 * (k % 2), 890 + k * 16)], fill=(150, 166, 196), width=4) for k in range(6)]
    P.append(draw(c, sky))
    # 2: a tree hung with skeps, a meadow under it, and what flies between them
    c = mix(rgb('e6d9a0') * one, rgb('b7b56a'), np.clip(y / 700, 0, 1)); c = hills(c, 640, 26, 1471, '8a9a50', '4a6a34'); c = hills(c, 800, 20, 1473, '6d8a40', '3b5628')
    def orchard(d):
        def br(a, b, an, l, w_):
            e = (a + math.cos(an) * l, b - math.sin(an) * l); d.line([(a, b), e], fill=(88, 58, 32), width=max(3, int(w_)))
            if l > 34: br(*e, an + g.uniform(.3, .6), l * g.uniform(.66, .8), w_ * .68); br(*e, an - g.uniform(.3, .6), l * g.uniform(.66, .8), w_ * .68)
            else: [d.ellipse((e[0] + u - 13, e[1] + v - 9, e[0] + u + 13, e[1] + v + 9), fill=((92, 122, 56), (120, 146, 70), (214, 172, 70))[k]) for k, (u, v) in enumerate(g.integers(-22, 22, (3, 2)))]
        br(512, 850, math.pi / 2, 200, 52)
        for a, b in ((330, 560), (700, 600), (560, 640)): d.line([(a, b - 90), (a, b - 40)], fill=(90, 62, 34), width=5); [d.ellipse((a - s, b - 44 + k * 18, a + s, b - 14 + k * 18), fill=(206 - k * 8, 160 - k * 8, 74), outline=(120, 84, 36), width=3) for k, s in enumerate((20, 36, 44, 46, 40))]; d.ellipse((a - 9, b + 20, a + 9, b + 38), fill=(50, 34, 20))
        for a, b in zip(g.integers(100, 930, 34), g.integers(300, 900, 34)): d.ellipse((a - 8, b - 5, a + 8, b + 5), fill=(212, 160, 44)); d.line([(a - 2, b - 5), (a - 2, b + 5)], fill=(50, 34, 20), width=3); d.ellipse((a - 4, b - 13, a + 6, b - 4), fill=(244, 240, 220))
        for a, b in zip(g.integers(80, 940, 90), g.integers(850, 960, 90)): c_ = ((196, 78, 70), (240, 226, 190), (126, 92, 150), (222, 176, 60))[g.integers(4)]; d.line([(a, b), (a, b + 26)], fill=(60, 90, 44), width=3); d.ellipse((a - 8, b - 8, a + 8, b + 8), fill=c_)
    P.append(draw(c, orchard))
    # 3: a mountain with a fire inside it, and the hammer over it
    c = mix(rgb('6a2a14') * one, rgb('1c1518'), np.clip(1 - y / 760, 0, 1)); 
    def forge(d):
        stars(d, 60, 300, (222, 150, 80)); d.polygon([(110, 960), (330, 520), (420, 580), (540, 330), (650, 500), (720, 460), (920, 960)], fill=(48, 40, 42)); d.polygon([(540, 330), (590, 408), (556, 440), (520, 410), (490, 450), (484, 444)], fill=(214, 206, 200)); d.polygon([(410, 960), (470, 760), (512, 700), (560, 760), (620, 960)], fill=(236, 130, 40)); d.polygon([(450, 960), (490, 800), (512, 760), (540, 800), (580, 960)], fill=(252, 214, 110))
        for k in range(9): a = 512 + g.integers(-90, 90); d.line([(a, 700), (a + g.integers(-40, 40), 600), (a + g.integers(-80, 80), 500)], fill=(226, 112, 36), width=4)
        d.rectangle((500, 130, 524, 330), fill=(140, 92, 50)); d.rounded_rectangle((420, 90, 604, 170), 10, fill=(150, 156, 164)); d.rectangle((420, 118, 604, 128), fill=(206, 212, 218)); [d.line([(512 + math.cos(t) * 130, 200 + math.sin(t) * 130), (512 + math.cos(t) * 190, 200 + math.sin(t) * 190)], fill=(208, 128, 50), width=9) for t in np.arange(12) * math.pi / 6 if abs(math.sin(t)) < .9]
    P.append(draw(c, forge))
    # 4: a sun coming up over vineyards, with gold thread in it. It is the only one in the room that looks worn from being looked at
    c = mix(rgb('e2a04a') * one, rgb('5a1626'), np.clip(1 - y / 560, 0, 1)); r, t = np.hypot(x - 512, y - 560), np.arctan2(y - 560, x - 512); c = mix(c, rgb('f0c468'), ((np.sin(t * 24) > .3) & (r > 190) & (r < 420)) * .5); c = mix(c, rgb('f8e0a0'), smooth(-r, -172, -164)); c = hills(c, 560, 30, 1481, '7a4a2a', '3a1a1e'); c = hills(c, 720, 26, 1483, '6a5a2c', '2e2418')
    def vines(d):
        for k in range(7):
            b = 640 + k * 48
            for a in range(60 + k % 2 * 40, 980, 84): d.line([(a, b), (a, b + 34)], fill=(60, 36, 24), width=5); d.ellipse((a - 24, b - 12, a + 24, b + 14), fill=(96, 110, 48)); [d.ellipse((a + u - 5, b + 10 + v, a + u + 5, b + 20 + v), fill=(120, 26, 52)) for u, v in ((-8, 0), (0, 0), (8, 0), (-4, 9), (4, 9), (0, 18))]
    P.append(draw(c, vines))
    # 5: a whale under the moon's road
    c = mix(rgb('1b5966') * one, rgb('0b2a38'), np.clip((y - 330) / 600, 0, 1)); c = mix(c, mix(rgb('dce8e2') * one, rgb('7fb4b4'), np.clip(1 - y / 330, 0, 1)), (y < 330 + 9 * np.sin(x * .05)) * 1.); c = mix(c, rgb('f4efda'), smooth(-np.hypot(x - 512, y - 190), -84, -78)); c = mix(c, rgb('8fd0c8'), (np.abs(x - 512) < 30 + (y - 330) * .25) * (y > 340) * (.28 + .25 * np.sin(y * .16)) * np.clip(1 - (y - 330) / 560, 0, 1))
    def whale(d):
        B = [(180 + 620 * u, 640 - 120 * math.sin(math.pi * u ** .7) + 30 * u) for u in np.linspace(0, 1, 40)] + [(800 - 620 * u, 670 + 70 * math.sin(math.pi * u ** 1.4) - 30 * u) for u in np.linspace(0, 1, 40)]; d.polygon(B, fill=(196, 216, 214)); d.polygon([(780, 660), (900, 560), (930, 600), (880, 660), (940, 730), (890, 752), (790, 680)], fill=(196, 216, 214)); d.polygon([(420, 700), (500, 850), (540, 840), (500, 706)], fill=(160, 190, 190))
        d.ellipse((262, 618, 278, 634), fill=(16, 44, 56)); d.arc((170, 600, 420, 720), 40, 150, fill=(110, 150, 152), width=5); [d.line([(230 + k * 24, 690), (330 + k * 22, 716)], fill=(140, 172, 172), width=4) for k in range(7)]
        for a, b, s in zip(g.integers(80, 940, 50), g.integers(380, 960, 50), g.integers(3, 10, 50)): d.arc((a - s, b - s, a + s, b + s), 0, 360, fill=(190, 226, 220), width=2)
        for a in range(80, 960, 44): s = g.integers(60, 160); d.line([(a, 970), (a + 14 * math.sin(a), 970 - s / 2), (a - 10, 970 - s)], fill=(42, 122, 104), width=9)
    P.append(draw(c, whale)); big = np.zeros((2 * N, 4 * N, 3))
    ed = (('8296ad', 'c9a050'), ('131c2f', 'b9c4d6'), ('3b5a2e', 'd6b352'), ('2a2422', 'd0732c'), ('2a0a10', 'c39c50'), ('0f3a46', 'dbe9e2'))
    for i, c in enumerate(P):
        e = np.minimum(np.minimum(x, y), np.minimum(N - 1 - x, N - 1 - y)); k = np.where(np.minimum(x, N - 1 - x) < np.minimum(y, N - 1 - y), y, x); m = np.abs(k % 64 - 32) + np.abs(e - 32); c = mix(c, rgb(ed[i][0]), (e < 62) * 1.); c = mix(c, rgb(ed[i][1]), ((m < 20) & (m > 9) | (np.abs(e - 60) < 4) | (np.abs(e - 5) < 4)) * 1.); big[i // 4 * N:(i // 4 + 1) * N, i % 4 * N:(i % 4 + 1) * N] = c
    a = big.reshape(N, 2, 2 * N, 2, 3).mean((1, 3)); c, h = HT.weave(a, T, 1470, 3); save(out, 'tm_hangings', c, h, np.full(c.shape[:2], .05), nk=3)
    # ---- painted ceilings, laid over the stone of the vault: thin, so the stone still shows in the light
    S = T.S = 1024; yy, xx = np.mgrid[0:S, 0:S]; gr = noise(S, 1.6, 1491, 1, 60); cloud = noise(S, 1.9, 1492, 1, 12)
    def field(base, amp=.05): return rgb(base) * (1 + gr[..., None] * .04 + cloud[..., None] * amp)
    def dots(n, seed, rr, col, c, star=True):
        g = np.random.default_rng(seed); P_ = []
        while len(P_) < n:
            p_ = g.integers(0, S, 2)
            if all(np.hypot(*(np.minimum(np.abs(p_ - q_), S - np.abs(p_ - q_)))) > S / math.sqrt(n) * .72 for q_ in P_): P_.append(p_)
        m = np.zeros((S, S))
        for a, b in P_:
            u, v = (xx - a + S // 2) % S - S // 2, (yy - b + S // 2) % S - S // 2; w = (np.abs(u) < 40) & (np.abs(v) < 40); r, t = np.hypot(u[w], v[w]), np.arctan2(v[w], u[w]); s_ = g.uniform(.6, 1.2) * rr; m[w] = np.maximum(m[w], smooth(-(r - s_ * (.3 + (np.abs(np.cos(2 * t)) ** 7 if star else .5))), -2, 0))
        return mix(c, rgb(col), m * .95)
    save(out, 'tm_ceiling_r1', dots(40, 2, 9, 'c9d3e2', dots(150, 1, 4, '97a6c0', field('1b2745', .10), False)), gr * .04, np.full((S, S), .12), nk=3)
    lat = lambda q, w: smooth(-np.minimum(np.minimum((xx + yy) % q, q - (xx + yy) % q), np.minimum((xx - yy) % q, q - (xx - yy) % q)), -w - 2, -w)
    c = mix(field('dfe0de'), rgb('9fb0c4'), lat(256, 3) * .8); save(out, 'tm_ceiling_r0', dots(24, 5, 9, 'c9a050', c)); c = field('b9bd8a'); T.S = S
    v1 = smooth(-np.abs(((xx + 46 * np.sin(yy / S * 2 * math.pi * 3)) % 256) - 128), -6, -3); lf = np.zeros((S, S))
    for k in range(-1, 9):
        for j in range(4): a = j * 256 + 128 - 46 * np.sin(k * 128 / S * 2 * math.pi * 3); u, v = (xx - a - 26 * (1 if k % 2 else -1) + S // 2) % S - S // 2, (yy - k * 128 + S // 2) % S - S // 2; lf = np.maximum(lf, smooth(-(np.hypot(u + v * .5, (v - u * .3) * 1.9) - 26), -3, 0))
    save(out, 'tm_ceiling_r2', dots(30, 7, 7, 'd6b352', mix(mix(c, rgb('5d7f3c'), v1 * .8), rgb('6f9348'), lf * .8), False))
    save(out, 'tm_ceiling_r3', mix(field('5a3626', .12), rgb('241816'), np.clip(smooth(cloud, .2, 1.8) * .7 + lat(512, 5) * .6, 0, 1))); save(out, 'tm_ceiling_r4', dots(20, 9, 10, 'c39c50', mix(field('3a0f18', .08), rgb('a07c3e'), lat(256, 3) * .75)))
    w5 = np.zeros((S, S))
    for k in range(8): w5 = np.maximum(w5, smooth(-np.abs((yy - k * 128 - 26 * np.sin(xx / S * 2 * math.pi * 4 + k * 1.7) + 64) % S - 64.), -6, -3))
    save(out, 'tm_ceiling_r5', mix(field('8fbdba', .10), rgb('eaf4ee'), w5 * .7))


def wonders(out, T):
    """For the six surprises. tm_wonder: eight small lights in one sheet of four by two (star, warm round, cool round, shaft, ember, motes, ring, thread).
    tm_sunrise, tm_summer and tm_abyss: pictures that give their own light. tm_whale: something very large, a long way off."""
    noise, smooth, rgb, save = T.noise, T.smooth, T.rgb, T.save; mix = lambda a, b, k: a + (b - a) * (k[..., None] if k.ndim == 2 else k); T.S = 256; q = 256; y, x = np.mgrid[0:q, 0:q] - 127.5; r, t = np.hypot(x, y), np.arctan2(y, x); g = np.random.default_rng(77); E = lambda d, w: np.exp(-(d / w) ** 2)[..., None]; z = np.zeros((q, q, 3))
    star = np.clip(E(r, 9) + E(r, 34) * .35 + (np.exp(-(x / 3.2) ** 2 - (y / 62) ** 2) + np.exp(-(y / 3.2) ** 2 - (x / 62) ** 2))[..., None] * .8 + (np.exp(-((x + y) / 4) ** 2 - ((x - y) / 50) ** 2) + np.exp(-((x - y) / 4) ** 2 - ((x + y) / 50) ** 2))[..., None] * .3, 0, 1.2) * rgb('dfe9ff')
    edge = np.clip((124 - r) / 30, 0, 1)[..., None]; warm = E(r, 58) * rgb('ffb45a') * .8 + E(r, 20) * rgb('fff0c8') * .5; cool = E(r, 60) * rgb('6fc0d8') * .7
    shaft = (np.exp(-(x / 60) ** 2) * np.clip((128 + y) / -256 + 1, 0, 1) * np.clip((y + 128) / 20, 0, 1) * (.8 + .2 * np.sin(x * .16)))[..., None] * rgb('fff0c0') * .6
    ember = E(r, 40) * rgb('ff5a1e') + E(r, 16) * rgb('ffd080'); motes = np.zeros((q, q)); motes[g.integers(12, 244, 42), g.integers(12, 244, 42)] = g.uniform(.3, 1, 42)
    from scipy import ndimage as ndi
    motes = np.clip(ndi.gaussian_filter(motes, 1.5) * 14 + ndi.gaussian_filter(motes, 4) * 24, 0, 1)[..., None] * rgb('fff2cc'); ringl = E(r - 84, 7) * rgb('9fe0e8') * .8; thread = np.exp(-(y / 3.) ** 2)[..., None] * rgb('b9c8f0') * .8 + np.exp(-(y / 13) ** 2)[..., None] * rgb('6f86c8') * .35
    save(out, 'tm_wonder', np.clip(np.concatenate([np.concatenate([star * edge, warm * edge, cool * edge, shaft], 1), np.concatenate([ember * edge, motes * np.clip((124 - np.maximum(abs(x), abs(y))) / 10, 0, 1)[..., None], ringl * edge, thread], 1)], 0), 0, 1), alpha=np.ones((2 * q, 4 * q)))
    N = T.S = 512; yy, xx = np.mgrid[0:N, 0:N]; one = np.ones((N, N, 1)); al = np.ones((N, N)); H = lambda base, amp, sd, k=1.8: base + amp * noise((1, N), k, sd, 1, 20)[0][None]
    # a painted sky with the sun a hand above the hills, and vineyards under it
    c = mix(rgb('f6c871') * one, rgb('c8576a'), np.clip((300 - yy) / 190, 0, 1)); c = mix(c, rgb('4a3a78'), np.clip((130 - yy) / 170, 0, 1)); d = np.hypot(xx - 256, yy - 250); c = mix(c, rgb('fff3c8'), np.exp(-(d / 74) ** 2)[..., None]); c = mix(c, rgb('fffbe8'), smooth(-d, -38, -34)[..., None])
    cl = noise((N, N), 1.7, 1481, 1, 40, (4, 1)); c = mix(c, rgb('ffe2b0'), smooth(cl, .6, 1.8)[..., None] * np.clip((260 - yy) / 120, 0, 1)[..., None] * .8)
    for b, a, sd, l, k_ in ((318, 16, 1483, 'c98a6a', '8a4a5a'), (366, 14, 1485, 'a88a4a', '5a4630'), (420, 12, 1487, '7f8a3e', '34401e')): h = H(b, a, sd); m = (yy > h)[..., None]; u = np.clip((yy - h) / 90, 0, 1); rows = (np.sin((xx - 256) / (60 + (yy - h).clip(0)) * 26) > .1) * .25; c = np.where(m, mix(rgb(l) * one, rgb(k_), np.clip(u + rows, 0, 1)[..., None]), c)
    save(out, 'tm_sunrise', np.clip(c, 0, 1), alpha=al)
    # noon in the first week of summer: grass with everything in flower, seen from above in the lower half and from the side in the upper
    c = mix(rgb('d8ecf6') * one, rgb('6fb0dc'), np.clip((250 - yy) / 250, 0, 1)); cl = noise((N, N), 1.8, 1491, 1, 30, (3, 1)); c = mix(c, rgb('ffffff'), smooth(cl, .5, 1.5)[..., None] * .85); h = H(206, 12, 1493); c = np.where((yy > h)[..., None], mix(rgb('a8c878') * one, rgb('5f9040'), np.clip((yy - h) / 50, 0, 1)[..., None]), c)
    gr = noise((N, N), .6, 1495, 30, 250, (1, 3)); lo = mix(rgb('6fa040') * one, rgb('b8d870'), np.clip(.4 + gr * .3, 0, 1)[..., None]); i = Image.fromarray((np.clip(lo, 0, 1) * 255).astype(np.uint8)); d_ = ImageDraw.Draw(i)
    for a, b, k_ in zip(g.integers(0, N, 900), g.integers(256, N, 900), g.integers(0, 5, 900)): s_ = g.uniform(1.5, 4); d_.ellipse((a - s_, b - s_, a + s_, b + s_), fill=((240, 96, 90), (252, 236, 150), (250, 250, 246), (160, 110, 210), (250, 180, 70))[k_])
    c = np.where((yy >= 256)[..., None], np.asarray(i) / 255., c); save(out, 'tm_summer', np.clip(c, 0, 1), alpha=al)
    # under the sea: light from a long way up, and the dark it comes down into
    ray = sum(np.exp(-((xx - 256 - k_ * (yy + 60) * .55 - 6) / (12 + yy * .10)) ** 2) * a_ for k_, a_ in ((-1.1, .5), (-.62, .8), (-.2, 1.), (.15, .7), (.5, .9), (.95, .5))); c = mix(rgb('4fb4bc') * one, rgb('0b2c44'), np.clip(yy / 430, 0, 1)[..., None] ** .75); c = c + ray[..., None] * rgb('a8f0e8') * np.clip(1 - yy / 420, 0, 1)[..., None] ** 1.4 * .34
    h = H(438, 22, 1497, 1.5); c = np.where((yy > h)[..., None], mix(rgb('16404e') * one, rgb('061822'), np.clip((yy - h) / 60, 0, 1)[..., None]), c); save(out, 'tm_abyss', np.clip(c, 0, 1), alpha=al)
    # she goes by, and takes her time about it. The same picture comes round, so there is a lot of sea on both sides of her
    H_, W_ = 256, 1024; T.S = 512; i = Image.new('L', (W_ * 2, H_ * 2)); d_ = ImageDraw.Draw(i); up, lo_ = [], []
    for k_ in range(61): u = k_ / 60; X = 620 + u * 820; b = math.sin(math.pi * min(1, u * 1.02) ** .62) ** .9; mid = 262 + 26 * math.sin(u * 3.4 - .3); up.append((X, mid - 62 * b - 6)); lo_.append((X, mid + 74 * b + 6))
    d_.polygon(up + lo_[::-1], fill=255); X, Y = up[-1]; Y += 6; d_.polygon([(X - 30, Y - 14), (X + 66, Y - 66), (X + 118, Y - 74), (X + 88, Y - 10), (X + 124, Y + 48), (X + 70, Y + 42), (X - 30, Y + 16)], fill=255); d_.polygon([(850, 318), (930, 330), (1010, 446), (950, 424)], fill=235); d_.polygon([(1190, 214), (1236, 186), (1252, 222)], fill=235)
    a = np.asarray(i.resize((W_, H_), Image.LANCZOS)) / 255.; a = ndi.gaussian_filter(a, 1.6); y, x = np.mgrid[0:H_, 0:W_]; belly = np.clip((y - 128) / 34, 0, 1)[..., None]; c = mix(rgb('bfe6e4') * np.ones((H_, W_, 1)), rgb('4f8d9c'), np.clip((y - 92) / 60, 0, 1)[..., None]); groove = (np.sin(y * 1.3 + x * .03) > .3)[..., None] * belly * (x < 520)[..., None]; c = mix(c, rgb('9fd0d0'), groove * .5)
    d = np.hypot(x - 352, (y - 133)); c = np.where((d < 2.6)[..., None], rgb('0b2230'), c); save(out, 'tm_whale', np.clip(c, 0, 1), alpha=a * .92)
    # water on its way down: threads that wander, thicker and thinner; it repeats both ways
    T.S = 256; st = noise((512, 256), .9, 1511, 1, 60, (.10, 3.4)); st2 = noise((512, 256), 1.3, 1513, 1, 40, (.30, 2.)); a = np.clip(smooth(st, -.5, 1.5) * .75 + smooth(st2, .2, 1.6) * .5 + .10, 0, 1)
    save(out, 'tm_fall', np.clip(mix(rgb('5f8c98') * np.ones((512, 256, 1)), rgb('d8ecf0'), np.clip(a * 1.15 - .15, 0, 1)), 0, 1) * .8, alpha=a * .85)
    # living rock: layers, cracks, a little rime in the hollows
    T.S = 512; n1 = noise((512, 512), 1.7, 1621, 1, 200, (.6, 2.2)); n2 = noise((512, 512), 1.2, 1623, 4, 240); cr = np.exp(-(np.abs(noise((512, 512), 1.6, 1625, 2, 60, (.8, 1.6))) / .05) ** 2); hgt = n1 * .5 + n2 * .22 - cr * .5
    c = mix(rgb('4c525a') * np.ones((512, 512, 1)), rgb('8a8f94'), np.clip(.45 + n1 * .22 + n2 * .10, 0, 1)); c = mix(c, rgb('5e5a50'), np.clip(noise((512, 512), 1.8, 1627, 1, 12) * .3, 0, .5)); c = c * (1 - .45 * cr[..., None]); c = mix(c, rgb('b9c8d2'), np.clip(-n1 * .35 - .28, 0, .6)); save(out, 'tm_rock', np.clip(c, 0, 1), hgt, np.full((512, 512), .35))
    # a heap of coins from above, the same at every edge
    K = T.S = 512; H = np.full((K, K), -9.); col = np.zeros((K, K, 3)); gg = np.random.default_rng(1601); yy, xx = np.mgrid[0:K, 0:K]
    for q in range(900):
        cx, cy, R_ = gg.uniform(0, K), gg.uniform(0, K), gg.uniform(17, 22); a, t = gg.uniform(0, 6.283), gg.uniform(.55, 1); dx, dy = (xx - cx + K / 2) % K - K / 2, (yy - cy + K / 2) % K - K / 2; u, v = dx * math.cos(a) + dy * math.sin(a), (-dx * math.sin(a) + dy * math.cos(a)) / t; r = np.hypot(u, v); m = r < R_
        tilt = v * gg.uniform(-.14, .14); lvl = q * .012 + tilt; on = m & (lvl > H - 1.2); rim = np.clip((r - R_ * .78) / 2, 0, 1) * np.clip((R_ - r) / 1.5, 0, 1); face = .5 + .5 * np.sin(np.arctan2(v, u) * 5 + q) * np.exp(-((r - R_ * .42) / 4) ** 2); s_ = gg.uniform(.72, 1.12); base = rgb('d8a63c') if gg.random() < .93 else rgb('b9bcc0')
        c_ = base * (s_ * (.74 + .34 * rim + .12 * face - .42 * np.clip((r - R_ + 2) / 2, 0, 1)))[..., None]; H = np.where(on, lvl, H); col = np.where(on[..., None], c_, col)
    save(out, 'tm_coins', np.clip(col, 0, 1), (H - H.min()) * .10, np.full((K, K), .95))
    # a looking glass: nothing of the brush in it, only a sheen
    K = T.S = 256; y, x = np.mgrid[0:K, 0:K]; v = .5 + .5 * np.sin((x * .7 + y) / K * 2 * math.pi) ; c = mix(rgb('8c9aa6') * np.ones((K, K, 1)), rgb('dfe8ee'), (v ** 2 * .8 + .1)[..., None]); save(out, 'tm_mirror', c, v * .01, np.full((K, K), .8), nk=1)
