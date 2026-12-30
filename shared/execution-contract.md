# Execution agreement and native orchestration

The agent receiving `nightcrawler-mode` owns the workflow in the current harness.
Use native workers, tasks, worktrees and background/wake facilities. Do not launch
nested Claude/Codex CLIs or rebuild a worker supervisor to invoke skills. Read the
selected skill directly when the harness cannot invoke it by name.

## Handoff

Dayshift maps scenarios, resolves shared decisions, prepares small tickets and
checks the tools/access needed for this work. Confirm delivery and reviews in
`grill-me`, reusing Setup. Present the complete agreement once. The user's approval
covers its routine implementation, tests, corrections and delivery operations;
new approval is needed only for a material change outside that agreement.

Save the agreement and useful resume context in `run.md`. Link the PRD/tickets
rather than duplicating them. A small run note can contain:

```markdown
# <Work>

## Agreement
- Plan: <PRD or self-contained ticket>.
- Scope and delegation: <boundaries and consequential choices>.
- Delivery: <destination, repositories/branches/environments and conditions>.
- Reviews: <selected axes; distinguish mandatory from adaptable>.
- Verification and capabilities: <commands, environments and access references>.
- Limits and recovery: <agreed limits; native enforcement where available>.
- Continuity: <actual mechanism/task identity, or session-open>.
- Approved: <real user/context reference; pending until given>.

## Checkpoint
<Current phase, active native task references, integration branch, next action,
external waits and exceptional blockers. Ticket status stays in the tickets.>

## Resources
<Only when needed: owned worktree/process/container, owner, cleanup method and state.>
```

No schema or fingerprint ceremony is required. Record facts, not placeholders or
credential values. Model availability/selection is handled internally through the
harness; use offered models suited to the ticket and its context, without asking
the user to maintain a catalog or guessing unavailable model IDs.

## Brief every worker

A worker starts without this conversation and without the plugin's instructions.
Paraphrasing a skill in the prompt loses its checks. Every implementer and reviewer
brief therefore contains:

- The absolute paths of the instructions to read first, resolved from the plugin
  folder, not relative links. Implementers get `skills/implement/worker.md`.
  Reviewers get their axis `SKILL.md` and `shared/review-process.md`. Ask the worker
  to name the files it read in its result; send it back if it skipped them.
- `shared/engineering.md` plus only the guides this work needs, by absolute path. The
  ticket names them; choose them from the table in that file when it does not.
