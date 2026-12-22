---
name: cleanup
description: "Clean owned temporary resources and preview or apply retention of closed Nightcrawler records, preserving unintegrated work and pending obligations."
---

# Cleanup

Use recorded resource ownership and the [execution contract](../../shared/execution-contract.md).
Remove temporary worktrees, processes and other owned resources only when their
useful work is preserved and the native safe-removal mechanism agrees. Never
infer ownership from a similar name or delete unique/unintegrated changes.

Attempt cleanup on success, failure, cancellation and recovery. Record failures
and retained paths so the user can understand what remains. Delivered work with
cleanup pending is not fully closed.

For retention, use `tools/nightcrawler.py prune <project>` to preview, then
`--apply` under the saved policy. Default is 30 days after closure. Keep active or
unshipped work, uncertain operations and pending cleanup regardless of age. Follow
existing stricter retention rules. Do not delete project artifacts or delivery
branches. No daemon or periodic schedule is implied by this skill.
