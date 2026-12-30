#!/usr/bin/env python3
"""Puts the mod "Custom - Tallowmound" into Mod Organizer 2, carefully. Needs Python 3.8 or newer and nothing else.

    python3 tallowmound_setup.py            back up, look round, install into a new profile
    python3 tallowmound_setup.py --scan     back up and look round, install nothing
    python3 tallowmound_setup.py --remove   take it out again (that profile's saves are kept in the backup folder)

Options: --mo2 FOLDER (the one with ModOrganizer.ini)   --backup FOLDER (default: ~/Tallowmound-backup)   --saves FOLDER   --no-saves (there are none yet)

What it will never do: change your current profile, your current saves, the game, or any other mod. It copies your
saves before anything else and checks every copy. It won't write anything while Mod Organizer or the game is open.
It asks nothing, sends nothing anywhere and needs no password.
"""
import argparse, datetime, hashlib, json, mmap, os, re, shutil, struct, sys, zipfile
MOD = 'Custom - Tallowmound'; PROFILE = 'Tallowmound'; ESP = 'Tallowmound.esp'; MARK = 'tallowmound-setup.json'; HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUTS = r'^(bashed patch|smashed patch|synthesis|dyndolod|occlusion|sselodgen|xlodgen|tes5lodgen|requiem for the indifferent|zpatch|zmerge|fwmf|pgpatcher|parallaxgen|nemesis|fnis|pandora|merged patch|.*(generated|auto).?patch|wash ?patch|speech.*synthesis|face.*synthesis|true ?pbr.*synth)'
class Stop(Exception): pass
def say(*a): print(*a, flush=True)
def n_(k, one, many): return f'{k} {one if k == 1 else many}'

# ---------------------------------------------------------------- small helpers
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
_ls = {}
def ls(d):  # folder listing with lower-case names, because Linux cares and the game doesn't
    if d not in _ls:
        try: _ls[d] = {e.name.lower(): e.path for e in os.scandir(d)}
        except OSError: _ls[d] = {}
    return _ls[d]
def ci(d, *names):
    for n in names:
        for part in re.split(r'[\\/]', n): 
            d = ls(d).get(part.lower()) if d else None
    return d
def files(root):
    out = []
    for d, dirs, fs in os.walk(root): out += [os.path.relpath(os.path.join(d, f), root) for f in fs]
    return sorted(out)
def size(root): return sum(os.path.getsize(os.path.join(root, f)) for f in files(root))
def inside(p, d): p, d = os.path.realpath(p), os.path.realpath(d); return p == d or p.startswith(d.rstrip(os.sep) + os.sep)
def copy_checked(src, dst, skip=()):
    """Copy a folder and compare every file by checksum. Returns {name: checksum}."""
    sums = {}
    for f in files(src):
        if f.split(os.sep)[0].lower() in skip: continue
        a, b = os.path.join(src, f), os.path.join(dst, f); os.makedirs(os.path.dirname(b), exist_ok=True)
        if os.path.exists(b): raise Stop(f'{b} is already there. Nothing was overwritten.')
        shutil.copy2(a, b); x = sha(a)
        if x != sha(b): raise Stop(f'The copy of {a} does not match the original. Stopped before touching anything else.')
        sums[f] = x
    return sums
def room_for(d, need, what):
    while not os.path.isdir(d): d = os.path.dirname(d)
    free = shutil.disk_usage(d).free
    if free < need * 1.05 + 5e8: raise Stop(f'Not enough space for {what}: it needs {need / 1e9:.1f} GB and there are {free / 1e9:.1f} GB free at {d}.')

# ---------------------------------------------------------------- finding Mod Organizer
def places():
    home = os.path.expanduser('~'); out = ['/1TBSSD_SATA/skyrim/skyrimvr', home, os.path.join(home, 'Games'), HERE, os.getcwd()]
    if os.name == 'nt': out += [f'{c}:\\' for c in 'CDEFGHIJ' if os.path.isdir(f'{c}:\\')]
    else:
        out += [d for d in ('/mnt', '/media', '/run/media', '/games', '/data') if os.path.isdir(d)]; out += [os.path.join('/', d) for d in os.listdir('/') if d not in ('proc', 'sys', 'dev', 'run', 'boot', 'etc', 'usr', 'var', 'lib', 'lib64', 'bin', 'sbin', 'tmp', 'root', 'opt', 'srv')]
    return [p for p in dict.fromkeys(out) if os.path.isdir(p)]
def find_mo2(given):
    if given:
        if not ci(given, 'ModOrganizer.ini'): raise Stop(f'There is no ModOrganizer.ini in {given}.')
        return given
    hits = []
    for base in places():
        n0 = base.rstrip(os.sep).count(os.sep)
        for d, dirs, fs in os.walk(base):
            if d.count(os.sep) - n0 >= 5: dirs[:] = []
            dirs[:] = [x for x in dirs if x.lower() not in ('mods', 'downloads', 'overwrite', 'node_modules', '.cache', '.git', 'dosdevices', 'windows', 'steamapps', 'data', 'proc', 'sys', 'trash', '.trash') and not os.path.islink(os.path.join(d, x))]
            if any(f.lower() == 'modorganizer.ini' for f in fs) and ci(d, 'profiles'): hits.append(d); dirs[:] = []
    hits = list(dict.fromkeys(os.path.realpath(h) for h in hits)); vr = [h for h in hits if 'skyrim vr' in open(ci(h, 'ModOrganizer.ini'), encoding='utf-8', errors='replace').read().lower()]
    if len(vr) > 1: vr = [h for h in vr if 'mgo' in h.lower() or 'mad god' in h.lower()] or vr
    if len(vr) == 1: return vr[0]
    raise Stop('Found ' + ('no Mod Organizer set up for Skyrim VR' if not vr else 'more than one: ' + ', '.join(vr)) + '. Say which with --mo2 "/path/to/the/folder/with/ModOrganizer.ini".')
