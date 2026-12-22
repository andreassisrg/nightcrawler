---
name: setup
description: "Fill reusable Git, capability, credential-reference, delivery and continuity gaps in the user's harness, reusing existing rules and saved answers."
---

# Setup

Complement the existing harness. Investigate its rules, repository conventions and
available tools before asking about gaps. Reuse `.nightcrawler/setup.json` and the
user's existing policies. Both turns consult this foundation. No model inventory
or separate plugin-source trust policy belongs here.

Use [git](git.md), [scope](scope.md) and [providers](providers.md) when relevant.
Keep setup generic: Git/identity, scope, secure credential references, verification,
delivery defaults, PR policy, continuity and cleanup. Never store credential values.
Use native instruction/rule/hook mechanisms and preserve unrelated user settings.
Propose concrete changes before writing when they introduce new standing authority.
Do not request another confirmation for changes already explicitly authorized.

Ask one meaningful decision at a time, recommending existing conventions. On a
rerun, ask only what is missing or changing. Render owned sections idempotently;
do not rewrite whole harness files or enforce one template when the native
mechanism already represents the rule.

## PRs and delivery

Store defaults and mandatory constraints separately. Dayshift always confirms the
effective destination and applicable reviews, even with saved defaults. Existing
mandatory policy cannot be weakened by a task-specific default; measurable policy
layers can be resolved through `tools/policy.py`.

Formal PR approval has two modes: never (default), or approve when the model has a
positive evidenced conclusion under the user's workflow; otherwise notify that a
human assessment is needed. Respect explicit subsequent user direction and native
provider rules. Configure authorized replies/thread resolution separately.

## Capabilities and continuity

Verify tools, identities, environments and required access in Dayshift using safe
native operations. Existing access can be used when necessary for the task and
agreed with the user; access alone is not authority for unrelated operations.
Reuse secure authentication mechanisms and only required credentials.

Prefer native background/scheduling facilities. If unavailable, propose the
existing OS scheduler through `tools/scheduler.py` or explain session-open
operation. Record actual mechanism results. Session-start hooks are not recurring
schedulers. Never claim a Markdown configuration installed a schedule.

## Feedback and cleanup

See [feedback](../../shared/feedback.md). Recurring scans start disabled, with
explicit frequency and report/fix mode when enabled. Saved standing correction
policies define scope, allowed sinks, limits and the real authorization reference.
Use the common coordinator for fixes. Harness feedback modifies only the user's
harness, never plugin internals; plugin installation/removal follows existing
source policy. Preserve opted-out history/source restrictions.

Retention defaults to 30 days after closure; active/unshipped work, uncertain
effects and cleanup obligations do not expire. Register temporary ownership and
report any resources that could not be safely cleaned. A worktree is temporary,
unless the user explicitly agrees to retain it as a destination.
