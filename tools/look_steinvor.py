"""What Steinvor wears besides the crown (annex_guard_props.py). Her looks are in data/looks/Steinvor.json, the rules in expansion-build.md,
"How the eight look"."""
import math
import numpy as np
from house_people import worn, rng, HEAD
from fine import unit, curve, rod, sheet
from look_maud import card

@worn(HEAD)
def murnest(m):
    """A wren's nest behind the battlements, in the gap at the back, last year's and empty: straw, twigs, a lining gone gray. The one
    thing on her that nobody carved."""
    g = rng(23); c = np.array([.2, -6.9, 11.7]); a = np.linspace(0, 2 * math.pi, 17); lump = lambda x, z: 1 + .06 * math.sin(3 * x + z) + .05 * math.sin(7 * x + 2 * z)
    sheet(m, 'honey', [[c + [r * lump(x, z) * math.cos(x) * 1.12, r * lump(x, z) * math.sin(x) * .92, z] for x in a] for r, z in ((.6, -1.9), (1.9, -1.6), (2.5, -.7), (2.65, .3), (2.4, 1.05), (2.0, 1.15), (1.65, .7), (1.3, -.2), (.7, -.8), (.02, -.95))], wrap=True, two=False, uv=np.stack(np.meshgrid(np.linspace(0, 1, 17), np.abs(np.linspace(-1, 1, 10))), -1)[..., ::-1]); card(m, 'honey', .02, .30)
    for i in range(34):  # straws laid round it, a few of them sticking out
        x0, z0 = g.uniform(0, 6.283), g.uniform(-1.2, 1.25); L = g.uniform(1.1, 2.3) * g.choice([-1, 1]); r0 = 2.62 - .28 * abs(z0) + .1; out = g.uniform(-.05, .30) + (1.25 if i % 2 == 0 else 0); up = g.uniform(-.5, .6) + (.7 if i % 4 == 0 else 0)
        p = curve([c + [(r0 + o) * math.cos(x0 + L * t) * 1.12, (r0 + o) * math.sin(x0 + L * t) * .92, z0 + up * t] for t, o in ((0, 0), (.33, .10), (.67, .08), (1, out))], 7); rod(m, 'wood' if i % 3 == 0 else 'honey', p, [.04, .075, .07, .02], 3, ends='open')
    card(m, 'honey', .30, .48); card(m, 'wood', .5, .75)
    m.parts['hairmaud'] = [(P, N, U, C * .6) for P, N, U, C in m.parts['hairmaud']]  # a year of weather on it
