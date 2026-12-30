"""The tools for the gaming PC, on a made-up one: outfit mods that are right, moved, doubled, switched off, light, or without
their shapes; clothes that fit and clothes that don't; a RaceMenu that is there, missing or different; plugins that load in VR and plugins
that must not be used; five colours to choose from; and an outfit dyed, switched on, and taken back again without a trace."""
import contextlib, io, json, os, re, shutil, struct, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT + '/tools', HERE]; os.chdir(ROOT)
import pretend as P, pc as PC, wardrobe as W, look as K, stitches as ST, ware_heights as WH, dye as D, shapes as SH, ownwine as OW
def ok(x, why):
    if not x: raise AssertionError(why)
def said(f, *a):
    with contextlib.redirect_stdout(io.StringIO()) as o: r = f(*a)
    return r, o.getvalue()


def our_own_plugin(d):
    "The plugin reader against a plugin whose every record is known: ours."
    m = f'{d}/own'; P.w(f'{m}/ModOrganizer.ini', '[General]\r\nselected_profile=x\r\n'); P.w(f'{m}/profiles/x/plugins.txt', '*Tallowmound.esp\r\n'); P.w(f'{m}/profiles/x/modlist.txt', '+Ours\r\n'); os.makedirs(f'{m}/overwrite'); P.w(f'{m}/mods/Ours/Tallowmound.esp', open('build/out/Tallowmound.esp', 'rb').read()); p = PC.Pc(m)
    R = json.load(open('build/spec.json'))['records']; ids = json.load(open('data/formids.json')); N = {'Npc': 'NPC_', 'Outfit': 'OTFT', 'Armor': 'ARMO', 'ArmorAddon': 'ARMA'}; n = 0
    for t, k in N.items():
        want = {r['id']: ids[r['id']] for r in R if r['t'] == t}; got = {PC.text(F, 'EDID'): f[1] for F, low, by, f in p.table(k).values()}
        ok(want == {e: got.get(e) for e in want}, f'{t}: read {len(got)}, there are {len(want)}'); n += len(want)
    return f'{n} of our own records read back'


def names_not_numbers(d):
    "fix: right numbers stay, moved ones are found by name, doubles and unknown ones are left alone, and nothing else in the file changes."
    m = P.world(f'{d}/pc'); f = f'{d}/wardrobe.json'; P.wardrobe_as_it_ships(f); W.FILE = f; was = json.load(open(f)); p = PC.Pc(m); (left, n), t = said(W.fix, p, False); ok(json.load(open(f)) == was, 'it wrote without being told to')
    (left, n), t = said(W.fix, p, True); now = json.load(open(f)); at = lambda who, i, j=0: now[who][i]['pieces'][j]
    ok(at('Eira', 0)['id'] == '001D8E' and at('Eira', 0, 1)['id'] == '00332C' and now['Eira'][0]['confirmed'], f'the gown: {now["Eira"][0]}'); ok(at('Azhkarra', 0)['id'] == '000D99' and at('Azhkarra', 0)['item'] == 'Maid Outfit Black' and now['Azhkarra'][0]['confirmed'], f'a moved number: {now["Azhkarra"][0]}')
    ok(now['Azhkarra'][0]['faces'] == [0, 1] and now['Azhkarra'][1]['faces'] == [0, 1], 'a face without a shape for these clothes may still wear them'); ok(at('Gudrun', 0, 1)['id'] == '000BD0', 'two pairs of gloves, and the written one is not kept')
    ok(not now['Maud'][0]['confirmed'] and at('Maud', 0)['id'] is None and 'Wild Witch Robes' in t and 'Wild Witch Bracers' in t, 'the unknown ones are guessed, or not listed'); ok(not now['Linn'][0]['confirmed'] and 'Blue Court Robes' in t, 'the blue robe'); ok(any('Maud' in x for x in left) and any('Linn' in x for x in left), left)
    ok([k for k in now] == [k for k in was] and all(len(now[k]) == len(was[k]) for k in was), 'the file lost something')
    # chosen by hand, as PC-FINISH.md says
    now['Maud'][0]['pieces'] = [dict(plugin='WildWitch.esp', item=i, id=None) for i in ('Wild Witch Robes', 'Wild Witch Cape', 'Wild Witch Bracers', 'Wild Witch Boots')]; now['Linn'][0]['pieces'][0]['item'] = 'Blue Court Robes'; json.dump(now, open(f, 'w')); (left, n), t = said(W.fix, p, True); now = json.load(open(f))
    ok([q['id'] for q in now['Maud'][0]['pieces']] == ['000801', '000802', '000803', '000804'] and now['Maud'][0]['confirmed'], 'chosen by name, numbers not filled in'); ok(not now['Linn'][0]['confirmed'] and 'its shapes are not there' in t, 'a robe without a shape is let through')
    now['Maud'][0]['pieces'].append(dict(plugin='WildWitch.esp', item='Wild Witch Hat', id=None)); now['Maud'][0]['pieces'].reverse(); json.dump(now, open(f, 'w')); _, t = said(W.fix, p, False); ok('her own piece sits there' in t and 'put the dress itself first' in t, 'a hat, and the dress last, and nobody minds'); now['Maud'][0]['pieces'] = now['Maud'][0]['pieces'][:0:-1]; json.dump(now, open(f, 'w'))
    # the same with every outfit mod gone
    pr = next(x for x in os.listdir(f'{m}/profiles')); q = f'{m}/profiles/{pr}/plugins.txt'; keep = open(q).read(); open(q, 'w').write(''); none = PC.Pc(m); P.wardrobe_as_it_ships(f); (left, n), t = said(W.fix, none, True); now = json.load(open(f)); ok(all(now[k][0]['pieces'] == was[k][0]['pieces'] for k in was if k[0] != '_'), 'with no mods there the file changes'); _, t = said(W.see, none); ok('not switched on in plugins.txt' in t, t[:600]); open(q, 'w').write(keep)
    (_, t) = said(W.see, p); ok('3.8.8.1' in t and 'Kozakowy1660Gown.esp: switched on' in t and 'Skyrim VR ESL Support: yes' in t, t[:800]); json.dump(was, open(f, 'w')); return m, p, 'right, moved, doubled, unknown and missing outfits all told apart by name'


def it_fits(p):
    "How much skin a dress shows is counted and never judged. What comes through is found, and so is a part of her that isn't there at all. Bodies here are tubes."
    H = P.shapes(); T = lambda b: [dict(q) for q in PC.shapes(b)]; sk = lambda b, *s: [dict(q, piece='skin', skin=True, slot=list(s)) for q in T(b)]; cl = lambda b: [dict(q, piece='dress', slot=[32]) for q in T(b)]; L = K.Look.__new__(K.Look); L.p = p; L.said = set(); L.skel = {}; L.P, L.true = W.house(); L.image = lambda n, size=1024: IM.get(n); IM = {}
    head = [dict(q, piece='head', head=True) for q in T(H['head'])]; hands, feet = sk(H['hands'], 33), sk(H['feet'], 37); q = dict(tint=np.array([.5, .5, .5])); f = lambda S: K.fit(L, S, q); r = {}
    body = sk(H['body'], 32); good = cl(H['gown']) + body + hands + feet + head; a = f(good); ok(a['shown'] < .02 and a['through'] < .002, f'a whole gown: {a}'); ok(all(k[3] < .06 for k in K.gaps(good)), K.gaps(good)); r['a whole gown'] = a['shown']
    a = f(body + hands + feet + head); ok(a['shown'] == 1., f'nothing on: {a}')
    a = f(cl(P.tube([(0, -4, 2, 26), (0, -4, 62, 17, .8)], P.CLOTH)) + body + hands + feet + head); ok(a['shown'] > .3, f'a skirt and nothing else: {a}'); r['a skirt alone'] = a['shown']
    a = f(cl(P.tube([(0, -2, 86, 10.5, .8), (0, -1, 98, 15, .8), (0, -1, 107, 7, .9), (0, -.8, 113, 4.3)], P.CLOTH)) + body + hands + feet + head); ok(a['shown'] > .3, f'a shawl and nothing else: {a}')
    tight = cl(P.tube([(0, -4, 2, 26), (0, -4, 66, 12.4, .7), (0, -2, 86, 9.2, .8), (0, -1, 98, 15, .8), (0, -1, 107, 7, .9), (0, -.8, 113, 4.3)], P.CLOTH)); a = f(tight + body + hands + feet + head); ok(a['through'] > .01, f'too tight at the hip: {a}'); r['too tight'] = a['through']
    veil = [dict(k, alpha=(0x1 | 0x200, 0), tex=['v']) for k in cl(H['gown'])]; IM['v'] = np.full((8, 8, 4), .4, np.float32); a = f(veil + body + hands + feet + head); ok(a['shown'] > .9, f'a gown one can see through counts as clothing: {a}'); IM['v'] = np.ones((8, 8, 4), np.float32); ok(f(veil + body + hands + feet + head)['shown'] < .02, 'and an edge that is only cut out does not')
    low = cl(H['low']) + hands + feet + head; g = K.gaps(low); ok(any(k[0] == 'neck' and k[3] > .5 for k in g), f'an open neck: {g}')
    all_ = body + hands + feet; gone = lambda S: dict(K.missing(L, S, q, all_)); bare = [body + hands + feet + head, cl(P.tube([(0, -4, 2, 26), (0, -4, 62, 17, .8)], P.CLOTH)) + all_ + head, tight + all_ + head, cl(H['gown']) + all_ + head]; ok(not any(gone(S) for S in bare), f'all of her is there, however little she has on: {[gone(S) for S in bare]}')
    a, b, c = gone(low), gone(cl(H['gown']) + body + head), gone([]); ok(list(a) == ['her body'] and a['her body'] > .05, f'nothing between the dress and her head: {a}'); ok(set(b) == {'her hands', 'her feet'} - ({'her feet'} if 'her feet' not in b else set()) and b['her hands'] > .5, f'no hands: {b}'); ok(c == {'her body': 1., 'her hands': 1., 'her feet': 1.}, c); r['a part of her missing'] = a['her body']
    IM['v'] = np.full((8, 8, 4), .4, np.float32); ok('her body' in gone(veil + hands + feet + head) and not gone(veil + all_ + head), 'a veil over nothing, and a veil over her'); slim = [dict(k, V=k['V'] * (.93, .93, 1)) for k in body]; ok(not gone(slim + hands + feet + head), f'a slimmer body than hers is a body: {gone(slim + hands + feet + head)}')
    ok(not cl(H['gown'])[0].get('skin') and 'our eira_chatelaine' in said(K.outfits, K.Look(p), 'Eira')[1], 'our own piece is not measured')
    crown = lambda *more: {(a, b): c for a, b, *c in K.crowned(L, 'Eira', head + list(more), q)}; cap = lambda r, z=127., up=0., kind=6, **k: dict(P_tube(r, z, up), kind=kind, **k); P_tube = lambda r, z, up: next(iter(T(P.tube([(0, -1, z - 12 + up, r * .9), (0, -1, z - 4 + up, r), (0, -1, z + 3 + up, r * .8), (0, -1, z + 8 + up, r * .2)], P.CLOTH))))
    big, small, hood = (crown(x) for x in (cap(20., head=True, piece='head'), cap(7., head=True, piece='head'), cap(20., kind=0, piece='hood', slot=[31]))); w = 'eira_needles'; ok(not crown() and list(big) == list(small) == [(w, 'hair')] and list(hood) == [(w, 'clothes')] and small[w, 'hair'][0] == 0 and small[w, 'hair'][2] < 1 and big[w, 'hair'] == hood[w, 'clothes'] and big[w, 'hair'][0] > .7 and big[w, 'hair'][1] > 5, f'what is on her head, against hair and hood: {big} {small} {hood}')
    return 'whole, open, tight, short, see-through and no dress told apart, and none of it judged but a part of her that is missing (shares: ' + ', '.join(f'{k} {v:.0%}' for k, v in r.items()) + ')'
