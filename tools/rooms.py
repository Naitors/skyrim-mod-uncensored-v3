"""Which part of the castle belongs to which room marker, and through which openings one looks from one into another. The engine draws only the room he
stands in, and what can be seen from there through portals; an object belongs to the room its own origin lies in. So the boxes never overlap, leave no
gap where there is an opening, and nothing has its origin outside all of them (checks/view.py). `spec.py` turns this into records."""
import math
import numpy as np
import castle as C
# name: x0, x1, y0, y1, z0, z1. Below the floors and above the vaults with something to spare. What hangs on a wall has its own place in the very face of it, so a
# border never runs along a face: it lies some 8 units inside the wall, or in the thickness of a doorway, and not where anything stands (checks/view.py, sound)
OUT = -3880; UP, DOWN = 60, -260
E, S, N, E2, S2, N2 = C.HX1 + 8, C.HY0 - 8, C.HY1 + 8, -2112, 608, 3023  # the hall's own walls east, south and north, and the far side of each, where the next rooms begin
ROOMS = {
    'porch': (-720, 200, -500, -4, DOWN, 620), 'A': (-520, 520, -4, 646, DOWN, 800), 'B0': (-440, 440, 646, 860, DOWN, 420), 'B': (-450, 450, 860, 1748, DOWN, 1060), 'B1': (-440, 440, 1748, 1952, DOWN, 420), 'B2': (-444, 444, 1952, 2246, DOWN, 1060),
    'C': (450, 1080, 1000, 1760, DOWN, 400), 'E': (-990, -450, 700, 1220, DOWN, 420), 'W': (-926, -560, 1220, 3222, DOWN, 420), 'W4': (-1040, -926, 2940, 3140, DOWN, 420), 'D': (-560, 560, 2246, 3222, DOWN, 1060), 'F': (-1060, 1100, 3222, 5420, DOWN, 1640),
    'HW': (E, -926, 1336, 1448, DOWN, 420), 'H': (OUT, E, S, N, DOWN, 1700), 'BA': (-9000, OUT, 610, 3020, -3000, 4000), 'FG': (E2, -1310, S2, 1336, DOWN, 560), 'LQ': (-1832, -1044, 2291, N2, DOWN, 560), 'MC': (-1772, -1560, N2, 3190, DOWN, 420),
    'KI': (E2, -1536, 1448, 2291, DOWN, 560), 'KV': (-1536, -1528, 1456, 2291, DOWN, 560), 'SV': (-1528, -936, 1456, 2291, DOWN, 560), 'VW': (-1536, -936, 1448, 1456, DOWN, 560), 'AR': (E2, -1360, 1440, 2480, 560, 1260), 'BH': (-2850, -2120, -1700, -530, DOWN, 700),
    'ST': (-2420, -1660, -200, S2, DOWN, 560), 'WL': (-4390, -3600, -175, S2, DOWN, 560), 'G': (-3530, -2490, -530, S2, DOWN, 1040), 'SW': (-3700, -2880, N2, 3880, DOWN, 560), 'CR': (-2500, -1772, N2, 3880, DOWN, 560),
    'T': (E2, -1530, 160, 920, 560, 1160), 'TO': (-2760, -1990, N2, 3780, 560, 2260), 'S3': (-1120, -990, 296, 1336, DOWN, 940), 'S3b': (-1530, -990, 180, 296, DOWN, 940),
    # the passages through the hall's walls, each a room of its own: two openings one behind the other hide far more than one
    'HF': (E, E2, S, 1200, DOWN, 420), 'HK': (E, E2, 1448, 2291, DOWN, 420), 'HL': (E, -1832, 2291, N, DOWN, 420), 'HT': (E, E2, S, 1200, 560, 1160), 'HR': (E, E2, 1440, 2480, 560, 1260),
    'HS': (-2420, E2, S2, S, DOWN, 420), 'HP': (OUT, -3530, S2, S, DOWN, 420), 'GW': (-3530, -2490, S2, S, DOWN, 1040), 'HN': (-3700, -2880, N, N2, DOWN, 560), 'HC': (-2500, E2, N, N2, DOWN, 420), 'HO': (-2760, -1990, N, N2, 560, 1700),
    'Q1': (-3160, -2850, -830, -530, DOWN, 420), 'Q1b': (-4300, -3160, -830, -633, DOWN, 420), 'Q1c': (-4300, -4120, -633, -175, DOWN, 420), 'Q2': (-2640, -2500, N, 4030, DOWN, 420), 'Q2b': (-2500, -1060, 3890, 4030, DOWN, 420),
}
WIDE = 4
def region(n): v = {**C.DUNGEON, **C.HOUSE}[n]; return (*v[:4], C.Z0.get(n, 0), v[4])
def where(x, y, z):
    "The room something with its origin there belongs to."
    r = [n for n, b in ROOMS.items() if b[0] <= x < b[1] and b[2] <= y < b[3] and b[4] <= z < b[5]]; return r[0] if r else None
