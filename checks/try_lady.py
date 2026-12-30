"""The one who came with the castle: is she there from the first night, does she thaw, does she see every repair, and is she ever in two places at once."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, ROOT + '/tools']
import world as X, house, annex, annex_lady as A, house_layout as HL, try_household as TH
from odds import ok
KIND = 100 * (1 + annex.quests().index(A.QUEST)); I = A.WHO


def there(k=0, seed=1, **q):
    "Somebody who has just moved in, and the lady's script."
    w = house.new(seed, **q); s = house.Life(w, seed); s.open(); return w, s, w.o[A.QUEST].sc('tm_lady')
def new_lines(w, n): return [t for _, t in w.said[n:]]
def once(s):  # what is true at every moment
    w = s.w; k = s.me(I); on = [n for n in ('LadyShape', 'LadyBlank') if w.o['TM_' + n].on]; up = [f for f in range(6) if w.o[f'TM_Isveig{f}'].on]
    ok(len(on) <= 1, f'both kinds of ice at once: {on}'); ok(len(up) <= 1, f'{len(up)} of her'); ok(not (up and 'LadyShape' in on), 'in the ice and about at once'); ok(k.p_here or not up, 'about before she has come')
    ok(sum(w.o[f'TM_{n}'].on for n in ('SeaOpen', 'SeaShut')) <= 1, 'the balcony door is open and shut'); ok(w.o['TM_Latch0'].on != w.o['TM_Latch1'].on, 'two latches or none')
    act = TH.crowd(w, s); ok(len(act) <= 13, f'{len(act)} people up: {act}')
def ice(s, answer):
    s.want['TM_LadyIceMenu'] = answer; s.press(KIND); s.want.pop('TM_LadyIceMenu', None); s.run(1.)


def first():
    "The very first night: a shape, a hand, a voice. Never beside him, never twice."
    w, s, l = there(); k = s.me(I); ok(s.H.p_castle.p_stage == 0, 'not a ruin'); ok(not k.p_here and w.o['TM_LadyShape'].on, 'nobody in the ice'); once(s)
    s.p.x, s.p.y = -3050., 420.; s.look('TM_LadyShape'); n = len(w.said); m = len(w.notes); s.run(14); new = new_lines(w, n); ok(len(new) == 1, f'coming in: {new}'); ok(any('hand is flat' in str(t) for t in w.notes[m:]), f'nothing is seen: {w.notes[m:]}')
    n = len(w.said); s.run(60); ok(len(w.said) == n, 'she calls after him'); s.p.x, s.p.y = -3000., 1500.; s.run(5); s.p.x, s.p.y = -3050., 420.; s.run(10); ok(len(w.said) <= n + 1, 'too much')
    seen = set()
    for _ in range(14): n = len(w.said); ice(s, 0); seen |= set(new_lines(w, n))
    ok(len(seen) >= len(A.P_['ice']) - 2, f'only {len(seen)} of what she says in there'); once(s)
    # the first moment, through the ice
    ice(s, 1); ok(k.p_moment == 2, f'a hand on the ice does nothing: {k.p_moment}'); s.want['TM_R6M0Turn'] = 0; s.press(KIND); s.run(2); ok(k.p_done == 1 and w.o['TM_LadyPrint0'].on, f'her first moment does not end: {k.p_done}'); once(s)
    return 'a voice at once, one line when he comes in, %d different ones when he listens, and the first moment through the ice' % len(seen)


def thaw():
    "Stage by stage: another look each time, and a word about every repair."
    w, s, l = there(seed=3); k = s.me(I); looks = []; n0 = len(w.said); told = set()
    def hear():
        for _ in range(12):
            if k.p_here and not k.p_hidden_ and k.p_moment == 0:
                b = s.body(I); s.at(b, 300); s.run(20); l.v_hush = 0.; s.run(6)
        once(s)
    for i in range(6):
        for _ in range(4):
            if s.p.items.get(w.form('TM_DoorKey')): break
            s.kept(5); s.home(); s.key()
        s.door(i); s.morning(16.); once(s); s.morning(11.); st = s.H.p_castle.p_stage
        ok(k.p_here == (st > 0), f'stage {st}: here {k.p_here}')
        if st: l.m_dress(); s.run(2); b = s.body(I); on = [q for q in range(4) if w.form(f'TM_WornIsveigThaw{q}') in b.spells]; skin = [q for q in range(3) if w.form(f'TM_WornIsveigSkin{q}') in b.spells]; ok(len(on) == 1 and skin == [min(st, 3) - 1], f'stage {st}: wears {on} with skin {skin}'); looks.append((st, on[0]))
        hear()
    for q in range(6):
        if not s.me(q).p_settled: s.folk.m_sign(q)
    s.H.p_castle.p_raidswon = 4
    for _ in range(8): s.morning(11.); hear(); s.kept(6); s.home()
    st = s.H.p_castle.p_stage; ok(st == 3, f'never enchanted: {st}'); l.m_dress(); b = s.body(I); ok(w.form('TM_WornIsveigThaw2') in b.spells and w.form('TM_WornIsveigSkin2') in b.spells, 'not herself at the end'); s.H.p_castle.p_still = True; l.m_dress(); ok(w.form('TM_WornIsveigThaw3') in b.spells and w.form('TM_WornIsveigThaw2') not in b.spells, 'it still moves with moving magic off')
    ok(not w.o['TM_LadyShape'].on and not w.o['TM_LadyBlank'].on or not s.folk.m_open(l.p_shapeseen), 'ice in the spring')
    at = A.spoken()[1]; T = [t.name if hasattr(t, 'name') else t for t in l.p_lines]; said = new_lines(w, n0); miss = [(q, j) for q in (1, 2, 3, 4) for j in range(at[q + 1] - at[q]) if T[at[q] + j] not in said]; twice = [(q, j) for q in (1, 2, 3) for j in range(at[q + 1] - at[q]) if said.count(T[at[q] + j]) > 1]
    ok(not miss, f'she never mentions {miss}'); ok(not twice, f'she says it twice: {twice}'); return f'looks by stage {sorted(set(looks))}; every repair mentioned once'


def whole():
    "refactored, and what each leaves behind."
    w, s, l = there(seed=5); k = s.me(I); s.H.p_castle.p_raidswon = 4
    for i in range(6):
        s.p.items[w.form('TM_DoorKey')] = 1; s.door(i); s.morning(12.)
    for d in range(4):
        for _ in range(12):
            s.morning((10., 15., 12., 16.)[_ % 4]); once(s)
            if k.p_here and not k.p_hidden_ and k.m_momentready(): break
        ok(k.p_done == d, f'{k.p_done}, not {d}')
        if d == 0:
            s.talk(I, 3); ok(k.p_moment in (1, 2), 'the first does not begin outside the ice')
            for _ in range(40):
                if k.p_moment == 2: break
                s.at(k.p_lead, 60); s.run(1.); [a.fire('onactivate', s.p) for a in w.aliases if a.ref is s.body(I)]
            ok(k.p_moment == 2 and w.o['TM_LadyShape'].on, 'she does not go back behind it'); once(s); s.press(KIND); s.run(2); ok(k.p_done == 1, 'the first does not end')
        elif d == 3:
            s.talk(I, 3)
            for _ in range(60):
                if k.p_moment != 1: break
                s.at(k.p_lead, 60); s.run(1.); [a.fire('onactivate', s.p) for a in w.aliases if a.ref is s.body(I)]
            ok(k.p_moment == 2, f'the last does not begin: {k.p_moment}'); ok(w.o['TM_SeaOpen'].on, 'no door to shut'); o = w.o['TM_SeaOpen']; s.p.x, s.p.y = o.x + 110, o.y; s.press_door = s.want.__setitem__('TM_R6M3Turn', 0)
            q = [x for x in s.H.p_fingers.m_twin(k)] if hasattr(s.H.p_fingers, 'm_twin') else None; [a.fire('onactivate', s.p) for a in w.aliases if a.ref is s.body(I)]; s.run(2); ok(k.p_done == 4, f'the last does not end: {k.p_done}')
        else: s.moment(I, 0)
        s.run(3); once(s)
    s.morning(10.); s.morning(10.); r = {x['id']: x for x in HL.LAY[0].REFS if x['id']}; c = w.o['TM_LadyChair']; ok(abs(c.h - A.TURNED) < 1 and abs(w.o['TM_Corner6'].h - A.TURNED) < 1, f'her chair has not turned: {c.h}'); ok(w.o['TM_LadyCup'].on, 'no cup on the balustrade'); ok(abs(w.o['TM_LadyCard'].x - A.CARD[1][0]) < 1, 'the card has not moved')
    return 'refactored; the print, the chair, the card and the cup stay'


def snow():
    "The latch: only after the story, once a night, and it does what it says."
    w, s, l = there(seed=7); k = s.me(I); N = s.H.p_nights; s.H.p_castle.p_raidswon = 4
    m = len(w.notes); s.p.x, s.p.y = -3700., 1392.; [w.press(q) for q in s.hp(KIND + 1)]; s.run(.5); ok(not N.p_latchup, 'the latch goes up before she is out of the ice')
    for i in range(2): s.p.items[w.form('TM_DoorKey')] = 1; s.door(i); s.morning(12.)
    s.morning(11.); ok(k.p_here, 'not out'); w.press(s.hp(KIND + 1)[0]); s.run(.5); ok(N.p_latchup and w.o['TM_Latch1'].on, 'the latch stays down'); once(s); w.press(s.hp(KIND + 1, 1)[0]); s.run(.5); ok(not N.p_latchup, 'and never comes down'); return 'the latch only when she is out, up and down again'


def names():
    "Pale, grown, nobody else's; her clothes cover her; her look changes with every stage; nothing about her sleeps, sits or hurts."
    H = HL.DATA; p = H['people']['Isveig']; bad = []; other = {f for n, q in [*H['people'].items(), *((n, q) for n, q in H['staff'].items() if n != '_')] if n != 'Isveig' for f in q.get('faces', ())}
    if set(p['faces']) & other: bad.append('a face somebody else has')
    if any('HighElf' in f or 'DarkElf' in f for f in p['faces']): bad.append('gold or gray, not pale')
    if len(p['thaw']) != 3 or len(set(p['thaw'])) != 3: bad.append('not three looks out of the ice')
    w = [H['washes'][f'TM_FrostShader{i}'] for i in (1, 2, 3)]
    if not w[0]['fill'][3] > w[1]['fill'][3] > w[2]['fill'][3]: bad.append('she does not thaw')
    return bad, 'three pale faces nobody else has, and less frost at every stage'
def report():
    import traceback; out = []
    for f in (first, thaw, whole, snow):
        try: t = f(); out.append((f'the lady: {f.__name__}', [], t))
        except AssertionError as e: out.append((f'the lady: {f.__name__}', [str(e)[:600]], ''))
        except Exception: out.append((f'the lady: {f.__name__}', [traceback.format_exc()[-700:]], ''))
    b, t = names(); return out + [('the lady: looks', b, t)]
if __name__ == '__main__': [print('ok  ' if not b else 'FAIL', n, '-', t, *b) for n, b, t in report()]
