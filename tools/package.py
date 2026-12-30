"""Collects the finished mod into dist/: the folder, the archive Mod Organizer can install, and the setup script with its data."""
import glob, hashlib, json, lzma, os, re, shutil, struct, sys, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
NAME = 'Custom - Tallowmound'; VERSION = '3.1'; DIST = 'dist'; MOD = f'{DIST}/{NAME}'
J = lambda p: json.load(open(p)); sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()

def used():
    "Meshes the plugin names, and pictures those meshes (or the plugin, or the one script that names any) name. What was made and is not needed stays at home."
    have = {f.lower() for r in ('meshes', 'textures') for d, _, fs in os.walk('build/' + r) for f in fs}; spec = (open('build/spec.json').read() + open('src/papyrus/TM_WardrobeList.psc').read()).lower(); u = {f for f in re.findall(r'tm_[\w ]+\.(?:nif|dds)', spec) if f in have}
    for f in [f for f in u if f.endswith('.nif')]: u |= {x.decode() for x in re.findall(rb'tm_[\w ]+\.dds', open(f'build/meshes/tallowmound/{f}', 'rb').read().lower())}
    return u
TAG = dict(Race='RACE', Npc='NPC_', Quest='QUST', Weapon='WEAP', Armor='ARMO', Ammunition='AMMO', SoundDescriptor='SNDR', SoundMarker='SOUN', Static='STAT', MoveableStatic='MSTT', Furniture='FURN', Ingestible='ALCH', Book='BOOK', Light='LIGH', ImageSpace='IMGS', Faction='FACT', Class='CLAS', CombatStyle='CSTY', Outfit='OTFT', MagicEffect='MGEF', Spell='SPEL', IdleAnimation='IDLE', Keyword='KYWD', Location='LCTN', MiscItem='MISC', HeadPart='HDPT', ColorRecord='CLFM', Ingredient='INGR', EffectShader='EFSH', ArmorAddon='ARMA', VoiceType='VTYP', Cell='')

def collect():
    keep = used()
    shutil.rmtree(MOD, ignore_errors=True); os.makedirs(MOD); put = lambda s, d: (os.makedirs(os.path.dirname(f'{MOD}/{d}'), exist_ok=True), shutil.copyfile(s, f'{MOD}/{d}'))
    put('build/out/Tallowmound.esp', 'Tallowmound.esp'); put('build/out/Seq/Tallowmound.seq', 'Seq/Tallowmound.seq')
    for f in glob.glob('build/scripts/*.pex'): put(f, 'Scripts/' + os.path.basename(f))
    for f in glob.glob('src/papyrus/*.psc'): put(f, 'Source/Scripts/' + os.path.basename(f))
    for r in ('meshes', 'textures', 'sound'):
        for d, _, fs in os.walk('build/' + r):
            for f in fs:
                if r == 'sound' or f.lower() in keep: p = os.path.relpath(os.path.join(d, f), 'build'); put(os.path.join(d, f), p)
    put('build/open/Tallowmound.esp', 'Optional - Draw everything/Tallowmound.esp')
    put('installer/readme-in-mod.txt', 'Readme - Tallowmound.txt'); put('installer/optional/tallowmound.json', 'Optional - Mantella/tallowmound.json')

