---
name: principle-prove-its-done
description: >-
  Define success criteria, design enforceable guarantees, and check outcomes.
  Use when modeling state, validating inputs, designing types, handling
  retries, reproducing bugs, interpreting measurements, or verifying a result.
metadata:
  version: "0.3.0"
---

# Prove It's Done

## Intent

State what must hold. Enforce it where possible. Verify the outcome that
matters to the user.

## When to apply

Start during planning. Revisit the guarantees when implementing and testing.
For a small edit, a direct inspection may be enough.

## How to apply

1. Pair each outcome with a check and a pass condition. Resolve unclear
   targets with the user. Include the checks in the agreed plan.
1. Record the initial state when it helps comparison. Reproduce reported
   failures before editing when possible. Record any reproduction limits.
1. Choose only the relevant guides below. Prefer a simple local change
   when it protects the same guarantee.
1. Run the checks on the actual result. Check affected existing behavior.
   If a check fails, validate the check, fix the cause within scope, and
   repeat affected checks. Change approach if progress stalls. Agree on
   material changes to the plan before proceeding.

## Choose evidence

- [Model the Domain](references/domain-modeling.md) for states, transitions,
  and rules that must always hold.
- [Boundary Discipline](references/boundaries.md) for incoming data,
  adapters, trust changes, and external errors.
- [Type System Discipline](references/type-system.md) for ambiguous values,
  incompatible units, or missing variants.
- [Make Operations Idempotent](references/idempotency.md) for retries,
  interrupted writes, or duplicate delivery.
- [Prove It Works](references/verification.md) for direct observation and
  regression tests.
- [Explain the Number](references/measurements.md) for performance claims,
  comparisons, and evaluation scores.

## Common mistakes

Do not lower the target after a failure. A type cannot validate external
data by itself. Passing tests can miss the reported failure. Never repeat
a live side effect to demonstrate retry safety.

## Verification

Continue until the required checks pass or a concrete blocker prevents
progress. Report expected and observed results with evidence. Identify
inconclusive measurements, blocked checks, and what would unblock them.
Claim success only when all required outcomes are confirmed.

## Examples

See [worked examples](references/examples.md).
