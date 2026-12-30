"""Tries tools/faces.py and tools/reach.py on a pretend gaming PC with heads, presets and dresses made by checks/pretend_heads.py. Every way it can go wrong has to end with her borrowed face and a plain sentence, and nothing
outside its own folder may ever change. Real presets were never here: what only the real PC can show stands in reviews/looks/faces-tool.md.   python checks/try_faces.py"""
import contextlib, json, os, re, shutil, struct, sys, tempfile, time
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path[:0] = [ROOT + '/tools', ROOT + '/checks', ROOT + '/installer']
import pretend as P, pretend_heads as H, faces as F, reach as R, look as K, wardrobe as W, pc as PC, dye as D, nif
from gaming_pc import tree, said, ok
T = PC.T; FILES = W.FILE, W.HOUSE; BUSY = T.busy; PACK = "Miggyluv's Presets - All-in-One"; N = 0
WORD = dict(NordRace='Nord', BretonRace='Breton', ImperialRace='Imperial', RedguardRace='Redguard', DarkElfRace='Dark Elf', HighElfRace='High Elf')
same = lambda t: {k: v if isinstance(v, str) else v[0] for k, v in t.items()}   # without the times
def count(x, why):
    global N
    ok(x, why); N += 1


# ---------------------------------------------------------------- the presets on that PC
def shelf():
    "The preset mod: whole ones, and every way one can be of no use. -> {file: bytes}"
    f = {}; C = 'SKSE/Plugins/CharGen/'
    def put(name, race, drop=(), at=C, word=None, **k):
        k.setdefault('nose', 1.25 + .002 * len(f)); b = H.preset(race, **k); n = f'{word if word is not None else WORD[race] + " - "}{name}'
        for e in b:
            if e not in drop: f[at + ('Presets/' if e == '.jslot' and at == C else '') + n + e] = b[e]
        return b
    put('Alma', 'BretonRace', weight=45., hair='ZZLongHair07', tone=(.52, .5, .48), seed=1); put('Berit', 'NordRace', weight=80., kind='BC1', where=False, seed=2); put('Cora', 'ImperialRace', weight=35., kind='raw', seed=3); put('Dalia', 'RedguardRace', weight=70., seed=4, tone=(.4, .42, .45)); put('Edda', 'DarkElfRace', weight=25., seed=5, kind='BC3')
    put('Frida', 'NordRace', ('.dds',)); put('Greta', 'NordRace', ('.nif', '.dds')); put('Hanna', 'NordRace', plug='Hair Nobody Has.esp'); put('Ilse', 'NordRace', slip=.4); put('Jorid', 'NordRace', weight=80., said=20.); put('Karla', 'NordRace', ('.jslot',), weight=80.)
    put('Lotte', 'BretonRace', weight=45.); put('Lotte', 'NordRace', weight=80.); put('Marta', 'NordRace', version=9); put('Nanna', 'NordRace', version=None); put('Olga', 'NordRace', drop=('.none',), **dict(rename=(('FemaleBrowsNord', 'Something else'),)))
    put('Petra', 'NordRace'); f[C + 'Presets/Nord - Petra.jslot'] = f[C + 'Presets/Nord - Petra.jslot'][:300]; put('Runa the young girl', 'NordRace'); put('Selma', 'NordRace', n=64); put('Ursel Vampire', 'NordRace'); put('Vilma', 'NordRace', word=''); put('Wanda', 'NordRace'); q = C + 'Nord - Wanda.nif'; i = f[q].index(b'\n') + 14; f[q] = f[q][:i] + struct.pack('<I', 83) + f[q][i + 4:]
    put('Ylva', 'NordRace', rename=(('HairPretend01', 'HDT Skinned Mesh Physics Object'),)); put('Zora', 'NordRace', eye=1.6); put('Bodil', 'HighElfRace'); put('Torn', 'NordRace'); f[C + 'Nord - Torn.nif'] = f[C + 'Nord - Torn.nif'][:9000]; put('Xenia', 'NordRace', ('.jslot',), second='ZZLongHair07'); put('Quirina', 'NordRace'); q = C + 'Nord - Quirina.nif'; f[q] = f[q].replace(b'pretend\\hair.dds', b'pretend\\haar.dds'); put('Sunniva', 'NordRace', skin='textures\\nobody has\\this.dds')
    f[C + 'Nord - Svea.nif'], f[C + 'Nord - Svea.dds'], f[C + 'Presets/Nord - Svea.jslot'] = f[C + 'Nord - Jorid.nif'], f[C + 'Nord - Jorid.dds'], f[C + 'Presets/Nord - Jorid.jslot']   # the same woman under another name
    # face pictures that went wrong. Each agrees with itself at the neck, and all of them have some life in them, so that only looking at the whole face tells
    dark = lambda rows: lambda a: np.where(np.arange(len(a))[:, None, None] < rows * len(a), a * .06, a); put('Aase', 'NordRace', spoil=lambda a: a * .06 + .04 * (np.arange(len(a))[:, None, None] % 8 < 4)); put('Birte', 'NordRace', spoil=lambda a: a * 0 + 60 / 255); put('Conny', 'NordRace', spoil=lambda a: 1 - (1 - a) * .06 - .04 * (np.arange(len(a))[:, None, None] % 8 < 4)); put('Dorte', 'NordRace', spoil=lambda a: a * (1., .06, 1.1)); put('Embla', 'NordRace', spoil=dark(.86)); put('Fenja', 'NordRace', spoil=lambda a: np.where(np.arange(a.shape[1])[None, :, None] < .46 * a.shape[1], a * .06, a)); put('Gerda', 'NordRace', skin='textures\\actors\\pretend\\tanned.dds'); put('Nora babygirl', 'NordRace')
    return f
WHY = {'Frida': 'no face picture', 'Greta': 'only settings', 'Hanna': 'plugins that are not switched on: Hair Nobody Has.esp', 'Ilse': 'neck fits no weight', 'Marta': 'version 9', 'Nanna': 'does not say of which version', 'Olga': 'no head part of any plugin', 'Petra': 'cannot be read', 'Runa the young girl': 'grown woman', 'Selma': 'only 64 wide', 'Ursel Vampire': 'vampire',
       'Vilma': 'which race it is', 'Wanda': '2011', 'Ylva': 'cloth physics', 'Zora': 'look like a girl', 'Bodil': 'nobody here is High Elf', 'Torn': 'cannot be read', 'Xenia': 'no .jslot to say which', 'Quirina': 'pictures are missing',
       'Aase': 'far too dark', 'Birte': 'one single color', 'Conny': 'far too light', 'Dorte': 'no woman of her race has', 'Embla': 'far too dark', 'Fenja': 'of quite another color', 'Gerda': 'face and body are two colors at the neck', 'Nora babygirl': 'grown woman'}
GIRLS, WOMEN = 'babygirl|Catgirl|smallgirl|14yo|Mia 14 yo|Age 15|aged 9|Lil Mia|LilMia|girlfriend|17 years|the young one|Schoolgirl'.split('|'), 'Lilith|Yolanda|Age 25|aged 31|30yo|Lilly Vance|Sage|Miggyluv 14|Nord 15|Page 2'.split('|')
def fresh(d):
    W.FILE, W.HOUSE = f'{d}/wardrobe.json', f'{d}/house.json'; P.wardrobe_as_it_ships(W.FILE); shutil.copy(ROOT + '/data/house.json', W.HOUSE)
