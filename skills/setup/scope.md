# Setup step: scope

Learn which files the agent may read and change, and save it in the `scope` section of `.nightcrawler/setup.json`. Follow the [playbook's rules](SKILL.md#rules-every-step-follows).

## Answers

```json
"scope": {
  "off_limits": ["secrets/", ".env*"],
  "read_only": ["infra/", "*.lock", "db/migrations/"],
  "work_only_in": ["services/billing/", "tests/billing/"]
}
```

| Field | Meaning |
|---|---|
| `off_limits` | Never read or change. |
| `read_only` | Read freely, never change. |
| `work_only_in` | Change files only under these paths. This is the strictest option: save it only when the user asks for it. |

Paths are `.gitignore`-style patterns, relative to the project root. `.nightcrawler/` is never in scope, since nightcrawler writes its specs there.

## Facts

Look for likely candidates to suggest:

- secrets: `.env*`, `secrets/`, `*.pem`, `*.key`
- infrastructure: `infra/`, `terraform/`, `k8s/`, `.github/workflows/`
- lockfiles
- migrations
- vendored or generated code (look for "generated" headers and `vendor/`)
- paths with their own owners in `CODEOWNERS`
- scope rules already in the repo's agent instructions

## Ask

1. Paths that are off limits: never read or changed.
2. Paths that are read-only.
3. Should changes be limited to certain paths only?

Recommend from what you found, and say why ("`infra/` is Terraform owned by @platform in CODEOWNERS"). For every pattern, list two or three real files it matches, and say if a pattern matches nothing. A typo here means the rule protects nothing.

## Rules text

Render these lines in this order, and leave out any line whose answer is empty:

```
# File scope

- Off limits, never read or change: {off_limits as `a`, `b`}.
- Read-only, never change: {read_only as `a`, `b`}.
- Change files only under: {work_only_in as `a`, `b`}.
- These are .gitignore-style patterns from the project root. If a task needs a file outside these limits, stop and ask the user.
```

Leave out the last line when the three before it are all empty.
