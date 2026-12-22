---
name: pr-feedback
description: "Follow an authorized PR through CI, reviewer feedback, corrections and delivery; persist external waits and revalidate new commits."
---

# PR feedback

Use the prepared provider, pinned code and [delivery contract](../../shared/delivery.md).
The common runtime handles waits and delivery; do not build a second polling loop
or interpret a session-start hook as a scheduler.

Investigate failed checks and actionable feedback. Necessary in-scope corrections
become small linked tickets in the existing run. Preserve IDs and resolution
history; contest unsupported findings with a focused independent assessment.

Use short comms for authorized reviewer responses. Resolve threads only when the
policy allows it and verification supports the fix. An informative review is not
an automatic formal approval or request-changes. Respect explicit user direction
and the existing provider/harness workflow.

Use `tools/nightcrawler.py status <work>`, `run <work>` or scheduled `tick <work>`.
Do not restart explicitly paused/cancelled work. Notify only for delivery,
necessary human action or an unrecovered problem.
