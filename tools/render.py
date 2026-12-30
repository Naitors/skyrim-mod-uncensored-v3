"""Preview renderer. Reads the finished NIFs and textures back from disk and lights them the way the
game's forward renderer does (ambient + point lights with falloff, no shadows). Not the game: a check aid.
"""
import math, os, sys, functools
import numpy as np
from PIL import Image
import nif, meshlib as M

@functools.lru_cache(None)
def tex(path):
    return np.asarray(Image.open(path).convert('RGBA'), np.float32) / 255


@functools.lru_cache(None)
def mips(path):
    a = tex(path); L = [a]
    while min(L[-1].shape[:2]) > 8: b = L[-1]; L.append((b[::2, ::2] + b[1::2, ::2] + b[::2, 1::2] + b[1::2, 1::2]) / 4)
    return L


@functools.lru_cache(None)
def load(path):
    """-> list of (tris, normals, uvs, vcol, stem, effect)"""
    n = nif.Nif.read(open(path, 'rb').read()); out = []
    def walk(i, T):
        ty, b = n.blocks[i]; t = b['Translation']; r = b['Rotation']; A = np.array([[r.get(f'm{i_+1}{j+1}', 0.) for j in range(3)] for i_ in range(3)]) * (b.get('Scale') or 1.); o = np.array([t.get('x', 0), t.get('y', 0), t.get('z', 0)])
        T2 = (T[0] @ A, T[0] @ o + T[1])
        if ty == 'BSTriShape':
            V = b['Vertex Data']; F = np.array([(f['v1'], f['v2'], f['v3']) for f in b['Triangles']]); p = np.array([(v['Vertex']['x'], v['Vertex']['y'], v['Vertex']['z']) for v in V]) @ T2[0].T + T2[1]
            no = (np.array([(v['Normal']['x'], v['Normal']['y'], v['Normal']['z']) for v in V]) / 127.5 - 1) @ T2[0].T; uv = np.array([(v['UV']['u'], v['UV']['v']) for v in V], np.uint16).view(np.float16).astype(float); c = np.array([v['Vertex Colors']['r'] * v['Vertex Colors'].get('a', 255) for v in V]) / 65025.
            sh = n.blocks[b['Shader Property']]; eff = sh[0] == 'BSEffectShaderProperty'; us, uo = (sh[1].get(k_) or {} for k_ in ('UV Scale', 'UV Offset')); uv = uv * [us.get('u', 1.), us.get('v', 1.)] + [uo.get('u', 0.), uo.get('v', 0.)]; thin = not eff and b.get('Alpha Property', -1) >= 0; env = 0 if eff else (sh[1].get('Environment Map Scale') or 0) if sh[1].get('Shader Type') == 1 else 0; tx = sh[1]['Source Texture'] if eff else n.blocks[sh[1]['Texture Set']][1]['Textures'][0]
            out.append((p[F], no[F], uv[F], c[F], os.path.basename((tx if isinstance(tx, str) else tx.get('Value', '')).replace('\\', '/'))[:-4] + (f'|{env:.2f}' if env else '') + ('|thin' if thin else '') + ('|tint' + '/'.join(f"{sh[1]['Base Color'][q]:.2f}" for q in 'rgb') if eff and min(sh[1]['Base Color'][q] for q in 'rgb') < .995 else ''), eff))
        for k in b.get('Children', []):
            if k >= 0: walk(k, T2)
    walk(0, (np.eye(3), np.zeros(3))); return out


GLOW = {'tm_' + k for k in M.SOLID_FX}
def heading(h): return M.rotz(-h)


