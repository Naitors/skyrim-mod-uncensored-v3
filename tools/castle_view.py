"""Pictures of the furnished castle at any of its four stages, by day or by night. Nobody in them, and no writing.
castle_view.py out.png stage view [view...] [night] [w=960] [h=600] [r=state of the six rooms, 0..3]"""
import sys
import numpy as np, castle as C, house_layout as H, layout as L, preview as P
X, M = C.HCX, C.MID
VIEWS = {'stages': ((X, 905, 505), (X, 2900, 420), 90), 'long': ((X - 40, 2330, 120), (X + 30, 700, 330), 92), 'throne': ((X + 60, 1640, 120), (X - 30, 2967, 330), 92), 'way_in': ((-2230, 1392, 120), (-3300, 1900, 250), 95), 'fire': ((-2900, 1980, 120), (-2200, 1790, 150), 90), 'books': ((-3190, 2010, 120), (-3848, 1760, 180), 90), 'up': ((-2300, 2100, 792), (-3700, 1500, 500), 95),
    'e0': ((-2380, 1190, 120), (-2760, 800, 110), 92), 'e1': ((-2600, 1600, 120), (-2400, 1050, 100), 95), 'e3': ((-2860, 2080, 120), (-2350, 2420, 100), 92), 'e4': ((-2790, 2560, 120), (-2300, 2860, 110), 92), 'w0': ((-3240, 1180, 120), (-3800, 800, 130), 92), 'w1': ((-3170, 1560, 120), (-3848, 1300, 200), 92), 'w3': ((-3200, 2060, 120), (-3848, 2360, 160), 92), 'w4': ((-3230, 2480, 120), (-3700, 2860, 130), 92),
    'under': ((-2300, 1500, 120), (-2280, 2700, 180), 85), 'table': ((-2830, 1660, 105), (-2660, 1980, 60), 80), 'gallery': ((-2250, 900, 792), (-2300, 2700, 800), 85), 'landing': ((X, 760, 520), (X, 2900, 330), 92), 'seat': ((X, 2590, 130), (X, 900, 420), 95), 'roof': ((X, 1900, 120), (X, 1899, 1540), 100)}
R_ = {n: C.HOUSE[n] for n in C.ROOM + ('G', 'T', 'O', 'TW', 'KI', 'SV', 'BH', 'AR')}
def at_(n, a, b, h=125, k=110, fov=94): x0, x1, y0, y1 = R_[n][:4]; z = C.Z0.get(n, 0); return ((x0 + (x1 - x0) * a[0], y0 + (y1 - y0) * a[1], z + h), (x0 + (x1 - x0) * b[0], y0 + (y1 - y0) * b[1], z + k), fov)
VIEWS |= {f'{n.lower()}_{k}': at_(n, *v) for n in R_ for k, v in dict(n=((.5, .08), (.5, 1)), s=((.5, .92), (.5, 0)), e=((.08, .5), (1, .5)), w=((.92, .5), (0, .5)), ne=((.12, .12), (.95, .95)), nw=((.88, .12), (.05, .95)), se=((.12, .88), (.95, .05)), sw=((.88, .88), (.05, .05)), up=((.5, .1), (.5, .9), 125, 420, 100)).items()}
VIEWS |= {'lq_in': ((-1810, 2702, 125), (-1054, 2702, 118), 92), 'fg_in': ((-2090, 942, 125), (-1334, 942, 118), 92), 'sw_in': ((-3152, 3045, 125), (-3152, 3801, 118), 92), 'cr_in': ((-2332, 3045, 125), (-2332, 3801, 118), 92), 'st_in': ((-2278, 586, 125), (-2278, -170, 118), 92), 'wl_in': ((-3738, 586, 125), (-3738, -170, 118), 92), 'g_in': ((C.HCX, 590, 125), (C.HCX, -520, 200), 92), 't_in': ((-2098, 818, C.DECK + 125), (-1544, 700, C.DECK + 100), 95), 'tw_in': ((-2332, 3040, C.DECK + 125), (-2300, 3511, C.DECK + 180), 98), 'o_in': ((-2071, 3420, 1625), (-2716, 3440, 1640), 98), 'ba_in': ((-3880, 1392, 125), (-4800, 1392, 90), 98), 'ba_d': ((-4200, 1392, 140), (-4700, 1300, -420), 95), 'win0': ((-3790, 1040, 130), (-4328, 560, 130), 90), 'ba_n': ((-4060, 1150, 125), (-4000, 1692, 70), 95), 'ba_s': ((-4060, 1640, 125), (-4000, 1092, 70), 95), 'hw_in': ((-2160, 1392, 125), (-916, 1392, 100), 90), 'q1_in': ((-3020, -560, 125), (-3020, -793, 40), 100)}
VIEWS |= {'g_fall': ((-3140, -210, 125), (-3110, -520, 110), 80), 'balc': ((-3700, 1392, 125), (-3870, 1330, 110), 80), 'plinth': ((-2900, 1450, 125), (-2612, 1536, 60), 80), 'duty': ((-1960, 1650, C.DECK + 125), (-1972, 1480, C.DECK + 135), 80), 'slate': ((-1960, 2400, C.DECK + 125), (-2104, 2400, C.DECK + 100), 80), 'halb': ((-1900, 1927, C.DECK + 125), (-2104, 1960, C.DECK + 110), 80), 'throne_r': ((-2900, 2350, 125), (-3230, 2600, 70), 80), 'lq_bedend': ((-1450, 2580, 125), (-1310, 2702, 30), 70)}
VIEWS |= {'ki_in': ((-2090, 2104, 125), (-1544, 2104, 118), 92), 'sv_in': ((-1508, 1688, 125), (-960, 1760, 112), 92), 'bh_in': ((-2652, -574, 125), (-2500, -1400, 100), 92), 'ar_in': ((-2090, 1842, C.DECK + 125), (-1404, 1960, C.DECK + 115), 92),
    'win_e': ((X + 330, 2480, 900), (X + 390, 2967, 1030), 72)}
