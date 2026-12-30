"""One of the maid's three faces is of a race that most dresses from other mods don't know, so with that face she could not wear the ones found for her. This puts that right, for this PC only: into the small local
plugin of tools/faces.py, which is never uploaded, goes a copy of exactly those records that say who may wear a piece, each with that one race added to its list, and nothing else changed. The mod the dress comes from isn't touched.
It works before the first install as well as after.

  python tools/reach.py see      which of her outfits that face can wear, which not, and why. Changes nothing
  python tools/reach.py make     writes the records, looks whether all of her is there in it, and takes out again what can't be worn. What only fits badly stays, with a warning. Then: python tools/wardrobe.py fix --write

If it can't be done there is one sentence that begins with "MAID'S THIRD FACE:". Tell the player that sentence before he chooses a face for her: with that face she wears her own dress there, and for her other two nothing changes.
Switching it on after the install, looking after it and taking it back is done by the tool for the faces: python tools/faces.py on, check, undo.  Options: --mo2 FOLDER  --profile NAME"""
import argparse, os, sys
import dye as D, faces as F, look as K, pc as PC, wardrobe as W
from safety import can_be_reached as look
T = PC.T; SAY = "MAID'S THIRD FACE:"


def her(p):
    "Who it is about: (name, the race of that one face, what it is called, the races of her other faces)."
    P, true = W.house(); who = next((n for n, q in P.items() if 'true' in q['faces']), None); race = W.race(p, 'true', true) if who else None
    if not race: raise T.Stop('Nobody in data/house.json has a face of a race of its own, or that race is not in this game. Nothing was changed.')
    return who, race, true['race'], [r for r in (W.race(p, f, true) for f in P[who]['faces'] if f != 'true') if r]
source = lambda w: w.get('dyed_from') or w['pieces']   # what it was before tools/dye.py: the dyed copies are made anew from that
def plainly(bad):
    "The first thing that is wrong, as one says it to him: he reads this one sentence and nothing else."
    what = bad[0].partition(': ')[2].partition(': ')[0]; return [dict([('nothing for her body', 'it has nothing for her body'), ('a part of her is missing', 'a part of her would be missing in it'), ('no head', 'her head is missing')]).get(what, what)] if what else bad
def sentence(w, why): return f'{SAY} it cannot wear "{w["name"]}" on this PC, because {"; ".join(dict.fromkeys(why))}. With that face she wears her own dress there. For her other two faces nothing changes.'
def see(p):
    R = look(F.Here(p.mo.root, p.mo.current, made=True))   # as it is now, with what this has made
    if not R: print('None of her outfits has been found yet: python tools/wardrobe.py fix --write first.')
    for w, need, why, fine in R: print(f'"{w["name"]}": ' + ('that face can wear it already' if fine else sentence(w, why) if why else f'that face cannot wear it yet. {len(need)} records to change: ' + ', '.join(f'{x["plugin"]} {x["id"]}' for x in need)))
    return 0
def make(p):
    "The records, and then the proof. An outfit that fails takes all that shares a piece with it along: half of it would be worse than none."
    D.closed(p); d, was = F.folder(p); R = look(p); no = [(w, why) for w, _, why, _ in R if why]; todo = {w['name']: need for w, need, why, fine in R if need}; W_ = {w['name']: w for w, *_ in R}; did = False
    if not R: print('None of her outfits has been found yet: python tools/wardrobe.py fix --write first.'); return 1
    while True:
        items = {}
        for n, need in todo.items():
            for x in need: y = items.setdefault((x['plugin'], x['id']), dict(x, outfits=[], worn={})); y['outfits'].append(n); y['worn'].update(x['worn'])
        lost = []
        if not items and not (was or {}).get('reach'): break
        F.make(p, [], [], reach=list(items.values()), lost=lost); did = True; d, was = F.folder(p); T._ls.clear(); out = {n: [f'one piece of it could not be done: {why}'] for x, why in lost for n in x['outfits']}
        now = PC.Pc(p.mo.root, p.mo.current); L = K.Look(now); who, race, *_ = her(now)
        for n in todo:
            if n in out: continue
            o = dict(W_[n], pieces=source(W_[n])); got = [W.look_up(now, q)[0] for q in o['pieces']]
            if not all(a and now.fits(a, race) for a in got): out[n] = ['the game would still leave one piece of it out']; continue
            bad = F.ill(L, who, 'true', o); bad = ['it is not all there'] if bad is None else bad
            if any(b.endswith('no head') for b in bad): bad = ['her head could not be read, so nobody can say whether it sits']
            if bad: out[n] = plainly(bad)
        if not out: break
        no += [(W_[n], why) for n, why in out.items()]; gone = {(x['plugin'], x['id']) for n in out for x in todo[n]}
        for n in [n for n in todo if n not in out and gone & {(x['plugin'], x['id']) for x in todo[n]}]: no.append((W_[n], ['it shares a piece with one that does not sit'])); out[n] = 0
        todo = {n: need for n, need in todo.items() if n not in out}
    for w, need, why, fine in R:
        if w['name'] in todo: print(f'"{w["name"]}": her third face can wear it now.')
        elif fine: print(f'"{w["name"]}": her third face can wear it already, nothing to do.')
    for w, why in no: print(sentence(w, why))
    if did: print('Now: python tools/wardrobe.py fix --write. If a dress of hers has been dyed already, then python tools/dye.py make once more. After the install: python tools/faces.py on')
    return 1 if no else 0


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('what', choices=['see', 'make']); a.add_argument('--mo2'); a.add_argument('--profile'); a = a.parse_args(argv)
    try:
        T._ls.clear(); p = F.Here(T.find_mo2(a.mo2), a.profile); F.outside(p)
        if a.what == 'see': return see(p)
        with T.alone(p.mo): return make(p)
    except T.Stop as e: print('STOPPED:', e); return 2
if __name__ == '__main__': sys.modules.setdefault('reach', sys.modules['__main__']); sys.exit(main())