def standing_walking_sitting(d):
    "A dress can be right while she stands and wrong as soon as she moves: then she wears it with a warning. Only a part of her that is missing keeps one out. The same woman of tubes, on bones, in six dresses; and what is written down after it."
    f = W.FILE; W.FILE = f'{d}/moves.json'; P.wardrobe_as_it_ships(W.FILE); her, dress = P.walks(); m = P.world(f'{d}/moves', mesh=her, skeleton=P.skeleton()); at = f'{m}/mods/1660 Gown by Kozakowy/meshes/k/gown_1.nif'; out = {}
    try:
        def on(k, first=True, write=True):
            P.w(at, dress[k]); PC.T._ls.clear(); p = PC.Pc(m); said(W.fix, p, True); J = W.load(); w = J['Eira'][0]; [w.update(measured=not first) if first is not None else None, W.save(J)]; b, t = said(K.outfits, K.Look(p), 'Eira', None, write); return W.load()['Eira'][0], b, t.split('Eira, black gown')[1] + ' ' + t.split('Eira, black gown')[-1], p
        for k in ('good', 'loose', 'wide', 'short'): w, b, t, p = on(k); ok(w['measured'] is True and w['faces'] == [0, 1, 2] and 'misfit' not in w and not re.search('gap|skin|missing|nothing', str(w.get('warn', ''))), f'{k}: {t[:700]}'); ok(not re.search('A GAP|SKIN COMES|IS MISSING', t), t)
        ok('bones of its own' in on('loose')[2] and 'bones of its own' not in on('good')[2], 'nobody is told what cannot be seen from here')
        ok('Bare between thigh and collarbone 21%' in on('short')[2], 'how much skin a short one shows is not said')   # and nothing more: he chose it
        for k, only in (('stiff', ('walking', 'walking, the other foot first')),):
            w, b, t, p = on(k); R = K.look_over(said(K.Look, p)[0], 'Eira', W.house()[0]['Eira']['faces'][0], w); bad = [how for how, _, x, y in R if any(q.startswith('SKIN') for q in y)]; ok(tuple(bad) == only and not K.ill(R), f'{k}: wrong when {bad}, {[(h, q["fit"]) for h, q, *_ in R]}'); say = 'when she walks'; ok(not b and w['measured'] is True and w['confirmed'] and 'misfit' not in w and list(w['warn']) == ['0', '1', '2'] and all('skin comes through the cloth in places ' + say in x for x in w['warn'].values()) and 'WORN WITH A WARNING' in t, w)
            ok(w['faces'] == [0, 1, 2], 'her faces are lost with it'); out[k] = w['warn']['0']; _, t = said(W.who, p); ok(f'- Resident 1, her first outfit: {out[k]}\n' in t and re.search(r'\| Eira \| black gown, gold lace \| black gown', t) and not any(n in t.split('Worth a look')[1].split('Which face')[0] for n in ('Eira', 'gown', 'eira_')), f'the list for the headset: {t[:900]}')
        w, b, t, p = on('hollow'); ok(b and w['measured'] is False and w['confirmed'] and 'a part of her is missing' in w['misfit'] and 'warn' not in w and 'OUT.' in t, f'a hole where her chest should be: {w}, {t[:500]}'); out['hollow'] = 'out'; _, t = said(W.who, p); ok('Resident 1, her first' not in t and re.search(r'\| Eira \| [^|]* \| HER OWN \| [^|]*a part of her is missing', t), t)
        w, b, t, p = on('hollow', False); ok(w['measured'] is False, 'once measured, always measured'); on('stiff'); w, b, t, p = on('good', False, False); ok('warn' in w, 'written without being told to'); w, *_ = on('good'); ok(w['measured'] and 'skin' not in str(w.get('warn')), 'it stays wrong when it is right again')
        # other pieces, or a face nobody has looked at: it has to be looked at again
        J = W.load(); J['Eira'][0]['pieces'][0].update(item='Gown Red', id='001D90'); W.save(J); ok(W.load()['Eira'][0]['measured'], ''); J['Eira'][0].update(faces=[0]); W.save(J); (_, _), t = said(W.fix, p, True); w = W.load()['Eira'][0]; ok(w['measured'] is False and w['faces'] == [0, 1, 2] and 'measured again' in t, f'{w}, {t[-300:]}')
        J = W.load(); w = J['Eira'][0]; w.update(measured=True, faces=[0, 2], unfit=[1]); W.save(J); said(W.fix, p, True); w = W.load()['Eira'][0]; ok(w['measured'] and w['faces'] == [0, 2] and w['unfit'] == [1], f'a face it does not sit on gets it back: {w}')
        # without her skeleton only standing can be looked at. That is a warning and no more
        shutil.rmtree(f'{d}/moves'); m = P.world(f'{d}/moves', mesh=her); at = f'{m}/mods/1660 Gown by Kozakowy/meshes/k/gown_1.nif'; w, b, t, p = on('good'); ok(w['measured'] is True and w['warn']['0'] == 'only standing could be measured' and 'only standing can be measured' in said(K.outfits, K.Look(p), 'Eira', None, True)[1], f'without a skeleton: {w}')
    finally: W.FILE = f
    return f'six dresses standing, walking and sitting ({"; ".join(f"{k}: {v}" for k, v in out.items())})'
def every_outfit_there_is(d):
    "The outfits that really are in data/wardrobe.json, whatever they are by now: found by their words, picked, confirmed, measured, built in; and nobody wears half of two mods."
    import house_spec as X
    f, was = W.FILE, X.HL.WARDROBE; W.FILE = f'{d}/every.json'; J = json.load(open('data/wardrobe.json', encoding='utf-8')); mine = [(k, i, o) for k, v in J.items() if k[0] != '_' for i, o in enumerate(v)]; far = [(k, i, o) for k, i, o in mine if any(q['plugin'] not in PC.BASE for q in o['pieces'])]; FK = json.load(open('build/fk.json'))
    for *_, o in far: [o.pop(k, None) for k in ('keep_own', 'unfit', 'misfit', 'warn', 'reached', 'made', 'seen')]; o.update(confirmed=False, measured=False)
    try:
        json.dump(J, open(W.FILE, 'w')); mods, pick = P.tailored_for(J); c = P.Closet(f'{d}/every', mods, stocked=False, skeleton=P.skeleton()); p = c.pc(); (left, n), t = said(W.fix, p, True); now = W.load(); name = lambda k, o: f'{k}, {o["name"]}'
        for k, i, o in far:
            for j, q in enumerate(o['pieces']): ok(now[k][i]['confirmed'] or q['item'] and q['id'] or pick[k, i, j][1] in t, f'{name(k, o)}: "{q["item"]}" is there, and the words to look for do not find it')
            for n in W.numbers(o) + [n for n in [o.get('build')] if n]: ok(n in W.known(), f'{name(k, o)}: nothing about {n} in "_mods"')
        ok(not any(now[k][i]['confirmed'] for k, i, o in far if any(not q['id'] for q in o['pieces'])), 'one is confirmed that nobody has picked')
        for (k, i, j), (pl, nm, n) in pick.items(): 'dyed_from' in now[k][i] or now[k][i]['pieces'][j].update(plugin=pl, item=nm, id=n)
        W.save(now); (left, n), t = said(W.fix, p, True); now = W.load(); ok(not left and all(now[k][i]['confirmed'] for k, i, o in far), f'{left}, {t[-600:]}'); bad = [name(k, o) for k, i, o in far if now[k][i]['faces'] != o['faces']]; ok(not bad, f'other faces than the file says: {bad}')
        def build(): X.HL.WARDROBE = W.load(); return X.wardrobe(FK)
        ok(len(build()['Whose']) == len(mine) - len(far), 'something is in the build that nobody has measured'); new = {k for k, _, o in far if o['wish']}; _, t = said(W.who, p); ok(all(re.search(rf'\| {k} \| [^|]*\| HER OWN \| [^|]*nobody has looked at it yet', t) for k in new), f'the report says that they wear what is not in the build: {t[:900]}'); L = said(K.Look, p)[0]; t = {k: said(K.outfits, L, k, None, True)[1] for k in dict.fromkeys(k for k, *_ in far)}; now = W.load(); bad = [(name(k, o), now[k][i].get('misfit')) for k, i, o in far if not now[k][i]['measured']]; ok(not bad, f'{bad}'); B = build(); ok(len(B['Whose']) == len(mine) and len(B['Labels']) == sum(len(o['pieces']) for *_, o in mine), 'measured, and not in the build')
        _, t = said(W.who, p); first = {k: next(o['name'] for o in now[k] if o['wish']) for k in new}; ok(all(re.search(rf'\| {k} \| [^|]*\| {re.escape(first[k])}[^|]*\| as planned', t) for k in new) and 'silver leaves, from stage 3' in t, t); T_ = [r.split(' | ') for r in re.findall(r'(?m)^\| (.*) \|$', t.split('Which face is which')[1])[1:]]; eight = list(json.load(open(W.HOUSE, encoding='utf-8'))['people']); ok([r[:3] for r in T_] == [[k, f'Face {j + 1} of 3', str(j)] for k in eight for j in range(3)] and all(r[4] == ('HER OWN' if int(r[2]) not in now[r[0]][0]['faces'] else first[r[0]]) for r in T_) and any(r[4] == 'HER OWN' for r in T_), f'{T_[:9]}')
        house_, W.HOUSE = W.HOUSE, f'{d}/every-house.json'; H_ = json.load(open(house_, encoding='utf-8')); H_['people']['Eira']['faces'][0], H_['people']['Eira']['faces'][1] = H_['people']['Eira']['faces'][1], H_['people']['Eira']['faces'][0]; json.dump(H_, open(W.HOUSE, 'w'))   # another face, and what was measured on the one before says nothing about it
        try: (left, k), t = said(W.fix, p, True); far_ = W.load(); ok(not far_['Eira'][0]['measured'] and 'measured again' in t and all(far_[a][i] == now[a][i] for a, i, _ in far if a != 'Eira'), 'another face, and it counts as measured')
        finally: W.HOUSE = house_; W.save(now)
        # the clothes only in our own profile, and not in the one he plays with
        pr = f'{c.m}/profiles/{PC.T.PROFILE}'; shutil.copytree(c.pr, pr); PC.T._ls.clear(); own = PC.Pc(c.m, PC.T.PROFILE); q = c.pc(off=list(mods)); (left, k), t = said(W.fix, own); ok(not left and not k and own.mo.current == PC.T.PROFILE, f'in a profile of their own: {left}'); (left, k), t = said(W.fix, q); ok(left, 'switched off in his, and found all the same'); shutil.rmtree(pr); c.pc()
        for n in dict.fromkeys(n for *_, o in far for n in o.get('needs', [])):   # half of two mods is worse than nothing
            (left, _), t = said(W.fix, c.pc(off=[f'What {n} brings']), True); now = W.load(); bad = [name(k, o) for k, i, o in far if now[k][i]['confirmed'] == (n in o.get('needs', []))]; ok(not bad and 'only half of it is there' in t, f'without {n}: {bad}'); said(W.fix, c.pc(), True); now = W.load(); ok(all(now[k][i]['confirmed'] and now[k][i]['measured'] for k, i, o in far), f'{n} is there again, and something is missing')
    finally: W.FILE = f; X.HL.WARDROBE = was
    return f'{len(far)} outfits out of {len(mods)} mods picked, confirmed, measured and built in'
def what_she_costs(p):
    "Counted from the shapes themselves, the dearest outfit taken, and the sum over or under the limits as the castle's own share says."
    L, _ = said(K.Look, p); S = L.dressed('Eira', L.P['Eira']['faces'][0], None)[0]; c, t = said(K.cost, L, 'Eira'); n = sum(len(k['F']) for k in S); ok(c and c[0] >= n > 0 and c[1] >= len(S) > 0 and 'Eira, her own:' in t, f'{c}, {t[:200]}')
    d, t = said(K.cost, L, 'Linn'); ok('drawn twice' in t and d[0] % 2 == 0, t[:200]); ok('drawn twice' in said(K.cost, L, 'Isveig')[1], 'the frost on her is not counted'); ok("by_people=" in open('checks/view.py').read(), 'checks/view.py does not write down what the castle costs by the number of people in view, so this can never answer'); d = tempfile.mkdtemp(prefix='tm_view_'); f = d + '/view.json'
    try:
        view = lambda *q: open(f, 'w').write(json.dumps([dict(by_people={'2': q})])); view(500000, 200); r, t = said(K.bill, [(30000, 10)] * 3, f); ok(r == 0 and '590,000 triangles and 230 draw calls' in t and 'Inside' in t, t)
        view(930000, 200); r, t = said(K.bill, [(30000, 10)] * 3, f); ok(r == 1 and 'OVER' in t, t); open(f, 'w').write('[{}]'); r, t = said(K.bill, [(1, 1)], f); ok(r == 1 and 'missing or old' in t, t)
    finally: shutil.rmtree(d)
    return 'what a person costs to draw is counted and added up'
