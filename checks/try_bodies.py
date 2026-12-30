"""Tries tools/bodies.py on a pretend gaming PC: an older and a newer OBody, a body with sliders, and the mod that makes bodies sway, all made up here. What it writes is read back the way OBody and CBPC read it (their sources
were read for that, nothing of them is in here). Whatever is missing, nothing may be made, his own settings may never change, and everybody keeps the body she has.   python checks/try_bodies.py"""
import json, os, re, shutil, struct, sys, tempfile, time
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path[:0] = [ROOT + '/tools', ROOT + '/checks', ROOT + '/installer']
import pretend as P, pretend_heads as H, bodies as B, faces as F, pc as PC, dye as D, wardrobe as W
from gaming_pc import tree, said, ok
T = PC.T; BUSY = T.busy; N = 0; S_ = 'SKSE/Plugins/'; PEOPLE = F.people(); STONE = 'Steinvor'
same = lambda t: {k: v if isinstance(v, str) else v[0] for k, v in t.items()}   # without the times
def count(x, why):
    global N
    ok(x, why); N += 1


# ---------------------------------------------------------------- the mods on that PC
names = {'type': 'array', 'items': {'type': 'string'}}; ids = {'type': 'object', 'patternProperties': {r'\.es[pml]$': {'type': 'object', 'patternProperties': {'^[0-9A-Fa-f]{1,8}$': names}, 'additionalProperties': False}}, 'additionalProperties': False}
RULES = {'$schema': 'http://json-schema.org/draft-07/schema#', 'type': 'object', 'properties': {'npcFormID': {'$ref': '#/definitions/ids'}, 'npc': {'type': 'object', 'additionalProperties': names}, 'blacklistedNpcs': names, B.RANDOM: {**names, 'uniqueItems': True}, 'blacklistedPresetsShowInOBodyMenu': {'type': 'boolean'}, 'raceFemale': {'type': 'object', 'additionalProperties': names}}, 'required': ['npcFormID', 'npc', B.RANDOM], 'additionalProperties': False, 'definitions': {'ids': ids}}
SET = {'npcFormID': {'Skyrim.esm': {'00013BA3': ['Some Shape']}}, 'npc': {'Somebody': ['Some Shape']}, 'blacklistedNpcs': ['The Tall Lady'], B.RANDOM: ['Zeroed'], 'blacklistedPresetsShowInOBodyMenu': True, 'raceFemale': {}}
def xml(*L): return '<?xml version="1.0"?>\n<SliderPresets>\n' + ''.join(f'  <Preset name="{n}" set="{s}">\n    <Group name="{g}"/>\n    <SetSlider name="Waist" size="big" value="40"/>\n  </Preset>\n' for n, s, g in L) + '</SliderPresets>\n'
SHELF = {'CalienteTools/BodySlide/SliderPresets/theirs.xml': xml(('Zeroed', 'CBBE 3BA', '3BA'), ('Some Shape', 'CBBE 3BA', '3BA'), ('Some Outfit', 'A Dress', 'CBBE'), ('For him', 'HIMBO', 'HIMBO')).encode(), 'CalienteTools/BodySlide/SliderPresets/deeper/lost.xml': xml(('Lost', 'CBBE 3BA', '3BA')).encode()}
def obody(new=False, J=None, rules=None): return {S_ + 'OBody.dll': b'MZ pretend OBody ' + (b'Data/SKSE/Plugins/OBody/obody_includes' if new else b'one file'), S_ + 'OBody_presetDistributionConfig.json': b'\xef\xbb\xbf' + json.dumps(J or SET, indent=2).encode(), S_ + 'OBody_presetDistributionConfig_schema.json': json.dumps(rules or RULES).encode()}
def cbpc(knows=b'IsActorBase ActorName'): return {S_ + 'cbp.dll': b'MZ pretend ' + knows, S_ + 'CBPCMasterConfig.txt': b'[ConfigMap]\r\nNPC L Breast=LBreast\r\nNPC R Breast=RBreast\r\nHDT Belly=Belly\r\n[Other]\r\nx=y\r\n', S_ + 'CBPConfig.txt': b'# all of them\r\nTuning.rate 0\r\nLBreast.stiffness 0.08 0.1\r\nLBreast.damping 0.9\r\nLBreast.Zmaxoffset 9\r\nLButt.stiffness 0.2\r\nLButt.Zmaxoffset 4\r\n', S_ + 'CBPConfig_3b.txt': b'Conditions = IsFemale()\r\nPriority = 40\r\nLBreast.stiffness 5\r\nLThigh.Xmaxoffset 3\r\n'}


