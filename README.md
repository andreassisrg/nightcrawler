# Nightcrawler

Plan with your agent, then let it implement, test, review and deliver within the
scope you approve. Works with Claude Code and Codex.

## Install

Requires Git, Bash, Python 3.9+ and an authenticated Claude Code or Codex CLI.
Supports macOS and Linux; use WSL on Windows. No Python packages are needed.

Clone the full repository so skills can access its shared files and tools:

```sh
git clone https://github.com/andreassisrg/nightcrawler.git "$HOME/.local/share/nightcrawler"
```

### Claude Code

From the project you want to work on, start Claude with the plugin loaded:

```sh
claude --plugin-dir "$HOME/.local/share/nightcrawler"
```

Use this flag each time you start a session with Nightcrawler.
[Claude Code loading guide](https://code.claude.com/docs/en/plugins/create)

### Codex

Link the skills into your personal skills directory:

```sh
mkdir -p "$HOME/.agents/skills"
for skill in "$HOME/.local/share/nightcrawler/skills/"*/; do
  ln -s "${skill%/}" "$HOME/.agents/skills/nightcrawler-$(basename "$skill")"
done
```

Start a new Codex session in your project. Select `nightcrawler-mode` with
`/skills` or the `$` picker. [Codex skills guide](https://learn.chatgpt.com/docs/build-skills)

## Setup and use

In Claude Code, invoke `/nightcrawler:nightcrawler-mode`. In Codex, select
`nightcrawler-mode`. Then describe what you need:

| Goal | Example request |
|---|---|
| Set up a project | “Set up Nightcrawler for this repository.” |
| Build or fix something | “Add CSV export. Plan it with me and deliver a draft PR.” |
| Review someone else's PR | “Review this PR without changing code. Keep the report local: URL.” |
| Catch up | “Where did we leave off?” |

The entry point routes automatically. Setup fills gaps in your existing harness
and reuses saved answers about Git, tools, access and delivery preferences. Keep
credentials in your existing secure authentication tools.

For implementation, Nightcrawler investigates the project, maps scenarios and
asks about decisions. Before execution, it confirms the plan, reviews and delivery
destination. When ready, tell it:

> I approve the plan and draft PR delivery. Start Nightshift.

It then runs eligible tickets in parallel, tests, integrates, reviews, fixes
necessary problems and delivers to the agreed destination. You can ask it to
report progress, pause, resume or cancel.

```mermaid
flowchart TD
    A[Your request] --> B[nightcrawler-mode]
    B --> C[Setup when needed]
    C --> D[Dayshift: investigate and plan together]
    B --> D
    D --> E[You approve the plan and delivery]
    E --> F[Nightshift: parallel tickets and tests]
    F --> G[Integrate and review the complete result]
    G -->|Necessary fixes| F
    G --> H[Deliver and clean temporary resources]
    B --> I[Third-party PR: review only]
    I --> J[Local report or authorized publication]
    B --> K[Catch up on existing work]
```

Work is saved under the project's `.nightcrawler/` directory. Continuing after
you close the session requires a running executor or a configured scheduler.

## Uninstall

**Claude Code:** start future sessions without `--plugin-dir`.

**Codex:** remove only the links pointing to this checkout, then restart Codex:

```sh
for skill in "$HOME/.local/share/nightcrawler/skills/"*/; do
  link="$HOME/.agents/skills/nightcrawler-$(basename "$skill")"
  if [ -L "$link" ] && [ "$(readlink "$link")" = "${skill%/}" ]; then
    unlink "$link"
  fi
done
```

You can then delete `$HOME/.local/share/nightcrawler`. Project records in
`.nightcrawler/` remain. If you enabled recurring jobs, ask Nightcrawler to disable
them before uninstalling.