def nobody_undressed(p):
    "What a picture is made of: cloth, our pieces and heads. No skin below the neck, whatever is asked for."
    got = []; sc = K.Scene.put; K.Scene.put = lambda s, V, N, UV, F, im, thin=False: (got.append(V), sc(s, V, N, UV, F, im, thin))[1]; L, _ = said(K.Look, p); n = len(PC.shapes(P.shapes()['body'])[0]['V'])
    try:
        S = L.dressed('Linn', L.P['Linn']['faces'][0], None)[0]; bare = [q for q in S if K.flesh(q) and not q.get('head')]; ok(bare, 'there is nothing to leave out, so this proves nothing'); L.scene('Linn', S, None, extra=False); ok(got and len(got) == len([q for q in S if not K.flesh(q) or q.get('head')]) and not any(len(a) == len(q['V']) and np.allclose(a, q['V']) for a in got for q in bare), 'skin got into a picture')
        got.clear(); b = L.bare(L.person(L.P['Linn']['faces'][1]), set()); ok(b, 'no body'); [q.pop('skin') for q in b]; L.scene('Linn', b, None, extra=False); ok(not got, 'skin that calls itself something else gets in')
        ok(all(K.flesh(dict(kind=0, tex=[t])) for t in ('textures\\actors\\character\\female\\femalebody_1.dds', 'textures\\mymod\\femalehands_1.dds', 'textures\\actors\\character\\female\\astridbody.dds', 'textures\\actors\\character\\vampire\\body_1.dds', 'textures\\actors\\character\\character assets\\skin.dds')) and not K.flesh(dict(kind=0, tex=['textures\\clothes\\gown.dds'])), 'what counts as skin')
    finally: K.Scene.put = sc
    return 'no picture has skin below the collar'
def her_skin(p):
    "Colours told apart: matching, two-coloured, no face file, blue and not blue."
    L, _ = said(K.Look, p); b, t = said(K.skin, L, 'Linn'); ok(b == 0 and t.count(': BLUE') == 3 and 'hands 5 from it' in t, t); im = L.image; L.image = lambda n, size=1024: np.dstack([np.full((8, 8, 3), (.35, .42, .55), np.float32), np.ones((8, 8))]) if n and 'hands' in n else im(n, size); b, t = said(K.skin, L, 'Linn', 0); ok(b == 1 and 'SKIN OF TWO COLOURS' in t, t); L.image = im
    h = L.head; L.head = lambda who: []; b, t = said(K.skin, L, 'Linn', 0); L.head = h; ok(b == 1 and 'NO FACE FILE' in t, t); o = json.load; K.json = type('j', (), dict(load=staticmethod(lambda f, **k: (lambda d: d | {'blue': d['blue'] | {'fill': [200, 120, 60, .3]}} if 'blue' in d else d)(o(f, **k)))))
    try: b, t = said(K.skin, L, 'Linn', 0); ok(b == 1 and 'NOT BLUE' in t, t)
    finally: K.json = json
    import glow
    for a in glow.FILL:   # both ends of what PC-FINISH.md lets one choose
        K.json = type('j', (), dict(load=staticmethod(lambda f, **k: (lambda d: d | {'blue': d['blue'] | {'fill': d['blue']['fill'][:3] + [a]}} if 'blue' in d else d)(o(f, **k)))))
        try: b, t = said(K.skin, L, 'Linn'); ok(b == 0 and t.count(': BLUE') == 3, f'{a}: {t}')
        finally: K.json = json
    who = [n for n, q in L.P.items() if q.get('glow') and q['glow'] != K.BLUE]; ok(who and L.P['Linn']['glow'] == K.BLUE, 'nobody glows in another color'); got = []; w_ = K.washed; K.washed = lambda c, f: (got.append(1), w_(c, f))[1]
    try: [ok('BLUE' not in said(K.skin, L, n)[1] and '"much"' not in said(K.skin, L, n)[1] and L.scene(n, L.dressed(n, L.P[n]['faces'][0])[0], L.person(L.P[n]['faces'][0]), extra=False) and not got, f'{n} is taken for the blue one') for n in who]
    finally: K.washed = w_
    return 'skin that matches, does not match, has no face and is not blue told apart'
def racemenu(m):
    "YES only when what is installed declares just what our script calls."
    n = f'{m}/mods/RaceMenu VR/scripts'; ask = lambda: (PC.T._ls.clear(), said(W.racemenu, PC.Pc(m)))[1]; src = open('src/papyrus/stubs/NiOverride.psc').read(); ok(ask()[0] is False, 'yes without any scripts'); P.w(f'{n}/source/nioverride.psc', src); ok(ask()[0] is True, ask()[1]); P.w(f'{n}/source/nioverride.psc', src.replace('int value, bool persist', 'int value')); r, t = ask(); ok(r is False and 'AddNodeOverrideInt' in t, t); os.remove(f'{n}/source/nioverride.psc')
    cap = os.environ.get('CAPRICA', '/opt/caprica-build/Caprica/Caprica'); w = f'{m}/../psc'; how = 'their source'
    if os.path.exists(cap):  # and compiled, as RaceMenu really comes
        P.w(f'{w}/NiOverride.psc', src.replace('Scriptname NiOverride Hidden', 'Scriptname NiOverride Native Hidden')); os.makedirs(f'{w}/empty'); subprocess.run([cap, '-g', 'skyrim', '-i', f'{ROOT}/build/imports', '-f', f'{ROOT}/build/imports/TESV_Papyrus_Flags.flg', '-o', f'{w}/out', f'{w}/NiOverride.psc'], cwd=f'{w}/empty', capture_output=True)
        P.w(f'{n}/nioverride.pex', open(f'{w}/out/NiOverride.pex', 'rb').read()); r, t = ask(); ok(r is True, t); P.w(f'{m}/mods/RaceMenu VR/SKSE/Plugins/skeevr.ini', '[Features]\nbEnableOverlays=0\n'); ok(ask()[0] is False, 'yes with overlays switched off'); how = 'their source and compiled'
    import glob
    f = [W.pex(open(q, 'rb').read()) for q in glob.glob('build/scripts/*.pex')]; ok(len(f) > 38, 'our own scripts'); calls = set(re.findall(r'NiOverride\.(\w+)', open('src/papyrus/TM_Skin.psc').read())); ok(calls == set(W.NEED), f'asked about {calls ^ set(W.NEED)}'); return f'RaceMenu read from {how}; {sum(map(len, f))} functions of our own scripts read back'
def sewing():
    "The stitches land on neck and wrists, and the pictures stay out of a package that doesn't use them."
    H = P.shapes(); hand = P.tube([(27 + i / 5, i / 5, 77 - i, 1.9) for i in range(9)], 'h.dds', 5); T = said(ST.make, H['body'], hand, None, 512)[0]; ok([k for _, _, _, k in T][0].count('neck') == 1 and set([k for _, _, _, k in T][1]) == {'wrist'}, [k for *_, k in T]); ok(all(0 < (im[..., 3] > .3).mean() < .2 for _, im, _, _ in T), [float((im[..., 3] > .3).mean()) for _, im, _, _ in T]); D = json.load(open('data/house.json'))['skin']
    import package, worn_list; two = {'tm_skin_body.dds', 'tm_skin_hands.dds'}; ok(D['stitches'] or not package.used() & two, 'the stitches would be packed though they are off')
    ok(two == {x.lower().split('\\')[-1] for k, x in worn_list.skin(dict(D, stitches=True)).items() if k.startswith('Seam')} and not any(x for k, x in worn_list.skin(dict(D, stitches=False)).items() if k.startswith('Seam')), 'the script names other pictures')
    return 'stitches found their seams'


def cups_on_the_table(p):
    "How high each cup has to be put: from its mesh; and one without a mesh stays as it was."
    (o, why), _ = said(WH.measure, p); n = sorted(json.load(open('data/tableware.json'))['foot']); ok(o == {n[0]: 0., n[1]: 4.5}, f'read {o}'); ok(n[2] in why and 'no mesh' in why[n[2]] and len(why) == len(n) - 2, why); return 'cups and plates measured from their meshes'
# ---------------------------------------------------------------- the people who work there, and their mods
WORK = ['Hem', 'Aslaug', 'Tove', 'Tuck', 'Berrit', 'Halla', 'Drift']; BUSY = PC.T.busy
def fresh(d):
    "The two files the tools may write, as copies."
    W.FILE, W.HOUSE = f'{d}/wardrobe-2.json', f'{d}/house-2.json'; P.wardrobe_as_it_ships(W.FILE); shutil.copy('data/house.json', W.HOUSE)
def picked(p): L = said(K.Look, p)[0]; t = ''.join(said(K.colours, L, w, True)[1] for w in WORK); r, u = said(W.fix, p, True); return L, t, r, u
def built():
    "What the plugin builder makes of the file: which outfits would be in the game at all."
    import house_spec as HS
    was, HS.HL.WARDROBE = HS.HL.WARDROBE, W.load()
    try: return HS.wardrobe(P.FK)
    finally: HS.HL.WARDROBE = was
def nothing_chosen_yet(d):
    "Whatever has been decided on that PC, these questions start from the same file: outfits she leaves alone, others to be dyed, numbers filled in."
    a, b, e = (f'{d}/ships-{i}.json' for i in 'abe'); P.wardrobe_as_it_ships(a); w = json.load(open(a)); fresh(d); W.FILE = shutil.copy(a, b)
    for n in w:
        if n[0] == '_': continue
        for o in w[n]:
            if any(q['plugin'] not in PC.BASE for q in o['pieces']): o.update(dye=True, confirmed=True, pieces=[dict(q, plugin='X.esp', item='X', id='000801', was='000800') for q in o['pieces']], dyed_from=o['pieces'])
    W.save(w); n = sum(said(W.main, ['own', k, 'does not suit her', '--write'])[0] == 0 for k in w if k[0] != '_'); P.wardrobe_as_it_ships(e, b); ok(n > 9 and open(e).read() == open(a).read(), 'the checks depend on what was chosen'); return 'the same questions whatever was chosen'
def everybody_is_asked(c, d):
    "Whoever is in data/house.json, in its order, however many: also somebody who isn't there yet."
    fresh(d); H = json.load(open(W.HOUSE)); H['people']['Newcomer'] = dict(H['people']['Eira'], name='A Newcomer'); H['staff']['Helper'] = dict(H['staff']['Tuck'], name='Helper', of='Newcomer'); H['colours']['Newcomer'] = [[120, 34, 30]]; json.dump(H, open(W.HOUSE, 'w')); X = W.load(); X['Helper'] = [dict(X['Tuck'][0], colour='Newcomer')]; X['Newcomer'] = []; W.save(X); p = c.pc(); L, _ = said(K.Look, p)
    order = [n for n in [*H['people'], *H['staff']] if n != '_']; ok(list(L.P) == order, f'{list(L.P)}'); (left, n), t = said(W.fix, p); heads = re.findall(r'(?m)^(\w+): faces are', t); ok(heads == [n for n in order if L.P[n]['wear']], f'asked about {heads}'); b, t = said(K.colours, L, 'Helper', True); ok('Dress Red"  KCO_Merchantress.esp 000002   <- nearest' in t, t); fate, t = said(W.who, p); ok(list(fate) == order and '| Cinder | none | nothing' in t, t)
    X = W.load(); X['Nobody'] = []; W.save(X); (left, _), t = said(W.fix, p); ok('nobody in data/house.json is called Nobody' in t, t[-500:]); return f'{len(order)} people asked, two of them new'
