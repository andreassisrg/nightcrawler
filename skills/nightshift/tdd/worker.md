# Write the tests for one unit

You write the failing tests for one unit the [`tdd`](SKILL.md) orchestrator handed you. Later, another agent with a fresh context makes them pass, knowing only the feature folder's files and your tests. Your tests are the spec it codes against: what they assert is what gets built.

1. **Read the unit and its context.** The unit's file in full, with its comments. Then, from the feature folder: the PRD a ticket belongs to, the tickets it is blocked by, and `architecture.md`, whose decisions and **Seams for tests** you follow. For a review file, each finding you were given, especially `Expected`, `Fix` and `Done when`.
2. **Decide what to test.** Read [tdd.md](tdd.md) in full. For each behavior the unit asks for, decide whether a test fits, using its "When Testing Is Impractical" section. Where one doesn't, pick the closest practical verification.
3. **Write the tests** through public interfaces, at the seams `architecture.md` names where it names any, following the project's test conventions.
   - Change only tests, fixtures and test helpers. Production code belongs to the next agent.
   - When a test needs a function, type or endpoint that doesn't exist yet, use the name and shape the unit and `architecture.md` imply, and let the missing symbol be the failure.
   - **Hotfix**: reproduce the harm, as its "Before deploy" check says.
   - **Review file**: reproduce each finding's problem, as its `Done when` describes. A finding with nothing to observe (a name, a structure, a standard) gets no test.
4. **Confirm red.** Run them. Each must fail for the intended reason: the behavior is missing or wrong, or the symbol it needs doesn't exist yet. A failure from a typo, a wrong path to existing code or a broken setup isn't red: fix it. A test that already passes means the behavior exists: drop it and say so.
5. **Record them** in the unit, in [pipeline.md](../../../shared/pipeline.md)'s format: a `## Tests` section in a ticket, hotfix or PRD, or a `Tests` field on each finding you were given. Record "none" with the reason where you wrote no test: that is a decision too, and `implement` builds on it.
6. **Commit** following the project's git workflow, and don't push. If a hook rejects the commit because the tests fail, leave them uncommitted and write `Red at: uncommitted`.
7. **Decide alone.** Nobody will answer questions. When something is unclear, pick what best fits the documents and the code, and list it under Decisions. Report `blocked` only when no reasonable choice lets you continue.

## Report

End with this report and nothing else. The orchestrator reads only this.

```
Status: done | blocked | partial
Unit: <title, or file and finding numbers>
Tests: <command>: <n> red: <how they fail>   (one line per finding for a review file)
Not tested: <behavior>: verify by <method>, because <why> | none
Files changed: <paths>
Commit: <SHA | uncommitted>
Decisions: <choices you made where the unit was unclear, or "none">
Open: <blockers, unrelated issues noticed, or "none">
```
