# Review report

Keep findings short and cite exact lines in the reviewed version. The main agent
consolidates the selected axes; an individual reviewer can return this format
through its native task result. Use an axis file only when useful.

```markdown
# Review: <work or PR>

- Reviewed: <repository, base and full head SHA/local snapshot>.
- Coverage: <axes, requirements, actual checks and limitations; changed code read in full, sampled or unread>.
- Unverified: <skipped tests and behavior never run against a real service, with what was tried>.
- Prior findings: <known findings from PR threads and earlier reports, with current status>.
- Reviewers: <native context references or independence limitation>.
- Final applicability: <final code identity; affected conclusions rechecked and why others still apply>.

## Findings

### <Stable ID> — <Defect>
<Trigger, demonstrated problem and consequence in 2–3 short lines.>
- Where: <file:lines or PR diff link>.
- Evidence: <short reproduction/example or reference>.
- Status: <open | resolved | accepted; resolution evidence or actual acceptance decision reference>.
```

With no necessary findings write `No problems found.` No speculative backlog is
required. Optional suggestions appear only when requested and do not block delivery,
except [maintainability findings](review-process.md#maintainability-findings) with a
concrete consequence, which are marked optional.
Preserve B/I/S/P/Q/A IDs and C for external feedback. Verify a resolution instead
of accepting an implementer's claim. Keep old formats readable; no schema migration
or duplicate test/checkpoint record is required.
