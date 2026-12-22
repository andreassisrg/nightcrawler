# Work artifacts

## Project root

Use `$NIGHTCRAWLER_ROOT` when set; otherwise use the first primary working directory of the session. In a workspace containing multiple repositories, use the workspace root, even when the shell moves into a nested repository. Pass absolute artifact paths to workers. Do not derive a different artifact root from the repository currently being edited.

## Layout

```text
.nightcrawler/
  setup.json
  <YYYY-MM-DD>-<work>/
    prd.md                 # when a PRD is warranted
    architecture.md        # only when shared detail warrants separation
    issues/<NN>-<slug>.md
    run.json
    review/<axis>.md       # applicable reviews only
    evidence/              # supporting artifacts only when needed
  feedback/<date>-<type>.md
```

| Artifact | Authoritative content |
|---|---|
| `prd.md` | Requirements, scenarios, shared decisions, verification strategy |
| Tickets | Vertical delivery, references, dependencies, acceptance, results, checkpoint |
| `architecture.md` | Optional technical detail, referencing shared decisions |
| `run.json` | Agreement, readiness, authorization, assignments, waits, resources, delivery |
| Reviews | Findings, reviewed identity, evidence, resolution, correction-ticket links |
| Evidence | Captured results too extensive for their owning document |

Keep each fact in one authoritative location. Summaries are generated views, not another maintained state file. Give each ticket one file; reference shared decisions rather than copying them. Small tasks can contain their entire plan in a ticket. Review-only work needs neither a PRD nor implementation tickets.

Use [execution-contract.md](execution-contract.md), [review-template.md](review-template.md) for the respective formats. Never store credential values or sensitive raw logs.

## Ticket checkpoints

Version 1 tickets use `State` in `## Checkpoint` as the single source of work state, without a second legacy `Status` field.

| State | Meaning |
|---|---|
| `awaiting preparation` | Context, decisions, or verification planning is incomplete. |
| `ready` | Prepared; eligible when every blocker is done and integrated. |
| `in progress` | Assigned work is active. |
| `blocked` | Record the impediment and its release condition. |
| `done` | Acceptance and necessary checks pass, and integration is recorded. |
| `cancelled` | Stopped without delivery; record why. |

The optional `Stage` is `tests`, `implementation`, `verification`, or `integration`. Clear it when done or cancelled. `Next` and `Blockers` describe the actual checkpoint; use `none` only when nothing remains in that field. Unfinished dependencies keep a prepared ticket out of the frontier; they do not make its specification incomplete. Cancellation does not satisfy a dependency: reassess dependents. Required corrections become linked tickets, preserving the original completion evidence.

### Legacy labels

| Legacy label | Interpretation |
|---|---|
| `needs-triage` | Awaiting preparation |
| `needs-info` | Information or a decision is missing |
| `ready-for-agent` | Prepared under the old protocol, not execution authorization |
| `ready-for-human` | Human work; never automatically assign to a worker |
| `done` | Legacy completion claim requiring recorded checks |
| `wontfix` | Cancelled, not a satisfied dependency |

Detect the format before interpreting it. Never silently migrate files or write both vocabularies. Finding status is defined in [review-template.md](review-template.md).

## Existing artifacts

Recognize legacy `Status`, `## Tests`, `hotfix.md`, `pr.md`, `dispatch.md`, `resources.md`, and `review/evidence/` without silently converting them. Legacy records do not establish version 1 readiness or authorization. Report migration needs explicitly and do not delete records before producers and consumers have moved together.

New runs keep PR identity, delivery steps, and resource ownership in `run.json`. A PR body may be prepared for preview/publication without becoming another operational record. Feedback reports retain specialized formats; accepted fixes become linked tickets before a new execution. Report-only work never authorizes implementation implicitly.
