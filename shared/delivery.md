# Delivery and PR feedback

Use the effective destination confirmed during Dayshift, including repository,
source/target branches, environment, checks and approval conditions. Reuse Setup
and the real user's approval. Routine operations inside that agreement need no
new approval. Worktrees are temporary unless explicitly chosen as a destination.
Git restrictions such as no force-push also cover disposable QA branches. Prefer
a new branch or an ordinary push; temporary ownership does not waive the agreement.

## Deliver through existing tools

Use native provider tools or authenticated `gh`/`glab`, including private hosts.
Use the project's own scripts/pipelines for deployment, release or package
publication. Do not build a provider SDK or invent a deploy mechanism.

The destination can be working-tree, commit, push, draft/open PR, approved PR,
merge, verified deployment, release/package publication, or a review report.
Operations follow their actual dependencies, including preview-before-merge when
applicable. Multi-repository work records each destination and its ordering.

Before delivery, confirm required tickets are integrated, selected reviews apply
to the actual code and necessary findings are resolved. Check the original
checkout for unrelated changes before transferring a working-tree result.
Reconcile existing branches, PRs and uncertain operations rather than duplicating
them. Record the operation and observable result in `run.md`.
When CI is a delivery condition, observe the required workflows and jobs for the
delivered commit. A build, earlier green run or partial matrix is not equivalent.
Separate code completion from pending CI and state unverified or unsupported
scenarios explicitly rather than claiming the whole feature was verified.
Before publishing, compare each statement in the PR description with the final
code. Verification done before later commits applies only to what those commits left
untouched. "Every finding is fixed" requires a status for every known finding,
including ones from earlier sessions. List open defects and unverified behavior.
Before a deployment, fetch the deployment repository and check the new version's
pending migrations and required settings in the target environment.
For a PR destination, check its actual draft/open state against the agreement;
the existence of a PR alone does not prove that destination was reached.

Merge uses the provider's real checks, protections, eligible approvals and expected
head. An internal AI review is not a required external human approval. Deployment
completion needs the agreed version/health/operational checks; merge alone is not
deployment. Use only prepared recovery/rollback mechanisms.

## Reviews and responses

Third-party PR review never implements fixes. Local report versus publication is
an explicit user choice. Keep findings short, with changed-line references.

Formal approval has two saved modes: `never` (default), or `model` when the model
has a positive evidenced conclusion under the user's existing PR workflow.
No findings alone is not formal approval. Doubt produces an informative report
and a human-action notice. Honor subsequent explicit user direction and native
provider rules without policing the user's understanding.

For the execution's own PR, reply or resolve threads only when authorized and
supported by verified fixes. Preserve stable findings and other people's messages.
Evaluate bot/reviewer claims on their merits; new commits require affected review
conclusions to be checked again.

## External waits and closure

Use native auto-merge, watchers, background tasks or scheduling when available.
Record the actual task identity, observed head, awaited condition and wake/deadline
in `run.md`. Requery external state on wake and avoid idle model calls. Without a
real persistent facility, keep the session/executor alive or record the limitation.
A session-start hook is not a recurring scheduler.

Pause/cancel stops new work through native controls and preserves the checkpoint.
Do not undo completed external effects implicitly. Reconcile uncertain outcomes
and observe non-interruptible work before reporting a complete stop.

Report the requested destination, attained result and pending conditions. Delivery
is complete only when the destination is observed. Cleanup remains a separate
visible obligation: remove owned temporary resources while preserving useful
unintegrated work. Record any explicitly retained final worktree and keep it out
of disposable-resource cleanup.
