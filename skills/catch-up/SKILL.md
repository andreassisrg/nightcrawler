---
name: catch-up
description: "Explain actual work progress, decisions, external waits, delivery and pending cleanup from authoritative artifacts. Generates a short human view without another maintained status file. Use for /catch-up."
license: "MIT. Adapted from pstack, Copyright (c) 2026 Lauren Tan. See THIRD_PARTY_NOTICES.md."
---

# Catch up

Read the relevant work artifacts and conversation since the user's requested starting point, using [issue-tracker.md](../../shared/issue-tracker.md). Keep this activity read-only until the user explicitly answers an action item.

Generate the human view from PRD decisions/scenarios, ticket checkpoints, run agreement/assignments/waits/delivery/resources, applicable review findings and feedback reports. No separately maintained summary file is required. Read existing run.json and other legacy records as history; a resume handoff belongs to execution, not this read-only status request.

Lead with outcomes in plain words, then what is advancing, externally waiting, blocked or failed. Distinguish requested destination, attained result and cleanup still pending. Explain only real user decisions; do not turn delegated technical choices or optional review suggestions into questions. Never mark waiting work done.

Keep explanations short. Use references only when the user needs them to act; avoid hashes/commands/test counts as decoration. A state inferred from documents is not a fresh provider query: distinguish observed evidence from current unknown external conditions.
Report accepted risks as settled context when relevant, not as new action items.
Ask again only when new evidence materially changes the prior decision's basis.

If the user supplies decisions, update their authoritative location only within the answer's scope. No publication or messages to other people are implied. Automatic continuation or wake-up claims require actual harness evidence, not a Next line.
