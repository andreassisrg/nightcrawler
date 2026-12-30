---
name: code-review
description: "Review pinned code along independent behavior and implementation axes, reporting only evidenced necessary defects. Supports third-party review-only work without implementation or implicit publication. Use for /code-review."
license: "MIT. Adapted from mattpocock/skills, Copyright (c) 2026 Matt Pocock. See THIRD_PARTY_NOTICES.md."
---

# Code review

Review behavior and implementation independently, using [review-process.md](../../shared/review-process.md) and [review-template.md](../../shared/review-template.md). Pin the code and give each axis its own fresh reviewer context, separate from the implementer and from the other axis, when supported. Record any independence limitation. Return axis reports to the main agent; separate files are optional when useful.

- Behavior: IDs B1 onward (optional file `review/prd-review.md`). Check the complete PRD at final review: stories, scenarios, acceptance and approved exclusions; verify interactions between tickets. For ticket-level review restrict scope to necessary acceptance and integration risk. Missing specifications limit claims, not all technical review.
- Implementation: IDs I1 onward (optional file `review/standards-review.md`). Check correctness, explicit project rules and shared contracts, including applicable PRD decisions and optional architecture detail. Judge structure by [maintainability findings](../../shared/review-process.md#maintainability-findings).

Both reviewers read [defect-checks.md](../../shared/defect-checks.md) and apply it to the whole diff. Behavior starts from user flows and states; implementation starts from writes, concurrency and failures. Overlap between them is useful.

For each required finding show code location, triggering condition, consequence and supporting evidence. A code smell is a lead until its consequence in this code is shown; personal style is never a finding. Do not produce speculative improvement backlogs unless requested. Skip issues already adequately enforced by tooling unless the changed code demonstrates a real escape.

A clean result is valid. Preserve IDs, deduplicate defects and verify resolution. Corrections follow linked tickets only when implementation is authorized. Revalidate affected conclusions after changes instead of restarting every review. For third-party review-only work never implement fixes; consolidate short findings and publish only under an explicit user choice.
