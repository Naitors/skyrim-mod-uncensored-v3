"""What only Azhkarra wears of our own make. Her looks are in data/looks/Azhkarra.json, the rules in expansion-build.md, "How the eight look"."""
import math
import numpy as np
from house_people import worn, neck, _UP, _BACKWARD, rng, HEAD, NECK
from wonders import cell
from fine import unit, curve, rod, sheet, turned, drop


# ---------------------------------------------------------------- Azhkarra: square, upright, two horns, and a paper she keeps to the letter
@worn(HEAD)
def azh_horns(m):
    """A plain starched band, and two horns swept up and back through it: ash at the root, ringed with years, black glass towards the tip.
    On each tip a cap of brass, turned, polished every morning, so that they leave no marks on the lintels."""
    A = np.linspace(0, 2 * math.pi, 41); prof = [(-1.05, .02), (-.9, .32), (0, .46), (.9, .32), (1.05, .02)]
    sheet(m, 'fstarch', [[((7.05 + o) * math.cos(a), .7 + (9.75 + o) * math.sin(a), 8.3 + z + .55 * math.sin(a)) for a in A] for z, o in prof], wrap=True)  # one hand's width narrower than a maid's, and not a frill on it
    for s in (1, -1):
        n = 60; t = np.linspace(0, 1, n); c = curve([(s * 4.2, 4.6, 7.6), (s * 5.5, 3.4, 13.4), (s * 7.4, -.6, 19.2), (s * 9.8, -6.2, 22.8), (s * 12., -12., 23.8), (s * 12.9, -16.6, 25.6), (s * 12.7, -19.4, 28.6)], n)
        r = 2.05 * (1 - t ** 1.35 * .985) * (1 + .055 * np.sin(2 * np.pi * 26 * t ** 1.15) * (1 - t) ** .6 * (t < .9)); rod(m, 'fhorn', c[:-8], np.maximum(r, .02)[:-8], 11, flat=.86, out=(s * .3, .5, 1), v01=True, ends='open')
        d = unit(c[-1] - c[-9]); b = c[-9] - d * .1; u = unit(np.cross(d, (0, 0, 1.))); turned(m, 'wgold', [(.36, 0), (.60, .10), (.56, .30), (.42, .42), (.40, .8), (.24, 1.25), (.16, 1.45), (.34, 1.65), (.42, 1.95), (.34, 2.25), (.16, 2.42), (.01, 2.46)], 12, b, np.stack([u, np.cross(d, u), d], 1))  # the cap: a ring at its foot, a slim neck and a small round knob, like one on a bedpost
        sheet(m, 'fhorn', [[c[0] + (c[3] - c[0]) * k + rr * (math.cos(a) * np.array([1., 0, 0]) + math.sin(a) * unit(np.cross(c[3] - c[0], (1, 0, 0)))) for a in np.linspace(0, 2 * math.pi, 15)] for k, rr in ((.12, 2.05), (.6, 2.05), (1.4, 1.95), (2.4, 1.6))], wrap=True, two=False, uv=np.stack(np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, .05, 4)), -1))  # a soft root

FRONT = unit(-_BACKWARD)
def _on(x, z, o): return neck(x / 4.6, z, o)   # x: how far round, in the game's own units
@worn(NECK)
def azh_seal(m):
    """The contract's own seal, on her collar, a thumb's breadth under the chin: red wax the size of a large coin, run at the edge, pressed
    with a gate in flames and hung with two short red ribbons. It sits on her dress's own collar."""
    c = _on(0, .55, .56); X, Y = np.array([1., 0, 0]), np.cross([1., 0, 0], FRONT); a = np.linspace(0, 2 * math.pi, 25); run = 1.32 + .12 * np.sin(3 * a + .6) + .09 * np.sin(5 * a + 2) + .05 * np.sin(9 * a); at = lambda r, q, o: c + (X * math.cos(q) + Y * math.sin(q)) * r + FRONT * o  # wax doesn't stop in a circle
    sheet(m, 'red', [[at(run[i] * k, a[i], o) for i in range(24, -1, -1)] for k, o in ((1., -.06), (1.02, .12), (.93, .27), (.80, .24), (.76, .14), (.4, .15), (.02, .15))], wrap=True, two=False, sc=6.)
    P = lambda *q: [c + X * x + Y * y + FRONT * .17 for x, y in q]; [rod(m, 'red', P(*q), .075, 4, ends='open', sc=6.) for q in (((-.52, -.55), (-.52, .08), (-.3, .42), (0, .55), (.3, .42), (.52, .08), (.52, -.55)), ((-.66, -.56), (.66, -.56)), ((0, -.55), (0, .1)))]  # the gate
    for x in (-.26, .26): rod(m, 'red', [c + X * (x + .07 * math.sin(k * 5 + x * 9)) + Y * (-.5 + .66 * k) + FRONT * .17 for k in np.linspace(0, 1, 5)], [.09, .1, .02], 4, ends='open', sc=6.)  # and what comes through it
    for s, l in ((1, 3.4), (-1, 2.7)):
        k = np.linspace(0, 1, 7); p = np.stack([c + X * s * (.35 + .75 * q) + Y * (-.7 - l * q) + FRONT * (-.02 + .35 * q - .3 * q * q) for q in k]); sheet(m, 'red', [[p[i] + X * e * .34 + FRONT * .05 * math.sin(4 * k[i] + e) + Y * (.28 * abs(e) - .14 if i == 6 else 0) for e in (-1, 0, 1)] for i in range(7)], sc=9.)

@worn(NECK)
def azh_collar(m):
    "A narrow black collar for the seal to sit on, with the clothes that have none. (`with_own` in data/house.json: gone with a dress that brings its own.)"
    A = np.linspace(0, 2 * math.pi, 33); sheet(m, 'black', [[neck(a, .25 + .1 * math.cos(a) + h, o) for a in A[::-1]] for h, o in ((0, .16), (.06, .3), (1.42, .36), (1.5, .2))], wrap=True, two=False, sc=9.)

@worn(NECK)
def azh_script(m):
    """The writing on the collar, to the left and the right of the seal: small upright signs that belong to no alphabet anybody here can read.
    They are lit while the paper makes her work, dull red, without a flicker. (TM_Resident.Light puts them out.)"""
    g = rng(77); u0, v0, u1, v1 = cell('warm'); vm = (v0 + v1) / 2; dv = (v1 - v0) * .06; m.extra['tint'] = (1., .30, .12); G = [(x, y) for x in (0, .5) for y in (0, .5, 1.)]
    for s in (1, -1):
        for i in range(9):
            x0 = s * (1.95 + i * .82) - .22; L = [((0, 0), (0, 1.))] + [tuple(G[j] for j in g.choice(6, 2, replace=False)) for _ in range(2)]; L += [((-.05, 1.12), (.55, 1.12))] if i % 4 == 1 else []
            for (xa, ya), (xb, yb) in L:
                a, b = (_on(x0 + x * .9, .62 + y * .72, .52) for x, y in ((xa, ya), (xb, yb))); d = b - a; o = unit(np.array([a[0], a[1] - neck(0, 0)[1] + 4.3, 0]) + 1e-9); w = unit(np.cross(d, o)) * .085; e = unit(d) * .06; m.quad('wonder', [a - w - e, a + w - e, b + w + e, b - w + e], uv=((u0 + .03, vm + dv), (u1 - .03, vm + dv), (u1 - .03, vm - dv), (u0 + .03, vm - dv)), two=True)