# ---------------------------------------------------------------- read as those two mods read it
def handed_out(m, prof, new):
    "What OBody would do with everybody: ({number of a record of ours: preset}, presets for strangers, {preset: sliders})"
    p = PC.Pc(m, prof); q = lambda n: open(p.find(n, loose=True)[1], 'rb').read(); J = json.loads(q(B.CONFIG).decode('utf-8-sig')); out = {}; shelf = {}; seen = set()
    if new:
        L = sorted({f for n, h in p.homes for d in [T.ci(h, 'SKSE', 'Plugins', 'OBody', 'obody_includes')] if d for f in os.listdir(d)})
        for f in L:
            for k, v in json.loads(q(f'{S_}OBody/obody_includes/{f}')).items(): J[k] = J.get(k, []) + v if isinstance(v, list) else {**J.get(k, {}), **v}
    else: ok(not B.wrong(J, RULES), 'the game would stop: ' + B.wrong(J, RULES))
    for n, h in p.homes:
        d = T.ci(h, 'CalienteTools', 'BodySlide', 'SliderPresets')
        for f, x in (T.ls(d).items() if d else ()):
            if f in seen or not f.endswith('.xml') or B.SKIP.search('Data\\CalienteTools\\BodySlide\\SliderPresets\\' + f): continue
            seen.add(f)
            for a, s, body in re.findall(r'<Preset name="([^"]*)" set="([^"]*)">(.*?)</Preset>', open(x, encoding='utf-8').read(), re.S):
                if not B.SKIP.search(a): shelf[a] = s, {(k, z): float(v) / 100 for k, z, v in re.findall(r'<SetSlider name="([^"]*)" size="(\w+)" value="([^"]*)"', body)}
    for plug, L in J['npcFormID'].items():
        for i, v in L.items(): ok(re.fullmatch('[0-9A-Fa-f]{1,8}', i), f'{i} would run past its end'); out[plug.lower(), int(i, 16) & 0xFFFFFF] = v[0]
    return {i: n for (g, i), n in out.items() if g == T.ESP.lower()}, [n for n, (s, _) in shelf.items() if n not in J[B.RANDOM] and not B.HIS.search(s)], shelf
def sways(m, prof, i):
    "What CBPC would let move on the record with this number: {part: how far at most}"
    p = PC.Pc(m, prof); L = []
    for f, q in B.skse(p).items():
        if not f.startswith('cbpconfig'): continue
        c = {}; cond, prio = None, 0
        for l in open(q, encoding='utf-8').read().split('\n'):
            l = l.split('#')[0].strip()
            if '=' in l: k, v = [x.strip() for x in l.split('=', 1)]; cond, prio = (v, prio) if k == 'Conditions' else (cond, float(v))
            elif '.' in l: a, r = l.split('.', 1); r = r.split(); c.setdefault(a, {})[r[0]] = float(r[1])
        if cond is None or any(re.fullmatch(r'IsFemale\(\)', x) or (y := re.fullmatch(r'IsActorBase\((.*)\|(\w+)\)', x)) and y[1] == T.ESP and int(y[2], 16) == i or re.fullmatch(rf'ActorName\({STONE}\)', x) and i in B.forms(B.Now(m), STONE) for x in cond.split(' OR ')): L.append((prio if cond else -1, c))
    c = max(L, key=lambda x: x[0])[1]; far = {a: max([abs(v) for k, v in q.items() if 'offset' in k] or [5.]) for a, q in c.items()}; return far


