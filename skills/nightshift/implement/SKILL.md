---
name: implement
description: "Build a feature's units against the tests tdd already wrote: the hotfix, each ready ticket, the PRD when it has no tickets, and each review file's must fix findings. One fresh subagent per unit, following the spec, the ticket and architecture.md, then marks each unit done or each finding resolved. Takes a feature folder, a PRD, tickets, a hotfix, a review folder or file. Use for /implement."
---

# Implement

You orchestrate the green half of the cycle. Subagents write the code; implement nothing yourself. `tdd` has already run: each unit carries its tests record, listing the failing tests to make pass or saying why there are none. Everything else you need is in the feature folder's files: [pipeline.md](../../../shared/pipeline.md) says how to read them.

## 1. Prepare

Find the feature folder from the input, check out the branch its tests records name, and update it following the project's git workflow.

## 2. Map the units

Pick the units the input covers, as pipeline.md's [Units](../../../shared/pipeline.md#units) says, and keep those with a tests record that aren't done. In a review file, keep the `must fix` findings that have a `Tests` field. Before spawning, show the map in one short list: each unit, in order, and each file you are leaving out and why (no tests record yet, for `tdd`; waiting on the user; waiting on a blocker; done).

## 3. Run one subagent per unit

For each unit, in order, spawn a fresh subagent in the foreground with:

> Read `<absolute path of this folder>/worker.md` and follow it. Your unit: `<absolute path>`<, findings `<numbers>` for a review file>. Feature folder: `<absolute path>`. Earlier units changed: `<one line each, or "nothing yet">`.

Give paths, not the files' text: the worker reads them with a fresh context.

- One unit at a time, so no two workers edit the same tree.
- Read the report, not the diff, and keep going without the user:
  - **Open question**: answer it from the documents and the code, and spawn a fresh worker for the same unit with your decision. Keep the decision for the reply.
  - **A test looks wrong**: decide from the unit, not the code, whether the test or the code is right. If the test is wrong, spawn a fresh worker allowed to change that test, and add `- **Changed by implement:** <test>: <why>` to the unit's tests record. Never accept a test weakened only so it passes.
  - **`blocked` or `partial` you can't unblock**: skip the unit and every unit that depends on it.
- Check each `done` report by running the record's command yourself: it must pass. Then mark the unit: `Status: done` on a ticket, hotfix or PRD; on each finding, `Status: resolved` with `Resolution: fixed in <commit SHA>`. When a PRD's last ticket is `done` or `wontfix`, set the PRD to `done`.
- If you can't spawn subagents, do each unit yourself by following [worker.md](worker.md).

## 4. Finish

Run the full test suite once. Reply with one line per unit: what was built, and the command that now passes or how it was verified. Then the decisions you made for the workers, the tests changed and why, and the units skipped or waiting, with why. End with the next step from pipeline.md, normally `code-review`.