def it_loads_or_it_doesnt(c, d):
    "The right mods; none; half of two; header 1.71 with and without the support it needs; every way for a plugin to be wrong. What isn't safe goes out of the build, and comes back by itself."
    fresh(d); p = c.pc(); v = lambda p, m: W.loads(p, m); L, t, (left, n), u = picked(p); whole = W.load(); ok(all(whole[w][0]['confirmed'] and all(q['id'] for q in whole[w][0]['pieces']) for w in WORK), f'not all there: {left}\n{u[-1500:]}'); full = built(); ok({i for i in full['Whose']} >= {list(L.P).index(n) for n in WORK}, full['Whose'])
    _, t = said(W.see, p); ok(all(x in t for x in ('KCO_Merchantress.esp: switched on', 'header 1.71, light, 29 new records, 29 of them outside 0x800 to 0xFFF', '152508 KCO - Merchantress (2 wear it): switched on', '134088 Common Clothing Expansion (nobody wears it)', 'with header 1.71: 1', 'Skyrim VR ESL Support: yes')) and 'needs' not in ''.join(re.findall(r'-> .*', t)), t)
    MCT, VR = 'KCO_Merchantress.esp', 'Skyrim VR ESL Support'
    for how in ('off', 'out'):   # the support is switched off, or not there at all
        q = c.pc(**{how: (VR,)}); r = v(q, MCT); ok(not r['ok'] and '106712' in r['why'] and ('switched off' in r['why']) == (how == 'off'), r); ok(not v(q, 'KreisteCraftsmen.esp')['ok'] and v(q, 'VampireClothingExpansion.esp')['ok'], 'light ones and full ones'); W.save(whole); (left, n), t = said(W.fix, q, True); now = W.load(); m = now['Hem'][0]
        ok(not m['confirmed'] and not any(x['id'] for x in m['pieces']) and m['pieces'][0]['item'] == 'Merchantress Dress Black', m); ok('NOT SAFE' in t and now['Berrit'] == whole['Berrit'] and now['Aslaug'][0] == whole['Aslaug'][0], 'the wrong ones go'); b = built(); ok(MCT not in b['Plugins'] and 'VampireClothingExpansion.esp' in b['Plugins'], b['Plugins']); f, t = said(W.who, q); ok(re.search(r'\| Hem \|.*\| HER OWN \| .*106712', t) and '| Berrit | vampire clothing | vampire clothing |' in t, t)
        _, t = said(W.see, q); ok(('NO, it is there but switched off' if how == 'off' else 'ESL Support: NO: light') in t and '-> needs Skyrim VR ESL Support (Nexus 106712)' in t, t); b, t = said(K.colours, said(K.Look, q)[0], 'Hem', True); ok('not safe' in t and 'Black"' not in t and W.load()['Hem'] == now['Hem'], t)
        (left, n), t = said(W.fix, c.pc(), True); ok(W.load() == whole, 'and it does not come back when the support does')
    # every other way to be wrong
    A = [(0x801, 'A Dress', (32,), 'mct\\dress_1.nif', None)]; bad = dict(low=(P.tailor([(0x700, *A[0][1:])], flags=0x200), "don't use"), high=(P.tailor([(0x1801, *A[0][1:])], flags=0x200, version=1.71), "don't use"), far=(P.tailor([(0x1801, *A[0][1:])]), 'loads'), new=(P.tailor(A, version=1.8), "don't use"), full71=(P.tailor(A, version=1.71), 'loads'), orphan=(P.tailor(A, masters=('Nowhere.esm',)), 'needs Nowhere.esm'), junk=(b'not a plugin', "don't use"), Light=(P.tailor(A), 'loads'))
    for k, (b, why) in bad.items(): c.bring(f'Try {k}', 0, {f'{k}.es' + ('l' if k == 'Light' else 'p'): b}, [f'{k}.es' + ('l' if k == 'Light' else 'p')])
    q = c.pc(); r = {k: v(q, c.mods[f'Try {k}'][0]) for k in bad}; ok(all(r[k]['why'].startswith(w) and r[k]['ok'] == (w == 'loads') for k, (_, w) in bad.items()), {k: x['why'] for k, x in r.items()}); ok(r['low']['low'] == 1 and r['high']['high'] == 1 and r['Light']['light'], r); q = c.pc(out=(VR,)); ok(not v(q, 'full71.esp')['ok'] and not v(q, 'Light.esl')['ok'] and v(q, 'far.esp')['ok'], 'without the support'); ok('not here' in v(q, 'Dreamt.esp')['why'], 'a plugin nobody has')
    [c.mods.pop(f'Try {k}') for k in bad]; [shutil.rmtree(f'{c.m}/mods/Try {k}') for k in bad]
    # half of a pair, a mod switched off, nothing at all
    ORIG, BS = "The Alchemist's Vestments", "The Alchemist's Vestments - CBBE BodySlide"
    for gone, word in ((ORIG, '37589'), (BS, '39198')):
        W.save(whole); q = c.pc(out=(gone,)); (left, n), t = said(W.fix, q, True); now = W.load(); ok(not any(x['id'] and x['plugin'] in q.active for x in now['Aslaug'][0]['pieces']) or not now['Aslaug'][0]['confirmed'], now['Aslaug'][0]); f, t = said(W.who, q); ok(re.search(rf"\| Aslaug \| [^|]*\| HER OWN \| alchemist's vestments: .*{word}.*; novice witch, with the hat: fits, but Maud wears her own", t), t); _, t = said(W.see, q); ok(f'needs {word}' in t, t)
    m = json.loads(json.dumps(whole)); c.bring('Vestments patch', 0, {'AlchemistsVestments.esp': P.tailor([])}, ['AlchemistsVestments.esp']); [os.remove(f'{c.m}/mods/{x}/meta.ini') for x in (ORIG, BS)]; W.save(m); q = c.pc(out=(ORIG,)); ok(W.short(q, m['Aslaug'][0]) == ["37589 The Alchemist's Vestments"], 'by their names, when they have no number'); ok(not W.short(c.pc(), m['Aslaug'][0]), 'both there'); m['Aslaug'][0].pop('needs'); W.save(m); (_, _), t = said(W.fix, c.pc(out=(ORIG,)), True); ok('it would be purple' in t and not W.load()['Aslaug'][0]['confirmed'], 'clothes without their pictures'); c.mods.pop('Vestments patch'); shutil.rmtree(f'{c.m}/mods/Vestments patch')
    W.save(whole); q = c.pc(off=list(c.mods)); (left, n), t = said(W.fix, q, True); ok(W.load() == whole, 'mods that are switched off change the file'); f, t = said(W.who, q); ok(all(f'| {w} |' in t and re.search(rf'\| {w} \|.*\| HER OWN \|', t) for w in WORK) and 'switched off' in t, t); fresh(d); was = W.load(); said(W.fix, c.pc(out=list(c.mods)), True); ok(all(W.load()[w] == was[w] for w in WORK), 'no mods, and the file changes')
    return f'{len(bad) + 6} ways for a plugin to load or not'
def called_something_else(c, d):
    "An item renamed by an update: nobody guesses, and what was found once doesn't stay confirmed."
    fresh(d); picked(c.pc()); w = W.load(); w['Drift'][0]['pieces'][0]['item'] = 'The Garb of a Fisher'; W.save(w); (left, n), t = said(W.fix, c.pc(), True); m = W.load()['Drift'][0]; ok('may have been renamed' in t and "Baitspinner's Garb" in t and not m['confirmed'] and m['pieces'][0]['id'] is None, m); f, t = said(W.who, c.pc()); ok('another name now' in t, t)
    m['pieces'][0]['item'] = "Baitspinner's Garb"; w = W.load(); w['Drift'][0] = m; W.save(w); said(W.fix, c.pc(), True); ok(W.load()['Drift'][0]['confirmed'], 'the new name is not found'); return 'a renamed piece is noticed'
def she_keeps_her_own(c, d):
    "What only somebody who has looked can say: written down with the reason, left out of the build whatever 'fix' finds, and taken back again."
    fresh(d); p = c.pc(); picked(p); w0 = W.load(); go = lambda *a: said(W.main, ['own', *a]); r, t = go('Drift', 'stands off her neck'); ok(r == 0 and W.load() == w0 and 'Nothing written' in t, t); ok(go('Drift')[0] == 1 and go('Nobody', 'why')[0] == 1 and W.load() == w0, 'without a reason, or for nobody')
    r, t = go('Drift', '--write', 'stands off her neck'); w = W.load(); ok(r == 0 and w['Drift'][0]['keep_own'] == 'stands off her neck' and not any(q['id'] for q in w['Drift'][0]['pieces']) and {k: v for k, v in w.items() if k != 'Drift'} == {k: v for k, v in w0.items() if k != 'Drift'}, w['Drift']); (left, n), t = said(W.fix, p, True); ok(W.load() == w and not [x for x in left if 'Drift' in x] and 'decided' in t, left); ok('KreisteCraftsmen.esp' not in built()['Plugins'], 'it is built in all the same'); ok(not W.choose('Drift', "fisher's outfit", w0['Drift'][0]['pieces'], confirmed=True) or not any(q['id'] for q in W.load()['Drift'][0]['pieces']), 'in by the back door'); W.save(w); _, t = said(W.who, p); ok('| Drift | fisher\'s outfit | HER OWN | fisher\'s outfit: stands off her neck |' in t, t)
    go('Aslaug', '--outfit', 'novice', 'too tall a hat', '--write'); a = W.load()['Aslaug']; ok('keep_own' not in a[0] and a[0]['confirmed'] and 'keep_own' in a[1], a); go('Eira', 'does not suit her', '--write'); e = W.load()['Eira']; ok('keep_own' in e[0] and e[1] == w0['Eira'][1], 'also what comes with the game')
    for n in ('Drift', 'Aslaug', 'Eira'): go(n, '--undo', '--write')
    said(W.fix, p, True); ok(W.load() == w0, 'taken back, and not as it was'); return 'a decision against an outfit holds, and can be taken back'
def the_nearest_colour(c, d):
    "Five dresses, one mesh: told apart by their pictures, loose and out of an archive, in two formats. No men's, no swinging skirt, the collar and boots to match."
    fresh(d); p = c.pc(); L, _ = said(K.Look, p); before = W.load(); b, t = said(K.colours, L, 'Hem'); ok(W.load() == before, 'it writes without being told to'); D_ = {m[2]: float(m[1]) for m in re.finditer(r'(?m)^ +([\d.]+) +\(.*?\) +"Merchantress Dress (\w+)"', t)}; ok(set(D_) == {'Black', 'Red', 'Green', 'Blue', 'White'} and min(D_, key=D_.get) == 'Black' and D_['White'] > 40 and len(set(D_.values())) == 5, t); ok(re.search(r"men's pieces: \"Merchantress Coat Black \(Male\)\"", t) and re.search(r'cloth physics: "Merchantress Dress Black HDT"', t), t)
    said(K.colours, L, 'Hem', True); said(K.colours, L, 'Tuck', True); a, k = (W.load()[w][0] for w in ('Hem', 'Tuck')); ok([q['item'][13:] for q in a['pieces']] == ['Dress Black', 'Collar Black', 'Boots Black', 'Gloves Black'] and a['pieces'][:3] == k['pieces'] and not a['confirmed'], a['pieces']); was = open(W.FILE).read(); _, t = said(K.colours, L, 'Hem', True); ok(open(W.FILE).read() == was and 'says already' in t, 'a second time')
    ok({n: v for n, v in W.load().items() if n not in ('Hem', 'Tuck')} == {n: v for n, v in before.items() if n not in ('Hem', 'Tuck')}, 'somebody else was changed'); H = json.load(open(W.HOUSE)); H['colours']['Eira'] = [[196, 190, 180]]; json.dump(H, open(W.HOUSE, 'w')); _, t = said(K.colours, L, 'Hem', True); ok([q['item'][13:] for q in W.load()['Hem'][0]['pieces']][:2] == ['Dress White', 'Collar White'], t)
    A = W.load(); A['Hem'][0]['choose'] = False; W.save(A); was = open(W.FILE).read(); b, t = said(K.colours, L, 'Hem', True); ok(not b and 'fixed by name' in t and open(W.FILE).read() == was, f'pieces that are fixed by name are chosen anew: {t}'); A['Hem'][0].pop('choose'); W.save(A)
    b, t = said(K.colours, L, 'Berrit'); ok('Male Red' in t.split('left out')[1].split('\n')[0] and 'Vampire Clothing Red"  VampireClothingExpansion.esp 000801   <- nearest' in t, t); b, t = said(K.colours, L, 'Hem', False, True); ok('HDT' not in t.split('left out')[1].split('\n')[0], 'physics let in')
    H['colours']['Eira'] = [[70, 40, 44]]; json.dump(H, open(W.HOUSE, 'w')); b, t = said(K.colours, L, 'Hem'); n = min(float(x) for x in re.findall(r'(?m)^ +([\d.]+) +\(.*"Merchantress Dress', t)); ok(10 < n < 25 and not b and 'plain to see next to' in t and '"dye": true' in t, f'{n} away, and nobody says what can be done: {t}')
    # her own dress, given a wrong colour by some mod, and a better one among the others
    fresh(d); F_ = json.load(open(W.HOUSE))['staff']; best = next(e for e in F_['Aslaug']['or'] if e in F_['Tove']['or']); av = K.average; K.average = lambda L_, a, q: np.array([70., 66., 46.]) if a['edid'] == best else np.array([190., 60., 160.]) if a['edid'].startswith('ClothesFarm') else av(L_, a, q)
    try: was = open(W.HOUSE).read(); b, t = said(K.colours, L, 'Aslaug'); ok(b and f'{best} is nearer' in t and open(W.HOUSE).read() == was, t); said(K.colours, L, 'Aslaug', True); said(K.colours, L, 'Tove', True)
    finally: K.average = av
    H, G = json.loads(was), json.load(open(W.HOUSE)); ok(all(G['staff'][w]['wear'] == [best] + H['staff'][w]['wear'][1:] and sorted(G['staff'][w]['or'] + G['staff'][w]['wear'][:1]) == sorted(H['staff'][w]['or'] + H['staff'][w]['wear'][:1]) for w in ('Aslaug', 'Tove')) and sum(a != b for a, b in zip(was.splitlines(), open(W.HOUSE).read().splitlines())) == 2, 'her own dress'); return 'the nearest of five colours, ' + ', '.join(f'{k} {v:.0f}' for k, v in sorted(D_.items(), key=lambda x: x[1]))


