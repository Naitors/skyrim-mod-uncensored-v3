#!/usr/bin/env python3
"""Puts the mod "Custom - Tallowmound" into Mod Organizer 2, carefully. Needs Python 3.8 or newer and nothing else.

    python3 tallowmound_setup.py            back up, look round, install into a new profile. If an older version from this
                                            script is already there, back up and replace that, and nothing else
    python3 tallowmound_setup.py --scan     back up and look round, install nothing
    python3 tallowmound_setup.py --remove   take it out again (that profile's saves are kept in the backup folder)

Options: --mo2 FOLDER (the one with ModOrganizer.ini)   --backup FOLDER (default: ~/Tallowmound-backup)   --saves FOLDER   --no-saves (there are none yet)
         --profile NAME (the one to look at and to copy, if it isn't the one Mod Organizer has selected now)
         --again FOLDER (the full backup made earlier today: it is checked file by file, and only what has changed since is copied, into a folder of its own inside it. If anything in it is missing or damaged, a full one is made instead)
         --draw-everything (only if walls or rooms are missing: slower, but nothing is left out. Run it again without this to go back)

What it will never do: change your current profile, your current saves, the game, or any other mod. It copies your
saves before anything else and checks every copy. It won't write anything while Mod Organizer or the game is open.
It asks nothing, sends nothing anywhere and needs no password.
"""
import argparse, contextlib, datetime, hashlib, json, mmap, os, re, shutil, struct, sys, tempfile, zipfile
MOD = 'Custom - Tallowmound'; PROFILE = 'Tallowmound'; ESP = 'Tallowmound.esp'; MARK = 'tallowmound-setup.json'; SPARE = 'Optional - Draw everything'; VOICES = 'Tallowmound voices'
MADE = {'Tallowmound - local dyes': 'tallowmound-dyes.json', 'Tallowmound - local shapes': 'tallowmound-shapes.json', 'Tallowmound - local faces': 'tallowmound-faces.json', 'Tallowmound - local bodies': 'tallowmound-bodies.json'}; HERE = os.path.dirname(os.path.abspath(__file__))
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
def words(p):
    "A text file of Mod Organizer's. It writes some lists in the PC's own code page, so a name with an accent in it need not be UTF-8."
    b = open(p, 'rb').read()
    try: return b.decode('utf-8-sig')
    except UnicodeDecodeError: return b.decode('cp1252', 'replace')
def put(path, text):
    "A new file in place of an old one, in one go: cut off anywhere, one of the two is whole."
    with open(path + '.new', 'w', encoding='utf-8') as f: f.write(text); f.flush(); os.fsync(f.fileno())
    os.replace(path + '.new', path)
def by_list(d, name):
    """A folder that one of the tools made on this PC, with a list of what is in it. Exactly that is taken out. What somebody has changed since stays, and is returned."""
    f = os.path.join(d, name); L = json.load(open(f, encoding='utf-8')); left = {}
    for k, h in L['files'].items():
        q = os.path.join(d, *re.split(r'[\\/]', k))
        if '..' in re.split(r'[\\/]', k) or not inside(q, d): raise Stop(f'{k} in {f} lies outside that folder. Nothing was changed.')
        if os.path.isfile(q + '.new'): os.remove(q + '.new')   # cut off while that one was being written
        if not os.path.isfile(q): continue
        if k == 'meta.ini' or sha(q) in (h, L.get('before', {}).get(k)): os.remove(q)
        else: left[k] = h
    if left: L['files'] = left; L['lists'] = []; L.pop('before', None); put(f, json.dumps(L, indent=1, ensure_ascii=False) + '\n')
    else: [os.remove(x) for x in (f, f + '.new') if os.path.exists(x)]
    for x, _, _ in sorted(os.walk(d), key=lambda t: -len(t[0])):
        if not os.listdir(x): os.rmdir(x)
    return [os.path.join(d, k) for k in left]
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
        s.selected = s.current; s.look()
    def use(s, name):
        "Another profile than the one that is selected."
        p = ci(s.profiles, name)
        if not p or not ci(p, 'modlist.txt'): raise Stop(f'There is no profile called "{name}" in {s.profiles}. There are: ' + ', '.join(sorted(os.path.basename(q) for q in ls(s.profiles).values() if ci(q, 'modlist.txt'))) + '.')
        s.current, s.prof = os.path.basename(p), p; s.look()
    def look(s):  # the wrong folder looks just like one without any mods, so better stop than compare with nothing
        if not os.path.isdir(s.mods): raise Stop(f'The folder with the mods was not found: {s.mods}. If it is on a drive that isn\'t connected now, connect it and run this again.')
        on = [l[1:] for l in s.modlist() if l[0] == '+' and l[1:].lower() != MOD.lower()] if s.prof and ci(s.prof, 'modlist.txt') else []
        if on and not s.enabled(): raise Stop(f'{n_(len(on), "mod is", "mods are")} switched on in the profile "{s.current}", and none of them is in {s.mods}. That is the wrong folder, or its drive isn\'t connected.')
    def modlist(s): return [l for l in words(ci(s.prof, 'modlist.txt')).splitlines() if l and l[0] in '+-*']
    def enabled(s):  # highest priority first
        return [(l[1:], ci(s.mods, l[1:])) for l in s.modlist() if l[0] == '+' and l[1:].lower() != MOD.lower() and ci(s.mods, l[1:])]
