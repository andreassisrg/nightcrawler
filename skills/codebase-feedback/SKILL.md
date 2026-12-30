---
name: codebase-feedback
description: "Find evidenced maintenance problems in code, documentation, configuration and suppressions; report or prepare authorized cohesive corrections."
---

# Codebase feedback

Use [feedback](../../shared/feedback.md) and relevant project conventions/history.
After an initial baseline, prefer changes since the last successful scan and their
affected areas. Run a full scan when requested/configured or justified by impact.

Investigate misleading documentation, stale comments/configuration, obsolete
suppressions and code problems with concrete maintenance or behavioral impact.
Look first where files change often and are hard to change, using the
[code guide](../../shared/guides/code.md) and its smell table. A clean result is valid. Avoid generating cosmetic work merely to produce findings.

Leave related code cleaner through small coherent improvements that do not block
or materially expand the task. Address root causes and existing abstractions so
changes feel foundational; preserve real compatibility requirements.

Write short evidence-backed findings. Reporting grants no implementation authority.
Standing correction policies can authorize planning and handoff to the same native ticket
workflow. Reuse feedback identities rather than generating duplicate cards.