class Scene:
    def __init__(s, texdir='build/png'):
        s.P, s.N, s.U, s.C, s.m, s.eff, s.id = [], [], [], [], [], [], []; s.stems = {}; s.px = .001; s.lights = []; s.texdir = texdir; s.amb = np.array([.10, .115, .15]); s.names = []; s.sky = None; s.game = False; s.six = None; s.fog = (np.array([.05, .06, .08]), 1200, 4200, .55)

    def add(s, path, pos=(0, 0, 0), h=0, scale=1., R=None, name=None):
        R = heading(h) if R is None else R; k = len(s.names); s.names.append(name or path)
        for P, N, U, C, stem, eff in load(path):
            s.P.append(P @ R.T * scale + np.asarray(pos, float)); s.N.append(N @ R.T); s.U.append(U); s.C.append(C); s.m.append(np.full(len(P), s.stems.setdefault(stem, len(s.stems)))); s.eff.append(np.full(len(P), eff and stem.split('|')[0] not in GLOW)); s.id.append(np.full(len(P), k))

    def boxman(s, pos, h=0, scale=1., col=(.45, .5, .55), kind='man'):
        """A plain mannequin for scale."""
        m = M.Mesh(); m.lathe('bone', [(5, 112), (8, 118), (8, 126), (4, 131), (.01, 132)], 12); m.box('bone', (0, 0, 90), (34, 18, 44), 4); m.box('bone', (0, 0, 60), (26, 16, 20), 4)
        for x in (-8, 8): m.box('bone', (x, 0, 28), (11, 13, 56), 3)
        for x in (-22, 22): m.box('bone', (x, 0, 80), (9, 10, 56), 3)
        m.box('iron', (0, 8.5, 122), (10, 2, 3), .5); R = heading(h); k = len(s.names); s.names.append('man')
        for mat in m.parts:
            P, N, U, C = m.get(mat); s.P.append(P @ R.T * scale + np.asarray(pos, float)); s.N.append(N @ R.T); s.U.append(U); s.C.append(C[:, :, ] if C.ndim == 2 else C); s.m.append(np.full(len(P), s.stems.setdefault('tm_' + mat, len(s.stems)))); s.eff.append(np.zeros(len(P), bool)); s.id.append(np.full(len(P), k))

    def light(s, pos, col, r, fade=1.): s.lights.append((np.asarray(pos, float), np.asarray(col, float), r, fade))

    def pic(s, k): return mips(f'{s.texdir}/{k}.png')
    def bump(s, k): k = M.NORMAL.get(k, k); return mips(f'{s.texdir}/{k}_n.png') if os.path.exists(f'{s.texdir}/{k}_n.png') else None

    def bake(s):
        for k in ('P', 'N', 'U', 'C', 'm', 'eff', 'id'): setattr(s, k, np.concatenate(getattr(s, k)))
        s.solid = np.flatnonzero(~s.eff); s.fx = np.flatnonzero(s.eff); s.sc = M.make_scene(s.P[s.solid]); s.scx = M.make_scene(s.P[s.fx]) if len(s.fx) else None
        st = {i: k.split('|') for k, i in s.stems.items()}; s.TX = {i: s.pic(k[0]) for i, k in st.items()}; s.TN = {i: s.bump(k[0]) for i, k in st.items()}; s.TM = {i: s.pic(k[0] + '_m')[0] if k[0].startswith('tm_sheet') else None for i, k in st.items()}
        s.env = np.array([float(k[1]) if len(k) > 1 and not k[1].startswith(('thin', 'tint')) else 0. for i, k in sorted(st.items())]); s.thin = np.array(['thin' in k for i, k in sorted(st.items())]); s.glow = np.array([k[0] in GLOW for i, k in sorted(st.items())])

    def shade(s, O, D, only=None, depth=0):
        n = len(O); q = s.sc.run(O.astype(np.float32), D.astype(np.float32), output=True); hit = q['primID'] >= 0; col = np.zeros((n, 3)); dist = np.where(hit, q['tfar'], 1e9); idx = np.flatnonzero(hit)
        if s.sky is not None: col[~hit] = s.sky(D[~hit])
        if len(idx):
            t = s.solid[q['primID'][idx]]; u, v = q['u'][idx][:, None], q['v'][idx][:, None]; w = 1 - u - v; X = O[idx] + D[idx] * dist[idx][:, None]
            ip = lambda A: A[t][:, 0] * w + A[t][:, 1] * u + A[t][:, 2] * v
            N = ip(s.N); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); UV = ip(s.U); vc = (s.C[t][:, 0] * w[:, 0] + s.C[t][:, 1] * u[:, 0] + s.C[t][:, 2] * v[:, 0])
            e1 = s.P[t][:, 1] - s.P[t][:, 0]; e2 = s.P[t][:, 2] - s.P[t][:, 0]; d1 = s.U[t][:, 1] - s.U[t][:, 0]; d2 = s.U[t][:, 2] - s.U[t][:, 0]; r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; r = np.where(np.abs(r) < 1e-9, 1e-9, r)[:, None]
            T = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / r; T -= N * (T * N).sum(1, keepdims=True); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); B = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / r; B -= N * (B * N).sum(1, keepdims=True); B /= np.maximum(np.linalg.norm(B, axis=1, keepdims=True), 1e-9)
            alb = np.zeros((len(idx), 3)); m = s.m[t]; see = np.ones(len(idx)); shine = np.ones(len(idx))
            den = np.sqrt(np.abs(r[:, 0]) / np.maximum(np.linalg.norm(np.cross(e1, e2), axis=1), 1e-9)); foot = dist[idx] * s.px / np.sqrt(np.clip(np.abs((N * D[idx]).sum(1)), .08, 1))
            for k in np.unique(m):
                jj = np.flatnonzero(m == k); lv = np.clip(np.round(np.log2(np.maximum(foot[jj] * den[jj] * s.TX[k][0].shape[0], 1))), 0, len(s.TX[k]) - 1).astype(int)
                for l in np.unique(lv):
                    j = jj[lv == l]; im = s.TX[k][l]; H, W = im.shape[:2]; a, b = (UV[j, 0] % 1 * W).astype(int) % W, (UV[j, 1] % 1 * H).astype(int) % H; alb[j] = im[b, a, :3] ** (1. if s.game else 2.2); see[j] = im[b, a, 3] if s.thin[k] else 1
                    if s.TM[k] is not None: K = s.TM[k]; shine[j] = K[(UV[j, 1] % 1 * len(K)).astype(int) % len(K), (UV[j, 0] % 1 * len(K)).astype(int) % len(K), 0]
                    if s.TN[k] is not None: nn = s.TN[k][l][b, a, :3] * 2 - 1; N[j] = T[j] * nn[:, 0:1] + (-B[j]) * nn[:, 1:2] + N[j] * nn[:, 2:3]
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); fl = (N * D[idx]).sum(1) > 0; N[fl] *= -1
            L = s.amb * (1 + .25 * N[:, 2:3]) * np.ones((len(idx), 3)) if s.six is None else s.six[1] * (1 - np.abs(N[:, 2:3])) + s.six[0] * np.maximum(N[:, 2:3], 0) + s.six[2] * np.maximum(-N[:, 2:3], 0); S = np.zeros((len(idx), 3))
            for p, c, r_, fade in s.lights:
                l = p - X; dl = np.linalg.norm(l, axis=1); near = dl < r_
                if not near.any(): continue
                l = l[near] / dl[near][:, None]; at = (1 - (dl[near] / r_) ** 2) ** 1.0 * fade; nd = np.clip((N[near] * l).sum(1), 0, 1); L[near] += (nd * at)[:, None] * c
                h_ = l - D[idx][near]; h_ /= np.linalg.norm(h_, axis=1, keepdims=True); S[near] += (np.clip((N[near] * h_).sum(1), 0, 1) ** 30 * at * .12)[:, None] * c
            c = (alb * L + S) * vc[:, None]; e_ = s.env[m] * shine
            if e_.any():  # what it reflects, dimmer where it is dark, as the game does it
                import worn_textures as WT; g = e_ > 0; Dg = D[idx][g]; Rf = Dg - 2 * (Dg * N[g]).sum(1, keepdims=True) * N[g]; c[g] += WT.hearth(Rf) ** 1.6 * e_[g][:, None] * np.clip(L[g].mean(1, keepdims=True) * 1.6, 0, 1) * (.35 + .65 * alb[g] / np.maximum(alb[g].max(1, keepdims=True), .02))
            if depth < 3 and (see < .995).any():
                g = np.flatnonzero(see < .995); b_, _ = s.shade(X[g] + D[idx][g] * .02, D[idx][g], depth=depth + 1); c[g] = c[g] * see[g][:, None] + b_ * (1 - see[g][:, None])
            gl = s.glow[m]; c[gl] = alb[gl]
            if s.game: near, far, a_, b_, power, most = s.game; f = np.minimum(np.clip((dist[idx] - a_) / (b_ - a_), 0, 1) ** power, most)[:, None]; col[idx] = c * (1 - f) + (near * (1 - f) + far * f) * f
            else: f = np.clip((dist[idx] - s.fog[1]) / (s.fog[2] - s.fog[1]), 0, 1)[:, None] * s.fog[3]; col[idx] = c * (1 - f) + s.fog[0] ** 2.2 * f
        if s.scx is not None:
            o = O.copy(); left = np.arange(n); off = np.zeros(n); seen = []; veil = {s.stems[k] for k in s.stems if k[3:] in M.VEIL}
            NAMES = {i: k for k, i in s.stems.items()}
            for _ in range(8):
                q = s.scx.run(o[left].astype(np.float32), D[left].astype(np.float32), output=True); ok = (q['primID'] >= 0) & (q['tfar'] + off[left] < dist[left])
                if not ok.any(): break
                j = left[ok]; t = s.fx[q['primID'][ok]]; u, v = q['u'][ok][:, None], q['v'][ok][:, None]; UV = s.U[t][:, 0] * (1 - u - v) + s.U[t][:, 1] * u + s.U[t][:, 2] * v
                for k in np.unique(s.m[t]):
                    g = s.m[t] == k; im = s.TX[k][0]; H, W = im.shape[:2]; px = im[np.clip((UV[g, 1] % 1.0000001 * H).astype(int), 0, H - 1), np.clip((UV[g, 0] % 1.0000001 * W).astype(int), 0, W - 1)]; tint = np.array([float(q) for q in NAMES[k].split('|tint')[1].split('/')]) if '|tint' in NAMES[k] else 1.; seen.append((j[g], tint * px[:, :3] ** (1. if s.game else 2.2), px[:, 3] * ((s.C[t][:, 0] * (1 - u - v)[:, 0] + s.C[t][:, 1] * u[:, 0] + s.C[t][:, 2] * v[:, 0])[g]), k in veil))
                st = q['tfar'][ok] + .05; o[j] = o[j] + D[j] * st[:, None]; off[j] += st; left = j
            for j, px, a, v in seen[::-1]:  # from the back to the front: mist covers, light adds
                if v: col[j] = col[j] * (1 - a[:, None]) + px * a[:, None]
                else: col[j] += px * a[:, None] * (1. if s.game else .8)
        return col, dist

    def view(s, eye, at, fov=75, w=960, h=540, ortho=None, exposure=.8, up=(0, 0, 1)):
        eye, at = np.asarray(eye, float), np.asarray(at, float); f = at - eye; f /= np.linalg.norm(f); r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f); x = (np.arange(w) + .5) / w * 2 - 1; y = 1 - (np.arange(h) + .5) / h * 2; X, Y = np.meshgrid(x, y); X, Y = X.ravel()[:, None], Y.ravel()[:, None]
        s.px = (ortho / w / 1000) if ortho else 2 * math.tan(math.radians(fov) / 2) / w
        if ortho: O = eye + r * X * ortho / 2 + u * Y * ortho / 2 * h / w; D = np.broadcast_to(f, O.shape).copy()
        else: k = math.tan(math.radians(fov) / 2); D = f + r * X * k + u * Y * k * h / w; D /= np.linalg.norm(D, axis=1, keepdims=True); O = np.broadcast_to(eye, D.shape).copy()
        c, _ = s.shade(O, D)
        if s.game: return Image.fromarray((np.clip(c, 0, 1) * 255).reshape(h, w, 3).astype(np.uint8))  # as the game reckons: what the textures say times what the lights say, nothing brightened
        c = 1 - np.exp(-c * exposure * 2.2); return Image.fromarray((np.clip(c, 0, 1) ** (1 / 2.2) * 255).reshape(h, w, 3).astype(np.uint8))


