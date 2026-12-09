---
name: setup
description: "Playbook that fits nightcrawler into a project's own agent harness (CLAUDE.md, AGENTS.md, GEMINI.md, rules folders, hooks): learns the team's git workflow and the user's file scope, writes them as instructions for the agent provider in use, gitignores .nightcrawler/, and sets up automatic cleanup of old PRDs. Safe to rerun: a rerun shows the saved answers and edits only what the user changes. Use for /setup, '/setup <step>', a project's first nightcrawler run, or when the user wants to change any of these settings."
---

# Setup

A playbook. Learn how the project works, propose instructions for the user's agent harness, and write the ones the user accepts. Setup adds no enforcement of its own: everything it writes is a file the provider already reads (instructions, rules, hooks), in the user's repository.

| Step | File | Learns | Writes |
|---|---|---|---|
| `git` | [git.md](git.md) | branching, naming, commits, pushing, team conventions | git rules for each provider |
| `scope` | [scope.md](scope.md) | what the agent must not read, must not change, or is limited to | scope rules for each provider |
| `cleanup` | [cleanup.md](cleanup.md) | which PRDs in `.nightcrawler/` are done, stale or abandoned | deletes the ones the user confirms; sets up the automatic run of the [`harness-cleanup`](../nightshift/harness-cleanup/SKILL.md) skill |

Where each provider keeps instructions, rules and hooks is in [providers.md](providers.md).

To add a setting later, add a step file here, a section to `setup.json`, and a row in this table.

## The answers file

Every answer lives in `.nightcrawler/setup.json`. It is the only input to what setup writes, so a rerun can show it and change it:

```json
{
  "version": 1,
  "providers": ["claude-code"],
  "share": "team",
  "git": { },
  "scope": { },
  "cleanup": { }
}
```

- `providers`: the providers to write for, as ids from [providers.md](providers.md).
- `share`: `team` writes the shared files that get committed. `personal` writes the provider's local-only files where it has them.
- `git`, `scope`, `cleanup`: each step's file defines its section.

## Run

1. **Find the project.** Get the root with `git rev-parse --show-toplevel`; if that fails, the project isn't a git repo, so use the current directory.
2. **Gitignore, without asking.** In a git repo, make sure `.nightcrawler/` is ignored: if `git check-ignore -v .nightcrawler/setup.json` prints nothing, or a match from `info/exclude` (which covers only this machine), append `.nightcrawler/` to the root `.gitignore`, creating the file if needed. Skip this outside a git repo.
3. **Load the saved answers** from `.nightcrawler/setup.json`, if it exists.
4. **Pick the providers.**
   - First run: propose the provider you are running in, plus any other provider whose files already exist in the repo ([providers.md](providers.md) says how to spot them).
   - Also ask whether the rules are for the team or only for this user. Recommend `team` when the repo already commits agent instructions, and `personal` otherwise.
5. **Pick the steps.**
   - The user named one (`/setup git`, `/setup scope make infra read-only`): run only that step, starting from the change they gave.
   - First run (no `setup.json`): run every step in order.
   - Rerun: show one table of every saved answer, grouped by step, and ask what to change. Run only the steps involved. If nothing changes, skip to step 7.
6. **Run each step** by reading its file and following it. A step updates its own section of `setup.json`; it doesn't write harness files itself.
7. **Render** every output from `setup.json` (see Render below), and show what would change in each file as a diff. Get a yes, then write.
8. **Check the acceptance criteria** below, and report: what changed, in which file, and how to change it again (`/setup <step>`).

## Render

Build every output from `setup.json` and the templates in the step files, for each provider in `providers`:

- **Rules.** The provider's rules folder gets one file per step that has rules, named `nightcrawler-<step>` with the provider's extension and header. A provider without a rules folder gets one block in its instructions file, holding every step's rules in table order:

  ```
  <!-- nightcrawler:begin (managed by the nightcrawler setup skill; change it with /setup, not by hand) -->
  ...
  <!-- nightcrawler:end -->
  ```

- **Hooks.** For a provider with session-start hooks, add the entries the step files describe. Each entry's command starts with `: nightcrawler-<step>;` (a shell no-op), which marks it as nightcrawler's.
- **Order and wording.** Write sections and list items in the order the templates give, and leave out a line whose answer is empty. Use the template wording exactly, and add nothing else.
- **Removed answers.** When an answer is removed or a provider dropped, delete what it rendered: its file, its lines in the block, its hook entry, or the whole block once it is empty.

## Acceptance criteria

Two runs with the same answers must leave the repo the same. Check each criterion before reporting. If one fails, fix the output, not the criterion.

1. **One input.** Every output can be traced to `setup.json` and the templates. Facts found in the repo change outputs only after the user accepts them into `setup.json`.
2. **No changes on a repeat.** A second run with the same answers writes nothing. The diff in Run step 7 is empty, and you report "no changes".
3. **One copy of everything.** Each output has exactly one owned place: a `nightcrawler-*` rules file, the marked block, a hook entry marked `: nightcrawler-<step>;`, or the `.gitignore` line. A rerun replaces it in place and never adds a second copy.
4. **Nothing else touched.** Content outside those owned places is never changed, including the rest of an instructions file, other hooks, and other settings.
5. **Removal is clean.** Removing an answer or a provider removes what it rendered, and nothing more.
6. **Drift is proposed, never applied.** If the repo has changed since the last run (new branch prefixes, new folders), propose updated answers. Never change `setup.json` without a yes.
7. **Deleting PRDs needs a yes in this run.** Setup deletes PRD folders only when the user confirms them by name during the run. Automatic deletion is the [`harness-cleanup`](../nightshift/harness-cleanup/SKILL.md) skill's job, under the policy the user saved.

## Rules every step follows

- **Find facts yourself.** Read the repo, its git history, its existing agent instructions and its tools before asking anything. Never ask the user something you could look up.
- **Interview in rounds**, like [`grill-me`](../dayshift/grill-me/SKILL.md): number the questions, give your recommended answer for each, word each so "yes" accepts it, and wait for answers before asking questions that depend on them. On a rerun, ask only about what is changing, and offer the saved answer as the default.
- **Respect the existing instructions.** If the repo's instruction files already state a rule, adopt it as the default answer. Point out any conflict rather than writing a second, different rule.
