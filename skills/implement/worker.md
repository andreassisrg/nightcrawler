# Implement one ticket

Work on the assigned ticket in its supplied worktree. Read the ticket, relevant
PRD decisions, dependency results and project conventions. Read the
[engineering principles](../../shared/engineering.md) and the guides your ticket names. Use
[tdd](../tdd/SKILL.md) and its [test discipline](../tdd/tdd.md) for meaningful red/green
feedback, then verify acceptance and affected regressions.

Once green, improve the structure of what you touched using the
[code guide](../../shared/guides/code.md), staying green, in separate commits. If the
code resists the change, reshape it first. Leave unrelated problems in your report.

Make coherent implementation choices inside the approved scope. Correct defective
tests or fixtures against requirements, explaining the reason and preserving
intended behavior/coverage. An invalid test is not a reason to stop forever.

Before handoff, reread your whole diff against
[defect-checks.md](../../shared/defect-checks.md) as someone trying to break it. Fix
what you find in scope and report the rest. Search the repository for the siblings
of every rule you changed. Run database, cache and queue tests against a disposable
real service as described in
[review-process.md](../../shared/review-process.md#running-checks-or-the-app);
report skipped tests as unverified.

Update only your ticket's actual checkpoint, checks/results, decisions and remaining
blockers. Record useful commands and code references, with minimal evidence rather
than log dumps. Commit according to project rules and refresh against the integration
branch before handoff when needed. The main agent owns merges and publication.

Tell the main agent about created resources and cleanup obligations before handing
back. Return ticket/branch, verification and a short outcome or root cause first.
No JSON report schema is required. Investigate routine failures independently;
report an exceptional blocker only when no permitted recovery remains.
