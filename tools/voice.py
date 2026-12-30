"""Voices for everybody, made on this PC. Without them nothing is missing: every line can be read, over silence, as it always could.

    voice.py tools                      what there is to speak with on this PC, and what of it may be used. Only looks at names
    voice.py try                        three voices for each speaker, saying only an ordinary greeting, and a page to listen to them on
    voice.py choose "1a 2c 7b"          or: choose 7 2. Which of the three. The first is what they have until somebody says otherwise
    voice.py make                       every line that has no file yet, or whose words or voice have changed. Can be stopped and started again
    voice.py make --who 7               one speaker. --line ID one line, anew. --all everything, anew
    voice.py check                      is every file there, whole, and as long as the game was told? Changes nothing
    voice.py count                      how many lines have a voice, and how many move their lips
    voice.py remove                     take it all away again
    voice.py export                     (the build does this) data/voice-lines.json: every spoken line, who says it, and how

Options: --mo2 FOLDER   --engine kokoro|xtts   --python THE PYTHON WITH THE MODEL   --models FOLDER   --out FOLDER (instead of Mod Organizer's)   --names (SPOILERS: names instead of numbers)

What it writes: "Tallowmound voices", a mod of its own next to ours, and one line for it in the profile Tallowmound. Our own mod, the game and every other mod stay as they are.
Take that one folder away, or untick it, and all is silent again. Models and voices never go into this project and never into a package.
It only ever uses the voices a model brings along. It takes no recordings, and it copies nobody."""
import argparse, collections, contextlib, datetime, fractions, functools, glob, hashlib, html, json, math, os, re, shutil, struct, subprocess, sys, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [ROOT + '/tools', ROOT + '/installer']
import tallowmound_setup as T, ownwine as OW
MOD, SR, PLUGIN, REAL = T.VOICES, 44100, 'tallowmound.esp', 'tm_voxreal'; MAKING = 1  # raise MAKING when finish() changes, and everything is made again
VOICES, LINES, NOTES = (f'{ROOT}/data/{n}.json' for n in ('voices', 'voice-lines', 'voice-notes')); HOME = os.path.expanduser('~'); KEEP = os.environ.get('TM_VOICES') or ROOT + '/build/pc/voices'
J = lambda p: json.load(open(p, encoding='utf-8')); say = T.say
def dump(p, d): t = p + '.new'; f = open(t, 'w', encoding='utf-8'); json.dump(d, f, indent=1, ensure_ascii=False); f.write('\n'); f.close(); os.replace(t, p)
def dest(out): return os.path.join(out, 'Sound', 'Voice', PLUGIN, REAL)


# ---------------------------------------------------------------- every spoken line (in the build)
def kinds():
    "What kind of line each one is, by who says it and the how-manieth of hers it is."
    import texts, house_texts as H, house_spec as HS
    out = {}
    for i, n in enumerate(HS.WHO):  # however many of them there are
        if i not in H.VOICES or i not in H.AT: continue
        a = H.AT[i]; k = [next(H.KINDS[j] for j in range(len(H.KINDS)) if a[j] <= x < a[j + 1]) for x in range(len(H.VOICES[i]))]
        out[f'TM_Vox{n}'] = k + ['chat'] * sum(w == i for w, _ in H.CHAT) + ['table'] * sum(w == i for w, _ in H.TABLE)
    return out
def kind(vox, k, own):
    if vox in own: return own[vox][k] if k < len(own[vox]) else 'talk'  # what else she says is written down in a file of its own
    if vox.startswith('TM_VoxSrv'): return 'first' if k == 0 else 'after' if k == 4 else 'refer'
    return {'TM_VoxRavenna': 'raid', 'TM_VoxVero': 'orders', 'TM_VoxAldous': 'blessing', 'TM_VoxHildrun': 'visit', 'TM_VoxHrodgir': 'old'}.get(vox, 'talk')
def note(v, k, text, D, by_hand={}, who=()):
    """How to say it: mood, pace, volume, and from where if not from right here. What somebody has written for these very words ("Eira: the words" if two people say them, or just the words); else her own word
    for this line, or for this kind of line; else what is usual for her. What is written by hand counts as it stands: capitals are one word she leans on, and don't make her shout."""
    n = next((by_hand[q] for q in (*(f'{w}: {text}' for w in who), text) if q in by_hand), None)
    if n is not None:
        if n.get('pace') not in D['pace'] or n.get('volume') not in D['volume'] or not n.get('mood') or n.get('where') not in (None, *D['where']) or set(n) - {'mood', 'pace', 'volume', 'where'}:
            raise SystemExit(f'data/voice-notes.json: a mood, a pace out of {list(D["pace"])}, a volume out of {list(D["volume"])} and, if you like, a where out of {list(D["where"])}, please, and not {n} for "{text[:50]}"')
        return {q: n[q] for q in ('mood', 'pace', 'volume', 'where') if q in n}
    n = next((q for s, q in v.get('lines', {}).items() if text.startswith(s)), None) or v['notes'].get(k)
    if not n and k in ('noticed', 'rep', 'event', 'lead', 'table'): n = v['notes'].get('toast' if k == 'table' else 'touch' if k == 'lead' else 'talk')
    m, p, l, *w = n or next(iter(v['notes'].values()))
    if re.search(r"\b[A-Z']{4,}\b", text) and l != 'loud': l = 'loud'
    assert p in D['pace'] and l in D['volume'] and all(q in D['where'] for q in w), (text, p, l, w); return dict(mood=m, pace=p, volume=l, **(dict(where=w[0]) if w else {}))
def usual(vox):
    import house_texts as H, house_spec as HS
    return H.PEOPLE[HS.WHO.index(vox[6:])]['greet'][1] if vox[6:] in HS.WHO else None  # anybody else has one of her own in voices.json
