#!/usr/bin/env bash
# High-resolution Cycles views. Accept pairs, paths, general, or individual shot IDs.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/cache delivery
export XDG_CACHE_HOME="$PWD/build/cache"
# Stills may be generated from an updated model while an older film remains
# archived. Keep those two provenance checks independent.
if [[ -e build/final-model.sha256 ]]; then
  sha256sum -c build/final-model.sha256
elif [[ -e build/runs/model.sha256 ]]; then
  sha256sum -c build/runs/model.sha256
fi
blender -b model/SZPU-east.blend -noaudio -t 3 --python-exit-code 1 -P model/portfolio.py -- "$@"

