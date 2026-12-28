# Implement one ticket

Work on the assigned ticket in its supplied worktree. Read the ticket, relevant
PRD decisions, dependency results and project conventions. Use
[tdd](../tdd/SKILL.md) and its [test discipline](../tdd/tdd.md) for meaningful red/green
feedback, then verify acceptance and affected regressions.

Make coherent implementation choices inside the approved scope. Correct defective
tests or fixtures against requirements, explaining the reason and preserving
intended behavior/coverage. An invalid test is not a reason to stop forever.

Update only your ticket's actual checkpoint, checks/results, decisions and remaining
blockers. Record useful commands and code references, with minimal evidence rather
than log dumps. Commit according to project rules and refresh against the integration
branch before handoff when needed. The main agent owns merges and publication.

Tell the main agent about created resources and cleanup obligations before handing
back. Return ticket/branch, verification and a short outcome or root cause first.
No JSON report schema is required. Investigate routine failures independently;
report an exceptional blocker only when no permitted recovery remains.
