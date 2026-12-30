"""Things the castle uses to let him know that it has noticed him (annex_haunt.py says where they are, TM_Haunt.psc when)."""
import math
import numpy as np
import meshlib as M
from meshlib import Mesh, rotx, roty, rotz
from props import prop, R as REG
from castle_props import tongue, candle_, boss
from place_props import lift
from house_props import bx
_BEFORE = set(REG); NECK = 137.5  # where a stone watcher's head sits on its shoulders


def _half(m, head, arm):
    "One half of the stone watcher of castle_props: its body, or its head, turned on its own axis."
    t = REG['warden']()
    for k, L in t.parts.items():
        P, N, U, C = t.get(k); up = P.mean(1)[:, 2] > NECK; g = up if head else ~up
        if g.any(): m.parts.setdefault(k, []).append((P[g], N[g], U[g], C[g]))
    if not head: m.col = list(t.col); m.lathe('dressed', [(11, NECK - 5), (10.5, NECK + 3), (.01, NECK + 4)], 12, c=(0, 1, 0))  # the neck, for when the head has turned
@prop(floor=0)
def watcher(m): "A robed watcher in stone, hood up, holding a candle. The head is a thing of its own."; _half(m, False, True)
def head_(m, deg):
    t = Mesh(); _half(t, True, False); o = np.array([0, 1., 0])
    for k in t.parts: P, N, U, C = t.get(k); R = rotz(deg); m.parts.setdefault(k, []).append(((P - o) @ R.T + o, N @ R.T, U, C))
@prop()
def watcherhead0(m): "Looking to its left."; head_(m, 58)
@prop()
def watcherhead1(m): "Looking straight on."; head_(m, 0)
@prop()
def watcherhead2(m): "Looking to its right."; head_(m, -58)


@prop()
def wakesconce(m):
    "The two candles on a wall plate, not lit."
    t = REG['sconce'](); [m.parts.setdefault(k, []).extend(L) for k, L in t.parts.items() if k != 'flame']
@prop('effect')
def wakeflame(m):
    "The flames for them, and the light they lay on the wall behind. Pale at first sight: these were not lit by anybody."
    t = REG['sconce'](); m.parts['ghostflame'] = list(t.parts['flame'])
    for z, w, a in ((17, 34, 1.), (10, 74, .8)): m.quad('ghostglow', [(-w, 2.2, z - w), (w, 2.2, z - w), (w, 2.2, z + w), (-w, 2.2, z + w)], two=True)


# ---------------------------------------------------------------- a small door in the wall, that nobody remembers
W, H = 74., 168.
def _door(m, deg):
    for x in (-W / 2 - 5, W / 2 + 5): m.box('oakdarkv', (x, 4, H / 2 + 2), (10, 8, H + 4), .8)
    m.box('oakdark', (0, 4, H + 8), (W + 24, 8, 10), .8); m.box('dressed', (0, 5, 1), (W + 20, 12, 2.4), .6)
    m.quad('char', [(-W / 2, .5, 0), (W / 2, .5, 0), (W / 2, .5, H), (-W / 2, .5, H)][::-1], uv=((0, 0), (0, 0), (0, 0), (0, 0)), two=True)  # nothing at all can be seen in there
    t = Mesh(); n = 5; w = W / n
    for i in range(n): t.box('oakdarkv', (w * (i + .5), 0, H / 2), (w - .5, 3.6, H - 1), .5, uvo=(i * 31., i * 7., 0))
    for z in (30, H - 30): t.box('iron', (W * .36, 2.3, z), (W * .72, 1.2, 5), .4); t.box('oakdark', (W / 2, -2.6, z), (W - 6, 2, 9), .5)
    for z in (30, H - 30): [t.lathe('iron', [(1.3, 0), (.9, .9), (.01, 1.2)], 7, c=(x, 2.8, z), R=rotx(-90)) for x in (6, 24, 42)]
    t.lathe('iron', [(4.6, 0), (4.6, .8), (.01, .9)], 12, c=(W - 9, 1.8, 84), R=rotx(-90)); t.tube('iron', [(W - 9 + 5.2 * math.sin(a), 3.4, 80 - 5.2 * math.cos(a)) for a in np.linspace(0, 6.283, 13)[:-1]], .8, 5, closed=True) 
    m.add(t, (-W / 2, 5.4, .5), R=rotz(deg), collide=False); m.col = [bx((0, 4, H / 2), (W / 2 + 10, 4, H / 2))]
