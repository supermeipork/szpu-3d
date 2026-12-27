#!/usr/bin/env bash
# Optional geometry and test dependencies. A web-only build only requires npm ci.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build qa references/terrain public/{models,materials,atlas,thumbs,photos}
uv venv --allow-existing --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements.txt
uv pip install --python-version 3.13 --only-binary :all: --target .bdeps --no-deps shapely==2.2.0 mapbox-earcut==2.1.0 lxml==6.2.1
if [ "${1:-}" = browser ]; then
  .venv/bin/python -m playwright install chromium
fi
