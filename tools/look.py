"""Do the outfits fit, and does her skin match? By measurement, out of the installed game. Nobody is ever drawn undressed: a
picture shows a piece of clothing on its own, or a face above her collar.

  python tools/look.py fit [NAME...] [--write]   every outfit in data/wardrobe.json that is there, on her standing, walking and sitting. OUT, so she wears her own: a part of her body
                                              is missing in it, or there is nothing in it for her body. WORN WITH A WARNING: gaps at neck, wrists or ankles, skin that comes through the cloth, pieces of ours
                                              that sink into it. How much skin it shows is said and never judged: he chose these clothes. --write puts "measured" and the
                                              warnings ("warn") into data/wardrobe.json. Nothing out of another mod is built in before this has looked at it
  python tools/look.py skin [NAME...]         her skin in numbers: face against neck and hands, and is the blue one blue
  python tools/look.py pieces [NAME...]       pictures: each outfit by itself, with nobody in it, front, side and back
  python tools/look.py cost [NAME...]         how many triangles and draw calls each of them is, dressed as she will be, and what that makes of the fullest view
  python tools/look.py faces [NAME...]        pictures and numbers: her three faces, above her collar
  python tools/look.py candidates NAME [--race BretonRace] [--page 1]    other faces of that kind to choose from, 24 to a page
  python tools/look.py colours [NAME...] [--write] [--physics]
                                              an outfit that comes in several colors: which is nearest to the colors of the house she belongs to (data/house.json,
                                              "colours"). --write puts the choice into data/wardrobe.json. Everybody whose outfit has a "colour", or whom you name.
                                              Skirts and hats with cloth physics are left out; --physics lets them in

NAME is anybody in data/house.json, those who work there included; without a name, everybody. Options: --face 0  --mo2 FOLDER  --profile NAME. Pictures go to build/pc/. They show other people's work: never commit or send them."""
import argparse, contextlib, functools, json, math, os, re, struct, sys
import numpy as np
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + '/tools'); os.chdir(ROOT)
import meshlib as M, pc as PC, render, wardrobe as W, stitches as ST
OUT = 'build/pc'; soft = lambda c, t: np.clip(c * c + 2 * t * c * (1 - c), 0, 1)   # how the game lays a skin tint over a skin


class Scene(render.Scene):
    "render.py's light, with pictures handed over instead of read from build/png."
    def __init__(s): super().__init__(); s.own = {}; s.fog = (s.fog[0], 1e8, 2e8, 0); s.amb = np.array([.16, .165, .18])
    def put(s, V, N, UV, F, im, thin=False):
        k = f'pc{len(s.own)}' + ('|thin' if thin else ''); L = [im]
        while min(L[-1].shape[:2]) > 8: b = L[-1]; b = b[:b.shape[0] // 2 * 2, :b.shape[1] // 2 * 2]; L.append((b[::2, ::2] + b[1::2, ::2] + b[::2, 1::2] + b[1::2, 1::2]) / 4)
        s.own[k.split('|')[0]] = L; s.P.append(V[F]); s.N.append(N[F]); s.U.append(UV[F]); s.C.append(np.ones(F.shape)); s.m.append(np.full(len(F), s.stems.setdefault(k, len(s.stems)))); s.eff.append(np.zeros(len(F), bool)); s.id.append(np.zeros(len(F), int)); s.names.append(k)
    def pic(s, k): return s.own.get(k) or super().pic(k)
    def bump(s, k): return None if k in s.own else super().bump(k)


from safety import GAP, GONE, NOT_LENT, ill, look_over, low, missing   # what keeps an outfit out, what is only a warning, and who is never borrowed from
SKINTEX = re.compile(r'(female|male)(body|hands|feet)|\\actors\\character\\'); BLUE = 'TM_BlueShader'   # the light over a blue face. Others here glow too, in other colors
def flesh(q): return bool(q.get('skin') or q['kind'] == 5 or (q['tex'] and q['tex'][0] and SKINTEX.search(q['tex'][0])))
def washed(c, fill): a = fill[3]; return c * (1 - a) + np.array(fill[:3]) / 255 * a
def at(im, UV): h, w = im.shape[:2]; u = np.nan_to_num(UV) % 1; return im[np.minimum((u[:, 1] * h).astype(int), h - 1), np.minimum((u[:, 0] * w).astype(int), w - 1)]
def spots(im, q, m):
    "The middling colour of a mesh where m says so, looked up inside its triangles and not only at the corners."
    F = q['F'][m[q['F']].all(1)]; F = F if len(F) else q['F'][m[q['F']].any(1)]
    return np.median(np.concatenate([at(im, np.einsum('k,nkj->nj', w, q['UV'][F])) for w in np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)]) / [[3], [6], [6], [6]]])[:, :3], 0) if len(F) else None
def lab(c):
    c = np.asarray(c, float); c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92); x = c @ np.array([[.4124, .2126, .0193], [.3576, .7152, .1192], [.1805, .0722, .9505]]) / np.array([.9505, 1, 1.089]); f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116); return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
@functools.cache
def our_pieces(): import house_people as HP, annex; annex.props(); return HP   # and what the later rooms' people wear
def hue(c): import colorsys; h, l, q = colorsys.rgb_to_hls(*[float(x) for x in c]); return round(h * 360), round(l, 2), round(q, 2)


