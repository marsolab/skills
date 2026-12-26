---
name: principle-goal-driven-execution
description: >-
  Define observable success criteria and verify outcomes. Use before
  implementation, when reproducing a bug, when measuring performance or
  testing retries, and before reporting a task as complete.
metadata:
  version: "0.2.0"
---

# Goal-Driven Execution

## Intent

Decide how to recognize success before implementation. Keep working until
the checks confirm the goal or a concrete blocker prevents progress.

## When to apply

Use during planning to define checks and during execution to collect evidence.

## How to apply

1. Pair each required outcome with a check and a pass condition. Ask about
   unclear targets. Include the pairs in the plan.
1. Establish a baseline where useful. For a bug, reproduce it before the fix
   when possible. Record the failure or the reason you could not reproduce it.
1. Exercise the changed behavior or inspect the delivered artifact directly.
   Compare actual and expected results. Check affected existing behavior too.
1. If a check fails, verify the check itself. Identify the cause, fix it
   within scope, and rerun affected checks. If progress stalls, change the
   approach. Agree on material scope changes first.

## Special cases

- **Measurements.** Define the metric, unit, threshold, and workload before
  testing. Compare repeated runs under the same conditions. Explain what
  drove the change and distinguish hypotheses from measured facts. If normal
  variation could explain the difference, report it as inconclusive.
- **Retries.** Derive the next action from current state. In an isolated
  test, repeat a completed operation and resume an interrupted one. Verify
  the same final state without duplicate effects.

## Common mistakes

Passing tests can miss the user's failing path. Do not lower a target to
make a check pass. Never repeat a live side effect to prove retry safety.

## Verification

For each criterion, report the expected outcome, observed result, and
evidence. Claim completion only when all required checks pass. If blocked,
state the obstacle, what remains unverified, and what would unblock it.

## Examples

See [verification examples](references/examples.md).
