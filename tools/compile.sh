#!/bin/bash
# Compile every script. Usage: tools/compile.sh [out dir]
set -e
cd "$(dirname "$0")/.."; ROOT=$PWD
CAPRICA=${CAPRICA:-/opt/caprica-build/Caprica/Caprica}
[ -d build/imports ] || { echo "run tools/bootstrap.sh first"; exit 1; }
OUT=$(realpath -m "${1:-build/scripts}"); rm -rf "$OUT"; mkdir -p "$OUT"
W=$(mktemp -d); cd "$W"   # Caprica also searches the current folder, so give it an empty one
"$CAPRICA" -g skyrim --strict -i "$ROOT/src/papyrus/stubs" -i "$ROOT/build/imports" -f "$ROOT/build/imports/TESV_Papyrus_Flags.flg" -o "$OUT" "$ROOT/src/papyrus" 2>&1 | grep -vE "^(Compiling|Adding|Import)" || true
rmdir "$W"
python3 "$ROOT/tools/cleanpex.py" "$OUT"
echo "compiled $(ls "$OUT"/*.pex 2>/dev/null | wc -l) of $(ls "$ROOT"/src/papyrus/*.psc | wc -l)"
