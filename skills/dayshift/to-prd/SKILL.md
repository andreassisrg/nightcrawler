---
name: to-prd
description: "Turn the current conversation into a product requirements document (prd.md) and publish it to the project issue tracker: no interview, just synthesis of what you've already discussed. Checks first whether the work needs a PRD, and links any hotfix in the same feature. Use after a grilling session, or for the real fix behind a hotfix."
---

This skill takes the current conversation context and codebase understanding and produces a PRD. Do NOT interview the user; just synthesize what you already know.

## Process

1. **Check that a PRD fits.** Go on only when there is code to change for good, and it changes what users can do or is too big for one ticket.
   - Nothing to build: write nothing, and say why.
   - Small, clear work (a bug with a known fix, a chore): say so, and follow [to-tickets](../to-tickets/SKILL.md) instead, from the conversation.
   - Either way, if the conversation describes harm in production right now and the feature folder has no `hotfix.md`, say so and suggest [to-hotfix](../to-hotfix/SKILL.md).

2. Explore the repo to understand the current state of the codebase, if you haven't already.

3. Sketch out the seams at which you're going to test the feature. Existing seams should be preferred to new ones. Use the highest seam possible. If new seams are needed, propose them at the highest point you can. The fewer seams across the codebase, the better - the ideal number is one.

4. Write the PRD using the template below, then publish it to the project issue tracker. Apply the `ready-for-agent` [triage label](../../../shared/triage-labels.md) - no need for additional triage.

5. Save the product requirements document in the [issue tracker](../../../shared/issue-tracker.md) as prd.md. Use the folder of the feature the work belongs to when one exists, such as the folder of a `hotfix.md` this PRD is the real fix for.

6. **Link a hotfix.** If the folder has a `hotfix.md`:
   - Name it in Further Notes, as a temporary change this work replaces and then removes.
   - Point its **Real fix** line at `prd.md`.
   - If it left a `needs-triage` placeholder ticket for the real fix, fold what it says into the PRD and delete it.

<prd-template>

## Problem Statement

The problem that the user is facing, from the user's perspective.

## Solution

The solution to the problem, from the user's perspective.

## User Stories

A LONG, numbered list of user stories. Each user story should be in the format of:

1. As an <actor>, I want a <feature>, so that <benefit>

<user-story-example>
1. As a mobile bank customer, I want to see balance on my accounts, so that I can make better informed decisions about my spending
</user-story-example>

This list of user stories should be extremely extensive and cover all aspects of the feature.

## Implementation Decisions

A list of implementation decisions that were made. This can include:

- The modules that will be built/modified
- The interfaces of those modules that will be modified
- Technical clarifications from the developer
- Architectural decisions
- Schema changes
- API contracts
- Specific interactions

Do NOT include specific file paths or code snippets. They may end up being outdated very quickly.

Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it within the relevant decision and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo, just the important bits.

## Testing Decisions

A list of testing decisions that were made. Include:

- A description of what makes a good test (only test external behavior, not implementation details)
- Which modules will be tested
- Prior art for the tests (i.e. similar types of tests in the codebase)

## Out of Scope

A description of the things that are out of scope for this PRD.

## Further Notes

Any further notes about the feature.

</prd-template>
