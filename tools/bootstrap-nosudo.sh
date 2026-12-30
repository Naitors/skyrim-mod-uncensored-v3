#!/bin/bash
# The same tools as tools/bootstrap.sh, on any x86-64 Linux (Arch and CachyOS too), without root and without touching the system.
# Everything goes into one folder, which can simply be deleted afterwards:
#   tools/bootstrap-nosudo.sh                 into ~/.local/share/tallowmound-tools
#   TM_TOOLS=/some/dir tools/bootstrap-nosudo.sh
# Then, in every new shell, before building or checking:   source "$TM_TOOLS/env.sh"     (the last line printed says which)
# From: conda-forge's packages (through micromamba's own release), Ubuntu's archive for two fonts and a word list, then the
# projects' own repositories as in bootstrap.sh. About 3 GB.
set -euo pipefail
cd "$(dirname "$0")/.."; ROOT=$PWD; T=$(realpath -m "${TM_TOOLS:-$HOME/.local/share/tallowmound-tools}"); mkdir -p "$T/share" "$T/get"
[ "$(uname -m)" = x86_64 ] || { echo "This needs an x86-64 Linux."; exit 1; }
fetch() { # url sha256 file
  [ -f "$3" ] && echo "$2  $3" | sha256sum -c --quiet 2>/dev/null && return; curl -fsSL --retry 3 -o "$3.part" "$1"; echo "$2  $3.part" | sha256sum -c --quiet || { echo "Not the file that was expected: $1"; exit 1; }; mv "$3.part" "$3"; }
fetch https://github.com/mamba-org/micromamba-releases/releases/download/2.10.0-1/micromamba-linux-64 73ffc9f5294c552c6abf3c647a014e3076a19e6dccd01286302e923a1cba9d1d "$T/get/micromamba"; chmod +x "$T/get/micromamba"
export MAMBA_ROOT_PREFIX=$T/mamba MAMBARC=/dev/null CONDARC=/dev/null; E=$T/mamba/envs/tm
[ -x "$E/bin/dotnet" ] && [ -x "$E/bin/clang++" ] && [ -x "$E/bin/zstd" ] || "$T/get/micromamba" create -y -q -n tm -c conda-forge --override-channels python=3.13 dotnet-sdk=10.0 cxx-compiler clangxx cmake ninja libboost-devel fmt=9 pugixml git patch zstd tar binutils
U=https://archive.ubuntu.com/ubuntu/pool
fetch $U/main/f/fonts-dejavu/fonts-dejavu-core_2.37-8_all.deb 40049660c194f3b8a2541fc7369efebb10e9f94bdac836a2f38fafedd10fa73a "$T/get/dejavu.deb"
fetch "$U/main/f/fonts-freefont/fonts-freefont-ttf_20211204+svn4273-2_all.deb" c8283ec9ca390e6ad8d2114cb0942182db62bb97f5142c2f955218fc5f2027b4 "$T/get/freefont.deb"
fetch $U/universe/s/scowl/wamerican-large_2020.12.07-2_all.deb 3936847a67f7d5f939071262b1089b755612f1f548b617e78658c9420d99e16b "$T/get/words.deb"
for d in dejavu freefont words; do W=$(mktemp -d); ( cd "$W"; "$E/bin/x86_64-conda-linux-gnu-ar" x "$T/get/$d.deb"; PATH="$E/bin:$PATH" tar -xf data.tar.* -C "$W" ./usr/share ); cp -r "$W/usr/share/." "$T/share/"; rm -rf "$W"; done
cat > "$T/env.sh" <<X
export TM_TOOLS='$T' TM_SHARE='$T/share' CAPRICA='$T/caprica-build/Caprica/Caprica' DOTNET_ROOT='$E/lib/dotnet' DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
export PATH='$E/bin':"\$PATH"
X
printf 'find_package(pugixml CONFIG REQUIRED)\nif(NOT TARGET pugixml::static)\n  add_library(pugixml::static INTERFACE IMPORTED)\nendif()\n' > "$T/get/pugi.cmake"   # there is only the shared one here
source "$T/env.sh"; export TM_HAVE=1 CXX="$E/bin/x86_64-conda-linux-gnu-g++" TM_CMAKE="-DCMAKE_PROJECT_INCLUDE=$T/get/pugi.cmake -DCMAKE_PREFIX_PATH=$E -DCMAKE_EXE_LINKER_FLAGS=-Wl,-rpath,$E/lib"
[ -d "$DOTNET_ROOT" ] || { DOTNET_ROOT=$(dirname "$(realpath "$E/bin/dotnet")"); sed -i "s#DOTNET_ROOT='[^']*'#DOTNET_ROOT='$DOTNET_ROOT'#" "$T/env.sh"; }
tools/bootstrap.sh
echo "Now, and in every new shell:  source '$T/env.sh'"
