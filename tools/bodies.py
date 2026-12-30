"""Gives each resident a body of her own, always the same one, through the settings of OBody, the mod on his PC that hands out bodies. For the gaming PC, for that PC only: what it makes goes into a mod folder
of its own, "Tallowmound - local bodies", and never into this repository, the package or anybody else's folder. OBody's own settings are only read, never changed.
NEVER TRIED WITH THE REAL OBODY OR A REAL BODY, only with pretend ones (checks/try_bodies.py). Everything here is numbers: no body is ever drawn.

  python tools/bodies.py see      what is there: OBody, its settings, the body, what each of its sliders does. What each resident would get. Changes nothing
  python tools/bodies.py make     writes eight presets, tells OBody who gets which, and keeps the one of stone from swaying
  python tools/bodies.py on       after the install: one line in the mod list of the profile Tallowmound (a copy of the list goes to the backups first)
  python tools/bodies.py check    is it all there, up to date, switched on, and does it win over the settings it was copied from?
  python tools/bodies.py undo     takes it all back: the line and the folder

Options: --mo2 FOLDER   --profile NAME   --backup FOLDER

HOW IT DECIDES. The sheets in data/looks say how broad or narrow she is, from -1 to 1, next to the body that is installed. The slider file of that body (femalebody.tri) says what each slider moves. Both are
measured: round the ribs, waist, hips, upper arm, thigh and calf, across the shoulders, and from front to back at bust and belly. So no slider has to be known beforehand. One that moves the edge at neck, wrist or
ankle is left alone, because the head, the hands and the feet have to meet it. The thin and the full end of a preset are worked out so that she comes out the same at every weight: the weight belongs to her face.
Every one of them has to keep the outline of a grown woman. What doesn't is not made, and she keeps the body that is installed.
If anything is missing, nothing is made, and they all look as they do now. The faces don't depend on this."""
import argparse, functools, html, json, os, re, struct, sys
import numpy as np
from scipy.optimize import lsq_linear
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull, QhullError
import dye as D, faces as F, pc as PC, shapes as SH, wardrobe as W
from safety import BUST, CURVE, LESS, RINGS, grown_body as grown   # what a body of a grown woman is
T = PC.T; NAME, LIST = PC.BODIES, PC.BODYLIST; HOME = 'meshes\\actors\\character\\character assets\\femalebody'; SKSE = 'SKSE/Plugins/'
CONFIG, SCHEMA, INCLUDE = SKSE + 'OBody_presetDistributionConfig.json', SKSE + 'OBody_presetDistributionConfig_schema.json', SKSE + 'OBody/obody_includes/Tallowmound.json'
PRESETS, STILL, NOTE = 'CalienteTools/BodySlide/SliderPresets/Tallowmound residents.xml', SKSE + 'CBPConfig_Tallowmound.txt', NAME + '.txt'
SKIP = re.compile('cloth|outfit|nevernude|bikini|feet|hands|push|cleavage|armor', re.I); HIS = re.compile('himbo|talos|sam|sos|savren', re.I); OTHER = re.compile('unp|coco|ube|himbo', re.I)   # words by which OBody leaves a preset out, takes it for a man's, or for another kind of body
RANDOM = 'blacklistedPresetsFromRandomDistribution'; SHOWN = 'blacklistedPresetsShowInOBodyMenu'; KEEP = 'She keeps the body that is installed.'; ALL = 'They all keep the body they have now, and the faces don\'t depend on it. Nothing was changed.'
PARTS = dict(shoulders=.05, arms=.12, ribs=.05, bust=.08, waist=.08, belly=.08, hips=.06, thighs=.09, calves=.08)   # what 1 on a sheet means: so much more than the installed body has there
SIZES = re.compile(r'(chubby)?arms|shoulderwidth|chest(width|depth)|bigtorso|backsize|breasts(small2?)?|breastwidth|waist|widewaistline|chubbywaist|belly|tummytuck|hips|hip(upperwidth|narrow_v2)|(chubby)?butt(small)?|(chubby)?legs(thin)?|(slim)?thighs|thigh(outside|inside|fb)thicc_v2|calfsize|calffbthicc_v2', re.I)
MUSCLE = re.compile(r'muscle(more)?(arms|legs|abs)(_v2)?', re.I)      # these say by their name what they do; how much is on the sheet
META = D.META.replace('tools/dye.py', 'tools/bodies.py').replace('the pictures are', 'some of it is copied from').replace("other people\'s work", 'the settings of other mods')
README = f"""{NAME}

Made on this PC by tools/bodies.py: eight body presets for eight people, and the settings that tell OBody
who gets which. With an older OBody it also holds a COPY of its settings file, because that one reads only one.
It is for this one PC: never upload or share this folder.

It belongs to the profile "Tallowmound". To take it out again: python tools/bodies.py undo
"""
stone = lambda who: 'stone' in str(F.look_of(who)['face'].get('skin', '')).lower()
tag = lambda who: f'TML resident {F.people().index(who) + 1}'      # OBody shows the names of all presets in its menu, and he may not have met them yet


