"""Sews gold stitches into a skin: two small pictures that lie over the body and the hands, drawn for whichever body is
installed. The seams are found on the shape itself, so any body whose neck and wrists are open edges will do.

  python tools/stitches.py            looks the body up through Mod Organizer
  python tools/stitches.py --body B.nif --hands H.nif --skeleton S.nif

Writes build/textures/tallowmound/tm_skin_body.dds and tm_skin_hands.dds. Nothing of the body itself goes into them."""
import argparse, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + '/tools')
import pc as PC
BODY = 'meshes\\actors\\character\\character assets\\femalebody_1.nif'; HANDS = 'meshes\\actors\\character\\character assets\\femalehands_1.nif'
SKEL = ['meshes\\actors\\character\\character assets female\\skeleton_female.nif', 'meshes\\actors\\character\\character assets\\skeleton_female.nif']
PITCH, LONG, WIDE = .78, .62, .085   # a stitch every so far, half as long, half as wide, in units of 1.4 cm


def seams(V, F, hands):
    "Per corner: how far from the line, how far along it. One seam a triangle, or none."
    R = PC.edges(V, F); out = []
    if hands: R = [max(q, key=lambda r: r[:, 2].mean()) for q in ([r for r in R if len(r) >= 8 and w * r[:, 0].mean() > 0] for w in (1, -1)) if q]   # the topmost open edge of each hand
    for r in R:
        c = r.mean(0); far = c - V.mean(0)
        if hands or abs(c[0]) > 15: kind, off = 'wrist', 1.5
        elif c[2] > V[:, 2].max() - 8 and abs(c[0]) < 3: kind, off = 'neck', 3.4
        else: continue
        q = r - c; _, _, W = np.linalg.svd(q, full_matrices=False); x, y = W[0], W[1]; rad = np.linalg.norm(q, axis=1).mean() + off * .5
        near = np.min(np.linalg.norm(V[:, None] - r[None], axis=2), 1) if len(V) * len(r) < 4e6 else np.concatenate([np.min(np.linalg.norm(v[:, None] - r[None], axis=2), 1) for v in np.array_split(V, 40)])
        a = np.arctan2((V - c) @ y, (V - c) @ x); n = max(8, round(2 * np.pi * rad / PITCH)); out.append((kind, near - off, a / (2 * np.pi) * n, n, near < off + 2.5))
        if kind == 'neck':  # and a short one down from the hollow of the throat
            z = V[:, 2]; top = c[2] - off - 1.2; out.append(('throat', V[:, 0], (top - z) / PITCH, 0, (np.abs(V[:, 0]) < 2) & (z < top + 1) & (z > top - 7.5) & (V[:, 1] > c[1])))
    return out


