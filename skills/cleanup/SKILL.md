---
name: cleanup
description: "Clean owned temporary worktrees, processes and containers, preserving unfinished work and making retained resources visible."
---

# Cleanup

Read resource ownership in `run.md` and existing records. Inspect actual Git,
native tasks and environments before removal. Remove only owned resources whose
useful work is integrated or otherwise preserved, using normal safe-removal tools.
Do not infer ownership from a name or force-remove uncommitted/unique work.

Attempt cleanup after success, failure, cancellation and recovery. Record failures
and retained paths in the run note so the user knows what remains. A worktree is
temporary unless explicitly agreed as a final destination.

Apply the agreed retention policy to closed owned records, defaulting to 30 days
when adopted. Preview candidates; preserve active/unshipped work, uncertain effects,
pending cleanup, user artifacts and delivery branches. Do not remove legacy
journal/evidence refs while an in-flight run still depends on them. Native schedules
are disabled through their actual owning facility, not by deleting a note.
