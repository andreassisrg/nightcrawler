# Code and refactoring

Follow the project's language idioms and conventions first. Examples of the project's
own good code beat any rule here.

## Writing

- **Names** state the purpose in the project's vocabulary. One concept, one word. If no
  honest name fits, the piece does too much or the idea is unclear.
- **Functions** keep one level of abstraction and one reason to exist. Return early on
  invalid cases. A flag parameter that selects behavior usually means two functions.
- **Commands and queries**: a function that answers a question does not change state.
  When it must do both, the name says so.
- **Interfaces** make the common call easy and misuse hard. Group values that travel
  together. Give a domain concept its own type when mixing it up would be a defect.
- **State** has the smallest scope and one writer. Avoid temporal coupling: if calls
  must happen in an order, make the interface enforce it.
- **Errors** keep their cause and add context once. Handle an error where something
  useful can be done; otherwise return it. Never turn a failure into an empty result.
- **Comments** give the reason, contract, unit, limit or invariant. Update or delete a
  comment when the code beneath it changes.
- **Dead code**, unused options and commented-out blocks are deleted, not kept.

## Smells and their usual move

A smell is a question, not a verdict. Name the future change or defect it causes. If
there is none, leave it.

| Smell | Ask | Usual move |
|---|---|---|
| Unclear name | What does a reader wrongly assume? | Rename |
| Duplicated knowledge | Which copy will be missed in the next change? | Extract, or move to the owner |
| Long function with mixed levels | Which part has its own purpose? | Extract Function, Split Phase |
| Long parameter list, data clump | Do these values form a concept? | Introduce Parameter Object |
| Primitive for a domain concept | Can two of them be swapped by mistake? | Replace Primitive with Object |
| Mutable or global data | Who else writes it? | Encapsulate Variable, narrow the scope |
| Divergent change | Does one module change for unrelated reasons? | Split by reason to change |
| Shotgun surgery | Does one change touch many places? | Move together, inline first if needed |
| Feature envy | Does it use another module's data more than its own? | Move Function |
| Repeated conditional on a type | Will a new case miss one of them? | One map, or polymorphism |
| Message chain | Does the caller know the whole path? | Hide the path behind the first object |
| Middle man, shallow wrapper | Does removing it lose anything? | Inline |
| Speculative generality | Who uses it today? | Remove |
| Inheritance that rejects its parent | Is it really a kind of the parent? | Composition |

## Refactoring

Refactoring changes structure and keeps observable behavior. Wear one hat at a time:
adding behavior or changing structure.

1. Have tests that would notice a behavior change. Where there are none, first write
   characterization tests that record what the code does now, including odd results.
   Do not correct an oddity during the refactoring; report it.
2. If the code resists the change you need, reshape it first, then make the easy change.
3. Take one named move at a time and run the relevant tests after each. When a step
   fails and the cause is not obvious at once, return to the last green state and take
   a smaller step.
4. Commit structure and behavior separately so a reviewer can read each.
5. For interfaces with other consumers or stored data, expand, migrate callers, then
   contract. Do not break and repair.
6. Stop when the change at hand is easy and clear. A nicer shape alone is not a reason
   to continue.

To make untested code testable, find the narrowest seam: pass the dependency in, extract
the pure decision from the effects, or wrap the external call. Avoid rewriting it first.
