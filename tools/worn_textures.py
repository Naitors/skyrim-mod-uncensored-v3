"""Textures for what the six wear: hair that runs in strands, polished horn, fin, fine cloth, and the painted room that
everything gold, iron, jet and pearl reflects. All synthesised here, like everything else."""
import numpy as np
from scipy import ndimage as ndi

HAIR = {'hairblack': ('0c0a0e', '2b252c'), 'hairbrown': ('2a1a10', '6d4a2c'), 'hairwheat': ('86703f', 'ecd9a4'), 'hairred': ('4a1a0a', 'a8542a'), 'hairsea': ('0b2f40', '3f94a4')}
_u = lambda v: np.asarray(v, float) / np.linalg.norm(v)
FIRE = _u((.75, .55, -.18)); SLIT = _u((-.85, .35, .2)); CANDLES = [_u(v) for v in ((.2, .9, .25), (-.35, .85, .1), (.9, -.3, .2), (-.6, -.75, .15), (.1, -.9, .3), (.55, .2, .8), (-.3, .3, .9), (-.9, -.2, .05))]
def hearth(d):
    "What a polished thing sees from the middle of the hall, in the direction d: dark beams, one fire, a few flames, a cold window."
    d = d / np.linalg.norm(d, axis=-1, keepdims=True); up = d[..., 2:3]; c = np.array([.050, .040, .034]) * (1 + .5 * np.clip(-up, -1, 1)) + np.array([.10, .075, .05]) * np.exp(-(up / .35) ** 2)
    k = (d @ FIRE)[..., None]; c = c + np.array([1., .52, .20]) * (np.exp(16 * (k - 1)) * .9 + np.exp(3.5 * (k - 1)) * .30) + np.array([1., .9, .6]) * np.exp(90 * (k - 1)) * .6
    for q in CANDLES: k = (d @ q)[..., None]; c = c + np.array([1., .80, .50]) * (np.exp(420 * (k - 1)) * .95 + np.exp(40 * (k - 1)) * .16)
    k = d @ SLIT; s = _u(np.cross(SLIT, (0, 0, 1))); a, b = d @ s, d @ np.cross(SLIT, s); w = np.clip((.16 - np.abs(a)) / .05, 0, 1) * np.clip((.30 - np.abs(b)) / .06, 0, 1) * (k > 0); return np.clip(c + np.array([.50, .60, .68]) * w[..., None], 0, 1)

