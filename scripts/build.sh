#!/usr/bin/env bash
# One-shot build: source distribution + wheel, with an optional standalone binary.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

python3 -m pip install --quiet --upgrade build
python3 -m build

echo ""
echo "Python packages written to: $ROOT/dist"

if command -v pyinstaller >/dev/null 2>&1; then
  pyinstaller --onefile --name svgraf --paths . svgraf/__main__.py
  echo "Standalone binary written to: $ROOT/dist/svgraf"
else
  echo "PyInstaller not installed; skipped standalone binary."
  echo "Optional: pip install pyinstaller && bash scripts/build.sh"
fi
