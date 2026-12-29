#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
deps=$(mktemp -d)
trap 'rm -rf "$deps"' EXIT
python3 -m pip install --quiet --target "$deps" beautifulsoup4==4.13.4 pillow==11.3.0 imageio-ffmpeg==0.6.0
export PYTHONPATH="$deps" PYTHONDONTWRITEBYTECODE=1
python3 .checks/check_rss.py
python3 .checks/test_guard.py
python3 .checks/guard.py
if [ -n "${CF_PAGES_COMMIT_SHA:-}" ]; then
  printf '%s\n' "$CF_PAGES_COMMIT_SHA" >duplicate-check.txt
fi
