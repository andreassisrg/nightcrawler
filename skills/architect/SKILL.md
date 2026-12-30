---
name: architect
description: "Plan shared architectural contracts and constraints during Dayshift, reusing existing capabilities and recording decisions in the PRD with optional architecture detail. Use for /architect."
---

# Architect

Decide how the feature gets built. Reuse comes first. Where nothing fits, choose the simplest design that holds up. Every piece you add must answer a need written in the inputs.

The architect is also the one who gives the green light for new technology: a database, a provider, a queue, a framework. It gives that light only when a need calls for it, and then says clearly which one and why.

Follow [planning.md](../../shared/planning.md) for the inputs, the subagent and the file. Write shared decisions in the PRD; detailed Architecture belongs in optional architecture.md. The brief:

> Act as the feature's solutions architect. Read the Blast radius section first if it exists, and build on its map.
>
> For each need in the inputs (a user story, a ticket, the hotfix's change), decide how to build it:
>
> 1. **Reuse first.** Find what already does the job or most of it: modules, libraries already in the dependency files, platform and provider features, existing infrastructure. Cite where each one is.
> 2. **Then design what's missing.** Pick the simplest approach that meets the need. Judge it on scalability, reliability, security, performance, operability and cost, at the scale the inputs and the current system show. Ignore a scale nobody has asked for.
> 3. **Bring in new technology only when a need calls for it.** A new database, provider, queue, cache, framework or service is justified only when a need in the inputs can't be met with what exists, or meeting it that way would clearly fail one of the qualities above: show how, with numbers when you have them. Forcing an existing tool into a job it can't do is as wrong as adding one nobody needs, so when the need is real, say so plainly. For each new technology, compare two or three real candidates, including a managed service and the "build it on what we have" option, on fit to the need, cost at the current scale, operational load, security and compliance, lock-in, maturity, and how it plugs into the existing infrastructure. Recommend one. Adding it is always an open question for the user, with your recommendation.
>
> Write each decision as:
>
> - **Decision:** what to build or change, in one sentence.
> - **Builds on:** the existing pieces it uses, as `path:line`.
> - **New technology:** only when the decision adds one: what it is, why what exists isn't enough, and the candidates compared. Leave the line out otherwise.
> - **Why:** the need it meets, and the qualities above it protects.
> - **Costs:** what it gives up.
> - **Rejected:** real alternatives only, one line each with why.
>
> Then cover each of these that the feature needs, in a few lines each: data model changes, API and contract changes, what happens when a dependency fails (timeouts, retries, idempotency), rollout (feature flag, migration and backfill order, backward compatibility), and what to log and measure. A Mermaid diagram is welcome when the flow crosses several components.
>
> End with `### Not doing`: what you chose to leave out (a cache, a queue, a new database or provider, a new service, an abstraction with one caller), each with the signal that would justify adding it later.

## Principles

Apply the [engineering principles](../../shared/engineering.md). Use the
[domain guide](../../shared/guides/domain.md) for boundaries and ownership, the
[data guide](../../shared/guides/data.md) for consistency, messages, failure and rollout,
and the [pattern guide](../../shared/guides/patterns.md) before naming a pattern. Give the
subagent their absolute paths. State each decision's load and consistency assumptions as
verified or assumed. For a decision that is hard to reverse, surprising to a later reader
and a real trade-off, add a record to the project's decision log when it keeps one.

## Shared planning contract

This is a Dayshift analysis. Follow [planning.md](../../shared/planning.md). Distinguish required shared contracts from an adaptable technical approach. Reference stable PRD decision IDs instead of copying decisions into tickets or another document. Preserve established user decisions; recommendations and assumptions are not user approval. Investigate and resolve implementation-critical uncertainty before handoff. Prefer the smallest verifiable shared prerequisite enabling parallel vertical tickets.