class Desk:
    "One pretend PC and one way to talk to the tools on it."
    def __init__(s, d, presets=None):
        s.d = d; s.c = P.Closet(d, {'Face Parts': (None, H.parts_mod(), [H.PARTS]), 'Pretend Hair': (None, H.hair_mod(), [H.HAIR]), 'A body': (None, H.body_mod(), []), PACK: (89150, presets or shelf(), [])}); s.m = s.c.m; s.loc = f'{s.m}/mods/{F.NAME}'; s.pc()
    def pc(s, off=(), out=()): s.c.pc(off, out); s.prof = H.installed(s.c); T._ls.clear()
    def go(s, *a, tool=F): return said(tool.main, [*a, '--mo2', s.m] + (['--backup', f'{s.d}/backup'] if tool is F else []))
    def list(s): return json.load(open(f'{s.loc}/{F.LIST}'))
    def rest(s): return tree(s.m, F.NAME)
    def ours(s): return {k: v for k, v in tree(s.loc, 'no such').items()} if os.path.isdir(s.loc) else {}


SEEN = {}
@contextlib.contextmanager
def quicker(paint):
    "Judging and painting are what takes the time. A preset that has been looked over once, with the same plugins and the same files, stays looked over; and where a test is about something else, pictures stay as they came."
    real = F.painted, F.irises, F.judge, F.over; key = lambda p, c, full: (c['key'], c['race'], full, tuple(p.active), tuple((q, os.stat(q).st_mtime_ns) if q else 0 for q in c['files'].values()))
    def judge(p, L, B, c, full=True):
        k = key(p, c, full)
        if k not in SEEN: SEEN[k] = real[2](p, L, B, dict(c), full)
        c.update(SEEN[k]); return c
    def over(p, L, B, C, wanted):
        K_ = [key(p, c, c['race'] is None or c['race'] in wanted) for c in C]; new = [i for i, k in enumerate(K_) if k not in SEEN]; SEEN.update(zip([K_[i] for i in new], real[3](p, L, B, [C[i] for i in new], wanted) if new else [])); return [dict(c, **SEEN[k]) for c, k in zip(C, K_)]
    F.judge, F.over = judge, over
    if not paint: F.painted, F.irises = lambda L, S, pic, sheet, who, k: (pic, [], []), lambda *a, **k: []
    try: yield
    finally: F.painted, F.irises, F.judge, F.over = real


# ---------------------------------------------------------------- one thing after the other
def looked_over(s):
    "Every preset is named, whole or with the reason why not, and looking changes nothing."
    t0 = tree(s.m, 'no such'); r, t = s.go('see'); L = t.split('\n'); ok(r == 0 and tree(s.m, 'no such') == t0, 'looking changes something: ' + t[-900:])
    for n in ('Breton - Alma', 'Nord - Berit', 'Imperial - Cora', 'Redguard - Dalia', 'Dark Elf - Edda', 'Nord - Jorid', 'Nord - Karla', 'Nord - Sunniva', 'Breton - Lotte', 'Nord - Lotte'): count(any(l.startswith(f'whole {n} (') for l in L), f'{n} is whole, and it says: ' + next((l for l in L if f' {n} (' in l), 'nothing'))
    for n, why in WHY.items(): l = next((l for l in L if f' {n} (' in l or f' {WORD["NordRace"]} - {n} (' in l or f'High Elf - {n} (' in l), ''); count(l.startswith('no ') and why in l, f'{n} should be refused with "{why}": {l or t[-900:]}')
    count('the neck fits weight 80, though the .jslot says 20' in t.replace('The neck', 'the neck'), 'the weight comes from the neck'); count('so the same woman, for one resident only: lotte' in t, 'one name under two races'); count(f'{11} of {len(WHY) + 11} are whole' in t, [l for l in L if 'are whole' in l]); count('under several names, so for one resident only: Nord - Jorid, Nord - Svea' in t, 'one head under two names'); count(all(F.refactored.search(F.words(x)) for x in GIRLS) and not any(F.refactored.search(F.words(x)) for x in WOMEN), [x for x in GIRLS + WOMEN if bool(F.refactored.search(F.words(x))) != (x in GIRLS)])
    r, t = s.go('see', '--race', 'Vilma=Nord'); count('whole Vilma (Nord' in t, 'a race he names himself'); r, t = s.go('see', '--race', 'Vilma=Giant'); count(r == 2 and 'is no race this knows' in t, t); return f'{len(WHY) + 11} presets looked over, {len(WHY)} of them refused, each for its own reason'
def picked(s):
    "Only whole ones, only of a race she can be, one woman for one resident. Everything else is refused, and then nothing changes."
    t0 = s.rest(); bad = [(('Eira', 'Breton - Frida'), 'no preset of that name'), (('Eira', 'Nord - Berit'), 'and she is'), (('Gudrun', 'Nord - Ilse'), 'cannot be used'), (('Gudrun', 'Nord - Runa the young girl'), 'grown woman'), (('Gudrun', 'Nord - Marta'), 'version 9'), (('Gudrun', *['Nord - Berit'] * 2), 'same one twice'), (('Gudrun', 'Nord - Berit', 'Nord - Jorid', 'Nord - Karla', 'Nord - Lotte'), '3 at the most'), (('Nobody', 'Nord - Berit'), 'Nobody called'), (('Gudrun',), 'Which presets'), (('Linn', 'Lotte'), 'several are called that'), (('Gudrun', 'Nord - Jorid', 'Nord - Svea'), 'are the same head'), (('Gudrun', 'Nord - Aase'), 'far too dark')]
    for a, why in bad: r, t = s.go('pick', *a); count(r == 2 and why in t and not os.path.exists(s.loc), f'pick {a}: {r} {t}')
    count(s.go('make')[0] == 2 and not os.path.exists(s.loc) and s.go('on')[0] == 2, 'made or switched on before anything was picked')
    for a in (('1', 'Breton - Alma', 'Breton - Lotte'), ('Gudrun', 'Nord - Berit.nif', 'Nord - Jorid'), ('2', 'Edda')): r, t = s.go('pick', *a); count(r == 0, f'{a}: {t}')
    r, t = s.go('pick', 'Linn', 'Nord - Lotte'); count(r == 2 and 'is picked for Eira already' in t, 'one woman for two residents: ' + t); r, t = s.go('pick', 'Isveig', 'Alma'); count(r == 2 and 'already' in t, t); r, t = s.go('pick', 'Isveig', 'Nord - Svea'); count(r == 2 and 'that head is picked for Gudrun already, under the name "Nord - Jorid"' in t, t)
    c = f'{s.d}/twice'; [P.w(f'{c}/{x}/Nord - Tyra{e}', b) for i, x in enumerate(('one', 'two')) for e, b in H.preset('NordRace', 60., nose=1.2 + i * .01).items()]; b = open(f'{s.loc}/{F.LIST}').read(); r, t = s.go('pick', 'Isveig', 'Nord - Tyra', '--from', c); count(r == 2 and 'several are called that: one/Nord - Tyra, two/Nord - Tyra' in t, t); r, t = s.go('pick', 'Isveig', 'two/Nord - Tyra', '--from', c); count(r == 0, t); P.w(f'{s.loc}/{F.LIST}', b); shutil.rmtree(c); T._ls.clear()
    r, t = s.go('pick'); count('pick 3 "Redguard - Dalia"' in t and 'pick 5 "Imperial - Cora"' in t, t); count(s.rest() == t0 and set(same(s.ours())) == {'./', F.LIST}, 'picking changes more than its own list'); return 'only whole ones of her race are let through'
