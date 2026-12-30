---
name: to-prd
description: "Turn the current conversation into a product requirements document (prd.md) and publish it to the project issue tracker: no interview, just synthesis of what you've already discussed. Checks first whether the work needs a PRD, and links any hotfix in the same feature. Use after a grilling session, or for the real fix behind a hotfix."
license: "MIT. Adapted from mattpocock/skills, Copyright (c) 2026 Matt Pocock. See THIRD_PARTY_NOTICES.md."
---

# To PRD

Synthesize the discussion and repository investigation; do not restart the interview. If a required decision is missing, identify it for Dayshift rather than inventing an answer.

1. Check whether a PRD fits. With nothing to build, write nothing. Small bounded work can use [to-tickets](../to-tickets/SKILL.md) directly. A PRD is appropriate for changed user behavior or work spanning multiple units.
2. Investigate facts not already established. Follow [planning.md](../../shared/planning.md): the agent owns scenario discovery, with depth proportional to risk and complexity.
3. Write the template below at the feature's `prd.md`, using [issue-tracker.md](../../shared/issue-tracker.md). Preserve stable identifiers on reruns. Creating a PRD establishes neither readiness nor execution authority.
4. Use the PRD for shared decisions; tickets reference them. Include test seams and technical detail here when short; optional `architecture.md` references decisions rather than duplicating them.
5. Link any temporary hotfix and its definitive fix/removal ticket. Preserve existing references; never delete an existing placeholder until its requirements and links have been transferred explicitly.
6. Report the document and any remaining planning gaps. Delivery, review selection, limits, continuity and the real approval reference belong in `run.md`, per [execution-contract.md](../../shared/execution-contract.md).

<prd-template>

# <Feature name>

## Problem Statement

<The problem, who it affects, current behavior, impact and supporting evidence.>

## Solution

<The intended outcome, expected behavior, scope boundary and observable success criteria.>

## User Stories

US1. As an <actor>, I want <behavior>, so that <benefit>.
US2. ...

## Language and Rules

<Only for features with business rules. Terms with one meaning each, invariants as
sentences with their guardian, lifecycle states and transitions, and the owner of each
piece of data. Link the project's glossary instead of copying it. See the
[domain guide](../../shared/guides/domain.md).>

## Scenarios and Acceptance

| ID | Stories | Condition / action | Expected result | Verification |
|----|---------|--------------------|-----------------|--------------|
| S1 | US1     | ...                | ...             | ...          |

<Investigate main/alternative paths, boundaries, empty states, invalid inputs,
permissions, privacy, concurrency, repetition, integrations, failures,
compatibility, migration and recovery as applicable. Explain non-applicability.
Use `Excluded: <reason>; approved by <user/context reference>` in Verification
only for an explicitly approved exclusion. No identified scenario stays untreated.>

## Shared Decisions

### D1 — <Decision title>

- Decision: <established behavior, rule or shared contract>.
- Basis: <user decision | existing project rule | delegated decision>.
- Reference: <user/context decision reference or existing rule>.
- Rationale: <why this choice was made>.
- Evidence: <supporting facts, when applicable>.
- Discarded alternatives: <only significant alternatives and reasons>.

<Keep optional fields only when useful. Distinguish facts from choices.
Do not prescribe local implementation details unnecessarily.>

## Verification Strategy

<Test seams, fixtures, environments, commands and non-test checks.
Distinguish per-ticket verification from integrated/full-PRD validation.
Reference architecture.md only when useful.>

## Out of Scope

<Explicit exclusions, reasons, and their user decision or project-rule source.>

</prd-template>
