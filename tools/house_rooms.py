"""What each of the six rooms holds, and what nobody else in the house would own. Imported by house_props.py.
Things to reach for get a generous hull; everything small is one mesh per shelf, so a room full of belongings is a handful of draws."""
import math
import numpy as np
import props as P, meshlib as M
from meshlib import Mesh, rotx, roty, rotz
from props import prop
from house_props import bx, card, cloth, drape, fx, heightfield, cup, handle, bottle, book_, plank, ring, circ, rng, I3, pool, fl

def ball(m, mat, c, r, n=10, s=(1, 1, 1)):
    k = 7 if not M.TOL else 3 if r < .5 else 5 if r < 2 else 7; m.lathe(mat, [(max(.01, r * s[0] * math.sin(t)), -r * s[2] * math.cos(t)) for t in np.linspace(0, math.pi, k)], n, c=c, caps=False)
def bracketshelf(m, w, d=16, z=0., mat='boards', lip=0):
    m.box(mat, (0, d / 2, z - 1.4), (w, d, 2.8), .4); [plank(m, 'timber', (x, 1, z - 15), (x, d - 2, z - 2.8), 3.4, 2.6, up=(1, 0, 0)) for x in (-w * .36, w * .36)]
    if lip: m.box('timber', (0, d - .6, z + lip / 2), (w, 1.2, lip), .3)
def reach(m, w, d, h, y0=0., z0=0.): m.hull([(x, y, z) for x in (-w / 2, w / 2) for y in (y0, y0 + d) for z in (z0, z0 + h)])
def paper(m, name, w, h, frame=None, nail=True):
    if frame: [m.box(frame, c, s, .5) for c, s in (((0, 1.4, h / 2 + 2), (w + 8, 2.8, 4)), ((0, 1.4, -h / 2 - 2), (w + 8, 2.8, 4)), ((w / 2 + 2, 1.4, 0), (4, 2.8, h + 4)), ((-w / 2 - 2, 1.4, 0), (4, 2.8, h + 4)))]
    card(m, name, w, h, (0, 1.6, 0), thick=.5 if not frame else 0)
    if nail: m.lathe('iron', [(.9, 1.6), (.8, 2.4), (.01, 2.9)], 7, c=(0, 0, h / 2 - 1.6), R=rotx(-90))
    reach(m, w + 8, 5, h + 8, -1, -h / 2 - 4)
def P_(name, *a, **k):
    def g(m): paper(m, *a, **k)
    g.__name__ = name; prop(hav='wood' if k.get('frame') else 'cloth')(g)
P_('paper_invoice', 'invoice', 26, 34); P_('paper_invoice_paid', 'invoice_paid', 26, 34); P_('paper_contract', 'contract', 34, 42, frame='timber', nail=False); P_('paper_contract_signed', 'contract_signed', 34, 42, frame='timber', nail=False)
P_('paper_order', 'order', 24, 30); P_('paper_order_signed', 'order_signed', 24, 30); P_('paper_lease', 'lease', 24, 30); P_('paper_lease_framed', 'lease_signed', 26, 32, frame='gold', nail=False); P_('paper_damp', 'damp', 24, 30); P_('sampler', 'sampler', 24, 24, frame='timber', nail=False)
P_('rules_amended', 'rules', 28, 36)


# ---------------------------------------------------------------- the smithy
@prop(floor=0)
def house_bloomery(m):
    "Smelter: a squat clay stack with a mouth at knee height and a bellows. Front +y, back y=0. 96 wide, 74 deep, 150 high."
    m.lathe('brick', [(42, 0), (42, 10), (39, 14), (36, 60), (28, 96), (20, 128), (19, 150), (13, 150), (13, 120), (.01, 118)], 18, c=(0, 38, 0)); [m.lathe('iron', [(r, z - 3), (r + 1.4, z - 2.6), (r + 1.4, z + 2.6), (r, z + 3)], 18, c=(0, 38, 0), caps=False) for r, z in ((38.6, 30), (31, 88))]
    m.box('blocks', (0, 70, 12), (52, 22, 24), 2); m.box('char', (0, 73.6, 42), (24, 3, 22), 1.5); m.box('coal', (0, 74.6, 36), (20, 3, 8), 1); [m.box('trim', c, s, 1.2) for c, s in (((-16, 74, 40), (8, 8, 34)), ((16, 74, 40), (8, 8, 34)), ((0, 74, 58), (40, 8, 8)))]
    m.box('timber', (52, 44, 34), (14, 46, 4), 1); m.box('fur', (52, 44, 40), (13, 40, 9), 3); m.box('timber', (52, 44, 46), (14, 46, 3), 1); m.tube('iron', [(46, 40, 40), (34, 40, 36)], 2, 8); m.box('timber', (52, 44, 16), (10, 34, 32), 1); m.col = [bx((0, 38, 60), (36, 36, 60)), bx((0, 70, 12), (26, 11, 12)), bx((52, 44, 24), (8, 24, 24))]


@prop(floor=0, hav='wood')
def house_trapbench(m):
    "Her bench: thick, scarred, a vice at one end, half a trap in pieces along the back. Top z=56, 140 x 52. Press or bring a part."
    for i in range(3): m.box('timber', (0, 9 + i * 17, 53), (140, 16.4, 6), .8)
    for x in (-60, 60):
        for y in (8, 44): m.box('timber', (x, y, 25), (9, 9, 50), .8)
    m.box('boards', (0, 27, 13), (124, 38, 3), .5); m.box('iron', (56, 46, 62), (12, 14, 10), 1); m.box('iron', (56, 58, 62), (12, 5, 10), 1); m.tube('iron', [(56, 58, 62), (56, 70, 62)], 1.5, 8); m.tube('iron', [(48, 69, 62), (64, 69, 62)], .8, 6)
    ring(m, 'iron', 9, 1.2, 57.4, (-38, 22), 20); [m.box('iron', (-38 + math.cos(a) * 11, 22 + math.sin(a) * 11, 57.4), (3.4, 2.4, 2.4), .3, R=rotz(math.degrees(a))) for a in np.arange(10) * .628]
    [m.tube('iron', [(x, 10, 57), (x + 1.5, 32, 57.4)], .8, 6) for x in (-8, -3, 3)]; m.box('char', (16, 20, 56.6), (26, 20, 1), .3); [m.box('iron', (8 + i * 5, 20 + (i % 3) * 4, 58), (2.4, 2.4, 2), .4) for i in range(4)]; [m.add(P.candle_on(3), (62, 12, 56), collide=False)]
    m.col = [bx((0, 26, 52), (70, 27, 5)), bx((-60, 26, 24), (6, 24, 24)), bx((60, 26, 24), (6, 24, 24)), bx((56, 54, 62), (8, 16, 7))]


@prop(hav='wood')
def toolwall(m):
    "Tools on pegs, their outlines painted behind them. Half the tools are gone. 120 x 74, middle at the origin, back y=0."
    m.box('timber', (0, .8, 0), (124, 1.6, 78), .4); card(m, 'outlines', 118, 72, (0, 1.9, 0))
    def tool(i, f): x = 59 - (56 + i * 74 + 16) / 512 * 118; z = 36 - (40 + (i % 2) * 18) / 512 * 72; m.tube('iron', [(x, 1.6, z + 3), (x, 6, z + 4)], .6, 5); m.tube('timber', [(x, 4, z - 4), (x, 4, z - 44)], 1.1, 7); f(x, z)
    tool(0, lambda x, z: m.box('iron', (x, 4, z - 2), (12, 5, 6), .8)); tool(3, lambda x, z: m.box('iron', (x, 4, z - 2), (9, 6, 9), 1)); tool(4, lambda x, z: m.tube('iron', [(x - 5, 4, z + 2), (x, 4, z - 6), (x + 5, 4, z + 2)], .9, 6))


@prop(floor=0, hav='wood')
def pallet(m):
    "Two planks deep, and a fleece with a dent in it the size of somebody. 74 wide (x), 146 long (y)."
    for i in range(5): m.box('boards', (-29 + i * 14.6, 0, 9), (13.6, 146, 3.4), .5)
    for y in (-58, 0, 58): m.box('timber', (0, y, 3.6), (72, 9, 7), .8)
    dent = lambda x, y: 3.2 * math.exp(-((x / 15) ** 2 + (y / 48) ** 4)) + 2.2 * math.exp(-((x / 11) ** 2 + ((y - 58) / 10) ** 2)); edge = lambda x, y: max(0, 1 - ((abs(x) / 35) ** 6 + (abs(y) / 71) ** 8)) ** .5
    heightfield(m, 'fleece', np.linspace(-35, 35, 17), np.linspace(-71, 71, 33), lambda x, y: 10.4 + 6.6 * edge(x, y) - dent(x, y) + .5 * math.sin(x * .9) * math.sin(y * .7)); m.col = [bx((0, 0, 7), (37, 73, 7))]


def trapmodel(m, k):
    m.box('timber', (0, 0, .7), (13, 9, 1.4), .3)
    if k == 0: [m.tube('timber', [(s * 5, 0, 1), (s * 5, 0, 13)], .6, 6) for s in (-1, 1)]; m.tube('timber', [(-6, 0, 13), (6, 0, 13)], .6, 6); m.tube('iron', [(0, 0, 13), (1.6, 0, 6)], .35, 5); m.sdf('iron', lambda p: np.maximum(np.abs(p[..., 1]) - .25, np.maximum(np.hypot(p[..., 0] - 2, p[..., 2] - 6) - 4, 5.4 - p[..., 2])), (-3, -.6, 1), (7, .6, 7), .4)
    if k == 1: [m.lathe('iron', [(.45, 1.4), (.35, 6), (.01, 8)], 6, c=(-4.6 + i * 2.3, (j - .5) * 4, 0)) for i in range(5) for j in range(2)]
    if k == 2: m.box('rough', (0, -2.6, 5.6), (12, 2.4, 9), .3); [m.tube('timber', [(-4 + i * 2, -1.4, 4 + j * 3), (-4 + i * 2, 2.6, 4 + j * 3)], .28, 5) for i in range(5) for j in range(2)]
    if k == 3: m.lathe('gold', [(3, 9), (3.4, 11.6), (2.8, 11.6), (2.4, 9.6), (.01, 9.4)], 12); [m.tube('iron', [(s * 3, 0, 11), (s * 5.6, 0, 11), (s * 5.6, 0, 1)], .3, 5) for s in (-1, 1)]; m.lathe('jet', [(2.6, 1.5), (.01, 1.6)], 12, c=(0, 1, 0), caps=False)
    if k == 4: [m.box('rough', (s * 5.4, 0, 6.6), (2.2, 5, 11), .3) for s in (-1, 1)]; m.box('rough', (0, 0, 12.6), (13, 5, 2), .3); [m.tube('iron', [(x, 0, 5), (x, 0, 12)], .3, 5) for x in (-3.3, -1.1, 1.1, 3.3)]; [m.tube('iron', [(-4.3, 0, z), (4.3, 0, z)], .3, 5) for z in (6, 9)]
    m.hull([(x, y, z) for x in (-6.5, 6.5) for y in (-4.5, 4.5) for z in (0, 13)])
for _k in range(5):
    def _g(m, k=_k): "One of the five, the length of a hand."; trapmodel(m, k)
    _g.__name__ = f'trapmodel{_k}'; prop('clutter', 'wood', 1, floor=0)(_g)


def sourface(m, mat, c, r):
    "A small sour face looking along +y: heavy brows, a long nose, a mouth that has just been told the price."
    c = np.array(c, float); q = lambda x, y, z: c + np.array([x, y, z]) * r
    m.sdf(mat, lambda p: np.sqrt(((p[..., 0] - c[0]) / .92) ** 2 + ((p[..., 1] - c[1]) / .62) ** 2 + ((p[..., 2] - c[2]) / 1.2) ** 2) - r, c - r * np.array([1.05, .75, 1.35]), c + r * np.array([1.05, .75, 1.35]), r / 9)
    for s in (-1, 1):
        m.tube(mat, [q(s * .1, .62, .30), q(s * .38, .62, .47), q(s * .72, .40, .40)], [r * .15, r * .17, r * .08], 7); m.lathe('char' if mat != 'gold' else 'jet', [(.1 * r, 0), (.01, .05 * r)], 8, c=q(s * .33, .555, .20), R=rotx(-90), caps=False); m.tube(mat, [q(s * .16, .60, .02), q(s * .44, .58, -.26), q(s * .52, .50, -.62)], [r * .07, r * .11, r * .06], 6); m.tube(mat, [q(s * .86, .0, .30), q(s * .98, .0, .04), q(s * .84, .0, -.18)], r * .1, 6)
    m.tube(mat, [q(0, .58, .42), q(0, .78, .06), q(0, .86, -.14), q(0, .62, -.22)], [r * .10, r * .14, r * .19, r * .07], 8); m.tube('char' if mat != 'gold' else 'jet', [q(-.36, .52, -.70), q(-.16, .60, -.53), q(.16, .60, -.53), q(.36, .52, -.70)], r * .045, 6); m.tube(mat, [q(-.26, .54, -.80), q(0, .62, -.68), q(.26, .54, -.80)], r * .10, 7)
@prop('clutter', 'wood', 1, floor=0)
def trapmodel5(m): "The sixth: a lump of wax, with a sour expression begun on it."; sourface(m, 'wax', (0, 0, 7), 5.4); m.lathe('wax', [(5, 0), (4.6, 1.6), (.01, 1.8)], 12); m.hull([(x, y, z) for x in (-5.5, 5.5) for y in (-4, 5) for z in (0, 13)])
@prop(hav='metal')
def knocker(m):
    "The sixth item. A small sour bronze face with a ring in its mouth. Middle at the origin, back y=0."
    m.lathe('gold', [(12, 0), (12, 1.2), (10.4, 2), (.01, 2)], 22, R=rotx(-90)); sourface(m, 'gold', (0, 2.4, .6), 7.6); m.tube('gold', [(math.sin(a) * 6.4, 8.4 + .2 * math.cos(a), -9.6 - math.cos(a) * 6.4) for a in np.linspace(0, 2 * math.pi, 21)[:-1]], .8, 7, closed=True); reach(m, 28, 14, 34, 0, -20)


def smallshelf(m, w, d=16): bracketshelf(m, w, d, lip=1.6); m.col = [bx((0, d / 2, -1.4), (w / 2, d / 2, 1.6)), bx((0, d - .6, .8), (w / 2, .8, 1))]
for _w in (64, 96, 130):
    def _g(m, w=_w): "A bracket shelf with a lip. Its top is the origin."; smallshelf(m, w)
    _g.__name__ = f'bshelf_{_w}'; prop(hav='wood')(_g)


for _k in range(4):
    def _g(m, k=_k):
        "The sum, chalked on the wall by her corner. 60 x 60."
        m.sdf('lime', lambda p: np.sqrt((p[..., 0] / 34) ** 4 + (p[..., 2] / 33) ** 4) ** .5 * 6 - 6 + np.abs(p[..., 1]) * 2.4 + .4 * np.sin(p[..., 0] * .5) * np.sin(p[..., 2] * .4), (-42, -2, -40), (42, 4, 40), 2.4); card(m, f'sum{k}', 56, 56, (0, 3.3, 0))
    _g.__name__ = f'sum{_k}'; prop('static', 'stone')(_g)


