"""A board for chalk, and what is chalked on it. The front faces +y, its back is at y=0, and its middle is at z=0. One stuff each, so that each is drawn in one go."""
import numpy as np
from props import prop, R as REG
from house_props import rng
from castle_props import box, beam
from wonders import bx, hit
import meshlib as M

_B = set(REG); W, H, FACE = 44., 27., 2.2                 # how large, and how far off the wall one writes
def field(m):
    "Old oak painted black, and wiped with a sleeve so often that it is gray in the middle."
    xs, zs = np.linspace(-W / 2 + 2, W / 2 - 2, 10), np.linspace(-H / 2 + 2, H / 2 - 2, 7); P = lambda i, j: (xs[i], FACE, zs[j]); T = []
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1): a, b, c, d = P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j); T += [[a, b, c], [a, c, d]]
    m.tris('oakdark', np.array(T)); p, n, u, c = m.parts['oakdark'][-1]; x, z = p[..., 0], p[..., 2]; s = .23 + .13 * np.exp(-((z - .16 * x) / 6.5) ** 2) * (1 + .5 * np.sin(x * .31 + 1)) + .03 * np.sin(x * .9 + z * .7); m.parts['oakdark'][-1] = (p, n, u, s)
@prop('static', 'wood')
def scoreboard(m):
    "A small black board in an oak frame, 44 by 27, with a ledge for the chalk."
    bx(m, 'oakdark', -W / 2 + 1, W / 2 - 1, 0, FACE - .02, -H / 2 + 1, H / 2 - 1, 0, hide='y'); field(m)
    for z, w in ((H / 2 - 1, 2.6), (-H / 2 + 1, 2.6)): beam(m, 'oakdark', (-W / 2 - 1, 1.9, z), (W / 2 + 1, 1.9, z), 3.8, w, .5)
    for x in (-W / 2 + 1, W / 2 - 1): beam(m, 'oakdark', (x, 1.7, -H / 2 + 2), (x, 1.7, H / 2 - 2), 3.4, 2.4, .5, up=(0, 1, 0), ends='')
    bx(m, 'oakdark', -W / 2 + 3, W / 2 - 3, 3.4, 6.2, -H / 2 - .2, -H / 2 + 1., .3); m.col = []; hit(m, -W / 2, W / 2, 0, 4, -H / 2, H / 2)


def strokes():
    "Where each of the ten goes, as one stands before it: from the left, four upright and one across them, and the same again. The front faces him, so his left is +x."
    g = rng(10); out = []
    for k in range(2):
        x = 17.4 - k * 20.4
        for i in range(4): out.append(((x - i * 4.1 + g.uniform(-.4, .4), 6.6 + g.uniform(-.6, .6)), (x - i * 4.1 + g.uniform(-.5, .5), -6.8 + g.uniform(-.6, .6))))
        out.append(((x + 2.4, -4.6 + g.uniform(-.4, .4)), (x - 14.6, 4.8 + g.uniform(-.4, .4))))
    return out
def chalk(m, n):
    "The first n of them, by a hand that presses hardest where it begins, and the stub of chalk on the ledge."
    g = rng(5); mat = 'fstarch'
    for a, b in strokes()[:n]:
        a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); s = np.array([-d[1], d[0]]); t = np.linspace(0, 1, 6); w = np.array([.62, .92, .86, .80, .84, .50]) * g.uniform(.88, 1.12, 6); c = a + (b - a) * t[:, None] + s * (.22 * np.sin(t * 5 + g.uniform(0, 6)))[:, None]; q = [np.stack([v[:, 0], np.full(6, FACE + .3), v[:, 1]], -1) for v in (c - s * w[:, None], c + s * w[:, None])]; sh = np.array([.92, .86, .80, .74, .78, .66]) * g.uniform(.9, 1.06, 6)
        T = [[q[0][i], q[0][i + 1], q[1][i + 1]] for i in range(5)] + [[q[0][i], q[1][i + 1], q[1][i]] for i in range(5)]; C = [[sh[i], sh[i + 1], sh[i + 1]] for i in range(5)] + [[sh[i], sh[i + 1], sh[i]] for i in range(5)]; T, C = np.array(T), np.array(C)
        if np.cross(T[0][1] - T[0][0], T[0][2] - T[0][0])[1] < 0: T, C = T[:, ::-1], C[:, ::-1]
        m.tris(mat, T); p, k, u, _ = m.parts[mat][-1]; m.parts[mat][-1] = (p, k, u, C)
    box(m, mat, (-9.6, 4.9, -H / 2 + 1.45), (3.4, 1., .9), 0, hide='z')
    m.parts[mat] = [(p, k, u * 0 + [.1191, .0566], c * .9) for p, k, u, c in m.parts[mat]]; m.col = []  # one flat pale spot of a white cloth, between two threads
def _one(n):
    def f(m): chalk(m, n)
    f.__name__ = f'scoremark{n}'; f.__doc__ = f'Chalk strokes for the drill board: {n} of ten.'; prop('static', 'stone')(f)
for _n in range(1, 11): _one(_n)


OWN = [n for n in REG if n not in _B]
