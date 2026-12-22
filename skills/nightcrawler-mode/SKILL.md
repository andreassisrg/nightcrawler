---
name: nightcrawler-mode
description: "Route engineering requests through planning, autonomous execution, independent PR review, feedback, Setup or explanation using existing Nightcrawler skills."
---

# Nightcrawler

Identify the requested outcome, existing harness policy, saved Setup and relevant
work. Read only the selected skills from [registry.json](../registry.json).
Follow [autonomy](../../shared/autonomy.md), [work artifacts](../../shared/issue-tracker.md)
and [execution contract](../../shared/execution-contract.md).

| Intent | Route |
|---|---|
| Missing reusable guardrails/capabilities | setup |
| Feature/definitive fix | grill-me, then to-prd/to-tickets as warranted |
| Urgent temporary mitigation | to-hotfix |
| Shared design/impact questions | blast-radius, architect, codebase-design as needed |
| Third-party PR review | code-review and applicable axes, review-only |
| Authorized execution | common coordinator `run`/`resume` |
| Existing work/status | catch-up and actual run/ticket records |
| Operational or maintenance feedback | check-errors, harness-feedback, codebase-feedback |
| Cleanup/retention | cleanup |
| Explanation/editing | how, why, teach, restate, unslop |

Dayshift investigates scenarios comprehensively, resolves shared decisions,
verifies needed capabilities/continuity and confirms delivery/reviews in grill-me.
Use `check`, `discover` once, and the structural checker before presenting the
agreement. Record real approval only after it is given; fingerprints never approve.

Nightshift consumes that preparation and executes continuously within its
boundaries. Use the installed plugin's absolute `tools/nightcrawler.py` path.
`run`/`resume` connects tickets, independent final review, bounded corrections and
[delivery](../../shared/delivery.md). Models adapt internally; user model inventories
are unnecessary. Actual native permissions and schedulers remain authoritative.

For review-only, pin the target and establish local versus published report.
Never implement fixes. Without requirements, limit product-conformance claims.
A clean short report is a valid result. Treat legacy records as migration inputs,
preserve their history and resolve missing authority/evidence during Dayshift.
