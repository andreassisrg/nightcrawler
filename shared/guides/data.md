# Data and distribution

Use this for anything stored, shared, queued, cached or sent over a network. Reliability,
scale and ease of change are properties to state with numbers, not adjectives.

## Model and ownership

- Name the system of record for each fact. Everything else, such as caches, search
  indexes, aggregates and copies, is derived: say how it is updated, how stale it may be
  and how to rebuild it.
- Choose the model from the access patterns: main reads, writes, sizes and growth. Each
  index serves a named query and costs every write.
- Let the database enforce what it can: uniqueness, references, ranges, not null.
- Record event time and processing time separately when lateness matters.

## Transactions and concurrency

- Know the isolation level actually in use. Read committed does not stop lost updates or
  a decision based on data another transaction is changing.
- For each read followed by a dependent write, choose one: atomic update, conditional
  write on a version, row lock taken by every writer, constraint, or serializable
  isolation with retry.
- When a rule spans rows that may not exist yet, a row lock cannot protect it. Use a
  constraint, a lock on the parent or serializable isolation.
- Keep transactions short. Do not hold one across a network call.
- A distributed lock can expire while its holder is paused. Where a second holder would
  do harm, use a fencing token or a conditional write at the resource.

## Messages, retries and providers

- Assume delivery at least once, out of order and late. Make consumers idempotent with a
  stable key, stored in the same transaction as the effect.
- A database write and a message or provider call do not commit together. Use an outbox
  or a reconciliation job, and define what is seen if one half is missing.
- A timeout means unknown, not failed. Check or repeat with the same idempotency key.
- Every remote call has a timeout within the caller's deadline. Retry only what is safe
  and temporary, with a limit, growing waits and random spread. Retry at one layer.
- Bound every queue, pool and batch, and decide what happens when it is full. Isolate
  tenants and dependencies so one cannot use up everything.
- Stop calling a dependency that keeps failing, and state the degraded behavior.

## Change over time

- Old and new versions run together during a rollout. Both must read what the other
  writes. Add, backfill, switch readers, then remove in a later release.
- Migrations state their locks, duration on real sizes, and way back. Backfills run in
  resumable batches.
- Long jobs save progress, resume, tolerate one bad item and make no write when nothing
  changed.
- Do not order events between machines by wall clock.

## Scale and operation

- Use measured or stated load: rate, size, fan-out, largest tenant. Look at p95 and p99,
  since averages hide the slow requests.
- Prefer one database and one process until a number shows they are not enough.
- Log and measure what tells an operator the feature is failing: lag, age of the oldest
  item, retries, rejected work, reconciliation differences.
