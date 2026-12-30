# Decisions and resumption

## Decide once

Read the latest user instruction and relevant constraints. Establish the
goal, exclusions and existing authority. Apply these rules in order.

1. Cancellation stops new work. Do not infer permission to reverse an
   operation that has already completed.
1. A request for analysis ends with analysis. For a plan, describe the
   safeguards needed for later implementation without running the change.
1. Compare consequences against the risk levels in Make It Reversible.
   A small production switch can be Critical. A reversible dependency
   update usually needs Standard because it changes the build.
1. Skip a new approval only for a matching prior decision or a qualifying
   Quick edit. An explicit request to wait overrides Quick. If a safe
   alternative changes the agreed outcome, ask before switching.
1. If a test fails, check the test and isolate the cause. Return to planning
   for a material change. Never weaken a check to close the task.

## Save context without writing project files

For longer work, keep a short internal checkpoint at meaningful transitions.
Include the goal and exclusions, decisions and approvals with their scope,
completed actions and exact identifiers, evidence tied to inputs, blockers
and the next safe step. Omit secrets. Do not create a project log by default.

On resume, check current instructions, target identity, local changes and
any remote job first. Reuse verified work. If context was lost, reconstruct
it from reliable records and ask only about missing material decisions.
Never infer approval from a partial diff or retry an unknown side effect.

## Example

The user approved a release of revision A. Upload timed out. Look up the
tag, remote job and archive before retrying. If the archive matches A,
verify and finish. If the tag now points to B, preserve both records and
stop publication. Explain the discrepancy before proposing a correction.