class Desk:
    def __init__(s, d, new=False, body=None): s.d = d; s.c = P.Closet(d, {'OBody NG': (77016, obody(new), []), 'Her Body': (30174, body or BODY, []), 'Some Presets': (None, SHELF, []), 'Sway': (21224, cbpc(), [])}); s.m = s.c.m; s.loc = f'{s.m}/mods/{B.NAME}'; s.c.pc((), ()); s.prof = H.installed(s.c); T._ls.clear()
    def go(s, *a): return said(B.main, [*a, '--mo2', s.m, '--backup', f'{s.d}/backup'])
    def rest(s): return tree(s.m, B.NAME)
    def ours(s): return same(tree(s.loc, 'no such')) if os.path.isdir(s.loc) else {}
    def put(s, mod, files): [P.w(f'{s.m}/mods/{mod}/{k}', v) for k, v in files.items()]; T._ls.clear()
    def off(s, mod, on=False):
        for pr in (s.prof, s.c.pr): f = f'{pr}/modlist.txt'; t = open(f, newline='').read(); P.w(f, t.replace(f'-{mod}\r\n', f'+{mod}\r\n') if on else t.replace(f'+{mod}\r\n', f'-{mod}\r\n'))
        T._ls.clear()
    def list(s): return json.load(open(f'{s.loc}/{B.LIST}'))
BODY = None


# ---------------------------------------------------------------- one thing after the other
def nothing_there(s):
    "Whatever is missing or not as it should be: a sentence that says what, and nothing is made."
    t0 = s.rest(); r, t = s.go('see'); ok(r == 0 and s.rest() == t0 and not os.path.exists(s.loc), t); count(all(f'{i + 1} {w}: shoulders' in t for i, w in enumerate(PEOPLE)) and 'Legs, it moves the edge at the ankle' in t and 'reads one settings file only' in t and 'nothing on her sways' in t, t)
    def no(why, a=(), b=()):
        r, t = s.go('make'); count(r == 2 and why in t[t.index('STOPPED:'):] and 'keep the body they have' in t and 'Nothing was changed' in t and not os.path.exists(s.loc), f'"{why}": {r} {t[-700:]}'); a and s.put(*a); [os.remove(f'{s.m}/mods/{x}') for x in b]; T._ls.clear()
    s.off('OBody NG'); no('OBody is not in this mod list'); s.off('OBody NG', True); f = B.CONFIG
    os.remove(f'{s.m}/mods/OBody NG/{f}'); no('not its settings', ('OBody NG', {f: b'{"npc": {,}'})); no('cannot be read', ('OBody NG', {f: json.dumps({**SET, 'npc': 3}).encode()})); no('don\'t fit its own rules', ('OBody NG', {f: json.dumps({**SET, B.RANDOM: ['Zeroed', 'Some Shape']}).encode()})); no('no woman\'s preset left', ('OBody NG', obody()))
    s.put('OBody NG', {B.SCHEMA: json.dumps({**RULES, 'dependencies': {'npc': ['x']}}).encode()}); no('a rule this doesn\'t know (dependencies)', ('OBody NG', obody()))
    P.w(f'{s.m}/overwrite/{f}', json.dumps(SET)); T._ls.clear(); no('lies in Overwrite'); shutil.rmtree(f'{s.m}/overwrite/SKSE'); T._ls.clear()
    a = 'meshes/actors/character/character assets/femalebody'; s.off('Some Presets'); no('no preset for the installed kind of body'); s.off('Some Presets', True)
    for k, b, why in (('.tri', None, 'has no slider file'), ('.tri', b'PIRT\5\0', 'cannot be read'), ('.tri', H.tri_file('Something else', {'Arms': np.ones((9, 3))}), 'don\'t belong together'), ('.tri', H.slider_body(only=('Arms', 'NippleSize', 'Waist'))[a + '.tri'], 'Only 2 of the 3 sliders'), ('_0.nif', b'Gamebryo', 'cannot be read')): (os.remove(f'{s.m}/mods/Her Body/{a}{k}') if b is None else s.put('Her Body', {a + k: b})); T._ls.clear(); no(why, ('Her Body', BODY))
    s.put('Her Body', H.slider_body(straight=1.)); no('doesn\'t measure like a grown woman\'s', ('Her Body', BODY)); s.put('Her Body', H.body_mod()); os.remove(f'{s.m}/mods/Her Body/{a}.tri'); no('has no slider file', ('Her Body', BODY)); count(s.rest().keys() == t0.keys() and same(s.rest()) == same(t0), 'the test left something'); return 'whatever is missing, nothing is made'