def export(spec=None, info=None, fk=None, out=LINES):
    R = (spec or J(ROOT + '/build/spec.json'))['records']; info = info or J(ROOT + '/build/spec-info.json'); fk = fk or J(ROOT + '/data/formids.json'); D = J(VOICES); own = kinds(); L = []; n = collections.Counter(); by_hand = J(NOTES)['notes'] if os.path.exists(NOTES) else {}
    text = {r['id']: r['f']['Responses'][0]['Text'] for r in R if r['t'] == 'DialogResponses'}; name = {r['f']['Voice']: r['f']['Name'] for r in R if r['t'] == 'TalkingActivator' and r['f'].get('Voice')}
    for i, vox, topic, secs, *more in info['voiced']:  # whoever writes a line may add what kind it is: (record, voice, topic, seconds, 'talk')
        if vox not in D['voices']: raise SystemExit(f'{vox} speaks and has no voice in data/voices.json')
        k = more[0] if more else kind(vox, n[vox], own); n[vox] += 1
        L.append(dict(id=topic, file=f'tmvoiceqst_{topic.lower()}_{fk[i]:08x}_1', number=fk[topic] & 0xFFFFFF, speaker=vox, kind=k, text=text[i], note=note(D['voices'][vox], k, text[i], D, by_hand, (vox, vox[6:], name.get(vox, vox[6:])))))
    assert len({l['file'] for l in L}) == len({l['number'] for l in L}) == len(L)
    S = {v: dict(name=name.get(v, v[6:]), lines=n[v], greeting=D['voices'][v]['greeting'] or usual(v), voice='; '.join([f'about {D["voices"][v]["age"]} years old', *(f'{k}: {D["voices"][v][k]}' for k in ('pitch', 'pace', 'accent', 'warmth')), D['voices'][v]['how']])) for v in D['voices'] if n[v]}
    dump(out, {'_': 'SPOILERS. Written by the build (tools/voice.py export): every line anybody says aloud. "file" is what the game asks for. Change words in the texts and voices in data/voices.json, never here.', 'speakers': S, 'lines': L}); return S, L


# ---------------------------------------------------------------- sound
def wav(p):
    "A finished file as numbers, or None if it isn't one the game can play."
    try:
        with wave.open(p, 'rb') as f:
            if (f.getnchannels(), f.getsampwidth(), f.getframerate(), f.getcomptype()) != (1, 2, SR, 'NONE'): return None
            n = f.getnframes(); b = f.readframes(n)
        if len(b) != 2 * n or not n: return None
        return np.frombuffer(b, '<i2').astype(np.float32) / 32768
    except (OSError, EOFError, wave.Error, struct.error): return None
def put(p, x, rate=SR):
    t = p + '.new'
    with wave.open(t, 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate); f.writeframes((np.clip(x, -1, 1) * 32767).round().astype('<i2').tobytes())
    os.replace(t, p)
def loud(x, sr=SR, w=.02):
    "How loud it is, in dB, every fiftieth of a second."
    n = int(w * sr); k = len(x) // n; return 10 * np.log10((x[:k * n].reshape(k, n) ** 2).mean(1) + 1e-10) if k else np.array([-100.])
def ends(x, sr=SR):
    "Where the first word begins and the last one is over, or None if nobody says anything."
    d = loud(x, sr); on = np.flatnonzero(d > max(d.max() - 42, -62)); n = int(.02 * sr)
    return None if d.max() < -55 or not len(on) else (max(0, on[0] * n - int(.05 * sr)), min(len(x), (on[-1] + 1) * n + int(.14 * sr)))
def soft(x, sr=SR): x = x.copy(); k = min(int(.012 * sr), len(x)); x[:k] *= np.linspace(0, 1, k); k = min(int(.06 * sr), len(x)); x[-k:] *= np.linspace(1, 0, k); return x
def away(x, w):
    "As if from somewhere else: through ice, down a hall, through a wall. Only what a wall does to a voice; every word can still be made out."
    from scipy.signal import butter, sosfilt
    import audio
    for f, how in ((w.get('from'), 'high'), (w.get('to'), 'low')):
        if f: x = sosfilt(butter(2, f, how, fs=SR, output='sos'), x)
    return audio.room(x, w['echo'], w.get('to', 2600), w['much'], 7) if w.get('echo') else x
def level(x, sr):
    "Some voices of some models stand a little off the middle line. That can't be heard until there is silence next to it, and then it is a thump."
    from scipy.signal import butter, sosfiltfilt
    x = np.nan_to_num(np.asarray(x, np.float64).ravel()); return sosfiltfilt(butter(2, 45, 'high', fs=sr, output='sos'), x) if len(x) > sr // 20 else x
def finish(x, rate, voice, volume, lead=0., where=None):
    "What the model said, as the game wants it: in her pitch, without the empty ends, as loud as everybody else, and with a breath of quiet after the last word. lead: a rest before the first one."
    from scipy.signal import resample_poly
    x = np.asarray(x, np.float64).ravel(); q = fractions.Fraction(SR / (rate * 2 ** (voice.get('pitch', 0.) / 12))).limit_denominator(400); x = resample_poly(x, q.numerator, q.denominator)
    e = ends(x)
    if not e: return np.zeros(0)
    x = soft(x[e[0]:e[1]])
    if where: x = away(x, where); e = ends(x); x = soft(x[e[0]:e[1]])
    d = loud(x); s = 10 * np.log10((10 ** (d[d > d.max() - 25] / 10)).mean()); x = x * 10 ** ((-21. + volume - s) / 20); m = np.abs(x).max(); x = x * (.84 / m) if m > .84 else x
    return np.concatenate([np.zeros(int((.03 + lead) * SR)), x, np.zeros(int(.4 * SR))])
def wrong(x, text):
    "Why this can't be the line, or nothing. Cut off, empty, or so long or short that something went wrong in the model."
    if x is None: return 'not a sound file the game can play'
    s = len(x) / SR; n = len(re.sub(r'\W', '', text)); d = loud(x)
    if d.max() < -45: return 'silent'
    if d[-int(.25 / .02):].max() > -58: return 'cut off at the end'
    if s < .6 + n / 32 or s > 4. + n / 4.: return f'{s:.1f} s for {n} letters'
