"""How the eight look, side by side, without drawing anybody: the sheets in data/looks, the pieces themselves, and the shadow each head
throws. No two may share an outline, a main color, a face, a signature or a way of standing; and what they wear of ours has to stay light.
What only the headset can say (whether a face is lovely, whether cloth sits) is not in here."""
import itertools, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [ROOT + '/tools']
import house_layout as HL
import safety
AT = {f'{a}_{s}' for a in ('brow', 'eye', 'cheek', 'temple', 'jaw') for s in ('left', 'right')} | {'nose_bridge', 'nose_tip', 'mouth', 'chin'}
KIND = {'scar', 'freckles', 'mole', 'smudge', 'scales', 'frost', 'chisel', 'line'}
MOST = 12000, 6     # triangles and draw calls of all that one of them can have on at once
def sheets(): return {n: json.load(open(f'{ROOT}/data/looks/{n}.json', encoding='utf-8')) for n in HL.WHO}
def lab(c):
    r = [v / 255 / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4 for v in c]; X = [sum(a * b for a, b in zip(m, r)) for m in ((.4124, .3576, .1805), (.2126, .7152, .0722), (.0193, .1192, .9505))]
    f = [t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116 for t in (X[0] / .9505, X[1], X[2] / 1.089)]; return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])
def on(p):
    "What of ours she can have on at the same time, at the most: (always and Plainer's, the heaviest of what takes turns)."
    turns = [[q] for k in ('crown', 'earned', 'glows', 'with_own') if (q := p.get(k))] + [list(p.get('daily', []))] + [list(p.get('thaw', []))]; return p['head'] + p['more'], [t for t in turns if t]
def shadow(names, side, height, px=2.):
    "The outline of a head with this on it, from the front or from the side: a picture of nobody, an egg and what is on it."
    import props as P, house_people as HP
    from PIL import Image, ImageDraw
    w, h = int(110 * px), int(90 * px); im = Image.new('1', (w, h)); d = ImageDraw.Draw(im); H = np.array(HP.BONE[HP.HEAD])
    to = lambda V: np.stack([(V[..., 1 if side else 0] * height + 55) * px, (165 - V[..., 2] * height) * px], -1)
    a = np.linspace(0, 6.283, 40); d.polygon([tuple(q) for q in to(np.stack([6.3 * np.cos(a), 2 + 8 * np.cos(a), 2 + 9.5 * np.sin(a)], 1) + H)], fill=1)
    for n in names:
        m = P.R['worn_' + n](); o = np.array(HP.BONE[HP.WORN['worn_' + n]])
        for k, L in m.parts.items():
            if k in ('wonder', 'glow', 'ghostglow'): continue
            for t in L: [d.polygon([tuple(q) for q in tri], fill=1) for tri in to(t[0] + o)]
    return np.asarray(im)
def lit():
    "Where she works, after dark: which lamp is the strongest on her face, from which side and how high. The sheet says where her face wants it."
    sys.path.insert(0, ROOT + '/checks'); import castle as C, castle_view as CV, glow; Ls = [l for l in glow.lights() if l['sw'] in CV.state(2, True, rooms=range(6)) and l['base'] not in glow.COLD]; out = {}
    for i, n in enumerate(HL.WHO):
        x, y, h = HL.SPOTS[f'R{i}_work']; z = HL.UP.get(f'R{i}_work', 0); a = math.radians(h); f, r = np.array([math.sin(a), math.cos(a), 0]), np.array([math.cos(a), -math.sin(a), 0]); p = np.array([x, y, z + (glow.SIT if i in (0, 4) else glow.STAND) * HL.SCALE[i]]) + 6 * f
        g, l = max(((glow.at(p, l), l) for l in Ls), key=lambda q: q[0]); d = l['p'] - p; out[n] = l['base'][5:], float(g), math.degrees(math.atan2(d @ r, d @ f)), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
    return out
