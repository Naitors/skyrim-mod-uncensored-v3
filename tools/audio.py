"""Every sound the barrow makes that the base game doesn't already have, made from noise and arithmetic.
All mono (so they sit properly in the room), 44.1 kHz, 16 bit. Plus the silent voice files that hold subtitles up, with or without voices from tools/voice.py."""
import math, json, os, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
SR = 44100; R = {}
def snd(f): R[f.__name__] = f; return f
def T(s): return np.arange(int(s * SR)) / SR
def noise(s, g): return g.standard_normal(int(s * SR))
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def env(s, *pts):  # straight lines between (time, level), then smoothed so nothing ever starts with a click
    t = T(s); e = np.interp(t, [p[0] for p in pts], [p[1] for p in pts]); k = int(.004 * SR); return np.convolve(e, np.hanning(k) / np.hanning(k).sum(), 'same')
def slow(s, g, rate, lo=0., hi=1.):  # wandering control signal
    n = max(4, int(s * rate) + 3); return lo + (hi - lo) * np.interp(T(s), np.linspace(0, s, n), g.uniform(0, 1, n))
def add(x, y, at): i = int(at * SR); n = min(len(y), len(x) - i); x[i:i + n] += y[:n]; return x
def loop(x, fade=1.):  # the end melts into the beginning
    n = int(fade * SR); w = np.sqrt(np.linspace(0, 1, n)); y = x[:-n].copy(); y[:n] = y[:n] * w + x[-n:] * w[::-1]; return y
def level(x, rms=None, peak=None):
    x = x - x.mean()
    if rms is not None: x = x * (10 ** (rms / 20) / (np.sqrt((x ** 2).mean()) + 1e-12)); m = np.abs(x).max(); x = np.tanh(x * 1.0) if m > .95 else x
    if peak is not None: x = x * (10 ** (peak / 20) / (np.abs(x).max() + 1e-12))
    return x
def room(x, s=1.2, damp=2600, wet=.25, seed=9):  # a little stone around it
    g = np.random.default_rng(seed); n = int(s * SR); ir = lp(g.standard_normal(n), damp) * np.exp(-6.9 * np.arange(n) / n); ir /= np.sqrt((ir ** 2).sum()); y = np.concatenate([x, np.zeros(n)]); return y + wet * fftconvolve(y, ir)[:len(y)]

def breathing(level_, bright, period, seed):
    g = np.random.default_rng(seed); s = period * 2 + 1.5; x = np.zeros(int(s * SR))
    for i in range(3):
        a = i * period
        for at, d, f, k in ((.3, period * .36, (170, 620), .75), (period * .46, period * .44, (95, 430), 1.)):
            if a + at + d > s: continue
            n = bp(noise(d, g), *f) + .5 * bright * bp(noise(d, g), f[1], f[1] * 2.2) + .7 * bp(noise(d, g), 45, 95) * slow(d, g, 9, .4, 1)
            add(x, n * np.hanning(len(n)) ** .8 * k, a + at)
    return level(loop(x[:int((period * 2 + 1) * SR)], 1.), rms=level_)
@snd
def breath1(g): return breathing(-34, .2, 6.4, 1)
@snd
def breath2(g): return breathing(-29, .45, 6.0, 2)
@snd
def breath3(g): return breathing(-25, .7, 5.6, 3)

@snd
def flame(g):
    s = 8.; x = bp(noise(s, g), 70, 380) * slow(s, g, 5, .5, 1) + .12 * bp(noise(s, g), 1200, 4200) * slow(s, g, 7, .1, 1)
    for _ in range(9): d = .012; add(x, bp(noise(d, g), 1500, 6000) * np.hanning(int(d * SR)) * g.uniform(.5, 1.6), g.uniform(.2, s - .3))
    return level(loop(x), rms=-33)
@snd
def kettle(g):
    s = 9.; x = .5 * hp(noise(s, g), 2500) * slow(s, g, 2, .3, 1) + bp(noise(s, g), 200, 700) * slow(s, g, 6, .1, 1)
    for _ in range(46): d = g.uniform(.03, .07); t = T(d); f = g.uniform(260, 620); add(x, np.sin(2 * np.pi * (f * t + f * 3 * t * t)) * np.hanning(len(t)) * g.uniform(.3, 1.4), g.uniform(.1, s - .3))
    return level(loop(x), rms=-34)
@snd
def tone(g):
    s = 18.; x = bp(noise(s, g), 38, 120) * slow(s, g, .5, .5, 1) + .25 * bp(noise(s, g), 180, 420) * slow(s, g, .4, .1, 1)
    for f in (52., 78.4, 104.9): x += .12 * x.std() * np.sin(2 * np.pi * f * T(s) + g.uniform(0, 6)) * slow(s, g, .3, .2, 1)
    return level(loop(x, 3.), rms=-34)