class Look:
    move, kin = None, {}
    def __init__(s, p):
        s.p = p; s.P, s.true = W.house(); sk = next((p.read(k) for k in ST.SKEL if p.find(k)), None); s.kin = {}; s.skel = PC.bones(sk, s.kin) if sk else {}; s.said = set(); s.move = None
        if not sk: print('!! no female skeleton found: shapes may stand a little off')
    def say(s, t):
        if t not in s.said: s.said.add(t); print('  ', t)
    @functools.lru_cache(400)
    def image(s, name, size=1024):
        b = s.p.read(name) if name else None
        if not b: s.say(f'no picture: {name}'); return None
        try: im = PC.picture(b)
        except Exception as e: s.say(f'cannot read {name}: {e}'); return None
        im.thumbnail((size, size)); return np.asarray(im, np.float32) / 255
    # ------------------------------------------------ who
    def person(s, face):
        if face == 'true': k = next((k for k, (F, *_ ) in s.p.table('RACE').items() if PC.text(F, 'EDID') == s.true['race']), None); return dict(id=None, race=k, F=None, low=None, tint=None, weight=.5)
        for k, (F, low, by, f) in s.p.table('NPC_').items():
            if PC.text(F, 'EDID') == face: return s.npc(k)
    def npc(s, k):
        F, low, by, f = s.p.table('NPC_')[k]; q = F.get('QNAM'); w = F.get('NAM7'); return dict(id=f, race=s.p.race_of(F, low), F=F, low=low, tint=struct.unpack('<3f', q[0][:12]) if q and len(q[0]) >= 12 else None, weight=struct.unpack('<f', w[0])[0] / 100 if w else .5)
    # ------------------------------------------------ pieces of her
    def mesh(s, model, weight):
        "A worn mesh at her weight: between the thin one and the full one where there are two."
        m = W.mesh(s.p, model)
        if not m: s.say(f'!! no shape: {model}'); return []
        A = PC.shapes(s.p.read(m), s.skel, s.move); o = re.sub(r'_1\.nif$', '_0.nif', m)
        if o != m and s.p.find(o):
            B = PC.shapes(s.p.read(o), s.skel, s.move)
            if [len(a['V']) for a in A] == [len(b['V']) for b in B]: [a.update({k: a[k] * weight + b[k] * (1 - weight) for k in 'VR'}) for a, b in zip(A, B)]
        return [a for a in A if not a['hidden'] and len(a['F'])]
    def txst(s, form, low): r = s.p.table('TXST').get(PC.key(PC.link(struct.unpack('<I', form)[0], low))); return None if not r else ('textures\\' + PC.text(r[0], 'TX00').lower()).replace('textures\\textures\\', 'textures\\')
    def armour(s, a, who):
        out = []
        for x in s.p.fits(a, who['race']): out += [dict(q, slot=x['slots']) for q in s.p.repaint(s.mesh(x['hers'], who['weight']), x)]
        return out
    def bare(s, who, cover):
        "Body, hands and feet wherever nothing covers them, as her race has them."
        r = s.p.table('RACE').get(who['race']); w = None
        for F, low in ((who['F'], who['low']), (r[0], r[1]) if r else (None, None)):
            if F and 'WNAM' in F and not w: k = PC.key(PC.link(struct.unpack('<I', F['WNAM'][0])[0], low)); w = s.p.armor(*k)
        if not w: s.say('!! her race has no skin of its own'); return []
        return [dict(q, slot=x['slots'], skin=True) for x in s.p.fits(w, who['race']) if not cover & set(x['slots']) & {32, 33, 37} for q in s.mesh(x['hers'], who['weight'])]
    def head(s, who):
        if who['id']:
            m, i = who['id']; q = f'meshes\\actors\\character\\facegendata\\facegeom\\{m.lower()}\\{i:08x}.nif'; b = s.p.read(q)
            if not b: s.say(f'!! no face file for {m} {i:06X}: she would have a dark face'); return []
            tint = s.image(f'textures\\actors\\character\\facegendata\\facetint\\{m.lower()}\\{i:08x}.dds'); return [dict(h, head=True, over=tint if h['kind'] == 4 else None) for h in PC.shapes(b, s.skel)]
        out = []
        for k, (F, low, by, f) in s.p.table('HDPT').items():
            if PC.text(F, 'EDID') in s.true['parts'] and 'MODL' in F:
                m = 'meshes\\' + PC.text(F, 'MODL').lower(); b = s.p.read(m); t = s.txst(F['TNAM'][0], low) if 'TNAM' in F else None
                if b: out += [dict(h, head=True, tex=[t] + h['tex'][1:] if t else h['tex']) for h in PC.shapes(b, s.skel)]
        return out
    def colour(s, q, p):
        "Its picture as the game would tint it, without light. RGBA, 0 to 1."
        im = s.image(q['tex'][0]) if q['tex'] and q['tex'][0] else None; im = np.full((8, 8, 4), (.5, .5, .5, 1.), np.float32) if im is None else im.copy()
        if q['kind'] == 5 and p and p['tint'] is not None and not q.get('head'): im[..., :3] = soft(im[..., :3], np.array(p['tint']))
        elif q.get('over') is not None: t = np.asarray(Image.fromarray((q['over'][..., :3] * 255).astype(np.uint8)).resize(im.shape[1::-1]), np.float32) / 255; im[..., :3] = soft(im[..., :3], t)
        elif q['kind'] == 6 and q['tint']: im[..., :3] *= np.array(q['tint'])
        return im
    # ------------------------------------------------ all of her
    def dressed(s, who, face, outfit=None):
        "-> (shapes, the person, slots covered, what was worn)"
        p = s.person(face); own = [W.vanilla(s.p, x) for x in s.P[who]['wear']]; worn = [W.look_up(s.p, q)[0] for q in outfit['pieces']] if outfit else []
        if not p or not all(worn): return None
        cover = {k for a in worn for k in a['slots']}; keep = [a for a in own if a and not cover & set(a['slots'])]; worn = worn + keep; cover = {k for a in worn for k in a['slots']}
        S = [dict(q, piece=a['name'] or a['edid']) for a in worn for q in s.armour(a, p)]; return S + [dict(q, piece='skin') for q in s.bare(p, cover)] + [dict(q, piece='head') for q in s.head(p)], p, cover, worn
    def scene(s, who, S, p, extra=True):
        "Cloth and heads. Skin below the neck never gets into a picture."
        S = [q for q in S if q.get('head') or not flesh(q)]; assert not any(q.get('skin') for q in S)
        if not S: return None
        sc = Scene(); blue = json.load(open(W.HOUSE, encoding='utf-8'))['blue'] if s.P[who].get('glow') == BLUE and p else None
        for q in S:
            im = s.colour(q, p)
            if blue and q.get('head'): im = np.dstack([washed(im[..., :3], blue['fill']), im[..., 3]])
            thin = False
            if q['alpha']:
                if q['alpha'][0] & 0x200: im[..., 3] = (im[..., 3] > q['alpha'][1] / 255 * .98)
                thin = True
            else: im[..., 3] = 1
            sc.put(q['V'], q['N'], q['UV'], q['F'], im.astype(np.float32), thin)
        if extra:
            HP = our_pieces()
            for n in s.P[who]['head'] + s.P[who]['more'] + ([s.P[who]['crown']] if 'crown' in s.P[who] else []):
                b = HP.WORN['worn_' + n]; at = s.skel.get(b); sc.add(f'build/meshes/tallowmound/tm_worn_{n}.nif', at[:3, 3] if at is not None else HP.BONE[b], R=at[:3, :3] if at is not None else None)
        sc.light((70, 110, 128), (1, .74, .46), 520, .95); sc.light((-90, 90, 150), (.5, .6, .8), 420, .4); sc.light((-40, -110, 150), (1, .78, .55), 420, .6); sc.light((60, -90, 60), (.6, .6, .7), 420, .3); sc.bake(); return sc