def away(name, k=70):
    """The game draws what is lit from one side only, and our picture tool draws both: something built inside out looks whole here and is
    missing there. From eight sides, level and from above: how much of what one sees of each piece has its back to the eye. A head, a neck
    or a chest stands where it would, so that the inside of a band doesn't count when nobody can see it. (Gudrun's head cloth is open on top, and full of hair.)"""
    import meshlib as M, props as P, house_people as HP, annex; annex.props(); m = P.R['worn_' + name](); bone = HP.WORN['worn_' + name]; T = {q: np.concatenate([t[0] for t in L]) for q, L in m.parts.items() if q not in M.EFFECT and q not in M.THIN and q != 'frostpane'}
    if not T: return {}
    A = np.concatenate(list(T.values())); of = np.repeat(np.arange(len(T)), [len(q) for q in T.values()]); n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); seen, back = np.zeros(len(T)), np.zeros(len(T)); u, v = np.meshgrid(np.linspace(0, 2 * math.pi, 25), np.linspace(-math.pi / 2, math.pi / 2, 13)); ball = np.stack([np.cos(v) * np.cos(u), np.cos(v) * np.sin(u), np.sin(v)], -1)
    egg = {HP.HEAD: [((0, 2., 3.), (6.2, 7.9, 8.4))], HP.NECK: [((0, HP.neck(0, .8)[1] / 2 + HP.neck(math.pi, .8)[1] / 2, 0), (4., 4., 14.))]}.get(bone, []); X = [np.array(c) + ball * r for c, r in egg] + ([np.array([[(x, HP.skin(x, z) - .4, z) for z in np.linspace(90, 109, 20)] for x in np.linspace(-8.5, 8.5, 18)]) - HP.BONE[HP.CHEST]] if bone == HP.CHEST else []); I = [np.stack([x[:-1, :-1], x[:-1, 1:], x[1:, 1:], x[:-1, :-1], x[1:, 1:], x[1:, :-1]], 2).reshape(-1, 3, 3) for x in X]; H = np.concatenate(I) if I else np.zeros((0, 3, 3)); c = (A.min((0, 1)) + A.max((0, 1))) / 2; r = np.linalg.norm(A - c, axis=2).max()
    for up in (0, 35):
        for a in range(0, 360, 45):
            a_, e_ = math.radians(a), math.radians(up); d = -np.array([math.cos(a_) * math.cos(e_), math.sin(a_) * math.cos(e_), math.sin(e_)]); x = np.array([-math.sin(a_), math.cos(a_), 0]); y = np.cross(d, x); p, q = np.meshgrid(np.linspace(-r, r, k), np.linspace(-r, r, k)); O = (c - d * (r + 5) + p.reshape(-1, 1) * x + q.reshape(-1, 1) * y).astype(np.float32); D_ = np.tile(d, (len(O), 1)).astype(np.float32); shows = n @ d < 0
            h = M.make_scene(np.concatenate([A, H])).run(O, D_, output=True); g = M.make_scene(np.concatenate([A[shows], H])).run(O, D_, output=True); hit = (h['primID'] >= 0) & (h['primID'] < len(A)); o = of[h['primID'][hit]]; np.add.at(seen, o, 1); np.add.at(back, o, g['tfar'][hit] > h['tfar'][hit] + .04)
    return {q: back[i] / seen[i] for i, q in enumerate(T) if seen[i] > 60}
