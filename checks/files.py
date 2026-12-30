"""The checks that read the finished files: the plugin, the assets, the scripts, the sounds, the words and the package."""
import collections, glob, json, os, re, struct, subprocess, sys, tempfile
import numpy as np
import safety; from safety import FLICKER, HELD, HOUSE, LOUDEST, NOT_ALLOWED, ONPLAYER, SUDDEN
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT + '/tools'); os.chdir(ROOT)
ESP = 'build/out/Tallowmound.esp'; J = lambda p: json.load(open(p))
TUNE = J('data/tuning.json')

def plugin():
    c = json.loads(subprocess.run(['dotnet', 'build/plugin-bin/plugin.dll', 'check', ESP], capture_output=True, text=True, check=True).stdout); fk = J('build/fk.json')
    bad = []; raw = open(ESP, 'rb').read(); ver = struct.unpack_from('<f', raw, 30)[0]
    if raw[:4] != b'TES4' or abs(ver - 1.7) > 1e-6: bad.append(f'header version {ver}')
    if c['flags'] or struct.unpack_from('<I', raw, 8)[0]: bad.append(f"header flags {c['flags']}")
    if set(c['masters']) - {'Skyrim.esm', 'Update.esm', 'Dawnguard.esm', 'HearthFires.esm', 'Dragonborn.esm'}: bad.append(f"masters {c['masters']}")
    if not c['roundtrip']: bad.append('does not survive a round trip byte for byte')
    for r in c['records']:
        if not r['own'] and (r['form'], r['type']) != ('012FB4:Skyrim.esm', 'NavigationMeshInfoMap'): bad.append(f"overrides {r['form']} {r['type']}")
        if r['own'] and r['edid'] and not re.match(r'TM_?[A-Z]', r['edid']) and not r['edid'].startswith('TMSay'): bad.append(f"EditorID {r['edid']} has no TM_ in front")
        if r['version'] != 44 or r['deleted']: bad.append(f"{r['edid']} form version {r['version']}")
    names = collections.Counter(r['edid'].lower() for r in c['records'] if r['edid']); bad += [f'{k} used twice' for k, n in names.items() if n > 1]
    ids = [int(r['form'][:6], 16) for r in c['records'] if r['own']]
    if min(ids) < 0x800: bad.append('FormID under 800')
    twice = [i for i, n in collections.Counter(ids).items() if n > 1]; many = collections.Counter(J('data/formids.json').values()); twice += [i for i, n in many.items() if n > 1]
    if twice: bad.append(f'one number for two things: {[hex(i) for i in twice[:5]]}')  # two branches that both counted on from the same number merge without a word
    seq = open('build/out/Seq/Tallowmound.seq', 'rb').read(); s = {i & 0xFFFFFF for i in struct.unpack(f'<{len(seq) // 4}I', seq)}; info = J('build/spec-info.json'); spec = J('build/spec.json'); form = J('data/formids.json')
    want = {form[r['id']] for r in spec['records'] if r['t'] == 'Quest' and 'StartGameEnabled' in str(r['f'].get('Flags'))}
    if s != want or any(i >> 24 != len(c['masters']) for i in struct.unpack(f'<{len(seq) // 4}I', seq)): bad.append('the .seq file does not list the start-enabled quests')
    return bad, f"{len(c['records'])} records, header 1.70, no flags, masters {', '.join(m[:-4] for m in c['masters'])}, round trip exact", c, fk