def portals():
    "[(room, room, axis, where on it, (from, to) along the wall, (bottom, top))]"
    out = []; R = {n: region(n) for n in {**C.DUNGEON, **C.HOUSE}}
    for a, p in ROOMS.items():
        for b, q in ROOMS.items():
            for k in (0, 1):
                if abs(p[2 * k + 1] - q[2 * k]) > .5: continue
                o = 2 - 2 * k; at = p[2 * k + 1]
                if (a, b) == ('BA', 'H'):  # each window toward the sea, the door to the balcony and the little one beside it
                    out += [(a, b, 0, at, (w['at'] - w['w'] / 2 - WIDE, w['at'] + w['w'] / 2 + WIDE), (w['sill'] - WIDE, w['top'] + WIDE)) for w in C.WINDOWS if (w['n'], w['side']) == ('H', 'x0')]
                    out += [(a, b, 0, at, (R[n][2] - WIDE, R[n][3] + WIDE), (-WIDE, R[n][5] + WIDE)) for n in ('BD_', 'HE')]; continue
                for r in R.values():
                    for s in R.values():
                        if not (r[2 * k] <= at - 1 <= r[2 * k + 1] and s[2 * k] <= at + 1 <= s[2 * k + 1]): continue
                        lo, hi = max(r[o], s[o], p[o], q[o]), min(r[o + 1], s[o + 1], p[o + 1], q[o + 1]); z0, z1 = max(r[4], s[4], p[4], q[4]), min(r[5], s[5], p[5], q[5])
                        if hi - lo > 20 and z1 - z0 > 20: out.append((a, b, k, at, (lo - WIDE, hi + WIDE), (z0 - WIDE, z1 + WIDE)))  # wider than the hole: the walls hide the rest, and a jamb at the edge of his eye never goes missing
    return sorted(set(out))
WIDEST = math.tan(math.radians(56))  # a wide headset, both eyes: 112 degrees
_S = []
def flat(P):
    "Points in front of the eye -> the box they fill on the picture, or None. P: right, forward, up."
    Q = []; n = 4.
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        if a[1] >= n: Q.append(a)
        if (a[1] >= n) != (b[1] >= n): t = (n - a[1]) / (b[1] - a[1]); Q.append(a + t * (b - a))
    if not Q: return None
    Q = np.array(Q); u, v = Q[:, 0] / Q[:, 1], Q[:, 2] / Q[:, 1]; return u.min(), v.min(), u.max(), v.max()
def looking(heading, up):
    "Right, forward and up of a head turned that way, in degrees."
    a, b = math.radians(heading), math.radians(up); f = np.array([math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)]); r = np.array([math.cos(a), -math.sin(a), 0]); return np.stack([r, f, np.cross(r, f)])
def seen(eye, R, start):
    "What is drawn from there: room -> the pieces of the picture it shows through, each cut to the opening before it."
    if not _S:
        P = [(a, b, np.array([[at, u, z] if k == 0 else [u, at, z] for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))], float), k, at) for a, b, k, at, (u0, u1), (z0, z1) in portals()]
        _S.extend((P, {n: [(b if a == n else a, i) for i, (a, b, *_) in enumerate(P) if n in (a, b)] for n in ROOMS}, np.array([q[2] for q in P])))
    PORT, NEXT, CORNERS = _S
    out = {}; X = (CORNERS - eye) @ R.T; y = X[..., 1]; whole = (y >= 4).all(1); gone = (y < 4).all(1); u, v = X[..., 0] / np.maximum(y, 4), X[..., 2] / np.maximum(y, 4); F = np.stack([u.min(1), v.min(1), u.max(1), v.max(1)], 1).tolist(); known = {}
    def box_(i):
        if i not in known:
            _, _, P, k, at = PORT[i]; near = abs(eye[k] - at) < 30 and all(P[:, j].min() - 30 < eye[j] < P[:, j].max() + 30 for j in range(3) if j != k); known[i] = (-9, -9, 9, 9) if near else F[i] if whole[i] else None if gone[i] else flat(X[i])
        return known[i]
    def go(n, box, path):
        out.setdefault(n, []).append(box)
        if len(path) > 9: return
        for m, i in NEXT[n]:
            f = None if m in path else box_(i)
            if f is None: continue
            q = (max(box[0], f[0]), max(box[1], f[1]), min(box[2], f[2]), min(box[3], f[3]))
            if q[0] < q[2] and q[1] < q[3]: go(m, q, path | {m})
    go(start, (-WIDEST, -WIDEST, WIDEST, WIDEST), {start}); return out
