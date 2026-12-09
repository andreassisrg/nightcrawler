---
name: to-hotfix
description: "Write hotfix.md: the smallest change that stops harm in production now and can be undone, with how to check it and where the real fix is tracked. Checks first whether a hotfix is needed at all, and writes nothing when it isn't. Use when production is broken and the real fix can't wait, or after a grilling session about harm in production."
---

# To Hotfix

Stop the bleeding. A hotfix is a temporary change that ends the harm in production. The real fix is tracked elsewhere. Speed matters more than polish, but every hotfix must be checkable and undoable.

## Process

Work from the conversation, often a grilling session. Don't grill again.

1. **Pin the harm.** Who is hurt, how, since when, and what shows it (an error, a metric, a query). Find the facts yourself: read the code, the logs you can reach, and `git log` for what changed just before the harm started. Ask the user only what you can't look up, in one round.

2. **Pick the change.** Take the first of these that stops the harm:
   1. revert the change that caused it;
   2. turn off a feature flag or change a config value;
   3. the smallest code change that guards the failing path;
   4. repair the damaged data, together with one of the above.

   It must be undoable. Leave the root cause and cleanup to the real fix.

3. **Check that a hotfix is needed.** Go on only when all three hold:
   - production is harmed now, or will be before the next normal release: an outage, lost or corrupted data, a security hole, lost money, or a blocked critical path;
   - the real fix can't ship before that harm becomes unacceptable;
   - the change from step 2 stops the harm and can be undone.

   When one fails, write nothing. Say which one failed and why, and suggest [to-prd](../to-prd/SKILL.md) for the real fix, marked urgent when there is harm.

4. **Write `hotfix.md`** with the template below, in the feature folder per [issue-tracker.md](../../../shared/issue-tracker.md): beside the feature's `prd.md` when the harm comes from a feature that has one, otherwise in a new `<today>-<feature-slug>/`.
   - Write in [`restate`](../../comms/restate/SKILL.md)'s voice and follow [`unslop`](../../comms/unslop/SKILL.md): someone paged at 3am reads it once and acts.
   - Unlike a PRD, give exact `path:line` references, commands and config keys. It ships today, so they won't go stale.
   - Set `Status:` from [triage-labels.md](../../../shared/triage-labels.md): `ready-for-agent` when the change is code an agent can write, `ready-for-human` when it needs production access or a manual step.

5. **Link the real fix.** Look in the feature folder and take the first that applies:
   - **Tickets exist**: add a last ticket that removes the hotfix, blocked by the ticket that ships the real fix. Point **Real fix** at that ticket.
   - **Only `prd.md` exists**: point **Real fix** at it. [to-tickets](../to-tickets/SKILL.md) adds the removal ticket when it breaks the PRD down.
   - **Nothing yet**: write **Real fix:** `not planned yet`, and one ticket `issues/01-real-fix.md` with `Status: needs-triage` so it isn't forgotten. to-prd or to-tickets replaces it when the real fix is planned.
   - **The hotfix is the real fix**: say why under **Real fix**.

6. **Reply** with the absolute path, the change in one sentence, and what only the user can do: deploy it and run the after-deploy check. If the real fix is not planned yet, suggest to-prd.

<hotfix-template>

# Hotfix: <what it stops, in a few words>

**Status:** <label from triage-labels.md>
**Harm:** <who is hurt and how, in one line>
**Real fix:** <path of the PRD or ticket, or "this is it: <why>">

## What's wrong

<Two to four sentences: what users see, since when, and why it happens. Say whether the cause is confirmed or suspected. Point to the failing code as `path:line`.>

```
<the error or log line that shows it, if there is one>
```

## The change

1. <Each step exact enough for someone with no context: the file and `path:line`, the commit to revert, or the flag and its new value.>

It doesn't fix: <what's left for the real fix, in one line>.

## Check it

- **Before deploy:** <a test or check that fails now and passes with the change>
- **After deploy:** <the metric, log or query that shows the harm stopped, and the value to expect>

## Undo it

<How to undo the change, and what undoing it brings back.>

</hotfix-template>