def view(sc, turn, at, wide, w, h): r = math.radians(turn); e = np.array([400 * math.sin(r), 400 * math.cos(r), 8.]); return sc.view(np.array(at) + e, at, 30, w * 2, h * 2, ortho=wide, exposure=.75).resize((w, h), Image.LANCZOS)
def label(im, t): d = ImageDraw.Draw(im); d.rectangle((0, 0, im.width, 15), fill=(0, 0, 0)); d.text((4, 2), t, fill=(255, 235, 190)); return im


# ---------------------------------------------------------------- how she stands, walks and sits
LEG = lambda k: (f'NPC {k} Thigh [{k}Thg]', f'NPC {k} Calf [{k}Clf]')
POSES = {'standing': None, 'walking': ((30, 10), (-20, 25)), 'walking, the other foot first': ((-20, 25), (30, 10)), 'sitting': ((85, 90), (85, 90))}   # left and right: how far the thigh is forward, and how far the knee is bent, in degrees
def turn(deg, at):
    "Turned forward by so many degrees about a line through this point, from her left to her right."
    a = math.radians(deg); M_ = np.eye(4); M_[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]; M_[:3, 3] = at - M_[:3, :3] @ at; return M_
class Pose:
    """Her legs somewhere else, everything above the hip as it was. The bones of her legs move as in life, and what hangs on them with them. A skirt with bones of its own is moved by the game's animations or by cloth physics,
    and neither can be seen from here. So such a bone goes where the leg it lies on takes it: in front of a leg that comes forward, behind one that goes back, and on both when she sits. Where the leg goes away from it, it hangs."""
    def __init__(s, skel, kin, legs):
        s.at = {}; s.leg = {}; s.free = set()
        for k, (hip, knee) in zip('LR', legs):
            t, c = (skel[b][:3, 3] for b in LEG(k)); a = turn(hip, t); b = a @ turn(-knee, c); s.leg[k] = t, c, a, b, hip
            for n, up in kin.items():
                if LEG(k)[0] in up: s.at[n] = b if LEG(k)[1] in up else a
    def __call__(s, name, G, known):
        if name in s.at: return s.at[name] @ G
        p = G[:3, 3]
        if known and not name.lower().startswith('skirt') or name[:4] in ('NPC ', 'CME ') or p[2] > s.leg['L'][0][2] + 4: return G   # what is hers, or above the hip, stays where it is
        s.free.add(name); (tl, *_), (tr, *_) = s.leg['L'], s.leg['R']; x = np.clip((p[0] - tl[0]) / (tr[0] - tl[0]), 0, 1); x = x * x * (3 - 2 * x); D = np.zeros((4, 4))
        for k, w in (('L', 1 - x), ('R', x)):
            t, c, a, b, hip = s.leg[k]; low = np.clip((t[2] + 4 - p[2]) / 8, 0, 1); front = p[1] > t[1] + (c[1] - t[1]) * np.clip((t[2] - p[2]) / (t[2] - c[2]), 0, 1); M_ = (b if p[2] < c[2] else a) if hip > 60 or front == (hip > 0) else np.eye(4); D += w * (M_ * low + np.eye(4) * (1 - low))
        return D @ G
@contextlib.contextmanager
def posed(L, how):
    "Everything this Look reads in here has her legs like that."
    L.move = Pose(L.skel, L.kin, POSES[how]) if POSES[how] else None
    try: yield L.move
    finally: L.move = None
def can_move(L): return all(b in L.skel for k in 'LR' for b in LEG(k))
stood = lambda q: q['V'] if q.get('R') is None else q['R']   # where each corner is while she stands: what belongs to the thigh belongs to it also when she sits


def gaps(S):
    """Where a mesh stops, another has to begin: the open edge of the head at the neck, of the hands at the wrists, of the feet at
    the ankles. -> [(place, how far the nearest other surface is, whether something covers it)]"""
    out = []; E = lambda q: PC.edges(stood(q), q['F'], q['V']); E0 = lambda q: PC.edges(stood(q), q['F'])
    for place, part, test in (('neck', [q for q in S if q.get('head') and q['kind'] in (4, 5)], lambda c, r: c[2] < 114.5), ('wrists', [q for q in S if q['piece'] == 'skin' and 33 in q['slot']], lambda c, r: abs(c[0]) > 15), ('ankles', [q for q in S if q['piece'] == 'skin' and 37 in q['slot']], lambda c, r: c[2] > 6)):
        rest = [q for q in S if not any(q is x for x in part) and not (place == 'neck' and q.get('head'))]
        if not part or not rest: continue
        A = np.concatenate([q['V'][q['F']].reshape(-1, 3, 3) for q in rest])
        import meshlib as M; sc = M.make_scene(A)
        for q in part:
            R = [(r0, r) for r0, r in zip(E0(q), E(q)) if len(r) >= 8 and test(r0.mean(0), r0)]
            if place != 'neck': R = [max(k, key=lambda r: r[0][:, 2].mean()) for k in ([r for r in R if w * r[0][:, 0].mean() > 0] for w in (1, -1)) if k]   # the topmost edge of each hand and foot
            for r0, r in R:
                c = r.mean(0)
                O = np.array([v for q2 in rest for r2 in E(q2) for v in r2]); d = np.min(np.linalg.norm(r[:, None] - O[None], axis=2), 1) if len(O) else np.full(len(r), 99.); v = r - c
                if place != 'wrists': n_ = np.array([0, 0, 1.]) if np.allclose(r, r0) else np.linalg.svd(v)[2][2]; v = v - (v @ n_)[:, None] * n_   # outward from the leg, however it stands
                v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6)
                hit = np.asarray(sc.run((r + v * .02).astype(np.float32), v.astype(np.float32), query='DISTANCE', dists=np.full(len(r), 60, np.float32))) < 59; open_ = (d > .35) & ~hit; out.append((place + (' right' if c[0] > 3 else ' left' if c[0] < -3 else ''), round(float(d.max()), 2), round(float(hit.mean()), 2), round(float(open_.mean()), 2)))
    return out
def verdict(g): return [f'{p}: ' + ('closed' if o < GAP else f'OPEN for {o:.0%} of the way round') + f' (edges up to {d} apart, {h:.0%} under cloth)' for p, d, h, o in g]


