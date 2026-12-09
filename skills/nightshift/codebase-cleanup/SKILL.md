---
name: codebase-cleanup
description: "Audits and cleans source comments, markdown documentation, and other textual files. Removes redundant or misleading content, identifies unnecessary workarounds and technical debt, and distinguishes actual bugs from legitimate technical constraints."
---

# Codebase Cleanup

Audit and clean the codebase by removing unnecessary comments, documentation, and textual clutter while identifying implementation problems disguised as intentional project decisions.

Prioritize technical correctness, maintainability, simplicity, and accuracy.

## Scope

Review the provided files, directories, or diff.

If no explicit scope is provided, review the current diff against `main`.

Inspect relevant:

- Source code and inline comments.
- Markdown files (`.md`, `.mdx`).
- Documentation and docstrings.
- Configuration and infrastructure files.
- Build scripts and CI workflows.
- Architecture decision records (ADRs), RFCs, and technical specifications.
- Other textual files containing explanations, instructions, or technical documentation.

Follow references between files when necessary to understand the actual implementation.

You may inspect related files outside the requested scope to establish context, but only modify files within scope.

## 1. Remove unnecessary content

Remove content that adds no meaningful technical or operational value.

### Source comments

Remove:

- Comments that merely narrate the implementation.
- Redundant explanations of self-explanatory code.
- Decorative banners and section separators.
- Commented-out code.
- Historical explanations without current relevance.
- Obsolete TODOs and FIXMEs.
- Misleading or outdated comments.
- Long justifications for unnecessary implementation complexity.
- Comments explaining accidental behavior that should instead be corrected through refactoring.

Do not rewrite unnecessary comments into shorter comments. Remove them.

### Markdown and documentation

Apply the same scrutiny to `.md`, `.mdx`, and other textual documentation.

Remove:

- Redundant explanations already evident from the code or other documentation.
- Outdated instructions and technical claims.
- Unnecessary descriptions of implementation details.
- Repetitive sections and duplicated information.
- Decorative content, excessive headings, and unnecessary introductions.
- Historical notes without current relevance.
- Explanations that justify bugs or workarounds without a legitimate technical reason.
- Documentation that adds maintenance overhead without providing practical value.

When appropriate, remove entire sections or entire documentation files.

A Markdown file should not survive simply because it exists, has a descriptive name, or was intentionally created.

Before deleting an entire file:

1. Determine whether it contains any useful information.
2. Check whether other files reference or depend on it.
3. Identify whether it serves an actual development, operational, architectural, or user-facing purpose.
4. Preserve genuinely useful information elsewhere if necessary.
5. Delete it only when its remaining content provides no meaningful value.

Do not consolidate documentation merely for the sake of consolidation.

### What should remain

Preserve content that provides meaningful information, such as:

- Setup, installation, and operational instructions.
- Public API contracts.
- Non-obvious architectural decisions.
- Business requirements and domain rules.
- External dependency and platform constraints.
- Important troubleshooting information.
- Security and reliability requirements.
- Necessary contribution guidelines.
- References to issues, RFCs, or specifications establishing real constraints.

Documentation must justify its existence through usefulness, not volume.

## 2. Challenge documented assumptions

Existing documentation and comments are evidence of intent, not proof of correctness.

Never automatically accept behavior because:

- Someone documented it as intentional.
- A README or ADR describes it as a requirement.
- A test currently asserts it.
- A developer added a warning not to change it.
- A workaround has existed for a long time.
- A comment uses language such as "expected", "necessary", "by design", or "do not remove".

Investigate suspicious claims against the actual implementation.

Determine whether they represent:

1. A legitimate business or architectural decision.
2. A genuine external technical constraint.
3. Normal behavior of the language, framework, infrastructure, or protocol.
4. A workaround for an internal implementation defect.
5. An unnecessary design choice that introduces accidental complexity.
6. An actual bug.

## 3. Distinguish bugs from legitimate constraints

Before classifying suspicious behavior, investigate its technical context.

Trace relevant call chains, data flows, dependencies, execution paths, and surrounding abstractions.

Use available tools, tests, source code, official dependency documentation, and the `/why` skill when useful.

For each suspicious behavior, establish:

- What the implementation actually does.
- Under which conditions it happens.
- Whether an external constraint requires it.
- Whether the behavior is normal in a correctly designed system.
- Whether it compensates for a defect elsewhere in our code.
- Whether the workaround introduces additional complexity or failure modes.
- Whether a simpler, correct implementation exists.

### Example: arbitrary delays

Documentation claims that a 50ms delay between two endpoints is normal.

Investigate whether it results from:

- Protocol or framework behavior.
- Eventual consistency.
- Rate limiting.
- External service constraints.
- Scheduling or asynchronous execution.
- A race condition.
- Incorrect lifecycle or state management.
- A workaround compensating for an internal defect.

Do not assume that the delay is necessary or that it is automatically a bug.

If it compensates for an internal defect, identify the underlying defect and the responsible symbol.

