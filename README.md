# Nightcrawler

Plan together, then let your agent implement, test, review and deliver the work.
Nightcrawler uses your harness's native agents and tools. Works with Claude Code
and Codex.

## Install

You need Git, Claude Code or Codex, and your project's normal development tools.
The commands below work on macOS, Linux and WSL.

```sh
git clone https://github.com/andreassisrg/nightcrawler.git "$HOME/.local/share/nightcrawler"
```

### Claude Code

From your project, start a session with the plugin loaded:

```sh
claude --plugin-dir "$HOME/.local/share/nightcrawler"
```

For unattended execution, start with native automatic approvals:

```sh
claude --plugin-dir "$HOME/.local/share/nightcrawler" --permission-mode bypassPermissions
```

### Codex

Link the skills, then start a new Codex session in your project:

```sh
mkdir -p "$HOME/.agents/skills"
for skill in "$HOME/.local/share/nightcrawler/skills/"*/; do
  ln -s "${skill%/}" "$HOME/.agents/skills/nightcrawler-$(basename "$skill")"
done
```

Select `nightcrawler-mode` from `/skills` or the `$` picker. Use your harness's
native automatic-approval/full-edit mode for the work you authorize.

## Setup and use

In Claude Code, use `/nightcrawler:nightcrawler-mode`. In Codex, select
`nightcrawler-mode`. Describe what you need:

| Goal | Request |
|---|---|
| Setup | “Set up Nightcrawler for this repository.” |
| Build or fix | “Add CSV export. Plan it with me and deliver a draft PR.” |
| Review a third-party PR | “Review this PR without changing code. Keep the report local: URL.” |
| Catch up | “Where did we leave off?” |
| Resume | “Continue from the saved checkpoint.” |

The mode routes automatically. Setup fills gaps in your existing Git, tools,
access and delivery configuration and reuses saved answers. Keep credentials in
your existing authentication tools.

Dayshift investigates, maps scenarios and asks about decisions. It confirms the
plan, reviews and delivery destination. Approve the agreement when ready:

> I approve the plan and draft PR delivery. Start Nightshift.

Nightshift uses native workers and parallel worktrees, integrates, reviews, fixes
necessary problems and delivers. Ask naturally to check progress, pause, resume
or cancel. Individual skills remain available.

```mermaid
flowchart TD
    A[Your request] --> B[nightcrawler-mode]
    B --> C[Setup when needed]
    C --> D[Dayshift: investigate and plan together]
    B --> D
    D --> E[You approve the agreement]
    E --> F[Nightshift: native workers and parallel tickets]
    F --> G[Integrate and review the complete result]
    G -->|Necessary fixes| F
    G --> H[Deliver and clean temporary resources]
    B --> I[Third-party PR: review only]
    I --> J[Local report or authorized publication]
    B --> K[Catch up or resume existing work]
```

Progress is saved under `.nightcrawler/`. Existing plans, approvals and worktrees
can be resumed, including work from the former Python runtime. Continuing after
closing the session requires a real native background executor or scheduler.

## Engineering principles

Planning, implementation and review share one set of
[engineering principles](shared/engineering.md), adapted from established books on
refactoring, clean code, design patterns, domain-driven design and data systems.
Short guides cover [code](shared/guides/code.md), [domain](shared/guides/domain.md),
[patterns](shared/guides/patterns.md) and [data](shared/guides/data.md); each worker
reads only those its ticket needs. Your project's own rules always come first.

Use `debug` to find a root cause and `refactor` to improve structure without changing
behavior.

## Uninstall

**Claude Code:** start future sessions without `--plugin-dir`.

**Codex:** remove this checkout's links, then restart Codex:

```sh
for skill in "$HOME/.local/share/nightcrawler/skills/"*/; do
  link="$HOME/.agents/skills/nightcrawler-$(basename "$skill")"
  if [ -L "$link" ] && [ "$(readlink "$link")" = "${skill%/}" ]; then
    unlink "$link"
  fi
done
```

You can then delete `$HOME/.local/share/nightcrawler`. Project records remain.
Disable any recurring tasks you enabled before uninstalling.
