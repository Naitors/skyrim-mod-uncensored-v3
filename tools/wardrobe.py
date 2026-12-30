"""The clothes in data/wardrobe.json, against what is really installed: the residents' and those of the people who work for them.
For the gaming PC. Reads the game, writes only that file.

  python tools/wardrobe.py see                    what is installed: MGO, the outfit mods, RaceMenu, ESL support, and whether each outfit's plugin loads in Skyrim VR
  python tools/wardrobe.py find "witch" [--in X]  every piece of clothing with that in its name, its plugin or its mod
  python tools/wardrobe.py fix [--write]          look up every piece by name; with --write, correct the file
  python tools/wardrobe.py who                    a table: who will wear what, and who wears her own and why
  python tools/wardrobe.py own NAME "why" [--write]   somebody looked and it won't do: she keeps her own clothes. --outfit NAME for one of two, --undo to take it back
  python tools/wardrobe.py racemenu               whether the installed scripts have what the skin needs

Options: --mo2 FOLDER (the one with ModOrganizer.ini)   --profile NAME"""
import argparse, difflib, json, os, re, struct, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + '/tools')
import pc as PC
from safety import loads   # whether Skyrim VR can load a plugin: if not, what is in it isn't used
T = PC.T; FILE = ROOT + '/data/wardrobe.json'; HOUSE = ROOT + '/data/house.json'; HEADGEAR = {30, 31, 41, 42, 43}; VRESL = 106712
plain = lambda s: re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9]+', ' ', (s or '').lower().replace("'", '').replace('’', ''))).strip()


def house():
    "Everybody who lives or works there, in the order of data/house.json, however many there are, and the one face that isn't borrowed."
    H = json.load(open(HOUSE, encoding='utf-8')); return {**H['people'], **{n: p for n, p in H.get('staff', {}).items() if n[0] != '_'}}, H['true_face']
def dressed(P): return [n for n, p in P.items() if p['wear']]   # some wear nothing of ours, being no kind of person
def load(): return json.load(open(FILE, encoding='utf-8'))
def save(W):
    s = json.dumps(W, indent=1, ensure_ascii=False) + '\n'
    if s == open(FILE, encoding='utf-8').read(): return False
    tmp = FILE + '.new'; open(tmp, 'w', encoding='utf-8').write(s); os.replace(tmp, FILE); return True
def choose(who, outfit, pieces, dyed_from=None, confirmed=False):
    """Write down which pieces an outfit is made of: [dict(plugin, item, id)]. Used by look.py colours and by dye.py. It stays unconfirmed until
    'fix' has looked, and until then the game compares the names. -> whether that changed anything"""
    W = load(); w = next(o for o in W[who] if o['name'] == outfit); new = dict(w, pieces=[dict(plugin=q['plugin'], item=q['item'], id=q['id']) for q in pieces]); new.pop('dyed_from', None)
    if dyed_from: new['dyed_from'] = dyed_from
    if new['pieces'] == w['pieces'] and new.get('dyed_from') == w.get('dyed_from'): return False
    new['confirmed'] = confirmed; key = lambda o: [(q['plugin'], q['id'], q['item']) for q in o.get('dyed_from') or o['pieces']]
    if new.get('measured') and key(new) != key(w): new['measured'] = False; [new.pop(k, None) for k in ('unfit', 'misfit', 'seen', 'warn')]   # another piece, not the same one in another color: it has to be looked at again
    if new.get('keep_own'): shut(new)   # decided against: whatever its pieces are, it stays out
    if new == w: return False
    w.clear(); w.update(new); return save(W)
def own_dress(who, new):
    "Put another of the game's own dresses in the place of her first one, in data/house.json. Changes that one line and nothing else in it."
    s = open(HOUSE, encoding='utf-8').read(); H = json.loads(s); p = H['staff'][who]; old = p['wear'][0]
    if new == old: return False
    m = re.search(r'(?m)^\s*' + re.escape(json.dumps(who)) + r': \{"name".*$', s[s.index('"staff"'):]); at = s.index('"staff"') + m.start(); line = m[0]
    now = line.replace(f'"wear": [{json.dumps(old)}', f'"wear": [{json.dumps(new)}', 1).replace(json.dumps(p['or']), json.dumps([old] + [x for x in p['or'] if x != new]), 1); t = s[:at] + now + s[at + len(line):]
    p['wear'][0] = new; p['or'] = [old] + [x for x in p['or'] if x != new]; assert json.loads(t) == H, 'data/house.json is written differently from what this expects: change it by hand'
    tmp = HOUSE + '.new'; open(tmp, 'w', encoding='utf-8').write(t); os.replace(tmp, HOUSE); return True
