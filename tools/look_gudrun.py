"""What only Gudrun wears of our own make. Her looks are in data/looks/Gudrun.json, the rules in expansion-build.md, "How the eight look"."""
import math
import numpy as np
from meshlib import rotx, roty, rotz
from house_people import worn, hair, hang, rng, HEAD
from fine import unit, curve, along, rod, sheet, turned, drop


# ---------------------------------------------------------------- Gudrun: an ember cloth round her head, a visor on it, two plaits, and the chalk she writes bills with
@worn(HEAD)
def gud_visor(m):
    """A smith's visor of smoked ember glass in a riveted iron rim, pushed up on her brow, on a folded cloth of the same color knotted
    behind. And the stump of chalk for the bill, behind her right ear."""
    A = np.linspace(-math.pi / 2, 1.5 * math.pi, 45); lie = lambda a, z, o: (( 6.95 + o) * math.cos(a), .5 + (9.75 + o) * math.sin(a), 6.7 + z + .55 * math.sin(a) + .12 * math.sin(3 * a + 1))
    folds = [(-1.55, 0.), (-1.45, .34), (-.95, .52), (-.6, .3), (-.3, .56), (.25, .66), (.6, .4), (.9, .6), (1.35, .42), (1.5, 0.)]; sheet(m, 'fember', [[lie(a, z * (1 - .16 * abs(math.sin(a / 2 + .785)) ** 6), o + .07 * math.sin(5 * a + 3 * z)) for a in A] for z, o in folds], wrap=True, two=False, sc=7.)
    k = np.array(lie(-math.pi / 2, 0, .9)); rod(m, 'fember', curve([k + [-1.5, .5, .5], k + [-.7, -.55, .25], k + [.55, -.6, -.2], k + [1.4, .45, -.55]], 9), [.5, .85, .95, .55], 7, flat=.7, out=(0, -1, 0), sc=7.); rod(m, 'fember', curve([k + [.1, -.25, 1.35], k + [-.05, -1.15, .1], k + [.05, -.3, -1.3]], 8), [.45, .7, .45], 6, flat=.6, out=(0, -1, 0), sc=7.)
    for s, l, q in ((1, 7.2, .5), (-1, 5.6, -.2)):  # the two ends of it, one longer than the other
        c = curve([k + [s * .3, -.4, -.8], k + [s * 1.5, -1.15, -1.8], k + [s * 2.1, -.9 + q * .5, -.6 * l], k + [s * 1.7, -.3 + q, -l]], 8); w = along([.45, .95, 1.25, 1.05], 8); sheet(m, 'fember', [[c[i] + [u * w[i], .22 * math.sin(u * 2.4 + i * .8), .12 * u * s - (.5 * abs(u) if i == 7 else 0)] for u in (-1, -.35, .35, 1)] for i in range(8)], sc=7.)
    R = rotx(34); c = np.array([0, 10.75, 10.9]); at = lambda a, z, o=0.: c + R @ np.array([(8.1 + o) * math.sin(a), (4.4 + o) * math.cos(a) - 3.2 - .055 * z * z, z]); W = 1.18; H = lambda a: 3.5 - .55 * (a / W) ** 2
    B = np.linspace(-W, W, 19); zz = np.linspace(-1, 1, 6); sheet(m, 'flens', [[at(a, H(a) * z) for a in B] for z in zz], uv=np.stack(np.meshgrid(np.linspace(.02, .98, 19), np.linspace(.98, .02, 6)), -1), thick=.16)
    q = 7; rim = [at(a, H(a)) for a in B] + [at(W + .055 * math.cos(t), H(W) * t2) for t, t2 in zip(np.linspace(-1, 1, q), np.linspace(.86, -.86, q))] + [at(a, -H(a)) for a in B[::-1]] + [at(-W - .055 * math.cos(t), H(W) * t2) for t, t2 in zip(np.linspace(-1, 1, q), np.linspace(-.86, .86, q))]
    rim = curve(rim, 52, True); rod(m, 'firon', rim, .37, 6, flat=1.35, out=rim - (c + R @ np.array([0, -3., 0])), closed=True)
    [turned(m, 'firon', [(.21, 0), (.17, .1), (.01, .16)], 6, at(a, s * (H(a) + .02), .5), rotz(-math.degrees(a)) @ rotx(-90 + 34)) for a in np.linspace(-W * .88, W * .88, 7) for s in (1, -1)]; rod(m, 'firon', [at(0, H(0) * z, .12) for z in np.linspace(-1, 1, 5)], [.24, .13, .24], 5, ends='open')
    for s in (1, -1):  # an iron ear on either side, riveted through the cloth, and two bent arms from it to the rim
        h = np.array([s * 7.5, 4.6, 7.2]); turned(m, 'firon', [(1.32, 0), (1.34, .25), (1.16, .5), (.78, .62), (.7, .86), (.34, 1.08), (.02, 1.16)], 14, h, roty(s * 90))
        rod(m, 'firon', curve([h + [s * .45, 0, 0], h + [s * .7, 1.9, 1.6], at(s * W, -1.2, .3)], 7), [.45, .36, .32], 5, flat=.6, out=(s, 0, 0)); rod(m, 'firon', curve([h + [s * .45, 0, 0], h + [s * .6, 1.3, 3.], at(s * W, 1.5, .3)], 7), [.45, .32, .3], 5, flat=.6, out=(s, 0, 0))
    a, b = np.array([7.75, 3.1, 3.15]), np.array([7.95, -2.3, 4.35]); d = unit(b - a); rod(m, 'gauze', [a, a + d * .5, a + d * 2.6, b - d * .45, b], [.2, .47, .5, .5, .4], 7, out=(1, 0, .2), ends='open', sc=900., around=.004)  # worn to a slant at the end she writes with
    [turned(m, 'gauze', [(r, 0), (.01, .04)], 7, p, np.stack([unit(np.cross([0, 0, 1.], e)), unit(np.cross(e, np.cross([0, 0, 1.], e))), e], 1), sc=900.) for r, p, e in ((.2, a, -d), (.4, b, d))]