def report():
    import props as P, house_people, annex; annex.props(); bad = []; D = sheets(); people = HL.DATA['people']; pairs = list(itertools.combinations(D, 2))
    for n, d in D.items():
        if d['height'] != people[n]['scale']: bad.append(f'{n}: {d["height"]} on her sheet and {people[n]["scale"]} in data/house.json')
        for m in d['face']['marks']:
            if m['kind'] not in KIND or m['at'] not in AT or not 0 < m['much'] <= .95: bad.append(f'{n}: no tool could paint {m}')
        if any(not d[k] for k in ('outline', 'signature', 'detail', 'hair')) or len(d['face']['shape']) != 13 or max(map(abs, d['face']['shape'].values())) > 2 or max(abs(v) for k, v in d['body'].items() if k != 'weight') > 1: bad.append(f'{n}: her sheet is not whole')
    near = lambda f: min((math.dist(f(D[a]), f(D[b])), a, b) for a, b in pairs)
    for n, (l, g, side, up) in lit().items():
        want = D[n]['light']['side']
        if want != 'both' and (side > 0) != (want == 'right') or not 35 <= abs(side) <= 115 or abs(up) > 45: bad.append(f'{n}: her light ({l}, {g:.1f}) comes from {abs(side):.0f} degrees {"right" if side > 0 else "left"}, {up:.0f} up; her face wants it from the {want}')
    c = near(lambda d: lab(d['colour'])); f = near(lambda d: tuple(d['face']['shape'].values())); b = near(lambda d: tuple(v for k, v in d['body'].items() if k != 'weight') + (d['body']['weight'] / 50,))
    for what, q, least in (('colors', c, 18), ('faces', f, 3), ('bodies', b, .6)):
        if q[0] < least: bad.append(f'{q[1]} and {q[2]}: their {what} are too much alike ({q[0]:.2f}, at least {least})')
    T = sorted((d['height'], n) for n, d in D.items())
    if T[-1][1] != 'Steinvor' or T[-1][0] - T[-2][0] < .035: bad.append(f'the sentinel is not clearly the tallest: {T[-2:]}')
    if len({h for h, _ in T}) < len(T): bad.append('two of them are the same height')
    for k in ('stance', 'habit'):
        if len({p[k] for p in people.values()}) < len(people): bad.append(f'two of them share a {k}')
    F = [x for p in people.values() for x in p['faces'] if x != 'true']
    if len(set(F)) < len(F): bad.append('two of them share a borrowed face')
    heavy = []; heads = {}
    for n, p in people.items():
        always, turns = on(p); cost = lambda q: (lambda m: (sum(len(t[0]) for L in m.parts.values() for t in L), len(m.parts)))(P.R['worn_' + q]()); C = [cost(q) for q in always] + [max(cost(q) for q in t) for t in turns]; t, d = sum(a for a, _ in C), sum(b for _, b in C); heavy.append((t, d, n))
        if t > MOST[0] or d > MOST[1]: bad.append(f'{n}: what she wears of ours is {t} triangles and {d} draw calls, {MOST[0]} and {MOST[1]} at the most')
        heads[n] = [shadow(always + [t[-1] for t in turns if t[-1] != p.get('earned')], s, D[n]['height']) for s in (0, 1)]
    wrong = [(v, q, k) for k in sorted(q[5:] for q in house_people.WORN) for q, v in away(k).items()]; bad += [f'{k}: {v:.0%} of what one sees of its {q} has its back to him, and the game doesn\'t draw that' for v, q, k in wrong if v > (.25 if (k, q) == ('gud_visor', 'fember') else .10)]
    like = [(max((heads[a][s] & heads[b][s]).sum() / (heads[a][s] | heads[b][s]).sum() for s in (0, 1)), a, b) for a, b in pairs]; w = max(like)
    if w[0] > .74: bad.append(f'{w[1]} and {w[2]} throw nearly the same shadow: {w[0]:.2f}')
    return bad, f'eight sheets; the nearest two in color {c[0]:.0f} apart, in face {f[0]:.1f}, in shape {b[0]:.1f}; the most alike shadows of two heads overlap by {w[0]:.0%}; the heaviest pieces {max(heavy)[0]} triangles, {max(h[1] for h in heavy)} draw calls'
if __name__ == '__main__':
    os.chdir(ROOT); b, t = report(); print(t); print('\n'.join(b) or 'nothing wrong'); sys.exit(bool(b))