def spoken(text, D):
    "What the model is given to read: no stage directions, no capitals, names as they are said."
    t = re.sub(r'\([^)]*\)|\*', ' ', text); t = re.sub(r"(?<![\w'])[A-Z][A-Z']*[A-Z](?!\w)", lambda m: re.sub(r"^i(?=')", 'I', m[0].lower()), t)  # one letter alone, "I", stays
    for a, b in sorted(D['say'].items(), key=lambda q: -len(q[0])): t = re.sub(rf"\b{re.escape(a)}\b", b, t)
    t = re.sub(r'\s+', ' ', t.replace('“', '"').replace('”', '"').replace('’', "'")).replace('...', '…').strip(' "'); t = t[:1].upper() + t[1:]; return t if re.search(r'[.!?…]$', t) else t + '.'
def pieces(t):
    "(is there a rest before the first word?, [what is said between the rests]). Dots in a line are a real rest there, and not a word that trails off."
    P = [p.strip() for p in t.split('…')]; first = P[0] == '' and len(P) > 1; P = [p for p in P if re.search(r'\w', p)]; return first, [p if re.search(r'[.!?,;:]$', p) else p + '…' for p in P]


# ---------------------------------------------------------------- who sounds how
def settings(v, k, engine, have=('kokoro', 'xtts')):
    "Voice 1, 2 or 3 of somebody, or None if there are not so many. With a more expressive model there, that one's voices come first and Kokoro's fill up the three."
    x = [dict(engine='xtts', own=n, speed=1., pitch=0.) for n in v['xtts'] if engine == 'xtts'] + [dict(engine='kokoro', mix=q['mix'], speed=q['speed'], pitch=q['pitch'], lang=q['lang']) for q in v['kokoro']]
    x = [q for q in x if q['engine'] in have][:3]; return x[k - 1] if k <= len(x) else None
def hers(v, engine, have=('kokoro', 'xtts')):
    "The voice she has: the very one he picked, whichever model is asked first today. If the model it came from is gone, the one that stands in its place."
    p = v.get('picked'); return p if p and p['engine'] in have else settings(v, v['chosen'], engine, have) or settings(v, 1, engine, have)
def job(D, line, voice):
    "One line as the model gets it, how loud it is to be, and the mark by which it is known again: other words or another voice, another mark."
    n = line['note']; v = dict(voice, speed=round(voice['speed'] * D['pace'][n['pace']] * 2 ** (-voice['pitch'] / 12), 4)); t = spoken(line['text'], D); vol = D['volume'][n['volume']]; first, P = pieces(t); more = {}
    if first or len(P) > 1: more['rest'] = D['rest']
    if n.get('where'): more['where'] = D['where'][n['where']]
    return dict(text=t, voice=v, volume=vol, lead=D['rest'] if first else 0., pieces=P, **more, mark=hashlib.sha256(json.dumps([MAKING, t, v, vol, *([more] if more else [])], sort_keys=True).encode()).hexdigest()[:24])


# ---------------------------------------------------------------- what is on this PC
NAMES = {'kokoro*.onnx': 'kokoro', 'voices-v1*.bin': 'kokoro', 'kokoro-v1*.pth': 'kokoro', 'speakers_xtts.pth': 'xtts', 'facefxwrapper.exe': 'lips', 'fonixdata.cdf': 'lips', 'lipgenerator.exe': 'lips', 'piper.exe': 'piper', 'piper': 'piper', 'xvasynth.exe': 'xvasynth', 'mantella.exe': 'mantella', 'xtts_api_server': 'xtts server', 'latent_speaker_folder': 'xtts server'}
WHY = {'piper': 'not used: the voices that come with it for this game are copies of the game\'s actors', 'xvasynth': 'not used: its voices are copies of the game\'s actors', 'mantella': 'only looked at. Nothing in it is changed, and none of its settings are read', 'xtts server': 'not used: it speaks with recordings of other people'}
def places(a):
    tool = os.environ.get('TM_TOOLS') or HOME + '/.local/share/tallowmound-tools'; out = [(d, 6) for d in (a.models, tool + '/voices', HOME + '/.cache/huggingface/hub', HOME + '/.local/share/tts') if d]
    try:
        mo = T.MO2(T.find_mo2(a.mo2)); out += [(p, 7) for n, p in T.ls(mo.mods).items() if re.search(r'mantella|piper|xvasynth|xtts|kokoro|\btts\b|speech|lip ?(sync|gen)|facefx|creation kit', n)]
        out += [(os.path.join(mo.game, 'Tools', 'LipGen'), 3), (os.path.join(mo.data or mo.game, 'Sound', 'Voice', 'Processing'), 1), (os.path.join(mo.root, 'tools'), 4)]
    except T.Stop as e: a.no_mo = str(e)
    return [(d, n) for d, n in out if os.path.isdir(d)]
def look(a):
    import fnmatch
    found = {}
    for top, deep in places(a):
        for d, dirs, fs in os.walk(top):
            if d[len(top):].count(os.sep) >= deep: dirs[:] = []
            for f in [*fs, *dirs]:
                for n, k in NAMES.items():
                    if fnmatch.fnmatch(f.lower(), n): found.setdefault(k, []).append(os.path.join(d, f))
    return found
def has(py, module): return bool(py) and subprocess.run([py, '-c', f'import importlib.util as u, sys; sys.exit(u.find_spec("{module}") is None)'], capture_output=True).returncode == 0
def engine(a, found=None):
    "(which model, the Python that has it, its folder). Kokoro, or the more expressive one if the PC has it."
    f = look(a) if found is None else found; tool = os.environ.get('TM_TOOLS') or HOME + '/.local/share/tallowmound-tools'; pys = [p for p in dict.fromkeys([a.python, tool + '/voices/bin/python', tool + '/voices/Scripts/python.exe', sys.executable]) if p and os.path.exists(p)]
    if a.engine != 'kokoro' and f.get('xtts'):
        for p in pys:
            if has(p, 'TTS'): return 'xtts', p, os.path.dirname(f['xtts'][0])
    if a.engine != 'xtts':
        m = [p for p in f.get('kokoro', []) if p.lower().endswith('.onnx')]
        for p in pys:
            if m and has(p, 'kokoro_onnx'): return 'kokoro', p, os.path.dirname(m[0])
            if has(p, 'kokoro') and any(q.lower().endswith('.pth') for q in f.get('kokoro', [])): return 'kokoro', p, os.path.dirname(next(q for q in f['kokoro'] if q.lower().endswith('.pth')))
    raise T.Stop('There is no speech model on this PC that this can use. PC-FINISH.md, "Voices", says how to get Kokoro. Until then every line is there to read.')
