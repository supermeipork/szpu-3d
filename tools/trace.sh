#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export XDG_CACHE_HOME="$PWD/build/cache"
mkdir -p build/cache build/runs
node tools/bake_paths.mjs
blender -b model/SZPU-east.blend -noaudio -t 3 --python-exit-code 1 -P model/trace.py -- "$@"