# ---------------------------------------------------------------- fit
TRUNK = (45., 98., 15.)   # from the middle of the thigh to below the collarbone, without the arms
def rays(sc, P, D, far): return np.asarray(sc.run(P.astype(np.float32), D.astype(np.float32), query='DISTANCE', dists=np.ones(len(P), np.float32) * np.float32(far)))
def thick(L, q, p, still=False):
    T = (stood(q) if still else q['V'])[q['F']]
    if q['alpha']: a = at(L.colour(q, p), q['UV'][q['F']].mean(1))[:, 3]; T = T[a > (.7 if q['alpha'][0] & 1 else q['alpha'][1] / 255 * .98)]
    return T
def covering(L, S, p, still=False):
    "The triangles that really hide what is under them: nothing see-through. still: where they are while she stands."
    out = [thick(L, q, p, still) for q in S if not flesh(q) and not q.get('head')]; out = [t for t in out if len(t)]; return np.concatenate(out) if out else np.zeros((0, 3, 3))
def fit(L, S, p):
    """How she and the outfit agree. Skin is looked at one small triangle at a time: from it straight out, is there cloth? And if
    not, is there cloth just behind it, so that it has come through?"""
    C, C0 = covering(L, S, p), covering(L, S, p, True); own = [q for q in S if flesh(q) and not q.get('head')]; T, T0 = (np.concatenate([f(q)[q['F']] for q in own]) if own else np.zeros((0, 3, 3)) for f in (lambda q: q['V'], stood)); up = np.concatenate([q['N'][q['F']].mean(1) for q in own]) if own else T[:, 0]; r = dict(cloth=len(C), shown=0., through=0.)
    size = lambda t: np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; inn = lambda t: (lambda c: (c[:, 2] > TRUNK[0]) & (c[:, 2] < TRUNK[1]) & (abs(c[:, 0]) < TRUNK[2]))(t.mean(1))
    if not len(C): r['shown'] = 1.; return r
    if len(T):
        a = size(T); T, T0, up, a = T[a > 1e-4], T0[a > 1e-4], up[a > 1e-4], a[a > 1e-4]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True); n *= np.where((n * up).sum(1, keepdims=True) < 0, -1, 1); c = T.mean(1); sc = M.make_scene(C); far = np.where(T0.mean(1)[:, 2] < 72, 45., 18.).astype(np.float32)   # a wide skirt stands far off her legs and covers them all the same
        out = (rays(sc, c + n * .01, n, far) < far - .01) | (rays(M.make_scene(T), c + n * .05, n, far) < far - .01);   # under cloth, or turned to another part of herself, as one knee is to the other
        back = rays(sc, c - n * .01, -n, 1.5) < 1.49; t = inn(T0)
        about = max(a[t].sum(), size(C[inn(C0)]).sum() * .5)   # many outfits have no body under the cloth: then the cloth says how big she is
        r['shown'] = float(a[t & ~out & ~back].sum() / max(about, 1e-6)); r['through'] = float(a[~out & back].sum() / a.sum())
    return r
