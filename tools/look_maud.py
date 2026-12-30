"""What only Maud wears of our own make. Her looks are in data/looks/Maud.json, the rules in expansion-build.md, "How the eight look"."""
import math
import numpy as np
from meshlib import rotx, roty, rotz
from house_people import worn, hair, hang, skin, stitches, bead, rng, cloth, flames, HEAD, NECK, CHEST, HIP, BONE
from fine import unit, curve, along, rod, sheet, turned, drop, ring, chain, lock


# ---------------------------------------------------------------- Maud: a small figure, long loose hair and a crown of seven flames
CROWN = [(7.7 * math.cos(a), 1.2 + 9.7 * math.sin(a), h) for a, h in zip(np.radians([90, 141, 193, 244, 296, 347, 399]), (9.6, 7.2, 10.6, 6.4, 8.4, 9.9, 6.8))]
def taper(m, c, h, r, seed):
    "A candle-end that has burned for a while: a soft lip, a hollow with a pool in it, and wax that ran and stopped."
    g = rng(seed); c = np.asarray(c, float); a = np.linspace(0, 2 * math.pi, 13); w = .10 * np.sin(2 * a + g.uniform(0, 6)) + .07 * np.sin(3 * a + g.uniform(0, 6))
    sheet(m, 'fwax', [[c + [rr * math.cos(x) * r, rr * math.sin(x) * r, z + k * u * 5 * r] for x, u in zip(a, w)] for rr, z, k in ((1.18, 0, 0), (1.03, .6, 0), (.97, h * .6, 0), (.96, h - .7, .4), (1.02, h - .15, 1), (.92, h + .08, 1), (.70, h - .3, .4), (.02, h - .5, 0))], wrap=True, two=False)
    rod(m, 'wood', curve([c + [0, 0, h - .55], c + [.03, .02, h + .35], c + [.16, .08, h + 1.]], 5), [.12, .10, .07], 4, ends='open'); card(m, 'wood', .5, .75)
    for i in range(3):
        x = i * 2.1 + g.uniform(-.5, .5); L = g.uniform(.35, .85) * h; d = np.array([math.cos(x), math.sin(x), 0]); p = curve([c + d * r * .9 + [0, 0, h + .02], c + d * r * 1.04 + [0, 0, h - .5], c + d * r * 1.05 + [0, 0, h - L * .6], c + d * r * 1.09 + [0, 0, h - L]], 8); rod(m, 'fwax', p, [.16, .24, .2, .26, .02], 5, ends='open')

def card(m, mat, a, b):
    "What was just made of mat goes onto Maud's own card instead, between a and b of its width. (One draw call for hair, leaves, twigs and moth.)"
    for P, N, U, C in m.parts.pop(mat, []): U = U.copy(); k = np.abs(U[..., 0]); U[..., 0] = a + (b - a) * (.04 + .92 * np.minimum(k, 1)); m.parts.setdefault('hairmaud', []).append((P, N, U, C))