BARROW = set(); _n = set(VIEWS); VIEWS |= {'a_in': ((0, 40, 125), (0, 608, 150), 92), 'a_out': ((-300, 560, 125), (60, 0, 130), 92), 'b_in': ((0, 900, 125), (0, 1740, 190), 92), 'b_w': ((330, 1660, 125), (-420, 930, 110), 95), 'b_e': ((-360, 930, 125), (420, 1700, 110), 95), 'b2_in': ((-380, 1990, 125), (420, 2160, 110), 95),
    'c_in': ((500, 1152, 125), (1044, 1500, 90), 95), 'c_w': ((1010, 1690, 125), (468, 1060, 90), 95), 'e_in': ((-500, 912, 125), (-980, 1000, 80), 95), 'd_in': ((0, 2300, 125), (0, 3168, 190), 92), 'd_w': ((400, 3000, 125), (-448, 2450, 110), 95), 'd_e': ((-400, 2450, 125), (448, 2990, 110), 95),
    'f_in': ((0, 3300, 125), (0, 4416, 330), 95), 'f_ne': ((-960, 3340, 125), (900, 5100, 200), 95), 'f_se': ((-960, 5280, 125), (700, 3500, 200), 95), 'f_nw': ((960, 3340, 125), (-900, 5100, 200), 95), 'f_back': ((0, 5320, 125), (0, 4500, 200), 95), 'f_w': ((-400, 4300, 125), (-1050, 4500, 150), 95)}