def sew(V, UV, F, hands=False, size=2048):
    "-> picture (size, size, 4) from 0 to 1, how many stitches, and where the seams run"
    im = np.zeros((size, size, 4)); lit = np.zeros((size, size), bool); lines = seams(V, F, hands); n = 0; S = [k for k, *_ in lines]
    for kind, d, s, turn, near in lines:
        for t in F[near[F].any(1)]:
            p = UV[t] % 1.0000001 * size; dd, ss = d[t], s[t].copy()
            if turn and ss.max() - ss.min() > turn / 2: ss[ss < 0] += turn   # across the seam of the seam
            lo, hi = np.floor(p.min(0)).astype(int), np.ceil(p.max(0)).astype(int) + 1; lo, hi = np.maximum(lo, 0), np.minimum(hi, size)
            if (hi - lo).max() > size / 3 or (hi <= lo).any(): continue
            X, Y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); a, b, c = p; det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(det) < 1e-9: continue
            u = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / det; v = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / det; w = 1 - u - v; inside = (u >= -.02) & (v >= -.02) & (w >= -.02); sl = slice(lo[1], hi[1]), slice(lo[0], hi[0]); inside &= ~lit[sl]
            if not inside.any(): continue
            A = np.linalg.norm(np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])); px = np.sqrt(max(A, 1e-9) / abs(det)); f = u * dd[0] + v * dd[1] + w * dd[2]; g = u * ss[0] + v * ss[1] + w * ss[2]
            if kind == 'throat': g = np.where((g < -.4) | (g > 7.4), 99.5, g)
            q = ((g - .32 * f / LONG) % 1 - .5) * PITCH; half = LONG * (.82 + .18 * np.sin(np.floor(g - .32 * f / LONG) * 2.4)); edge = max(px, .03)
            thread = np.clip((WIDE - np.abs(q)) / edge + .5, 0, 1) * np.clip((half - np.abs(f)) / edge + .5, 0, 1); round_ = 1 - np.clip(np.abs(q) / WIDE, 0, 1) ** 2; twist = .82 + .18 * np.sin((f * 9 + q * 14))
            shade = np.clip((WIDE * 2.2 - np.abs(q - .03)) / (WIDE * 1.6), 0, 1) * np.clip((half + .12 - np.abs(f)) / .14, 0, 1) * .38; hole = np.clip(1 - np.hypot(q, np.abs(f) - half) / .11, 0, 1) * .75; crease = np.exp(-(f / .10) ** 2) * .22
            if kind == 'throat': crease = crease * ((g > -.4) & (g < 7.4))
            dark = np.maximum(np.maximum(shade, hole), crease); al = np.maximum(thread, dark); gold = np.stack([.93 * twist, .70 * twist, .27 * twist], -1) * (.5 + .5 * round_)[..., None]; col = gold * thread[..., None] + np.array([.20, .10, .07]) * (1 - thread[..., None])
            keep = inside & (al > .004); im[sl][keep] = np.concatenate([col, al[..., None]], -1)[keep]; lit[sl] |= inside & (np.abs(f) < LONG + .4)
        n += turn or 7
    im[..., :3] = np.where(im[..., 3:] > .004, im[..., :3], [.55, .38, .16]); return im, n, S


def write(name, im):
    import textures; os.makedirs(ROOT + '/build/png', exist_ok=True); os.makedirs(ROOT + '/build/textures/tallowmound', exist_ok=True); textures.save(ROOT + '/build', name, im[..., :3], alpha=im[..., 3])
def installed(p):
    s = next((p.read(k) for k in SKEL if p.find(k)), None); return p.read(BODY), p.read(HANDS), s
def make(body, hands, skel, size=2048):
    sk = PC.bones(skel) if skel else None; out = []
    for nm, data, h in (('tm_skin_body', body, False), ('tm_skin_hands', hands, True)):
        S = [s for s in PC.shapes(data, sk) if not s['hidden'] and s['kind'] == 5] or PC.shapes(data, sk); s = max(S, key=lambda s: len(s['V'])); im, n, kinds = sew(s['V'], s['UV'], s['F'], h, size); share = (im[..., 3] > .3).mean(); print(f'{nm}: on "{s["name"]}", {n} stitches in {len(kinds)} seams ({", ".join(kinds)}), {share:.3%} of the skin'); out.append((nm, im, s, kinds))
        if not kinds: print('   !! no open edge found where the neck or the wrists should be: leave the stitches switched off')
    return out
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); [a.add_argument('--' + k) for k in ('body', 'hands', 'skeleton', 'mo2', 'profile')]; a.add_argument('--size', type=int, default=2048); a = a.parse_args()
    if a.body: b, h, s = (open(q, 'rb').read() if q else None for q in (a.body, a.hands, a.skeleton))
    else: b, h, s = installed(PC.Pc(PC.T.find_mo2(a.mo2), a.profile))
    if not b or not h: print('No body or no hands found.'); return 1
    M = make(b, h, s, a.size); [write(n, im) for n, im, _, _ in M]; print('Written. Switch them on in data/house.json, "skin", and build again. On her they can only be judged in the game.'); return 0 if all(k for *_, k in M) else 1
if __name__ == '__main__': sys.exit(main())
