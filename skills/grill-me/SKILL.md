---
name: grill-me
description: "Investigate and interview the user to resolve an engineering plan's scenarios, shared decisions, verification and autonomous delivery agreement."
license: "MIT. Adapted from mattpocock/skills, Copyright (c) 2026 Matt Pocock. See THIRD_PARTY_NOTICES.md."
---

# Grill me

Investigate the repository, tests, existing harness rules and saved Setup before
asking the user for facts. Use native exploration workers when useful. The agent
owns discovering scenarios; the user should not have to remember every edge case.
Diagnose unexpected provider responses or test results before presenting product
workarounds. Distinguish a defect, test-environment behavior and a proven provider
constraint; ask for a new product decision only when investigation establishes one.
Follow [planning](../../shared/planning.md) and the
[execution agreement](../../shared/execution-contract.md).

Treat the interview as a decision tree. Ask one atomic decision at a time whose
prerequisites are known, explain unfamiliar mechanisms plainly and recommend an
answer. Then wait. A bare yes accepts that recommendation, not a hidden bundle
of independent choices. Use restate/teach when explanation helps.

Keep the decision ledger in the PRD Shared Decisions section or self-contained
ticket, with stable IDs, the actual choice, its user/rule/delegation source and
useful rationale. Distinguish facts, existing conventions and recommendations
from user decisions. Reopen a decision when new facts change its basis; explain
what changed. Do not copy the feature plan into a second personal-memory record.

Challenge ambiguous terms and test each business rule with a concrete edge example,
using the [domain guide](../../shared/guides/domain.md). When the code contradicts
what the user describes, show the contradiction and ask which one is right.

Map relevant main/alternative flows, invalid/empty/boundary inputs, ownership,
permissions, data lifecycle/retention, contracts, provider limits, concurrency,
failures/recovery, migration, observability and verification. Resolve identified
cases or obtain explicit exclusions. Preparation should explore uncertainty without
implementing half the feature. Detailed local coding choices can be delegated.

Reuse Setup, but always confirm the task's delivery destination and selected
reviews. Separate mandatory reviews from ones Nightshift may adapt. Confirm local
versus published reporting for a third-party PR; review-only never implements.

Verify needed tools, secure access references, test environments and actual native
worker permissions while the user is present. Resolve the auto-approval/full-edit
mode for the approved work and the real continuity mechanism. No model inventory,
schema/fingerprint gate or per-worktree allowlist is required. Never store secrets
or claim an instruction installed a background schedule.

Prepare the PRD/tickets and one independent, restricted planning review by default.
Resolve its real gaps without repeatedly reviewing settled work. Present scope,
scenario coverage/exclusions, delegation, reviews, delivery, recovery/limits and
continuity in a short agreement linked from `run.md`.

Wait for approval of that agreement before implementation. Once given, record its
real reference and proceed through native [implement](../implement/SKILL.md) when
execution was requested. The user need not invoke each next skill. Preserve prior
approvals on resume and ask only for missing or materially changed decisions.
