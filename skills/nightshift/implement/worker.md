# Implement one unit

You implement exactly one unit of work (a ticket, a spec, or a request) that the [`implement`](SKILL.md) orchestrator handed you. Stay inside it: don't start other tickets, and don't fix unrelated things you notice. List them in your report instead.

1. Read your unit in full: the ticket or spec file, its comments, and the spec it belongs to if it is a ticket.
2. Read [tdd.md](tdd.md) in full. For each behavior in the unit, decide whether TDD fits, using its "When Testing Is Impractical" section:
   - **It fits**: follow its red → green workflow, at the agreed seams where there are any.
   - **It doesn't fit**: use the closest practical verification it lists instead, and note why.
3. Follow the project's git workflow and rules. Don't push.
4. Run linting and typechecking regularly, and the single test files you touch. Leave the full suite to the orchestrator.
5. Don't wait for answers: nobody will reply. When something is unclear, pick the option that best fits the spec and the codebase, keep going, and list the decision in your report. Report `blocked` only when no reasonable choice lets you continue.

## Report

End with this report and nothing else. The orchestrator reads only this.

```
Status: done | blocked | partial
Unit: <title>
Behaviors:
- <behavior>: test-first (<test file>) | verified by <method>, because <why TDD didn't fit>
Files changed: <paths>
Checks run: <commands and results>
Decisions: <choices you made where the unit was unclear, or "none">
Open: <blockers, unrelated issues noticed, or "none">
```