def race(p, face, true):
    "The race behind one of our faces, looked up in the game itself."
    want = dict(Skyrim=true['race']) if face == 'true' else None
    if want: return next((k for k, (F, *_ ) in p.table('RACE').items() if PC.text(F, 'EDID') == true['race']), None)
    for k, (F, low, by, f) in p.table('NPC_').items():
        if PC.text(F, 'EDID') == face: return p.race_of(F, low)
def vanilla(p, edid): return next((p.armor(*f[:1], f[1]) for k, (F, low, by, f) in p.table('ARMO').items() if PC.text(F, 'EDID') == edid), None)
def show(a): return f"{a['plugin']}  {a['id']}  \"{a['name']}\"  covers {', '.join(PC.SLOTS.get(s, str(s)) for s in a['slots']) or 'nothing'}" + (f"  [{a['edid']}]" if a['edid'] else '')


# ---------------------------------------------------------------- which mod is which
def folders(p):
    "Every mod in his list: [(name, folder, switched on, its number on Nexus or 0)], read once."
    if not hasattr(p, '_folders'):
        out = []; on = {n.lower() for n, _ in p.on}
        for l in p.mo.modlist():
            d = T.ci(p.mo.mods, l[1:])
            if l[0] not in '+-' or not d or l.lower().endswith('_separator'): continue
            q = T.ci(d, 'meta.ini'); m = re.search(r'(?im)^modid\s*=\s*(\d+)', open(q, encoding='utf-8', errors='replace').read()) if q else None; out.append((l[1:], d, l[1:].lower() in on, int(m[1]) if m else 0))
        p._folders = out
    return p._folders
def known(): return {m['nexus']: m for m in load().get('_mods', [])}
def mod(p, number):
    """[(name, folder, switched on)] of the mod with this number: by the number Mod Organizer keeps, or, for one put in by hand without a number, by its name."""
    a = [(n, d, on) for n, d, on, k in folders(p) if k == number]; w = known().get(number)
    if a or not w: return a
    return [(n, d, on) for n, d, on, k in folders(p) if not k and re.search(w['look'], plain(n)) and not (w.get('not') and re.search(w['not'], plain(n)))]
def words(w): return [plain(x) for x in (w.get('look') or '').split('|') if plain(x)]
def numbers(w): return [n for n in [w.get('nexus')] + w.get('needs', []) if n]
def hints(p, w):
    "Every piece of clothing that could belong to this outfit: out of its mod, or with its word in the name, the plugin or the mod."
    dirs = {n.lower() for k in numbers(w) for n, _, on in mod(p, k) if on}; only = {q['plugin'].lower() for q in w.get('dyed_from', w['pieces']) if q['plugin']}; W_ = words(w); out = []
    for a in p.clothes():
        home = p.where[a['plugin'].lower()][1]
        if a['plugin'] in PC.BASE or a['plugin'].lower() == PC.LOCAL.lower() + '.esp' or (only and a['plugin'].lower() not in only): continue
        if home.lower() in dirs or any(x in t for x in W_ for t in map(plain, (a['name'], a['plugin'], home))): out.append(a)
    return out


# ---------------------------------------------------------------- does it load in Skyrim VR?
def support(p):
    """Skyrim VR ESL Support: dict(on, off: mods that have it but are switched off, version of the file). The game itself (1.4.15) knows neither light plugins nor headers
    newer than 1.70; that mod teaches it both."""
    r = p.find('SKSE\\Plugins\\skyrimvresl.dll', loose=True); off = [n for n, d, on, k in folders(p) if not on and (k == VRESL or T.ci(d, 'SKSE', 'Plugins', 'skyrimvresl.dll'))]; v = None
    if r:
        b = open(r[1], 'rb').read(); i = b.find(bytes.fromhex('bd04effe'))
        if 0 <= i <= len(b) - 16: ms, ls = struct.unpack_from('<II', b, i + 8); v = f'{ms >> 16}.{ms & 65535}.{ls >> 16}.{ls & 65535}'
    return dict(on=bool(r), off=off, version=v, mod=r[0] if r else None)
def own_ids(path, masters):
    "The numbers of the records a plugin adds itself. Changes to other plugins' records don't count."
    out = []
    with open(path, 'rb') as f: b = f.read()
    i = 24 + struct.unpack_from('<I', b, 4)[0]
    while i + 24 <= len(b):
        if b[i:i + 4] == b'GRUP': i += 24; continue
        z, _, fid = struct.unpack_from('<III', b, i + 4); i += 24 + z
        if fid >> 24 >= masters: out.append(fid & 0xFFFFFF)
    return out
