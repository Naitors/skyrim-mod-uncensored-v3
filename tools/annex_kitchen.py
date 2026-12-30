"""The kitchen beside the long table, with its nook and its pantry. What is in it is made in annex_kitchen_props.py; what happens in it is TM_Kitchen.psc.

Everything that stands still is one mesh at any one stage, and what burns another: the room is looked into from the great hall, which has nothing to spare."""
import math
QUEST = 'TM_KitchenQuest'
DONE = ['KI']
W, E, S, N = -2104., -1544., 1580., 2280.  # the room itself
HEARTH, OVEN, TABLE = (E, 2105., 270), (E, 1868., 270), (-1850., 1890., 270)
CELL = 'kix1'  # all of it counts to one part of the room
K = (('s0', 0), ('s1', 1), ('s23', 2))
DOOR, BOOK = (E - 109, OVEN[1], 64.5), (-1866., 1966., 56.)
LAMP, LANTERN = (-1880., 1670., 160.), (-1900., 1679., 272.)  # its light, and what it hangs from the vault on
NOOK, LARDER, MID = (-1914., S - 116), (-1638., S - 116), ((W + E) / 2, (S + N) / 2)
POT = (-1584., 2163.)            # over its own small fire, at the end of the hearth
SILL = (E - 116, 1868. + 38, 64.5)


def furnish(dress):
    A = lambda st, p, x, y, z=0., h=0., s=1.: dress.D(st, p, x, y, z, h, s, at=CELL); mx, my = (W + E) / 2, (S + N) / 2
    for st, k in K:
        A(st, ('khearth_', k), *HEARTH[:2], 0, 270); A(st, ('koven_', k), *OVEN[:2], 0, 270); A(st, ('ktable_', k), *TABLE[:2], 0, 270)
        A(st, ('kdresser_', k), mx, N, 0, 180); A(st, ('ksink_', k), -1987, N, 0, 180); A(st, ('kcorner_', k), -1640, N, 0, 180); A(st, ('kwest_', k), W, 1745, 0, 90); A(st, ('kblock_', k), -2078, 1911)
        A(st, ('kherbs_', k), W, 1745, 226, 90); A(st, ('kherbs_', k, 250, 5), -1914, S, 246, 0); A(st, ('knook_', k), -1914, 1464); A(st, ('kpantry_', k), -1638, 1464)
        A(st, ('kchain_', 178.), *TABLE[:2], 430)
    for st, k in (('s0', 0), ('s1', 1), ('s2', 2)): A(st, ('khoop_', k), *TABLE[:2], 252)  # at stage 3 it moves: place()
    A('house_', 'tframe_96_192', E, 1688, 0, 270)  # the way to the servants' hall
    # the walls
    for st, mat in (('s1', 'lime'), ('s23', 'parch')): [A(st, ('kskin_', s, mat, *((118, 170) if st == 's23' else (104, 300))), mx, my) for s in ('x0', 'x1', 'y0', 'y1')]
    for s, hole in (('x0', [(2044, 2164)]), ('x1', [(1628, 1748), (OVEN[1] - 74, OVEN[1] + 74), (HEARTH[1] - 118, HEARTH[1] + 118)]), ('y1', [])):
        at, h, (lo, hi) = dress.side(W, E, S, N, s)
        for a, b in dress.runs(lo + 11, hi - 11, hole, 14):
            A('s1', ('kboards_', round(b - a, 1), 70), *at((a + b) / 2), 34, h); A('s23', ('ktiles_', round(b - a, 1), 84), *at((a + b) / 2), 34, h)
    A('house_', ('kceil_',), mx, my); A('house_', ('kovendoor_',), *DOOR, 270); A('house_', ('kbook_',), *BOOK, 270, .8)  # these two never move, so they are drawn with the room, and what he presses (place()) is only something to press
    # one lantern, between the table and the beds; and a chair somebody has turned to the wall
    A('house_', ('klantern_', False, LANTERN[2]), *LANTERN[:2], 430); A('house_', 'oak_chair', -2074, 2244, 0, 322); A('s123', 'kstool', -1790, 1846)
    # as he finds it
    A('s0', ('khole_',), -1975, 1755, 429); A('s1', ('kpatch_',), -1975, 1755, 429); A('s0', 'drift_m', W, 1736, 0, 90, .95); A('s0', 'drift_s', -2066, N, 0, 180, .6); A('s0', 'snowflat', -1960, 1716, 0, 20, .42)


