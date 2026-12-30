---
name: refactor
description: "Improve the structure of existing code without changing its behavior, in small verified steps, or prepare code before a feature. Use for /refactor, or requests to clean up, simplify, restructure or reduce duplication."
---

# Refactor

Read [engineering principles](../../shared/engineering.md) and
[code and refactoring](../../shared/guides/code.md). Add the domain or pattern guide
only when the problem is there.

1. State the reason: the change that is hard today, or the defect the structure keeps
   causing. With no such reason, say the code is fine and stop.
2. Fix the scope and the behavior to preserve: public interfaces, stored data, errors,
   logs others depend on, performance. A bug found on the way is reported separately.
3. Find candidates by evidence: files that change often and are hard to change, repeated
   fixes, rules kept in two places. Rank by benefit to the stated reason.
4. For small bounded work, show the intended moves and proceed when the request already
   authorizes the change. For work across modules, or a changed shared interface, go
   through [grill-me](../grill-me/SKILL.md) and [to-tickets](../to-tickets/SKILL.md).
5. Execute through [implement](../implement/SKILL.md) with the refactoring steps in the
   guide: safety tests first, one named move at a time, green after each, separate
   commits.
6. Review that behavior is unchanged: same tests with unchanged assertions, compared
   interfaces, and callers traced. A test edited to pass needs an explanation.

Report what became easier, the moves made, how behavior was verified and what was left.