def short(p, w):
    "Of an outfit that takes two mods: is only one of them there?"
    N = numbers(w); there = [n for n in N if any(on for *_, on in mod(p, n))]; K = known(); return [f'{n} {K[n]["name"] if n in K else ""}'.strip() for n in N if n not in there] if 0 < len(there) < len(N) else []


def see(p):
    print(f'Mod Organizer: {p.mo.root}\nProfile: {p.mo.current}\nGame files: {p.mo.data}'); ver = set()
    for d in {p.mo.root, os.path.dirname(p.mo.root), p.mo.prof, p.mo.profiles}:
        for k, q in T.ls(d).items():
            if 'mgo' in k or 'mad god' in k: ver.add(k)
    names = [l[1:] for l in p.mo.modlist()] + [p.mo.current]; ver |= {n for n in names if re.search(r"mgo|mad god", n, re.I)}
    print('Mentions of MGO and its version (3.8.8.1 is what the plan was made for):'); [print('  ', v) for v in sorted(ver)[:20]] or print('   none found: look at the Wabbajack or Jackify record, or the readme next to it')
    H = [(m, T.head(p.where[m.lower()][0]) or {}) for m in p.active]; e = support(p); newer = [m for m, h in H if h.get('version', 0) > 1.70]
    print('Light plugins:', sum(bool(h.get('light')) for _, h in H), '| with header 1.71:', len(newer), '| Skyrim VR ESL Support:', f'yes, version {e["version"] or "unknown"}, from "{e["mod"]}"' if e['on'] else f'NO, it is there but switched off: {e["off"]}' if e['off'] else 'NO: light plugins and header 1.71 do not load properly without it')
    W = load(); P, _ = house(); want = {}; safe = {}
    for who in P:
        for w in W.get(who, []):
            for q in w.get('dyed_from', []) + w['pieces']:
                if q['plugin'] and q['plugin'] not in PC.BASE: want.setdefault(q['plugin'], []).append(who)
    def line(m):
        r = safe.setdefault(m, loads(p, m)); print(f'      {m}: ' + (f'{"switched on, " if m.lower() in {x.lower() for x in p.active} else "not switched on in plugins.txt, "}' if r['found'] else '') + f'{r["text"]}\n         -> {r["why"]}')
    print('Outfit plugins named in data/wardrobe.json:'); [line(m) for m in sorted(want)]
    print('Outfit mods, by their number on Nexus:'); use = {}
    for who in P:
        for w in W.get(who, []): [use.setdefault(n, []).append(who) for n in numbers(w) + [n for n in [w.get('build')] if n]]
    for n, k in known().items():
        M = mod(p, n); on = [x for x, _, y in M if y]; off = [x for x, _, y in M if not y]; print(f'   {n} {k["name"]}' + (f' ({len(use[n])} wear it)' if n in use else ' (nobody wears it)') + ': ' + (f'switched on, "{on[0]}"' if on else f'there, but switched off: {off}. Leave it off' if off else 'not there') + (f'. {k["note"]}' if k.get('note') else ''))
        plug = sorted({os.path.basename(q) for x, d, y in M if y for f, q in T.ls(d).items() if f.endswith(('.esp', '.esm', '.esl'))}); [line(m) for m in plug if m not in want]
        for w in {o['name']: o for who in use.get(n, []) for o in W[who] if n in numbers(o)}.values():
            if on and short(p, w): print(f'         -> needs {", ".join(short(p, w))} as well: only half of "{w["name"]}" is there')
    for w, r in (('Wild Witch', r'wild.?witch'), ('Mage Clothing Expansion', r'mage.?cloth'), ('a vampire replacer', r'vampire.*(armou?r|cloth|outfit)')):
        hit = [n for n, _ in p.on if re.search(r, n, re.I)]; plug = [f'{q} ("{p.where[q.lower()][1]}")' for q in p.active if re.search(r, q, re.I) or p.where[q.lower()][1] in hit]; print(f'{w}: mods {hit or "none by that name"}; plugins {plug or "none"}')
    print('SkyPatcher:', 'yes' if p.find('SKSE\\Plugins\\SkyPatcher.dll', loose=True) else 'no', '(not used, see PC-FINISH.md)'); return safe


def find(p, words, only=None):
    n = 0; w = plain(words)
    for a in p.clothes(only):
        home = p.where[a['plugin'].lower()][1]
        if w in plain(a['name']) or w in plain(a['edid']) or w in plain(a['plugin']) or w in plain(home): print(show(a)); n += 1
    print(n, 'found'); return n


