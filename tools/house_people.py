"""What the eight wear that nobody else in the game does: what it hangs from, and how to hang it. Each has a file of her own (look_<name>.py).

Each piece hangs from one bone, whose axes are x to her right, y forward, z up (measured, see PROGRESS.md). Sizes come from
the outlines of a public test body, plus a finger's breadth for clothes. Layer one is one head piece each and is always
there; layer two is everything below or behind it; both are separate meshes, so either can go without leaving a hole.
  head bone 120.3 up: skull is x +-6.3, y -6 to 10, crown at z=11.5, brow at z=6. neck bone 113.1. chest bone 91.2, 5.9 back"""
import math
import numpy as np
import props as P
import house_layout as HL
from meshlib import Mesh, rotx, roty, rotz
from props import prop
from house_props import cloth, flames, rng
from fine import unit, curve, along, rod, sheet, turned, drop, ring, chain, lock

HEAD, NECK, CHEST, HIP = 'NPC Head [Head]', 'NPC Neck [Neck]', 'NPC Spine2 [Spn2]', 'NPC Pelvis [Pelv]'
HANDS = 'NPC L Hand [LHnd]', 'NPC R Hand [RHnd]'  # not square to the body: z runs along the fingers, y out of the back of the hand, x across it, mirrored
BONE = {HEAD: (0, -1.5, 120.3), NECK: (0, -3, 113.1), CHEST: (0, -5.9, 91.2), HIP: (0, 0, 68.9), HANDS[0]: (-28.9, 1.8, 72.8), HANDS[1]: (28.9, 1.8, 72.8)}
WORN = {}  # piece -> bone
def hair(who): return 'hair' + HL.DATA['people'][who]['hair']  # black, brown, wheat, red or sea: to go with the face she ends up with
def worn(bone):
    def d(f):
        k = f.__name__; WORN['worn_' + k] = bone; move = HL.DATA.get('nudge', {}).get(k)
        def g(m):
            f(m)
            if move: [L.__setitem__(i, (P_ + np.array(move, float), N_, U_, C_)) for L in m.parts.values() for i, (P_, N_, U_, C_) in enumerate(L)]
        g.__name__ = 'worn_' + k; g.__doc__ = f.__doc__; g.src = (__file__, f.__code__.co_filename); return prop('effect', attacht='NamedNode&' + bone)(g)
    return d
# how far forward and back a woman goes, in the game's own units, measured with rays on a public test body standing on its skeleton: rows of
# height, columns of distance from the middle. What hangs down her front or her back lies on this, not in it and not off it
_Z = np.arange(56, 117, 4.); _X = np.arange(0, 12.6, 2.5)
_FRONT = np.array([[-1., 1.9, 4.7, 5.8, 5.6, 4.1], [-1., 2.8, 4.9, 6., 5.8, 4.4], [-1., 2.7, 4.9, 5.8, 5.7, 4.3], [4.1, 3.2, 4.1, 4.8, 4.6, 3.2], [5.2, 5., 4.4, 3.8, 3.4, 1.3], [6.7, 6.3, 5., 3.8, 2.6, 0.8], [7., 7., 5.7, 3.9, 1.3, 0.2], [6.9, 7., 6., 3.6, 1.3, 0.1], [6.4, 6.7, 5.8, 3.7, 1.4, 0.2], [6.8, 7.2, 6.6, 3.5, 1.3, 0.1], [6.7, 8.6, 9.9, 10.5, 4., .2], [6.2, 7.8, 8.6, 8.1, -1.4, -1.9], [4.8, 4.9, 4.9, 3.6, 0.7, -1.], [2.7, 2.5, 1.8, 0.4, -0.9, -2.5], [-6.1, -5.9, -3.3, -2.2, -1.6, -1.3], [-6.1, -5.9, -3.3, -2.2, -1.6, -1.3]])
_BACK = np.array([[-1., -3.5, -5.9, -6.5, -6., -3.4], [-1., -4.7, -6.7, -7.4, -6.6, -4.2], [-1., -5.9, -9.3, -9.2, -8.1, -5.6], [-8.5, -11.6, -11.8, -11.2, -9.7, -6.5], [-10.1, -11.4, -11.4, -10.5, -8.7, -5.1], [-8.3, -9.2, -9.3, -8.5, -6., -3.5], [-6.3, -6.3, -6.4, -5.6, -2.7, -1.8], [-5.1, -5.1, -4.6, -3., -2., -1.5], [-5., -5.4, -4.5, -1.3, -1.2, -1.1], [-6.4, -6.8, -5.9, -3.8, -2.4, -1.7], [-8.1, -8.6, -8.3, -6.6, -3., -2.], [-8.9, -9.5, -9.7, -9.2, -7.9, -8.3], [-9., -9.4, -9.7, -9.6, -9.1, -8.5], [-8.2, -8.5, -8.6, -8.4, -7.6, -5.8], [-6.1, -5.9, -4.6, -2.8, -1.9, -1.5], [-6.1, -5.9, -4.6, -2.8, -1.9, -1.5]])
def skin(x, z, back=False):
    "Where her front is, or her back, at this height and this far from the middle."
    A = _BACK if back else _FRONT; i, j = np.clip((z - _Z[0]) / 4, 0, 14.999), np.clip(abs(x) / 2.5, 0, 4.999); a, b = int(i), int(j); u, v = i - a, j - b; return (A[a, b] * (1 - u) + A[a + 1, b] * u) * (1 - v) + (A[a, b + 1] * (1 - u) + A[a + 1, b + 1] * u) * v