def windy(g, s, lo, hi, rms):
    n = noise(s, g); x = np.zeros_like(n)
    for a, b, r in ((lo, lo * 2.2, .5), (lo * 2, hi, .8), (hi * .8, hi * 1.7, 1.1)): x += bp(n, a, b) * slow(s, g, r, .05, 1) ** 1.6
    return level(loop(x, 3.), rms=rms)
@snd
def wind(g): return windy(g, 17., 110, 420, -31)
@snd
def wind_open(g): return windy(g, 17., 160, 900, -27)

@snd
def bell(g):
    s = 8.; t = T(s); f0 = 196.; x = np.zeros(len(t))
    for r, a, d in ((.5, .55, 7.5), (1, 1, 6), (1.19, .75, 4.6), (1.5, .4, 3.4), (2, .8, 3), (2.52, .3, 2), (2.98, .28, 1.6), (4.1, .16, .9), (5.4, .08, .5)):
        x += a * np.sin(2 * np.pi * f0 * r * t + g.uniform(0, 6)) * np.exp(-4.2 * t / d) * (1 + .12 * np.sin(2 * np.pi * (.7 + r * .3) * t))
    return level(room(x * (1 - np.exp(-t / .006)), 2.2, 1800, .3) * 1., peak=-5)
@snd
def pinch(g): s = .34; return level(hp(noise(s, g), 2600) * env(s, (0, 0), (.02, 1), (.09, .35), (s, 0)) + .5 * bp(noise(s, g), 300, 900) * env(s, (0, 0), (.012, 1), (.05, 0), (s, 0)), peak=-14)
@snd
def light(g): s = .7; return level(bp(noise(s, g), 120, 800) * env(s, (0, 0), (.07, 1), (.2, .4), (s, 0)) * slow(s, g, 26, .5, 1) + .2 * hp(noise(s, g), 2500) * env(s, (0, 0), (.03, 1), (.12, 0), (s, 0)), peak=-13)
@snd
def gutter(g): s = 3.; return level(bp(noise(s, g), 90, 520) * slow(s, g, 11, .1, 1) * env(s, (0, 0), (.3, .8), (1.9, 1), (2.2, .15), (s, 0)) + .3 * hp(noise(s, g), 3000) * env(s, (0, 0), (2.05, 0), (2.12, 1), (2.6, .1), (s, 0)), peak=-10)
@snd
def draught(g): s = 6.5; return level((bp(noise(s, g), 150, 700) * slow(s, g, 2, .5, 1) + .5 * bp(noise(s, g), 500, 1500) * slow(s, g, 3, 0, 1)) * env(s, (0, 0), (2.6, 1), (3.6, .8), (s, 0)), peak=-9)
def grind(g, s, lo=60, hi=900, grain=38):  # stone over stone: noise chopped by an uneven stick-slip
    t = T(s); ph = np.cumsum(slow(s, g, 5, grain * .5, grain * 1.4)) / SR; saw = (ph % 1) ** .6; return bp(noise(s, g), lo, hi) * (.25 + saw) + .8 * bp(noise(s, g), 35, 110) * slow(s, g, 7, .3, 1)
def thud(g, s, f=52, d=.28, hard=.3): t = T(s); return np.sin(2 * np.pi * (f * t + f * .25 * np.exp(-t * 18) / 18 * -1)) * np.exp(-t / d) * (1 - np.exp(-t / .008)) + hard * bp(noise(s, g), 120, 1100) * np.exp(-t / .05) * (1 - np.exp(-t / .003))
@snd
def lord_step(g): s = 1.1; f = g.uniform(44, 52); x = thud(g, s, f, .24, .35); add(x, .16 * grind(g, .5, 90, 800, 30) * np.hanning(int(.5 * SR)), .14); return level(room(x, 1.8, 900, .4, 5), peak=-6)
def throat(g, s, forms, voiced, f0): t = T(s); f = f0 * (1.12 - .3 * t / s); p = np.cumsum(f + slow(s, g, 14, -3, 3)) / SR; src = noise(s, g) + voiced * (2 * (p % 1) - 1) * 6; return sum(a * bp(src, c * .84, c * 1.16) for c, a in forms)
@snd
def lord_sigh(g): s = 3.6; return level(room(throat(g, s, ((130, 1), (290, .8), (620, .35), (1700, .06)), .8, 46) * env(s, (0, 0), (.7, 1), (1.6, .7), (s, 0)), 1.8, 1200, .35), peak=-9)
@snd
def sigh(g): s = 1.9; return level(room(throat(g, s, ((190, .8), (430, .8), (1000, .4), (2500, .12)), .25, 70) * env(s, (0, 0), (.35, 1), (.9, .6), (s, 0)), .9, 1800, .2), peak=-14)
@snd
def old_sigh(g): s = 2.6; return level(room(throat(g, s, ((240, .7), (560, .9), (1300, .5), (2700, .2)), .12, 88) * env(s, (0, 0), (.6, 1), (1.3, .6), (s, 0)), .9, 1800, .2), peak=-13)
@snd
def rest(g): s = 1.3; x = .35 * bp(noise(s, g), 300, 2200) * env(s, (0, 0), (.15, 1), (.5, .2), (s, 0)); add(x, thud(g, .7, 74, .12, .25), .42); return level(room(x, .9, 1500, .25), peak=-13)
@snd
def seat(g):
    s = 1.1; x = np.zeros(int(s * SR)); add(x, .3 * grind(g, .3, 100, 1500, 60) * np.hanning(int(.3 * SR)), 0.); add(x, thud(g, .8, 66, .16, .6), .24); t = T(.7)
    for f, d in ((412, .16), (737, .11), (1190, .07)): add(x, .14 * np.sin(2 * np.pi * f * t) * np.exp(-t / d) * (1 - np.exp(-t / .002)), .245)
    return level(room(x, 1., 1700, .25), peak=-7)
