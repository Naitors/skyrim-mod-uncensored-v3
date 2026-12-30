"""What only Eira wears of our own make. Her looks are in data/looks/Eira.json, the rules in expansion-build.md, "How the eight look"."""
import math
import numpy as np
from meshlib import rotx, roty, rotz
from house_people import worn, hair, HEAD, HIP
from fine import unit, curve, rod, turned, drop, ring, chain


# ---------------------------------------------------------------- Eira: a narrow dark column, and gold behind the head
@worn(HEAD)
def eira_needles(m):
    """A coiled knot low on the nape with gold thread wound through it, bound about each lock and lying between them, and two long gold
    needles crossed through it, threaded. The hair is black; the gold is what one sees of her from across a room. And in her right ear, where others wear a ring, a length of the same thread with the needle still on it."""
    h = hair('Eira'); K = np.array([0, -10.8, 1.6]); drop(m, h, K + [0, .9, 0], 1, 18, 10, (4.6, 3.2, 4.2))
    for k in range(3):  # the knot is three locks wound round each other, not a ball
        t = np.linspace(0, 2 * math.pi * 1.62, 34); r = 4.1 - 2.9 * (t / t[-1]) ** .9; a = t + k * 2.094; p = K + np.stack([r * np.cos(a), -.6 - 2.7 * (t / t[-1]) ** .8 + .35 * np.sin(3 * a), r * .92 * np.sin(a)], 1)
        rod(m, h, p, [.5, 1.45, 1.55, 1.45, 1.3, .5], 7, flat=.72, out=p - K + [0, -2.5, 0], around=1, ends='open')
        T = unit(np.gradient(p, axis=0)); O = p - K + [0, -2.5, 0]; O = unit(O - T * (O * T).sum(1)[:, None]); W = np.cross(T, O); R = np.interp(np.linspace(0, 5, 34), range(6), [.5, 1.45, 1.55, 1.45, 1.3, .5]); q = np.linspace(-.35, math.pi + .35, 7); at = lambda i, X: np.array([np.interp(i, range(34), X[:, e]) for e in range(X.shape[1])]) if X.ndim > 1 else np.interp(i, range(34), X)
        for i in (4., 10.5, 17., 23.5):  # bound about, four turns side by side; the half that lies on the neck is left out
            for j in range(4): c, r_ = at(i + .42 * (j - 1.5), p), at(i, R); rod(m, 'wgold', [c + at(i, W) * r_ * 1.05 * math.cos(x) + at(i, O) * r_ * .78 * math.sin(x) for x in q], .13, 3, ends='open')
        rod(m, 'wgold', p[2:31] + W[2:31] * (R[2:31, None] * .98) + O[2:31] * (R[2:31, None] * .42), [.08, .17, .17, .15, .05], 4, ends='open')  # and one lying in the furrow beside it
    for k in range(1, 4): x = -5. + 2.5 * k; rod(m, h, curve([(x * 1.15, -7.6, 6.3 - .06 * x * x), (x * 1.1, -8.9, 5.5), (x * .78, -10.8, 3.4), (x * .3, -11.6, 2)], 10), [.1, 1.2, 1.35, .5], 5, flat=.4, out=(0, -1, .5), sc=26., ends='open')
    dome = lambda a: K + np.array([5.15 * math.cos(a), -.1, 4.75 * math.sin(a)])
    for j in range(3): rod(m, 'wgold', [dome(a) + [0, .34 * (j - 1), 0] for a in np.linspace(0, 2 * math.pi, 25)[:-1]], .15, 4, closed=True)  # three turns round the whole of it, where it sits on the neck
    eyes = []
    for s in (1, -1):
        a, b = np.array([-s * 16.4, -11.8 - s * .75, -11.4]), np.array([s * 17.6, -11.2 - s * .75, 19.6]); d = unit(b - a); u = unit(np.cross(d, (0, 1, 0))); q = lambda t: a + (b - a) * t
        rod(m, 'wgold', [q(t) for t in (0, .05, .13, .25, .42, .6, .76, .88)], [.015, .18, .31, .42, .49, .52, .50, .42], 8, ends='open')
        E = [q(.88) + d * (3.1 * (1 - math.cos(t)) / 2) + u * .55 * math.sin(t) * (1 - .25 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 19)[:-1]]; rod(m, 'wgold', E, .17, 5, closed=True); eyes.append(q(.88) + d * 1.9)  # a real eye, long and narrow
        rod(m, 'wgold', [q(.88) + d * x for x in (3.05, 3.5, 4., 4.6, 5.2)], [.18, .24, .15, .2, .32], 7, ends='open'); drop(m, 'wgarnet', q(.88) + d * 5.8, .85, 10, 8); [ring(m, 'wgold', q(.88) - d * x, .37, .08, d, 9, 3) for x in (.25, .6, .95)]
    A, B = eyes; th = curve([A, A + [-1.2, -.9, -4.2], (A + B) / 2 + [5., -1.6, -6.], K + [0, -4.6, 2.2], (A + B) / 2 + [-5., -1.6, -6.], B + [1.2, -.9, -4.2], B], 50); rod(m, 'wgold', th, .065, 3, ends='open')  # one thread through both, hanging from each eye and drawn up over the knot
    for e, s in ((A, 1), (B, -1)): rod(m, 'wgold', curve([e, e + [s * .5, -.3, -1.6], e + [s * .3, -.4, -3.4], e + [s * .7, -.3, -4.8]], 10), [.065, .065, .02], 3, ends='open')
    L = np.array([-7.15, .55, -.9]); w = lambda *q: (np.array(q) + L) * (-1, 1, 1)  # her right ear: that is the side her lamp stands on
    rod(m, 'wgold', curve([w(.55, -.25, .35), w(-.1, .05, .1), w(-.42, .3, -1.5), w(-.35, .12, -4.4), w(-.3, .3, -6.)], 12), [.075, .075, .07], 4, ends='open'); drop(m, 'wgold', w(-.12, .06, .05), .17, 6, 5)  # through the lobe, with a knot in front, and down
    rod(m, 'wgold', curve([w(.6, -.3, .3), w(.45, -.7, -.7), w(.3, -.55, -1.9)], 6), [.075, .05, .02], 3, ends='open'); e = w(-.3, .3, -6.); ring(m, 'wgold', e - [0, 0, .28], .27, .065, (-.2, 1, 0), 10, 4, 1.5); rod(m, 'wgold', [e - [0, 0, z] for z in (.62, 1.1, 2.1, 3.3)], [.12, .12, .1, .012], 5, ends='open')