def place(k):
    import annex_kitchen_props  # its things have to be known to whoever asks how large they are
    L, H = k.L, k.H
    def light(n, r, c, f): L.LIGHTS[n] = H.LIGHTS[n] = (r, c, f)
    light('TM_L_KitchenFire', 203, (1., .60, .31), 5.); light('TM_L_KitchenSmall', 203, (1., .60, .31), 3.); light('TM_L_KitchenLamp', 228, (1., .66, .36), 2.7); light('TM_L_KiDay', 228, (1., .75, .50), 6.); light('TM_L_KitchenLarder', 62, (1., .62, .33), 2.6)
    # a small fire under the pot from the day the house is his; the great one beside it from the first repairs on
    k.V('MoveableStatic/FireplaceWood01Burning', *POT, 5, 270, .62, sw_='l0', id='TM_KitchenEmbers'); [k.V('MoveableStatic/FireplaceWood01Burning', E - 31, HEARTH[1] - 38, 8, 270, sw_=s, id='TM_KitchenBlaze' + s[1:]) for s in ('l1', 'l23')]; k.V('Furniture/CraftingCookingPotSm', *POT, 5, 270, sw_='house', id='TM_KitchenPot')
    k.put('TM_KitchenLight0', 'TM_L_KitchenSmall', -1730, 2025, 100, sw_='l0'); k.put('TM_KitchenLight1', 'TM_L_KitchenFire', -1730, 2025, 100, sw_='l1'); k.put('TM_KitchenLight2', 'TM_L_KitchenFire', -1730, 2025, 101, sw_='l23')  # far enough out to reach the work table and the oven, and not the servants' hall, which has its own
    # the day only gets into the half by the pantry: the hall's fire, the bedchamber's and its own are three already on the walls round the hearth. By day the lamp and what light there is are one, or that half would have four as well: 57 parts of the lamp to 43 of the day
    k.put('TM_KitchenLamp', 'TM_L_KitchenLamp', *LAMP, sw_='winnight'); k.put(None, 'TM_L_KiDay', -1880, 1670, 170, sw_='winday'); k.put(None, 'TM_L_KitchenLarder', LARDER[0] - 24, LARDER[1] + 42, 104, sw_='house'); [k.F(f'flame_ki{i}', *MID, 0, sw_=w) for i, w in enumerate(('l0', 'l1', 'l23'))]
    # two beds, head to head
    k.V('Furniture/CommonBed01', -1914 - 104 + 12, 1510, 0, 90, sw_='house', id='TM_FollowerBed0'); k.V('Furniture/CommonBed01', -1914 + 104 - 12, 1510, 0, 270, sw_='house', id='TM_FollowerBed1')
    # the oven's door, what comes out of it, the book
    k.A('TM_Oven', 'kovendoor', 'Bread Oven', 'Bake in', *DOOR, 270, sw_='house_', hp=('kitchen:1', 0))
    k.put('TM_Recipes', k.base('TM_RecipeBook', 'kbook', 'BOOK'), *BOOK, 270, .8, sw_='house_')
    # this and the book need not always be where he left them (see the report)
    # the hoop over the table: at the last stage it moves
    k.F('khoop', *TABLE[:2], 252, 0, sw_='m3'); k.F('khoop_still', *TABLE[:2], 252, 0, sw_='n3')
    # what rises from the pot while somebody cooks, what lies on the sill, what is carried to the long table: all of it the script's
    k.P('TM_PotSteam', k.base('TM_FX_ksteam', 'ksteam', 'MSTT'), POT[0], POT[1], 34, 0, on=False, wing=True)
    [k.P(f'TM_Bake{i}', k.base(f'TM_BakeBase{i}', f'kbake{i}', 'ACTI', n, verb='Take'), *SILL, 270, on=False, wing=True, hp=('kitchen:3', i)) for i, (n, *_) in enumerate(BAKES)]
    [k.P(f'TM_Meal{i + 1}', k.base(f'TM_MealBase{i}', f'kmeal{i + 1}', 'ACTI', n, verb='Help yourself to'), *LONG, on=False, wing=True, hp=('kitchen:2', i)) for i, (n, _) in enumerate(MEALS)]
    # where somebody stands who cooks: at the pot, and at the table
    k.P('TM_CookSpot0', k.XH, *COOKS[0][:2], 2, COOKS[0][2], wing=True); k.P('TM_CookSpot1', k.XH, *COOKS[1][:2], 2, COOKS[1][2], wing=True)


def things(g):
    rec, V, look = g['rec'], g['V'], g['look']
    msg = lambda id, text, buttons: rec('Message', id, {'Description': text, 'Flags': 'MessageBox', 'MenuButtons': [{'Text': b, 'Conditions': []} for b in buttons]})
    msg('TM_OvenMenu', 'The bricks are warm all the way through. What goes in?', [b for _, b, *_ in BAKES] + ['Nothing today'])
    rec('Book', 'TM_RecipeBook', {**look('kbook'), 'Name': 'What We Eat', 'BookText': BOOKTEXT, 'Type': 'BookOrTome', 'InventoryArt': V('Static', 'HighPolyJournal'), 'Value': 0, 'Weight': 1, 'PickUpSound': V('SoundDescriptor', 'ITMNoteUp'), 'Description': '', 'Teaches': {'$': 'BookTeachesNothing'}, 'Flags': 'CantBeTaken'})


