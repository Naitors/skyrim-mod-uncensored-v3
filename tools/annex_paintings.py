"""Twelve paintings on walls that were bare (the pictures: tools/paintings/; frames, plates and canvases: annex_paintings_props.py).

Frame, plate and canvas are melted into the furniture they hang by, on the same sheet, so they are not one draw call more. Three of them change:
    castle         shows the stage the hall is in: one canvas for each of s0, s1, s2, s3, so it changes when the hall does, while he is out
    longtable      }  something small is different, seldom and behind his back: their canvases are two of the things TM_Haunt moves (annex_haunt.MOVED),
    winterforest   }  under its rules, and at most one of them in three days
What he points at is an unseen shape in front of each, with the title for its name. Pressing it says one line (TM_Paintings.psc). In the ruin some hang crooked,
and two are still in their sacking."""
import math
import castle as C
import annex_paintings_props as P
QUEST = 'TM_PaintingsQuest'; D = C.DECK; W, E, S, N = C.HX0, C.HX1, C.HY0, C.HY1
STEP = (C.DECK - 400) / 400.; UP = 306.              # how steep the two side flights are, and how far along them the two paintings on the stair hang
_stair = lambda s: (C.HCX + s * (180 + UP), S, 400 + UP * STEP, 0)
# where: x, y, the floor, heading; how high the middle of the canvas is over that floor; how large; with whose furniture it is drawn (dress.D: at)
PLACES = {
    'castle': (E, 1984, D, 270, 120, 1., 'ue2'), 'northmap': (E, 1711, D, 270, 120, 1., 'ue2'), 'iceship': (E, 1084, D, 270, 120, 1., 'ue0'),     # the gallery. No lamp reaches the one in the middle, so that is the palest of the twelve
    'constellations': (-2622, C.HOUSE['O'][2], 1500, 0, 125, 1., 'o'),                                                                           # the observatory, beside the stove: the one place where he can compare it. None hangs in the great hall: every bare wall there has a column before it
    'aurora': (-1711, C.HOUSE['LQ'][2], 0, 0, 125, 1., 'lq'),                                                                                    # over the bath, by the fire: of all twelve it is the hardest to see in the dark
    'stag': (*_stair(-1), 122, 1., 'um0'), 'ownchoice': (*_stair(1), 122, 1., 'um0'),                                                            # the stair, one on each flight
    'stormsea': (-1075, C.HOUSE['SV'][3], 0, 180, 120, 1., 'sv'),                                                                                 # the servants' hall: their fire falls on it, and it is a dark one. That room can't have one more piece of its own, so none of the two that change
    'frozensea': (C.HOUSE['BH'][1], -672, 0, 270, 120, 1., 'bh'),                                                                                 # the bath, by the way in. No lamp reaches that wall, so a pale one
    'longtable': (C.HOUSE['WL'][1], 537, 0, 270, 120, 1., 'wl'), 'emptythrone': (C.HOUSE['CR'][1], 3408, 0, 270, 125, 1., 'cr'), 'winterforest': (-2148, C.HOUSE['ST'][3], 0, 180, 122, .9, 'st')}
ROOM = {'aurora': 1, 'longtable': 5, 'emptythrone': 4, 'winterforest': 2}                                 # which of the six rooms, for those whose panelling comes with the room
PANEL = {'castle': 112, 'iceship': 112, 'aurora': 112, 'emptythrone': 112, 'northmap': 112}; CAP = 7.4  # how high the panelling behind it is, once it is there, and how far it stands out
CROOKED = {'castle': -2.4, 'iceship': 4.2, 'stormsea': -4.6, 'aurora': -5.5, 'stag': 3.4, 'frozensea': -3.2, 'emptythrone': 5.}   # as he finds them
SACK = {'northmap': (E, 1716, D, 270), 'constellations': (-2622, C.HOUSE['O'][2], 1500, 0)}                  # as he finds these: x, y, z, heading
CHANGES = ('longtable', 'winterforest'); DEEP = {'winterforest': 7.6, 'longtable': 7.6, 'stormsea': 1.6}     # a canvas that is a thing of its own can't step forward when the panelling comes: its frame is as deep as that from the start. And the servants have plaster on their wall
SAY = {'castle': "It's a good likeness. It always is.", 'stormsea': 'The frame is dry. You check anyway.', 'iceship': 'Somebody has left a lantern on for her.', 'aurora': 'Green, and no sound at all. The stone has seen it before.',
       'constellations': 'Cleaned once. Whoever did it stopped at the clouds.', 'stag': "It has heard you on the stairs. It's thinking it over.", 'ownchoice': "The light's on, and there's a chair. Nobody has come to sit in it.",
       'longtable': 'The cheese has been started. Nobody admits to it.', 'northmap': 'The paper goes further north than anybody did.', 'frozensea': "Closed for winter. It doesn't say which one.", 'emptythrone': "The cloth is still warm, you'd swear. It's only paint.",
       'winterforest': 'One set of footprints. You count them again.'}
