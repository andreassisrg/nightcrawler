# Delivery and PR feedback

The effective agreement confirms the requested sink, capabilities, target and
conditions using Setup defaults. Prior approval remains valid while those
conditions remain valid. Do not request routine approvals again.

`tools/nightcrawler.py run <work>` executes tickets, final review, corrections and
delivery. `resume` explicitly resumes paused work; `tick` is a scheduler wakeup
and never overrides pause/cancel. Worktrees are temporary, not an implicit final
sink. Default local delivery targets the original repository checkout, preserving
unrelated changes; conflicting or divergent state is preserved for reconciliation.

## Providers

Prepare `agreement.provider` with `kind` (`github`/`gitlab`), `host`, `repository`
and optional PR/MR `number`. Use the existing `gh`/`glab` authentication, including
Enterprise/self-managed hosts. Bind review, publication and approval to the
observed SHA. A native branch protection rejection is not permission to bypass it.

Remote sinks additionally declare source/target branches and remote. PR creation
reconciles an existing matching PR rather than duplicating it. Merge evaluates
configured checks, current approvals, conversations and native mergeability, then
submits the expected SHA. External conditions are persistent waits.

Formal review approval has two modes in `agreement.review.approval`: `never`
(default), or `model`. The latter needs an explicit evidenced approvable conclusion
under the user's workflow; no findings alone is insufficient. Doubt yields an
informative report and a human-action notice, not an automatic request-changes.
After notifying that a human assessment is needed, accept the user's explicit
instruction according to the workflow; do not police whether they understood.
Do not fabricate identities or bypass provider restrictions.

Third-party review never implements. `review-report` stays local;
`published-review` authorizes the informative publication and, only when configured,
formal approval. Update only owned publications, retaining stable findings and
precise changed-line references. Explanations stay within two or three short lines.

For the execution's own PRs, `review.reply` and `review.resolve_threads` authorize
short responses and resolution only after verified fixes. Other people's messages
are not rewritten. New commits trigger revalidation of affected conclusions.

## Project sinks and operations

Built-in local/Git/PR sinks cover working-tree, commit, push, draft-pr, open-pr,
approved-pr and merge. Merge-and-deploy, release, package-publish and custom sinks
use the project's prepared commands/pipelines. `delivery.steps` is a dependency
graph; each step declares `id`, `kind`, optional `needs`, and argv arrays:

- `argv`: authorized mutation, with no secrets in arguments.
- `check`: exit 0 proves the agreed destination (including version/health where required).
- `reconcile`: exit 0 means still in progress, 1 means absent, other results mean unknown.
- `idempotent` or `retry_when_absent`: explicit permission to repeat after an absent outcome.
- `cancel`: optional previously authorized safe cancellation.

The operation ID is persisted before a mutation. Unknown non-idempotent outcomes
are reconciled, never blindly repeated. A successful merge or command is not proof
of a successful deployment. Configure rollback/retry/fix-forward as project
operations where safe, considering migrations and external effects.

A custom sink needs actual operations and verifiable completion; a name or Markdown
claim does not implement it. Plan operation dependencies for preview-before-merge
or alternative delivery graphs. Commands execute in the validated snapshot. Arguments can use `{code}`, `{run_id}`, `{repository}`, `{source_branch}` and `{target_branch}` without shell interpolation. The runtime does not invent cloud/registry integrations.

## Waits, control and closure

`agreement.wake` records actual `mechanism_evidence`, polling interval and deadline.
Native scheduling is preferred. The optional `tools/scheduler.py` uses existing OS
crontab only when authorized; it installs no daemon. Without a persistent facility,
foreground waiting is explicitly limited to the process lifetime. No idle model
calls: requery external state and reuse applicable pinned reviews.

Wait deadlines pause tracking and notify; they do not close a PR or undo delivery.
`pause`/`cancel` persist their intent. Cancellation disarms authorized owned future
operations, preserves completed effects and respects safe interruption policy.
Already running non-interruptible operations remain visible for observation;
uncertain outcomes or cleanup prevent pretending cancellation is fully closed.

`delivered` means the requested sink was observed. `completed` additionally means
no active ownership, pending waits, uncertain effects or cleanup obligations.
Keep progress and active execution time separate from time waiting externally.

An exceptional final worktree declares both `delivery.checkout` and `retain_worktree: true`. It must belong to the same repository. The destination stays recorded and is excluded from disposable-resource cleanup; records containing it are protected from retention deletion.
