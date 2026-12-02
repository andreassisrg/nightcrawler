---
name: implement
description: "Implement a piece of work based on a spec or set of tickets, one subagent per unit of work, test-first wherever that makes sense."
disable-model-invocation: true
---

You orchestrate. Subagents write the code. Don't implement anything yourself.

## 1. Prepare

Update the local git repository, and follow the project or repository specific git references and workflows.

If the user passes a ticket reference, fetch it from the issue tracker and state its title before starting. If the reference is ambiguous, pick the closest match and say which one you chose.

## 2. Split into units

A unit is one ticket, or one spec when no tickets exist, or one request the user made directly. Read only enough of each one to list them: path or reference, title, and the tickets that block it. Order them so every unit comes after its blockers.

## 3. Run one subagent per unit

For each unit, in order, spawn a fresh subagent with this prompt:

> Read `<absolute path to this skill's folder>/worker.md` and follow it. Your unit of work: `<ticket or spec path, or the user's request verbatim>`. Agreed seams: `<from the spec, or "none">`. Earlier units changed: `<one line per earlier unit, or "nothing yet">`.

Don't paste the ticket, the spec, or code into the prompt. Give the path, and the subagent reads it.

- Run units one at a time, so no two subagents edit the same working tree. Run independent units in parallel only if each subagent gets its own isolated copy of the repo (a separate worktree), and merge them afterwards.
- Read the subagent's report, not its diff. Don't stop to ask the user anything; the run continues on its own:
  - **Open question**: answer it yourself from the spec, the tickets and the codebase. Pick the option that best fits them, and spawn a fresh subagent for the same unit with your decision added to the prompt. Record the decision for the final report.
  - **`blocked` or `partial`, and you can't unblock it**: skip that unit and every unit that depends on it, and carry on with the rest.
- When a ticket's report says `done`, set that ticket's `Status:` line to the `done` label from `to-tickets/triage-labels.md`.
- If your environment can't spawn subagents, do each unit yourself by following [worker.md](worker.md), one unit at a time.

## 4. Finish

Once all units are done, run the full test suite once, then run the `code-review` skill to review the work.

In the final report, give one line per unit: what was built, whether it was built test-first or how it was verified instead, and anything left open. Then list the decisions you made on the subagents' behalf, and the units you skipped with the reason each was blocked.
