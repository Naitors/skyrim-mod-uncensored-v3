"""What only Quintilla wears of our own make. Her looks are in data/looks/Quintilla.json, the rules in expansion-build.md, "How the eight look"."""
import math
import numpy as np
from house_people import worn, hair, skin, neck, HEAD, CHEST, NECK, BONE
from fine import unit, curve, rod, turned, drop, ring


# ---------------------------------------------------------------- Quintilla: hair piled high on a tall jet comb, and the longest bare neck in the house
@worn(HEAD)
def quin_comb(m):
    """Hair swept up and wound high, smooth as poured ink, and a tall comb of jet lace standing in it, set with garnets. The last pin
    that holds it all is a small silver corkscrew."""
    h = hair('Quintilla'); drop(m, h, (0, -3.6, 10.2), 1, 16, 9, (6.5, 6.7, 4.7)); drop(m, h, (0, -3.9, 14.6), 1, 14, 8, (4.8, 5., 4.4)); n = 17
    for i in range(n):  # up from the hairline, all the way round, turning as they rise
        a = i * 6.2832 / n + .1; q = [(6.35, 7.4, 6.2, 0.), (6.75, 7.5, 9.6, .22), (5.9, 6.5, 13.2, .55), (4.4, 4.9, 16., .95), (2.6, 2.9, 17.6, 1.5)]; c = curve([(rx * math.cos(a + k), -3.2 - .12 * (z - 6) + ry * math.sin(a + k), z) for rx, ry, z, k in q], 11); rod(m, h, c, [.25, 1.45, 1.6, 1.3, .4], 5, flat=.38, out=c - np.array([0, -3.8, 9.]), sc=26., around=.5, ends='open')
    for k in range(3):  # the coil on top
        t = np.linspace(0, 1, 32); a = k * 2.094 + t * 2 * math.pi * 1.3; r = 3.5 * (1 - t) ** .55 + .25; p = np.stack([r * np.cos(a), -4.2 + r * 1.05 * np.sin(a), 16.4 + 5.6 * t ** .85], 1); rod(m, h, p, [.4, 1.35, 1.4, 1.2, .9, .2], 7, flat=.7, out=p - np.array([0, -4.2, 15.]), around=1, ends='open')
    for s in (1, -1):  # one long curl left loose at each side of the neck
        t = np.linspace(0, 1, 34); p = np.stack([s * (6.5 + .4 * t) + s * (.25 + .75 * t) * np.cos(t * 15), -4.6 - .8 * t + (.25 + .75 * t) * np.sin(t * 15), 6.4 - 17.3 * t], 1); rod(m, h, p, [.15, .5, .62, .6, .5, .02], 5, flat=.5, out=(s, -.2, 0), ends='open')
    W = 11.8; top = lambda x: 28.2 - 8.6 * (abs(x) / W) ** 2.1; Y = lambda z: -8.2 - .012 * (z - 11) ** 2; pt = lambda x, z: np.array([x, Y(z) + .018 * x * x, z])  # the comb: thin, a little curved, all air
    ribs = np.linspace(-W, W, 13); jet = lambda P, r, k, **w: rod(m, 'fjet', P, r, k, ends='open', **w)
    jet([pt(x, top(x)) for x in np.linspace(-W, W, 27)], [.12, .34, .42, .34, .12], 6, flat=.7, out=(0, 1, .2)); jet([pt(x * .55, 17.2 - .014 * x * x) for x in np.linspace(-W, W, 15)], [.2, .42, .2], 6, flat=.7, out=(0, 1, 0)); jet([pt(x * .8, 23.4 - .026 * x * x) for x in np.linspace(-W, W, 19)], [.1, .22, .1], 5)
    for i, x in enumerate(ribs):
        z0, z1 = 17.2 - .014 * x * x, top(x); jet([pt(x * .43, 11.4), pt(x * .48, 13.4), pt(x * .56, z0)], [.05, .2, .24], 4); jet(curve([pt(x * .55, z0), pt(x * .8, 23.4 - .026 * x * x), pt(x, z1)], 6), [.17, .12, .15], 4)
        c = pt(x, z1 + .75); turned(m, 'fjet', [(.12, -.6), (.38, -.42), (.48, -.14)], 6, c); drop(m, 'wgarnet', c + [0, 0, .62], .62, 8, 6, (1, 1, 1.45))
        if i < 12:  # scrolls between the ribs, and a pointed arch over each pair
            x2 = ribs[i + 1]; mx = (x + x2) / 2; za, zb = 17.6 - .014 * mx * mx, 22.9 - .026 * mx * mx
            for d in (1, -1): jet([pt(mx * (.59 + .12 * t) + d * (.72 * (1 - t) ** 1.2 * math.cos(t * 7.5)), za + (zb - za) * (.12 + .5 * t) + .55 * math.sin(t * 7.5) * (1 - t)) for t in np.linspace(0, 1, 11)], [.11, .11, .03], 3)
            jet(curve([pt(x * .81, 23.6 - .026 * x * x), pt(x * .8 + x2 * .16, zb + (top(mx) - zb) * .6), pt(mx * .97, top(mx) - .25), pt(x2 * .8 + x * .16, zb + (top(mx) - zb) * .6), pt(x2 * .81, 23.6 - .026 * x2 * x2)], 11), .11, 3); drop(m, 'wgarnet', pt(mx * .92, zb + (top(mx) - zb) * .42), .27, 6, 5)
    a, b = np.array([5.6, -5.6, 17.9]), np.array([-9.3, -2.6, 15.3]); d = unit(b - a); u = unit(np.cross(d, (0, 0, 1.))); v = np.cross(d, u); L = np.linalg.norm(b - a)  # and through the coil, from side to side, the corkscrew
    rod(m, 'fsilver', [a, a + d * 1.2, a + d * (L - 4.)], [.2, .15, .15], 6, ends='open'); t = np.linspace(0, 1, 30); w = np.minimum(t * 5, 1) * .56; rod(m, 'fsilver', a + d * (L - 4. + 4. * t)[:, None] + u * (w * np.cos(t * 25))[:, None] + v * (w * np.sin(t * 25))[:, None], [.15, .15, .13, .02], 5, ends='open')
    ring(m, 'fsilver', a - d * 1.02, .82, .19, u, 14, 6); turned(m, 'fsilver', [(.18, -.2), (.34, 0), (.18, .2)], 8, a + d * .2, np.stack([u, v, d], 1))