def tick(g, f, d, b=.35): s = d * 7; t = T(s); return (sum(np.sin(2 * np.pi * f * r * t + g.uniform(0, 6)) * a for r, a in ((1, 1), (2.31, .5), (3.9, .25))) * np.exp(-t / d) + b * bp(noise(s, g), 900, 7000) * np.exp(-t / (d * .25))) * (1 - np.exp(-t / .0012))
@snd
def disarm(g):
    x = np.zeros(int(1. * SR))
    for at, f, d, a in ((.05, 1450, .02, .8), (.2, 1900, .016, .5), (.34, 620, .05, 1.), (.5, 980, .03, .4), (.58, 1040, .03, .3)): add(x, a * tick(g, f, d), at)
    return level(room(x, .7, 2600, .2), peak=-13)
@snd
def dice(g):
    x = np.zeros(int(1.1 * SR)); at = .05
    for i in range(int(g.integers(5, 9))): add(x, tick(g, g.uniform(1300, 2300), .008, .5) * .93 ** i * g.uniform(.5, 1), at); at += g.uniform(.03, .12) * (1 + i * .1)
    return level(room(x, .4, 3000, .12), peak=-15)
@snd
def stick(g): x = np.zeros(int(.5 * SR)); add(x, tick(g, g.uniform(420, 520), .022, .5), .03); add(x, .5 * thud(g, .3, 110, .04, .2), .03); return level(room(x, 1.1, 2200, .3), peak=-13)
@snd
def walk(g): s = 1.5; return level(bp(noise(s, g), 90, 480) * env(s, (0, 0), (.5, 1), (.8, .8), (s, 0)) + .15 * bp(noise(s, g), 700, 2200) * env(s, (0, 0), (.6, 1), (s, 0)), peak=-15)
@snd
def scramble(g):
    x = np.zeros(int(2. * SR)); at = .08
    for i in range(int(g.integers(7, 10))): d = g.uniform(.07, .16); add(x, bp(noise(d, g), 250, 2600) * np.hanning(int(d * SR)) * g.uniform(.4, 1), at); add(x, .5 * thud(g, .2, 95, .035, .3) * g.uniform(.4, 1), at + .02); at += g.uniform(.11, .24)
    return level(room(x, .9, 2000, .25), peak=-11)
@snd
def lid_scrape(g): s = 1.9; return level(room(grind(g, s) * env(s, (0, 0), (.25, .7), (1., 1), (1.35, .5), (s, 0)), 1.6, 1200, .35), peak=-8)
@snd
def lid_open(g): s = 5.2; return level(room(grind(g, s, 50, 800, 32) * env(s, (0, 0), (.6, .6), (1.6, .9), (2., .4), (2.5, 1), (4., .9), (s, 0)), 2., 1100, .4), peak=-7)
@snd
def lid_shut(g): s = 3.9; x = grind(g, s, 50, 800, 32) * env(s, (0, 0), (.5, .7), (2.3, .9), (2.7, .1), (s, 0)); add(x, 1.5 * np.abs(x).max() * thud(g, 1., 46, .25, .3), 2.72); return level(room(x, 2., 1000, .4), peak=-7)
@snd
def creak(g):
    s = .9; t = T(s); x = np.zeros(len(t)); at = .06; gap = g.uniform(.016, .024)
    while at < s - .1: add(x, tick(g, g.uniform(480, 640), .006, .3) * np.sin(np.pi * at / s) * g.uniform(.6, 1), at); at += gap * (1 + .9 * np.sin(at * 5)) + g.uniform(0, .004)
    return level(room(lp(x, 2400), .6, 1800, .2), peak=-16)