def local_saves(prof):
    p = ci(prof, 'settings.ini'); return bool(p and re.search(r'(?im)^\s*LocalSaves\s*=\s*true', open(p, encoding='utf-8', errors='replace').read()))
def saves_in(p): return sorted(e.path for e in os.scandir(p) if e.name.lower() == 'saves' and e.is_dir()) if os.path.isdir(p) else []   # on Linux "saves" and "Saves" can lie side by side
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
        for q in saves_in(p):
            if os.path.realpath(q) not in every: every.append(os.path.realpath(q))
    if given: now = given
    elif mo.prof and local_saves(mo.prof): now = ci(mo.prof, 'saves')
    else: now = max(glob_, key=lambda d: max([os.path.getmtime(os.path.join(d, f)) for f in files(d)] or [0]), default=None)
    return now, [e for e in every if files(e)]

# ---------------------------------------------------------------- is anybody using it?
NOT_HERE = 'This is Linux inside Windows (WSL). From in here nobody can see whether Mod Organizer or the game is open on the Windows side, so nothing is written. Run it with the Python of Windows: py tallowmound_setup.py'
BUSY = {'modorganizer.exe': 'Mod Organizer', 'skyrimvr.exe': 'Skyrim VR', 'sksevr_loader.exe': 'Skyrim VR', 'sseedit.exe': 'xEdit', 'sseedit64.exe': 'xEdit', 'tes5vredit.exe': 'xEdit', 'tes5vredit64.exe': 'xEdit', 'xedit.exe': 'xEdit', 'xedit64.exe': 'xEdit', 'dyndolod.exe': 'DynDOLOD', 'dyndolodx64.exe': 'DynDOLOD', 'texgenx64.exe': 'TexGen',
        'synthesis.exe': 'Synthesis', 'synthesis.bethesda.exe': 'Synthesis', 'wrye bash.exe': 'Wrye Bash', 'pandora behaviour engine+.exe': 'Pandora', 'nemesis unlimited behavior engine.exe': 'Nemesis', 'wabbajack.exe': 'Wabbajack', 'jackify-engine': 'Jackify', 'bodyslide x64.exe': 'BodySlide', 'bodyslide.exe': 'BodySlide', 'usvfs_proxy_x64.exe': 'Mod Organizer', 'usvfs_proxy_x86.exe': 'Mod Organizer'}
def wsl():
    try: return 'microsoft' in open('/proc/version').read().lower()
    except OSError: return False
