"""Where everybody is, all day long: the real scripts run for some days with all eight and the whole household at home, and it is written down every few seconds
who can be seen where. checks/view.py counts them where they really are, and takes the worst moment for every view."""
import hashlib, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [ROOT + '/tools', HERE]; os.chdir(ROOT)
OUT = 'build/where.json'; DAYS = 3
def mark():
    "Changes with anything that could send them somewhere else."
    h = hashlib.sha1(); [h.update(open(f, 'rb').read()) for f in sorted([f'src/papyrus/{f}' for f in os.listdir('src/papyrus') if f.endswith('.psc')] + ['build/spec.json', 'build/navmesh.json', __file__])]; return h.hexdigest()
def day(seed):
    import try_household as T
    T.openings(); w, s, h, bad, came = T.arriving(seed); G = 40.; out = []; F = s.folk
    who = {id(q.form.ref): i for i, q in enumerate(F.p_people)}; mine = {id(t.p_body.form): 100 + i for i, t in enumerate(h.p_staff)}
    for d in range(DAYS):
        s.H.p_dawns += 1
        for hour in range(24):
            w.day = math.floor(w.day) + hour / 24. + .01; F.m_shift(); s.p.cell = w.barrow; s.p.x, s.p.y, s.p.z = [(-3008., 1392.), (-2560., 2100.), (-3373., 2700.), (-1800., 2000.)][(hour + d) % 4] + (0.,); s.run(1.)
            for k in range(14):
                w.run(12., .5); now = []
                for i, q in enumerate(F.p_people):
                    b = q.form.ref
                    if b is not None and b.on and (not q.p_hidden_ or q.m_watching()): now.append((i, round(b.x / G) * G, round(b.y / G) * G, b.z))
                for i, t in enumerate(h.p_staff):
                    for k_, b in ((100, t.p_body.form), (200, t.p_nap.form)):
                        if b.on: now.append((k_ + i, round(b.x / G) * G, round(b.y / G) * G, b.z))
                out.append(sorted(now))
    return out
def crowds():
    "-> [moment: [(who, x, y, z)]]: 0 to 7 the residents, 100 and up the household, 200 and up what lies in their beds while they sleep."
    m = mark()
    if os.path.exists(OUT):
        o = json.load(open(OUT))
        if o['mark'] == m: return o['moments']
    from multiprocessing import Pool
    with Pool(2) as p: R = p.map(day, (31, 32), 1)
    M = [[list(q) for q in k] for k in sorted({tuple(k) for r in R for k in r})]; json.dump(dict(mark=m, moments=M), open(OUT, 'w')); return M
if __name__ == '__main__':
    M = crowds(); print(len(M), 'moments, at most', max(map(len, M)), 'to be seen; in the hall at most', max(sum(-3848 < q[1] < -2168 and 717 < q[2] < 2967 and q[3] < 300 for q in k) for k in M))
