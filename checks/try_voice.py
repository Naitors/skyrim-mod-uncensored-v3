"""Voices: with them, without them, with some of them, and with broken ones. No speech model is needed: a pretend one makes sounds of known length.
Usage: try_voice.py [old FOLDER]: also play the same lives with older scripts, to see that nothing is different without voices."""
import collections, contextlib, copy, glob, io, json, math, os, random, re, shutil, struct, subprocess, sys, tempfile
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools')]
import numpy as np
import voice as V, house, world as X, play, story, nights, wardrobe as W, annex_haunt as A
import safety
F = V.J(V.LINES); L = F['lines']; NUMBER = {l['number']: l for l in L}; TOPIC = {l['id']: l for l in L}


# ---------------------------------------------------------------- in the game
def lengths(seed, some=1.): r = random.Random(seed); return {l['number']: math.ceil((.8 + len(l['text']) / r.uniform(9, 17)) * 100) / 100 for l in L if r.random() < some}  # quicker and slower than the silence
@contextlib.contextmanager
def voices(secs, on=True, whispers=3, data=None):
    "Every world made in here has these voices. Gives the list of worlds."
    was, was_now, made = X.World.compile, X.NOW, []; drawers = [d.decode() for d in V.in_drawers(secs)] if secs else [''] * V.DRAWERS
    def compile(w):
        was(w); made.append(w); c = w.cls.get('tm_voicefiles')
        if c is None: return  # older scripts, that have never heard of it
        c.m_list = lambda s, d: drawers[d]; c.m_lines = lambda s: len(secs); c.m_whispers = lambda s: whispers if secs else 0
        if not on: reset = w.cls['tm_voice'].reset; w.cls['tm_voice'].reset = lambda s: (reset(s), setattr(s, 'p_on', False))
    X.World.compile = compile; X.NOW = data or was_now
    try: yield made
    finally: X.World.compile, X.NOW = was, was_now
def log(w): return [w.said, w.notes, w.menus, [h[:2] for h in w.heard], round(w.t, 2)]
def cut(w, secs):
    "Everything that would be cut off: she begins again before she has ended. And nobody keeps a voice that isn't hers."
    bad = []; till = {}; real = 0
    for t, topic, vox, who, as_ in w.files:
        l = TOPIC[topic]
        if vox == 'TM_VoxReal':
            real += 1; s = secs.get(l['number'])
            if s is None: bad.append(f'{topic}: the game is sent to a file that is not there'); continue
            if t < till.get(l['speaker'], -9) - 1e-6: bad.append(f'{topic}: begins {till[l["speaker"]] - t:.1f} s too early')
            till[l['speaker']] = t + s
            gone = [u for u, b, night, out in w.left if b is who and t + .05 < u < t + s - .3 and not night and out < t]  # sent away in the middle of a word. A raid is another matter: he rang for it himself. So is one who has walked out of the house since
            if gone: bad.append(f'{topic}: she vanishes {gone[0] - t:.1f} s into {s:.1f}')
        elif vox != l['speaker']: bad.append(f'{topic}: said with the voice {vox}')
        elif t < till.get(l['speaker'], -9) - 1e-6 and l['number'] in secs: bad.append(f'{topic}: silent on top of her own voice')
    for r in {r['id'] for r in w.d.recs.values() if r['t'] == 'Npc'}:
        o = w.o.get(r); v = o.__dict__.get('voice_') if o is not None else None
        if v is not None and v.name == 'TM_VoxReal': bad.append(f'{r} has kept the voice that is not hers')
    return bad, real

def lives(old=None):
    "Whole lives in the house, whole tales and raids: with no voices, with voices switched off, with all of them, with some of them, and with every line far longer than it should be."
    jobs = [('life', house.life, dict(seed=3)), ('life', house.life, dict(seed=8)), ('tale', story.one, dict(seed=5, ending=1)), *[(f'raid {w}', play.one, dict(seed=2, wave=w, skill=.8, style='sneaky')) for w in (1, 4)], *[(f'raid {w}', nights.one, dict(seed=2, wave=w, skill=.8)) for w in (14, 16)]]; bad = []; n = collections.Counter(); T = {}
    for name, f, k in jobs:
        A_ = {}; every = lengths(k['seed']); some = lengths(k['seed'], .5); long = {i: min(s * 2, 28.) for i, s in every.items()}
        cases = [('none', {}, True, None), ('off', every, False, None), ('all', every, True, None), ('some', some, True, None), ('long', long, True, None)] + ([('before', {}, True, old)] if old else [])
        for case, secs, on, data in cases:
            with voices(secs, on, data=data) as made: r = f(dict(k))
            w = made[-1]; A_[case] = log(w); T[name, case] = r
            if r.get('why') and case != 'none' and not name.startswith('raid'): bad.append(f'{name}, {case}: {str(r["why"])[:200]}')
            if w.errors: bad.append(f'{name}, {case}: {w.errors[0]}')
            if case == 'before': continue
            b, real = cut(w, secs); bad += [f'{name}, {case}: {x}' for x in b[:3]]; n[case] += real
            if case in ('none', 'off') and real: bad.append(f'{name}, {case}: a voice was heard')
        for case in ('off', 'before'):
            if case not in A_ or A_[case] == A_['none']: continue
            i = next(i for i in range(5) if A_[case][i] != A_['none'][i]); a, b = A_[case][i], A_['none'][i]; j = next((j for j, (p, q) in enumerate(zip(a, b)) if p != q), min(len(a), len(b))) if i < 4 else 0
            bad.append(f'{name}, {case}: not what happens without voices, first at {(a[j:j + 1], b[j:j + 1]) if i < 4 else (a, b)}')
        if name.startswith('raid'): bad += [f'{name}, {case}: never ends' for case in ('all', 'long') if T[name, case].get('stuck')]
    bad += [f'{case}: nobody ever spoke aloud' for case in ('all', 'some', 'long') if not n[case]]
    return bad, f'{len(jobs)} lives, tales and raids, five ways each; {n["all"]} lines aloud, {n["some"]} when half of them have a voice' + (', and the same as with the older scripts' if old and not bad else '')

