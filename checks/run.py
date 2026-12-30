"""All the automatic checks, side by side. About ten minutes, full about fifteen. Usage: run.py [full]
run.py touched: only what the changes since the last time touch (checks/touched.py), or everything if a script was changed. A few minutes after another outfit, dye or face.
Passing these is not the same as having been played: nobody has worn a headset for this yet."""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); os.chdir(ROOT); sys.path[:0] = [HERE, ROOT + '/tools']
FULL = 'full' in sys.argv; CLOTHES = 'clothes' in sys.argv; WANT = {0: (.80, .97), 1: (.52, .75), 2: (.45, .65), 3: (.35, .55)}  # first-try wins for an average player, wool setting; the brief asks for 90, 65, 55, 45
def files_():
    import files
    b, t, c, fk = files.plugin(); return [('1 plugin', b, t), ('2 references', *files.links(c, fk)), ('3 assets', *files.assets(c, fk)), ('4 scripts', *files.scripts()), ('5 limits', *files.limits(c, fk)), ('11 texts', *files.texts())]
def solid_():
    import solid
    a, u = solid.placement(); c, v = solid.agrees(); d, w = solid.worn(); e, x = solid.fresh(); return [('7 placement', a + c + d + e, u + '; ' + v + '; ' + w + '; ' + x)]
def walk_():
    import solid
    import glow, tone
    return [('6 navigation', *solid.navigation()), ('7 light', *glow.report()), ('7 tone', *tone.report())]
def safety_():
    import safety
    return safety.report()
def looks_():
    import looks
    return [('7 looks', *looks.report())]
def nights_():
    import nights
    return [('8 new nights', *nights.report(240))]
def play_():
    import play
    n = 200; m = 80 if FULL else 40; jobs = [(w, 'average', dict(seed=i, wave=w, skill=.5, style='sneaky')) for w in range(5) for i in range(n)] + [(w, k, dict(seed=i, wave=w, **d)) for w in range(5) for k, d in (('careless', dict(skill=.1, style='sneaky')), ('clever', dict(skill=.95, style='sneaky')), ('unarmed', dict(skill=.6, style='sneaky', fights=False)), ('idle', dict(skill=.5, style='idle', fights=False))) for i in range(m)]
    R = play.many([j for *_, j in jobs]); bad = []; win = {}
    for (w, k, _), r in zip(jobs, R):
        win.setdefault((w, k), []).append(r['won'])
        if r['errors']: bad.append(f'night {w} seed {r["seed"]}: {r["errors"][0]}')
        if r['t'] >= 1499: bad.append(f'night {w} {k} seed {r["seed"]} never ended')
    W = {k: sum(v) / len(v) for k, v in win.items()}; W[3, 'average'] *= W[4, 'average']  # the last night has two halves, and you need both
    for w, (lo, hi) in WANT.items():
        if not lo <= W[w, 'average'] <= hi: bad.append(f'night {w + 1}: an average player wins {W[w, "average"]:.0%}, wanted {lo:.0%} to {hi:.0%}')
        if w and W[w, 'clever'] < W[w, 'careless']: bad.append(f'night {w + 1}: being careful does not help')  # the first night forgives everybody
    ref = json.load(open('data/nights-reference.json')); far = []  # the raids are as long and as hard as they were in the small barrow: measured on version 2, same seeds, same players
    for w in range(5):
        v = [r for (q, k, _), r in zip(jobs, R) if (q, k) == (w, 'average')]; o = ref[f'{w} average']; t = sum(r['t'] for r in v) / len(v); g = sum(r['won'] for r in v) / len(v); far.append(abs(t / o['t'] - 1))
        if abs(t / o['t'] - 1) > (.15 if FULL else .25): bad.append(f'night {w + 1} lasts {t:.0f} s, it used to last {o["t"]:.0f}')
        if abs(g - o['won']) > (.12 if FULL else .17): bad.append(f'night {w + 1}: {g:.0%} won, it used to be {o["won"]:.0%}')
    return [('8 rules', bad, f'the story nights are as long and as hard as in the small barrow (length within {max(far):.0%}); {len(R)} nights, none stuck; an average player wins first time: ' + ', '.join(f'night {w + 1} {W[w, "average"]:.0%}' for w in range(4)))]
def story_():
    import story
    n = 160 if FULL else 56; J = [dict(seed=5000 + i, ending=i % 3 + 1, chaos=(0., 1., 1., 2.)[i % 4], fuzz=.05 if i % 2 else 0., lag=(0., .3, 0., 2.)[i % 4], courier=i % 4 != 3, hook=(1, 1, 0, 2)[i % 4], new=i % 2 == 0, monkey=i % 4 > 0, vr=i % 5 == 0, ostim=i % 7 == 0, followers=i % 3) for i in range(n)]
    R = story.many(J); return [('9 interruptions', [f'seed {r["k"]["seed"]}: {(r["why"] or str(r["errors"][0]))[:300]}' for r in R if r['why'] or r['errors']], f'{len(R)} whole stories, {sum(r["t"] for r in R) / 3600:.0f} hours, with loads, leavings, deaths and double bell pulls in them, all three endings, with and without followers')]
