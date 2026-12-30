"""Light in the new rooms: never more than three on a piece of wall or seven on what is melted together of the furniture, none leaking into the old part, the fire always the
strongest, and the light on each of the six coming warm and from the side where she usually is."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT + '/tools', HERE]; os.chdir(ROOT)
import layout as L, house_layout as HL, castle as C, castle_view as CV, nif, solid
STAND, SIT = 121., 88.   # how high a face is, for somebody of the usual height
COLD = {'TM_L_' + k for k in ('HouseWinDay', 'HouseWinNight', 'HouseCoolRoom', 'HouseCellarCool', 'HouseCool', 'HouseSea', 'HallNight', 'HallMoon', 'HallMoonEnd', 'HallSky', 'HallShaft', 'DimCool', 'Stars', 'GardenNight', 'RoomDay', 'RoomDayBed', 'RoomDayHigh', 'BalconyDay', 'BalconyNight', 'BathDay', 'BathNight', 'ArmsDay', 'ArmsMoon', 'LinenMoon', 'StDay', 'FgDay', 'CrDay', 'CrDay2', 'WellDay', 'TDay', 'TwDay', 'SvDay')}  # and not KiDay, which by day is the kitchen's lamp as well, and more of that than of the day
def lights():
    return [dict(id=r['id'], base=r['base'], sw=r.get('sw') or (r['id'] or '')[3:], p=np.array([r['x'], r['y'], r['z']], float), r=HL.LIGHTS[r['base']][0] * r['scale'], c=np.array(HL.LIGHTS[r['base']][1]), f=HL.LIGHTS[r['base']][2]) for r in L.REFS if r['base'] in HL.LIGHTS]
def shell():
    import render
    out = {}
    for k, v in json.load(open('build/shell.json')).items():
        P = [t[0].reshape(-1, 3) for t in solid.meshes(f'build/meshes/tallowmound/{k}.nif') if not t[5] and t[4].split('|')[0] != 'tm_heaven']  # what shines by itself, like the night sky in the vault, takes no light
        if P: P = np.concatenate(P) + np.array(v['pos'], float); out[k] = P.min(0), P.max(0), v['room'] in C.HOUSE, v.get('sw')
    return out
def furniture():
    "What dress.py has melted together, and where. What burns or shines by itself takes no light."
    info = json.load(open('build/props.json'))
    for r in L.REFS:
        p = r['base'][5:]
        if p.startswith('d_') and not p.startswith('d_x') and not p.endswith(('_lit', '_pane')): at_ = np.array([r['x'], r['y'], r['z']], float); yield p, np.array(info[p]['lo']) + at_, np.array(info[p]['hi']) + at_, r.get('sw')
def states():
    "Every state the house can be in: four stages, day or night, with every room lit or with every room still dark; and the raid."
    for st in range(4):
        for night in (False, True):
            for k, r in (('all six open', range(6)), ('all six dark', ())): yield f'stage {st}, {"night" if night else "day"}, {k}', CV.state(st, night, rooms=r) | ({f'dark{i}_' for i in range(6)} if not r else set())
    for st in range(4): yield f'the raid at stage {st}', {'dark', 'catch'} | {f'dark{i}_' for i in range(6)} | {k for k in HL.SW if k[0] == 's' and k[1:].isdigit() and str(st) in k}
def at(p, l): d = np.linalg.norm(p - l['p']); return l['f'] * max(0., 1 - (d / l['r']) ** 2) * l['c'].mean()
def test():
    bad = {}; Ls = lights(); S = shell(); most = (0, ''); ST = list(states())
    for k, (lo, hi, new, sw) in S.items():
        near = [l for l in Ls if np.linalg.norm(np.maximum(0, np.maximum(lo - l['p'], l['p'] - hi))) < l['r']]
        if not new:
            if near: bad[k] = f'{k} in the old part is reached by {[l["base"] for l in near]}'
            continue
        for what, on in ST:
            if sw and sw not in on: continue
            n = [l for l in near if l['sw'] in on]
            if len(n) > most[0]: most = (len(n), k)
            if len(n) > 3 and k not in bad: bad[k] = f'{k} is reached by {len(n)} lights at {what}: {[(l["base"][5:], l["sw"]) for l in n]}'
    for k, lo, hi, sw in furniture():  # beyond seven the engine leaves some out, and which ones changes as he walks: a table that goes dark for a step. dress.BLOCK and dress.together keep to it
        near = [l for l in Ls if np.linalg.norm(np.maximum(0, np.maximum(lo - l['p'], l['p'] - hi))) < l['r']]; n, what = max(((sum(l['sw'] in on for l in near), what) for what, on in ST if not sw or sw in on), default=(0, ''))
        if n > 7: bad[k] = f'{k}, furniture, is reached by {n} lights at {what}'
    # the way below: every candle burning, every fire there is, and the kettle's corner. The engine leaves lights out beyond seven, and which ones changes as he walks: five, so that a lantern and the lord's own can join them
    D = [(r['base'], np.array([r['x'], r['y'], r['z']], float), L.LIGHTS[r['base']][0] * r['scale']) for r in L.REFS if r['base'] in L.LIGHTS and r['base'] not in HL.LIGHTS and r['base'] != 'TM_L_LordEyes' and not (r['base'] == 'TM_L_Lantern' and not r.get('on', True))]
    for k, (lo, hi, new, sw) in S.items():
        n = [] if new else [b for b, p, q in D if np.linalg.norm(np.maximum(0, np.maximum(lo - p, p - hi))) < q]
        if len(n) > 5: bad[k] = f'{k} below is reached by {len(n)} lights: {n}'
    bad = list(bad.values()); home = CV.state(2, False, rooms=range(6)); late = CV.state(2, True, rooms=range(6))
    rows = []; seat = {i: next(r for r in L.REFS if r['id'] == f'TM_Seat{i}') for i in range(6)}
    chair = {0: 'TM_EiraChair', 1: 'TM_AzhChair', 4: 'TM_QuinChair', 5: 'TM_LinnLedge'}; ref = {r['id']: r for r in L.REFS if r['id']}
    for i, who in enumerate(HL.WHO):
        where = [('at work', *HL.SPOTS[f'R{i}_work'][:3], i in (0, 4)), *([('at the table', seat[i]['x'], seat[i]['y'], seat[i]['h'], True)] if i in seat else []), *((f'in her corner {k}', *(HL.CORNER[i][1:4] if k == 0 else HL.STANDS[i][k - 1]), k == 0) for k in range(3)), ('standing', *HL.SPOTS[f'R{i}_stand'][:3], False)] + ([('in her chair', ref[chair[i]]['x'], ref[chair[i]]['y'], ref[chair[i]]['h'], True)] if i in (1, 5) else [])
        for (what, x, y, h, sits), home_ in [(w, n) for w in where for n in (home, late)]:
            # the soft gray day under the vault comes from everywhere; what has to be warm and from the side is the lamp or the fire by her
            z = (SIT if sits else STAND) * HL.SCALE[i] + (HL.UP.get(f'R{i}_work', 0) if what in ('at work', 'standing') else 0); p = np.array([x + 6 * math.sin(math.radians(h)), y + 6 * math.cos(math.radians(h)), z]); W = sorted(((at(p, l), l) for l in Ls if l['sw'] in home_ and not l['base'].startswith('TM_L_HallDay')), key=lambda q: -q[0]); g, l = W[0]; total = sum(a for a, _ in W); cold = sum(a for a, q in W if q['base'] in COLD)
            d = l['p'] - p; up = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))); side = abs((math.degrees(math.atan2(d[0], d[1])) - h + 180) % 360 - 180); rows.append((who, what + (' after dark' if home_ is late else ''), l['base'][5:].removeprefix('House'), round(g, 2), round(total, 2), round(cold, 2), round(side), round(up)))
    COLDS = [b[5:].removeprefix('House') for b in COLD] + ['Water']
    for who, what, l, g, total, cold, side, up in rows:
        if up > 45 or up < -50: bad.append(f'{who} {what}: the {l} light comes from {up} degrees up')
        if who == 'Isveig' and what == 'standing' and l == 'BalconyDay': continue  # out of doors by day there is nothing but the day, and it is gray-gold
        if l in COLDS: bad.append(f'{who} {what}: a cold light wins')
        if what.startswith('at work') and not (25 <= side <= 115 and g > .4): bad.append(f'{who} {what}: the {l} light, {g} strong, comes from {side} degrees, not from the side')
        if total and cold / total > .45: bad.append(f'{who} {what}: {cold / total:.0%} of the light is cold')
    return bad, most, rows
FILL = .40, .55   # the last number of "fill" in data/house.json, "blue": what PC-FINISH.md lets anybody choose. Under the first a pale face isn't blue any more, over the second it isn't a face
SKIN = {'Breton': (196, 160, 138), 'Nord': (204, 166, 144), 'Dark Elf': (108, 112, 124)}  # about what they are by daylight; nobody here has seen his
def blue():
    "The one who must read as blue at first sight: whatever face she has, washed with her own shader. And it must lie still."
    import colorsys
    bad = []; R = {r['id']: r['f'] for r in json.load(open('build/spec.json'))['records']}; b = HL.DATA['blue']; q = R['TM_BlueShader']; p = HL.DATA['people']['Linn']; say = []
    for k, v in q.items():
        if ('Pulse' in k or 'AnimationSpeed' in k or 'Holes' in k or k.startswith('Particle') and 'Blend' not in k and 'ZTest' not in k) and v: bad.append(f'the blue has {k} {v}: it has to lie still')
    if 'NoParticleShader' not in q['Flags'] or (q['MembraneSourceBlendMode'], q['MembraneDestBlendMode']) != ('SourceAlpha', 'SourceInvertedAlpha'): bad.append('the blue shines over her instead of tinting her')
    if len({tuple(q[f'FillColorKey{i}']) for i in (1, 2, 3)}) > 1: bad.append('the blue changes with time')
    if not FILL[0] <= q['FillPersistentAlphaRatio'] <= FILL[1] or q['FillPersistentAlphaRatio'] != q['FillFullAlphaRatio'] or q['EdgeEffectPersistentAlphaRatio'] <= q['FillPersistentAlphaRatio'] or q['EdgeEffectPersistentAlphaRatio'] > .8: bad.append('too much blue to see a face through, or too little to see, or no brighter edge')
    if any(x in str(R[f'TM_NpcLinn{i}'].get('ActorEffect', '')) for i in range(3) for x in ('TM_WornLinn3', 'fk:05030B')): bad.append('the blue is on the record, where Plainer can not take it off')
    for f in p['faces']:
        race = 'Dark Elf' if 'DarkElf' in f else 'Breton' if 'Breton' in f else 'Nord'
        if 'HighElf' in f: bad.append(f'{f} has golden skin')
        for a in (*FILL, q['FillPersistentAlphaRatio']):   # as it is, and at both ends of what may be chosen
            c = [s * (1 - a) + t * a for s, t in zip(SKIN[race], b['fill'])]; h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in c))
            if not 195 <= h * 360 <= 235 or s < .18: bad.append(f'{f} with the blue on at {a:.2f} is still not blue: {[round(x) for x in c]}, strength {s:.2f}')
        say.append(f'{race} hue {h * 360:.0f}')
    h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in SKIN['Dark Elf']))
    if 'DarkElf' not in p['faces'][0] or not 195 <= h * 360 <= 235: bad.append('without the blue, her first face is not blue-grey')
    if set(p['faces']) & {f for n, o in HL.DATA['people'].items() if n != 'Linn' for f in o['faces']}: bad.append('she has somebody else\'s face')
    return bad, 'the blue one is blue with every face (' + ', '.join(say) + ') and never moves'
def report():
    b, m, R = test(); w = {r[0]: r for r in R if r[1] == 'at work'}; b2, say = blue(); return b + b2, say + f'; at most {m[0]} lights on a piece of wall in the home, five below; faces at work lit warm from ' + ', '.join(f'{r[6]}' for r in w.values()) + ' degrees round, none from above'
if __name__ == '__main__':
    b, m, R = test(); print(m); [print('  ', x[:230]) for x in b[:20]]; [print(*r) for r in R]