SACKED = 'A Picture in Sacking', "Sacking and string. It'll hang when there is a wall fit for it."
def title(n): from paintings import sheet; return sheet.of(n).TITLE
def tall(n): return 'wide' if P.sheets.size(n)[0] > P.sheets.size(n)[1] else 'high'


def states(n):
    "[(the switch it is there with, its frame and canvas)]: every stage it hangs, once. The room's own switches where the panelling behind it comes with the room."
    off, foot, roll = CAP + .1, PANEL.get(n, 0) - PLACES[n][4], CROOKED.get(n, 0.); bare, dressed = ('painting', n, 0, DEEP.get(n, 0.), None, 0.), ('painting', n, 0, off, foot, 0.)
    if n in CHANGES: q = ('painting', n, None, DEEP.get(n, 0.), None, 0.); return [('house_', q)] if n not in ROOM else [(f'{k}{ROOM[n]}_', q) for k in ('dark', 'lit')]
    if n in ROOM: i = ROOM[n]; return [(f'dark{i}_', (*bare[:5], roll)), (f'early{i}_', bare), (f'home{i}_', dressed)]
    if n == 'castle': return [('s0', (*bare[:5], roll)), ('s1', ('painting', n, 1, 0., None, 0.)), *((f's{k}', ('painting', n, k, off, foot, 0.)) for k in (2, 3))]
    if n not in PANEL: return ([] if n in SACK else [('s0', (*bare[:5], roll))]) + [('s123', bare)]
    return ([] if n in SACK else [('s0', (*bare[:5], roll))]) + [('s1', bare), ('s23', dressed)]
# two candles on a wall plate next to those that hang far from every lamp
STAIR = UP - 68; PLATE = C.DECK + 68; CANDLES = [('s123', 'sconce', C.HCX - 180 - STAIR, S, PLATE, 0, 'um0'), ('s123', 'sconce', C.HCX + 180 + STAIR, S, PLATE, 0, 'um0'), ('s123', ('sconce_', 1), -2688, C.HOUSE['O'][2], 1650, 0, 'o'), ('s123', 'sconce', C.HOUSE['BH'][1], -592, 152, 270, 'bh'), ('lit5_', ('sconce_', 5), -3645, C.HOUSE['WL'][3], 186, 180, 'wl')]
# and where the game can take one more lamp on that wall (never more than three: checks/glow.py), those candles really light it: which light, how much smaller, where. The one in the still-room only after dark,
# from the second stage on, like the lamps high up in the hall (annex_haunt.NIGHTLAMPS), because by day that wall has its three. For stag, northmap, longtable and frozensea there is no room for any
LAMP = 130, (1., .66, .34), 3.; LAMPS = [(1., -2688, C.HOUSE['O'][2] + 24, 1668), (.72, C.HCX + 180 + STAIR, S + 22, PLATE + 17)]; NIGHTLAMPS = 11; NIGHTLAMP = -2090, C.HOUSE['ST'][3] - 22, 193
def furnish(d):
    for st, q, x, y, z, h, at in CANDLES: d.D(st, q, x, y, z, h, at=at)
    for n, (x, y, z, h, up, s, at) in PLACES.items():
        for st, q in states(n): d.D(st, q, x, y, z + up, h, s, at=at)
        if n in SACK: d.D('s0', ('wrapped', n), *SACK[n], at=at)
def moved():
    "For annex_haunt.MOVED: the first is the canvas as it was painted, the second the other one. Each lies where its frame is."
    out = {}
    for n in CHANGES:
        x, y, z, h, up, s, _ = PLACES[n]; a = math.radians(h); o, q = DEEP.get(n, 0.) * s, P.ASIDE * s; at = [(x + math.sin(a) * o - math.cos(a) * e, y + math.cos(a) * o + math.sin(a) * e, z + up) for e in (0, q)]
        out[n] = [(*p, h, f'pic_{n}{j}', s) for j, p in enumerate(at)]
    return out
