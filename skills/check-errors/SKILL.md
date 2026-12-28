---
name: check-errors
description: "Investigate configured operational error sources, distinguish failures from noise and produce evidence-backed feedback or authorized correction plans."
---

# Error feedback

Read [feedback](../../shared/feedback.md) and the existing source/environment policy.
Use configured read access and time windows. Inspect relevant exceptions, jobs,
queues, databases, clients, infrastructure and HTTP errors; do not limit discovery
to HTTP status codes. Do not invent sources, credentials or production mutations.

Group related observations by underlying failure, service and environment.
Distinguish evidence from root-cause hypotheses. Expected events and noise do not
become tickets. A failed query is an operational failure, never “no errors”.

Keep a short report with minimal sanitized evidence, impact and the next useful
diagnostic boundary. Use why/unslop when helpful. Each explanation takes at most
two or three short lines. Use stable findings in the existing report or issue tracker.

Default to reporting. Under an actual standing correction policy, investigate,
prepare small tickets and verify readiness independently, then hand them to the
native ticket workflow described in [execution-contract.md](../../shared/execution-contract.md). Do not implement directly
in a reporting pass or expand product scope/authority. Recurring scans use a real
configured scheduler and remain disabled until enabled explicitly.