def moments():
    "One at a time: her own mouth, the hidden one when she can't be seen, never on top of herself, his press waits, a load forgets, the switch."
    bad = []; no = lambda c, t: c or bad.append(t); secs = {n: 6. for n in NUMBER}; WHO = house.WHO
    with voices(secs):
        w, s = house.full(5); v = w.main.p_voice; press = lambda b: [a.fire('onactivate', s.p) for a in w.aliases if a.ref is b]; s.folk.p_chatnow = -1; s.folk.p_chatin = 1e9; [setattr(s.me(i), 'p_hailed', True) for i in range(len(WHO))]  # nobody else begins
        w.day = math.floor(w.day) + 21 / 24.; s.folk.m_shift(); s.run(3.)  # and nobody is still in bed
        for i in range(len(WHO)):
            k = s.me(i); b = s.body(i); s.at(b, 60); s.run(8.); n = len(w.files); own = b.m_getvoicetype(); got = k.m_say(0, 0); f = w.files[n:]
            no(got == 6., f'{WHO[i]}: {got} s and not 6'); no(len(f) == 1 and f[0][2] == 'TM_VoxReal' and f[0][3] is b, f'{WHO[i]} does not say it herself'); no(b.m_getvoicetype() is own, f'{WHO[i]} has lost her own voice')
            no(k.m_say(0, 0) > 0 and len(w.files) == n + 1, f'{WHO[i]} talks over herself'); no(w.notes and w.notes[-1][0] == round(w.t, 1), 'what was not said could not be read either')
            s.run(5.); no(v.m_speaking(k.p_mouth) > 0, 'over too early'); s.run(1.6); no(v.m_speaking(k.p_mouth) == 0, 'never over')
        k = s.me(0); b = s.body(0); s.at(b, 60); s.run(8.); seen = []; w.answer = lambda m: (seen.append(w.t), 0)[1]; k.m_say(0, 0); t = w.t; press(b); s.run(3.); no(not seen, 'his press cuts her off'); s.run(5.); no(seen and seen[0] - t >= 6., 'his press is forgotten')
        s.run(8.); s.at(b, 60); k.m_say(0, 0); seen.clear(); press(b); s.p.y += 900.; s.run(9.); no(not seen, 'she answers when he has gone')
        # what comes after a moment: when she has ended, once, and not lost if he loads in the middle. His press is, and she can be asked again
        s.at(b, 60); s.run(8.); box = k.p_afters[0]; done, k.p_done = k.p_done, 1; opened = lambda: sum(x[1] == box.name for x in w.menus); alias = next(a for a in w.aliases if 'tm_playeralias' in a.scripts)
        for load in (False, True):
            k.m_say(0, 0); n = opened(); no(v.m_after(k, 2), 'nobody waits for her last words'); press(b); s.run(3.); no(opened() == n, 'what comes after comes on top of her'); seen.clear()
            if load: alias.fire('onplayerloadgame'); s.run(.2); no(opened() == n + 1 and not k.v_talking, 'lost in a load'); no(len(seen) == 1, 'a box he did not ask for after a load')
            s.run(6.); no(opened() == n + 1, f'what comes after comes {opened() - n} times'); s.run(5.)
        n = len(w.menus); no(not v.m_after(k, 1), 'waits for nothing'); press(b); s.run(.5); no(len(w.menus) > n, 'and she can\'t be asked again'); k.p_done = done
        s.at(b, 60); s.run(8.); b.ai = False; n = len(w.files); no(k.m_say(0, 0) == 6. and w.files[n][3] is k.p_mouth.form and w.files[n][2] == 'TM_VoxReal', 'nobody speaks for her when she can\'t'); b.ai = True
        next(a for a in w.aliases if 'tm_playeralias' in a.scripts).fire('onplayerloadgame'); no(v.m_speaking() == 0, 'after a load everybody still waits'); s.run(1.)
        w.answer = s.answer; s.want['TM_BugMenu'] = 7; s.want['TM_MagicMenu'] = 4; s.H.m_bug(); s.run(.4); no(not v.p_on, 'the switch does nothing'); s.run(8.); n = len(w.files); no(k.m_say(0, 0) == 0. and w.files[n][2] == L_VOX(0), 'switched off, and she is heard'); s.H.m_bug(); s.run(.4); no(v.p_on, 'it does not go on again')
        no(not w.errors, str(w.errors[:1]))
    return bad, 'her own mouth, no line on top of another, his press waits its turn, a load forgets, a switch next to the others'
def L_VOX(i): return f'TM_Vox{house.WHO[i]}'

def far():
    "The words from far off: only from far off, only on the two eerier settings, and today's sounds without them."
    import castle as C
    bad = []; total = 0
    for secs, on, much in (({}, True, 2), (lengths(1), True, 2), (lengths(1), True, 1), (lengths(1), True, 0), (lengths(1), False, 2)):
        with voices(secs, on):
            w, s = house.full(31); p = s.p; h = w.o[A.QUEST].sc('tm_haunt'); h.m_setmuch(much); w.day = math.floor(w.day) + 23 / 24.; p.cell = w.barrow; p.x, p.y, p.z = C.HCX, 1500., 0.; s.run(4.); n = len(w.heard)
            for _ in range(300): h.m_hear()
            words = [x for x in w.heard[n:] if x[1] == 'TM_SM_farwords']; plain = [x for x in w.heard[n:] if x[1] == 'TM_SM_whispers']; total += len(words)
            if [x for x in words if math.dist((p.x, p.y, p.z), (x[2].x, x[2].y, x[2].z)) < 1450]: bad.append('words close to him')
            if words and plain: bad.append('both kinds at once')
            if bool(words) != (bool(secs) and on and much > 0): bad.append(f'{len(words)} with words: voices {bool(secs)}, switch {on}, setting {much}')
            if much == 0 and plain: bad.append('whispers on the gentle setting')
            if w.errors: bad.append(str(w.errors[0]))
    return bad, f'never nearer than twenty metres, never on the gentle setting; {total} heard in 1500 tries'


