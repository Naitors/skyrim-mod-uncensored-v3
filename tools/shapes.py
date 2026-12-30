"""Has BodySlide build the shapes of an outfit that came without them. For the gaming PC, for that PC only, and only when tools/wardrobe.py says "its shapes are not there".
NEVER TRIED WITH THE REAL BODYSLIDE, only with a pretend one (checks/gaming_pc.py). How it is called was read in its source: --groupbuild builds a group and closes again, --targetdir says where to.

  python tools/shapes.py plan           which shapes are missing, which projects would make them, and with which preset. Changes nothing
  python tools/shapes.py make           builds them, and puts what is whole and was missing into a mod folder of its own, "Tallowmound - local shapes"
  python tools/shapes.py on             after the install: one line in the mod list of the profile Tallowmound (a copy of the list goes to the backups first)
  python tools/shapes.py undo           takes it all back: the line and the folder

Options: --preset "NAME" (the body the outfits are built for; without it, the one BodySlide was last used with)   --use "PROJECT" (when several would make the same shape; as often as needed)
         --minutes 10 (after that it is stopped)   --wine PROGRAM   --mo2 FOLDER   --profile NAME   --backup FOLDER

BodySlide itself, the outfits and the presets are copied into the folder with the tools and used there; it is told that the game is an empty folder of ours. So it can't write into the game, into BodySlide's own
folder, or into any other mod, and a shape that is there already is never replaced. The shapes are other people's work: they stay on this PC."""
import argparse, collections, html, json, os, re, shutil, signal, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [ROOT + '/tools']; os.chdir(ROOT)
import dye as D, look as K, ownwine as OW, pc as PC, wardrobe as W
T = PC.T; NAME, LIST = PC.SHAPES, PC.SHAPELIST; GROUP = 'TallowmoundOnly'; EXES = 'bodyslide x64.exe', 'bodyslide.exe'; HOME = 'CalienteTools/BodySlide'; DATA = 'slidersets', 'shapedata', 'slidergroups'
OTHERS = re.compile(r'\b(ube|himbo|uunp|unp|bhunp|tbd|sam|sos|male|mens?|bodybuilder)\b'); HERS = re.compile(r'\b(3ba|3bbb|cbbe 3ba)\b')   # built for another kind of body; built for the one this mod list has
META = D.META.replace('tools/dye.py', 'tools/shapes.py').replace('pictures', 'shapes')


def everything(p):
    "BodySlide's folder as the program would see it under Mod Organizer: {name inside it, small letters: file}. The mod that wins, wins here."
    out = {}
    for n, h in reversed(p.homes):
        d = T.ci(h, *HOME.split('/'))
        for f in (T.files(d) if d else ()): out[f.replace(os.sep, '/').lower()] = os.path.join(d, f)
    return out
def text(q):
    b = open(q, 'rb').read()
    try: return b.decode('utf-8-sig')
    except UnicodeDecodeError: return b.decode('cp1252', 'replace')
def projects(A):
    """Every project: [dict(name, file, out: the shape it makes without its ending, both: thin and full, needs: folders under ShapeData)]. Looked for piece by piece and not read as proper XML, because not all of them are."""
    out = []
    for f, q in sorted(A.items()):
        if not re.fullmatch(r'slidersets/.*\.osp', f): continue
        for m in re.finditer(r'<SliderSet\b([^>]*)>(.*?)</SliderSet>', text(q), re.S | re.I):
            tag = lambda t: next((html.unescape(x[2]).strip() for x in [re.search(rf'<{t}\b([^>]*)>([^<]*)</{t}>', m[2], re.I)] if x), ''); n = re.search(r'\bname\s*=\s*(["\'])(.*?)\1', m[1], re.I | re.S); low = lambda s: re.sub(r'[\\/]+', '/', s).strip('/').lower(); o, e = low(tag('OutputPath')), low(tag('OutputFile'))
            need = {low(tag('DataFolder') or tag('SetFolder'))} | {low(x) for y in re.findall(r'\bDataFolder\s*=\s*"([^"]*)"', m[2], re.I) for x in html.unescape(y).split(';')}
            if n and o and e: out.append(dict(name=html.unescape(n[2]), file=f, out=f'{o}/{e}', both=not re.search(r'<OutputFile\b[^>]*GenWeights\s*=\s*"(false|0)"', m[2], re.I), needs=sorted(need - {''})))
    return out
def presets(A):
    "The names there are, and the one it was last used with."
    names = [html.unescape(n) for f, q in sorted(A.items()) if re.fullmatch(r'sliderpresets/.*\.xml', f) for n in re.findall(r'<Preset\b[^>]*?\bname\s*=\s*"([^"]*)"', text(q), re.I)]; m = re.search(r'<SelectedPreset>([^<]*)</SelectedPreset>', text(A['bodyslide.xml'])) if 'bodyslide.xml' in A else None
    return names, html.unescape(m[1]).strip() if m else ''
