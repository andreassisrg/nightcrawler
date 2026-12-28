---
name: pr-feedback
description: "Follow an authorized PR through CI, reviewer feedback, corrections and delivery using native watchers and provider tools."
---

# PR feedback

Read the approved destination and [delivery guidance](../../shared/delivery.md).
Use native provider tools or `gh`/`glab` to inspect the actual PR/head, checks,
conversations and approvals. Reconcile existing progress before acting.

Investigate failed checks and necessary findings. In-scope fixes become small
linked tickets through [implement](../implement/SKILL.md). Judge reviewer/bot claims
on evidence, preserve finding IDs and verify fixes before authorized replies or
thread resolution. Keep informative review separate from formal approval.

Use native watchers, auto-merge, background tasks or scheduling for external waits.
Record their actual identities, conditions and observed code in `run.md`. Revalidate
affected conclusions on new commits. No bespoke polling runtime or session-start
hook pretending to be a scheduler. Honor pause/cancel, keep idle model calls out
of waits, and continue to the agreed destination when eligible.
