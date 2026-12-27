#!/usr/bin/env bash
# Recreate 22 Blender camera scenes directly from the web meshes, offline.
set -euo pipefail
cd "$(dirname "$0")/.."
export XDG_CACHE_HOME="$PWD/build/cache"
mkdir -p build/cache
.venv/bin/python tools/unpack_survey.py --write
blender -b -noaudio -t 2 --factory-startup --python-exit-code 1 -P model/survey.py
blender -b model/SZPU-Xili-Photo.blend -noaudio -t 2 --python-exit-code 1 -P tools/validate_survey.py -- "$@"
if [ "${1:-}" = "--render" ]; then .venv/bin/python tools/photo_accuracy.py --motion; fi
