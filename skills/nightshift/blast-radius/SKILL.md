---
name: blast-radius
description: "Map everything a planned feature will touch (repos, code, data, contracts, providers, tools, infra, people) and prove the one fact its safety depends on, from its prd.md, tickets or hotfix.md. Writes the Blast radius section of the feature's architecture.md. Feature planning step; use for /blast-radius."
---

# Blast radius

Map everything the feature will touch before anyone builds it, so nothing downstream surprises the implementer. Listing the obvious callers is not the job: a subagent can grep those in seconds. The job is what grep won't show.

Follow [planning.md](../../../shared/planning.md) for the inputs, the subagent and the file. The section is `## Blast radius`. The brief:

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
