---
name: to-tickets
description: "Turn an established plan into small verifiable vertical tickets with real dependencies, a parallel frontier and useful checkpoints."
license: "MIT. Adapted from mattpocock/skills, Copyright (c) 2026 Matt Pocock. See THIRD_PARTY_NOTICES.md."
---

# To tickets

Read the agreed plan and [planning guidance](../../shared/planning.md). Use the
[existing tracker and workspace root](../../shared/issue-tracker.md). Prepare
small vertical deliveries that fit fresh native worker contexts. Include all
identified, non-excluded scenarios and reference shared decisions rather than
copying them. A small task can contain its entire specification in one ticket.

Seek parallel execution by default. Declare genuine blockers; independent workers
need separate worktrees and verified integration. Shared prerequisites should be
small useful deliveries, not horizontal scaffolding created merely for concurrency.
Adapt ticket size to the workers offered by the harness; model choice stays internal.

Keep refactoring and behavior in separate tickets when the refactoring stands on its
own; otherwise require separate commits. Follow the
[refactoring steps](../../shared/guides/code.md#refactoring).

For wide mechanical refactors that cannot land vertically, use expand–contract:
add the compatible form, migrate callers in independently verifiable batches, then
remove the old form. An inseparable change may share an integration branch with
an explicit final integration/verification checkpoint.

Use this local shape when no tracker convention already fits:

```markdown
# <NN> — <Delivery title>

## Delivery
<Complete observable behavior; include the problem/context for a standalone task.>

## Context
- User stories/scenarios: <references or locally described cases>.
- Shared decisions: <references where applicable>.
- Guides: <only those needed: code, domain, patterns, data>.
- Blocked by: <ticket IDs or none>.
- Repository: <only when needed to disambiguate a multi-repo workspace>.

## Acceptance
- [ ] <Observable result>.
- [ ] <Relevant failure/recovery behavior>.

## Verification
<Usable commands, fixtures/environments and non-test checks. During execution,
record actual red/green results, code references, corrections and limitations.>

## Checkpoint
- State: ready
- Next: <concrete next action>.
```

Keep existing field names/formats on resume. State/Stage, blockers and verification
results must reflect actual work. Preserve ticket numbers and history on reruns.
Planning a ticket does not authorize implementation or close an external parent.

Present the breakdown, dependencies and parallel frontier as part of the Dayshift
agreement. Corrections during an authorized run get small linked tickets under
the same requirements; they do not require a new planning ceremony. Record useful
execution decisions in the owning ticket and leave the live run note to the main
agent. Fill the template with concrete work instead of leaving scaffold instructions.