# ---------------------------------------------------------------- what is written down
def descriptions():
    "Everybody who speaks is described, is an adult, and sounds like nobody else. Every line is on the list, once, and the list is what the build says."
    bad = []; D = V.J(V.VOICES); info = V.J(V.ROOT + '/build/spec-info.json'); who = [*dict.fromkeys(x[1] for x in info['voiced'])]; bad += [f'{v} has lines and no description' for v in who if v not in D['voices']]
    first = [*dict.fromkeys((v, json.dumps(V.settings(q, k, e), sort_keys=True)) for v, q in D['voices'].items() for e in ('kokoro', 'xtts') for k in (1, 2, 3))]; bad += [f'{v} has not three to choose from' for v, x in first if x == 'null']
    for a, b in (("For MY nine. I'M sure, I am. It says DO NOT.", "For my nine. I'm sure, I am. It says do not."), ("I'll ask WHO'S there, I'd say", "I'll ask who's there, I'd say.")): V.spoken(a, D) == b or bad.append(f'capitals: {V.spoken(a, D)}')
    bad += [f'two of them have the same voice: {x}' for x, n in collections.Counter(x for _, x in first).items() if n > 1]
    for v, q in D['voices'].items():
        safety.old_enough(v, q, bad)
        if not all(isinstance(q.get(k), str) and q[k] for k in ('pitch', 'pace', 'accent', 'warmth', 'how')): bad.append(f'{v} is not described')
        if len(q['kokoro']) != 3 or q['chosen'] not in (1, 2, 3): bad.append(f'{v} has not three to choose from')
        bad += [f'{v}: a note with a word nobody knows: {n}' for n in [*q['notes'].values(), *q.get('lines', {}).values()] if n[1] not in D['pace'] or n[2] not in D['volume'] or not all(x in D['where'] for x in n[3:])]
        for k in q['kokoro']:
            P = k['mix'].split('+')
            if not safety.one_of_its_own(v, k, P, bad): continue
            if not .7 <= k['speed'] <= 1.12 or abs(k['pitch']) > 4.5: bad.append(f'{v}: {k} is a caricature')
    for a in ('pitch', 'accent', 'warmth', 'how'): bad += [f'{n} speakers have the same {a}: {x}' for x, n in collections.Counter(q[a] for q in D['voices'].values()).items() if n > 1]
    safety.too_young(D, bad)
    t = tempfile.mkdtemp(); S, N = V.export(out=t + '/a.json')
    if open(t + '/a.json').read() != open(V.LINES).read(): bad.append('data/voice-lines.json is not what the build says: run tools/voice.py export')
    if len(N) != len(info['voiced']): bad.append(f'{len(info["voiced"])} spoken lines and {len(N)} on the list')
    for l in N:
        if not (l['text'] and l['note']['mood'] and l['note']['pace'] in D['pace'] and l['note']['volume'] in D['volume']): bad.append(f'{l["id"]} has no note')
        if re.search(r'[()*]|\b[A-Z]{2,}\b', V.spoken(l['text'], D)): bad.append(f'{l["id"]}: the model would read out "{V.spoken(l["text"], D)[:60]}"')
    bad += [f'{v} has nothing to say good evening with' for v, s in S.items() if not s['greeting']]
    old = V.VOICES, V.NOTES; hand = V.J(V.NOTES)['notes'] if os.path.exists(V.NOTES) else {}; early = len(set(hand) - {l['text'] for l in N} - {f'{w}: {l["text"]}' for l in N for w in (l['speaker'], l['speaker'][6:], S[l['speaker']]['name'])})
    def through(**k):
        try: return V.export(out=t + '/b.json', **k)[1]
        except SystemExit: return None
    try:
        gone = copy.deepcopy(D); gone['voices'].pop(who[0]); V.dump(t + '/v.json', gone); V.VOICES = t + '/v.json'
        if through(): bad.append('a speaker without a description gets through')
        V.VOICES = old[0]; V.NOTES = t + '/n.json'; more = copy.deepcopy(info); more['voiced'][0] = [*more['voiced'][0], 'warned']; r = through(info=more)
        if not r or r[0]['kind'] != 'warned': bad.append('a line\'s own kind is not listened to')
        usual = r[0]['note']; V.dump(V.NOTES, dict(notes={r[0]['text']: dict(mood='glad', pace='quick', volume='loud')})); q = through()
        if not q or q[0]['note'] != dict(mood='glad', pace='quick', volume='loud') or q[1]['note'] != r[1]['note'] or usual == q[0]['note']: bad.append('a note written for one line is not used, or used for others')
        for i, l in enumerate(r[:2]): l['text'] == r[1 - i]['text'] and bad.append('these two should differ')
        me = r[0]; V.dump(V.NOTES, dict(notes={me['text']: dict(mood='a', pace='even', volume='even'), f'{S[me["speaker"]]["name"]}: {me["text"]}': dict(mood='b', pace='slow', volume='low', where='down a hall'), f'Somebody else: {me["text"]}': dict(mood='c', pace='even', volume='even')})); q = through()
        if not q or q[0]['note'] != dict(mood='b', pace='slow', volume='low', where='down a hall'): bad.append('a note for one speaker\'s own words does not come first')
        big = 'I said ONLY one of them.'; v = D['voices'][who[0]]
        if V.note(v, 'talk', big, D)['volume'] != 'loud' or V.note(v, 'talk', big, D, {big: dict(mood='a', pace='even', volume='quiet')})['volume'] != 'quiet': bad.append('one word in capitals is louder than what somebody wrote')
        for k, x in (('pace', 'galloping'), ('volume', 'bellowed'), ('mood', ''), ('where', 'on the moon'), ('tempo', 'slow')):
            V.dump(V.NOTES, dict(notes={r[0]['text']: dict(dict(mood='glad', pace='quick', volume='loud'), **{k: x})}))
            if through(): bad.append(f'"{x}" gets through as a {k}')
    finally: V.VOICES, V.NOTES = old; shutil.rmtree(t)
    ship = subprocess.run(['git', 'ls-files', '*.wav', '*.onnx', '*.bin', '*.pth', '*.lip', '*.fuz', '*.npy'], capture_output=True, text=True, cwd=V.ROOT).stdout.split()
    if ship: bad.append(f'in the project, and should not be: {ship[:3]}')
    return bad, f'{len(N)} lines, {len(S)} speakers, {len(D["voices"])} voices described, {len(first)} to choose from, no two alike; {sum(l["text"] in hand for l in N)} with a note written for them, and {early} notes for lines nobody says yet'

def pex(b):
    "A compiled script with every name written out, so that two can be compared whatever order their names are in."
    o = 4
    def u(f): nonlocal o; v = struct.unpack_from('>' + f, b, o)[0]; o += struct.calcsize('>' + f); return v
    def s(): nonlocal o; n = u('H'); v = b[o:o + n]; o += n; return v
    u('B'); u('B'); u('H'); u('Q'); s(); s(); s(); S = [s() for _ in range(u('H'))]; st = lambda: S[u('H')]
    if u('B'):  # which line of the source is which
        u('Q')
        for _ in range(u('H')): st(); st(); st(); u('B'); [u('H') for _ in range(u('H'))]
    out = [(st(), u('B')) for _ in range(u('H'))]
    def value(): t = u('B'); return (t, st() if t in (1, 2) else u('i') if t == 3 else u('f') if t == 4 else u('B') if t == 5 else 0)
    def function():
        h = (st(), st(), u('I'), u('B'), [(st(), st()) for _ in range(u('H'))], [(st(), st()) for _ in range(u('H'))]); c = []
        for _ in range(u('H')):
            op = u('B'); c.append((op, [value() for _ in range(W.ARGS[op])]))
            if op in (23, 24, 25): n = value(); c.append(('with', [value() for _ in range(n[1])]))
        return h, c
    for _ in range(u('H')):
        out += [st(), u('I'), st(), st(), u('I'), st()]; assert (u('H'), u('H')) == (0, 0)
        for _ in range(u('H')): out.append(st()); out += [(st(), *function()) for _ in range(u('H'))]
    assert o == len(b); return out