# what was here before he came, and belongs to the two who were too: there from the first night, on no switch
THEIRS = ('TM_LadyShape', 'TM_LadyChair', 'TM_LadyCard', 'TM_Latch0', 'TM_Sentinel3', 'TM_SentinelPlinth', 'TM_DutyBoard', 'TM_DutyPeg', 'TM_DutySlate', 'TM_Tally0')
SAME = {'Ammo': 'Ammunition', 'Spell': 'SpellRecord', 'GlobalShort': 'Global', 'GlobalFloat': 'Global', 'GlobalInt': 'Global'}
ROLES = {'Item': {'MiscItem', 'Weapon', 'Armor', 'Ammunition', 'Book', 'Ingestible', 'Ingredient', 'Key', 'SoulGem', 'Light', 'Scroll', 'AlchemicalApparatus', 'LeveledItem'}, 'NpcSpawn': {'Npc', 'LeveledNpc'}, 'OutfitTarget': {'Armor', 'LeveledItem'}, 'Owner': {'Faction', 'Npc'}, 'Relatable': {'Faction', 'Race'}, 'Placed': {'PlacedObject', 'PlacedNpc'},
    'PlaceableObject': {'Activator', 'Armor', 'Book', 'Container', 'Door', 'Flora', 'Furniture', 'IdleMarker', 'Ingestible', 'Ingredient', 'Key', 'Light', 'MiscItem', 'MoveableStatic', 'SoulGem', 'SoundMarker', 'Static', 'TalkingActivator', 'Tree', 'Weapon', 'Ammunition'}}
ROLES['ItemOrList'] = ROLES['Item'] | {'FormList'}
EMPTY = {'TM_Sleeper.Partner', 'TM_Caller.Other', 'TM_Resident.LayerThree', 'TM_Resident.LayerTwo', 'TM_Resident.Crown', 'TM_Resident.Earned', 'TM_Resident.Glows', 'TM_Resident.WithOwn', 'TM_Resident.Thaw', 'TM_Resident.ThawSkin', 'TM_Servant.Mouth', 'TM_Servant.Own'}  # only some have one, and the script asks first
def links(c, fk):
    bad = []; ty = {r['form']: r['type'] for r in c['records']}
    for t, d in fk.items():
        for e, (m, i) in d.items(): ty.setdefault(f'{i:06X}:{m}', t)
    ty['000014:Skyrim.esm'] = 'PlacedNpc'
    for l in c['links']:
        t = ty.get(l['to']); w = l['want'][1:-6]
        if not t: bad.append(f"{l['from']} points at {l['to']}, which isn't there"); continue
        if w == 'SkyrimMajorRecord': continue  # script properties: tools/spec.py checks those against the script's own declared type
        t = SAME.get(t, t)
        if t != SAME.get(w, w) and t not in ROLES.get(w, ()): bad.append(f"{l['from']} wants a {w} and got a {t} ({l['to']})")
    # script properties once more, from the finished spec, against what the compiled source declares
    kinds = {'Ammo': {'Ammunition'}, 'ObjectReference': {'PlacedObject', 'PlacedNpc'}, 'Actor': {'PlacedNpc'}, 'ActorBase': {'Npc'}, 'Sound': {'SoundMarker'}, 'GlobalVariable': {'Global'}, 'ImageSpaceModifier': {'ImageSpaceAdapter'}, 'Idle': {'IdleAnimation'}, 'Potion': {'Ingestible'}, 'MiscObject': {'MiscItem'}, 'Topic': {'DialogTopic'}, 'Form': None, 'WorldInteractionsScript': {'Quest'}, 'WICourierScript': {'Quest'}}
    decl = {}; ext = {}
    for f in glob.glob('src/papyrus/*.psc'):
        s = open(f).read(); n = os.path.basename(f)[:-4]; ext[n.lower()] = (re.search(r'(?im)^scriptname\s+\w+\s+extends\s+(\w+)', s) or [0, 'nothing'])[1]; decl[n.lower()] = {m[2].lower(): m[1] for m in re.finditer(r'(?im)^\s*([\w\[\]]+)\s+property\s+(\w+)', s)}
    spec = J('build/spec.json'); info = J('build/spec-info.json'); own = {r['id']: r['t'] if r['t'] == 'Spell' else SAME.get(r['t'], r['t']) for r in spec['records']} | {r['id']: 'PlacedNpc' if r['t'] == 'PlacedNpc' else 'PlacedObject' for r in spec['cell']['refs']} | {spec['cell']['id']: 'Cell'}; n = 0
    def script(sc, who):
        nonlocal n
        d = decl.get(sc['Name'].lower())
        if d is None: bad.append(f"{who} carries a script nobody wrote: {sc['Name']}"); return
        q = sc['Name'].lower()  # what it inherits is its own as well
        while ext.get(q, '').lower() in decl: q = ext[q].lower(); d = decl[q] | d
        have = set()
        for p in sc['Properties']:
            have.add(p['Name'].lower()); w = d.get(p['Name'].lower())
            if not w: bad.append(f"{sc['Name']} on {who} has no property {p['Name']}"); continue
            for o in p.get('Objects', [p]) if 'Object' in p or 'Objects' in p else ():
                n += 1; to = o['Object']; b = w.rstrip('[]')
                if o.get('Alias', -1) != -1: 
                    if ext.get(b.lower(), b) not in ('ReferenceAlias', 'LocationAlias'): bad.append(f"{sc['Name']}.{p['Name']} on {who} is a {w} and got an alias")
                    continue
                t = own.get(to) or SAME.get(ty.get(to[3:] if to.startswith('fk:') else to, '?'), ty.get(to[3:] if to.startswith('fk:') else to, '?')); k = b
                while k.lower() in ext: k = ext[k.lower()]
                ok = kinds[k] if k in kinds else {k}
                if ok is not None and t not in ok: bad.append(f"{sc['Name']}.{p['Name']} on {who} is a {w} and got a {t} ({to})")
        up = sc['Name'].lower()
        src = open(next(f for f in glob.glob('src/papyrus/*.psc') if os.path.basename(f)[:-4].lower() == up)).read()
        for m in re.finditer(r'(?im)^\s*([\w\[\]]+)\s+property\s+(\w+)\s*(=[^\n]*?)?\s+auto\s*(hidden|autoreadonly)?\s*$', src):
            if not m[4] and not m[3] and m[2].lower() not in have and f"{sc['Name']}.{m[2]}" not in EMPTY: bad.append(f"{sc['Name']}.{m[2]} on {who} is left empty")
    def go(o, who):
        if isinstance(o, dict):
            if 'Scripts' in o and isinstance(o['Scripts'], list): [script(x, who) for x in o['Scripts']]
            for v in o.values(): go(v, who)
        elif isinstance(o, list): [go(v, who) for v in o]
    for r in spec['records'] + spec['cell']['refs']: go(r['f'], r['id'])
    return bad, f"{len(c['links'])} links lead to the right kind of thing, {n} script objects match their declarations"

