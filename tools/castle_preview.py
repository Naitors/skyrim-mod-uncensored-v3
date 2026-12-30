"""Pictures of the bare castle, with a post of 1.8 metres for scale. Straight from the finished mesh files."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import castle as C, layout as L, meshlib as M, render
B = os.environ.get('TM_BUILD', 'build'); D = f'{B}/meshes/tallowmound/'
def sky(d): t = np.clip(d[:, 2:3] * 1.6 + .1, 0, 1); return np.array([.42, .50, .60]) * (1 - t) + np.array([.16, .23, .36]) * t
VIEWS = {  # eye, look at, field of view, where the posts stand
    'hall_s': ((-3008, 2380, 130), (-3008, 900, 330), 95, [(-2860, 1950), (-3130, 1750), (-3008, 960, 400), (-3730, 1700, 672)]), 'hall_n': ((-2720, 1620, 130), (-3050, 2967, 400), 95, [(-2900, 2050), (-3300, 2350)]),
    'hall_up': ((-2300, 1392, 800), (-3700, 1300, 300), 90, [(-3008, 1700), (-3720, 1600, 672)]), 'landing': ((-3008, 780, 520), (-3008, 2900, 420), 90, [(-3008, 1750), (-3008, 2300)]),
    'room': ((-1390, 700, 150), (-2050, 1250, 200), 95, [(-1700, 1000)]), 'garden': ((-3008, 560, 150), (-3008, -500, 330), 95, [(-3008, 0)]), 'observatory': ((-2080, 3690, 1650), (-2716, 3100, 1750), 100, [(-2500, 3400, 1500)]),
    'passage': ((0, 640, 130), (0, 1900, 330), 85, [(60, 1200)]), 'long': ((0, 2290, 130), (0, 3200, 300), 85, [(120, 2800)]), 'last': ((0, 3300, 150), (0, 5300, 520), 95, [(150, 4000), (-450, 4500)]), 'low': ((-960, 1392, 130), (-2168, 1392, 130), 80, [(-1600, 1392)]),
    'treasury': ((-1600, 850, 830), (-2100, 250, 850), 95, [(-1800, 500, 672)]), 'tower': ((-2440, 3040, 1000), (-2050, 3480, 900), 100, [(-2071, 3420, 672 + 1656/10)]), 'entry': ((0, 30, 150), (0, 1500, 330), 90, [(60, 400)]),
}
def lights(s, room=None):
    for n, r in L.REGIONS.items():
        z = C.Z0.get(n, 0); w, d = r[1] - r[0], r[3] - r[2]; h = r[4] - z
        if n in C.VAULTS or min(w, d) > 400:
            for i in range(max(1, round(w / 700))):
                for j in range(max(1, round(d / 700))): s.light((r[0] + w * (i + .5) / max(1, round(w / 700)), r[2] + d * (j + .5) / max(1, round(d / 700)), z + min(h * .62, 700)), (.95, .85, .70), min(1500, max(w, d, h) * 1.1), .7)
        else: s.light(((r[0] + r[1]) / 2, (r[2] + r[3]) / 2, z + h * .7), (1., .75, .5), max(260, max(w, d) * .7), .6)
def scene(posts=()):
    s = render.Scene(f'{B}/png'); s.sky = sky; s.amb = np.array([.24, .27, .34]); s.fog = (s.fog[0], 1e8, 2e8, 0)
    for k, v in json.load(open(f'{B}/shell.json')).items(): s.add(D + k + '.nif', v['pos'], name=k)
    import tempfile
    for p in posts:
        m = M.Mesh('post')
        for i in range(6): m.box('starch' if i % 2 else 'velvet', (0, 0, 10.5 + 21 * i), (10, 10, 21), 0)
        f = f'{B}/post.nif'; open(f, 'wb').write(m.to_nif()); s.add(f, (p[0], p[1], p[2] if len(p) > 2 else 0))
    lights(s); return s
def shoot(names, w=960, h=600):
    s = scene([p for n in VIEWS for p in VIEWS[n][3]]); s.bake()
    for n in names: s.view(*VIEWS[n][:3], w=w, h=h).save(f'{B}/castle_{n}.png')
def size(out='previews/castle-size.jpg'):
    "Four rooms, bare, with the same post in each."
    R = (('hall_s', 'Great hall   24 x 32 x 22 m'), ('last', 'Last chamber   30 x 30 x 22 m'), ('passage', 'Passage   12 m wide, 14 m high'), ('room', 'Bedrooms and workrooms   10 x 11 x 7 m')); im = Image.new('RGB', (1920, 1272), (14, 15, 18)); g = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 21)
    for i, (n, t) in enumerate(R): im.paste(Image.open(f'{B}/castle_{n}.png'), (i % 2 * 960, i // 2 * 636)); g.text((i % 2 * 960 + 18, i // 2 * 636 + 606), t + '      the post is 1.8 m', (225, 225, 230), f)
    os.makedirs(os.path.dirname(out), exist_ok=True); im.save(out, quality=88)
if __name__ == '__main__':
    if sys.argv[1:] == ['size']: size()
    else: shoot(sys.argv[1:] or list(VIEWS))
