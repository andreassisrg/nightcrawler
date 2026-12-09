# Setup step: cleanup

Deal with the PRDs already in `.nightcrawler/`, then set up the [`harness-cleanup`](../nightshift/harness-cleanup/SKILL.md) skill to run on its own. Save the answers in the `cleanup` section of `.nightcrawler/setup.json`. Follow the [playbook's rules](SKILL.md#rules-every-step-follows).

## Answers

```json
"cleanup": {
  "automatic": true,
  "max_age_days": 30,
  "delete": ["completed", "stale", "abandoned"]
}
```

These defaults apply when the section is missing. The [`harness-cleanup`](../nightshift/harness-cleanup/SKILL.md) skill defines the three kinds of PRD folder.

## Existing PRDs

Classify every feature folder in `.nightcrawler/` the way the `harness-cleanup` skill does, and show a table: folder, kind, evidence. Then ask:

1. **"Delete these now?"** List the folders that are completed, stale or abandoned, by name. Delete only the ones the user confirms. If none qualify, say so and skip the question.

## Automatic cleanup

2. **"Clean up old PRDs automatically, deleting completed, stale and abandoned ones older than 30 days? (recommended: yes)"** If the table shows PRDs still in use past that age, recommend a longer period. Mention that `.nightcrawler/` is gitignored, so deleted PRDs can't be recovered from git.

When `automatic` is true, render for each provider:

- **Claude Code**: a `SessionStart` hook entry (see [providers.md](providers.md#hooks)), with `30` replaced by `max_age_days`:

  ```sh
  : nightcrawler-cleanup; d="${CLAUDE_PROJECT_DIR:-.}/.nightcrawler"; [ -d "$d" ] || exit 0; [ -n "$(find "$d/.last-cleanup" -mtime -1 2>/dev/null)" ] && exit 0; c=$(date -u -v-30d +%F 2>/dev/null || date -u -d "30 days ago" +%F); n=$(ls "$d" | awk -v c="$c" '/^[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]-/ && substr($0,1,10) < c' | wc -l | tr -d " "); [ "$n" -gt 0 ] && echo "nightcrawler: $n PRD folder(s) in .nightcrawler/ are older than 30 days. Run the nightcrawler harness-cleanup skill before other work."; exit 0
  ```

  It prints nothing, and so costs no context, unless a dated folder is past the age limit and cleanup hasn't run in the last day.
- **A provider with a confirmed session-start hook**: the same command in its hook format, with its project-root variable in place of `$CLAUDE_PROJECT_DIR`.
- **Any other provider**: this rules text:

  ```
  # PRD cleanup

  - At the start of a session, if a folder in `.nightcrawler/` is named with a date more than {max_age_days} days ago and `.nightcrawler/.last-cleanup` is missing or more than a day old, run the nightcrawler harness-cleanup skill before other work.
  ```

When `automatic` is false, render nothing, and remove what an earlier run rendered.