# ---------------------------------------------------------------- what is there
class Now(F.Here):
    "The PC as it is without this tool's folder."
    def __init__(s, root, profile=None): super().__init__(root, profile); s.homes = [h for h in s.homes if h[0].lower() != NAME.lower()]; s.on = [h for h in s.on if h[0].lower() != NAME.lower()]
def plain(t, what):
    "A settings file, read as strictly as OBody does, and with the first of two equal names counting, as it does there."
    def first(L): out = {}; [out.setdefault(k, v) for k, v in L]; return out
    try: J = json.loads(t.decode('utf-8-sig'), object_pairs_hook=first)
    except (ValueError, UnicodeDecodeError) as e: raise T.Stop(f'{what} cannot be read ({str(e)[:60]}), and OBody would stop the game over it. {ALL}')
    if not isinstance(J, dict): raise T.Stop(f'{what} is not what OBody reads. {ALL}')
    return J
def wrong(v, s, top=None, at='#'):
    "Does it fit its rules (a JSON schema)? '' or where not. What OBody's own reader pays no heed to is skipped here too; a rule it does know and this doesn't counts as broken, because OBody would stop the game."
    top = s if top is None else top; HARD = {'dependencies', 'multipleOf', 'exclusiveMinimum', 'exclusiveMaximum', 'additionalItems'}
    if s is True or s == {}: return ''
    if s is False: return f'{at}: not allowed'
    odd = set(s) & HARD
    if odd: return f'{at}: a rule this doesn\'t know ({", ".join(sorted(odd))})'
    if '$ref' in s:
        if not s['$ref'].startswith('#/'): return f'{at}: a rule from another file'
        return wrong(v, functools.reduce(lambda q, k: q[k.replace('~1', '/').replace('~0', '~')], s['$ref'][2:].split('/'), top), top, at)
    num = isinstance(v, (int, float)) and not isinstance(v, bool); IS = dict(object=isinstance(v, dict), array=isinstance(v, list), string=isinstance(v, str), boolean=isinstance(v, bool), null=v is None, number=num, integer=num and v == int(v)); t = s.get('type', []); t = [t] if isinstance(t, str) else t
    if t and not any(IS.get(x) for x in t): return f'{at}: should be {" or ".join(t)}'
    if 'enum' in s and v not in s['enum']: return f'{at}: not one of what may stand there'
    if num and not s.get('minimum', v) <= v <= s.get('maximum', v): return f'{at}: too small or too big'
    if isinstance(v, str) and (not s.get('minLength', 0) <= len(v) <= s.get('maxLength', len(v)) or 'pattern' in s and not re.search(s['pattern'], v)): return f'{at}: "{v}" is not written as it should be'
    if isinstance(v, list):
        if not s.get('minItems', 0) <= len(v) <= s.get('maxItems', len(v)): return f'{at}: too few or too many'
        if s.get('uniqueItems') and len({json.dumps(x, sort_keys=True) for x in v}) < len(v): return f'{at}: one of them twice'
        for i, x in enumerate(v):
            q = s.get('items', True); q = (q[i] if i < len(q) else True) if isinstance(q, list) else q; e = wrong(x, q, top, f'{at}/{i}')
            if e: return e
    if isinstance(v, dict):
        lost = [k for k in s.get('required', []) if k not in v]
        if lost: return f'{at}: {", ".join(lost)} missing'
        if not s.get('minProperties', 0) <= len(v) <= s.get('maxProperties', len(v)): return f'{at}: too few or too many'
        for k, x in v.items():
            R = [s['properties'][k]] if k in s.get('properties', {}) else []; R += [q for r, q in s.get('patternProperties', {}).items() if re.search(r, k)]
            for q in (R or [s.get('additionalProperties', True)]):
                e = wrong(x, q, top, f'{at}/{k}')
                if e: return e
    for k, ok in (('anyOf', lambda n, m: n >= 1), ('oneOf', lambda n, m: n == 1), ('allOf', lambda n, m: n == m)):
        if k in s:
            E = [wrong(v, q, top, at) for q in s[k]]
            if not ok(E.count(''), len(E)): return next((e for e in E if e), f'{at}: fits more than one rule')
    return f'{at}: just what may not stand there' if 'not' in s and not wrong(v, s['not'], top, at) else ''
def obody(p):
    "OBody and its settings: dict(new: does it read a second file of ours, J: the settings, src: the file, home: whose, rules)."
    q = p.find(SKSE + 'OBody.dll', loose=True)
    if not q: raise T.Stop(f'OBody is not in this mod list, or it is switched off. {ALL}')
    new = b'obody_includes' in open(q[1], 'rb').read(); c, r = p.find(CONFIG, loose=True), p.find(SCHEMA, loose=True)
    if not c or not r: raise T.Stop(f'OBody is there ({q[0]}), but not its settings ({os.path.basename(CONFIG if not c else SCHEMA)}). {ALL}')
    if c[0] == 'Overwrite' and not new: raise T.Stop(f'A changed copy of OBody\'s settings lies in Overwrite, and what lies there always wins, over ours too. In Mod Organizer: right click on Overwrite, move it into a mod, then run this again. {ALL}')
    J, rules = plain(open(c[1], 'rb').read(), os.path.basename(CONFIG)), plain(open(r[1], 'rb').read(), os.path.basename(SCHEMA)); e = wrong(J, rules)
    if e: raise T.Stop(f'OBody\'s settings don\'t fit its own rules, as far as this can tell ({e}). {ALL}')
    return dict(new=new, J=J, rules=rules, src=c[1], rule=r[1], home=c[0], by=q[0])
