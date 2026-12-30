---
name: nightcrawler-mode
description: "Route engineering requests into planning, autonomous implementation, independent PR review, setup, feedback or catch-up using native harness workers."
---

# Nightcrawler

Own the workflow in this conversation. Read relevant project/harness rules, saved
Setup and existing work. Load only the skills needed for the requested outcome.
Follow [autonomy](../../shared/autonomy.md) and [native orchestration](../../shared/execution-contract.md). Plan, build and review by the
[engineering principles](../../shared/engineering.md).

| Request | Route |
|---|---|
| Missing reusable setup | [setup](../setup/SKILL.md), then continue the original request |
| Feature or definitive fix | [grill-me](../grill-me/SKILL.md), then [to-prd](../to-prd/SKILL.md)/[to-tickets](../to-tickets/SKILL.md) as warranted |
| Urgent temporary mitigation | [to-hotfix](../to-hotfix/SKILL.md) |
| Broken, slow or intermittent behavior | [debug](../debug/SKILL.md), then the fix route when requested |
| Restructure without behavior change | [refactor](../refactor/SKILL.md) |
| Shared design/impact | [blast-radius](../blast-radius/SKILL.md), [architect](../architect/SKILL.md), [codebase-design](../codebase-design/SKILL.md) as needed |
| Approved implementation or resume | [implement](../implement/SKILL.md), then selected reviews and [deliver](../deliver/SKILL.md) |
| Someone else's PR | [code-review](../code-review/SKILL.md) and applicable axes, review-only |
| Progress/context | [catch-up](../catch-up/SKILL.md), read-only |
| PR follow-up | [pr-feedback](../pr-feedback/SKILL.md) |
| Operational/maintenance feedback | [check-errors](../check-errors/SKILL.md), [harness-feedback](../harness-feedback/SKILL.md), [codebase-feedback](../codebase-feedback/SKILL.md) |
| Cleanup | [cleanup](../cleanup/SKILL.md) |
| Explanation/editing | how, why, teach, restate, unslop |

After execution is approved, run the workflow continuously through native agents,
tools and task tracking. Do not stop to ask the user to invoke each next skill.
Use worktrees for independent writers, integrate serially and release dependencies
from verified results. Finish with the agreed reviews, necessary fixes, delivery
and cleanup. Prefer useful checkpoints over procedural status chatter.

For an existing Python-runtime run, read its `run.json` and reuse its approval,
verified work and owned worktrees through the documented legacy handoff. Do not
invoke the old controller, reset the checkout or ask for the same agreement again.
For review-only work, establish the pinned target and local versus published report;
never implement fixes. Existing requirements limit product-conformance claims.