def strings(o, out):
    if isinstance(o, dict): [strings(v, out) for v in o.values()]
    elif isinstance(o, list): [strings(v, out) for v in o]
    elif isinstance(o, str): out.append(o)
    return out
def assets(c, fk):
    import nif
    bad = []; have = {os.path.relpath(os.path.join(d, f), 'build').lower() for r in ('meshes', 'textures', 'sound', 'scripts') for d, _, fs in os.walk('build/' + r) for f in fs}; used = set()
    def need(p, by, root=''):
        q = p.replace('\\', '/').lower(); q = q if q.startswith(('meshes/', 'textures/', 'sound/')) else root + q
        if q in have: used.add(q)
        else: bad.append(f'{by}: {p} is not in the package')
    spec, info = J('build/spec.json'), J('build/spec-info.json')
    for s in strings(spec, []):
        if re.search(r'\.nif$', s, re.I): need(s, 'plugin', 'meshes/')
        elif re.search(r'\.(wav|xwm|fuz)$', s, re.I): need(s, 'plugin')
        elif re.search(r'\.dds$', s, re.I): need(s, 'plugin', 'textures/')
        elif re.search(r'\.(tri|egm|egt|hkx|bto|swf)$', s, re.I): bad.append(f'plugin names a file nobody made: {s}')
    for s in re.findall(r'"([^"]+\.dds)"', open('src/papyrus/TM_WardrobeList.psc').read()): need(s.replace('\\\\', '\\'), 'TM_WardrobeList', 'textures/')
    tex = collections.Counter()
    for f in sorted(glob.glob('build/meshes/**/*.nif', recursive=True)):
        n = nif.Nif.read(open(f, 'rb').read())
        for t, b in n.blocks:
            for s in [x for x in strings(b, []) if x.lower().endswith('.dds')] + ([x for x in n.strings if x.lower().endswith('.dds')] if t == n.blocks[0][0] else []): tex[s] += 1; need(s, os.path.basename(f))
    for p in used.copy():
        if p.endswith('.dds'):
            h = open('build/' + p, 'rb').read(128); w, hh = struct.unpack_from('<II', h, 12)[::-1]; mips = struct.unpack_from('<I', h, 28)[0]
            if h[:4] != b'DDS ' or w & (w - 1) or hh & (hh - 1) or mips < 2: bad.append(f'{p}: not a plain power-of-two texture with mips')
    form = J('data/formids.json')
    for i, vox, topic, secs, *_ in info['voiced']: need(f'sound/voice/tallowmound.esp/{vox}/TMVoiceQst_{topic[:15]}_{form[i]:08x}_1.wav', 'a spoken line')
    scripts = {s['Name'].lower() for r in spec['records'] + spec['cell']['refs'] for s in find_scripts(r['f'])}
    for s in scripts: need(f'scripts/{s}.pex', 'plugin')
    src = {os.path.basename(f)[:-4].lower() for f in glob.glob('src/papyrus/*.psc')}
    if {f'scripts/{s}.pex' for s in src} != {h for h in have if h.startswith('scripts/')}: bad.append('scripts compiled and scripts written are not the same set')
    if os.path.exists('build/second_opinion'):
        r = subprocess.run(['build/second_opinion', *sorted(glob.glob('build/meshes/**/*.nif', recursive=True))], capture_output=True, text=True); two = 'nifly agrees on ' + re.search(r'files (\d+)', r.stdout)[1] + ' meshes'
        if r.returncode: bad += r.stdout.splitlines()[:-1]
    else: two = 'no second opinion on the meshes (tools/bootstrap.sh builds it)'
    spare = sorted(h for h in have - used if not h.startswith('scripts/'))
    return bad, f'{len(used)} files used and present, {two}; {len(spare)} made but unused' + (': ' + ', '.join(os.path.basename(s) for s in spare[:8]) if spare else '')