def shelf(p):
    "Every preset OBody can hand out: [(name, set, groups)]. It looks into that one folder and no deeper."
    out = []
    for f, q in sorted(SH.everything(p).items()):
        if not re.fullmatch(r'sliderpresets/[^/]*\.xml', f) or SKIP.search(f): continue
        for m in re.finditer(r'<Preset\b([^>]*)>(.*?)</Preset>', SH.text(q), re.S | re.I):
            a = {k.lower(): html.unescape(v) for k, _, v in re.findall(r'\b(\w+)\s*=\s*(["\'])(.*?)\2', m[1], re.S)}
            if a.get('name') and not SKIP.search(a['name']): out.append((a['name'], a.get('set', ''), [html.unescape(g) for g in re.findall(r'<Group\b[^>]*\bname\s*=\s*"([^"]*)"', m[2], re.I)]))
    return out


# ---------------------------------------------------------------- the body, by numbers alone
def sliders(b):
    "What each slider of a .tri from BodySlide moves: {shape: {slider: (corners, how far)}}"
    if b[:4] not in (b'PIRT', b'TRIP'): raise ValueError('not a slider file of BodySlide')
    p = 6; out = {}
    def word(): nonlocal p; n = b[p]; p += 1 + n; return b[p - n:p].decode('cp1252')
    for _ in range(struct.unpack_from('<H', b, 4)[0]):
        s = out.setdefault(word(), {}); n, = struct.unpack_from('<H', b, p); p += 2
        for _ in range(n):
            k = word(); f, m = struct.unpack_from('<fH', b, p); p += 6
            if len(b) < p + 8 * m: raise ValueError('cut off')
            q = np.frombuffer(b, '<i2', 4 * m, p).reshape(-1, 4); p += 8 * m; s[k] = q[:, 0].astype(np.uint16).astype(int), q[:, 1:] * float(f)
    return out
def rims(G):
    "The open edges of a mesh whose equal corners are one: [corners of a ring]"
    E = np.sort(np.concatenate([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]), 1); u, c = np.unique(E, axis=0, return_counts=True); E = u[c == 1]
    if not len(E): return []
    n = E.max() + 1; _, L = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)), directed=False); return [np.unique(E[L[E[:, 0]] == k]) for k in np.unique(L[E[:, 0]])]
def cut(V, G, at, n):
    "Where a plane goes through her: the rings it makes, each as points on edges: [(corner, corner, how far between)]"
    d = (V - at) @ n; s = d[G] > 0; m = s.any(1) & ~s.all(1); g = G[m]; s = s[m]
    if not len(g): return []
    E = np.stack([np.sort(g[:, [k, (k + 1) % 3]], 1) for k in range(3)], 1); on = np.stack([s[:, k] != s[:, (k + 1) % 3] for k in range(3)], 1); u, i = np.unique(E[on], axis=0, return_inverse=True); i = i.reshape(-1, 2)
    _, L = connected_components(coo_matrix((np.ones(len(i)), (i[:, 0], i[:, 1])), (len(u), len(u))), directed=False); a, b = u.T; t = d[a] / (d[a] - d[b]); return [(a[L == k], b[L == k], t[L == k]) for k in range(L.max() + 1)]
spot = lambda V, r: V[r[0]] * (1 - r[2])[:, None] + V[r[1]] * r[2][:, None]
def round_(P):
    try: return ConvexHull(P).area if len(P) > 2 else 0.
    except QhullError: return 0.