def older(s):
    "OBody 4.4.3: a copy of his settings with ours in it, in our folder. His file stays as it is, everybody gets her own body, and no stranger gets one."
    t0 = s.rest(); r, t = s.go('make'); ok(r == 0 and 'for 8 of 8' in t, t); count(s.rest() == t0 and set(s.ours()) >= {B.CONFIG, B.PRESETS, B.STILL, B.NOTE, B.LIST} and B.INCLUDE not in s.ours(), sorted(s.ours())); one = s.ours(); r, t = s.go('make'); count(r == 0 and t.count('\n0 files written') == 1 and s.ours() == one, 'a second run changes something: ' + t[-300:]); r, t = s.go('check'); count(r == 1 and 'not switched on' in t, t)
    J = json.loads(open(f'{s.loc}/{B.CONFIG}').read()); count({k: v for k, v in J.items() if k not in ('npcFormID', B.RANDOM)} == {k: v for k, v in SET.items() if k not in ('npcFormID', B.RANDOM)} and J['npcFormID']['Skyrim.esm'] == SET['npcFormID']['Skyrim.esm'] and J[B.RANDOM][:1] == ['Zeroed'], 'the copy is no copy'); mo = T.MO2(s.m); count(any('bodies.py on' in x for x in T.to_switch_on(mo)), T.to_switch_on(mo))
    # his OBody stands above our mod in the list: ours has to go above both
    f = f'{s.prof}/modlist.txt'; b = open(f, newline='').read().replace('+OBody NG\r\n', ''); P.w(f, b.replace(f'+{T.MOD}\r\n', f'+OBody NG\r\n+{T.MOD}\r\n')); T._ls.clear(); r, t = s.go('on'); L = open(f, newline='').read().split('\r\n'); count(r == 0 and L.index('+' + B.NAME) < L.index('+OBody NG') < L.index('+' + T.MOD), L); r, t = s.go('check'); count(r == 0 and '8 bodies, all there and up to date' in t, t); u = s.rest(); count('Nothing changed' in s.go('on')[1] and s.rest() == u, 'twice on'); return reads(s, False, 'the older OBody')
def reads(s, new, what):
    G, pool, shelf = handed_out(s.m, T.PROFILE, new); p = B.Now(s.m); count(all({G.get(i) for i in B.forms(p, w)} == {f'TML resident {k + 1}'} and len(B.forms(p, w)) == 6 for k, w in enumerate(PEOPLE)), G); count(pool == ['Some Shape'], f'strangers get {pool}'); body = B.Body(p); M = {}
    for k, w in enumerate(PEOPLE):
        kind, X = shelf[f'TML resident {k + 1}']; ok(kind == 'CBBE 3BA' and all(-.4 <= v <= 1 for v in X.values()), X); D_ = {**body.good, **body.muscle}; want = F.look_of(w)['body']
        for weight in (0, 40, 100):   # OBody mixes the two ends by the weight, and the game does the same with the thin and the full body
            t = weight / 100; at = body.P[0] * (1 - t) + body.P[1] * t + sum((X[q, 'small'] + (X[q, 'big'] - X[q, 'small']) * t) * D_[q] for q in {q for q, _ in X}); m = body.size(at); M[w, weight] = m; off = {q: round((m[q] / body.ref[q] - 1) / B.PARTS[q] - want[q], 2) for q in B.PARTS if abs((m[q] / body.ref[q] - 1) / B.PARTS[q] - want[q]) > .3}; ok(not off, f'{w} at weight {weight}: {off}'); ok(m['waist'] < m['hips'] / 1.12 and m['bust'] > 1.05 * m['under'], f'{w} is not shaped like a grown woman')
    q = lambda k, a, b: (M[a, 40][k] - M[b, 40][k]) / body.ref[k]; count(q('arms', 'Gudrun', 'Linn') > .12 and q('shoulders', 'Steinvor', 'Maud') > .04 and q('waist', 'Gudrun', 'Quintilla') > .06, 'they are all alike'); count(len({tuple(round(v, 1) for v in M[w, 40].values()) for w in PEOPLE}) == 8, 'two of them have one body')
    i = B.forms(p, STONE); far = [sways(s.m, T.PROFILE, k) for k in i]; count(all(set(x) == {'LBreast', 'RBreast', 'Belly', 'LButt', 'LThigh'} and not any(x.values()) for x in far), far); count(sways(s.m, T.PROFILE, B.forms(p, 'Gudrun')[0]).get('LThigh') == 3, 'the others stand still as well'); return f'{what}: eight bodies, one for each, the same at every weight'