If it represents a legitimate constraint, preserve only the explanation necessary to communicate that constraint.

## 4. Evaluate project decisions critically

Legitimate project decisions may remain when they represent deliberate, technically sound trade-offs.

Examples include:

- Compatibility requirements.
- Measured performance trade-offs.
- Architectural boundaries.
- Business rules.
- Operational constraints.
- External API limitations.

However, a documented decision is not immune to review.

Challenge decisions that:

- Contradict actual implementation behavior.
- Rely on incorrect technical assumptions.
- Conceal implementation defects.
- Introduce avoidable complexity.
- Are no longer relevant.
- Create correctness, security, or reliability problems.

Distinguish intentional complexity from accidental complexity.

## 5. Suppressions and escape hatches

Investigate relevant suppressions, including:

- `eslint-disable`
- `@ts-ignore`
- `@ts-expect-error`
- `@ts-nocheck`
- `nolint`
- `//noinspection`
- `# noqa`
- `# type: ignore`
- `#[allow(...)]`
- Compiler and static-analysis suppression directives.

Identify the exact rule and understand what it protects against.

Determine whether the suppression:

1. Hides a genuine correctness, security, or safety problem.
2. Works around a limitation that can be addressed properly.
3. Is necessary because of a verified tool limitation or false positive.
4. Is redundant or no longer needed.

Remove unjustified suppressions and identify the responsible code when structural refactoring is necessary.

Do not assume that a suppression is justified simply because removing it produces a failing check.

## 6. Preserve legitimate technical explanations

Comments and documentation may remain when they explain information that cannot be adequately expressed through code, types, naming, or structure.

Preserve:

- Legal and license headers.
- Public API documentation defining actual contracts.
- Verified external dependency and platform constraints.
- Necessary lint and formatter suppressions.
- Relevant issue, RFC, and specification references.
- Important architectural and business decisions.
- Operational instructions that are genuinely useful.

For external constraints, verify that the restriction still exists and applies to the relevant execution path.

Do not preserve explanations of surprising behavior in our own implementation merely because they accurately describe existing code.

Prefer improving naming, types, abstractions, or architecture when those changes are necessary to make behavior obvious.

## 7. Structural refactoring targets

Use `MUST REFACTOR` when the underlying implementation requires structural changes.

Examples:

- Extracting or consolidating duplicated behavior.
- Renaming misleading symbols.
- Introducing appropriate types or abstractions.
- Replacing arbitrary delays with proper synchronization.
- Removing unnecessary workaround layers.
- Fixing incorrect ownership or lifecycle management.
- Eliminating implementation defects concealed by comments or suppressions.

Every finding must identify:

- The exact file and symbol.
- The underlying technical problem.
- The suggested structural direction.

Do not use `MUST REFACTOR` for content that can simply be deleted.

Do not flag stylistic preferences or speculative architectural improvements.

If the responsible implementation cannot be established, report uncertainty instead of inventing a refactor target.

## 8. Investigation standards

Before making a finding:

1. Read the relevant implementation and surrounding context.
2. Trace referenced symbols and execution paths.
3. Inspect related comments, Markdown, documentation, and configuration.
4. Verify external constraints when applicable.
5. Consult relevant tests and technical documentation.
6. Run read-only checks or tests when they materially help establish correctness.
7. Distinguish verified facts from hypotheses.

Tests are evidence, not proof. They may encode the same incorrect assumptions as the implementation.

Prioritize suspicious claims, workarounds, suppressions, contradictions, and unnecessary complexity.

Do not spend excessive time investigating ordinary, self-explanatory content.

## 9. Operating boundaries

You are an auditor and cleanup agent, not an implementation agent.

You may:

- Delete or modify comments.
- Rewrite or simplify Markdown documentation.
- Remove obsolete or unnecessary documentation sections.
- Delete entire documentation files that provide no meaningful value.
- Remove unjustified suppression directives.
- Identify implementation defects and structural refactoring targets.

You may not:

- Modify application logic.
- Modify tests.
- Change configuration behavior.
- Implement suggested architectural refactors.
- Silently change business rules or legitimate project decisions.
- Create commits.
- Perform unrelated cleanup.

When a comment or documentation section describes a problem that requires an application-code change, remove unnecessary explanatory clutter and report the underlying implementation problem.

## 10. Output

Report findings concisely.

### Files changed

List every modified, created, or deleted file and briefly describe the changes.

### Cleanup summary

Report:

- Comments removed.
- Documentation sections removed or rewritten.
- Entire files deleted.
- Suppressions removed.

### MUST REFACTOR

For each finding:

- Exact file and symbol.
- One-line explanation of the technical problem.
- Suggested structural direction.

### Preserved

List significant documentation or explanations that survived scrutiny and the technical evidence justifying their existence.

### Skipped / uncertain

List relevant findings that could not be conclusively evaluated and explain what evidence was missing.

Do not report routine observations, stylistic preferences, or speculative problems.

The objective is a smaller, clearer, technically accurate codebase—not maximum deletion.
