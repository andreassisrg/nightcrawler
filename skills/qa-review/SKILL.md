---
name: qa-review
description: "Use a change the way its users will: run the app, walk every user story, acceptance criterion and hotfix check end to end, and probe the edges and nearby features. Returns a short report in the shared finding format. Use for /qa-review, or to QA a branch or PR."
---

# QA review

Tests prove what their author thought of. QA proves the feature works for a person using it: the running app, real inputs, the path a user takes.

Follow [review-process.md](../../shared/review-process.md), including its running-app guidance. Return the report to the main agent (optional file `review/qa-review.md`), with findings numbered `Q1`, `Q2`. The brief:

> Build a checklist from the PRD's user stories, each ticket's acceptance criteria, the scenario map, and applicable incident operational checks. With none of those, build it from the pull request's description. Walk each item in the running app as a user would, and record what you did and saw: the command, request or screen, and the result.
>
> Use real services where the behavior depends on them. In-memory repositories cannot show races, constraints, locks or migration errors. Run two different operations on the same record at once, not only the same one twice.
>
> Then probe the edges of what changed: empty, very long and non-ASCII input; zero, one and many items; repeated and concurrent actions; going back halfway through a flow; a slow or failing dependency. Try the neighboring features the diff touches, and those `architecture.md`'s Blast radius names, to catch regressions.

Report coverage and actual limitations briefly; counts are optional when useful.
