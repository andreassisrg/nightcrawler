# Nightcrawler

Engineering workflows for Claude Code and Codex. Dayshift investigates, interviews
and prepares the execution; Nightshift implements, verifies, reviews, recovers and
delivers under the agreed authority. Setup fills gaps in the user's existing
harness. Individual explanation and editing skills are available across both turns.

Use `/nightcrawler:nightcrawler-mode` or an individual skill. Skills live directly
under `skills/<name>/`; [the registry](skills/registry.json) describes responsibility
and invocation. Old renamed commands have small compatibility redirects.

Trust model judgment; keep deterministic machinery for persistent ownership,
checkpoints, authorized effects and recovery. See [autonomy](shared/autonomy.md).

## Prepare and execute

Keep requirements/scenarios/shared decisions in the PRD, small work checkpoints in
tickets, and the execution agreement in `run.json`. Parallel execution is the
default where isolation is available. Models are discovered/selected internally.
Dayshift verifies capabilities and confirms delivery/reviews before authorization.

Requires Python 3.9+, Bash and Git on macOS/Linux (Windows via WSL). No Python
packages are needed. Resolve commands through the installed plugin's absolute
path when working on another repository.

```sh
python3 -B tools/statecheck.py run /absolute/work
python3 -B tools/nightcrawler.py discover /absolute/work
python3 -B tools/nightcrawler.py check /absolute/work
python3 -B tools/statecheck.py fingerprint /absolute/work
# Record actual user approval of the displayed agreement before execution.
python3 -B tools/nightcrawler.py run /absolute/work
python3 -B tools/nightcrawler.py status /absolute/work
python3 -B tools/nightcrawler.py pause /absolute/work
python3 -B tools/nightcrawler.py resume /absolute/work
python3 -B tools/nightcrawler.py cancel /absolute/work
```

See the [execution contract](shared/execution-contract.md), [planning](shared/planning.md)
and [artifact templates](shared/issue-tracker.md). Fingerprints and structural
readiness never grant authority or prove that claimed checks really executed.
Fixture authorizations/evidence are synthetic examples, not live execution inputs.
The schema checker supports only its explicit bundled keyword subset.

## Review, deliver and observe

Independent final reviews validate the complete PRD and selected review axes;
necessary corrections return through linked tickets. Third-party PR review is a
separate workflow and never implements changes. Reports are short, with concrete
changed-line references. Local versus published reporting is explicit.

GitHub/GitLab adapters use `gh`/`glab` authentication and support private hosts.
Local/Git/PR destinations have built-in operations. Deployment, release, package
publication and custom destinations use the project's prepared command graph,
completion checks and reconciliation. See [delivery](shared/delivery.md).

The foreground runner can wait while its process remains alive. Continuity beyond
a session requires an actual native/background scheduler. `tick` respects explicit
pause/cancel. An optional [OS crontab adapter](tools/scheduler.py) is available;
it installs nothing until invoked under authorization and creates no daemon.

[Feedback skills](shared/feedback.md) share deduplication and authorized correction
handoff. Recurring scans start disabled. Harness feedback modifies the user's
harness, never plugin internals. Cleanup preserves unique/unintegrated work and
keeps unresolved obligations visible. Retention defaults to 30 days after closure.

## Verify and install

```sh
bash scripts/evaluate.sh
# Optional native packaging check, no model call:
bash scripts/evaluate.sh --host
```

Default tests need no credentials, network or paid models. They use simulated
native/provider APIs and actual temporary Git repositories/processes. Live models,
providers, OS schedules and project deployments require the final separate pilot.
Do not interpret offline success as live interoperability certification.

[Claude manifest](.claude-plugin/plugin.json) and [Codex manifest](.codex-plugin/plugin.json)
expose the same skills. For checkout-based Codex discovery, link/copy individual
skill directories into `.agents/skills/` when needed by that harness version.
Native host policy/permissions remain authoritative; the plugin is not an OS
sandbox or secret manager.
