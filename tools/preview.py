"""Eye-level and top-down pictures of the barrow, built from the finished mesh files and the ref list."""
import json, math, os, sys
import castle as C
import numpy as np
import layout as L, render, props, house_layout as H, castle_props as CP
D = 'build/meshes/tallowmound/'
VIEWS = {  # name: eye, look at, fov
    'porch_arrive': ((0, 520, 120), (0, 0, 100), 85), 'porch_back': ((-60, 60, 120), (40, 600, 110), 85), 'hall_south': ((0, 700, 120), (0, 2200, 110), 80), 'hall_thane': ((60, 1180, 120), (-160, 1470, 95), 85), 'hall_north': ((40, 2100, 120), (-20, 900, 100), 80),
    'offering': ((330, 1100, 120), (680, 1480, 80), 90), 'gallery_south': ((0, 2300, 120), (60, 3100, 110), 90), 'gallery_brunns': ((60, 2560, 120), (-420, 2440, 100), 90), 'gallery_sigga': ((240, 2960, 120), (460, 2990, 95), 85), 'gallery_empty': ((-240, 2960, 120), (-460, 3000, 95), 85),
    'chamber': ((0, 3300, 120), (0, 4416, 190), 90), 'chamber_lord': ((60, 4180, 120), (0, 4420, 150), 90), 'chamber_statue': ((120, 3480, 120), (400, 3500, 100), 80), 'nook_door': ((-320, 912, 120), (-800, 1000, 80), 90), 'nook_wake': ((-650, 1000, 85), (-420, 1130, 90), 90), 'nook_south': ((-640, 1130, 120), (-520, 740, 60), 90),
    'way': ((-688, 1400, 120), (-688, 2600, 100), 80), 'ninth': ((-688, 3860, 120), (-688, 4090, 80), 80), 'passage': ((0, -20, 120), (0, -448, 90), 80), 'spawn': ((-250, -352, 120), (-650, -352, 90), 85), 'pinch': ((-60, 1200, 122), (-122, 1228, 84), 70), 'seven': ((150, 4200, 120), (196, 4330, 90), 80),
}


def ware(v):
    f = f'build/standin_{v}.nif'
    if not os.path.exists(f):
        import meshlib as M
        m = M.Mesh(v); CP.ware(m, v); open(f + str(os.getpid()), 'wb').write(m.to_nif()); os.replace(f + str(os.getpid()), f)
    return f
def standin(n):
    "A plain stand-in for a piece of vanilla furniture nobody here can load. Front +y."
    import meshlib as M
    f = f'build/standin_{n}.nif'
    if not os.path.exists(f):
        m = M.Mesh(n); w, d, h = H.VAN[n]
        if 'Bed' in n: m.box('wood', (0, 0, 14), (2 * w, 2 * d - 6, 20), 2); m.box('velvet' if 'Noble' in n else 'cloth', (0, -8, 29), (2 * w - 6, 2 * d - 26, 14), 4); m.box('starch', (0, d - 22, 36), (1.5 * w, 24, 10), 4); m.box('wood', (0, d - 3, h / 2), (2 * w, 5, h), 1)
        elif 'Forge' in n: m.box('slab', (0, 0, 20), (2 * w - 40, 2 * d - 30, 40), 2); m.box('emberglow', (0, 0, 42), (70, 60, 3), 0); m.box('slab', (0, -d + 12, h / 2 + 30), (2 * w - 60, 20, h + 60), 2)
        elif 'Anvil' in n: m.box('wood', (0, 0, 14), (24, 26, 28), 2); m.box('iron', (0, 0, 40), (14, 44, 12), 2)
        elif 'Wheel' in n: m.box('wood', (0, 0, 20), (30, 70, 40), 2); m.lathe('slab', [(26, -4), (26, 4), (.1, 4)], 20, c=(0, 0, 52), R=M.roty(90))
        elif 'Pot' in n: m.lathe('iron', [(12, 0), (20, 10), (21, 22), (16, 30), (18, 32), (.1, 28)], 16, c=(0, 0, 22)); [m.tube('iron', [(a * 26, b * 26, 0), (0, 0, 78)], 1.2, 6) for a, b in ((1, .3), (-1, .3), (0, -1))]
        elif 'Chair' in n: s_ = h / 86; m.box('wood', (0, -2, 31), (2 * w - 8, 2 * d - 8, 5), 1); [m.box('wood', (a * (w - 6), b * (d - 6) - 2, 15), (4, 4, 30), .5) for a in (-1, 1) for b in (-1, 1)]; m.box('wood', (0, -d + 3, 30 + 27 * s_), (2 * w - 8, 4, 56 * s_), 1)
        else: m.box('wood', (0, 0, 42), (2 * w, 2 * d - 8, 5), 1); m.box('boards', (0, -d + 6, h / 2 + 10), (2 * w - 10, 5, h), 1); [m.box('wood', (a * (w - 6), b * (d - 10), 20), (6, 6, 40), 1) for a in (-1, 1) for b in (-1, 1)]
        open(f, 'wb').write(m.to_nif())
    return f