def place(k):
    k.L.LIGHTS['TM_L_Picture'] = k.H.LIGHTS['TM_L_Picture'] = LAMP
    for s, x, y, z in LAMPS: [k.put(None, 'TM_L_Picture', x, y, z + d, 0, s, sw_=w, new=True) for w, d in (('l1', 0), ('l23', 1))]
    k.L.put(f'TM_HighLamp{NIGHTLAMPS - 1}', 'TM_L_Picture', *NIGHTLAMP, 0, 1., False, True, wing=True, new=True)
    for i, (n, (x, y, z, h, up, s, _)) in enumerate(PLACES.items()):
        k.put(f'TM_Pic_{n}', k.base(f'TM_PicBase_{n}', 'pichand_' + tall(n), 'ACTI', title(n), verb='Look at'), x, y, z + up, h, s, sw_='s123' if n in SACK else 'house_', hp=('paintings:0', i), new=True)
    for i, (n, q) in enumerate(SACK.items()): k.put(f'TM_PicSack{i}', k.base('TM_PicSackBase_' + tall(n), 'pichand_sack_' + tall(n), 'ACTI', SACKED[0], verb='Look at'), *q, sw_='s0', hp=('paintings:0', len(PLACES)), new=True)
def quests(g): import house_spec as HS; g['quest'](QUEST, 'Tallowmound: twelve paintings', [g['script']('TM_Paintings', H=HS.HOMEQ, Say=[SAY[n] for n in PLACES] + [SACKED[1]])])


def picture(out, w=2400):
    "All twelve as they come from the build, framed and with their plates, in three rows of four on one plain wall, evenly lit."
    import os, tempfile
    import numpy as np, meshlib as M, render
    from PIL import Image
    O = ('castle', 'iceship', 'longtable', 'stormsea', 'frozensea', 'northmap', 'aurora', 'winterforest', 'constellations', 'stag', 'emptythrone', 'ownchoice'); W = [P.outer(n)[0] * 2 for n in O]; sc = render.Scene(); t = tempfile.mkdtemp(); z = 0.; full = 0.
    for r in range(3):
        I = range(r * 4, r * 4 + 4); gap = 14.; x = (sum(W[i] for i in I) + 3 * gap) / 2; full = max(full, 2 * x + 2 * gap); h = max(P.outer(O[i])[1] for i in I) + 9; z -= h
        for i in I:
            m = M.Mesh(O[i]); P.painting(m, O[i], 3 if O[i] == 'castle' else 0); m.bake(dist=70); [L.__setitem__(slice(None), [(p, n, u, np.minimum(c, 1.)) for p, n, u, c in L]) for L in m.parts.values()]; f = f'{t}/{i}.nif'; open(f, 'wb').write(m.to_nif()); sc.add(f, (x - W[i] / 2, 0, z)); os.remove(f); x -= W[i] + gap
        z -= h
    m = M.Mesh('wall'); m.quad('lime', [(full, -.1, z - 60), (-full, -.1, z - 60), (-full, -.1, 60), (full, -.1, 60)], uv=None); f = f'{t}/wall.nif'; open(f, 'wb').write(m.to_nif()); sc.add(f); os.remove(f); os.rmdir(t)
    sc.amb = np.array([1., 1., 1.]); sc.six = [sc.amb * .9, sc.amb * .72, sc.amb * .5]; sc.game = np.zeros(3), np.zeros(3), 1e8, 2e8, 1, 0; sc.light((full * .4, 420, 260), np.array([.42, .40, .36]), 1500); sc.bake(); k = 2; n = 16; h = int(round(w * -z / full / n)) * n; im = Image.new('RGB', (w, h)); d = full / w * h / n
    for i in range(n): q = -(i + .5) * d; im.paste(sc.view((0, 900, q), (0, 0, q), w=w * k, h=h // n * k, ortho=full).resize((w, h // n), Image.LANCZOS), (0, i * h // n))  # strip by strip: all at once is more than fits in memory
    im.save(out, quality=93)
if __name__ == '__main__': import sys, layout; picture(sys.argv[1])
