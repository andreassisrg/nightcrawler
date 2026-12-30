---
name: codebase-design
description: "Plan necessary modules, interfaces and test seams during Dayshift. Reference shared PRD decisions and create separate architecture detail only when useful. Use for /codebase-design."
license: "MIT. Adapted from mattpocock/skills, Copyright (c) 2026 Matt Pocock. See THIRD_PARTY_NOTICES.md."
---

# Codebase design

Turn the plan into the modules the code will have, so `tdd` tests through the right interfaces and `implement` builds behind them.

Follow [planning.md](../../shared/planning.md) for the inputs, the subagent and the file. Write necessary module/test-seam guidance in the PRD, or Module design in optional architecture.md. The brief:

> Read the Architecture section first if it exists: design inside its decisions, not around them. Use these words exactly:
>
> - **Module**: anything with an interface and an implementation: a function, a class, a package.
> - **Interface**: everything a caller must know: the signature, errors, invariants, ordering, configuration.
> - **Deep**: a lot of behavior behind a small interface. **Shallow**: an interface nearly as complex as what it hides.
> - **Seam**: where behavior can be swapped without editing that place; where a module's interface lives and its tests attach.
> - **Adapter**: what fills a seam, such as the real database client or a test fake.
>
> For each module the feature adds or changes, write:
>
> - **Module:** its name, and whether it is new or existing (`path:line`).
> - **Interface:** the shape callers use, as a short type sketch, with its errors.
> - **Hides:** the complexity behind it.
> - **Seam:** where its tests attach, and the adapters on each side.
>
> Prefer deepening an existing module to adding a new one. Two checks:
>
> - **Deletion test**: if deleting a module would make its complexity vanish rather than spread to its callers, it is a pass-through. Drop it.
> - **Two adapters**: add a seam only where something varies across it, a test fake included.
>
> End with `### Seams for tests`: a short list of the interfaces `tdd` should test through, the fewer the better.

## Principles

Apply E1 to E6 of the [engineering principles](../../shared/engineering.md) and take the
names from the project's [domain language](../../shared/guides/domain.md). Check a proposed
pattern against the [pattern guide](../../shared/guides/patterns.md). Give the subagent the
absolute paths.

## Shared planning contract

This is a Dayshift analysis. Follow [planning.md](../../shared/planning.md). Distinguish required shared contracts from an adaptable technical approach. Reference stable PRD decision IDs instead of copying decisions into tickets or another document. Preserve established user decisions; recommendations and assumptions are not user approval. Investigate and resolve implementation-critical uncertainty before handoff. Prefer the smallest verifiable shared prerequisite enabling parallel vertical tickets.
