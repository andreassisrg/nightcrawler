# Domain

Use this where the difficulty is in the business: rules, states, money, permissions,
lifecycles. Plain data entry needs clear names and validation, not a domain model.

## Language

- Use one term per concept in conversation, PRD, code, API and tests. Read the project's
  glossary if it has one; otherwise take terms from the code and the user.
- Challenge a word with two meanings, or two words for one thing, before planning on it.
  Test the definition with a concrete example at its edge.
- Record resolved terms in the project's glossary, or in the PRD's Language section when
  there is none. Creating a permanent project file follows the user's agreement.
- Do not rename existing code widely to match a new term without an explicit ticket.

## Boundaries

- A bounded context is where a term has one meaning. The same word may be a different
  model elsewhere, such as an account in billing and in login. Do not force one shared
  class on both.
- Name the owner of each piece of data. Other modules ask the owner or receive its
  events; they do not write its tables.
- Translate at the edge. Provider fields, states and errors become the project's own
  terms in one adapter and do not spread inward.
- A module boundary is enough for most contexts. A separate service needs its own reason:
  independent scaling, release, ownership or isolation.

## Rules and state

- Write each invariant as a sentence that must always be true, then find its single
  guardian. Every write path passes through that guardian, including jobs, webhooks,
  admin tools and migrations.
- An aggregate is the set of data that must be consistent in one transaction. Keep it
  small. Refer to other aggregates by identity and accept that they update later.
- Give a value with rules, such as money, period or email, a value type: immutable,
  compared by content, valid from creation.
- List the states and allowed transitions of anything with a lifecycle. Include who
  triggers each, what happens on repetition, and the way back.
- Put a rule on the object that owns its data. Use a domain service only when it belongs
  to none. Application code coordinates and does not decide business rules.
- A domain event states a past fact that others need. Use it when another context must
  react, not to hide a direct call inside one module.

## Checks

- Can any path create a state the business says is impossible?
- Is one rule implemented in two places, such as an endpoint and a report?
- Does a name in the code mean something else to the user?
- Which existing records already break the new invariant, and what happens to them?
