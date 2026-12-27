#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export XDG_CACHE_HOME="$PWD/build/cache"
mkdir -p build/cache
node tools/bake_paths.mjs
blender -b model/SZPU-east.blend -noaudio -t 2 --python-exit-code 1 -P model/tracks.py
