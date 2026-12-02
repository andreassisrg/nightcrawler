#!/usr/bin/env bash
# Check the nightcrawler plugin from this working copy.
#
#   scripts/evaluate.sh            validate + component/token report
#   scripts/evaluate.sh --strict   also fail on validator warnings
#   scripts/evaluate.sh --eval     also run the eval suite in evals/ (spends API credit)
#
# Extra args after `--` go to `claude plugin eval`, e.g.:
#   scripts/evaluate.sh --eval -- --case 'tdd*' -j 4

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NAME="$(sed -n 's/^ *"name": *"\([^"]*\)".*/\1/p' "$ROOT/.claude-plugin/plugin.json" | head -1)"

strict=()
run_eval=0
eval_args=()

while (($#)); do
  case "$1" in
    --strict) strict=(--strict) ;;
    --eval) run_eval=1 ;;
    --) shift; eval_args=("$@"); break ;;
    -h|--help) sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

command -v claude >/dev/null || { echo "claude CLI not found on PATH" >&2; exit 1; }

section() { printf '\n\033[1m== %s\033[0m\n' "$1"; }

section "Validate manifest and skills"
claude plugin validate ${strict[@]+"${strict[@]}"} "$ROOT"

section "Components and token cost"
claude --plugin-dir "$ROOT" plugin details "$NAME"

if ((run_eval)); then
  section "Eval suite"
  if [[ ! -d "$ROOT/evals" ]]; then
    echo "No evals/ directory yet; add cases as evals/<case>/case.yaml (or prompt.md + graders/*.md)." >&2
    exit 1
  fi
  claude plugin eval "$ROOT" ${eval_args[@]+"${eval_args[@]}"}
fi
