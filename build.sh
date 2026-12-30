#!/bin/bash
# Rebuild the whole mod from source. First time: tools/bootstrap.sh. Then: ./build.sh, ./build.sh check to run every check, and ./build.sh check touched to run only those that the last changes touch.
set -euo pipefail
cd "$(dirname "$0")"; T=${TM_TOOLS:-/opt}; P=$T/tmvenv/bin/python; export CAPRICA=${CAPRICA:-$T/caprica-build/Caprica/Caprica} OMP_NUM_THREADS=1
python3 tools/ids.py || [ $? = 3 ]; $P tools/worn_list.py
echo "textures and scripts"; $P tools/textures.py build & a=$!; bash tools/compile.sh & c=$!
[ -f build/plugin-bin/plugin.dll ] && [ build/plugin-bin/plugin.dll -nt src/plugin/Program.cs ] && [ build/plugin-bin/plugin.dll -nt src/plugin/Check.cs ] || dotnet build src/plugin/plugin.csproj -c Release -o build/plugin-bin -v q --nologo
wait $a; wait $c; $P tools/sheets.py build
echo "furnishings"; $P tools/props.py build
echo "building";    $P tools/shell.py build
echo "navigation";  $P tools/navmesh.py build
echo "plugin";      $P tools/spec.py; dotnet build/plugin-bin/plugin.dll build/spec.json build/out data/formids.json
cp data/formids.json build/formids-open.json; dotnet build/plugin-bin/plugin.dll build/spec-open.json build/open build/formids-open.json  # the spare one, which always draws everything
python3 tools/ids.py || { [ $? = 3 ] && bash tools/compile.sh; }
echo "lines";       $P tools/voice.py export  # every spoken line, for whoever makes voices on the PC (PC-FINISH.md)
echo "sounds";      $P tools/audio.py build
echo "package";     python3 tools/package.py
if [ "${1:-}" = check ]; then $P checks/run.py "${@:2}"; fi