def find_scripts_props(spec, name):
    for r in spec['records']:
        for s in find_scripts(r['f']):
            if s['Name'] == name: yield from (p['Data'] for p in s['Properties'] if p['$'] == 'ScriptStringListProperty')
def find_scripts(o):
    if isinstance(o, dict): 
        for k, v in o.items():
            if k == 'Scripts' and isinstance(v, list): yield from v
            else: yield from find_scripts(v)
    elif isinstance(o, list):
        for v in o: yield from find_scripts(v)

FAST = 0.25
WALLS = ('Plaster0',) + tuple('Mouth' + n for n in ('Eira', 'Azhkarra', 'Maud', 'Gudrun', 'Quintilla', 'Linn'))  # the wall itself, and what they talk through
def scripts():
    bad = []; loops = waits = timers = 0
    r = subprocess.run(['bash', 'tools/compile.sh', tempfile.mkdtemp() + '/pex'], capture_output=True, text=True); n = len(glob.glob('src/papyrus/*.psc'))
    if r.stdout.strip().splitlines()[-1:] != [f'compiled {n} of {n}']: bad.append('compile: ' + r.stdout[-600:])
    for f in sorted(glob.glob('src/papyrus/*.psc')):
        name = os.path.basename(f); L = [re.sub(r';.*|"[^"]*"', '', l) for l in open(f).read().split('\n')]; txt = re.sub(r'\{[^}]*\}', lambda m: '\n' * m[0].count('\n'), '\n'.join(L), flags=re.S); L = txt.split('\n'); stack = []
        st = ''; seen = set()  # the compiler takes two functions of one name without a word and keeps the first; the simulator keeps the last
        for i, l in enumerate(L):
            m = re.match(r'(?i)\s*(?:auto\s+)?state\s+(\w+)', l); st = m[1].lower() if m else '' if re.match(r'(?i)\s*endstate', l) else st; m = re.match(r'(?i)\s*(?:[\w\[\]]+\s+)?(?:function|event)\s+(\w+)\s*\(', l)
            if m and (st, m[1].lower()) in seen: bad.append(f'{name}:{i + 1} a second {m[1]}')
            if m: seen.add((st, m[1].lower()))
        both = {m.lower() for m in re.findall(r'(?m)^\w+(?:\[\])?[ \t]+(\w+)[ \t]*(?:=.*)?$', txt)} & {m.lower() for m in re.findall(r'(?im)^\w+(?:\[\])?[ \t]+property[ \t]+(\w+)', txt)}
        if both: bad.append(f'{name}: {sorted(both)} is a variable and a property')  # the compiler says nothing, and one of the two is never set
        const = {m[1].lower(): float(m[2]) for m in re.finditer(r'(?im)^\s*float\s+property\s+(\w+)\s*=\s*([\d.]+)\s*autoreadonly', txt)}
        for i, l in enumerate(L):
            s = l.strip().lower()
            if re.search(r'\bregisterforupdate\b|\bregisterforupdategametime\b', s): bad.append(f'{name}:{i + 1} RegisterForUpdate')
            if re.search(r'\butility\.wait', s): bad.append(f'{name}:{i + 1} Utility.Wait'); waits += 1
            if re.search(NOT_ALLOWED, s) and l.strip() not in HELD.get(name, ()): bad.append(f'{name}:{i + 1} not allowed: {l.strip()}')
            if re.search(r'\bloosen\(', s) and not re.search(r'loosen\((her\.body\(\)|me|actor akwho)\)', s): bad.append(f'{name}:{i + 1} lets go of somebody who may be the player: {l.strip()}')
            for m in re.finditer(r'registerforsingleupdate\(\s*([^)]+)\)', s):
                timers += 1; a = m[1].strip(); v = float(a) if re.fullmatch(r'[\d.]+', a) else const.get(a)
                if v is None:  # a worked-out delay: something nearby must hold it at or above the floor
                    near = '\n'.join(L[max(0, i - 80):i]).lower(); lows = [float(x) for x in re.findall(re.escape(a) + r'\s*=\s*([\d.]+)', near)]
                    if a == 'next': lows = [x for x in lows if x] + [float(x) for x in re.findall(r'(?im)^\s*return ([\d.]+)\s*$', txt) if float(x)]
                    if a == 'afin': lows = [float(x) for x in re.findall(r'(?i)\btick\(\s*([\d.]+)', txt)]
                    if a == 'wait': lows += TUNE['wake_delay']
                    if not lows: bad.append(f'{name}:{i + 1} delay {a} is not clearly bounded')
                    v = min(lows, default=0.)
                if v < FAST: bad.append(f'{name}:{i + 1} runs every {v} s')
            if s.startswith('while '): stack.append((i, s[6:])); loops += 1
            if s == 'endwhile':
                a, cond = stack.pop(); body = '\n'.join(L[a + 1:i]).lower(); vs = set(re.findall(r'[a-z_]\w*', cond)); step = [v for v in vs if re.search(rf'(?m)^\s*{v}\s*(\+=|-=)\s*1\s*$', body)]
                if not step: bad.append(f'{name}:{a + 1} loop with no counter: {cond}')
                elif re.search(r'\bwait\b', body): bad.append(f'{name}:{a + 1} waits inside a loop')
        ev = {m.lower() for m in re.findall(r'(?im)^\s*registerfor(\w+)\(', txt)} - {'singleupdate', 'singleupdategametime'}
        for e in ev:
            if not re.search(rf'(?i)unregisterfor(all)?{e}|unregisterforall', txt): bad.append(f'{name} registers for {e} and never lets go')
    return bad, f'{n} scripts compile strictly, {timers} timers none under {FAST} s, {loops} loops all counted, no waits, no forced saves, no camera tricks'

