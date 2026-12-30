# Test-Driven Development

Shared by the [`tdd`](SKILL.md) and [`implement`](../implement/SKILL.md) skills. One worker runs the whole cycle for its ticket, one behavior at a time. When a worker is assigned only the tests, it stops after a verified red and hands over; it still writes only the tests the ticket needs.

Use the red → green → refactor cycle to implement features and fix bugs through focused, meaningful tests. Tests should document expected behavior, catch regressions, and remain useful as the implementation evolves.

TDD should be pragmatic, not ceremonial. Prefer tests that provide meaningful confidence without introducing unnecessary infrastructure, complexity, or maintenance overhead.

## Workflow

1. **Understand the change.** Identify the intended behavior, affected code paths, relevant interfaces, and existing project conventions.
2. **Identify the test boundary.** Find the narrowest public interface (seam) through which the behavior can be observed. Prefer existing test patterns and infrastructure.
3. **Write one focused test.** Encode the expected behavior through the public interface, using independent expected values and realistic scenarios.
4. **Run the test.** Confirm it fails for the intended reason. If it passes or fails for an unrelated reason, investigate before proceeding.
5. **Implement the minimum change.** Write only enough production code to satisfy the current test while preserving existing contracts.
6. **Run the test again.** Confirm the new test passes and that relevant existing tests remain green.
7. **Refactor while green.** Remove duplicated knowledge and unclear names the last step left, without adding behavior. Skip this when nothing needs it. Follow the [refactoring steps](../../shared/guides/code.md#refactoring).
8. **Repeat.** Move to the next behavior or scenario. Let what the last cycle taught you shape the next test.
9. **Validate the result.** Run relevant nearby checks and review the changes for regressions and unnecessary complexity.

## What Makes a Good Test

- **Behavior-oriented:** Verify observable behavior through public interfaces, not private methods, internal state, or implementation details.
- **Independent:** Expected values must come from a reliable source of truth, such as a specification, known-good literal, or worked example.
- **Focused:** Each test should verify one meaningful behavior or scenario.
- **Resilient:** Tests should survive reasonable refactoring as long as the external behavior remains unchanged.
- **Deterministic:** Avoid unnecessary dependence on timing, global state, external services, or unrelated execution conditions.

Prefer meaningful test names that describe capabilities or outcomes rather than implementation details.

## Choosing the Test Scope

Use the narrowest test level that provides sufficient confidence:

- **Unit:** Isolated business rules, transformations, calculations, and domain logic.
- **Component:** Behavior of a component through its public interface.
- **Integration:** Interactions between meaningful system boundaries, such as databases, queues, APIs, and adapters.
- **End-to-end:** Critical user workflows that require validating the complete system.

Do not default to unit tests if an integration test provides a more reliable signal for the behavior being changed. Likewise, do not introduce integration infrastructure when a simple unit test is sufficient.

## Working in Vertical Slices

A unit is already one vertical slice, sized for one context. Within it:

- Write one focused test per behavior the unit asks for, and no more: no tests for behavior the unit doesn't mention.
- Read the code the behavior will live in before writing its tests, so each test calls the interface the implementation will actually have.
- Do not write every test first. Turn each one green before writing the next.

Do not anticipate future requirements or implement unrelated behavior.

Never refactor while a test is red, and never add behavior while refactoring. Keep cleanup inside the scope of the feature or bug fix.

## When Testing Is Impractical

Do not force TDD when the test path is unclear, expensive, brittle, or disproportionate to the change.

Examples include:

- Broad test harness setup for a small change.
- Production-only state or unavailable dependencies.
- Slow end-to-end infrastructure for narrowly scoped behavior.
- Vague reproduction steps or nondeterministic failures.
- Extensive unrelated fixture changes.
- Tests that primarily verify mocks rather than actual behavior.

In these situations, use the closest practical verification instead, such as a targeted script, manual reproduction, browser automation, snapshot comparison, log assertion, or focused integration check.

Prefer no new test over a bad test. If a failing-before test cannot be demonstrated, explicitly state why and describe the alternative verification performed.

## Guardrails

- Never change tests merely to accommodate an incorrect implementation.
- Never weaken existing assertions unless the expected behavior has genuinely changed.
- Avoid testing private methods, internal collaborators, or implementation-specific details.
- Mock only at boundaries you own, such as your adapter over a provider. Take a fake's behavior from a recorded response, the provider's documentation or a contract test run against both.
- Break the production code on purpose once when a test's value is in doubt. If it stays green, it proves nothing.
- Avoid excessive mocking, especially when it makes the test independent of the actual behavior being verified.
- Keep changes and fixtures proportional to the scope of the feature or bug.
- Do not introduce speculative abstractions or additional coverage unrelated to the current change.
- If a bug reveals a broader class of failures, first cover the specific regression, then consider additional scenarios.
- Follow the project's existing testing conventions unless there is a concrete reason to improve them.
