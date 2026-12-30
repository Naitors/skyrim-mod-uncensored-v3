"""Gives the residents faces of their own, out of the finished heads in a preset mod he has. For the gaming PC, for that PC only: what it makes goes
into a mod folder of its own, "Tallowmound - local faces", and never into this repository, the package or anybody else's folder.
NEVER TRIED WITH REAL PRESET FILES, only with pretend ones (checks/try_faces.py). Look first, then make ONE, then look at it in the headset.

  python tools/faces.py see [NAME...]             every preset there is: whole or not, and why not. What each resident could have. Changes nothing
  python tools/faces.py see --pictures            the same, and pictures of the whole ones, above the collar, in build/pc/
  python tools/faces.py pick                      what has been picked, and one way to share them out
  python tools/faces.py pick NAME FILE [FILE...]  up to three presets for one resident, by the name of the file. "none" takes hers back
  python tools/faces.py make [NAME...]            makes what is picked: heads, pictures and one small plugin. With a name: hers, and those made before
  python tools/faces.py on                        after the install: switches it on in the profile Tallowmound (a copy of the lists goes to the backups first)
  python tools/faces.py check [--fit [--write]] [--pictures]   is it all there, whole, up to date and switched on? --fit: which clothes sit on the made faces; --write puts that into data/wardrobe.json
  python tools/faces.py undo                      takes it all back: the lines, the files and the choice

NAME is a resident, by name or by number (1 to 8, in the order of data/house.json). Options: --mo2 FOLDER  --profile NAME  --backup FOLDER
  --from FOLDER (presets that lie somewhere else)   --race "FILE=Breton" (when neither the file nor its folder says which kind of woman it is)

WHAT IT NEEDS OF A PRESET: the finished head (.nif) and its face picture (.dds), as RaceMenu writes them with "Export head". The settings (.jslot) say
at which weight it was made; without them that has to show at the neck. One thing missing and the face is not made: then the borrowed one stays.
The three borrowed faces of a resident are never touched. The made ones come on top of them, as number 3 to 5; "Another face, please" goes round all.
One name, one resident: a woman of the same name under two races counts as the same woman."""
import argparse, contextlib, functools, io, json, math, mmap, os, re, struct, sys, zlib
import numpy as np
from PIL import Image
import dye as D, look as K, nif, pc as PC, wardrobe as W
from safety import BIG, GIRLISH, HUE, KINDS, LIGHT, LOW, NECK, RING, SELF, SPOT, judge, outside, sick, whole, grown_face as grown   # every rule about a face, and every limit
T = PC.T; NAME, LIST = 'Tallowmound - local faces', 'tallowmound-faces.json'; ESP = NAME + '.esp'; LOOKS = PC.ROOT + '/data/looks'; PICS = 'tallowmound_local_faces'; NOTE = NAME + '.txt'
FIRST, MOST = 3, 3          # the made ones are number 3, 4 and 5
REACH = 'TM_MadeReach'      # the list in our plugin that names the clothes which only the local plugin lets the maid's third face wear. Empty there, filled here
META = D.META.replace('tools/dye.py', 'tools/faces.py').replace('pictures', 'heads and pictures')
README = f"""{NAME}

Made on this PC by tools/faces.py, out of preset files that somebody else made and that were downloaded here.
NEVER UPLOAD OR SHARE THIS FOLDER, and never put it into the mod itself: the heads, the pictures and the
hair in here are other people's work. It is for this one PC.

It belongs to the profile "Tallowmound". To take it out again: python tools/faces.py undo
"""


# ---------------------------------------------------------------- the PC, with our own mod in it
def raw(path, kinds):
    "Records as they are written, fields in their order: (masters, {number: (kind, flags, [(field, bytes)], version)}). pc.py keeps no order between fields, and here it matters."
    h = T.head(path); out = {}
    if not h: return [], out
    with open(path, 'rb') as f: b = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    i = 24 + struct.unpack_from('<I', b, 4)[0]
    while i + 24 <= len(b) and b[i:i + 4] == b'GRUP':
        k = struct.unpack_from('<I', b, i + 4)[0]; tag = b[i + 8:i + 12].decode('latin-1'); j = i + 24
        while tag in kinds and j + 24 <= i + k:
            z, fl, fid = struct.unpack_from('<III', b, j + 4)
            if b[j:j + 4] == b'GRUP': j += z; continue
            ver = struct.unpack_from('<H', b, j + 20)[0]; d = b[j + 24:j + 24 + z]; j += 24 + z; d = zlib.decompress(d[4:]) if fl & 0x40000 else d; F = []; p = 0; big = 0
            while p + 6 <= len(d):
                t, n = d[p:p + 4].decode('latin-1'), struct.unpack_from('<H', d, p + 4)[0]; n = big or n; big = 0; v = d[p + 6:p + 6 + n]; p += 6 + n
                if t == 'XXXX': big = struct.unpack('<I', v)[0]; continue
                F.append((t, v))
            out[fid] = (tag, fl & ~0x40000, F, ver)
        if k < 24: break
        i += k
    return h['masters'], out
class Here(PC.Pc):
    """The same PC with our own mod in it, which pc.py leaves out on purpose. made: with the faces this tool has made, wherever the lists say they are; else without."""
    def __init__(s, root, profile=None, made=False):
        if not profile:
            q = T.ci(T.MO2(root).profiles, T.PROFILE); profile = T.PROFILE if q and T.mine(q) else None   # once it is installed, that is the one that counts
        super().__init__(root, profile); s.homes = [h for h in s.homes if h[0].lower() not in (T.MOD.lower(), NAME.lower())]; i = int(bool(s.homes) and s.homes[0][0] == 'Overwrite'); s.active = [m for m in s.active if m.lower() not in (T.ESP.lower(), ESP.lower())]
        for n, e in ((T.MOD, T.ESP), (NAME, ESP) if made else (None, None)):
            d = T.ci(s.mo.mods, n) if n else None
            if d: s.homes.insert(i, (n, d))
        s.where = {}
        for n, p in reversed(s.homes):
            for k, q in T.ls(p).items():
                if k.endswith(('.esp', '.esm', '.esl')): s.where[k] = (q, n)
        s.active += [os.path.basename(s.where[m.lower()][0]) for m in (T.ESP, ESP) if m.lower() in s.where]; s.on = [h for h in s.homes if h[0] not in ('Overwrite', 'the game')]
    @functools.cached_property
    def ours(s):
        "Our installed plugin, field by field: (masters, {name: (number, kind, flags, fields)})."
        q = s.where.get(T.ESP.lower())
        if not q: raise T.Stop(f'{T.ESP} is not installed in this Mod Organizer. Install first, then run this again. Nothing was changed.')
        M, R = raw(q[0], ('NPC_', 'FLST')); return M, {F[0][1].rstrip(b'\0').decode('cp1252'): (i & 0xFFFFFF, k, fl, F) for i, (k, fl, F, _) in R.items() if F and F[0][0] == 'EDID'}
    @functools.cached_property
    def heads(s):
        "Every head part that is switched on, by its name in small letters: [(key, fields, masters, plugin that wins)]."
        out = {}
        for k, (F, low, by, f) in s.table('HDPT').items(): out.setdefault(PC.text(F, 'EDID').lower(), []).append(Part(k, F, low, by, f))
        return out
    @functools.lru_cache(None)
    def natural(s, race):
        "The head parts a woman of this race has when nothing else is said."
        F, low, by, f = s.table('RACE')[race]; R = s.races(by); sex = None; out = []
        for t, v in next((q[2] for i, q in R.items() if PC.key(PC.link(i, low)) == race), []):
            if t in ('MNAM', 'FNAM'): sex = t
            elif t == 'HEAD' and sex == 'FNAM' and len(v) == 4: out.append(PC.key(PC.link(struct.unpack('<I', v)[0], low)))
        return [s.part(k) for k in out if k in s.table('HDPT')]
    @functools.lru_cache(None)
    def races(s, plugin): return raw(s.where[plugin.lower()][0], ('RACE',))[1]
    def part(s, k): r = s.table('HDPT').get(k); return Part(k, *r) if r else None
    def there(s, v, low): return PC.key(PC.link(struct.unpack('<I', v)[0], low)) if len(v) == 4 and v != b'\0\0\0\0' else None
class Part:
    "One head part."
    KINDS = 'other', 'face', 'eyes', 'hair', 'beard', 'scar', 'brows'
    def __init__(s, k, F, low, by, f):
        s.key, s.F, s.low, s.by, s.form = k, F, low, by, f; s.name = PC.text(F, 'EDID'); fl = F.get('DATA', [b'\0'])[0][:1] or b'\0'; s.flags = fl[0]; s.extra = bool(s.flags & 8); s.his = bool(s.flags & 2) and not s.flags & 4
        t = struct.unpack('<I', F['PNAM'][0])[0] if len(F.get('PNAM', [b''])[0]) == 4 else 0; s.kind = s.KINDS[t] if t < 7 else 'other'; s.model = bool(PC.text(F, 'MODL')); s.also = [PC.key(PC.link(struct.unpack('<I', v)[0], low)) for v in F.get('HNAM', []) if len(v) == 4]
        s.tri = {struct.unpack('<I', a)[0]: 'meshes\\' + b.rstrip(b'\0').decode('cp1252').replace('/', '\\').lower() for a, b in zip(F.get('NAM0', []), F.get('NAM1', [])) if len(a) == 4 and b.strip(b'\0')}
        s.set = PC.key(PC.link(struct.unpack('<I', F['TNAM'][0])[0], low)) if 'TNAM' in F and len(F['TNAM'][0]) == 4 else None; s.for_ = PC.key(PC.link(struct.unpack('<I', F['RNAM'][0])[0], low)) if 'RNAM' in F and F['RNAM'][0][:4] not in (b'', b'\0\0\0\0') else None
    def suits(s, p, race):
        "May this race wear it? A part without a list is for everybody."
        r = p.table('FLST').get(s.for_) if s.for_ else None; return not r or any(p.there(v, r[1]) == race for v in r[0].get('LNAM', []))


def folder(p, name=NAME, L=LIST): outside(p); return D.folder(p, name, L)
def crumb(d, L):
    "What is left when the very first list was cut off half way: folder() has made sure that there is nothing else in it."
    q = os.path.join(d, L + '.new')
    if os.path.isfile(q): os.remove(q); D.tidy(d); T._ls.clear()
def people(): return [n for n, q in json.load(open(W.HOUSE, encoding='utf-8'))['people'].items() if q.get('faces')]
def called(x):
    "A resident, by name or by number."
    P = people(); n = P[int(x) - 1] if x.isdigit() and 0 < int(x) <= len(P) else next((q for q in P if q.lower() == x.lower()), None)
    if not n: raise T.Stop(f'Nobody called "{x}". There are: {", ".join(P)}, or 1 to {len(P)}.')
    return n
def look_of(who):
    f = f'{LOOKS}/{who}.json'
    if not os.path.exists(f): raise T.Stop(f'data/looks/{who}.json is not here: the sheet that says how she looks. Bring the repository up to date first. Nothing was changed.')
    return json.load(open(f, encoding='utf-8'))