def look_up(p, piece):
    """-> (what it is, or None; why; others it might be)"""
    if piece['plugin'] in PC.BASE:
        a = vanilla(p, piece['item']); return a, 'in the base game' if a else 'not in the base game', []
    if not piece['item']: return None, 'nobody has picked one yet', []
    if not piece['plugin']: return None, 'the plugin is not known yet', []
    name = plain(piece['item']); number = piece['id'] or piece.get('was'); here = [a for a in p.clothes(piece['plugin'])]
    if not here:
        other = [a for a in p.clothes() if plain(a['name']) == name and a['plugin'] not in PC.BASE]; return None, 'its plugin is not switched on, or has no clothing in it', other
    now = [a for a in here if a['id'] == number and plain(a['name']) == name]
    if now: return now[0], 'just as written', []
    same = [a for a in here if plain(a['name']) == name]
    if len(same) == 1: return same[0], f"found by name: {same[0]['id']}, not {number}", []
    if same: return None, f'{len(same)} pieces have that name', same
    near = difflib.get_close_matches(name, [plain(a['name']) for a in here], 6, .5); return None, 'nothing of that name: it may have been renamed', [a for a in here if plain(a['name']) in near or a['id'] == number]


def shut(w):
    """An outfit that must not be worn: no longer confirmed, and without its numbers, so that the next build leaves it out and she wears her own. The names stay,
    and what the numbers were: as soon as it is safe, 'fix' finds it again."""
    new = dict(w, confirmed=False, pieces=[q if q['plugin'] in PC.BASE or not q['id'] else dict(q, id=None, was=q['id']) for q in w['pieces']])
    if new == w: return 0
    w.update(new); return 1
def own(name, why, outfit=None, undo=False, write=False):
    "What no program can see: it fits badly, or doesn't suit her. The outfit stays in the file with the reason, and out of the build. -> how many"
    W = load(); n = 0; who = next((k for k in W if k[0] != '_' and k.lower() == (name or '').lower()), None)
    if not who: print(f'nobody in data/wardrobe.json is called {name!r}'); return 0
    if not why and not undo: print('say why, in quotes: it goes into the report'); return 0
    for w in W[who]:
        if outfit and plain(outfit) not in plain(w['name']): continue
        if all(q['plugin'] in PC.BASE for q in w['pieces']): continue   # out of the game itself, and she puts those on only when asked
        if undo: n += bool(w.pop('keep_own', None)); continue
        if w.get('keep_own') != why: w['keep_own'] = why; n += 1
        n += shut(w)
    print(f'{who}: ' + ('nothing to change' if not n else 'as before. Now: python tools/wardrobe.py fix --write' if undo else f'she keeps her own: {why}') + ('' if write or not n else '. Nothing written. Add --write to do it'))
    if n and write: save(W)
    return n
def absent(p, w, plug, here):
    "In a few words, why an outfit isn't whole. plug: its plugins, as far as they are known; here: pieces that aren't in a plugin that is there."
    R = [loads(p, m) for m in plug]; M = [on for n in numbers(w) for *_, on in mod(p, n)]
    if not any(r['found'] for r in R): return 'the mod is there, but switched off' if any('switched on' in r['why'] for r in R) or (M and not any(M)) else 'nothing in the mod was recognized as hers' if any(M) else 'the mod is not there'
    if any(not q['plugin'] or not q['item'] for q in w['pieces']): return 'nobody has chosen the pieces yet'
    return 'an item has another name now: ' + ', '.join(q['item'] for q in here) if here else 'its plugin is switched off'