def main(out, T):
    noise, mix, rgb, save, smooth = T.noise, T.mix, T.rgb, T.save, T.smooth; T.S = S = 256; y, x = np.mgrid[0:S, 0:S]
    # hair: fine across, long along, with a slow shine that moves over the whole lock
    f = noise(S, .55, 700, 6, 128, (1, 26)); g = noise(S, 1.1, 701, 2, 60, (1, 12)); w = noise(S, 1.6, 702, 1, 6, (1, 1))
    for i, (k, (a, b)) in enumerate(HAIR.items()): t = np.clip(.42 + f * .17 + g * .12 + w * .06, 0, 1); save(out, 'tm_' + k, mix(rgb(a), rgb(b), t), f * .22 + g * .25, np.clip(.5 + f * .16 + g * .1, 0, 1), nk=3.4)
    # what Maud wears of the woods, on one card: honey-colored hair and leaves (left half), bark (the next quarter), a moth's wing (the last: v runs from its root to its rim)
    fh = noise(S, .5, 706, 14, 128, (1, 40)); t = np.clip(.5 + fh * .13 + g * .10 + w * .08, 0, 1); c = mix(rgb('5e2c16'), rgb('b0703c'), t); h = fh * .12 + g * .16; X = x / S; V = y / S; b = noise(S, .9, 704, 6, 90, (1, 5)); c = np.where((X >= .5)[..., None], mix(rgb('2a1c12'), rgb('75583a'), np.clip(.42 + b * .2, 0, 1)), c); h = np.where(X >= .5, b * .3, h)
    U = (X - .75) * 4; q = np.sin(2 * np.pi * (V * 3.2 + .10 * np.sin(U * 7))); m = mix(rgb('54381f'), rgb('b08a58'), np.clip(.5 + q * .26 + noise(S, .8, 705, 20, 110) * .10, 0, 1)); e = np.hypot((U - .5) * .55, V - .6); m = mix(m, rgb('ecdcb4'), 1 - smooth(e, .085, .12)); m = mix(m, rgb('1c120c'), 1 - smooth(e, .05, .075)); m = mix(m, rgb('2c1c10'), smooth(V, .92, .99)); c = np.where((X >= .75)[..., None], m, c); save(out, 'tm_maud', c, np.where(X >= .75, 0 * h, h), np.where(X < .5, .42 + f * .1, .08), nk=3)
    # a river pearl: gray-white, with a breath of rose and one of green, and not aged like the house's own
    n = noise(S, 1.6, 760, 1, 9); r = noise(S, 1., 761, 2, 60, (5, 1)); v = y / S; c = mix(rgb('7f8b92'), rgb('c9cbc6'), np.clip(.5 + n * .20 + r * .07, 0, 1)); c = mix(c, rgb('c4a9a6'), np.exp(-((v - .36 + n * .05) / .10) ** 2) * .45); c = mix(c, rgb('93b5a8'), np.exp(-((v - .66 + n * .05) / .10) ** 2) * .45); save(out, 'tm_riverpearl', c * .92, n * .02, 1 + 0 * n, nk=1)
    n = noise(S, 1.4, 770, 2, 40); r = noise(S, .6, 771, 10, 128, (12, 1)); save(out, 'tm_fsilver', mix(rgb('8c9096'), rgb('d2d6d8'), np.clip(.62 + n * .16 + r * .10, 0, 1)), n * .05 + r * .04, .9 + n * .06, nk=1.5)  # silver somebody still polishes
    n = noise(S, 1.4, 772, 2, 40); r = noise(S, .6, 773, 10, 128, (12, 1)); save(out, 'tm_wgold', mix(rgb('8c6420'), rgb('d8b060'), np.clip(.55 + n * .16 + r * .10, 0, 1)), n * .05 + r * .04, .9 + n * .06, nk=1.5)  # old gold, but handled every day
    n = noise(S, 1.6, 774, 1, 7); save(out, 'tm_wgarnet', mix(rgb('3a0408'), rgb('8c121e'), np.clip(.55 + n * .18, 0, 1)), n * .01, 1 + 0 * n, nk=1)  # a garnet, dark right through
    # horn: ash at the root, black glass at the tip, growth lines crowding together towards it. v runs root to tip once
    v = y / S; r = np.sin(2 * np.pi * (26 * v ** 1.15 + noise(S, 1.4, 710, 1, 8) * .10)); n = noise(S, 1.1, 711, 3, 120, (1, 7)); fade = 1 - smooth(v, .62, .95)
    c = mix(rgb('8a7763'), rgb('2a211c'), smooth(v, .05, .55)); c = mix(c, rgb('0e0b0c'), smooth(v, .5, .92)); c = c * (1 + (.16 * r * fade + n * .07)[..., None]); save(out, 'tm_fhorn', c, r * .28 * fade + n * .07 * fade, np.clip(.35 + .55 * smooth(v, .4, .95), 0, 1), nk=3.5)
    # a fin: rays fine as wire, clear between them, brighter along the edge. v runs root to edge
    u = x / S * 9; d = np.abs(u - np.round(u)); fine = np.abs(u * 3 - np.round(u * 3)); ray = np.exp(-(d / .05) ** 2); ray2 = np.exp(-(fine / .10) ** 2) * smooth(v, .35, .8) * .5; vein = np.exp(-(np.abs(noise(S, 1.5, 720, 2, 30)) / .10) ** 2) * .22
    c = mix(rgb('1d6c7e'), rgb('9fe6e4'), smooth(v, .1, 1.)); c = mix(c, rgb('0f4354'), np.clip(ray * .8, 0, 1)); c = mix(c, rgb('d8fbf6'), np.clip(ray2 * .6 + vein, 0, 1)); al = np.clip(.62 - .24 * smooth(v, .1, .9) + ray * .5 + ray2 * .3 + vein * .4, 0, 1) * (1 - smooth(v, .955 - .05 * np.cos(u * 2 * np.pi), .995 - .02 * np.cos(u * 2 * np.pi)))
    save(out, 'tm_webbing', c, ray * .5 + ray2 * .2, .7 + ray * .3, nk=3, alpha=al)
    # cloth seen close: linen gauze, starched cotton, wool dyed ember. One thread is two or three pixels
    def close(nm, a, b, k, seed, slub, spec, nk): wx, wy = np.sin(x * 2 * np.pi / k) * .5 + .5, np.sin(y * 2 * np.pi / k) * .5 + .5; o = ((x // k + y // k) % 2); h = np.where(o, wx, wy); s = noise(S, .9, seed, 3, 90, (1, 14)) * o + noise(S, .9, seed + 1, 3, 90, (14, 1)) * (1 - o); save(out, nm, mix(rgb(a), rgb(b), np.clip(.45 + h * .3 + s * slub, 0, 1)), h * .3 + s * .1, spec + 0 * h, nk=nk)
    close('tm_gauze', 'a2937a', 'e6dcc4', 8, 730, .12, .06, 3.5); close('tm_fstarch', 'dcdcda', 'fbfaf6', 4, 732, .04, .22, 1.6); close('tm_fember', '98420f', 'cc6a22', 8, 736, .06, .06, 3.5)
    n = noise(S, 1.7, 734, 1, 14); save(out, 'tm_fwax', mix(rgb('d8c390'), rgb('f7ecd0'), np.clip(.6 + n * .16, 0, 1)), n * .10, .5 + n * .05, nk=2)
    # leather, and smoked glass with a bright rim
    n = noise(S, .9, 740, 8, 120); m = noise(S, 1.5, 741, 1, 14); save(out, 'tm_hide', mix(rgb('2c1a10'), rgb('6a4429'), np.clip(.45 + n * .12 + m * .16, 0, 1)), n * .16, .35 + n * .06, nk=4)
    e = np.minimum(np.minimum(x, S - 1 - x), np.minimum(y, S - 1 - y)) / S; g = noise(S, 1.6, 742, 1, 10); save(out, 'tm_lens', mix(mix(rgb('3a1604'), rgb('c8741a'), np.clip(1 - y / S * .8 + g * .08, 0, 1)), rgb('ffc466'), (1 - smooth(e, 0, .07)) * .7), g * .02, 1 + 0 * g, nk=1.5)
    # a wash of blue has to lie on something: almost nothing, and it never moves
    n = noise(S, 1.8, 745, 1, 10); save(out, 'tm_tint', np.repeat(np.clip(.93 + n * .035, 0, 1)[..., None], 3, -1))
    # stone, for somebody who is made of it: the castle's own grey, veined, a chisel's marks across it, a little moss that nobody planted. And frost, thick in some places and thin in others. Neither ever moves
    n = noise(S, 1.3, 746, 2, 90); m = noise(S, 1.9, 747, 1, 9); v = np.exp(-(np.abs(noise(S, 1.6, 748, 1, 12)) / .06) ** 2); k = noise(S, .8, 749, 10, 60, (1, 5)); c = mix(rgb('8f8f8b'), rgb('dcdcd8'), np.clip(.5 + n * .16 + m * .14 + k * .08, 0, 1)); c = mix(c, rgb('f4f3ee'), v * .5); save(out, 'tm_stonewash', mix(c, rgb('8c9a78'), smooth(m, .9, 1.7) * .45))
    n = noise(S, 1.5, 751, 1, 20); k = noise(S, .7, 752, 24, 126); save(out, 'tm_frostwash', np.repeat(np.clip(.84 + n * .07 + np.clip(k, 0, 3) * .05, 0, 1)[..., None], 3, -1))
    # the room, on six sides: +x -x +y -y +z -z, the way the game's cards are laid out
    q = (np.arange(64) + .5) / 32 - 1; a, b = np.meshgrid(q, q); o = np.ones_like(a); F = [np.stack(v, -1) for v in ((o, -b, -a), (-o, -b, a), (a, o, b), (a, -o, -b), (a, -b, o), (-a, -b, -o))]
    T.cube(f'{out}/textures/tallowmound/tm_hearth_e.dds', [(np.dstack([hearth(np.stack([d[..., 0], d[..., 1], d[..., 2]], -1)), np.ones((64, 64))]) * 255 + .5).astype(np.uint8) for d in F])
    n = noise(S, 1.2, 750, 2, 80); save(out, 'tm_hearth_m', np.repeat(np.clip(.82 + n * .10, 0, 1)[..., None], 3, -1))
