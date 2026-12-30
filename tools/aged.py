"""Everything in the castle is old (expansion-build.md, "Haunted and beautiful"): oxblood, midnight blue, black oak, tarnished gold, bone.
Every texture goes through here once, on its way to disk (textures.save). Nothing painted, dyed or gilded is bright any more, whatever it was drawn as.

old(name, colours, noise) -> the same picture, a few centuries later: the hues drawn together, the lights taken down, dust where it lies, dirt where hands and smoke were."""
import numpy as np

# hue of what it was, how wide the net is, hue of what became of it, how much colour is left, how much light, and the lightest it can still be
DYES = (('red', 354, 20, 3, .80, .47, .30), ('wood', 26, 13, 24, .74, .58, .40), ('gold', 43, 10, 38, .74, .62, .50), ('straw', 58, 10, 44, .55, .60, .46), ('green', 105, 34, 110, .46, .55, .33),
        ('teal', 176, 20, 190, .52, .50, .33), ('blue', 218, 24, 222, .74, .50, .30), ('violet', 285, 32, 306, .55, .50, .28))
# what is not an old thing at all: light, sky, snow in the air, writing, and what somebody wears or is (worn_textures.py)
FRESH = {'aurora', 'emberglow', 'flame', 'ghostflame', 'ghostglow', 'floorlight', 'frostpane', 'glow', 'heaven', 'jewel', 'lightsheet', 'quarry', 'seaday', 'seanight', 'skyglow', 'snow', 'waterglow', 'winday', 'winnight', 'wonder', 'mist', 'ghostsky',
         'moonbeams', 'sunbeams', 'coal', 'lens', 'tint', 'fstarch', 'wgold', 'wgarnet', 'fhorn', 'fwax', 'gauze', 'fin', 'webbing', 'hairblack', 'hairbrown', 'hairred', 'hairsea', 'hairwheat', 'maud', 'riverpearl', 'fsilver', 'black', 'jet', 'oil', 'soot', 'bottle', 'fember'}
# The way below was solemn from the start; it only loses a little light. The halls above it lose more: dark stone
STONE = {**dict.fromkeys(('blocks', 'rough', 'slab', 'trim', 'carve', 'tablet', 'sign', 'nameplate'), .86), 'ashlar': .52, 'flags': .50, 'dressed': .50, 'rock': .50, 'brick': .60, 'lime': .52}
# a last word for some: how much light on top of that
MORE = {'oak': .80, 'oakv': .80, 'oakdark': .86, 'oakdarkv': .86, 'walnut': .84, 'walnutv': .84, 'boards': .82, 'fold': .84, 'pine': .78, 'pinev': .78, 'fold_pine': .80, 'wicker': .82, 'birch': .70, 'birchv': .70, 'fold_birch': .70, 'drift': .66, 'driftv': .66, 'fold_drift': .66,
        'starch': .76, 'linen': .86, 'snowbank': .74, 'ice': .66, 'icepane': .72, 'crystal': .74, 'pearl': .80, 'mirror': .62, 'moss': .74, 'leaf': .74, 'honey': .82, 'stained': .80, 'ceiling_r0': .74, 'ceiling_r2': .72, 'ceiling_r5': .72, 'plaster_hall': .80, 'plaster_red': .78, 'plaster_r4': .70, 'rug_r4': .62, 'amber': .80, 'summer': .70, 'sunrise': .74, 'whale': .70, 'abyss': .75, 'copper': .92,
        'wax': 1.14, 'bread': 1.1, 'gold': 1.12, 'coins': 1.1}
COLD = {'snowbank', 'ice', 'icepane', 'crystal', 'pearl', 'steel', 'mirror', 'fall', 'whale', 'abyss', 'rock', 'ashlar', 'flags', 'dressed'}  # their pale parts stay cold. All others' turn to bone
CLEAN = {'wax', 'bread', 'gold', 'coins', 'copper', 'steel', 'mirror', 'crystal', 'pearl', 'ice', 'water', 'amber', 'spines', 'cards0', 'cards1', 'map', 'parch', 'summer', 'sunrise', 'whale', 'abyss', 'rock', 'red'}  # no dust and dirt painted on
BONE = np.array([1., .925, .79]); FROST = np.array([.86, .95, 1.06])


# things that shine by themselves are drawn as bright as they are painted, whatever the light: in a dark house most of them were lamps
GLOWS = {'aurora': (.50, .58, .56), 'floorlight': (.42, .56, .52), 'jewel': (.60, .46, .48), 'quarry': (.62, .66, .74), 'seaday': (.60, .57, .53), 'winday': (.62, .60, .56), 'winnight': (.55, .62, .66), 'skyglow': (.66, .68, .72), 'waterglow': (.55, .70, .66), 'wonder': (.62, .66, .66), 'frostpane': (.6, .62, .66), 'summer': (.6, .55, .5), 'sunrise': (.6, .5, .45), 'whale': (.6, .65, .7), 'abyss': (.6, .65, .7)}