class Body:
    "The installed body at both ends, thin and full, with the sliders that may be used on it. How big she is where, without looking at her."
    def __init__(s, p):
        f = [p.read(f'{HOME}_{k}.nif') for k in (0, 1)]; t = p.read(HOME + '.tri'); s.src = [p.find(f'{HOME}{k}') for k in ('_0.nif', '_1.nif', '.tri')]
        if not all(f): raise T.Stop(f'The woman\'s body is not in this mod list as BodySlide builds it (femalebody_0.nif and _1.nif). {ALL}')
        if not t: raise T.Stop(f'The installed body has no slider file (femalebody.tri), so nothing can change it. It comes with "Build Morphs" ticked in BodySlide. {ALL}')
        try: S = [{q['name']: q for q in PC.shapes(b) if len(q['F']) and not q['hidden']} for b in f]; M = sliders(t)
        except Exception as e: raise T.Stop(f'The installed body or its slider file cannot be read ({str(e)[:60]}). {ALL}')
        both = [n for n in S[0] if n in S[1] and M.get(n) and len(S[0][n]['V']) == len(S[1][n]['V']) and np.array_equal(S[0][n]['F'], S[1][n]['F']) and max((q[0].max() for q in M[n].values() if len(q[0])), default=0) < len(S[0][n]['V'])]
        if not both: raise T.Stop(f'The installed body and its slider file don\'t belong together. {ALL}')
        s.name = max(both, key=lambda n: len(S[0][n]['V'])); s.V = [S[k][s.name]['V'] for k in (0, 1)]; _, one, same = np.unique(np.round(np.hstack(s.V), 2), axis=0, return_index=True, return_inverse=True); G = one[same.ravel()][S[0][s.name]['F']]; s.G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]
        s.rings(); s.ref = s.size((s.P[0] + s.P[1]) / 2); s.apart = max(np.linalg.norm(s.V[0] - s.V[1], axis=1)); s.good, s.muscle, s.bad = {}, {}, {}
        e = np.concatenate(list(s.edge.values())); own = {r: n for n, q in s.edge.items() for r in q}
        for k, (i, d) in M[s.name].items():
            if not (SIZES.fullmatch(k) or MUSCLE.fullmatch(k)): continue
            X = np.zeros_like(s.V[0]); X[i] = d; far = np.linalg.norm(X[e], axis=1); Q = np.concatenate([spot(X, r) for r in s.at.values()]); m = s.size(s.P[0] + .5 * Q); b = s.size(s.P[0])
            if far.max() > RINGS: s.bad[k] = f'moves the edge at the {own[e[far.argmax()]]}'
            elif MUSCLE.fullmatch(k): s.muscle[k] = Q
            elif max(abs(m[n] / b[n] - 1) / PARTS[n] for n in PARTS) < .05: s.bad[k] = 'does nothing where it is measured'
            else: s.good[k] = Q
        s.all = len(M[s.name])
        if len(s.good) < 4: raise T.Stop(f'Only {len(s.good)} of the {s.all} sliders of the installed body are plain sizes this knows. Their names: {", ".join(sorted(M[s.name])[:80])}. The words for them stand at the top of tools/bodies.py (SIZES). {ALL}')
        c = s.curves(s.ref)
        if c[0] < CURVE or c[1] < BUST: raise T.Stop(f'The installed body doesn\'t measure like a grown woman\'s (hips {c[0]:.2f} of the waist, bust {c[1]:.2f} of the ribs), so this doesn\'t understand it. {ALL}')
    def rings(s):
        "Finds neck, wrists and ankles by the open edges and the rest between them, and lays a tape round each place. The tape stays on the same spots of her skin whatever a slider does."
        V = (s.V[0] + s.V[1]) / 2; no = T.Stop(f'The installed body is not put together as this knows it: neck, wrists and ankles were not found. {ALL}'); R = [(V[r].mean(0), r) for r in rims(s.G) if len(r) > 5]
        if len(R) < 5: raise no
        neck = max((q for q in R if abs(q[0][0]) < 3), key=lambda q: q[0][2], default=None); a, w = sorted(R, key=lambda q: q[0][2])[:2], sorted(R, key=lambda q: -abs(q[0][0]))[:2]
        if neck is None or a[0][0][0] * a[1][0][0] >= 0 or w[0][0][0] * w[1][0][0] >= 0: raise no
        s.edge = dict(neck=neck[1], wrist=np.concatenate([w[0][1], w[1][1]]), ankle=np.concatenate([a[0][1], a[1][1]])); zn, za = neck[0][2], (a[0][0][2] + a[1][0][2]) / 2; H = zn - za; up = np.array([0, 0, 1.]); level = lambda z: cut(V, s.G, np.array([0, 0, z]), up); flat = lambda r: spot(V, r)[:, :2]; X = lambda r: flat(r)[:, 0]
        def middle(z): return max((r for r in level(z) if X(r).min() < -.5 and X(r).max() > .5), key=lambda r: round_(flat(r)), default=None)
        def crotch():
            for z in np.arange(za + .3 * H, za + .75 * H, .01 * H):
                r = middle(z)
                if r and np.ptp(X(r)) > .6 * max(np.ptp(np.concatenate([X(q) for q in level(z) if abs(X(q).mean()) < .2 * H])), 1e-6): return z
        zc = crotch()
        if zc is None: raise no
        L = zn - zc; over = lambda a, b, f, best: best((z for z in np.linspace(zc + a * L, zc + b * L, 24) if middle(z)), key=lambda z: f(middle(z)), default=None); hips = over(.01, .32, lambda r: round_(flat(r)), max); waist = over(.32, .66, lambda r: round_(flat(r)), min)
        if hips is None or waist is None: raise no
        half = .55 * np.ptp(X(middle(waist))); mid = lambda r: (lambda k: tuple(q[k] for q in r))(abs(X(r)) < half); bust = over(.55, .82, lambda r: spot(V, mid(r))[:, 1].max(initial=-99), max)
        if bust is None: raise no
        zs = zn - .17 * L; S = np.concatenate([spot(V, r) for r in level(zs)] or [np.zeros((1, 3))]); side = max(w, key=lambda q: q[0][0])[0]; top = np.array([.85 * S[:, 0].max(), S[:, 1].mean(), zs]); ax = side - top; c = top + .35 * ax; arm = min(cut(V, s.G, c, ax / np.linalg.norm(ax)), key=lambda r: np.linalg.norm(spot(V, r).mean(0) - c), default=None)
        leg = lambda z: max((r for r in level(z) if X(r).min() > -.5 and X(r).mean() > .5 and X(r).max() < .3 * H), key=lambda r: round_(flat(r)), default=None); calf = max((leg(z) for z in np.linspace(za + .22 * (zc - za), za + .42 * (zc - za), 12) if leg(z)), key=lambda r: round_(flat(r)), default=None)
        s.at = dict(shoulders=tuple(np.concatenate(q) for q in zip(*level(zs))), arms=arm, ribs=middle((waist + bust) / 2), bust=mid(middle(bust)), under=mid(middle((waist + bust) / 2)), waist=middle(waist), belly=mid(middle((waist + hips) / 2)), hips=middle(hips), thighs=leg(zc - .12 * (zc - za)), calves=calf)
        if any(r is None or len(r[0]) < 3 for r in s.at.values()): raise no
        u = np.cross(ax, [0, 1., 0]); u /= np.linalg.norm(u); s.arm = np.stack([u, np.cross(ax / np.linalg.norm(ax), u)], 1); n = np.cumsum([0] + [len(r[0]) for r in s.at.values()]); s.of = {k: slice(a, b) for k, a, b in zip(s.at, n, n[1:])}; s.P = [np.concatenate([spot(v, r) for r in s.at.values()]) for v in s.V]
    def size(s, P):
        "How big she is in each place, when those spots are here."
        q = lambda k: P[s.of[k]]; deep = lambda k: np.ptp(q(k)[:, 1]); return dict(shoulders=np.ptp(q('shoulders')[:, 0]), arms=round_(q('arms') @ s.arm), bust=deep('bust'), under=deep('under'), belly=deep('belly'), **{k: round_(q(k)[:, :2]) for k in ('ribs', 'waist', 'hips', 'thighs', 'calves')})
    @staticmethod
    def curves(m): return m['hips'] / m['waist'], m['bust'] / m['under']
    def fit(s, want):
        """The sliders that bring her to these sizes: ({slider: (thin, full)}, how far each place has come, in the steps of the sheet). As few and as little as will do."""
        N = list(s.good); K = list(PARTS); D_ = np.stack([s.good[k] for k in N]); hard = {k: round(60 * max(0., want.get('muscle', 0))) for k in s.muscle}; out = []; got = []
        for P in s.P:
            P = P + sum(v / 100 * s.muscle[k] for k, v in hard.items()); x = np.zeros(len(N)); goal = np.array([want[k] for k in K]); now = lambda x: (lambda m: np.array([(m[k] / s.ref[k] - 1) / PARTS[k] for k in K]))(s.size(P + np.tensordot(x, D_, 1)))
            for _ in range(5):
                b = now(x); J = np.stack([(now(x + .1 * e) - b) / .1 for e in np.eye(len(N))], 1); r = lsq_linear(np.vstack([J, .06 * np.eye(len(N))]), np.r_[goal - b + J @ x, np.zeros(len(N))], (-.4, 1.)); x = r.x
            out.append(x)
        if abs(out[0] - out[1]).max() < .03: out = [(out[0] + out[1]) / 2] * 2     # the usual body: the same at both ends
        out = [np.round(100 * x).astype(int) for x in out]; use = [i for i in range(len(N)) if out[0][i] or out[1][i]]; M = []
        for k in (0, 1): P = s.P[k] + sum(v / 100 * s.muscle[n] for n, v in hard.items()) + np.tensordot(out[k] / 100, D_, 1); M.append(s.size(P))
        return {**{N[i]: (int(out[0][i]), int(out[1][i])) for i in use}, **{k: (v, v) for k, v in hard.items() if v}}, M


