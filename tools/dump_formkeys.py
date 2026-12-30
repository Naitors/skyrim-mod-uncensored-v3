"""Turn the Mutagen.Bethesda.FormKeys tables into one JSON: {type: {editorid: [plugin, formid]}}."""
import re,sys,json,pathlib
root=pathlib.Path(sys.argv[1]); out={}
mods={'Skyrim':'Skyrim.esm','Update':'Update.esm','Dawnguard':'Dawnguard.esm','HearthFires':'HearthFires.esm','Dragonborn':'Dragonborn.esm'}
for d,plug in mods.items():
    for f in sorted((root/d).glob('*.cs')):
        t=f.stem.replace('Hardcoded','')
        for m in re.finditer(r'public static FormLink<\w+> (\w+) => Construct\((0x[0-9a-fA-F]+|\d+)\)',f.read_text(errors='replace')):
            out.setdefault(t,{}).setdefault(m[1],[plug,int(m[2],0)])
json.dump(out,open(sys.argv[2],'w'))
print({k:len(v) for k,v in out.items()})