def compiled():
    "The table for the game is what the compiler would have made of the same words, and it holds as many lines as there can be."
    bad = []; t = tempfile.mkdtemp(); want = {n: round(1.5 + i % 70 * .13, 2) for i, n in enumerate(NUMBER)}; src = open(V.ROOT + '/src/papyrus/TM_VoiceFiles.psc').read(); d = [x.decode() for x in V.in_drawers(want)]
    try: V.in_drawers({4000 + 2 * i: 9. for i in range(1000)})
    except V.T.Stop: bad.append('there is no room for a thousand lines')
    a, b = src.split('string Function List', 1); n = iter((len(want), 3)); a = re.sub(r'Return 0', lambda m: f'Return {next(n)}', a)
    for x in d: b = b.replace('Return ""\n', f'Return "{x}"\n', 1)
    r = t + '/src/papyrus'; os.makedirs(r + '/stubs'); open(r + '/TM_VoiceFiles.psc', 'w').write(a + 'string Function List' + b); os.makedirs(t + '/tools'); [shutil.copy(f'{V.ROOT}/tools/{f}', t + '/tools') for f in ('compile.sh', 'cleanpex.py')]; os.makedirs(t + '/build'); os.symlink(os.path.realpath(V.ROOT + '/build/imports'), t + '/build/imports')
    p = subprocess.run(['bash', t + '/tools/compile.sh'], capture_output=True, text=True); plain = V.ROOT + '/build/scripts/TM_VoiceFiles.pex'
    if p.returncode or not os.path.exists(t + '/build/scripts/TM_VoiceFiles.pex'): bad.append('it does not compile: ' + p.stdout[-300:] + p.stderr[-300:])
    else:
        x, y = V.table(plain, want, 3), open(t + '/build/scripts/TM_VoiceFiles.pex', 'rb').read()
        if pex(x) != pex(y): bad.append('the table is not what the compiler would write')
        open(t + '/x.pex', 'wb').write(x)
        if V.read_table(t + '/x.pex') != (want, 3) or V.read_table(plain) != ({}, 0): bad.append('it does not read back')
    for junk in (b'x' * 50, open(V.ROOT + '/build/scripts/TM_Voice.pex', 'rb').read()):
        open(t + '/j.pex', 'wb').write(junk)
        try: V.table(t + '/j.pex', want, 3); bad.append('it writes into any file at all')
        except V.T.Stop: pass
    shutil.rmtree(t); return bad, f'{len(want)} lines in {V.DRAWERS} drawers, the longest {max(map(len, d))} letters'


