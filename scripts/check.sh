#!/usr/bin/env bash
# Full local verification: unit tests + CLI smoke checks.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

python3 -m unittest discover -s tests -v
python3 -m svgraf list > /dev/null
python3 -m svgraf themes > /dev/null

echo ""
echo "All checks passed."