# ---------------------------------------------------------------- the presets
NOISE = re.compile(r"\b(presets?|females?|women|woman|race ?menu|racemenu|miggyluvs?|miggyluv s|all in one|aio|vr|se|ae|sse|high ?poly|hph|heads?|head ?mesh|sculpts?|exports?|exported|vampires?|kin|race|chargen|by|the|v ?\d+(?: \d+)*|\d+)\b")
SKIP = {'presets', 'chargen', 'plugins', 'skse', 'data', 'meshes', 'textures'}
KNOWN = 1, 3   # the versions of a .jslot this can read
def words(t): return re.sub(r'\s+', ' ', re.sub(r"[^a-z0-9]+", ' ', re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', t).lower())).strip()
def race_in(t):
    hit = [r for r, (_, x) in KINDS.items() if re.search(rf'\b(?:{x})\b', t)]; return hit[0] if len(hit) == 1 else None
def split(rel):
    "Whose preset it is and of which race, out of the names of the file and its folders: (her name, race or None, a vampire's)."
    q = [words(x) for x in re.split(r'[\\/]', os.path.splitext(rel)[0])]; q = q[-1:] + [x for x in q[-2::-1] if x not in SKIP]; race = next((r for r in map(race_in, q) if r), None); bare = lambda t: re.sub(r'\s+', ' ', NOISE.sub(' ', re.sub(r'\b(?:' + '|'.join(x for _, x in KINDS.values()) + r')\b', ' ', t))).strip()
    return next((bare(x) for x in q if bare(x)), q[0]), race, any(re.search(r'\bvampires?\b', x) for x in q[:2])
def gather(p, more=(), races=None):
    """Every preset on this PC: [dict(key: what it is called here, files, woman, race, home)]. Looked for where RaceMenu keeps them, in every mod that calls itself a preset mod (switched on or not: only the
    files are read), and where he says."""
    out = {}; F = {}; seen = set(); races = {k.lower(): v for k, v in (races or {}).items()}
    def take(home, top, d):
        for f in T.files(d):
            q = os.path.realpath(os.path.join(d, f)); e = os.path.splitext(f)[1].lower()
            if e in ('.jslot', '.nif', '.dds') and q not in seen and 'facegendata' not in f.lower(): seen.add(q); F.setdefault(home, []).append((e, os.path.relpath(os.path.join(d, f), top), q))
    for n, d in p.homes:
        c = T.ci(d, 'SKSE', 'Plugins', 'CharGen')
        if c and n not in (NAME, T.MOD): take(n, d, c)
    for n, d, on, k in W.folders(p):
        if k == 89150 or re.search(r'miggyluv|\bpresets?\b', words(n)): take(n + ('' if on else ' (switched off)'), d, d)
    for d in more:
        if not os.path.isdir(d): raise T.Stop(f'There is no folder {d}. Nothing was changed.')
        take(d, d, d)
    for home, L in F.items():
        at = lambda e: [(os.path.dirname(r).lower(), words(os.path.splitext(os.path.basename(r))[0]), r, q) for x, r, q in L if x == e]; nifs, pics, sets = at('.nif'), at('.dds'), at('.jslot'); used = set()
        def mate(A, x):   # the same name in the same folder; the same name anywhere, if there is only one; the same woman of the same race, if there is only one
            for test in (lambda a: a[:2] == x[:2], lambda a: a[1] == x[1], lambda a: split(a[2])[:2] == split(x[2])[:2]):
                hit = [a for a in A if test(a)]
                if len(hit) == 1: return hit[0]
        def put(x, files):
            w, r, v = split(x[2]); s = os.path.splitext(os.path.basename(x[2]))[0]; out.setdefault(s, []).append(dict(files=files, woman=w, race=r, vampire=v, home=home, rel=x[2]))
        for x in nifs:
            d, j = mate(pics, x), mate(sets, x)
            if not d and not j: continue   # a mesh of some other kind
            used |= {y[3] for y in (d, j) if y}; put(x, dict(nif=x[3], dds=d and d[3], jslot=j and j[3]))
        for x in sets:
            if x[3] not in used: put(x, dict(nif=None, dds=None, jslot=x[3]))
    C = []
    for s, L in out.items():
        for c in L:
            c['short'] = s; c['key'] = s if len(L) == 1 else (words(os.path.basename(os.path.dirname(c['rel']))) or c['home']) + '/' + s; r = races.get(c['key'].lower()) or races.get(s.lower())
            if r: c['race'] = r
            C.append(c)
    return sorted(C, key=lambda c: (c['woman'], c['race'] or '', c['key']))
def said_race(t):
    r = race_in(words(t)) or next((r for r in KINDS if r.lower() == t.lower().strip()), None)
    if not r: raise T.Stop(f'"{t}" is no race this knows. There are: {", ".join(n for n, _ in KINDS.values())}.')
    return r
def settings(path):
    "A .jslot: (its head parts as [(plugin, number)], the weight it was saved with, what is wrong with it)."
    try: J = json.loads(open(path, 'rb').read().decode('utf-8-sig')); A = J.get('actor') or {}; H = J.get('headParts') or []; w = A.get('weight')
    except (ValueError, AttributeError) as e: return [], None, f'its .jslot cannot be read ({type(e).__name__}: {str(e)[:80]})'
    v = (J.get('version') if isinstance(J.get('version'), dict) else {}).get('formatVersion')
    if not isinstance(v, int) or not KNOWN[0] <= v <= KNOWN[1]: return [], None, f'its .jslot is of version {v}, and only {KNOWN[0]} to {KNOWN[1]} are known here' if v is not None else 'its .jslot does not say of which version it is'
    if not H: return [], None, 'its .jslot names no head parts at all'
    out = []
    for h in H if isinstance(H, list) else ():
        m = re.fullmatch(r'\s*(.+?\.es[mpl])\s*\|\s*(?:0x)?([0-9a-fA-F]{1,8})\s*', str(h.get('formIdentifier', '')) if isinstance(h, dict) else '', re.I)
        if m: out.append((m[1], int(m[2], 16) & 0xFFFFFF))
    return out, float(w) if isinstance(w, (int, float)) and 0 <= w <= 100 else None, None


# ---------------------------------------------------------------- is a head whole?
def rims(V, F):
    "The open edges of a mesh, ring by ring, the longest first: [pairs of corners]. Corners on the same spot count as one."
    if not len(F): return []
    same = np.unique(np.round(V, 2), axis=0, return_inverse=True)[1].ravel(); G = same[F]; F = F[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]; A = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); u, at, c = np.unique(np.sort(same[A], 1), axis=0, return_index=True, return_counts=True); E, w = A[at[c == 1]], u[c == 1]; par = {}
    def top(a):
        while par.setdefault(a, a) != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b in w.tolist(): par[top(a)] = top(b)
    R = {}
    for e, (a, _) in zip(E, w.tolist()): R.setdefault(top(a), []).append(e)
    return sorted((np.array(r) for r in R.values() if len(r) > 5), key=lambda r: -len(r))
def away(P, A, B):
    "How far each point is from the nearest of these short lines."
    d = B - A; n = np.maximum((d * d).sum(1), 1e-12); out = np.empty(len(P), np.float32)
    for i in range(0, len(P), 20000): q = P[i:i + 20000, None] - A[None]; t = np.clip((q * d).sum(2) / n, 0, 1); out[i:i + 20000] = np.sqrt(((q - t[..., None] * d) ** 2).sum(2).min(1))
    return out
def along(q, E, n=4): t = (np.arange(n) + .5) / n; return (q['UV'][E[:, 0]][:, None] * (1 - t)[None, :, None] + q['UV'][E[:, 1]][:, None] * t[None, :, None]).reshape(-1, 2)
def neck_of(q):
    "The lower edge of a head."
    R = [e for e in rims(q['V'], q['F']) if abs(q['V'][e].mean((0, 1))[0]) < 1.5]; return min(R, key=lambda e: q['V'][e][..., 2].mean(), default=None)
class Bodies:
    "Her race's body as it is installed, thin and full, and where its neck ends."
    def __init__(s, L): s.L = L; s.got = {}; s.old = {}; s.hue = {}
    def skin(s, race):
        "The middling color of their faces, of up to three of the same women: L, a and b."
        if race not in s.hue:
            out = []
            for face in dict.fromkeys(f for q in s.L.P.values() for f in q['faces'] if f != 'true'):
                who = s.L.person(face)
                if not who or who['race'] != race or len(out) > 2: continue
                f = next((q for q in s.L.head(who) if q['kind'] == 4 and q.get('over') is not None), None); c = shown(s.L, f, f['over'][..., :3]) if f else None
                if c: out.append(c[0])
            s.hue[race] = np.median(out, 0) if out else None
        return s.hue[race]
    def women(s, race):
        "The middle one of three grown women of that race whom data/house.json borrows from: see built()."
        if race not in s.old:
            out = []
            for face in dict.fromkeys(f for q in s.L.P.values() for f in q['faces'] if f != 'true'):
                who = s.L.person(face)
                if not who or who['race'] != race or len([x for x in out if x]) > 2: continue
                S = s.L.head(who); [q.update(job=(lambda H: H[0].kind if H else '')(s.L.p.heads.get(q['name'].lower(), []))) for q in S]
                try: out.append(built(S))
                except (ValueError, IndexError, StopIteration, TypeError): pass
            out = [x for x in out if x]; s.old[race] = tuple(np.median(out, 0)) if out else None
        return s.old[race]
    def of(s, race):
        if race not in s.got:
            who = lambda w: dict(id=None, race=race, F=None, low=None, tint=None, weight=w); A, B = ([q for q in s.L.bare(who(w), set()) if 32 in q['slot']] for w in (0., 1.)); best = None
            for a, b in zip(A, B):
                for e in rims(b['V'], b['F']):
                    m = b['V'][e].mean((0, 1))
                    if abs(m[0]) < 3 and m[2] > 95 and (not best or m[2] > best[0]): best = m[2], a, b, e
            s.got[race] = best and best[1:]
        return s.got[race]
    def weigh(s, race, q, e):
        "[how far the edge of this head is off this body, for every weight from 0 to 100]"
        b = s.of(race)
        if not b: return None
        A, B, f = b; P = np.concatenate([q['V'][e[:, 0]], q['V'][e[:, 1]]]); return np.array([away(P, *(A['V'][f[:, k]] * (1 - w) + B['V'][f[:, k]] * w for k in (0, 1))).max() for w in np.linspace(0, 1, 101)])
OVERLAY = re.compile(r'\[s?ovl\d+\]', re.I)
def shown(L, f, a):
    "The front of a face as the game would tint it, without light: (its middling color in L, a and b; every bit of it; how big each bit is). a: its face picture."
    sk = L.image(f['tex'][0]) if f['tex'] and f['tex'][0] else None
    if sk is None: return None
    T_ = f['V'][f['F']]; n = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); s = np.linalg.norm(n, axis=1) / 2; c = T_.mean(1); up = np.einsum('ij,ij->i', n, f['N'][f['F']].mean(1)) < 0; n[up] *= -1; m = (n[:, 1] > .25 * np.maximum(2 * s, 1e-9)) & (c[:, 2] > f['V'][:, 2].min() + 3) & (s > 1e-6)
    if not m.any(): return None
    uv = f['UV'][f['F'][m]].mean(1); q = K.lab(K.soft(K.at(sk, uv)[:, :3], K.at(a, uv)[:, :3])); s = s[m]; o = [np.argsort(q[:, k]) for k in range(3)]; return np.array([q[i, k][np.searchsorted(np.cumsum(s[i]), s.sum() / 2)] for k, i in enumerate(o)]), q, s
def skins(p, part):
    "The pictures the head part itself would have, for the places skin is made of."
    r = p.table('TXST').get(part.set) if part.set else None
    if r: return {i: PC._s(PC.text(r[0], t)) for i, t in ((0, 'TX00'), (1, 'TX01'), (2, 'TX02'), (7, 'TX07')) if PC.text(r[0], t)}
    b = p.read('meshes\\' + PC.text(part.F, 'MODL')) if part.model else None
    try: S = [x for x in PC.shapes(b) if x['tex']] if b else []
    except Exception: S = []
    return {i: S[0]['tex'][i] for i in (0, 1, 2, 7) if S and i < len(S[0]['tex']) and S[0]['tex'][i]}
def built(S):
    "(how big the opening of her eyes is, how high they sit between chin and crown): a child has big eyes, low down. Next to the width of her face, so that the size of a head says nothing."
    f = Face(S); L = [f.lids[k] for k in (-1, 1)]; V = f.f['V'][:, 2]
    return None if any(x is None for x in L) else (float(np.mean([np.ptp(x[:, 0]) * np.ptp(x[:, 2]) for x in L])) / f.w ** 2, float((f.ez - f.chin[2]) / (V.max() - f.chin[2])))
def tell(c):
    k = f'{c["key"]} ({KINDS[c["race"]][0] if c["race"] else "which race?"}, "{c["home"]}")'
    if c['why']: return f'no    {k}: ' + '; '.join(c['why'])
    r = c['r']; plug = sorted({x.form[0] for x in c['own']} - set(PC.BASE)); return f'whole {k}: weight {r["weight"]:.0f}, neck {r["off"]:.2f} off and {r.get("apart", 0):.0f} in color, picture {r["size"]} {r["form"]}, parts from {", ".join(plug) or "the game itself"}' + ''.join(f'. {n[0].upper()}{n[1:]}' for n in c['note'])


# ---------------------------------------------------------------- who could have which
def wants(who): return [said_race(r) for r in look_of(who)['face']['races']]
def lent(p, who):
    "The women whose faces she borrows: {race: key of the record in the game}."
    M, R = p.ours; low = M + [T.ESP]; out = {}
    for i in range(6):
        k = next((p.there(v, low) for t, v in R.get(f'TM_Npc{who}{i}', (0, 0, 0, []))[3] if t == 'TPLT'), None); r = p.table('NPC_').get(k) if k else None
        if r and 'RNAM' in r[0]: out.setdefault(p.race_name(p.race_of(r[0], r[1])), k)
    return out
def head_of(c):
    "A checksum of the head itself: the same face can lie there under two names."
    if 'sum' not in c: c['sum'] = D.sha(open(c['files']['nif'], 'rb').read()) if c['files']['nif'] else c['key']
    return c['sum']
