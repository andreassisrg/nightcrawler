#!/usr/bin/env bash
# Run offline checks; --host also validates packaging with the installed Claude CLI.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
case "${1:-}" in
  '') host=0 ;;
  --host) host=1 ;;
  -h|--help) echo "Usage: scripts/evaluate.sh [--host]"; exit 0 ;;
  *) echo "Usage: scripts/evaluate.sh [--host]" >&2; exit 2 ;;
esac
(($# <= 1)) || { echo "Usage: scripts/evaluate.sh [--host]" >&2; exit 2; }
python3 -B "$ROOT/tools/statecheck.py" package "$ROOT"
(cd "$ROOT" && python3 -B -m unittest discover -s tests -v)
if ((host)); then
  claude plugin validate "$ROOT"
fi
