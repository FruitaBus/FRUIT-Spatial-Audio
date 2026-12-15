#!/usr/bin/env bash
set -euo pipefail
# Run from the audio checkout with sibling source trees in engine-src and mac-tools.
port="$PWD/mac-tools/port-source"
export PKG_CONFIG="$(brew --prefix)/bin/pkg-config"
test "$(uname -m)" = arm64
grep '^brew ' "$port/Brewfile" | grep -Ev 'create-dmg|gh"' | cut -d '"' -f 2 | xargs brew install
mkdir -p "$port/build/mesa-work"
python3 - "$port" <<'PY'
import json, hashlib, subprocess, sys
from pathlib import Path
port=Path(sys.argv[1])
assets=json.loads((port/'assets.lock.json').read_text())
for key in ('mesa','libclc'):
    a=assets[key]
    dest=port/'build/mesa-work'/a['file'].removesuffix('.xz')
    subprocess.run(['curl','--fail','--location','--retry','3','-o',dest,a['url']],check=True)
    if hashlib.sha256(dest.read_bytes()).hexdigest()!=a['sha256']: raise SystemExit('Invalid '+key)
PY
bash "$port/scripts/build-mesa.sh" "$port/build/mesa-work" "$port/build/mesa"
cmake -S engine-src -B mac-build -G Ninja -DCMAKE_C_COMPILER="$(brew --prefix gcc)/bin/gcc-16" \
 -DCMAKE_CXX_COMPILER="$(brew --prefix gcc)/bin/g++-16" -DCMAKE_BUILD_TYPE=RelWithDebInfo \
 -DMAC_MESA_PREFIX="$port/build/mesa" -DVERSION_OVERRIDE=2026.11.08
cmake --build mac-build --parallel 3 --target engine-legacy basecontent
python3 distribution/mac.py