def later(s):
    "He changes his settings, builds the body anew, updates OBody or our mod: check says so each time, and make puts it right."
    def then(why):
        T._ls.clear(); r, t = s.go('check'); count(r == 1 and why in t and 'bodies.py make' in t, f'"{why}": {t}'); r, t = s.go('make'); ok(r == 0, t); r, t = s.go('check'); count(r == 0, f'after "{why}": {t}')
    s.put('OBody NG', {B.CONFIG: json.dumps({**SET, B.SHOWN: False}).encode()}); t = s.go('see')[1]; count('do not show up' in t and B.SHOWN in t, t); s.put('OBody NG', {B.CONFIG: json.dumps(SET).encode()}); count('can be picked by hand' in s.go('see')[1], 'the switch is on')
    s.put('OBody NG', {B.CONFIG: json.dumps({**SET, 'npc': {'Another': ['Some Shape']}}).encode()}); then('settings have been changed since'); count(json.load(open(f'{s.loc}/{B.CONFIG}'))['npc'] == {'Another': ['Some Shape']}, 'still the old copy')
    s.put('Her Body', H.slider_body((0., 1.))); then('built anew since'); X = s.list()['presets']; count(any(a != b for S in X.values() for a, b in S.values()), 'a body with two ends needs presets with two ends'); reads(s, False, ''); s.put('Her Body', BODY); s.go('make'); count(all(a == b for S in s.list()['presets'].values() for a, b in S.values()), 'the usual body: both ends alike')
    esp = f'{s.m}/mods/{T.MOD}/{T.ESP}'; b = open(esp, 'rb').read(); k = B.forms(B.Now(s.m), 'Eira')[0]; P.w(esp, b.replace(struct.pack('<I', 3 << 24 | k), struct.pack('<I', 3 << 24 | 0xABCDE))); then('these numbers may be other people'); count('0ABCDE' in json.load(open(f'{s.loc}/{B.CONFIG}'))['npcFormID'][T.ESP], 'the old numbers'); P.w(esp, b); T._ls.clear(); s.go('make')
    f = f'{s.loc}/{B.PRESETS}'; q = open(f, 'rb').read(); os.remove(f); then('is gone')
    P.w(f'{s.m}/overwrite/{B.CONFIG}', json.dumps(SET)); T._ls.clear(); r, t = s.go('check'); count(r == 1 and 'Overwrite' in t, t); shutil.rmtree(f'{s.m}/overwrite/SKSE'); T._ls.clear(); m = f'{s.prof}/modlist.txt'; L = open(m, newline='').read(); P.w(m, L.replace(f'+{B.NAME}\r\n', '').replace('+OBody NG\r\n', f'+OBody NG\r\n+{B.NAME}\r\n')); T._ls.clear(); r, t = s.go('check'); count(r == 1 and 'stands above it and wins' in t, t); s.go('on'); count(open(m, newline='').read() == L and s.go('check')[0] == 0, 'our line does not go back up'); 
    # switched off after it had been on: that was he. Put into the list switched off before we ever were in it: that was Mod Organizer, and nobody has decided anything
    P.w(m, L.replace('+' + B.NAME, '-' + B.NAME)); T._ls.clear(); r, t = s.go('on'); c, u = s.go('check'); count(r == 1 and 'by hand' in t and '-' + B.NAME in open(m, newline='').read(), t); count(c == 1 and 'by hand' in u and 'tick it' in u and 'bodies.py undo' in u and not any('bodies.py on' in x for x in T.to_switch_on(T.MO2(s.m))), u)
    J = s.list(); lists = J['lists']; J['lists'] = []; P.w(f'{s.loc}/{B.LIST}', json.dumps(J)); T._ls.clear(); seen = open(m, newline='').read(); r, t = s.go('check'); count(r == 1 and 'not switched on yet: python tools/bodies.py on' in t and any('bodies.py on' in x for x in T.to_switch_on(T.MO2(s.m))), t)
    r, t = said(B.main, ['on', '--mo2', s.m, '--backup', f'{s.m}/mods/here']); count(r == 2 and open(m, newline='').read() == seen, 'the backup was refused, and yet something was changed: ' + t); r, t = s.go('on'); at = next(x[len('The lists as they were: '):] for x in t.splitlines() if x.startswith('The lists as they were')); count(r == 0 and open(m, newline='').read() == L and s.go('check')[0] == 0, t); count(open(f'{at}/modlist.txt', newline='').read() == seen, 'the copy is not the list as it was')
    J = s.list(); J['lists'] = lists; P.w(f'{s.loc}/{B.LIST}', json.dumps(J)); P.w(m, L); T._ls.clear()
    s.off('OBody NG'); r, t = s.go('check'); count(r == 1 and 'OBody is not in this mod list' in t and 'bodies.py undo' in t, t); s.off('OBody NG', True); s.put('OBody NG', {S_ + 'OBody.dll': obody(True)[S_ + 'OBody.dll']}); then('another version'); count(B.CONFIG not in s.ours() and B.INCLUDE in s.ours(), sorted(s.ours())); return 'an update of anything is noticed, and made good'
