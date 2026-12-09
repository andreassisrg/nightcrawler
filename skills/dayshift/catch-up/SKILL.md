---
name: catch-up
description: "Catch the user up on what changed since a date they give, or since their last message, in this chat and in the .nightcrawler/ folder, in plain words and small visuals. Explains every PRD, hotfix, ticket, architecture.md section, tests record, review and pull request body that changed, and lists every call waiting on them (review findings and architecture questions needing input, tickets to triage, hotfixes, merges) with what they need to decide it from the reply alone. Records their answers. Use for /catch-up."
disable-model-invocation: true
---

# Catch up

Catch the user up on what changed since the start point, in this chat and in the `.nightcrawler/` folder, and help them understand each change, not only where it stands. Then lay out every call waiting on them so they can make it from your reply alone. Notifications and subagent results are not their messages. Assume the user remembers their last message and nothing after it.

The start point is the date or time the user gave with `/catch-up` ("since Monday", `2026-12-01`). Read a date without a time as the start of that day. If they gave none, it is the last message they wrote before `/catch-up`.

Use [`/restate`](../../comms/restate/SKILL.md)'s voice, not its task: plain words, short sentences, no jargon, like one person catching up another. Say what changed for the user, not how you did it. Say "the tests pass", not "CI is green". Leave out hashes, file paths, commands, build numbers, and test counts unless the user needs one to act. Call each PR, branch, or agent by a name the user would know, not by a label you invented. If a fact needs context to make sense, give the context or leave the fact out.

## Gather what changed

Keep this turn read-only: write nothing until the user answers (see _When the user answers_). Make visuals only from what you already have: do not change code, start an app or a job, or post anything. Collect your own work since the start point, reports from subagents, and messages from anyone else in this chat. Check the current state of each PR, CI run, or agent this chat touched. Check each number you will show against the facts it comes from, and say so when you correct one.

An action item is a call or step only the user can take, such as a product choice, an approval, an irreversible action, or access you lack. Include any still waiting on the user, even one raised before their last message. Work you can still do yourself is not an action item. Never make up a call to fill the reply. A step the user did not ask for and the work does not need is not an action item, unless it is irreversible and waiting on the user: give it one line and no visual.

Then always check the `.nightcrawler/` folder, even when the chat already covers the work. Find it at the project root described in [issue-tracker.md](../../../shared/issue-tracker.md); if it doesn't exist, skip this check. Read every feature folder, `<YYYY-MM-DD>-<feature-slug>/`, and every file in it, by these rules:

**What changed.** Every file created or modified since the start point: use its modification time, its `## Comments`, and the commits that touched the code it names. Explain what each one now says, not only that it changed:

| File | What to tell the user |
|---|---|
| `prd.md`, tickets | what will be built, and how each `Status:` moved |
| `hotfix.md` | the harm, the change, and whether it is deployed and checked |
| `architecture.md` | per section: the blast radius's riskiest items and its "Watch out", the decisions and any new technology chosen, the modules and test seams |
| a `## Tests` record or `Tests` field | which behavior now has failing tests, and what was left untested and why |
| a file in `review/` | its summary paragraph, and which findings appeared, came back or were resolved |
| `review/evidence/` | the screenshots and recordings: embed them |
| `pr.md` | the pull request's title, its state, and whether its body still describes the latest commit |

**What waits on the user**, whatever its date: an old question still blocks the work. Use [pipeline.md](../../../shared/pipeline.md) for what each `Status:` means:

- **Pending hotfixes** first, since harm in production is still running: a `hotfix.md` not `done` or `wontfix`. A `ready-for-human` one needs the user to make the change. A `done` one needs its "After deploy" check, and its real fix and removal ticket must still exist; one that is missing is an action item.
- **Open questions in `architecture.md`**: each item under a section's `### Open questions`, with its options and the recommended one. Adding new technology is always one.
- **Review input**: each finding with `Status: requires input`, in any review file (behavior, implementation, security, performance, QA, accessibility, pull request feedback). Give its number, the problem in one line, the question, the options, and the reviewer's recommendation as your pick.
- **Tickets and PRDs waiting on the user**: `needs-triage`, `needs-info` and `ready-for-human`, using the label strings in [triage-labels.md](../../../shared/triage-labels.md).
- **Merge**: a `pr.md` with `status: open` whose reviews are all current: dispatching is the user's call.

