---
name: blast-radius
description: "Investigate affected code, consumers, contracts, data and integrations during Dayshift; feed scenario coverage, dependencies and regression verification. Use for /blast-radius."
license: "MIT. Adapted from pstack, Copyright (c) 2026 Lauren Tan. See THIRD_PARTY_NOTICES.md."
---

# Blast radius

Map everything the feature will touch before anyone builds it, so nothing downstream surprises the implementer. Listing the obvious callers is not the job: a subagent can grep those in seconds. The job is what grep won't show.

Follow [planning.md](../../shared/planning.md) for the inputs, the subagent and the file. Feed scenarios, dependencies and verification in the PRD; detailed Blast radius belongs in optional architecture.md. The brief:

> Find everything the feature in these documents will touch. Look in the code, config, infrastructure files and docs; never guess from a name. Cover each category that applies:
>
> - **Repositories**: every repo the change edits, and every repo that consumes what it changes (shared packages, API clients, generated types, shared schemas).
> - **Code**: the modules and entry points that change, their callers, and shared libraries.
> - **Data**: tables and migrations, caches, files and buckets, queues and topics, search indexes, and who else reads or writes each.
> - **Contracts**: APIs, events, webhooks, file formats, SDKs and CLIs that others depend on, and how they are versioned.
> - **Providers**: third-party services (payments, auth, email, cloud services, AI APIs), with their limits, quotas, costs, and whether a sandbox exists.
> - **Tools and infrastructure**: CI/CD, build, infrastructure as code, feature flags, scheduled jobs, environment variables and secrets, logs, metrics, alerts and dashboards.
> - **People**: owners from `CODEOWNERS`, other teams, docs to update, users to tell.
>
> Give each category a table: item, what changes (read, write, or contract change), evidence (`path:line` or the command and its output), and risk (low, medium or high, with what breaks). Name the categories you checked and found nothing in, in one line.
>
> Then write `### Watch out`:
>
> - The few items most likely to break, each with the cheapest check that would catch it before release.
> - **The one fact the feature's safety depends on**, such as "nothing else writes to this table". Prove it as far as is cheap, and say how far you got: cited at `path:line`, walked through step by step, or shown by a script or test you ran (paste its output). Write "unproven" when you couldn't.

## Shared planning contract

This is a Dayshift analysis. Follow [planning.md](../../shared/planning.md). Distinguish required shared contracts from an adaptable technical approach. Reference stable PRD decision IDs instead of copying decisions into tickets or another document. Preserve established user decisions; recommendations and assumptions are not user approval. Investigate and resolve implementation-critical uncertainty before handoff. Prefer the smallest verifiable shared prerequisite enabling parallel vertical tickets.