@prop(floor=0, hav='wood')
def odddoor(m): "Shut."; _door(m, 0); lift(m, 1.25)
@prop(floor=0, hav='wood')
def odddoor_ajar(m): "Ajar: a hand's breadth or two of dark."; _door(m, 24)


# ---------------------------------------------------------------- small things that are never quite where they were
@prop(floor=0)
def movequeen(m): "A chess queen, black, much too large for the board."; m.lathe('jet', [(3.4, 0), (3.6, 1), (2.6, 2.4), (1.5, 4), (1.2, 9), (1.9, 11), (1.3, 11.8), (2.3, 15), (1.7, 15.4), (.9, 15), (.8, 16.6), (.01, 17.4)], 12); [m.lathe('jet', [(.5, 0), (.01, 1.4)], 5, c=(2. * math.cos(a), 2. * math.sin(a), 15)) for a in np.arange(6) * math.pi / 3]
@prop(floor=0)
def movestub(m): "A saucer with the end of a candle in it. It has been carried about."; m.lathe('iron', [(6, 0), (8.4, 1.6), (8.2, 2), (5.6, .8), (.01, .8)], 14); candle_(m, (0, 0, .8), 2.4, 5, 3, False); m.tube('iron', [(8, 0, 1.6), (12, 0, 3), (12.6, 0, 5.4), (9.4, 0, 5), (8, 0, 1.9)], .6, 5)
@prop(floor=0)
def movebell(m): "A hand bell. The clapper is tied with thread."; m.lathe('gold', [(5, 0), (4.7, .8), (3.6, 3), (3, 6.6), (1.6, 8.2), (.01, 8.6)], 14); m.lathe('oakdark', [(.9, 8.4), (1.3, 10), (1, 13), (1.5, 15.4), (.01, 16.4)], 9)
@prop(floor=0)
def movebook(m):
    "A book lying open, face up, at the same page."
    for s in (-1, 1): m.box('velvet', (s * 7.2, 0, .4), (14, 20, .8), .2); X = np.linspace(0, 13.4, 6); Z = 1.9 + 1.1 * np.sin(np.clip(X / 6, 0, 1) * math.pi * .8); [m.quad('parch', [(s * a, -9.2, za), (s * b, -9.2, zb), (s * b, 9.2, zb), (s * a, 9.2, za)][::s], uv=None, two=True) for a, b, za, zb in zip(X, X[1:], Z, Z[1:])]
    m.box('parch', (0, 0, 1.4), (27, 18.4, 1.6), .1); m.tube('red', [(1, 9, 3), (1.4, 2, 3.2), (1, -9.4, 2.8), (1.6, -13, .5)], .4, 4)
@prop(floor=0)
def movespool(m): "A spool of red thread, and a little of the thread, which goes off somewhere and stops."; m.lathe('oak', [(3, 0), (3, .9), (1.6, 1.5), (1.6, 5.5), (3, 6.1), (3, 7), (.01, 7)], 12); m.lathe('red', [(2.5, 1.5), (2.7, 3.5), (2.5, 5.5)], 12, caps=False); m.tube('red', [(2.6, 0, 3), (5, 2, .3), (11, -1, .3), (18, 5, .3), (23, 3, .3), (31, 9, .3)], .28, 3)


OWN = {k for k in REG if k not in _BEFORE}