def _hsv(c):
    v = c.max(-1); m = c.min(-1); d = np.maximum(v - m, 1e-6); r, g, b = c[..., 0], c[..., 1], c[..., 2]
    h = np.where(v == r, (g - b) / d % 6, np.where(v == g, (b - r) / d + 2, (r - g) / d + 4)) * 60; return h, d / np.maximum(v, 1e-6), v
def _rgb(h, s, v):
    k = (np.stack([h + 300, h + 180, h + 60], -1) / 60) % 6; k = np.minimum(np.minimum(k, 4 - k), 1); return v[..., None] * (1 - s[..., None] * np.clip(k, 0, 1))
def _cap(v, top): return top * (1 - np.exp(-v / top))  # what was dark stays as it was, what was light comes down to about there


def old(name, c, noise):
    n = name[3:] if name.startswith('tm_') else name
    if n in GLOWS: return np.clip(np.asarray(c, float) * GLOWS[n], 0, 1)
    if n in FRESH or n.startswith('worn') or n.startswith('tint'): return c
    c = np.clip(np.asarray(c, float), 0, 1)
    if n in STONE: k = STONE[n]; g = c.mean(-1, keepdims=True); return (g + (c - g) * .8) * k * (np.array([.97, 1., 1.03]) if n in COLD else 1.)
    h, s, v = _hsv(c); W = []; H2 = np.zeros(v.shape + (2,)); S2 = np.zeros_like(v); V2 = np.zeros_like(v)
    for _, at, wide, to, sat, light, top in DYES:
        d = np.abs((h - at + 180) % 360 - 180); w = np.exp(-(d / wide) ** 2) + 1e-5; W.append(w); a = np.radians(to); H2 += w[..., None] * [np.cos(a), np.sin(a)]; S2 += w * s * sat; V2 += w * _cap(v * (light + .12), top)
    W = np.sum(W, 0); hue = np.degrees(np.arctan2(H2[..., 1], H2[..., 0])) % 360; dyed = _rgb(hue, np.clip(S2 / W, 0, 1), V2 / W)
    pale = _cap(v * .74, .62)[..., None] * (FROST if n in COLD else BONE) * (1 - s[..., None] * .5 * (1 - c / np.maximum(v, 1e-6)[..., None]))  # what had no colour to lose
    t = np.clip((s - .10) / .22, 0, 1)[..., None]; out = pale * (1 - t) + dyed * t
    if n not in CLEAN:
        H, W_ = v.shape; q = 256; z = sum(map(ord, n)); f = lambda *a: _wide(noise(q, *a), H, W_)
        dust = np.clip(f(1.7, z, 1, 7) * .35 + .3, 0, 1)[..., None]; dirt = np.clip(f(1.8, z + 1, 1, 24) * .35 + .3, 0, 1)[..., None]; g = out.mean(-1, keepdims=True)
        out = out * (1 - dust * .30) + (g * .8 + .05) * np.array([1.04, 1., .92]) * dust * .30; out = out * (1 - dirt * .36)
    out = _murk(np.clip(out * MORE.get(n, .88 if n[:6] == 'damask' or n[:7] == 'plaster' or n[:7] == 'ceiling' else 1.), 0, 1))
    if n[:4] == 'rug_' or n == 'boards': l = (out @ LUMA)[..., None]; out = np.clip(out * (1 + .62 * np.clip(.19 / np.maximum(l, .03) - 1, 0, 2)), 0, 1)  # under his feet: the dark fields of a carpet too
    return out
LUMA = np.array([.299, .587, .114])
def _murk(c):
    "In a headset near-black is gray murk. The darkest woods and cloths come up to where their grain can just be made out by the light there is in the dark; the darker of two stays the darker."
    l = c @ LUMA; on = l > .012; m = float(l[on].mean()) if on.any() else 1.; t = .165 + .22 * m
    if m >= t: return c
    k = min(t / m, 1.9); own = c[on].mean(0) / m * .6 + .4; return np.clip(np.where(on[..., None], c * k + own * (t - m * k), c), 0, 1)
def _wide(a, H, W):
    "A tile stretched over a picture of any size, still a tile."
    from scipy import ndimage as ndi
    return ndi.zoom(a, (H / len(a), W / len(a)), order=1, mode='grid-wrap', grid_mode=True)