def hang(xs, zs, off, bone, wide=1., back=False):
    "Points down her front, or her back, at these places: resting on her, and past the fullest part hanging straight. In the bone's own axes."
    w = -1 if back else 1; y = -99.; P_ = []
    for x, z in zip(xs, zs): y = max(y - .10, max(w * skin(x + d, z, back) for d in (-wide, 0, wide)) + off); P_.append((x, w * y, z))
    return np.array(P_) - np.array(BONE[bone])
# the seam of the neck: its middle, the way the neck goes from there, and what is across it
_C, _UP, _BACKWARD, _A, _B = np.array([0, .95, 108.65]), unit(np.array([0, .51, .86])), unit(np.array([0, -.86, .51])), 4.35, 4.02
def neck(a, z, off=0.): "A point round her neck: a from 0 at the front, z up from the seam, off out from the skin."; return _C + _UP * z + np.array([1., 0, 0]) * ((_A + off) * math.sin(a)) - _BACKWARD * ((_B + off) * math.cos(a)) - np.array(BONE[NECK])
def oval(z, rx, y0, y1, n=28, a0=0., a1=2 * math.pi, sq=1.): c = (y0 + y1) / 2; ry = (y1 - y0) / 2; f = lambda t: math.copysign(abs(t) ** sq, t); return [(rx * f(math.cos(a)), c + ry * f(math.sin(a)), z) for a in np.linspace(a0, a1, n + 1)]
def loft(m, mat, rings): cloth(m, mat, rings)
def bead(m, mat, c, r=.62): m.lathe(mat, [(.01, -r), (r * .87, -r * .5), (r, 0), (r * .87, r * .5), (.01, r)], 6, c=c, caps=False)
def band(m, mat, z0, z1, rx=7., y0=-7.6, y1=10.6, t=.7, **k): loft(m, mat, [oval(z0, rx, y0, y1, **k), oval(z0 + .2, rx + t, y0 - t, y1 + t, **k), oval(z1 - .2, rx + t, y0 - t, y1 + t, **k), oval(z1, rx, y0, y1, **k)])
def ball(m, mat, c, s, n=12):
    k = 9; m.lathe(mat, [(max(.01, math.sin(t)), -math.cos(t)) for t in np.linspace(0, math.pi, k)], n, c=c, R=np.diag(np.array(s, float)), caps=False)
def stitches(m, pts, s=.75, t=.16, up=(0, 0, 1)):
    "A row of small gold crosses along a line."
    p = np.array(pts, float)
    for i in range(len(p)):
        d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]; d = d / (np.linalg.norm(d) + 1e-9); u = np.array(up, float); u = u - d * (u @ d); u = u / (np.linalg.norm(u) + 1e-9)
        for k in (1, -1): m.tube('gold', [p[i] - d * s - u * s * k, p[i] + d * s + u * s * k], t, 4)


# a hat for the doorman's rack, by somebody who knows his neck
@prop('static', 'cloth')
def hat_fine(m):
    m.lathe('black', [(11.6, 2.2), (12, 2.8), (8.4, 3.8), (7.9, 9.4), (6.6, 12.4), (.01, 13)], 22, c=(0, -.4, 0)); m.lathe('gold', [(8.5, 4.2), (8.35, 6.2)], 22, c=(0, -.4, 0), caps=False)
    stitches(m, [(12 * math.cos(a), -.4 + 12 * math.sin(a), 2.7) for a in np.linspace(0, 6.283, 26)], .8, .2); m.tube('gold', [(7.8, -1, 6), (10.4, -4, 13), (10.6, -7, 17)], [.6, .5, .1], 5)


import look_eira, look_azhkarra, look_maud, look_gudrun, look_quintilla, look_linn, look_isveig, look_steinvor  # noqa: E402  each in a file of her own, and each needs what is above
