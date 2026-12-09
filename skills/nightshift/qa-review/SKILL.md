---
name: qa-review
description: "Use a change the way its users will: run the app, walk every user story, acceptance criterion and hotfix check end to end, and probe the edges and nearby features. Writes review/qa-review.md in the shared finding format, ready for tdd. Use for /qa-review, or to QA a branch or PR."
---

# QA review

Tests prove what their author thought of. QA proves the feature works for a person using it: the running app, real inputs, the path a user takes.

Follow [review-process.md](../../../shared/review-process.md), including _When the review runs the app_. The file is `review/qa-review.md`, with findings numbered `Q1`, `Q2`. The brief:

> Build a checklist from the PRD's user stories, each ticket's acceptance criteria, and the hotfix's "Check it" section. With none of those, build it from the pull request's description. Walk each item in the running app as a user would, and record what you did and saw: the command, request or screen, and the result.
>
> Then probe the edges of what changed: empty, very long and non-ASCII input; zero, one and many items; repeated and concurrent actions; going back halfway through a flow; a slow or failing dependency. Try the neighboring features the diff touches, and those `architecture.md`'s Blast radius names, to catch regressions.
>
> Each finding's paragraph gives the steps to reproduce, what happened, and what should have happened. Under `Where`, give the code that renders or handles it, marked "likely" when it's your best guess. Use `must fix` when the PRD, a ticket or the hotfix says what should happen, and `requires input` when nothing written covers it, so the user decides whether it is a bug. The summary paragraph gives the checklist's count of passed, failed and not checked items, and why any were not checked.

Add the checklist counts to the reply.
