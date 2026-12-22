# Providers

Where each agent provider reads project instructions, rules and hooks. Formats change: when you are unsure about one, or the provider's version is newer than this table, check its current docs before writing, and tell the user what you checked.

| Id | Provider | Spot it by | Rules folder (team) | Instructions file: team / personal | Session-start hook |
|---|---|---|---|---|---|
| `claude-code` | Claude Code | you are Claude Code; `CLAUDE.md` or `.claude/` | `.claude/rules/nightcrawler-<step>.md` | `CLAUDE.md` / `CLAUDE.local.md` | `SessionStart` in `.claude/settings.json` / `.claude/settings.local.json` |
| `cursor` | Cursor | `.cursor/`, `.cursorrules` | `.cursor/rules/nightcrawler-<step>.mdc` | `AGENTS.md` / none | check its docs (`.cursor/hooks.json`) |
| `codex` | OpenAI Codex | you are Codex; `AGENTS.md` | none | `AGENTS.md` / none | none known |
| `gemini` | Gemini CLI | you are Gemini CLI; `GEMINI.md` or `.gemini/` | none | `GEMINI.md` / none | check its docs (`.gemini/settings.json`) |
| `copilot` | GitHub Copilot | `.github/copilot-instructions.md`, `.github/instructions/` | `.github/instructions/nightcrawler-<step>.instructions.md` | `.github/copilot-instructions.md` / none | none known |
| `windsurf` | Windsurf | `.windsurf/`, `.windsurfrules` | `.windsurf/rules/nightcrawler-<step>.md` | `AGENTS.md` / none | none known |
| `agents-md` | any other | `AGENTS.md` | none | `AGENTS.md` / none | none known |

## Where outputs go

- **`share: team`:** rules go in the rules folder when the provider has one, and otherwise in a marked block in the team instructions file.
- **`share: personal`:**
  - Rules go in a marked block in the personal instructions file.
  - A provider with no personal file gets the team file. Tell the user it will be visible to the team once committed.
  - Claude Code's `.claude/rules/` has no personal variant, so personal rules go in `CLAUDE.local.md`.
- **Several providers reading one file:** if more than one provider reads the same instructions file (often `AGENTS.md`), write the block once.

## Rule file headers

Put the header first in each rules file, then the step's rules text from its template.

- `claude-code`: no header. Files in `.claude/rules/` load in every session.
- `cursor`:

  ```
  ---
  description: nightcrawler <step> rules
  alwaysApply: true
  ---
  ```

- `copilot`:

  ```
  ---
  applyTo: "**"
  ---
  ```

- `windsurf`:

  ```
  ---
  trigger: always_on
  ---
  ```

## Hooks

Use a hook only where this table or the provider's docs confirm session-start hooks. Elsewhere, the step's instruction text does the same job.

For Claude Code, merge the entry into `hooks.SessionStart` without touching other entries:

```json
{
  "hooks": {
    "SessionStart": [
      { "hooks": [ { "type": "command", "command": ": nightcrawler-<step>; <the step's command>" } ] }
    ]
  }
}
```

Anything the command prints is added to the agent's context. A command that prints nothing costs nothing. The project root is in `$CLAUDE_PROJECT_DIR`.

## Verified facilities

Prefer native harness mechanisms. Configuration directories do not prove isolated workers, background continuity or a scheduler. Dayshift records actual capability checks and continuity conditions. A requested schedule is not an installed schedule; record provider task identity/result only after actual creation. When persistence is unavailable, agree that the session must remain open or provision the missing mechanism. Never ask the user to configure model availability or selection.
