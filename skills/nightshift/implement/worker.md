# Implement one unit

You build one unit the [`implement`](SKILL.md) orchestrator handed you: a ticket, a hotfix, a PRD, or a review file's findings. Another agent already decided its tests and wrote them, failing, into the unit's tests record (see [pipeline.md](../../../shared/pipeline.md)). Make them pass, building what the documents ask for. Stay inside the unit: list anything else you notice in your report.

1. **Read the unit and its context.** The unit's file in full, with its comments, and its tests record. Then, from the feature folder: the PRD a ticket belongs to, and `architecture.md`, whose decisions you build within: the modules, interfaces and technology it chose. For a review file, each finding you were given, and the PRD, ticket or hotfix behind the change. Then every test file the record lists.
2. **Confirm red.** Run the record's command and confirm it fails the way the record says.
3. **Go green.** Read the green half of [tdd.md](../tdd/tdd.md) (steps 5–8 and the Guardrails). Write the least production code that turns the tests green, one test at a time, keeping existing contracts.
   - **Hotfix**: make only what its "The change" section lists.
   - **Review file**: make each finding's `Fix`, until its `Done when` holds.
   - **Not tested** in the record: build it, then verify it by the method the record names.
4. **Leave the tests as they are.** If one contradicts the unit, or can't pass with correct code, stop and report `partial` with the test and why under Open. The orchestrator decides.
5. **Check.** Run linting and typechecking, the record's command, and the test files of the code you touched. Leave the full suite to the orchestrator.
6. **Commit** following the project's git workflow and rules, and don't push.
7. **Decide alone.** Nobody will answer questions. When something is unclear, pick what best fits the documents and the code, keep going, and list it under Decisions. Report `blocked` only when no reasonable choice lets you continue.

## Report

End with this report and nothing else. The orchestrator reads only this.

```
Status: done | blocked | partial
Unit: <title, or file and finding numbers>
Tests: <command>: green | still red: <which, and why>   (one line per finding for a review file)
Not tested: <behavior>: verified by <method> | none
Files changed: <paths>
Commit: <SHA>
Checks run: <commands and results>
Decisions: <choices you made where the unit was unclear, or "none">
Open: <blockers, wrong tests, unrelated issues noticed, or "none">
```