def quests(g):
    import house_spec as HS, house_layout as HL
    V, S = g['V'], g['S']; F = lambda t: V(*t.split('/')); x, y = LONG[:2]
    g['quest'](QUEST, 'Tallowmound: the kitchen', [g['script']('TM_Kitchen', H=HS.HOMEQ, OvenMenu='TM_OvenMenu', Oven='TM_Oven', Steam='TM_PotSteam', Bakes=[f'TM_Bake{i}' for i in range(len(BAKES))],
        Dry=[F(t) for t in DRY], Fresh=[F(t) for t in FRESH], TakesWhat=[DRY.index(t) if t in DRY else 100 + FRESH.index(t) for *_, need, _ in BAKES for t, _, _ in need], TakesMany=[n for *_, need, _ in BAKES for _, n, _ in need], TakesName=[w for *_, need, _ in BAKES for _, _, w in need], TakesOf=[i for i, b in enumerate(BAKES) for _ in b[2]],
        Gives=[F(b[3][0]) for b in BAKES], GivesMany=[b[3][1] for b in BAKES], Meals=[f'TM_Meal{i}' for i in (1, 2, 3)], Plates=[F(p) for _, p in MEALS], Looks=['TM_HeadSeat', 'TM_Seat0', 'TM_Seat1', 'TM_Seat2', 'TM_Seat3', 'TM_Seat4', 'TM_Seat5'],
        TableBits=HL.seen_from((x, y - 100), (x, y), (x, y + 100)), SndDoor=S('chestlid'), SndFire=S('fire'), SndTake=S('take'), SndPlate=S('bowl'))])


# what the oven takes, and what comes out: (what is on the sill, on the button, [(what, how many, what it is called)], (what, how many)). Never worth more than what went in
BAKES = [('Bread', 'Bread: 1 wheat, 1 salt pile', [('Ingredient/Wheat', 1, 'wheat'), ('Ingredient/SaltPile', 1, 'salt')], ('Ingestible/FoodBread01A', 2)),
         ('Sweet Rolls', 'Sweet rolls: 1 wheat, 1 egg, 1 honey', [('Ingredient/Wheat', 1, 'wheat'), ('Ingredient/BirdEgg03', 1, "a chicken's egg"), ('Ingestible/FoodHoney', 1, 'honey')], ('Ingestible/FoodSweetroll', 3)),
         ('Apple Pie', 'Apple pie: 1 wheat, 2 red apples', [('Ingredient/Wheat', 1, 'wheat'), ('Ingestible/FoodApple', 2, 'red apples')], ('Ingestible/FoodPie', 1)),
         ('Honey Nut Treats', 'Honey nut treats: 1 wheat, 2 honey', [('Ingredient/Wheat', 1, 'wheat'), ('Ingestible/FoodHoney', 2, 'honey')], ('Ingestible/FoodHoneyNutTreat', 3)),
         ('Baked Potatoes', 'Baked potatoes: 3 potatoes, 1 salt pile', [('Ingestible/FoodPotato', 3, 'potatoes'), ('Ingredient/SaltPile', 1, 'salt')], ('Ingestible/FoodPotatoesBaked', 2))]
DRY, FRESH = ([*dict.fromkeys(t for *_, need, _ in BAKES for t, _, _ in need if t.startswith(k))] for k in ('Ingredient', 'Ingestible'))
MEALS = [('Breakfast', 'Ingestible/FoodBread01B'), ('the Midday Table', 'Ingestible/FoodVegetableSoup'), ('the Evening Table', 'Ingestible/FoodPheasantCooked')]
LONG = (-2700., 1842., 52.6, 0.)   # the middle of the long table in the great hall
COOKS = ((-1694., 2172., 97.), (-1937., 1852., 90.))
BOOKTEXT = """<p align='center'>WHAT WE EAT</p>

<p align='left'>Whoever cooks, writes.
Whoever eats, says so.
Whoever finds the good knife,
puts it back.

There is always one plate more
than there are people. Do not
ask. Lay it.</p>
[pagebreak]
<p align='left'>BREAD FOR A COLD MORNING

One measure of wheat, one of
salt. Water from the spout,
once it runs clear.
Knead it until you have
forgotten what you were cross
about. Then a little longer.
One hour in the oven. Leave
the door shut. It knows.

If there is the print of a hand
in the flour and it is smaller
than yours, leave it be. It
only wants to help.</p>
[pagebreak]
<p align='left'>SOUP, FOR LATE COMERS

Leeks, a cabbage, whatever the
shelf can spare. Garlic, twice
as much as you think. Let it
stand at the edge of the fire.

It keeps for as long as it has
to. Somebody has always sat up
with it, and nobody has ever
said who.</p>
[pagebreak]
<p align='left'>ROLLS, FOR WHEN IT IS BAD

One wheat, one egg, one honey.
Three rolls. One for you, one
for whoever is crying, one for
the sill, last thing at night.

In the morning the sill is
empty and swept. We have
stopped wondering. We make
three.</p>"""