# ---------------------------------------------------------------- dyeing
def pictures_stay_what_they_are():
    "Every format: the same size, header, transparency and smaller sizes; threads and folds where they were; the average nearer to the colour asked for."
    U = PC.shapes(P.shapes()['gown']); pal = [[32, 60, 80], [42, 74, 64], [92, 108, 112]]; out = []
    for kind in ('BC1', 'BC3', 'BC7', 'raw', 'cut out'):
        a = P.cloth(P.LINEN, 256, 3)
        if kind in ('BC3', 'BC7', 'raw'): a[..., 3] = np.linspace(90, 255, 256)[None]
        b = P.picture(a, 'BC1' if kind == 'cut out' else kind); f = D.Dds(b)
        if kind == 'cut out':   # holes, as BC1 has them: every fourth block has its colours the other way round and two rows of nothing
            q = bytearray(b)
            for i in range(0, f.levels[0][3], 32): o = f.at + i; c0, c1 = struct.unpack_from('<HH', q, o); struct.pack_into('<HHI', q, o, min(c0, c1), max(c0, c1), 0xFFFF0000 | struct.unpack_from('<I', q, o + 4)[0] & 0x5555)
            b = bytes(q); f = D.Dds(b); ok((f.rgba()[..., 3] == 0).any(), 'no holes in it')
        M, found = D.plan('x', f.rgba(1), U, pal, True); n = f.recolour(D.dyer(M)); g = D.Dds(n); ok(len(n) == len(b) and n[:f.at] == b[:f.at] and (g.W, g.H, g.mips, g.kind) == (f.W, f.H, f.mips, f.kind), f'{kind}: another kind of file'); ok(n == f.recolour(D.dyer(D.plan('x', f.rgba(1), U, pal, True)[0])), 'not the same twice')
        for k in range(f.mips): x, y = f.rgba(k).astype(int), g.rgba(k).astype(int); ok(abs(x[..., 3] - y[..., 3]).max() <= (8 if kind == 'BC7' else 0), f'{kind}: transparency at size {k} moves by {abs(x[..., 3] - y[..., 3]).max()}')
        for k in range(f.mips - 3): x, y = f.rgba(k), g.rgba(k); far = lambda z: K.far(z[z[..., 3] > 0][:, :3].mean(0), pal); ok(far(y) < far(x) - 12, f'{kind}, size {k}: {far(x):.0f} -> {far(y):.0f}')
        x, y = (D.lab(z.rgba()[..., :3] / np.float32(255))[..., 0] for z in (f, g)); w = g.rgba()[..., 3] > 0; r = np.corrcoef(*(z[w] - np.asarray(D.soft(z, 31))[w] for z in (x, y)))[0, 1]; ok(r > .9, f'{kind}: threads and folds agree only {r:.2f}'); ok(.6 < y[w].mean() / x[w].mean() < .97, f'{kind}: {y[w].mean() / x[w].mean():.2f} as light as before'); out.append(r)
    for bad, why in ((b'DDS ' + bytes(200), 'unknown'), (b[:-9], 'cut short'), (b[:112] + struct.pack('<I', 0x200) + b[116:], 'a cube'), (b'x' * 300, 'no picture')):
        try: D.Dds(bad); ok(False, f'{why}: taken for a picture')
        except ValueError: pass
    a = P.cloth(P.LINEN, 256, 5, [(40, 47, P.LEATHER), (60, 64, P.STEEL), (88, 98, P.FLESH)]); s = np.zeros((64, 64), np.uint8); s[38:42] = 230; f = D.Dds(P.picture(a)); M, found = D.plan('x', a, U, pal, True, np.array(P.FLESH) / 255, s); y = D.Dds(f.recolour(D.dyer(M))).rgba().astype(int); x = f.rgba().astype(int); same = {n: abs(y[r0:r1, :, :3] - x[r0:r1, :, :3]).mean() for n, r0, r1 in (('leather', 106, 117), ('metal', 156, 161), ('skin', 229, 247))}; ok(max(same.values()) < 5, f'touched: {same}, {found}'); ok(abs(y[10:90, :, :3] - x[10:90, :, :3]).mean() > 30, 'the cloth is not')
    ok(D.plan('x', P.cloth(P.LEATHER, 256, 4), U, pal, False)[0] is None and D.plan('x', P.cloth(P.LEATHER, 256, 4), U, pal, True)[0] is not None, 'leather boots stay as they are; a dress of that color is cloth')
    M, _ = D.plan('x', P.cloth(P.LINEN, 256, 3), U, pal, True); on, hem = D.lay_out(U, 256, 256); ok(M[..., 6][hem > .5].mean() < M[..., 6][hem < .05].mean() - .06 and M[..., 6][hem > .5].std() > .02, 'the hems are not worn, or evenly'); return f'five kinds of picture dyed; threads and folds agree to {min(out):.2f} at least'


def tree(m, but=PC.LOCAL):
    import hashlib
    out = {}
    for r, ds, fs in os.walk(m):
        if os.path.relpath(r, m).startswith(f'mods/{but}'): continue
        out[os.path.relpath(r, m) + '/'] = 'a folder'; out.update({os.path.relpath(f'{r}/{f}', m): (hashlib.sha256(open(f'{r}/{f}', 'rb').read()).hexdigest(), os.stat(f'{r}/{f}').st_mtime_ns) for f in fs})
    return out