def share(C, picks):
    "One way to give every woman to one resident only: whoever has the fewest to choose from comes first, one each in turn. By race alone; nobody has looked at them."
    P = people(); out = {n: list(picks.get(n, [])) for n in P}; by = {c['key']: c for c in C}; gone = {x for L in out.values() for k in L if k in by for x in (by[k]['woman'], head_of(by[k]))}; free = lambda c: c['woman'] not in gone and head_of(c) not in gone
    for _ in range(MOST):
        for n in sorted(P, key=lambda n: (len({c['woman'] for c in C if not c['why'] and c['race'] in wants(n) and free(c)}), P.index(n))):
            if len(out[n]) >= MOST: continue
            c = next((c for r in wants(n) for c in C if not c['why'] and c['race'] == r and free(c)), None)
            if c: out[n].append(c['key']); gone |= {c['woman'], head_of(c)}
    return out
class Eyes(K.Look):
    "look.py's eyes, for heads that are not in the game yet: above the collar, like all pictures it makes."
    def head(s, who): return who['S'] if 'S' in who else super().head(who)
def pictures(L, C, each=24):
    P = people(); os.makedirs(K.OUT, exist_ok=True)
    for race in dict.fromkeys(c['race'] for c in C if not c['why']):
        who = next((n for n in P if race in wants(n)), None); A = [c for c in C if not c['why'] and c['race'] == race]
        for page in range(0, len(A) if who else 0, each):
            I = []
            for c in A[page:page + each]: over = np.asarray(PC.picture(open(c['files']['dds'], 'rb').read()).resize((512, 512)), np.float32) / 255; me = dict(id=(None, 0), race=c['race_key'], F=None, low=None, tint=c['r']['tone'], weight=c['r']['weight'] / 100, S=[dict(q, head=True, over=over if q['kind'] == 4 else None) for q in c['r']['keep']]); I.append(K.one_head(L, who, me, c['key'], 200, 230, extra=False))
            im = Image.new('RGB', (1600, 230 * -(-len(I) // 4))); [im.paste(q, (i % 4 * 400, i // 4 * 230)) for i, q in enumerate(I)]; f = f'{K.OUT}/presets-{race}-{page // each + 1}.png'; im.save(f); print('->', f)
def over(p, L, B, C, wanted):
    "All of them looked over, several at a time where the system can do that. One after the other they come out the same."
    global _one
    def _one(i): return judge(p, L, B, C[i], full=C[i]['race'] is None or C[i]['race'] in wanted)
    import multiprocessing as mp
    if len(C) > 3 and (os.cpu_count() or 1) > 1 and 'fork' in mp.get_all_start_methods():
        for k in ('RACE', 'NPC_', 'ARMO', 'ARMA', 'TXST', 'HDPT', 'FLST'): p.table(k)
        p.archives; p.heads
        for r in {c['race'] for c in C} & wanted: (lambda k: k and (B.of(k), B.women(k), B.skin(k)))(next((k for k, (F, *_) in p.table('RACE').items() if PC.text(F, 'EDID') == r), None))
        with mp.get_context('fork').Pool(min(4, os.cpu_count())) as q: return q.map(_one_, range(len(C)), 1)
    return [_one(i) for i in range(len(C))]
def _one_(i): return _one(i)
def see(p, names, more, races, pics=False, say=print):
    P = names or people(); wanted = {r for n in P for r in wants(n)}; C = gather(p, more, races); L = Eyes(p); B = Bodies(L)
    if not C: say('No presets were found: no .jslot, and no head (.nif) with a picture (.dds) beside it. Looked in SKSE/Plugins/CharGen of everything that is switched on, and in every mod that calls itself a preset mod. If they lie somewhere else: --from FOLDER'); return C
    if len(C) > 20: say(f'{len(C)} presets to look over, a few seconds each. Let it run.')
    C = over(p, L, B, C, wanted)
    for c in C:
        if c['race'] and c['race'] not in wanted: c['why'].append('nobody here is ' + KINDS[c['race']][0])
        say(tell(c))
    ok = [c for c in C if not c['why']]; say(f'{len(ok)} of {len(C)} are whole.')
    try: base = {n: lent(p, n) for n in P}
    except T.Stop: base = None; say(f'{T.ESP} is not installed yet, so nothing can be made yet. Looking works all the same.')
    for i, n in enumerate(people(), 1):
        if n not in P: continue
        A = [c for c in ok if c['race'] in wants(n) and (base is None or c['race'] in base[n])]; say(f'{i} {n} ({", ".join(KINDS[r][0] for r in wants(n))}): ' + (', '.join(c['key'] for c in A) or 'none. She keeps her borrowed faces'))
    if ok: twice = sorted({c['woman'] for c in ok if len({x['race'] for x in ok if x['woman'] == c['woman']}) > 1}); twice and say('The same name under two races, so the same woman, for one resident only: ' + ', '.join(twice))
    same = {}; [same.setdefault(head_of(c), []).append(c['key']) for c in ok]; [say('The same head under several names, so for one resident only: ' + ', '.join(q)) for q in same.values() if len(q) > 1]
    if pics and ok: pictures(L, C)
    return C


# ---------------------------------------------------------------- the choice
def store(p, d, was, **new):
    L_ = dict(was or dict(_='What tools/faces.py made here. It takes out these files and no others.', picks={}, races={}, more=[], faces=[], ids={}, files={}, sources={}, ours=None, lists=[])); L_.update(new); D.put(os.path.join(d, LIST), (json.dumps(L_, indent=1, ensure_ascii=False) + '\n').encode()); T._ls.clear(); return L_
def pick(p, who, files, more, races):
    d, was = folder(p); picks = dict((was or {}).get('picks', {})); known = {**(was or {}).get('races', {}), **races}; more = sorted({*(was or {}).get('more', []), *map(os.path.abspath, more)})
    if not who:
        for i, n in enumerate(people(), 1): print(f'{i} {n}: ' + (', '.join(picks.get(n, [])) or 'nothing picked'))
        C = gather(p, more, known); L = Eyes(p); B = Bodies(L); wanted = {r for n in people() for r in wants(n)}
        C = over(p, L, B, C, wanted); S = share([c for c in C if c['race'] in wanted], picks); print('\nOne way to share them out, by race alone. Nobody has looked at them: see the pictures first, and leave out whoever looks girlish.')
        for i, n in enumerate(people(), 1): print(f'  python tools/faces.py pick {i} ' + ' '.join(f'"{k}"' for k in S[n]) if S[n] else f'  {i}: none for her')
        return 0
    D.closed(p); who = called(who)
    if not files: raise T.Stop('Which presets? Say up to three, by the name of the file, or "none". Nothing was changed.')
    if files == ['none']:
        if who in picks: del picks[who]; store(p, d, was, picks=picks)
        print(f'{who}: nothing picked. "make" takes her made faces out'); return 0
    if len(files) > MOST: raise T.Stop(f'{MOST} at the most. Nothing was changed.')
    C = gather(p, more, known); L = Eyes(p); B = Bodies(L); out = []; mine = {}; heads = {}
    for f in files:
        f = re.sub(r'\.(jslot|nif|dds)$', '', f, flags=re.I); hit = [c for c in C if c['key'].lower() == f.lower()] or [c for c in C if c['short'].lower() == f.lower()] or [c for c in C if c['woman'] == words(f)]
        if len(hit) != 1: raise T.Stop(f'"{f}": ' + (f'several are called that: {", ".join(c["key"] for c in hit)}' if hit else 'there is no preset of that name. "see" lists them') + '. Nothing was changed.')
        c = judge(p, L, B, hit[0])
        if c['why']: raise T.Stop(f'"{c["key"]}" cannot be used: {"; ".join(c["why"])}. Nothing was changed.')
        if c['race'] not in wants(who): raise T.Stop(f'"{c["key"]}" is {KINDS[c["race"]][0]}, and she is {" or ".join(KINDS[r][0] for r in wants(who))}. Nothing was changed.')
        if head_of(c) in heads: raise T.Stop(f'"{c["key"]}" and "{heads[head_of(c)]}" are the same head, the same one twice. Nothing was changed.')
        out.append(c['key']); mine[c['woman']] = c['key']; heads[head_of(c)] = c['key']
    by = {c['key']: c for c in C}
    for n, L_ in picks.items():
        for k in L_:
            c = by.get(k) if n != who else None
            if c and c['woman'] in mine: raise T.Stop(f'"{mine[c["woman"]]}": a woman of that name is picked for {n} already ("{k}"). One name, one resident. Nothing was changed.')
            if c and head_of(c) in heads: raise T.Stop(f'"{heads[head_of(c)]}": that head is picked for {n} already, under the name "{k}". One face, one resident. Nothing was changed.')
    if len(set(out)) < len(out): raise T.Stop('The same one twice. Nothing was changed.')
    picks[who] = out; store(p, d, was, picks=picks, races=known, more=more); print(f'{who}: {", ".join(out)}. Now: python tools/faces.py make'); return 0


# ---------------------------------------------------------------- the head file
class Head:
    "A head file taken apart: shapes out, colors in, pictures changed. The shapes themselves are never bent."
    def __init__(s, b): s.n = nif.Nif.read(b); s.sch = nif.schema(); s.has = {}
    def shapes(s): return [(i, PC.name(s.n, b)) for i, (t, b) in enumerate(s.n.blocks) if 'TriShape' in t]
    def shader(s, name): i = next(i for i, n in s.shapes() if n.lower() == name.lower()); return s.n.blocks[s.n.blocks[i][1]['Shader Property']][1]
    def points(s, t, seen=()):
        "Does anything in a thing of this type point at another block?"
        if t not in s.has: s.has[t] = False; s.has[t] = any(f['type'] in ('Ref', 'Ptr') or f['template'] in ('Ref', 'Ptr') or (f['type'] in s.sch.struct and s.points(f['type'])) for f in s.sch.get(t))
        return s.has[t]
    def refs(s, t, d, f):
        "Every number in here that points at another block, through f(kind, number) -> the new number."
        def go(ty, tm, v):
            ty = tm if ty == '#T#' else ty
            if isinstance(v, list): return [go(ty, tm, x) for x in v]
            if ty in ('Ref', 'Ptr'): return f(ty, v)
            if ty in s.sch.struct and isinstance(v, dict) and s.points(ty): s.refs(ty, v, f)
            return v
        for q in s.sch.get(t):
            if q['name'] in d and (q['type'] in ('Ref', 'Ptr', '#T#') or q['type'] in s.sch.struct): d[q['name']] = go(q['type'], q['template'], d[q['name']])
    def only(s, names):
        "Take every shape out that isn't one of these, with all that hangs on it alone."
        want = {x.lower() for x in names}; out = set(); seen = set()
        for i, n in s.shapes():
            if n.lower() not in want or n.lower() in seen: out.add(i)
            seen.add(n.lower())
        for t, b in s.n.blocks:
            if b.get('Children') and out & set(b['Children']): b['Children'] = [c for c in b['Children'] if c not in out]; b['Num Children'] = len(b['Children'])
        live = set(); todo = [r for r in s.n.roots if r >= 0]
        while todo:
            i = todo.pop()
            if i in live: continue
            live.add(i); s.refs(s.n.blocks[i][0], s.n.blocks[i][1], lambda k, v: (todo.append(v) if k == 'Ref' and v >= 0 else None, v)[1])
        order = sorted(live); at = {i: k for k, i in enumerate(order)}; s.n.blocks = [s.n.blocks[i] for i in order]; s.n.roots = [at[r] for r in s.n.roots if r in at]
        for t, b in s.n.blocks: s.refs(t, b, lambda k, v: at.get(v, -1))
    def picture(s, name, places): x = s.n.blocks[s.shader(name)['Texture Set']][1]; L = list(x['Textures']); [L.__setitem__(i, v) for i, v in places.items() if i < len(L)]; x['Textures'] = L
    def pictures(s):   # with a drive letter or "data" in front the game finds nothing
        for t, b in s.n.blocks:
            if t == 'BSShaderTextureSet': b['Textures'] = [q if not q or re.match(r'textures\\', q, re.I) else PC._s(q) for q in b['Textures']]
    def title(s, name): b = s.n.blocks[s.n.roots[0]][1]; i = s.n.string(name); b['Name'] = {**b['Name'], 'Index': i} if isinstance(b['Name'], dict) else i


# ---------------------------------------------------------------- her colors, out of the words on her sheet
HAIR = [(r'white blonde|white', (222, 214, 200)), (r'sea black', (28, 35, 38)), (r'honey', (148, 100, 54)), (r'wheat', (192, 158, 104)), (r'black', (26, 23, 24)), (r'stone|like the rest', (120, 118, 111)), (r'silver|gr[ea]y', (150, 150, 150)), (r'red|copper|auburn', (122, 54, 30)), (r'blonde|fair|gold', (184, 150, 100)), (r'chestnut|brown', (86, 58, 38))]
BROWS = [(r'next to none|pale line', (178, 164, 154)), (r'white', (212, 206, 198)), (r'black', (30, 26, 26)), (r'cut|stone', (112, 110, 104)), (r'fair|blonde', (150, 118, 76)), (r'red|copper', (108, 56, 34)), (r'brown', (82, 57, 40)), (r'gr[ea]y', (128, 126, 124))]
EYES = [(r'sea.?glass', (140, 186, 172)), (r'silver', (176, 172, 198)), (r'gr[ea]y.?green', (146, 164, 142)), (r'crimson', (150, 14, 26)), (r'amber', (198, 142, 62)), (r'hazel', (122, 98, 54)), (r'stone|gr[ea]y', (126, 124, 118)), (r'red', (172, 28, 20)), (r'green', (92, 128, 74)), (r'blue', (92, 128, 164)), (r'violet', (126, 98, 160)), (r'brown', (84, 54, 34)), (r'black', (30, 26, 26))]
LIPS = [(r'her own|beeswax|gloss', None), (r'bone rose', (192, 142, 132)), (r'cold rose', (178, 120, 134)), (r'charcoal', (62, 55, 57)), (r'black.?red|nearly black', (62, 14, 22)), (r'blue.?gr[ea]y|gr[ea]y.?blue|pale blue', (112, 128, 142)), (r'stone', 'skin'), (r'rose', (184, 120, 120)), (r'red', (140, 34, 34)), (r'brown', (128, 80, 66))]
PAINT = [(r'line along the upper lid', dict(at='upper', width=.011, much=.85, colour=(24, 20, 22))), (r'line all round the eye', dict(at='round', width=.022, much=.95, colour=(16, 13, 15))), (r'smoke at the lids', dict(at='smoke', width=.075, much=.6, colour=(38, 24, 30)))]
BY_HAND = [(r'white lashes', 'white lashes'), (r'gloss|beeswax', 'the gloss on her lips'), (r'wet (?:light|sheen)', 'the wet light')]   # a face picture has color and nothing else
def of(table, text): return next((c for r, c in table if re.search(r, text, re.I)), 0)
def colours(sheet):
    "(hair, brows, eyes, lips) as numbers. None: leave as they are. Stops at a word it doesn't know, because guessing is worse."
    f = sheet['face']; out = [of(t, w) for t, w in ((HAIR, sheet['hair']), (BROWS, f['brows']), (EYES, f['eyes']), (LIPS, f['lips']))]; lost = [w for c, w in zip(out, (sheet['hair'], f['brows'], f['eyes'], f['lips'])) if c == 0]
    if lost: raise T.Stop(f'No color is known for "{lost[0]}". Add the word to the tables in tools/faces.py. Nothing was changed.')
    return out


# ---------------------------------------------------------------- painting: on the face, not on the picture of it
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def seen(skin, tint): return skin * skin + 2 * tint * skin * (1 - skin)                                    # what the game makes of a face picture over a skin
def tint_for(want, skin): return np.clip((want - skin * skin) / np.maximum(2 * skin * (1 - skin), 1e-3), 0, 1)   # and the other way round
def spread(q, n):
    """Where on her every spot of the picture lies: (positions [n, n, 3], which spots are used, which are used twice in places far apart)."""
    P = np.zeros((n, n, 3), np.float32); on = np.zeros((n, n), bool); two = np.zeros((n, n), bool); U = q['UV'][q['F']] * n - .5; X = q['V'][q['F']].astype(np.float32)
    for (a, b, c), x in zip(U, X):
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c) - .5).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c) + .5).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, n - 1), min(y1, n - 1); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if x1 < x0 or y1 < y0 or abs(d) < 1e-9: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); u = ((gx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (gy - a[1])) / d; v = ((b[0] - a[0]) * (gy - a[1]) - (gx - a[0]) * (b[1] - a[1])) / d; m = (u > -.02) & (v > -.02) & (u + v < 1.02)
        if not m.any(): continue
        p = x[0] + u[m][:, None] * (x[1] - x[0]) + v[m][:, None] * (x[2] - x[0]); r, k = gy[m], gx[m]; old = on[r, k]; far = old & (np.linalg.norm(P[r, k] - p, axis=1) > .6); two[r[far], k[far]] = True; new = ~old; P[r[new], k[new]] = p[new]; on[r, k] = True
    return P, on, two
class Face:
    """Where things are on a head, worked out from its shapes. Lengths are in face widths, x goes to her right, z up, as on the sheets."""
    def __init__(s, S):
        f = s.f = next(q for q in S if q['job'] == 'face' and q['kind'] == 4); V, F = f['V'], f['F']; s.C = V[F].mean(1); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); g *= np.where((g * f['N'][F].mean(1)).sum(1, keepdims=True) < 0, -1, 1); s.N = g
        E = np.concatenate([q['V'] for q in S if q['job'] == 'eyes' and (q['kind'] == 16 or 'eye' in q['name'].lower())] or [q['V'] for q in S if q['job'] == 'eyes']); s.eye = {k: (lambda e: np.array([(e[:, 0].min() + e[:, 0].max()) / 2, e[:, 1].max(), (e[:, 2].min() + e[:, 2].max()) / 2]))(E[E[:, 0] * k > .3]) for k in (-1, 1)}
        ey, ez = s.eye[1][1], (s.eye[1][2] + s.eye[-1][2]) / 2; apart = s.eye[1][0] - s.eye[-1][0]; m = (abs(V[:, 2] - ez) < 1.2) & (V[:, 1] < ey - .2) & (V[:, 1] > ey - 4.5); w = 2 * np.percentile(abs(V[m, 0]), 95) if m.sum() > 5 else 0; s.w = w = float(np.clip(w, 1.85 * apart, 2.7 * apart)); s.y0 = ey - .5 * w; s.ez = ez
        mid = lambda lo, hi, x=.07: V[(abs(V[:, 0]) < x * w) & (V[:, 2] > lo) & (V[:, 2] < hi) & (V[:, 1] > s.y0)]
        n = mid(ez - .62 * w, ez - .12 * w); s.nose = n[n[:, 1].argmax()] if len(n) else np.array([0, ey + .1 * w, ez - .35 * w]); R = [e for e in rims(V, F)]; c = [V[e].mean((0, 1)) for e in R]; s.neck = min((V[e][..., 2].max() for e, q in zip(R, c) if abs(q[0]) < 1.5 and q[2] < s.nose[2] - .4 * w), default=V[:, 2].min())
        s.mouth = next((e for e, q in zip(R, c) if abs(q[0]) < .08 * w and s.nose[2] - .4 * w < q[2] < s.nose[2] - .02 * w and q[1] > s.y0), None); s.lids = {k: s.opening(k, [q for q in S if q['job'] == 'eyes' and q['kind'] == 16]) for k in (-1, 1)}
        if s.mouth is not None: M = V[s.mouth].reshape(-1, 3); s.lip = np.array([0, M[:, 1].max(), np.median(M[:, 2])]); s.half = float(np.ptp(M[:, 0])) / 2; s.seam = V[s.mouth[:, 0]], V[s.mouth[:, 1]]
        else:   # no opening in the mesh: teeth and tongue lie right behind the lips
            M = np.concatenate([q['V'] for q in S if q['job'] == 'other' and 'mouth' in q['name'].lower()] or [np.zeros((0, 3))]); s.half = .17 * w
            if len(M): m = M[M[:, 1] > np.percentile(M[:, 1], 85)]; s.lip = np.array([0, m[:, 1].max(), m[:, 2].mean()]); a = [s.front(x, s.lip[2])[0] for x in np.linspace(-s.half, s.half, 13)]; s.seam = np.array(a[:-1]), np.array(a[1:])
            else: s.lip = np.array([0, s.nose[1], s.nose[2] - .19 * w]); s.seam = None
        ch = mid(s.lip[2] - .36 * w, s.lip[2] - .13 * w); s.chin = ch[ch[:, 1].argmax()] if len(ch) else s.lip - (0, 0, .24 * w); B = [q['V'] for q in S if q['job'] == 'brows']; B = np.concatenate(B) if B else np.zeros((0, 3)); s.brow = {k: (lambda b: b.mean(0) if len(b) else s.eye[k] + (0, 0, .11 * w))(B[B[:, 0] * k > .1]) for k in (-1, 1)}
    def opening(s, k, eyes, n=160):
        "The line where the lids meet the eye, seen from in front. The mesh itself goes on behind it, so its own edge is no help."
        c, w = s.eye[k], .2 * s.w; Y = []
        for A in ([s.f], eyes):
            z = np.full((n, n), -1e9)
            for q in A:
                X = q['V'][q['F']]; m = (abs(X[..., 0].mean(1) - c[0]) < 1.2 * w) & (abs(X[..., 2].mean(1) - c[2]) < 1.2 * w) & (X[..., 1].mean(1) > s.y0)
                for t in X[m]:
                    a = (t[:, [0, 2]] - (c[0] - w, c[2] - w)) / (2 * w) * n - .5; lo = np.maximum(np.ceil(a.min(0)).astype(int), 0); hi = np.minimum(np.floor(a.max(0)).astype(int), n - 1); u, v = a[1] - a[0], a[2] - a[0]; d = u[0] * v[1] - v[0] * u[1]
                    if (hi < lo).any() or abs(d) < 1e-9: continue
                    gx, gz = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); x, y = gx - a[0][0], gz - a[0][1]; p, r = (x * v[1] - v[0] * y) / d, (u[0] * y - x * u[1]) / d; i = (p > -1e-3) & (r > -1e-3) & (p + r < 1.001); z[gz[i], gx[i]] = np.maximum(z[gz[i], gx[i]], t[0, 1] + p[i] * (t[1, 1] - t[0, 1]) + r[i] * (t[2, 1] - t[0, 1]))
            Y.append(z)
        from scipy import ndimage as N
        L, m = N.label((Y[1] > Y[0]) & (Y[1] > -1e8)); size = np.bincount(L.ravel())[1:]
        if not m or size.max() < .015 * n * n: return None
        on = L == size.argmax() + 1; z, x = np.nonzero(on & ~N.binary_erosion(on)); return np.c_[c[0] - w + (x + .5) / n * 2 * w, Y[1][z, x], c[2] - w + (z + .5) / n * 2 * w]
    def front(s, x, z): c = s.C; m = np.flatnonzero(c[:, 1] > s.y0 - .15 * s.w); k = m[np.argmin((c[m, 0] - x) ** 2 + (c[m, 2] - z) ** 2)]; return s.on(k)
    def round(s, az, z):
        "The spot on her skin at this height, so many degrees round from the front, her right first."
        c = s.C; r = np.hypot(c[:, 0], c[:, 1] - s.y0); a = np.degrees(np.arctan2(c[:, 0], c[:, 1] - s.y0)); m = np.flatnonzero(abs(c[:, 2] - z) < .06 * s.w); m = m if len(m) else np.arange(len(c)); d = abs(a[m] - az); m = m[d < d.min() + 4]; return s.on(m[np.argmax(r[m] - abs(c[m, 2] - z) * .5)])
    def on(s, k): c = s.C[k]; m = np.linalg.norm(s.C - c, axis=1) < .07 * s.w; n = s.N[m].sum(0); n = n / max(np.linalg.norm(n), 1e-9); return c, n
    def place(s, at):
        side = -1 if at.endswith('_left') else 1; k = at.rsplit('_', 1)[0] if at.endswith(('_left', '_right')) else at; e = s.eye[side]
        if k == 'brow': return s.front(s.brow[side][0], s.brow[side][2])
        if k == 'eye': return s.front(e[0], e[2] + .05 * s.w)
        if k == 'cheek': return s.front(side * .27 * s.w, s.nose[2] + .3 * (s.ez - s.nose[2]))
        if k == 'temple': return s.round(side * 62, s.brow[side][2])
        if k == 'jaw': return s.round(side * 62, s.lip[2])
        if at == 'nose_bridge': return s.front(0, s.nose[2] + .6 * (s.ez - s.nose[2]))
        q = {'nose_tip': s.nose, 'mouth': s.lip, 'chin': s.chin}.get(at)
        if q is None: raise T.Stop(f'No place on a face is called "{at}". Nothing was changed.')
        return s.front(q[0], q[2])