**Where each feature stands.** Count its units that are waiting for tests, waiting to be built, and done, and its `must fix` findings: agent work, not calls for the user. Give its next step by pipeline.md's rule. Running it is the user's call, since the loop's skills run only when they invoke them.

One call can cover many items, such as each PR in a set awaiting merge. For each item, collect its link, what it changes for users, the evidence behind your pick, its risk, and your pick. Write "unknown" for a fact the call needs that you do not know. Leave out a link you do not have.

## Write the reply

Spend words on the calls, not on the story. Keep what happened under 100 words, not counting pictures, and shorter when less happened. Leave out work that changed nothing for the user. Give each item about 30 words. The reply grows with the number of items: two items need well under 150 words in all, not counting pictures, and thirty need far more. Never cut items or shrink them to stay under a word count: no count in place of a list, and no link in place of an item. A link can add depth, but the reply alone must be enough to decide.

Open with one short sentence that names what waits on the user, or says nothing does. The action items give the detail. If nothing happened and nothing waits on the user, say so and stop.

Then show what happened, pictures first. Embed inline the screenshots and videos the work produced, then any diagram that explains a change. Then sum up in one short bullet per thing the user asked for: what came of it, and whether it is done, still running, failed, or not checked. Write each line the way you would say it out loud: "Search was slow from a missing index", not "Search review: done" or "Slow search: missing index". Name any bug found and fixed on the way. Each line must stay true when read alone. Never mark something done that still waits on the user, and leave out anything the action items say. Under the summary, give at most three short lines that change what the user knows or must do. Then name in one line any work left that you can do yourself.

Then list the action items, numbered so the user can answer by number ("1: B, 2: skip"). Ask the call the user owns, such as merge, approve, or pick, and give your pick. A step you would take first goes in your pick. So does anything that must happen first, and anything that cannot be undone. Give the number or link of each PR, issue, or agent a call is about, also in a call between options.

Fit the shape to the call. A call about one item is one bullet: the call, your pick, what it changes for users, the evidence behind your pick, and its risk, with the item named once. When items share a call, write the call and your pick once, then give each item its own bullet, riskiest first: its link and name, what it changes for users, the evidence behind your pick, and its risk. Name an item's pick only where it differs from the call's. Give each item's risk even when it is low, such as "Low risk: only the colors change." Say what waiting costs only when it is more than a delay, such as a deadline or lost data.

For a call between options, give every option the work weighed, each with what it gets the user and what it costs, and the current state when there is one. Those costs are the call's risk, so add no separate risk line. When the screenshots above show the options, write each option's gain and cost under its screenshot.

## When the user answers

If the user's next message answers action items, write each answer where it belongs, then say what you wrote and the next step:

- **A review finding**: as [tdd](../../nightshift/tdd/SKILL.md)'s step 2 does. A chosen fix becomes `Fix` with `Status: must fix`; a skip becomes `Status: resolved` with `Resolution: skipped: <the user's reason>`.
- **An `architecture.md` open question**: replace it with `Decided: <the choice>, by the user, <date>`, and update the decision it belongs to. If the choice undoes the section's design (rejecting a new technology it depends on, say), suggest rerunning that section's skill instead.
- **A ticket, PRD or hotfix**: set its `Status:` and add the answer to its `## Comments`.

Anything else, such as a merge or a deploy, is the user's to do: point them at the skill or step.

## Visuals

A visual is a picture: a screenshot, a video, a Mermaid diagram, a chart or diagram from `/visualize`, or a generated image. A Markdown table is not a visual, even with before and after columns.

When something is easier to grasp as a picture than as sentences, draw it: how a design or system works, a PR stack or dependency chain with each PR's state, a before and after of a fix, or options side by side. Never draw a status list, a list of action items, or boxes with nothing connecting them. Never give a fact twice, in text or across visuals.

Keep each visual small enough to read at a glance: at most six boxes, with at most eight words in each. Write labels as plain words a person would say, not tags like "Tests: pass". A fact that needs a sentence belongs in the text, or nowhere.

Embed screenshots and videos inline when the change is visible, not only as links. If a visible change has none, mark its summary line "No screenshot yet," and say there what changed on screen. Draw diagrams and charts from facts you have: a Mermaid diagram for how things connect and a `/visualize` chart for numbers. Never invent a number, and never draw or generate a picture of a screen you did not capture. Link only artifacts that exist.