def limits(c, fk):
    import soundfile as sf
    bad = []; rows = []
    import freeze; N = freeze.now(); K = json.load(open('data/switches.json')) if os.path.exists('data/switches.json') else []
    if N[:len(K)] != K: bad.append('the switches stand in another order than in the version that was released: a running save would turn on the wrong things')
    if len(N) != len(set(N)) or len(N) > 256: bad.append(f'{len(N)} switches, {len(N) - len(set(N))} of them twice')
    for k, d in TUNE['sounds'].items():
        if 'own' not in d: continue
        for f in sorted(glob.glob(f"build/sound/fx/tallowmound/{d['own']}*.wav")):
            stem = os.path.basename(f)[:-4]
            if stem.rstrip('0123456789') != d['own'].rstrip('0123456789') or (d.get('loop') and stem != d['own']): continue
            x, sr = sf.read(f)
            if x.ndim > 1: bad.append(f'{stem} is not mono'); continue
            n = int(.01 * sr); e = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, 'same')); db = 20 * np.log10(e + 1e-9); top = db.max(); at = int(db.argmax()); lo = np.flatnonzero(db[:at + 1] < top - 25); rise = (at - (lo[-1] if len(lo) else 0)) / sr * 1000; peak = 20 * np.log10(np.abs(x).max()) - d.get('db', 0)
            rows.append((stem, top - d.get('db', 0), rise, peak)); 
            if peak > LOUDEST: bad.append(f'{stem} peaks at {peak:.0f} dB')
            sudden = rise < SUDDEN[0] and top - d.get('db', 0) > SUDDEN[1]
            if sudden and k not in ('bell',): bad.append(f'{stem} is sudden and loud: {top - d.get("db", 0):.0f} dB in {rise:.0f} ms')
            if d.get('loop'):
                j = abs(x[0] - x[-1])
                if j > .02: bad.append(f'{stem} clicks where it loops')
    src = {os.path.basename(f): open(f).read() for f in glob.glob('src/papyrus/*.psc')}
    for f, s in src.items():
        for m in re.finditer(r'(\w+)\.Play\(\s*(?:Main\.)?PlayerRef\s*\)', s):
            if m[1] not in ONPLAYER and not (m[1] in HOUSE and f in ('TM_Home.psc', 'TM_Places.psc', 'TM_Arms.psc')): bad.append(f'{f} plays {m[1]} on the player')
        if re.search(r'(?i)\.(ApplyCrossFade|PopTo)\b', s): pass
    spec, kinds, callers = safety.people_and_scenes(c, fk, src, bad)
    sys.path.insert(0, 'tools'); import layout
    for r in layout.REFS:   # nothing in the new rooms may be on by itself: it hangs on a switch, or is one, or is only a marker
        if r.get('wing') and not r.get('sw') and not r.get('actor') and r['base'] not in ('vanilla:Static/XMarker', 'vanilla:Static/XMarkerHeading') and r['on'] and (r['id'] or '')[3:] not in WALLS and not (r['id'] or '').startswith(('TM_Head', 'TM_Odd', 'TM_Mist', 'TM_MouthSrv', 'TM_MouthIsveig', 'TM_MouthSteinvor') + THEIRS): bad.append(f"{r['id'] or r['base']} is on without a switch")
    lights = [r['f'] for r in spec['records'] if r['t'] == 'Light']; shadow = [l for l in lights if re.search(FLICKER, l.get('Flags') or '')]
    if shadow: bad.append(f'{len(shadow)} lights cast shadows or flicker')
    rows.sort(key=lambda r: -r[1]); return bad, f"{len(rows)} own sounds mono; loudest {rows[0][0]} {rows[0][1]:.0f} dB over {rows[0][2]:.0f} ms; {', '.join(ONPLAYER)} are the only ones on the player and he starts them; at most {max(map(len, TUNE['waves']))} raiders; no flicker, no shadow lights; races {', '.join(sorted(kinds))}; {len(callers)} callers and nobody else"