@prop(floor=0, hav='wood')
def quenchtrough(m):
    "A stone trough of very cold water. 78 x 34 x 34."
    m.box('blocks', (0, 0, 15), (78, 34, 30), 2); [m.box('trim', c, s, 1) for c, s in (((0, 15, 32), (80, 6, 6)), ((0, -15, 32), (80, 6, 6)), ((37, 0, 32), (6, 30, 6)), ((-37, 0, 32), (6, 30, 6)))]; m.quad('water', [(-34, -12, 32), (34, -12, 32), (34, 12, 32), (-34, 12, 32)], uv=((0, 0), (.7, 0), (.7, .3), (0, .3))); m.col = [bx((0, 0, 17), (40, 18, 17))]
@prop(floor=0)
def coalheap(m):
    g = rng(50)
    for i in range(70): r = 26 * g.random() ** .7; a = g.uniform(0, 6.28); h = max(0, 18 - r * .66); s = g.uniform(3, 7); m.box('char', (math.cos(a) * r, math.sin(a) * r, h * g.uniform(.3, 1) + 1.4), (s, s * .8, s * .7), 0 if M.TOL and i % 3 else .8, R=rotz(g.uniform(0, 90)) @ rotx(g.uniform(0, 60)))
    m.col = [bx((0, 0, 7), (20, 20, 7))]
@prop('effect')
def coalglow(m): "A flat ember glow to lie over any bed of coals."; m.quad('emberglow', [(-14, -9, 0), (14, -9, 0), (14, 9, 0), (-14, 9, 0)], two=True); m.quad('glow', [(-22, 0, -4), (22, 0, -4), (22, 0, 22), (-22, 0, 22)], two=True)


# ---------------------------------------------------------------- the bedchamber and the cupboard
@prop(floor=0, hav='wood')
def house_wardrobe(m):
    "Two doors, a drawer under. 96 wide, 40 deep, 168 high. Back y=0."
    m.box('timber', (0, 19, 6), (98, 40, 12), 1.2); m.box('boards', (0, 18, 86), (92, 34, 152), .8); m.box('timber', (0, 20, 165), (102, 44, 8), 1.6)
    for s in (-1, 1): m.box('boards', (s * 22.4, 36, 96), (42, 3, 118), .8); [m.box('timber', (s * 22.4, 38, z), (34, 1.6, 5), .4) for z in (52, 96, 140)]; [m.box('timber', (s * 22.4 + t * 16, 38, 96), (5, 1.6, 92), .4) for t in (-1, 1)]; m.tube('gold', [(s * 4.4, 38, 92), (s * 4.4, 41, 96), (s * 4.4, 38, 100)], .7, 6); m.box('timber', (s * 46, 19, 86), (5, 38, 150), .8)
    m.box('timber', (0, 36.6, 25), (86, 3, 18), .8); [ball(m, 'gold', (s * 22, 39.4, 25), 1.6) for s in (-1, 1)]; m.col = [bx((0, 19, 84), (49, 20, 84))]
@prop(floor=0, hav='wood')
def bedside(m):
    "A small table with a drawer, top z=46. 34 x 32."
    m.box('boards', (0, 16, 44), (34, 32, 4), .7); m.box('timber', (0, 16, 35), (29, 27, 14), .6); m.box('boards', (0, 30, 35), (22, 1.4, 9), .4); ball(m, 'gold', (0, 31.6, 35), 1.2); [m.box('timber', (s * 13, 16 + t * 11.6, 14), (3.4, 3.4, 28), .4) for s in (-1, 1) for t in (-1, 1)]; m.box('boards', (0, 16, 10), (27, 25, 2), .4); m.col = [bx((0, 16, 23), (17, 16, 23))]
@prop(floor=0, hav='metal')
def brazier(m):
    "An iron basket of coals on three legs, 74 high. Coals at z=68."
    m.lathe('iron', [(8, 50), (17, 56), (20, 66), (21, 74), (19.6, 74), (18, 66), (0, 60)], 14); [m.tube('iron', [(math.cos(a) * 15, math.sin(a) * 15, 60), (math.cos(a) * 11, math.sin(a) * 11, 28), (math.cos(a) * 21, math.sin(a) * 21, 0)], 1.5, 5) for a in (.5, 2.6, 4.7)]; ring(m, 'iron', 12.4, .9, 30); g = rng(51)
    for i in range(26): a, r = g.uniform(0, 6.28), 15 * g.random() ** .6; m.box('coal', (math.cos(a) * r, math.sin(a) * r, 67 + g.uniform(0, 4)), (6, 5, 4), 0 if M.TOL and i % 2 else .8, R=rotz(g.uniform(0, 90)))
    m.col = [bx((0, 0, 37), (17, 17, 37))]
@prop('effect', sway=3.7)
def brazierfire(m):
    for a in (0, 60, 120): c, s = math.cos(math.radians(a)) * 13, math.sin(math.radians(a)) * 13; m.quad('flame', [(-c, -s, -3), (c, s, -3), (c, s, 26), (-c, -s, 26)], two=True)
    m.quad('emberglow', [(-19, -19, 1), (19, -19, 1), (19, 19, 1), (-19, 19, 1)], two=True)
@prop(hav='metal')
def brassbell(m):
    "A brass bell on a hook, about a hand high. Hangs from the origin, hook in the wall at y=0."
    m.box('timber', (0, 1.4, 2), (13, 2.8, 20), .6); m.tube('iron', [(0, 2, 6), (0, 9, 6.6), (0, 11, 3.4)], .8, 6); m.lathe('gold', [(1.6, 0), (3.6, -1), (4.6, -5), (5.2, -10), (7.4, -13.4), (7.8, -14.6), (6.6, -14.6), (4.4, -10), (3.6, -4), (.01, -2)], 18, c=(0, 11, 2)); m.tube('iron', [(0, 11, -8), (0, 11, -15)], .5, 5); ball(m, 'iron', (0, 11, -14.6), 1.5); m.tube('fur', [(0, 11, -16), (.4, 11, -30)], .6, 5); m.hull([(x, y, z) for x in (-10, 10) for y in (0, 21) for z in (-31, 12)])
@prop(hav='wood')
def shutterview(m):
    "A shutter somebody painted a view on. 78 x 86, middle at the origin."
    m.box('timber', (0, 1.4, 0), (86, 2.8, 94), .8); card(m, 'shutter', 76, 84, (0, 3.2, 0)); [m.box('timber', (0, 3.4, s * 45), (88, 5, 6), .8) for s in (-1, 1)]; m.box('timber', (0, 4, -50), (92, 10, 4), .8); [m.box('iron', (s * 40, 4, z), (12, 1, 4), .3) for s in (-1, 1) for z in (-28, 28)]
@prop(floor=0, hav='wood')
def traytable(m):
    "A little table with a tray on it, for whatever is in his pockets. Top z=54, and a lip."
    m.lathe('timber', [(13, 0), (12, 2), (3, 6), (2.6, 46), (6, 50), (.01, 50)], 12); m.box('boards', (0, 0, 52), (46, 32, 3.4), .6); [m.box('timber', c, s, .4) for c, s in (((0, 15.4, 55), (46, 1.4, 4)), ((0, -15.4, 55), (46, 1.4, 4)), ((22.4, 0, 55), (1.4, 30, 4)), ((-22.4, 0, 55), (1.4, 30, 4)))]; m.box('velvet', (0, 0, 54), (43, 29, .5), .1); m.col = [bx((0, 0, 52), (23, 16, 2)), bx((0, 0, 25), (6, 6, 25)), bx((0, 15.4, 55), (23, 1, 2)), bx((0, -15.4, 55), (23, 1, 2)), bx((22.4, 0, 55), (1, 15, 2)), bx((-22.4, 0, 55), (1, 15, 2))]
@prop(floor=0, hav='wood')
def polishedboots(m):
    "His boots. He can see his face in them."
    t = P.R['boots']()
    for k, v in t.parts.items():
        for q in v: m.parts.setdefault('jet', []).append(q)
@prop(floor=0, hav='wood')
def cot(m):
    "Made so tightly that a coin would bounce. 54 wide (x), 126 long (y). Never slept in."
    for s in (-1, 1): m.box('timber', (s * 24, 0, 17), (4, 124, 5), .6); [m.box('timber', (s * 24, t * 59, 12), (4.6, 4.6, 24), .5) for t in (-1, 1)]
    m.box('starch', (0, 0, 21), (50, 120, 6), .7); m.box('black', (0, -14, 24.4), (50.6, 92, 1.4), .4); m.box('starch', (0, 34, 25.2), (50.8, 8, 1.2), .3); m.box('starch', (0, 50, 26.4), (38, 17, 5), 1.8); m.col = [bx((0, 0, 14), (27, 63, 14))]
@prop(hav='metal')
def knives(m):
    "Kitchen knives in a row, in order. 74 wide."
    m.box('timber', (0, 1.2, 0), (78, 2.4, 6), .5)
    for i in range(7): L = 10 + i * 2.6; x = -30 + i * 10; m.box('jet', (x, 3.2, 3 + 3.4), (2, 1.6, 8), .4); m.tris('iron', [[(x - 1.7, 3.2, 3), (x + 1.7, 3.2, 3), (x + 1.7, 3.2, 3 - L)], [(x + 1.7, 3.1, 3 - L), (x + 1.7, 3.1, 3), (x - 1.7, 3.1, 3)]])
@prop(hav='wood')
def lengthrack(m):
    "Mop, broom, greatsword, in order of length. 60 wide; feet of the things at z=0, back y=0."
    [m.box('timber', (0, 2, z), (62, 4, 6), .6) for z in (44, 84)]
    m.tube('timber', [(-20, 7, 12), (-20, 7, 100)], 1.2, 7); [m.tube('linen', [(-20, 7, 13), (-20 + math.cos(a) * 4, 7 + math.sin(a) * 3.4, 7), (-20 + math.cos(a) * 5.6, 7 + math.sin(a) * 4, .6)], .9, 5) for a in np.arange(12) * .52]
    m.tube('timber', [(0, 7, 12), (0, 7, 110)], 1.2, 7); m.box('timber', (0, 7, 13), (15, 4, 3), .5); [m.tube('parch', [(-6.6 + i * 1.2, 7, 12), (-7.6 + i * 1.4, 7 + (i % 3 - 1), .4)], .4, 4) for i in range(12)]
    m.box('char', (20, 7, 48), (5.4, 1.4, 88), .6); m.box('iron', (20, 7, 50), (1.6, 2, 80), .3); m.box('iron', (20, 7, 95), (22, 3, 3), .8); m.tube('fur', [(20, 7, 96), (20, 7, 116)], 1.3, 7); ball(m, 'red', (20, 7, 118.6), 2.4); m.col = [bx((0, 6, 58), (30, 6, 58))]
@prop(floor=0, hav='metal')
def foldedarmour(m):
    "Dremora plate, folded. This ought not to be possible."
    for i, (w, d, h, z) in enumerate(((36, 26, 6, 0), (35, 25, 5, 6), (33, 24, 5, 11), (30, 22, 4, 16))): m.box('char', (0, 0, z + h / 2), (w, d, h), 1.6); m.box('coal', (0, d / 2 - .3, z + h / 2), (w * .7, .8, h * .3), .1)
    [m.tube('char', [(s * 9, 4, 20), (s * 13, 2, 25), (s * 12, -2, 31)], [2, 1.4, .1], 7) for s in (-1, 1)]; m.box('char', (0, 0, 22), (20, 14, 5), 1.6); m.col = [bx((0, 0, 12), (18, 13, 12))]
@prop(floor=0, hav='metal')
def coaldish(m):
    "Her supper: live coals on an iron dish."
    m.lathe('iron', [(7, 0), (11, 1.4), (12.4, 3.6), (11.6, 3.6), (10, 2), (.01, 1.6)], 16); g = rng(52); [m.box('coal', (math.cos(a) * r, math.sin(a) * r, 3.4), (4.6, 4, 3.4), .7, R=rotz(a * 50)) for a, r in ((0, 0), (1, 5.4), (2.4, 5.6), (3.7, 5.2), (5, 5.8))]
for _k in range(3):
    def _g(m, k=_k):
        "The campaign map. The dust in red."
        card(m, f'map{k}', 58, 58, (0, 1, 0), thick=.5); [m.lathe('gold', [(.8, 0), (.6, .8), (.01, 1.2)], 6, c=(s * 27, .8, t * 27), R=rotx(-90)) for s in (-1, 1) for t in (-1, 1)]
    _g.__name__ = f'warmap{_k}'; prop('static', 'cloth')(_g)


# ---------------------------------------------------------------- the stillroom
def dip(m, c, L, r, n):
    "A dipped candle hanging from c, L long."
    m.lathe('wax', [(0, -L - 1.6), (r, -L), (r * .75, -2), (0, 0)], n, c=c, caps=False)
def dips(m, w, rows, n, seed, sway=0.):
    g = rng(seed)
    for r in range(rows):
        y = (r - (rows - 1) / 2) * 7; m.tube('timber', [(-w / 2, y, 0), (w / 2, y, 0)], 1, 5)
        for s in (-1, 1): m.tube('linen', [(s * w * .46, y, -1.4), (s * w * .46, y, 58)], .5, 3)  # up to the ceiling, and a little into it
        for i in range(n):
            x = -w / 2 + (i + .5) * w / n; L = g.uniform(15, 21); m.tube('linen', [(x, y, 0), (x, y, -7)], .24, 3); dip(m, (x, y, -7), L, 1.75, 6)
for _nm, _n in (('few', 5), ('half', 8), ('full', 12)):
    def _g(m, n=_n): "Dipped candles on rods, drying. 92 wide, hang from the origin."; dips(m, 92, 2, n, n)
    _g.__name__ = 'dips_' + _nm; prop('static', 'cloth')(_g)
@prop('static', 'cloth')
def dipcurtain(m):
    "The bead curtain of candles she parts with her hands. 116 wide, from 190 down to about 40, in the xz plane."
    m.tube('timber', [(-60, 0, 190), (60, 0, 190)], 1.7, 6); g = rng(53)
    for i in range(22):
        x = -55 + i * 5.2; k = abs(x) / 55; n = int(2 + 5 * k ** .8 + g.uniform(0, 1.4)); z = 187 - g.uniform(0, 5); m.tube('linen', [(x, 0, 190), (x, 0, z)], .27, 3)
        for j in range(n): L = g.uniform(13, 19); dip(m, (x, 0, z), L, 1.65, 6); j < n - 1 and m.tube('linen', [(x, 0, z - L), (x, 0, z - L - 4)], .25, 3); z -= L + 4
@prop(floor=0)
def house_waxstove(m):
    "A brick stove with a copper of melted tallow let into the top. 76 wide, 50 deep, top z=54."
    m.box('brick', (0, 25, 24), (72, 48, 48), 1); m.box('slab', (0, 26, 51), (78, 54, 6), 1.4); m.box('char', (0, 49.4, 20), (24, 2, 20), 1); m.box('coal', (0, 50, 14), (20, 2, 6), .6); m.box('iron', (0, 50.6, 32), (30, 2, 3), .5); m.lathe('gold', [(18, 54), (20, 55), (21, 60), (22.6, 61), (22.6, 62.4), (19.6, 62.4), (18.6, 60), (.01, 59.6)], 20, c=(-6, 26, 0)); m.lathe('wax', [(18.8, 60.4), (.01, 60.6)], 20, c=(-6, 26, 0), caps=False)
    m.tube('timber', [(-6, 26, 58), (12, 38, 84)], .9, 6); [m.tube('linen', [(28, 12 + i * 7, 54), (28, 12 + i * 7, 55)], 2.4, 6) for i in range(4)]; m.tube('iron', [(26, 12, 54), (26, 12, 150), (26, 2, 168)], 4.6, 9); m.col = [bx((0, 25, 27), (38, 26, 27))]