def qt(v):
    m = re.fullmatch(r'@ByteArray\((.*)\)', v.strip().strip('"')); v = m[1] if m else v.strip().strip('"')
    v = re.sub(r'\\x([0-9a-fA-F]{1,2})', lambda m: chr(int(m[1], 16)), v.replace('\\\\', '\0')); 
    try: v = v.encode('latin-1').decode('utf-8')
    except (UnicodeEncodeError, UnicodeDecodeError): pass
    return v.replace('\0', '\\')
def native(p):
    m = re.match(r'^([A-Za-z]):[\\/]*(.*)$', p)
    if not m or os.name == 'nt': return p
    rest = m[2].replace('\\', '/'); at = '/' if m[1].lower() == 'z' else None
    if at: q = at + rest; return q
    return '/' + rest
class MO2:
    def __init__(s, root):
        s.root = root; s.ini = ci(root, 'ModOrganizer.ini'); v = {}
        for l in open(s.ini, encoding='utf-8', errors='replace'):
            if '=' in l: k, x = l.rstrip('\r\n').split('=', 1); v.setdefault(k.strip().lower(), x)
        base = native(qt(v['base_directory'])) if v.get('base_directory') else root; base = base if os.path.isdir(base) else root
        def d(key, name): p = native(qt(v[key]).replace('%BASE_DIR%', base)) if v.get(key) else ''; return p if p and os.path.isdir(p) else ci(base, name) or ci(root, name) or os.path.join(root, name)
        s.mods, s.profiles, s.over = d('mod_directory', 'mods'), d('profiles_directory', 'profiles'), d('overwrite_directory', 'overwrite'); s.game = native(qt(v.get('gamepath', '')))
        if not os.path.isdir(s.game): s.game = next((p for p in (ci(root, n) for n in ('Stock Game', 'Game Root', 'StockGame', 'Stock Folder', 'Skyrim Stock')) if p), s.game)
        s.data = ci(s.game, 'Data') if os.path.isdir(s.game) else None; s.current = qt(v.get('selected_profile', '')); s.prof = ci(s.profiles, s.current) if s.current else None
        if not os.path.isdir(s.profiles) or not ls(s.profiles): s.prof = None
    def modlist(s): return [l for l in open(ci(s.prof, 'modlist.txt'), encoding='utf-8-sig').read().splitlines() if l and l[0] in '+-*']
    def enabled(s):  # highest priority first
        return [(l[1:], ci(s.mods, l[1:])) for l in s.modlist() if l[0] == '+' and l[1:].lower() != MOD.lower() and ci(s.mods, l[1:])]
def local_saves(prof):
    p = ci(prof, 'settings.ini'); return bool(p and re.search(r'(?im)^\s*LocalSaves\s*=\s*true', open(p, encoding='utf-8', errors='replace').read()))
def save_folders(mo, given):
    """(where this profile's saves are, every folder with Skyrim VR saves)"""
    found = []
    if given: found.append(given)
    docs = []
    home = os.path.expanduser('~')
    if os.name == 'nt': docs += [os.path.join(home, x) for x in ('Documents', 'OneDrive\\Documents')]
    libs = [os.path.join(home, x) for x in ('.steam/steam', '.local/share/Steam', '.steam/root', '.var/app/com.valvesoftware.Steam/.local/share/Steam')]
    for l in list(libs):
        f = os.path.join(l, 'steamapps', 'libraryfolders.vdf')
        if os.path.exists(f): libs += re.findall(r'"path"\s+"([^"]+)"', open(f, errors='replace').read())
    up = mo.game or mo.root
    for _ in range(6):
        up = os.path.dirname(up)
        if ci(up, 'steamapps'): libs.append(up)
        if ci(up, 'compatdata'): libs.append(os.path.dirname(up))
    prefixes = []
    for l in dict.fromkeys(os.path.realpath(x) for x in libs):
        c = ci(l, 'steamapps', 'compatdata')
        if c: prefixes += [os.path.join(p, 'pfx') for p in ls(c).values()]
    prefixes += [p for p in (os.environ.get('WINEPREFIX'), os.path.join(home, '.wine')) if p]
    for p in prefixes:
        users = ci(p, 'drive_c', 'users')
        for u in (ls(users).values() if users else ()): docs += [q for q in (ci(u, 'Documents'), ci(u, 'My Documents')) if q]
    for d in docs:
        q = ci(d, 'My Games', 'Skyrim VR', 'Saves')
        if q: found.append(q)
    if not found:  # not where it usually is: look for it
        for base in places():
            n0 = base.rstrip(os.sep).count(os.sep)
            for d, dirs, fs in os.walk(base):
                if d.count(os.sep) - n0 >= 15: dirs[:] = []; continue
                dirs[:] = [x for x in dirs if x.lower() not in ('mods', 'downloads', 'overwrite', 'node_modules', '.cache', '.git', 'dosdevices', 'windows', 'common', 'proc', 'sys') and not os.path.islink(os.path.join(d, x))]
                if os.path.basename(d).lower() == 'my games': q = ci(d, 'Skyrim VR', 'Saves'); found += [q] if q else []; dirs[:] = []
    glob_ = list(dict.fromkeys(os.path.realpath(f) for f in found if os.path.isdir(f))); every = list(glob_)
    for p in ls(mo.profiles).values():
        q = ci(p, 'saves')
        if q and os.path.realpath(q) not in every: every.append(os.path.realpath(q))
    if given: now = given
    elif mo.prof and local_saves(mo.prof): now = ci(mo.prof, 'saves')
    else: now = max(glob_, key=lambda d: max([os.path.getmtime(os.path.join(d, f)) for f in files(d)] or [0]), default=None)
    return now, [e for e in every if files(e)]