def fix(p, write=False, fate=None):
    """Correct the file by item name. Never guesses: where there is a choice it says what there is and leaves the line alone. fate: a dictionary to be
    filled with {who: [(outfit, whether she can wear it, why not)]}."""
    W = load(); P, true = house(); left = []; changed = 0; fate = {} if fate is None else fate; d = T.ci(p.mo.mods, PC.FACES); without = PC.Pc(p.mo.root, p.mo.current, faces=False) if d and T.ci(d, PC.FACELIST) else None
    for who in W:
        if who[0] != '_' and who not in P: print(f'\n!! nobody in data/house.json is called {who}'); left.append(f'{who}: nobody of that name')
    for who in P:
        fits = W.get(who, []); mine = fate.setdefault(who, [])
        if not P[who]['wear'] and not fits: continue
        races = [race(p, f, true) for f in P[who]['faces']]; print(f'\n{who}: faces are ' + ', '.join(p.race_name(r) if r else 'unknown' for r in races)); own = [vanilla(p, x) for x in P[who]['wear']]
        for r, f in zip(races, P[who]['faces']):
            for x, a in zip(P[who]['wear'], own):
                if r and a and not p.fits(a, r): print(f'   !! her own {x} has no shape for {p.race_name(r)} ({f})'); left.append(f'{who}: {x} on {f}')
        for w in fits:
            got = []; print(f' - {w["name"]}'); no = lambda why, tell: (left.append(f'{who}: {w["name"]}' + tell), mine.append((w['name'], False, why)))
            if w.get('keep_own'): print(f'     decided: she keeps her own ({w["keep_own"]})'); changed += shut(w); mine.append((w['name'], False, w['keep_own'])); continue
            for q in w['pieces']:
                a, why, other = look_up(p, q); print(f'     {q["item"] or "?"}: {why}' + (f'  ->  {show(a)}' if a else '')); [print('         maybe', show(o)) for o in other[:12]]; got.append(a)
                if a and set(a['slots']) & HEADGEAR and P[who]['head']: print(f'         !! it covers {[PC.SLOTS[s] for s in set(a["slots"]) & HEADGEAR]}: her own piece sits there ({", ".join(P[who]["head"])}). Fine if it is meant to be a hat, otherwise leave it out')
            plug = {q['plugin'] for q in w['pieces'] if q['plugin']}
            if w.get('look') and not all(got):
                hint = hints(p, w); print(f'     to choose from ("{w["look"]}"):' if hint else f'     nothing with "{w["look"]}" in its name, its plugin or its mod'); [print('        ', show(a)) for a in hint[:40]]; plug = plug or {a['plugin'] for a in hint}
            bad = [f'{m} {r["why"]}' for m in sorted(plug) for r in [loads(p, m)] if r['found'] and not r['ok'] and not r.get('off')]; half = short(p, w) if plug else []
            if half: bad.append(f'needs {", ".join(half)} as well: only half of it is there')
            if bad: print('     !! NOT SAFE, so it stays out and she wears her own: ' + '; '.join(bad)); changed += shut(w); no('; '.join(bad), ', not safe to load'); continue
            if not all(got):
                here = [q for q, a in zip(w['pieces'], got) if not a and q['plugin'] and list(p.clothes(q['plugin']))]
                if here and w['confirmed']: changed += shut(w)   # it was found once and is something else now
                no(absent(p, w, plug, here), ''); continue
            src = [look_up(p, q)[0] for q in w.get('dyed_from', [])]   # a dyed copy took over who may wear it. If tools/reach.py had let one more face in, that only counts for as long as it still does
            can = [i for i, r in enumerate(races) if r and all(p.fits(a, r) for a in got + [a for a in src if a])]; gone = sorted({x['hers'] for a in got for i in can for x in p.fits(a, races[i]) if not mesh(p, x['hers'])})
            if gone: print(f'     !! its shapes are not there: {gone}. If the mod comes with BodySlide files, it has to be built first: PC-FINISH.md, "Shapes"'); changed += shut(w); no('its shapes are not there: not built in BodySlide', ', shapes missing'); continue
            if not can: print('     !! none of her faces can wear it'); changed += shut(w); no('it has no shape for her', ', no face can wear it'); continue
            blank = sorted({t for a, q in zip(got, w['pieces']) if q['plugin'] not in PC.BASE for x in p.fits(a, races[can[0]]) for t in pictures(p, x) if t and not p.find(t)})
            if blank: print(f'     !! its pictures are not there, so it would be purple: {blank[:6]}'); changed += shut(w); no('its pictures are not there' + (f' (is {known()[w["needs"][0]]["name"]} in?)' if w.get('needs') and w['needs'][0] in known() else ''), ', pictures missing'); continue
            if can != w['faces']: print(f'     faces that can wear it: {can} (the file says {w["faces"]})')
            if 32 not in got[0]['slots'] and any(32 in a['slots'] for a in got): print('     !! put the dress itself first in this outfit: what comes first is put on first')
            cover = {s for a in got for s in a['slots']}; keep = [x for x, a in zip(P[who]['wear'], own) if a and not cover & set(a['slots'])]; print(f'     together they cover {[PC.SLOTS.get(s, s) for s in sorted(cover)]}; of her own she keeps {keep or "nothing"}')
            by_itself = lambda a, i: not without or (lambda b: bool(b and without.fits(b, races[i])))(without.armor(a['plugin'], int(a['id'], 16))); reached = [i for i in can if not all(by_itself(a, i) for a in got + [a for a in src if a])]   # what only tools/reach.py lets her wear hangs on the local plugin
            lent = lambda q, a: dict({k: v for k, v in q.items() if k != 'lent'}, **(dict(lent=[i for i in reached if not by_itself(a, i)]) if reached else {}))   # and piece by piece: a dyed copy of one has its own list of who may wear it
            new = dict({k: v for k, v in w.items() if k != 'reached'}, confirmed=True, faces=can, **(dict(reached=reached) if reached else {}), pieces=[lent(q if q['plugin'] in PC.BASE else dict({k: v for k, v in q.items() if k != 'was'}, plugin=a['plugin'], item=a['name'], id=a['id']), a) for q, a in zip(w['pieces'], got)]); mine.append((w['name'], True, ''))
            if 'measured' in w:   # tools/look.py fit measured these pieces on these faces. Other pieces, or a face it has not seen: it has to look again
                key = lambda o: [(q['plugin'], q.get('id') or q.get('was'), q['item']) for q in o.get('dyed_from') or o['pieces']]; same = key(w) == key(new); seen = {i for i in {*w['faces'], *w.get('unfit', [])} if w.get('seen', {}).get(str(i), P[who]['faces'][i]) == P[who]['faces'][i]}; good = [i for i in can if i not in w.get('unfit', [])]
                if w['measured'] and same and set(can) <= seen and good: new['faces'] = good
                else:
                    new['measured'] = False; [new.pop(k, None) for k in ('unfit', 'seen', 'warn')]; same or new.pop('misfit', None)
                    if w['measured']: print('     !! it has to be measured again: python tools/look.py fit --write. Until then it stays out of the build')
            if new != w: w.clear(); w.update(new); changed += 1
    print(f'\n{changed} outfits to correct or confirm. ' + (f'Still open: {left}' if left else 'Nothing left open.'))
    if write and changed: save(W); print('Written to', FILE)
    elif changed: print('Nothing written. Add --write to do it.')
    return left, changed
