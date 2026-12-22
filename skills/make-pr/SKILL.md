---
name: make-pr
description: "Publish verified work to the agreed remote/PR destination, prepare a short human-readable PR body, and record operations and resource cleanup. Does not imply merge or further delivery. Use for /make-pr."
---

# Make PR

Use the effective delivery agreement, [execution-contract.md](../../shared/execution-contract.md). PR creation is applicable only to the requested destination; never advance beyond it implicitly.

Read the agreed source/target/remote and git conventions. Integrate only owned verified work from registered workspaces, preserving unrelated changes. Verify integrated acceptance/checks and applicable reviews before publication. Do not infer ownership from a recent process timestamp alone.

Prepare a short PR body from completed behavior, necessary technical observations and actual verification. Read the repository's PR template and preserve its headings. Otherwise use Features, Bugfixes and Observations, omitting empty sections. Use one plain sentence per bullet and group related outcomes. Do not expose local .nightcrawler paths, secrets, internal finding IDs or process chatter. A defect introduced and fixed within this branch is not a pre-existing bugfix to advertise.

Publish only through an authorized available provider tool. Prefer structured body arguments or a temporary body file. Record remote/PR identity, published head and operation result in run.json; reconcile uncertain prior publication before creating another PR. A generated body is not another operational state file. Legacy runs retain pr.md until explicit migration.

Confirm the actual remote and PR head match the intended code. Clean registered temporary resources when safe, including on failures; preserve unintegrated work and failed cleanup obligations. Never remove pre-existing resources, dependency environments, secrets or unrelated edits. Report delivery and cleanup independently. Automatic continuation requires an actual coordinator/harness facility.
