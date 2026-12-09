---
name: grill-me
description: Grill the user relentlessly about a plan, decision, idea, new feature implementation, or bug fix. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases.
---

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round: number each question and give your recommended answer. Then wait for the user's answers before the next round.

Format a round like so:

```
❓ **Q1** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

Word each question so "yes" accepts your recommended answer.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. Each round must contain only one question. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent to find it; don't ask the user for anything you could look up yourself. Don't block on it: a running exploration is an unsettled prerequisite, so only the questions downstream of it wait for the sub-agent to report; ask the rest of the frontier now. The _decisions_ are the user's: put each to them and wait.

The session is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.

The response must only contain rounds, and must follow the round template. Do not add extra-paragraphs or prolix conversation.

When a fact arrives that undermines an answered question, don't silently keep or change the answer. Put it back in the next round as a reopened question, saying what changed and giving a new recommendation.

At the end, make a summary of all common understanding. Do not save this to memory, but suggest the next skills, checking each on its own, so both can apply:

- `to-hotfix`, when production is harmed now and the real fix can't ship in time.
- `to-prd`, when there is code to change for good, including the real fix behind a hotfix.

When both apply, suggest them both. When neither does, say no work is needed.
