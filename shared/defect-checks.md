# Defect checks

The defect classes that human reviewers and later QA found in work that had
already passed build, tests and self-review. Implementers apply them before
handoff; reviewers apply them independently to the complete diff.

First list what the change alters: rules, contracts, states, writes, jobs and
statements. For each item, take the checks that apply. Try to break it; do not
confirm that it looks right. Settle a check with a test, a run or a trace through
named code lines. "Tests pass" settles nothing on its own.

- **Sibling paths.** A gate, filter, type, limit or formula changed in one place:
  search for every other place that must agree. Follow the user's whole screen or
  flow, not the edited route. Two figures shown together must use the same rule.
- **Every exit.** Whatever the success path sets, sends, stores or releases:
  check each error, early return, not-found, timeout and cancellation. A promise
  such as "never cached" or "always logged" covers those responses too.
- **Check, then write.** A value read and validated before a separate write: name
  the concurrent writer that can change it in between, including from another
  endpoint, job, webhook or replica. Require a lock both sides take, a constraint
  or a conditional write. Look for full-row updates that restore stale columns and
  for deletes that race an insert. Exercise it on the real database.
- **Failure that only logs.** After each swallowed error, name who retries. Check
  that the work is not marked done, that the caller is not told it succeeded, and
  that returning the error does not undo or repeat an external effect.
- **Way back and existing data.** For each block, cancel, disconnect, archive or
  expiry, walk the return path and every reason that leads there. For each
  attribute that can change later, check records written under the old value.
- **Long and repeated work.** Use the largest supported input and the smallest
  provider budget. Check partial failure, resume point, retryable errors, overall
  deadline, one tenant starving others, several replicas, shutdown midway, and
  passes that write or loop when nothing changed.
- **Fakes.** For each fake or stub the evidence depends on, name the real rule it
  omits: quota, uniqueness, locking, ordering, counts, latency. Model that rule or
  mark the behavior unverified.
- **Configuration and rollout.** Missing or malformed required settings, old
  replicas against the new schema, migration cost and order, indexes no query uses.
- **Statements.** Compare comments, API docs, error messages and the PR description
  with the code, including claims that something cannot happen or was verified.

For the reasoning behind the write, job and rollout checks, read the
[data guide](guides/data.md); for rules and states, the [domain guide](guides/domain.md).

Report the coverage in a few lines: changed item, checks applied, evidence, and
what stays unverified. Omit classes that do not apply. A clean result is valid;
an unexamined class is a limitation, not a clean result.