# ---------------------------------------------------------------- is anybody using it?
BUSY = {'modorganizer.exe': 'Mod Organizer', 'skyrimvr.exe': 'Skyrim VR', 'sksevr_loader.exe': 'Skyrim VR', 'sseedit.exe': 'xEdit', 'sseedit64.exe': 'xEdit', 'tes5vredit.exe': 'xEdit', 'tes5vredit64.exe': 'xEdit', 'xedit.exe': 'xEdit', 'xedit64.exe': 'xEdit', 'dyndolod.exe': 'DynDOLOD', 'dyndolodx64.exe': 'DynDOLOD', 'texgenx64.exe': 'TexGen',
        'synthesis.exe': 'Synthesis', 'synthesis.bethesda.exe': 'Synthesis', 'wrye bash.exe': 'Wrye Bash', 'pandora behaviour engine+.exe': 'Pandora', 'nemesis unlimited behavior engine.exe': 'Nemesis', 'wabbajack.exe': 'Wabbajack', 'jackify-engine': 'Jackify', 'bodyslide x64.exe': 'BodySlide', 'usvfs_proxy_x64.exe': 'Mod Organizer', 'usvfs_proxy_x86.exe': 'Mod Organizer'}
def busy(mo):
    who = set()
    if os.name == 'nt':
        import subprocess
        for l in subprocess.run(['tasklist', '/fo', 'csv', '/nh'], capture_output=True, text=True).stdout.splitlines():
            n = l.split('","')[0].strip('"').lower()
            if n in BUSY: who.add(BUSY[n])
        return sorted(who)
    mine, p = set(), os.getpid()
    while p > 1:
        mine.add(p)
        try: p = int(open(f'/proc/{p}/stat').read().rsplit(')', 1)[1].split()[1])
        except (OSError, IndexError, ValueError): break
    for pid in filter(str.isdigit, os.listdir('/proc')):
        if int(pid) in mine: continue
        try: args = open(f'/proc/{pid}/cmdline', 'rb').read().decode('utf-8', 'replace').split('\0')
        except OSError: continue
        for a in args[:4]:
            n = re.split(r'[\\/]', a)[-1].lower()
            if n in BUSY: who.add(BUSY[n])
        try:
            for fd in os.listdir(f'/proc/{pid}/fd'):
                q = os.readlink(f'/proc/{pid}/fd/{fd}')
                if q.startswith('/') and (inside(q, mo.profiles) or (os.path.isfile(q) and inside(q, mo.mods))): who.add(f'another program ({os.path.basename(args[0]) or pid}) with files open in there')
        except OSError: pass
    return sorted(who)

# ---------------------------------------------------------------- reading plugins and archives
def head(p):
    with open(p, 'rb') as f:
        h = f.read(24)
        if h[:4] != b'TES4': return None
        n, flags = struct.unpack_from('<II', h, 4); b = f.read(n)
    i = 0; masters = []; ver = 0.
    while i + 6 <= len(b):
        t, k = b[i:i + 4], struct.unpack_from('<H', b, i + 4)[0]; d = b[i + 6:i + 6 + k]; i += 6 + k
        if t == b'MAST': masters.append(d.rstrip(b'\0').decode('cp1252', 'replace'))
        elif t == b'HEDR': ver = struct.unpack_from('<f', d)[0]
    return dict(flags=flags, masters=masters, light=bool(flags & 0x200) or p.lower().endswith('.esl'), version=round(ver, 2))
def touches(p, masters, want, tags, edids):
    """Which of the base game's records that we lean on does this plugin change, and does it use any of our names?"""
    hit = []; clash = set()
    with open(p, 'rb') as f:
        if os.path.getsize(p) < 24: return hit, clash
        with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
            for x in re.finditer(rb'EDID..(TM_?[A-Za-z][A-Za-z0-9_]{2,60})\0', m, re.S):
                e = x[1].decode()
                if e.lower() in edids: clash.add(e)
            low = [k.lower() for k in masters]; i = 24 + struct.unpack_from('<I', m, 4)[0]; n = len(m)
            while i + 24 <= n:
                if m[i:i + 4] != b'GRUP': break
                k = struct.unpack_from('<I', m, i + 4)[0]; tag = m[i + 8:i + 12]
                if tag in tags:
                    j = i + 24
                    while j + 24 <= i + k:
                        q = struct.unpack_from('<I', m, j + 4)[0]
                        if m[j:j + 4] == b'GRUP': j += q; continue
                        fid = struct.unpack_from('<I', m, j + 12)[0]; a = fid >> 24
                        if a < len(low) and (low[a], fid & 0xFFFFFF) in want: hit.append(want[(low[a], fid & 0xFFFFFF)])
                        j += 24 + q
                if k < 24: break
                i += k
    return hit, clash
