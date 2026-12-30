"""Could two of the six swap a line? Counts what each says and never says, and lets a simple guesser who has read all the
other lines say whose this one is."""
import collections, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE) + '/tools')
import house_texts as H
WHO = [p['name'] for p in H.PEOPLE]
def lines(i):
    def go(o):
        if isinstance(o, str): return [o]
        if isinstance(o, dict): return [x for v in o.values() for x in go(v)]
        if isinstance(o, (list, tuple)): return [x for v in o for x in go(v)]
        return []
    out = []
    for x in go({k: v for k, v in H.PEOPLE[i].items() if k != 'name'}):
        q = re.findall(r'"([^"]*)"', x) or ([x] if '"' not in x and not x.startswith(('She ', 'Her ', 'He ')) else []); out += [' '.join(q)] if q else []
    return [x for x in dict.fromkeys(out) if len(x.split()) > 3]
def feats(t): w = re.findall(r"[a-z']+|[.?!,]", t.lower()); c = t.lower(); return [('w', a) for a in w] + [('b', a, b) for a, b in zip(w, w[1:])] + [('c', c[i:i + 4]) for i in range(len(c) - 3)] + ([('CAPS',)] * 3 if re.search(r'\b[A-Z]{4,}\b', t) else [])
def test():
    N = len(WHO); L = [lines(i) for i in range(N)]; bad = []; every = collections.Counter(re.sub(r'\W+', ' ', x.lower()) for q in L for x in q); bad += [f'said twice in the house: "{k}"' for k, n in every.items() if n > 1]
    never = {0: r'\bdead\b', 4: r'\b[Bb]lood\b'}; only = {r'\bdarling\b': 4, r'(?:, love\b|\blove,|^Love\b)': 2, r'\b[A-Z]{4,}\b(?! NOT)': 3}
    for i, q in enumerate(L):
        for x in q:
            if i in never and re.search(never[i], x): bad.append(f'{WHO[i]} would never say that: "{x}"')
            for r, w in only.items():
                if i != w and re.search(r, x): bad.append(f'{WHO[i]} sounds like {WHO[w]}: "{x}"')
    said = [' '.join(q) for q in L]
    if N > 6:
        for x in L[6]:
            if re.search(r'\b(cold|colder|freez\w*|froze\w*)\b', x, re.I): bad.append(f'{WHO[6]} would never call it that: "{x}"')
    if N > 7:
        for x in L[7]:
            if '?' in x or re.search(r'\b(please|sorry|feel\w*)\b', x, re.I): bad.append(f'{WHO[7]} would never say that: "{x}"')
            bad += [f'{WHO[7]} goes on too long: "{z}"' for z in re.split(r'[.!?]+', x) if len(z.split()) > 10]
        n_ = [len(z.split()) for x in L[7] for z in re.split(r'[.!?]+', x) if z.strip()]
        if sum(n_) / len(n_) > 5.5: bad.append(f'{WHO[7]} talks too much: {sum(n_) / len(n_):.1f} words to a sentence')
    short = [100 * len(re.findall(r"\w'(?:t|re|ll|ve|m|d)\b", ' '.join(q))) / len(' '.join(q).split()) for q in L]
    if short[1] > 2.5 or min(short[0], *short[2:]) < 3: bad.append(f'Azhkarra should be the formal one: {short}')
    C = [collections.Counter(f for x in q for f in feats(x)) for q in L]; V = len(set().union(*C)); right = n = 0; wrong = []
    for i, q in enumerate(L):
        for x in q:
            F = feats(x); mine = collections.Counter(F); s = []
            for j in range(N): tot = sum(C[j].values()) - (len(F) if i == j else 0); s.append(sum(math.log((C[j][f] - (mine[f] if i == j else 0) + .1) / (tot + .1 * V)) for f in F))
            k = max(range(N), key=s.__getitem__); right += k == i; n += 1
            if k != i: wrong.append(((s[k] - s[i]) / len(F), WHO[i], WHO[k], x))
    if right / n < .4: bad.append(f'a guesser only gets {right / n:.0%} of the lines right')
    return bad, f'{n} lines by {N} people, no two alike; a guesser who never saw the line names the speaker {right / n:.0%} of the time, where chance is {1 / N:.0%}', sorted(wrong, reverse=True)
if __name__ == '__main__':
    b, t, w = test(); print(t); [print('  ', x) for x in b]; print(collections.Counter((a, c) for _, a, c, _ in w).most_common(8)); [print(f'{s:.2f} {a} -> {c}: {x[:150]}') for s, a, c, x in w[:25]]