@snd
def hang(g):
    x = np.zeros(int(.9 * SR))
    for at, f, a in ((.04, 1720, 1.), (.13, 1810, .45), (.21, 1660, .25)): add(x, a * tick(g, f, .05, .2), at)
    return level(room(x, .6, 3200, .15), peak=-16)


# ---------------------------------------------------------------- the rest of the house. The first comfortable sounds in it
def crackle(g, s, n, lo=.2, hi=1.4, f=(900, 6500)):
    x = np.zeros(int(s * SR))
    for _ in range(n): d = g.uniform(.004, .018); add(x, bp(noise(d + .004, g), *f) * np.hanning(int((d + .004) * SR)) * g.uniform(lo, hi) ** 2, g.uniform(.05, s - .2))
    return x
@snd
def hearth(g): s = 14.; x = bp(noise(s, g), 45, 260) * slow(s, g, 4, .5, 1) + .28 * bp(noise(s, g), 300, 1500) * slow(s, g, 6, .1, 1); x = x / x.std(); return level(loop(x + .5 * crackle(g, s, 90) / .1 * .12 + .9 * sum(np.pad(thud(g, .25, g.uniform(90, 150), .03, .8), (int(a * SR), int(s * SR)))[:int(s * SR)] * .8 for a in g.uniform(.3, s - 1.5, 5)), 2.), rms=-30)
@snd
def mutter(g): return windy(g, 15., 70, 260, -38)
@snd
def packice(g):  # a very long way down: big slow plates, leaning on each other
    s = 27.; x = 1.2 * lp(noise(s, g), 60) * slow(s, g, .4, .2, 1); x /= x.std() * 2.2
    for a in (2.2, 8.6, 14.1, 21.0):
        d = g.uniform(2.6, 4.4); t = T(d); f = g.uniform(38, 58); p = 2 * np.pi * np.cumsum(f * (1 - .32 * t / d) + slow(d, g, 3, -2, 2)) / SR; add(x, (np.sin(p) + .4 * np.sin(2.02 * p) + .22 * np.sin(3.1 * p)) * np.hanning(len(t)) * g.uniform(.7, 1.3), a)
        add(x, .8 * lp(grind(g, 1.6, 40, 260, 16), 240) * np.hanning(int(1.6 * SR)), a + g.uniform(.4, 1.6))
    return level(loop(lp(x, 220), 3.), rms=-33)
@snd
def mended(g):  # something large has been put right: five low bells, one after the other, and a long breath of a chord under them
    s = 9.; t = T(s); x = sum(a * np.sin(2 * np.pi * f * t + g.uniform(0, 6)) for f, a in ((73.4, 1), (110., .7), (146.8, .6), (220.2, .3), (293.6, .16))) * env(s, (0, 0), (2.6, .5), (5., .32), (s, 0)) * .5
    for k, f in enumerate((293.7, 370., 440., 587.3, 740.)): d = 4.4; u = T(d); add(x, .34 * sum(a * np.sin(2 * np.pi * f * r * u) * np.exp(-u / q) for r, a, q in ((1, 1, 1.5), (2., .3, .7), (2.76, .2, .4), (.5, .4, 2.))) * (1 - np.exp(-u / .012)), .5 + k * .62)
    return level(room(x, 2.4, 1800, .4), peak=-9)
@snd
def wonder(g):  # something small and good has been uncovered: a few notes of a music box, going up, and none of them in a hurry
    s = 5.; x = np.zeros(int(s * SR))
    for k, (at, f) in enumerate(((.05, 440.), (.42, 554.4), (.80, 659.3), (1.22, 880.), (1.75, 1108.7), (2.4, 1318.5))): u = T(2.4); add(x, (.5 - .05 * k) * sum(a * np.sin(2 * np.pi * f * r * u) * np.exp(-u / q) for r, a, q in ((1, 1, .8), (2.01, .22, .35), (3.9, .09, .12))) * (1 - np.exp(-u / .006)), at + g.uniform(-.015, .015))
    return level(room(x, 1.8, 2600, .35), peak=-15)
@snd
def bees(g):
    s = 11.; x = np.zeros(int(s * SR))
    for i in range(14): f = g.uniform(178, 262); p = np.cumsum(f + slow(s, g, 5, -9, 9)) / SR; x += (2 * (p % 1) - 1) * slow(s, g, 1.4, .1, 1) ** 2
    return level(loop(bp(x, 150, 1100), 1.5), rms=-37)
@snd
def fallsong(g):  # water coming down a long way into a deep basin: broad and soft, and small bright drops on top
    s = 15.; x = bp(noise(s, g), 180, 1500) * slow(s, g, 5, .75, 1) + .5 * bp(noise(s, g), 70, 260) * slow(s, g, 3, .6, 1) + .16 * bp(noise(s, g), 1800, 5200) * slow(s, g, 8, .5, 1); x /= x.std() * 3.
    for q in np.sort(g.uniform(.2, s - 1., 60)): add(x, drop(g) * g.uniform(.05, .22), q)
    return level(loop(x, 2.), rms=-31)