def scene(lit=range(1, 8), traps=None, men=(), show=(), hide=(), slab_open=False, door_open=False, lights=(), house=None, bake=True, more=()):
    """house=None: the barrow, with the wing's wall still up. house={switches}: only the wing, in that state."""
    s = render.Scene(); s.amb = np.array(L.AMBIENT)
    for k, v in json.load(open('build/shell.json')).items():
        if v.get('sw') and house is not None and v['sw'] not in house: continue
        w = v['room'] in C.HOUSE
        if w == (house is not None) or (house is not None and k.startswith('tm_w1')): s.add(D + k + '.nif', v['pos'], name=k)
    for r in L.REFS:
        if r.get('xm'): continue
        if r.get('wing'):
            w = r.get('sw') or (r['id'] or 'TM_floors')[3:]
            if not (w in house if house is not None else w in ('Plaster0', 'skyday') or w in more): continue
            r = dict(r, on=True)
            if (v := r['base'].split('/')[-1]) in CP.WARE:  # Skyrim's own plates and cups: stand-ins, here only
                s.add(ware(v), (r['x'], r['y'], r['z']), r['h'], r['scale']); continue
            if r['base'].split('/')[-1] in H.VAN: s.add(standin(r['base'].split('/')[-1]), (r['x'], r['y'], r['z']), r['h']); continue
        elif house is not None: continue
        b, on, x, y, z = r['base'], r['on'], r['x'], r['y'], r['z']; i = r['id'] or ''
        if 'candle' not in r and i.startswith('TM_C') and '_' in i and i[4].isdigit():
            n = int(i[4]); l = n in lit or n == 9; on = {'Lit': l, 'Dark': not l, 'Flame': l, 'Light': l}.get(i.split('_')[2], on)
        if traps and i.startswith('TM_K'): on = i.split('_')[2].rstrip('123') in traps.get(int(i[4]), ())
        if i in show: on = True
        if i in hide: on = False
        if (slab_open and i == 'TM_Slab') or (door_open and i.startswith('TM_Door') and 'open' in r): x, y, z = r['open']
        if not on: continue
        if b in L.LIGHTS: rad, col, fade = L.LIGHTS[b]; s.light((x, y, z), col, rad, fade); continue
        p = b[5:] if b.startswith('TM_S_') else L.BASE.get(b, {}).get('prop')
        if b.endswith('CommonBed01'):
            import meshlib as M
            m = M.Mesh('bed'); m.box('wood', (0, 0, 14), (76, 150, 20), 2); m.box('fur', (0, -8, 27), (70, 128, 10), 4); m.box('cloth', (0, 58, 28), (56, 24, 10), 4); m.box('wood', (0, 74, 30), (76, 5, 48), 1); open('build/bed.nif', 'wb').write(m.to_nif()); s.add('build/bed.nif', (x, y, z), r['h']); continue
        if b.endswith('FireplaceWood01Burning'): 
            for k in range(7): a = k * 2.4; q = 4 + 5 * k ** .5 * r['scale']; s.add(D + 'tm_flame.nif', (x + math.cos(a) * q, y + math.sin(a) * q, z + 6), k * 25, (2.6 + (k % 3) * .7) * r['scale'] * (1.6 if house else 1.))
            continue
        if b.startswith('TM_SM_') or b.startswith('vanilla:') or 'actor' in r: continue
        if p and p != 'blocker':
            import meshlib as M
            R = M.roty(-r['ay']) if r.get('ay') else M.rotx(-r['ax']) if r.get('ax') else None; s.add(D + f'tm_{p}.nif', (x, y, z), r['h'], r['scale'], R=R, name=i or p)
    for m in men: s.boxman(*m)
    for l in lights: s.light(*l)
    if bake: s.bake()
    return s


def shots(s, names, out, w=960, h=540):
    from PIL import Image, ImageDraw
    ims = []
    for n in names: e, a, f = VIEWS[n]; im = s.view(e, a, f, w, h); ImageDraw.Draw(im).text((8, 6), n, (255, 220, 120)); ims.append(im)
    c = 2 if len(ims) > 1 else 1; r = -(-len(ims) // c); S = Image.new('RGB', (c * w, r * h))
    for i, im in enumerate(ims): S.paste(im, (i % c * w, i // c * h))
    S.save(out)


SHEETS = {'a': 'porch_arrive porch_back hall_south hall_thane hall_north offering', 'b': 'gallery_south gallery_brunns gallery_sigga gallery_empty chamber chamber_lord', 'c': 'chamber_statue nook_door nook_wake way ninth passage', 'd': 'spawn pinch'}
def plan(s, out):
    """The whole floor from straight above, with the ceiling taken off."""
    k = s.P[:, :, 2].min(1) < 150; T = s.P[k]; up = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); s.view((-60, 2010, 170), (-60, 2010.01, -10), w=1800, h=640, ortho=5200, up=(-1, 0, 0), exposure=1.4).save(out)
def _sheet(a): k, names, out = a; s = scene(); shots(s, [n for n in names.split() if n in VIEWS], f'{out}{k}.png', 760, 428); k == 'd' and plan(s, f'{out}plan.png')


if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(4) as p: p.map(_sheet, [(k, v + ' ' + ' '.join(n for n in VIEWS if k == 'd' and n not in ' '.join(SHEETS.values())), sys.argv[1]) for k, v in SHEETS.items()])
