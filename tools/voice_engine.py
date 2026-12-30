"""One speech model, on this PC, without the network. tools/voice.py starts it with the Python that has the model, writes one job per line to it
(JSON: out, text, voice) and reads one answer per line (JSON: out, and rate or error). Only the voices the model brings along: there is no way in here for a recording.
Usage: voice_engine.py kokoro|xtts FOLDER"""
import json, os, re, sys
for k in ('HF_HUB_OFFLINE', 'TRANSFORMERS_OFFLINE', 'HF_DATASETS_OFFLINE'): os.environ[k] = '1'  # nothing is sent and nothing is fetched
os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
import numpy as np
SAY = sys.stdout; sys.stdout = sys.stderr  # whatever a library prints is not an answer


def parts(mix):
    out = [(n, float(w or 100)) for n, _, w in (p.strip().partition(':') for p in mix.split('+'))]
    for n, _ in out:
        if not re.fullmatch(r'[a-z]{2}_[a-z]+', n): raise ValueError(f'{n}: only the model\'s own voices, by their names')
    t = sum(w for _, w in out); return [(n, w / t) for n, w in out]
def find(folder, *names):
    import fnmatch
    for d, _, fs in os.walk(folder):
        for f in sorted(fs):
            if any(fnmatch.fnmatch(f.lower(), n) for n in names): return os.path.join(d, f)


def kokoro(folder):
    m, v = find(folder, 'kokoro*.onnx'), find(folder, 'voices*.bin')
    if m and v:
        from kokoro_onnx import Kokoro
        k = Kokoro(m, v); own = set(k.get_voices())
        def say(text, q):
            P = parts(q['mix']); gone = [n for n, _ in P if n not in own]
            if gone: raise ValueError(f'the model has no voice called {gone[0]}')
            x, r = k.create(text, voice=sum(k.get_voice_style(n) * np.float32(w) for n, w in P), speed=float(np.clip(q['speed'], .5, 2.)), lang=q['lang']); return x, r
        return say
    from kokoro import KPipeline  # the maker's own package, if that is what is here
    pipe = {}
    def say(text, q):
        c = 'b' if q['lang'] == 'en-gb' else 'a'; p = pipe.get(c) or pipe.setdefault(c, KPipeline(lang_code=c, repo_id='hexgrad/Kokoro-82M')); style = sum(p.load_voice(n) * w for n, w in parts(q['mix']))
        return np.concatenate([np.asarray(r.audio) for r in p(text, voice=style, speed=q['speed'])]), 24000
    return say
def xtts(folder):
    from TTS.api import TTS
    cfg = find(folder, 'config.json')
    if not cfg: raise FileNotFoundError(f'no config.json in {folder}')   # by its name alone it would want to fetch it, and ask something first
    t = TTS(model_path=os.path.dirname(cfg), config_path=cfg); own = set(t.speakers or [])
    def say(text, q):
        if q['own'] not in own: raise ValueError(f'the model has no voice called {q["own"]}')
        return np.asarray(t.tts(text=text, speaker=q['own'], language='en', speed=q['speed'], split_sentences=True)), t.synthesizer.output_sample_rate
    return say


def main():
    out = lambda **k: (SAY.write(json.dumps(k) + '\n'), SAY.flush())
    try: say = dict(kokoro=kokoro, xtts=xtts)[sys.argv[1]](sys.argv[2])
    except Exception as e: out(error=f'{type(e).__name__}: {e}'); return 1
    out(ready=True)
    for l in sys.stdin:
        j = json.loads(l)
        try: x, r = say(j['text'], j['voice']); np.save(j['out'], np.asarray(x, np.float32).ravel()); out(out=j['out'], rate=int(r))
        except Exception as e: out(out=j['out'], error=f'{type(e).__name__}: {e}')
if __name__ == '__main__': sys.exit(main())
