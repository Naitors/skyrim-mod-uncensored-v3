"""The servants' hall, next to the kitchen: eight places to sleep, a table of their own, the bells, the rota, the laundry.
The people who live here, and what they do all day, are somebody else's file. What this one leaves for them:
    TM_ServBed0..7    where each stands when she gets up        TM_ServNap0..7   what stands for her while she sleeps (off until told)
    TM_ServSeat0..4   the places at the table                   TM_ServWork0, 1  the ironing table, the laundry copper"""
import math

DONE = ['SV']
X0, X1, Y0, Y1 = -1520, -960, 1464, 2164; MX, MY = (X0 + X1) / 2, (Y0 + Y1) / 2
KDOOR, LDOOR = 1688, -1242                                      # the middle of the doorway to the kitchen, and of the one to the low way
ALL, KEPT = 'svx0', 'svx1'                                      # what is melted together: what changes, and what never does. The room is small, and seen all at once

# where each sleeps: her bed (x, y, heading), where she stands beside it (x, y, heading)
BEDS = {0: ((X0 + 4, 1784, 90), (-1440, 1838, 90)), 1: ((X0 + 4, 1896, 90), (-1440, 1954, 90)), 2: ((X0 + 4, 2012, 90), (-1462, 2070, 90)),
        3: ((-1440, Y1 - 4, 180), (-1386, 2076, 120)), 4: ((-1084, Y1 - 5, 180), (-1100, 2070, 200)),
        5: ((-1110, Y0 + 4, 0), (-1051, 1590, 340)), 6: ((-992, Y0 + 4, 0), (-1051, 1528, 0)), 7: ((-1460, Y0 + 5, 0), (-1440, 1562, 20))}
TABLE = (-1056, 1850); SEAT = 46                                # how far from the table's middle one sits
WORK = [(-1031, 2084, 90), (-1352, 1557, 180)]
BOARD = (X1, KDOOR, 270)


def furnish(dress):
    D = dress.D
    def A(st, prop, x, y, z=0., h=0., s=1., at=None): D(st, prop, x, y, z, h, s, at=at or (KEPT if st == 'house_' else ALL))
    H = 'house_'; five = (0, 1, 2, 5, 6)
    # ---- the doors
    A(H, 'tframe_96_192', X0, KDOOR, 0, 90); A(H, 'tframe_96_192', LDOOR, Y0, 0, 0); A(H, 'tframe_96_192', LDOOR, 1440, 0, 180, at='hw')
    A(H, 'hanging_plaid', LDOOR, Y0 + 6.2, 0, 0)
    # ---- what never changes: stone, tables, shelves, the board
    A(H, ('svhearth_stone_',), LDOOR, Y1, 0, 180); A(H, ('svtable_',), *TABLE); A(H, ('svbench_', 170), TABLE[0], TABLE[1] - SEAT - 1); A(H, ('svbench_', 132), TABLE[0], TABLE[1] + SEAT + 1)
    A(H, ('svbell_board_',), X1, KDOOR, 108, 270); A(H, ('svlectern_',), X1, KDOOR, 0, 270); A(H, ('svsettle_',), -1315, 2012, 0, 90); A(H, ('svironing_',), X1 - 1, 2084, 0, 270); A(H, ('svcopper_',), WORK[1][0], Y0 + 2, 0, 0)
    A(H, ('svboots_',), X0 + 2, 1578, 0, 90); A(H, ('svbed_drawer_',), *BEDS[3][0][:2], 0, 180); A(H, ('svbed_tub_',), *BEDS[7][0][:2]); A(H, ('svpegs_row_',), X0, 1926, 152, 90)
    A(H, ('svshelf_', 'lamps'), -1440, Y1, 118, 180); A(H, ('svshelf_', 'irons', 90, 1), X1, 2084, 116, 270); A(H, ('svshelf_', 'soaps', 90, 1), -1462, Y0, 112, 0); A(H, ('svbrooms_',), X1, 1962, 0, 270)
    # ---- and what nobody ever cleared away: a table laid for five, eight sashes, two cloaks, a stool pulled up to the mending
    A(H, ('svware_set_',), *TABLE); A(H, ('svpegs_worn_',), X0, 1926, 152, 90); A(H, ('svcloaks_',), -1051, Y0, 172); A(H, ('svmending_',), -1297, 1906, 0, 90); A(H, ('svwash_',), X1 - 1, 1634, 0, 270); A(H, ('svshade_',), -1051, Y0 + 1); A(H, ('svhearth_shelf_',), LDOOR, Y1, 0, 180); A(H, ('svbed_cradle_',), *BEDS[4][0][:2], 0, 180); A(H, ('svairer_rails_',), LDOOR + 2, 2040, 226)
    # ---- the winter that got in
    for k in five: A('s0', ('svbroken_', 52, k + 1), *BEDS[k][0][:2], 0, BEDS[k][0][2])
    A('s0', 'drift_m', X1 - 2, 1572, 0, 270, .9); A('s0', 'drift_s', -1050, Y0 + 1, 0, 0, .8); A('s0', ('svlantern_',), MX, 1652, 392)
    # ---- swept, and lived in
    for k in five: A('s123', ('svbed_', k), *BEDS[k][0][:2], 0, BEDS[k][0][2])
    A('s123', ('svbed_coals_',), *BEDS[4][0][:2], 0, 180); A('s123', ('svhearth_logs_',), LDOOR, Y1, 0, 180); A('s123', ('svware_lit_',), *TABLE); A('s123', ('svshade_glow_',), -1051, Y0 + 1); A('s123', ('svairer_wash_',), LDOOR + 2, 2040, 226)
    A('s01', ('svbell_set_', 'copper'), X1, KDOOR, 108, 270)  # dull; once polished they are things of their own (place)
    # ---- whitewashed, polished
    for i, s in enumerate(('x0', 'x1', 'y0', 'y1')): A('s23', ('svwall_', s, i + 1), MX, MY, 0, 0)
    for y in (1813, 1925, 2041): A('s23', ('svcurtain_',), X0, y, 0, 90)
    A('s23', ('svcurtain_', True), -1150, Y0, 0, 0)
    A('s23', ('svbell_green_',), X1, KDOOR, 108, 270); A('s23', ('svhearth_green_',), LDOOR, Y1, 0, 180); A('s23', ('svhoop_',), -1348, 2141, 0, 172, .84); A('s23', ('svtable_runner_',), *TABLE)
    # ---- the best of it
    A('s3', ('svbell_shine_',), X1, KDOOR, 108, 270); A('s123', ('svlectern_page_',), X1, KDOOR, 0, 270)