def missing(p):
    """{(who, outfit): {the shape without its ending}} for every outfit whose shapes are not all there; and the names of those whose pieces nobody has chosen yet. For them it is everything in the mod that
    a woman could wear, because look.py can only choose among clothes that have a shape."""
    P, true = W.house(); X = W.load(); out = {}; free = set()
    for who in P:
        races = [r for r in (W.race(p, f, true) for f in P[who]['faces']) if r]
        for w in X.get(who, []):
            if w.get('keep_own') or all(q['plugin'] in PC.BASE for q in w['pieces']): continue
            got = [W.look_up(p, q)[0] for q in w['pieces']]
            if not all(got): got = [a for a in W.hints(p, w) if not K.MENS.search(W.plain(a['name'])) and not K.PHYSICS.search(W.plain(a['name']))]; free.add((who, w['name']))
            m = {re.sub(r'(_[01])?\.nif$', '', x['hers'].lower().replace('\\', '/')) for a in got for r in races for x in p.fits(a, r) if not W.mesh(p, x['hers'])}
            if m: out[who, w['name']] = {q if q.startswith('meshes/') else 'meshes/' + q for q in m}
    return out, free
def plan(p, use=(), preset=None):
    "-> (what BodySlide's folder holds, outfits that can be done, which of them have no pieces chosen, the projects, the preset, or why not)"
    A = everything(p); M, free = missing(p); exe = next((e for e in EXES if e in A), None); no = lambda why: (A, {}, set(), {}, None, why)
    if not M: return no('No outfit is without its shapes. There is nothing to build.')
    for (who, w), m in M.items(): print(f'{who}, {w}: missing {", ".join(sorted(m))}' + ('   (nothing chosen yet, so all there is)' if (who, w) in free else ''))
    if not exe: return no('BodySlide is not in the mod list, so nothing can be built. They keep their own clothes.')
    by = collections.defaultdict(list); words = lambda q: re.sub(r'[^a-z0-9]+', ' ', f'{q["name"]} {q["file"]} {" ".join(q["needs"])}'.lower()); pick = {}; open_ = set()
    for q in projects(A): by[q['out']].append(q)
    for x in sorted(set().union(*M.values())):
        c = by.get(x, []); told = [q for q in c if q['name'] in use]; fit = [q for q in c if not OTHERS.search(words(q))]; fit = [q for q in fit if HERS.search(words(q))] or fit; c2 = told or fit
        if len({q['name'] for q in c2}) == 1: pick[x] = c2[0]; print(f'   {x}: "{c2[0]["name"]}"')
        else: open_.add(x); print(f'   {x}: ' + ('no project makes it: the outfit mod has no BodySlide files, or they are switched off' if not c else 'only for another kind of body: ' + ', '.join(f'"{q["name"]}"' for q in c) if not c2 else 'several would make it. Say which with --use: ' + ', '.join(f'"{n}"' for n in sorted({q['name'] for q in c2}))))
    todo = {k: m - open_ for k, m in M.items() if m - open_ and (k in free or not m & open_)}; names, last = presets(A); want = preset or last
    if not todo: return no('None of these outfits can be built as things are.')
    if want not in names: return A, todo, free, pick, None, (f'There is no preset called "{want}". ' if want else 'Nobody has chosen a preset in BodySlide yet. ') + 'It decides which body the clothes are cut for, so it has to be the one her body was built with. Say which with --preset: ' + (', '.join(f'"{n}"' for n in names[:40]) or 'there are none')
    print(f'   cut for the body "{want}"' + ('' if preset else ', the one BodySlide was last used with')); return A, todo, free, pick, want, ''


