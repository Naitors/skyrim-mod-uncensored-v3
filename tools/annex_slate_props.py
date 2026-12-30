"""The slate by the door (annex_slate.py says where it hangs, TM_Slate.psc when). Its front faces +y, its back is at y=0, its middle at z=0."""
import math
import numpy as np
from props import prop, R as REG
from house_props import rng
from castle_props import beam, peg
from wonders import hit
_BEFORE = set(REG); HW, HH = 17., 22.  # half as wide and half as high as all of it


def _stroke(m, P, w, y, c):
    "A line of chalk along the points (x, z): broad, blunt, and thinner where the hand was quick."
    P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-6); s = np.stack([-T[:, 1], T[:, 0]], 1) * (w / 2 * (1 - .25 * np.sin(np.arange(len(P)) * 1.7)))[:, None]
    a, b = np.insert(P - s, 1, y, 1), np.insert(P + s, 1, y, 1); Q = np.array([t for i in range(len(P) - 1) for t in ([a[i], b[i], b[i + 1]], [a[i], b[i + 1], a[i + 1]])])
    n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0])[:, 1] < 0; Q[n] = Q[n][:, ::-1]; m.tris('summer', Q, UV=np.full((len(Q), 3, 2), (.98, .42))); L = m.parts['summer']; L[-1] = (*L[-1][:3], np.full((len(Q), 3), c))  # one flat pale spot of a sky that gives its own light: no lamp reaches this corner at night


@prop('static', 'wood')
def doorslate(m):
    "A school slate in an oak frame, 34 by 44, on a peg: four lines in chalk that nobody can quite read, a tick at the head of each, some of them wiped and written over. A ledge with two stubs of chalk."
    g = rng(12); x0, z0, z1 = HW - 2.6, -HH + 4.6, HH - 2.6; f = 1.1
    P = [(x0, f, z0), (-x0, f, z0), (-x0, f, z1), (x0, f, z1)]; m.quad('dressed', P if np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))[1] > 0 else P[::-1], uv=None); m.parts['dressed'][-1] = (*m.parts['dressed'][-1][:3], np.full_like(m.parts['dressed'][-1][3], .5))
    for z in (HH - 1.5, -HH + 3.2): beam(m, 'oak', (-HW, 1.2, z), (HW, 1.2, z), 3., 2.4, .35, hide='')
    for s in (-1, 1): beam(m, 'oak', (s * (HW - 1.5), 1.15, -HH + 4.6), (s * (HW - 1.5), 1.15, HH - 2.9), 3., 2.2, .35, up=(0, 1, 0)); [peg(m, (s * (HW - 1.5), 2.3, z), 'y', .5, 'oakdark') for z in (HH - 1.5, -HH + 3.2)]
    beam(m, 'oak', (-HW + 1, 2.3, -HH + 1.1), (HW - 1, 2.3, -HH + 1.1), 4.4, 1.2, .3)  # the ledge
    m.lathe('oakdark', [(1.1, 0), (1., 2.6), (1.5, 2.9), (1.3, 3.8), (.01, 4.1)], 8, c=(0, 0, HH + .8), R=np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]), caps=False)
    for x, l, a in ((-6.2, 3.2, 8), (-10.4, 1.9, -20)):  # two stubs
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]) * l / 2; m.tube('starch', [np.array([x, 3.2, -HH + 2.2]) - d, np.array([x, 3.2, -HH + 2.2]) + d], .52, 6)
    y = f + .06; k = 0
    for r, z in enumerate((13.2, 5.9, -1.4, -8.7)):  # x runs to the left for whoever stands before it
        _stroke(m, [(12.2, z + .3), (11.2, z - 1.5), (9.3, z + 2.3)], .95, y, .95); x = 7.6
        while x > (-9.5, -11.4, -4.2, -10.2)[r]:
            l = min(g.uniform(3.2, 6.6), x + 12.2); t = np.linspace(0, 1, max(5, int(l * 2.1))); tall = g.uniform(0, 1, len(t)) > .74; Z = 1.05 * np.sin(t * l * 2.5 + g.uniform(0, 6)) + tall * 1.5
            if l < 1.5: break
            _stroke(m, np.stack([x - l * t, z + Z], 1), .78, y + .01 * (k % 3), g.uniform(.8, 1.)); x -= l + g.uniform(1.3, 1.9); k += 1
    _stroke(m, [(3.2, -13.9), (0, -13.6), (-3.4, -14.1), (-6.8, -13.7)], .7, y, .7)
    m.col = []; hit(m, -HW, HW, 0, 3.4, -HH, HH + 1)


OWN = {k for k in REG if k not in _BEFORE}
