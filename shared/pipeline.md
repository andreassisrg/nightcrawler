# The delivery loop

The nightshift skills form one loop over a feature folder (see [issue-tracker.md](issue-tracker.md)):

```
(planning) → tdd → implement → code-review → security-review → perf-review → qa-review → accessibility-review → format-pr → babysit-pr ⇢ dispatch
 ↑                     │               │               │               │                │                                     │
 └─────────────────────┴───────────────┴───────────────┴───────────────┴────────────────┴─────────────────────────────────────┘
          any must fix or requires input finding goes back to tdd
```

Planning is optional: [planning.md](planning.md) runs before `tdd` for complex features, and its `architecture.md` feeds the rest of the loop. Each skill reads the loop's state from the feature folder's files, does its one step, writes the state back, and ends by naming the next step with the rule below. No skill starts another: the user calls each one, as `/nightcrawler:<skill>`, since several names also exist outside this plugin. The loop ends only when the user calls `dispatch`.

## Units

A **unit** is one piece of work that one fresh `tdd` worker writes the tests for, and later one fresh `implement` worker builds. Units are as small as the folder allows: a ticket rather than its PRD, one review file rather than a whole review round. Read each file's `Status:` (labels in [triage-labels.md](triage-labels.md)) to tell what is a unit:

| File | A unit when | Done when |
|---|---|---|
| `hotfix.md` | `Status: ready-for-agent` | `Status: done` |
| a ticket in `issues/` | `Status: ready-for-agent` | `Status: done` |
| `prd.md` | `Status: ready-for-agent`, and the folder has no tickets | `Status: done` |
| a file in `review/` | it has a finding with `Status: must fix` | every such finding is `resolved` |

- `needs-triage`, `needs-info` and `ready-for-human` wait on the user, and `done` and `wontfix` are finished: none is a unit. Name the waiting ones in the reply.
- A `requires input` finding waits on the user's answer, which `tdd` asks for first. A `resolved` finding is finished.
- A PRD with tickets is built through its tickets. When the last of them is `done` or `wontfix`, `implement` sets the PRD to `done`.
- A ticket's `Blocked by` tickets go before it. When a blocker isn't `done` and isn't in the run, `tdd` still writes its tests, but `implement` skips it and says which blocker it waits on.

**Order:** the hotfix, then the tickets (blockers first, then by number), then the PRD, then the review files in [review-process.md](review-process.md)'s order, then `pr-review.md`.

### Pick the units from the input

`tdd` and `implement` take what the user passes and run only the units it covers:

| Input | Units |
|---|---|
| a feature folder, or nothing | every unit in the folder |
| `prd.md` | the PRD, or its tickets when it has some |
| one or more tickets | those tickets |
| `hotfix.md` | the hotfix |
| `review/` | every review file that is a unit |
| a review file, or finding numbers (`B2 S1`) | that file, narrowed to those findings when given |

A file that isn't a unit (a ticket still `needs-triage`, a done PRD) runs nothing: say why. Find the folder itself as [Find the feature folder](#find-the-feature-folder) says.

## Where the state lives

| State | Where | Written by |
|---|---|---|
| Tests written for a unit | a `## Tests` section in the ticket, hotfix or PRD; a `Tests` field on each `must fix` finding of a review file | `tdd` |
| Unit implemented | `Status: done` on a ticket, hotfix or PRD; `Status: resolved` plus a `Resolution` line on a finding | `implement` |
| Questions answered | a `requires input` finding turned into `must fix` with the chosen fix, or `resolved` when skipped | `tdd` |
| Change reviewed | one file per review in `review/`, as [review-process.md](review-process.md) lists | each review skill |
| PR body | `pr.md` in the feature folder | `format-pr` |
| PR opened, and its feedback | `pr.md`'s `pr:` and `status:`; `review/pr-review.md` | `babysit-pr` |
| Loop ended | `pr.md`'s `status: dispatched` | `dispatch` |

Every review runs as [review-process.md](review-process.md) says, and its file follows [review-template.md](review-template.md).

### The tests record

`tdd` writes this at the end of a ticket, hotfix or PRD, above `## Comments`:

```markdown
## Tests

- **Branch:** `<branch the tests were written on>`
- **Command:** `<one command that runs exactly these tests>`
- **Files:** `<path>`, `<path>`
- **Red at:** `<commit SHA, or "uncommitted">`: <how they fail, in one line: "3 fail: expected 'paid', got undefined">
- **Not tested:** <behavior>: verify by <method>, because <why>. Or "none".
```

On a finding, it is one field under `Done when`, in the same terms:

```markdown
- **Tests:** `<command>` in `<file>`, red at `<SHA>`: <how they fail>
- **Tests:** none: <why>; verify by <method>
```

A unit **has tests** once its record exists, even one that says "none": a review file has them once each of its `must fix` findings has a `Tests` field. The record is `tdd`'s decision, made either way, so `implement` builds against it without asking whether tests should exist, and a second `tdd` run skips the unit, or in a review file the findings that already have one.

### `pr.md`

```markdown
---
title: <pull request title>
base: <base branch>
branch: <feature branch>
head: <commit SHA the body describes>
pr: <pull request URL, empty until babysit-pr opens it>
status: <draft | open | dispatched>
---

<the pull request body>
```

The body is everything after the second `---`.

## Find the feature folder

Take the first that applies:

1. A path the user passed, or the folder of a file they passed.
2. The folder whose files name the current branch: a tests record's `Branch`, a review's `Branch`, or `pr.md`'s `branch`.
3. The feature the conversation is about.
4. Ask the user which one, listing the folders that still have open units.

## A review is current

A review file is **current** when its `Reviewed version` is the commit at `HEAD` and has no "plus uncommitted changes". Any new commit makes every review stale.

## The next step

Take the first rule that matches, and end the reply with it: `Next: /nightcrawler:<skill>`, and the reason in a few words.

1. A unit without tests, or a `requires input` finding → `tdd`.
2. A unit with tests that isn't done → `implement`.
3. `prd-review.md` or `standards-review.md` missing or not current → `code-review`.
4. `security-review.md` missing or not current → `security-review`.
5. `perf-review.md` missing or not current → `perf-review`.
6. `qa-review.md` missing or not current → `qa-review`.
7. `accessibility-review.md` missing or not current → `accessibility-review`.
8. `pr.md` missing, or its `head` is not `HEAD` → `format-pr`.
9. `pr.md`'s `status` is `draft`, or the pushed branch is behind `HEAD` → `babysit-pr`.
10. `status: open` → `babysit-pr` to keep watching (`/loop 10m /nightcrawler:babysit-pr`), or `dispatch` once the user is satisfied.
11. `status: dispatched` → nothing. Say what is left for the user, such as deploying.

Tickets that wait on the user (`needs-triage`, `needs-info`, `ready-for-human`) never block a rule. Name them in the reply.
