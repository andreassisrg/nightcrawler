---
name: implement
description: "Implement prepared tickets continuously with native workers, parallel worktrees, verified integration and independent final review. Resume existing work without discarding progress."
---

# Implement

Own execution through the [native workflow](../../shared/execution-contract.md).
Read the approved agreement, PRD and ticket graph. With no prepared work, use
[to-tickets](../to-tickets/SKILL.md); resolve only genuinely missing planning or authority.

Use fresh native implementers, each briefed with the absolute path of
[worker.md](worker.md) as described in
[Brief every worker](../../shared/execution-contract.md#brief-every-worker), one eligible
ticket, relevant decision pointers and an isolated worktree based on the integration
branch. Prefer parallel frontier work and background native tasks. Reuse existing
owned worktrees with unfinished work. Choose available models internally and keep
contexts small. Honor opt-outs and actual isolation limits.
Keep this division for follow-up requests too: the main agent investigates,
coordinates and integrates; fresh workers implement corrections and scope additions.
If delegation cannot run, report that limitation instead of silently bypassing it.

The implementer uses `tdd`, implements, verifies acceptance and updates its own
ticket. The main agent owns integration and `run.md`; reviewers own their axis
artifacts. No two concurrent writers share a worktree or ticket. Start newly
unblocked tickets as soon as integrated dependencies permit.

Integrate completed candidates serially with Git, resolving conflicts in context
and checking affected interactions. Mark done only after verification/integration.
Per-ticket review is proportional; final independent selected reviews validate the
complete PRD. Necessary corrections return as linked tickets in the same run.
Later approved scope additions still need the applicable agreed final reviews;
an earlier version's review does not automatically cover the new implementation.

Correct faulty tests against requirements and explain why. Preserve meaningful
coverage and original red evidence; never freeze a bad assertion merely because it
was written first. Diagnose infrastructure/quota separately from code problems.
Recover within limits and let unrelated tickets continue. Keep partial progress.

When all work and final reviews pass, continue to [deliver](../deliver/SKILL.md)
without another routine approval. Finish owned resource cleanup and report the
actual result. Never replace native agents with a nested CLI supervisor.