def made(s):
    "What comes out: whole heads with her colors, a small plugin that changes one thing in each record of ours, and nothing outside the folder."
    t0 = s.rest(); T.busy = lambda mo: ['Skyrim VR']; count(s.go('make')[0] == 2 and not os.path.exists(f'{s.loc}/{F.ESP}'), 'while the game runs'); T.busy = lambda mo: []
    with T.alone(T.MO2(s.m)): count(s.go('make')[0] == 2, 'while another tool of ours is at work')
    r, t = s.go('make'); ok(r == 0 and '5 faces for 3' in t, t); count(s.rest() == t0, 'making them changes something outside the folder'); one = s.ours(); r, t = s.go('make'); count(r == 0 and t.count('\n0 files written') == 1 and s.ours() == one, 'a second run changes something: ' + t[-300:])
    J = s.list(); ids = {(x['who'], x['slot']): x['id'] for x in J['faces']}; count(sorted(ids) == [('Azhkarra', 3), ('Eira', 3), ('Eira', 4), ('Gudrun', 3), ('Gudrun', 4)], ids)
    M, Q = F.raw(f'{s.loc}/{F.ESP}', ('NPC_', 'FLST', 'CLFM', 'ARMA')); m0, O = F.raw(f'{s.m}/mods/{T.MOD}/{T.ESP}', ('NPC_', 'FLST')); count(M[:4] == m0 + [T.ESP] and set(M[4:]) == {H.PARTS, H.HAIR}, M); name = lambda q: q[2][0][1].rstrip(b'\0').decode(); mine = {name(q): (i, q) for i, q in O.items()}; own = 0
    for i, q in Q.items():
        if i >> 24 != 3: continue
        n = name(q); j, o = mine[n]; own += 1; d = [(a, b) for a, b in zip(o[2], q[2]) if a != b]; ok(j == i and o[1] == q[1], n)
        if q[0] == 'NPC_': ok(n[-1] in '345' and len(d) == 1 and d[0][0][0] == 'TPLT' and struct.unpack('<I', d[0][1][1])[0] == len(M) << 24 | ids[n[6:-1], int(n[-1])] and len(o[2]) == len(q[2]), f'{n}: more changed than whose looks she borrows: {d}')
        else: ok(q[2][0] == o[2][0] and [struct.unpack('<I', v)[0] for t_, v in q[2][1:]] == [mine[f'TM_Npc{n[7:]}{3 + k}'][0] for k in range(len(q[2]) - 1)] and len(q[2]) - 1 == sum(w == n[7:] for w, _ in ids), n)
    count(own == 5 + 3, f'{own} of our own records in it'); Z = {name(q): dict(q[2]) for i, q in Q.items() if i >> 24 == len(M)}; count(set(Z) == {f'TML_Face_{w}_{k}' for w, k in ids} | {f'TML_Hair_{w}' for w, _ in ids}, set(Z)); a = Z['TML_Face_Eira_3']; count(abs(struct.unpack('<f', a['NAM7'])[0] - 45) < .01 and struct.unpack_from('<I', a['ACBS'])[0] == 0x11 and struct.unpack_from('<H', a['ACBS'], 18)[0] == 0 and 'TPLT' not in a, 'a whole woman of her own')
    # the heads: shapes as they were, her colors in them
    src = PC.shapes(open(f'{s.m}/mods/{PACK}/SKSE/Plugins/CharGen/Breton - Alma.nif', 'rb').read()); i = ids['Eira', 3]; b = open(f'{s.loc}/{F.geo(i)}', 'rb').read(); S = PC.shapes(b); count([q['name'] for q in S] == [q['name'] for q in src] and all(np.array_equal(x['V'], y['V']) and np.array_equal(x['F'], y['F']) for x, y in zip(src, S)), 'the shapes were bent'); f = next(q for q in S if q['kind'] == 4); count(f['tex'][6] == F.tint(i).replace('/', '\\').lower() and not any(t.startswith('data') for q in S for t in q['tex']), f['tex']); hair = [q['tint'] for q in S if q['name'].startswith('ZZ')]; count(len(set(hair)) == 1 and max(hair[0]) < .3, f'black hair: {hair}'); eye = next(q for q in S if q['kind'] == 16); count(F.PICS in eye['tex'][0] and os.path.exists(f'{s.loc}/' + eye['tex'][0].replace('\\', '/')), eye['tex'])
    t = D.Dds(open(f'{s.loc}/{F.tint(i)}', 'rb').read()); a = t.rgba(0)[..., :3] / 255.; count(t.W == t.H >= 256 and t.mips >= 9 and t.name.startswith('BC7'), (t.W, t.mips, t.name)); old = F.sized(D.Dds(open(f'{s.m}/mods/{PACK}/SKSE/Plugins/CharGen/Breton - Alma.dds', 'rb').read()).rgba(0)[..., :3] / np.float32(255), t.W); d = abs(a - old).max(2); y, x = np.nonzero(d > .08); h = (1 - y / t.H) * 21 + 111; az = (x / t.W - .5) * 375; count(len(y) and h.min() > 115.5 and abs(az).max() < 45, 'painted where no face is'); count(d[int(t.H * .93):].max() < .02, 'painted at the neck')
    count(set(same(s.ours())) >= {F.ESP, F.NOTE, 'meta.ini', F.LIST} and 'NEVER UPLOAD' in open(f'{s.loc}/{F.NOTE}').read(), 'the note that says what this is'); return f'{len(ids)} faces made, read back, the same the second time'
