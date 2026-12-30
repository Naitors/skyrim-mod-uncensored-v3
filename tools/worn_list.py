"""Writes src/papyrus/TM_WardrobeList.psc: who can wear which outfit, and what of RaceMenu's is switched on. From data/wardrobe.json and
data/house.json, before the scripts are compiled.
Why a script and not properties: a save keeps every property as it was when the save was begun, whole lists too. An outfit that is found,
measured or withdrawn on his PC in a later round would never arrive in a save he already has. What a script says is not in any save."""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, R + '/tools'); OUT = R + '/src/papyrus/TM_WardrobeList.psc'
KIND = dict(Whose='int', Starts='int', Fits='int', Wish='int', From='int', Plugins='string', Numbers='int', Labels='string', Reached='int')
HEAD = """Scriptname TM_WardrobeList Hidden
{Written by tools/worn_list.py out of data/wardrobe.json and data/house.json. Don't change it here.
A save keeps every property as it was, but never what a script says. So this is what may change from one build to the next on his PC: TM_Wardrobe and TM_Skin
read it anew every time a game is loaded.}
"""
def text(v):
    if isinstance(v, str): assert all(32 <= ord(c) and c not in '{}' for c in v), v; return '"' + v.replace('\\', '\\\\').replace('"', '\\"') + '"'
    return str(int(v))
def lists():
    import house_spec as HS
    d = HS.wardrobe(json.load(open(os.environ.get('TM_FK', R + '/build/fk.json')))); assert list(d) == list(KIND), list(d)
    if not d['Whose']: d.update(Whose=[-1], Starts=[0, 0], Fits=[0], Wish=[0], From=[0])  # nobody's: an array can't be empty
    if not d['Plugins']: d.update(Plugins=[''], Numbers=[0], Labels=[''], Reached=[0])
    for k, v in d.items(): assert len(v) <= 128, f'{k}: {len(v)} entries, and a script can make lists of 128'
    return d
def skin(s=None):
    s = s or json.load(open(R + '/data/house.json'))['skin']; c = s['colour']
    return dict(Stitches=bool(s['stitches']), Wash=bool(s['blue']), Blue=c[0] << 16 | c[1] << 8 | c[2], Much=float(s['much']), SeamBody='Tallowmound\\tm_skin_body.dds' if s['stitches'] else '', SeamHands='Tallowmound\\tm_skin_hands.dds' if s['stitches'] else '')
def source():
    o = [HEAD]
    for k, v in lists().items():
        t = KIND[k]; o.append(f'{t}[] Function {k}() Global\n\t{t}[] a = new {t}[{len(v)}]\n' + ''.join(f'\ta[{i}] = {text(x)}\n' for i, x in enumerate(v)) + '\tReturn a\nEndFunction\n')
    for k, v in skin().items(): o.append(f'{dict(str="string").get(type(v).__name__, type(v).__name__)} Function {k}() Global\n\tReturn {text(v) if isinstance(v, str) else repr(v)}\nEndFunction\n')
    return '\n'.join(o)
if __name__ == '__main__':
    s = source()
    if not os.path.exists(OUT) or open(OUT).read() != s:
        with open(OUT + '.new', 'w') as f: f.write(s)
        os.replace(OUT + '.new', OUT); print('TM_WardrobeList.psc written anew')