circ = lambda a, r=0., z=0.: np.array([(8.05 + r) * math.cos(a), 1.2 + (10.05 + r) * math.sin(a), 7.2 + z + .45 * math.sin(a)])
def moth(m, a):
    "A brown moth, asleep: wings laid flat like a roof, feelers folded back, facing into the wreath. It sits between two candles, where it is warm and nothing burns."
    o = np.array([math.cos(a), math.sin(a), 0]); f = unit(np.array([-math.sin(a), math.cos(a), .12])); u = unit(o * .75 + [0, 0, .8]); u = unit(u - f * (u @ f)); s = np.cross(f, u); c = circ(a, .75, .55); at = lambda x, y, z: c + s * x + f * y + u * z
    rod(m, 'wood', [at(0, y, .12) for y in (-.95, -.6, 0, .55, .85)], [.06, .2, .26, .24, .1], 6, ends='open', sc=5.)
    for q in (1, -1):
        for (x0, y0), (x1, y1), (x2, y2), (x3, y3), h in (((.1, .55), (1.35, .62), (1.75, -.55), (.2, -.35), .16), ((.1, .0), (1.2, -.3), (1.1, -1.35), (.12, -1.05), .08)):  # fore wing over hind wing
            sheet(m, 'cloth', [[at(q * ((1 - v) * ((1 - t) * x0 + t * x1) + v * ((1 - t) * x3 + t * x2) + .1 * math.sin(math.pi * v) * t), (1 - v) * ((1 - t) * y0 + t * y1) + v * ((1 - t) * y3 + t * y2) - .12 * math.sin(math.pi * t), h + .16 * (1 - t) + .02) for t in (0, .35, .7, 1)] for v in (0, .33, .67, 1)], uv=np.stack(np.meshgrid((0, .35, .7, 1), (0, .33, .67, 1)), -1)[..., ::-1])
        rod(m, 'wood', curve([at(q * .06, .82, .16), at(q * .45, 1.15, .22), at(q * .95, .95, .14)], 5), [.035, .05, .02], 3, ends='open')
    card(m, 'cloth', .75, 1.); card(m, 'wood', .5, .75)

@worn(HEAD)
def maud_wreath(m):
    """A folded band of linen across the eyes, a slim wreath of twigs and dried flowers above it, and seven lit candle-ends. Between the
    flowers over her left ear a moth is asleep. It is real."""
    A = np.linspace(0, 2 * math.pi, 45); Z = np.linspace(0, 1, 11); fold = lambda z, a: .30 * math.sin(z * 19 + 1.1 * math.sin(a * 2)) * math.sin(z * math.pi) ** .5 + .1 * math.sin(a * 5 + z * 4)
    sheet(m, 'gauze', [[((7. + .55 * math.sin(z * math.pi) ** .4 + fold(z, a)) * math.cos(a), 1.2 + (10.2 + .55 * math.sin(z * math.pi) ** .4 + fold(z, a) + .5 * math.exp(-((a - math.pi / 2) / .35) ** 2) * (1 - z)) * math.sin(a), .7 + 5.1 * z + .5 * math.sin(a) * -1 + .25 * math.sin(a * 3)) for a in A] for z in Z], wrap=True, two=False, sc=6.)
    for x, L, k in ((1.1, 15, .5), (-1., 11.5, -.7)):  # two tails, tied behind
        c = curve([(x * .3, -9.6, 3.4), (x * 1.4, -11., 1.2), (x * 2 + k, -11.9, -4), (x * 2.2 - k, -12.1, -8), (x * 2.6 + k, -11.7, 1.5 - L)], 14); w = along([.7, 1.3, 1.45, 1.5, 1.6], 14); sheet(m, 'gauze', [[p + [q * ww, .28 * math.cos(q * 2.6 + i * .8), 0] for q in (-1, -.5, 0, .5, 1)] for i, (p, ww) in enumerate(zip(c, w))], sc=6.)
    for d in (1, -1): rod(m, 'gauze', curve([(0, -10.4, 3.2), (d * 1.7, -11.6, 4.3), (d * 2.7, -11.3, 3.1), (d * 1.6, -11.2, 2.3), (0, -10.6, 3.)], 11), [.4, .8, .95, .7, .4], 6, flat=.4, out=(0, 0, 1), sc=6., around=.6, ends='open')
    g = rng(5)
    for k in range(4): ph = k * 1.571; rod(m, 'wood', [circ(a, .34 * math.sin(4 * a + ph), .42 * math.cos(4 * a + ph)) for a in np.linspace(0, 6.283, 41)[:-1]], .21 + .03 * (k % 2), 4, closed=True)
    card(m, 'wood', .5, .75)
    MOTH = 2.92
    for i in range(30):  # leaves gone the color of honey, thin, each with its fold
        a = i * .2094 + g.uniform(-.06, .06); o = np.array([math.cos(a), math.sin(a), 0]); d = unit(o * g.uniform(.5, 1.1) + np.array([-math.sin(a), math.cos(a), 0]) * g.choice([-1, 1]) * g.uniform(.6, 1.2) + [0, 0, g.uniform(-.25, .7)]); s_ = unit(np.cross(d, o + [0, 0, .4])); up = np.cross(s_, d); L = g.uniform(1.7, 2.7); b = circ(a, .25)
        if abs(a - MOTH) > .2: sheet(m, 'honey', [[b + d * L * t + s_ * q * .55 * math.sin(math.pi * min(1, t * .97 + .03)) ** .8 + up * (abs(q) * .16 - .5 * t * t) for q in (-1, 0, 1)] for t in (0, .22, .5, .78, 1)])
    for i in range(9):  # everlastings: small, dry, papery
        a = .35 + i * .698; o = np.array([math.cos(a), math.sin(a), .35]); c = circ(a, .75, .5); u = unit(np.cross(o, (0, 0, 1))); v = unit(np.cross(u, o)); o = unit(o)
        if abs(a - MOTH) < .3: continue
        for k in range(6): t = k * 1.047; d = math.cos(t) * u + math.sin(t) * v; e = -math.sin(t) * u + math.cos(t) * v; sheet(m, 'fwax', [[c + d * .95 * r + e * q * .34 * math.sin(math.pi * (.12 + .84 * r)) + o * .34 * r * r for q in (-1, 1)] for r in (0, .4, .75, 1)])
        drop(m, 'honey', c + o * .16, .24, 6, 4)
    card(m, 'honey', .0, .5); moth(m, MOTH)
    for i, (x, y, h) in enumerate(CROWN): taper(m, (x, y, 7.3), h, 1.22, 40 + i)

