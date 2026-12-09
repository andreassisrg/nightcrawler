# Review file format

Every review file uses this format: those [review-process.md](review-process.md) lists, and `babysit-pr`'s. They have two readers: a person deciding what matters, and an agent with a fresh context that has only this file and the repository, and has to fix what it says.

## Writing it

Write the prose in [`restate`](../skills/comms/restate/SKILL.md)'s voice, like one person explaining the problem to another, and follow the rules in [`unslop`](../skills/comms/unslop/SKILL.md). Quoted code, quoted requirements and the field labels below stay as they are.

- **One finding per problem.** If the same problem appears in several places, list every place under `Where`.
- **Explain before you point.** Each finding opens with a paragraph of two to four sentences: what happens, when it happens, and why it matters. A reader who never opens the code should understand it.
- **Every finding has a location.** Use `path:line` or `path:start-end`, relative to the repository root, with line numbers from the reviewed version. For something missing, give the place where it belongs. For deleted code, give the line where it used to be and say it was deleted.
- **Every finding stands alone.** Repeat a needed fact instead of writing "see above" or relying on this conversation.
- **Status** says who acts next:
  - `must fix`: the fixing agent fixes it without asking. Use it when the right fix is clear and needs no decision: a bug, a missing requirement, or a broken documented standard.
  - `requires input`: the user decides first. Use it for a code smell, behavior nobody asked for, or any finding with more than one reasonable fix. `Fix` then asks the question, lists the options and recommends one.
  - `resolved`: fixed, skipped by the user, or gone. The fixing agent sets it with a `Resolution` line. A reviewer sets it only when merging with an earlier review, as [review-process.md](review-process.md#merge-with-an-earlier-review) says.
- **Order** findings `must fix`, then `requires input`, then `resolved`. A finding keeps its number across runs, so numbers can be out of order.
- **Number findings** by review, so the user can say "fix B2":

  | Review | File | Heading | Prefix |
  |---|---|---|---|
  | Behavior | `prd-review.md` | Behavior review | `B` |
  | Implementation | `standards-review.md` | Implementation review | `I` |
  | Security | `security-review.md` | Security review | `S` |
  | Performance | `perf-review.md` | Performance review | `P` |
  | QA | `qa-review.md` | QA review | `Q` |
  | Accessibility | `accessibility-review.md` | Accessibility review | `A` |
  | Pull request feedback | `pr-review.md` | PR feedback review | `C` |

- **Tests** is written by `tdd`, never by a reviewer, except to carry it over (see [pipeline.md](pipeline.md)).

## Template

Replace everything in `<angle brackets>`. Keep the headings, the labels and their order.

````markdown
# <Heading from the table>: <feature name or pull request title>

<One paragraph: what the change does, whether it holds up, and what to fix first.>

## Context

- **Repository:** `<absolute path>`
- **Change:** <pull request link, or "local branch">
- **Branch:** `<branch to check out before fixing>`
- **Reviewed version:** `<full commit SHA>` <add "plus uncommitted changes" if there were any>
- **Diff:** `<command that shows the reviewed diff>`
- **Checked against:** <PRD path, issue link, pull request description, or standards files>

Line numbers match the reviewed version. If the code has moved since, search for the quoted code. Confirm that a problem still exists before fixing it.

To work through this file: fix every `must fix` finding, and ask the user about every `requires input` finding before changing anything for it. Then set each finding you fixed or the user skipped to `resolved`, with a `Resolution` line under `Status`.

## Findings

### <Prefix>1. <The problem, as a plain sentence>

<The explanation paragraph.>

- **Status:** <must fix | requires input | resolved>
- **Resolution:** <only when resolved: "fixed in `<commit SHA>`", "skipped: <the user's reason>", or "no longer present at `<commit SHA>`">
- **Where:** `<path:line>`, `<path:line>`
- **Expected:** <the requirement or standard, quoted, with its source. For a smell, its name. For a bug no requirement covers, the correct behavior.>
- **Fix:** <what to change, specific enough to start on. For requires input: the question, the options, and the one you recommend.>
- **Done when:** <a test, command or behavior that shows it is fixed>
- **Tests:** <left out by the reviewer; `tdd` adds it>

```<language>
<the few lines of code at fault, copied exactly. Leave the block out if code is missing.>
```
````

With no findings, write "No problems found." under `## Findings`.
