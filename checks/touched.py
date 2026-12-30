"""Which checks does a change touch? After another outfit, dye or face only those have to run again. Everything has to run after a change to a script, to anything else the mod is built with, and before a new release.

Every time the checks pass, data/checked.json is written: a checksum of every file the mod is made of. ./build.sh check touched compares with it. Tools that only work on his PC (look, wardrobe, dye, faces ...) are not in the mod, so they don't count,
and neither does what the build writes by itself."""
import ast, hashlib, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FILE = 'data/checked.json'
CLOTHES = ('files_', 'pack_', 'looks_', 'tools_', 'house_', 'annex_')   # the last two ask only what has to do with clothes, faces and who wears what
HOUSE = CLOTHES + ('solid_', 'walk_')                                    # what our own pieces sit on, how her glow lights her face
TOUCHES = {'data/wardrobe.json': CLOTHES, 'data/house.json': HOUSE, 'data/tableware.json': ('files_', 'solid_', 'full_', 'annex_'), 'data/voices.json': ('files_', 'voice_'), 'data/voice-notes.json': ('files_', 'voice_'),
           'tools/layout.py: how dark it is': ('files_', 'walk_'), 'installer/tallowmound_setup.py': ('pack_', 'tools_', 'safety_'), 'data/looks': ('looks_', 'faces_')}
WRITTEN = {FILE, 'data/voice-lines.json', 'data/formids.json', 'src/papyrus/TM_WardrobeList.psc', 'src/papyrus/TM_Ids.psc'}   # by the build, out of the rest
NOT_IN_IT = {'bodies', 'castle_preview', 'castle_view', 'dump_formkeys', 'dye', 'faces', 'fk', 'freeze', 'look', 'look_piece', 'pc', 'preview', 'preview_house', 'reach', 'shapes', 'stitches', 'voice_engine', 'wardrobe', 'ware_heights'}
DARK = re.compile(rb'(?m)^(AMBIENT|AMBIENT_UP, AMBIENT_DOWN|STEP) = .*$')


def reached(root=ROOT):
    "Every tool the build uses, found by what build.sh calls and what that imports. For the test: none of those left out above may be among them."
    T = {f[:-3] for f in os.listdir(f'{root}/tools') if f.endswith('.py')}; todo = set(re.findall(r'tools/(\w+)\.py', open(f'{root}/build.sh').read() + open(f'{root}/tools/compile.sh').read())) | {t for t in T if t.startswith('annex')}; seen = set()
    while todo:
        m = todo.pop(); seen.add(m)
        for n in ast.walk(ast.parse(open(f'{root}/tools/{m}.py', encoding='utf-8').read())): todo |= {x for x in ([a.name for a in n.names] if isinstance(n, ast.Import) else [n.module] if isinstance(n, ast.ImportFrom) else []) if x in T and x not in seen}
    return seen
def now(root=ROOT):
    "-> {file: checksum} of everything the mod is made of. Line ends don't count: Windows may have changed them."
    out = {}; sha = lambda b: hashlib.sha256(b.replace(b'\r\n', b'\n')).hexdigest()[:16]
    for top in ('src', 'data', 'installer', 'tools', 'build.sh', 'checks/safety.py'):   # the last one holds the rules and limits the tools go by
        for d, dirs, fs in os.walk(f'{root}/{top}') if os.path.isdir(f'{root}/{top}') else [(root, [], [top])]:
            dirs[:] = [x for x in dirs if x not in ('__pycache__', 'bin', 'obj')]
            for f in fs:
                k = os.path.relpath(os.path.join(d, f), root).replace(os.sep, '/')
                if k in WRITTEN or f.endswith(('.pyc', '.new', '.txt.bak')) or k.startswith('tools/') and (k.count('/') == 1 and os.path.splitext(f)[0] in NOT_IN_IT or f.startswith(('bootstrap', 'requirements'))): continue
                b = open(os.path.join(d, f), 'rb').read()
                if k == 'tools/layout.py': out[k + ': how dark it is'] = sha(b'\n'.join(m[0].rstrip() for m in DARK.finditer(b))); b = DARK.sub(b'', b)
                if k.endswith('.sh'): b = re.sub(rb'(?m)^[ \t]*#(?!!).*\n', b'', b.replace(b'\r\n', b'\n'))   # what a comment says changes nothing
                out[k] = sha(b)
    out['data/looks'] = sha(''.join(f'{k} {out.pop(k)}\n' for k in sorted(out) if k.startswith('data/looks/')).encode())
    return out
def last(root=ROOT):
    try: return json.load(open(f'{root}/{FILE}', encoding='utf-8'))
    except (OSError, ValueError): return None
def passed(root=ROOT, was=None):
    "The checks have passed for what is there. was: how it was when they began, so that nothing changed in the meantime counts as checked."
    t = f'{root}/{FILE}.new'; open(t, 'w', encoding='utf-8').write(json.dumps(was or now(root), indent=0, sort_keys=True) + '\n'); os.replace(t, f'{root}/{FILE}')
def what(root=ROOT):
    "-> (the groups to run, or None for all of them; the files that have changed; a sentence)"
    a, b = last(root), now(root)
    if not a: return None, [], 'Nobody has written down yet when the checks last passed, so all of them have to run.'
    diff = sorted(k for k in {*a, *b} if a.get(k) != b.get(k)); big = [k for k in diff if k not in TOUCHES]
    if big: return None, diff, f'Changed since the checks last passed, and part of what the mod is built with: {", ".join(big[:6])}{" and more" if len(big) > 6 else ""}. So all the checks have to run.'
    G = {g for k in diff for g in TOUCHES[k]}; return tuple(sorted(G)), diff, f'Changed since the checks last passed: {", ".join(diff)}. Only what that touches is checked.' if diff else 'Nothing the mod is built with has changed since the checks last passed.'
