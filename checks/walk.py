"""Can the castle be walked from end to end? A foot is put down everywhere on what the finished mesh files say is solid: on every
floor there is, above and below each other, and then it spreads. Knows nothing of the walking paths, and checks them too."""
import json, math, os, sys
import numpy as np
import solid
from solid import L, World, navmesh, lived
import castle as C, house_layout as H
G = 16                     # a grid of a hand and a half
HIGH, WIDE, SLIM, STEP = 122, 17, 12, 19  # he needs WIDE to each side of him; the six fit through SLIM


def floors(w, x0=-4700, x1=1500, y0=-2000, y1=6150):
    "-> cell x, cell y, height of everything a grown person could stand on"
    xs, ys = np.arange(x0, x1, G), np.arange(y0, y1, G); X, Y = (q.ravel() for q in np.meshgrid(xs, ys, indexing='ij')); I = np.arange(len(X)); O = np.c_[X, Y, np.full(len(X), 2400.)].astype(np.float32); out = []; down = np.array([0, 0, -1.], np.float32)
    A, B, D_ = w.T[:, 0], w.T[:, 1], w.T[:, 2]; N = np.cross(B - A, D_ - A); N = N[:, 2] / np.maximum(np.linalg.norm(N, axis=1), 1e-9)
    for _ in range(60):
        q = w.scene.run(O, np.broadcast_to(down, O.shape).copy(), output=True); hit = q['primID'] >= 0
        if not hit.any(): break
        I, O, p, t = I[hit], O[hit], q['primID'][hit], q['tfar'][hit]; z = O[:, 2] - t; ok = np.abs(N[p]) > .7; out.append(np.c_[I[ok], z[ok]]); O = O.copy(); O[:, 2] = z - 1.5
    P = np.concatenate(out); i = P[:, 0].astype(int); z = P[:, 1]; S = np.c_[X[i], Y[i], z + 4].astype(np.float32); up = w.scene.run(S, np.broadcast_to(-down, S.shape).copy(), output=True); ok = (up['primID'] < 0) | (up['tfar'] > HIGH); P, S = P[ok], S[ok]; m = np.full(len(P), 99.)
    for a in np.arange(0, 360, 45):
        for h in (24, 70, 110):
            d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0], np.float32); o = S + np.array([0, 0, h], np.float32); q = w.scene.run(o, np.broadcast_to(d, o.shape).copy(), output=True); m = np.minimum(m, np.where(q['primID'] < 0, 99, q['tfar'])); ok = m > SLIM; P, S, m = P[ok], S[ok], m[ok]
    i = P[:, 0].astype(int); n = len(ys); return i // n, i % n, P[:, 1], xs, ys, m


def spread(f, starts, wide=WIDE):
    "Which of the places a foot can stand on it can walk to."
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    i, j, z, xs, ys, m_ = f; k = m_ > wide; i, j, z = i[k], j[k], z[k]; n = len(ys) + 2; key = i * n + j; o = np.lexsort((z, key)); i, j, z, key = i[o], j[o], z[o], key[o]; a, b = [], []
    from collections import defaultdict
    at = defaultdict(list)
    for k, q in enumerate(key): at[q].append(k)
    for k, q in enumerate(key):
        for d in (1, n):
            for m in at.get(q + d, ()):
                if abs(z[m] - z[k]) <= STEP: a.append(k); b.append(m)
    _, c = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (len(key), len(key))), False); P = np.c_[xs[i], ys[j], z]; good = set()
    for s in starts: d = np.abs(P - np.asarray(s, float)); near = np.flatnonzero((d[:, 0] < 40) & (d[:, 1] < 40) & (d[:, 2] < 30)); good |= set(c[near])
    return P, np.isin(c, list(good))