def engines(a, found=None):
    "The one that is asked first, and all there are: beside the more expressive one Kokoro, each with its own Python and folder. Some voices to choose from and the words from far off are always Kokoro's."
    e = engine(a, found); E = {e[0]: e}
    if e[0] != 'kokoro':
        try: E['kokoro'] = engine(argparse.Namespace(**{**vars(a), 'engine': 'kokoro'}), found)
        except T.Stop: pass
    return e[0], E
class Speaker:
    """The models, each in its own Python, one at a time. If one falls over it is started once more, and only the line it fell over is left out. If one of two doesn't start at all, the other goes on alone."""
    def __init__(s, engs): s.engs = dict(engs); s.p = None; s.name = None
    def first(s, name, asked):
        "Does the more expressive one start? Better to know before anything is made with it. -> the one that is asked first from now on"
        if name == 'kokoro': return name
        try: s.start(name); return name
        except T.Stop as e:
            if asked == name or 'kokoro' not in s.engs: raise
            say(f'  {name}: {e} Kokoro says everything instead.'); del s.engs[name]; return 'kokoro'
    def start(s, name):
        s.stop(); eng = s.engs[name]; s.name = name; s.p = subprocess.Popen([eng[1], *(eng[3:] or [ROOT + '/tools/voice_engine.py']), name, eng[2]], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding='utf-8'); r = s.read()
        if not r.get('ready'): s.stop(); raise T.Stop(f'The speech model does not start: {r.get("error")}')
    def read(s):
        l = s.p.stdout.readline()
        if l.strip(): return json.loads(l)
        s.stop(); return dict(error='it stopped by itself')
    def stop(s):
        if not s.p: return
        p, s.p = s.p, None
        for f in (p.stdin.close, p.terminate, p.wait, p.stdout.close):
            try: f()
            except OSError: pass
    def __call__(s, j):
        "(samples, rate) or a reason. A line with rests in it is said piece by piece, with nothing in between."
        P = j.get('pieces') or [j['text']]
        if len(P) == 1: return s.one(j, P[0])
        out = []
        for p in P:
            x, r = s.one(j, p)
            if x is None: return x, r
            e = ends(x, r)
            if not e: return None, 'it said nothing where a word should be'
            out += [np.zeros(int(j['rest'] * 2 ** (j['voice'].get('pitch', 0.) / 12) * r)), soft(x[e[0]:e[1]], r)]  # her pitch is set afterwards, and shortens or lengthens everything
        return np.concatenate(out[1:]), r
    def one(s, j, text):
        name = j['voice']['engine']
        if name not in s.engs: return None, f'{name} is not on this PC, or does not start'
        if s.p is None or s.name != name:
            try: s.start(name)
            except T.Stop as e:
                if len(s.engs) == 1: raise
                del s.engs[name]; return None, str(e)
        t = os.path.join(KEEP, 'now.npy'); s.p.stdin.write(json.dumps(dict(out=t, text=text, voice=j['voice'])) + '\n')
        try: s.p.stdin.flush(); r = s.read()
        except OSError: s.stop(); r = dict(error='it stopped by itself')
        if r.get('error'): return None, r['error']
        x = np.load(t, allow_pickle=False); os.remove(t); return level(x, r['rate']), r['rate']


# ---------------------------------------------------------------- lips
class Lips:
    """The .lip file next to a voice is what moves a mouth. Only the programs that make them can, and they belong to others: if they are on this PC (Mantella brings one, the Creation Kit another) they are
    run here, on copies, in a Wine folder of our own (tools/ownwine.py), and nothing of theirs goes anywhere else. If they aren't, or don't work, the voice is there all the same and the mouth stays still."""
    def __init__(s, a, found):
        f = {os.path.basename(p).lower(): p for p in found.get('lips', [])}; s.how = s.why = None; s.dir = os.path.join(KEEP, 'lips'); s.pre = [] if os.name == 'nt' else [OW.find(a.wine) or '']
        if s.pre == ['']: s.why = 'this PC has no Wine to run the lip program with'; return
        if 'lipgenerator.exe' in f: s.how = 'ck'; src = [f['lipgenerator.exe']] + glob.glob(glob.escape(os.path.dirname(f['lipgenerator.exe'])) + '/*')
        elif 'facefxwrapper.exe' in f and 'fonixdata.cdf' in f: s.how = 'fx'; src = [f['facefxwrapper.exe'], f['fonixdata.cdf']]
        else: s.why = 'no lip program on this PC'; return
        if a.do != 'make': s.exe = os.path.basename(src[0]); s.bad = 0; return   # only asked what there is. A make that is going on in the background has its own copy in there
        shutil.rmtree(s.dir, ignore_errors=True); os.makedirs(s.dir)
        for p in src:
            if os.path.isfile(p): shutil.copy2(p, os.path.join(s.dir, os.path.basename(p)))
        s.exe = os.path.basename(src[0]); s.bad = 0
        if s.pre and a.do == 'make' and not OW.ready(s.pre[0]): s.how = None; s.why = 'Wine does not start on this PC'
    def __call__(s, x, text, to):
        from scipy.signal import resample_poly
        if not s.how or s.bad >= 5: return False
        for f in ('v.wav', 'v.lip'):
            if os.path.exists(os.path.join(s.dir, f)): os.remove(os.path.join(s.dir, f))
        put(os.path.join(s.dir, 'v.wav'), resample_poly(x, 160, 441), 16000); t = re.sub(r'[^\w\s.,?!\'-]', ' ', text)
        c = [*s.pre, s.exe, 'v.wav', t, '-Language:USEnglish', '-Automated'] if s.how == 'ck' else [*s.pre, s.exe, 'Skyrim', 'USEnglish', 'FonixData.cdf', 'v.wav', 'v.lip', t]
        try: subprocess.run(c, cwd=s.dir, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60, env=OW.env() if s.pre else None)
        except (OSError, subprocess.TimeoutExpired): s.pre and OW.stop(s.pre[0])
        p = os.path.join(s.dir, 'v.lip'); ok = os.path.exists(p) and os.path.getsize(p) > 64; s.bad = 0 if ok else s.bad + 1
        if s.bad == 5: s.why = 'the lip program is there but makes nothing'
        if ok: shutil.copyfile(p, to + '.new'); os.replace(to + '.new', to)
        return ok