# ---------------------------------------------------------------- the one of stone
def skse(p):
    "Everything in the folder SKSE/Plugins as the game sees it: {name in small letters: file}. The mod that wins, wins here."
    out = {}
    for _, h in reversed(p.homes): d = T.ci(h, 'SKSE', 'Plugins'); out.update({k: q for k, q in T.ls(d).items() if os.path.isfile(q)} if d else {})
    return out
def forms(p, who): R = p.ours[1]; return [R[f'TM_Npc{who}{k}'][0] for k in range(F.FIRST + F.MOST) if f'TM_Npc{who}{k}' in R]
def full(p, who): return next((v.rstrip(b'\0').decode('cp1252') for t, v in p.ours[1][f'TM_Npc{who}0'][3] if t == 'FULL'), who)
def still(p, who):
    "The file that keeps her from swaying, for the mod that moves bodies (CBPC): every limit at nothing, for every part it can move. -> (text, '') or (None, why not)"
    X = skse(p); dll = next((q for f, q in X.items() if re.fullmatch(r'cbpc?\.dll', f)), None)
    if not dll: return None, 'the mod that makes bodies sway (CBPC) is not there, so nothing has to be stopped'
    b = open(dll, 'rb').read()
    if b'IsActorBase' in b: c = ' OR '.join(f'IsActorBase({T.ESP}|{i:06X})' for i in forms(p, who))
    elif b'ActorName' in b: c = f'ActorName({full(p, who)})'
    else: return None, 'this version of CBPC cannot be told about one person'
    parts, keep = {}, {}
    for f, q in sorted(X.items()):
        if not re.fullmatch(r'cbp(config|cmasterconfig).*\.(txt|ini)', f): continue
        L = [l.split('#')[0].strip() for l in SH.text(q).splitlines()]; block = ''; all_ = not any(re.match(r'conditions\s*=', l, re.I) for l in L)
        for l in L:
            if l[:1] == '[': block = l.lower()
            elif f.startswith('cbpcmaster'):
                if 'configmap' in block and '=' in l: parts.setdefault(l.split('=')[-1].strip(), None)
            elif (m := re.fullmatch(r'([^.=\s][^.=]*)\.(\w+)\s+(-?[\d.]+)(?:\s+-?[\d.]+)?', l)) and m[1] != 'Tuning':
                parts.setdefault(m[1], None)
                if all_ and re.match(r'stiffness|damping|timetick|timestep', m[2], re.I): keep.setdefault((m[1], m[2]), m[3])
    parts = sorted(n for n in parts if n)
    if not parts: return None, 'the settings of CBPC name no part of a body that could sway'
    A = 'XYZ'; zero = ['maxoffset'] + [f'{pre}{a}{m}offset{r}' for pre in ('', 'collision') for a in A for m in ('max', 'min') for r in ('', 'Rot') if not (pre and r)] + [f'{x}{a}' for x in ('linear', 'rotational') for a in A] + ['gravityBias', 'gravityCorrection', 'gravityInvertedCorrection', 'cogOffset', 'forceMultipler', 'amplitude'] + ['breastClothedPushup', 'breastLightArmoredPushup', 'breastHeavyArmoredPushup', 'breastClothedAmplitude', 'breastLightArmoredAmplitude', 'breastHeavyArmoredAmplitude']
    return '\r\n'.join([f'# Made by tools/bodies.py. One of the residents is of stone: nothing on her sways.', f'Conditions = {c}', 'Priority = 1000', ''] + [x for n in parts for x in [*(f'{n}.{k} {v}' for (m, k), v in sorted(keep.items()) if m == n), *(f'{n}.{z} 0' for z in zero), '']]), ''