@worn(CHEST)
def quin_chain(m):
    "One fine silver chain round a long bare neck, and on it a single red stone in four claws."
    lie = lambda x, z, o: (x, skin(x, z) + o, z); at = lambda a, z, o: tuple(neck(a, z, o) + np.array(BONE[NECK])); half = [at(2.6, .75, .3), at(2.1, .6, .28), at(1.6, .4, .28), at(1.1, .15, .3), lie(3., 106.3, .42), lie(1.9, 104.7, .42), lie(.75, 103.3, .5)]
    P = curve([(-x, y, z) for x, y, z in half[::-1]] + [at(math.pi, .8, .3)] + half, 61) - np.array(BONE[CHEST]); k = 13
    rod(m, 'fsilver', P[k - 1:-k + 1], .075, 3, ends='open')  # behind it is a cord of links too fine to count; in front, where he looks, they are links
    c = np.array(lie(0, 102.6, .62)) - BONE[CHEST]; ring(m, 'fsilver', c + [0, 0, .98], .3, .07, (1, 0, .1), 9, 4)
    for q in (P[:k][::-1], P[-k:]):  # from the side of the neck to the ring over the stone
        q = curve([*(q[::4] if abs(q[0][0]) > abs(q[-1][0]) else q[::-1][::4]), c + [math.copysign(.12, q[0][0]), 0, 1.2]], 60)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = math.ceil(s[-1] / .5); T = unit(np.gradient(q, axis=0))
        for i, z in enumerate((np.arange(n) + .5) * s[-1] / n):
            o = np.array([np.interp(z, s, q[:, j]) for j in range(3)]); d = unit(np.array([np.interp(z, s, T[:, j]) for j in range(3)])); u = unit(np.cross(d, [0, 1., 0])); u = u if i % 2 else np.cross(d, u); a = np.arange(6) * 1.0472; rod(m, 'fsilver', o + np.cos(a)[:, None] * d * .36 + np.sin(a)[:, None] * u * .19, .058, 3, closed=True)
    drop(m, 'wgarnet', c - [0, 0, .3], .78, 12, 8, (.78, .52, 1.12)); [rod(m, 'fsilver', curve([c + [0, .02, .78], c + [.5 * math.cos(q), .4 * math.sin(q), .42], c + [.62 * math.cos(q), .44 * math.sin(q), -.1]], 5), [.11, .08, .05], 4, ends='open') for q in np.arange(4) * 1.571 + .785]
