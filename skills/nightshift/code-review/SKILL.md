---
name: code-review
description: 'Review a change along two axes: Behavior (does the code do what the PRD, tickets, hotfix or pull request asked for?) and Implementation (is it built the way this repo''s coding standards and architecture.md require?). Runs both in parallel fresh sub-agents and saves each to its own file in .nightcrawler/, ready for tdd. Use when the user wants to review a branch, work-in-progress changes, a PR (including someone else''s), or asks to "review since X".'
---

Two-axis review of a change:

- **Behavior**: does the code do what the PRD, tickets and hotfix asked for? Saved as `review/prd-review.md`, findings `B1`, `B2`.
- **Implementation**: is it built the way this repo's coding standards and `architecture.md` require? Saved as `review/standards-review.md`, findings `I1`, `I2`.

It works on any change, including one made without nightcrawler, with no PRD and no `.nightcrawler/` directory yet.

## Process

Follow [review-process.md](../../../shared/review-process.md), with two sub-agents instead of one: spawn both together, in the foreground, each with its own brief and file, so neither axis colours the other.

### The standards sources

Before spawning, list the files where the repo documents how code should be written: agent instructions (`CLAUDE.md`, `AGENTS.md`), contributing guides, style guides, ADRs, lint configs worth knowing. If the feature folder has an `architecture.md`, its `## Architecture` and `## Module design` sections are standards sources for this change.

On top of whatever the repo documents, the Implementation axis always carries the **smell baseline** below: a fixed set of Fowler code smells (_Refactoring_, ch.3) that applies even when a repo documents nothing. Two rules bind it:

- **The repo overrides.** A documented repo standard always wins; where it endorses something the baseline would flag, suppress the smell.
- **Always `requires input`.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation, so the user decides whether to fix it. Like any standard here, skip anything tooling already enforces.

Each smell reads _what it is_ → _how to fix_; match it against the diff:

- **Mysterious Name**: a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change. → extract the shared shape, call it from both.
- **Feature Envy**: a method that reaches into another object's data more than its own. → move the method onto the data it envies.
- **Data Clumps**: the same few fields or params keep travelling together (a type wanting to be born). → bundle them into one type, pass that.
- **Primitive Obsession**: a primitive or string standing in for a domain concept that deserves its own type. → give the concept its own small type.
- **Repeated Switches**: the same `switch`/`if`-cascade on the same type recurs across the change. → replace with polymorphism, or one map both sites share.
- **Shotgun Surgery**: one logical change forces scattered edits across many files in the diff. → gather what changes together into one module.
- **Divergent Change**: one file or module is edited for several unrelated reasons. → split so each module changes for one reason.
- **Speculative Generality**: abstraction, parameters, or hooks added for needs the PRD doesn't have. → delete it; inline back until a real need shows.
- **Message Chains**: long `a.b().c().d()` navigation the caller shouldn't depend on. → hide the walk behind one method on the first object.
- **Middle Man**: a class or function that mostly just delegates onward. → cut it, call the real target direct.
- **Refused Bequest**: a subclass or implementer that ignores or overrides most of what it inherits. → drop the inheritance, use composition.

### Behavior brief

> Report (a) requirements the PRD, tickets or hotfix asked for that are missing or partial; (b) behavior in the diff that nothing asked for (scope creep); (c) requirements that look implemented but where the implementation looks wrong; and (d) bugs: inputs or situations where the changed code gives a wrong result, fails, or breaks something that worked before. Quote the requirement for each finding that has one.

### Implementation brief

Give it the standards-source files and the smell baseline above, pasted in full: the sub-agent has no other access to it.

> Report (a) every place the diff breaks a documented standard or a decision in `architecture.md`: cite the file and the rule; and (b) any baseline smell you spot: name it. A documented-standard breach is `must fix` when its fix is clear, a baseline smell is always `requires input`, and a documented repo standard overrides the baseline. Skip anything tooling enforces.

### Report

Check both files as review-process.md's step 5 says. Leave the findings in their own file and order: never merge or rerank them across axes. Reply with each file's path, its counts and its worst finding.

## Why two axes

A change can pass one axis and fail the other:

- Code that follows every standard but does the wrong thing → **Implementation pass, Behavior fail.**
- Code that does exactly what the PRD asked but breaks the project's conventions → **Behavior pass, Implementation fail.**

Reporting them separately stops one axis from masking the other.