# ---------------------------------------------------------------- on the PC, with a pretend model
MODEL = '''import json, sys
import numpy as np
q = json.load(open(sys.argv[2] + '/how.json')); print(json.dumps(dict(ready=True)), flush=True)
for l in sys.stdin:
    j = json.loads(l); t = j['text']; open(sys.argv[2] + '/asked', 'a').write(json.dumps(j) + chr(10)); how = next((v for k, v in q.items() if t.startswith(k)), ''); tried = open(sys.argv[2] + '/asked').read().count('"text": ' + json.dumps(t) + ',')
    if how == 'error': print(json.dumps(dict(out=j['out'], error='no')), flush=True); continue
    if how == 'dies': sys.exit(1)
    s = .5 + len(t) / 14 / j['voice'].get('speed', 1.); s = .1 if how == 'short' or (how == 'once short' and tried < 2) else 90. if how == 'endless' else s; n = int(s * 24000); x = np.sin(np.arange(n) * .05) * (.55 + .45 * np.sin(np.arange(n) / 900.))
    if how == 'silent': x = x * 0
    np.save(j['out'], x.astype(np.float32)); print(json.dumps(dict(out=j['out'], rate=24000)), flush=True)
'''
PRETEND = {'TTS/__init__.py': '', 'TTS/api.py': """import json, os, numpy as np
import said; said.log(start='xtts')
class TTS:
    def __init__(s, model_path, config_path): s.speakers = json.load(open(config_path)); s.synthesizer = s; s.output_sample_rate = 24000
    def tts(s, text, speaker, language, speed, split_sentences): said.log(by='xtts', text=text, voice=speaker); return said.tone(text, speed)
""", 'kokoro_onnx.py': """import json, said; said.log(start='kokoro')
class Kokoro:
    def __init__(s, m, v): s.v = json.load(open(v))
    def get_voices(s): return s.v
    def get_voice_style(s, n): return __import__('numpy').float32(s.v.index(n))
    def create(s, text, voice, speed, lang): said.log(by='kokoro', text=text, voice=float(voice)); return said.tone(text, speed), 24000
""", 'said.py': """import json, os, numpy as np
def log(**k): open(os.path.dirname(__file__) + '/../two.said', 'a').write(json.dumps(k) + chr(10))
def tone(t, speed): n = int((.5 + len(t) / 14 / speed) * 24000); return (np.sin(np.arange(n) * .05) * (.55 + .45 * np.sin(np.arange(n) / 900.))).astype(np.float32)
"""}
def two(t, run, put, N, who, hers, D, out, no):
    "The more expressive model on the PC, with Kokoro beside it, alone, and there but broken. Through the real tools/voice_engine.py, with pretend packages."
    read = lambda l: V.spoken(l['text'], D); log = lambda: [json.loads(l) for l in open(t + '/two.said')] if os.path.exists(t + '/two.said') else []; since = lambda n: log()[n:]; tools = t + '/two'; was = os.environ.get('TM_TOOLS'); os.environ['TM_TOOLS'] = tools
    for kind, files in (('x', ('TTS/__init__.py', 'TTS/api.py', 'said.py')), ('k', ('kokoro_onnx.py', 'said.py'))): [put(f'{t}/{kind}mods/{f}', PRETEND[f]) for f in files]; py = f'{tools}/voices/bin/python' if kind == 'k' else f'{t}/xpython'; put(py, f'#!/bin/bash\nPYTHONPATH={t}/{kind}mods exec {sys.executable} "$@"\n'); os.chmod(py, 0o755)
    own = sorted({p.split(':')[0] for m in [k['mix'] for q in D['voices'].values() for k in q['kokoro']] + D['whispers']['mix'] for p in m.split('+')}); put(tools + '/voices/voices-v1.0.bin', json.dumps(own)); put(tools + '/voices/kokoro-v1.0.onnx', 'x'); x = t + '/xmodel'; put(x + '/speakers_xtts.pth', 'x'); conf = json.dumps(sorted({n for q in D['voices'].values() for n in q['xtts']})); put(x + '/config.json', conf); two_ = ['--python', t + '/xpython', '--models', x]
    fresh = lambda: (shutil.rmtree(out, ignore_errors=True), [os.remove(f) for f in glob.glob(V.KEEP + '/*') if os.path.isfile(f)]); fresh(); V.dump(V.VOICES, D); tab = lambda: V.read_table(out + '/Scripts/TM_VoiceFiles.pex'); far = [l for l in range(3)]
    try:
        # to listen to: three each, from both, and neither is started more than once
        c, o = run('tools', *two_); no('Speaks: xtts' in o and 'words from far off: kokoro' in o, 'tools does not name both: ' + o); page = t + '/home/Tallowmound-voices'; n = len(log()); c, o = run('try', *two_); q = since(n); h = open(page + '/listen.html').read() if os.path.exists(page + '/listen.html') else ''; no(c == 0 and f'{3 * len(hers)} voices' in o and h.count('<audio') == 3 * len(hers) and h.count(' checked') == len(hers), 'try with two models: ' + o); no([l['start'] for l in q if 'start' in l] == ['xtts', 'kokoro'], f'started: {[l for l in q if "start" in l]}'); no({l['by'] for l in q if 'by' in l} == {'xtts', 'kokoro'}, 'only one of them speaks')
        # his pick is the voice he heard. Everything is made, and the words from far off too
        c, o = run('choose', 'Read PC-FINISH.md, the step Voices, and use these voices: 1b 2c 3a'); p = [V.J(V.VOICES)['voices'][v].get('picked') for v in who[:4]]; no(p == [V.settings(D['voices'][who[0]], 2, 'xtts'), V.settings(D['voices'][who[1]], 3, 'xtts'), V.settings(D['voices'][who[2]], 1, 'xtts'), None] and p[1]['engine'] == 'kokoro', f'he picked one voice, and another is written down: {p}')
        n = len(log()); c, o = run('make', *two_); q = since(n); no(c == 0 and f'{len(N)} of {len(N)} lines have a voice' in o and tab()[1] == 3, 'make with two models: ' + o); said = {(l['by'], l['text']) for l in q if 'by' in l}; no(all(('kokoro' if v == who[1] else 'xtts', read(l)) in said for v in who for l in hers[v] if l in N), 'the wrong model says it')
        n = len(log()); c, o = run('make', *two_); no(c == 0 and '0 made' in o and not [l for l in since(n) if 'by' in l], 'made twice: ' + o)
        # Kokoro first from now on: whoever has a voice of Kokoro's keeps the very same
        c, o = run('make', '--engine', 'kokoro'); r = [l for l in hers[who[1]] if l in N]; no(c == 0 and f'{len({(l["speaker"], read(l)) for l in N}) - len({read(l) for l in r})} made' in o, 'another model asked first, and a picked voice changes: ' + o)
        # the expressive one is there and does not start: Kokoro does it all, unless nothing else was wanted
        os.remove(x + '/config.json'); fresh(); c, o = run('make', *two_); no(c == 0 and 'Kokoro says everything instead' in o and tab()[1] == 3, 'one that does not start: ' + o); c, o = run('try', *two_); no(c == 0 and f'{3 * len(hers)} voices' in o, 'try, with one that does not start: ' + o); no(run('make', *two_, '--engine', 'xtts')[0] == 2, 'he asked for that one and gets another')
        # no Kokoro at all: fewer to choose from, no words in the whispers, everything else as always. And one that is there and broken is the same
        for broken in (True, False):
            put(x + '/config.json', conf); fresh(); put(f'{t}/kmods/kokoro_onnx.py', 'raise ImportError("no")') if broken else shutil.rmtree(tools); c, o = run('try', *two_); no(c == 0 and os.path.exists(page + '/listen.html') and '<audio' in open(page + '/listen.html').read(), 'try without Kokoro: ' + o)
            V.dump(V.VOICES, D); c, o = run('make', *two_); no(c == 0 and f'{len(N)} of {len(N)} lines have a voice' in o and tab()[1] == 0 and run('check')[0] == 0, f'make without Kokoro ({"broken" if broken else "not there"}): ' + o)
    finally: os.environ.pop('TM_TOOLS'); was and os.environ.update(TM_TOOLS=was); shutil.rmtree(t + '/home/Tallowmound-voices', ignore_errors=True); shutil.rmtree(out, ignore_errors=True); fresh(); V.dump(V.VOICES, D)