def bsa_names(p):
    """Every file name in a Skyrim SE/VR archive."""
    with open(p, 'rb') as f:
        h = f.read(36)
        if h[:4] != b'BSA\0' or struct.unpack_from('<I', h, 4)[0] != 105: return set()
        _, _, off, fl, nd, nf, ld, lf, _ = struct.unpack('<4s8I', h); f.seek(off); dirs = [struct.unpack_from('<QIIQ', f.read(24)) for _ in range(nd)]; names = []
        for _, cnt, _, _ in dirs: k = f.read(1)[0]; d = f.read(k).rstrip(b'\0').decode('cp1252'); f.seek(16 * cnt, 1); names += [d] * cnt
        fs = f.read(lf).split(b'\0'); return {(d + '\\' + n.decode('cp1252')).lower() for d, n in zip(names, fs)}

# ---------------------------------------------------------------- rules that hand things out by script
def spid_term(term, a):
    """Can this filter word match this person? Words we can't judge count as yes."""
    ok = True
    for t in term.split('+'):
        t = t.strip(); neg = t.startswith('-'); t = t.lstrip('-').lower()
        if not t: continue
        if t.startswith('*'): m = any(t[1:] in w for w in a['words'])
        elif re.match(r'0x[0-9a-f]+(~.+)?$', t):
            i, _, p = t.partition('~'); m = (int(i, 16) & 0xFFFFFF, p or 'skyrim.esm') in a['forms']
        elif t.endswith(('.esp', '.esm', '.esl')): m = t in ('skyrim.esm', 'tallowmound.esp')
        else: m = t in a['words']
        if neg: ok = ok and not m
        else: ok = ok and m
    return ok
def spid_reaches(rule, a):
    part = [x.strip() for x in rule.split('|')]; part += [''] * (7 - len(part)); none = lambda s: not s or s.upper() == 'NONE'
    for f in (part[1], part[2]):
        if none(f): continue
        terms = [t for t in f.split(',') if t.strip()]; no = [t for t in terms if t.strip().startswith('-') and '+' not in t]; yes = [t for t in terms if t not in no]
        if any(not spid_term(t, a) for t in no) or (yes and not any(spid_term(t, a) for t in yes)): return False
    if not none(part[4]):
        for t in re.split(r'[/,]', part[4].upper()):
            t = t.strip(); neg = t.startswith('-'); t = t.lstrip('-'); has = {'M': not a['female'], 'F': a['female'], 'U': a['unique'], 'C': False, 'S': False, 'T': False}.get(t)
            if has is not None and has == neg: return False
    if part[6] and re.fullmatch(r'0+(\.0+)?', part[6]): return False
    return True