def newer(s):
    "OBody 5: only a small file of ours beside his."
    J = json.load(open(f'{s.loc}/{B.INCLUDE}')); count(set(J) == {'npcFormID', B.RANDOM} and set(J['npcFormID']) == {T.ESP} and len(J['npcFormID'][T.ESP]) == 48, J.keys()); return reads(s, True, 'the newer OBody')
def his_choice(s):
    "What he has decided himself about one of them stays; and the one of stone, with other versions of the mod that makes bodies sway."
    i = B.forms(B.Now(s.m), 'Linn')
    for new in (True, False): J = {**SET, 'npcFormID': {**SET['npcFormID'], T.ESP.lower(): {f'00{k:06x}': ['Some Shape'] for k in i}}, 'blacklistedNpcs': ['Maud']}; s.put('OBody NG', obody(new, J)); r, t = s.go('make'); G, *_ = handed_out(s.m, T.PROFILE, new); count(r == 0 and 'somebody\'s own choice' in t and {G[k] for k in i} == {'Some Shape'} and 'keep it away from anybody called Maud' in t, f'{new}: {t[-900:]}')
    s.put('OBody NG', obody()); g = f'{s.loc}/{B.STILL}'; s.put('Sway', cbpc(b'ActorName only')); s.go('make'); count(f'Conditions = ActorName({STONE})' in open(g).read() and not any(sways(s.m, T.PROFILE, B.forms(B.Now(s.m), STONE)[0]).values()), open(g).read()[:300]); s.put('Sway', cbpc(b'nothing')); r, t = s.go('make'); count(r == 0 and not os.path.exists(g) and 'cannot be told about one person' in t, t[-500:]); s.off('Sway'); r, t = s.go('make'); count(r == 0 and 'nothing has to be stopped' in t, t[-500:]); s.off('Sway', True); s.put('Sway', cbpc()); s.go('make'); return 'his own choice stays'