def pc():
    "The whole of tools/voice.py, against a small pretend Mod Organizer."
    bad = []; no = lambda c, t: c or bad.append(t); t = tempfile.mkdtemp(); keep = (V.KEEP, V.VOICES, V.LINES, V.HOME, V.engine, V.look, V.T.busy, V.OW.TOOLS); V.T.busy = lambda mo: []; V.OW.TOOLS = t + '/with the tools'; m = t + '/MO'; N = []
    def put(p, x): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(x if isinstance(x, bytes) else x.encode())
    def run(*a):
        o = io.StringIO(); V.T._ls.clear()
        with contextlib.redirect_stdout(o): c = V.main([*a, '--mo2', m])
        return c, o.getvalue()
    asked = lambda: [json.loads(l) for l in open(t + '/model/asked')] if os.path.exists(t + '/model/asked') else []
    def tree(): return {os.path.relpath(os.path.join(d, f), m): open(os.path.join(d, f), 'rb').read() for d, _, fs in os.walk(m) for f in fs if f'mods/{V.MOD}' not in d}
    def words(): json.dump(G, open(V.LINES, 'w'))
    def empty(): [os.remove(f) for f in [*glob.glob(t + '/keep/*'), f'{m}/mods/{V.MOD}/{V.LAID}'] if os.path.isfile(f)]
    def how(**k): put(t + '/model/how.json', json.dumps(k.get('q', {})))
    try:
        V.KEEP, V.VOICES, V.LINES, V.HOME = t + '/keep', t + '/voices.json', t + '/lines.json', t + '/home'; shutil.copy(keep[1], V.VOICES); G = copy.deepcopy(F); N = G['lines'] = [l for v in G['speakers'] for l in [q for q in G['lines'] if q['speaker'] == v and '...' not in q['text']][:4]]; hers = {v: [l for l in N if l['speaker'] == v] for v in G['speakers']}; who = list(hers)
        for v, s in G['speakers'].items(): s['lines'] = len(hers[v])
        words(); D = V.J(V.VOICES); read = lambda l: V.spoken(l['text'], D); put(t + '/model.py', MODEL); how(); V.engine = lambda a, f=None: ('kokoro', sys.executable, t + '/model', t + '/model.py'); V.look = lambda a: {}; V.T._ls.clear()
        put(m + '/ModOrganizer.ini', f'[General]\r\ngameName=Skyrim VR\r\nselected_profile=@ByteArray(Other)\r\ngamePath=@ByteArray(Z:{m}/Game)\r\n'); put(m + '/Game/Data/Skyrim.esm', 'x'); put(m + '/overwrite/a', 'x'); put(f'{m}/mods/Other mod/a.txt', 'x')
        for p in ('Other', V.T.PROFILE): put(f'{m}/profiles/{p}/modlist.txt', '# list\r\n+Something\r\n' + f'+{V.T.MOD}\r\n' * (p != 'Other') + '-Off\r\n+Other mod\r\n')
        c, o = run('make'); no(c == 2 and 'not installed' in o, 'it goes to work without the mod: ' + o)
        put(f'{m}/mods/{V.T.MOD}/Scripts/TM_VoiceFiles.pex', open(V.ROOT + '/build/scripts/TM_VoiceFiles.pex', 'rb').read()); [put(f'{m}/mods/{V.T.MOD}/sound/voice/tallowmound.esp/{l["speaker"].lower()}/{l["file"]}.wav', 'x') for l in N]
        was = tree(); out = f'{m}/mods/{V.MOD}'; d = V.dest(out); mine = f'profiles/{V.T.PROFILE}/modlist.txt'; tab = lambda: V.read_table(out + '/Scripts/TM_VoiceFiles.pex'); p = lambda l: f'{d}/{l["file"]}.wav'; laid = lambda: {f: open(f'{d}/{f}', 'rb').read() for f in os.listdir(d)}
        c, o = run('count'); no(c == 0 and o.count(': 0 of') == len(hers), 'before anything is made: ' + o)
        # all of it
        c, o = run('make'); no(c == 0 and f'{len(N)} of {len(N)} lines have a voice' in o and 'Mouths stay still' in o, 'make: ' + o); now = tree(); no({k for k in now if now[k] != was.get(k)} == {mine} and set(now) == set(was), 'something else was changed: ' + str([k for k in now if now[k] != was.get(k)]))
        no(now[mine].decode() == was[mine].decode().replace(f'+{V.T.MOD}', f'+{V.MOD}\r\n+{V.T.MOD}'), 'its line is not right above ours'); no(glob.glob(t + '/home/Tallowmound-backup/lists/*'), 'no copy of the list'); T0, w = tab(); no(w == 3 and set(T0) == {l['number'] for l in N}, 'the table is not complete')
        no(set(os.listdir(d)) == {l['file'] + '.wav' for l in N}, 'the files are not called what the game asks for')
        for l in N:  # nothing cut off, nothing longer than the game thinks, a breath of quiet at the end
            x = V.wav(p(l)); s = len(x) / V.SR; no(0 <= T0[l['number']] - s < .011, f'{l["id"]}: {s} s, and the game thinks {T0[l["number"]]}'); on = np.flatnonzero(np.abs(x) > .004); e = V.job(D, l, V.settings(D['voices'][l['speaker']], D['voices'][l['speaker']]['chosen'], 'kokoro')); want = (.5 + len(read(l)) / 14 / e['voice']['speed']) * 2 ** (-e['voice']['pitch'] / 12)
            no(len(x) - on[-1] > .3 * V.SR and on[0] < .2 * V.SR, f'{l["id"]} has no quiet at its end, or too much before it'); no(abs((on[-1] - on[0]) / V.SR - want) < .2, f'{l["id"]}: {(on[-1] - on[0]) / V.SR:.2f} s of sound out of {want:.2f}'); no(np.abs(x).max() < .9, f'{l["id"]} is too loud')
        n = len(asked()); c, o = run('make'); no(c == 0 and '0 made' in o and len(asked()) == n, 'it makes everything twice: ' + o); c, o = run('check'); no(c == 0 and 'Nothing is wrong' in o, 'check: ' + o); c, o = run('count'); no(f'{len(N)} of {len(N)} spoken lines' in o and 'far off' in o, 'count: ' + o); no(tree() == now, 'looking changes something')
        said = ''.join(run(v)[1] for v in ('make', 'check', 'count')); names = [q for s in G['speakers'].values() for q in s['name'].split() if len(q) > 3 and q not in ('Brother', 'Sister', 'Mother')]; no(not any(q in said for q in names) and not any(l['id'] in said for l in N), 'names or lines in what he reads')
        # the setup script has taken the table out, because the mod was updated
        x = open(out + '/Scripts/TM_VoiceFiles.pex', 'rb').read(); V.T._ls.clear(); no(V.T.voices_too(V.T.MO2(m)) and not os.path.exists(out + '/Scripts/TM_VoiceFiles.pex') and tab() == ({}, 0), 'an update leaves old voices over new words'); n = len(asked()); c, o = run('make'); no(c == 0 and '0 made' in o and len(asked()) == n and open(out + '/Scripts/TM_VoiceFiles.pex', 'rb').read() == x and tree() == now, 'and "make" does not wake them: ' + o)
        # build/ was thrown away, and with it the store. One speaker anew takes nobody else's voice away, and costs only hers; a line that says something else by now is silent rather than wrong
        shutil.rmtree(t + '/keep'); before = laid(); n = len(asked()); c, o = run('make', '--who', '4', '--all'); no(c == 0 and laid() == before and tab()[0] == T0 and {j['text'] for j in asked()[n:]} <= {read(l) for l in hers[who[3]]} | set(sum(([q[:1].upper() + q[1:] + '.' for q in w] for w in D['whispers']['say']), [])), f'one speaker anew without the store: {len(tab()[0])} of {len(T0)} left, {o}'); shutil.rmtree(t + '/keep'); n = len(asked()); run('make', '--line', N[7]['id']); no(tab()[0] == T0, 'one line anew without the store')
        x = N[20]['text']; N[20]['text'] = 'Something else altogether, tonight.'; words(); shutil.rmtree(t + '/keep'); c, o = run('make', '--who', '4'); no(N[20] not in hers[who[3]] and set(T0) - set(tab()[0]) == {N[20]['number']}, 'old words under new ones'); N[20]['text'] = x; words(); c, o = run('make'); no(c == 0 and tab()[0] == T0, 'and afterward')
        # a missing file, a broken one, one cut in half, one that ends too early
        a1, b1, c1, d1 = N[0], N[5], N[9], N[13]; os.remove(p(a1)); put(p(b1), b'RIFF' + os.urandom(3000)); b = open(p(c1), 'rb').read(); put(p(c1), b[:len(b) // 2]); x = V.wav(p(d1)); V.put(p(d1), x[:int(len(x) * .6)])
        c, o = run('check'); no(c == 1 and '4 things are wrong' in o, 'broken files go unnoticed: ' + o); n = len(asked()); c, o = run('make'); no(c == 0 and len(asked()) == n, 'made again although it was only laid wrong'); c, o = run('check'); no(c == 0, 'not put right: ' + o)
        k = V.job(D, N[3], V.settings(D['voices'][N[3]['speaker']], D['voices'][N[3]['speaker']]['chosen'], 'kokoro'))['mark']; put(f'{t}/keep/{k}.wav', 'x'); n = len(asked()); c, o = run('make'); no(c == 0 and len(asked()) == n and run('check')[0] == 0, 'a broken file in the store is used, or the whole one next door is not'); put(f'{t}/keep/{k}.wav', 'x'); put(p(N[3]), 'x'); c, o = run('make'); no(c == 0 and len(asked()) - n == 1 and run('check')[0] == 0, 'broken in both places, and not made again')
        # other words, one speaker, one line, another voice
        N[2]['text'] += ' And another thing.'; words(); n = len(asked()); c, o = run('make'); no('1 made' in o and len(asked()) == n + 1, 'a changed line: ' + o); no(tab()[0][N[2]['number']] > T0[N[2]['number']], 'and the game still thinks it is as long as before')
        n = len(asked()); c, o = run('make', '--who', '4', '--all'); no(c == 0 and {j['text'] for j in asked()[n:]} == {read(l) for l in hers[who[3]]}, f'one speaker: {len(asked()) - n} made'); n = len(asked()); c, o = run('make', '--line', N[7]['id']); no(c == 0 and [j['text'] for j in asked()[n:]] == [read(N[7])], 'one line: ' + o); no(run('make', '--line', 'TMSayNobody')[0] == 2, 'a line that isn\'t there')
        before = laid(); c, o = run('choose', '2', '3'); no(c == 0 and V.J(V.VOICES)['voices'][who[1]]['chosen'] == 3, 'choose: ' + o); n = len(asked()); run('make'); after = laid(); no({f for f in after if after[f] != before[f]} == {l['file'] + '.wav' for l in hers[who[1]]} and len(asked()) - n == len(hers[who[1]]), 'another voice for one of them changes others, or not her')
        c, o = run('choose', 'Use', 'these', 'voices:', '1b', '2a', '4c'); q = V.J(V.VOICES)['voices']; no([q[x]['chosen'] for x in who[:4]] == [2, 1, 1, 3], 'choosing several'); run('make'); no(run('check')[0] == 0, 'after choosing')
        # rests, and from somewhere else
        l = N[6]; keep_ = copy.deepcopy(l); l['text'] = '...One word more. ...Is there... anybody? ...No.'; l['note'] = dict(l['note'], pace='even', volume='even'); words(); n = len(asked()); c, o = run('make'); x = V.wav(p(l)); j = V.job(D, l, V.settings(V.J(V.VOICES)['voices'][l['speaker']], V.J(V.VOICES)['voices'][l['speaker']]['chosen'], 'kokoro')); on = np.abs(x) > .004; at = np.flatnonzero(on); gaps = [g / V.SR for g in np.diff(at) if g > .3 * V.SR]
        no(c == 0 and [q['text'] for q in asked()[n:]] == ['One word more.', 'Is there…', 'anybody?', 'No.'], f'a line with rests: {[q["text"] for q in asked()[n:]]}'); no(at[0] / V.SR > .5 and len(gaps) == 3 and all(.5 <= g < .8 for g in gaps), f'its rests: {at[0] / V.SR:.2f} before it, {gaps} in it'); no(run('check')[0] == 0, 'a line with rests is not as long as the game thinks')
        near = x; l['note']['where'] = 'behind ice'; words(); c, o = run('make'); x = V.wav(p(l)); no('1 made' in o and run('check')[0] == 0 and not np.array_equal(x[:len(near)], near[:len(x)]), 'from somewhere else sounds like from here: ' + o); l.clear(); l.update(keep_); words(); run('make')
        for w, q in D['where'].items():
            x = np.sin(np.arange(V.SR) * .12) * .5 + np.sin(np.arange(V.SR) * .9) * .5; y = V.finish(x, V.SR, {}, 0., 0., q); f = lambda z, a, b: (np.abs(np.fft.rfft(z, 1 << 18))[int(a / V.SR * (1 << 18)):int(b / V.SR * (1 << 18))] ** 2).sum(); no(f(y, 5500, 7500) / f(y, 700, 1000) < .5 * f(x, 5500, 7500) / f(x, 700, 1000) and not V.wrong(y, 'a' * 12), f'{w}: {V.wrong(y, "a" * 12)}')
            y = V.finish(V.level(x * 0 + .2 + .1 * np.sin(np.arange(V.SR) * .12), V.SR), V.SR, {}, 0.); no(abs(y[len(y) // 4:len(y) // 2].mean()) < .002, 'a voice that stands off the middle line stays there')
        # a model that isn't up to it
        six = [l for l in N if l['speaker'] in (who[5], who[0])]; z = {read(l): x for l, x in zip([l for l in six if [read(q) for q in N].count(read(l)) == 1], ('error', 'silent', 'endless', 'short', 'once short'))}; how(q=z); empty(); c, o = run('make'); no(len(z) == 5 and c == 1 and o.count('stays silent') == 4 and V.state(out, N)[1] == len(N) - 4, f'four that can\'t be made: {V.state(out, N)[1]} of {len(N)}, {o}'); no(run('check')[0] == 0, 'what could not be made is reported as broken')
        how(q={read(N[1]): 'dies'}); empty(); c, o = run('make'); no(c == 1 and V.state(out, N)[1] == len(N) - 1, 'a model that falls over takes others with it: ' + o); how(); no(run('make')[0] == 0 and V.state(out, N)[1] == len(N), 'and afterward')
        # a line nobody says any more, and one the installed mod has never heard of
        lost = N.pop(); words(); run('make'); no(not os.path.exists(p(lost)) and lost['number'] not in tab()[0], 'a line nobody says any more is still there')
        N.append(dict(lost, file=lost['file'] + 'x', id=lost['id'] + 'x', number=lost['number'] + 20000)); words(); c, o = run('make'); no(c == 2 and 'another build' in o, 'the installed mod is another build, and nobody says so'); N.pop(); words()
        # his own choice in the list is his, and nothing is written while the game or Mod Organizer is open
        q = f'{m}/{mine}'; put(q, open(q, 'rb').read().replace(f'+{V.MOD}'.encode(), f'-{V.MOD}'.encode())); a = open(q, 'rb').read(); c, o = run('make'); no(c == 0 and open(q, 'rb').read() == a and 'unticked' in o, 'it ticks what he has unticked')
        busy = V.T.busy; V.T.busy = lambda mo: ['Mod Organizer']; a = tree(), laid(); c, o = run('make'); no(c == 2 and (tree(), laid()) == a, 'it works while Mod Organizer is open'); V.T.busy = busy
        c, o = run('remove'); no(c == 0 and not os.path.exists(out) and tree() == was, 'not everything goes: ' + str([k for k in tree() if tree()[k] != was.get(k)])); put(out + '/his.txt', 'x'); no(run('make')[0] == 2 and run('remove')[0] == 2 and os.listdir(out) == ['his.txt'], 'a folder that isn\'t ours'); shutil.rmtree(out)
        # listening
        n = len(asked()); c, o = run('try', '--to', t + '/listen'); no(c == 0 and len(os.listdir(t + '/listen')) == 3 * len(hers) + 2, 'try: ' + o); no({j['text'] for j in asked()[n:]} <= {V.spoken(s['greeting'], D) for s in G['speakers'].values()}, 'more than a good evening'); h = open(t + '/listen/listen.html').read() + o; no(not any(q in h for q in names) and not any(v in h for v in who) and '1b' in h, 'the page gives something away'); no(tree() == was, 'trying changes the mod list')
        V.engine, V.look = keep[4:6]; two(t, run, put, N, who, hers, D, out, no); V.engine = lambda a, f=None: ('kokoro', sys.executable, t + '/model', t + '/model.py'); V.look = lambda a: {}
        for x in (['make', '--reference', 'a.wav'], ['make', '--clone'], ['try', 'her.mp3'], ['make', '--speaker-wav=x']): no(run(*x)[0] == 2, f'{x} is not refused')
        # the lip program: used when it is there, on copies; the voice is there without it
        lip = t + '/tools/FaceFXWrapper.exe'; put(lip, 'import sys\na = sys.argv[1:]\nassert a[:3] == ["Skyrim", "USEnglish", "FonixData.cdf"]\nopen(a[4], "wb").write(open(a[3], "rb").read()[:200])\n'); put(t + '/tools/FonixData.cdf', 'x'); put(t + '/wine', f'#!/bin/bash\necho "$1|$WINEPREFIX|$WINEDLLOVERRIDES|$DISPLAY|$WINEARCH" >> {t}/wine.said\nif [ "$1" = wineboot ]; then [ -e {t}/no.wine ] || touch "$WINEPREFIX/system.reg"; exit; fi\nexec python3 "$@"\n'); his = {k: os.environ.get(k) for k in ('WINEPREFIX', 'DISPLAY', 'WINEARCH')}; os.environ.update(WINEPREFIX=t + '/his game', DISPLAY=':9', WINEARCH='win32'); os.chmod(t + '/wine', 0o755); V.look = lambda a: dict(lips=[lip, t + '/tools/FonixData.cdf']); tools = lambda: {f: open(f, 'rb').read() for f in glob.glob(t + '/tools/*')}; a = tools(); nt = os.name; c, o = run('make', '--wine', t + '/wine'); no(c == 0 and f'{len(N)} of them with moving lips' in o and sum(f.endswith('.lip') for f in os.listdir(d)) == len(N), 'lips: ' + o); no(tools() == a, 'the lip program\'s folder was changed'); q = open(t + '/wine.said').read().splitlines(); no(q[0].startswith('wineboot|') and sum(l.startswith('wineboot') for l in q) == 1 and {l.split('|', 1)[1] for l in q} == {f'{t}/with the tools/wine|mscoree,mshtml=;winemenubuilder.exe=d||'} and not os.path.exists(t + '/his game'), f'it runs in his own Wine: {q[:3]}')
        put(lip, 'import sys; sys.exit(1)'); [os.remove(f) for f in glob.glob(t + '/keep/*.lip')]; c, o = run('make', '--wine', t + '/wine'); no(c == 0 and 'makes nothing' in o and V.state(out, N)[1:] == (len(N), 0), 'a lip program that does nothing: ' + o); shutil.rmtree(t + '/with the tools'); put(t + '/no.wine', ''); c, o = run('make', '--wine', t + '/wine'); no(c == 0 and 'Wine does not start' in o, 'a Wine that doesn\'t work: ' + o); [os.environ.pop(k) if v is None else os.environ.update({k: v}) for k, v in his.items()]; no(run('check')[0] == 0, 'at the end')
    except Exception: import traceback; bad.append(traceback.format_exc()[-1500:])
    finally: V.KEEP, V.VOICES, V.LINES, V.HOME, V.engine, V.look, V.T.busy, V.OW.TOOLS = keep; V.T._ls.clear(); shutil.rmtree(t, ignore_errors=True)
    return bad, f'{len(N)} pretend lines: made, kept, changed, lost, broken, cut short, chosen anew, taken away; every one as long as the game is told'


def older(folder):
    "The same records with scripts from before: what those don't know is left out."
    d = X.Data(copy.deepcopy(X.SPEC), folder, X._ids)
    def go(o):
        if isinstance(o, dict):
            if 'Properties' in o and str(o.get('Name', '')).lower() in d.scr: k = d.scr[o['Name'].lower()].props; o['Properties'] = [p for p in o['Properties'] if p['Name'].lower() in k]
            for v in o.values(): go(v)
        elif isinstance(o, list): [go(v) for v in o]
    go(d.spec); return d
def report(old=None):
    out = []
    for name, f in (('VOICE: who sounds how, and every line on the list', descriptions), ('VOICE: the table the game reads', compiled), ('VOICE: made on his PC, with a pretend model', pc), ('VOICE: one at a time', moments), ('VOICE: words from far off', far), ('VOICE: with, without and half', lambda: lives(old))):
        try: b, t = f()
        except Exception: import traceback; b, t = [traceback.format_exc()[-900:]], ''
        out.append((name, b, t))
    return out
if __name__ == '__main__':
    old = older(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == 'old' else None
    for n, b, t in report(old): print('ok ' if not b else 'BAD', n, '|', t); [print('    ', x) for x in b[:12]]
