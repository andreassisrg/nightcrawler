# Review artifact

Keep each explanation to 2–3 short lines and cite exact file/lines in the reviewed version. A required finding needs a demonstrated defect, violated requirement or concrete risk; optional improvements do not block or automatically create correction work. No findings is a valid result.

```markdown
# <Axis> review: <work>

## Context

- Change: <PR URL or local change>.
- Base: <resolved base identity>.
- Reviewed code: <full head SHA or exact working-tree snapshot identity>.
- Reviewer context: <independent context reference or explicit limitation>.
- Checked against: <requirements/scenarios and project rules; state missing specifications>.
- Coverage: <what was actually inspected or run and limitations>.

## Findings

### <Stable ID> — <Problem>

<Trigger, observed problem and consequence in 2–3 short lines.>

- Where: <file:lines, with a PR diff link when available>.
- Evidence: <brief example or evidence reference>.
- Required result: <observable condition; cite the violated requirement where applicable>.
- Status: <open | resolved>.
- Correction ticket: <reference when authorized correction work exists; otherwise omit>.
- Resolution: <result and evidence; only when resolved>.
```

With no necessary findings, write `No problems found.` under Findings. Optional suggestions belong in a separate section only when requested and do not affect completion. Preserve B/I/S/P/Q/A identifiers and C for external feedback. Reopen a resolved ID only with new evidence of persistence/recurrence. A worker cannot resolve a finding just by claiming its own implementation is correct; verify the required result.

Resolved findings retain their history and evidence. Execution decisions requiring authority outside the agreement are exceptional blockers in the run/ticket, not routine questions appended to every review. Legacy `must fix`, `requires input`, `resolved`, `Tests` and `Resolution` fields remain readable during explicit migration; new correction execution uses tickets instead of duplicate embedded test/checkpoint state.
