---
name: format-pr
description: "Write a feature's pull request title and body into its .nightcrawler/ folder as pr.md, in plain words: what changes for users, why, how it was verified, the risks, and what was decided. Reads the PRD, hotfix, tickets and every review. Pushes nothing. Runs after the reviews in the nightcrawler delivery loop. Use for /format-pr."
---

# Format PR

Write the body a reviewer can approve from without opening any nightcrawler file. Push and open nothing: `babysit-pr` does that.

Read [pipeline.md](../../../shared/pipeline.md) first: it defines `pr.md`, how to find the feature folder, and the next step.

## 1. Gather

- The feature folder, and its branch. The base branch from the project's git workflow, else the default branch.
- The commits and the changed files: `git log <base>..HEAD --oneline` and `git diff --stat <base>...HEAD`.
- The folder's `prd.md`, `hotfix.md`, tickets and `review/` files, and any screenshots in `review/evidence/`.
- The repo's pull request template, if it has one (`.github/pull_request_template.md`, `.github/PULL_REQUEST_TEMPLATE/`, `.gitlab/merge_request_templates/`). When it exists, fill its sections in place of the body below.

If pipeline.md's next step comes before `format-pr` (an open finding, a stale review), write the file anyway and put those first in your reply.

## 2. Write `pr.md`

Read [`restate`](../../comms/restate/SKILL.md) and [`unslop`](../../comms/unslop/SKILL.md), and write in restate's voice, following unslop's rules. `.nightcrawler/` is ignored by git, so reviewers can't open it: never link into it, and bring what they need into the body. Link screenshots only once `babysit-pr` can upload them; until then, name them.

On a rerun, keep the `pr` and `status` values already in the front matter. Otherwise `status: draft` and an empty `pr`. Set `head` to the current `HEAD`. Write the title the way the git workflow writes commit subjects.

Use these sections, and leave out a section with nothing true to say, except the first and "How it was verified":

```markdown
## What changes

<One paragraph for a reader who hasn't seen the work: what a user can do now, or what stops breaking.>

## Why

<The problem, from the PRD's Problem Statement or the hotfix's "What's wrong".>

## How it works

<Only the decisions a reviewer needs to read the diff. A Mermaid diagram if the flow is easier to see than to read.>

## How it was verified

- **Tests:** <what the new tests cover, and the command that runs them>
- **QA:** <the checklist's counts, and anything not checked>
- **Security:** <what was checked, and that nothing is open>

## Risks and rollback

<What could break and for whom. For a hotfix, its rollback.>

## Decisions made in review

<Each `requires input` finding the user decided, and each one skipped, with the reason.>

## Follow-ups

<Tickets waiting on a human, the ticket that removes a hotfix, and anything left out of scope.>
```

A reviewer should read it in two minutes. Leave out the process: which skill ran, how many rounds, finding numbers.

## Reply

The absolute path of `pr.md`, its title, and one line for anything in the body a reviewer will push back on. End with the next step from pipeline.md, normally `babysit-pr`.
