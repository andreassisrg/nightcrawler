# Git and delivery conventions

Read existing harness rules, remotes, branch protection, recent commits and the
project's CI/release instructions. Reuse saved `.nightcrawler/setup.json.git`
answers. Resolve unknown preferences through [Setup](SKILL.md); ask only about gaps.

Record the conventions that matter to this project: base/protected branches,
branch and commit naming, allowed push/force-push operations, PR targets,
reviewers/labels, merge policy and delivery defaults. Distinguish mandatory
restrictions from preferences. Existing saved answers remain valid inputs;
Dayshift resolves them into the current execution contract.

Prefer observed examples over invented regular expressions. If a pattern is useful,
check it against real branches or commits before saving it. Do not default to a
branch such as `dev` when the project uses another.

Delivery follows [the shared contract](../../shared/delivery.md). Setup supplies
reusable defaults and limits; grill-me always confirms the effective destination
and reviews for each task. A prose delivery preference is planning input, not an
executable operation or evidence of deployment.

Render only accepted rules into native harness files, updating owned sections
idempotently and preserving unrelated content. Previously authorized operations
inside unchanged conditions do not require another routine approval.
