---
name: codebase-design
description: "Design the modules a planned feature's code will have: for each, a small interface, what it hides, and the seam its tests go through, preferring to deepen existing modules over adding shallow ones. Reads the feature's architecture decisions, prd.md, tickets or hotfix.md. Writes the Module design section of architecture.md, whose seams tdd uses. Feature planning step; use for /codebase-design."
---

# Codebase design

Turn the plan into the modules the code will have, so `tdd` tests through the right interfaces and `implement` builds behind them.

Follow [planning.md](../../../shared/planning.md) for the inputs, the subagent and the file. The section is `## Module design`. The brief:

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