@snd
def seasong(g):  # a cold sea at the foot of a cliff: four long waves, none like another
    s = 26.; x = .25 * bp(noise(s, g), 60, 340); t = T(s)
    for c, w in ((3.4, 2.5), (9.6, 3.1), (16.1, 2.4), (22.4, 2.9)): e = np.exp(-((t - c) / w) ** 2 * np.where(t < c, 2.4, .8)); x += e * (bp(noise(s, g), 90, 700) + .3 * bp(noise(s, g), 900, 3200) * np.exp(-((t - c - .8) / w) ** 2))
    return level(loop(x / (x.std() * 3.), 2.5), rms=-33)
@snd
def wellhum(g):
    s = 16.; x = .5 * bp(noise(s, g), 60, 240) * slow(s, g, .7, .4, 1); x /= x.std() * 2.
    for a in np.sort(g.uniform(.4, s - 2.2, 7)): add(x, drop(g) * g.uniform(.3, .9) * 1.4, a)
    return level(loop(x, 2.), rms=-35)
def drop(g): d = .28; t = T(d); f = g.uniform(620, 980); return np.sin(2 * np.pi * (f * t + f * .9 * t * t)) * np.exp(-t / .045) * (1 - np.exp(-t / .002))
@snd
def slump(g):  # a sheet of plaster, tired of being a wall
    s = 2.6; x = .9 * grind(g, s, 70, 1300, 22) * env(s, (0, 0), (.3, .35), (.8, 1), (1.05, .3), (s, 0)); x /= np.abs(x).max()
    for a, f, k in ((.86, 58, 1.), (1.02, 74, .7), (1.2, 66, .5)): add(x, k * thud(g, .8, f, .16, .7), a)
    add(x, .35 * bp(noise(1.4, g), 1200, 5200) * env(1.4, (0, 0), (.1, 1), (.5, .3), (1.4, 0)), 1.); return level(room(x, 1.5, 1500, .3), peak=-9)
@snd
def bricks(g):
    s = 3.4; x = np.zeros(int(s * SR)); at = .15
    for i in range(17): add(x, thud(g, .5, g.uniform(70, 140), g.uniform(.04, .1), .9) * g.uniform(.35, 1) * (1.2 if 4 < i < 11 else .7), at); add(x, .4 * tick(g, g.uniform(500, 1200), .012, .7), at + .01); at += g.uniform(.05, .26)
    add(x, .22 * grind(g, 2.2, 90, 1500, 30) * env(2.2, (0, 0), (.4, 1), (2.2, 0)), .3); return level(room(x, 1.5, 1700, .28), peak=-9)
@snd
def take(g):  # the hearth: nothing, a breath in, and then warm
    s = 4.6; x = bp(noise(s, g), 45, 420) * env(s, (0, 0), (.5, .12), (1.1, .05), (1.9, 1), (2.6, .6), (s, 0)) * slow(s, g, 8, .6, 1); x /= np.abs(x).max(); c = crackle(g, s, 70); c *= env(s, (0, 0), (1.3, .05), (2., 1), (s, .2)); return level(room(x + 1.1 * c, 1.4, 1500, .25), peak=-9)
@snd
def roomlamp(g): s = 1.5; return level(room(bp(noise(s, g), 90, 700) * env(s, (0, 0), (.12, 1), (.5, .4), (s, 0)) * slow(s, g, 16, .5, 1) + .5 * crackle(g, s, 9), .9, 1800, .2), peak=-12)
@snd
def pen(g):
    s = 1.05; x = np.zeros(int(s * SR)); at = .06
    for i in range(int(g.integers(5, 8))): d = g.uniform(.06, .14); add(x, bp(noise(d, g), 2200, 7000) * np.hanning(int(d * SR)) * g.uniform(.4, 1), at); at += d + g.uniform(.01, .05)
    return level(x, peak=-19)
@snd
def brass(g): s = 2.4; t = T(s); x = sum(a * np.sin(2 * np.pi * 1318 * r * t + g.uniform(0, 6)) * np.exp(-t / d) for r, a, d in ((1, 1, .7), (2.0, .3, .4), (2.76, .5, .35), (5.4, .2, .12))); return level(room(x * (1 - np.exp(-t / .002)), 1.2, 4200, .2), peak=-13)
@snd
def knock(g):
    x = np.zeros(int(.8 * SR)); f = g.uniform(150, 190)
    for a, k in ((.03, 1), (.21, .7)): add(x, k * thud(g, .35, f, .035, 1.), a); add(x, k * .3 * tick(g, f * 4.1, .014, .3), a)
    return level(room(x, .7, 2000, .22), peak=-13)
