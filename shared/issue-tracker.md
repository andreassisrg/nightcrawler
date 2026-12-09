# Issue tracker: Local Markdown

Issues and PRDs live as markdown files in `.nightcrawler/` at the **project root**.

## Where the project root is

The project root is `$NIGHTCRAWLER_ROOT` if set. Otherwise it is the directory the session was started in: the first primary working directory, not wherever the working directory has moved since.

- In a multi-repo workspace (a folder holding several independent git repos, often not a git repo itself), the root is that workspace folder. It is never one of the repos inside it, even when the feature touches only one repo and the shell is inside it.
- Never derive the root from `git rev-parse --show-toplevel` of the repo you are editing, and never create `.nightcrawler/` inside a nested repo.
- Always write with an absolute path built from the root, and give that absolute path to the user.

## Conventions

- One feature per directory: `.nightcrawler/<YYYY-MM-DD>-<feature-slug>/`
- The prd is `.nightcrawler/<YYYY-MM-DD>-<feature-slug>/prd.md`
- A hotfix is `.nightcrawler/<YYYY-MM-DD>-<feature-slug>/hotfix.md`, beside the `prd.md` when the feature has one. Its `Status:` line uses the same labels as an issue
- Implementation issues are one file per ticket at `.nightcrawler/<YYYY-MM-DD>-<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01`, never a single combined tickets file
- Reviews are in `.nightcrawler/<YYYY-MM-DD>-<feature-slug>/review/`: one file per review as [review-process.md](review-process.md) lists, and `pr-review.md`, all in the format of [review-template.md](review-template.md), with screenshots, logs and measurements in `review/evidence/`. A reviewed change with no PRD or issues still gets a feature directory, holding only `review/`
- The plan for a complex feature is `.nightcrawler/<YYYY-MM-DD>-<feature-slug>/architecture.md`, written by the planning skills in [planning.md](planning.md)
- The pull request title and body are `.nightcrawler/<YYYY-MM-DD>-<feature-slug>/pr.md`
- How the delivery loop records its progress in these files (tests written, units done, the pull request's state) is in [pipeline.md](pipeline.md)
- Triage state is recorded as a `Status:` line near the top of each issue file (see [triage-labels.md](triage-labels.md) for the role strings)
- Comments and conversation history append to the bottom of the file under a `## Comments` heading

## When a skill says "publish to the issue tracker"

Create a new file under `<project-root>/.nightcrawler/<YYYY-MM-DD>-<feature-slug>/` (creating the directories if needed). Resolve `<project-root>` as above before writing.

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path. The user will normally pass the path or the issue number directly.
