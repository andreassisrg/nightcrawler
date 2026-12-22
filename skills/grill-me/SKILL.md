---
name: grill-me
description: Grill the user relentlessly about a plan, decision, idea, new feature implementation, or bug fix. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases.
---

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it. The output is an implementation-ready decision record, not merely a list of preferences.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask **exactly one atomic decision per round**, then wait for the user's answer before the next round. Do not combine independent decisions into one recommendation or accept a bare “yes” for a bundle of choices. If several frontier decisions exist, use multiple rounds.

Format a round like so:

```
❓ **Q<n>** - **<question title>**: <one decision, with its prerequisites and choices>

➡️ <your recommended answer>

```

Word each question so "yes" accepts your recommended answer.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. Each round must contain only one question. A question whose answer depends on another question still open belongs to a _later_ round. Recommendations must be atomic: separate product behavior, data model, security, rollout, and test decisions into separate questions.

Maintain a decision ledger in the PRD Shared Decisions section (or the self-contained ticket); preserve stable IDs. Record with the exact decision, the user's answer, the evidence or fact it depends on, downstream decisions it unlocks, and any assumptions. A recommendation is not evidence and an inferred default is not a user decision.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (filesystem, tools, etc.), investigate it, using an independent worker when supported; don't ask the user for anything you could look up yourself. A running exploration is an unsettled prerequisite, so only the questions downstream of it wait for the sub-agent to report. The _decisions_ are the user's: put each to them and wait. Never turn a tool result, sub-agent recommendation, existing code behavior, or “similar integration” into an implicit product requirement.

The session is done only when the frontier is empty: every branch of the design tree visited, nothing left silently assumed, and the completion checklist below is filled. Do not act on it until the user confirms the final decision record. A request such as “call to-prd if finished” is conditional and does not waive this gate.

Before declaring completion, explicitly cover (or mark out of scope with the user's decision):

- user-visible behavior and the complete scope boundary;
- data entities, ownership, lifecycle, deletion/erasure, retention, and migration/backfill;
- API/UI contracts, permissions, compatibility, and external-provider limits;
- failure modes, retries, idempotency, concurrency, offline behavior, and recovery/rollback;
- security, privacy/compliance, observability, cost, performance, and operational ownership;
- testable acceptance criteria, fixtures/seed data, verification commands, and environments;
- delivery order, blockers, human-only actions, rollout, cutover, and rollback.

Every item must have a decision, an explicit out-of-scope decision, or a question returned to the frontier. “To be decided later” is not completion for a requirement needed by an automated implementation.

During the interview, the response must only contain the current round and must follow the round template. Do not add extra-paragraphs or prolix conversation.

When a fact arrives that undermines an answered question, don't silently keep or change the answer. Put it back in the next round as a reopened question, saying what changed and giving a new recommendation.

## AFK preparation and handoff

Follow [planning.md](../../shared/planning.md) and [execution-contract.md](../../shared/execution-contract.md). The agent constructs and deepens the scenario map; the user is not responsible for remembering every case. Investigate all relevant dimensions, justify non-applicability, and resolve each identified scenario or obtain an explicit exclusion. Recommendations never become user choices automatically.

Reuse Setup answers and existing harness rules. Always confirm the effective delivery destination and selected reviews, even when Setup already supplies defaults. Record mandatory user/project reviews separately from reviews Nightshift may adapt. Publication of a third-party PR review is an explicit choice; review-only never implements fixes.

Verify required tools, credential references, actual access, environments, and real continuity while the user is present, using read-only checks where possible. Never write credential values. Do not promise scheduling without an actual mechanism; explicitly agree when the session must remain open. Models and their selection are internal plugin concerns, not interview questions.

Resolve execution/recovery limits and delegated decisions. Nightshift may change technical approaches coherently within approved behavior, public commitments, scope, security and limits. It records and verifies significant adaptations; it need not ask about every unforeseen local choice.

At completion, present the plan references, scenarios/exclusions, shared decisions, verified capabilities, reviews, delegation, measurable limits, continuity, and delivery. Run the read-only readiness checker when available and resolve its blockers. Perform the independent, restricted planning review; investigate only affected gaps. No identified scenario may remain untreated.

Ask for explicit approval of the complete agreement, not separate approval of every subsequent skill. Do not record authorization before the user's answer. After confirmation, record the agreement/planning digests and user/context reference. Only an actual coordinator/harness continuation may start execution. Use the common runtime after authorization when execution was requested; an approved record alone is not a running process.

When the local coordinator will execute tickets, discover and record the active prepared native harness and its capability evidence, the repository/base commit, and exact planned verification fields. This is an internal preparation responsibility, not a question about model inventories. Use the installed `tools/nightcrawler.py check` during Dayshift before requesting authorization. Availability of another CLI does not authorize switching AI providers.
