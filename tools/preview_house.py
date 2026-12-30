"""Pictures of the western wing from standing and sitting eye height, in any state of its switches."""
import sys
import layout as L, house_layout as H, preview as P
OPEN = {'floors', 'house', 'Crumbs', 'house4', 'house5'}; HALL = {'hall', 'winday'}
def state(rooms=(), home=(), night=False, dark=(), extra=()):
    S = OPEN | {'hall', 'winnight' if night else 'winday'} | {f'lit{i}' for i in rooms} | {f'home{i}' for i in home} | {f'dark{i}_' for i in dark} | set(extra)
    S |= {f'Brick{i}' for i in range(6) if i not in rooms and i not in dark} | ({'slitnight' if night else 'slitday'} if 1 in rooms else set()); S |= {f'Change{i}_0' for i in home if i != 3} | ({'Sum0', 'Paper_invoice'} if 3 in home else set()) | ({'Drying0', 'Paper_order'} if 2 in home else set()) | ({'LidShut', 'CauldronE', 'Open4_0', 'Paper_lease'} if 4 in home else set()) | ({'LidLean', 'Paper_damp'} if 5 in home else set()) | {f'HF{i}' for i, (n, s) in enumerate(H.CANDLES_H) if s != 'order' and s[:4] != 'stay' and int(s[-1]) in (rooms if s[0] == 'l' else home)}; return S
ALL = range(6)
V = {'h_door': ((-790, 1392, 120), (-1200, 1560, 95), 90), 'h_fire': ((-1150, 1590, 120), (-1080, 1290, 90), 90), 'h_table': ((-1420, 1430, 120), (-1080, 1720, 70), 90), 'h_window': ((-1240, 1790, 120), (-1516, 1808, 100), 80), 'h_seat': ((-1484, 1858, 84), (-1300, 1500, 70), 95), 'h_north': ((-1000, 1520, 120), (-1200, 1900, 90), 90), 'h_east': ((-1230, 1560, 120), (-850, 1660, 80), 90), 'h_fromchair': ((-1086, 1478, 84), (-1450, 1800, 100), 90), 'h_fromtable': ((-1095, 1675, 84), (-1500, 1808, 110), 80),
     'linen_in': ((-1560, 1664, 120), (-1760, 1640, 80), 95), 'linen_w': ((-1690, 1560, 120), (-1880, 1640, 70), 95), 'linen_e': ((-1800, 1660, 120), (-1560, 1640, 70), 95), 'linen_s': ((-1720, 1800, 120), (-1700, 1480, 70), 90),
     'bed_in': ((-992, 2000, 120), (-1000, 2300, 80), 95), 'bed_win': ((-1080, 2320, 110), (-832, 2160, 100), 90), 'bed_w': ((-890, 2190, 120), (-1140, 2160, 70), 95), 'bed_s': ((-950, 2330, 120), (-1000, 1990, 90), 90), 'bed_cup': ((-928, 2392, 120), (-928, 2520, 70), 100), 'bed_wake': ((-1100, 2190, 70), (-840, 2196, 110), 85),
     'still_in': ((-1424, 2010, 120), (-1560, 2260, 90), 95), 'still_e': ((-1600, 2200, 120), (-1390, 2160, 80), 90), 'still_w': ((-1540, 2180, 120), (-1720, 2180, 70), 95), 'still_n': ((-1500, 2050, 120), (-1580, 2360, 90), 90),
     'smith_in': ((-1248, 1190, 120), (-1180, 900, 80), 95), 'smith_w': ((-1120, 930, 120), (-1430, 920, 70), 95), 'smith_e': ((-1260, 960, 120), (-990, 860, 80), 95), 'smith_n': ((-1200, 800, 120), (-1240, 1200, 80), 95),
     'cellar_in': ((-1760, 1360, 120), (-2050, 1120, 60), 95), 'cellar_w': ((-1900, 1220, 120), (-2150, 1100, 50), 95), 'cellar_e': ((-1980, 1180, 120), (-1740, 1130, 60), 95), 'cellar_s': ((-1960, 1300, 120), (-1960, 970, 60), 95),
     'gal': ((-1264, 1940, 120), (-1264, 2430, 100), 80), 'well_in': ((-1264, 2450, 120), (-1280, 2700, 60), 100), 'well_n': ((-1280, 2540, 130), (-1290, 2880, 80), 95), 'well_w': ((-1130, 2470, 120), (-1470, 2700, 60), 95), 'well_e': ((-1440, 2800, 120), (-1100, 2600, 60), 95)}
P.VIEWS.update(V)
SETS = {'h': [k for k in V if k[0] == 'h'], 'l': [k for k in V if k[:5] == 'linen'] + ['gal', 'well_in'], 'b': [k for k in V if k[:3] == 'bed'], 's': [k for k in V if k[:5] == 'still'] + ['well_n', 'well_w'], 'm': [k for k in V if k[:5] == 'smith'] + ['well_e', 'gal'], 'c': [k for k in V if k[:6] == 'cellar']}
def one(a): k, names, out, st, near = a; s = P.scene(house=st); P.shots(s, names, f'{out}{k}.png', 760, 428)
def dark(out):  P.shots(P.scene(house=state() - {'hall', 'winday'} | {'dark'}), ['h_door', 'h_north'], out, 760, 428)
if __name__ == '__main__':
    from multiprocessing import Pool; [P.standin(n) for n in H.VAN]
    out = sys.argv[1]; pick = sys.argv[2].split(',') if len(sys.argv) > 2 else list(SETS); night = 'night' in sys.argv
    if 'dark' in sys.argv: P.VIEWS['h_north'] = V['h_north']; dark(out + 'dark.png'); sys.exit()
    with Pool(4) as p: p.map(one, [(k, SETS[k], out, state(ALL, ALL, night), None) for k in pick], 1)
