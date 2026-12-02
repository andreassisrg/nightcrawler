# Setup step: git

Learn how the team uses git and save it in the `git` section of `.nightcrawler/setup.json`. Follow the [playbook's rules](SKILL.md#rules-every-step-follows).

## Answers

```json
"git": {
  "workflow": "GitHub flow: short-lived branches, pull requests, squash merge",
  "base_branch": "main",
  "protected_branches": ["main", "release/*"],
  "branch_example": "feat/add-login",
  "branch_pattern": "^(feat|fix|chore)/[a-z0-9-]+$",
  "commit_example": "feat(auth): add login",
  "commit_pattern": "^(feat|fix|chore|docs|refactor|test)(\\([a-z0-9-]+\\))?!?: .+",
  "push": "allowed",
  "force_push": "with-lease",
  "avoid_commands": [{ "command": "git reset --hard", "reason": "throws away uncommitted work" }],
  "conventions": ["Open pull requests as drafts and link the ticket."]
}
```

`push` is `allowed` or `never`. `force_push` is `never`, `with-lease` or `allowed`. Every field is optional.

## Facts

Gather these yourself, ideally in a subagent if your environment has one:

- Default branch: `git symbolic-ref refs/remotes/origin/HEAD`, else `main`/`master`.
- Branch names in use: `git branch -r --format='%(refname:short)'`. Look for prefixes (`feat/`, `JIRA-123-`).
- Commit style: `git log --no-merges -50 --format=%s` on the default branch.
- Merge style: merge commits (`git log --merges -20 --oneline`), or squash merges (`(#123)` subjects and linear history).
- Written rules:
  - `CONTRIBUTING.md`, pull request templates, `CODEOWNERS`
  - commitlint, husky, lefthook or pre-commit configs, and `.gitmessage`
  - the git rules already in the repo's agent instructions
- Server-side protection, if the GitHub CLI is set up: `gh api repos/{owner}/{repo}/branches/<default>/protection`. Failure is fine.

## Ask

1. Workflow model (trunk-based, GitHub flow, git-flow, other), and which branch new branches start from.
2. Which branches are protected.
3. Branch naming: show the pattern you found and an example. Make it a rule?
4. Commit subjects: same.
5. May the agent push? Force push: never, `--force-with-lease` only, or allowed?
6. Commands to avoid. Offer this list and ask what to add or remove:
   - `git reset --hard`: throws away uncommitted work
   - `git clean -f`: deletes untracked files
   - `git branch -D`: deletes unmerged branches
   - `git checkout .` / `git restore .`: discards every change
   - `git stash drop` / `git stash clear`: loses stashed work
7. Other team conventions (merge strategy, pull request rules, reviews).

Test each pattern before saving it. Run `branch_pattern` against the remote branch names and `commit_pattern` against the recent subjects. Report how many would fail, with two or three examples. Many failures mean the pattern doesn't match how the team works, so ask before keeping it.

## Rules text

Render these lines in this order, and leave out any line whose answer is empty:

```
# Git workflow

- Workflow: {workflow}.
- Start new branches from `{base_branch}`.
- Never commit, merge, rebase, reset or push directly on {protected_branches as `a`, `b`}. Work on a branch and open a pull request.
- Name branches like `{branch_example}` (they must match `{branch_pattern}`).
- Write commit subjects like `{commit_example}` (they must match `{commit_pattern}`).
- {push = never: "Never push; the user pushes." | force_push = never: "Never force push." | force_push = with-lease: "Force push only with `--force-with-lease`, and never to a protected branch."}
- Don't run `{command}`: {reason}.   (one line per avoid_commands entry)
- {convention}   (one line per conventions entry)
```

When `force_push` is `allowed` and `push` is `allowed`, leave the push line out.