@snd
def drip(g): x = np.zeros(int(.5 * SR)); add(x, drop(g), .03); add(x, .3 * drop(g), .15); return level(room(x, 1.6, 3200, .45), peak=-16)
@snd
def song(g):  # five notes with a lot of stone between him and them. No words, and nobody's voice: three reeds and a breath
    s = 15.; x = np.zeros(int(s * SR)); at = .6
    for f, d in ((220., 2.9), (261.6, 2.2), (246.9, 2.6), (196., 3.1), (220., 3.4)):
        t = T(d); v = 1 + .006 * np.sin(2 * np.pi * 4.6 * t) * np.clip(t / .9, 0, 1); p = 2 * np.pi * np.cumsum(f * v) / SR; y = np.sin(p) + .32 * np.sin(2 * p + .4) + .12 * np.sin(3 * p) + .5 * bp(noise(d, g), f * .97, f * 1.03); add(x, y * np.clip(t / .55, 0, 1) * np.clip((d - t) / .9, 0, 1), at); at += d - .75
    return level(room(lp(x, 760), 3., 700, .9, 7), peak=-15)
@snd
def page(g): s = .6; return level(bp(noise(s, g), 900, 6000) * env(s, (0, 0), (.1, .5), (.2, 1), (.32, .15), (.4, .5), (s, 0)) * slow(s, g, 30, .2, 1), peak=-19)
@snd
def clang(g):
    s = 2.6; t = T(s); f0 = g.uniform(690, 760); x = sum(a * np.sin(2 * np.pi * f0 * r * t + g.uniform(0, 6)) * np.exp(-t / d) for r, a, d in ((1, 1, .5), (1.52, .7, .36), (2.31, .6, .3), (3.77, .35, .16), (5.1, .2, .08))); add(x, 1.1 * thud(g, .3, 120, .03, 1.), 0); return level(room(x * (1 - np.exp(-t / .0015)), 1.4, 3200, .25), peak=-10)
@snd
def snip(g):
    x = np.zeros(int(.9 * SR))
    for a, f in ((.05, 3100), (.13, 2500)): add(x, tick(g, f, .02, .9), a)
    add(x, .4 * bp(noise(.35, g), 1500, 6000) * np.hanning(int(.35 * SR)), .22); return level(room(x, 2.2, 3000, .5), peak=-11)
@snd
def ratchet(g):
    x = np.zeros(int(2.3 * SR)); at = .1
    for i in range(13): add(x, tick(g, 900 + 34 * i, .011, .6) * (.6 + .4 * (i % 2)), at); add(x, .4 * thud(g, .2, 130, .02, .6), at); at += .115 - .003 * i
    add(x, thud(g, .5, 84, .08, 1.), at + .1); return level(room(x, 2., 2400, .45), peak=-9)
@snd
def farpinch(g): s = .5; x = bp(noise(s, g), 700, 5000) * env(s, (0, 0), (.015, 1), (.12, .3), (s, 0)); return level(room(x, 2.4, 2600, .7), peak=-10)
@snd
def deepring(g): s = 4.2; t = T(s); x = sum(a * np.sin(2 * np.pi * 311 * r * t + g.uniform(0, 6)) * np.exp(-t / d) for r, a, d in ((1, 1, 1.6), (1.5, .5, 1.1), (2.43, .5, .8), (3.9, .3, .3))); return level(room(x * (1 - np.exp(-t / .002)), 2.4, 2600, .45), peak=-8)
@snd
def cork(g):
    s = 1.3; x = np.zeros(int(s * SR)); t = T(.12); add(x, np.sin(2 * np.pi * (300 * t + 900 * t * t)) * np.exp(-t / .03), .1); add(x, .5 * bp(noise(.1, g), 600, 3000) * np.hanning(int(.1 * SR)), .1)
    for i in range(5): add(x, .3 * drop(g) * (.8 ** i), .5 + i * .11)
    return level(room(x, 2., 2600, .45), peak=-16)
@snd
def walls(g):  # every torch in the hill, at once
    s = 3.4; x = hp(noise(s, g), 1400) * env(s, (0, 0), (.05, 1), (.6, .6), (1.8, .12), (s, 0)) * slow(s, g, 9, .5, 1) + .8 * bp(noise(s, g), 90, 460) * env(s, (0, 0), (.3, 1), (1.4, .5), (s, 0)); return level(room(x, 2., 3000, .35), peak=-8)