@worn(HIP)
def eira_chatelaine(m):
    "On the hip: a chased gold clasp, and on three fine chains a pair of embroidery scissors, a hook, and three bobbins of thread."
    R = rotz(-38) @ rotx(-90); C = np.array([8.4, 6.6, 7.]); turned(m, 'wgold', [(2.05, -.35), (2.5, -.1), (2.55, .1), (2.2, .35), (1.7, .42), (1.5, .62), (1.1, .74), (.02, .8)], 20, C, R)
    n = R @ np.array([0, 0, 1.]); ring(m, 'wgold', C + n * .3, 2.35, .12, n, 20, 4); drop(m, 'velvet', C + n * .85, .72, 10, 7); [drop(m, 'wgold', C + n * .45 + R @ np.array([1.75 * math.cos(a), 1.75 * math.sin(a), 0]), .18, 5, 4) for a in np.linspace(0, 6.283, 11)[:-1]]
    ring(m, 'wgold', C - [0, 0, 2.7] + n * .2, .62, .12, n, 12, 4); top = C - [0, 0, 3.2] + n * .2; ch = lambda e: chain(m, 'wgold', top, e, 0, 1.3, .1, 9, 3)
    a = top + [-3.4, 3.1, -11.5]; ch(a)  # scissors, shaped like a bird's beak
    for s in (1, -1):
        ring(m, 'wgold', a + [s * 1.05, 0, -1.5], .92, .15, (0, 1, .12), 18, 5, 1.25); rod(m, 'wgold', curve([a + [s * .62, .02, -2.5], a + [s * .75, .04, -3.4], a + [s * .12, .06 * s, -4.5], a + [-s * .34, .06 * s, -5.6], a + [-s * .05, .06 * s, -9.4]], 14), [.13, .17, .26, .28, .2, .015], 6, flat=.45, out=(0, 1, 0), ends='open')
    turned(m, 'wgold', [(.27, 0), (.18, .16), (.01, .2)], 8, a + [0, .16, -4.6], rotx(-90)); ring(m, 'wgold', a - [0, 0, .2], .3, .07, (0, 1, 0), 8, 3)
    b = top + [.1, 2.5, -8.]; ch(b); rod(m, 'wgold', curve([b, b - [0, 0, 2.6], b + [.05, 0, -5.2], b + [.9, .2, -6.9], b + [1.35, .3, -6.2], b + [1.0, .25, -5.5]], 17), [.09, .2, .24, .19, .15, .12, .02], 6, ends='open'); [ring(m, 'wgold', b - [0, 0, z], .25, .07, (0, 0, 1), 7, 3) for z in (.9, 1.3, 1.7)]
    c = top + [3.2, 1.9, -9.6]; ch(c)
    for i, mat in enumerate(('wgold', 'velvet', 'wgold')):
        q = c + np.array([(i - 1) * .75, (i - 1) * -.8, -1.3 - 3.1 * i]); turned(m, 'wood', [(.02, -1.3), (1.1, -1.3), (1.12, -1.), (.42, -.88)], 12, q); turned(m, 'wood', [(.42, .88), (1.12, 1.), (1.1, 1.3), (.02, 1.3)], 12, q); turned(m, mat, [(.42, -.92), (.92, -.8), (1., 0), (.92, .8), (.42, .92)], 12, q); [ring(m, mat, q + [0, 0, z], .985 - .08 * z * z, .05, (.06, .04, 1), 12, 3) for z in (-.55, 0, .55)]
        if i < 2: rod(m, 'wgold', [q - [0, 0, 1.3], q + [.75, -.8, -1.8]], .06, 3, ends='open')
