# Feedback

The native skills diagnose; `tools/feedback.py` owns deduplication and handoff.
Keep check-errors, harness-feedback and codebase-feedback domain briefs separate.
Default to a report; automatic correction requires an existing standing policy
with scope, allowed sinks, limits and a real authorization reference. Scheduled
feedback starts disabled. Source-query failure never becomes an empty success.

Use `nightcrawler.py feedback-tick <project>` from the prepared native scheduler
or optional OS adapter. Saved `.nightcrawler/setup.json` `feedback.<skill>` entries
contain `enabled`, `authorization`, `harness`, `interval_minutes`, `mode`
(`report`/`fix`), `scope`, `allowed_sinks`, optional measurable limits and existing
source references. Model choice remains internal. No new source trust list.

Findings identify a stable `key`, `source`, `environment`, short `summary` and
sanitized `evidence`. Repeated observations update the same issue; recurrence
following resolution creates a linked new correction round. Native skills may
prepare ready correction runs, but the common coordinator performs implementation,
verification and delivery. Confirmations cite the actual standing policy, not an
invented interview. Product questions beyond its scope remain exceptional blockers.

Use only capabilities and history allowed by the existing harness. History is
relevant by default unless explicitly opted out. Diagnose only useful, evidenced
problems; a clean scan is valid. Incremental codebase scans begin after an initial
baseline; perform full scans when requested/configured or justified by impact.

Harness feedback may modify only the user's harness. Never alter Nightcrawler or
another plugin's internals/configuration; adding/removing plugins can be proposed
or performed under existing policy and permitted sources. Defer disruptive shared
harness changes until active executions reach safe points. User revocations apply
immediately. Validate changes and reverse only owned changes when validation fails.

Retain metadata and the minimum sanitized failure excerpts. Default retention is
30 days after closure, subordinate to existing policy. `nightcrawler.py prune
<project>` previews eligible records; `--apply` removes only closed owned records
and matching evidence refs. Never remove active work, unshipped results, uncertain
operations, pending cleanup, user artifacts or delivery branches.