def grown(s):
    "A sheet that would make her look like somebody who is not grown is not followed: she keeps the installed body, and the others get theirs."
    look = F.look_of
    try:
        F.look_of = lambda w: {**look(w), 'body': {**look(w)['body'], 'waist': 2.4, 'hips': -2.5, 'belly': 1}} if w == 'Linn' else look(w); r, t = s.go('make'); G, *_ = handed_out(s.m, T.PROFILE, False); count(r == 1 and 'who is not grown. She keeps the body that is installed' in t and 'for 7 of 8' in t and not set(B.forms(B.Now(s.m), 'Linn')) & set(G) and len(G) == 42, t[-1500:])
        F.look_of = lambda w: {**look(w), 'body': {**look(w)['body'], 'bust': -3.2, 'ribs': 1}} if w == 'Linn' else look(w); r, t = s.go('make'); count(r == 1 and 'bust against the ribs' in t and 'for 7 of 8' in t, t[-1500:])
    finally: F.look_of = look
    count(s.go('make')[0] == 0, 'and back'); return 'no body that is not a grown woman\'s'
def follow(s):
    "Clothes built with sliders take on her body, the others keep their own shape: see names those, and only those."
    keep = W.FILE; W.FILE = f'{s.d}/wardrobe.json'; shutil.copy(keep, W.FILE); A = W.load(); G = P._painted(P.shapes()['gown'], ['textures\\ap\\cloth.dds'])
    try:
        A['Gudrun'] = [dict(name=n, nexus=69613, confirmed=True, faces=[0, 1, 2], dye=False, keep_own='', pieces=[dict(plugin='Aprons.esp', item=i, id=x)]) for n, i, x in (('soft dress', 'Soft dress', '000801'), ('stiff dress', 'Stiff dress', '000802'), ('lost dress', 'Lost dress', '000803'))]; W.save(A)
        s.c.bring('Aprons', 69613, {'Aprons.esp': P.tailor([(0x801, 'Soft dress', (32,), 'ap\\soft_1.nif', None), (0x802, 'Stiff dress', (32,), 'ap\\stiff_1.nif', None), (0x803, 'Lost dress', (32,), 'ap\\nowhere_1.nif', None)]), 'meshes/ap/soft_1.nif': G + b'BODYTRI', 'meshes/ap/stiff_1.nif': G}, ['Aprons.esp']); s.c.pc((), ()); s.prof = H.installed(s.c); T._ls.clear()
        t0, o0 = s.rest(), s.ours(); r, t = s.go('see'); L = [l for l in t.splitlines() if 'has no sliders of its own' in l and '4 Gudrun' in l]
        count(r == 0 and len(L) == 1 and L[0].strip().startswith('stiff dress: '), f'{L} {t[-700:]}'); count(s.rest() == t0, f'only looking changed something of his: {[k for k in {**t0, **s.rest()} if t0.get(k) != s.rest().get(k)][:5]}'); count(s.ours() == o0, f'only looking changed something of ours: {sorted(o0)} {sorted(s.ours())}')
    finally: W.FILE = keep
    return 'clothes that will not follow her body are named'
