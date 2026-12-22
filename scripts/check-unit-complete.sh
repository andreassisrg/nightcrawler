#!/usr/bin/env bash
# Check recorded unit completion without executing its commands or editing it.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if (($# != 1)); then
  echo "usage: $0 <unit.md>" >&2
  exit 2
fi
exec python3 -B "$ROOT/tools/statecheck.py" unit "$1"
