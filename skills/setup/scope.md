# Scope

Read existing harness/project restrictions and saved `.nightcrawler/setup.json.scope`
answers before proposing changes. Save only relevant gaps the user accepts:

| Field | Meaning |
|---|---|
| `off_limits` | Paths that cannot be read or changed. |
| `read_only` | Paths that can be read but not changed. |
| `work_only_in` | Explicitly requested restriction on writable paths. |

Use project-relative patterns and check what they match. Ownership, generated
files and infrastructure conventions inform recommendations; they do not create
user restrictions automatically. Apply mandatory limits to the execution agreement,
including its artifact location. Never silently exempt Nightcrawler's own files.

Agreed capability use may proceed within scope without repeated permission.
Availability alone does not expand authority. Preserve coherent technical adaptation
inside the approved behavior, contracts, security requirements and limits.