def cut_off(s):
    "Broken off anywhere: make goes on, undo takes back everything. Never into the repository, somebody else's folder, or while something runs."
    want = s.ours(); r, t = s.go('undo'); count('STAYS IN THE SAVE' in t and 'from before he met her' in t, t); count(r == 0 and not os.path.exists(s.loc) and B.NAME not in open(f'{s.prof}/modlist.txt').read(), t); count(s.go('undo')[0] == 0 and s.go('check')[0] == 0 and s.go('on')[0] == 2, 'twice undone'); t0 = same(s.rest()); real = D.put; cuts = 0
    for then in ('undo', 'make'):
        for at in range(1, 30):
            left = [at]
            def torn(q, b):
                left[0] -= 1
                if not left[0]: os.makedirs(os.path.dirname(q), exist_ok=True); open(q + '.new', 'wb').write(b[:len(b) // 2]); raise KeyboardInterrupt
                return real(q, b)
            D.put = torn
            try: s.go('make'); done = True
            except KeyboardInterrupt: done = False; cuts += 1
            finally: D.put = real
            if then == 'make' and not done: r, t = s.go('make'); ok(r == 0 and {k: v for k, v in s.ours().items() if k != B.LIST} == {k: v for k, v in want.items() if k != B.LIST}, f'cut off at {at}, it does not go on: {t[-500:]}')
            r, t = s.go('undo'); ok(r == 0 and same(s.rest()) == t0 and not os.path.exists(s.loc), f'cut off at {at}, undo leaves something: {t}')
            if done: break
    count(cuts > 9, f'only cut off {cuts} times'); T.busy = lambda mo: ['Mod Organizer']; count(s.go('make')[0] == 2 and not os.path.exists(s.loc), 'while Mod Organizer is open'); T.busy = lambda mo: []
    with T.alone(T.MO2(s.m)): count(s.go('make')[0] == 2, 'while another tool of ours is at work')
    root = PC.ROOT; PC.ROOT = s.m
    try: r, t = s.go('make'); count(r == 2 and 'must never end up there' in t and not os.path.exists(s.loc), t)
    finally: PC.ROOT = root
    s.go('make'); s.go('on'); [shutil.move(a, b) for a, b in ((f'{s.m}/mods/{T.MOD}', s.d + '/away'), (s.prof, s.d + '/profile'))]; T._ls.clear(); r, t = s.go('undo'); count(r == 0 and not os.path.exists(s.loc), 'undo after our mod has been removed: ' + t); r, t = s.go('make'); count(r == 2 and 'Install first' in t and not os.path.exists(s.loc), 'before the install: ' + t); [shutil.move(b, a) for a, b in ((f'{s.m}/mods/{T.MOD}', s.d + '/away'), (s.prof, s.d + '/profile'))]; T._ls.clear()
    os.makedirs(s.loc); P.w(f'{s.loc}/his.txt', 'mine'); T._ls.clear(); count(s.go('make')[0] == 2 and os.listdir(s.loc) == ['his.txt'], 'somebody else\'s folder of that name'); shutil.rmtree(s.loc); T._ls.clear(); s.go('make'); P.w(f'{s.loc}/his.txt', 'mine'); r, t = s.go('undo'); count(r == 0 and os.listdir(s.loc) == ['his.txt'] and 'stays' in t, t); return f'broken off {cuts} times, and each time it went on or was taken back'


def everything(only=()):
    global N, BODY
    N = 0; out = []; bad = []; d = tempfile.mkdtemp(prefix='tm_bodies_'); T.busy = lambda mo: []; real = B.Body; got = {}
    def body(p):   # measuring the same body again takes most of the time
        k = tuple(D.sha(p.read(B.HOME + e) or b'') for e in ('_0.nif', '_1.nif', '.tri'))
        if k not in got: got[k] = real(p)
        return got[k]
    body.curves = real.curves; B.Body = body
    try:
        BODY = H.slider_body(); s = Desk(d)
        for f in (nothing_there, older, later, newer, his_choice, grown, cut_off, follow):
            if only and f.__name__ not in only: continue
            t0 = time.time()
            try: out.append(f(s) + ('' if not os.environ.get('TM_TIMES') else f' [{time.time() - t0:.0f} s]'))
            except Exception as e:
                import traceback; bad.append(f'{f.__name__}: ' + (str(e)[:900] if isinstance(e, AssertionError) else traceback.format_exc()[-1500:]))
    finally: shutil.rmtree(d, ignore_errors=True); T.busy = BUSY; B.Body = real
    return bad, f'{N} tests: ' + '; '.join(out)
if __name__ == '__main__': t = time.time(); b, o = everything(sys.argv[1:]); print(o); [print('FAIL', x) for x in b]; print(round(time.time() - t, 1), 's'); sys.exit(bool(b))
