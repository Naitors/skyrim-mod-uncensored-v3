"""Textures for the furnished castle: oak with a fine grain, knotted carpets, tapestries, banners, book spines, painted plaster, a map,
the sky and the sea. Everything is drawn here from numbers; nothing is taken from anywhere."""
import math
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFilter

# the hall's own colours, then one set for each who lives there (the order of the rooms)
INK, NIGHT, GOLD, CREAM, WINE = '10151f', '1c2c4a', 'b98c3e', 'd9cba8', '5e1a22'
RUGS = {  # name: (field, second, border, line, light), width and length in knots, seed
    'rug_hall': (('1b2a47', '6b1c25', '0f1828', 'b98c3e', 'd9cba8'), (72, 168), 5), 'rug_fire': (('6b1c25', '1b2a47', '3a0f16', 'b98c3e', 'e0d2b0'), (120, 88), 11), 'rug_book': (('24402f', '7a4a1f', '14261c', 'c19a4c', 'ddd0ac'), (104, 76), 23),
    'rug_song': (('43204a', '8a3a3a', '25112b', 'c49a52', 'd8c2b8'), (96, 96), 31), 'rug_map': (('274a55', '8a5a2a', '142a31', 'bfa05a', 'd4d6c4'), (112, 84), 43), 'rug_arms': (('54301c', '1d2a3c', '2a170e', 'b07c34', 'd2bd94'), (104, 80), 57)}