def lying(L, who, C):
    """Our own pieces on this outfit, the head's left out: how much of each is inside the cloth and how deep, and how far off the
    cloth its nearest part is. Looked at along lines from the middle of her outward."""
    HP = our_pieces()
    if not len(C): return []
    sc = M.make_scene(C); out = []
    for n in L.P[who]['head'] + L.P[who]['more'] + [n for n in [L.P[who].get('glows')] if n] + L.P[who].get('daily', []):
        b = HP.WORN['worn_' + n]
        if b == HP.HEAD: continue
        m = L.skel.get(b); m = L.move(b, m, True) if m is not None and L.move else m; V = np.concatenate([q['V'] for q in PC.shapes(open(f'build/meshes/tallowmound/tm_worn_{n}.nif', 'rb').read())]); V = V @ m[:3, :3].T + m[:3, 3] if m is not None else V + np.array(HP.BONE[b]); V = V[:: max(1, len(V) // 1500)]
        D = V - (0, -3, 0); D[:, 2] = 0; D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-6); o = rays(sc, V, D, 12.); i = rays(sc, V, -D, 12.); under = o < 11.9; off = i[~under & (i < 11.9)]
        out.append((n, round(float(under.mean()), 2), round(float(np.percentile(o[under], 90)), 1) if under.any() else 0., round(float(off.min()), 1) if len(off) else None))
    return out
def crowned(L, who, S, p):
    """What she has on her head, against her hair and against her clothes, a hood above all: (piece, what lies over it, how much of the piece is under that, how deep, how far off it the rest begins). Looked at from the middle of her head
    outward. A knot of hair should hold a needle, and horns and fins should come through: then a part is under and most is out. All of it under is swallowed, none of it near is floating."""
    HP = our_pieces(); face = [q['V'] for q in S if q.get('head') and q['kind'] == 4] or [q['V'] for q in S if q.get('head')]; out = []
    if not face: return out
    f = np.concatenate(face); mid = (f.min(0) + f.max(0)) / 2; mid[2] = f[:, 2].max() - 6
    over = dict(hair=[thick(L, q, p) for q in S if q.get('head') and q['kind'] != 4 and not flesh(q) and q['V'][:, 2].max() > mid[2] + 2 and np.ptp(q['V'][:, 0]) > 8], clothes=[covering(L, S, p)]); over = {k: np.concatenate(v) for k, v in over.items() if v}
    for n in L.P[who]['head'] + L.P[who]['more'] + L.P[who].get('daily', []):
        b = HP.WORN['worn_' + n]
        if b != HP.HEAD: continue
        m = L.skel.get(b); V = np.concatenate([q['V'] for q in PC.shapes(open(f'build/meshes/tallowmound/tm_worn_{n}.nif', 'rb').read())]); V = V @ m[:3, :3].T + m[:3, 3] if m is not None else V + np.array(HP.BONE[b]); V = V[:: max(1, len(V) // 1500)]; D = V - mid; D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-6)
        for what, T in over.items():
            if not len(T) or what == 'clothes' and T[..., 2].max() < V[:, 2].min(): continue   # they end below it
            sc = M.make_scene(T); a = rays(sc, V, D, 12.); i = rays(sc, V, -D, 40.); under = a < 11.9; off = i[~under & (i < 39.9)]; out.append((n, what, round(float(under.mean()), 2), round(float(np.percentile(a[under], 90)), 1) if under.any() else 0., round(float(off.min()), 1) if len(off) else None))
    return out
def mild(R): return [low(how, w) for how, _, _, warn in R for w in warn]   # and what is only worth a look
WHEN = {'standing': 'when she stands', 'sitting': 'when she sits'}
def tell_him(R, moves=True):
    "The warnings as one says them to him: whole sentences without a name and without a word about what she wears on her."
    say = {}
    for how, _, _, warn in R:
        for w in warn:
            w = w.partition(': ')[0]
            for x in ('wrist', 'ankle'): w = w.replace(f'the {x}s right and the {x}s left', f'both {x}s').replace(f'the {x}s left and the {x}s right', f'both {x}s').replace(f'the {x}s right', f'the right {x}').replace(f'the {x}s left', f'the left {x}')
            t = 'skin comes through the cloth in places' if w.startswith('SKIN') else 'a' + w[1:].replace('GAP', 'gap') if w.startswith('A GAP') else 'something small of hers sinks into the cloth' if w.startswith('INSIDE') else 'what she wears on her head is mostly covered' if w.startswith('COVERED') else 'one may see into nothing under the cloth'
            q = say.setdefault(t, []); when = WHEN.get(how, 'when she walks'); when in q or q.append(when)
    out = [t + (' ' + ' and '.join(q) if len(q) < 3 and not t.startswith('what she') else '') for t, q in say.items()]; return out + ([] if moves else ['only standing could be measured'])
def outfits(L, who, face=None, write=False):
    """Every outfit of hers, measured. write: and what came out goes into data/wardrobe.json. "measured" is true when it has been looked at and nothing keeps it out on at least one of her faces;
    the faces on which something does stand in "unfit", and why in "misfit". What is only a warning stands in "warn", face by face, and she wears it all the same: he looks at it in the headset. -> how many are out"""
    W_ = W.load(); bad = 0; moves = can_move(L)
    if not moves: L.say('!! her skeleton is not there or has other bones than expected: only standing can be measured')
    for o in [None] + W_.get(who, []):
        nm = o['name'] if o else 'her own'; every = sorted({*o['faces'], *o.get('unfit', [])}) if o else [0]; good = []; why = {}; warn = {}; out = False
        for f in [face] if face is not None else every if write else every[:1]:
            R = look_over(L, who, L.P[who]['faces'][f], o)
            if not R: print(f'{who}, {nm}: not all there'); out = True; break
            all_ = ill(R); soft_ = mild(R); say = tell_him(R, moves); bad += bool(all_); print(f'{who}, {nm}, face {f}: ' + ('OUT. ' + '; '.join(all_) if all_ else 'WORN WITH A WARNING. ' + '; '.join(soft_ + ['only standing could be measured'] * (not moves)) if say else 'fits') + '.'); good += [f] * (not all_); why.update({f: all_} if all_ else {}); warn.update({str(f): '; '.join(say)} if say and not all_ else {})
            for how, m, wrong, ww in R: print(f'   {how}: ' + (', '.join(wrong + ww) or 'fits') + f'. Bare between thigh and collarbone {m["fit"]["shown"]:.0%}, through the cloth {m["fit"]["through"]:.1%}; ' + '; '.join(verdict(m['gaps']) or ['no edges to measure']))
            for i, (n, *_) in enumerate(R[0][1]['ours']):
                Q = [(how, *m['ours'][i][1:]) for how, m, *_ in R]; w = max(Q, key=lambda q: (q[1], q[3] is None, q[3] or 0)); how, into, deep, off = w; print(f'   our {n}: {into:.0%} of it inside the cloth, up to {deep}; the rest ' + (f'{off} off it at the nearest' if off is not None else 'touches nothing') + (f' ({how}, the worst of the three)' if len(Q) > 1 else '') + ('   <- "nudge" in data/house.json moves it' if into > .5 or off is None or off > 3 else ''))
            for n, what, into, deep, off in R[0][1]['crown']: print(f'   our {n} and her {what}: {into:.0%} of it under, up to {deep}' + ('' if off is None or what == 'clothes' else f'; the rest from {off} off it') + ('   <- swallowed: look at it' if into > .7 else '   <- it touches nothing' if not into and (off is None or off > 2) and what == 'hair' else ''))
            if R[0][1]['lost']: print('   bones that are not in the skeleton:', R[0][1]['lost'][:8])
            if any(m['hangs'] for _, m, *_ in R): print('   its skirt has bones of its own, which the game or its cloth physics moves. Measured as if it went where her legs push it; how it really falls only the headset can show')
        if not o or out or not write or face is not None: continue
        new = {k: v for k, v in o.items() if k not in ('unfit', 'misfit', 'seen', 'warn')}; lost = sorted(why); warn.update({k: t for k, t in o.get('warn', {}).items() if int(k) > 2})   # those from 3 on belong to faces made on this PC: tools/faces.py looks at them
        if good: new.update(faces=good, **(dict(unfit=lost) if lost else {}), **(dict(measured=True, seen={str(f): L.P[who]['faces'][f] for f in every}) if 'measured' in o else {}))
        else: new.update(measured=False)
        if lost: new['misfit'] = '; '.join(why[lost[0]])
        if warn: new['warn'] = warn
        if new != o: o.clear(); o.update(new); print(f'   -> data/wardrobe.json: ' + (f'measured, for her faces {good}' + (', with a warning' if warn else '') if good else 'out, so she wears her own'))
    if write and face is None: W.save(W_)
    return bad
# ---------------------------------------------------------------- skin
def skin(L, who, face=None):
    "Colours as they are before any light. 5 apart is hard to see, 10 is plain to see."
    bad = 0; H = json.load(open(W.HOUSE, encoding='utf-8')); own = L.P[who]
    for f in [face] if face is not None else range(len(own['faces'])):
        r = L.dressed(who, own['faces'][f]); 
        if not r: print(f'{who} {f}: not there'); continue
        S, p, cover, worn = r; hd = [q for q in S if q.get('head') and q['kind'] == 4] or [q for q in S if q.get('head')][:1]
        if not hd: print(f'{who} {f}: NO FACE FILE, she would have a dark face'); bad += 1; continue
        q = hd[0]; col = lambda q, m: spots(L.colour(q, p), q, m); z = q['V'][:, 2]; fc = col(q, (q['V'][:, 1] > np.percentile(q['V'][:, 1], 60)) & (z > np.percentile(z, 25)) & (z < np.percentile(z, 75))); neck = col(q, z < z.min() + 2.5); line = [f'face hue {hue(fc)[0]}, light {hue(fc)[1]}, strength {hue(fc)[2]}']; far = 0
        for place, m_ in (('neck', lambda V: (V[:, 2] > z.min() - 3) & (abs(V[:, 0]) < 6)), ('hands', lambda V: abs(V[:, 0]) > 22)):
            B = [(k, m_(k['V'])) for k in S if flesh(k) and not k.get('head')]; B = [c for c in (col(k, m) for k, m in B if m.any()) if c is not None]
            if B: d = float(np.linalg.norm(lab(np.mean(B, 0)) - lab(neck if place == 'neck' else fc))); line.append(f'{place} {d:.0f} from it'); far = max(far, d)
            else: line.append(f'{place} covered')
            if B and own.get('glow') == BLUE and place == 'hands': b = np.mean(B, 0); t = np.array(H['skin']['colour']) / 255; v = t - b; a = float(np.clip(((fc - b) @ v) / max(v @ v, 1e-6), 0, .7)); line.append(f'"much" that brings hands to the face: {a:.2f}')
        if own.get('glow') == BLUE: h = hue(washed(fc, H['blue']['fill'])); blue = 185 <= h[0] <= 255 and h[2] >= .12; line.append(f'with her glow hue {h[0]}, strength {h[2]}: ' + ('BLUE' if blue else 'NOT BLUE')); bad += not blue
        if far > 12: line.append('SKIN OF TWO COLOURS'); bad += 1
        print(f'{who} {f} ({own["faces"][f]}): ' + '; '.join(line))
    return bad
# ---------------------------------------------------------------- pictures
def sheet(rows, f, w): im = Image.new('RGB', (w, sum(r.height for r in rows))); [im.paste(r, (0, sum(q.height for q in rows[:i]))) for i, r in enumerate(rows)]; os.makedirs(OUT, exist_ok=True); im.save(f'{OUT}/{f}.png'); print(f'   -> {OUT}/{f}.png')
def pieces(L, who):
    "Each outfit by itself, with nobody in it."
    rows = []
    for o in [None] + W.load().get(who, []):
        nm = o['name'] if o else 'her own'; r = L.dressed(who, L.P[who]['faces'][o['faces'][0] if o else 0], o)
        if not r: print(f'{who}, {nm}: not all there'); continue
        S = [q for q in r[0] if not q.get('head') and not flesh(q)]
        if not S: print(f'{who}, {nm}: nothing but skin in it'); continue
        sc = L.scene(who, S, None, extra=False); im = Image.new('RGB', (3 * 360, 520)); [im.paste(label(view(sc, t, (0, 0, 66), 100, 360, 520), f'{who}: {nm} ({t})'), (i * 360, 0)) for i, t in enumerate((-20, 80, 180))]; rows.append(im)
    if rows: sheet(rows, f'pieces-{who}', 1080)
def collar(L, who, p):
    out = []
    for x in L.P[who]['wear']:
        a = W.vanilla(L.p, x)
        if a and 32 in a['slots']: out += [dict(q, piece='collar') for q in L.armour(a, p) if not flesh(q)]
    return out
def one_head(L, who, p, name, w=300, h=340, extra=True):
    S = [dict(q, piece='head', slot=[]) for q in L.head(p)]; im = Image.new('RGB', (w * 2, h))
    if S: sc = L.scene(who, S + collar(L, who, p), p, extra=extra); im.paste(view(sc, 0, (0, 0, 121), 32, w, h), (0, 0)); im.paste(view(sc, -38, (0, 0, 121), 32, w, h), (w, 0))
    return label(im, name)
def faces(L, who): skin(L, who); T = [one_head(L, who, L.person(f), f'{who} {i}: {f}', 380, 430) for i, f in enumerate(L.P[who]['faces']) if L.person(f)]; sheet(T, f'faces-{who}', 760) if T else None
def pool(L, race):
    "Nameless women of that kind with a face file of their own, out of the base game."
    out = []
    for k, (F, low, by, f) in sorted(L.p.table('NPC_').items()):
        if f[0] not in PC.BASE or 'ACBS' not in F: continue
        fl, = struct.unpack_from('<I', F['ACBS'][0]); tf = struct.unpack_from('<H', F['ACBS'][0], 18)[0] if len(F['ACBS'][0]) >= 20 else 0
        if not fl & 1 or fl & 0x20 or (tf & 1 and 'TPLT' in F) or L.p.race_name(L.p.race_of(F, low)) != race: continue
        if re.search(NOT_LENT, PC.text(F, 'EDID'), re.I) or not L.p.find(f'meshes\\actors\\character\\facegendata\\facegeom\\{f[0].lower()}\\{f[1]:08x}.nif'): continue
        out.append((PC.text(F, 'EDID'), k))
    return out
def candidates(L, who, race=None, page=1, each=24):
    race = race or L.p.race_name(L.person(L.P[who]['faces'][0])['race']); A = pool(L, race); taken = {f for n, q in L.P.items() for f in q['faces']}; print(f'{len(A)} candidates of {race}, page {page} of {-(-len(A) // each)}'); T = [one_head(L, who, L.npc(k), e + (' (taken)' if e in taken else ''), 200, 230, extra=False) for e, k in A[(page - 1) * each:page * each]]
    if not T: return
    im = Image.new('RGB', (1600, 230 * -(-len(T) // 4))); [im.paste(q, (i % 4 * 400, i // 4 * 230)) for i, q in enumerate(T)]; os.makedirs(OUT, exist_ok=True); f = f'{OUT}/candidates-{who}-{race}-{page}.png'; im.save(f); print('->', f)


# ---------------------------------------------------------------- which of its colours
ROLES = [(r'dress|robes?|gown|apron|vestment', {32}, r''), (r'boots?|shoes?', {37}, r''), (r'gloves?', {33}, r''), (r'bracers?|wraps?', {33, 34}, r''), (r'hats?|hood', {30, 31, 41, 42}, r''), (r'capes?|cloaks?', {40, 46, 47}, r'cape|cloak|mantle'), (r'collar|necklace|choker', {35, 45}, r'collar|choker|ruff|necklace')]
PHYSICS = re.compile(r'\b(hdt|smp|physics)\b'); MENS = re.compile(r'\b(male|mens?|man)\b'); SPARE = 6.   # how much farther her second colour counts than her first
def role(item): w = W.plain(item) or 'dress'; return next((r for r in ROLES if re.search(rf'\b({r[0]})\b', w)), None)
def plays(a, r): return 32 in a['slots'] if r is ROLES[0] else 32 not in a['slots'] and bool(set(a['slots']) & r[1] or (r[2] and re.search(r[2], W.plain(a['name']))))
def dangles(L, a, p): return bool(PHYSICS.search(W.plain(a['name']))) or any(b'HDT Skinned Mesh Physics' in (L.p.read(m) or b'') for x in L.p.fits(a, p['race']) for m in [W.mesh(L.p, x['hers'])] if m)
def average(L, a, p):
    """The average colour of a piece's cloth, red, green and blue out of 255: its picture, looked at where the mesh really uses it, each bit of cloth
    counted by how big it is on her. The empty corners of a picture don't count, and neither does skin."""
    c = np.zeros(3); n = 0.
    for q in L.armour(a, p):
        if flesh(q) or not (q['tex'] and q['tex'][0]): continue
        im = L.colour(q, p)
        if not L.p.find(q['tex'][0]): continue
        T = q['V'][q['F']]; s = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
        for w in np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)]) / [[3], [6], [6], [6]]:
            k = at(im, np.einsum('k,nkj->nj', w, q['UV'][q['F']])); a_ = s * (k[:, 3] > .3 if q['alpha'] else 1); c += (k[:, :3] * a_[:, None]).sum(0); n += a_.sum()
    return c / n * 255 if n else None
def far(c, own): return min(float(np.linalg.norm(lab(c / 255) - lab(np.array(o) / 255))) + SPARE * i for i, o in enumerate(own))
def tell(c): return '(' + ' '.join(f'{x:.0f}' for x in c) + ')'
def colours(L, who, write=False, physics=False, every=False):
    """For each of her outfits whose pieces come in several colours: how far each colour is from the colours of the house she belongs to, and which is
    nearest. 5 apart is hard to see, 10 is plain to see. Then the pieces that go with it: the same words in the name first, then the nearest colour."""
    C = json.load(open(W.HOUSE, encoding='utf-8'))['colours']; me = L.P[who]; bad = 0; F = [q for q in map(L.person, me['faces']) if q]; p = F[0] if F else None; did = False
    if not p: print(f'{who}: her face is not in the game'); return 1
    for w in W.load().get(who, []):
        if not w.get('look') or not (every or w.get('colour')): continue
        if w.get('choose') is False: did = True; print(f'{who}, {w["name"]}: its pieces are fixed by name, so there is no color to choose'); continue
        house = w.get('colour') or who; own = C.get(house); did = True; print(f'{who}, {w["name"]}. The colors to stay near: ' + (', '.join(tell(c) for c in own) if own else 'none written down'))
        if not own: continue
        if w.get('dyed_from'): print('   dyed on this PC already: nothing to choose'); continue
        H = [a for a in W.hints(L.p, w) if all(L.p.fits(a, q['race']) for q in F)]; safe = {m: W.loads(L.p, m) for m in {a['plugin'] for a in H}}; out = [f'{m} {r["why"]}' for m, r in sorted(safe.items()) if not r['ok']]; H = [a for a in H if safe[a['plugin']]['ok']]
        if W.short(L.p, w): out.append(f'needs {", ".join(W.short(L.p, w))} as well'); H = []
        if out: print('   !! not safe: ' + '; '.join(out))
        flat = [a for a in H if any(not W.mesh(L.p, x['hers']) for x in L.p.fits(a, p['race']))]
        if flat: print(f'   !! {len(flat)} of {len(H)} pieces have no shape: BodySlide has not built them yet. PC-FINISH.md, "Shapes": python tools/shapes.py plan')
        men = [a for a in H if MENS.search(W.plain(a['name']))]; H = [a for a in H if a not in men]; swing = [] if physics else [a for a in H if dangles(L, a, p)]; H = [a for a in H if a not in swing]
        for t, g in (("men's pieces", men), ('cloth physics', swing)):
            if g: print(f'   left out, {t}: ' + ', '.join(f'"{a["name"]}"' for a in g))
        want = [role(q['item']) for q in w['pieces']]; hat = any(r and r[1] & W.HEADGEAR for r in want); collar = any(r and 45 in r[1] for r in want); A = [(average(L, a, p), a) for a in H if plays(a, ROLES[0])]; A = [(far(c, own), c, a) for c, a in A if c is not None and (hat or not set(a['slots']) & W.HEADGEAR)]
        if not A: print('   !! no dress to choose from: ' + ('the mod is not there' if not H and not out and not swing else 'only ones with cloth physics. --physics lets them in' if swing else 'none that is safe, whole and hers') + '. She keeps her own'); bad += bool(out or swing); continue
        spare = lambda a: collar and not any(plays(b, ROLES[-1]) for b in H) and ('collar' not in W.plain(a['name']) or bool(re.search(r'\b(no|without)\b', W.plain(a['name']))))   # the collar may be part of the dress
        A.sort(key=lambda t: (spare(t[2]), round(t[0], 3), t[2]['name'], t[2]['id'])); best = A[0][2]
        for d, c, a in A: print(f'   {d:5.1f}  {tell(c):>14}  "{a["name"]}"  {a["plugin"]} {a["id"]}' + ('   <- nearest' if a is best else ''))
        tok = lambda a: set(W.plain(a['name']).split()); own_words = tok(best); got = []
        for q, r in zip(w['pieces'], want):
            if r is ROLES[0] or not r: a = best if r is ROLES[0] else None
            else:
                B = [(c, a) for a in H if a is not best and plays(a, r) for c in [average(L, a, p)] if c is not None]; near = lambda t: (-len(tok(t[1]) & own_words), float(np.linalg.norm(lab(t[0] / 255) - lab(A[0][1] / 255))), t[1]['name'], t[1]['id']); a = min(B, key=near)[1] if B else None
            if a and a not in got: got.append(a); print(f'   {q["item"] or "dress"}: "{a["name"]}"')
            else: print(f'   {q["item"]}: ' + ('part of the dress, or not in this mod' if r else 'nobody knows what that is') + '. That line goes out')
        got.sort(key=lambda a: a is not best)
        if w.get('dye'): print('   to be dyed in her colors afterwards: python tools/dye.py see')
        elif A[0][0] > 25: print(f'   !! even the nearest is {A[0][0]:.0f} from her colors. Give it "dye": true in data/wardrobe.json and dye it (tools/dye.py), or she keeps her own: python tools/wardrobe.py own {who} "why" --write'); bad += 1
        elif A[0][0] > 10: print(f'   the nearest is {A[0][0]:.0f} from her colors: plain to see next to the others of her house, but no fault. With "dye": true for it in data/wardrobe.json tools/dye.py can bring it closer')
        if write: print('   -> ' + ('written to data/wardrobe.json. Now: python tools/wardrobe.py fix --write' if W.choose(who, w['name'], [dict(plugin=a['plugin'], item=a['name'], id=a['id']) for a in got]) else 'that is what data/wardrobe.json says already'))
    own = C.get(me.get('of'))
    if me.get('or') and own:   # her own dress, out of the game itself: some mod may have given it another colour
        A = sorted(((far(c, own), i, x, c) for i, x in enumerate(me['wear'][:1] + me['or']) for a in [W.vanilla(L.p, x)] if a and L.p.fits(a, p['race']) for c in [average(L, a, p)] if c is not None), key=lambda t: t[:2]); now = next((t for t in A if t[1] == 0), None); did = True; print(f'{who}, her own dress:'); [print(f'   {d:5.1f}  {tell(c):>14}  {x}' + ('   <- hers' if not i else '')) for d, i, x, c in A]
        if now and now[0] > 25 and A[0][0] < now[0] - 5:
            print(f'   hers is the wrong color here; {A[0][2]} is nearer. ' + ('Written to data/house.json' if write and W.own_dress(who, A[0][2]) else 'With --write it takes its place in data/house.json')); bad += not write
        elif now: print('   the right color')
    if not did: print(f'{who}: nothing of hers comes in several colors')
    return bad


# ---------------------------------------------------------------- what she costs to draw
def cost(L, who):
    "Triangles and draw calls of all there is of her, in the dearest of her outfits. Numbers only. What shines over her whole skin is drawn a second time."
    HP = our_pieces(); q = L.P[who]; ours = q['head'] + q['more'] + ([q['crown']] if 'crown' in q else []) + q.get('thaw', [])[:1]; mine = [s for n in ours for s in PC.shapes(open(f'build/meshes/tallowmound/tm_worn_{n}.nif', 'rb').read())]; most = None
    for o in [None] + W.load().get(who, []):
        r = L.dressed(who, q['faces'][0], o)
        if not r: continue
        S = r[0] + mine; two = 2 if q.get('glow') or q.get('thaw') else 1; c = two * sum(len(k['F']) for k in S), two * len(S); print(f'{who}, {o["name"] if o else "her own"}: {c[0]:,} triangles, {c[1]} draw calls' + (', drawn twice for the light on her skin' if two == 2 else '')); most = max(most or c, c)
    if not most: print(f'{who}: not all there')
    return most
def bill(C, f='build/view.json'):
    "All of them together in the fullest views of the castle, and a follower who costs as much as the middle one of them."
    V = json.load(open(f)) if os.path.exists(f) else []; C = [c for c in C if c]
    if not C: return 1
    print(f'One person: {sorted(c[0] for c in C)[len(C) // 2]:,} triangles and {sorted(c[1] for c in C)[len(C) // 2]} draw calls in the middle, {max(c[0] for c in C):,} and {max(c[1] for c in C)} at most. The checks reckon with 30,000 and 10')
    if not V or 'by_people' not in V[0]: print(f'!! {f} is missing or old: run ./build.sh check full first, then this again. If it says so after that too, leave it, and say that it could not be counted'); return 1
    S = [sorted((c[j] for c in C), reverse=True) for j in (0, 1)]; T, D = (max(q[j] + sum(S[j][:int(n)]) + S[j][len(C) // 2] for v in V for n, q in v['by_people'].items()) for j in (0, 1))
    print(f'The fullest view with all of them and a follower: {T:,} triangles and {D} draw calls. ' + ('Inside the limits of 1,000,000 and 500' if T <= 1e6 and D <= 500 else 'OVER the limits of 1,000,000 and 500')); return int(T > 1e6 or D > 500)


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('what', choices=['fit', 'skin', 'pieces', 'cost', 'faces', 'candidates', 'colours', 'colors']); a.add_argument('who', nargs='*'); a.add_argument('--race'); a.add_argument('--page', type=int, default=1); a.add_argument('--face', type=int); a.add_argument('--write', action='store_true'); a.add_argument('--physics', action='store_true'); a.add_argument('--mo2'); a.add_argument('--profile'); a = a.parse_args(argv); a.what = a.what.replace('colors', 'colours')
    try: L = Look(PC.Pc(PC.T.find_mo2(a.mo2), a.profile))
    except PC.T.Stop as e: print(e); return 1
    who = a.who or [n for n in W.dressed(L.P) if a.what != 'colours' or any(w.get('colour') for w in W.load().get(n, []))]; bad = 0; wrong = [w for w in who if w not in L.P]
    if wrong: print(f'Nobody called {wrong}. There are: {", ".join(L.P)}'); return 1
    if a.what == 'cost': return 2 * bill([cost(L, w) for w in who])
    if a.what == 'fit' and a.write and a.face is not None: print('--write measures all her faces: leave --face out'); return 1
    global one, alone
    def one(w):  # each person's lines together, whoever is ready first
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()) as o: b = alone(w)
        return b, o.getvalue()
    def alone(w):
        if a.what == 'fit': return outfits(L, w, a.face, a.write)
        if a.what == 'skin': return skin(L, w, a.face)
        if a.what == 'colours': return colours(L, w, a.write, a.physics, bool(a.who))
        {'faces': faces, 'pieces': pieces}[a.what](L, w) if a.what != 'candidates' else candidates(L, w, a.race, a.page); return 0
    import multiprocessing as mp
    if len(who) > 1 and not a.write and 'fork' in mp.get_all_start_methods():
        [L.p.table(k) for k in ('RACE', 'NPC_', 'ARMO', 'ARMA', 'TXST', 'HDPT')]; L.p.archives  # read once, before the work is shared out
        with mp.get_context('fork').Pool(min(4, os.cpu_count() or 1)) as q: R = q.imap(one, who, 1); bad = sum((print(t, end='', flush=True), b)[1] for b, t in R)
    else: bad = sum(alone(w) for w in who)
    print({'fit': f'{bad} outfits that stay out. A warning keeps nothing out', 'skin': f'{bad} faces whose skin is wrong', 'colours': f'{bad} without a color that suits'}.get(a.what, '')); return 2 if bad else 0
if __name__ == '__main__': sys.modules.setdefault('look', sys.modules['__main__']); sys.exit(main())