def pictures(p, x):
    "The colour picture of every shape of a piece that isn't her own skin."
    m = mesh(p, x['hers']); return [q['tex'][0] for q in p.repaint(PC.shapes(p.read(m)), x) if q['tex'] and q['tex'][0] and q['kind'] != 5 and not q['hidden']] if m else []
def who(p):
    "For the report: who will wear what, as things are now, and which face is which."
    import contextlib, io
    fate = {}; W = load(); P, true = house(); not_yet = 'nobody has looked at it yet: python tools/look.py fit --write'
    with contextlib.redirect_stdout(io.StringIO()): fix(p, False, fate)
    print('| Who | First choice | Wears | Why |\n|---|---|---|---|'); n = own = 0; wears = {}; M = json.load(open(HOUSE, encoding='utf-8')).get('staff', {})
    for k in P:
        wish = [w['name'] for w in W.get(k, []) if w['wish']]; F = {name: (ok, why) for name, ok, why in fate[k]}; seen = {w['name']: w for w in W.get(k, [])}; F = {a: (False, seen[a].get('misfit') or not_yet) if ok and not seen[a].get('measured', True) else (ok, why) for a, (ok, why) in F.items()}   # what isn't measured is not in the build
        on = next((w for w in wish if F.get(w, (0,))[0]), None); n += 1
        if not P[k]['wear'] and not W.get(k): print(f'| {k} | none | nothing: no clothes | not a creature that wears any |'); n -= 1; continue
        wears[k] = on; f = M.get(k, {}).get('of') if isinstance(M.get(k), dict) else None; behind = on and f and not wears.get(f) and any(w['wish'] for w in W.get(f, []))
        if behind: F[on] = (False, f'fits, but {f} wears her own just now, and nobody is dressed finer than her mistress'); on = None
        own += not on; why = '; '.join(f'{w}: {F[w][1]}' for w in wish if w in F and not F[w][0]); print(f'| {k} | {wish[0] if wish else "her own"} | {on or "HER OWN"}{f", from stage {seen[on]['from']} of the castle on" if on and seen[on].get('from') else ""} | {why or ("as planned" if on or not wish else "")} |')
    print(f'\n{n - own} in clothes from other mods, {own} in their own.\n'); warnings(p, W, P, fate); which(p, W, P, true, wears); return fate
def made_here(p):
    "The faces made on this PC, as their own list has them."
    d = T.ci(p.mo.mods, PC.FACES); q = d and T.ci(d, PC.FACELIST)
    try: return json.load(open(q, encoding='utf-8')).get('faces', []) if q else []
    except (OSError, ValueError): return []
