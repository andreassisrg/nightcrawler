# Work artifacts

## Location

Use `$NIGHTCRAWLER_ROOT` when set; otherwise use the session's first primary
working directory. In a multi-repository workspace this is the workspace root,
even when a shell moves into one repository. Pass absolute artifact paths to
workers. Never relocate artifacts based on the repository currently being edited.
Resolve requested handoff files against this same root unless the user names a
different destination. A request for an HTML/document file does not itself request
cloud publication; save it locally by default and make a published destination
explicit in the agreement.

```text
.nightcrawler/
  setup.md                  # reusable answers; reuse existing setup.json instead when present
  <date>-<work>/
    prd.md                  # shared requirements and decisions, when warranted
    architecture.md         # only when technical detail needs its own document
    issues/<NN>-<slug>.md    # one file per ticket
    run.md                  # agreement, coordination checkpoint and owned resources
    review.md               # short consolidated review
    review/<axis>.md        # independent axis records, only when needed
    evidence/               # necessary supporting results, not transcript dumps
  feedback/<type>.md
```

Keep each fact in one place. PRD decisions have stable US/S/D references; tickets
reference them and own their actual work status. `run.md` links the plan and holds
the agreement, task handles, branches, waits, delivery and resource ownership.
A small task can contain its whole specification in one ticket. Review-only work
needs a run note and report, not implementation tickets or a fictional PRD.

Use the configured issue tracker and its normal dependency/status facilities.
Local Markdown is a default, not a reason to replace a working tracker. Create no
parallel JSON registry, event stream or maintained summary just to mirror tickets.

## Ticket checkpoints

For new local tickets use `State: ready | in progress | blocked | done | cancelled`.
`Stage` and `Next` are useful when work is incomplete. A ticket is ready only when
its specification is prepared; it enters the executable frontier after every real
dependency is done and integrated. A commit alone does not satisfy a dependency.

Mark done after acceptance, meaningful verification and integration. Record exact
commands/results, code references, justified test corrections and unverified items.
Keep partial progress truthful. Cancellation does not release dependent work.
Preserve existing ticket formats and numbering instead of forcing a migration.

## Existing records

Read existing `setup.json`, `run.json`, `Status`, `Tests`, PR/resource records and
review formats. Preserve their history, approval references and useful evidence.
Do not demand a version change, recalculate approval hashes or rewrite every file
to resume. Follow the legacy handoff in [execution-contract.md](execution-contract.md).
No progress document may contain credential values or raw private transcripts.
