#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export XDG_CACHE_HOME="$PWD/build/cache"
mkdir -p build/cache build/match
.venv/bin/python - <<'PY'
import sys, json
from pathlib import Path
sys.path.insert(0,"tools")
from unpack_survey import unpack
photos={i["slug"]:i for i in json.loads(Path("src/catalog.json").read_text())}
for key in json.loads(Path("src/plates.json").read_text()):
    raw=unpack(Path("public/survey")/(key+".glb"),photos[key])[1]
    (Path("build/match")/(key+".jpg")).write_bytes(raw)
PY
blender -b model/SZPU-east.blend -noaudio -t 2 --python-exit-code 1 -P model/match.py
blender -b model/SZPU-Match.blend -noaudio -t 2 --python-exit-code 1 -P tools/validate_pairs.py