def scan(mo, D, note):
    """Compare with everything that is switched on. Returns (reasons not to install, things worth knowing)."""
    bad, know = [], []; on = mo.enabled(); homes = [(n, p) for n, p in on if n != MOD] + [('Overwrite', mo.over), ('the game', mo.data)]; homes = [(n, p) for n, p in homes if p]
    # shared files
    for n, p in homes:
        for f in D['files']:
            if ci(p, f): bad.append(f'"{n}" has a file with the same name as one of ours: {f}')
    # plugins
    where = {}
    for n, p in reversed(homes):
        for k, q in ls(p).items():
            if k.endswith(('.esp', '.esm', '.esl')): where[k] = (q, n)
    order = [l.strip() for l in open(ci(mo.prof, 'plugins.txt'), encoding='utf-8-sig').read().splitlines() if l.strip() and l[0] != '#']; act = [l[1:] for l in order if l[0] == '*'] if any(l[0] == '*' for l in order) else order
    act = [m for m in ('Skyrim.esm', 'Update.esm', 'Dawnguard.esm', 'HearthFires.esm', 'Dragonborn.esm', 'SkyrimVR.esm') if m.lower() in where and m.lower() not in map(str.lower, act)] + act; full = light = 0
    want = {(m.lower(), i): e for m, i, e, t in D['uses']}; tags = {t.encode() for _, _, _, t in D['uses']}; edids = {e.lower() for e in D['edids']}; changed = {}; esl = any(ci(p, 'SKSE', 'Plugins', 'skyrimvresl.dll') for _, p in homes)
    official = {'skyrim.esm', 'update.esm', 'dawnguard.esm', 'hearthfires.esm', 'dragonborn.esm', 'skyrimvr.esm'}
    for name in act:
        if name.lower() not in where: continue
        q, by = where[name.lower()]; h = head(q)
        if not h: continue
        light += h['light']; full += not h['light']
        if name.lower() == ESP.lower(): continue
        if any(x.lower() == ESP.lower() for x in h['masters']): bad.append(f'{name} already builds on a plugin called {ESP}')
        hit, clash = touches(q, h['masters'] + [name], want if name.lower() not in official else {}, tags if name.lower() not in official else (), edids if name.lower() not in official else ())
        for e in clash: bad.append(f'{name} uses our name {e}')
        for e in hit: changed.setdefault(e, []).append(name)
    slots = full + (0 if esl else light); know.append(f'Active plugins: {full} full, {light} light' + ('' if esl or not light else ' (no ESL support found, so light ones count as full)') + f'. One more makes {slots + 1} of 254.')
    if slots + 1 > 254: bad.append('there is no plugin slot left')
    for m in ('Skyrim.esm', 'Dawnguard.esm', 'Dragonborn.esm'):
        if m.lower() not in where: bad.append(f'{m} was not found')
    kinds = {}; kind = {e: t for _, _, e, t in D['uses']}
    for e, by in changed.items(): kinds.setdefault(kind[e], []).append(e); note(f'changed by other mods: {kind[e]} {e}: {", ".join(by)}')
    if changed: know.append(f'Of the {len(want)} base-game records this mod leans on, other active mods change {len(changed)} (looks, sounds, weapons, races). That is expected and fine: everyone in this mod has their own record, outfit and level. Names are in the details file.')
    # rules
    people = []
    for a in D['people']: a = dict(a); a['words'] = {w.lower() for w in a['words']}; a['forms'] = {(i, m.lower()) for i, m in a['forms']}; people.append(a)
    n_rules = reach = 0; gear = pack = 0; swaps = []; sky = 0
    ours = {f'0x{i:x}~{m.lower()}' for m, i, e, t in D['uses']} | {e.lower() for m, i, e, t in D['uses']}
    norm = lambda x: re.sub(r'^0x0*([0-9a-f]+)', r'0x\1', x.strip().lower())
    for n, p in homes:
        for k, q in ls(p).items():
            if not k.endswith('.ini'): continue
            if k.endswith('_distr.ini'):
                for l in open(q, encoding='utf-8-sig', errors='replace'):
                    l = l.split(';')[0].strip(); m = re.match(r'(\w+)\s*=\s*(.+)', l)
                    if not m or m[1].lower() in ('exclusivegroup',): continue
                    n_rules += 1; hit = [a['name'] for a in people if spid_reaches(m[2], a)]
                    if hit:
                        reach += 1; t = m[1].lower(); gear += t in ('item', 'outfit', 'deathitem', 'sleepoutfit', 'skin'); pack += t == 'package'; note(f'SPID rule in {n}/{os.path.basename(q)} may reach {len(hit)} of ours ({", ".join(sorted(set(hit))[:4])}{"..." if len(set(hit)) > 4 else ""}): {l}')
            elif k.endswith('_swap.ini'):
                sec = ''
                for l in open(q, encoding='utf-8-sig', errors='replace'):
                    l = l.split(';')[0].strip()
                    if l.startswith('['): sec = l.lower(); continue
                    if '|' in l and norm(l.split('|')[0]) in ours and (sec.strip('[]').split('|')[0] in ('forms', '') and '|' not in sec): swaps.append((n, l)); note(f'swap rule in {n}/{os.path.basename(q)} reaches something we place: {l}')
        sp = ci(p, 'SKSE', 'Plugins', 'SkyPatcher', 'npc')
        for f in (files(sp) if sp else ()):
            if not f.lower().endswith('.ini'): continue
            for l in open(os.path.join(sp, f), encoding='utf-8-sig', errors='replace'):
                l = l.split(';')[0].strip()
                if '=' not in l: continue
                low = l.lower(); names = re.search(r'filterbynpcs?=([^:]*)', low); races = re.search(r'filterbyraces?=([^:]*)', low)
                if names and names[1] and 'tallowmound' not in names[1]: continue
                if races and races[1] and not any(re.search(rf'skyrim\.esm\|0*{i:x}\b', races[1]) for i in D['races']): continue
                if re.search(r'filterby(factions|keywords|class|outfit|modnames|voicetypes?)[a-z]*=[^:]+', low) and not races: continue
                sky += 1; note(f'SkyPatcher line in {n}/{f} may reach ours: {l[:200]}')
    know.append(f'Script-distribution rules active: {n_rules}. Broad enough to reach people in this mod: {reach}.' + (f' Handing out clothes or weapons: {gear}. The mod takes anything that isn\'t theirs back off its own people before it matters.' if gear else ' None of those hand out clothes or weapons.') + (f' Handing out behaviour packages, which could distract someone: {pack}. See the details file.' if pack else ''))
    know.append(f'{n_(len(swaps), "object-swap rule touches", "object-swap rules touch")} base-game furniture or fires used here, so those will look the way they look everywhere else in your game.' if swaps else 'No object-swap rule touches anything placed by this mod.')
    if sky: know.append(f'{n_(sky, "SkyPatcher line is", "SkyPatcher lines are")} broad enough to reach people in this mod. See the details file.')
    # who else is here
    dll = lambda *names: any(ci(p, 'SKSE', 'Plugins', x) for _, p in homes for x in names)
    have = {'HIGGS': dll('higgs_vr.dll'), 'VRIK': dll('vrik.dll'), 'PLANCK': dll('activeragdoll.dll', 'planck.dll'), 'Spell Wheel VR': dll('spellwheelvr.dll'), 'Skyrim VR Tools': dll('skyrimvrtools.dll'), 'ESL support': esl, 'OStim': 'ostim.esp' in [a.lower() for a in act], 'SunHelm': any('sunhelm' in a.lower() for a in act), 'Campfire': any(a.lower().startswith('campfire') for a in act), 'Community Shaders': dll('communityshaders.dll'), 'Combat Pathing Revolution': dll('combatpathingrevolution.dll', 'cpr.dll')}
    know.append('Found: ' + (', '.join(k for k, v in have.items() if v) or 'none of the VR add-ons this mod can use') + '. Not found: ' + (', '.join(k for k, v in have.items() if not v) or 'nothing') + '.')
    if have['Combat Pathing Revolution']: know.append('Combat Pathing Revolution is switched on. It crashed in fights on this setup before. Nothing was changed.')
    # faces: our people borrow base-game faces, and those need their face files
    faces = {f'meshes\\actors\\character\\facegendata\\facegeom\\{m.lower()}\\{i:08x}.nif' for i, m in D['faces']}
    if mo.data:
        missing = {f for f in faces if not any(ci(p, f) for _, p in homes)}
        for k, q in ls(mo.data).items():
            if missing and k.endswith('.bsa'): missing -= bsa_names(q)
        for f in missing: note('no face file: ' + f)
        know.append('Every borrowed face has its face file.' if not missing else f'Borrowed faces without a face file: {len(missing)} of {len(faces)}. Whoever wears one could show up with a dark face. Write down which if you see one.')
    runtime = ci(mo.game, 'SkyrimVR.exe') if mo.game else None; sk = [p for p in [mo.game] + [x for _, m in homes for x in (ci(m, 'root'), ci(m, 'Root')) if x] if p and any(re.match(r'sksevr_1_4_15\.dll', k) for k in ls(p))]
    know.append(('Skyrim VR is there' if runtime else 'SkyrimVR.exe was not found in the game folder') + (', and so is SKSEVR for 1.4.15.' if sk else ', but SKSEVR for 1.4.15 was not found in the usual places. The mod needs it.'))
    return bad, know