# ---------------------------------------------------------------- see, make, on, check, undo
def marks(p, O):
    "What all this was made from. When one of them changes, it has to be made again."
    sha = lambda q: D.sha(open(q, 'rb').read()); return dict(settings=sha(O['src']), rules=sha(O['rule']), body=[D.sha(p.read(HOME + k)) for k in ('_0.nif', '_1.nif', '.tri')], people=D.sha(repr([(w, forms(p, w)) for w in F.people()]).encode()), sheets=D.sha(repr([(w, F.look_of(w)['body'], stone(w)) for w in F.people()]).encode()))
def told(O, X, p):
    "OBody's settings with ours in them, for the version that reads one file only; for a newer one just ours. -> ({..}, what is to be said)"
    J = json.loads(json.dumps(O['J'])); N = J.setdefault('npcFormID', {}); k = next((k for k in N if k.lower() == T.ESP.lower()), T.ESP); his = {q.lstrip('0').upper() for q in N.get(k, {})}; ids = {f'{i:06X}': [tag(w)] for w in X for i in forms(p, w)}; new = {i: v for i, v in ids.items() if i.lstrip('0') not in his}; ours = [tag(w) for w in X]
    say = [f'OBody\'s settings already say which body {n} of these people get. That was somebody\'s own choice, so it stays' for n in [len(ids) - len(new)] if n]; away = [w for w in X if full(p, w).lower() in map(str.lower, J.get('blacklistedNpcs', []))]; say += [f'OBody\'s settings keep it away from anybody called {w}: she gets no body from it' for w in away]
    if O['new']: return {'npcFormID': {k: {**N.get(k, {}), **new}}, RANDOM: ours}, say   # his own choices once more, in case ours takes the place of the whole list
    N[k] = {**N.get(k, {}), **new}; J[RANDOM] = J.get(RANDOM, []) + [n for n in ours if n not in J.get(RANDOM, [])]; return J, say
def xml(X, kind, group):
    e = lambda t: html.escape(t, quote=True); return '<?xml version="1.0" encoding="UTF-8"?>\n<SliderPresets>\n' + ''.join(f'    <Preset name="{tag(w)}" set="{e(kind)}">\n' + ''.join(f'        <Group name="{e(g)}"/>\n' for g in group) + ''.join(f'        <SetSlider name="{e(k)}" size="{s}" value="{v[i]}"/>\n' for k, v in sorted(S.items()) for i, s in enumerate(('small', 'big'))) + '    </Preset>\n' for w, S in X.items()) + '</SliderPresets>\n'