- The ticket or pinned target, relevant decisions, project rules, worktree and limits.
- Environment facts with their source and date. Pass "not found on PATH" as exactly
  that, never as "unavailable, skip those tests"; see
  [running checks](review-process.md#running-checks-or-the-app).
- The memory and concurrency limits for heavy commands.

Focus hints are welcome, but say they do not limit the review.

## Execute continuously

1. Read the approved plan and ticket dependencies. Maintain the current frontier
   through the harness's native task tracking and the tickets' actual checkpoints.
2. Start fresh native workers for eligible tickets, in parallel by default. Each
   gets its ticket, relevant shared decisions, project rules and a separate
   worktree based on the integration branch. Reuse an existing owned worktree when
   it contains unfinished work. Honor opt-outs and record actual capability limits.
   Use one integration branch per affected repository and preserve the agreed
   cross-repository delivery order.
3. Workers implement through `tdd` and `implement`, check their behavior and update
   their own ticket. Give workers ownership of distinct files/artifacts; the main
   agent owns the run note and integration. One writer per worktree and ticket.
4. Integrate verified results serially with normal Git tools. Check affected
   interactions before marking a ticket done and releasing its dependents. Start
   newly unblocked workers immediately; an unrelated blocked ticket need not stop
   the others. Per-ticket review is proportional to risk. A ticket that changes
   concurrency, transactions, stored data, money, permissions or a shared contract
   gets an independent review before its dependents build on it.
5. At the end, run independent selected reviews over the complete integrated PRD.
   Necessary in-scope fixes become linked tickets and return through the same
   loop. A clean review is valid. Recheck fixes and affected regressions.
6. Use `deliver` to reach the agreed destination, then clean owned temporary
   resources. Report the attained result and any remaining obligations briefly.

The harness's native auto-approval/full-edit mode should support the approved
Nightshift operations. Resolve that during Dayshift; do not start workers that
cannot write, or invent per-worktree allowlists after execution begins. Respect
managed host restrictions. No mandatory JSON worker-report format is needed.
A worker returns its ticket/branch, checks, outcome and any real blocker.

A fix that changes a deadline, queue, lock, retry or shared budget is a design
change. Before ticketing it, write down the rules it must hold together: largest
input, smallest budget, fairness between tenants, several replicas, cancellation
and shutdown. Group findings that share those rules into one design instead of
patching each round's symptom. If a re-review finds a new defect of the same kind
in the fix, or three fixes of one problem fail, revisit the design before opening
another ticket.

Heavy tests, load simulations and parallel workers share one machine. Check free
memory first, run them under a hard limit where the system supports one (for example
`systemd-run --user --scope -p MemoryMax=... -p MemorySwapMax=0`), and count all
concurrent workers against the same total. Split long suites into shards that run
together inside that limit. Rerun a flaky test alone before repeating whole suites.

Temporary folders can disappear in a crash. After each verified ticket and each
integration, keep the commits on a named local branch, and keep findings and needed
evidence under `.nightcrawler/`, not only in a scratch folder.

Tests are evidence, not immutable instructions. Correct defective assertions,
fixtures or flaky comparisons against the approved behavior; explain the reason
and verify the correction. Preserve the meaningful original red evidence. Never
weaken coverage merely to turn a check green. Use independent review for judgment,
not a parser that forbids all test changes.

## Recovery, waits and control

Use native task results and actual Git/provider state to diagnose failures.
Distinguish a code defect from denied tools, quota, unavailable services or bad
verification. Recover coherently within the agreement. A usage limit needs a
capacity reset or an authorized available alternative, not repeated code-fix calls.
Bound unproductive attempts by the agreed limits; an explicit resume permits a new
bounded attempt without erasing failures or repeating verified work.

Checkpoint after useful progress and before a pause. On resume, inspect the
recorded worktrees, commits and external operations before continuing. Reconcile
uncertain publication/merge/deploy outcomes before repeating them. Do not reset or
clean away unfinished work. Pause/cancel stops new work, records what is active,
and uses the native task controls; completed external effects are not implicitly
rolled back.

For CI or approvals, record the observed head, awaited condition and actual native
watcher/task identity. Revalidate changed code on wake. A schedule exists only
when the harness/provider actually created it. Session-start hooks are not timers.
Without a persistent facility, execution lasts only while the session/background
executor remains alive. Never promise continuation from a Markdown instruction.

## Resume work from the former Python runtime

Use the existing `run.json`, tickets, evidence and native task history as inputs;
leave the JSON intact as historical evidence. Read its agreement and real approval,
repository/base, integration ref, attempts, workspaces, resources and delivery state.
Check whether recorded jobs are still active before taking ownership. Check the
native worker/write and continuity facilities for this handoff without reopening
settled product decisions. If an owned schedule invokes the former controller,
retire or replace that entry through its actual scheduler before relying on wakes;
preserve unrelated jobs.

For an authorized resume, create a short `run.md` linking that record and carrying
forward the same scope, approval, destination and outstanding resources. It becomes
the live coordination note; ticket checkpoints remain live in their existing files.
Reuse partial edits and verified tests in their owned worktrees, and inspect Git
before trusting old completion claims. Obsolete runtime errors/counters do not
require rewriting the journal or redoing Dayshift. Ask only for genuinely missing
or changed authority. Continue through native workers, not the removed CLI.