def lay_out(A, pick, preset, at):
    "Our own copy of BodySlide: the program, the presets, and of the outfits only what is needed. Told about one group and an empty game. -> (its folder, where the shapes go)"
    if os.path.lexists(at):
        if os.path.islink(at) or not T.mine(at): raise T.Stop(f'{at} is there, and this tool didn\'t make it. Nothing was changed.')
        shutil.rmtree(at)
    need = {f'shapedata/{d}/' for q in pick.values() for d in q['needs']}; sets = {q['file'] for q in pick.values()}
    F = {f: q for f, q in A.items() if f.split('/')[0] not in DATA or f in sets or any(f.startswith(d) for d in need)}; [F.pop(f, None) for f in ('config.xml', 'bodyslide.xml', 'buildselection.xml', 'log_bs.txt', 'log_os.txt')]
    os.makedirs(at); json.dump(dict(by='tools/shapes.py', what='BodySlide, copied'), open(os.path.join(at, T.MARK), 'w')); T.room_for(at, sum(os.path.getsize(q) for q in F.values()) * 2, 'a copy of BodySlide'); B, out = os.path.join(at, 'bodyslide'), os.path.join(at, 'out'); game = os.path.join(at, 'no game'); os.makedirs(out); os.makedirs(game)
    for f, q in F.items(): to = os.path.join(B, *f.split('/')); os.makedirs(os.path.dirname(to), exist_ok=True); shutil.copyfile(q, to)
    e = lambda s: html.escape(s, quote=True); end = lambda d: OW.path(d) + '\\'; w = lambda f, t: (os.makedirs(os.path.dirname(os.path.join(B, f)), exist_ok=True), open(os.path.join(B, f), 'w', encoding='utf-8').write(t))
    w('slidergroups/tallowmound.xml', f'<SliderGroups>\n <Group name="{GROUP}">\n' + ''.join(f'  <Member name="{e(n)}"/>\n' for n in sorted({q['name'] for q in pick.values()})) + ' </Group>\n</SliderGroups>\n')
    w('config.xml', f'<Config>\n <TargetGame>6</TargetGame>\n <WarnMissingGamePath>false</WarnMissingGamePath>\n <WarnBatchBuildOverride>false</WarnBatchBuildOverride>\n <BSATextureScan>false</BSATextureScan>\n <GameDataPath>{e(end(game))}</GameDataPath>\n <OutputDataPath>{e(end(out))}</OutputDataPath>\n <LogLevel>3</LogLevel>\n</Config>\n')
    w('bodyslide.xml', f'<BodySlideConfig>\n <SelectedPreset>{e(preset)}</SelectedPreset>\n</BodySlideConfig>\n'); return B, out
def run(B, out, exe, preset, tri, wine, minutes):
    "Starts it, waits, and stops it when it takes too long: then it is asking something in a window, and nobody is there to answer. -> what went wrong, or nothing"
    c = [os.path.join(B, exe), '--groupbuild', GROUP, '--targetdir', OW.path(out), '--preset', preset] + ['--trimorphs'] * tri; nt = os.name == 'nt'
    try: q = subprocess.Popen([*([] if nt else [wine]), *c], cwd=B, env=None if nt else OW.env(window=True), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **({} if nt else dict(start_new_session=True)))
    except OSError as e: return f'it does not start: {e}'
    try: q.wait(minutes * 60); return ''
    except subprocess.TimeoutExpired: return f'it was not done after {minutes:g} minutes and has been stopped. It may have been asking something in a window'
    finally:
        if q.poll() is None: q.kill() if nt else os.killpg(q.pid, signal.SIGKILL); q.wait()
        if not nt: OW.stop(wine)
def whole(b):
    try: S = PC.shapes(b); return bool(S) and all(len(q['V']) and len(q['F']) for q in S)
    except Exception: return False
