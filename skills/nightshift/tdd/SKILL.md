---
name: tdd
description: "Write the failing tests for a feature's units before anyone implements them: the hotfix, each ready ticket, the PRD when it has no tickets, and each review file with must fix findings. One fresh subagent per unit, each recording its tests in the unit's file so implement knows what to make pass. Settles open requires-input findings with the user first. Takes a feature folder, a PRD, tickets, a hotfix, a review folder or file. Use for /tdd."
---

# TDD

You orchestrate the red half of the cycle. Subagents write the tests; write no test and no production code yourself. Everything you need is in the feature folder's files: [pipeline.md](../../../shared/pipeline.md) says how to read them.

## 1. Prepare

1. Find the feature folder from the input. A request with no file behind it becomes one ticket first, in a new feature folder, using [to-tickets](../../dayshift/to-tickets/SKILL.md)' local template with `Status: ready-for-agent`.
2. Get on the feature's branch, following the project's git workflow: the `Branch` of an existing tests record or review, or a new branch from the updated base branch.

## 2. Settle the open questions

Collect the `requires input` findings in the input's review files: all of them for a feature folder or `review/`. Ask them all in one round, in [grill-me](../../dayshift/grill-me/SKILL.md)'s format: the finding's number and question, its options, and its recommendation as yours. Wait for the answers.

Write each answer into its finding. A chosen fix: rewrite `Fix` as that fix and set `Status: must fix`. A skip: `Status: resolved` with `Resolution: skipped: <the user's reason>`. A question left open stays as it is.

## 3. Map the units

Pick the units the input covers, as pipeline.md's [Units](../../../shared/pipeline.md#units) says, and keep those with no tests record yet. In a review file, keep the `must fix` findings with no `Tests` field. Before spawning, show the map in one short list: each unit, in order, and each file you are leaving out and why (waiting on the user, done, tests already written).

## 4. Run one subagent per unit

For each unit, in order, spawn a fresh subagent in the foreground with:

> Read `<absolute path of this folder>/worker.md` and follow it. Your unit: `<absolute path>`<, findings `<numbers>` for a review file>. Feature folder: `<absolute path>`. Branch: `<branch>`. Tests written for earlier units: `<one line each, or "none yet">`.

Give paths, not the files' text: the worker reads them with a fresh context.

- One unit at a time, so no two workers edit the same tree.
- Read the report, not the diff, and keep going without the user:
  - **Open question**: answer it from the documents and the code, and spawn a fresh worker for the same unit with your decision. Keep the decision for the reply.
  - **`blocked`**: skip the unit and the units that depend on it.
- Check each `done` report: the record exists in the unit, and its command fails the way the record says when you run it. If not, spawn a fresh worker with what you saw.
- If you can't spawn subagents, do each unit yourself by following [worker.md](worker.md).

## Reply

One line per unit: the tests written and how they fail, or why it has none. Then the questions the user answered, the decisions you made for the workers, and the units skipped or waiting, with why. End with the next step from pipeline.md, normally `implement`.
