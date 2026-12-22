---
name: tdd
description: "Write and record the intended red tests for executable tickets in fresh supported worker contexts. Uses the approved scenario/verification plan and updates each actual checkpoint. Use for /tdd."
---

# TDD

Prepare the red half for one or more explicitly selected executable tickets. Follow [execution-contract.md](../../shared/execution-contract.md) and [ticket checkpoints](../../shared/issue-tracker.md#ticket-checkpoints). Creating a ticket or test does not authorize a run.

Read the input and its dependencies. In version 1 use the Context, Planned verification and Checkpoint sections; only run tickets whose blockers are done and integrated. Legacy tickets keep their old Tests record until explicit migration. A request with no artifact first becomes a prepared ticket through [to-tickets](../to-tickets/SKILL.md).

Give each supported fresh worker [worker.md](worker.md), the ticket path, relevant shared decisions, workspace and branch identity. Prefer parallel frontier tickets only with isolated workspaces and integration. Otherwise serialize affected writes and record the capability reduction; do not silently take over fresh-context work in the coordinator.

Resolve uncertainty using approved priorities/delegation. Investigate, adapt or retry within the limits; exceptional decisions outside authority become checkpoint blockers, while independent tickets proceed. Do not routinely stop Nightshift to interview the user.

Verify the worker's actual red evidence: the intended failure, not a setup error. Update the ticket checkpoint and release it to implementation, not its dependent tickets. The skill itself neither schedules workers nor makes a process persistent; use only actual harness facilities.

Reply briefly with ticket references, red results and next actions. Persistent results belong in tickets, not a second report file.