@prop(floor=0, hav='wood')
def boxbedframe(m):
    "A box bed round a common bed: boards on three sides, a roof, a wax-spotted blanket hung over the rail. Opening +x. Inside 80 x 150."
    m.box('boards', (-43, 0, 62), (3.6, 158, 124), .5); [m.box('boards', (0, s * 78, 62), (88, 3.6, 124), .5) for s in (-1, 1)]; m.box('timber', (0, 0, 126), (94, 164, 5), 1); [m.box('timber', (44, s * 77, 62), (6, 7, 124), .8) for s in (-1, 1)]; m.box('timber', (44, 0, 118), (4, 150, 12), .8)
    m.tube('timber', [(42, -74, 108), (42, 74, 108)], 1, 6); cloth(m, 'honey', [[(42 + 1.8 * math.sin(y * .5), y, z) for y in np.linspace(-73, -38, 14)] for z in (108, 60, 14)]); g = rng(54); [m.lathe('wax', [(g.uniform(.6, 1.9), 0), (.01, .5)], 7, c=(44, g.uniform(-72, -40), g.uniform(18, 100)), R=roty(90), caps=False) for _ in range(26)]
    m.col = [bx((-43, 0, 62), (3, 79, 62))] + [bx((0, s * 78, 62), (44, 3, 62)) for s in (-1, 1)]
@prop('static', 'cloth')
def motherswreath(m):
    "A second wreath of candle-ends on a hook, older and larger. Hangs from the origin."
    m.tube('iron', [(0, 0, 1), (0, 6, 2), (0, 7, -1)], .7, 6); R_ = 13; c = (0, 7, -R_ - 1); m.tube('linen', [(math.cos(a) * R_, 7, c[2] + math.sin(a) * R_) for a in np.linspace(0, 6.283, 19)[:-1]], 1.7, 5, closed=True)
    for i in range(9): a = math.pi / 2 + i * .7; t = Mesh(); t.lathe('wax', [(2.1, 0), (1.85, 1), (1.8, 5 + i % 3 * 1.6), (0, 5.4 + i % 3 * 1.6)], 8, caps=False); P.drips(t, 5, 1.8, 4, i); m.add(t, (math.cos(a) * R_, 8, c[2] + math.sin(a) * R_), R=rotx(-70), collide=False)
@prop('static', 'cloth')
def cords(m):
    "Her accounts: knotted cords in rows. One knot a candle. One very long cord with no knots in it. 84 wide."
    m.tube('timber', [(-44, 3, 0), (44, 3, 0)], 1.3, 7); g = rng(55)
    for i in range(15):
        x = -39 + i * 5.2; L = g.uniform(24, 52); red = i == 4; m.tube('red' if red else ('linen', 'parch', 'honey')[i % 3], [(x, 4, 1), (x + g.uniform(-.6, .6), 4.4, -L * .5), (x + g.uniform(-.8, .8), 4, -L)], .42 if not red else .5, 3); [m.lathe('red' if red else ('linen', 'parch', 'honey')[i % 3], [(0, -1), (1, 0), (0, 1)], 6, c=(x, 4.2, -4 - j * L / (3 + (i * 7) % 6)), caps=False) for j in range(3 + (i * 7) % 6)]
    m.tube('linen', [(41, 4, 1), (41, 4, -60), (41, 5, -84), (36, 8, -86.4), (28, 9, -86)], .5, 3)
def wonky(m, c, seed, k=1.):
    "A candle that came out wrong, with a face."
    g = rng(seed); h = g.uniform(7, 12) * k; r = g.uniform(2.6, 3.6) * k; b = g.uniform(-2.4, 2.4) * k; x, y, z = c; m.tube('wax', [(x, y, z), (x + b * .2, y, z + h * .3), (x + b, y, z + h * .7), (x + b * .7, y, z + h)], [r * 1.2, r, r * .96, r * .7], 10); m.tube('iron', [(x + b * .7, y, z + h), (x + b * .5, y, z + h + 1.6)], .27, 3); fz = z + h * .64; fxx = x + b * .85
    [ball(m, 'char', (fxx + s * r * .36, y + r * .86, fz + g.uniform(-.3, .5)), .42 * k, 6) for s in (-1, 1)]; ball(m, 'wax', (fxx, y + r * .98, fz - 1.1 * k), .7 * k, 6); m.tube('char', [(fxx - r * .34, y + r * .82, fz - 2.3 * k + g.uniform(-.4, .6)), (fxx, y + r * .92, fz - 2.5 * k), (fxx + r * .34, y + r * .82, fz - 2.3 * k + g.uniform(-.4, .6))], .22 * k, 4)
@prop(hav='cloth')
def wonkies(m):
    "The shelf of ones that came out wrong. On a shelf 96 wide; sits at the origin, faces +y."
    [wonky(m, (-40 + i * 10.4, 6 + (i % 2) * 2, 0), 60 + i) for i in range(8)]
for _k in range(3):
    def _g(m, k=_k):
        "The newest wonky one. It looks a little like somebody."
        wonky(m, (0, 0, 0), 80 + k * 3, 1.15); k == 0 and [m.tube('gold', [(-4 * s, -1, 10), (4 * s, -1, 15)], .3, 5) for s in (-1, 1)]; k == 1 and [m.tube('wax', [(s * 2, 0, 11), (s * 4, -1, 14), (s * 3.6, -2, 17)], [.9, .6, .1], 6) for s in (-1, 1)]; k == 2 and m.lathe('gold', [(3, 12), (3.4, 14.4), (2.8, 13.4), (2.7, 12)], 9)
    _g.__name__ = f'wonky{_k}'; prop('static', 'cloth')(_g)
