#!/usr/bin/env bash
# A fresh local Chromium profile dedicated to WebGL captures. Exit with Ctrl+C.
set -euo pipefail
cd "$(dirname "$0")/.."
profile=$(mktemp -d)
trap 'rm -rf "$profile"' EXIT
chrome=$(.venv/bin/python - <<'PY'
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 print(p.chromium.executable_path)
PY
)
if [ ! -x "$chrome" ]; then
 chrome=$(find "${PLAYWRIGHT_BROWSERS_PATH:-$HOME/.cache/ms-playwright}" -type f -name chrome-headless-shell | sort -V | tail -1)
fi
"$chrome" --remote-debugging-address=127.0.0.1 --remote-debugging-port=9482 \
 --user-data-dir="$profile" --headless --disable-dev-shm-usage --no-first-run \
 --enable-unsafe-swiftshader --disable-background-networking --window-size=1440,900 about:blank
