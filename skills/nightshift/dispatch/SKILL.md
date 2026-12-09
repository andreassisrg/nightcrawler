---
name: dispatch
description: "End a feature's delivery loop: check every gate (units, findings, reviews, CI, approvals), merge the pull request the way the project's git workflow says once the user confirms, and record the feature as dispatched. The only nightcrawler skill that merges. Use for /dispatch."
disable-model-invocation: true
---

# Dispatch

The user calls this when they are satisfied with the feature. It ends the loop that `babysit-pr` keeps running.

Read [pipeline.md](../../../shared/pipeline.md) first: it defines the units, `pr.md`, and how to find the feature folder.

## 1. Check the gates

Find the feature folder and its `pr.md`. Read the pull request with `gh pr view <url> --json state,headRefOid,reviewDecision,mergeStateStatus,statusCheckRollup`. If it is already merged, skip to step 4.

Show one table, with a row per gate: its state and the evidence.

| Gate | Passes when |
|---|---|
| Units | every unit is done, `resolved` or `wontfix` |
| Questions | no `requires input` finding is open |
| Reviews | every review [review-process.md](../../../shared/review-process.md) lists is current at the pull request's head |
| Body | `pr.md`'s `head` is the pull request's head |
| CI | every required check passes |
| Approval | the pull request has the approvals the repo requires |

## 2. Confirm

Ask one question: merge now? Recommend yes only when every gate passes. Otherwise name the failing gates and recommend the step that fixes each. The user may waive a gate of their own, but never bypass branch protection: no `--admin`.

## 3. Merge

Merge with the strategy the git workflow names: `gh pr merge <url> --squash`, `--merge` or `--rebase`, and `--delete-branch` only if the workflow says so. With `push: never`, the user merges: wait until they say it's done.

## 4. Close the loop

- In `pr.md`, set `status: dispatched` and add `merged: <merge commit SHA>` to the front matter.
- With a hotfix, add to its `## Comments`: "Merged in `<SHA>` on `<date>`. Deploy it and run its after-deploy check."

## Reply

The merged pull request and its commit, any gate the user waived, and what is left for the user: deploying, a hotfix's after-deploy check, the ticket that removes the hotfix, and tickets waiting on a human.