# ---------------------------------------------------------------- the lists
def read_list(p): b = open(p, 'rb').read(); t = b.decode('utf-8-sig'); return t.splitlines(), '\r\n' if '\r\n' in t else '\n', b.startswith(b'\xef\xbb\xbf')
def write_list(p, lines, nl, bom): open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + (nl.join(lines) + nl).encode('utf-8'))
def add_to_modlist(p):
    L, nl, bom = read_list(p); L = [l for l in L if l[1:].lower() != MOD.lower()]
    # In the file the top line wins, and a section's mods sit above its separator line.
    sep = [i for i, l in enumerate(L) if l.lower().endswith('_separator')]; pick = next((i for i in sep if 'add your mods' in L[i].lower()), None)
    if pick is None: pick = next((i for i in sep if re.search(r'optional mods|your (own )?mods|user mods|custom mods', L[i].lower())), None)
    if pick is None: pick = next((i for i, l in enumerate(L) if l[:1] in '+-*' and l), len(L)); where = 'at the top, because no section for your own mods was found'
    else: where = 'in the section "' + L[pick][1:-10] + '"'
    L.insert(pick, '+' + MOD); write_list(p, L, nl, bom); return where
def add_to_plugins(p, star):
    if not p: return ''
    L, nl, bom = read_list(p); name = lambda l: l.lstrip('*').strip(); L = [l for l in L if name(l).lower() != ESP.lower()]; body = [i for i, l in enumerate(L) if l.strip() and l[0] != '#']
    late = [i for i in body[int(len(body) * .6):] if re.match(OUTPUTS, name(L[i]).lower())]; at = min(late) if late else len(L); L.insert(at, ('*' if star else '') + ESP); write_list(p, L, nl, bom)
    return f'before {name(L[at + 1])}' if late else 'last'
def set_local_saves(p):
    t = open(p, encoding='utf-8', errors='surrogateescape', newline='').read() if os.path.exists(p) else '[General]\r\n'; nl = '\r\n' if '\r\n' in t else '\n'
    if re.search(r'(?im)^LocalSaves\s*=', t): t = re.sub(r'(?im)^LocalSaves\s*=[^\r\n]*', 'LocalSaves=true', t)
    elif re.search(r'(?im)^\[General\]', t): t = re.sub(r'(?im)^(\[General\][^\r\n]*)', lambda m: m[1] + nl + 'LocalSaves=true', t, count=1)
    else: t = '[General]' + nl + 'LocalSaves=true' + nl + t
    open(p, 'w', encoding='utf-8', errors='surrogateescape', newline='').write(t)

