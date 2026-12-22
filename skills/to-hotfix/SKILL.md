---
name: to-hotfix
description: "Plan a bounded reversible mitigation for urgent production harm as a ticket, linking operational verification and the definitive fix. Does not authorize production changes. Use for /to-hotfix."
---

# To Hotfix

Stop current or imminent production harm when the definitive fix cannot arrive in time. Investigate the harm, evidence and reversibility before proposing a temporary intervention. Prefer a revert or existing flag/configuration mechanism, then the smallest bounded code change. Distinguish confirmed cause from uncertainty.

If there is no urgent harm, no useful temporary mitigation, or the definitive fix can ship in time, write no incident document; use [to-prd](../to-prd/SKILL.md) or [to-tickets](../to-tickets/SKILL.md).

Use [to-tickets](../to-tickets/SKILL.md)'s ticket template, adding only the applicable sections below. A separate `hotfix.md` is optional for an incident procedure shared by multiple tickets, not a second implementation unit. Link the definitive fix and removal dependency. Preserve existing legacy incident records and references.

```markdown
## Incident

- Harm: <who is affected and how>.
- Evidence: <short redacted reference>.
- Cause: <confirmed cause or explicitly identified uncertainty>.
- Real fix: <PRD/ticket reference, or why this is definitive>.

## Operational Checks

- Before delivery: <method and expected result>.
- After delivery: <method and expected result>.

## Reversal

<Procedure, authorization conditions and consequences.
Identify irreversible effects explicitly.>
```

Exact paths, commands and configuration keys are appropriate when required to execute this bounded intervention. Record the result as a ticket checkpoint. Urgency never waives mandatory checks or grants production authority. Delivery and operational verification follow [execution-contract.md](../../shared/execution-contract.md), not a blanket assumption that the user must deploy manually.

Reply with the ticket reference, the proposed mitigation, definitive-fix linkage and any unresolved planning decision. Never modify production as part of writing the plan.
