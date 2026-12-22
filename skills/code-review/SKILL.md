---
name: code-review
description: "Review pinned code along independent behavior and implementation axes, reporting only evidenced necessary defects. Supports third-party review-only work without implementation or implicit publication. Use for /code-review."
---

# Code review

Review behavior and implementation independently, using [review-process.md](../../shared/review-process.md) and [review-template.md](../../shared/review-template.md). Pin the code and use separate fresh reviewer contexts when supported; record any independence limitation. Each axis writes its own file.

- Behavior: `review/prd-review.md`, IDs B1 onward. Check the complete PRD at final review: stories, scenarios, acceptance and approved exclusions; verify interactions between tickets. For ticket-level review restrict scope to necessary acceptance and integration risk. Missing specifications limit claims, not all technical review.
- Implementation: `review/standards-review.md`, IDs I1 onward. Check correctness, maintenance risks, explicit project rules and shared contracts, including applicable PRD decisions and optional architecture detail.

For each required finding show code location, triggering condition, consequence and supporting evidence. Code smells and personal style preferences are investigation leads, not automatic findings or requests for user input. Do not produce speculative improvement backlogs unless requested. Skip issues already adequately enforced by tooling unless the changed code demonstrates a real escape.

A clean result is valid. Preserve IDs, deduplicate defects and verify resolution. Corrections follow linked tickets only when implementation is authorized. Revalidate affected conclusions after changes instead of restarting every review. For third-party review-only work never implement fixes; consolidate short findings and publish only under an explicit user choice.