BARROW = set(VIEWS) - _n
def below(stage): return {k for k in H.SW if k[0] in 'bc' and k[1:].isdigit() and str(stage) in k}
def state(stage, night=False, rooms=None, home=None, rs=None, won=False):
    "stage: of the hall. rs: the state of each room, or one for all six (castle.room_sets)."
    if rs is not None: rs = rs if isinstance(rs, dict) else {i: rs for i in range(6)}; rooms = [i for i in rs if rs[i] > 0]; home = [i for i in rs if rs[i] > 1]
    rooms = range((0, 2, 4, 6)[stage]) if rooms is None else rooms; home = rooms if home is None else home; import preview_house as PH
    s = PH.state(rooms, home, night) | {'hall_', 'house_', 'house4_', 'house5_', 'skynight' if night else 'skyday'} | {f'lit{i}_' for i in range(6)}
    s -= {f'{n}{i}{e}' for n in ('dark', 'lit', 'home', 'fine') for i in range(6) for e in ('', '_')}; rs = rs if rs is not None else {i: (2 if i in home else 1) if i in rooms else 0 for i in range(6)}; [s.update(C.room_sets(i, k)) for i, k in rs.items()]
    if won: s |= {f'Hoard{k}' for k in range(6)}; s = {k for k in s if k[:3] != 'hid'} | {f'{n}{i}' for i, k in rs.items() if k == 3 for n in ('won', 'mov')} | {'Star8'} | {f'Doll{k}' for k in range(6)} | {f'Hall{stage}'}
    import annex; s |= annex.shown(stage, night=night); figures = {q for q in s if q.startswith(('Sentinel', 'LadyShape')) and q != 'SentinelPlinth'}; s = s - figures | ({'LadyBlank'} if 'LadyShape' in figures else set())  # nobody in the pictures, not even in stone or in ice
    return s | {k for k in H.SW if k[0] in 'slm' and k[1:].isdigit() and str(stage) in k} | {f'camp{i}' for i in (1, 2, 3) if i not in rooms}
def scene(stage, night=False, **k):
    import render; below_ = k.pop('barrow', False)
    s = P.scene(more=below(stage), bake=False) if below_ else P.scene(house=state(stage, night, **k), bake=False); 
    if BRIGHT: s.amb = np.array((.17, .17, .19)); s.fog = (s.fog[0], 1e8, 2e8, 0)  # for looking at how things are made, not at how they look
    else: F = L.FOG if night or below_ else L.FOG_DAY; s.amb = np.array(L.AMBIENT); s.six = [np.array(q) for q in (L.AMBIENT_UP, L.AMBIENT, L.AMBIENT_DOWN)]; s.game = np.array(F['near']) / 255, np.array(F['far']) / 255, F['a'], F['b'], F['power'], F['most']  # the light of the game itself
    s.bake(); return s
BRIGHT = 'bright' in sys.argv
SC = {}
def one(a): v, stage, w, h, out = a; SC[stage].view(*VIEWS[v], w=w, h=h).save(out)
if __name__ == '__main__':
    # castle_view.py out.png 0,3:long,roof 2:throne [night] [w=] [h=] : each scene is lit once, then looked at from all its places at the same time
    import os; from multiprocessing import get_context; from PIL import Image
    a = sys.argv[1:]; kw = dict(q.split('=') for q in a if '=' in q); night = 'night' in a; a = [q for q in a if '=' not in q and q not in ('night', 'won', 'bright')]; out = a[0]; rs = int(kw['r']) if 'r' in kw else None; w, h = int(kw.get('w', 960)), int(kw.get('h', 600)); [P.standin(n) for n in H.VAN]
    J = [(v, int(st), w, h, f'build/view_{st}{v}.png') for q in a[1:] for st in q.split(':')[0].split(',') for v in (q.split(':')[1].split(',') if ':' in q else VIEWS)]
    for v in P.CP.WARE: P.ware(v)
    X = get_context('fork'); st = sorted({j[1] for j in J})
    def make(k):
        if J[0][0] in BARROW: SC[k] = scene(k, night, barrow=True)
        else: SC[k] = scene(k, night, won='won' in sys.argv, **({'rs': rs} if rs is not None else {'rs': k} if any(v[:3] in ('lq_', 'fg_', 'sw_', 'cr_', 'st_', 'wl_') for v, *_ in J) else {}))
        with X.Pool(max(1, 4 // len(st))) as p: p.map(one, [j for j in J if j[1] == k], 1)
    T = [X.Process(target=make, args=(k,)) for k in st]; [t.start() for t in T]; [t.join() for t in T]
    c = min(len(J), int(kw.get('cols', 2))); S = Image.new('RGB', (c * w, -(-len(J) // c) * h)); [S.paste(Image.open(j[4]), (i % c * w, i // c * h)) for i, j in enumerate(J)]; S.save(out)
