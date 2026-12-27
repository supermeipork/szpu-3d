#!/bin/bash
set -euo pipefail
id=${1:-east}
mkdir -p build public/models
export XDG_CACHE_HOME="$PWD/build/cache"
export npm_config_cache="$PWD/build/npm-cache"
node --input-type=module -e "import {viewsFor} from './src/views.js'; console.log(JSON.stringify(viewsFor(process.argv[1])))" "$id" > build/"$id"-views.json
for texture in palm crown{0..3}; do
  dest="build/$texture.png"
  if [[ ! -s "$dest" && -s "model/foliage/$texture.png" ]]; then
    cp "model/foliage/$texture.png" "$dest"
  fi
  if [[ "${RENDER_FOLIAGE:-0}" = 1 || ! -s "$dest" ]]; then
    blender -b -noaudio -t 3 --factory-startup --python-exit-code 1 -P model/canopy.py > build/leaves.log 2>&1
    break
  fi
done
blender -b -noaudio -t 3 --factory-startup --python-exit-code 1 -P model/build.py -- "$id" > build/"$id".log 2>&1 || { tail -40 build/"$id".log; exit 1; }
grep -E 'ASSEMBLED|SAVED|GLB' build/"$id".log
.venv/bin/python tools/shade.py "$id"
.venv/bin/python tools/walkmap.py "$id"
tools/pack.sh "$id"
if [[ "$id" == "east" ]]; then
  OPENBLAS_NUM_THREADS=1 .venv/bin/python tools/road_light.py
  .venv/bin/python tools/check_road_light.py
  OPENBLAS_NUM_THREADS=1 .venv/bin/python tools/lamps.py
  .venv/bin/python tools/check_lamps.py
fi
ls -lh model/SZPU-"$id".blend public/models/"$id".glb