def outside(Q, near=26):
    """Where he can stand and shouldn't: beside or above the rooms of the plan, or behind their walls. A gap in what is solid leads there, though nothing may show it. (The bath's pools are deep.)"""
    lost = np.ones(len(Q), bool)
    for n, r in L.REGIONS.items():
        z = C.Z0.get(n, 0); a = C.SLOPE.get(n); k = (Q[:, 0] > r[0] - near) & (Q[:, 0] < r[1] + near) & (Q[:, 1] > r[2] - near) & (Q[:, 1] < r[3] + near)
        if a: u = Q[:, 0 if a[0] == 'x' else 1]; k &= np.abs(Q[:, 2] - np.interp(u, *zip(*sorted(((a[1], a[2]), (a[3], a[4])))))) < 40
        lost &= ~(k & (Q[:, 2] > z - (130 if n == 'BH' else 40)) & (Q[:, 2] < r[4]))
    return Q[lost]


def stage(w, starts, where, navs=(), label=''):
    "-> what can't be reached"
    from scipy.spatial import cKDTree
    f = floors(w); P, ok = spread(f, starts); Q = P[ok]; O = outside(Q); from_ = cKDTree(Q * [1, 1, 2.]); bad = [f'{label}he can get behind the walls, to {len(O)} places, like {O[len(O) // 2].round().tolist()}'] if len(O) else []; P, ok = spread(f, starts, SLIM); slim = cKDTree(P[ok] * [1, 1, 2.])
    for n, (x, y, z) in where.items():
        d, _ = from_.query([x, y, z * 2.]); 
        if d > 95: bad.append(f'{label}{n} at {x:.0f}, {y:.0f}, {z:.0f} cannot be walked to ({d:.0f} away)')
    for nav in navs:
        c = np.c_[nav.c, nav.zt]; far = slim.query(c * [1, 1, 2.])[0]; u, v = nav.V[nav.T[:, 1]] - nav.V[nav.T[:, 0]], nav.V[nav.T[:, 2]] - nav.V[nav.T[:, 0]]; big = np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) / 2; k = np.flatnonzero((far > 46) & (big > 900) & ~((np.abs(c[:, 0]) < 100) & (c[:, 1] > 4400) & (c[:, 1] < 4550)))  # but for where the lord sleeps, behind his lid
        for q in k[:8]: bad.append(f'{label}the walking path at {c[q].round()} has no floor under it ({far[q]:.0f} away)')
    return bad, len(Q)


def rooms():
    "One place in every room, at a wall's length from the middle, where nothing is meant to stand."
    out = {}
    for n, r in L.REGIONS.items():
        z = C.Z0.get(n, 0)
        if n in C.SLOPE or n == 'GW': continue
        x, y = (r[0] + r[1]) / 2, (r[2] + r[3]) / 2; out[n] = (x, y, z)
    out['CR'] = (-2400, 3700, 0); out['B'] = (0, 1100, 0); out['WL'] = (-4220, 460, 0); out['HE'] = (C.HX0 + 40, C.MID[2], 0); out['TW'] = (-2300, 3300, C.DECK); out['O'] = (-2600, 3600, 1500); out['landing'] = (C.HCX, 820, 400); out['F far'] = (900, 5200, 0); out['throne'] = (C.HCX, 2560, 33)
    seats = {r['id']: (r['x'], r['y'], r['z']) for r in L.REFS if r['id'] and r.get('sw') in ('s123', 'house_') and 'Furniture/' in r['base'] and (r['z'] > 300 or r['id'] == 'TM_NookBed')}; out |= seats
    out['gallery w'] = (C.HX0 + 90, 1200, C.DECK); out['gallery e'] = (C.HX1 - 120, 2300, C.DECK); out['gallery n'] = (C.HCX, C.HY1 - 100, C.DECK); return out


def castle(states=None):
    import house_layout as HL
    nav = navmesh.load(); bad = []; n = []
    for label, on in (states or {'': lived}).items():
        w = World(on=on); b, k = stage(w, [(0, 300, 0), (-960, 1392, 0), (-830, 1000, 0)], rooms(), nav.values(), label); bad += b; n.append(k)
    return bad, n


if __name__ == '__main__':
    import time; t = time.time(); b, n = castle(); print(len(b), 'troubles', n, round(time.time() - t), 's'); [print('   ', q) for q in b]
