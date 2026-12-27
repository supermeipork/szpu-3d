#!/usr/bin/env bash
# Production renders share one checked camera table and one packed model.
# Only run on a new output directory or resume that same checked build.
set -euo pipefail
cd "$(dirname "$0")/.."
export MALLOC_ARENA_MAX=2 OPENBLAS_NUM_THREADS=1
export XDG_CACHE_HOME="$PWD/build/cache"
mkdir -p build/{cache,runs}
node tools/bake_paths.mjs
node tools/panoramas.mjs --poses
if [[ ! -f build/runs/model.sha256 ]]; then
  if compgen -G 'build/runs/*.png' >/dev/null || compgen -G 'build/panorama/*.png' >/dev/null; then
    echo 'Raw files exist without a model record'
    exit 1
  fi
  sha256sum model/SZPU-east.blend src/routes.js public/models/east-walk.png public/models/east-grade.png model/trace.py build/paths.json >build/runs/model.sha256
fi
sha256sum -c build/runs/model.sha256
cp build/runs/model.sha256 build/final-model.sha256
node tools/route_test.mjs
.venv/bin/python tools/street_geometry.py
.venv/bin/python tools/check_entrance.py
node tools/woodland_test.mjs
node tools/street_instances.mjs
blender -b model/SZPU-east.blend -noaudio -t 2 --python-exit-code 1 -P tools/validate_blender.py
if [[ "${PREVIEW_PATHS:-0}" == 1 ]]; then
  CHECKS=0.579,1 tools/trace.sh willow
  CHECKS=0.62891 tools/trace.sh jun
fi
echo "PORTFOLIO $(date -u)"
if [[ ! -e build/current-stills.sha256 ]] || ! sha256sum -c build/current-stills.sha256 --quiet; then
  RENDER_AGAIN=1 tools/stills.sh pairs paths general
  sha256sum model/SZPU-east.blend model/portfolio.py model/plate_light.py src/catalog.json src/angles.json delivery/西丽湖-*.png >build/current-stills.sha256
fi
node tools/plates.mjs
node tools/detail_views.mjs
.venv/bin/python tools/plate_metrics.py delivery build/plate-quality.json
echo "PANORAMAS $(date -u)"
tools/regions.sh willow jun
node tools/panoramas.mjs
echo "PATHS $(date -u)"
sha256sum -c build/runs/model.sha256
tools/trace.sh willow jun > build/paths-final.log 2>&1 || { tail -12 build/paths-final.log; exit 1; }
echo "ENCODE $(date -u)"
.venv/bin/python -u tools/encode.py willow jun --publish
node tools/chapters.mjs
node tools/panorama_alignment.mjs
sha256sum -c build/final-model.sha256
echo "READY $(date -u)"

