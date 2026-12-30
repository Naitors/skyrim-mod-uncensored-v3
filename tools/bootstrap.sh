#!/bin/bash
# Everything needed to rebuild the mod, on Ubuntu 24.04. Run as root only if packages are missing; it says which.
# On any other Linux, or without root: tools/bootstrap-nosudo.sh.
#   tools/bootstrap.sh            tools go to /opt, reference material to build/
#   TM_TOOLS=/some/dir tools/bootstrap.sh     put the tools somewhere else
# Every source is the project's own public repository or the distribution's archive, pinned to what was used.
set -euo pipefail
cd "$(dirname "$0")/.."; ROOT=$PWD; T=${TM_TOOLS:-/opt}; REF=$ROOT/build/ref; J=$(nproc); mkdir -p "$REF" "$T"
PK="clang cmake ninja-build libboost-container-dev libboost-filesystem-dev libboost-program-options-dev libfmt-dev libpugixml-dev dotnet-sdk-10.0 python3-venv wamerican-large git fonts-dejavu-core fonts-freefont-ttf"
# tools/bootstrap-nosudo.sh brings all of these itself and says so with TM_HAVE
[ -n "${TM_HAVE:-}" ] || miss=$(for p in $PK; do dpkg -s "$p" >/dev/null 2>&1 || echo "$p"; done)
if [ -n "${miss:-}" ]; then
  if [ "$(id -u)" = 0 ]; then apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq $miss; else echo "Install these first, then run this again: $miss"; exit 1; fi
fi
get() { # name url commit [paths...]
  local d=$REF/$1; if [ ! -d "$d/.git" ]; then git init -q "$d"; git -C "$d" remote add origin "$2"; fi
  if [ "$(git -C "$d" rev-parse HEAD 2>/dev/null || true)" != "$3" ]; then
    if [ $# -gt 3 ]; then git -C "$d" sparse-checkout set --no-cone "${@:4}"; fi
    git -C "$d" fetch -q --depth 1 --filter=blob:none origin "$3"; git -C "$d" checkout -q -f "$3"; fi; }
get caprica  https://github.com/Orvid/Caprica                               e4dee0860914d75e770d3f9ab374f7aba474b701 &
get nifly    https://github.com/ousnius/nifly                               c90c8e9c83715c538c41822271b49f9ae5eb0702 &
get nifxml   https://github.com/niftools/nifxml                             970a6238218a106daaeb89a61bcda0eeaf9d08c4 nif.xml &
get skse     https://github.com/ianpatt/skse64                              8418fe7e6cb1fde02502f3aa3545c44567c5c7e3 '/scripts/' &
get formkeys https://github.com/Mutagen-Modding/Mutagen.Bethesda.FormKeys   650e147f854086b47b91ea80a881751466135256 &
wait
cp "$REF/nifxml/nif.xml" "$REF/nif.xml"
# the script compiler, built for Linux
if [ ! -x "$T/caprica-build/Caprica/Caprica" ]; then
  mkdir -p "$T/caprica-shim"; cp tools/caprica-shim/* "$T/caprica-shim/"; git -C "$REF/caprica" checkout -q -f .; git -C "$REF/caprica" apply "$ROOT/tools/caprica-linux.patch"
  cmake -S "$REF/caprica" -B "$T/caprica-build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=clang++ ${TM_CMAKE:-} -DCMAKE_CXX_FLAGS="-I$T/caprica-shim -msse4.2 -fms-extensions -w -include $T/caprica-shim/pre.h" >/dev/null
  ninja -C "$T/caprica-build" -j"$J" | tail -1
fi
# script declarations: vanilla ones with the script extender's additions appended
python3 -I - "$REF/skse/scripts" build/imports <<'P'
import os, re, sys
S, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True); v = {f.lower(): f for f in os.listdir(S + '/vanilla')}
for f in v.values(): open(f'{O}/{f}', 'wb').write(open(f'{S}/vanilla/{f}', 'rb').read())
for f in os.listdir(S + '/modified'):
    if not f.endswith('.psc'): continue
    m = open(f'{S}/modified/{f}', encoding='latin1').read()
    if f.lower() in v: m = open(f'{S}/vanilla/{v[f.lower()]}', encoding='latin1').read() + '\n' + '\n'.join(l for l in m.splitlines() if not re.match(r'\s*scriptname', l, re.I))
    open(f'{O}/{v.get(f.lower(), f)}', 'w', encoding='latin1').write(m)
P
# names and numbers of everything in the base game
python3 -I tools/dump_formkeys.py "$REF/formkeys/Mutagen.Bethesda.FormKeys.SkyrimSE" build/fk.json >/dev/null
# modelling and sound
PY=$(command -v python3.13 || true); [ -n "$PY" ] || { echo "Python 3.13 is needed (the Blender module is built for it)"; exit 1; }
[ -x "$T/tmvenv/bin/python" ] || "$PY" -m venv "$T/tmvenv"
"$T/tmvenv/bin/pip" install -q --disable-pip-version-check -r tools/requirements.txt
# a second pair of eyes on the meshes, using somebody else's reader
if [ ! -x build/second_opinion ] || [ checks/second_opinion.cpp -nt build/second_opinion ]; then
  O=$(mktemp -d); N=$REF/nifly; ls "$N"/src/*.cpp checks/second_opinion.cpp | xargs -P "$J" -I{} sh -c '${CXX:-g++} -std=c++20 -O1 -w -I"$1/include" -I"$1/external" -c "$2" -o "$3/$(basename "$2").o"' _ "$N" {} "$O"
  ${CXX:-g++} "$O"/*.o -o build/second_opinion; rm -rf "$O"
fi
echo "ready"