class Paint:
    "Her face picture, painted once, from the untouched one."
    def __init__(s, face, tint, skin, seed):
        n = s.n = len(tint); s.face, s.skin, s.seed = face, np.clip(skin, .02, .98), seed; P, on, two = spread(face.f, n); s.two = float((two & on).sum() / max(on.sum(), 1)); on &= ~two; s.old = tint; s.y, s.x = np.nonzero(on); s.P = P[s.y, s.x]; s.K = s.skin[s.y, s.x]; s.was = seen(s.K, tint[s.y, s.x]); s.now = s.was.copy(); s.low = ss(s.P[:, 2], face.neck + .05 * face.w, face.neck + .2 * face.w); s.done = []; s.not_ = []
    def near(s, c, r): return np.flatnonzero(((s.P - c.astype(np.float32)) ** 2).sum(1) < (r * s.face.w) ** 2)
    def lay(s, i, much, colour): a = (much * s.low[i])[:, None].astype(np.float32); s.now[i] = s.now[i] * (1 - a) + np.asarray(colour, np.float32) * a
    def noise(s, k, u, v, cell):   # clouds on her skin, the same every time
        g = np.random.default_rng(k).random((64, 64)).astype(np.float32); u, v = u / cell + 32, v / cell + 32; a, b = np.floor(u).astype(int), np.floor(v).astype(int); f, h = ss(u - a, 0, 1), ss(v - b, 0, 1); G = lambda i, j: g[i % 64, j % 64]; return (G(a, b) * (1 - f) + G(a + 1, b) * f) * (1 - h) + (G(a, b + 1) * (1 - f) + G(a + 1, b + 1) * f) * h
    def mark(s, m, k):
        "One mark from her sheet. Its middle is a place on her face; from there on it is measured along the skin."
        c, n = s.face.place(m['at']); w = s.face.w; u = np.cross(n, (0, 0, 1.)); u /= max(np.linalg.norm(u), 1e-6); v = np.cross(u, n); ox, oz = m.get('off', (0, 0)); sx, sz = m.get('spread', (.05, .05)); run = m.get('run'); reach = 1.6 * max(sx, sz) if not run else max(map(abs, run)) + 3 * m['width']; reach = max(reach, 3 * m.get('size', 0) if not isinstance(m.get('size'), list) else 0)
        if ox or oz: q = c + (u * ox + v * oz) * w; j = s.near(q, .06); c = s.P[j[np.argmin(((s.P[j] - q) ** 2).sum(1))]].astype(float) if len(j) else q
        i = s.near(c, reach + .02)
        if not len(i): s.not_.append(f'{m["kind"]} at {m["at"]}: that place is not in the picture'); return
        d = (s.P[i] - c) / w; a, b, deep = d @ u, d @ v, abs(d @ n); px = math.sqrt(math.pi * min(reach + .02, .06) ** 2 / max(len(s.near(c, min(reach + .02, .06))), 1)); r = np.random.default_rng([s.seed, k]); much = m['much']; col = np.array(m['colour']) / 255; near = (deep < .5 * reach + .04).astype(float); e = np.hypot(a / sx, b / sz); kind = m['kind']
        if kind in ('scar', 'line'):
            x0, y0, x1, y1 = run; t = np.clip(((a - x0) * (x1 - x0) + (b - y0) * (y1 - y0)) / max((x1 - x0) ** 2 + (y1 - y0) ** 2, 1e-9), 0, 1); half = max(m['width'] / 2, 1.1 * px); thin = .45 + .55 * np.sin(np.pi * np.clip(t, .04, .96)) ** .5 if kind == 'scar' else 1.; q = np.hypot(a - x0 - t * (x1 - x0), b - y0 - t * (y1 - y0)) + .25 * half * (s.noise([s.seed, k, 1], a, b, 2.2 * half) - .5)
            if kind == 'scar': s.lay(i, .45 * much * near * ss(q, .6 * half * thin, half * thin) * (1 - ss(q, 1.2 * half * thin, 2.2 * half * thin)), s.now[i] * (.72, .62, .6))   # a thin dark edge, and the light line in it: that reads as a scar
            s.lay(i, much * near * (1 - ss(q, .5 * half * thin, 1.25 * half * thin)), col)
        elif kind == 'mole': q = np.hypot(a, b) * (1 + .15 * np.sin(3 * np.arctan2(b, a) + 1)); half = max(m['size'] / 2, 1.2 * px); s.lay(i, much * near * (1 - ss(q, .6 * half, 1.25 * half)), col)
        elif kind == 'freckles':
            lo, hi = m['size']; g = np.zeros(len(i))
            for _ in range(m['count']):
                x, y = r.normal(0, (sx / 2, sz / 2)); half = max(r.uniform(lo, hi) / 2, 1.05 * px); g = np.maximum(g, r.uniform(.45, 1) * (1 - ss(np.hypot((a - x) * r.uniform(.85, 1.15), b - y), .5 * half, 1.3 * half)))
            s.lay(i, much * near * g, col)
        elif kind == 'smudge': s.lay(i, much * near * (1 - ss(e * (1.25 - .5 * s.noise([s.seed, k], a, b, .012)), .25, 1.05)) * (.6 + .4 * s.noise([s.seed, k, 2], a, b, .005)), col)
        elif kind == 'frost': s.lay(i, much * near * (1 - ss(e, .2, 1.)) * (.35 + .65 * ss(s.noise([s.seed, k], a, b, max(.004, 1.5 * px)), .35, .75)), col)
        elif kind == 'scales':
            cell = max(.013, 5 * px); row = np.floor(b / (cell * .6)); q = np.hypot((a / cell + .5 * (row % 2)) % 1 - .5, (b / cell - row * .6) - .75); s.lay(i, much * near * (1 - ss(e, .35, 1.)) * (.35 + .65 * (1 - ss(q, .35, .62))), col); s.lay(i, .5 * much * near * (1 - ss(e, .35, .9)) * ss(q, .5, .62) * (1 - ss(q, .68, .85)), s.now[i] * .6)
        elif kind == 'chisel': g = (a * .8 + b * .6) / max(.011, 5 * px) + .8 * s.noise([s.seed, k], a, b, .03); s.lay(i, much * near * (1 - ss(e, .5, 1.)) * ss(abs(g % 1 - .5), .22, .42) * ss(s.noise([s.seed, k, 3], b - .75 * a, a, .018), .25, .55), col)
        else: s.not_.append(f'{kind} at {m["at"]}: nobody has taught this tool to paint one'); return
        s.done.append(f'{kind} at {m["at"]}')
    def lips(s, colour):
        if colour is None: return
        f = s.face
        if f.seam is None: s.not_.append('her lips: no mouth was found'); return
        i = s.near(f.lip, f.half / f.w + .12); d = away(s.P[i], *map(np.float32, f.seam)) / f.w; L = K.lab(s.was[i]); red = L[:, 1]; core, round_ = d < .018, (d > .085) & (d < .13); m = 1 - ss(d, .036, .062)
        if core.any() and round_.any() and (gap := np.median(red[core]) - np.median(red[round_])) > 2.5: m = m * ss((red - np.median(red[round_])) / gap, .2, .6)   # where the skin has lips painted on it, those say where the lips end
        base = np.median(s.was[i][core], 0) if core.any() else np.median(s.was[i], 0); to = np.median(s.was[i][round_], 0) if colour == 'skin' and round_.any() else base if colour == 'skin' else np.array(colour) / 255; s.now[i] = s.now[i] * (1 - m[:, None] * s.low[i][:, None]) + np.clip(s.was[i] * (1 - .85) + .85 * s.was[i] / np.maximum(base, .02) * to, 0, 1) * m[:, None] * s.low[i][:, None]; s.done.append('her lips')
    def makeup(s, text):
        for r, x in PAINT:
            if not re.search(r, text, re.I): continue
            for k in (-1, 1):
                e = s.face.lids[k]
                if e is None: s.not_.append(f'{r}: the edge of the {"left" if k < 0 else "right"} lid was not found'); continue
                i = s.near(s.face.eye[k], .25); q = s.P[i]; line = lambda p: (lambda lo, hi: lo[2] + (p[:, 0] - lo[0]) / max(hi[0] - lo[0], 1e-6) * (hi[2] - lo[2]))(e[e[:, 0].argmin()], e[e[:, 0].argmax()]); e = e if x['at'] == 'round' else e[e[:, 2] >= line(e) - .01]; over = 1. if x['at'] == 'round' else ss(q[:, 2] - line(q), -.03, .1)
                from scipy.spatial import cKDTree
                d, j = cKDTree(e[:, [0, 2]]).query(q[:, [0, 2]]); d = d / s.face.w; near = abs(q[:, 1] - e[j, 1]) < .12 * s.face.w; m = 1 - ss(d, 0, x['width']) if x['at'] == 'smoke' else 1 - ss(d, .45 * x['width'], x['width']); s.lay(i, x['much'] * m * over * near, np.array(x['colour']) / 255)
            s.done.append(r)
        s.not_ += [f'{n}: a face picture holds color and nothing else' for r, n in BY_HAND if re.search(r, text, re.I)]
    def out(s):
        a = s.old.copy(); ch = abs(s.now - s.was).max(1) > 1e-4; t = tint_for(s.now[ch], s.K[ch]); a[s.y[ch], s.x[ch]] = t; return a