def data():
    spec, fk, form = J('build/spec.json'), J('build/fk.json'), J('data/formids.json'); by = {}
    for t, d in fk.items():
        for e, (m, i) in d.items(): by[(m, i)] = (t, e)
    seen = set(re.findall(r'fk:([0-9A-F]{6}):([\w. ]+\.es[mp])', json.dumps(spec))); uses = []
    for i, m in sorted(seen):
        t, e = by.get((m, int(i, 16)), (None, None))
        if t and TAG.get(t): uses.append([m, int(i, 16), e, TAG[t]])
    KW = dict(NordRace=['ActorTypeNPC'], DraugrRace=['ActorTypeUndead', 'ActorTypeDraugr', 'ImmuneParalysis'], SkeletonRace=['ActorTypeUndead', 'ActorTypeSkeleton'], GoatDomesticsRace=['ActorTypeAnimal', 'ActorTypeCow'], GoatRace=['ActorTypeAnimal'], DremoraRace=['ActorTypeDaedra']); people = []; faces = set(); races = set()
    voice = lambda f: f.get('Voice')
    for r in spec['records']:
        if r['t'] != 'Npc': continue
        f = r['f']; words = [r['id'], f['Name']]; forms = []
        for x in [f['Race'], f.get('Class'), f.get('CombatStyle'), f.get('DefaultOutfit'), f.get('Voice'), *(q['Faction'] for q in f.get('Factions', []))]:
            if not x: continue
            if x.startswith('fk:'): i, m = int(x[3:9], 16), x[10:]; e = by.get((m, i), (0, ''))[1]; words.append(e); forms.append([i, m])
            else: words.append(x); forms.append([form[x], 'Tallowmound.esp'])
        race = by[(f['Race'][10:], int(f['Race'][3:9], 16))][1]; races.add(int(f['Race'][3:9], 16)); words += KW.get(race, []); fl = f['Configuration']['Flags']; people.append(dict(name=f['Name'], words=words, forms=forms, female='Female' in fl, unique='Unique' in fl)); t = f.get('Template')
        if t and race == 'NordRace': faces.add((int(t[3:9], 16), t[10:]))
    fs = sorted(os.path.relpath(os.path.join(d, f), MOD) for d, _, x in os.walk(MOD) for f in x); refs = {k for k in form if not k.startswith('~')}
    return dict(version=VERSION, note='Used by tallowmound_setup.py. Contains spoilers.', files=[f for f in fs if not f.lower().startswith(('readme', 'optional'))], sums={f: sha(f'{MOD}/{f}') for f in fs}, uses=uses, people=people, faces=sorted(faces), races=sorted(races), edids=sorted(refs))

class Lean(zipfile.LZMACompressor):
    "The same packing as zipfile's, told how the numbers in a file lie: in eights in meshes and in pictures of relief. Nothing is lost, and any program that opens the one opens the other."
    def _init(self):
        F = dict(id=lzma.FILTER_LZMA1, preset=6, lp=3, pb=3, lc=1); p = lzma._encode_filter_properties(F); self._comp = lzma.LZMACompressor(lzma.FORMAT_RAW, filters=[F]); return struct.pack('<BBH', 9, 4, len(p)) + p
def put_(Z, i, b):
    i.file_size = len(b)
    with Z.open(i, 'w') as h:
        if i.filename.lower().endswith(('.nif', '_n.dds')): h._compressor = Lean()
        h.write(b)

def unfinished():
    "What a reader would find half written: nothing is packed as long as one of these is left."
    return [f'{f}: {t}' for f in ('README.md', 'REPORT.md', 'REPORT-SPOILERS.md') for t in re.findall(r'\[(?:TODO|NEXT)[^\]]{0,80}', open(f).read())]

def pack():
    if unfinished(): raise SystemExit('not finished: ' + '; '.join(unfinished()))
    collect(); d = data(); z = f'{DIST}/{NAME}.zip'; json.dump(d, open(f'{DIST}/tallowmound-data.json', 'w')); shutil.copyfile('installer/tallowmound_setup.py', f'{DIST}/tallowmound_setup.py')
    if os.path.exists(z): os.remove(z)
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as Z:
        for f in sorted(d['sums']): i = zipfile.ZipInfo(f, (2026, 12, 28, 0, 0, 0)); i.compress_type = zipfile.ZIP_LZMA if f.lower().endswith(('.nif', '.dds', '.wav')) else zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16; put_(Z, i, open(f'{MOD}/{f}', 'rb').read())
    if os.path.getsize(z) > 103e6: raise SystemExit(f'{os.path.getsize(z) / 1e6:.0f} MB: GitHub takes no file over 100 MiB, and that is 104.9 MB')
    return d, os.path.getsize(z)
if __name__ == '__main__': d, n = pack(); print(len(d['sums']), 'files,', round(n / 1e6, 1), 'MB zipped,', len(d['uses']), 'base-game records leaned on,', len(d['people']), 'people,', len(d['faces']), 'faces')
