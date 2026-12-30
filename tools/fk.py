"""Search the vanilla record table: fk.py Type regex [Type regex ...]"""
import json,re,sys,os
fk=json.load(open(os.environ.get('TM_FK','build/fk.json')))
a=sys.argv[1:]
for t,r in zip(a[::2],a[1::2]):
    m=[f"{k}={v[1]:06X}{'' if v[0]=='Skyrim.esm' else ':'+v[0][:4]}" for k,v in fk[t].items() if re.search(r,k,re.I)]
    print(f"[{t}/{r}] {len(m)}:",' '.join(m[:int(os.environ.get('N','60'))]))
