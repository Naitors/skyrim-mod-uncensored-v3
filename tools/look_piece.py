"""One worn piece at a time, by itself, from four sides by candlelight, and in numbers. For the maker's eyes; nothing here ships.
  look_piece.py <out.png> <piece> [<piece> ...] [--wide 40]     pieces hung from the same bone are shown together, never on anybody
  look_piece.py measure <piece> [<piece> ...]                   triangles, materials, size, and where it would go into her head
Never a figure, not even a wooden one: whether a piece sits right is measured against the outline of a public test head."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
import props as P, house_people as HP, annex; annex.props()
SKULL = (6.3, -6., 10., 11.5)  # half width, back, front, crown: round the head bone, x to her right, y forward, z up
def corners(m, skip=('wonder', 'ghostflame', 'ghostglow', 'flame', 'glow')): return {k: np.concatenate([q[0].reshape(-1, 3) for q in L]) for k, L in m.parts.items() if k not in skip}
def inside(V):
    "How deep each corner is in the skull (above 0), as an egg from the brow up."
    a, b0, b1, c = SKULL; y = V[:, 1] - (b0 + b1) / 2; r = np.sqrt((V[:, 0] / a) ** 2 + (y / ((b1 - b0) / 2)) ** 2 + (np.maximum(V[:, 2] - 2, 0) / (c - 2)) ** 2); return (1 - r) * a
def measure(names):
    n = d = 0; mats = set()
    for k in names:
        m = P.R['worn_' + k](); t = {a: sum(len(q[0]) for q in L) for a, L in m.parts.items()}; V = corners(m) or corners(m, ()); n += sum(t.values()); mats |= set(t); W = np.concatenate(list(V.values())); lo, hi = W.min(0), W.max(0)
        print(f'{k}: {sum(t.values())} triangles, {len(t)} draws {t}'); print('  from', np.round(lo, 1).tolist(), 'to', np.round(hi, 1).tolist(), 'hung from', HP.WORN['worn_' + k])
        if HP.WORN['worn_' + k] == HP.HEAD:
            for a, v in V.items():
                i = inside(v); print(f'  {a}: deepest in the skull {max(i.max(), 0):.2f}, {100 * (i > .4).mean():.0f}% of its corners in it')
    print(f'together: {n} triangles, {sum(len(P.R["worn_" + k]().parts) for k in names)} draws')
def picture(out, names, wide=None, w=620, h=700):
    import render
    os.makedirs('build/pieces', exist_ok=True); s = render.Scene(); s.amb = np.array([.055, .06, .075]); lo, hi = np.full(3, 1e9), np.full(3, -1e9); B = np.array(HP.BONE[HP.WORN['worn_' + names[0]]], float); F = []
    for k in names:
        m = P.R['worn_' + k](); o = np.array(HP.BONE[HP.WORN['worn_' + k]], float) - B; m.kind = 'static'; m.hav = 'cloth'; m.mass = 5; m.extra = {'attacht': 'x'}; m.floor = None; f = f'build/pieces/{os.getpid()}_{k}.nif'; open(f, 'wb').write(m.to_nif()); F.append((f, o))
        for v in corners(m).values(): lo = np.minimum(lo, v.min(0) + o); hi = np.maximum(hi, v.max(0) + o)
    c = (lo + hi) / 2; r = wide or float(max(hi - lo)) * 1.08; T = []
    for t in (0, 90, 180, 35):
        s = render.Scene(); s.amb = np.array([.055, .06, .075]); a = math.radians(t); R = lambda p: np.array([p[0] * math.cos(a) + p[1] * math.sin(a), -p[0] * math.sin(a) + p[1] * math.cos(a), p[2]])
        [s.add(f, tuple(R(o - c)), t) for f, o in F]; s.light((70, 90, 28), (1, .70, .40), 420, .95); s.light((-60, 60, 50), (.45, .55, .75), 300, .35); s.light((-30, -90, 40), (.6, .6, .8), 300, .25); s.bake()
        T.append(s.view((0, 420, 0), (0, 0, 0), 30, w * 2, h * 2, ortho=r, exposure=.62).resize((w, h), Image.LANCZOS))
    [os.remove(f) for f, _ in F]; im = Image.new('RGB', (w * 2, h * 2)); [im.paste(q, (i % 2 * w, i // 2 * h)) for i, q in enumerate(T)]; ImageDraw.Draw(im).text((8, 8), f'{" ".join(names)}: front, side, back, three quarters; {r:.0f} wide', fill=(200, 200, 200)); im.save(out)
if __name__ == '__main__':
    A = sys.argv[1:]; wide = float(A[A.index('--wide') + 1]) if '--wide' in A else None; A = A[:A.index('--wide')] if '--wide' in A else A
    measure(A[1:]) if A[0] == 'measure' else (picture(A[0], A[1:], wide), measure(A[1:]))