def rug(pal, size, seed):
    "Laid out knot by knot, one quarter of it, then mirrored: that's what makes a carpet look like a carpet."
    w, h = size; W, H = w // 2, h // 2; g = np.random.default_rng(seed); y, x = np.mgrid[0:H, 0:W]; dx, dy = W - 1 - x, H - 1 - y; q = np.zeros((H, W), int); e = np.minimum(x, y)   # e: how far from the edge
    q[(dx + dy * .5).astype(int) % 11 == 0] = 1; q[((dx * .7 - dy * .5) % 9).astype(int) == 0] = 2
    for _ in range(int(W * H / 95)):  # small flowers
        a, b = g.integers(8, W), g.integers(8, H); c, d = g.integers(1, 5), g.integers(1, 5); r = np.abs(x - a) + np.abs(y - b); q[r <= 3] = c; q[r <= 1] = d; q[(r == 4) & ((x == a) | (y == b))] = d
    for k, (r0, col) in enumerate(((.86, 2), (.80, 3), (.74, 1), (.50, 3), (.46, 2), (.30, 4), (.26, 1))):  # the medallion
        r = np.hypot(dx / (W - 9), dy / (H - 9) * 1.08) * (1 + .10 * np.cos(np.arctan2(dy + .1, dx + .1) * 8)); q[(r < r0) & (r > r0 - (.05 if col in (3, 4) else .3))] = col
        if col == 1: s = (r < r0 - .02) & (((dx // 3) + (dy // 3)) % 4 == 0) & ((dx % 3 == 1) | (dy % 3 == 1)); q[s] = 4 if k < 4 else 3
    b = max(7, W // 6)
    q[e < b] = 2; p = np.where(x < y, y, x); s = np.where(x < y, x, y); m = p % 10; u = np.abs(s - b / 2 + .5); q[(e < b) & (np.abs(m - 5) + u < 3.2)] = 1; q[(e < b) & (np.abs(m - 5) + u < 1.6)] = 4; q[(e < b) & (m == 0) & (u < b / 2 - 1.5)] = 3
    q[(e == b) | (e == 1)] = 3; q[e == 0] = 2; q[(e == b - 1) & (p % 2 == 0)] = 4
    q = np.concatenate([q, q[:, ::-1]], 1); return np.concatenate([q, q[::-1]], 0)


def main(out, T):
    noise, smooth, mix, rgb, save = T.noise, T.smooth, T.mix, T.rgb, T.save; S = T.S = 1024; yy, xx = np.mgrid[0:S, 0:S]
    # ---- oak: the grain runs along u. Fine pores, long figure, ray flecks, a knot here and there, edges rubbed pale
    fig = noise(S, 2.0, 401, 1, 30, (7, 1)); y2 = yy.astype(float)
    for kx, ky, r in ((230, 300, 60), (760, 720, 44)): d = np.hypot((xx - kx) * .30, yy - ky); y2 += np.sign(yy - ky) * r * np.exp(-(d / r) ** 2) * .5
    ring_ = .5 + .5 * np.sin(2 * math.pi * (y2 / S * 9 + fig * 1.5)); fine = noise(S, .8, 403, 20, 400, (26, 1)); pore = smooth(noise(S, .5, 404, 60, 500, (22, 1)), .9, 2.2) * (.3 + .7 * ring_); ray = smooth(noise(S, .8, 405, 20, 200, (4, 1)), 2.0, 3.0)
    for nm, a, b, c_ in (('tm_oak', '6b4526', '3a2312', '9a6c3e'), ('tm_oakdark', '3c2516', '1c100a', '5d3d24'), ('tm_walnut', '4a2f1f', '20130c', '7c5535')):
        c = mix(rgb(a) * np.ones((S, S, 1)), rgb(c_), np.clip(ring_ ** 2 * .42 + .1 + fine * .09, 0, 1)); c = mix(c, rgb(b), np.clip(pore * .75 + (1 - ring_) ** 4 * .28, 0, 1)); c = mix(c, rgb(c_) * 1.12, ray * .4); h = -pore * .10 + ring_ * .03 + fine * .015
        save(out, nm, c, h, .35 + ring_ * .2 - pore * .25, nk=5); save(out, nm + 'v', c.transpose(1, 0, 2), h.T, (.35 + ring_ * .2 - pore * .25).T, nk=5)
    # ---- linenfold: a carved panel, one fold in 64 units
    u = (xx / S * 4) % 1; v = yy / S; f = np.abs(np.sin(u * math.pi * 3)) ** .6 * (1 - .8 * (np.abs(u - .5) > .46)); tip = .06 + .03 * np.sin(u * math.pi * 3) ** 2; inside = smooth(np.minimum(v, 1 - v), tip - .012, tip); f = f * inside
    c = mix(rgb('5a3a20') * np.ones((S, S, 1)), rgb('8a6038'), np.clip(f * .8 + fine.T * .08, 0, 1)); c = mix(c, rgb('24150b'), np.clip((1 - f) * inside * .55 + pore.T * .4 + (1 - inside) * .25, 0, 1)); save(out, 'tm_fold', c, f * .5 - pore.T * .03, .3 + f * .25, nk=9)
    # ---- painted plaster: warm white, a stencilled diaper rubbed thin by years, and a border for the top of a wall
    for nm, base, ink, seed in (('tm_plaster_hall', 'cdbf9f', '2c4468', 420), ('tm_plaster_red', 'b98f72', '6a1f22', 421)):
        p = np.zeros((S, S)); q = 256; a, b = (xx + (yy // q % 2) * q // 2) % q - q / 2, yy % q - q / 2; r, t = np.hypot(a, b), np.arctan2(b, a); p = np.maximum(p, smooth(-np.abs(r - 58 - 20 * np.cos(4 * t)), -7, -3)); p = np.maximum(p, smooth(-(r - 16 - 7 * np.cos(4 * t + math.pi)), -3, 1)); p = np.maximum(p, smooth(-(np.abs(np.abs(a) - 96) + np.abs(b)), -14, -9))
        worn = smooth(noise(S, 1.5, seed, 1, 90), -.9, .7); gr = noise(S, 1.6, seed + 5, 1, 60); c = mix(rgb(base) * (1 + gr[..., None] * .035), rgb(ink), p * worn * .62); crack = 1 - smooth(np.abs(noise(S, 1.4, seed + 9, 1, 40)), 0, .012); c = mix(c, rgb('6d604a'), crack * .4); save(out, nm, c, gr * .05 - crack * .08, .12 + p * .05, nk=4)
    H = 256; y, x = np.mgrid[0:H, 0:S]; t = x / S * 2 * math.pi * 4; vine = 128 + 52 * np.sin(t); d = np.abs(y - vine) / np.sqrt(1 + (52 * 4 * 2 * math.pi / S * np.cos(t)) ** 2); p = smooth(-d, -8, -4)
    for k in range(16):
        cx = (k + .5) * S / 16; cy = 128 + 52 * math.sin(cx / S * 8 * math.pi) + (44 if k % 2 else -44); a, b = (x - cx + S / 2) % S - S / 2, y - cy; an = np.arctan2(b, a); p = np.maximum(p, smooth(-(np.hypot(a, b) - 24 - 9 * np.cos(5 * an + k)), -4, 0)); p = np.maximum(p * 1., smooth(-(np.hypot(a, b) - 7), -2, 0) * .3)
    edge = smooth(-np.abs(np.minimum(y, H - 1 - y) - 16.), -5, -3); T.S = S; gr = noise((H, S), 1.6, 433, 1, 60); c = mix(rgb('1e3152') * (1 + gr[..., None] * .06), rgb('c39a4e'), np.clip(p + edge, 0, 1)); save(out, 'tm_border', c, np.clip(p + edge, 0, 1) * .25 + gr * .03, .2 + p * .5, nk=6)
    # ---- the painted band round a column: red, a gold lattice with a flower in every lozenge, a blue edge above and below
    K = 1024; y, x = np.mgrid[0:K, 0:K]; T.S = K; a, b = (x % 128) - 64., ((y - 112) % 200) - 100.; e = np.abs(np.abs(a) / 64 + np.abs(b) / 100 - 1) * 54; p = smooth(-e, -5, -3); r, t = np.hypot(a, b), np.arctan2(b, a); a2, b2 = ((x + 64) % 128) - 64., ((y - 12) % 200) - 100.; r2, t2 = np.hypot(a2, b2), np.arctan2(b2, a2)
    p = np.maximum(p, smooth(-(r - 17 - 9 * np.cos(4 * t)), -3, 0)); w = smooth(-(r2 - 13 - 6 * np.cos(6 * t2)), -3, 0); edge = (y < 96) | (y > K - 97); ln = smooth(-np.abs(np.minimum(y, K - 1 - y) - 92.), -7, -5); dot = smooth(-(np.hypot((x % 64) - 32., np.minimum(y, K - 1 - y) - 48.) - 13), -2, 1)
    gr = noise(K, 1.6, 441, 1, 60); c = np.where(edge[..., None], rgb('1c2f52'), rgb('7e2024')) * (1 + gr[..., None] * .07); p = np.where(edge, dot, p); w = np.where(edge, 0, w); p = np.maximum(p, ln); worn = smooth(noise(K, 1.5, 442, 1, 90), -1.5, .2); c = mix(c, rgb('c79d4e'), p * (.5 + .5 * worn)); c = mix(c, rgb('d8c79e'), w * worn * .8); save(out, 'tm_column', c, p * .16 + gr * .03, .16 + p * .5, nk=5)
    # ---- carpets
    for i, (nm, (pal, size, seed)) in enumerate(RUGS.items()):
        k = rug(pal, size, seed); K = 1024 // max(size) if max(size) > 128 else 8; W, H = (512, 1024) if size[1] > size[0] * 1.6 else (1024, 1024 * size[1] // size[0] // 4 * 4)
        W, H = (512, 1024) if size[1] > size[0] * 1.6 else (1024, 768) if size[0] != size[1] else (1024, 1024)
        y, x = np.mgrid[0:H, 0:W]; fy, fx = y / H * size[1], x / W * size[0]; iy, ix = np.minimum(fy.astype(int), size[1] - 1), np.minimum(fx.astype(int), size[0] - 1); P = np.array([rgb(p) for p in pal]); g = np.random.default_rng(seed + 1); tone = 1 + g.normal(0, .055, (size[1], size[0], 1)) + np.repeat(g.normal(0, .035, (size[1], 1, 1)), size[0], 1); c = (P[k] * tone)[iy, ix]
        n = np.abs(np.sin(fy * math.pi)) ** .5 * np.abs(np.sin(fx * math.pi)) ** .35; worn = noise((H, W), 1.7, seed + 2, 1, 14); c = c * (.72 + .34 * n)[..., None] * (1 + worn[..., None] * .05); save(out, 'tm_' + nm, c, n * .22, np.full((H, W), .06), nk=4)
    # ---- book spines: sixteen in a row of eight by two
    S2, Hh = 1024, 512; im = np.zeros((Hh, S2, 3)); hh = np.zeros((Hh, S2)); sp = np.zeros((Hh, S2)); g = np.random.default_rng(77); cols = '5b1f1c 2b3a2a 24304a 6e4a22 3a2415 7c6a48 44233f 1f1c1a 703a1e 324f52 8a7a58 4c1a28 2f2a48 5a5a3a 26140e 6b2f2f'.split(); T.S = 512; gn = noise((Hh, S2), 1.2, 440, 2, 300)
    for i in range(16):
        x0, y0 = i % 8 * 128, i // 8 * 256; y, x = np.mgrid[0:256, 0:128]; rd = np.sqrt(np.clip(1 - ((x - 64) / 66) ** 2, 0, 1)); c = rgb(cols[i]) * (.55 + .5 * rd)[..., None] * np.ones((256, 128, 1)); b = np.zeros((256, 128)); n = g.integers(2, 5); gilt = np.zeros((256, 128))
        for j in range(n): yb = 256 * (j + 1) / (n + 1); b = np.maximum(b, smooth(-np.abs(y - yb), -8, -4)); gilt = np.maximum(gilt, smooth(-np.abs(np.abs(y - yb) - 11), -2, -1))
        if i % 3: yb = 256 * 1.5 / (n + 1); gilt = np.maximum(gilt, ((np.abs(y - yb) < 12) & (np.abs(x - 64) < 30) & ((x * 7 // 9 + y // 5) % 3 > 0) & (y // 5 % 2 == 0)) * .9)
        if i % 4 == 1: r = np.hypot(x - 64, y - 215); gilt = np.maximum(gilt, smooth(-np.abs(r - 14), -3, -1))
        im[y0:y0 + 256, x0:x0 + 128] = mix(c * (1 + b[..., None] * .25), rgb('c79f52'), gilt * (.55 + .35 * (g.random() > .4))); hh[y0:y0 + 256, x0:x0 + 128] = rd * .5 + b * .25; sp[y0:y0 + 256, x0:x0 + 128] = .2 + gilt * .7
    save(out, 'tm_spines', np.clip(im * (1 + gn[..., None] * .06), 0, 1), hh + gn * .02, sp, nk=6)
    # steel that somebody looks after: a brushed face, a few old scratches
    S = T.S = 256; br = noise((S, S), .9, 460, 4, 120, (1, 9)); sc = noise((S, S), 1.2, 461, 6, 60, (9, 1)); c = mix(rgb('5f656c') * np.ones((S, S, 1)), rgb('8f979f'), np.clip(.45 + br * .22, 0, 1)); c = mix(c, rgb('3c4046'), smooth(sc, 1.5, 2.3) * .5); save(out, 'tm_steel', np.clip(c, 0, 1), br * .05, np.clip(.8 + br * .06, 0, 1), nk=2)


def weave(c, T, seed, k=4):
    "Turn a painting into cloth."
    H, W = c.shape[:2]; y, x = np.mgrid[0:H, 0:W]; n = np.abs(np.sin(y * math.pi / k)) * .6 + np.abs(np.sin((x + (y // k % 2) * k / 2) * math.pi / k)) * .4; q = np.round(c * 13) / 13 * .6 + c * .4; return np.clip(q * (.78 + .30 * n)[..., None] * (1 + T.noise((H, W), 1.8, seed, 1, 16)[..., None] * .05), 0, 1), n * .2


def pictures(out, T):
    noise, smooth, mix, rgb, save = T.noise, T.smooth, T.mix, T.rgb, T.save
    # ---- banners: six in one sheet, each 170 wide and 1024 long, a sign on each. 0 candle, 1 stag, 2 ship, 3 star, 4 tree, 5 key
    im = Image.new('RGB', (1024 * 2, 1024 * 2)); d = ImageDraw.Draw(im); w = 2048 // 6; gold, cream = (197, 156, 78), (222, 208, 172)
    F = ((24, 38, 66), (92, 26, 34), (28, 60, 70), (24, 38, 66), (40, 64, 44), (92, 26, 34))
    for i, f in enumerate(F):
        x = i * w; c = x + w // 2; d.rectangle((x, 0, x + w, 2048), fill=f); d.rectangle((x + 12, 0, x + 22, 2048), fill=gold); d.rectangle((x + w - 22, 0, x + w - 12, 2048), fill=gold)
        for y in range(20, 2048, 64): d.polygon([(x + 30, y), (x + 46, y + 16), (x + 30, y + 32)], fill=gold); d.polygon([(x + w - 30, y), (x + w - 46, y + 16), (x + w - 30, y + 32)], fill=gold)
        for k in range(6):  # a small knot repeated above and below the sign
            y = (200, 420, 1230, 1450, 1670, 1890)[k]; [d.polygon([(c, y - r), (c + r * .72, y), (c, y + r), (c - r * .72, y)], fill=q) for r, q in ((50, gold), (40, f), (26, gold), (15, f))]; [d.ellipse((c + a - 6, y + b - 6, c + a + 6, y + b + 6), fill=gold) for a, b in ((-44, -34), (44, -34), (-44, 34), (44, 34))]
        y = 820
        if i == 0: d.rounded_rectangle((c - 34, y - 20, c + 34, y + 210), 8, fill=cream); d.polygon([(c, y - 170), (c + 34, y - 80), (c + 20, y - 36), (c - 20, y - 36), (c - 34, y - 80)], fill=gold); [d.line((c + math.cos(a) * 90, y - 90 + math.sin(a) * 90, c + math.cos(a) * 128, y - 90 + math.sin(a) * 128), fill=gold, width=8) for a in np.linspace(math.pi, 2 * math.pi, 9)]
        if i == 1:
            d.polygon([(c - 26, y), (c + 26, y), (c + 34, y + 70), (c + 12, y + 170), (c - 12, y + 170), (c - 34, y + 70)], fill=cream)
            for s in (-1, 1): d.line([(c + s * 16, y), (c + s * 54, y - 70), (c + s * 60, y - 180)], fill=gold, width=13); d.line([(c + s * 54, y - 70), (c + s * 104, y - 118)], fill=gold, width=10); d.line([(c + s * 59, y - 125), (c + s * 100, y - 180)], fill=gold, width=9); d.line([(c + s * 36, y - 40), (c + s * 84, y - 44)], fill=gold, width=9); d.ellipse((c + s * 20 - 7, y + 56, c + s * 20 + 7, y + 70), fill=(20, 16, 14))
        if i == 2:
            d.chord((c - 120, y - 30, c + 120, y + 150), 0, 180, fill=cream); d.line((c, y + 60, c, y - 190), fill=gold, width=10); d.polygon([(c - 84, y - 170), (c + 84, y - 170), (c + 66, y + 10), (c - 66, y + 10)], fill=gold)
            for k in range(3): d.line([(c - 130 + j * 26, y + 200 + k * 34 + (j % 2) * 14) for j in range(11)], fill=cream, width=7)
        if i == 3: [d.polygon([(c + math.cos(a) * 150, y + math.sin(a) * 150), (c + math.cos(a + .2) * 40, y + math.sin(a + .2) * 40), (c + math.cos(a - .2) * 40, y + math.sin(a - .2) * 40)], fill=(gold, cream)[k % 2]) for k, a in enumerate(np.arange(8) * math.pi / 4)]; d.ellipse((c - 34, y - 34, c + 34, y + 34), fill=cream)
        if i == 4:
            d.polygon([(c - 14, y + 200), (c + 14, y + 200), (c + 7, y - 60), (c - 7, y - 60)], fill=cream)
            for k in range(6): s = 118 - k * 17; yy = y + 120 - k * 52; d.polygon([(c - s, yy), (c, yy - 74), (c + s, yy), (c, yy - 26)], fill=gold)
        if i == 5: d.ellipse((c - 60, y - 180, c + 60, y - 60), outline=cream, width=24); d.rectangle((c - 11, y - 64, c + 11, y + 200), fill=cream); d.rectangle((c, y + 120, c + 62, y + 142), fill=cream); d.rectangle((c, y + 168, c + 48, y + 190), fill=cream)
    a = np.asarray(im.resize((1024, 1024), Image.LANCZOS)) / 255.; T.S = 1024; c, h = weave(a, T, 450); save(out, 'tm_banners', c, h, .06 + .25 * (np.abs(a - np.array(gold) / 255).sum(2) < .25), nk=4)
    # ---- four tapestries in one sheet: the ship in the ice, the white stag, the tree with the moon in it, the castle under the lights
    N = 1024; big = np.zeros((2 * N, 2 * N, 3)); y, x = np.mgrid[0:N, 0:N]; T.S = N
    def hills(base, amp, seed, col, light, c, k=2.): h = base + amp * noise((1, N), k, seed, 1, 30, (1, 1))[0]; m = y > h[None]; f = np.clip((y - h[None]) / 160, 0, 1); return mix(c, mix(rgb(light) * np.ones((N, N, 1)), rgb(col), f), m * 1.)
    def draw(c, f): i = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); f(ImageDraw.Draw(i)); return np.asarray(i) / 255.
    def fir(d, x_, y_, s, col): d.rectangle((x_ - s * .05, y_ - s * .2, x_ + s * .05, y_), fill=(54, 36, 26)); [d.polygon([(x_ - s * (.36 - k * .07), y_ - s * (.12 + k * .2)), (x_ + s * (.36 - k * .07), y_ - s * (.12 + k * .2)), (x_, y_ - s * (.48 + k * .2))], fill=tuple(int(q * (1 + k * .09)) for q in col)) for k in range(4)]
    g = np.random.default_rng(9); P = []
    c = mix(rgb('d6c08c') * np.ones((N, N, 1)), rgb('6f8f96'), np.clip(1 - y / 560, 0, 1)); c = hills(520, 34, 461, '4a6a74', '8aa6a4', c); c = mix(c, rgb('2b4f5e') * (1 + .12 * np.sin(y * .22 + 3 * np.sin(x * .012)))[..., None], (y > 600) * 1.)
    def ship(d):
        for k in range(26): a, b, s = g.integers(40, 980), g.integers(640, 960), g.integers(20, 70); d.polygon([(a - s, b), (a - s * .4, b - s * .4), (a + s * .5, b - s * .35), (a + s, b), (a + s * .3, b + s * .25)], fill=(214, 220, 206)); d.line([(a - s, b), (a + s * .3, b + s * .25), (a + s, b)], fill=(110, 150, 156), width=5)
        d.chord((270, 560, 760, 800), 5, 175, fill=(84, 48, 28)); d.line([(270, 690), (230, 560), (262, 540)], fill=(84, 48, 28), width=22); d.line([(760, 690), (802, 540), (770, 520)], fill=(84, 48, 28), width=22); d.line((515, 700, 515, 260), fill=(60, 36, 22), width=16); d.polygon([(330, 300), (700, 300), (668, 610), (356, 610)], fill=(150, 44, 40)); [d.rectangle((330 + k * 74 + 20, 300, 330 + k * 74 + 46, 610), fill=(206, 176, 110)) for k in range(5)]
        [d.ellipse((330 + k * 62, 668, 382 + k * 62, 720), fill=((196, 154, 78), (150, 44, 40))[k % 2], outline=(40, 26, 18), width=4) for k in range(6)]
    P.append(draw(c, ship)); c = mix(rgb('2f4a3c') * np.ones((N, N, 1)), rgb('1a2c28'), np.clip(y / 700, 0, 1)); c = hills(700, 26, 463, '24382a', '5a7a4a', c)
    def stag(d):
        for k in range(16): fir(d, 30 + k * 66 + g.integers(-20, 20), 700 + g.integers(-30, 40), g.integers(300, 520), (38, 74, 54))
        W = (228, 218, 190); d.ellipse((370, 520, 660, 680), fill=W); d.polygon([(600, 560), (690, 400), (742, 420), (668, 630)], fill=W); d.polygon([(690, 380), (800, 410), (806, 440), (720, 462)], fill=W); [d.line([(a, 640), (a + b, 760), (a + b - 6, 860)], fill=W, width=22) for a, b in ((404, -14), (452, 8), (596, 6), (632, 22))]; d.polygon([(372, 560), (340, 600), (372, 620)], fill=W)
        for s in (0, 34): d.line([(712 + s, 392), (690 + s * 2, 300), (720 + s * 2.4, 200)], fill=(200, 160, 84), width=13); d.line([(694 + s * 2, 306), (640 + s * 3, 240)], fill=(200, 160, 84), width=10); d.line([(706 + s * 2.2, 250), (770 + s * 2, 190)], fill=(200, 160, 84), width=9)
        for k in range(150): a, b = g.integers(0, 1024), g.integers(760, 1010); d.ellipse((a - 6, b - 6, a + 6, b + 6), fill=((190, 74, 60), (214, 180, 96), (222, 214, 190))[k % 3])
    P.append(draw(c, stag)); r = np.hypot(x - 512, y - 400); c = mix(rgb('23345a') * np.ones((N, N, 1)), rgb('0f172c'), np.clip(r / 700, 0, 1)); c = mix(c, rgb('e6d8ae'), smooth(-r, -232, -226)); c = mix(c, rgb('cdb97f'), smooth(-np.hypot(x - 580, y - 360), -60, -50) * .5); c = hills(880, 14, 465, '1a2a22', '3f5a3c', c)
    def tree(d):
        def br(a, b, an, l, w_):
            e = (a + math.cos(an) * l, b - math.sin(an) * l); d.line([(a, b), e], fill=(74, 46, 28), width=max(2, int(w_)))
            if l > 26: br(*e, an + g.uniform(.25, .55), l * g.uniform(.68, .8), w_ * .68); br(*e, an - g.uniform(.25, .55), l * g.uniform(.68, .8), w_ * .68)
            else: [d.ellipse((e[0] + u - 9, e[1] + v - 9, e[0] + u + 9, e[1] + v + 9), fill=((206, 166, 84), (168, 108, 50), (118, 140, 74))[k]) for k, (u, v) in enumerate(g.integers(-18, 18, (3, 2)))]
        br(512, 890, math.pi / 2, 190, 46); [d.ellipse((a - 3, b - 3, a + 3, b + 3), fill=(230, 222, 190)) for a, b in g.integers(0, 1024, (70, 2))]
    P.append(draw(c, tree)); c = mix(rgb('0d1626') * np.ones((N, N, 1)), rgb('223a55'), np.clip(y / 760, 0, 1)); cur = 300 + 90 * np.sin(x * .006 + 1) + 40 * np.sin(x * .017)
    for k, col in enumerate(('58c79a', '7a6ac0', '4aa7a0')): e = y - cur - k * 70; c = mix(c, rgb(col), np.clip(np.exp(-np.clip(-e, 0, 900) / 150) * (e < 0) * (.55 + .35 * np.sin(x * .09 + k)) * .8, 0, 1))
    c = hills(700, 60, 467, '1b2836', '9fb2c0', c, 1.6)
    def keep(d):
        for a, b, w_, h in ((512, 740, 150, 300), (400, 740, 84, 220), (628, 740, 90, 250), (330, 750, 60, 130), (704, 750, 64, 150)):
            d.rectangle((a - w_ // 2, b - h, a + w_ // 2, b), fill=(70, 78, 92)); d.polygon([(a - w_ // 2 - 8, b - h), (a + w_ // 2 + 8, b - h), (a, b - h - w_)], fill=(42, 52, 78)); [d.rectangle((q - 6, b - h + 40 + j * 60, q + 6, b - h + 66 + j * 60), fill=(244, 196, 96)) for q in range(a - w_ // 2 + 24, a + w_ // 2 - 10, 34) for j in range(max(1, h // 90))]
        d.polygon([(0, 1024), (0, 800), (200, 760), (512, 734), (820, 770), (1024, 830), (1024, 1024)], fill=(196, 206, 214)); [fir(d, int(a), int(b), int(s), (44, 70, 66)) for a, b, s in zip(g.integers(0, 1024, 26), g.integers(850, 1010, 26), g.integers(60, 130, 26))]
    P.append(draw(c, keep))
    for i, c in enumerate(P):  # a border round each
        e = np.minimum(np.minimum(x, y), np.minimum(N - 1 - x, N - 1 - y)); k = np.where(np.minimum(x, N - 1 - x) < np.minimum(y, N - 1 - y), y, x); m = np.abs(k % 64 - 32) + np.abs(e - 32); c = mix(c, rgb('5a1c24'), (e < 62) * 1.); c = mix(c, rgb('c79f52'), ((m < 20) & (m > 9) | (np.abs(e - 60) < 4) | (np.abs(e - 5) < 4)) * 1.); big[i // 2 * N:(i // 2 + 1) * N, i % 2 * N:(i % 2 + 1) * N] = c
    a = big.reshape(N, 2, N, 2, 3).mean((1, 3)); c, h = weave(a, T, 470, 3); save(out, 'tm_tapestries', c, h, np.full((N, N), .05), nk=3)
    # ---- the map: coast, soundings, hills, a rose of winds. No words on it anybody has to read
    W, H = 1024, 768; y, x = np.mgrid[0:H, 0:W]; T.S = 1024; n = noise((H, W), 1.9, 480, 1, 60); land = y + n * 95 - 300 - 90 * np.sin(x * .006); pa = noise((H, W), 1.7, 481, 1, 200); c = rgb('cdb88a') * (1 + pa[..., None] * .06); c = mix(c, rgb('9fb0a0'), (land < 0) * .55)
    for k in range(1, 6): c = mix(c, rgb('5e7470'), smooth(-np.abs(land + k * 17), -2.4, -.8) * (.7 - k * .11))
    c = mix(c, rgb('3c2616'), smooth(-np.abs(land), -4, -2)); g = np.random.default_rng(5)
    def ink(d):
        k = 0
        while k < 60:
            a, b = g.integers(40, 980), g.integers(330, 740)
            if land[b, a] < 60: continue
            s = g.integers(9, 22); d.line([(a - s, b), (a, b - s), (a + s, b)], fill=(70, 46, 28), width=3); d.line([(a, b - s), (a + s * .4, b)], fill=(120, 90, 58), width=2); k += 1
        for a, b in ((200, 430), (520, 380), (820, 420), (610, 610)): d.ellipse((a - 8, b - 8, a + 8, b + 8), fill=(132, 34, 30)); d.line([(a, b), (a + g.integers(-90, 90), b + 120)], fill=(132, 34, 30), width=2)
        for a in np.arange(16) * math.pi / 8: r = 74 if round(a / (math.pi / 8)) % 4 == 0 else 48; d.line([(150, 140), (150 + math.cos(a) * r, 140 + math.sin(a) * r)], fill=(92, 40, 30), width=3)
        d.ellipse((120, 110, 180, 170), outline=(92, 40, 30), width=3); [d.line([(150, 140), (150 + math.cos(a) * 1300, 140 + math.sin(a) * 1300)], fill=(170, 146, 108), width=1) for a in np.arange(16) * math.pi / 8]; d.rectangle((14, 14, 1009, 753), outline=(70, 46, 28), width=4); d.rectangle((24, 24, 999, 743), outline=(150, 110, 60), width=2)
    i = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); ink(ImageDraw.Draw(i)); c = np.asarray(i) / 255.; stain = smooth(noise((H, W), 1.8, 483, 1, 10), 1.1, 1.6); save(out, 'tm_map', mix(c, rgb('8a6a3a'), stain * .3), pa * .03, np.full((H, W), .08), nk=2)


def sky(out, T):
    """What is outside: one long picture of sky and sea going round the west and the north, by day and by night, and the heaven that the ceiling
    becomes. The night ones are bright where the stars are and nearly black between."""
    noise, smooth, mix, rgb, save = T.noise, T.smooth, T.mix, T.rgb, T.save; H, W = 512, 2048; T.S = 512; y, x = np.mgrid[0:H, 0:W]; hz = 300; up = np.clip((hz - y) / hz, 0, 1)
    cl = noise((H, W), 1.8, 501, 1, 60, (1, 3)); c = mix(rgb('cfd8dc') * np.ones((H, W, 1)), rgb('6f8798'), up ** .8); c = mix(c, rgb('e8ecec'), np.clip(smooth(cl, -.2, 1.6) * (1 - up * .4), 0, 1) * .75); c = mix(c, rgb('f3dcb4'), np.exp(-((x - 760) / 330.) ** 2) * np.exp(-up * 9) * .75)
    mount = hz - 16 - np.clip(noise((1, W), 1.5, 503, 2, 60)[0] * 20 + 8, 0, 60); m = (y > mount[None]) & (y < hz); c = mix(c, mix(rgb('aab8c2') * np.ones((H, W, 1)), rgb('8196a4'), np.clip((y - mount[None]) / 30, 0, 1)), m * .8)
    dn = np.clip((y - hz) / (H - hz), 0, 1); wav = noise((H, W), 1.2, 505, 6, 300, (6, 1)); sea = mix(rgb('9fb3bb') * np.ones((H, W, 1)), rgb('32505e'), dn ** .5) * (1 + wav[..., None] * .06); flo = smooth(noise((H, W), 1.4, 507, 4, 90, (5, 1)) - dn * .2, .75, .95); sea = mix(sea, rgb('dfe8ea'), flo * .85); c = np.where((y >= hz)[..., None], sea, c); save(out, 'tm_seaday', np.clip(c, 0, 1), alpha=np.ones((H, W)))
    # the same sea by night, and the ceiling: haunt_textures.py
    # lines of light let into the floor: a white line with a soft edge, coloured by the picture itself, running along u
    H, W = 64, 512; y, x = np.mgrid[0:H, 0:W]; d = np.abs(y - 31.5); q = .75 + .25 * np.sin(x / W * 2 * math.pi) ; c = (np.exp(-(d / 3.2) ** 2)[..., None] * rgb('eaf6ff') + np.exp(-(d / 11) ** 2)[..., None] * mix(rgb('3f9fd0') * np.ones((H, W, 1)), rgb('58d0a0'), .5 + .5 * np.sin(x / W * 4 * math.pi)) * .75) * q[..., None] * np.clip((32 - d) / 8, 0, 1)[..., None]; save(out, 'tm_floorlight', np.clip(c, 0, 1), alpha=np.ones((H, W)))
    # ---- glass: clear quarries that only catch a little light, and the coloured ones round them
    S = T.S = 512; yy, xx = np.mgrid[0:S, 0:S]; q = 64; a, b = (xx + yy) % (2 * q), (xx - yy) % (2 * q); d = np.minimum(np.minimum(a, 2 * q - a), np.minimum(b, 2 * q - b)) / 1.414; k = ((xx + yy) // (2 * q) * 7 + (xx - yy) // (2 * q) * 3) % 5; f = noise(S, 1.2, 530, 2, 60); tone = np.array([.10, .16, .08, .20, .13])[k] * (1 + f * .4); c = rgb('b8d4d8') * tone[..., None] * smooth(d, 2, 6)[..., None]; c = c + rgb('f4e2b0') * (smooth(-np.abs(d - 5), -2.5, -.5) * .12)[..., None]; save(out, 'tm_quarry', np.clip(c, 0, 1), alpha=np.ones((S, S)))
    cols = np.array([rgb(h) for h in ('c23a34', 'e0a83c', '2f6fb8', '3a9a6a', '8a4aa8', 'e8dcb0')]); k = (xx // 64 + (yy // 64) * 2) % 6; d = np.minimum(np.minimum(xx % 64, 64 - xx % 64), np.minimum(yy % 64, 64 - yy % 64)); c = cols[k] * (.55 + f[..., None] * .10) * smooth(d, 2, 7)[..., None]; save(out, 'tm_stained', np.clip(c, 0, 1), alpha=np.ones((S, S)))
    # one window that is lit from within: a candle on a white mountain, under the northern sky, in leaded pieces
    from scipy.spatial import cKDTree
    W, H = 256, 512; y, x = np.mgrid[0:H, 0:W].astype(float); g = np.random.default_rng(77); pts = np.array([(i * 25 + g.uniform(2, 23), j * 29 + g.uniform(2, 27)) for i in range(-1, 11) for j in range(-1, 19)]); cy = 268.
    ring = [(128 + r * math.sin(t) , cy + r * math.cos(t)) for r, n in ((26, 8), (52, 14), (80, 20)) for t in np.arange(n) * 2 * math.pi / n + r]; pts = np.array([p for p in pts if math.hypot(p[0] - 128, p[1] - cy) > 98 and not (abs(p[0] - 128) < 34 and p[1] > cy)] + ring + [(128 + s * 9, z) for s in (-1, 1) for z in range(330, 470, 28)] + [(128 + s * 28, z) for s in (-1, 1) for z in range(330, 520, 26)])
    d, k = cKDTree(pts).query(np.stack([x.ravel(), y.ravel()], 1), 2); lead = (d[:, 1] - d[:, 0]).reshape(H, W); k = k[:, 0].reshape(H, W); px, py = pts[:, 0], pts[:, 1]; t = g.uniform(-1, 1, len(pts)); r = np.hypot(px - 128, py - cy); col = np.zeros((len(pts), 3))
    ridge = 372 + 34 * np.sin(px / 27.) + 18 * np.sin(px / 11. + 1); sky = np.clip(py / 260, 0, 1)
    for i in range(len(pts)):
        c = rgb('1c3a92') * (1 - sky[i]) + rgb('5a3f9e') * sky[i]; a = math.exp(-((py[i] - 92 - 34 * math.sin(px[i] / 38)) / 34) ** 2); c = c * (1 - a) + rgb('2fc092') * a
        if py[i] > ridge[i]: c = rgb('dbeaf2') if py[i] < ridge[i] + 60 else rgb('5f8fc4')
        if r[i] < 98: c = rgb('fff0b0') if r[i] < 36 else rgb('ffc24a') if r[i] < 66 else rgb('e06a34')
        if abs(px[i] - 128) < 14 and 322 < py[i] < 470: c = rgb('fff6dc')
        elif abs(px[i] - 128) < 38 and py[i] >= 470: c = rgb('c9962e')
        if min(px[i], 255 - px[i]) < 13: c = rgb('b5263a') if int(py[i] / 29) % 2 else rgb('d8a83a')
        col[i] = c * (1 + .16 * t[i])
    glow = .60 + .52 * np.exp(-(np.hypot(x - 128, (y - cy) * .8) / 150) ** 2); T.S = 512; f = noise(512, 1.4, 533, 3, 60)[:H, :W]; c = col[k] * glow[..., None] * (1 + .07 * f[..., None]); m = smooth(lead, 1.6, 4.4)[..., None]; save(out, 'tm_jewel', np.clip(c * m + rgb('0c0b0c') * (1 - m), 0, 1), alpha=np.ones((H, W)))