@worn(HEAD)
def gud_plaits(m):
    "Two plaits as thick as a wrist, really plaited, down to the chest, each bound in ember-colored cloth."
    h = hair('Gudrun'); g = rng(3)
    for s in (1, -1):
        n = 74; zs = np.array([106, 102.6, 99, 95.5, 92, 88, 84]); C = curve(np.vstack([[(s * 5.9, -2.6, 6.4), (s * 7.4, -2.4, -1.5), (s * 8.2, .2, -7.4), (s * 8., 4., -10.6)], hang(s * np.linspace(7.9, 8.6, 7), zs, 3.7, HEAD)]), n); T = unit(np.gradient(C, axis=0)); O = unit(np.array([s * .55, .85, .1]) - T * (T @ np.array([s * .55, .85, .1]))[:, None]); X = np.cross(O, T); t = np.linspace(0, 1, n); f = along([.6, .98, 1.04, 1.04, 1., .9, .76], n) * (1 - .30 * np.exp(-((np.arange(n) - 5) / 3) ** 2) - .30 * np.exp(-((np.arange(n) - 69) / 3) ** 2)); w = 2 * math.pi * 5.6 * t
        for k in range(3):  # over, under, over
            p = w + k * 2.094; q = C + X * (1.46 * np.sin(p) * f)[:, None] + O * (.76 * np.sin(2 * p) * f)[:, None]; rod(m, h, q, 1.27 * f, 6, flat=.74, out=O + X * (.5 * np.cos(p))[:, None], around=1, ends='open')
        for i in range(6): a = g.uniform(-1.2, 1.2); j = int(g.uniform(6, 62)); rod(m, h, curve([C[j] + O[j] * 1.2 + X[j] * a, C[j + 3] + O[j + 3] * 2. + X[j + 3] * a * 1.8, C[j + 6] + O[j + 6] * 2.4 + X[j + 6] * a * 2. - [0, 0, .6]], 5), [.08, .06, .01], 3, sc=26., ends='open')  # a few that got away
        for j in (5, 69):  # wound cloth, turn upon turn, and a loose end
            q = np.linspace(0, 2 * math.pi * 3.6, 31); L = np.linspace(-1.35, 1.35, 31); F = np.array([C[j] + T[j] * l + (X[j] * math.cos(a) * 1.98 + O[j] * math.sin(a) * 1.5) * f[j] / .70 * (1.12 + .05 * math.sin(a * 1.7)) for a, l in zip(q, L)]); rod(m, 'fember', F, .52, 5, flat=.42, out=F - C[j] - T[j] * L[:, None], ends='open', sc=7.); e = F[-1]; rod(m, 'fember', curve([e, e + O[j] * .8 + [s * .4, 0, -1.6], e + O[j] * .5 + [s * .9, 0, -3.8]], 6), [.42, .55, .6], 5, flat=.25, out=O[j], sc=7.)
        for i in range(8): a, b = g.uniform(-1, 1, 2); rod(m, h, curve([C[-4] + X[-4] * a * .7 + O[-4] * b * .5, C[-1] + X[-1] * a * 1.3 + O[-1] * b * .8 - [0, 0, .6], C[-1] + X[-1] * a * 1.6 + O[-1] * b - [0, 0, 2.8 + g.uniform(0, 2)], C[-1] + X[-1] * a * .7 + O[-1] * b * .6 - [0, 0, 4.8 + g.uniform(0, 2.4)]], 8), [.5, .72, .5, .02], 5, flat=.6, out=O[-1], sc=26., ends='open')