HOUSETEXT = ('TM_R', 'TM_House', 'TM_Chalk', 'TM_Ketil', 'TM_Hrodgir', 'TM_CallerHouse')
MODERN = r"\b(okay|OK|guys|wow|awesome|cool|yeah|kids?|minutes?|seconds|percent|email|phone|sleepover|deadline|boss|team|job interview|weekend|lunch break|tv|radio|electric\w*|zombie\w*|robot\w*|teenag\w*|super|literally|basically|stressed|vibe|dude|buddy|cute|checkpoint|level up|player|game|npc|quest|mod|loading|save game|headset|vr|click|controller)\b"
KNOWN = set('asgrim atmora fredas tirdas nobody\'ll there\'ll isveig steinvor steinvor\'s aslaug berrit halla tove masser aav dilon krosis volaan unslaad draugr skyrim dawnstar windhelm arkay aldous brunn brunns haldrek hakkeld hildrun hrodgir ingmund ketil rulf sigga tallowmound vero vesna sovngarde whiterun riften markarth'.split()) | set('azka azhkarra brightwick eira goldseam kyn kynreeve olfrid quintilla linn maud gudrun sallow stendarr ravenna daedra dremora deadlands dragonfires septim septims stillroom dripless consomme apologise colour draught harbour harbours honoured jewellery kerb recognised'.split())
NAMES = 'Azhkarra Eira Quintilla Gudrun Goldseam Ravenna Stendarr Kynreeve Haldrek Hakkeld Hrodgir Hildrun Ingmund Ketil Rulf Sigga Vero Vesna Aldous Brunn Tallowmound Dawnstar Windhelm Arkay'.split()
FINE = ('It is cool and smells of soap', 'cool and very strong', 'takes eight seconds to stand', 'for a full minute', "It isn't seconds", 'One minute. Face out', 'for a whole minute', 'Take another minute')  # looked at one by one: cold rather than clever, and a short while rather than sixty seconds
def texts():
    bad = []; D = {w.strip().lower() for w in open('data/words.txt')} if os.path.exists('data/words.txt') else {w.strip().lower() for w in open(os.environ.get('TM_SHARE', '/usr/share') + '/dict/american-english-large')}
    import difflib; T = []; spec = J('build/spec.json'); books = 0; longest = (0, '')
    keys = {'Name', 'ShortName', 'BookText', 'Description', 'Text', 'Entry', 'DisplayText', 'ActivateTextOverride', 'LineText', 'Prompt'}
    def go(o, who, k=''):
        if isinstance(o, dict):
            if o.get('Name') in ('LineText', 'Asides') or (o.get('$', '').startswith('ScriptString')): [T.append((who, s)) for s in strings(o.get('Data'), [])]; return
            for q, v in o.items():
                if q in ('VirtualMachineAdapter',): go_vm(v, who)
                elif q == 'Aliases': go_vm(v, who)
                else: go(v, who, q)
        elif isinstance(o, list): [go(v, who, k) for v in o]
        elif isinstance(o, str) and k in keys and not o.startswith('fk:'): T.append((who + '.' + k, o))
    def go_vm(o, who):
        if isinstance(o, dict):
            if o.get('Name') in ('NamesA', 'NamesB'): return  # what the switches are called, for the scripts only
            if o.get('$', '').startswith('ScriptString'): [T.append((who, s)) for s in strings(o.get('Data'), [])]
            else: [go_vm(v, who) for v in o.values()]
        elif isinstance(o, list): [go_vm(v, who) for v in o]
    [go(r['f'], r['id']) for r in spec['records']]; theirs = {s for v in find_scripts_props(spec, 'TM_Wardrobe') for s in v if s}; T = [(w, s) for w, s in T if s not in theirs]  # other people's file and item names are spelled as they spell them
    T = [(w, s) for w, s in T if not (w.endswith('.Description') and w.startswith(('TM_Fx', 'TM_Courtesy')) and s.startswith(('For a minute', 'Once a day')))]  # powers count seconds, as the game's own do
    for f in sorted(glob.glob('src/papyrus/*.psc')):
        if os.path.basename(f) == 'TM_Debug.psc': continue
        for l in open(f):
            if re.search(r'Notification\(|MessageBox\(', l): T += [(os.path.basename(f), q) for q in re.findall(r'"([^"]*)"', l)]
    T = [(w, re.sub(r'<(Alias=Place\d|mag|dur)>', 'somewhere', s)) for w, s in T]  # filled in by the game
    for who, s in T:
        plain = re.sub(r'<[^>]*>|\[pagebreak\]', ' ', s)
        for w in re.findall(r"[A-Za-z][A-Za-z'’]*", plain):
            x = w.lower().replace('’', "'").strip("'"); y = re.sub(r"'s$|'$", '', x)
            if x not in D and y not in D and y not in KNOWN: bad.append(f'{who}: spelling "{w}"')
            near = difflib.get_close_matches(w.rstrip("'s").capitalize(), NAMES, 1, .84) if y not in D else []
            if near and near[0].lower() not in (y, x, y.rstrip('s')): bad.append(f'{who}: "{w}" is not quite {near[0]}')
        for m in re.finditer(MODERN, plain):
            if any(q in plain for q in FINE): continue
            bad.append(f'{who}: modern word "{m[0]}"')
        if re.search(r'[—–…]|\s-\s|“|”|\.\.\.\.|  +\S', plain) and not re.search(r'\n', s): bad.append(f'{who}: odd punctuation in "{plain[:60]}"')
        if re.search(r'[^\x00-\x7F]', s): bad.append(f'{who}: a letter the game font may lack in "{re.search(r"[^\x00-\x7F]", s)[0]}"')
        if s.endswith('BookText') : pass
        if '<' in s:
            st = []
            for m in re.finditer(r'<(/?)(\w+)([^>]*)>', s):
                if m[2] not in ('font', 'p', 'b', 'i', 'img', 'br'): bad.append(f'{who}: unknown tag {m[0]}')
                if m[1]: 
                    if m[2] in st: st.reverse(); st.remove(m[2]); st.reverse()
                    else: bad.append(f'{who}: closes {m[2]} which is not open')
                elif m[2] not in ('br', 'img'): st.append(m[2])
            if [x for x in st if x != 'p']: bad.append(f'{who}: {st} left open')
    # the house stands in the far north. The old town's name must be nowhere: not in a record, a script or the readmes
    for f in ['build/out/Tallowmound.esp', *glob.glob('build/scripts/*.pex'), *glob.glob('src/papyrus/*.psc'), 'README.md', 'installer/readme-in-mod.txt', 'installer/tallowmound_setup.py']:
        if b'falkreath' in open(f, 'rb').read().lower(): bad.append(f'{f} still says Falkreath')
    for r in spec['records']:
        if r['t'] == 'Book':
            books += 1; t = r['f'].get('BookText') or ''; note = 'Note' in str(r['f'].get('Type')) ; 
            for i, p in enumerate(t.split('[pagebreak]')):
                q = re.sub(r'<[^>]*>', '', p).strip('\n'); lines = sum(max(1, -(-len(x) // (44 if note else 34))) for x in q.split('\n')); lim = 40 if note else 24
                if not q.strip(): bad.append(f"{r['id']} page {i + 1} is blank")
                if lines > lim: bad.append(f"{r['id']} page {i + 1} runs to {lines} lines, {lim} fit")
                longest = max(longest, (lines / lim, r['id']))
        if r['t'] == 'Message':
            t = r['f'].get('Description') or ''; b = r['f'].get('MenuButtons') or []
            if r['id'].startswith(HOUSETEXT) and len(t) > 450: bad.append(f"{r['id']} is {len(t)} letters long, and the house keeps to 450")
            if len(t) > 640: bad.append(f"{r['id']} is {len(t)} letters long for a message box")
            for x in b:
                if len(str(x.get('Text'))) > 44: bad.append(f"{r['id']}: button too long: {x.get('Text')}")
    import voices
    vb, vt, _ = voices.test(); bad += vb
    return sorted(set(bad)), vt + f'; {len(T)} texts, {sum(len(re.findall(r"[A-Za-z]+", re.sub("<[^>]*>", "", s))) for _, s in T)} words, {books} books and letters; fullest page {longest[1]} at {longest[0]:.0%} of what fits'

if __name__ == '__main__':
    b, t, c, fk = plugin()
    for n, (b, t) in (('plugin', (b, t)), ('links', links(c, fk)), ('assets', assets(c, fk)), ('scripts', scripts()), ('limits', limits(c, fk)), ('texts', texts())):
        print('ok  ' if not b else 'FAIL', n, '-', t); [print('    ', x) for x in b[:40]]; b[40:] and print('     and', len(b) - 40, 'more')
