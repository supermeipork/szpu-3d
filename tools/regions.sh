#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export XDG_CACHE_HOME="$PWD/build/cache"
node tools/bake_paths.mjs
if [[ -e build/runs/model.sha256 ]]; then sha256sum -c build/runs/model.sha256; fi
blender -b model/SZPU-east.blend -noaudio -t 3 --python-exit-code 1 -P model/regions.py -- "$@"
node tools/regions.mjs "$@"
node tools/panoramas.mjs --ready