@contextlib.contextmanager
def alone(mo):
    """One of our own tools at a time on one Mod Organizer. The system holds the lock and lets go of it when the tool ends, however it ends, so nothing is ever left locked.
    The file for it is empty and lies in the PC's temporary folder, not in Mod Organizer's."""
    f = os.path.join(tempfile.gettempdir(), f'tallowmound-{hashlib.sha256(os.path.normcase(os.path.realpath(mo.root)).encode()).hexdigest()[:12]}.lock'); h = open(f, 'a+b')
    try:
        h.seek(0)
        try:
            if os.name == 'nt': import msvcrt; msvcrt.locking(h.fileno(), msvcrt.LK_NBLCK, 1)
            else: import fcntl; fcntl.flock(h, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: raise Stop('Another of these tools is at work on the same Mod Organizer right now. Wait until it has finished, then run this again. Nothing was changed.')
        try: yield
        finally:
            if os.name == 'nt': h.seek(0); msvcrt.locking(h.fileno(), msvcrt.LK_UNLCK, 1)
    finally: h.close()
def busy(mo):
    if wsl(): raise Stop(NOT_HERE)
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
PLACES = 254   # more full plugins than that and the game doesn't start, or leaves some out
def plugin_places(mo, prof, more=(), less=()):
    """How many places for plugins this profile uses up: dict(full, light, esl: whether light ones take none, taken, names: which they are, in small letters). more: plugin files that are to come on top. less: names that don't count."""
    on = [ci(mo.mods, l[1:]) for l in read_list(ci(prof, 'modlist.txt'))[0] if l[:1] == '+']; homes = [q for q in [mo.over, *on, mo.data] if q]; where = {k: q for d in reversed(homes) for k, q in ls(d).items() if k.endswith(('.esp', '.esm', '.esl'))}
    L = [l.strip() for l in words(ci(prof, 'plugins.txt')).splitlines() if l.strip() and l[0] != '#']; act = {(l[1:] if l[0] == '*' else l).lower() for l in L if l[0] == '*' or not any(q[0] == '*' for q in L)} | {'skyrim.esm', 'update.esm', 'dawnguard.esm', 'hearthfires.esm', 'dragonborn.esm', 'skyrimvr.esm'}
    F = {k: where[k] for k in act if k in where} | {os.path.basename(q).lower(): q for q in more}; H = [h for k, q in F.items() if k not in {x.lower() for x in less} for h in [head(q)] if h]; light = sum(h['light'] for h in H); full = len(H) - light; esl = any(ci(q, 'SKSE', 'Plugins', 'skyrimvresl.dll') for q in homes)
    return dict(full=full, light=light, esl=esl, taken=full + (0 if esl else light), names=set(F))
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
    bad, know = [], []; on = mo.enabled(); homes = [(n, p) for n, p in on if n != MOD and not mine(p) and n not in MADE] + [('Overwrite', mo.over), ('the game', mo.data)]; homes = [(n, p) for n, p in homes if p]
    # shared files
    for n, p in homes:
        for f in D['files']:
            if ci(p, f): bad.append(f'"{n}" has a file with the same name as one of ours: {f}')
    # plugins
    where = {}
    for n, p in reversed(homes):
        for k, q in ls(p).items():
            if k.endswith(('.esp', '.esm', '.esl')): where[k] = (q, n)
    order = [l.strip() for l in words(ci(mo.prof, 'plugins.txt')).splitlines() if l.strip() and l[0] != '#']; act = [l[1:] for l in order if l[0] == '*'] if any(l[0] == '*' for l in order) else order
    act = [m for m in ('Skyrim.esm', 'Update.esm', 'Dawnguard.esm', 'HearthFires.esm', 'Dragonborn.esm', 'SkyrimVR.esm') if m.lower() in where and m.lower() not in map(str.lower, act)] + act
    want = {(m.lower(), i): e for m, i, e, t in D['uses']}; tags = {t.encode() for _, _, _, t in D['uses']}; edids = {e.lower() for e in D['edids']}; changed = {}; esl = any(ci(p, 'SKSE', 'Plugins', 'skyrimvresl.dll') for _, p in homes)
    official = {'skyrim.esm', 'update.esm', 'dawnguard.esm', 'hearthfires.esm', 'dragonborn.esm', 'skyrimvr.esm'}
    for name in act:
        if name.lower() not in where: continue
        q, by = where[name.lower()]; h = head(q)
        if not h: continue
        if name.lower() == ESP.lower(): continue
        if any(x.lower() == ESP.lower() for x in h['masters']): bad.append(f'{name} already builds on a plugin called {ESP}')
        hit, clash = touches(q, h['masters'] + [name], want if name.lower() not in official else {}, tags if name.lower() not in official else (), edids if name.lower() not in official else ())
        for e in clash: bad.append(f'{name} uses our name {e}')
        for e in hit: changed.setdefault(e, []).append(name)
    n = plugin_places(mo, mo.prof, less=[ESP]); full, light, slots = n['full'], n['light'], n['taken']; know.append(f'Active plugins: {full} full, {light} light' + ('' if esl or not light else ' (no ESL support found, so light ones count as full)') + f'. One more makes {slots + 1} of {PLACES}.')
    if slots + 1 > PLACES: bad.append('there is no plugin slot left')
    elif slots + 3 > PLACES: know.append(f'{"That was the last place" if slots + 1 == PLACES else "One place is left after that"}. The small plugins that tools/dye.py and tools/faces.py can make on this PC take one each' + (', unless they are light ones, which they can be here.' if esl else ', and there is no ESL support, so whatever finds no place stays switched off.'))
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
def read_list(p): b = open(p, 'rb').read(); t = b.decode('utf-8-sig', 'surrogateescape'); return t.splitlines(), '\r\n' if '\r\n' in t else '\n', b.startswith(b'\xef\xbb\xbf')
def write_list(p, lines, nl, bom):  # every byte we don't understand goes back as it was. Written beside it first and then swapped in: a full disk or a stop in the middle leaves the old list whole
    with open(p + '.new', 'wb') as f: f.write((b'\xef\xbb\xbf' if bom else b'') + (nl.join(lines) + nl).encode('utf-8', 'surrogateescape')); f.flush(); os.fsync(f.fileno())
    os.replace(p + '.new', p)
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
LIST = 'checksums.json'; LATER = 'later-'; HALF = 'unfinished-'   # a copy is called unfinished until its list is written: whatever was cut off counts for nothing, and the name says so
def new_folder(root, name=''):
    at = os.path.join(root, name + datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')); n = 1
    while any(os.path.exists(os.path.join(root, h + os.path.basename(at))) for h in ('', HALF)): n += 1; at = re.sub(r'(_no\d+)?$', f'_no{n:02}', at, count=1)
    return at, os.path.join(root, HALF + os.path.basename(at))
def whose(mo): return os.path.normcase(os.path.realpath(mo.root))
def in_it(M): return M['here'] if 'here' in M else {**{os.path.join(s['copy'], f): x for s in M['saves'] for f, x in s['files'].items()}, **{os.path.join('profiles', n, f): x for n, fs in M['profiles'].items() for f, x in fs.items()}, 'ModOrganizer.ini': M['ini']}
def whole(full, mo):
    """Is this full backup, with what was copied into it later, still there and whole, and is it one of this Mod Organizer? Every file is read. -> (what it holds: {file: checksum of its newest copy}, {save folder: what its copy is called}, how many later folders). Laying the later folders over the full one, in the order of their numbers, gives the same."""
    have = {}; called = {}; later = sorted((int(re.match(r'\d*', e.name[len(LATER):])[0] or 0), e.path) for e in os.scandir(full) if e.name.startswith(LATER))
    if [n for n, _ in later] != list(range(1, len(later) + 1)): raise ValueError(f'one of the {LATER} folders in it is missing')
    for d in [full] + [p for _, p in later]:
        M = json.load(open(os.path.join(d, LIST), encoding='utf-8')); here = in_it(M)
        if (d == full) == ('here' in M): raise ValueError(f'{d} is not a full backup')
        if M.get('mo', whose(mo)) != whose(mo): raise ValueError(f'it is of another Mod Organizer, {M["mo"]}')
        if not all(re.fullmatch(r'saves-\d+', s['copy']) for s in M['saves']): raise ValueError(f'the list in {d} is not one of ours')
        for f, x in here.items():
            if sha(os.path.join(d, f)) != x: raise ValueError(f'{os.path.join(d, f)} is damaged')
        have.update(here); called.update({s['source']: s['copy'] for s in M['saves']})
    return have, called, len(later)
def back_up_again(mo, saves, full, have, called, n):
    "Only what has changed since. Nothing that is in there already is written over or taken away."
    say(f'  {full}: still there, and every one of its {len(have)} files is whole'); at, half = new_folder(full, f'{LATER}{n + 1:03}_'); now = []   # numbered, because a clock can be put back
    for s in called:   # what was found the last time, or named with --saves, counts today too
        if not os.path.isdir(s): say(f'  {s} is no longer there. What was in it stays in the backup, in {called[s]}')
    M = dict(made=datetime.datetime.now().isoformat(timespec='seconds'), mo=whose(mo), saves=[], profiles={}, here={})
    for s in saves + [s for s in called if s not in saves and os.path.isdir(s)]:
        if s not in called: n = 1 + max([int(c.split('-')[1]) for c in called.values()] or [0]); called[s] = f'saves-{n}'
        fs = {f: sha(os.path.join(s, f)) for f in files(s)}; M['saves'].append(dict(source=s, copy=called[s], files=fs)); now += [(os.path.join(s, f), os.path.join(called[s], f), x, fs, f) for f, x in fs.items()]
    for k, p in ls(mo.profiles).items():
        if not os.path.isdir(p): continue
        fs = M['profiles'][os.path.basename(p)] = {f: sha(os.path.join(p, f)) for f in files(p) if f.split(os.sep)[0].lower() != 'saves'}; now += [(os.path.join(p, f), os.path.join('profiles', os.path.basename(p), f), x, fs, f) for f, x in fs.items()]
    M['ini'] = sha(mo.ini); now.append((mo.ini, 'ModOrganizer.ini', M['ini'], M, 'ini')); now = [q for q in now if have.get(q[1]) != q[2]]; room_for(full, sum(os.path.getsize(q[0]) for q in now), 'the backup'); os.makedirs(half)
    for a, f, _, fs, k in now:
        b = os.path.join(half, f); os.makedirs(os.path.dirname(b), exist_ok=True)
        if os.path.exists(b): raise Stop(f'{b} is already there: this disk takes two names for one. Nothing was overwritten. Use another one with --backup.')
        shutil.copy2(a, b); x = sha(a)
        if x != sha(b): raise Stop(f'The copy of {a} does not match the original. Stopped before touching anything else.')
        fs[k] = M['here'][f] = x
    put(os.path.join(half, LIST), json.dumps(M, indent=1)); os.rename(half, at); say(f'  {n_(len(now), "file has", "files have")} changed since: copied, every checksum matches\n  Backup: {at}'); return at, M
def back_up(mo, saves, root, again=None):
    if again and os.path.basename(again).startswith(LATER): again = os.path.dirname(again)
    for r in [root] + [again] * bool(again):
        for d in (mo.root, mo.game, mo.profiles, mo.mods):
            if d and os.path.isdir(d) and inside(r, d): raise Stop(f'The backup folder {r} is inside {d}. Choose one outside with --backup.')
    if again:
        try: old = whole(again, mo)
        except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as e: say(f'  The backup in {again} can\'t be built on: {e}. It stays as it is, and a full one is made instead.')
        else:
            try: return back_up_again(mo, saves, again, *old)
            except (OSError, ValueError, IndexError) as e: say(f'  Adding to the backup in {again} did not work: {e}. It stays as it is, and a full one is made instead.')
    at, half = new_folder(root)
    profs = [(k, p) for k, p in ls(mo.profiles).items() if os.path.isdir(p)]
    need = sum(size(s) for s in saves) + sum(sum(os.path.getsize(os.path.join(p, f)) for f in files(p) if f.split(os.sep)[0].lower() != 'saves') for _, p in profs); room_for(root, need, 'the backup'); os.makedirs(half)
    M = dict(made=datetime.datetime.now().isoformat(timespec='seconds'), mo=whose(mo), saves=[], profiles={})
    for i, s in enumerate(saves): M['saves'].append(dict(source=s, copy=f'saves-{i + 1}', files=copy_checked(s, os.path.join(half, f'saves-{i + 1}')))); say(f'  {len(M["saves"][-1]["files"])} files from {s}: copied, every checksum matches')
    for _, p in profs: M['profiles'][os.path.basename(p)] = copy_checked(p, os.path.join(half, 'profiles', os.path.basename(p)), skip=('saves',))
    shutil.copy2(mo.ini, half); M['ini'] = sha(mo.ini); put(os.path.join(half, LIST), json.dumps(M, indent=1)); os.rename(half, at); say(f'  The lists of {len(profs)} profiles copied and checked\n  Backup: {at}'); return at, M
def untouched(mo, M, gone=False):
    """Is everything that was there before still byte for byte what it was? Our own profile too, bar the three lists the mod goes into."""
    bad = []; known = {s['source'] for s in M['saves']}
    for n, fs in M['profiles'].items():
        if n == PROFILE and gone: continue
        if n == PROFILE: fs = {f: x for f, x in fs.items() if f.lower() not in ('modlist.txt', 'plugins.txt', 'loadorder.txt')}
        p = os.path.join(mo.profiles, n)
        for f, x in fs.items():
            if not os.path.exists(os.path.join(p, f)) or sha(os.path.join(p, f)) != x: bad.append(f'{n}/{f}')
        bad += [f'{n}/{f} (new)' for f in files(p) if f not in M['profiles'][n] and f.split(os.sep)[0].lower() != 'saves']
        bad += [f'{n}/{os.path.relpath(os.path.join(q, f), p)} (new)' for q in saves_in(p) if os.path.realpath(q) not in known for f in files(q)]   # there was nothing in that folder yet
    for s in M['saves']:
        if os.path.basename(os.path.dirname(s['source'])) == PROFILE and gone: continue
        for f, x in s['files'].items():
            if not os.path.exists(os.path.join(s['source'], f)) or sha(os.path.join(s['source'], f)) != x: bad.append(f'save {f}')
        bad += [f'save {f} (new)' for f in files(s['source']) if f not in s['files']]
    if sha(mo.ini) != M['ini']: bad.append('ModOrganizer.ini')
    return bad
def mod_source():
    d = os.path.join(HERE, MOD)
    if os.path.isdir(d): return ('folder', d)
    z = os.path.join(HERE, MOD + '.zip')
    if os.path.exists(z):
        try: import lzma  # noqa: F401  (what the archive is packed with; a few home-made Pythons lack it)
        except ImportError: raise Stop(f'This Python can\'t open "{MOD}.zip", because it was built without lzma. Unpack it with any archive program into a folder called "{MOD}" next to this script, then run this again. Nothing was changed.')
        return ('zip', z)
    raise Stop(f'"{MOD}.zip" should be in the same folder as this script, and it isn\'t.')
def mine(d): return os.path.exists(os.path.join(d, MARK))
def version_in(d):
    p = ci(d, 'meta.ini') if os.path.isdir(d) else None; m = p and re.search(r'(?im)^version\s*=\s*([\d.]+)', open(p, encoding='utf-8', errors='replace').read()); return m[1] if m else None
def older(a, b): return [int(x) for x in a.split('.') if x] < [int(x) for x in b.split('.') if x]
def listed(p, name):  # already in that list, switched on or off: then its place is his business
    return bool(p) and any(l.lstrip('+-*').strip().lower() == name.lower() for l in read_list(p)[0])
def off_in(p, name):  # in that list, but switched off
    L = read_list(p)[0] if p else []; star = p and os.path.basename(p).lower() == 'plugins.txt' and any(l[:1] == '*' for l in L); return any(l.lstrip('+-*').strip().lower() == name.lower() and (l[:1] == '-' or star and l[:1] != '*') for l in L)
def by_hand(J, p, name):
    """Did a person switch it off? Mod Organizer itself puts every folder it doesn't know into its lists, switched off, so a line like that says nothing. It was a person only if one of our tools
    had switched it on there before, all the way ('on'), and in this same profile, not in one that has been made anew since. J: that tool's own list."""
    return off_in(p, name) and any(x.get('on') and x['line'].lstrip('+-*').strip().lower() == name.lower() and os.path.normcase(os.path.realpath(x['file'])) == os.path.normcase(os.path.realpath(p)) for x in (J or {}).get('lists', []))
def install(mo, D, now, whole=False):
    mod = os.path.join(mo.mods, MOD); prof = os.path.join(mo.profiles, PROFILE)
    for d in (mod, prof):
        if os.path.exists(d) and not mine(d): raise Stop(f'{d} already exists and this script didn\'t make it. Nothing was changed.')
    kind, src = mod_source(); tmp = mod + '.new'; ptmp = prof + '.new'; old = mod + '.old'
    if os.path.isdir(old) and mine(old):  # we were cut off in the middle, last time
        if os.path.isdir(mod): shutil.rmtree(old)
        else: os.rename(old, mod)
    elif os.path.exists(old): raise Stop(f'{old} is in the way.')
    _ls.clear()
    was = version_in(mod)
    if was and older(D['version'], was): raise Stop(f'Version {was} is already in, and this package is {D["version"]}. Going back would damage saves made since. Nothing was changed.')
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
        if whole: shutil.copyfile(os.path.join(tmp, SPARE, ESP), os.path.join(tmp, ESP))  # the same records and numbers, without the marks that say what can be seen from where
        open(os.path.join(tmp, 'meta.ini'), 'w', newline='').write('[General]\r\ngameName=SkyrimVR\r\nmodid=0\r\nversion=' + D['version'] + '\r\nnewestVersion=\r\ncategory=0\r\ninstallationFile=\r\nrepository=\r\ncomments=Added by tallowmound_setup.py. Only switched on in the profile Tallowmound.\r\n')
        fresh = not os.path.isdir(prof)
        if fresh:
            n = size(now) if now else 0; room_for(mo.profiles, n, 'a separate copy of your saves'); os.makedirs(ptmp); json.dump(dict(by='tallowmound_setup.py', what='profile', copied_from=mo.current), open(os.path.join(ptmp, MARK), 'w'))
            copy_checked(mo.prof, ptmp, skip=('saves',)); k = copy_checked(now, os.path.join(ptmp, 'saves')) if now else {}; os.makedirs(os.path.join(ptmp, 'saves'), exist_ok=True); set_local_saves(ci(ptmp, 'settings.ini') or os.path.join(ptmp, 'settings.ini'))
        else: ptmp_ = prof; k = None
        target = ptmp if fresh else prof; _ls.clear()
        lists = [ci(target, x) for x in ('modlist.txt', 'plugins.txt', 'loadorder.txt')]; kept = not fresh and listed(lists[0], MOD) and listed(lists[1], ESP) and (not lists[2] or listed(lists[2], ESP))
        if busy(mo): raise Stop('Mod Organizer or the game was opened while this was running. Nothing was installed. Close it and run this again.')
        if not kept: a = add_to_modlist(lists[0]); star = any(l.startswith('*') for l in read_list(lists[1])[0]); b = add_to_plugins(lists[1], star); add_to_plugins(lists[2], False)
        if busy(mo): raise Stop('Mod Organizer or the game was opened while this was running. Nothing was installed. Close it and run this again.')
        if os.path.isdir(mod): os.rename(mod, old)
        os.rename(tmp, mod)
        if fresh: os.rename(ptmp, prof)
        if os.path.isdir(old): shutil.rmtree(old)
        if fresh: start_over(mo)
    except BaseException:
        if os.path.isdir(old) and not os.path.isdir(mod): os.rename(old, mod)
        for d in (tmp, ptmp):
            if os.path.isdir(d) and mine(d): shutil.rmtree(d)
        raise
    _ls.clear(); return [f'The mod is in {mod}', *([f'It was version {was} and is now {D["version"]}'] if was and was != D['version'] else []), (f'New profile "{PROFILE}", a copy of "{mo.current}", with its own copies of {len(k)} save files' if fresh else f'The profile "{PROFILE}" was already there. Its saves and settings were left alone'), *(['Its place in the lists is what it was'] if kept else [f'The mod sits {a}', f'Its plugin loads {b}']), *(['The building is a new one, so saves made with the older version don\'t fit it. Start from a save that has never had this mod. The old ones are in the backup'] if was and older(was, '3.0') and was != D['version'] else [])]
def start_over(mo):
    "A new profile, copied from his usual one: what our tools had switched on in the last one isn't on in this one, and nobody switched it off."
    for n, f in MADE.items():
        q = ci(mo.mods, n, f)
        try: J = json.load(open(q, encoding='utf-8')) if q else {}
        except (OSError, ValueError): continue
        if [x.pop('on', None) for x in J.get('lists', []) if x.get('on')]: put(q, json.dumps(J, indent=1, ensure_ascii=False) + '\n')
def to_switch_on(mo):  # made for this PC and built into this version, but not in the profile's list yet: clothes without their shapes or colors, faces and bodies that nobody sees
    L, P = (ci(mo.profiles, PROFILE, x) for x in ('modlist.txt', 'plugins.txt')); out = []
    for (n, f), t in zip(MADE.items(), ('dye', 'shapes', 'faces', 'bodies')):
        q = ci(mo.mods, n, f)
        if not q or not L: continue
        try: J = json.load(open(q, encoding='utf-8'))
        except (OSError, ValueError): J = {}
        if J.get('files') == {}: continue   # chosen, but nothing made yet
        if t == 'faces' and (J.get('faces') or J.get('reach')): out.append('STILL TO DO before playing: python tools/faces.py make   (its small plugin still holds the records of the version before)')
        if by_hand(J, L, n): continue
        todo = lambda p, x: p and (not listed(p, x) or off_in(p, x) and not by_hand(J, p, x)); esp = ci(mo.mods, n, n + '.esp')
        if todo(L, n) or esp and todo(P, n + '.esp'): out.append(f'STILL TO DO before playing: python tools/{t}.py on')
    return out
def voices_too(mo):
    """Made on this PC by tools/voice.py, for the words of the version they were made with. Which lines have a voice stands in one file; without it every line is silent again and can be read, and nobody says
    an old sentence above a new one. The voices themselves stay, and "voice.py make" writes that file again."""
    d = os.path.join(mo.mods, VOICES)
    if not os.path.isdir(d) or not mine(d): return []
    p = ci(d, 'Scripts', 'TM_VoiceFiles.pex')
    if p: os.remove(p)
    return ['The voices are resting: they were made for the words of the version before. Every line can be read as always. To hear them again: python tools/voice.py make, which only makes what has changed']
def keep_copy(root):
    """MGO updates can delete added mods, so the package also lives next to the backups."""
    d = os.path.join(root, 'package'); kind, src = mod_source()
    if inside(HERE, d) or os.path.realpath(d) == os.path.realpath(HERE): return f'This package already sits in {d}, outside Mod Organizer'
    try: was = json.load(open(os.path.join(d, 'tallowmound-data.json')))['version']; new = json.load(open(os.path.join(HERE, 'tallowmound-data.json')))['version']
    except (OSError, ValueError, KeyError): was = new = None
    if was != new and not os.path.exists(f'{d}-{was}'): os.rename(d, f'{d}-{was}')  # the older version stays, for whoever needs it with an older save
    os.makedirs(d, exist_ok=True); w = [os.path.join(HERE, 'tallowmound_setup.py'), os.path.join(HERE, 'tallowmound-data.json')]
    if kind == 'zip': w.append(src)
    else:
        z = os.path.join(d, MOD + '.zip')
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as o: [o.write(os.path.join(src, f), f) for f in files(src)]
    for f in w: q = os.path.join(d, os.path.basename(f)); shutil.copy2(f, q + '.new'); os.replace(q + '.new', q)
    return f'A second copy of the package, outside Mod Organizer: {d}'
def second_copy(root):  # the mod is in by now: if this one thing fails (a full disk), the rest of the report still has to come
    try: return keep_copy(root)
    except (OSError, zipfile.BadZipFile) as e:
        for f in halves(os.path.join(root, 'package')): os.remove(f)
        return f'NO second copy of the package outside Mod Organizer: {e}. The mod itself is in. Keep the folder with this script'
def halves(d): return [e.path for e in os.scandir(d) if e.name.endswith('.new')] if os.path.isdir(d) else []
def came_from(mo):  # the profile ours was copied from
    try: return json.load(open(os.path.join(mo.profiles, PROFILE, MARK))).get('copied_from') or mo.current
    except (OSError, ValueError): return mo.current
def remove(mo, at):
    done = []; prof, mod, spoken = os.path.join(mo.profiles, PROFILE), os.path.join(mo.mods, MOD), os.path.join(mo.mods, VOICES)
    here = [d for d in (prof, mod, spoken) if os.path.isdir(d)]
    for d in here:
        if not mine(d): raise Stop(f'{d} wasn\'t made by this script, so it stays. Nothing was removed.')
    for d in here: shutil.rmtree(d); done.append(f'Removed {d}')
    for n, f in MADE.items():  # what tools/dye.py, shapes.py, faces.py, reach.py and bodies.py made on this PC, by their own lists
        d = os.path.join(mo.mods, n)
        if not os.path.isdir(d): continue
        if os.path.islink(d) or not os.path.exists(os.path.join(d, f)): done.append(f'{d} stays, because there is no list in it of what was made'); continue
        left = by_list(d, f); done.append(f'Removed what was made for this PC in {d}' + (f'. Changed by somebody since, so they stay: {", ".join(left)}' if left else ''))
    return done or ['There was nothing of ours to remove.']

def main(argv=None):
    with contextlib.ExitStack() as held: return _main(argv, held)
def _main(argv, held):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--mo2'); ap.add_argument('--profile'); ap.add_argument('--saves'); ap.add_argument('--backup', default=os.path.join(os.path.expanduser('~'), 'Tallowmound-backup')); ap.add_argument('--again', metavar='FOLDER'); ap.add_argument('--no-saves', action='store_true'); ap.add_argument('--scan', action='store_true'); ap.add_argument('--draw-everything', action='store_true'); ap.add_argument('--remove', action='store_true'); a = ap.parse_args(argv); _ls.clear(); detail = []; out = []
    try:
        if wsl() and not a.scan: raise Stop(NOT_HERE + ' Nothing was changed.')
        say('Looking for Mod Organizer...'); mo = MO2(find_mo2(a.mo2)); say(f'  {mo.root}\n  Current profile: {mo.current or "none"}')
        if not a.scan: held.enter_context(alone(mo))
        if a.profile: mo.use(a.profile); say(f'  Looking at the profile you named: {mo.current}')
        now, every = save_folders(mo, a.saves); say('Backing up your saves and profile lists first...')
        if not every:
            if not a.no_saves: raise Stop('No Skyrim VR saves were found, so there is nothing to back up. If you have some, point to them with --saves "/path/to/Saves". If you really have none yet, add --no-saves.')
            say('  No saves, as you said.')
        at, M = back_up(mo, every, os.path.abspath(a.backup), a.again and not a.remove and os.path.abspath(os.path.expanduser(a.again))); out.append(f'Backup: {at}' + (f' (only what has changed since the full one in {os.path.dirname(at)})' if os.path.basename(at).startswith(LATER) else ''))   # taking it out deletes a profile with saves in it, so that always makes a full one
        D = json.load(open(os.path.join(HERE, 'tallowmound-data.json'))); code = 0
        if a.remove:
            who = busy(mo)
            if who: raise Stop('Close this first, then run it again: ' + ', '.join(who) + '. The backup is done, nothing else was changed.')
            if mo.selected.lower() == PROFILE.lower(): raise Stop(f'Mod Organizer still has the profile "{PROFILE}" selected. Open it, choose "{came_from(mo)}", close it, then run this again. The backup is done, nothing else was changed.')
            bad = untouched(mo, M)   # what goes is gone for good, so it has to be in there exactly as it is now
            if bad: raise Stop('These changed while the backup was made: ' + ', '.join(bad[:10]) + '. Nothing was removed. Run it again.')
            out += remove(mo, at)
        elif not mo.prof: out.append('No Mod Organizer profiles were found, so nothing was installed. The package is ready to add by hand.'); code = 2
        else:
            say('Comparing with everything that is switched on. This can take a few minutes...'); bad, know = scan(mo, D, detail.append); out += know
            if bad: out += ['NOT INSTALLED, because:'] + [f'  {b}' for b in bad]; code = 2
            elif a.scan: who = [] if wsl() else busy(mo); out.append('Nothing clashes. This was only a look, so nothing was installed.' + (f' Open right now, and to be closed before installing: {", ".join(who)}.' if who else ''))
            else:
                who = busy(mo)
                if who: out.append('NOT INSTALLED YET. Close this first, then run the same command again: ' + ', '.join(who)); code = 3
                else: say('Installing into its own profile...'); out += install(mo, D, now, a.draw_everything) + voices_too(mo) + to_switch_on(mo); out += ['It draws everything, always. If nothing was missing before, run this again without --draw-everything: it is faster'] if a.draw_everything else []; out.append(second_copy(os.path.abspath(a.backup)))
        bad = untouched(mo, M, a.remove); out.append('Your current profile, its lists, your saves and Mod Organizer\'s settings are byte for byte what they were.' if not bad else 'WARNING, these changed while this ran: ' + ', '.join(bad[:10]))
        if code == 0 and not a.remove and not a.scan: out.append(f'To play: open Mod Organizer, choose the profile "{PROFILE}" at the top left, start the game as usual. To go back, choose "{came_from(mo)}".')
        try:
            open(os.path.join(at, 'setup-report.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
            if detail: open(os.path.join(at, 'scan-details (SPOILERS).txt'), 'w', encoding='utf-8').write('\n'.join(detail) + '\n')
        except OSError as e: out.append(f'This report could not be written to {at}: {e.strerror}')
    except Stop as e: say('\nSTOPPED: ' + str(e)); return 2
    except (OSError, zipfile.BadZipFile) as e: say(f'\nSTOPPED: {e}. Your saves, your own profiles and all other mods are as they were.' + (f' {out[0]}.' if out else '') + ' Put that right and run this again.'); return 2
    say('\n' + '\n'.join('- ' + o if not o.startswith('  ') else o for o in out)); return code
if __name__ == '__main__': sys.exit(main())