def switched_on(s):
    "In our own profile and in no other, behind all it builds on; and check knows how it stands."
    pr = s.prof; Q = {k: f'{pr}/{k}.txt' for k in ('modlist', 'plugins', 'loadorder')}; read = lambda k: open(Q[k], newline='').read(); asked = lambda: T.to_switch_on(T.MO2(s.m)); t0 = s.rest(); r, t = s.go('check'); count(r == 1 and t.count('not switched on') == 3, t); count(any('faces.py on' in x for x in asked()), asked())
    # Mod Organizer has seen the folder in the meantime and put it into its lists, switched off: nobody has decided anything
    was = {k: read(k) for k in Q}; h, x = was['modlist'].split('\r\n', 1); P.w(Q['modlist'], f'{h}\r\n-{F.NAME}\r\n{x}'); P.w(Q['plugins'], was['plugins'] + f'{F.ESP}\r\n'); T._ls.clear(); seen = {k: read(k) for k in Q}; r, t = s.go('check'); count(r == 1 and t.count('but not switched on yet: python tools/faces.py on') == 2 and 'by hand' not in t, t); count(any('faces.py on' in x for x in asked()), asked())
    r, t = s.go('on'); ok(r == 0, t); L = read('plugins').split('\r\n'); count(f'+{F.NAME}' in read('modlist') and f'-{F.NAME}' not in read('modlist') and L.count('*' + F.ESP) == 1 and F.ESP not in L, t); at = next(x[len('The lists as they were: '):] for x in t.splitlines() if x.startswith('The lists as they were')); count({k: open(f'{at}/{k}.txt', newline='').read() for k in Q} == seen, 'the copies are not the lists as they were')
    r, t = s.go('make'); D.leave(s.list()); T._ls.clear(); count({k: read(k) for k in Q} == was, 'taken back, they are not as they were before the folder was there'); [P.w(Q[k], was[k]) for k in Q]; J = s.list(); J['lists'] = []; P.w(f'{s.loc}/{F.LIST}', json.dumps(J)); T._ls.clear()
    r, t = s.go('on'); ok(r == 0, t); now = s.rest(); count({k for k in now if now[k] != t0.get(k)} == {f'profiles/{T.PROFILE}/{k}.txt' for k in Q} and set(now) == set(t0), 'on touches more than its lists'); L = open(Q['plugins']).read().split(); count(L[-1] == F.ESP.split()[-1] and L.index('*' + T.ESP) < len(L) - 1, L)
    r, t = s.go('check', '--fit'); count(r == 0 and '5 faces, all whole and up to date' in t and 'her own: sits' in t, t[-900:]); count('Nothing changed' in s.go('on')[1] and s.rest() == now, 'twice on')
    # a line in front of something it builds on moves down, and the list is copied away before that
    b = read('plugins'); l = f'*{F.ESP}\r\n'; P.w(Q['plugins'], l + b.replace(l, '')); T._ls.clear(); r, t = s.go('check'); count(r == 1 and 'stands in front of something it builds on' in t, t[-500:]); r, t = said(F.main, ['on', '--mo2', s.m, '--backup', f'{s.m}/mods/here']); count(r == 2 and 'Nothing was changed' in t and read('plugins') == l + b.replace(l, ''), 'the backup was refused, and yet something was changed: ' + t)
    r, t = s.go('on'); at = next(x[len('The lists as they were: '):] for x in t.splitlines() if x.startswith('The lists as they were')); count(r == 0 and read('plugins') == b and open(f'{at}/plugins.txt', newline='').read() == l + b.replace(l, ''), t)
    # and one that was on, and that he has switched off since, stays off: that was he
    for k, off in (('plugins', b.replace(l, l[1:])), ('modlist', read('modlist').replace('+' + F.NAME, '-' + F.NAME))):
        g = read(k); P.w(Q[k], off); T._ls.clear(); r, t = s.go('on'); count(r == 1 and 'by hand' in t and 'borrowed face' in t and read(k) == off, t); r, t = s.go('check'); count(r == 1 and 'by hand' in t and 'tick' in t and 'faces.py undo' in t, t); count(k != 'modlist' or not any('faces.py on' in x for x in asked()), asked()); P.w(Q[k], g); T._ls.clear()
    # cut off between our own list and his: the line is still switched off, and that was not he. And a new profile made by the setup script has our folders as his usual one has them
    J = s.list(); D.leave(J); J['lists'] = []; P.w(f'{s.loc}/{F.LIST}', json.dumps(J)); P.w(Q['modlist'], f'{h}\r\n-{F.NAME}\r\n{x}'); T._ls.clear(); real = D.put
    def torn(q, b_):
        if not q.startswith(s.loc): raise KeyboardInterrupt
        return real(q, b_)
    D.put = torn
    try: s.go('on'); ok(False, 'nothing was cut off')
    except KeyboardInterrupt: pass
    finally: D.put = real
    T._ls.clear(); count(f'-{F.NAME}' in read('modlist') and s.list()['lists'] and 'by hand' not in s.go('check')[1], 'he is said to have done what nobody did: ' + s.go('check')[1]); r, t = s.go('on'); count(r == 0 and f'+{F.NAME}' in read('modlist') and all(x_['on'] for x_ in s.list()['lists']), t)
    P.w(Q['modlist'], read('modlist').replace('+' + F.NAME, '-' + F.NAME)); T._ls.clear(); count('by hand' in s.go('check')[1], 'he switched it off, and nobody noticed'); T.start_over(T.MO2(s.m)); T._ls.clear(); count('by hand' not in s.go('check')[1] and any('faces.py on' in x_ for x_ in asked()), 'a new profile: he is said to have switched it off there'); r, t = s.go('on'); count(r == 0 and s.go('check')[0] == 0, t)
    said_ = asked(); count(any('faces.py make' in x for x in said_) and not any('faces.py on' in x for x in said_) and not any('bodies' in x for x in said_), said_); return 'switched on behind all it builds on, and only he can switch it off'
def crowded(s):
    "A list with no place left. The game takes 254 full plugins; one more and it doesn't start, or a save is spoiled."
    s.pc(); s.go('undo'); s.go('pick', 'Gudrun', 'Nord - Berit'); full = lambda: T.plugin_places(T.MO2(s.m), s.prof)['taken']; esl = 'Skyrim VR ESL Support'; one = P.plugin(('Skyrim.esm',), []); flag = lambda: bool(T.head(f'{s.loc}/{F.ESP}')['light'])
    def fill(to, out=()):
        s.c.mods.pop('Crowd', None); s.pc(out=out); n = to - full(); s.c.bring('Crowd', None, {f'Crowd {i}.esp': one for i in range(n)}, [f'Crowd {i}.esp' for i in range(n)]); s.pc(out=out); ok(full() == to, f'{full()} and not {to}')
    fill(253, (esl,)); r, t = s.go('make'); count(r == 0 and 'no place left' not in t and not flag(), t[-500:]); r, t = s.go('on'); count(r == 0 and full() == 254 and s.go('check')[0] == 0, f'the last place: {full()} {t}')
    fill(254, (esl,)); r, t = s.go('make'); count(r == 0 and 'no place left for this plugin: it would be number 255 of 254' in t and not flag(), t[-500:]); t0 = s.rest(); r, t = s.go('on'); count(r == 2 and 'plugin 255 of 254' in t and 'Nothing was changed' in t and s.rest() == t0, t)
    P.w(f'{s.prof}/plugins.txt', open(f'{s.prof}/plugins.txt', newline='').read() + f'*{F.ESP}\r\n'); P.w(f'{s.prof}/modlist.txt', open(f'{s.prof}/modlist.txt', newline='').read().replace('\r\n', f'\r\n+{F.NAME}\r\n', 1)); T._ls.clear(); r, t = s.go('check'); count(r == 1 and '255 plugins are switched on, and the game takes 254' in t and 'Switch off something' in t, t)
    fill(254); r, t = s.go('make'); count(r == 0 and flag() and 'written as a light one' in t, t[-500:]); r, t = s.go('on'); count(r == 0 and full() == 254 and s.go('check')[0] == 0, f'{full()} {t}'); fill(200); s.go('make'); count(flag(), 'a light one becomes a full one again, and its people get other numbers in his save')
    s.go('on'); s.pc(out=(esl,)); r, t = s.go('on'); count(r == 2 and 'ESL Support is not there any more' in t, t); s.go('make'); count(not flag() and s.go('on')[0] == 0 and s.go('check')[0] == 0, 'without that support it has to be a full one')
    s.go('undo'); s.c.mods.pop('Crowd'); shutil.rmtree(f'{s.m}/mods/Crowd'); s.pc(); return 'the 255th plugin is never switched on'
