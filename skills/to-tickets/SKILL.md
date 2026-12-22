---
name: to-tickets
description: "Decompose the established plan into small vertical tickets with explicit dependencies, scenario references and actual checkpoints. Seek parallel execution with isolation by default. Use for /to-tickets."
---

# To Tickets

Turn the established plan into small, complete vertical deliveries. Read [planning.md](../../shared/planning.md), [work artifacts and ticket checkpoints](../../shared/issue-tracker.md).

## Plan the executable frontier

Investigate relevant code and rules before decomposing. Each ticket crosses the layers necessary for its behavior, is verifiable on its own after dependencies, and fits a fresh worker context. Prefer existing seams and the smallest coherent delivery, not arbitrary fragmentation.

Seek parallel execution by default unless the user declines or actual capabilities prevent it. Declare genuine blockers. Establish shared prerequisites as the smallest usable vertical deliveries; do not force horizontal slices to increase concurrency. Isolation and integration must be possible before concurrent writes. Size work for available workers; the plugin discovers/selects models automatically, without asking the user to configure them.

**Wide refactors are the exception to vertical slicing.** A **wide refactor** is one mechanical change (rename a column, retype a shared symbol) whose **blast radius** fans across the whole codebase, so a single edit breaks thousands of call sites at once and no vertical slice can land green. Don't force it into a tracer bullet; sequence it as **expand–contract**. First expand: add the new form beside the old so nothing breaks. Then migrate the call sites over in batches sized by blast radius (per package, per directory), each batch its own ticket blocked by the expand, keeping CI green batch to batch because the old form still exists. Finally contract: delete the old form once no caller remains, in a ticket blocked by every migrate batch. When even the batches can't stay green alone, keep the sequence but let them share an integration branch that all block a final integrate-and-verify ticket; green is promised only there.


## Publish

Present the proposed numbered breakdown: delivery, blockers, scenario coverage and parallel frontier. Publish approved tickets, one per file in `issues/`, or using the configured tracker's native dependency links. Do not close or modify an external parent issue. A prepared ticket uses `State: ready`; this is not authorization or permission to bypass blockers.

Preserve stable numbers and references on reruns. Preserve accepted placeholder requirements before explicitly replacing them. Link temporary hotfix removal to the definitive fix. Each identified non-excluded scenario must be covered by a ticket; shared decisions stay in the PRD.

Use the same content for a remote issue, adding its parent reference where applicable. Native dependency links may supplement local references but the coordinator needs an inspectable dependency graph. Do not duplicate state into a second status vocabulary.

<local-ticket-template>

# <NN> — <Ticket title>

## Delivery

<The complete behavior this ticket delivers after its dependencies.>

## Context

- User stories: <US1, US2 or none for a self-contained task>.
- Scenarios: <S1, S2 or none for locally specified scenarios>.
- Shared decisions: <D1, D2 or none>.
- Blocked by: <ticket IDs separated by commas, or none>.

<Only ticket-specific guidance. Without a PRD, include the problem,
expected behavior, scenario coverage, decisions and exclusions here.>

## Acceptance

- [ ] <Observable result>.
- [ ] <Applicable failure/recovery behavior>.

## Verification

### Planned

- Command: <one approved project verification command, parsed as argv>
- Red contains: <literal expected in the intended failing output>
- Test paths: <comma-separated relative test-file patterns>
- Check: <additional approved check; repeat only when necessary>

<Explain fixtures, environments, prerequisites and non-test acceptance checks.
If a red test is inappropriate, replace Red contains with Red required: no
and Red reason: <approved reason>. Do not invent a successful dummy command.
Work lacking a meaningful command needs a compatible verification adapter
before the local coordinator can execute it.>

### Results

<Fill during execution, not planning. Omit placeholders from prepared tickets.>

- Red: <command, code reference and intended failure observed>.
- Green: <command, code reference and result>.
- Other checks: <method and result, or not applicable with reason>.
- Integration: <integrated code reference and required verification>.

<Reference extensive evidence instead of copying logs. Explain incomplete checks.>

## Checkpoint

- State: <awaiting preparation | ready | in progress | blocked | done | cancelled>
- Stage: <tests | implementation | verification | integration; omit when inactive>
- Next: <concrete next action or none>
- Blockers: <impediment and release condition or none>

## Execution Decisions

<Relevant decisions made during execution and rationale. Omit until needed.>

</local-ticket-template>

Do not copy the template's angle-bracket instructions into prepared work. Existing legacy tickets are not migrated silently. Results/checkpoints update in place; do not generate another worker report containing the same persistent state.

For correction tickets derived during an authorized run, add `Derived from: <original approved ticket ID>` to Context and a corresponding evidenced adaptation in run.json. Preserve the original approved planning files; the new work must remain within their requirements and the decision policy. A linkage alone is not semantic proof of scope.