@snd
def chestlid(g): x = np.zeros(int(.9 * SR)); add(x, .4 * grind(g, .3, 120, 1500, 50) * np.hanning(int(.3 * SR)), .02); add(x, thud(g, .5, g.uniform(84, 100), .07, .7), .3); return level(room(x, .7, 1700, .2), peak=-13)
@snd
def peg(g): x = np.zeros(int(.4 * SR)); add(x, thud(g, .25, g.uniform(170, 210), .025, .8), .02); add(x, .3 * tick(g, g.uniform(700, 900), .012, .3), .03); return level(room(x, .5, 2200, .15), peak=-16)
@snd
def bowl(g):
    s = 2.4; x = np.zeros(int(s * SR)); t = T(2.2); add(x, .5 * sum(a * np.sin(2 * np.pi * 523 * r * t) * np.exp(-t / d) for r, a, d in ((1, 1, .9), (2.71, .4, .4))) * (1 - np.exp(-t / .02)), .1)
    for a in g.uniform(.1, 1.2, 6): add(x, .5 * drop(g), a)
    return level(room(x, 1.8, 2600, .4), peak=-13)


# ---- the castle, noticing him (TM_Haunt). All of it a long way off, through a lot of stone
def afar(x, cut, s=3.4, wet=1.1): return lp(room(lp(x, cut * 2.2), s, cut, wet, 31), cut * 1.6, 1)
@snd
def farsteps(g):  # somebody unhurried, on flagstones, two halls away. They stop where you'd rather they went on
    n = int(g.integers(7, 11)); x = np.zeros(int((n * .82 + 1.) * SR)); a = .2
    for i in range(n): y = thud(g, .3, g.uniform(74, 88), .05, .8); add(x, y * g.uniform(.7, 1) * np.sin(math.pi * min(1, (i + 2) / 4) / 2), a); add(x, .5 * tick(g, g.uniform(380, 460), .012, .4), a + .012); a += g.uniform(.70, .86) + (.5 if i == n - 2 else 0)
    return level(afar(x, 900), peak=-15)
@snd
def oversteps(g):  # the same, on boards, overhead: heel and board, and one of the boards minds
    n = int(g.integers(5, 8)); x = np.zeros(int((n * .95 + 1.4) * SR)); a = .3
    for i in range(n):
        add(x, thud(g, .4, g.uniform(58, 68), .09, .5) * g.uniform(.7, 1), a)
        if i in (2, n - 2): d = .7; t = T(d); f = g.uniform(190, 240); add(x, .22 * np.sin(2 * np.pi * np.cumsum(f * (1 + .18 * np.sin(t * 9)) + slow(d, g, 18, -9, 9)) / SR) * np.hanning(len(t)) * slow(d, g, 40, .2, 1), a + .1)
        a += g.uniform(.82, 1.)
    return level(afar(x, 520, 2.4, .8), peak=-15)
@snd
def fardoor(g):  # a heavy door, falling to of its own weight
    x = np.zeros(int(3.2 * SR)); add(x, .16 * grind(g, 1.3, 70, 600, 30) * np.linspace(.3, 1, int(1.3 * SR)), .1); add(x, thud(g, .8, 49, .16, .6), 1.45); add(x, .35 * thud(g, .5, 66, .1, .5), 1.72); return level(afar(x, 700), peak=-13)
@snd
def farbell(g):  # one stroke, from somewhere with a good deal of air in it. There is no bell on any plan of the house
    s = 7.; t = T(s); f = g.choice([196., 207.7]); x = sum(a * np.sin(2 * np.pi * f * r * t + g.uniform(0, 6)) * np.exp(-t / d) for r, a, d in ((.5, .8, 3.4), (1, 1, 2.4), (1.19, .5, 1.6), (1.5, .3, 1.2), (2., .35, 1.), (2.74, .15, .5))) * (1 - np.exp(-t / .006)); return level(afar(x, 1300, 4.5, 1.), peak=-16)
@snd
def whispers(g):  # breath shaped like speech, two of them, taking turns. There are no words in it: that has been checked
    s = 6.5; x = np.zeros(int(s * SR)); a = .2; who = 0
    while a < s - 1.4:
        for _ in range(int(g.integers(3, 7))):
            d = g.uniform(.09, .24); f1, f2 = g.uniform(420, 800), g.uniform(1300, 2500); n = noise(d, g); y = (bp(n, f1 * .8, f1 * 1.25) + .8 * bp(n, f2 * .85, f2 * 1.15) + .22 * bp(n, 3600, 6200) * (g.random() < .4)) * np.hanning(len(n)); add(x, y * (.8 if who else 1.) * g.uniform(.5, 1), a); a += d * g.uniform(.8, 1.3)
        a += g.uniform(.25, .8); who = 1 - who
    return level(room(lp(x[:int(s * SR)], 3400), 3., 2400, .9, 33), peak=-19)