def plan(p, say=print):
    "Everything that would be written: ({file: bytes}, for the list)"
    O = obody(p); B = Body(p); W_ = shelf(p); hers = [q for q in W_ if not HIS.search(q[1])]; own = [q for q in hers if SH.HERS.search(f'{q[1]} {" ".join(q[2])}'.lower().replace('_', ' '))] or [q for q in hers if re.search('cbbe', f'{q[1]} {" ".join(q[2])}', re.I)]; own = [q for q in own if q[1] and not OTHER.search(q[1])]
    say(f'OBody ({O["by"]}): ' + ('it reads files of other mods beside its own, so ours is one of those' if O['new'] else f'it reads one settings file only, so ours is a copy of that one ({O["home"]}) with these people added')); say(f'The body: {B.src[1][0]}, its part "{B.name}", {len(B.V[0])} corners. Thin and full ' + ('are the same' if B.apart < .05 else f'are up to {B.apart:.1f} apart, so the two ends of each preset make up for it'))
    say('In OBody\'s own menu these presets ' + ('can be picked by hand: OBody\'s settings show there what strangers are never given' if O['J'].get(SHOWN) else f'do not show up, because "{SHOWN}" is not true in OBody\'s settings, and nobody but these people may get them at random. That is no fault, and they get their bodies all the same. Whoever wants to pick one by hand sets it to true there'))
    say(f'Of its {B.all} sliders {len(B.good)} are used: {", ".join(sorted(B.good))}' + (f'. For the muscles: {", ".join(sorted(B.muscle))}' if B.muscle else '. None for muscles') + ''.join(f'\n   not used: {k}, it {v}' for k, v in sorted(B.bad.items())))
    if not own: raise T.Stop(f'There is no preset for the installed kind of body (3BA or CBBE) among BodySlide\'s presets, so there is nothing to go by. {ALL}')
    free = [q for q in hers if q[0] not in O['J'].get(RANDOM, [])]
    if not free: raise T.Stop(f'OBody has no woman\'s preset left to hand out at random. {"" if O["new"] else "This version then does nothing for any woman, ours included. "}{ALL}')
    X = {}; sizes = {}
    for w in F.people():
        s = F.look_of(w)['body']; S, M = B.fit(s); why = grown(B, M); got = {k: [round((m[k] / B.ref[k] - 1) / PARTS[k], 2) for m in M] for k in PARTS}; far = [k for k in PARTS if max(abs(g - s[k]) for g in got[k]) > .35]
        say(f'{F.people().index(w) + 1} {w}: ' + ', '.join(f'{k} {100 * got[k][1] * PARTS[k]:+.0f}%' for k in PARTS) + (f'. Not as far as her sheet wants: {", ".join(far)}' if far else '') + (f'. !! {why}. {KEEP}' if why else ''))
        if not why: X[w] = S; sizes[w] = got
    if not X: raise T.Stop(f'None of them comes out right. {ALL}')
    J, notes = told(O, X, p); e = '' if O['new'] else wrong(J, O['rules'])
    if O['new']: e = wrong({**O['J'], 'npcFormID': {**O['J'].get('npcFormID', {}), **J['npcFormID']}, RANDOM: O['J'].get(RANDOM, []) + J[RANDOM]}, O['rules'])
    if e: raise T.Stop(f'With these people in it OBody\'s settings would no longer fit its rules ({e}), and it would stop the game. {ALL}')
    js = lambda J: (json.dumps(J, indent=4, ensure_ascii=False) + '\n').encode(); files = {(INCLUDE if O['new'] else CONFIG): js(J), PRESETS: xml(X, own[0][1], own[0][2]).encode()}
    for w in F.people():
        if stone(w): t, why = still(p, w); files.update({STILL: t.encode()} if t else {}); say(f'{F.people().index(w) + 1} {w}: ' + ('nothing on her sways any more' if t else f'she moves like the others: {why}'))
    [say('!! ' + n) for n in notes]; return files, dict(new=O['new'], home=O['home'], of=marks(p, O), presets=X, sizes=sizes)
def clothes(p, say=print):
    "Which of their outfits take on her body, and which keep the shape they were built with. Clothes follow when they were built with sliders of their own; the mesh then names the file."
    _, true = W.house(); X = W.load()
    for w in F.people():
        for o in X.get(w, []):
            got = [W.look_up(p, q)[0] for q in o['pieces']]; races = [r for r in (W.race(p, f, true) for f in W.house()[0][w]['faces']) if r]
            if not all(got) or not races: continue
            M = sorted({m for a in got if 32 in a['slots'] for x in p.fits(a, races[0]) for m in [W.mesh(p, x['hers'])] if m}); no = [m for m in M if b'BODYTRI' not in (p.read(m) or b'')]
            if no: say(f'   {o["name"]}: has no sliders of its own, so in it {F.people().index(w) + 1} {w} has the shape it was built with, not hers')
def make(p):
    D.closed(p); d, was = F.folder(p, NAME, LIST); files, new = plan(p); files = {'meta.ini': META.encode(), NOTE: README.encode(), **files}
    for k in files:
        q = D.place(d, k)
        if os.path.exists(q) and k not in (was or {}).get('files', {}): raise T.Stop(f'{q} is there, and this tool didn\'t make it. Nothing was changed.')
    T.room_for(p.mo.mods, sum(map(len, files.values())), 'the bodies'); D.closed(p); L = dict(_='What tools/bodies.py made here. It takes out these files and no others.', files={k: D.sha(b) for k, b in sorted(files.items())}, lists=(was or {}).get('lists', []), **new); n = D.write(d, LIST, L, files, was); D.tidy(d); T._ls.clear()
    print(f'{n} files written, in {d}, for {len(new["presets"])} of {len(F.people())}. ' + ('After the install: python tools/bodies.py on' if n else 'Everything was there already, nothing changed.')); return 0 if len(new['presets']) == len(F.people()) else 1
