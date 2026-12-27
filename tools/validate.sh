#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export XDG_CACHE_HOME="$PWD/build/cache"
mkdir -p build/cache
[[ -s build/paths.json ]] || node tools/bake_paths.mjs
for id in east Paths Match Xili-Photo west north; do
  script=tools/validate_blender.py
  if [ "$id" == Match ]; then script=tools/validate_pairs.py; fi
  if [ "$id" == Xili-Photo ]; then script=tools/validate_survey.py; fi
  blender -b model/SZPU-"$id".blend -noaudio -t 2 --python-exit-code 1 -P "$script" -- "$@" >build/validate-"$id".log 2>&1 || { tail -14 build/validate-"$id".log;exit 1; }
  grep -E '(BLEND|RENDER|TRACK|MATCH) PASS' build/validate-"$id".log
  if [ "$id" == Paths ] || [ "$id" == Match ] || [ "$id" == Xili-Photo ]; then continue; fi
  ./node_modules/.bin/gltf-transform validate public/models/"$id".glb >build/validate-"$id"-glb.log 2>&1 || { tail -14 build/validate-"$id"-glb.log; exit 1; }
  grep -E 'No errors found|No warnings found' build/validate-"$id"-glb.log
done
if [[ -e build/east.glb && -e build/east-land.json ]]; then
  node tools/woodland_test.mjs
  node tools/street_instances.mjs
  node tools/windows_test.mjs
  node tools/pavement_test.mjs
  node tools/quality_test.mjs
  .venv/bin/python tools/street_geometry.py
fi
.venv/bin/python tools/unpack_survey.py
.venv/bin/python tools/check_parallax.py
