---
name: harness-cleanup
description: "Delete old nightcrawler PRDs: feature folders in .nightcrawler/ that are completed, stale or abandoned and older than the saved age limit (default 30 days). Use when a session-start message or project instruction says to run the nightcrawler cleanup skill, or when the user asks to clean up old PRDs or tickets."
---

# Cleanup

Delete the feature folders in `.nightcrawler/` that are no longer needed. A feature folder is a direct child named `<YYYY-MM-DD>-<feature>/`.

Never touch `.nightcrawler/setup.json`, a folder whose name doesn't start with a date, or anything outside `.nightcrawler/`.

## Policy

Read the `cleanup` section of `.nightcrawler/setup.json`. If it is missing, use the defaults: `max_age_days` 30, and delete all of `completed`, `stale` and `abandoned`.

Only folders whose name date is more than `max_age_days` ago are candidates. A younger folder is always kept.

## Classify each candidate

Check these in order. The first match decides, and you record the evidence. The ticket checks need at least one ticket. A folder that holds only `review/` is judged by the branch or pull request named in its review files:

1. **Abandoned**: every ticket in `issues/` has `Status: wontfix`, or the PRD or a ticket says the work was dropped.
2. **Completed**: every ticket in `issues/` has `Status: done`, or the work is merged into the default branch: the feature's branch is in `git branch -r --merged <default>`, or a pull request for it is merged (`gh pr list --state merged --search <feature>` when the GitHub CLI is set up), or its `pr.md` says `status: dispatched`.
3. **Stale**: no file in the folder changed in the last `max_age_days` days, and no open branch or pull request matches the feature.
4. **Active**: anything else. Keep it. A folder whose `hotfix.md` is not `done` or `wontfix` is always active, whatever the checks above say.

Delete a candidate only if its kind is listed in the policy's `delete`.

## Run

- **Started automatically** (by a session-start message or a project instruction): don't ask. Delete what the policy says, then report one line per deleted folder (folder, kind, evidence) and the number kept.
- **Started by the user**: show the table (folder, kind, evidence, delete or keep) and delete only the folders they confirm.

Either way, finish by touching `.nightcrawler/.last-cleanup`, so the automatic check stays quiet for a day. Then return to what the session was doing.