@worn(HEAD)
def maud_hair(m):
    """Honey and russet, and never once combed for company: loose curls that come out from under the wreath at the temples and fall well
    below the collarbone. In front of the ears only, so that nothing stands through her back when she lowers her head."""
    g = rng(17)
    for s in (1, -1):
        for i, (x, y, z, L, r, turns) in enumerate(((5.0, 6.9, 2.4, 8., .34, 1.7), (5.3, 6.2, 2.4, 12.5, .5, 2.1), (5.6, 5.4, 2.5, 15.5, .6, 1.8), (5.9, 4.5, 2.6, 17., .64, 2.3), (6.1, 3.5, 2.6, 18.2, .66, 1.9), (6.3, 2.5, 2.6, 17.6, .62, 2.2), (6.4, 1.4, 2.6, 16.8, .62, 1.7), (6.4, .3, 2.6, 15.2, .58, 2.4), (6.4, -.9, 2.6, 13., .52, 1.9), (6.4, -2., 2.6, 10.5, .42, 2.2))):
            n = 16; t = np.linspace(0, 1, n); ph = g.uniform(0, 6.28); k = (.1 + np.sin(np.pi * np.minimum(1, t * .9 + .05)) ** .8) * r * 1.35  # as wide a curl as before, of a strand half as thick
            p = np.stack([s * (x + 1.5 * np.sin(np.minimum(t * 5, 1.57)) + .9 * t) + k * np.cos(ph + s * t * turns * 6.283), y + np.clip(12. - 1.1 * abs(x - 5.1) - y, 3., 10.) * t ** 1.05 + k * np.sin(ph + s * t * turns * 6.283), z - 1.45 * L * t ** 1.08], 1)  # forward as they fall: they lie on her collarbone, not in it
            rod(m, 'honey', p, [r * .55, r, r * 1.05, r * .92, r * .66, .04], 5, flat=.5, out=np.stack([s * np.cos(ph + s * t * turns * 6.283) + s * 1.2, np.sin(ph + s * t * turns * 6.283), 0 * t], 1), sc=24., around=1., ends='open')
    card(m, 'honey', .0, .5)

@worn(HEAD)
def maud_flames(m):
    "The seven of them, lit. A piece of its own, so that they can be put out."
    flames([(x, y, 7.3 + h + .7) for x, y, h in CROWN], .42)(m)