@snd
def farwords(g): return whispers(g)  # what the voices folder puts in this place has words in it (tools/voice.py). Without it nobody ever plays these, and they are only here so that nothing is ever missing
@snd
def humming(g):  # somebody at work, with her mouth shut, not thinking about it. The tune doesn't come to an end
    N = ((220., .9), (261.6, .55), (246.9, .55), (220., 1.1), (196., .8), (174.6, .6), (196., 1.5)); s = sum(q[1] for q in N) + 1.; f = np.concatenate([np.full(int(d * SR), h) for h, d in N] + [np.full(SR, 196.)]); k = int(.09 * SR); f = np.convolve(np.pad(f, k, 'edge'), np.ones(k) / k, 'same')[k:-k]; n = len(f); t = np.arange(n) / SR
    f = f * (1 + .006 * np.sin(2 * np.pi * 4.6 * t) * np.clip(t, 0, 1)); p = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(k_ * p) * a for k_, a in ((1, 1), (2, .34), (3, .1), (4, .05))); e = np.concatenate([np.interp(np.arange(int(d * SR)) / SR, (0, .08, d - .07, d), (.55, 1, .85, .55)) for _, d in N] + [np.linspace(.5, 0, SR) ** 2]); x = x * e[:n] + .02 * bp(g.standard_normal(n), 300, 1200) * e[:n]
    return level(afar(x, 800, 3.6, 1.), peak=-19)


def _lean(x, bits=10, B=64):
    "Every 64 samples keep the ten highest bits of their own loudest one, as radio does it: what goes is over 50 dB below the sound at every moment, and a fifth of the download with it."
    a = np.round(np.clip(x, -1, 1) * 32767); n = len(a); p = np.pad(a, (0, -n % B)).reshape(-1, B); s = 2. ** np.maximum(0, np.ceil(np.log2(np.maximum(abs(p).max(1), 1))) - (bits - 1))[:, None]
    return np.clip(np.round(p / s) * s, -32768, 32767).ravel()[:n].astype(np.int16)

def build(out, tuning, voiced=(), formids=None, plugin='Tallowmound.esp'):
    d = f'{out}/sound/fx/tallowmound'; os.makedirs(d, exist_ok=True); done = {}
    for k in tuning['sounds'].values():
        if 'own' not in k: continue
        n = k['own']; c = k.get('files', 1)
        for i in range(c):
            x = R[n](np.random.default_rng([i + 1, *n.encode()])); fn = n if c == 1 else f'{n}{i + 1}'
            if not k.get('loop'): e = int(.02 * SR); x[-e:] *= np.linspace(1, 0, e)
            assert np.isfinite(x).all() and np.abs(x).max() < 1, fn; sf.write(f'{d}/{fn}.wav', _lean(x), SR, subtype='PCM_16'); done[fn] = x
    import shutil; shutil.rmtree(f'{out}/sound/voice/{plugin.lower()}', ignore_errors=True)  # the names carry record numbers, and those can change
    for info, vox, topic, secs, *_ in voiced:
        v = f'{out}/sound/voice/{plugin.lower()}/{vox.lower()}'; os.makedirs(v, exist_ok=True); sf.write(f'{v}/tmvoiceqst_{topic.lower()}_{formids[info]:08x}_1.wav', np.zeros(int(secs * SR)), SR, subtype='PCM_16')
    return done


if __name__ == '__main__':
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = sys.argv[1] if len(sys.argv) > 1 else ROOT + '/build'
    info = json.load(open(ROOT + '/build/spec-info.json')); done = build(out, json.load(open(ROOT + '/data/tuning.json')), info['voiced'], json.load(open(ROOT + '/data/formids.json'))); print(len(done), 'sounds,', len(info['voiced']), 'silent lines')
    if len(sys.argv) > 2:  # a contact sheet of spectrograms, because nobody here has ears
        from PIL import Image, ImageDraw
        from scipy.signal import spectrogram
        W, H = 220, 120; cols = 8; n = len(done); im = Image.new('RGB', (cols * W, ((n + cols - 1) // cols) * (H + 60))); g = ImageDraw.Draw(im)
        for i, (k, x) in enumerate(done.items()):
            f, t, S = spectrogram(x, SR, nperseg=1024, noverlap=512); S = np.log10(S[1:360][::-1] + 1e-12); S = np.clip((S + 10) / 7, 0, 1); a = Image.fromarray((S * 255).astype(np.uint8)).resize((W - 6, H)); X, Y = (i % cols) * W, (i // cols) * (H + 60); im.paste(a, (X, Y + 14))
            w = np.array([np.abs(c).max() for c in np.array_split(x, W - 6)]); g.text((X, Y), f'{k} {len(x) / SR:.1f}s pk{20 * np.log10(np.abs(x).max()):.0f}', fill=(255, 220, 140))
            for j, v in enumerate(w): g.line([X + j, Y + H + 34 - v * 20, X + j, Y + H + 34 + v * 20], fill=(120, 190, 255))
        im.save(sys.argv[2])
