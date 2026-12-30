"""Run once for every release, after the last build: writes down in which order the switches of the house stand. A save remembers each by its number, so
later versions keep this order and put new ones at the end (tools/house_spec.py does that by itself, checks/files.py looks after it)."""
import json, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def now():
    P = {}
    def go(x):
        if isinstance(x, dict): x.get('Name') in ('NamesA', 'NamesB') and P.setdefault(x['Name'], x.get('Data', x.get('Strings', x.get('Value')))); [go(v) for v in x.values()]
        elif isinstance(x, list): [go(v) for v in x]
    go(json.load(open('build/spec.json'))); return list(P['NamesA']) + list(P['NamesB'])


if __name__ == '__main__':
    n = now(); f = 'data/switches.json'; was = json.load(open(f)) if os.path.exists(f) else []; assert n[:len(was)] == was, 'the order is not the one that was released'
    json.dump(n, open(f, 'w'), indent=0); print(f'{len(n)} switches, {len(n) - len(was)} of them new')