def later(s):
    "What can happen afterwards: an update of ours, a hair mod switched off, a preset gone, a file gone. Always a sentence, never a broken face, and undo takes back everything."
    m = s.m; pr = s.prof; esp = f'{m}/mods/{T.MOD}/{T.ESP}'; P.w(esp, H.our_plugin(change=1)); T._ls.clear(); r, t = s.go('check'); count(r == 1 and 'has been updated since' in t and 'faces.py make' in t, t[-700:]); r, t = s.go('make'); count(r == 0 and s.go('check')[0] == 0, t[-500:]); M, Q = F.raw(f'{s.loc}/{F.ESP}', ('NPC_',)); count(not any(t_ == 'SPLO' for i, q in Q.items() if i >> 24 == 3 for t_, _ in q[2]), 'the older records are still in it')
    f = f'{s.loc}/{F.geo(s.list()["faces"][0]["id"])}'; b = open(f, 'rb').read(); os.remove(f); r, t = s.go('check'); count(r == 1 and 'is gone: python tools/faces.py make' in t, t[-500:]); s.go('make'); count(open(f, 'rb').read() == b, 'a lost head is made again')
    # a mod with parts of hers is switched off: the game would not even start, and check says so. "make" leaves that face out
    for x in ('modlist.txt', 'plugins.txt'): q = open(f'{pr}/{x}', newline='').read(); P.w(f'{pr}/{x}', q.replace('+Pretend Hair', '-Pretend Hair').replace('*Pretend Hair', 'Pretend Hair'))
    T._ls.clear(); r, t = s.go('check'); count(r == 1 and 'THE GAME WILL NOT START LIKE THIS' in t and 'Pretend Hair.esp' in t, t[-700:]); r, t = s.go('on'); count(r == 2 and 'not switched on' in t, t)
    p = f'{m}/mods/{PACK}/SKSE/Plugins/CharGen/Nord - Jorid.dds'; g = open(p, 'rb').read(); at = os.stat(p); os.remove(p); r, t = s.go('make'); count(r == 1 and '!! Eira, "Breton - Alma": left out' in t and 'Pretend Hair.esp' in t and '!! Gudrun, "Nord - Jorid": left out, because no face picture' in t and 'borrowed face' in t, t[-900:]); J = s.list(); count([(x['who'], x['slot'], x['file']) for x in J['faces']] == [('Eira', 3, 'Breton - Lotte'), ('Azhkarra', 3, 'Dark Elf - Edda'), ('Gudrun', 3, 'Nord - Berit')] and H.HAIR not in T.head(f'{s.loc}/{F.ESP}')['masters'] and s.go('check')[0] == 0, J['faces']); P.w(p, g); os.utime(p, ns=(at.st_atime_ns, at.st_mtime_ns))
    s.pc(); s.go('on'); s.go('make'); t1 = s.rest(); r, t = s.go('pick', 'Eira', 'none'); r, t = s.go('make'); count(r == 0 and not any(x['who'] == 'Eira' for x in s.list()['faces']) and s.rest() == t1, 'taking one back')
    P.w(f'{s.loc}/his.txt', 'mine'); r, t = s.go('undo'); count(r == 0 and os.listdir(s.loc) == ['his.txt'] and 'stays' in t, t); shutil.rmtree(s.loc); T._ls.clear(); count(not any(F.NAME in open(f'{pr}/{x}.txt').read() for x in ('modlist', 'plugins', 'loadorder')), 'its lines are still in the lists'); count(s.go('undo')[0] == 0 and s.go('check')[0] == 0, 'twice undone'); return 'an update, a mod gone, a preset gone: each with a sentence, and undo after it all'
