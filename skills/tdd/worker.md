# Test one ticket

Work in the assigned ticket/worktree using [tdd.md](tdd.md). Read acceptance,
scenarios and existing test seams. Write the smallest useful reproduction of the
missing behavior and run it. Distinguish intended red from setup failures; retain
already-green regression evidence.

Record the command, code reference, result, uncovered checks and next action in
the ticket. Keep fixtures realistic and comparisons stable across per-request IDs,
timestamps and other incidental output unless that output is the requirement.

When assigned only tests, hand the ticket and worktree back after verified red;
do not implement the feature. When working inside an implementer, continue through
green and acceptance. Test corrections remain allowed against requirements.
Use a short native handoff, not a JSON worker-report contract.