def dyed_and_taken_back(c, d):
    "Both ways, twice, switched on, taken back. Nothing outside the one folder changes, and in the end nothing at all."
    fresh(d); c.pc(); p = c.pc(); picked(p); m = c.m; loc = f'{m}/mods/{PC.LOCAL}'; file0 = open(W.FILE).read(); go = lambda *a: said(D.main, [*a, '--mo2', m, '--backup', f'{d}/backup']); PC.T.busy = lambda mo: []; fish = f'{m}/mods/Craftsmen Outfits - Disciple of Light'; orig = open(f'{fish}/textures/kr/garb.dds', 'rb').read(); ours = lambda: {k: v for k, v in tree(loc).items()}
    try:
        t0 = tree(m); r, t = go('see'); ok(r == 0 and tree(m) == t0 and open(W.FILE).read() == file0 and 'nobody. "--for everyone"' in t, t)
        PC.T.busy = lambda mo: ['Skyrim VR']; [ok(go(w)[0] == 2 and tree(m) == t0 and not os.path.exists(loc), f'{w} while the game runs') for w in ('make', 'on', 'undo')]; PC.T.busy = lambda mo: []
        os.makedirs(loc); P.w(f'{loc}/his.txt', 'mine'); r, t = go('make'); ok(r == 2 and os.listdir(loc) == ['his.txt'], 'somebody else\'s folder of that name'); shutil.rmtree(loc)
        # for everyone: the same names, nothing but pictures
        r, t = go('make'); ok(r == 0 and '-> for everyone' in t, t); new = open(f'{loc}/textures/kr/garb.dds', 'rb').read(); ok(tree(m) == t0 and open(W.FILE).read() == file0, 'something outside the folder changed'); ok({k for k in ours() if k[-1] != '/'} == {'meta.ini', PC.LIST, 'textures/kr/garb.dds'}, list(ours())); ok(open(f'{fish}/textures/kr/garb.dds', 'rb').read() == orig != new and len(new) == len(orig), 'the original')
        PC.T._ls.clear(); q = PC.Pc(m); ok(q.read('textures\\kr\\garb.dds') == new and PC.Pc(m, local=False).read('textures\\kr\\garb.dds') == orig, 'which of the two wins'); one = ours(); r, t = go('make'); ok(r == 0 and ours() == one and 'nothing changed' in t, 'a second run changes something'); r, t = go('on'); ok(r == 2 and 'Install first' in t and tree(m) == t0, 'on, without a profile of our own')
        # our own profile, as the setup script makes it, and switched on in that one only
        pr = f'{m}/profiles/{PC.T.PROFILE}'; shutil.copytree(c.pr, pr); r, t = go('on'); ok(r == 2 and 'Install first' in t, 'a profile of that name that is not ours'); json.dump({}, open(f'{pr}/{PC.T.MARK}', 'w')); b = open(f'{pr}/modlist.txt', 'rb').read(); b = b.replace(b'+Craftsmen', b'+' + PC.T.MOD.encode() + b'\r\n+Craftsmen'); open(f'{pr}/modlist.txt', 'wb').write(b); lo = b'\xef\xbb\xbf# order\r\nSkyrim.esm\r\nKreisteCraftsmen.esp\r\nTallowmound.esp'; open(f'{pr}/loadorder.txt', 'wb').write(lo); open(f'{pr}/plugins.txt', 'ab').write(b'*Tallowmound.esp\r\n'); PC.T._ls.clear(); t1 = tree(m)
        def lists(want):
            now = tree(m); return {k for k in now if now[k] != t1.get(k)} == {f'profiles/{PC.T.PROFILE}/{k}' for k in want} and set(now) == set(t1)
        r, t = go('on'); ok(r == 0 and lists(['modlist.txt']), t); L = open(f'{pr}/modlist.txt', newline='').read().split('\r\n'); ok(L.index('+' + PC.LOCAL) == L.index('+' + PC.T.MOD) - 1, L); ok(go('on')[1].strip().endswith('Nothing changed.') and lists(['modlist.txt']), 'twice on'); ok(any(open(f'{x}/{f}', 'rb').read() == b for x, _, fs in os.walk(f'{d}/backup') for f in fs), 'no backup of the list')
        # he has switched it off since: it stays off. Mod Organizer had put it into the list, switched off, before it was ever on: that says nothing
        f = f'{pr}/modlist.txt'; g = open(f, newline='').read(); P.w(f, g.replace('+' + PC.LOCAL, '-' + PC.LOCAL)); PC.T._ls.clear(); r, t = go('on'); ok(r == 1 and 'by hand' in t and '-' + PC.LOCAL in open(f, newline='').read(), t); go('undo'); go('make'); P.w(f, b.decode().replace('\r\n', f'\r\n-{PC.LOCAL}\r\n', 1)); PC.T._ls.clear(); r, t = go('on'); ok(r == 0 and open(f, newline='').read() == g, f'a line of Mod Organizer\'s is taken for his choice: {t}')
        r, t = go('undo'); same = lambda a: {k: v if isinstance(v, str) else v[0] for k, v in a.items()}; ok(r == 0 and same(tree(m)) == same(t1) and not os.path.exists(loc) and open(W.FILE).read() == file0, 'undo leaves something'); ok(go('undo')[0] == 0, 'twice undone')
        # somebody else in the game wears it: then only hers
        c.bring('Fishers', 0, {'Fishers.esp': P.plugin(('Skyrim.esm', 'KreisteCraftsmen.esp'), [('OTFT', 0x02000801, [('EDID', b'FisherOutfit\0'), ('INAM', struct.pack('<2I', 0x01000810, 0x01000811))])])}, ['Fishers.esp']); c.pc(); t2 = tree(m); r, t = go('make'); ok(r == 0 and 'OTFT FisherOutfit' in t and '-> for her' in t, t); PC.T._ls.clear(); ok(tree(m) == t2 and not os.path.exists(f'{loc}/textures/kr'), 'for her alone, and others change'); h = PC.Pc(m); w = W.load()['Drift'][0]; ok(w['confirmed'] and w['pieces'][0]['plugin'] == D.ESP and w['pieces'][1]['plugin'] == 'KreisteCraftsmen.esp' and w['dyed_from'][0]['plugin'] == 'KreisteCraftsmen.esp', w)
        a = W.look_up(h, w['pieces'][0])[0]; o = W.look_up(h, w['dyed_from'][0])[0]; race = W.race(h, 'EncWarlockStorm03BretonF', None); X, Y = h.fits(a, race), h.fits(o, race); ok(a['name'] == o['name'] and a['slots'] == o['slots'] and [x['hers'] for x in X] == [y['hers'] for y in Y] and X[0]['races'] == Y[0]['races'], 'not the same piece'); ok(set(W.pictures(h, X[0])) == {'textures\\tallowmound_local\\6\\kr\\garb.dds'} and set(W.pictures(h, Y[0])) == {'textures\\kr\\garb.dds'}, 'whose picture is whose'); r = W.loads(h, D.ESP); ok(r['ok'] and r['light'] and r['version'] == 1.7 and not r['low'] + r['high'], r); ok(h.repaint(PC.shapes(h.read('meshes\\kr\\garb_1.nif')), X[0])[0]['tex'][5:0:-1][:2] == ['textures\\kr\\garb_m.dds', 'textures\\cubemaps\\shine.dds'], 'the rest of its pictures')
        if shutil.which('dotnet') and os.path.exists('build/plugin-bin/plugin.dll'):   # and what a real plugin library says to it
            J = json.loads(subprocess.run(['dotnet', 'build/plugin-bin/plugin.dll', 'check', f'{loc}/{D.ESP}'], capture_output=True, text=True).stdout); K_ = {k['id']: t for t, k in ()}; ok(J['roundtrip'] and J['masters'] == ['Skyrim.esm'] and sorted(x['type'] for x in J['records']) == ['Armor', 'ArmorAddon', 'TextureSet'] and all(x['own'] for x in J['records']) and not [l for l in J['links'] if l['want'] == 'ITextureSetGetter' and PC.LOCAL not in l['to']], J)
        two, f2 = ours(), open(W.FILE).read(); r, t = go('make', '--for', 'her'); ok(r == 0 and ours() == two and open(W.FILE).read() == f2, 'a second run changes something'); (left, n), t = said(W.fix, h, True); ok(open(W.FILE).read() == f2 and not [x for x in left if 'Drift' in x], f'fix, after the dye: {left}'); b, t = said(K.outfits, said(K.Look, h)[0], 'Drift'); ok(b == 0 and t.count(': fits.') == 2, t); ok(D.ESP in built()['Plugins'], 'it would not be built in')
        n = PC.T.plugin_places(PC.T.MO2(m), pr)['taken']; PC.T.PLACES = n - 1; t3 = tree(m); r, t = go('on'); ok(r == 2 and 'there is no place left' in t.lower() and tree(m) == t3, f'one plugin too many: {t}'); PC.T.PLACES = 254
        r, t = go('on'); ok(r == 0, t); L = open(f'{pr}/plugins.txt').read().split('\n'); ok(L.index('*' + D.ESP) == L.index('*Tallowmound.esp') - 1 > L.index('*KreisteCraftsmen.esp'), L); b = open(f'{pr}/loadorder.txt', 'rb').read(); ok(b == lo.replace(b'Tallowmound.esp', D.ESP.encode() + b'\r\nTallowmound.esp'), b); ok({k for k in tree(m) if tree(m)[k] != t2.get(k)} == {f'profiles/{PC.T.PROFILE}/{k}.txt' for k in ('modlist', 'plugins', 'loadorder')}, 'on touches more than its lists')
        # one way after the other, a file somebody has painted over, and a list he has changed since
        r, t = go('make', '--for', 'everyone'); ok(r == 0 and not os.path.exists(f'{loc}/{D.ESP}') and not os.path.exists(f'{loc}/textures/tallowmound_local') and json.loads(open(W.FILE).read())['Drift'] == json.loads(file0)['Drift'], 'from hers to everyone\'s'); P.w(f'{loc}/textures/kr/garb.dds', b'painted over'); open(f'{pr}/modlist.txt', 'ab').write(b'-Something new\r\n'); r, t = go('undo'); ok(r == 1 and 'garb.dds' in t and open(f'{loc}/textures/kr/garb.dds', 'rb').read() == b'painted over', t); b = open(f'{pr}/modlist.txt', 'rb').read(); ok(PC.LOCAL.encode() not in b and b.endswith(b'-Something new\r\n'), 'his own change to the list is lost'); ok(D.ESP not in open(f'{pr}/plugins.txt').read() and open(f'{pr}/loadorder.txt', 'rb').read() == lo and W.load() == json.loads(file0), 'the lists'); shutil.rmtree(loc)
        # out of the folder by a side door
        os.makedirs(f'{d}/elsewhere', exist_ok=True); PC.T._ls.clear(); go('make', '--for', 'everyone'); shutil.rmtree(f'{loc}/textures'); os.symlink(f'{d}/elsewhere', f'{loc}/textures'); r, t = go('make', '--for', 'everyone'); ok(r == 2 and not os.listdir(f'{d}/elsewhere'), 'through a link to somewhere else'); os.remove(f'{loc}/textures'); go('undo'); ok(not os.path.exists(loc), os.listdir(m + '/mods'))
        for bad in ('../x', 'a/../../x', '/x', 'C:/x'):
            try: D.place(loc, bad); ok(False, f'{bad} is let through')
            except PC.T.Stop: pass
        # cut off anywhere in the middle, the first time and when something else is there already: "make" goes on, "undo" takes back everything
        r, t = go('make', '--for', 'her'); plain_ = lambda: {k: v if isinstance(v, str) else v[0] for k, v in ours().items()}; hers = plain_(); go('undo'); t3 = tree(m); f3 = open(W.FILE).read(); real = D.put, os.replace; cuts = 0
        for first in ((), ('make', '--for', 'everyone')):
            for then in ('undo', 'make'):
                for at in range(1, 20):
                    if first: go(*first)
                    left = [at]
                    def torn(q, b, new=[]):
                        left[0] -= 1
                        if not left[0]: os.makedirs(os.path.dirname(q), exist_ok=True); open(q + '.new', 'wb').write(b[:len(b) // 2]); raise KeyboardInterrupt
                        return real[0](q, b)
                    D.put = torn
                    try: go('make', '--for', 'her'); done = True
                    except KeyboardInterrupt: done = False; cuts += 1
                    finally: D.put = real[0]
                    if then == 'make' and not done: r, t = go('make', '--for', 'her'); ok(r == 0 and plain_() == hers, f'cut off at {at}, it does not go on: {t} {set(plain_()) ^ set(hers)}')
                    r, t = go('undo'); PC.T._ls.clear(); [shutil.rmtree(loc) for _ in (1,) if os.path.isdir(loc) and os.listdir(loc) == [PC.LIST + '.new']]; ok(r == 0 and tree(m) == t3 and open(W.FILE).read() == f3, f'cut off at {at}, undo leaves something: {t} {os.listdir(loc) if os.path.isdir(loc) else ""}')
                    if done: break
        ok(cuts > 8, f'only cut off {cuts} times')
        # not confirmed, or its mod gone: nothing is made
        w = W.load(); w['Drift'][0]['confirmed'] = False; W.save(w); r, t = go('make'); ok(r == 1 and 'not confirmed yet' in t and not os.path.exists(loc), t); W.save(json.loads(file0)); c.pc(out=('Craftsmen Outfits - Disciple of Light', 'Fishers')); r, t = go('make'); ok(r == 1 and not os.path.exists(loc), t)
        c.mods.pop('Fishers'); shutil.rmtree(f'{m}/mods/Fishers'); c.pc()
    finally: PC.T.busy = BUSY; shutil.rmtree(f'{m}/profiles/{PC.T.PROFILE}', ignore_errors=True)
    return 'dyed for everyone and for her alone, switched on and taken back without a trace'


def frost_on_a_hem(c, d):
    "Rime from the hem up: uneven, dull, nowhere else, and only where the author lets people change it."
    fresh(d); c.pc(); m = c.m; loc = f'{m}/mods/{PC.LOCAL}'; T_ = 'textures\\sl\\'; ls = lambda a: 116 * np.cbrt(np.maximum((np.where(a / 255 > .04045, ((a / 255 + .055) / 1.055) ** 2.4, a / 255 / 12.92) @ [.2126, .7152, .0722]), 1e-4)) - 16
    skirt = P.fine([(0, -4, 3, 26), (0, -3, 60, 16, .8), (0, -2, 86, 10.5, .8), (0, -1, 98, 15, .8), (0, -1, 107, 7, .9), (0, -.8, 113, 4.3)], P.CLOTH); sleeve = lambda s: P.tube([(s * 13, -4, 103, 4.2), (s * 20, -3, 90, 3.8), (s * 27.2, 0, 76.4, 2.6)], P.CLOTH); pic = lambda n: [T_ + f'{n}.dds', T_ + f'{n}_n.dds', '', '', 'textures\\cubemaps\\shine.dds', T_ + f'{n}_m.dds']
    relief = np.full((256, 256, 4), (128, 128, 255, 200), np.uint8); mirror = np.full((64, 64, 4), 220, np.uint8); mirror[..., 3] = 255; whole = P.join(P._painted(skirt, pic('dress')), *(P._painted(sleeve(s), pic('arms')) for s in (1, -1))); shared = P._painted(P.join(skirt, sleeve(1), sleeve(-1)), pic('dress')); go = lambda *a: said(D.main, [*a, '--mo2', m, '--backup', f'{d}/backup']); out = []
    try:
        PC.T.busy = lambda mo: []
        for kind in ('BC1', 'BC3', 'BC7'):
            for how in ('whole', 'shared') if kind == 'BC1' else ('whole',):
                c.bring('Silverleaf Dress', 187554, {'Silverleaf.esp': P.tailor([(0x801, 'Silverleaf Dress', (32,), 'sl\\dress_1.nif', None)], flags=0x200), 'meshes/sl/dress_1.nif': whole if how == 'whole' else shared, **{f'textures/sl/{n}.dds': P.picture(P.cloth((96, 104, 112), 256, 4), kind) for n in ('dress', 'arms')}, **{f'textures/sl/{n}_n.dds': P.picture(relief, 'BC7' if kind == 'BC7' else 'BC3') for n in ('dress', 'arms')}, **{f'textures/sl/{n}_m.dds': P.picture(mirror) for n in ('dress', 'arms')}}, ['Silverleaf.esp']); c.pc(); p = c.pc()
                J = W.load(); J['Isveig'] = [dict(name='silver leaves', wish=True, confirmed=True, measured=True, faces=[0, 1, 2], nexus=187554, hem='frost', allowed=None, pieces=[dict(plugin='Silverleaf.esp', item='Silverleaf Dress', id='000801')])]; W.save(J); t0 = tree(m)
                for no, word in ((None, 'nobody has written down yet'), (False, 'allows no changed copies')): J['Isveig'][0]['allowed'] = no; W.save(J); r, t = go('make', 'Isveig'); ok(r == 1 and word in t and tree(m) == t0, f'{no}: {t}')
                J['Isveig'][0]['allowed'] = True; W.save(J); r, t = go('make', 'Isveig'); ours = {k for k in tree(loc) if k.endswith('.dds')} if os.path.isdir(loc) else set()
                if how == 'shared': ok(r == 1 and 'worn higher up as well' in t and not ours, f'the sleeves would be frosted too: {t}'); continue
                ok(r == 0 and ours == {f'textures/sl/dress{x}.dds' for x in ('', '_n', '_m')} and tree(m) == t0, f'{kind}: {t} {ours}'); a, b = (D.Dds(open(f, 'rb').read()).rgba() for f in (f'{m}/mods/Silverleaf Dress/textures/sl/dress.dds', f'{loc}/textures/sl/dress.dds'))
                V = np.concatenate([q['V'] for q in PC.shapes(whole)[:1]]); UV = PC.shapes(whole)[0]['UV']; z = np.interp((np.arange(256) + .5) / 256, UV[::20, 1], V[::20, 2]); A, B = ls(a[..., :3].astype(float)), ls(b[..., :3].astype(float)); up = B - A; hem = z < 5; ok(np.median(B[hem]) > 60 and np.median(up[hem]) > 12, f'{kind}: no frost at the hem, {np.median(B[hem]):.0f}'); ok(B.max() < 90, f'{kind}: it gleams, {B.max():.0f}')
                ok((a[z > 34] == b[z > 34]).all() if kind != 'BC7' else abs(a[z > 34].astype(int) - b[z > 34]).max() < 3, f'{kind}: frost above the hem'); edge = [z[np.nonzero(up[:, x] > 6)[0]].max() if (up[:, x] > 6).any() else 0 for x in range(0, 250, 5)]; ok(8 < np.median(edge) < 26 and np.std(edge) > 1.2, f'{kind}: it ends at {np.median(edge):.0f}, as straight as a ruler: {np.std(edge):.1f}'); out.append(f'{np.median(edge) - 3:.0f}')
                n0, n1 = (D.Dds(open(f, 'rb').read()).rgba() for f in (f'{m}/mods/Silverleaf Dress/textures/sl/dress_n.dds', f'{loc}/textures/sl/dress_n.dds')); ok(np.median(n1[hem][..., 3]) < 110 < 190 < np.median(n1[z > 34][..., 3]), f'{kind}: it still shines at the hem'); ok(abs(n1[..., :3].astype(int) - n0[..., :3]).max() < 6, f'{kind}: the relief itself has changed'); m1 = D.Dds(open(f'{loc}/textures/sl/dress_m.dds', 'rb').read()).rgba(); ok(m1[-3:, :, :3].mean() > 200 > 120 > m1[:2, :, :3].mean() or m1[:3, :, :3].mean() < 130, 'the mirror')
                w = W.load()['Isveig'][0]; ok(w['measured'] and w['confirmed'], 'frost, and it has to be measured again'); r, t = go('make', 'Isveig'); ok('nothing changed' in t, 'a second run changes something')
                # somebody else in the land wears it: then a copy of her own, its shine included
                c.bring('Handed out', 0, {'Handed out_DISTR.ini': 'Outfit = 0x801~Silverleaf.esp|Maven\n'}, []); c.pc(); r, t = go('make', 'Isveig'); ok(r == 0 and '-> for her' in t, t); PC.T._ls.clear(); h = PC.Pc(m); a_ = W.look_up(h, W.load()['Isveig'][0]['pieces'][0])[0]; X = h.fits(a_, W.race(h, 'EncWarlockIce04BretonF', None)); tx = [q['tex'] for q in h.repaint(PC.shapes(h.read(W.mesh(h, X[0]['hers']))), X[0])]; ok(tx[0][0].startswith('textures\\tallowmound_local') and tx[0][1].startswith('textures\\tallowmound_local') and tx[0][5].startswith('textures\\tallowmound_local') and tx[1][0] == T_ + 'arms.dds', tx); said(W.fix, h, True); ok(W.load()['Isveig'][0]['measured'], 'the same dress with frost on it counts as another'); r, t = go('undo'); ok(r == 0 and not os.path.exists(loc), t); c.mods.pop('Handed out'); shutil.rmtree(f'{m}/mods/Handed out')
    finally: PC.T.busy = BUSY; c.mods.pop('Silverleaf Dress', None); shutil.rmtree(f'{m}/mods/Silverleaf Dress', ignore_errors=True); c.mods.pop('Handed out', None); shutil.rmtree(f'{m}/mods/Handed out', ignore_errors=True); shutil.rmtree(loc, ignore_errors=True); fresh(d); c.pc()
    return f'frost up to {", ".join(out)} above the hem, dull, and only where it is allowed'


BODYSLIDE = """import html, json, os, re, shutil, sys, time
B = os.path.dirname(os.path.abspath(sys.argv[0])); a = sys.argv[1:]; how = json.load(open(B + '/how.json')); own = lambda w: w[2:].replace(chr(92), '/').rstrip('/'); read = lambda f: open(B + '/' + f, encoding='utf-8').read(); tag = lambda t, s: html.unescape(re.search('<' + t + '[^>]*>([^<]*)<', s)[1])
assert sorted(os.environ[k] for k in ('WINEPREFIX', 'WINEDLLOVERRIDES')) == how['env'], os.environ['WINEPREFIX']
assert a[::2][:3] == ['--groupbuild', '--targetdir', '--preset'] and a[5] == how['preset'] and a[6:] == ['--trimorphs'], a
c = read('config.xml'); assert tag('TargetGame', c) == '6' and tag('GameDataPath', c)[-1] == chr(92) and os.listdir(own(tag('GameDataPath', c))) == []
if how['how'] == 'hangs': time.sleep(120)
G = [html.unescape(m) for g in os.listdir(B + '/slidergroups') for n, t in re.findall('<Group name="(.*?)">(.*?)</Group>', read('slidergroups/' + g), re.S) if n == a[1] for m in re.findall('Member name="(.*?)"', t)]; assert G
for f in os.listdir(B + '/slidersets'):
    for n, t in re.findall('<SliderSet name="(.*?)">(.*?)</SliderSet>', read('slidersets/' + f), re.S):
        if html.unescape(n) not in G: continue
        src = B + '/shapedata/' + tag('DataFolder', t).lower() + '/' + tag('SourceFile', t).lower(); to = own(a[3]) + '/' + tag('OutputPath', t).replace(chr(92), '/') + '/' + tag('OutputFile', t); os.makedirs(os.path.dirname(to), exist_ok=True)
        for w in ('_0', '_1'): shutil.copy(src, to + w + '.nif')
        if how['how'] == 'breaks one' and 'boots' in to.lower(): open(to + '_1.nif', 'wb').write(b'half a file')
        open(to + '.tri', 'w').write('morphs')
open(own(a[3]) + '/something else.txt', 'w').write('x')
"""
def built_in_bodyslide(c, d):
    "A pretend BodySlide: the right project for each missing shape, on a copy, told of an empty game; what is whole goes into one folder of ours and nothing else changes; stopped when it hangs; taken back without a trace."
    c.pc(); m = c.m; nw = f'{m}/mods/Novice Witch'; loc = f'{m}/mods/{PC.SHAPES}'; bs = 'CalienteTools/BodySlide'; tools = f'{d}/with the tools'; keep = OW.TOOLS, dict(os.environ); parts = ('dress', 'boots', 'gloves', 'hat'); mine = f'{d}/wine for bodyslide'
    P.w(mine, f'#!/bin/bash\nif [ "$1" = wineboot ]; then touch "$WINEPREFIX/system.reg"; exit; fi\nexec {sys.executable} "$@" 2>> {d}/bodyslide.said\n'); os.chmod(mine, 0o755); PC.T.busy = lambda mo: []; OW.TOOLS = tools; os.environ.update(DISPLAY=':9', WINEPREFIX=f'{d}/his game'); env = sorted([tools + '/wine', 'mscoree,mshtml=;winemenubuilder.exe=d']); go = lambda *a: said(SH.main, [*a, '--mo2', m, '--backup', f'{d}/backup', '--wine', mine]); how = lambda h, preset='Her & hers': P.w(f'{m}/mods/BodySlide/{bs}/how.json', json.dumps(dict(how=h, preset=preset, env=env)))
    one = lambda name, folder, k, sub='nw': f'<SliderSet name="{name}"><DataFolder>{folder}</DataFolder><SourceFile>{k}.nif</SourceFile><OutputPath>meshes{chr(92)}{sub}</OutputPath><OutputFile GenWeights="true">{k}</OutputFile><Shape target="x" DataFolder="{folder};Body 3BA">x</Shape></SliderSet>'; sets = lambda *s: '<?xml version="1.0" encoding="UTF-8"?>\n<SliderSetInfo version="1">' + ''.join(s) + '</SliderSetInfo>'
    nifs = {k: open(f'{nw}/meshes/nw/{k}_1.nif', 'rb').read() for k in parts}; shutil.rmtree(f'{nw}/meshes'); [P.w(f'{nw}/{bs}/ShapeData/NW {b}/{k}.nif', x if b == '3BA' else b'another body') for b in ('3BA', 'UBE') for k, x in nifs.items()]; P.w(f'{nw}/{bs}/SliderSets/NW.osp', sets(*(one(f'Novice &amp; Witch 3BA - {k}', 'NW 3BA', k) for k in parts))); P.w(f'{nw}/{bs}/SliderSets/NW UBE.osp', sets(*(one(f'Novice Witch UBE - {k}', 'NW UBE', k) for k in parts)))
    c.bring('BodySlide', 0, {f'{bs}/BodySlide x64.exe': BODYSLIDE, f'{bs}/res/a.xrc': 'x', f'{bs}/Config.xml': '<Config><GameDataPath>C:/the real one/</GameDataPath></Config>', f'{bs}/BodySlide.xml': '<BodySlideConfig><SelectedPreset>Her &amp; hers</SelectedPreset></BodySlideConfig>', f'{bs}/SliderPresets/p.xml': '<SliderPresets><Preset name="Her &amp; hers" set="CBBE"></Preset><Preset name="Other" set="CBBE"></Preset></SliderPresets>', f'{bs}/ShapeData/Body 3BA/b.osd': 'x', f'{bs}/ShapeData/Something big/b.nif': 'x', 'meshes/actors/character/character assets/femalebody.tri': 'x'}, []); fresh(d)
    try:
        q = c.pc(); L, t, *_ = picked(q); ok('4 of 4 pieces have no shape' in t, 'nobody says why there is nothing to choose from'); how('works'); t0 = tree(m); r, t = go('plan'); ok('nothing chosen yet' in t and tree(m) == t0 and all(f'"Novice & Witch 3BA - {k}"' in t for k in ('dress', 'boots', 'gloves')) and 'cut for the body "Her & hers", the one' in t and 'Aslaug, novice witch' in t, t)
        with PC.T.alone(PC.T.MO2(m)): ok([go(w)[0] for w in ('make', 'on', 'undo')] == [2] * 3 and tree(m) == t0, 'while another tool of ours is at work')
        PC.T.busy = lambda mo: ['BodySlide']; ok([go(w)[0] for w in ('make', 'on', 'undo')] == [2] * 3 and tree(m) == t0, 'while something is open'); PC.T.busy = lambda mo: []; os.environ.pop('DISPLAY'); r, t = go('make'); ok(r == 2 and 'desktop' in t and tree(m) == t0, t); os.environ['DISPLAY'] = ':9'
        P.w(f'{loc}/his.txt', 'mine'); ok(go('make')[0] == 2 and os.listdir(loc) == ['his.txt'], 'somebody else\'s folder of that name'); shutil.rmtree(loc); t0 = tree(m)
        for h in ('hangs', 'dies'):   # a question in a window, or nothing at all
            how(h, 'Her & hers' if h == 'hangs' else 'x'); t1 = tree(m); r, t = go('make', '--minutes', '.02'); ok(r == 1 and 'nothing was put into Mod Organizer' in t and ('has been stopped' in t) == (h == 'hangs') and tree(m) == t1 and not os.path.exists(f'{tools}/bodyslide'), f'{h}: {t}')
        how('works'); t0 = tree(m); r, t = go('make', '--preset', 'Nobody'); ok(r == 1 and '"Other"' in t and tree(m) == t0, t); r, t = go('make'); said_ = open(f'{d}/bodyslide.said').read(); ok(r == 0, t + said_[-900:]); PC.T._ls.clear(); new = {k for k in tree(m, 'no such') if k not in t0 and k[-1] != '/'}; want = {f'mods/{PC.SHAPES}/{f}' for f in ['meta.ini', PC.SHAPELIST, *(f'meshes/nw/{k}{e}' for k in parts for e in ('_0.nif', '_1.nif', '.tri'))]}; ok(new == want and {k: v for k, v in tree(m, PC.SHAPES).items()} == t0, f'{new ^ want}'); ok(not os.path.exists(f'{d}/his game') and not os.path.exists(f'{tools}/bodyslide'), 'what it worked with is still there')
        ok(open(f'{loc}/meshes/nw/dress_1.nif', 'rb').read() == nifs['dress'], 'built for another body'); q = PC.Pc(m); L, t, (left, n), u = picked(q); ok(W.load()['Aslaug'][1]['pieces'][0]['item'] == 'Novice Witch Dress', 'nothing to choose from after all'); (left, n), t = said(W.fix, q, True); ok(all(W.load()[w][1]['confirmed'] for w in ('Aslaug', 'Tove')) and 'its shapes are not there' not in t, 'built, and fix does not see it'); b, t = said(K.outfits, said(K.Look, q)[0], 'Aslaug'); ok(b == 0 and 'novice witch, with the hat, face 0: WORN WITH A WARNING. only standing could be measured.' in t, t); two = tree(loc); r, t = go('make'); ok(r == 0 and {k: v for k, v in tree(loc).items()} == two, 'a second run changes something')
        # in the list of our own profile, and out again
        pr = f'{m}/profiles/{PC.T.PROFILE}'; shutil.copytree(c.pr, pr); json.dump({}, open(f'{pr}/{PC.T.MARK}', 'w')); b = open(f'{pr}/modlist.txt', 'rb').read() + b'+' + PC.T.MOD.encode() + b'\r\n'; open(f'{pr}/modlist.txt', 'wb').write(b); PC.T._ls.clear(); r, t = go('on'); L = open(f'{pr}/modlist.txt', 'rb').read(); ok(r == 0 and L == b.replace(b'+' + PC.T.MOD.encode(), b'+' + PC.SHAPES.encode() + b'\r\n+' + PC.T.MOD.encode()) and 'Nothing changed' in go('on')[1], L)
        for part in ('leave', 'by_list'):   # cut off half way: nobody is left in clothes without a shape, and it can be run again
            o_ = D if part == 'leave' else PC.T; real = getattr(o_, part); setattr(o_, part, lambda *a: (_ for _ in ()).throw(KeyboardInterrupt()))
            try: go('undo'); ok(False, 'not cut off')
            except KeyboardInterrupt: ok(not W.load()['Aslaug'][1]['confirmed'] and os.path.exists(f'{loc}/{PC.SHAPELIST}'), f'cut off before {part}: she is down for a dress without a shape, or nobody knows any more what was made')
            finally: setattr(o_, part, real)
        r, t = go('undo'); ok(r == 0 and open(f'{pr}/modlist.txt', 'rb').read() == b and not os.path.exists(loc) and not W.load()['Aslaug'][1]['confirmed'] and 'install it once more' in t, t); shutil.rmtree(pr); ok({k: v if isinstance(v, str) else v[0] for k, v in tree(m).items()} == {k: v if isinstance(v, str) else v[0] for k, v in t0.items()}, 'undo leaves something')
        _, t = said(W.fix, c.pc(), True); ok('its shapes are not there' in t and 'Shapes' in t, t[-900:]); r, t = go('plan'); ok('missing meshes/nw/boots, meshes/nw/dress, meshes/nw/gloves, meshes/nw/hat\n' in t, t)
        # one shape broken: that outfit stays out. Two projects for one shape: nobody guesses. No BodySlide: they keep their own
        how('breaks one'); r, t = go('make'); ok(r == 1 and 'not whole: meshes/nw/boots' in t and not os.path.exists(loc), t); how('works'); P.w(f'{nw}/{bs}/SliderSets/NW 2.osp', sets(one('Novice Witch 3BA, short', 'NW 3BA', 'dress'))); PC.T._ls.clear(); r, t = go('make'); ok(r == 1 and 'Say which with --use' in t and not os.path.exists(loc), t); r, t = go('make', *(x for k in ('dress',) for x in ('--use', 'Novice Witch 3BA, short'))); ok(r == 0, t); go('undo'); c.pc(out=('BodySlide',)); r, t = go('make'); ok(r == 1 and 'BodySlide is not in the mod list' in t and not os.path.exists(loc), t)
    finally:
        OW.TOOLS = keep[0]; os.environ.clear(); os.environ.update(keep[1]); PC.T.busy = BUSY; c.mods.pop('BodySlide', None); shutil.rmtree(f'{m}/mods/BodySlide', ignore_errors=True); shutil.rmtree(f'{nw}/{bs.split("/")[0]}', ignore_errors=True); [P.w(f'{nw}/meshes/nw/{k}_1.nif', x) for k, x in nifs.items()]; shutil.rmtree(f'{m}/profiles/{PC.T.PROFILE}', ignore_errors=True); c.pc()
    return 'shapes built by a pretend BodySlide, on a copy, and taken back without a trace'


def nothing_twice():
    "Two functions of one name in one file: the second takes the first one's place, and nobody is told."
    import ast, collections
    F_ = ['installer/tallowmound_setup.py', *(f'tools/{n}.py' for n in ('pc', 'wardrobe', 'look', 'dye', 'shapes', 'faces', 'reach', 'bodies', 'stitches', 'ware_heights', 'voice', 'ownwine'))]
    for f in F_: t = ast.parse(open(f, encoding='utf-8').read()); n = collections.Counter(x.name for x in t.body if isinstance(x, (ast.FunctionDef, ast.ClassDef))); ok(max(n.values()) == 1, f'{f}: {[k for k, v in n.items() if v > 1]} is there twice')
    return f'no function twice in {len(F_)} tools'
def only_what_it_touches(d):
    "./build.sh check touched: after an outfit, dye or face only what that touches, after a script everything, and nothing that was changed while the checks ran counts as checked."
    import touched as C
    t = f'{d}/touched'; put = lambda k, b: P.w(f'{t}/{k}', b); files_ = {'src/papyrus/TM_Home.psc': 'a', 'src/papyrus/TM_WardrobeList.psc': 'a', 'data/wardrobe.json': '{}\n', 'data/house.json': '{}', 'data/tableware.json': '{}', 'data/looks/Eira.json': '{}', 'data/tuning.json': '{}', 'tools/shell.py': 'a', 'tools/look.py': 'a', 'checks/safety.py': 'a', 'tools/layout.py': 'A = 1\nAMBIENT = (.2, .2, .3)  # dark\nSTEP = (1.25, .82)\nB = 2\n', 'tools/bootstrap.sh': 'a', 'installer/tallowmound_setup.py': 'a', 'build.sh': 'a'}
    [put(k, b.encode()) for k, b in files_.items()]; ok(C.what(t)[0] is None, 'nothing is known, and it does not check everything'); C.passed(t); ok(C.what(t)[:2] == ((), []), C.what(t)); n = 0
    for k, new, want in (('data/wardrobe.json', '{"a": 1}', C.CLOTHES), ('data/house.json', '{"a": 1}', C.HOUSE), ('data/tableware.json', '[]', ('files_', 'solid_', 'full_', 'annex_')), ('data/looks/Eira.json', '[]', ('looks_', 'faces_')), ('tools/layout.py', 'A = 1\nAMBIENT = (.3, .3, .4)  # dark\nSTEP = (1.25, .82)\nB = 2\n', ('files_', 'walk_')), ('installer/tallowmound_setup.py', 'b', ('pack_', 'tools_', 'safety_')), ('checks/safety.py', 'b', None),
                         ('src/papyrus/TM_WardrobeList.psc', 'b', ()), ('tools/look.py', 'b', ()), ('tools/bootstrap.sh', 'b', ()), ('build.sh', '# how to use it\na', ()), ('data/wardrobe.json', '{}\r\n', ()), ('src/papyrus/TM_Home.psc', 'b', None), ('src/papyrus/TM_New.psc', 'b', None), ('tools/shell.py', 'b', None), ('tools/layout.py', 'A = 3\nAMBIENT = (.2, .2, .3)  # dark\nSTEP = (1.25, .82)\nB = 2\n', None), ('data/tuning.json', '[]', None), ('build.sh', 'b', None)):
        put(k, new.encode()); G, diff, why = C.what(t); ok(G == want if not want else set(G or ()) == set(want), f'{k}: {G}, wanted {want}. {why}'); put(k, files_[k].encode()) if k in files_ else os.remove(f'{t}/{k}'); n += 1
    os.remove(f'{t}/src/papyrus/TM_Home.psc'); ok(C.what(t)[0] is None, 'a script is gone'); put('src/papyrus/TM_Home.psc', b'a'); began = C.now(t); put('src/papyrus/TM_Home.psc', b'c'); C.passed(t, began); ok(C.what(t)[0] is None, 'changed while the checks ran, and it counts as checked'); put('data/wardrobe.json', b'[]'); ok(C.what(t)[0] is None, 'an outfit and a script together')
    # and against what is really here
    r = C.reached(); ok(not r & C.NOT_IN_IT, f'the build uses these, and nobody looks whether they changed: {r & C.NOT_IN_IT}'); ok(all(os.path.exists(f'tools/{x}.py') for x in C.NOT_IN_IT) and all(os.path.exists(k.split(':')[0]) for k in C.TOUCHES) and len(C.DARK.findall(open('tools/layout.py', 'rb').read())) == 3, 'a name that is gone'); import run; ok(all(hasattr(run, g) for v in C.TOUCHES.values() for g in v), 'a check that is not there')
    lost = [f for f in C.now() if f.startswith('tools/') and f.count('/') == 1 and f.endswith('.py') and os.path.basename(f)[:-3] not in r and not re.search(r'texture|texts', f)]; ok(not lost, f'counted, and the build does not use them: {lost}'); return f'{n} changes, each with the checks it touches'
def the_steps():
    "PC-FINISH.md: numbers and names of the steps, every file, command, option and number it names, against what is really here."
    import glow
    t = open('PC-FINISH.md', encoding='utf-8').read(); body = t.split('# For the Claude Code session', 1)[1]; H = re.findall(r'^## (\d+)\. (.*)$', body, re.M); ok([int(n) for n, _ in H] == list(range(1, len(H) + 1)), f'steps out of order: {H}')
    names = re.search(r'^The steps: (.*?)\.$', body, re.M)[1].split(', '); ok([n.split(' ', 1)[0] for n in names] == [n for n, _ in H] and all(h.startswith(n.split(' ', 1)[1]) for n, (_, h) in zip(names, H)), f'the list of steps and the steps: {names}, {H}')
    short = {n.split(' ', 1)[1] for n in names}; [ok(any(w.startswith(k) for k in short), f'there is no step "{w}"') for w in re.findall(r'\bthe step ([A-Z]\w+(?: [a-z]+)*)', body)]; [ok(int(n) <= len(H), f'there is no step {n}') for n in re.findall(r'\bsteps? (\d+)', body)]
    gone = [f for f in set(re.findall(r'(?<![\w/-])(?:(?:tools|checks|installer|data|src)/[\w./-]*\w|[A-Z][A-Z-]+\.md)', body)) if not os.path.exists(f)]; ok(not gone and not os.path.exists('PCF-clothes.md'), f'named, and not there: {gone}'); n = 0
    for tool, rest in re.findall(r'(?:tools|installer|release)/(\w+\.py)([^\n`#|&;]*)', body):   # every command as it stands there
        code = open(('installer/' if 'setup' in tool else 'tools/') + tool, encoding='utf-8').read(); what = re.search(r"choices=\[([^\]]*)\]", code.split('def main')[-1]); w = re.match(r' +([a-z]+)\b', rest); ok(not (what and w) or f"'{w[1]}'" in what[1], f'{tool} knows no "{w and w[1]}"'); [ok(o == '--help' or f"'{o}'" in code, f'{tool} knows no {o}') for o in re.findall(r'(?<!\S)\[?(--[a-z0-9-]+)', rest)]; n += 1
    lo, hi = glow.FILL; now = json.load(open(W.HOUSE, encoding='utf-8')); ok(f'to {hi:.2f} at most' in body and f'to {lo:.2f} at least' in body and lo <= now['blue']['fill'][3] <= hi, 'the numbers for the blue one')
    ok(all('--write' in c for c in re.findall(r'wardrobe\.py own [^`\n]*', body)), 'a decision against an outfit that is only said, not written down')
    return f'{len(H)} steps in PC-FINISH.md, {n} commands and every file they name are there'


def everything():
    out = []; bad = []; d = tempfile.mkdtemp(prefix='tm_pc_'); m = p = None; files = W.FILE, W.HOUSE; c = []
    def closet(): c.append(P.Closet(f'{d}/work')) if not c else None; return c[0]
    try:
        for f in (lambda: our_own_plugin(d), lambda: names_not_numbers(d), lambda: it_fits(p), lambda: standing_walking_sitting(d), lambda: every_outfit_there_is(d), lambda: what_she_costs(p), lambda: nobody_undressed(p), lambda: her_skin(p), lambda: racemenu(m), lambda: cups_on_the_table(p), sewing,
                  lambda: nothing_chosen_yet(d), lambda: everybody_is_asked(closet(), d), lambda: it_loads_or_it_doesnt(closet(), d), lambda: called_something_else(closet(), d), lambda: she_keeps_her_own(closet(), d), lambda: the_nearest_colour(closet(), d), pictures_stay_what_they_are, lambda: dyed_and_taken_back(closet(), d), lambda: frost_on_a_hem(closet(), d), lambda: built_in_bodyslide(closet(), d), nothing_twice, lambda: only_what_it_touches(d), the_steps):
            try:
                r = f()
                if isinstance(r, tuple): m, p, r = r
                out.append(r)
            except Exception as e:
                import traceback; bad.append(str(e)[:600] if isinstance(e, AssertionError) else traceback.format_exc()[-900:])
    finally: shutil.rmtree(d, ignore_errors=True); W.FILE, W.HOUSE = files
    return bad, '; '.join(out)
if __name__ == '__main__':
    import time; t = time.time(); b, o = everything(); print(o); [print('FAIL', x) for x in b]; print(round(time.time() - t, 1), 's'); sys.exit(bool(b))