def house_():
    import house
    if CLOTHES: R = house.about_clothes(); return [('14 the house', [f'{r[0]}: {r[2]}' for r in R if not r[1]], f'{len(R)} questions about clothes and faces, her own in every round for all eight')]
    n = 120 if FULL else 48; R = house.everything(); L = house.many(n); no = lambda r: f'{r[0]}: {r[2]}'
    return [('14 the house', [no(r) for r in R if not r[1] and r[0] != 'the_bell_shuts_it'] + [f'life {r["seed"]}: {r["why"]}' for r in L if r['why']], f'{n} whole lives there, from the first door to the last evening, and {len(R) - 1} single questions: all 720 orders of the doors, six bowls, the basket, the wall, home and back'), ('15 the switch', [no(r) for r in R if not r[1] and r[0] == 'the_bell_shuts_it'], 'with the bell rung nothing of the new part is on but its walls and the tops his things lie on')]
def annex_():  # the rooms that came later each have questions of their own: checks/try_<name>.py, report() -> [(name, [what is wrong], a line)]
    import annex, importlib
    return [r for n in annex.NAMES if (not CLOTHES or n in ('household', 'lady', 'guard')) and os.path.exists(f'{HERE}/try_{n}.py') for r in importlib.import_module('try_' + n).report()]
def voice_():
    import try_voice
    return try_voice.report()
def castle_():
    import walk
    b, n = walk.castle(); return [('13 the castle', b, f'every room of it can be walked to from the door and from the low way, on every floor, {n[0] if len(n) == 1 else f"{min(n)} to {max(n)}"} places to put a foot; every walking path has a floor under it')]
def full_():
    import full
    b, t = full.everything(); return [('14 never empty', b, t)]
def view_():
    import view
    b, t = view.report(); return [('17 what is drawn', b, t)]
def tools_():
    import gaming_pc
    b, t = gaming_pc.everything(); return [('16 the PC tools', b, t)]
def faces_():
    import try_faces, try_bodies
    return [('18 own faces', *try_faces.everything()), ('19 own bodies', *try_bodies.everything())]
def odds_():
    import odds
    R = odds.everything(); return [('9 odd corners', [f'{n}: {t}' for n, ok, t, _ in R if not ok], f'{len(R)} single questions, among them the bloodless ways through')]
def pack_():
    import pack
    subprocess.run([sys.executable, 'tools/package.py'], check=True, capture_output=True); b, t = pack.package(); c, u, _ = pack.setup(); d, v = pack.once_a_session(); return [('10 conflicts', [x for x in c if 'scan' in x or 'share' in x], 'own names, own folders, no base-game record changed; the comparison with the real load order is in the setup script and has to run on the gaming PC'), ('12 clean removal', b + c, t + '; ' + u), ('12 the backup', d, v)]
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('_'): print('\n@@' + json.dumps(globals()[sys.argv[1]]())); sys.exit()
    import touched
    ONLY = None; began = touched.now()
    if 'touched' in sys.argv[1:]:
        ONLY, diff, why = touched.what(); print(why, flush=True)
        if ONLY is None: FULL = True   # as good as a new release
        elif not ONLY: sys.exit()
    small = ONLY is not None and not {'data/tableware.json'} & set(diff)
    t0 = time.time(); env = dict(os.environ, OMP_NUM_THREADS='1'); go = lambda n: subprocess.Popen([sys.executable, __file__, n] + ['full'] * FULL + ['clothes'] * (small and n in ('house_', 'annex_')), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env); out = []
    for batch in (('files_', 'solid_', 'walk_', 'pack_', 'odds_', 'nights_', 'tools_', 'voice_', 'looks_', 'safety_'), ('play_', 'story_'), ('house_', 'castle_', 'full_', 'annex_'), ('view_', 'faces_')):
        for n, p in [(n, go(n)) for n in batch if ONLY is None or n in ONLY]:
            s = p.communicate()[0]; out += json.loads(s.rsplit('@@', 1)[1]) if '@@' in s and not p.returncode else [(n, ['the check itself fell over: ' + s[-900:]], '')]
    out.sort(key=lambda r: int(r[0].split()[0]) if r[0][0].isdigit() else 99); L = [f"{'ok  ' if not b else 'FAIL'} {n} - {t}" + ''.join(f'\n       {x}' for x in b[:12]) for n, b, t in out]; bad = sum(bool(b) for _, b, _ in out)
    L.append(f"\n{len(out) - bad} of {len(out)} passed in {time.time() - t0:.0f} s. These are automatic checks. Nobody has played it yet."); print('\n'.join(L)); open('build/check-results.txt', 'w').write('\n'.join(L) + '\n'); bad or (FULL or ONLY) and touched.passed(was=began); sys.exit(bool(bad))