@prop(floor=0, hav='wood')
def skeps(m):
    "Three bee skeps of plaited straw on a plank, small mouths, and very slightly alive. Back y=0; 112 long."
    m.box('timber', (0, 20, 26), (116, 40, 4), .8); [m.box('timber', (s * 46, 20, 12), (6, 34, 24), .8) for s in (-1, 1)]
    for i, (x, k) in enumerate(((-37, 1.), (0, 1.12), (37, .94))): m.lathe('wicker', [(16 * k + .5 * (-1) ** (z // 2), 28 + z * k) for z in range(0, 14, 2)] + [((16 * math.cos((z - 13) / 13 * 1.45)) * k + .5 * (-1) ** (z // 2), 28 + z * k) for z in range(14, 26, 2)] + [(0, 28 + 26.4 * k)], 13, c=(x, 20, 0)); m.box('char', (x, 20 + 15.6 * k, 30.6), (7, 2, 4), .6)
    g = rng(56); [m.box('jet', (x + g.uniform(-6, 6), 38 + g.uniform(0, 5), 31 + g.uniform(-2, 14)), (1.1, .7, .7), 0) for x in (-37, 0, 37) for _ in range(5)]; m.col = [bx((0, 20, 14), (58, 20, 14)), bx((0, 20, 41), (52, 15, 13))]
@prop('clutter', 'cloth', 1, floor=0)
def waxthumb(m):
    "A small wax thumb."
    m.sdf('wax', lambda p: np.minimum(np.sqrt(p[..., 0] ** 2 + p[..., 1] ** 2 + np.maximum(0, np.abs(p[..., 2] - 4) - 3) ** 2) - 1.9, np.sqrt((p[..., 0] / 1.2) ** 2 + p[..., 1] ** 2 + ((p[..., 2] - 7.4) / 1.3) ** 2) - 1.9), (-3.4, -3, .05), (3.4, 3, 11), .45); m.box('parch', (0, 1.9, 8.2), (2.2, .5, 2.8), .4); m.hull([(x, y, z) for x in (-3, 3) for y in (-2.6, 2.6) for z in (0, 10)])
@prop(floor=0, hav='wood')
def thumbdish(m):
    "A dish of small wax thumbs. Press it to ask."
    m.lathe('wood', [(5, 0), (9.6, 1), (11.6, 3.6), (10.8, 3.6), (9, 1.8), (.01, 1.6)], 16); [m.add(P.R['waxthumb'](), (math.cos(a) * r, math.sin(a) * r, 2.6), R=rotz(a * 90) @ rotx(76), collide=False) for a, r in ((0, 1), (1.2, 5), (2.5, 5.4), (3.8, 5), (5.1, 5.4))]; m.hull([(x, y, z) for x in (-13, 13) for y in (-13, 13) for z in (0, 12)])
@prop(floor=0, hav='wood')
def candlecrate(m):
    "A crate of candles with SALLOW & DAUGHTER burned in the lid. 58 x 40 x 30."
    for s in (-1, 1): m.box('boards', (0, s * 19, 14), (58, 2, 28), .4); m.box('boards', (s * 28, 0, 14), (2, 37, 28), .4)
    m.box('boards', (0, 0, 1), (57, 38, 2), .3); [m.tube('wax', [(-20 + i * 6.6, -15, 22 + (j % 2)), (-20 + i * 6.6, 15, 22 + (j % 2))], 2.7, 8) for i in range(7) for j in range(1)]; m.box('boards', (0, -26, 24), (60, 3, 44), .5, R=rotx(12)); card(m, 'crate', 40, 40, (0, -23.6, 24), R=rotx(12)); m.col = [bx((0, 0, 14), (30, 20, 14)), bx((0, -26, 24), (30, 5, 22))]
@prop(floor=0, hav='wood')
def workcandle(m):
    "The work candle: a fat one on a turned stand with a reflecting dish. Wick at z=62 from the table top? No: stands on the floor, wick z=92."
    m.lathe('timber', [(14, 0), (13, 2), (4, 6), (3, 40), (4.4, 44), (3, 48), (3, 72), (8, 76), (9, 78), (.01, 78)], 14); t = Mesh(); P.candle(t, 78, 4, 12, 9); m.add(t, collide=False); m.lathe('gold', [(12, 0), (13, 1), (11, .8), (.01, -1.4)], 18, c=(0, -9, 94), R=rotx(-90)); m.col = [bx((0, 0, 40), (6, 6, 40))]
@prop(floor=0, hav='wood')
def stillthings(m):
    "Things nobody else would own: a snuffer collection, a jar of wick ends, a candle shaped like a hand, moulds. For a shelf 96 wide."
    for i in range(4): x = -42 + i * 6; m.tube('gold', [(x, 8, .6), (x, 8, 14)], .4, 5); m.lathe('gold', [(2.2, 13), (1.6, 16), (.01, 17)], 9, c=(x, 8, 0))
    m.lathe('amber', [(5, 0), (5.6, 1), (5.6, 10), (4.4, 12), (4.8, 13), (.01, 13)], 14, c=(-12, 8, 0)); [m.tube('linen', [(-12 + math.cos(a) * 3, 8 + math.sin(a) * 3, 12), (-12 + math.cos(a) * 4, 8 + math.sin(a) * 4, 17)], .3, 4) for a in np.arange(7) * .9]
    m.lathe('wax', [(3.6, 0), (2.8, 6), (3.6, 9), (.01, 9.6)], 10, c=(4, 8, 0)); [m.tube('wax', [(4 - 2.6 + i * 1.7, 8, 8), (4 - 3 + i * 2, 8, 14 + (i in (1, 2)) * 2)], [.9, .5], 6) for i in range(4)]; m.tube('wax', [(7, 8, 5), (10, 8, 9)], [1, .6], 6)
    [m.box('iron', (20 + i * 9, 8, 6), (7.4, 9, 12), .6) for i in range(3)]


# ---------------------------------------------------------------- the linen room
@prop(floor=0)
def house_slabtable(m):
    "It was an embalming slab. It is under very good linen now. 176 x 70, top z=58; a gutter still shows at one end."
    m.box('blocks', (0, 0, 24), (130, 46, 48), 3); m.box('slab', (0, 0, 52), (176, 70, 9), 2); m.box('char', (84, 0, 57), (3, 40, .8), 0); xs = np.linspace(-72, 80, 34)
    def y(u): return u
    G = [[(x, s * 35.6, z + 1.2 * math.sin(x * .16 + s)) for x in xs] for s, z in ((-1, 26),)] + [[(x, -35.6, 56.9) for x in xs], [(x, 0, 57.1) for x in xs], [(x, 35.6, 56.9) for x in xs], [(x, 35.6 + 1.4 * math.sin(x * .3), 30 + 1.4 * math.sin(x * .13)) for x in xs]]
    cloth(m, 'linen', G); cloth(m, 'gold', [[(p[0], p[1] * 1.006, p[2] + d) for p in G[-1]] for d in (2.2, .9)]); m.col = [bx((0, 0, 28), (88, 35, 29))]
@prop(floor=0, hav='wood')
def boltshelf(m):
    "Shelves of linen bolts and gold thread, 140 wide, 30 deep, 150 high. Back y=0."
    [m.box('timber', (s * 68, 15, 75), (4, 30, 150), .6) for s in (-1, 1)]; g = rng(57); mats = ('linen', 'starch', 'black', 'linen', 'velvet', 'linen', 'green', 'linen', 'sea')
    for k, z in enumerate((6, 44, 82, 118, 148)):
        m.box('boards', (0, 15, z), (136, 30, 3), .4)
        if k == 4: continue
        if k == 2:
            for i in range(17): x = -60 + i * 7.5; [m.lathe('timber', q, 8, c=(x, 18, z + 1.6), caps=False) for q in ([(2.6, 0), (2.6, .8), (1.2, .9)], [(1.2, 7), (2.6, 7.1), (2.6, 7.9), (0, 7.9)])]; m.lathe('gold', [(1.2, 1), (2.2, 1.6), (2.2, 6.4), (1.2, 7)], 8, c=(x, 18, z + 1.6), caps=False)
            for i in range(9): m.tube(mats[i], [(-54 + i * 13.4, 4, z + 6), (-54 + i * 13.4, 12, z + 6)], 4.4, 9)
            continue
        x = -62
        while x < 56: w = g.uniform(8, 12); m.tube(mats[int(g.integers(9))], [(x + w / 2, 3, z + 2 + w / 2), (x + w / 2, 28.6, z + 2 + w / 2)], w / 2, 11); g.random() < .55 and m.tube(mats[int(g.integers(9))], [(x + w * .9, 4, z + 2 + w * 1.24), (x + w * .9, 27, z + 2 + w * 1.24)], w * .42, 10); x += w + .8
    m.col = [bx((0, 15, 75), (70, 15, 75))]
@prop(floor=0, hav='cloth')
def tapestrycurtain(m):
    "Her own unfinished tapestry, hung as a curtain. 122 wide, 176 high. No collision."
    m.tube('timber', [(-66, 0, 182), (66, 0, 182)], 1.8, 8); n = 26; xs = np.linspace(-60, 60, n + 1); G = [[(x, 3 * math.sin(x * .17) * (.4 + .6 * (182 - z) / 176), z) for x in xs] for z in np.linspace(180, 5, 9)]; T, U = [], []
    for i in range(8):
        for j in range(n):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            for t in ((0, 1, 2), (0, 2, 3)): T.append([G[q[k][0]][q[k][1]] for k in t]); U.append([(1 - q[k][1] / n, q[k][0] / 8) for k in t])
    T, U = np.array(T, float), np.array(U, float); m.tris('tapestry', T[:, ::-1], UV=U[:, ::-1]); m.tris('tapestry', T + [0, .3, 0], UV=U)
for _k, (_mat, _h) in enumerate((('linen', 96), ('black', 104), ('velvet', 90))):
    def _g(m, mat=_mat, h=_h, k=_k):
        "A dressmaker's form on a turned stand. Nobody."
        m.lathe('timber', [(15, 0), (14, 2), (3, 6), (2.2, h - 44), (.01, h - 44)], 12); m.lathe(mat, [(9, h - 45), (12.6, h - 40), (12, h - 32), (8.6, h - 22), (11, h - 10), (11.6, h - 4), (9, h + 4), (3.4, h + 8), (3, h + 13), (.01, h + 13.4)], 18); m.parts[mat][-1] = (m.parts[mat][-1][0] * [1, .72, 1], *m.parts[mat][-1][1:]); ball(m, 'timber', (0, 0, h + 14.6), 2.6)
        k == 1 and [m.tube('gold', [(-6 + i * 3 - 1, 8.4, h - 26 + i * 2), (-6 + i * 3 + 1, 8.6, h - 23 + i * 2)], .2, 4) for i in range(5)]; m.col = [bx((0, 0, h / 2), (10, 9, h / 2))]
    _g.__name__ = f'dressform{_k}'; prop(floor=0, hav='wood')(_g)
@prop(floor=0, hav='wood')
def house_tanframe(m):
    "A tanning frame with a hide laced into it. 92 wide, 118 high; leans a little; back y=0."
    [plank(m, 'timber', (s * 42, 26, 0), (s * 42, 10, 118), 6, 6, up=(1, 0, 0)) for s in (-1, 1)]; [m.tube('timber', [(-46, y, z), (46, y, z)], 2.6, 8) for y, z in ((12, 108), (24, 18))]; [plank(m, 'timber', (s * 42, 2, 0), (s * 42, 12, 92), 4, 4, up=(1, 0, 0)) for s in (-1, 1)]
    at = lambda x, z: (x, 25.6 - (z / 118) * 16, z); a = np.linspace(0, 2 * math.pi, 33)[:-1]; E = [at(math.cos(t) * (26 + 6 * math.cos(4 * t)), 63 + math.sin(t) * (32 + 6 * math.cos(4 * t))) for t in a]; T = [[at(0, 63), E[i], E[(i + 1) % 32]] for i in range(32)]; m.tris('fur', T); m.tris('parch', [[(q[0], q[1] - .4, q[2]) for q in t[::-1]] for t in T])
    for i in range(0, 32, 2): t = a[i]; k = min(39 / max(.01, abs(math.cos(t))), 43 / max(.01, abs(math.sin(t)))); m.tube('linen', [E[i], at(math.cos(t) * k, 63 + math.sin(t) * k)], .4, 4)
    m.col = [bx((0, 14, 55), (46, 13, 55))]
@prop(floor=0, hav='wood')
def registerstand(m):
    "The register on its stand, open, a pen across the blank line. Page at about z=66 to 78, tilted to somebody standing in front (+y)."
    m.lathe('timber', [(17, 0), (16, 3), (4, 8), (3.4, 58), (7, 62), (.01, 62)], 12); R = rotx(-32); c = np.array([0, 0, 70.]); m.box('timber', c, (48, 30, 3), .6, R=R); m.box('timber', c + R @ np.array([0, 15, 3]), (46, 1.8, 4), .4, R=R); m.box('fur', c + R @ np.array([0, 0, 2.4]), (44, 28, 1.6), .4, R=R); [m.box('parch', c + R @ np.array([s * 10.6, 0, 4]), (20.6, 26, 2.4), .8, R=R) for s in (-1, 1)]
    m.col = [bx((0, 0, 32), (6, 6, 32)), ('box', c, np.array([24, 15, 6.]), R)]
@prop(floor=0)
def house_stonecoffin(m):
    "Where she keeps her cloth. Open, full of folded linen. 60 x 150 x 44."
    m.box('blocks', (0, 0, 5), (58, 148, 10), 1.5); [m.box('slab', (s * 26, 0, 26), (7, 148, 34), 1.5) for s in (-1, 1)]; [m.box('slab', (0, s * 71, 26), (46, 7, 34), 1.5) for s in (-1, 1)]; g = rng(58)
    for i in range(5):
        for j in range(3): q = [(('linen', 'starch', 'linen', 'black', 'linen', 'velvet')[int(g.integers(6))], (-13 + (13 if j == 1 else -13 if j == 0 else 0), -54 + i * 27, 14 + k * 5), rotz(g.uniform(-4, 4))) for k in range(int(g.integers(5, 7)))] if j < 2 else []; [m.box(k, c, (22, 24, 4.6), 1.4, R=R) for k, c, R in (q[-2:] if M.TOL else q)]  # only the upper ones show between its walls
    m.box('slab', (39, 8, 28), (7, 140, 60), 1.5, R=roty(-10)); m.col = [bx((0, 0, 22), (30, 74, 22)), bx((40, 8, 30), (9, 70, 30))]
@prop(floor=0)
def alcove(m):
    "A stone alcove round a common bed, cut like a burial niche: an arch of trim on the long side. Opening +x. Inside 84 x 152, arch 150 high."
    m.box('blocks', (-43, 0, 70), (6, 164, 140), 0); [m.box('blocks', (-2, s * 82, 70), (88, 10, 140), 1.5) for s in (-1, 1)]; m.box('trim', (0, 0, 146), (94, 178, 12), 2); [m.box('trim', (43, s * 82, 60), (12, 14, 120), 1.5) for s in (-1, 1)]
    A = [(43, math.cos(t) * 80, 104 + math.sin(t) * 34) for t in np.linspace(0, math.pi, 13)]; [plank(m, 'trim', p, q, 12, 13, up=(1, 0, 0)) for p, q in zip(A[:-1], A[1:])]; m.col = [bx((-43, 0, 70), (4, 82, 70))] + [bx((0, s * 82, 70), (46, 6, 70)) for s in (-1, 1)] + [bx((0, 0, 146), (46, 86, 6))]
@prop(floor=0, hav='cloth')
def bestquilt(m):
    "A quilt laid over a bed, 62 x 104, soft-edged. Lies on a bed top at z=0."
    heightfield(m, 'quilt', np.linspace(-33, 33, 21), np.linspace(-52, 52, 27), lambda x, y: 2.8 - 7.6 * max(0, (abs(x) - 26) / 7) ** 2 - 1.4 * max(0, (abs(y) - 48) / 4) ** 2 + .5 * math.sin(x * .8) * math.sin(y * .6))
@prop('static', 'cloth')
def settlequilt(m):
    "A quilt thrown over the back of the settle. 56 wide; the settle back's top edge is the origin, thickness 6."
    cloth(m, 'quilt', [[(x, y + .8 * math.sin(x * .4), z + 1.2 * math.sin(x * .2)) for x in np.linspace(-28, 28, 16)] for y, z in ((-5, -34), (-4.6, -10), (-4, 1), (0, 2.6), (4.4, 1), (5.4, -12), (6.4, -44))])
def doll(m, c, body='linen', k=1., hat=None, face='sleep'):
    "A small stuffed cloth figure sitting on a shelf edge, facing +y."
    x, y, z = c; m.tube(body, [(x, y, z), (x, y, z + 3 * k), (x, y, z + 6.6 * k), (x, y, z + 7.6 * k)], [2.6 * k, 2.8 * k, 1.9 * k, .8 * k], 8); ball(m, 'linen', (x, y, z + 9.8 * k), 2.6 * k, 9); [m.tube(body, [(x + s * 1.6 * k, y + .5, z + 1.4 * k), (x + s * 1.8 * k, y + 5 * k, z + 1.3 * k), (x + s * 1.9 * k, y + 6 * k, z - 2.4 * k)], [1.1 * k, .9 * k, .8 * k], 5) for s in (-1, 1)]; [m.tube(body, [(x + s * 2 * k, y, z + 6 * k), (x + s * 3.8 * k, y + 1.4, z + 3.4 * k)], [.9 * k, .7 * k], 5) for s in (-1, 1)]
    fy = y + 2.45 * k; fz = z + 10.2 * k
    if face == 'sour': [m.tube('char', [(x + s * .5 * k, fy, fz + .7 * k), (x + s * 1.7 * k, fy - .4, fz + 1.4 * k)], .16 * k, 4) for s in (-1, 1)]; m.tube('char', [(x - k, fy, fz - 1.6 * k), (x, fy + .1, fz - 1. * k), (x + k, fy, fz - 1.6 * k)], .16 * k, 4)
    else: m.tube('char', [(x - .9 * k, fy, fz - 1.1 * k), (x, fy + .1, fz - 1.5 * k), (x + .9 * k, fy, fz - 1.1 * k)], .13 * k, 4)
    [ball(m, 'jet', (x + s * .9 * k, fy, fz + .1), .34 * k, 6) for s in (-1, 1)]; hat and hat(m, x, y, z + 12 * k, k)
def h_helm(m, x, y, z, k): m.lathe('iron', [(2.8 * k, -2 * k), (2.6 * k, 0), (.01, 1.2 * k)], 9, c=(x, y, z)); [m.tube('horn', [(x + s * 2.4 * k, y, z - .6 * k), (x + s * 4 * k, y, z + 1.6 * k)], [.6 * k, .1], 5) for s in (-1, 1)]
def h_crown(m, x, y, z, k): m.lathe('gold', [(2.2 * k, -1.2 * k), (2.6 * k, 1.2 * k), (2.2 * k, .6 * k), (2.0 * k, -1.2 * k)], 9, c=(x, y, z))
def h_hair(mat): return lambda m, x, y, z, k: m.lathe(mat, [(2.75 * k, -2.4 * k), (2.7 * k, -.6 * k), (.01, .9 * k)], 9, c=(x, y - .5 * k, z))
@prop('static', 'cloth')
def littlestaff(m):
    "Seven staff, two of them the same and one in two pieces, and a large one with a sour face. On a shelf 130 wide."
    doll(m, (-54, 6, 0), 'plaid', 1, h_helm); doll(m, (-42, 6, 0), 'green', 1., h_hair('black')); doll(m, (-30, 6, 0), 'fur', 1.1, h_helm); doll(m, (-20, 6, 0), 'fur', 1.1, h_helm)
    m.tube('velvet', [(-9, 6, 0), (-9, 6, 4.6), (-9, 6, 5)], [2, 1.5, .6], 8); ball(m, 'linen', (-5, 9, 1.6), 1.7); h_crown(m, -5, 9, 3.2, .62); [doll(m, (4 + i * 10, 6, 0), 'cloth', 1., h_helm) for i in range(2)]; doll(m, (28, 7, 0), 'velvet', 1.45, h_crown, 'sour')
def D_(name, f): f.__name__ = 'doll_' + name; prop('static', 'cloth')(f)
D_('eira', lambda m: (doll(m, (0, 0, 0), 'black', .9, h_hair('fur')), [m.tube('gold', [(-3.4 * s, -1.6, 9), (3.4 * s, -1.6, 13)], .2, 4) for s in (-1, 1)]))
D_('azh', lambda m: (doll(m, (0, 0, 0), 'starch', .96, h_hair('char')), [m.tube('horn', [(s * 1.4, 0, 11), (s * 2.6, -1.6, 14), (s * 2.8, -3, 16)], [.6, .4, .1], 5) for s in (-1, 1)], m.tube('timber', [(4, 1.6, -2), (4, 1.6, 16)], .3, 5)))
D_('maud', lambda m: (doll(m, (0, 0, 0), 'honey', .9, h_hair('fur')), m.lathe('linen', [(2.5, 9), (2.5, 10.4)], 10, caps=False), [m.lathe('wax', [(.5, 10.8), (.45, 13)], 5, c=(math.cos(a) * 2.2, math.sin(a) * 2.2, 0)) for a in np.arange(7) * .9]))
D_('gud', lambda m: (doll(m, (0, 0, 0), 'ember', 1.08, h_hair('parch')), [m.tube('parch', [(s * 2, 1.6, 10), (s * 2.4, 2.4, 5)], .7, 5) for s in (-1, 1)]))
D_('quin', lambda m: (doll(m, (0, 0, 0), 'velvet', .98, h_hair('char')), cloth(m, 'velvet', [[(math.sin(a) * r, -math.cos(a) * r, z) for a in np.linspace(-2, 2, 9)] for r, z in ((2, 7), (4.4, 11.6))])))
D_('linn', lambda m: (doll(m, (0, 0, 0), 'sea', .94, h_hair('sea')), pool(m, 5, 3, z=-.2)))
D_('him', lambda m: (doll(m, (0, 0, 0), 'plaid', 1., h_hair('timber')), m.box('parch', (0, 2.9, 4), (4, .3, 3), .1), m.tube('gold', [(-.8, 3.2, 4.6), (.8, 3.2, 4.8)], .12, 4)))
@prop(floor=0, hav='cloth')
def eirathings(m):
    "Her shelf: a jar of odd buttons, thimbles in order of size, embalming tools like cutlery, a hand mirror face down. On a shelf 96 wide."
    m.lathe('crystal', [(6, 0), (6.6, 1), (6.6, 12), (5, 14), (5.4, 15), (4.6, 15), (.01, 3)], 14, c=(-38, 8, 0)); g = rng(59); [m.lathe(('red', 'gold', 'jet', 'pearl', 'horn')[i % 5], [(1.1, 0), (1.1, .4), (0, .5)], 6, caps=False, c=(-38 + g.uniform(-4, 4), 8 + g.uniform(-4, 4), 1 + i * .32), R=rotx(g.uniform(-40, 40))) for i in range(36)]
    for i in range(7): r = .9 + i * .16; m.lathe('gold', [(r, 0), (r * 1.06, .3), (r * .8, r * 2.1), (.01, r * 2.4)], 9, c=(-26 + i * 4.2, 10, 0))
    m.box('black', (22, 8, .3), (34, 12, .6), .2)
    for i in range(6): x = 9 + i * 5; m.tube('gold', [(x, 3.6, 1.1), (x, 8, 1.1)], .5, 6); m.tube('iron', [(x, 8, 1.1), (x, 11.4, 1.1), (x + (1.4 if i % 2 else 0), 13.2, 1.1)], [.3, .22, .1], 5)
    m.lathe('gold', [(5, 0), (5.2, .7), (4, 1.2), (.01, 1.3)], 16, c=(44, 6, 0)); m.tube('gold', [(44, 11, .6), (44, 16, .6)], .7, 6)
@prop(floor=0, hav='cloth')
def pincushion(m):
    "Her pincushion, with this morning's ribbon laid across it. The ribbon itself is a separate thing."
    m.lathe('velvet', [(6, 0), (7.4, 2), (6.6, 4.6), (.01, 5.6)], 14); g = rng(61); [(lambda a, r, L: (m.tube('iron', [(math.cos(a) * r, math.sin(a) * r, 4), (math.cos(a) * r * 1.3, math.sin(a) * r * 1.3, 4 + L)], .12, 4), ball(m, ('pearl', 'red', 'gold')[int(L * 7) % 3], (math.cos(a) * r * 1.3, math.sin(a) * r * 1.3, 4 + L), .45, 5)))(g.uniform(0, 6.3), g.uniform(1, 5), g.uniform(3, 6)) for _ in range(17)]; m.hull([(x, y, z) for x in (-9, 9) for y in (-9, 9) for z in (0, 12)])
@prop('clutter', 'cloth', 1, floor=0)
def ribbon(m):
    "A coil of gold-thread ribbon, one end loose."
    m.tube('gold', [(math.cos(a) * (3.4 - a * .06), math.sin(a) * (3.4 - a * .06), .5 + .1 * a) for a in np.linspace(0, 12, 34)], .42, 5); cloth(m, 'gold', [[(3.4 + i * 1.3, .6 + .6 * math.sin(i), .3 + .5 * abs(math.sin(i * .9))) for i in range(8)], [(3.4 + i * 1.3, 2.4 + .6 * math.sin(i), .3 + .5 * abs(math.sin(i * .9))) for i in range(8)]]); m.hull([(x, y, z) for x in (-4, 13) for y in (-4, 4) for z in (0, 3)])
@prop(floor=0, hav='cloth')
def hotcup(m): "One cup of something hot, to hold. She doesn't drink it."; cup(m, 'starch', (0, 0, 0), 3.6, 6.4, 'amber'); handle(m, 'starch', (0, 0, 0), 3.6, 6.4); m.lathe('starch', [(4, 0), (6, .8), (6.2, 1.2), (.01, .9)], 16)
@prop(floor=0, hav='cloth')
def work_sleeve(m): "On the long table: a sleeve."; m.tube('black', [(-22, 0, 3), (-6, 1, 3.4), (10, -2, 3), (22, -3, 2.6)], [6, 5.4, 4.6, 3.6], 10); ring(m, 'gold', 3, .35, 0, (0, 0), 10); m.tube('gold', [(-16, 6, 5), (8, 4, 6)], .22, 4)
@prop(floor=0, hav='cloth')
def work_glove(m):
    m.box('fur', (0, 0, 1.6), (11, 12, 3), 1.2); [m.tube('fur', [(-4 + i * 2.7, 5, 1.6), (-4.6 + i * 3, 12 + (i in (1, 2)) * 1.6, 1.5)], [1.3, 1], 6) for i in range(4)]; m.tube('fur', [(5, -2, 1.6), (10, 3, 1.5)], [1.4, 1], 6); m.tube('gold', [(-5, -4, 3.3), (5, -4, 3.3)], .22, 4); m.tube('iron', [(5, -4, 3.4), (8, -6, 7)], .14, 4)
@prop(floor=0, hav='cloth')
def work_hat(m): "A very small hat."; m.lathe('green', [(6, 0), (6.2, .4), (3.6, .8), (3.2, 4.6), (.01, 5.4)], 14); m.lathe('gold', [(3.66, 1), (3.6, 1.9)], 14, caps=False); m.tube('starch', [(3.4, 1, 2), (5, 0, 6), (4, -1, 9)], [.3, .8, .1], 5)
@prop(floor=0, hav='wood')
def patternbook(m): "Her pattern book, open. Ask it for something to wear."; m.box('fur', (0, 0, .8), (42, 28, 1.6), .4); [m.box('parch', (s * 10.4, 0, 2.4), (20, 26, 2.2), .7) for s in (-1, 1)]; [card(m, k, 19, 25, (s * 10.4, 0, 3.7), R=rotx(-90)) for s, k in ((-1, 'pattern'), (1, 'pattern'))]; m.hull([(x, y, z) for x in (-22, 22) for y in (-15, 15) for z in (0, 9)])
@prop(floor=0, hav='wood')
def mendbasket(m):
    "What came in torn."
    m.lathe('wicker', [(14, 0), (17, 3), (19, 14), (18, 14), (15, 4), (.01, 3)], 18); [m.tube(k, [(-12 + i * 4, -8, 13), (-6 + i * 3, 0, 17 + i % 3), (2 + i * 2.4, 9, 13)], [3, 3.6, 2.6], 7) for i, k in enumerate(('plaid', 'linen', 'green', 'fur', 'velvet'))]; m.tube('wicker', [(-18, 0, 13), (-13, 0, 27), (0, 0, 32), (13, 0, 27), (18, 0, 13)], .9, 6); m.col = [bx((0, 0, 8), (17, 17, 8))]
@prop(floor=0, hav='cloth')
def feltslippers(m): "Side by side."; [m.sdf('cloth', lambda p, s=s: np.maximum(np.sqrt(((p[..., 0] - s * 5) / 3.6) ** 2 + (p[..., 1] / 9.6) ** 2 + ((p[..., 2] - 1.6) / 3.2) ** 2) * 3.4 - 3.4, -(np.sqrt(((p[..., 0] - s * 5) / 2.6) ** 2 + ((p[..., 1] + 4) / 5) ** 2 + ((p[..., 2] - 4.4) / 3) ** 2) * 2.6 - 2.6)), (s * 5 - 4.4, -10.4, .05), (s * 5 + 4.4, 10.4, 5.4), .6) for s in (-1, 1)]


# ---------------------------------------------------------------- the cellar
def rack(m, cols, rows, seed, w=15., h=15., z0=8., full=.98):
    g = rng(seed); W = cols * w; H = rows * h; [m.box('timber', (-W / 2 + i * w, 14, z0 + H / 2), (2, 28, H + 4), .3) for i in range(cols + 1)]; [m.box('timber', (0, 14, z0 + j * h), (W + 4, 28, 2), .3) for j in range(rows + 1)]
    for i in range(cols):
        for j in range(rows):
            if g.random() < full: r = 4.4; c = (-W / 2 + (i + .5) * w, 0, z0 + j * h + 1 + r); m.lathe('bottle', [(r, 2), (r, 15), (r * .7, 18), (r * .36, 20), (r * .36, 26)], 7, c=c, R=rotx(-90), caps=False); m.lathe('parch' if g.random() < .8 else 'red', [(r * .42, 24.6), (r * .42, 27.2), (.01, 27.2)], 6, c=c, R=rotx(-90), caps=False); m.quad('cloth', [(c[0] - 2.4, 8, c[2] + r + .1), (c[0] + 2.4, 8, c[2] + r + .1), (c[0] + 2.4, 15, c[2] + r + .1), (c[0] - 2.4, 15, c[2] + r + .1)][::1], uv=None)
    m.box('timber', (0, 14, z0 / 2 - 1), (W + 6, 30, z0 - 2), .5); m.col = [bx((0, 14, (z0 + H) / 2), (W / 2 + 3, 15, (z0 + H) / 2 + 2))]
@prop(floor=0, hav='wood')
def house_bottlerack(m): "Sixty bottles, less the one or two somebody misses. 92 wide, 30 deep, 160 high."; rack(m, 6, 10, 62)
@prop(floor=0, hav='wood')
def larderrack(m):
    "Slatted shelves for cold food: a ham, onions, a crock. 92 wide, 32 deep, 120 high."
    [m.box('timber', (s * 44, y, 60), (4, 4, 120), .5) for s in (-1, 1) for y in (3, 29)]; [m.box('boards', (0, 5 + i * 7.4, z), (90, 6.4, 2.4), .4) for z in (10, 46, 82, 118) for i in range(4)]; [m.lathe('rough', [(9, 0), (11, 3), (11, 14), (8, 17), (8.6, 19), (.01, 19)], 13, c=(x, 16, 11.4)) for x in (-28, 0)]; m.sdf('fur', lambda p: np.sqrt(((p[..., 0] - 26) / 15) ** 2 + ((p[..., 1] - 16) / 9) ** 2 + ((p[..., 2] - 56) / 8) ** 2) * 9 - 9, (8, 5, 46), (44, 27, 66), 1.4); [ball(m, 'amber', (-34 + i * 7, 14 + (i % 2) * 7, 50.4), 3.6, 9) for i in range(6)]; m.box('starch', (-14, 16, 87), (30, 22, 7), 2); m.col = [bx((0, 16, 60), (46, 16, 60))]
@prop(floor=0)
def bottlesill(m):
    "The sill inside the door: a stone ledge, 148 long, with the newest bottles along it. Top z=58. Two places are left clear in the middle."
    m.box('blocks', (0, 12, 26), (148, 22, 52), 2); m.box('trim', (0, 13, 55), (154, 28, 6), 1.4); g = rng(63)
    for i in range(16): x = -70 + i * 9.4; abs(x) > 17 and bottle(m, (x, 9 + (i % 2) * 8, 58), i, s=g.uniform(.92, 1.06))
    m.col = [bx((0, 13, 29), (77, 14, 29))]
@prop(floor=0)
def house_longbox(m):
    "The long box, open at the top. 72 wide, 176 long, 52 high, a pillow in it. Lids are separate."
    m.box('slab', (0, 0, 5), (78, 182, 10), 2); [m.box('slab', (s * 31, 0, 30), (9, 172, 42), 1.6) for s in (-1, 1)]; [m.box('slab', (0, s * 82, 30), (54, 9, 42), 1.6) for s in (-1, 1)]; m.box('velvet', (0, 0, 15), (52, 156, 10), 3); m.box('starch', (0, 62, 23), (42, 22, 8), 3); m.box('velvet', (0, -10, 21), (50, 100, 5), 2); m.col = [bx((0, 0, 26), (39, 91, 26))]
def lid(m):
    m.box('slab', (0, 0, 5), (76, 180, 10), 2.4); m.box('trim', (0, 0, 11), (58, 162, 3), 1.2); Q = np.stack([[0, -1., 0], [0, 0, 1.], [-1., 0, 0]], 1); card(m, 'donot', 54, 54, (0, 10, 12.8), R=Q @ np.eye(3)); card(m, 'tally', 40, 60, (0, 0, -.4), R=np.stack([[0, 1., 0], [0, 0, -1.], [-1., 0, 0]], 1))
@prop(floor=0)
def boxlid(m): "The lid. DO NOT is cut into it; the tally marks are on the underside. Lies flat, origin at its underside."; lid(m); m.col = [bx((0, 0, 6), (38, 90, 6))]
@prop(floor=0, hav='wood')
def house_dressingtable(m):
    "A dressing table with no mirror. 104 wide, 40 deep, top z=54. Back y=0."
    m.box('timber', (0, 20, 52), (104, 40, 4), 1); [m.box('boards', (s * 38, 20, 38), (26, 36, 24), .8) for s in (-1, 1)]; [m.tube('timber', [(s * x, y, 26), (s * (x + 1), y, 12), (s * (x - 1), y, 0)], [2.4, 1.8, 1.2], 8) for s in (-1, 1) for x in (28, 48) for y in (6, 34)]; [ball(m, 'gold', (s * 38, 39, z), 1.5) for s in (-1, 1) for z in (33, 43)]; m.box('timber', (0, 2, 60), (104, 3, 12), 1)
    m.lathe('crystal', [(3, 0), (4.6, 2), (4.4, 6), (1.2, 8), (1.2, 10), (2, 11), (.01, 11.6)], 12, c=(-34, 18, 54)); bottle(m, (-26, 12, 54), 5, 'amber', .5); m.lathe('velvet', [(6, 0), (6, 3), (.01, 3.4)], 14, c=(-10, 16, 54)); m.tube('pearl', circ(4, 20, 57.8, (-10, 16)), .55, 6, closed=True); m.box('jet', (10, 15, 55), (12, 4, 1), .3); [m.box('jet', (5.6 + i * 1.4, 18, 55), (.5, 4, .7), .1) for i in range(7)]; m.box('starch', (30, 18, 54.8), (24, 16, 1.4), .5); [ball(m, k, (24 + i * 6, 18, 57), 2.4, 10) for i, k in enumerate(('red', 'starch', 'pearl'))]; m.col = [bx((0, 20, 40), (52, 20, 15)), bx((-38, 20, 14), (14, 18, 14)), bx((38, 20, 14), (14, 18, 14))]
@prop('static', 'cloth')
def velvetwall(m):
    "An opera house curtain, or a third of one, on a rail above the long box. 236 wide, moth-eaten at the hem. Back y=0."
    m.tube('timber', [(-124, 4, 200), (124, 4, 200)], 2.2, 7); [m.ball('gold', (s * 126, 4, 200), 4.2) if hasattr(m, 'ball') else m.lathe('gold', [(.01, -4), (3.6, -2), (3.6, 2), (.01, 4)], 10, c=(s * 126, 4, 200)) for s in (-1, 1)]
    xs = np.linspace(-118, 118, 65 if M.TOL else 80); hem = lambda x: 86 + 3 * math.sin(x * .07) + 2.2 * math.sin(x * .53) + (9 if 40 < x < 47 else 0); cloth(m, 'velvet', [[(x, 4.6 + (2.6 * math.sin(x * .30) + 1.1 * math.sin(x * .13 + 1)) * (1.15 - .35 * (1 - k)), 199 + (hem(x) - 199) * k) for x in xs] for k in np.linspace(0, 1, 3 if M.TOL else 7)])
    cloth(m, 'velvet', [[(x, 8.6 + 1.5 * math.sin(x * .30 + .5), 203 - k * (22 + 16 * abs(math.sin(math.pi * (x + 118) / 78.7)))) for x in xs] for k in np.linspace(0, 1, 2 if M.TOL else 5)])
    cloth(m, 'gold', [[(x, 9.4 + 1.5 * math.sin(x * .30 + .5), 203 - (22 + 16 * abs(math.sin(math.pi * (x + 118) / 78.7))) - k) for x in xs] for k in (0, 4.5)]); m.parts['velvet'] = [(P, N, U, C * .62) for P, N, U, C in m.parts['velvet']]  # it was scarlet once
@prop('static', 'wood')
def turnedportrait(m):
    "A good portrait in a good frame, hung with its face to the wall. 62 x 82. Back of the canvas, stretcher, cord."
    [m.box('gold', (s * 30, 2, 0), (6, 4, 86), 1) for s in (-1, 1)]; [m.box('gold', (0, 2, s * 40), (66, 4, 6), 1) for s in (-1, 1)]; m.box('linen', (0, 1.6, 0), (56, 1.4, 76), 0); m.box('timber', (0, 3, 0), (56, 2, 4), .4); [m.box('timber', (s * 26, 3, 0), (4, 2, 76), .4) for s in (-1, 1)]; [m.box('timber', (0, 3, s * 36), (56, 2, 4), .4) for s in (-1, 1)]
    m.tube('linen', [(-22, 3.4, 26), (0, 3.6, 21), (22, 3.4, 26)], .5, 6); m.box('parch', (14, 2.6, -20), (15, .4, 9), 0, R=rotz(0))
@prop('static', 'stone')
def cleansquare(m): "The clean square on the wall where one would hang. 52 x 66."; m.box('slab', (0, .25, 0), (52, .5, 66), 0); m.lathe('iron', [(1.4, 0), (1.2, 3), (.01, 3.6)], 7, c=(0, .4, 36), R=rotx(-90))
@prop(floor=0, hav='cloth')
def house_chaise(m):
    "A chaise in wine velvet, 140 long, head to the +x end. Front +y, back y=0."
    m.box('timber', (0, 26, 16), (138, 48, 6), 1.6); m.box('velvet', (-6, 27, 26), (126, 46, 15), 5); m.sdf('velvet', lambda p: np.maximum(np.maximum(np.abs(p[..., 1] - 27) - 23, np.abs(p[..., 2] - 42) - 22), np.abs(p[..., 0] - 58 - (p[..., 2] - 24) * .28) - 6), (44, 2, 18), (78, 52, 66), 1.9)
    [m.tube('timber', [(s * 60, y, 16), (s * 63, y, 8), (s * 60, y, 0)], [3, 2.2, 1.6], 8) for s in (-1, 1) for y in (8, 46)]; m.tube('velvet', [(44, 8, 38), (44, 46, 38)], 6, 12); m.box('black', (-24, 30, 34.6), (50, 40, 1.8), .7, R=rotz(6)); m.box('velvet', (0, 4, 44), (90, 5, 26), 2); m.col = [bx((0, 26, 17), (69, 25, 17)), bx((64, 27, 44), (12, 24, 20)), bx((0, 4, 42), (46, 3, 16))]
@prop(floor=0, hav='wood')
def gowntrunk(m):
    "A travelling trunk stood open, gowns two and a half centuries out of fashion half out of it. 86 x 46."
    m.box('timber', (0, 23, 3), (84, 44, 6), .8); [m.box('fur', (0, y, 19), (84, 3, 30), .8) for y in (2, 44)]; [m.box('fur', (s * 41, 23, 19), (3, 42, 30), .8) for s in (-1, 1)]; m.box('fur', (0, -2, 52), (84, 12, 38), 2, R=rotx(10)); [m.box('gold', (s * 41, y, z), (4.4, 4.4, 4.4), .6) for s in (-1, 1) for y in (3, 43) for z in (6, 33)]
    for i, k in enumerate(('velvet', 'black', 'sea', 'honey')): x = -30 + i * 19; cloth(m, k, [[(x + u * 13 + 2 * math.sin(v * 9), y + 1.4 * math.sin(u * 7 + i), z + 1.6 * math.sin(u * 5 + v * 3)) for u in np.linspace(-1, 1, 10)] for v, (y, z) in enumerate(((10, 28), (22, 36), (40, 37), (47, 33), (49 + i % 2 * 3, 18 - i * 3), (51 + i % 2 * 6, 5)))])
    m.box('starch', (8, 20, 32), (40, 20, 6), 2); m.col = [bx((0, 23, 18), (43, 24, 18)), bx((0, -2, 52), (42, 9, 19))]
for _k in range(3):
    def _g(m, k=_k):
        "A stack of unopened letters tied in ribbon. A different one is on top."
        g = rng(64)
        for i in range(8): m.box('parch', (g.uniform(-.6, .6), g.uniform(-.6, .6), .5 + i * .95), (17, 11.6, .9), .1, R=rotz(g.uniform(-4, 4)))
        card(m, 'letterbox', 17, 11.6, (0, 0, 8.2 + .1), R=rotz(k * 7 - 7) @ rotx(-90)); m.box(('red', 'velvet', 'gold')[k], (0, 0, 4), (1.4, 12.6, 8.7), .1); m.box(('red', 'velvet', 'gold')[k], (0, 0, 4), (18, 1.4, 8.7), .1); [m.tube(('red', 'velvet', 'gold')[k], [(0, 0, 8.6), (s * 2.6, 1.4, 10), (s * 4, 0, 8.7), (0, 0, 8.7)], .4, 5) for s in (-1, 1)]
    _g.__name__ = f'letters{_k}'; prop('static', 'cloth')(_g)
def pot(m, full):
    m.lathe('iron', [(6, 14), (13, 16), (17, 23), (17, 31), (14, 37), (15.6, 39), (15.6, 40.4), (13, 40.4), (12.6, 37.6), (15, 31), (15, 24), (.01, 18)], 20); [m.tube('iron', [(math.cos(a) * 12, math.sin(a) * 12, 17), (math.cos(a) * 16, math.sin(a) * 16, 0)], 1.3, 6) for a in (.5, 2.6, 4.7)]; ring(m, 'iron', 14.6, 1, 13); m.tube('iron', [(-15.6, 0, 38), (-16.6, 0, 44), (-14, 0, 47)], .8, 6); m.tube('iron', [(15.6, 0, 38), (16.6, 0, 44), (14, 0, 47)], .8, 6)
    g = rng(65); [m.box('coal' if full else 'char', (math.cos(a) * r, math.sin(a) * r, 2.6), (5, 4.4, 4), .8, R=rotz(a * 40)) for a, r in [(g.uniform(0, 6.3), 11 * g.random() ** .6) for _ in range(13)]]
    if full: m.lathe('red', [(14.2, 33), (.01, 33.2)], 20, caps=False); [ring(m, 'red', r, .24, 33.2, (1, -2), 14, 4) for r in (3.4, 6.6)]
    m.col = [bx((0, 0, 22), (16, 16, 20))]
@prop(floor=0, hav='metal')
def cauldron_empty(m): "She calls it the stock. Empty, and polished."; pot(m, False)
@prop(floor=0, hav='metal')
def cauldron_full(m): "A consomme. Warm, dark red, barely moving."; pot(m, True)
@prop(floor=0)
def emptybottle(m): "One bottle, empty, with the cork set neatly beside it."; bottle(m, (0, 0, 0), 2, cork=False); m.lathe('parch', [(.9, 0), (1, 1.6), (.01, 1.7)], 7, c=(6, 2, 0))
for _k, _mat in enumerate(('bottle', 'amber', 'crystal')):
    def _g(m, mat=_mat, k=_k): "Which bottle is open."; bottle(m, (0, 0, 0), 7 + k, mat, cork=False); m.lathe('parch', [(.9, 0), (1, 1.6), (.01, 1.7)], 7, c=(5, 3, 0)); [m.lathe('crystal', [(2.6, 0), (2.7, .4), (.4, .9), (.35, 5), (2.8, 7), (3.4, 11), (3.1, 11), (2.5, 7.4), (.01, 6.6)], 12, c=(-8, 2, 0)), m.lathe('red', [(2.9, 8.8), (.01, 8.9)], 12, c=(-8, 2, 0), caps=False)]
    _g.__name__ = f'openbottle{_k}'; prop('static', 'metal')(_g)
@prop(floor=0)
def wineglass(m): "A crystal glass, and something red in it."; m.lathe('crystal', [(3, 0), (3.1, .4), (.45, 1), (.4, 6), (3, 8), (3.8, 13), (3.5, 13), (2.8, 8.6), (.01, 7.6)], 14); m.lathe('red', [(3.2, 10), (.01, 10.1)], 14, caps=False)


# ---------------------------------------------------------------- the gallery and the well
@prop(floor=0)
def house_wellkerb(m):
    "The well: a round stone kerb, 105 out, 78 in, 36 high, and the shaft's throat below the water."
    n = 24
    for k, (z, h) in enumerate(((7, 14), (22, 14))):
        for i in range(12): a = (i + k * .5) * math.pi / 6; m.box('blocks', (math.cos(a) * 91, math.sin(a) * 91, z), (26, 47.4, h - .8), 1.6, R=rotz(math.degrees(a)))
    m.lathe('trim', [(105, 29), (107, 31), (107, 35), (105, 37), (78, 37), (76, 35), (76, 29)], 36, caps=False); m.lathe('char', [(77, 29), (77, 0)], 36, caps=False); P_, N_ = [], []
    a = np.linspace(0, 2 * math.pi, 37); m.tris('moss', [[(math.cos(t0) * 77.4, math.sin(t0) * 77.4, z0), (math.cos(t1) * 77.4, math.sin(t1) * 77.4, z0), (math.cos(t1) * 77.4, math.sin(t1) * 77.4, z1)] if q else [(math.cos(t0) * 77.4, math.sin(t0) * 77.4, z0), (math.cos(t1) * 77.4, math.sin(t1) * 77.4, z1), (math.cos(t0) * 77.4, math.sin(t0) * 77.4, z1)] for t0, t1 in zip(a[1:], a[:-1]) for z0, z1 in ((18, 29),) for q in (0, 1)])
    m.col = [bx((math.cos(t) * 91, math.sin(t) * 91, 18), (15, 25, 18.6), rotz(math.degrees(t))) for t in np.arange(12) * math.pi / 6] + [bx((0, 0, 9), (70, 70, 9))]
@prop('static', 'stone')
def wellwater(m): "Still water, a hand below the rim: z=27.6."; a = np.linspace(0, 2 * math.pi, 37); m.tris('water', [[(0, 0, 27.6), (math.cos(t0) * 77, math.sin(t0) * 77, 27.6), (math.cos(t1) * 77, math.sin(t1) * 77, 27.6)] for t0, t1 in zip(a[:-1], a[1:])])
@prop('effect', sway=17)
def wellglow(m): "The light that lives under it. Slow; it never flickers."; m.quad('waterglow', [(-76, -76, 28.2), (76, -76, 28.2), (76, 76, 28.2), (-76, 76, 28.2)]); m.quad('waterglow', [(-60, -60, 28.6), (60, -60, 28.6), (60, 60, 28.6), (-60, 60, 28.6)], uv=((1, 1), (0, 1), (0, 0), (1, 0)))
@prop(floor=0, hav='wood')
def welllid(m):
    "A wooden lid with an iron ring, 180 across, 5 thick. Lies flat; origin at its underside."
    r = 90
    for i in range(9): x = -80 + i * 20; h = math.sqrt(max(0, r * r - (abs(x) + 6) ** 2)); m.box('boards', (x, 0, 2.6), (19.4, 2 * h, 5), .7)
    [m.box('timber', (0, y, 6.4), (2 * math.sqrt(r * r - (abs(y) + 6) ** 2) - 8, 11, 3), .7) for y in (-44, 44)]; m.box('iron', (0, 0, 5.8), (12, 12, 1.4), .4); m.tube('iron', [(math.cos(a) * 9, 7 + math.sin(a) * 9 - 7, 7.2) for a in np.linspace(0, 6.283, 17)[:-1]], 1, 6, closed=True); m.col = [bx((0, 0, 3.4), (62, 62, 3.8)), bx((0, 0, 3.4), (86, 24, 3.8)), bx((0, 0, 3.4), (24, 86, 3.8))]
@prop(floor=0)
def house_plinthbowl(m):
    "A stone bowl on a plinth, rim z=66, a brass plate under it. Water is separate."
    m.box('trim', (0, 0, 4), (40, 40, 8), 1.6); m.box('blocks', (0, 0, 27), (28, 28, 40), 1.4); m.box('trim', (0, 0, 49), (36, 36, 6), 1.4); m.lathe('slab', [(9, 52), (14, 53), (21, 59), (23, 66), (20.6, 66), (18, 60), (10, 56), (.01, 55.4)], 22); m.box('gold', (0, 15.2, 33), (19, 1.4, 8), .3); m.col = [bx((0, 0, 26), (19, 19, 26)), bx((0, 0, 59), (20, 20, 7))]; m.hull([(math.cos(a) * 23, math.sin(a) * 23, z) for a in np.arange(8) * .785 for z in (52, 70)])
@prop(floor=0)
def bowlwater(m): "The water in all six bowls, z=63.4, from the middle between them."; [m.lathe('water', [(19.6, 63.4), (.01, 63.5)], 22, c=(x, y, 0), caps=False) for x in (-198, 198) for y in (-104, 0, 104)]
@prop('effect', sway=13)
def bowlglow(m): [m.quad('waterglow', [(x - 19, y - 19, 63.9), (x + 19, y - 19, 63.9), (x + 19, y + 19, 63.9), (x - 19, y + 19, 63.9)]) for x in (-198, 198) for y in (-104, 0, 104)]
@prop('static', 'cloth')
def mosspatch(m): "Moss, about 80 across, flat to a floor."; pool(m, 34, 66, 'moss', .8, .5); g = rng(67); [ball(m, 'moss', (g.normal(0, 17), g.normal(0, 13), 0), g.uniform(2, 6), 7, (1, 1, .5)) for _ in range(20)]
@prop('static', 'cloth')
def mosswall(m): "Moss coming down a wall, 70 wide, 60 high, top at the origin."; g = rng(68); [m.sdf('moss', lambda p, x=x, L=L, r=r: np.sqrt((p[..., 0] - x) ** 2 + (p[..., 1] * 2.4) ** 2 + (np.maximum(0, -p[..., 2] - L) + np.maximum(0, p[..., 2])) ** 2) - r * (1 + .2 * np.sin(p[..., 2] * .7)), (x - r * 1.4, -3, -L - r * 1.3), (x + r * 1.4, r, r * 1.3), 1.8) for x, L, r in [(-32 + i * 8, g.uniform(8, 52), g.uniform(4, 6.4)) for i in range(9)]]
@prop('static', 'cloth')
def fern(m):
    "A fern, 60 across, 40 high."
    g = rng(69)
    for i in range(11):
        a = i * .571 + g.uniform(-.2, .2); L = g.uniform(24, 36); h = g.uniform(18, 34); pts = [np.array([math.cos(a) * L * t, math.sin(a) * L * t, h * math.sin(t * 2.2) + .4]) for t in np.linspace(0, 1, 9)]; m.tube('moss', pts, [.6 - .05 * j for j in range(9)], 4); s = np.array([-math.sin(a), math.cos(a), 0])
        T = [[p, p + d * s * 7 * (1 - j / 9.5) + np.array([0, 0, -1.2]), q] for j, (p, q) in enumerate(zip(pts[1:-1], pts[2:])) for d in (-1, 1)]; m.tris('moss', T); m.tris('moss', [t[::-1] for t in T])
@prop(floor=0)
def sodbench(m):
    "A stone bench with a cushion that has given up. 120 x 40, seat z=34."
    m.box('slab', (0, 0, 31), (122, 42, 7), 2); [m.box('blocks', (s * 42, 0, 14), (16, 34, 28), 1.6) for s in (-1, 1)]; m.sdf('sea', lambda p: np.sqrt((np.maximum(0, np.abs(p[..., 0] - 16) - 18)) ** 2 + (np.maximum(0, np.abs(p[..., 1]) - 11)) ** 2 + ((p[..., 2] - 36) / .6) ** 2) - 5 + .6 * np.sin(p[..., 0] * .4), (-10, -18, 33), (44, 18, 41), 1.5); m.col = [bx((0, 0, 17), (61, 21, 17))]
@prop(floor=0)
def wellcup(m): "The cup on the kerb. Always full to the brim."; m.lathe('slab', [(2.6, 0), (3.6, 1), (4, 6), (4.2, 8), (3.6, 8), (3.4, 7.2), (.01, 7.4)], 13); m.lathe('water', [(3.7, 7.7), (.01, 8.3)], 13, caps=False)
@prop(hav='cloth')
def towelrail(m):
    "A rail Eira put up. Twelve towels, all wet. 130 wide."
    m.tube('timber', [(-66, 9, 0), (66, 9, 0)], 1.5, 8); [m.tube('timber', [(s * 60, 0, 0), (s * 60, 9, 0)], 1.7, 7) for s in (-1, 1)]; g = rng(70)
    for i in range(12): x = -58 + i * 10.5; L = g.uniform(26, 38); k = ('linen', 'starch', 'sea')[i % 3]; cloth(m, k, [[(x + u * 4.7, y + .5 * math.sin(u * 5), z) for u in np.linspace(-1, 1, 5)] for y, z in ((7.2, -L * .8), (7.2, -3), (9, 1.8), (10.9, -3), (11 + g.uniform(0, 1), -L))])
@prop(floor=0, hav='metal')
def foundrow(m):
    "Things brought up from every water in Skyrim, in order of how they sound. On a ledge 150 long, faces +y. A gap is left for the cog."
    t = P.R['boots'](); q = [v for v in t.parts.values()]; m.add(Mesh(), collide=False); s = Mesh(); s.sdf('fur', lambda p: np.minimum(np.maximum(np.hypot(p[..., 0], p[..., 1] + 3) - 4.4, np.abs(p[..., 2] - 9) - 9), np.sqrt((p[..., 0] / 1) ** 2 + ((p[..., 1] - 3) / 2.2) ** 2 + ((p[..., 2] - 2.4) / .8) ** 2) - 4.4), (-6, -9, .05), (6, 14, 19), .9); m.add(s, (-66, 0, 0), -20, collide=False)
    m.tube('fur', [(-46, 2, 1.4), (-39, 2, 1.4)], 1, 7); m.box('iron', (-38, 2, 1.6), (2, 13, 2.4), .5); m.box('iron', (-32, 2, 1.6), (11, 4.4, 1), .3); ball(m, 'gold', (-47.4, 2, 1.6), 1.7, 8)
    for i, k in enumerate((5, 4, 3, 2)): [m.lathe('gold' if i % 2 else 'iron', [(1.8, 0), (1.8, .4), (.01, .4)], 10, c=(4 + i * 6, 2 + (j % 2) * .3, j * .42)) for j in range(k)]
    m.lathe('wood', [(3, 0), (3.4, .6), (3, 2), (.01, 2)], 10, c=(32, 2, 0)); m.tube('gold', [(32 + math.cos(a) * 1.4, 2, 3.4 + math.sin(a) * 1.4) for a in np.linspace(0, 6.28, 13)[:-1]], .28, 5, closed=True); ball(m, 'crystal', (32, 2, 5.1), .7, 6); bottle(m, (46, 3, 3), 8, 'crystal', .9, tip=rotz(20) @ rotx(-84)); m.tube('parch', [(46, 5, 3), (43, 14, 3)], 1, 6)
for _k in range(3):
    def _g(m, k=_k):
        "The newest found thing, at the end of the row."
        if k == 0: m.lathe('gold', [(5, 0), (6, 1.4), (6, 2), (4.6, 1), (.01, .8)], 12, R=rotx(24), c=(0, 0, 2))  # half a dish
        if k == 1: m.lathe('iron', [(6.6, 0), (7, 3), (5.6, 8), (2, 10.4), (.01, 10.8)], 13); m.box('iron', (0, 6.6, 3), (1.4, 1, 6), .3)
        if k == 2: m.box('horn', (0, 0, 1.2), (14, 4, 1), .4); [m.box('horn', (-6 + i * 1.5, 3, 1.2), (.7, 4, .7), .1) for i in range(9)]
    _g.__name__ = f'found{_k}'; prop('static', 'metal')(_g)
@prop(floor=0)
def shells(m):
    "Shells, stacked by size."
    for i, r in enumerate((7, 6.2, 5.4, 4.6, 3.8, 3)): m.lathe('horn' if i % 2 else 'pearl', [(r, 0), (r * .96, .6), (r * .6, 1.7), (.01, 2.2)], 12, c=(0, 0, i * 1.7), R=rotz(i * 20) @ rotx(5 - i * 2))
    for i, r in enumerate((4.6, 4, 3.4)): m.lathe('pearl', [(r, 0), (r * .9, .6), (.01, 1.8)], 11, c=(13, 1, i * 1.5))
@prop(hav='cloth')
def liveshere(m):
    "A small square of linen. In gold thread: LINN. LIVES HERE."
    m.box('timber', (0, 1.2, 0), (32, 2.4, 32), .6); m.box('linen', (0, 2.3, 0), (27, .8, 27), .2)
    F = {'L': ((0, 4), (0, 0), (2.4, 0)), 'I': ((1.2, 4), (1.2, 0)), 'N': ((0, 0), (0, 4), (2.4, 0), (2.4, 4)), 'V': ((0, 4), (1.2, 0), (2.4, 4)), 'E': ((2.4, 4), (0, 4), (0, 2), (1.8, 2.1), (0, 1.9), (0, 0), (2.4, 0)), 'S': ((2.4, 3.6), (1.2, 4), (0, 3), (2.4, 1), (1.2, 0), (0, .4)), 'H': ((0, 0), (0, 4), (0, 2), (2.4, 2), (2.4, 4), (2.4, 0)), 'R': ((0, 0), (0, 4), (2.2, 3.6), (2.2, 2.4), (0, 2), (2.4, 0)), '.': ((.4, 0), (.4, .5))}
    for z, s, k in ((4.4, 'LINN.', 1.25), (-3, 'LIVES', .95), (-9.4, 'HERE.', .95)): x = len(s) * 1.75 * k; [m.tube('gold', [(x - i * 3.5 * k - a * k, 3, z + b * k) for a, b in F[ch]], .34, 5) for i, ch in enumerate(s)]
@prop('static', 'cloth')
def crossstitch(m): "Gold cross-stitches all round the linen square."; [m.tube('gold', [(x - .8, 3, z - .8), (x + .8, 3, z + .8)], .2, 4) for x in range(-12, 13, 3) for z in (-12, 12)]


# ---------------------------------------------------------------- what turns up in the hall
@prop(floor=0)
def cup_eira(m): "A tiny cup with a needle stuck in the saucer."; m.lathe('starch', [(3.4, 0), (5, .7), (5.2, 1.1), (.01, .8)], 14); cup(m, 'starch', (0, 0, .8), 2.4, 4.2, 'amber'); m.tube('gold', [(4, 1.4, .9), (6.4, 2.4, 6)], .16, 4)
@prop(floor=0, hav='metal')
def cup_azh(m): "An iron mug."; cup(m, 'iron', (0, 0, 0), 3.8, 7.4, 'char'); handle(m, 'iron', (0, 0, 0), 3.8, 7.4)
@prop(floor=0)
def cup_maud(m): "A wax-spotted cup, and the honey pot."; cup(m, 'rough', (0, 0, 0), 3.6, 6.4, 'amber'); g = rng(71); [ball(m, 'wax', (math.cos(a) * 3.7, math.sin(a) * 3.7, g.uniform(1, 6)), g.uniform(.3, .8), 5) for a in np.arange(9) * .7]; m.lathe('amber', [(3.4, 0), (4.6, 2), (4.4, 6), (3.4, 7.4), (3.8, 8.2), (.01, 8.2)], 13, c=(11, 2, 0)); m.tube('timber', [(11, 2, 7), (14, 3, 14)], .4, 5)
@prop(floor=0, hav='wood')
def cup_gud(m): "A full mug nobody touches."; m.lathe('timber', [(4.6, 0), (4.2, 1), (4., 8), (4.4, 9.6), (3.6, 9.6), (3.4, 8.8), (.01, 8.8)], 12); [m.lathe('iron', [(4.36, z), (4.36, z + 1)], 12, caps=False) for z in (1.6, 6.6)]; handle(m, 'timber', (0, 0, 0), 4.2, 9, t=.8); [ball(m, 'starch', (math.cos(a) * r, math.sin(a) * r, 9.2), 1.1, 6) for a, r in ((0, 0), (1, 2), (2.6, 2.2), (4, 2), (5.3, 2.2))]
@prop(floor=0)
def cup_quin(m): "A crystal glass."; m.add(P.R['wineglass'](), collide=False)
@prop(floor=0)
def cup_linn(m): "A cup that is always full to the brim, and the wet ring it stands in."; m.add(P.R['wellcup'](), collide=False); pool(m, 6, 72)
@prop('static', 'metal')
def pothooks(m): "Pot-hooks by the fire, forged this week. 40 wide, hang from the origin."; m.box('iron', (0, 1.4, 0), (44, 2.4, 4), .5); [m.tube('iron', [(x, 2.4, 0), (x, 4, -8), (x, 4, -L), (x, 7, -L - 4), (x, 9, -L)], .8, 6) for x, L in ((-16, 18), (-5, 26), (6, 18), (17, 32))]; m.lathe('iron', [(9, 0), (10, 1.4), (9.4, 1.4), (.01, .5)], 14, c=(17, 9, -48), R=rotx(-84)); m.tube('iron', [(17, 9, -40), (17, 9, -32)], .8, 6)
@prop(floor=0)
def goodglasses(m): "Six good glasses and a decanter on a tray."; m.box('jet', (0, 0, .6), (40, 20, 1.2), .3); [m.add(P.R['wineglass'](), (-14 + (i % 3) * 8, -4 + (i // 3) * 9, 1.2), scale=.86, collide=False) for i in range(6)]; m.lathe('crystal', [(4, 0), (6, 2), (5.4, 8), (1.6, 12), (1.6, 16), (2.6, 17), (.01, 17)], 14, c=(13, 0, 1.2)); m.lathe('red', [(5.6, 6), (.01, 6.1)], 14, c=(13, 0, 1.2), caps=False)
@prop(floor=0)
def nodrip(m): "One candle that doesn't drip, on a brass stick. Wick z=24.8."; m.lathe('gold', [(6, 0), (6.2, .8), (2, 2), (1.2, 7), (2.6, 9), (3, 10), (.01, 10)], 14); m.lathe('wax', [(1.9, 10), (1.9, 22.4), (1.5, 23), (.01, 22.6)], 12); m.tube('iron', [(0, 0, 22.4), (.3, 0, 24.6)], .22, 4)
fl('flame_one', [(0, 0, 0)], 1., 4.9)
@prop(floor=0, hav='metal')
def breakfast(m): "Laid: a plate, a knife, a folded cloth, two eggs. The bread and cheese are real and separate."; m.lathe('iron', [(8, 0), (12, 1), (12.4, 1.8), (11.6, 1.8), (.01, .9)], 18); [ball(m, 'starch', (s * 3.4, 1, 3.2), 2.6, 9, (1, 1, .8)) for s in (-1, 1)]; [ball(m, 'amber', (s * 3.4, 1.4, 5), 1.1, 7) for s in (-1, 1)]; m.box('starch', (-18, 0, .8), (9, 13, 1.4), .3); m.box('iron', (17, 0, .5), (1.4, 16, .4), .1)
@prop(floor=0)
def placesetting(m): "A supper place: plate, bowl, knife, cup."; m.lathe('iron', [(8, 0), (12, 1), (12.4, 1.8), (11.6, 1.8), (.01, .9)], 18); m.lathe('wood', [(4, 1), (7.4, 3), (8, 6), (7.4, 6), (6, 3.6), (.01, 3)], 15); m.lathe('amber', [(7.2, 5.2), (.01, 5.3)], 15, caps=False); m.box('iron', (16, 0, .5), (1.4, 16, .4), .1)
@prop(floor=0)
def supper(m):
    "What is for supper, down the middle of the long table: a round pie, a pot with a ladle in it, a roast bird, bread. x runs along the table; its middle is 0. It leaves room for the candles and the jugs."
    g = rng(17); board = lambda x, r: m.lathe('boards', [(.01, .2), (r, .2), (r + .5, 1), (r, 1.9), (.01, 1.9)], 22, c=(x, 0, 0))
    board(-70, 11.5); m.lathe('bread', [(9, 1.9), (10, 4), (10.6, 6.4), (9.4, 7), (8, 6.9), (4, 8.4), (.01, 8.9)], 24, c=(-70, 0, 0)); [m.tube('bread', [(-70 + math.cos(a) * 9.6, math.sin(a) * 9.6, 7), (-70 + math.cos(a + .2) * 10.3, math.sin(a + .2) * 10.3, 7.4)], 1., 5) for a in np.arange(20) * math.pi / 10]
    m.lathe('iron', [(6, 1.4), (9.4, 3), (11.4, 7), (11, 11), (9.6, 13.4), (10.8, 14.6), (9.4, 14.2), (9, 12.4), (.01, 12.2)], 22, c=(-33, 0, 0)); [m.lathe('iron', [(.6, 0), (1.1, 1.6), (.9, 3)], 6, c=(-33 + math.cos(a) * 7, math.sin(a) * 7, 0)) for a in (.4, 2.5, 4.6)]; m.lathe('honey', [(9.1, 12.3), (5, 12.5), (.01, 12.6)], 18, c=(-33, 0, 0)); m.tube('wood', [(-36, 2, 12), (-41, 5, 17), (-47, 8, 24)], [.7, .6, .8], 6)
    board(86, 12.5); m.lathe('bread', [(3, 2), (8, 4), (8.6, 7.6), (6, 11), (.01, 12)], 18, c=(86, 0, 0)); [(m.tube('bread', [(86 + 4, s * 6.4, 6), (86 + 9, s * 7.6, 7), (86 + 13, s * 5.6, 8)], [3, 2.4, 1.1], 8), m.tube('bone', [(86 + 13, s * 5.6, 8), (86 + 16.4, s * 5, 9)], [.7, .9], 6)) for s in (-1, 1)]; [m.lathe('green', [(.01, 0), (1.6, .4), (1.2, 1.2), (.01, 1.4)], 7, c=(86 + math.cos(a) * 11, math.sin(a) * 10, 1.9)) for a in g.uniform(0, 6.28, 9)]
    for x, y, a in ((-140, 4, 20), (-145, -5, -10)): t = Mesh(); t.lathe('bread', [(.01, -9), (3, -8), (4.2, -4), (4.4, 0), (4.2, 4), (3, 8), (.01, 9)], 12); P, N, U, C = t.get('bread'); m.add(t, (x, y, 3.6), R=rotz(a) @ roty(90) @ np.diag([1., 1., 1.]), collide=False)

@prop(floor=0)
def chipstone(m):
    "A small stone chip with a few words cut in it. It leans. Generous hull."
    m.box('slab', (0, 0, 7), (13, 2.4, 14), 1.1, R=rotx(-14)); [m.tube('char', [(-4.6, 1.8 - .24 * (z - 7) * -1 * .9 + .1, z), (4.6 - (i % 2) * 2.4, 1.8 + .22 * (z - 7) + .1, z)], .2, 4) for i, z in enumerate((10.6, 8.4, 6.2, 4))]; m.hull([(x, y, z) for x in (-8, 8) for y in (-5, 6) for z in (0, 16)])
@prop('clutter', 'cloth', 1, floor=0)
def slipnote(m): "The slip in the Ledger."; m.box('parch', (0, 0, .3), (10, 15, .5), .1); m.hull([(x, y, z) for x in (-5, 5) for y in (-7.5, 7.5) for z in (0, 2.4)])
@prop(floor=0, hav='wood')
def heightboard(m):
    "A plank with everybody's height cut into it. Back at y=0, on the floor. Notches where their heads really come."
    m.box('timber', (0, 1.6, 89), (19, 3, 178), .5)
    for z, k in ((58, 'parch'), (120.6, 'parch'), (123.4, 'ice'), (125.8, 'gold'), (128.4, 'velvet'), (130, 'starch'), (132.2, 'honey'), (148.5, 'char'), (166.5, 'char')): m.box('char', (-3.4, 3.2, z), (10.5, .5, .55), 0); m.box(k, (5.6, 3.2, z + 1.2), (4.4, .5, 1.9), .2)
    m.box('starch', (-3.4, 3.2, 126.9), (10.5, .55, .5), 0); m.hull([(x, y, z) for x in (-11, 11) for y in (0, 6) for z in (20, 178)])
@prop(floor=0, hav='wood')
def stoatthing(m): "A stoat. It has been fixed."; m.box('timber', (0, 0, 1), (26, 9, 2), .5); m.tube('parch', [(-9, 0, 3), (-6, 0, 6), (2, 0, 6.4), (7, 0, 9), (9, 0, 13), (11.4, 0, 13.6)], [1.4, 2.4, 2.4, 2, 1.8, .7], 9); m.tube('parch', [(-9, 0, 4), (-15, 0, 6), (-17, 0, 10)], [1.1, .9, .6], 7); m.tube('char', [(-17, 0, 10), (-17.4, 0, 12)], [.7, .1], 6); [m.tube('parch', [(x, s * 1.4, 5), (x, s * 1.8, 2)], .7, 5) for x in (-6, 5) for s in (-1, 1)]; [ball(m, 'jet', (10, s * 1.2, 14.2), .4, 5) for s in (-1, 1)]; [ball(m, 'parch', (8.6, s * 1.4, 15), .7, 5) for s in (-1, 1)]; m.tube('gold', [(-4, 2.5, 6), (3, 2.5, 6.6)], .2, 4)


# ---------------------------------------------------------------- small tables and handles
@prop(floor=0, hav='wood')
def roundtable(m):
    "A turned table, 40 across, top z=46.4."
    m.lathe('wood', [(20, 43.6), (20.6, 44.4), (20.6, 45.8), (20, 46.4), (.01, 46.4)], 22); m.lathe('timber', [(4, 6), (3, 14), (4.4, 24), (2.8, 36), (6, 43.6)], 12, caps=False)
    for i in range(3): a = i * 2.094 + .5; m.tube('timber', [(math.cos(a) * 3, math.sin(a) * 3, 9), (math.cos(a) * 11, math.sin(a) * 11, 6), (math.cos(a) * 16, math.sin(a) * 16, 1)], [2, 1.7, 1.3], 7)
    m.col = [bx((0, 0, 45), (18, 18, 1.6)), bx((0, 0, 22), (5, 5, 22))]
@prop(floor=0, hav='wood')
def sidetable(m):
    "A small dark table, 44 x 34, top z=48.2."
    m.box('timber', (0, 0, 46.6), (44, 34, 3.2), .7); m.box('boards', (0, 0, 41), (36, 26, 8), .5); [m.tube('timber', [(sx * 16, sy * 11, 40), (sx * 17.5, sy * 12.4, 14), (sx * 16.4, sy * 11.6, 0)], [2, 1.5, 1.1], 8) for sx in (-1, 1) for sy in (-1, 1)]; m.tube('gold', [(-3, 13.4, 41), (0, 15, 40), (3, 13.4, 41)], .5, 6)
    m.col = [bx((0, 0, 24), (21, 16, 24))]
@prop(floor=0, hav='wood')
def stillpost(m):
    "A post against the wall for pinned papers. Back at y=0, face at y=6.6."
    m.box('timber', (0, 3.2, 88), (13, 6.4, 176), .8); m.box('timber', (0, 4, 172), (19, 8, 8), .8); m.col = [bx((0, 3.2, 88), (6.5, 3.2, 88))]
@prop(floor=0, hav='cloth')
def leaseflat(m): "The lease, lying on a table, weighted with a coin."; card(m, 'lease', 20, 25, (0, 0, .5), R=rotx(-90)); m.box('parch', (0, 0, .2), (21, 26, .3), 0); m.lathe('gold', [(1.5, .5), (1.5, .9), (.01, .9)], 12, c=(6, 9, 0)); m.hull([(x, y, z) for x in (-13, 13) for y in (-16, 16) for z in (0, 9)])
@prop(floor=0, hav='wood')
def leaseflat_signed(m): "The same, signed."; card(m, 'lease_signed', 20, 25, (0, 0, .5), R=rotx(-90)); m.box('parch', (0, 0, .2), (21, 26, .3), 0); m.hull([(x, y, z) for x in (-13, 13) for y in (-16, 16) for z in (0, 9)])
@prop(floor=0, hav='metal')
def longboxhandle(m):
    "An iron ring on the near side of the long box, and a hull over the whole of it, so pointing at it is easy. Built to sit on house_longbox."
    m.box('iron', (36.2, 0, 34), (1.6, 14, 14), .4); m.tube('iron', [(37.6 + .4 * math.sin(a), math.cos(a) * 7, 29 + math.sin(a) * 7) for a in np.linspace(0, 6.283, 17)[:-1]], .9, 6, closed=True); m.col = [bx((0, 0, 32), (40, 92, 32))]
@prop(floor=0, hav='metal')
def ringhandle(m):
    "The lid's iron ring, standing up, with a wide hull. Sits on welllid."
    m.tube('iron', [(math.cos(a) * 9, 0, 16 + math.sin(a) * 9) for a in np.linspace(0, 6.283, 19)[:-1]], 1.1, 7, closed=True); m.box('iron', (0, 0, 6.4), (8, 8, 2), .4); m.hull([(x, y, z) for x in (-34, 34) for y in (-34, 34) for z in (0, 34)])
@prop('static', 'metal')
def lampchain(m):
    "What a hanging lantern hangs from. Origin at the bottom link, 26 long, the last of it inside the vault."
    for i in range(7): z = .6 + i * 3.4; m.tube('iron', [((1.5 * math.cos(a) if i % 2 else 0), (0 if i % 2 else 1.5 * math.cos(a)), z + 2.2 * math.sin(a)) for a in np.linspace(0, 6.283, 9)[:-1]], .34, 4, closed=True)
    m.lathe('iron', [(.01, 20.6), (3.2, 21.4), (4, 23.4), (4, 26)], 8)
@prop(floor=0, hav='metal')
def lanternlow(m):
    "A lantern on a three-legged stand. Flame sits at z=78."
    for i in range(3): a = i * 2.094 + .4; m.tube('iron', [(math.cos(a) * 2, math.sin(a) * 2, 60), (math.cos(a) * 9, math.sin(a) * 9, 30), (math.cos(a) * 15, math.sin(a) * 15, 0)], [1.1, .9, .9], 5)
    m.lathe('iron', [(8, 68), (9, 69), (9, 70.4), (7, 71), (.01, 71)], 12); ring(m, 'iron', 6, .5, 40); m.add(P.candle_on(21, 6, 2.6), (0, 0, 71), collide=False)
    for i in range(6): a = i * 1.047; m.tube('iron', [(math.cos(a) * 8, math.sin(a) * 8, 70), (math.cos(a) * 8, math.sin(a) * 8, 90)], .5, 3)
    m.lathe('iron', [(9, 90), (9.4, 91), (7, 95), (3, 98), (1.4, 101), (.01, 101)], 12); m.tube('iron', [(3 * math.cos(a), 0, 103 + 3 * math.sin(a)) for a in np.linspace(0, 6.283, 13)[:-1]], .4, 5, closed=True)
    m.tube('iron', [(0, 0, 60), (0, 0, 69)], 1.6, 8); m.col = [bx((0, 0, 50), (11, 11, 50))]
@prop(floor=0, hav='cloth')
def housecandle(m):
    "A small candle in a dish with a ring to carry it by. Flame sits at z=17.4. Generous hull."
    m.lathe('gold', [(5.6, 0), (6.6, .8), (7, 2.2), (6.4, 2), (5.4, 1), (.01, 1)], 18); m.tube('gold', [(6.6 + 2.4 + 2.4 * math.cos(a), 0, 2.4 + 2.2 * math.sin(a)) for a in np.linspace(0, 6.283, 13)[:-1]], .5, 6, closed=True); m.add(P.candle_on(33, 12.6, 2.4), (0, 0, 1), collide=False)
    m.hull([(8 * math.cos(a), 8 * math.sin(a), z) for a in np.arange(8) * .785 for z in (0, 24)])
@prop('clutter', 'wood', 6, floor=-1.6)
def mallet(m):
    "A smith's hand hammer that somebody left."
    m.tube('wood', [(-16, 0, 1.6), (0, 0, 1.6), (12, 0, 1.6)], [1.5, 1.2, 1.1], 8); m.box('iron', (13, 0, 1.6), (5, 13, 5), .8); m.col = [bx((-2, 0, 1.6), (15, 1.6, 1.6)), bx((13, 0, 1.6), (2.6, 6.6, 2.6))]


# ---------------------------------------------------------------- papers to press: the page itself is a book, the pen beside it is the yes
@prop(floor=0, hav='cloth')
def registerpages(m):
    "The register's open pages and the pen across the blank line. Sits exactly where registerstand does."
    R = rotx(-32); c = np.array([0, 0, 70.]); Q = R @ rotx(-90); [card(m, k, 19.6, 25, c + R @ np.array([s * 10.6, 0, 5.4]), R=Q) for s, k in ((1, 'register'), (-1, 'pattern'))]
    m.tube('linen', [c + R @ np.array([4, -4, 6]), c + R @ np.array([18, -1, 7])], [.2, .7], 5); m.hull([c + R @ np.array([x, y, z]) for x in (-22, 22) for y in (-14, 14) for z in (4.6, 8)])
def quill(m, a, b):
    "A feather from a to b, nib at a."
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); s = np.cross(d, (0, 1, 0)); s /= np.linalg.norm(s); m.tube('starch', [a, b], [.18, .3], 5)
    for k in (1, -1): P_ = [a + (b - a) * t + s * k * w for t, w in ((.4, 0), (.5, 1.5), (.7, 2.1), (.9, 1.6), (1.04, .2))]; Q_ = [a + (b - a) * t for t in (.4, .5, .7, .9, 1.04)]; [m.quad('starch', q) for i in range(4) for q in ((Q_[i], Q_[i + 1], P_[i + 1], P_[i]), (P_[i], P_[i + 1], Q_[i + 1], Q_[i]))]
@prop(hav='wood')
def penhook(m):
    "A pen on a string beside a paper on the wall. Back y=0; a wide hull, because a pen is a small thing to point at."
    m.box('timber', (0, .8, 10), (9, 1.6, 6), .4); m.tube('iron', [(0, 1.4, 10), (0, 4, 10), (0, 4.6, 11.6)], .35, 6); m.tube('linen', [(0, 4.2, 10.4), (1.4, 3.6, 4), (-.6, 3.2, -2)], .16, 4); quill(m, (.4, 3.2, -11), (-1.6, 3.6, 7)); m.box('iron', (6.6, 2.6, 8.4), (3.6, 3.6, 4.4), .8)
    m.hull([(x, y, z) for x in (-9, 9) for y in (0, 7) for z in (-13, 16)])
@prop(floor=0)
def quillpot(m):
    "An ink pot with a pen in it."
    m.lathe('iron', [(3.2, 0), (3.8, 1), (3.8, 4), (2.2, 5.4), (2.2, 6.4), (.01, 6)], 12); quill(m, (0, 0, 4), (4.4, 0, 20)); m.hull([(x, y, z) for x in (-7, 7) for y in (-7, 7) for z in (0, 21)])
@prop('clutter', 'metal', .5, floor=-.6)
def housekey(m):
    "One of six, all cut the same."
    m.tube('iron', [(-6.4 + 2.5 * math.cos(a), 2.5 * math.sin(a), 0) for a in np.linspace(0, 6.283, 15)[:-1]], .55, 6, closed=True); m.tube('iron', [(-3.9, 0, 0), (7.4, 0, 0)], [.62, .56], 7); m.lathe('gold', [(.9, -.5), (1.1, 0), (.9, .5)], 10, c=(-3.4, 0, 0), R=roty(90)); [m.box('iron', (x, 1.7, 0), (1.1, 2.6, .7), .1) for x in (4.6, 6.8)]
    m.hull([(x, y, z) for x in (-9, 7.6) for y in (-2.6, 3) for z in (-.7, .7)])
@prop(floor=0, hav='cloth')
def letterfold(m):
    "A letter with a very large seal, propped for somebody to find."
    m.box('parch', (0, 0, .5), (15, 10, .8), .1); m.box('parch', (0, 1.6, 1.1), (14.4, 6.6, .5), .1); m.lathe('red', [(2.1, 1.2), (2.3, 1.7), (1.5, 2.1), (.01, 2)], 13, c=(0, -.6, 0)); m.hull([(x, y, z) for x in (-9, 9) for y in (-7, 7) for z in (0, 4)])
@prop(floor=0, hav='stone')
def redbottle(m):
    "Something red, turned so the label can be read from below."
    bottle(m, (0, 0, 0), 4, 'red'); m.lathe('parch', [(3.2, 3), (3.2, 7.6)], 14, caps=False); m.hull([(x, y, z) for x in (-4, 4) for y in (-4, 4) for z in (0, 20)])
@prop('clutter', 'metal', 3, prn='WeaponDagger', floor=None)
def paringknife(m):
    "A small knife with a worn grip. Grip at the origin, blade along +z. Four men, and a great many turnips."
    for a, z0, b, z1 in ((1.5, 5, 1.45, 14), (1.45, 14, 1.1, 21), (1.1, 21, .05, 26.5)):
        for s in (1, -1): q = [(-1.2, s * .28, z0), (a, 0, z0), (b, 0, z1), (-1.2 + (z1 > 25) * 1.2, s * .28 * (z1 < 25), z1)]; q = q if s > 0 else q[::-1]; m.tris('iron', [q[0], q[1], q[2], q[0], q[2], q[3]])
        m.tris('iron', [(-1.2, .28, z0), (-1.2 + (z1 > 25) * 1.2, .28 * (z1 < 25), z1), (-1.2, -.28, z0)])
        if z1 < 25: m.tris('iron', [(-1.2, -.28, z0), (-1.2, .28, z1), (-1.2, -.28, z1)])
    m.lathe('jet', [(1.5, -7), (1.9, -6), (1.5, -3), (1.8, 0), (1.4, 3), (1.7, 5), (.01, 5.4)], 9, R=np.diag([1., .72, 1.])); m.lathe('gold', [(1.7, 4.4), (1.9, 5), (1.7, 5.6)], 9, R=np.diag([1., .72, 1.]), caps=False); m.col = [bx((0, 0, 10), (2, 1.2, 17))]
@prop('clutter', 'metal', 13, prn='WeaponMace', floor=None)
def gudhammer(m):
    "Her hammer. Made for a bigger hand, or a more certain one. Grip at the origin, head up +z."
    m.tube('wood', [(0, 0, -12), (.3, 0, 8), (0, 0, 34), (0, 0, 46)], [2., 1.7, 1.6, 1.7], 9); [m.lathe('fur', [(2.1, z), (2.4, z + 1), (2.1, z + 2)], 9, caps=False) for z in (-9, -6, -3, 0, 3)]
    m.box('iron', (0, 0, 44), (8.4, 9, 9), 1.1); m.box('iron', (9, 0, 44), (11, 8, 8), 1.6); m.box('iron', (-9.4, 0, 44), (12, 3.4, 8), 1.2); [m.lathe('gold', [(4.7, x), (5, x + .8), (4.7, x + 1.6)], 4, c=(0, 0, 44), R=roty(90), caps=False) for x in (3.6,)]; m.lathe('ember', [(1.5, 48.6), (1.7, 49.2), (.01, 49.6)], 8); m.col = [bx((0, 0, 15), (2.2, 2.2, 28)), bx((0, 0, 44), (15, 4.6, 5))]
@prop('clutter', 'cloth', 4, floor=0)
def parcel(m):
    "Something she made, wrapped in linen and tied with gold thread."
    m.box('linen', (0, 0, 4.6), (30, 21, 9.2), 2.6); m.box('black', (0, 0, 8.6), (24, 16, 2.4), 1.); m.tube('gold', [(-15.2, 0, 1), (-15.2, 0, 8), (-12, 0, 10.2), (12, 0, 10.2), (15.2, 0, 8), (15.2, 0, 1)], .34, 5); m.tube('gold', [(0, -10.7, 1), (0, -10.7, 8), (0, -8, 10.2), (0, 8, 10.2), (0, 10.7, 8), (0, 10.7, 1)], .34, 5)
    for s in (1, -1): m.tube('gold', [(0, 0, 10.4), (s * 3.2, 1.6, 12.6), (s * 5, 0, 11.2), (0, 0, 10.4)], .3, 5)
    m.col = [bx((0, 0, 5), (15, 10.5, 5))]
