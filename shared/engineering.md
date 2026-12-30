# Engineering principles

The common judgment behind planning, implementation and review. It condenses
established books into rules a worker can apply and a reviewer can check. Read this
page, then only the guides the work needs.

| When the work involves | Read |
|---|---|
| Writing, changing or reviewing any code | [Code and refactoring](guides/code.md) |
| Business rules, states, terms, module or service boundaries | [Domain](guides/domain.md) |
| Choosing a structure for behavior that varies, or reviewing one | [Design patterns](guides/patterns.md) |
| Storage, transactions, caches, queues, jobs, events, providers | [Data and distribution](guides/data.md) |
| Writing or judging tests | [Test discipline](../skills/tdd/tdd.md) |

## Precedence

1. The approved requirement and the user's decisions.
2. The project's written rules and its consistent existing conventions.
3. These principles and guides.

A guide never justifies rewriting a project's style, renaming its vocabulary or
adding an architecture nobody asked for. When a project convention causes a
demonstrated defect, report that defect with evidence instead of silently diverging.

## Principles

- **E1. Manage complexity.** Prefer the design that leaves the next reader less to
  know. Moving complexity elsewhere is not removing it.
- **E2. Simplest design that meets today's need.** Passes the tests, reveals intent,
  repeats no knowledge, has no extra parts. Generality waits for a real second case.
- **E3. One authority per fact.** Each rule, formula, limit or state has one owner.
  Code that only looks alike but changes for different reasons stays separate.
- **E4. Hide decisions.** A module exposes a small interface and hides what is likely
  to change. Callers do not depend on its storage, order of steps or provider.
- **E5. Dependencies point toward policy.** Business rules do not import transport,
  database or provider details, in the form the project already uses.
- **E6. Make invalid states hard to express.** Validate at the boundary, protect
  invariants where the state lives, and fail visibly when one is broken.
- **E7. Change structure and behavior separately.** Each step is one or the other,
  small, and verified.
- **E8. Expect failure and concurrency.** Any call can fail, repeat, arrive late or
  overlap another. Design the outcome instead of assuming the order.
- **E9. Evidence over confidence.** Reproduce, measure or trace before claiming a
  cause, a speedup or a fix.

## When the advice conflicts

| Tension | Rule here |
|---|---|
| Small functions or deep modules | Extract when the piece has its own purpose and a name that replaces reading it. Never split by line count. |
| Remove duplication or wait | Share knowledge that must change together at once. For similar shape, wait for the third case. |
| Clean as you go or keep the diff small | Improve only code the task touches, in its own commit. Report the rest. |
| Few comments or documented interfaces | Names carry the what. Comments carry reasons, contracts, units and invariants the code cannot show. |
| Pattern or plain code | Plain code until a variation that exists today makes it worse. |
| Rich domain model or simple CRUD | Model behavior where rules and invariants live. Leave plain data entry plain. |
| Test first or design first | Agree on the interface, then drive its behavior with tests, one at a time. |
| Strong consistency or availability | Ask what the user loses in each case. Record it as a decision, not a default. |

## Use in each phase

- **Planning** records terms, invariants, ownership and consistency needs in the PRD,
  and names the guides each ticket needs.
- **Implementation** applies the named guides. A principle set aside on purpose gets
  one line in the ticket with the reason.
- **Review** cites a principle or smell only together with its consequence in this
  code. See [maintainability findings](review-process.md#maintainability-findings).

## Sources

Paraphrased and adapted, not quoted: Fowler, *Refactoring* and *Patterns of Enterprise
Application Architecture*; Martin, *Clean Code* and *Clean Architecture*; Gamma et al.,
*Design Patterns*; Shvets, *Dive Into Design Patterns*; Evans, *Domain-Driven Design*;
Vernon, *Implementing Domain-Driven Design*; Kleppmann, *Designing Data-Intensive
Applications*; Nygard, *Release It!*; Ousterhout, *A Philosophy of Software Design*;
Feathers, *Working Effectively with Legacy Code*; Beck, *Test-Driven Development*;
Freeman and Pryce, *Growing Object-Oriented Software, Guided by Tests*; Hunt and Thomas,
*The Pragmatic Programmer*; McConnell, *Code Complete*. Where they disagree, the table
above is this plugin's choice.
