"""Textures for the castle: pale ashlar, worn paving, dressed stone, frosted glass. Synthesised here, like the rest."""
import numpy as np
from scipy import ndimage as ndi


def main(out, T):
    S = T.S = 1024; noise, smooth, mix, rgb, save = T.noise, T.smooth, T.mix, T.rgb, T.save; yy, xx = np.mgrid[0:S, 0:S]
    # big pale blocks, fine joints, a little blue in them and rime in the grain
    d, v = T.masonry([4, 5, 4], 301, minw=.3, maxw=.5); c, h, sp = T.stone(d, v, 310, '7d8088', '2e3036', 'a6aab2', chips=.8, wear=.7)
    tool = noise(S, .7, 316, 30, 200, (1, .3)); rime = smooth(noise(S, 1.4, 317, 2, 80), 1.0, 2.6); warm = smooth(noise(S, 1.6, 318, 1, 8), .2, 1.8)
    c = mix(mix(c, rgb('8d8274'), warm * .35), rgb('c3ccd8'), rime * .30); save(out, 'tm_ashlar', c, h + tool * .02, sp, nk=8)
    # paving: large slabs worn hollow in the middle, with a dark inlaid band round each
    d, v = T.masonry([1, 1], 303, minw=.48, maxw=.52); c, h, sp = T.stone(d, v, 320, '6d6f74', '26272b', '94979c', chips=.6, wear=.5); band = smooth(d, 26, 30) * (1 - smooth(d, 44, 48))
    c = mix(c, rgb('3a4150'), band * .6); wear = smooth(d, 60, 240); c = c * (1 + wear[..., None] * .10); save(out, 'tm_flags', c, h * .8 - band * .12 - wear * .05, sp + wear * .12, nk=6)
    # smooth stone for ribs, columns and steps
    c, h, sp = T.stone(np.full((S, S), 60.), np.full((S, S), .5), 330, '8b8e95', '474a52', 'b2b6bd', chips=.7); vein = 1 - smooth(np.abs(noise(S, 1.5, 336, 1, 40)), 0, .05); c = mix(c, rgb('5d626e'), vein * .35); save(out, 'tm_dressed', c, h * .7, sp + .08, nk=4)
    S = T.S = 512; yy, xx = np.mgrid[0:S, 0:S]
    # glass with the frost grown in from the leads
    q = 128; dx = np.minimum(xx % q, q - xx % q); dy = np.minimum(yy % q, q - yy % q); d = np.minimum(dx, dy); f = noise(S, 1.0, 340, 3, 200); lead = 1 - smooth(d, 3, 6); frost = 1 - smooth(d + f * 9, 4, 40)
    c = mix(mix(rgb('5d7688'), rgb('8fa9b8'), np.clip(.5 + noise(S, 1.6, 341, 1, 12) * .2, 0, 1)), rgb('d8e4ee'), frost * .8); c = mix(c, rgb('1d1f24'), lead); save(out, 'tm_icepane', c, lead * .8 + f * .05 * frost, .7 - frost * .4, nk=5)