# ---------------------------------------------------------------- the three things it can do
def back_up(mo, saves, root):
    for d in (mo.root, mo.game, mo.profiles, mo.mods):
        if d and os.path.isdir(d) and inside(root, d): raise Stop(f'The backup folder {root} is inside {d}. Choose one outside with --backup.')
    at = os.path.join(root, datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')); n = 1
    while os.path.exists(at): n += 1; at = re.sub(r'(_no\d+)?$', f'_no{n}', at, count=1)
    profs = [(k, p) for k, p in ls(mo.profiles).items() if os.path.isdir(p)]
    need = sum(size(s) for s in saves) + sum(sum(os.path.getsize(os.path.join(p, f)) for f in files(p) if f.split(os.sep)[0].lower() != 'saves') for _, p in profs); room_for(root, need, 'the backup'); os.makedirs(at)
    M = dict(made=datetime.datetime.now().isoformat(timespec='seconds'), saves=[], profiles={})
    for i, s in enumerate(saves): M['saves'].append(dict(source=s, copy=f'saves-{i + 1}', files=copy_checked(s, os.path.join(at, f'saves-{i + 1}')))); say(f'  {len(M["saves"][-1]["files"])} files from {s}: copied, every checksum matches')
    for _, p in profs: M['profiles'][os.path.basename(p)] = copy_checked(p, os.path.join(at, 'profiles', os.path.basename(p)), skip=('saves',))
    shutil.copy2(mo.ini, at); M['ini'] = sha(mo.ini); json.dump(M, open(os.path.join(at, 'checksums.json'), 'w'), indent=1); say(f'  The lists of {len(profs)} profiles copied and checked\n  Backup: {at}'); return at, M
def untouched(mo, M):
    """Is everything that was there before still byte for byte what it was?"""
    bad = []
    for n, fs in M['profiles'].items():
        if n == PROFILE: continue
        p = os.path.join(mo.profiles, n)
        for f, x in fs.items():
            if not os.path.exists(os.path.join(p, f)) or sha(os.path.join(p, f)) != x: bad.append(f'{n}/{f}')
        bad += [f'{n}/{f} (new)' for f in files(p) if f not in fs and f.split(os.sep)[0].lower() != 'saves']
    for s in M['saves']:
        if os.path.basename(os.path.dirname(s['source'])) == PROFILE: continue
        for f, x in s['files'].items():
            if not os.path.exists(os.path.join(s['source'], f)) or sha(os.path.join(s['source'], f)) != x: bad.append(f'save {f}')
    if sha(mo.ini) != M['ini']: bad.append('ModOrganizer.ini')
    return bad
def mod_source():
    d = os.path.join(HERE, MOD)
    if os.path.isdir(d): return ('folder', d)
    z = os.path.join(HERE, MOD + '.zip')
    if os.path.exists(z): return ('zip', z)
    raise Stop(f'"{MOD}.zip" should be in the same folder as this script, and it isn\'t.')
def mine(d): return os.path.exists(os.path.join(d, MARK))
def install(mo, D, now):
    mod = os.path.join(mo.mods, MOD); prof = os.path.join(mo.profiles, PROFILE)
    for d in (mod, prof):
        if os.path.exists(d) and not mine(d): raise Stop(f'{d} already exists and this script didn\'t make it. Nothing was changed.')
    kind, src = mod_source(); tmp = mod + '.new'; ptmp = prof + '.new'
    for d in (tmp, ptmp):
        if os.path.isdir(d) and mine(d): shutil.rmtree(d)  # our own half-finished attempt
        elif os.path.exists(d): raise Stop(f'{d} is in the way.')
    try:
        os.makedirs(tmp); json.dump(dict(by='tallowmound_setup.py', what='mod'), open(os.path.join(tmp, MARK), 'w'))
        room_for(mo.mods, 1e8, 'the mod')
        if kind == 'folder': shutil.copytree(src, tmp, dirs_exist_ok=True)
        else:
            with zipfile.ZipFile(src) as z:
                for n in z.namelist():
                    if n.startswith(('/', '\\')) or '..' in re.split(r'[\\/]', n) or ':' in n: raise Stop(f'odd name in the archive: {n}')
                z.extractall(tmp)
        for f, x in D['sums'].items():
            if not os.path.exists(os.path.join(tmp, f)) or sha(os.path.join(tmp, f)) != x: raise Stop(f'{f} is missing or damaged in the package. Download it again.')
        open(os.path.join(tmp, 'meta.ini'), 'w', newline='').write('[General]\r\ngameName=SkyrimVR\r\nmodid=0\r\nversion=' + D['version'] + '\r\nnewestVersion=\r\ncategory=0\r\ninstallationFile=\r\nrepository=\r\ncomments=Added by tallowmound_setup.py. Only switched on in the profile Tallowmound.\r\n')
        fresh = not os.path.isdir(prof)
        if fresh:
            n = size(now) if now else 0; room_for(mo.profiles, n, 'a separate copy of your saves'); os.makedirs(ptmp); json.dump(dict(by='tallowmound_setup.py', what='profile', copied_from=mo.current), open(os.path.join(ptmp, MARK), 'w'))
            copy_checked(mo.prof, ptmp, skip=('saves',)); k = copy_checked(now, os.path.join(ptmp, 'saves')) if now else {}; os.makedirs(os.path.join(ptmp, 'saves'), exist_ok=True); set_local_saves(ci(ptmp, 'settings.ini') or os.path.join(ptmp, 'settings.ini'))
        else: ptmp_ = prof; k = None
        target = ptmp if fresh else prof; _ls.clear()
        a = add_to_modlist(ci(target, 'modlist.txt')); star = any(l.startswith('*') for l in read_list(ci(target, 'plugins.txt'))[0]); b = add_to_plugins(ci(target, 'plugins.txt'), star); add_to_plugins(ci(target, 'loadorder.txt'), False)
        if busy(mo): raise Stop('Mod Organizer or the game was opened while this was running. Nothing was installed. Close it and run this again.')
        if os.path.isdir(mod): shutil.rmtree(mod)
        os.rename(tmp, mod)
        if fresh: os.rename(ptmp, prof)
    except BaseException:
        for d in (tmp, ptmp):
            if os.path.isdir(d) and mine(d): shutil.rmtree(d)
        raise
    _ls.clear(); return [f'The mod is in {mod}', (f'New profile "{PROFILE}", a copy of "{mo.current}", with its own copies of {len(k)} save files' if fresh else f'The profile "{PROFILE}" was already there, so its saves were left alone and the mod was brought up to date'), f'The mod sits {a}', f'Its plugin loads {b}']
def keep_copy(root):
    """MGO updates can delete added mods, so the package also lives next to the backups."""
    d = os.path.join(root, 'package'); kind, src = mod_source()
    if inside(HERE, d) or os.path.realpath(d) == os.path.realpath(HERE): return f'This package already sits in {d}, outside Mod Organizer'
    os.makedirs(d, exist_ok=True); w = [os.path.join(HERE, 'tallowmound_setup.py'), os.path.join(HERE, 'tallowmound-data.json')]
    if kind == 'zip': w.append(src)
    else:
        z = os.path.join(d, MOD + '.zip')
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as o: [o.write(os.path.join(src, f), f) for f in files(src)]
    for f in w: shutil.copy2(f, d)
    return f'A second copy of the package, outside Mod Organizer: {d}'
def came_from(mo):  # the profile ours was copied from
    try: return json.load(open(os.path.join(mo.profiles, PROFILE, MARK))).get('copied_from') or mo.current
    except (OSError, ValueError): return mo.current
def remove(mo, at):
    done = []; prof, mod = os.path.join(mo.profiles, PROFILE), os.path.join(mo.mods, MOD)
    for d in (prof, mod):
        if os.path.isdir(d):
            if not mine(d): raise Stop(f'{d} wasn\'t made by this script, so it stays.')
            shutil.rmtree(d); done.append(f'Removed {d}')
    return done or ['There was nothing of ours to remove.']

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--mo2'); ap.add_argument('--saves'); ap.add_argument('--backup', default=os.path.join(os.path.expanduser('~'), 'Tallowmound-backup')); ap.add_argument('--no-saves', action='store_true'); ap.add_argument('--scan', action='store_true'); ap.add_argument('--remove', action='store_true'); a = ap.parse_args(argv); _ls.clear(); detail = []; out = []
    try:
        say('Looking for Mod Organizer...'); mo = MO2(find_mo2(a.mo2)); say(f'  {mo.root}\n  Current profile: {mo.current or "none"}')
        now, every = save_folders(mo, a.saves); say('Backing up your saves and profile lists first...')
        if not every:
            if not a.no_saves: raise Stop('No Skyrim VR saves were found, so there is nothing to back up. If you have some, point to them with --saves "/path/to/Saves". If you really have none yet, add --no-saves.')
            say('  No saves, as you said.')
        at, M = back_up(mo, every, os.path.abspath(a.backup)); out.append(f'Backup: {at}')
        D = json.load(open(os.path.join(HERE, 'tallowmound-data.json'))); code = 0
        if a.remove:
            who = busy(mo)
            if who: raise Stop('Close this first, then run it again: ' + ', '.join(who) + '. The backup is done, nothing else was changed.')
            if mo.current.lower() == PROFILE.lower(): raise Stop(f'Mod Organizer still has the profile "{PROFILE}" selected. Open it, choose "{came_from(mo)}", close it, then run this again. The backup is done, nothing else was changed.')
            out += remove(mo, at)
        elif not mo.prof: out.append('No Mod Organizer profiles were found, so nothing was installed. The package is ready to add by hand.'); code = 2
        else:
            say('Comparing with everything that is switched on. This can take a few minutes...'); bad, know = scan(mo, D, detail.append); out += know
            if bad: out += ['NOT INSTALLED, because:'] + [f'  {b}' for b in bad]; code = 2
            elif a.scan: out.append('Nothing clashes. This was only a look, so nothing was installed.')
            else:
                who = busy(mo)
                if who: out.append('NOT INSTALLED YET. Close this first, then run the same command again: ' + ', '.join(who)); code = 3
                else: say('Installing into its own profile...'); out += install(mo, D, now); out.append(keep_copy(os.path.abspath(a.backup)))
        bad = untouched(mo, M); out.append('Your current profile, its lists, your saves and Mod Organizer\'s settings are byte for byte what they were.' if not bad else 'WARNING, these changed while this ran: ' + ', '.join(bad[:10]))
        if code == 0 and not a.remove and not a.scan: out.append(f'To play: open Mod Organizer, choose the profile "{PROFILE}" at the top left, start the game as usual. To go back, choose "{came_from(mo)}".')
        open(os.path.join(at, 'setup-report.txt'), 'w').write('\n'.join(out) + '\n')
        if detail: open(os.path.join(at, 'scan-details (SPOILERS).txt'), 'w').write('\n'.join(detail) + '\n')
    except Stop as e: say('\nSTOPPED: ' + str(e)); return 2
    say('\n' + '\n'.join('- ' + o if not o.startswith('  ') else o for o in out)); return code
if __name__ == '__main__': sys.exit(main())
