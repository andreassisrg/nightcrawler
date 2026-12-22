# Execution contract — version 1

Nightcrawler complements the user's harness. Follow [autonomy.md](autonomy.md):
trust model judgment, keep instructions focused and add deterministic machinery
only for concrete reliability needs. Setup holds reusable conventions and secure
capability references, never credentials or model inventories.

## Ownership and handoff

The PRD owns requirements, scenarios and shared decisions. Tickets own their work
and checkpoints. `run.json` owns the agreement, authorization and coordination;
it does not mirror ticket state. Use [issue-tracker.md](issue-tracker.md).

Dayshift investigates relevant scenarios comprehensively, plans small vertical
tickets with genuine dependencies, verifies capabilities and actual continuity,
and confirms delivery/reviews even when Setup already specifies defaults. One
independent planning review targets gaps without doing the implementation early.
Readiness and user authorization are separate. Nightshift consumes that preparation;
it does not repeat the full capability preflight.

Use the installed plugin's absolute tools paths:

```sh
python3 -B tools/statecheck.py run <work>
python3 -B tools/nightcrawler.py discover <work>
python3 -B tools/nightcrawler.py check <work>
python3 -B tools/statecheck.py fingerprint <work>
```

The read-only checker verifies structure/references, not semantic completeness,
real credentials, claimed model quality or actual external delivery. Discovery
makes one bounded local catalog attempt per execution; unavailable catalogs mean
the native default. Dayshift can record discovered models in an internally chosen
order, never asking the user to manage model IDs. Preserve the discovery result
as evidence. A hard financial limit requires actual enforcement; advisory cost
estimates are explicitly labeled and still have real execution/recovery limits.

Fingerprinting prints agreement/planning digests and baseline files; it does not
approve anything. Record `authorization` only after the displayed agreement was
approved, with the real approving reference and time. For standing authorized
feedback, cite that actual policy rather than inventing a user interview.

Planning content covers PRD/architecture bytes and ticket Delivery, Context,
Acceptance (checkbox state ignored), Planned verification and incident-specific
sections. Checkpoints, results and execution decisions are mutable progress.
Consequential permitted adaptations reference rationale/evidence. Derived fixes
reference an approved parent; changes outside behavior, scope, authority or limits
require a revised agreement. Preserve original requirements and approval history.

## Record and runtime

[run.schema.json](../schemas/run.schema.json) defines the record. Optional blocks
are used only when needed: provider, review, wake, assignments, resources,
validation, delivery, adaptations, control and automation. Automation contains
versioned runtime receipts and effect/review identities, not another policy engine
or generic event database. Unsupported contract/runtime versions fail explicitly;
compatible optional additions preserve existing checkpoints.

For implementation, execution identifies the absolute repository, base commit,
prepared native harness (`claude`/`codex`), parallel preference and limits. Prepare
recorded evidence of that native capability. The default executor uses isolated
parallel ticket workspaces, serialized integration and fresh worker contexts.
Multiple independent runs can share a repository; each run and ticket has one
owner. Target publication still needs native/CAS protection against races.

```sh
python3 -B tools/nightcrawler.py run <work>
python3 -B tools/nightcrawler.py status <work>
python3 -B tools/nightcrawler.py pause <work>
python3 -B tools/nightcrawler.py resume <work>
python3 -B tools/nightcrawler.py cancel <work>
python3 -B tools/nightcrawler.py tick <work>
```

`run`/`resume` drive tickets through final review, necessary corrections and the
requested delivery. `tick` reactivates authorized work and respects explicit
pause/cancel. The internal ticket coordinator can also be used independently and
ends at `validation-pending`; that is a checkpoint, never delivery.

Workers own isolated code edits; the supervisor/coordinator owns canonical tickets,
commits, checks and integration. Workers cannot grant capabilities or approve their
own validation. Native permissions remain binding; no bypass flags. The core is
not an OS sandbox, credential broker, model provider or daemon.

### Ticket execution

```text
ready ticket → red tests → implementation → verification and integration
all required tickets → final review → necessary corrections → agreed delivery
```

The frontier contains prepared tickets whose dependencies are done and integrated;
a commit alone does not release dependents. A blocked unit stops only its dependent
fronts. See [ticket checkpoints](issue-tracker.md#ticket-checkpoints).

### Verification planned fields

```markdown
- Command: npm test -- labels
- Red contains: expected label behavior
- Test paths: tests/labels/**, src/**/*.test.ts
- Check: npm run lint
```

Commands are argv, not shell text; use a project script for pipelines. Record the
intended red failure and preserve those tests during implementation. An unsuitable
red test uses `Red required: no` with an explicit `Red reason`, plus alternative
acceptance verification. No dummy check substitutes for meaningful evidence.

Final review uses independent native contexts and existing specialized skills.
It checks the complete PRD scenario map and applicable selected axes. Required
failed/unverified scenarios block implementation delivery. A clean review is valid;
correction loops are bounded and evidenced. See [review-process.md](review-process.md).

Review-only runs have a pinned base/head and explicit local/publication choice,
without implementation tickets. They may finish with useful findings; delivering
a report does not assert the PR is defect-free. Running third-party checks requires
the Dayshift-verified isolation wrapper and only authorized test environment values.
`review.network` is easily selectable within the existing policy; `review.allow_network_change` can preauthorize the reviewer to request a relaxed test-network retry. The wrapper,
not an environment label, must enforce the agreed isolation/network restrictions.

## Persistence, recovery and closure

Atomic records and per-run kernel locks protect ownership. Durable intent precedes
worker launch and external effects. Adopt surviving workers and reconcile reports,
Git objects and operation outcomes before repetition. Capture code identity,
commands, timestamps, exit codes and output digests. Retain only minimum sanitized
failure excerpts; native transcripts and raw production dumps are not retained.
Redaction is defense in depth, not permission to feed secrets into prompts.

Register temporary resources before use. Attempt cleanup on every safe exit,
preserving unintegrated work and unexpected commits. Keep failed cleanup visible.
Evidence refs preserve verified Git objects; retention removes only owned matching
refs and closed records, never user delivery branches or pending obligations.

[delivery.md](delivery.md) specifies sinks, project operation graphs, PR feedback,
waits and cancellation. [feedback.md](feedback.md) specifies recurring observations,
standing correction authority and retention. A requested sink is successful only
when observed, and full closure additionally requires settled waits, effects and
cleanup. Report requested/attained destination and remaining obligations briefly.

Supported runtime platforms: macOS/Linux, Windows through WSL. Native Windows is
outside this implementation. Offline tests use simulators and real temporary Git
repositories/processes; they do not replace the separately authorized live pilot.

When approved task inputs include local changes, select their paths during Dayshift with `tools/snapshots.py <repository> <paths...>`. Record its base_commit, checkout_head and input_ref in the agreement. The helper preserves the user index/checkout and does not silently include unrelated untracked files. The input ref is an owned temporary resource retained until closure/retention.

Native model-report schemas use strict structured-output object rules, including required control fields with neutral values. Local validation still checks semantic invariants such as distinct file identities. This follows the [Structured Outputs contract](https://developers.openai.com/api/docs/guides/structured-outputs) and the [Codex output-schema integration test](https://github.com/openai/codex/blob/main/codex-rs/exec/tests/suite/output_schema.rs). Legacy reports may default missing new controls to no-ops; missing verification facts never default to success.
