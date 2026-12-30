# Dayshift planning

Investigate before interviewing. Map relevant product flows, alternatives, edge
cases, data lifecycle, permissions, integrations, concurrency, failures, recovery,
verification and delivery. Depth follows risk and complexity; explain genuine
non-applicability. Every identified scenario is resolved, delegated within clear
boundaries or explicitly excluded by the user before handoff.

Distinguish facts, existing rules, user choices and recommendations. The PRD owns
shared US/S/D references; a self-contained task can live in one ticket. Preserve
accepted decisions on reruns. Reopen a decision when new evidence changes its basis.

| Skill | Purpose |
|---|---|
| [blast-radius](../skills/blast-radius/SKILL.md) | Affected consumers, scenarios, dependencies and regressions |
| [architect](../skills/architect/SKILL.md) | Shared contracts, boundaries and architectural choices |
| [codebase-design](../skills/codebase-design/SKILL.md) | Useful interfaces and verification seams |

Use these only where they add value. Short results belong in the PRD; create
`architecture.md` only when detail warrants separation. Pass relevant pointers to
workers rather than the whole conversation.

Read the [engineering principles](engineering.md) and the guides they select. Settle
in the PRD the terms, invariants and their guardians, data ownership, consistency
needs and expected load that the feature depends on. When existing structure resists
the change, plan the preparatory refactoring as its own first ticket.

Use [defect-checks.md](defect-checks.md) to find missing scenarios while planning.
Write the ones that apply into the acceptance criteria, naming the sibling routes,
concurrent writers, return paths and provider budgets involved.

Prepare small verifiable vertical tickets with genuine blockers. Seek a parallel
frontier without inventing independence or forcing horizontal slices. Include
normal and failure/recovery behavior and usable verification commands. Identify
approved local inputs and carry only those into isolated worktrees, preserving the
user's original checkout/index and unrelated changes.

Use one independent readiness review by default, restricted to planning gaps,
contradictions, scenario coverage, dependencies and verification. Resolve affected
gaps without performing implementation or repeatedly reviewing the whole plan.
A clean result is valid; describe independence limits honestly.

During `grill-me`, always confirm delivery and review selection, even with saved
Setup defaults. Check tools, access, test environments, worker permissions and the
actual continuity mechanism while the user is present. Present the agreement and
real approval in [execution-contract.md](execution-contract.md), then use native
orchestration. No schema validator, model-catalog setup or hash ceremony is required.
