---
name: implement
description: "Implement executable vertical tickets against their verification record, preserve shared contracts, and prepare verified integration. Uses supported isolated workers and records actual progress. Use for /implement."
---

# Implement

Implement prepared executable tickets against their recorded verification. Follow [execution-contract.md](../../shared/execution-contract.md). An accepted legacy feedback fix must become a linked version 1 ticket before a new contracted execution; do not silently grant report findings implementation authority.

Read ticket acceptance, scenarios, shared decisions, blockers and red record. Assign supported fresh workers using [worker.md](worker.md) with relevant paths and isolated workspaces. Prefer parallel frontier work; serialize only where requested or isolation is unavailable and record the limitation. Never assign two writers to one workspace or silently substitute the coordinator for an independent context.

Workers may adapt technical approaches within approved behavior, public contracts, scope, security and limits. A suspect test is judged against requirements, never weakened for a passing result. Record justified test corrections and their verification.

Verify actual command results, all acceptance criteria and non-test checks. Passing tests alone are insufficient. Review the ticket proportionally to risk, then integrate and perform necessary integration checks before marking done and releasing dependents. Preserve partial checkpoints and let independent work continue. Run broader integration/full-PRD validation at appropriate boundaries rather than repeating every review for every ticket.

Record resources/cleanup and code references; only an actual coordinator/harness mechanism can provide automatic continuation. Reply with a brief view derived from ticket checkpoints, not a second persistent status report.
