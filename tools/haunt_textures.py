"""What haunts the castle, as pictures: mist, light falling through tall windows, cold flames, the sky under the vault. Synthesised here, like the rest."""
import math
import numpy as np
from scipy import ndimage as ndi


def main(out, T):
    noise, smooth, mix, rgb, save = T.noise, T.smooth, T.mix, T.rgb, T.save; full = lambda h, c: np.ones((h, h, 3)) * rgb(c)
    # mist: long wisps, thin places between them. It covers; it gives no light
    S = T.S = 512; a = noise(S, 1.9, 601, 1, 40, (1, 1.8)); b = noise(S, 1.6, 602, 2, 90, (1, 2.2)); d = smooth(a + b * .45, -1.1, 2.1)
    save(out, 'tm_mist', mix(full(S, '161d26'), rgb('2a3542'), smooth(a, -.5, 2.)), alpha=d * .62)
    # light through a tall window. Left half: the shaft in the air, u across it, v along it. Right half: the window's shape on the floor, the far end softer
    S = 512; y, x = np.mgrid[0:S, 0:S]; u = (x % 256) / 256 + 1 / 512; v = (y + .5) / S; edge = smooth(u, .0, .22) * smooth(1 - u, .0, .22); st = .72 + .28 * np.sin(u * 6 * math.pi) ** 2; dust = np.clip(1 + noise(S, 1.5, 603, 2, 60, (4, 1)) * .16, .4, 1.5)
    shaft = edge * st * dust * (1 - v) ** 1.1
    w = np.abs(u - .5); top = .40 * np.sqrt(np.clip(1 - np.clip((.42 - v) / .40, 0, 1) ** 1.6, 0, 1)); soft = .012 + .035 * (1 - v); inside = smooth(top - w, -soft, soft) * smooth(.97 - v, -.02, .02); bars = 1 - .8 * np.maximum(1 - smooth(np.minimum(np.abs(u - .5), np.abs(np.abs(u - .5) - .20)), .004, .012 + soft * .5), 1 - smooth(np.abs((v * 9) % 1 - .5) / 9, .003, .008 + soft * .5))
    patch = inside * bars * dust; k = np.where(x < 256, shaft, patch)
    save(out, 'tm_moonbeams', full(S, '6f93c8'), alpha=k * np.where(x < 256, .17, .27)); save(out, 'tm_sunbeams', full(S, 'c9a877'), alpha=k * np.where(x < 256, .19, .24))
    # a flame that burns without heat: pale at the heart, blue-green round it
    H, W = 256, 128; y, x = np.mgrid[0:H, 0:W]; t = 1 - y / H; wd = .30 * np.clip(np.sin(np.clip(t * 1.04, 0, 1) ** .62 * math.pi), 0, 1) + 1e-3; q = np.abs(x / W - .5 + .05 * np.sin(t * 7) * t) / wd; core = np.clip(1 - q, 0, 1); hot = core ** .7 * smooth(1 - t, 0, .3)
    yy, xx = np.mgrid[0:128, 0:128]; g = np.clip(1 - np.hypot(xx - 63.5, yy - 63.5) / 64, 0, 1) ** 2.2; save(out, 'tm_ghostglow', np.ones((128, 128, 3)) * rgb('7fc0c2') * g[..., None], alpha=g * .5)  # the air round a cold flame
    c = mix(rgb('0f5a58'), rgb('7fd9c6'), smooth(hot, .1, .6)); c = mix(c, rgb('dff6ee'), smooth(hot, .55, 1.) * .8); c = mix(c, rgb('3f63d0'), np.exp(-((t - .07) / .07) ** 2) * .7 * smooth(core, 0, .3)); save(out, 'tm_ghostflame', c * smooth(hot, 0, .5)[..., None] * .82, alpha=smooth(hot, 0, .5) * .9)
    # the sky under the vault. The stars have been turning for a very long time round places where there is no star
    S = T.S = 1024; g = np.random.default_rng(77); yy, xx = np.mgrid[0:S, 0:S]; neb, neb2 = noise(S, 2.1, 610, 1, 20), noise(S, 1.9, 611, 1, 26); c = mix(full(S, '03060c'), rgb('08202a'), smooth(neb, -.2, 2.2)); c = mix(c, rgb('0f3d38'), smooth(neb - .4 * neb2, .7, 2.8) * .8); c = mix(c, rgb('1d1030'), smooth(neb2, .5, 2.4) * .85)
    c = mix(c, rgb('010204'), smooth(noise(S, 1.7, 612, 2, 30), .6, 2.) * .75); L = np.zeros((S, S)); C = ((300, 320, 290), (770, 700, 330), (820, 180, 170), (180, 830, 190))
    for cx, cy, R in C:
        for _ in range(int(R * .62)):
            r = R * math.sqrt(g.uniform(.006, 1)); a0 = g.uniform(0, 6.283); n = max(3, int(r * g.uniform(.25, .75))); a = a0 + np.linspace(0, n / r, n); m = g.random() ** 3 * .9 + .1; f = (1 - (r / R) ** 3) * m * np.sin(np.linspace(.15, 3.0, n)); np.maximum.at(L, ((cy + r * np.sin(a)).astype(int) % S, (cx + r * np.cos(a)).astype(int) % S), f)
    st = np.zeros((S, S)); ys, xs = g.integers(0, S, 900), g.integers(0, S, 900); st[ys, xs] = g.random(900) ** 6; big = np.zeros((S, S)); ys, xs = g.integers(0, S, 13), g.integers(0, S, 13); big[ys, xs] = g.uniform(.4, 1, 13)
    s = ndi.gaussian_filter(L, .6, mode='wrap') * 1.1 + ndi.gaussian_filter(L, 3, mode='wrap') * .5 + ndi.gaussian_filter(st, .7, mode='wrap') * 4; b = ndi.gaussian_filter(big, 1.2, mode='wrap') * 8 + ndi.gaussian_filter(big, 9, mode='wrap') * 50
    save(out, 'tm_heaven', np.clip(c + s[..., None] * rgb('9fc4cc') + b[..., None] * rgb('a8d8cc'), 0, 1), alpha=np.ones((S, S)))
    # moonlight on the sea: black ice, a road of light, a small high moon with a ring round it
    H, W = 512, 2048; y, x = np.mgrid[0:H, 0:W]; hz = int(H * .56); up = np.clip(1 - y / hz, 0, 1); T.S = 512; cl = noise((H, W), 1.8, 620, 1, 30, (1, 3)); mx, my = 430, 92; rr = np.hypot(x - mx, y - my); c = mix(np.ones((H, W, 1)) * rgb('1b2a3c'), rgb('060a13'), up ** .6); c = c + (np.exp(-rr / 70) * .42 + np.exp(-((rr - 74) / 7) ** 2) * .07 + np.exp(-rr / 260) * .14)[..., None] * rgb('a9c4e6'); c = c * (1 - (smooth(cl, .1, 1.8) * .45)[..., None]); c = mix(c, rgb('e6eefa'), smooth(17 - rr, -1.2, 1.2))
    ridge = hz - 14 - 16 * smooth(noise((H, W), 1.6, 621, 2, 40)[0], -.4, 2.)[x]; c = np.where((y > ridge)[..., None], rgb('0a111b'), c); dn = np.clip((y - hz) / (H - hz), 0, 1); wav = noise((H, W), 1.1, 622, 6, 300, (6, 1)); road = np.exp(-((x - mx) / (26 + 120 * dn)) ** 2) * (.45 + .4 * wav); flo = smooth(noise((H, W), 1.4, 623, 4, 90, (5, 1)) - dn * .2, .7, .95)
    sea = rgb('0b1522') * (1 + wav[..., None] * .16) + np.clip(road, 0, 1)[..., None] * rgb('8fb0d8') * .55; sea = mix(sea, rgb('33465c'), flo * (.35 + .5 * np.exp(-((x - mx) / 230) ** 2))); c = np.where((y >= hz)[..., None], sea, c); save(out, 'tm_seanight', np.clip(c, 0, 1), alpha=np.ones((H, W)))
