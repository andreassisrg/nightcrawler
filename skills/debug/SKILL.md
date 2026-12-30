---
name: debug
description: "Find the demonstrated root cause of a bug, failing or flaky test, or performance regression before fixing it. Use for /debug, or when something is broken, throwing, slow or intermittent."
---

# Debug

Find the cause first. A request to explain or investigate ends with the diagnosis; fix
only when the request includes fixing. For urgent production harm, use
[to-hotfix](../to-hotfix/SKILL.md) to contain it and continue here for the cause.

1. **Reproduce.** Build the fastest check that fails on this exact symptom: a test, a
   request, a replayed input, a loop for intermittent failures. Record how often it
   fails. If it cannot be reproduced, collect better evidence and say so.
2. **Narrow.** Read the whole error. Compare with a working case, recent changes and
   environment. Check values at each boundary, or bisect commits or input, until one
   component turns correct input into a wrong result.
3. **Explain.** Write one hypothesis that accounts for every observation and predicts
   something new. Change one thing to test it. Discard it when the prediction fails.
4. **Confirm.** You can turn the failure on and off through the cause. Ask why the
   defect was possible and why no test caught it.
5. **Fix at the source.** Through [implement](../implement/SKILL.md): a regression test
   that fails first, then the smallest fix. Search for the same mistake elsewhere with
   [defect checks](../../shared/defect-checks.md). Remove temporary instrumentation.

For concurrency, timing or data problems, read
[data and distribution](../../shared/guides/data.md). A longer timeout, sleep, retry or
broader catch is not a fix until the cause shows that waiting is correct.

After three failed fixes, or when each fix moves the problem elsewhere, stop patching.
Revisit the design with [architect](../architect/SKILL.md) and the evidence collected.

Redact secrets from output. Report symptom, cause with evidence, fix and verification,
marking anything still inferred.
