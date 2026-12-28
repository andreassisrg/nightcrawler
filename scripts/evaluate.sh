#!/usr/bin/env bash
# Package checks only; never launch agents, execute tickets or call paid models.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
case "${1:-}" in
  '') host=0 ;;
  --host) host=1 ;;
  -h|--help) echo "Usage: scripts/evaluate.sh [--host]"; exit 0 ;;
  *) echo "Usage: scripts/evaluate.sh [--host]" >&2; exit 2 ;;
esac
(($# <= 1)) || { echo "Usage: scripts/evaluate.sh [--host]" >&2; exit 2; }
python3 -B "$ROOT/scripts/check_package.py" "$ROOT"
(cd "$ROOT" && python3 -B -m unittest discover -s tests -v)
if ((host)); then
  claude plugin validate "$ROOT"
fi
