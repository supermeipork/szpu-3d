#!/usr/bin/env bash
# Requires a Vite server on port 5281 and a browser from tools/preview_browser.sh.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/{photos,atlas} public/{photos,atlas,thumbs} qa references
if [ "$#" -eq 0 ]; then set -- east west north; fi
for park in "$@"; do
 case "$park" in east|west|north) ;; *) echo "Unknown campus" >&2; exit 1;; esac
done
for park in "$@"; do
 if [ "$park" = east ]; then
  .venv/bin/python tools/reflections.py
  cp build/east-{probes,glass}.webp public/models/
  .venv/bin/python tools/mobile_overview.py
  cp build/east-overview.webp public/models/
 fi
done
SIZE=1536 .venv/bin/python -u tools/posters.py "$@"
.venv/bin/python -u tools/atlas.py "$@"
for park in "$@"; do
 cp build/photos/"$park"[0-9]*.webp public/photos/
 cp build/atlas/"$park".webp public/atlas/
done
node tools/thumbs.mjs
if [ "${METADATA:-1}" = 1 ]; then .venv/bin/python tools/provenance.py; fi
