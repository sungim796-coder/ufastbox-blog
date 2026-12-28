#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
deps=$(mktemp -d)
trap 'rm -rf "$deps"' EXIT
python3 -m pip install --quiet --target "$deps" beautifulsoup4==4.13.4
export PYTHONPATH="$deps" PYTHONDONTWRITEBYTECODE=1
python3 .checks/test_guard.py
echo "<title>QA A</title><main><h1>QA A</h1><p>QA body A</p></main>" >posts/qa-a.html
echo "<title>QA B</title><main><h1>QA B</h1><p>QA body A</p></main>" >posts/qa-b.html
python3 .checks/guard.py
if [ -n "${CF_PAGES_COMMIT_SHA:-}" ]; then
  printf '%s\n' "$CF_PAGES_COMMIT_SHA" >duplicate-check.txt
fi