def warnings(p, W, P, fate):
    "What he should look at in the headset, in words he can be shown: by number, without a name, and nobody goes without her clothes for it."
    H = json.load(open(HOUSE, encoding='utf-8')); eight = list(H['people']); made = made_here(p); L = []
    for k in P:
        of = H.get('staff', {}).get(k); of = of.get('of') if isinstance(of, dict) else None; name = f'Resident {eight.index(k) + 1}' if k in eight else f'A helper of resident {eight.index(of) + 1}' if of in eight else 'A helper'
        slots = sorted(x['slot'] for x in made if x['who'] == k); all_ = [str(i) for i in slots + list(range(len(P[k]['faces'])))]; ok = {n for n, o, _ in fate.get(k, []) if o}
        for i, w in enumerate(W.get(k, [])):
            if not w.get('warn') or w['name'] not in ok or not w.get('measured', True): continue
            say = {}
            for f, t in w['warn'].items():
                if f in all_ and (int(f) in w['faces'] if int(f) < 3 else int(f) - 3 in w.get('made', ())): say.setdefault(t, []).append(all_.index(f) + 1)
            can = len(w['faces']) + len(w.get('made', ())); L += [f'{name}, her {("first", "second", "third")[i] if i < 3 else f"{i + 1}th"} outfit' + ('' if len(fs) == can or k not in eight else f', face {" and ".join(map(str, sorted(fs)))}') + f': {t}' for t, fs in say.items()]
    print('Worth a look in the headset. All of it is worn all the same, and with "Another outfit, please" she has her own clothes on again:\n' + '\n'.join('- ' + x for x in L) + '\n' if L else 'No warnings about how anything fits.\n'); return L
def which(p, W, P, true, wears):
    "The game says \"Face 2 of 5.\" when he asks for another one, and counts those made on this PC first. The files count from 0, the borrowed ones first. This puts the two side by side."
    made = made_here(p); n = made and 'Those made here count only while the plugin with the faces is switched on: python tools/faces.py check.\n'; print(f'Which face is which. In the game: "Another face, please", next to her.\n{n or ""}\n| Who | The game says | Number in our files | What it is | With it she wears |\n|---|---|---|---|---|')
    for k in json.load(open(HOUSE, encoding='utf-8'))['people']:
        M = sorted((x['slot'], x['file']) for x in made if x['who'] == k); all_ = [(i, f'made here, out of "{f}"') for i, f in M] + [(i, f'borrowed, {f}' if f != 'true' else f'her own kind, {true["race"]}') for i, f in enumerate(P[k]['faces'])]; w = next((w for w in W.get(k, []) if w['name'] == wears.get(k)), None)
        for j, (i, what) in enumerate(all_): print(f'| {k} | Face {j + 1} of {len(all_)} | {i} | {what} | {w["name"] if w and (i in w["faces"] if i < 3 else i - 3 in w.get("made", ())) else "HER OWN"} |')
def mesh(p, m):
    m = m.lower().replace('/', '\\'); m = m if m.startswith('meshes\\') else 'meshes\\' + m
    return next((q for q in (m, re.sub(r'_[01]\.nif$', '_1.nif', m), re.sub(r'_[01]\.nif$', '_0.nif', m)) if p.find(q)), None)


# what src/papyrus/TM_Skin.psc calls, written the way a script file declares it
NEED = {'GetNumBodyOverlays': ('int', []), 'GetNumHandOverlays': ('int', []), 'GetNumFeetOverlays': ('int', []), 'HasOverlays': ('bool', ['objectreference']), 'AddOverlays': ('', ['objectreference']),
        'AddNodeOverrideString': ('', ['objectreference', 'bool', 'string', 'int', 'int', 'string', 'bool']), 'AddNodeOverrideInt': ('', ['objectreference', 'bool', 'string', 'int', 'int', 'int', 'bool']), 'AddNodeOverrideFloat': ('', ['objectreference', 'bool', 'string', 'int', 'int', 'float', 'bool']),
        'RemoveNodeOverride': ('', ['objectreference', 'bool', 'string', 'int', 'int'])}
def declared(src):
    out = {}
    for m in re.finditer(r'(?im)^[ \t]*(?:(\w+(?:\[\])?)[ \t]+)?function[ \t]+(\w+)[ \t]*\(([^)]*)\)[^\n]*', src): out[m[2].lower()] = ((m[1] or '').lower(), [a.split()[0].lower() for a in m[3].split(',') if a.strip()], 'global' in m[0].lower() and 'native' in m[0].lower())
    return out
