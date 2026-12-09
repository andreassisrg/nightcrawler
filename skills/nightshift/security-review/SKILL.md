---
name: security-review
description: "Review a change for security holes someone could exploit: injection, broken access control, exposed data or secrets, unsafe dependencies, resource abuse. Writes review/security-review.md in the shared finding format, ready for tdd. Use for /security-review, or for a security review of a branch or PR."
---

# Security review

Find the vulnerabilities this change adds or exposes, and show each one well enough that the fixer trusts it. A finding nobody can exploit is noise: it costs a full `tdd` and `implement` round for nothing.

Follow [review-process.md](../../../shared/review-process.md). The file is `review/security-review.md`, with findings numbered `S1`, `S2`. If the project has a security policy (`SECURITY.md`, a threat model, compliance notes), add it to the documents. The brief:

> Read `architecture.md`'s Blast radius and Architecture sections first if they exist: they name the providers, data and trust boundaries the change crosses. Start at every entry point the change adds or touches: HTTP handlers, CLI arguments, message consumers, file and upload parsers, webhooks, config and environment reads. Follow untrusted data from there to where it is used, and look for:
>
> - **Injection**: SQL or NoSQL, shell, templates, path traversal, SSRF, unsafe deserialization, unescaped output (XSS).
> - **Access control**: a missing authentication or authorization check; an id from the request used without checking who owns it; a privilege change.
> - **Data exposure**: secrets in code, config or logs; personal data in logs, errors or responses; responses that return more fields than the caller needs.
> - **Crypto and sessions**: hand-made crypto, weak randomness for tokens, tokens that never expire, comparisons that leak timing.
> - **Dependencies**: packages added or upgraded. Run the project's audit tool if it has one (`npm audit`, `pip-audit`, `osv-scanner`, `cargo audit`), and check for unpinned versions and install scripts.
> - **Resource abuse**: loops, sizes or queries driven by input with no limit; no rate limit on a costly or login endpoint.
> - **Unsafe defaults**: debug mode, CORS `*`, verbose errors, permissive file modes.
>
> In each finding's paragraph, give the attack: who sends what, through which entry point, and what they get. Then its severity (critical, high, medium, low). Under `Expected`, name the security property and its source: the repo's security policy if it has one, else the OWASP category.
>
> Use `must fix` when the attack is reachable and the fix is clear. Use `requires input` when whether it is exploitable depends on deployment facts you can't see, or when the fix changes behavior users rely on. Leave out anything you can't trace to a reachable path; name what you checked and found safe in the summary paragraph instead.
>
> Where it is cheap, prove the worst finding: a test or script that sends the payload to the local code. Never send anything to a deployed system.