def place(k):
    # one light for the fire and for the table before it, and one for the day: the bedchamber's fire reaches these walls as well, and three is the most. That is why the kitchen's stands well in front of its hearth
    for n, r, col, f in (('Fire', 300, (1., .63, .33), 3.85), ('Shade', 134, (1., .52, .33), 2.6), ('Cold', 270, (.58, .72, 1.), .7), ('Lantern', 119, (1., .66, .36), 2.6)): k.L.LIGHTS['TM_L_Serv' + n] = k.H.LIGHTS['TM_L_Serv' + n] = (r, col, f)
    k.L.LIGHTS['TM_L_SvDay'] = k.H.LIGHTS['TM_L_SvDay'] = (308, (.85, .78, .62), 4.1); k.put(None, 'TM_L_SvDay', -1225, 1674, 153, sw_='winday'); [k.put(None, 'TM_L_ServFire', LDOOR + 14, 1930, 104 + d, sw_=w) for w, d in (('l1', 0), ('l23', 1))]
    for w, d in (('l1', 0), ('l23', 1)): k.put(None, 'TM_L_ServShade', -1051, Y0 + 16, 64 + d, sw_=w); k.F('svhearth_flames', LDOOR + d, Y1, 0, 180, sw_=w)
    k.put(None, 'TM_L_ServCold', MX, 1712, 185, sw_='l0'); k.put(None, 'TM_L_ServLantern', MX, 1640, 90, sw_='l0'); k.F('svlantern_lit', MX, 1652, 392, 0, sw_='l0')
    # they sweep in front of the rack they came from, clear of everything by more than their swing. Further into the room they hung just where one stands to look at the painting beside the hearth
    k.F('svhelp', -1026, 1960, 0, 75, sw_='m3'); k.D('svhelp_still', -1026, 1960, 0, 75, sw_='n3'); k.F('svbell_tremble', X1, KDOOR, 108, 270, sw_='m3'); [k.D('svbell_tremble_still', X1, KDOOR + j, 108, 270, sw_=w) for j, w in enumerate(('n3', 's2'))]
    for i, ((x, y, h), (a, b, t)) in BEDS.items():
        k.P(f'TM_ServBed{i}', k.XH, a, b, 2, t, wing=True)
        k.P(f'TM_ServNap{i}', k.base(f'TM_FX_ServNap{i}', f'svbed_nap{i}', 'MSTT') if i in (4, 7) else f'TM_S_svbed_nap{i}', x, y, 0, h, on=False, wing=True)
    import annex_servants_props as Q
    for i, (u, s) in enumerate(Q.SEATS): k.V('Furniture/InvisibleChairMarker', TABLE[0] + u, TABLE[1] + s * SEAT, 0, 0 if s < 0 else 180, sw_='s123', id=f'TM_ServSeat{i}')
    for i, (x, y, h) in enumerate(WORK): k.P(f'TM_ServWork{i}', k.XH, x, y, 2, h, wing=True)
    k.put('TM_RotaRef', k.base('TM_Rota', 'svlectern_rota', 'BOOK'), X1, KDOOR, 0, 270, sw_='s123')


ROTA = """THE ROTA

Linen: up at five. Bells, stairs, and an opinion on both.
Bedchamber: dusts at six, before the dust is awake.
Stillroom: candles at seven. No tasting.
Smithy: ashes at eight. Outside. All of them.
Cellar: from dusk. Glasses only.
Water: floors at nine. Not all at once.[pagebreak]RULES

One. A bell is rung once. Nobody here has ever heard it twice.

Two. Whoever finishes early has missed something.

Three. The broom may work nights if it wishes. It is not to be thanked, or it stops.

Four. Beds are for sleeping. This is an order.

Checked daily. Then checked."""
def things(g):
    V = g['V']
    g['rec']('Book', 'TM_Rota', {**g['look']('svlectern_rota'), 'Name': 'The Rota', 'BookText': ROTA, 'Type': 'BookOrTome', 'InventoryArt': V('Static', 'HighPolyJournal'), 'Value': 0, 'Weight': 0, 'PickUpSound': V('SoundDescriptor', 'ITMNoteUp'), 'Description': '', 'Teaches': {'$': 'BookTeachesNothing'}, 'Flags': 'CantBeTaken'})
