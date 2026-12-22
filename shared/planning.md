# Dayshift planning

Investigate before interviewing. Examine product behavior, data, interfaces, security, integrations, failures, concurrency, recovery, verification, and delivery. Depth follows complexity and risk; justify non-applicability. No identified scenario may cross handoff untreated or without an explicitly approved exclusion.

The PRD owns shared decisions with stable `US`, `S`, and `D` identifiers. A small task can contain its entire plan in one ticket. Distinguish facts, project rules, user decisions, recommendations, and delegations. Recommendations and observed behavior are not user decisions.

| Skill | Question | Output |
|---|---|---|
| [blast-radius](../skills/blast-radius/SKILL.md) | What is affected? | Scenarios, dependencies, regression checks |
| [architect](../skills/architect/SKILL.md) | Which shared contracts are required? | Decisions, constraints, rationale |
| [codebase-design](../skills/codebase-design/SKILL.md) | Which interfaces and test seams enable execution? | Module and verification guidance |

These are Dayshift responsibilities. Keep their separate briefs. When needed together, investigate impact before architecture and module detail. Not every task needs all analyses.

## Inputs and ownership

Read the task/PRD, relevant tickets, decisions, code, tests, and project rules. With no work to plan, write nothing. Prefer a fresh investigation context where supported. A missing independent context is a recorded limitation, not permission to claim independence.

Short results belong in the PRD's scenarios, shared decisions, and verification strategy. Create `architecture.md` only when detail warrants separation. Its Blast radius, Architecture, and Module design sections reference decision IDs. Pass relevant sections, not the whole conversation, to workers.

Preserve user decisions on reruns. Investigate uncertain facts and resolve implementation-critical questions through interview or explicit delegation before handoff.

## Parallel planning

Prefer small verifiable vertical slices, with genuine blocking edges. Plan parallel execution by default. Shared prerequisites are the smallest complete deliveries establishing usable contracts. Do not force horizontal slices or invent independence. Size tickets for workers actually offered by the harness; model discovery, selection, and escalation are internal plugin responsibilities, not Setup questions.

## Planning review and handoff

Use one independent readiness review by default, restricted to gathered evidence and planning gaps: missing scenarios, contradictions, implicit decisions, dependencies, and verification. Follow up only on affected gaps. This is not implementation or a full code review and has no findings quota or arbitrary cutoff. Record independence limitations; unsupported independence cannot be reported as passed.

Investigate facts autonomously and present actual user decisions one at a time. Dayshift verifies capabilities and real continuity, always confirms delivery and reviews in `grill-me`, and prepares [execution-contract.md](execution-contract.md). Readiness and authorization are separate. Use the local coordinator input check during Dayshift when ticket execution is intended; verify the actual continuity mechanism; readiness alone never starts execution.
