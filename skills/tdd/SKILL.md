---
name: tdd
description: "Build a ticket through meaningful red/green tests at existing seams, recording real verification and correcting defective tests against requirements."
license: "MIT. Adapted from pstack, Copyright (c) 2026 Lauren Tan. See THIRD_PARTY_NOTICES.md."
---

# TDD

Read the ticket, acceptance/scenarios, existing tests and relevant project rules.
Follow [tdd.md](tdd.md). Work inside the ticket's assigned native worker/worktree;
standalone use may delegate a fresh native worker with [worker.md](worker.md).
Do not create a second orchestrator inside an implementer.

Reproduce the missing or incorrect behavior with a meaningful failing test, then
implement and verify it. A setup/provider failure is not a red behavior result.
Already-green regression checks remain useful evidence. Where a red test is
inappropriate, explain the alternative verification instead of inventing one.

Record commands, actual red/green results, code identity and unverified acceptance
in the ticket. Correct invalid assertions/fixtures coherently, preserving the
requirement and explaining the correction. Keep the original useful evidence.
There is no frozen-test rule or mandatory machine report.

On failure, distinguish code, verification and infrastructure, recover within the
agreement and keep an honest checkpoint. Integration and final review remain the
main agent's responsibilities under [execution-contract.md](../../shared/execution-contract.md).