low = lambda l: l[1:].strip().lower() if l[:1] in '+-*' else l.strip().lower()
def under(f, was):
    "The mods our folder has to win over: they have the file we copied."
    return {T.MOD.lower()} | ({was['home'].lower()} if not was['new'] else set())
def place(f, was):
    "How our line stands: None, 'off', 'below' (another one wins) or 'on'. In that list the one further up wins."
    L = T.read_list(f)[0]; i = next((i for i, l in enumerate(L) if low(l) == NAME.lower()), None); return None if i is None else 'off' if L[i][:1] == '-' else 'below' if any(low(l) in under(f, was) - {T.MOD.lower()} for l in L[:i]) else 'on'
def on(p, backup):
    D.closed(p); d, was = F.folder(p, NAME, LIST)
    if not was: raise T.Stop('Nothing has been made yet: "bodies.py make" first.')
    prof = T.ci(p.mo.profiles, T.PROFILE)
    if not prof or not T.mine(prof): raise T.Stop(f'There is no profile "{T.PROFILE}" yet. Install first, then run this again. Nothing was changed.')
    T._ls.clear(); f = T.ci(prof, 'modlist.txt'); how = place(f, was)
    if D.left_off(was, f, NAME, 'OBody hands out bodies as it did before, then.'): return 1
    return D.enter(p, d, was, LIST, [(f, '+' + NAME, lambda l: low(l) in under(f, was))] if how != 'on' else [], backup)   # if another one wins, our own line moves up, nobody else's
def check(p):
    d, was = F.folder(p, NAME, LIST); bad = []; again = 'python tools/bodies.py make'
    if not was: print('No body has been made on this PC yet.'); return 0
    for k, h in was['files'].items():
        q = D.place(d, k)
        if k != 'meta.ini' and (not os.path.exists(q) or D.sha(open(q, 'rb').read()) != h): bad.append(f'{k} is {"changed" if os.path.exists(q) else "gone"}: {again}')
    try:
        O = obody(p); now = marks(p, O)
        if O['new'] != was['new']: bad.append(f'OBody is another version than when this was made: {again}')
        for k, what in (('settings', 'OBody\'s settings have been changed since, by an update or by hand' + ('' if was['new'] else ', and ours are still a copy of the old ones')), ('rules', 'OBody has been updated since'), ('body', 'The body has been built anew since'), ('people', 'The mod has been updated since, and these numbers may be other people now'), ('sheets', 'What the sheets say about them has changed since')):
            if now[k] != was['of'][k]: bad.append(f'{what}: {again}')
    except T.Stop as e: bad.append(str(e).replace(' Nothing was changed.', '') + ' Or take this out again: python tools/bodies.py undo')
    prof = T.ci(p.mo.profiles, T.PROFILE)
    if prof and T.mine(prof):
        f = T.ci(prof, 'modlist.txt'); how = place(f, was); bad += {None: ['It is not switched on in modlist.txt: python tools/bodies.py on'], 'off': ['It is switched off in modlist.txt, and it was on before: somebody did that by hand. To have these bodies, tick it in Mod Organizer. To do without them: python tools/bodies.py undo' if T.by_hand(was, f, NAME) else 'It is in modlist.txt, but not switched on yet: python tools/bodies.py on'], 'below': [f'In modlist.txt "{was["home"]}" stands above it and wins: python tools/bodies.py on']}.get(how, [])
        over = T.ci(p.mo.over, *(INCLUDE if was['new'] else CONFIG).split('/')) if p.mo.over else None
        if over: bad.append(f'{os.path.basename(over)} lies in Overwrite as well, and that one wins. Move it into a mod, then {again}')
    print('\n'.join('!! ' + b for b in bad) or f'{len(was["presets"])} bodies, all there and up to date.'); return 1 if bad else 0
def undo(p):
    D.closed(p); d, was = F.folder(p, NAME, LIST)
    if not was: F.crumb(d, LIST); print('There is nothing of this tool\'s here.'); return 0
    D.leave(was); left = T.by_list(d, LIST); T._ls.clear(); print((f'Changed by somebody since, so they stay: {", ".join(left)}. ' if left else '') + 'Taken out: everything this made, and nothing else. Whoever he has not met yet gets a body from OBody as before. A BODY ONCE GIVEN STAYS IN THE SAVE: to be rid of it, load a save from before he met her, or give her another one in OBody\'s own menu' + ('' if not os.path.exists(d) else f'. {d} stays, because there are files in it that this didn\'t make')); return 1 if left else 0


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('what', choices=['see', 'make', 'on', 'check', 'undo']); a.add_argument('--mo2'); a.add_argument('--profile'); a.add_argument('--backup', default=os.path.join(os.path.expanduser('~'), 'Tallowmound-backup')); a = a.parse_args(argv)
    try:
        T._ls.clear(); p = Now(T.find_mo2(a.mo2), a.profile); F.outside(p)
        if a.what == 'see': plan(p); clothes(p); print('Nothing was changed. Now: python tools/bodies.py make'); return 0
        if a.what == 'check': return check(p)
        with T.alone(p.mo): return on(p, a.backup) if a.what == 'on' else undo(p) if a.what == 'undo' else make(p)
    except T.Stop as e: print('STOPPED:', e); return 2
if __name__ == '__main__': sys.exit(main())
