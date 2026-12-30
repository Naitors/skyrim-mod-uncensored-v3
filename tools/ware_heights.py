"""How far above its foot each of the game's own cups, plates and jugs has its origin: read out of the installed game, for the laid tables.
    ware_heights.py            says what it finds
    ware_heights.py --write    changes data/tableware.json, and nothing else
Only reads the game."""
import argparse, json, os, sys
import pc as PC, wardrobe as W
FILE = PC.ROOT + '/data/tableware.json'
def foot(data):
    "The lowest point of what can be seen, below the origin: this much higher it has to be put to stand on a table."
    V = [s['V'] for s in PC.shapes(data) if len(s['V'])]; return -float(min(v[:, 2].min() for v in V)) if V else None
def measure(p):
    want = json.load(open(FILE))['foot']; out = {}; why = {}
    names = {PC.text(F, 'EDID'): F for F, *_ in p.table('MISC').values() if 'EDID' in F}
    for n in want:
        F = names.get(n); m = PC.text(F, 'MODL') if F and 'MODL' in F else None; at = W.mesh(p, m) if m else None
        if not at: why[n] = 'no such thing in this game' if not F else f'no mesh at {m}'; continue
        try: f = foot(p.read(at))
        except Exception as e: why[n] = f'{at}: {e}'; continue
        if f is None or not -2 < f < 60: why[n] = f'{at}: a foot at {f} is not believable'
        else: out[n] = round(f, 2)
    return out, why
def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('--write', action='store_true'); a.add_argument('--mo2'); a.add_argument('--profile'); a = a.parse_args(argv)
    try: p = PC.Pc(PC.T.find_mo2(a.mo2), a.profile)
    except PC.T.Stop as e: print(e); return 1
    out, why = measure(p); J = json.load(open(FILE))
    for n, f in out.items(): print(f'{n:28} {f:6.2f}' + ('' if abs(f - J['foot'][n]) < .05 else f'   (was {J["foot"][n]:.2f})'))
    for n, t in why.items(): print(f'{n:28} left as it is: {t}')
    if a.write and out:
        J['foot'].update(out); J['measured'] = not why; tmp = FILE + '.new'; open(tmp, 'w', encoding='utf-8').write(json.dumps(J, indent=1, ensure_ascii=False) + '\n'); os.replace(tmp, FILE); print('Written to', FILE, '- now build again')
    elif out: print('Nothing written. Add --write to do it.')
    return 0
if __name__ == '__main__': sys.exit(main())
