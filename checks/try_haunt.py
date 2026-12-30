"""The castle notices him (TM_Haunt): what it may do, and above all what it may not. No jump scares: nothing changes near him or where he looks."""
import math, os, re, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools')]
import house, world as X, annex_haunt as A, castle as C
from odds import ok
ALL = [f'TM_Head{i}_{j}' for i in range(len(A.WATCH)) for j in range(3)] + [f'TM_Moved{i}_{j}' for i in range(len(A.MOVED)) for j in range(3)] + [f'TM_Odd{i}_{j}' for i in range(len(A.DOORS)) for j in range(2)]
FLAMES = [f'TM_Wake{i}' for i in range(len(A.WAKES))]
def state(w, L=ALL): return {n: w.o[n].on for n in L}
def script(s): return s.w.o[A.QUEST].sc('tm_haunt')
def far(p, o): return math.dist((p.x, p.y, p.z), (o.x, o.y, o.z))
def behind(p, o): a = math.degrees(math.atan2(o.x - p.x, o.y - p.y)); return abs((a - p.h + 180) % 360 - 180) > 100


ROOMS_ = ('KI', 'SW', 'G', 'BH', 'FG', 'SV', 'LQ', 'ST', 'CR', 'WL')
def walkabout(much, hours, seed, loops=6, path=None):
    "Up and down the hall and round the gallery, or wherever path goes, with everything that can change watched at every step."
    w, s = house.full(seed); w, p, h = s.w, s.p, script(s); h.m_setmuch(much); s.run(1.); bad = []; seen = dict(flames=0, moved=0, heads=0, sounds=0, most=0); w.day = math.floor(w.day) + hours / 24.
    hall = [(C.HCX, y, 0.) for y in range(1000, 2700, 90)]; path = path or hall + hall[::-1] + [(C.HX1 - 100, y, C.DECK) for y in range(800, 2900, 90)] + [(C.HX1 - 100, y, C.DECK) for y in range(2900, 800, -90)]
    was = state(w); lit = state(w, FLAMES)
    for k in range(loops):
        for i, (x, y, z) in enumerate(path):
            q = path[(i + 1) % len(path)]; p.cell = w.barrow; p.x, p.y, p.z = float(x), float(y), float(z); p.h = math.degrees(math.atan2(q[0] - x, q[1] - y)) % 360
            if i % 12 == 0: h.p_wait = min(h.p_wait, 1.) if k % 2 else h.p_wait
            if much and i % 4 == 0: h.m_turn(i // 4 % len(A.WATCH), False); h.m_shift(i // 4 % len(A.MOVED), False)  # as often as he could possibly be unlucky
            s.run(.6); now = state(w); f = state(w, FLAMES)
            for n in now:
                if now[n] != was[n]:
                    o = w.o[n]; seen['heads' if 'Head' in n else 'moved'] += 1
                    if far(p, o) < 320: bad.append(f'{n} changes {far(p, o):.0f} from him')
                    elif far(p, o) < 2500 and not behind(p, o) and X.FLOOR.los(p.x, p.y, o.x, o.y): bad.append(f'{n} changes before his eyes')
            c = [n for n in f if f[n] != lit[n]]; seen['most'] = max(seen['most'], len(c))
            for n in c:
                seen['flames'] += f[n]
                if far(p, w.o[n]) < 300: bad.append(f'{n} changes {far(p, w.o[n]):.0f} from him')
            was, lit = now, f
    return s, h, bad, seen


def places():
    "One head on every watcher, one place for every thing, one leaf in every door, whatever has happened."
    bad = []
    for much in (0, 1, 2):
        w, s = house.full(20 + much); w, h = s.w, script(s); h.m_setmuch(much)
        for k in range(14):
            s.away(); s.home(); st = s.H.p_castle.p_stage
            for i, q in enumerate(A.WATCH):
                n = sum(w.o[f'TM_Head{i}_{j}'].on for j in range(3))
                if n != int(st >= q[5]): bad.append(f'watcher {i} has {n} heads')
            for i in range(len(A.MOVED)):
                n = sum(w.o[f'TM_Moved{i}_{j}'].on for j in range(3))
                if n != int(st >= A.FROM[i]): bad.append(f'thing {i} is in {n} places')
            for i in range(len(A.DOORS)):
                if w.o[f'TM_Odd{i}_0'].on == w.o[f'TM_Odd{i}_1'].on: bad.append(f'door {i} is both')
            if sum(w.o[f'TM_Mist{i}'].on for i in range(2)) != much: bad.append(f'mist {much} is wrong')
        if much == 0 and (any(w.o[f'TM_Odd{i}_1'].on for i in range(len(A.DOORS))) or any(not w.o[f'TM_Head{i}_1'].on for i in range(len(A.WATCH)))): bad.append('gentle: a door is open or a head has turned')
        if w.errors: bad.append(str(w.errors[0]))
    return sorted(set(bad))


def quiet():
    "Nothing of it on a night, nothing by his bed, nothing at table, and the setting is in the menu next to the other one."
    w, s = house.full(31); w, p, h = s.w, s.p, script(s); h.m_setmuch(2); bad = []; H = s.H
    w.day = math.floor(w.day) + 23 / 24.; p.cell = w.barrow; p.x, p.y, p.z = C.HCX, 1500., 0.; s.run(4.)
    if not any(state(w, FLAMES).values()): bad.append('no candle lights itself for him after dark')
    # somebody has just said something: he may still be reading it
    for y in range(1100, 2600, 100):
        p.y = float(y); was = state(w), state(w, FLAMES); n = len(w.heard); w.main.p_voice.p_saidat = w.t + w.t0; h.p_wait = 0.; h.m_tick(2.)
        if (state(w), state(w, FLAMES)) != was or len(w.heard) > n: bad.append('something happens while he reads what was said')
    p.y = 1500.; w.main.p_voice.p_saidat = -100.; s.run(4.)
    h.m_bell(); s.run(.4)
    if any(state(w, FLAMES).values()): bad.append('a candle burns on after the bell')
    if any(w.o[f'TM_HighLamp{i}'].on for i in range(A.NIGHTLAMPS)): bad.append('a high lamp burns on after the bell')
    b = w.o['TM_BedSpot']; p.x, p.y, p.z = b.x, b.y, b.z; n = len(w.heard)
    for r in range(40): h.m_hear()
    if len(w.heard) > n: bad.append(f'{w.heard[n][1]} by his bed')
    p.x, p.y, p.z = C.HCX, 1500., 0.; n = len(w.heard)
    for r in range(40): h.m_hear()
    near = [t[1] for t in w.heard[n:] if far(p, t[2].form) < 1400]
    if near: bad.append(f'{near[0]} too near him')
    if len(w.heard) == n: bad.append('nothing is ever heard')
    for b_, m in ((1, 0), (2, 1), (3, 2)):
        s.want['TM_BugMenu'] = 7; s.want['TM_MagicMenu'] = b_; H.m_bug(); s.run(.4)
        if h.p_much != m: bad.append(f'the menu says {b_}, the house does {h.p_much}')
    del s.want['TM_BugMenu'], s.want['TM_MagicMenu']
    if w.errors: bad.append(str(w.errors[0]))
    return bad


def light():
    "Daylight in the air by day and in the home only, the high lamps by night, one step lighter or darker by the setting, and all of it off on a night."
    import layout as L
    bad = []; D, N = ((*F['near'], *F['far']) for F in (L.FOG_DAY, L.FOG)); lamps = lambda: sum(w.o[f'TM_HighLamp{i}'].on for i in range(A.NIGHTLAMPS))
    w, s = house.full(37); w, p, h = s.w, s.p, script(s); H = s.H
    def when(hour, x, y, t=0.): w.day = math.floor(w.day) + 1 + hour / 24.; p.cell = w.barrow; s.away(); s.home(); p.x, p.y, p.z = x, y, 0.; s.run(t or 60.)
    when(11., C.HCX, 1500.)
    if w.barrow.fog != D: bad.append(f'at eleven in the morning the air is {w.barrow.fog}, not {D}')
    if lamps(): bad.append(f'{lamps()} high lamps on by day: more than three lights on a wall')
    n = len(w.barrow.fogs); p.x, p.y = 0., 1300.; s.run(60.); q = w.barrow.fogs[n - 1:]
    if w.barrow.fog != N: bad.append('daylight hangs in the air below')
    if max(abs(a - b) for u, v in zip(q[:-1], q[1:]) for a, b in zip(u, v)) > 6: bad.append('the air changes with a jolt')
    when(23., C.HCX, 1500.)
    if w.barrow.fog != N: bad.append('daylight at eleven at night')
    if lamps() != (A.NIGHTLAMPS if H.p_castle.p_stage >= 2 else 0): bad.append(f'{lamps()} high lamps after dark')
    for m, want in ((0, {'TM_LightMore'}), (1, set()), (2, {'TM_LightLess'})):
        h.m_setmuch(m); s.run(.3); got = {n for n in w.tints if n.startswith('TM_Light')}
        if got != want: bad.append(f'setting {m}: {got or "nothing"} is on')
        s.away(); got = {n for n in w.tints if n.startswith('TM_Light')}
        if got: bad.append(f'{got} goes out of the door with him')
        s.home(); got = {n for n in w.tints if n.startswith('TM_Light')}
        if got != want: bad.append(f'setting {m}, home again: {got or "nothing"} is on')
        w.tints.clear(); w.load() if hasattr(w, 'load') else None  # a load forgets it
        h.m_enter(); got = {n for n in w.tints if n.startswith('TM_Light')}
        if got != want: bad.append(f'setting {m}, after a load: {got or "nothing"} is on')
    h.m_bell(); got = {n for n in w.tints if n.startswith('TM_Light')}
    if got or w.barrow.fog != N: bad.append('the nights below look different with another setting')
    if w.errors: bad.append(str(w.errors[0]))
    return bad


def rooms(much, seed):
    "The same in the smaller rooms, where everything is nearer: from the middle of each to its corners and back."
    path = []
    for k in ROOMS_:
        x0, x1, y0, y1 = C.HOUSE[k][:4]; x, y = (x0 + x1) / 2, (y0 + y1) / 2; path += [(x + a * (x1 - x0) * .3, y + b * (y1 - y0) * .3, 0.) for a, b in ((0, 0), (1, 1), (0, 0), (-1, 1), (0, 0), (-1, -1), (1, -1))]
    return walkabout(much, 22.5, seed, 2, path)


def report():
    out = []; B = []; T = {}
    s, h, bad, seen = rooms(2, 6); B += [f'in the rooms: {b}' for b in sorted(set(bad))[:4]] + [str(e) for e in s.w.errors[:1]]
    for much, hour, seed in ((1, 22., 1), (2, 23., 2), (1, 12., 3), (0, 22., 4)):
        s, h, bad, seen = walkabout(much, hour, seed, 2 if much != 1 else 3); B += [f'{("gentle", "normal", "strong")[much]} at {hour:.0f}: {b}' for b in sorted(set(bad))[:4]] + [str(e) for e in s.w.errors[:1]]; T[much, hour] = seen
        if seen['most'] > 2: B.append(f'{seen["most"]} candles at once')
        if much == 1 and hour == 12. and seen['flames']: B.append('candles light themselves at noon')
        if hour > 20 and not seen['flames']: B.append(f'{much}: no candle ever lit itself')
        if much == 0 and seen['heads'] + seen['moved']: B.append('gentle: something moved')
        if much and not (seen['heads'] and seen['moved']): B.append('nothing ever changes behind his back')
    out.append(('HAUNT: nothing near him, nothing before his eyes', B, 'candles lit ahead of him ' + ', '.join(f'{v["flames"]}' for v in T.values()) + '; heads and things changed ' + ', '.join(str(v['heads'] + v['moved']) for v in T.values())))
    room = int(re.search(r'Lies = new int\[(\d+)\]', open('src/papyrus/TM_Haunt.psc').read())[1]); full_ = [f'{len(A.MOVED)} things that move, and the script remembers only {room}: the last ones would never move'] if len(A.MOVED) > room else []
    out.append(('HAUNT: everything is in one place only', places() + full_, f'{len(A.WATCH)} watchers, {len(A.MOVED)} things of at most {room}, {len(A.DOORS)} doors, three settings'))
    out.append(('HAUNT: quiet on nights and by the bed', quiet(), 'the bell, the bed, the menu')); out.append(('HAUNT: light by day, by night and by the setting', light(), f'gray-gold air by day in the home only, {A.NIGHTLAMPS} high lamps after dark, one step lighter or darker, none of it on a night')); return out


if __name__ == '__main__':
    for n, b, t in report(): print('ok ' if not b else 'BAD', n, '|', t); [print('    ', x) for x in b[:12]]
