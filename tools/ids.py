"""Tells the older scripts which number the house has. Exit code 3 when the file changed, so the build compiles once more."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); p = R + '/src/papyrus/TM_Ids.psc'
ids = json.load(open(R + '/data/formids.json')); ids = ids.get('ids', ids); s = open(p).read()
n = re.sub(r'(Function Home\(\) Global\s+Return )0x[0-9A-Fa-f]+', lambda m: m.group(1) + f"0x{int(str(ids.get('TM_HomeQuest', 0)), 0) if isinstance(ids.get('TM_HomeQuest', 0), (str, int)) else 0:06X}", s)
if n != s: open(p, 'w').write(n); sys.exit(3)
