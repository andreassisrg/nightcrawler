---
name: perf-review
description: "Review a change for performance and cost at the load it will really get: slow queries, N+1 calls, unbounded work, blocking I/O, memory growth, heavy payloads and bundles, wasted renders. Writes review/perf-review.md in the shared finding format, ready for tdd. Use for /perf-review, or for a performance review of a branch or PR."
---

# Performance review

Find what will make this change slow or expensive at the load it will actually get. Scale decides what matters: a loop over ten items is fine, and the same loop over every row of a growing table is not. A finding that saves microseconds nobody notices costs a full `tdd` and `implement` round for nothing.

Follow [review-process.md](../../../shared/review-process.md). The file is `review/perf-review.md`, with findings numbered `P1`, `P2`. When the brief's measurements need the app or a database running, follow _When the review runs the app_ as well. The brief:

> First settle the scale: requests per second, rows, items per request, payload sizes, how often each changed path runs. Take it from the PRD's non-functional requirements, `architecture.md`, documented budgets (SLOs, bundle limits), and what the code and schema show. Write the numbers you used, marked **verified** or **assumed**, in the summary paragraph.
>
> Then walk each path the change adds or touches, hottest first, and look for:
>
> - **Data access**: N+1 queries or calls; queries with no index for their filter or sort; unbounded reads with no pagination or limit; transactions or locks held across slow work.
> - **Algorithms**: work that grows faster than the input (nested loops, repeated scans, sorting in a loop) on input that can be large.
> - **I/O and concurrency**: blocking calls on a request path or event loop; sequential calls that could run together; calls to a provider with no timeout; retries with no backoff.
> - **Memory**: whole files or result sets loaded at once; caches and collections that only grow; listeners or timers never released.
> - **Payloads and network**: responses that send more than the caller uses; missing compression or caching headers; chatty request waterfalls.
> - **Frontend**, when the change has one: bundle size added by new dependencies; renders repeated on every keystroke or item; layout shifts; large unoptimized images.
> - **Cost**: work that bills per call or per byte (a paid provider, egress, logs) multiplied by the load.
>
> In each finding's paragraph, give the cost at the scale you settled: what runs how many times, and what it costs in time, memory or money. Measure the worst finding when it is cheap to do locally: `EXPLAIN` on the query, a benchmark, a bundle-size command, a profile. Put the measurement in the paragraph and its output in `review/evidence/`. Never load-test a deployed system.
>
> Use `must fix` when the change breaks a written budget or requirement, or clearly regresses a path that already works, and the fix is clear. Use `requires input` when the impact depends on a scale you had to assume, or the fix trades something away (a cache that can serve stale data, a new index that slows writes). Input an attacker controls to exhaust resources belongs to `security-review`: leave it to that review.