# ---------------------------------------------------------------- the folder the game sees
DRAWERS = 16  # as in TM_VoiceFiles.psc: no text in it gets long
def in_drawers(listed):
    d = [''.join(f'|{i}={math.ceil(s * 100 - 1e-6) / 100:05.2f}' for i, s in sorted(listed.items()) if i // 2 % DRAWERS == k) for k in range(DRAWERS)]; assert all(0 < s < 99 for s in listed.values())
    if max(map(len, d)) > 1000: raise T.Stop('More lines than TM_VoiceFiles has room for.')
    return [x.encode() for x in d]
def table(base, listed, whispers):
    """TM_VoiceFiles.pex once more, with something in it: which lines have a voice and for how long. The one from the package says "" and 0; the places that say so are changed in a copy, and nothing else.
    That way no compiler is needed here, and no other mod to read a file with."""
    b = open(base, 'rb').read(); no = T.Stop('TM_VoiceFiles.pex is not the one this knows. Nothing was changed.'); at = 16; S = []
    if b[:4] != b'\xfaW\xc0\xde': raise no
    try:
        for _ in range(3): at += 2 + struct.unpack_from('>H', b, at)[0]
        n0 = at; n = struct.unpack_from('>H', b, at)[0]; at += 2
        for _ in range(n): k = struct.unpack_from('>H', b, at)[0]; S.append(b[at + 2:at + 2 + k]); at += 2 + k
        body = b[at:]; ix = {s.lower(): i for i, s in enumerate(S)}; begins = {f: body.index(struct.pack('>HHH', ix[f], ix[r], ix[b''])) for f, r in ((b'lines', b'int'), (b'whispers', b'int'), (b'list', b'string'))}
    except (struct.error, KeyError, ValueError): raise no from None
    drawers = in_drawers(listed)
    for f, was, now in (('lines', b'\x1a\x03' + struct.pack('>i', 0), [b'\x1a\x03' + struct.pack('>i', len(listed))]), ('whispers', b'\x1a\x03' + struct.pack('>i', 0), [b'\x1a\x03' + struct.pack('>i', whispers)]), ('list', b'\x1a\x02' + struct.pack('>H', ix[b'']), [b'\x1a\x02' + struct.pack('>H', n + d) for d in range(DRAWERS)])):
        i = begins[f.encode()]; end = min([q for q in begins.values() if q > i], default=len(body))
        for x in now:
            i = body.find(was, i, end)
            if i < 0: raise no
            body = body[:i] + x + body[i + len(was):]; i += len(was)
    return b[:n0] + struct.pack('>H', n + DRAWERS) + b[n0 + 2:at] + b''.join(struct.pack('>H', len(t)) + t for t in drawers) + body
def read_table(p):
    "What such a file says: ({number: seconds}, whispers)."
    try: b = open(p, 'rb').read()
    except OSError: return {}, 0
    t = {int(i): float(s) for i, s in re.findall(rb'\|(\d+)=(\d\d\.\d\d)', b)}; w = [struct.unpack('>i', x)[0] for x in re.findall(rb'\x1a\x03(....)', b, re.S)]; return t, min(w) if len(w) == 2 and t else 0
LAID = 'tallowmound-voices.json'  # next to the sounds: what each of them was made of. It stays when build/ is thrown away
def words(l): return hashlib.sha256(l['text'].encode()).hexdigest()[:12]
def laid(out):
    try: return J(f'{out}/{LAID}')['lines']
    except (OSError, ValueError, KeyError): return {}
def back(out, L, marks, was):
    "Sounds the store has lost and the game's folder still has. They were made of the same, so nobody has to say them again."
    d = dest(out)
    for l in L:
        p = f'{KEEP}/{marks[l["id"]]}.'; q = f'{d}/{l["file"]}.'; w = was.get(l['id'])
        if w and w[0] == marks[l['id']] and w[1] == words(l) and wrong(wav(p + 'wav'), l['text']) and not wrong(wav(q + 'wav'), l['text']):
            for e in ('wav', 'lip'):
                if os.path.exists(q + e): shutil.copyfile(q + e, p + e)
def same(a, b): return os.path.exists(b) and os.path.getsize(a) == os.path.getsize(b) and open(a, 'rb').read() == open(b, 'rb').read()
def lay(out, base, L, marks, whispers):
    "Puts what is finished where the game looks, takes away what is no longer said, and writes down the lengths last of all."
    d = dest(out); os.makedirs(d, exist_ok=True); os.makedirs(out + '/Scripts', exist_ok=True); want = set(); listed = {}; tab = out + '/Scripts/TM_VoiceFiles.pex'
    if not T.mine(out): json.dump(dict(by='tools/voice.py', what='voices'), open(os.path.join(out, T.MARK), 'w'))
    if not os.path.exists(out + '/meta.ini'): open(out + '/meta.ini', 'w', newline='').write('[General]\r\ngameName=SkyrimVR\r\nmodid=0\r\nversion=1.0\r\ncategory=0\r\ncomments=Made on this PC by tools/voice.py. Untick or delete it and every line is silent again.\r\n')
    for l in L:
        p = f'{KEEP}/{marks[l["id"]]}.wav'; x = wav(p)
        if wrong(x, l['text']): continue
        for e in ('wav', 'lip'):
            q = p[:-3] + e
            if os.path.exists(q):
                want.add(f'{l["file"]}.{e}'); to = f'{d}/{l["file"]}.{e}'
                if not same(q, to): shutil.copyfile(q, to + '.new'); os.replace(to + '.new', to)
        listed[l['number']] = len(x) / SR
    n = 0
    for i, p in enumerate(whispers):
        if p and wav(p) is not None: os.makedirs(out + '/Sound/FX/Tallowmound', exist_ok=True); shutil.copyfile(p, f'{out}/Sound/FX/Tallowmound/farwords{i + 1}.wav'); n += 1
    dump(f'{out}/{LAID}', dict(_='What each sound was made of, for tools/voice.py.', lines={l['id']: [marks[l['id']], words(l)] for l in L if l['number'] in listed})); b = table(base, listed, n if n == 3 else 0); open(tab + '.new', 'wb').write(b); os.replace(tab + '.new', tab)
    for f in os.listdir(d):
        if f not in want: os.remove(os.path.join(d, f))
    return listed, sum(f.endswith('.lip') for f in want)
def state(out, L):
    "[what is wrong], lines with a voice, lines that move their lips. By looking at every file."
    d = dest(out); tab, w = read_table(out + '/Scripts/TM_VoiceFiles.pex'); bad = []; n = lips = 0; known = set()
    for l in L:
        x = wav(f'{d}/{l["file"]}.wav') if os.path.exists(f'{d}/{l["file"]}.wav') else None; s = tab.get(l['number']); known.add(l['number'])
        if s is None and x is None and not os.path.exists(f'{d}/{l["file"]}.wav'): continue
        if s is None: bad.append((l, 'there, but the game has not been told'))
        elif not os.path.exists(f'{d}/{l["file"]}.wav'): bad.append((l, 'missing'))
        elif wrong(x, l['text']): bad.append((l, wrong(x, l['text'])))
        elif not 0 <= s - len(x) / SR < .02: bad.append((l, f'{len(x) / SR:.2f} s long, and the game was told {s:.2f}'))
        else: n += 1; lips += os.path.exists(f'{d}/{l["file"]}.lip')
    if set(tab) - known: bad.append((dict(id='-', speaker=None), f'{len(set(tab) - known)} lines nobody says any more'))
    if w and any(wav(f'{out}/Sound/FX/Tallowmound/farwords{i}.wav') is None for i in range(1, w + 1)): bad.append((dict(id='-', speaker=None), 'a sound from far off is missing or broken'))
    return bad, n, lips


# ---------------------------------------------------------------- whispers
def whisper(D, speak, k):
    "Three voices at once, a long way off, over breath with no words in it. Rises slowly, stays very quiet."
    import audio
    W = D['whispers']; p = f'{KEEP}/{hashlib.sha256(json.dumps([MAKING, W, k]).encode()).hexdigest()[:24]}.wav'
    if wav(p) is not None: return p
    g = np.random.default_rng(k + 41); x = np.zeros(int(8.5 * SR))
    for i, t in enumerate(W['say'][k]):
        y, r = speak(dict(text=t[:1].upper() + t[1:] + '.', voice=dict(engine='kokoro', mix=W['mix'][i], speed=W['speed'], lang='en-us')))
        if y is None: return None
        y = finish(y, r, dict(pitch=float(g.uniform(-2.2, -.6))), 0.); a = int((.3 + 1.7 * i + g.uniform(0, .4)) * SR); y = y[:len(x) - a]; x[a:a + len(y)] += y * g.uniform(.6, 1.)
    b = audio.whispers(g)[:len(x)]; x[:len(b)] += b * .5; x = audio.lp(audio.hp(x, 260), 1500); x = audio.room(x, 3.6, 1500, 1.2, 33 + k)[:len(x)]; n = len(x); e = np.interp(np.arange(n) / SR, (0, 1.4, n / SR - 1.8, n / SR), (0, 1, 1, 0)); put(p, audio.level(x * e, peak=-23)); return p


# ---------------------------------------------------------------- what can be asked of it
def everything(names=False):
    D, F = J(VOICES), J(LINES); who = list(F['speakers']); label = (lambda v: F['speakers'][v]['name'] if names else f'speaker {who.index(v) + 1}'); return D, F, who, label
def whom(t, F, who):
    if t.isdigit() and 1 <= int(t) <= len(who): return who[int(t) - 1]
    hit = [v for v in who if t.lower() in (v.lower(), v[6:].lower(), v[9:].lower(), F['speakers'][v]['name'].lower())]
    if len(hit) == 1: return hit[0]
    raise T.Stop(f'Nobody is called {t}. The speakers have numbers, 1 to {len(who)}.')
def where(a):
    "(folder to write to, the plain TM_VoiceFiles.pex, Mod Organizer or None)."
    if a.out: return os.path.abspath(a.out), ROOT + '/build/scripts/TM_VoiceFiles.pex', None
    mo = T.MO2(T.find_mo2(a.mo2)); ours = os.path.join(mo.mods, T.MOD); base = T.ci(ours, 'Scripts', 'TM_VoiceFiles.pex')
    if not base: raise T.Stop('The mod itself is not installed yet, or an older one is. Do that first (installer/tallowmound_setup.py); then this.')
    return os.path.join(mo.mods, MOD), base, mo
def fits(mo, L):
    "Is what is installed the build these lines were written down from?"
    d = T.ci(mo.mods, T.MOD, 'Sound', 'Voice', PLUGIN); have = {f.lower() for v in (T.ls(d).values() if d else ()) for f in os.listdir(v)}; gone = [l for l in L if l['file'] + '.wav' not in have]
    if gone: raise T.Stop(f'{len(gone)} lines are not in the installed mod under these names: it is another build than this folder. Install this one first.')
def free(mo):
    who = T.busy(mo) if mo else []
    if who: raise T.Stop('Close this first, then run it again: ' + ', '.join(who) + '. What has been made so far is kept.')
def enlist(mo, on=True, backup=None):
    "One line in the profile Tallowmound, right above our own mod, so that it wins. Copies the list first."
    p = T.ci(mo.profiles, T.PROFILE, 'modlist.txt')
    if not p: raise T.Stop('There is no profile Tallowmound. Run installer/tallowmound_setup.py first.')
    L, nl, bom = T.read_list(p); at = next((i for i, l in enumerate(L) if l[1:].lower() == T.MOD.lower()), None); mine = [i for i, l in enumerate(L) if l[1:].lower() == MOD.lower()]
    if on and mine and at is not None and mine[0] < at: return 'ticked' if L[mine[0]][0] == '+' else 'unticked, and it stays that way'
    if on and at is None: raise T.Stop('The mod is not in the profile Tallowmound. Run installer/tallowmound_setup.py first.')
    if not on and not mine: return 'not in the list'
    b = os.path.join(os.path.abspath(backup or os.path.join(HOME, 'Tallowmound-backup')), 'lists'); c = os.path.join(b, datetime.datetime.now().strftime('modlist_%Y-%m-%d_%H-%M-%S.txt')); os.makedirs(b, exist_ok=True); shutil.copy2(p, c)
    if open(p, 'rb').read() != open(c, 'rb').read(): raise T.Stop('The copy of the list is not right. Nothing was changed.')
    N = [l for l in L if l[1:].lower() != MOD.lower()]
    if on: N.insert(next(i for i, l in enumerate(N) if l[1:].lower() == T.MOD.lower()), '+' + MOD)
    T.write_list(p, N, nl, bom); return 'added to the profile Tallowmound' if on else 'taken out of the list'

def tools(a):
    f = look(a); rows = []
    for k, ps in f.items(): rows.append(f'{k}: {len(ps)} found, for example {ps[0]}' + (f'\n    {WHY[k]}' if k in WHY else ''))
    say('\n'.join(rows) or 'Nothing to speak with was found.'); 
    if getattr(a, 'no_mo', None): say('Mod Organizer: ' + a.no_mo)
    try: [say(f'{"Speaks" if i == 0 else "Beside it, for some of the voices to choose from and for the words from far off"}: {e[0]}, from {e[2]}, with {e[1]}') for i, e in enumerate(engines(a, f)[1].values())]
    except T.Stop as e: say(str(e))
    l = Lips(a, f); say('Lips: ' + ({'ck': 'the Creation Kit\'s own program', 'fx': 'FaceFXWrapper'}[l.how] if l.how else f'they stay still, because {l.why}')); return 0
def page(a): return os.path.abspath(a.to or HOME + '/Tallowmound-voices')
def tryout(a):
    D, F, who, label = everything(a.names); first, E = engines(a); to = page(a); os.makedirs(to, exist_ok=True); s = Speaker(E); cells = {}; bad = 0
    try:
        first = s.first(first, a.engine); have = tuple(s.engs); C = {f'{i + 1}{"abc"[k - 1]}': (i, v, q) for i, v in enumerate(who) for k in (1, 2, 3) for q in [settings(D['voices'][v], k, first, have)] if q}
        for n, (i, v, q) in sorted(C.items(), key=lambda c: (c[1][2]['engine'] == 'kokoro', c[1][0], c[0])):   # one model after the other: each takes a while to start
            t = F['speakers'][v]['greeting']; j = job(D, dict(text=t, note=dict(pace='even', volume='even')), q); x, r = s(j); y = finish(x, r, j['voice'], 0.) if x is not None else None; f = f'{i + 1:02d}{n[-1]}.wav'
            if y is None or wrong(y, t): bad += 1; say(f'  {f}: {r if x is None else wrong(y, t)}'); continue
            put(f'{to}/{f}', y); cells[n] = f'<label><input type=radio name=v{i + 1} value="{n}"{" checked" if q == hers(D["voices"][v], first, have) else ""}> {n[-1]}</label><audio controls preload=none src="{f}"></audio>'
    finally: s.stop()
    if not cells: raise T.Stop('Nobody said a word, so there is nothing to listen to.')
    rows = [f'<tr><th>{i + 1}</th><td>' + '</td><td>'.join(cells[n] for n in sorted(cells) if C[n][0] == i) + '</td></tr>' for i in range(len(who))]; dump(to + '/choices.json', {n: C[n][2] for n in cells}); open(to + '/listen.html', 'w', encoding='utf-8').write('<!doctype html><meta charset=utf-8><title>Voices</title><style>body{font:17px/1.5 sans-serif;background:#17171b;color:#d8d2c4;margin:2em}td,th{padding:.4em 1em .4em 0;vertical-align:middle}audio{height:32px;margin-left:.6em;vertical-align:middle;width:230px}input[type=text]{width:100%;font:inherit;padding:.5em}</style>'
        '<h1>Which voice for whom?</h1><p>One row for each person. Each says an ordinary greeting and nothing else, so nothing is given away. Pick the one you like best in each row. Then copy the line at the bottom and give it to Claude Code. The ones that are marked now are a suggestion. If you like them all, copy the line as it is. Only then is everything else made.</p><table>' + ''.join(rows) + '</table><p><input type=text id=o readonly onclick="this.select()"></p>'
        '<script>function f(){o.value="Read PC-FINISH.md, the step Voices, and use these voices: "+[...document.querySelectorAll("input:checked")].map(e=>e.value).join(" ")}document.onchange=f;f()</script>')
    say(f'{len(cells)} voices for {len(who)} speakers, each saying an ordinary greeting and nothing else. To listen: {to}/listen.html'); return 0
def choose(a):
    D, F, who, label = everything(a.names); t = ' '.join(a.rest).replace(',', ' ').lower(); ps = re.findall(r'\b(\d+)\s*([abc])\b', t); m = re.fullmatch(r'\s*(.+?)\s+([123abc])\s*', t)
    if not ps and m: ps = [(m[1], m[2])]
    if not ps: raise T.Stop('Say it like this: choose "1a 2c 7b", or: choose 7 2')
    f = page(a) + '/choices.json'; heard = J(f) if os.path.exists(f) else {}  # what he listened to, whichever model it came from
    for n, k in ps:
        v = whom(n, F, who); q = D['voices'][v]; q['chosen'] = ' abc'.index(k) if k in 'abc' else int(k); q.pop('picked', None); p = heard.get(f'{who.index(v) + 1}{" abc"[q["chosen"]]}')
        if p: q['picked'] = p
    dump(VOICES, D); say(f'{len(ps)} chosen. Now: voice.py make. Only the lines of those whose voice has changed are made again.'); return 0
def make(a):
    D, F, who, label = everything(a.names); L = F['lines']; out, base, mo = where(a); mo and fits(mo, L); free(mo); found = look(a); first, E = engines(a, found); os.makedirs(KEEP, exist_ok=True); lips = Lips(a, found); s = Speaker(E); only = whom(a.who, F, who) if a.who else None
    if os.path.isdir(out) and os.listdir(out) and not T.mine(out): raise T.Stop(f'{out} is there already and this didn\'t make it. Nothing was changed.')
    if a.line and a.line not in {l['id'] for l in L}: raise T.Stop(f'No line is called {a.line}. They are in data/voice-lines.json.')
    first = s.first(first, a.engine); jobs = {l['id']: job(D, l, hers(D['voices'][l['speaker']], first, tuple(s.engs))) for l in L}; marks = {i: j['mark'] for i, j in jobs.items()}; made = kept = 0; bad = []; done = set()
    was = laid(out)  # what each line was made of the last time: with --who and --line everybody else stays as they are, as long as their words are the same
    anew = {l['id'] for l in L if (a.line == l['id'] if a.line else a.all and only in (None, l['speaker']))}; ask = {l['id'] for l in L if (a.line == l['id'] if a.line else only in (None, l['speaker']))}
    for l in L:
        if l['id'] not in ask and was.get(l['id'], [0, 0])[1] == words(l): marks[l['id']] = was[l['id']][0]
    back(out, L, marks, was)
    try:
        for v in who:
            for l in (l for l in L if l['speaker'] == v and l['id'] in ask):
                j = jobs[l['id']]; p = f'{KEEP}/{j["mark"]}.wav'; again = l['id'] in anew and j['mark'] not in done
                if again or wrong(wav(p), l['text']):
                    why = None
                    for t in range(3):  # a model now and then swallows a word. Once more, a very little slower
                        q = dict(j, voice=dict(j['voice'], speed=round(j['voice']['speed'] * (1 - .03 * t), 4))); x, r = s(q); y = finish(x, r, j['voice'], j['volume'], j['lead'], j.get('where')) if x is not None else None; why = r if x is None else wrong(y, l['text'])
                        if not why: break
                    if why: bad.append((l, why)); continue
                    if os.path.exists(p[:-3] + 'lip'): os.remove(p[:-3] + 'lip')
                    put(p, y.astype(np.float32)); made += 1
                else: kept += j['mark'] not in done
                done.add(j['mark'])
                if not os.path.exists(p[:-3] + 'lip'): lips(wav(p), j['text'], p[:-3] + 'lip')
            say(f'  {label(v)}: done')
        W = [whisper(D, s, k) for k in range(3)]
    finally: s.stop()
    free(mo); listed, moving = lay(out, base, L, marks, W); used = set(marks.values()) | {os.path.basename(p)[:-4] for p in W if p}
    for p in glob.glob(f'{KEEP}/*.wav') + glob.glob(f'{KEEP}/*.lip'):
        if os.path.basename(p)[:-4] not in used: os.remove(p)
    for l, why in bad: say(f'  {l["id"] if a.names else label(l["speaker"])}: one line stays silent and can be read ({why})')
    say(f'{made} made, {kept} kept. {len(listed)} of {len(L)} lines have a voice, {moving} of them with moving lips.' + ('' if moving else f' Mouths stay still: {lips.why or "no lip files came out"}.'))
    if mo: say(f'"{MOD}": {enlist(mo, backup=a.backup)}. In the game it can be switched off next to moving magic and haunting.')
    return 1 if bad else 0
def check(a):
    D, F, who, label = everything(a.names); out, *_ = where(a); bad, n, lips = state(out, F['lines'])
    for l, why in bad: say(f'  {l["id"] if a.names or not l["speaker"] else label(l["speaker"]) + ", one line"}: {why}')
    say(f'{n} lines have a whole voice of the right length.' + (f' {len(bad)} things are wrong: run voice.py make.' if bad else ' Nothing is wrong.')); return 1 if bad else 0
def count(a):
    D, F, who, label = everything(a.names); out, *_ = where(a); bad, n, lips = state(out, F['lines']); tab, w = read_table(out + '/Scripts/TM_VoiceFiles.pex'); c = collections.Counter(l['speaker'] for l in F['lines'] if l['number'] in tab)
    for v in who: say(f'  {label(v)}: {c[v]} of {F["speakers"][v]["lines"]}')
    say(f'{n} of {len(F["lines"])} spoken lines have a voice, {lips} of them move their lips. The others can be read, as always.' + (f' {len(bad)} are missing or broken: run voice.py make.' if bad else '') + (' The sounds from far off have words in them.' if w else '')); return 0
def remove(a):
    out, _, mo = where(a); free(mo)
    if os.path.isdir(out):
        if not T.mine(out): raise T.Stop(f'{out} wasn\'t made by this, so it stays.')
        shutil.rmtree(out)
    say(f'Gone. Every line is silent again and can be read.' + (f' The profile\'s list: {enlist(mo, False, a.backup)}.' if mo else '')); return 0

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if any(re.search(r'clon|reference|speaker[-_]?wav|sample|\.(wav|mp3|flac|ogg|m4a|fuz|xwm)$', x.lower()) for x in argv): say('No. This never copies anybody\'s voice, and takes no recordings. It uses the voices a model brings along.'); return 2
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False); ap.add_argument('do', choices='tools try choose make check count remove export'.split()); ap.add_argument('rest', nargs='*')
    for o in ('mo2', 'engine', 'python', 'models', 'out', 'who', 'line', 'to', 'wine', 'backup'): ap.add_argument('--' + o)
    ap.add_argument('--all', action='store_true'); ap.add_argument('--names', action='store_true'); a = ap.parse_args(argv)
    try:
        if a.do == 'export': S, L = export(); say(f'{len(L)} spoken lines, {len(S)} speakers'); return 0
        os.makedirs(KEEP, exist_ok=True); mo = where(a)[2] if a.do in ('make', 'remove') else None   # those two write, so nothing else of ours may in the meantime
        with T.alone(mo) if mo else contextlib.nullcontext(): return {'tools': tools, 'try': tryout, 'choose': choose, 'make': make, 'check': check, 'count': count, 'remove': remove}[a.do](a)
    except T.Stop as e: say('STOPPED: ' + str(e)); return 2
if __name__ == '__main__': sys.exit(main())