def make(p, use, preset, minutes, wine):
    D.closed(p); d, was = D.folder(p, NAME, LIST); A, todo, free, pick, want, why = plan(p, use, preset)
    if why: print(why); return 1
    wine = OW.find(wine)
    if os.name != 'nt':
        if not wine: raise T.Stop('There is no Wine on this PC to run BodySlide with. They keep their own clothes. Nothing was changed.')
        if not (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')): raise T.Stop('BodySlide needs a desktop to open its window on, and this shell has none. Nothing was changed.')
        if not OW.ready(wine): raise T.Stop('Wine does not start on this PC. They keep their own clothes. Nothing was changed.')
    pick = {x: q for x, q in pick.items() if any(x in m for m in todo.values())}; at = os.path.join(OW.TOOLS, 'bodyslide'); B, out = lay_out(A, pick, want, at); tri = bool(p.find('meshes\\actors\\character\\character assets\\femalebody.tri')); print(f'BodySlide builds {len({q["name"] for q in pick.values()})} projects, at most {minutes:g} minutes. Its window opens and closes by itself')
    bad = run(B, out, next(e for e in EXES if e in A), want, tri, wine, minutes); T._ls.clear(); G = {f.replace(os.sep, '/').lower(): os.path.join(out, f) for f in T.files(out)}; files = {}; done = []; log = os.path.join(B, 'log_bs.txt'); log = next((q for q in (os.path.join(B, f) for f in os.listdir(B)) if q.lower() == log.lower()), None)
    if log: os.makedirs('build/pc', exist_ok=True); shutil.copyfile(log, 'build/pc/bodyslide.log')
    if not bad:
        for k, m in todo.items():
            F = {}; lost = []
            for x in sorted(m):
                n = [f'{x}_0.nif', f'{x}_1.nif'] if pick[x]['both'] else [f'{x}.nif']; b = {f: open(G[f], 'rb').read() for f in n if f in G}
                if len(b) < len(n) or not all(map(whole, b.values())): lost.append(x); continue
                if any(p.find(f.replace('/', '\\')) for f in n): lost.append(x + ' (half of it is there already, from another mod)'); continue
                F.update(b); F.update({f'{x}.tri': open(G[f'{x}.tri'], 'rb').read()} if f'{x}.tri' in G and not p.find(f'{x}.tri'.replace('/', '\\')) else {})
            if lost: print(f'!! {k[0]}, {k[1]}: not built, or not whole: {", ".join(lost)}')
            if not F or lost and k not in free: continue
            files.update(F); done.append(k)
    shutil.rmtree(at)
    if not files: print(f'!! Nothing was built{": " + bad if bad else ""}. ' + ('Its own log is in build/pc/bodyslide.log. ' if log else '') + 'They keep their own clothes, and nothing was put into Mod Organizer.'); return 1
    files['meta.ini'] = META.encode(); L = dict(_='What tools/shapes.py put here. It takes out these files and no others.', outfits=sorted(map(list, done)), preset=want, files={k: D.sha(b) for k, b in sorted(files.items())}, lists=(was or {}).get('lists', []))
    for k in files:
        q = D.place(d, k)
        if os.path.exists(q) and k not in (was or {}).get('files', {}): raise T.Stop(f'{q} is there, and this tool didn\'t make it. Nothing was changed.')
    T.room_for(p.mo.mods, sum(map(len, files.values())), 'the shapes'); D.closed(p); n = D.write(d, LIST, L, files, was); D.tidy(d); T._ls.clear()
    print(f'{n} files written, in {d}, for ' + ', '.join(f'{a} ({b})' for a, b in done) + '. Now: ' + ('python tools/look.py colours --write, then ' if set(done) & free else '') + 'python tools/wardrobe.py fix --write, then python tools/look.py fit. After the install: python tools/shapes.py on'); return 0 if len(done) == len(todo) else 1
def on(p, backup):
    D.closed(p); d, was = D.folder(p, NAME, LIST)
    if not was: raise T.Stop('Nothing has been built yet: "shapes.py make" first.')
    prof = T.ci(p.mo.profiles, T.PROFILE)
    if not prof or not T.mine(prof): raise T.Stop(f'There is no profile "{T.PROFILE}" yet. Install first, then run this again. Nothing was changed.')
    T._ls.clear(); f = T.ci(prof, 'modlist.txt'); here = lambda l: l[:1] in ('+', '-', '*') and l[1:].strip().lower() == T.MOD.lower()
    if D.left_off(was, f, NAME, 'Clothes that need these shapes would have none: python tools/shapes.py undo, then build and install again, if it is to stay off.'): return 1
    return D.enter(p, d, was, LIST, [(f, '+' + NAME, here)] if D.wants(was, f, NAME) else [], backup)
def undo(p):
    D.closed(p); d, was = D.folder(p, NAME, LIST)
    if not was: print('There is nothing of this tool\'s here.'); return 0
    X = W.load(); n = sum(W.shut(w) for who, name in was['outfits'] for w in X.get(who, []) if w['name'] == name); W.save(X)   # clothes without a shape must not be built in. This first and our own list last: cut off anywhere, "undo" goes on from there
    n = bool(was['outfits']); D.leave(was); left = T.by_list(d, LIST); T._ls.clear()
    print((f'Changed by somebody since, so they stay: {", ".join(left)}. ' if left else '') + 'Taken out: everything this made, and nothing else.' + (' Those who wore it are down for their own clothes again. If the mod is installed already, build and install it once more before playing: it still expects these shapes' if n else '')); return 1 if left else 0


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('what', choices=['plan', 'make', 'on', 'undo']); a.add_argument('--preset'); a.add_argument('--use', action='append', default=[]); a.add_argument('--minutes', type=float, default=10); a.add_argument('--wine'); a.add_argument('--mo2'); a.add_argument('--profile'); a.add_argument('--backup', default=os.path.join(os.path.expanduser('~'), 'Tallowmound-backup')); a = a.parse_args(argv)
    try:
        T._ls.clear(); p = PC.Pc(T.find_mo2(a.mo2), a.profile, shapes=False)
        if a.what != 'plan':
            with T.alone(p.mo): return on(p, a.backup) if a.what == 'on' else undo(p) if a.what == 'undo' else make(p, a.use, a.preset, a.minutes, a.wine)
        *_, why = plan(p, a.use, a.preset); print(why or 'Nothing was changed. Now: python tools/shapes.py make'); return 0
    except T.Stop as e: print('STOPPED:', e); return 2
if __name__ == '__main__': sys.exit(main())