def dds(a):
    "A picture file (BC7, all its smaller sizes made from the painted one) out of colors from 0 to 1. Without the packer: not packed."
    try: import etcpak
    except ImportError: etcpak = None
    m = np.dstack([a[..., :3], np.ones(a.shape[:2], a.dtype)]).astype(np.float32); n = len(m); out = []
    while True:
        b = D.to8(m); k = len(b)
        if etcpak: q = np.pad(b, ((0, -k % 4), (0, -k % 4), (0, 0)), 'edge').copy(order='C'); out.append(etcpak.compress_bc7(q.tobytes(), len(q), len(q)))
        else: out.append(b[..., [2, 1, 0, 3]].tobytes())
        if k == 1: break
        m = m.reshape(k // 2, 2, k // 2, 2, 4).mean((1, 3))
    fmt = (4, b'DX10', 0, 0, 0, 0, 0) if etcpak else (0x41, b'\0' * 4, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)
    return struct.pack('<4sIIIIIII44xII4sIIIIIIIIII', b'DDS ', 124, 0xA1007, n, n, len(out[0]), 0, len(out), 32, *fmt, 0x401008, 0, 0, 0, 0) + (struct.pack('<5I', 98, 3, 0, 1, 0) if etcpak else b'') + b''.join(out)
def sized(a, n): return a if a.shape[:2] == (n, n) else np.clip(np.dstack([np.asarray(Image.fromarray(np.ascontiguousarray(a[..., k], np.float32)).resize((n, n), Image.BICUBIC)) for k in range(3)]), 0, 1)
def painted(L, S, pic, sheet, who, k):
    "-> (her face picture, painted; what was painted; what could not be)"
    t = D.Dds(pic); a = t.rgba(0)[:t.H, :t.W, :3] / np.float32(255); f = sheet['face']; n = 1 << int(round(math.log2(np.clip(t.W, 1024 if f['marks'] else 256, 2048)))); a = sized(a, n); face = Face(S); skin = L.image(face.f['tex'][0], n); s = Paint(face, a, sized(skin[..., :3], n), int(D.sha(f'{who}{k}'.encode())[:8], 16))
    if s.two > .05: return dds(a), [], [f'nothing painted: {s.two:.0%} of the picture is used in two places at once']
    s.lips(colours(sheet)[3]); s.makeup(f['makeup'] + '; ' + f['lips']); [s.mark(m, i) for i, m in enumerate(f['marks'])]; return dds(s.out()), s.done, list(dict.fromkeys(s.not_))
def irises(L, S, colour, dull=False):
    "The same eyes in her color: only what lies in the ring of the iris, on the picture this very shape wears. -> [(shape, picture file)]"
    out = []
    for q in S:
        if q['job'] != 'eyes' or q['kind'] != 16 or not q['tex'][0]: continue
        im = L.image(q['tex'][0], 1024)
        if im is None: continue
        n = 1 << int(round(math.log2(max(im.shape[:2])))); a = sized(im[..., :3], n); R = np.full((n, n), 9., np.float32); V = q['V']
        for k in (-1, 1):
            F = q['F'][V[q['F']][:, :, 0].mean(1) * k > 0]
            if not len(F): continue
            P, on, _ = spread(dict(V=V, UV=q['UV'] - np.floor(q['UV'].min(0)), F=F), n); e = V[np.unique(F)]; pole = np.array([(e[:, 0].min() + e[:, 0].max()) / 2, e[:, 1].max(), (e[:, 2].min() + e[:, 2].max()) / 2]); R[on] = np.minimum(R[on], np.linalg.norm(P[on] - pole, axis=1))
        lum = a.mean(2); b = np.arange(0, .9, .03); g = np.array([lum[(R >= x) & (R < x + .03)].mean() if ((R >= x) & (R < x + .03)).any() else np.nan for x in b]); s = np.nan_to_num(np.diff(g)); edge = lambda lo, hi, dflt: (lambda m: b[m[np.argmax(s[m])] + 1] if len(m) and s[m].max() > .04 else dflt)(np.flatnonzero((b[:-1] >= lo) & (b[:-1] < hi))); outer, inner = edge(.27, .7, .42), edge(.05, .24, .16)
        m = ss(R, inner - .03, inner + .02) * (1 - ss(R, outer - .05, outer + .02)); on = m > .5
        if on.sum() < 12: continue
        A = D.lab(a); to = D.lab(np.float32(colour) / 255); mean = A[on].mean(0); l = np.clip(A[..., 0] + .75 * (to[0] - mean[0]), 0, 100); k = np.clip(np.sqrt(np.maximum(l, 0) / max(to[0], 1)), .4, 1.25); new = D.unlab(np.dstack([l, to[1] * k + .15 * (A[..., 1] - mean[1]), to[2] * k + .15 * (A[..., 2] - mean[2])])); out.append((q['name'], dds(np.clip(a * (1 - m[..., None]) + new * m[..., None], 0, 1))))
    return out
def twice(p, key):
    "How much stronger a hair color stands in a finished head than in its record. Measured on the woman whose face she borrows, because nothing but the game says so. About 2."
    try:
        F, low, by, f = p.table('NPC_')[key]; r = p.table('CLFM')[p.there(F['HCLF'][0], low)]; c = np.array(struct.unpack('<3B', r[0]['CNAM'][0][:3])) / 255; b = p.read(f'meshes\\actors\\character\\facegendata\\facegeom\\{f[0].lower()}\\{f[1]:08x}.nif'); t = [np.array(q['tint']) for q in PC.shapes(b) if q['kind'] == 6 and q['tint']]; v = float((t[0].sum()) / c.sum()); return v if 1.5 < v < 2.5 else 2.
    except (KeyError, TypeError, IndexError, ValueError, struct.error, ZeroDivisionError): return 2.


# ---------------------------------------------------------------- the plugin
WORN = dict(link=set('RNAM SNDD ONAM NAM0 NAM1 NAM2 NAM3 MODL'.split()), swap=set('MO2S MO3S MO4S MO5S'.split()), plain=set('EDID BOD2 BODT DNAM MOD2 MOD3 MOD4 MOD5 MO2T MO3T MO4T MO5T'.split()))   # what stands in a record that says how a piece of clothing is worn
def record(p, plugin, k):
    "One record of clothing as this plugin writes it: (flags, fields, version, whose masters its numbers count in)."
    M, R = raw(p.where[plugin.lower()][0], ('ARMA',)); low = M + [plugin]; return next((fl, F, v, low) for i, (_, fl, F, v) in R.items() if PC.key(PC.link(i, low)) == k)
KEEP = 'OBND ACBS VTCK RNAM WNAM AIDT CNAM DATA DNAM PNAM HCLF NAM5 NAM6 NAM7 NAM8 QNAM NAM9 NAMA'.split(); LINKS = {'VTCK', 'RNAM', 'WNAM', 'CNAM'}
class Local:
    """The small plugin on this PC: a whole woman for each made face, whom nobody ever meets, and our own records changed in one thing only: whose looks they borrow, and the list that says how many there are.
    It has the masters of our own plugin in the same order and then our own, so that every number inside a record of ours stays right as it stands. faces=False: with nothing of ours in it, which works before our mod is installed."""
    def __init__(s, p, ids, faces=True): s.p = p; s.M, s.R = p.ours if faces else ([], {}); s.base = [T.ESP] if faces else []; s.ids = ids; s.rec = {k: [] for k in ('NPC_', 'FLST', 'ARMA', 'CLFM')}; s.need = set()
    def own(s, e): s.ids.setdefault(e, max([0x7FF, *s.ids.values()]) + 1); return ESP.lower(), s.ids[e]
    def add(s, kind, form, flags, F, version=44): s.rec[kind].append((form, flags, F, version)); s.need |= {form[0], *(x[0] for _, v in F for x in (v if isinstance(v, list) else [v]) if isinstance(x, tuple))}; return form
    def hair(s, who, colour): e = f'TML_Hair_{who}'; return next((f for f, _, F, _ in s.rec['CLFM'] if F[0][1] == e.encode() + b'\0'), None) or s.add('CLFM', s.own(e), 0, [('EDID', e.encode() + b'\0'), ('CNAM', bytes((*colour, 0))), ('FNAM', struct.pack('<I', 0))])
    def woman(s, who, slot, base, parts, weight, tone, hair):
        F, low, by, f = s.p.table('NPC_')[base]; e = f'TML_Face_{who}_{slot}'; out = [('EDID', e.encode() + b'\0')]
        for t in KEEP:
            v = F.get(t, [None])[0]
            if t == 'ACBS': v = bytearray((v or b'').ljust(24, b'\0')[:24]); struct.pack_into('<I', v, 0, struct.unpack_from('<I', v)[0] & 0x80010 | 1); struct.pack_into('<H', v, 18, 0); out.append((t, bytes(v)))   # a woman, and nobody's copy
            elif t == 'PNAM': out += [(t, x.key) for x in parts]
            elif t == 'HCLF': out.append((t, hair))
            elif t == 'NAM7': out.append((t, struct.pack('<f', weight)))
            elif t == 'QNAM': out.append((t, struct.pack('<3f', *map(float, tone))))
            elif v is not None: v = s.p.there(v, low) if t in LINKS else v; out += [(t, v)] if v is not None else []
        return s.add('NPC_', s.own(e), 0, out)
    def lend(s, who, slot, form):
        i, kind, fl, F = s.R[f'TM_Npc{who}{slot}']
        if sum(t == 'TPLT' for t, _ in F) != 1: raise T.Stop(f'TM_Npc{who}{slot} borrows nobody\'s looks, so there is nothing to change in it. Is the installed mod the newest one? Nothing was changed.')
        s.add('NPC_', (T.ESP.lower(), i), fl, [(t, form if t == 'TPLT' else v) for t, v in F])
    def count(s, who, n): i, kind, fl, F = s.R[f'TM_Made{who}']; s.add('FLST', (T.ESP.lower(), i), fl, [(t, v) for t, v in F if t != 'LNAM'] + [('LNAM', (T.ESP.lower(), s.R[f'TM_Npc{who}{FIRST + k}'][0])) for k in range(n)])
    def reach(s, k, race):
        """One record of clothing as the plugin that wins has it, byte for byte, and one race more at the end of its list of further races. A field this doesn't know could hold a number that counts in other masters:
        then nothing is made. -> a checksum of what was copied"""
        by = s.p.table('ARMA')[k][2]; fl, F, ver, low = record(s.p, by, k); out = []
        for t, v in F:
            if t in WORN['link'] and len(v) == 4: v = s.p.there(v, low) or v
            elif t in WORN['swap']:
                q = [v[:4]]; o = 4
                for _ in range(struct.unpack_from('<I', v)[0]): n = struct.unpack_from('<I', v, o)[0]; q += [v[o:o + 4 + n], s.p.there(v[o + 4 + n:o + 8 + n], low) or v[o + 4 + n:o + 8 + n], v[o + 8 + n:o + 12 + n]]; o += 12 + n
                if o != len(v): raise ValueError(f'its list of other pictures ({t}) is not whole')
                v = q
            elif t not in WORN['plain']: raise ValueError(f'there is something in its record that is not known here ({t})')
            out.append((t, v))
        i = next((len(out) - i for i, (t, _) in enumerate(reversed(out)) if t == 'MODL'), next((i for i, (t, _) in enumerate(out) if t in ('SNDD', 'ONAM')), len(out))); s.add('ARMA', k, fl, out[:i] + [('MODL', race)] + out[i:], ver); return D.sha(repr((low, F)).encode())
    def worn(s, keys): i, kind, fl, F = s.R[REACH]; s.add('FLST', (T.ESP.lower(), i), fl, [(t, v) for t, v in F if t != 'LNAM'] + [('LNAM', k) for k in keys])
    def write(s, light=False):
        first = [m.lower() for m in s.M + s.base]; rest = [m for m in s.p.active if m.lower() in s.need and m.lower() not in first and m.lower() != ESP.lower()]; order = s.M + s.base + rest; at = {m.lower(): i for i, m in enumerate(order)} | {ESP.lower(): len(order)}; lost = s.need - set(at)
        if lost: raise T.Stop(f'It would build on plugins that are not switched on: {", ".join(sorted(lost))}. Nothing was changed.')
        val = lambda v: num(v) if isinstance(v, tuple) else b''.join(map(val, v)) if isinstance(v, list) else v
        num = lambda f: struct.pack('<I', at[f[0]] << 24 | f[1]); sub = lambda t, d: t.encode() + struct.pack('<H', len(d)) + d if len(d) < 65536 else b'XXXX' + struct.pack('<HI', 4, len(d)) + t.encode() + b'\0\0' + d; body = b''; n = 0
        for k, L in s.rec.items():
            if not L: continue
            g = b''
            for f, fl, F, ver in L: d = b''.join(sub(t, val(v)) for t, v in F); g += k.encode() + struct.pack('<IIIIHH', len(d), fl, struct.unpack('<I', num(f))[0], 0, ver, 0) + d; n += 1
            body += b'GRUP' + struct.pack('<I4sIII', len(g) + 24, k.encode(), 0, 0, 0) + g; n += 1
        h = sub('HEDR', struct.pack('<fII', 1.7, n, max([0x7FF, *s.ids.values()]) + 1)) + sub('CNAM', b'tools/faces.py\0') + b''.join(sub('MAST', m.encode('cp1252') + b'\0') + sub('DATA', b'\0' * 8) for m in order); return b'TES4' + struct.pack('<IIIIHH', len(h), 0x200 if light else 0, 0, 0, 44, 0) + h + body
def mark_of(p):
    "A checksum of everything of ours the local plugin repeats. Another one after an update: then it is old and has to be made again."
    M, R = p.ours; return D.sha(repr((M, [(e, R[e]) for e in sorted(R) if re.fullmatch(r'TM_(Npc|Made).*', e)])).encode())
def asks(p): return T.ESP.lower() in p.where and REACH in p.ours[1]   # is our mod in, and does it know the list of the third face's clothes?
def reach_list(items, lost):
    "The clothes that go into that list: every piece of every outfit that came out whole. Not one piece of an outfit that did not."
    out = {}; bad = {n for x, _ in lost for n in x['outfits']}; no = {tuple(k) for x in [*items, *(x for x, _ in lost)] for n, L in x.get('worn', {}).items() if n in bad for k in L}
    for x in items:
        for n, L in x.get('worn', {}).items(): out.update({tuple(k): 1 for k in L if tuple(k) not in no})
    return [(m, int(i, 16)) for m, i in out]
def crowd(p):
    "Which place our small plugin takes, as a full one, once everything of ours is in: over 254 there is none."
    q = T.ci(p.mo.profiles, T.PROFILE); n = T.plugin_places(p.mo, q if q and T.mine(q) else p.mo.prof, less=[ESP]); c = T.ci(p.mo.mods, PC.LOCAL, PC.LOCAL + '.esp'); h = T.head(c) if c else None; return n['taken'] + 1 + (T.ESP.lower() not in n['names']) + bool(h and (PC.LOCAL + '.esp').lower() not in n['names'] and not (h['light'] and n['esl']))
def ready(p):
    M, R = p.ours; lost = [e for n in people() for e in (f'TM_Made{n}', *(f'TM_Npc{n}{FIRST + k}' for k in range(MOST))) if e not in R]
    if lost: raise T.Stop(f'The installed {T.ESP} has no places for made faces yet ({lost[0]} is missing): it is an older one. Install the newest package first. Nothing was changed.')
geo = lambda i: f'meshes/actors/character/facegendata/facegeom/{ESP}/{i:08X}.nif'
tint = lambda i: f'textures/actors/character/facegendata/facetint/{ESP}/{i:08X}.dds'


# ---------------------------------------------------------------- making them
def one(p, L, c, who, slot, P, sheet, files, say):
    "One face: head, picture, eyes, and her two records. Everything out of the files as they came."
    e = f'TML_Face_{who}_{slot}'; i = P.own(e)[1]; r = c['r']; S = r['keep']; hair, brows, eyes, _ = colours(sheet); base = lent(p, who)[c['race']]; x = twice(p, base); H = Head(open(c['files']['nif'], 'rb').read()); H.only([q['name'] for q in S]); H.pictures(); H.title(f'{i:08X}.nif'); f = next(q for q in S if q['job'] == 'face' and q['kind'] == 4); H.picture(f['name'], {**r['swap'], 6: tint(i).replace('/', '\\')})
    for q in S:
        if q['kind'] == 6 and q['job'] in ('hair', 'brows'): H.shader(q['name'])['Hair Tint Color'] = dict(zip('rgb', (float(min(v / 255 * x, 2.)) for v in (hair if q['job'] == 'hair' else brows))))
    for k, (n, b) in enumerate(irises(L, S, eyes)): t = f'textures/{PICS}/eyes_{i:03X}{"abc"[k]}.dds'; files[t] = b; H.picture(n, {0: t.replace('/', '\\')})
    if re.search('no shine', sheet['face']['eyes'], re.I):
        for q in S:
            if q['job'] == 'eyes' and q['kind'] == 16: H.shader(q['name'])['Eye Cubemap Scale'] = 0.
    files[tint(i)], did, didnt = painted(L, S, open(c['files']['dds'], 'rb').read(), sheet, who, slot); files[geo(i)] = H.n.write(); P.lend(who, slot, P.woman(who, slot, base, c['own'], r['weight'], r['tone'], P.hair(who, hair)))
    say(f'   {c["key"]}: number {slot}' + (', painted: ' + ', '.join(did) if did else '') + ('. NOT PAINTED: ' + '; '.join(didnt) if didnt else '')); return dict(who=who, slot=slot, file=c['key'], woman=c['woman'], race=c['race'], id=i, weight=r['weight'], painted=did, not_painted=didnt)
def proof(p, L, B, x):
    "One made face, read the way the game will: from our own record to the last picture. -> what is wrong"
    M, R = p.ours; k = T.ESP.lower(), R[f'TM_Npc{x["who"]}{x["slot"]}'][0]; r = p.table('NPC_').get(k)
    if not r or r[2].lower() != ESP.lower(): return [f'{ESP} does not change her record' + (f': {r[2]} does' if r else '')]
    d = p.there(r[0].get('TPLT', [b''])[0], r[1]); w = p.table('NPC_').get(d) if d else None
    if not w or d != (ESP.lower(), x['id']): return ['her record does not point at the new face']
    F, low, by, f = w; own = [p.part(p.there(v, low)) for v in F.get('PNAM', [])]
    if None in own: return ['a head part of hers is not switched on any more']
    n = p.table('FLST').get((T.ESP.lower(), R[f'TM_Made{x["who"]}'][0])); bad = [] if n and len(n[0].get('LNAM', [])) > x['slot'] - FIRST else ['the list that says how many there are does not count it']
    for q in (geo(x['id']), tint(x['id'])):
        at = p.find(q)
        if not at: return bad + [f'{q} is not there']
        if at[0] != NAME: bad.append(f'another mod has a file of the same name: {at[0]}')
    b = p.read(geo(x['id']))
    try: S = PC.shapes(b, L.skel); nif.Nif.read(b)
    except Exception as e: return bad + [f'her head cannot be read back ({type(e).__name__})']
    more, r = whole(p, L, B, p.race_of(F, low), own, S, p.read(tint(x['id'])), struct.unpack('<f', F['NAM7'][0])[0], ours=True); bad += more
    if len(r.get('keep', S)) != len(S): bad.append('there are shapes in her head that do not belong there')
    if 'tone' in r and np.abs(np.array(struct.unpack('<3f', F['QNAM'][0][:12])) - r['tone']).max() > .04: bad.append('the color of her body is not the color of her neck')
    if r.get('steps', 9) < 5: bad.append('her face picture has no smaller sizes: it would glitter')
    return bad
def quoted(L): return ' and '.join(f'"{x}"' for x in L)
def reached(now, x):
    "Is this piece of clothing worn by that race now, and because of our plugin? -> what is wrong, or None"
    r = now.table('ARMA').get((x['plugin'].lower(), int(x['id'], 16))); race = next((k for k, (F, *_) in now.table('RACE').items() if PC.text(F, 'EDID') == x['race']), None)
    if not r or not race: return 'it is not there any more'
    if r[2].lower() != ESP.lower(): return f'{r[2]} changes the same record after it'
    return None if any(now.there(v, r[1]) == race for v in r[0].get('MODL', []) if len(v) == 4) else 'the race is not in its list'
def make(p, names, more, reach=None, lost=None):
    """reach: the pieces of clothing that one more race is to wear, from tools/reach.py; without it, those from before. lost: a list that gets [(piece, why not)]."""
    D.closed(p); d, was = folder(p); picks = (was or {}).get('picks', {}); before = {x['who'] for x in (was or {}).get('faces', [])}; items = list((was or {}).get('reach', []) if reach is None else reach); lost = [] if lost is None else lost
    if not picks and not before and not items and reach is None: raise T.Stop('Nothing has been picked yet: "faces.py see", then "faces.py pick". Nothing was changed.')
    who = [n for n in people() if n in picks and (not names or n in names or n in before)]; none = [n for n in names if n not in picks]
    if none: raise T.Stop(f'Nothing is picked for {", ".join(none)}. Nothing was changed.')
    if reach is not None and not before and T.ESP.lower() not in p.where: who = []   # before the first install only the clothes can be done
    if who or before: ready(p)
    e = W.support(p)['on']; n_ = crowd(p); light = e and (bool((was or {}).get('light')) or n_ > T.PLACES)
    more = sorted({*(was or {}).get('more', []), *map(os.path.abspath, more)}); C = {c['key'].lower(): c for c in gather(p, more, (was or {}).get('races'))} if who else {}; L = Eyes(p); B = Bodies(L); good = {}; out = []; taken = {}
    for n in who:
        for k in picks[n]:
            c = C.get(k.lower()); why = None if c else 'it is not there any more'
            if c: judge(p, L, B, c); why = '; '.join(c['why']) or (f'a woman of that name is {taken[c["woman"]]}\'s already' if taken.get(c['woman'], n) != n else f'that head is {taken[head_of(c)]}\'s already, under another name' if taken.get(head_of(c), n) != n else None if c['race'] in lent(p, n) and c['race'] in wants(n) else 'she borrows from nobody of that race')
            if why: out.append((n, k, why)); continue
            taken[c['woman']] = taken[head_of(c)] = n; good.setdefault(n, []).append(c)
    for _ in range(sum(map(len, good.values())) + len(items) + 1):   # whatever doesn't hold when it is read back is left out, and the rest made again without it
        files = {'meta.ini': META.encode(), NOTE: README.replace('\n', '\r\n').encode()}; know = bool(items) and asks(p); P = Local(p, dict((was or {}).get('ids', {})), bool(good) or know); done = []; kept = []
        for n, A in good.items():
            print(f'{n}:'); done += [one(p, L, c, n, FIRST + i, P, look_of(n), files, print) for i, c in enumerate(A)]; A and P.count(n, len(A))
        for x in items:
            k = x['plugin'].lower(), int(x['id'], 16); race = next((q for q, (F, *_) in p.table('RACE').items() if PC.text(F, 'EDID') == x['race']), None)
            try: kept.append(dict(x, of=P.reach(k, race), behind=p.table('ARMA')[k][2])) if k in p.table('ARMA') and race else lost.append((x, 'it is not there any more'))
            except (ValueError, StopIteration, struct.error, zlib.error) as e: lost.append((x, str(e) or type(e).__name__))
        items = kept
        if kept and know: P.worn(reach_list(kept, lost))
        if done or kept: files[ESP] = P.write(light)
        old = (was or {}).get('files', {}); src = {q: D.sha(open(q, 'rb').read()) for A in good.values() for c in A for q in c['files'].values() if q}; L_ = dict(_='What tools/faces.py and tools/reach.py made here. They take out these files and no others.', picks=picks, races=(was or {}).get('races', {}), more=more, faces=done, reach=kept, ids=P.ids, files={k: D.sha(b) for k, b in sorted(files.items())} if done or kept else {}, sources={os.path.basename(q): h for q, h in src.items()}, ours=mark_of(p) if done or kept and know else None, light=light, lists=(was or {}).get('lists', []))
        for k in files:
            q = D.place(d, k)
            if os.path.exists(q) and k not in old: raise T.Stop(f'{q} is there, and this tool didn\'t make it. Nothing was changed.')
        T.room_for(p.mo.mods, sum(map(len, files.values())), 'the faces'); D.closed(p); forget(was, L_); wrote = D.write(d, LIST, L_, files if done or kept else {}, was); D.tidy(d); was = L_; T._ls.clear()
        if not done and not kept: break
        now = Here(p.mo.root, p.mo.current, made=True); L2 = Eyes(now); B2 = Bodies(L2); fail = [(x, b) for x in done for b in [proof(now, L2, B2, x)] if b]; torn = [(x, b) for x in kept for b in [reached(now, x)] if b]
        if not fail and not torn: break
        for x, b in fail: out.append((x['who'], x['file'], 'it does not hold when it is read back: ' + '; '.join(b))); good[x['who']] = [c for c in good[x['who']] if c['key'] != x['file']]
        lost += torn; items = [x for x in kept if not any(x is y for y, _ in torn)]; good = {n: A for n, A in good.items() if A}; print('Some did not hold. Once more without them.')
    for n, k, why in out: print(f'!! {n}, "{k}": left out, because {why}. She keeps her borrowed face there, and her other faces stay as they are')
    if reach is None:
        for x, why in lost: print(f'MAID\'S THIRD FACE: it can no longer wear {quoted(x["outfits"])}, because of one piece of it: {why}. Now: python tools/wardrobe.py fix --write, then build and install again')
        if not done and kept and not out: print(f'{wrote} files written, in {d}. No face is picked, so they keep the borrowed ones. What the maid\'s third face can wear because of this is in it. After the install: python tools/faces.py on'); return 1 if lost else 0
        if not done: print('No face was made. They keep the borrowed ones.'); return 1
        print(f'{wrote} files written, in {d}. {len(done)} faces for {len(good)}. Look at them: python tools/faces.py check --pictures. After the install: python tools/faces.py on. Then measure her clothes on them: python tools/faces.py check --fit --write')
    if light: print(f'The plugin is written as a light one, because as a full one it would be number {n_} of {T.PLACES}. Whether the game shows faces out of a light one only the headset can say: look at one of them first.')
    elif n_ > T.PLACES: print(f'!! There is no place left for this plugin: it would be number {n_} of {T.PLACES}, and there is no Skyrim VR ESL Support here that would let it go without one. "faces.py on" will refuse until something else is switched off.')
    return 1 if out or lost else 0
def worn_well(o, warn=None):
    "The warnings about how an outfit lies on the made faces, taken out or put in place of the ones before. Those about the borrowed ones stay."
    w = {**{k: t for k, t in o.get('warn', {}).items() if int(k) < FIRST}, **(warn or {})}; o.pop('warn', None); w and o.update(warn=w)
def forget(was, new):
    "Which clothes sit on a made face was measured on that face. Whoever gets other faces, or the same ones in another order, has to be measured again, and wears her own on them until then. Written before anything else is."
    has = lambda J: {n: [(x['slot'], x['file'], J['files'].get(geo(x['id']))) for x in J['faces'] if x['who'] == n] for n in {x['who'] for x in J['faces']}}; a, b = has(was) if was and was.get('faces') else {}, has(new); A = W.load(); hit = [o for n in {*a, *b} if a.get(n) != b.get(n) for o in A.get(n, []) if 'made' in o]
    for o in hit: del o['made']; worn_well(o)
    if hit: W.save(A)


# ---------------------------------------------------------------- switching it on, looking after it, and taking it all back
bare = lambda l: l.lstrip('+-*').strip().lower()
def after(path, masters):
    "The place in a list right behind the last of these."
    M = {m.lower() for m in masters}; left = [len(M & {bare(l) for l in T.read_list(path)[0]})]
    def here(l): r = left[0] <= 0; left[0] -= bare(l) in M; return r
    return here
def stands(path, name, masters=()):
    "How a line stands in one of Mod Organizer's lists: None (not in it), 'off', 'early' (in front of something it builds on) or 'on'."
    L = T.read_list(path)[0]; i = next((i for i, l in enumerate(L) if bare(l) == name.lower()), None); star = os.path.basename(path).lower() == 'plugins.txt' and any(l[:1] == '*' for l in L); M = {m.lower() for m in masters}
    return None if i is None else 'off' if L[i][:1] == '-' or star and L[i][:1] != '*' else 'early' if any(bare(l) in M for l in L[i:]) else 'on'
def behind(d, was): return T.head(os.path.join(d, ESP))['masters'] + [T.ESP] + [x['behind'] for x in was.get('reach', [])]   # all that our plugin has to come after
def on(p, backup):
    D.closed(p); d, was = folder(p)
    if not was or not was['files']: raise T.Stop('Nothing has been made yet: "faces.py make" first.')
    prof = T.ci(p.mo.profiles, T.PROFILE)
    if not prof or not T.mine(prof): raise T.Stop(f'There is no profile "{T.PROFILE}" yet. Install first, then run this again. Nothing was changed.')
    T._ls.clear(); f = {k: T.ci(prof, k) for k in ('modlist.txt', 'plugins.txt', 'loadorder.txt')}; M = T.head(os.path.join(d, ESP))['masters']; todo = []
    P_ = T.read_list(f['plugins.txt'])[0]; star = any(l[:1] == '*' for l in P_); act = {bare(l) for l in P_ if l[:1] == '*' or not star and l[:1] != '#'}; lost = [m for m in M if m not in PC.BASE and m.lower() not in act]
    if lost: raise T.Stop(f'{ESP} builds on plugins that are not switched on in the profile "{T.PROFILE}": {", ".join(lost)}. The game would not start. Nothing was changed.')
    if D.left_off(was, f['modlist.txt'], NAME, HOW_OFF) or D.left_off(was, f['plugins.txt'], ESP, HOW_OFF): return 1
    if T.head(os.path.join(d, ESP))['light'] and not W.support(p)['on']: raise T.Stop(f'{ESP} was written as a light plugin, and Skyrim VR ESL Support is not there any more: python tools/faces.py make, then this again. Nothing was changed.')
    if D.wants(was, f['modlist.txt'], NAME): todo.append((f['modlist.txt'], '+' + NAME, lambda l: l[:1] in ('+', '-', '*') and bare(l) == T.MOD.lower()))
    for k in ('plugins.txt', 'loadorder.txt'):   # one that stands in front of something it builds on moves down; nobody else's line is touched
        q = f[k]
        if q and stands(q, ESP, behind(d, was)) != 'on': todo.append((q, '*' * (k == 'plugins.txt' and star) + ESP, after(q, behind(d, was))))
    return D.enter(p, d, was, LIST, todo, backup)
HOW_OFF = 'Everybody has a borrowed face then, and the maid\'s third face wears her own dress.'
def check(p, fit=False, pics=False, write=False):
    d, was = folder(p); bad = []; but = {}; on_her = {x['who']: {} for x in (was or {}).get('faces', [])}
    if not was or not was['files']: print('No face has been made on this PC yet.' + (' Picked: ' + ', '.join(f'{k}: {", ".join(v)}' for k, v in was['picks'].items()) if was and was['picks'] else '')); return 0
    for k, h in was['files'].items():
        q = D.place(d, k)
        if k != 'meta.ini' and (not os.path.exists(q) or D.sha(open(q, 'rb').read()) != h): bad.append(f'{k} is {"changed" if os.path.exists(q) else "gone"}: python tools/faces.py make')
    now = Here(p.mo.root, p.mo.current, made=True)
    if was['faces']: ready(now)
    if was.get('ours') and T.ESP.lower() in now.where and mark_of(now) != was['ours']: bad.append('The mod has been updated since this was made, and the local plugin still holds the older records. Before playing: python tools/faces.py make')
    elif was.get('reach') and not was.get('ours') and asks(now): bad.append('The mod has been installed since the clothes for the maid\'s third face were done, and does not know of them yet: with that face she wears her own dress. python tools/faces.py make, then on')
    act = {m.lower() for m in now.active}; h = T.head(os.path.join(d, ESP)) if os.path.exists(os.path.join(d, ESP)) else dict(masters=[]); gone = [m for m in h['masters'] if m.lower() not in act]
    if gone: bad.append(f'{ESP} needs plugins that are not switched on: {", ".join(gone)}. THE GAME WILL NOT START LIKE THIS. Switch them on again, or python tools/faces.py undo')
    prof = T.ci(p.mo.profiles, T.PROFILE)
    if prof and T.mine(prof):
        for f, n, M in (('modlist.txt', NAME, ()), ('plugins.txt', ESP, behind(d, was) if h['masters'] else ()), ('loadorder.txt', ESP, behind(d, was) if h['masters'] else ())):
            q = T.ci(prof, f); how = stands(q, n, M) if q else 'on'
            if how in (None, 'early'): bad.append(f'It is not switched on in {f}: python tools/faces.py on' if not how else f'In {f} it stands in front of something it builds on: python tools/faces.py on')
            if how == 'off': bad.append(f'It is switched off in {f}, and it was on before: somebody did that by hand. {HOW_OFF} To have it back, tick "{n}" in Mod Organizer. To do without it: python tools/faces.py undo, then build and install again' if T.by_hand(was, q, n) else f'It is in {f}, but not switched on yet: python tools/faces.py on')
        n = T.plugin_places(p.mo, prof); light = h.get('light')
        if ESP.lower() in n['names'] and n['taken'] > T.PLACES: bad.append(f'{n["taken"]} plugins are switched on, and the game takes {T.PLACES}: it would not start, or leave some out. ' + ('python tools/faces.py make writes this one as a light one, which takes no place' if n['esl'] and not light else 'Switch off something you can do without, or python tools/faces.py undo'))
        if light and not n['esl']: bad.append(f'{ESP} is a light plugin, and Skyrim VR ESL Support is not switched on: the game cannot load it properly. python tools/faces.py make, then on')
    for x in was.get('reach', []):
        k = x['plugin'].lower(), int(x['id'], 16); why = reached(now, x)
        if not why and p.table('ARMA').get(k) and D.sha(repr((lambda r: (r[3], r[1]))(record(p, p.table('ARMA')[k][2], k))).encode()) != x['of']: why = 'its mod has been updated since'
        print(f'{quoted(x["outfits"])}, {x["edid"]}: ' + ('the maid\'s third face can wear it' if not why else 'NOT RIGHT: ' + why)); why and bad.append(f'{quoted(x["outfits"])}: {why}. Before playing: python tools/reach.py make')
    for n, o in sorted({(x['who'], o) for x in was.get('reach', []) for o in x['outfits']}):   # every piece has to be on the list or able to do without it, and that is written down piece by piece
        if any(w['name'] == o and w['confirmed'] and not (w.get('reached') and all('lent' in q for q in w['pieces'])) for w in W.load().get(n, [])): print(f'STILL TO DO: data/wardrobe.json does not say yet that this face can wear {quoted([o])}, or something in it has changed since. Until then she wears her own dress there: python tools/wardrobe.py fix --write, then build and install')
    L = Eyes(now); B = Bodies(L); L.P = {n: dict(q) for n, q in L.P.items()}
    for x in was['faces']:
        e = f'TML_Face_{x["who"]}_{x["slot"]}'; b = [] if gone else proof(now, L, B, x); print(f'{x["who"]}, number {x["slot"]} ("{x["file"]}"): ' + ('whole' if not b else 'NOT RIGHT: ' + '; '.join(b)) + (f'. Not painted: {"; ".join(x["not_painted"])}' if x['not_painted'] else '')); bad += [f'{x["who"]} number {x["slot"]}: {q}' for q in b]; own = L.P[x['who']]
        if not b:
            own['faces'] = [e]
            with contextlib.redirect_stdout(io.StringIO()) as o: K.skin(L, x['who'], 0)
            print('   ' + o.getvalue().strip()); bad += [f'{x["who"]} number {x["slot"]}: her face and the rest of her are two colors'] * ('TWO COLOURS' in o.getvalue()); fit and bad.extend(sits(L, x, e, on_her[x['who']], but))
        if not b and pics: K.sheet([K.one_head(L, x['who'], L.person(e), f'number {x["slot"]}', 380, 430)], f'made-{x["who"]}-{x["slot"]}', 760)
    if fit and not bad:
        A = W.load(); new = [(o, sorted(on_her[n].get(o['name'], [])), but.get((n, o['name']), {})) for n in on_her for o in A.get(n, [])]; n = sum(o.get('made') != m or {k: t for k, t in o.get('warn', {}).items() if int(k) >= FIRST} != w for o, m, w in new); print('Which outfits sit on the made faces is ' + ('in data/wardrobe.json already.' if not n else f'not in data/wardrobe.json yet ({n} to change): with a made face she would wear her own clothes. python tools/faces.py check --fit --write' if not write else 'now in data/wardrobe.json ("made"). Build and install again, then make and on once more.'))
        if n and write: [(o.update(made=m), worn_well(o, w)) for o, m, w in new]; W.save(A)
    elif was['faces'] and not bad:
        A = W.load(); open_ = [n for n in on_her if any(o['confirmed'] and 'made' not in o for o in A.get(n, []))]; open_ and print(f'STILL TO DO: nobody has measured yet which clothes sit on the made faces of {", ".join(open_)}, so with those she wears her own. python tools/faces.py check --fit --write, then build and install again')
    print('\n'.join('!! ' + b for b in bad) or (f'{len(was["faces"])} faces, all whole and up to date.' if was['faces'] else 'All whole and up to date.')); return 1 if bad else 0
def ill(L, who, face, o):
    "Why this outfit can't be worn on that face, as look.py measures it. []: it can. None: it isn't all there. What is only a warning isn't in it."
    R = K.look_over(L, who, face, o); return None if R is None else K.ill(R)
def sits(L, x, e, seen, but):
    """Which of her clothes can be worn on this made face; seen gets them, and but what is worth a look. -> what is so wrong that the face has to go. Her own clothes are the game's and fit every head it has: if there is a gap in them, it is the head's fault."""
    bad = []
    for o in [None] + W.load().get(x['who'], []):
        R = K.look_over(L, x['who'], e, o); wrong = None if R is None else K.ill(R) + [w for w in K.mild(R) if not o and re.search('a gap|skin comes', w)]; n = o['name'] if o else 'her own'; say = K.tell_him(R, K.can_move(L)) if o and R and not wrong else []
        if wrong is None: print(f'   {n}: not all there'); continue
        print(f'   {n}: ' + ('sits' if not wrong and not say else 'WORN WITH A WARNING: ' + ', '.join(say) if not wrong else 'DOES NOT SIT: ' + ', '.join(wrong)) + f'   (made {x["slot"] - FIRST})'); o and not wrong and seen.setdefault(o['name'], []).append(x['slot'] - FIRST); say and but.setdefault((x['who'], o['name']), {}).update({str(x['slot']): '; '.join(say)}); bad += [f'{x["who"]} number {x["slot"]}: her own clothes do not sit on it. Pick her faces again without it, then make'] * bool(wrong and not o)
    return bad
def undo(p):
    D.closed(p); d, was = folder(p)
    if not was: crumb(d, LIST); print('There is nothing of this tool\'s here.'); return 0
    A = W.load(); made = [o for x in {x['who'] for x in was['faces']} for o in A.get(x, []) if o.pop('made', None) is not None]; [worn_well(o) for o in made]; made and W.save(A)   # what the next build goes by comes first, our own list last: cut off anywhere, a second undo does the rest
    dyed = []
    if was.get('reach'):   # and what data/wardrobe.json says she can wear because of it, unless she can all the same
        now = PC.Pc(p.mo.root, p.mo.current, faces=False); A = W.load(); P_, true = W.house(); back = []
        for who, name in sorted({(x['who'], o) for x in was['reach'] for o in x['outfits']}):
            for w in A.get(who, []):
                if w['name'] != name: continue
                got = [W.look_up(now, q)[0] for q in w['pieces'] + w.get('dyed_from', [])]; can = [i for i in w['faces'] if (lambda r: r and all(a and now.fits(a, r) for a in got))(W.race(now, P_[who]['faces'][i], true))] if all(got) else w['faces']
                [q.pop('lent', None) for q in w['pieces'] + w.get('dyed_from', [])]
                if w.pop('reached', None) or can and can != w['faces']: w['faces'] = can or w['faces']; back.append(name)
                if w.get('dyed_from'): dyed.append(name)
        if back: W.save(A); print(f'data/wardrobe.json: the maid\'s third face no longer wears {", ".join(back)}. ' + ('' if dyed else 'She has her own dress on there again from the next start of the game, and the next build leaves the other out.'))
    D.leave(was); left = T.by_list(d, LIST); T._ls.clear()
    print((f'Changed by somebody since, so they stay: {", ".join(left)}. ' if left else '') + 'Taken out: everything this made, and the choice with it, and nothing else. The borrowed faces are there as before' + ('' if not os.path.exists(d) else f'. {d} stays, because there are files in it that this didn\'t make'))
    if dyed: print(f'STILL TO DO, or with that face she keeps it on: python tools/dye.py undo. There is a dyed copy of {quoted(dyed)}, and a copy says for itself who may wear it. After that she has her own dress on there from the next start of the game. The others can be dyed again at once: python tools/wardrobe.py fix --write, then python tools/dye.py make')
    return 1 if left or dyed else 0


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('what', choices=['see', 'pick', 'make', 'on', 'check', 'undo']); a.add_argument('who', nargs='*'); a.add_argument('--from', dest='more', action='append', default=[]); a.add_argument('--race', action='append', default=[]); a.add_argument('--pictures', action='store_true'); a.add_argument('--fit', action='store_true'); a.add_argument('--write', action='store_true'); a.add_argument('--mo2'); a.add_argument('--profile'); a.add_argument('--backup', default=os.path.join(os.path.expanduser('~'), 'Tallowmound-backup')); a = a.parse_args(argv)
    try:
        T._ls.clear(); p = Here(T.find_mo2(a.mo2), a.profile); outside(p); races = {}
        for r in a.race:
            if '=' not in r: raise T.Stop('--race wants "FILE=Race", for example --race "Anna=Breton".')
            f, r = r.rsplit('=', 1); races[re.sub(r'\.(jslot|nif|dds)$', '', f.strip(), flags=re.I)] = said_race(r)
        if a.what in ('see', 'check') or a.what == 'pick' and not a.who: return work(p, a, races)
        with T.alone(p.mo): return work(p, a, races)
    except T.Stop as e: print('STOPPED:', e); return 2
def work(p, a, races):
    if a.what == 'on': return on(p, a.backup)
    if a.what == 'undo': return undo(p)
    if a.what == 'check': return check(p, a.fit, a.pictures, a.write)
    if a.what == 'pick': return pick(p, a.who[0] if a.who else None, a.who[1:], a.more, races)
    names = [called(x) for x in a.who]
    if a.what == 'see': _, was = folder(p); see(p, names, sorted({*(was or {}).get('more', []), *map(os.path.abspath, a.more)}), {**(was or {}).get('races', {}), **races}, a.pictures); return 0
    return make(p, names, a.more)
if __name__ == '__main__': sys.modules.setdefault('faces', sys.modules['__main__']); sys.exit(main())