def pex(b):
    """The functions in a compiled script: {name: (returns, [types], native and global)}."""
    if b[:4] != bytes.fromhex('FA57C0DE'): raise ValueError('not a compiled Skyrim script')
    o = 4
    def u(f): nonlocal o; v = struct.unpack_from('>' + f, b, o)[0]; o += struct.calcsize('>' + f); return v
    def s(): nonlocal o; n = u('H'); v = b[o:o + n].decode('cp1252', 'replace'); o += n; return v
    u('B'); u('B'); u('H'); u('Q'); s(); s(); s(); S = [s() for _ in range(u('H'))]; st = lambda: S[u('H')]
    if u('B'):
        u('Q')
        for _ in range(u('H')): st(); st(); st(); u('B'); [u('H') for _ in range(u('H'))]
    for _ in range(u('H')): st(); u('B')
    def value():
        t = u('B')
        if t in (1, 2): st()
        elif t in (3, 4): u('I')
        elif t == 5: u('B')
    def function():
        r = st(); st(); u('I'); fl = u('B'); par = [(st(), st()) for _ in range(u('H'))]; [(st(), st()) for _ in range(u('H'))]
        for _ in range(u('H')):
            op = u('B')
            for _ in range(ARGS[op]): value()
            if op in (23, 24, 25):
                n = struct.unpack_from('>i', b, o + 1)[0]; value(); [value() for _ in range(n)]
        return r, [t for _, t in par], fl & 3 == 3
    out = {}
    for _ in range(u('H')):
        st(); u('I'); st(); st(); u('I'); st()
        for _ in range(u('H')): st(); st(); u('I'); value()
        for _ in range(u('H')):
            st(); st(); st(); u('I'); fl = u('B')
            if fl & 4: st()
            else: [function() for k in (1, 2) if fl & k]
        for _ in range(u('H')):
            st()
            for _ in range(u('H')): n = st(); r, a, g = function(); out[n.lower()] = ('' if r.lower() == 'none' else r.lower(), [x.lower() for x in a], g)
    if o != len(b): raise ValueError('read wrong')
    return out
ARGS = [0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 1, 2, 2, 3, 2, 3, 1, 3, 3, 3, 2, 2, 3, 3, 4, 4]
def racemenu(p):
    """Does the RaceMenu that is really installed declare what our script calls, with the same arguments?"""
    r = next((q for q in ('SKSE\\Plugins\\skeevr.dll', 'SKSE\\Plugins\\skee64.dll') if p.find(q, loose=True)), None); b = p.read('scripts\\nioverride.pex'); s = None if b else p.read('scripts\\source\\nioverride.psc') or p.read('source\\scripts\\nioverride.psc'); print('RaceMenu plugin:', r or 'not found', '| scripts:', (p.find('scripts\\nioverride.pex') or ['no'])[0])
    if not r or not (b or s): print('NO: leave both switches off in data/house.json ("skin").'); return False
    have = pex(b) if b else declared(s.decode('cp1252')); bad = []
    for f, (ret, args) in NEED.items():
        g = have.get(f.lower())
        if not g: bad.append(f'{f}: not there')
        elif g[1] != args or g[0] != ret: bad.append(f'{f}: takes {g[1]} and gives {g[0] or "nothing"}; ours expects {args} and {ret or "nothing"}')
        elif not g[2]: bad.append(f'{f}: there, but not a native global function')
    ini = p.read('SKSE\\Plugins\\skeevr.ini') or p.read('SKSE\\Plugins\\skee64.ini') or p.read('SKSE\\Plugins\\nioverride.ini')
    if ini:
        t = ini.decode('utf-8', 'replace'); sec = ''; got = {}
        for l in t.splitlines():
            l = l.split(';')[0].strip()
            if l.startswith('['): sec = l.strip('[]').lower()
            elif '=' in l: k, v = l.split('=', 1); got[f'{sec}/{k.strip().lower()}'] = v.strip()
        print('Overlays: ' + ', '.join(f'{k} = {v}' for k, v in got.items() if 'overlay' in k))
        if got.get('features/benableoverlays') == '0': bad.append('overlays are switched off in its settings')
        for part in ('body', 'hands'):
            if got.get(f'overlays/{part}/inumoverlays') == '0': bad.append(f'no overlays allowed on the {part}')
    [print('  !!', x) for x in bad]; print('NO: leave both switches off.' if bad else 'YES: everything TM_Skin calls is there. The switches are in data/house.json, "skin".'); return not bad


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('what', choices=['see', 'find', 'fix', 'who', 'own', 'racemenu']); a.add_argument('words', nargs='*', default=[]); a.add_argument('--outfit'); a.add_argument('--undo', action='store_true'); a.add_argument('--in', dest='only'); a.add_argument('--write', action='store_true'); a.add_argument('--mo2'); a.add_argument('--profile'); a = a.parse_intermixed_args(argv)
    if a.what == 'own': return 0 if own(a.words[0] if a.words else '', ' '.join(a.words[1:]), a.outfit, a.undo, a.write) else 1
    try: p = PC.Pc(T.find_mo2(a.mo2), a.profile)
    except T.Stop as e: print(e); return 1
    if a.what == 'see': see(p)
    elif a.what == 'find': find(p, ' '.join(a.words), a.only)
    elif a.what == 'fix': fix(p, a.write)
    elif a.what == 'who': who(p)
    else: return 0 if racemenu(p) else 2
    return 0
if __name__ == '__main__': sys.modules.setdefault('wardrobe', sys.modules['__main__']); sys.exit(main())
