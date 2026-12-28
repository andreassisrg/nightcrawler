---
name: setup
description: "Fill reusable Git, access, verification, delivery and continuity gaps in the user's existing harness, reusing saved answers."
---

# Setup

Complement the user's harness. Read existing project rules and saved
`.nightcrawler/setup.md` or `setup.json` before asking. Reuse the existing format;
keep one authoritative set of answers rather than creating both files.

Investigate Git/identity, scope, credential references, project checks, delivery
preferences, PR policy, continuity and cleanup. Ask one meaningful missing decision
at a time. Preserve unrelated settings and mandatory rules. Use [git](git.md),
[scope](scope.md) and [providers](providers.md) only where relevant.

Save useful reusable answers. Use native instruction/configuration mechanisms for
settings that need enforcement. Models and their availability/selection are internal
harness concerns; no user-maintained model inventory or extra source trust list.
Never store credential values. Existing agreed capability use can proceed without
repeated permission; access does not authorize unrelated operations.

Dayshift always confirms the task's delivery and selected reviews. Distinguish
saved preferences from mandatory limits. Formal PR approval defaults to `never`;
`model` allows approval only with a positive evidenced conclusion under the user's
workflow. Human-assessment notices do not override subsequent explicit user direction.
Configure replies/thread resolution only when useful. See [delivery](../../shared/delivery.md).

Verify native workers can perform the approved edits/commands without routine
prompts before declaring Nightshift ready. Use the user's authorized native
auto-approval/full-edit mode; respect managed host restrictions. Avoid per-worktree
allowlists and nested CLI workers.

Use actual native background/scheduling facilities for continuity. Record task IDs
and limitations. Without one, explain session-open execution; a hook or Markdown
file does not install a timer. Feedback schedules start disabled; standing fix
policies record scope, destination, limits and real authorization. See
[feedback](../../shared/feedback.md). Preserve unfinished resources and make failed
cleanup visible.