def rims(D):
    "The planes from the eye through the rim of a shape, D: its corners in order. A point is inside when it is on the right side of every one."
    E = D[np.r_[1:len(D), 0]]; x, y, z = D.T; u, v, w = E.T; n = np.stack([y * w - z * v, z * u - x * w, x * v - y * u], 1); l = np.sqrt((n * n).sum(1)); k = l > 1e-9; n = n[k] / l[k][:, None]; s = n @ (D.sum(0) / len(D))
    return n * np.sign(s)[:, None] if len(n) > 2 and np.abs(s).min() > 1e-7 else n[:0]  # nothing left of it but a line
def cut(P, N):
    "What is left of a shape inside those planes, or None."
    for n in N:
        s = P @ n
        if (s >= 0).all(): continue
        if (s < 0).all(): return None
        Q = []
        for i in range(len(P)):
            a, b, u, v = P[i], P[i - 1], s[i], s[i - 1]
            if (u >= 0) != (v >= 0): Q.append(b + (a - b) * (v / (v - u)))
            if u >= 0: Q.append(a)
        P = np.array(Q)
        if len(P) < 3: return None
    return P
AHEAD = np.array([(0., 1., 0.)]); WHOLE = rims(np.array([(-WIDEST, 1, -WIDEST), (WIDEST, 1, -WIDEST), (WIDEST, 1, WIDEST), (-WIDEST, 1, WIDEST)]))
def through(eye, R, start):
    """The same as seen(), by the openings themselves and not by upright boxes round them: with the head tilted a doorway stands slanted in the picture, and a box round it
    lets in whole rooms nobody sees. -> room -> the planes of every piece of the picture it shows through, in the eye's own right, forward and up.
    checks/view.py looks along real lines whether anything is missing from it."""
    if not _S: seen(eye, R, start)
    PORT, NEXT, CORNERS = _S; out = {}; X = (CORNERS - eye) @ R.T; known = {}
    def shape(i):
        if i not in known:
            _, _, P, k, at = PORT[i]
            if abs(eye[k] - at) < 30 and all(P[:, j].min() - 30 < eye[j] < P[:, j].max() + 30 for j in range(3) if j != k): known[i] = 0  # he is standing in it
            else: q = X[i] - (0., 1., 0.); q = cut(q, AHEAD); known[i] = None if q is None else q + (0., 1., 0.)
        return known[i]
    def go(n, N, path):
        out.setdefault(n, []).append(N)
        if len(path) > 9: return
        for m, i in NEXT[n]:
            q = None if m in path else shape(i)
            if q is None: continue
            if isinstance(q, int): go(m, N, path | {m}); continue
            q = cut(q, N)
            if q is None: continue
            M = rims(q)
            if len(M) > 2: go(m, M, path | {m})
    go(start, WHOLE, {start}); return out
if __name__ == '__main__':
    for q in portals(): print(*q)
    B = list(ROOMS.items())
    for i, (a, p) in enumerate(B):
        for b, q in B[:i]:
            if all(min(p[2 * k + 1], q[2 * k + 1]) - max(p[2 * k], q[2 * k]) > .5 for k in range(3)): print('overlap', a, b)
    import layout as L, collections
    c = collections.Counter(where(r['x'], r['y'], r['z']) for r in L.REFS); print(c); print([(r['id'], r['base'], r['x'], r['y'], r['z']) for r in L.REFS if not where(r['x'], r['y'], r['z'])][:30])