def sheet(names, out, cols=8, sz=240):
    import json
    from PIL import ImageDraw
    info = json.load(open('build/props.json')); rows = -(-len(names) // cols); im = Image.new('RGB', (cols * sz, rows * sz))
    for i, k in enumerate(names):
        s = Scene(); s.add(f'build/meshes/tallowmound/tm_{k}.nif'); lo, hi = np.array(info[k]['lo']), np.array(info[k]['hi']); c = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2; s.amb = np.array([.35, .37, .42]); s.fog = (s.fog[0], 1e8, 2e8, 0); s.light(c + r * np.array([2, 3, 3]), (1.6, 1.4, 1.1), r * 9)
        if s.P and not all(e.all() for e in s.eff): s.bake(); v = s.view(c + r * np.array([1.3, 2.1, 1.1]), c, 46, sz, sz)
        elif s.P: s.P.append(np.array([[[-1, -1e4, -1e4], [1, -1e4, -1e4], [0, -1e4, -1e4 + 1]]], float)); s.N.append(np.ones((1, 3, 3))); s.U.append(np.zeros((1, 3, 2))); s.C.append(np.ones((1, 3))); s.m.append(np.array([0])); s.eff.append(np.array([False])); s.id.append(np.array([0])); s.bake(); v = s.view(c + r * np.array([1.3, 2.1, .6]), c, 46, sz, sz)
        else: v = Image.new('RGB', (sz, sz), (40, 0, 40))
        im.paste(v, (i % cols * sz, i // cols * sz)); ImageDraw.Draw(im).text((i % cols * sz + 4, i // cols * sz + 3), k, (255, 230, 120))
    im.save(out)


if __name__ == '__main__':
    import json; n = sorted(json.load(open('build/props.json'))); sheet(n[:48], sys.argv[1] + '1.png'); sheet(n[48:], sys.argv[1] + '2.png')