def broken_off(s):
    "Cut off anywhere in the middle, the first time and when others are there already: make goes on, undo takes back everything."
    s.pc(); s.go('pick', 'Gudrun', 'Nord - Berit'); real = D.put; cuts = 0
    t0 = same(s.rest()); r, t = s.go('make'); ok(r == 0, t); want = same(s.ours()); s.go('undo'); count(same(s.rest()) == t0 and not os.path.exists(s.loc), 'undo leaves something')
    for then in ('undo', 'make'):
        for at in range(1, 30):
            s.go('pick', 'Gudrun', 'Nord - Berit'); left = [at]
            def torn(q, b):
                left[0] -= 1
                if not left[0]: os.makedirs(os.path.dirname(q), exist_ok=True); open(q + '.new', 'wb').write(b[:len(b) // 2]); raise KeyboardInterrupt
                return real(q, b)
            D.put = torn
            try: s.go('make'); done = True
            except KeyboardInterrupt: done = False; cuts += 1
            finally: D.put = real
            if then == 'make' and not done: r, t = s.go('make'); ok(r == 0 and same(s.ours()) == want, f'cut off at {at}, it does not go on: {t[-500:]} {set(same(s.ours())) ^ set(want)}')
            r, t = s.go('undo'); ok(r == 0 and same(s.rest()) == t0 and not os.path.exists(s.loc), f'cut off at {at}, undo leaves something: {t}')
            if done: break
    count(cuts > 9, f'only cut off {cuts} times')
    # taken back straight after an update of ours, and after our mod itself has been removed
    esp = f'{s.m}/mods/{T.MOD}'; b = open(f'{esp}/{T.ESP}', 'rb').read()
    for gone in (False, True):
        s.go('pick', 'Gudrun', 'Nord - Berit'); s.go('make'); s.go('on'); P.w(f'{esp}/{T.ESP}', H.our_plugin(change=2)); gone and shutil.move(esp, s.d + '/away'); gone and shutil.move(s.prof, s.d + '/profile'); T._ls.clear(); r, t = s.go('undo'); count(r == 0 and not os.path.exists(s.loc), f'undo, {gone}: {t}')
        if gone: shutil.move(s.d + '/away', esp); shutil.move(s.d + '/profile', s.prof)
        P.w(f'{esp}/{T.ESP}', b); T._ls.clear(); gone or count(same(s.rest()) == t0, 'undo after an update leaves something')
    s.pc()   # the profile that was away has its lines still
    return f'broken off {cuts} times, and each time it went on or was taken back'
def kept_apart(s):
    "Never into this repository, never into somebody else's folder, never where a link leads, and the packrefactored still finds nothing of it."
    root = PC.ROOT; PC.ROOT = s.m
    try: r, t = s.go('pick', 'Gudrun', 'Nord - Berit'); count(r == 2 and 'must never end up there' in t and not os.path.exists(s.loc), t)
    finally: PC.ROOT = root
    os.makedirs(s.loc); P.w(f'{s.loc}/his.txt', 'mine'); T._ls.clear(); count(s.go('pick', 'Gudrun', 'Nord - Berit')[0] == 2 and os.listdir(s.loc) == ['his.txt'], 'somebody else\'s folder of that name'); shutil.rmtree(s.loc); T._ls.clear()
    P.w(f'{s.loc}/{F.LIST}.new', '{"_": "Wh'); T._ls.clear(); count(s.go('undo')[0] == 0 and not os.path.exists(s.loc), 'cut off in its very first list'); c = f'{s.d}/downloads'; [P.w(f'{c}/Nord - Hilde{e}', b) for e, b in H.preset('NordRace', 60., seed=9).items()]; r, t = s.go('see', 'Gudrun', '--from', c); count('whole Nord - Hilde' in t and '4 Gudrun (Nord): ' in t and '1 Eira' not in t, 'presets that lie somewhere else: ' + t[-500:]); count(s.go('see', '--from', c + '/no')[0] == 2, 'a folder that is not there'); count(any(F.NAME == n and T.MADE[n] == F.LIST for n in T.MADE), 'the installer does not know the folder'); return 'nothing lands in the repository or in anybody\'s folder'


# ---------------------------------------------------------------- the third face of the maid
DRESS = [(0x801, 'Plain dress', (32,), 'ap\\dress_1.nif', 0x820), (0x802, 'Frilled dress', (32,), 'ap\\frill_1.nif', None), (0x803, 'Dark tights', (37,), 'ap\\boots_1.nif', None), (0x804, 'Low dress', (32,), 'ap\\low_1.nif', None), (0x805, 'Lost dress', (32,), 'ap\\nowhere_1.nif', None), (0x806, 'Tight dress', (32,), 'ap\\tight_1.nif', None)]
def dresses(s):
    "An outfit mod that knows every race but one, and what the wardrobe says about it."
    S = P.shapes(); pic = P.picture(P.cloth((40, 38, 44), seed=2)); races = [r for r in P.RACES[1:] if r != 'DremoraRace']; f = {'Aprons.esp': P.tailor(DRESS, {0x820: ['ap\\white.dds']}, races=races), 'textures/ap/white.dds': pic, 'textures/ap/cloth.dds': pic}
    for n, k in (('dress', 'gown'), ('frill', 'gown'), ('boots', 'boots'), ('low', 'low')): f[f'meshes/ap/{n}_1.nif'] = P._painted(S[k], ['textures\\ap\\cloth.dds'])
    f['meshes/ap/tight_1.nif'] = P.join(S['body'], P.tube([(0, -4, 2, 26), (0, -4, 66, 12.4, .7), (0, -2, 86, 9.2, .8), (0, -1, 98, 15, .8), (0, -1, 107, 7, .9), (0, -.8, 113, 4.3)], P.CLOTH))   # her hips come through it
    s.c.bring('Aprons', 69613, f, ['Aprons.esp']); s.pc(); return R.her(PC.Pc(s.m))[0]
def outfit(name, *items, **k): return dict(name=name, nexus=69613, confirmed=False, faces=[0, 1], dye=False, wish=True, keep_own='', pieces=[dict(plugin='Aprons.esp', item=i, id='') for i in items]) | k
def third_face(s):
    "She can wear what she couldn't, with one race more in exactly those records, before the install and after; and where it can't be done, one sentence says so and everything stays."
    fresh(s.d); who = dresses(s); A = W.load(); A[who] = [outfit('plain dress', 'Plain dress', 'Dark tights'), outfit('frilled dress', 'Frilled dress', 'Dark tights')]; W.save(A); esp = f'{s.m}/mods/Aprons/Aprons.esp'; before = open(esp, 'rb').read(); ours = f'{s.m}/mods/{T.MOD}'; shutil.move(ours, s.d + '/away'); shutil.move(s.prof, s.d + '/profile'); T._ls.clear(); t0 = s.rest()
    f3 = lambda n=0: W.load()[who][n]['faces']; fix = lambda: said(W.fix, PC.Pc(s.m), True); r, t = s.go('make', tool=R); count(r == 1 and 'fix --write first' in t, t); fix(); count(f3() == f3(1) == [0, 1], 'she can wear it already: the test tests nothing')
    r, t = s.go('see', tool=R); count(r == 0 and t.count('cannot wear it yet. 2 records') == 2 and s.rest() == t0 and not os.path.exists(s.loc), t); r, t = s.go('make', tool=R); count(r == 0 and t.count('her third face can wear it now') == 2 and R.SAY not in t, t[-900:]); count(open(esp, 'rb').read() == before and s.rest() == t0, 'the mod of the dress was touched')
    M, Q = F.raw(f'{s.loc}/{F.ESP}', ('ARMA', 'NPC_', 'FLST')); m0, O = F.raw(esp, ('ARMA',)); count(M == ['Skyrim.esm', 'Aprons.esp'] and len(Q) == 3 and all(q[0] == 'ARMA' for q in Q.values()), (M, len(Q))); dre = struct.pack('<I', H.num('Race', 'DremoraRace'))
    for i, q in Q.items(): o = O[i]; k = max(j for j, (t_, _) in enumerate(o[2]) if t_ == 'MODL') + 1; ok(q[1] == o[1] and q[3] == o[3] and q[2] == o[2][:k] + [('MODL', dre)] + o[2][k:], f'{i:08X}: more changed than the list of races')
    count(True, ''); fix(); count(f3() == f3(1) == [0, 1, 2], f'wardrobe.py does not see it: {f3()}'); L = said(K.Look, PC.Pc(s.m))[0]; b, t = said(K.outfits, L, who, 2); count(b == 0 or 'fits' in t, t); two = s.ours(); r, t = s.go('make', tool=R); count(r == 0 and s.ours() == two, 'a second run changes something'); t = s.go('see', tool=R)[1]; count(t.count('already') == 2, 'see, afterwards: ' + t)
    # with the mod installed: it has a list of such clothes, empty as it comes, and the local plugin fills it. Without the local plugin nobody puts them on
    count(all(w['reached'] == [2] for w in W.load()[who]), W.load()[who]); shutil.move(s.d + '/away', ours); shutil.move(s.d + '/profile', s.prof); T._ls.clear(); t0_ = s.rest(); r, t = s.go('check'); count(r == 1 and 'does not know of them yet' in t and 'faces.py make' in t, t); count(any('faces.py make' in x for x in T.to_switch_on(T.MO2(s.m))), 'the installer does not say it'); r, t = s.go('make'); M, Q = F.raw(f'{s.loc}/{F.ESP}', ('FLST',)); L = [struct.unpack('<I', v)[0] for t_, v in next(iter(Q.values()))[2] if t_ == 'LNAM']; count(len(Q) == 1 and [(M[x >> 24], x & 0xFFFFFF) for x in L] == [('Aprons.esp', 0x801), ('Aprons.esp', 0x803), ('Aprons.esp', 0x802)], (M, [hex(x) for x in L]))
    fix(); count(all(w['reached'] == [2] and w['faces'] == [0, 1, 2] for w in W.load()[who]), W.load()[who]); r, t = s.go('on'); count(r == 0 and s.go('check')[0] == 0, t + s.go('check')[1]); s.go('pick', 'Gudrun', 'Nord - Berit'); r, t = s.go('make'); J = s.list(); count(r == 0 and len(J['faces']) == 1 and len(J['reach']) == 3, t[-500:]); M = T.head(f'{s.loc}/{F.ESP}')['masters']; count(M[3] == T.ESP and 'Aprons.esp' in M, M); s.go('on'); r, t = s.go('check'); count(r == 0 and 'third face can wear it' in t, t[-900:]); r, t = s.go('make', tool=R); count(r == 0 and len(s.list()['faces']) == 1, 'the faces are lost over the dress')
    # which clothes sit on a made face is measured and written down, because without that she wears her own with it
    A = W.load(); A['Gudrun'] = [outfit('plain dress', 'Plain dress', 'Dark tights', faces=[0, 1, 2]), outfit('low dress', 'Low dress', faces=[0, 1, 2]), outfit('tight dress', 'Tight dress', faces=[0, 1, 2], warn={'0': 'said before'})]; W.save(A); fix(); b = open(W.FILE).read(); r, t = s.go('check', '--fit'); count(r == 0 and '(3 to change)' in t and open(W.FILE).read() == b, t[-900:]); r, t = s.go('check', '--fit', '--write'); G = {w['name']: w.get('made') for w in W.load()['Gudrun']}; count(r == 0 and G == {'plain dress': [0], 'low dress': [], 'tight dress': [0]} and 'already' in s.go('check', '--fit')[1], f'{G} {t[-900:]}'); G = W.load()['Gudrun']; count('warn' not in G[1] and list(G[2]['warn']) == ['0', '3'] and G[2]['warn']['0'] == 'said before' and 'skin comes through the cloth' in G[2]['warn']['3'], f'worn with a warning, and nobody says so: {[w.get("warn") for w in G]}')
    # another choice: what was measured on the faces from before says nothing about the new ones
    made_ = lambda: [w.get('made') for w in W.load()['Gudrun']]; count('STILL TO DO' not in s.go('check')[1], 'measured, and it asks again'); table = lambda: re.findall(r'\| Gudrun \| (Face \d of \d) \| (\d) \| (made here|borrowed)[^|]*\| ([^|]*) \|', said(W.who, PC.Pc(s.m))[1]); want = lambda order, own: [(f'Face {j + 1} of {len(order)}', str(i), 'made here' if i > 2 else 'borrowed', 'HER OWN' if i in own else 'plain dress') for j, i in enumerate(order)]; count(table() == want((3, 0, 1, 2), ()), table()); s.go('make'); count(made_() == [[0], [], [0]], 'made again just the same, and it has to be measured anew'); s.go('pick', 'Gudrun', 'Nord - Jorid', 'Nord - Berit'); s.go('make'); count(made_() == [None] * 3 and W.load()['Gudrun'][2]['warn'] == {'0': 'said before'}, f'other faces, and what was said about the ones before stays: {made_()}'); count(table() == want((3, 4, 0, 1, 2), (3, 4)), table()); r, t = s.go('check'); count(r == 0 and 'STILL TO DO' in t and 'Gudrun' in t and '--fit --write' in t, t[-600:])
    s.go('check', '--fit', '--write'); count(made_() == [[0, 1], [], [0, 1]], made_()); s.go('pick', 'Gudrun', 'Nord - Berit'); s.go('make'); count(made_() == [None] * 3, 'one dropped, and the other has its place now'); s.go('check', '--fit', '--write')
    # the mod of the dress is updated, and another plugin changes the same record after ours
    P.w(esp, H.edit(before, 'ARMA', lambda F_: [(k, b'ap\\dress_1.nif\0' if v == b'ap\\frill_1.nif\0' else v) for k, v in F_])); T._ls.clear(); r, t = s.go('check'); count(r == 1 and 'has been updated since' in t and 'reach.py make' in t, t[-700:]); r, t = s.go('make', tool=R); count(r == 0 and s.go('check')[0] == 0, t[-500:]); P.w(esp, before)
    # taking it back: she can't wear it any more, the file says so, and he is told what that means
    # cut off anywhere while it is taken back: a second undo does the rest, and nobody is left down for a dress the game doesn't draw on her
    T._ls.clear(); keep = open(W.FILE, 'rb').read(); s.go('make'); s.go('on'); shutil.copytree(s.m, s.d + '/whole', symlinks=True); real = D.put, os.remove, W.save; cuts = 0
    for at in range(1, 60):
        shutil.rmtree(s.m); shutil.copytree(s.d + '/whole', s.m, symlinks=True); open(W.FILE, 'wb').write(keep); T._ls.clear(); left = [at]
        def once(f):
            def g(*a):
                left[0] -= 1
                if not left[0]: raise KeyboardInterrupt
                return f(*a)
            return g
        D.put, os.remove, W.save = map(once, real)
        try: s.go('undo'); done = True
        except KeyboardInterrupt: done = False; cuts += 1
        finally: D.put, os.remove, W.save = real
        T._ls.clear(); clean = f3() == f3(1) == [0, 1] and not any('made' in w or 'reached' in w for n in (who, 'Gudrun') for w in W.load()[n]); ok(clean or os.path.exists(f'{s.loc}/{F.LIST}'), f'cut off at {at}: the file is wrong still, and nothing knows of it any more'); r, t = s.go('undo'); ok(r == 0 and f3() == f3(1) == [0, 1] and not any('made' in w or 'reached' in w for n in (who, 'Gudrun') for w in W.load()[n]) and not os.path.exists(s.loc) and same(s.rest()) == same(t0_), f'cut off at {at}, the second undo leaves something: {t[-600:]}')
        if done: break
    count(cuts > 9, f'only cut off {cuts} times'); shutil.rmtree(s.m); shutil.move(s.d + '/whole', s.m); open(W.FILE, 'wb').write(keep)
    T._ls.clear(); r, t = s.go('undo'); count(r == 0 and f3() == f3(1) == [0, 1] and 'her own dress on there again' in t and not os.path.exists(s.loc) and not any('made' in w for w in W.load()['Gudrun']), t); return 'the third face wears both dresses, and gives them back'
def third_face_not(s):
    "Every way it can't be done."
    who = R.her(PC.Pc(s.m))[0]; esp = f'{s.m}/mods/Aprons/Aprons.esp'; before = open(esp, 'rb').read()
    def case(name, *items, change=None, why='', others=()):
        A = W.load(); A[who] = [outfit(name, *items, confirmed=True), *others]; W.save(A); P.w(esp, change(before) if change else before); T._ls.clear(); r, t = s.go('make', tool=R); l = [x for x in t.split('\n') if x.startswith(R.SAY)]; count(r == 1 and len(l) == 1 and name in l[0] and why in l[0], f'{name}: {r} {t[-900:]}'); said(W.fix, PC.Pc(s.m), True); w = W.load()[who][0]; count(2 not in w['faces'], f'{name}: the file says she can wear it'); return t
    case('hole', 'Low dress', why='a part of her would be missing in it'); count(not os.path.exists(s.loc) or not s.list()['reach'] and not os.path.exists(f'{s.loc}/{F.ESP}'), f'what does not sit stays in the plugin: {os.listdir(s.loc) if os.path.isdir(s.loc) else 0}')
    case('nothing there', 'Lost dress', why='is not there'); case('for men only', 'Plain dress', change=lambda b: H.edit(b, 'ARMA', lambda F_: [q for q in F_ if q[0] != 'MOD3']), why='has no shape for a woman'); case('unknown field', 'Plain dress', change=lambda b: H.edit(b, 'ARMA', lambda F_: F_ + [('ZZZZ', b'\0' * 4)]), why='not known here'); case('torn', 'Plain dress', change=lambda b: b[:40], why='')
    t = case('shared', 'Low dress', 'Dark tights', others=[outfit('frilled dress', 'Frilled dress', confirmed=True)], why='would be missing'); count('"frilled dress": her third face can wear it now' in t and W.load()[who][1]['faces'] == [0, 1, 2], 'one that does not sit takes the good one along: ' + t[-600:]); s.go('undo'); P.w(esp, before)
    # what only fits badly is worn, and it says so
    A = W.load(); A[who] = [outfit('tight dress', 'Tight dress', confirmed=True)]; W.save(A); T._ls.clear(); r, t = s.go('make', tool=R); count(r == 0 and 'her third face can wear it now' in t and R.SAY not in t, t[-600:]); said(W.fix, PC.Pc(s.m), True); r, t = said(K.outfits, said(K.Look, PC.Pc(s.m))[0], who, None, True); w = W.load()[who][0]; count(w['faces'] == [0, 1, 2] and 'skin comes through' in w['warn']['2'] and 'misfit' not in w, w); s.go('undo'); P.w(esp, before)
    # his own patch, which comes later, stays the winner of everything but the list
    s.c.bring('Patch', None, {'Aprons Patch.esp': P.plugin(('Skyrim.esm', 'Aprons.esp'), [('ARMA', i, [(t_, v if t_ != 'DNAM' else b'\5' + v[1:]) for t_, v in q[2]]) for i, q in F.raw(esp, ('ARMA',))[1].items() if i & 0xFFFFFF == 0xF00])}, ['Aprons Patch.esp']); s.pc(); A = W.load(); A[who] = [outfit('plain dress', 'Plain dress', confirmed=True)]; W.save(A); r, t = s.go('make', tool=R); M, Q = F.raw(f'{s.loc}/{F.ESP}', ('ARMA',)); count(r == 0 and 'Aprons Patch.esp' not in M and dict(next(iter(Q.values()))[2])['DNAM'][0] == 5, 'his patch is lost: ' + t[-500:]); s.go('on'); L = open(f'{s.prof}/plugins.txt').read().split('\r\n'); L = [l for l in open(f'{s.prof}/plugins.txt').read().splitlines()]; count(L.index('*' + F.ESP) > L.index('*Aprons Patch.esp'), L)
    b = open(f'{s.prof}/plugins.txt', newline='').read(); l = '*Aprons Patch.esp\r\n'; P.w(f'{s.prof}/plugins.txt', b.replace(l, '') + l); T._ls.clear(); r, t = s.go('check'); count(r == 1 and 'in front of something it builds on' in t, t[-500:]); r, t = s.go('on'); count(s.go('check')[0] == 0, t); s.go('undo'); return 'where it cannot be done there is one sentence, and she keeps her own dress there'

def third_face_dyed(s):
    """The same dress, dyed for her: a dyed copy has its own list of who may wear it. She wears it on that face, also when only half of it could be dyed, and "undo" says that the copy has to go as well. After
    the two of them nothing says any more that she can, neither for the game nor for the next build."""
    import house_spec, pretend; fresh(s.d); who = dresses(s); hide = P.picture(P.cloth((110, 75, 45), seed=4)); mod = f'{s.m}/mods/Aprons'; boots = f'{mod}/meshes/ap/boots_1.nif'; plain = open(boots, 'rb').read(); fix = lambda: said(W.fix, PC.Pc(s.m), True); me = lambda: W.load()[who][0]; LOC = D.ESP
    race = lambda p: W.race(p, 'true', W.house()[1]); go = lambda *a: said(D.main, [*a, '--mo2', s.m, '--backup', f'{s.d}/backup'])
    def game():   # what the scripts would be told by the next build
        was = house_spec.HL.WARDROBE; house_spec.HL.WARDROBE = {who: [dict(w, measured=True) for w in W.load()[who]]}
        try: g = house_spec.wardrobe(pretend.FK)
        finally: house_spec.HL.WARDROBE = was
        return dict(third=bool(g['Fits'][0] & 4), lent=[bool(x & 4) for x in g['Reached']], of=g['Plugins'])
    for half in (False, True):
        P.w(f'{mod}/textures/ap/hide.dds', hide); P.w(boots, P._painted(plain, ['textures\\ap\\hide.dds']) if half else plain); T._ls.clear(); A = W.load(); A[who] = [outfit('plain dress', 'Plain dress', 'Dark tights', dye=True)]; W.save(A); fix(); s.go('make', tool=R); count('STILL TO DO: data/wardrobe.json' in s.go('check')[1], 'nobody says that the file has to be told'); fix(); count(game() == dict(third=True, lent=[True, True], of=['Aprons.esp'] * 2) and 'STILL TO DO: data/wardrobe.json' not in s.go('check')[1], game())
        r, t = go('make', '--for', 'her'); count(r == 0 and [q['plugin'] for q in me()['pieces']] == ([LOC, 'Aprons.esp'] if half else [LOC] * 2), f'half dyed {half}: {[q["plugin"] for q in me()["pieces"]]} {t[-900:]}'); count(all(game()['lent']), 'nobody has looked at the copies yet, and she would wear them'); count('STILL TO DO: data/wardrobe.json' in s.go('check')[1], 'dyed since, and nobody says so')
        fix(); g = game(); count(g['third'] and g['lent'] == [False, half] and me()['reached'] == [2], f'half dyed {half}: {g} {me()}'); L_ = s.list()['reach']; count(any(f'{x["id"]}' for x in L_) and 'STILL TO DO: data/wardrobe.json' not in s.go('check')[1], 'check'); s.go('on'); go('on')
        r, t = s.go('undo'); count(r == 1 and 'STILL TO DO' in t and 'dye.py undo' in t and me()['faces'] == [0, 1] and 'reached' not in me() and not any('lent' in q for q in me()['pieces'] + me()['dyed_from']), t); p = PC.Pc(s.m); count(half or p.fits(W.look_up(p, me()['pieces'][0])[0], race(p)), 'the copy no longer lets her in: then nothing has to be said'); fix(); count(me()['faces'] == [0, 1] and not game()['third'], 'the file believes the copy')
        r, t = go('undo'); T._ls.clear(); p = PC.Pc(s.m); count(r == 0 and [q['plugin'] for q in me()['pieces']] == ['Aprons.esp'] * 2 and not p.fits(W.look_up(p, me()['pieces'][0])[0], race(p)), t); fix(); count(me()['faces'] == [0, 1] and not game()['third'], me()); count(s.go('undo')[0] == 0, 'a second time')
    P.w(boots, plain); return 'dyed as well, whole or by half, and both ways back'


def everything(only=()):
    global N
    N = 0; SEEN.clear(); out = []; bad = []; d = tempfile.mkdtemp(prefix='tm_faces_'); T.busy = lambda mo: []; files = W.FILE, W.HOUSE
    try:
        fresh(d); s = Desk(d)
        for f in (looked_over, picked, made, switched_on, later, crowded, broken_off, kept_apart, third_face, third_face_dyed, third_face_not):
            if only and f.__name__ not in only: continue
            t0 = time.time()
            try:
              with quicker(f is made): out.append(f(s) + ('' if not os.environ.get('TM_TIMES') else f' [{time.time() - t0:.0f} s]'))
            except Exception as e:
                import traceback; bad.append(f'{f.__name__}: ' + (str(e)[:900] if isinstance(e, AssertionError) else traceback.format_exc()[-1500:]))
    finally: shutil.rmtree(d, ignore_errors=True); W.FILE, W.HOUSE = files; T.busy = BUSY
    return bad, f'{N} tests: ' + '; '.join(out)
if __name__ == '__main__':
    t = time.time(); b, o = everything(sys.argv[1:]); print(o); [print('FAIL', x) for x in b]; print(round(time.time() - t, 1), 's'); sys.exit(bool(b))
