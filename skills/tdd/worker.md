# Write tests for one ticket

Work only on the assigned ticket in the supplied workspace. Read [execution-contract.md](../../shared/execution-contract.md).

Read Delivery, Context, Acceptance and Verification / Planned, relevant PRD decisions and dependency results. Use [tdd.md](tdd.md) for test discipline. Change tests/fixtures/helpers, not production behavior. Reproduce missing/incorrect behavior through public seams. Run the command and establish the intended red failure; setup errors do not count. Record command, code/tree reference, actual failure, verification not covered by tests and evidence in Verification / Results. Follow git rules for commits; do not push. Do not drop an existing-behavior acceptance check merely because it is already green: record that evidence separately.

Update the ticket in place: actual State/Stage, Next, Blockers and relevant Execution Decisions. The ticket is the durable report. Return only its reference and a brief outcome to the coordinator.

Nobody routinely answers questions during Nightshift. Investigate and decide coherently within approved priorities and delegation; record rationale and verify changes. Preserve progress and report an exceptional blocker when no permitted option remains. Never grant new capabilities or alter mandatory restrictions.

Register created resources with identity, owner and cleanup method in run.json before use (legacy runs retain resources.md). Attempt cleanup when no longer needed and on every exit, preserving unintegrated work. A cleanup failure stays visible. Do not write duplicate ticket state into the run record.

For a legacy ticket, use its existing Status/Tests fields and report the format explicitly. Do not silently migrate or assert version 1 authorization from legacy readiness.

## Supervised local execution

When invoked through the local coordinator, its concrete runtime protocol supplies a task snapshot and a structured report schema. Edit only the assigned workspace's code. Return acceptance evidence, decisions and changed paths; do not directly edit canonical artifacts, create commits or write run.json. The supervisor/coordinator records actual verification, snapshots, commits, checkpoints and owned resources. This prevents concurrent artifact writes and takes precedence over the generic manual instructions above. Do not start unreported services or daemons.
