# Harness integration

Use the current harness's own skills, subagents, task tracking, permissions,
background facilities and provider tools. Check its exposed capabilities/current
documentation when uncertain. Do not maintain a parallel host API or wrap its CLI
to recreate those facilities.

Save reusable instructions through its supported project/personal mechanism,
preserving unrelated configuration and the user's sharing choice. When multiple
harnesses read the same instructions, keep the shared rule in one place. Hooks
are useful only for the events they actually support; session-start is not a timer.

Verify capabilities needed by the task during Dayshift: writable isolated workers,
project checks, authenticated external tools, environments and actual wake behavior.
Use existing secure authentication. Do not ask the user to manage model catalogs.
Record actual task/provider identities after creation and describe unavailable
facilities honestly. Native auto-approval is for the work already authorized.
