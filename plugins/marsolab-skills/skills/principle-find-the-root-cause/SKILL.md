---
name: principle-find-the-root-cause
description: >-
  Trace a failure to a cause and separate fixes from temporary relief.
  Use for unexplained regressions, recurring incidents, flaky tests, or
  a failed check whose cause could change the solution.
metadata:
  version: "0.5.0"
---

# Find the Root Cause

## Intent

Explain how a specific condition produces the observed failure. A useful
diagnosis predicts what will change when that condition is removed.

## When to apply

Investigate when the cause is uncertain. For a known cause with direct
evidence, reuse that evidence. Skip diagnosis for routine feature work.

## How to apply

1. State the expected and observed behavior, affected inputs, environment
   and last known good result. Separate observations from assumptions.
1. Reproduce the smallest failing case safely. If replay risks live effects,
   use a fixture, sanitized trace or read-only comparison. Record gaps.
1. List plausible explanations. For each, predict a distinguishing result.
   Start with the cheapest safe check that could disprove the leading one.
1. Trace the first divergence from a working case. Change one condition at
   a time. Account for contributing factors and conflicting evidence.
1. Explain the mechanism and propose a focused fix. Respect the requested
   scope. For urgent containment, state what it buys, when to remove it
   and what remains unknown.

## When a hypothesis fails

For complex incidents use a short table with each hypothesis, prediction,
actual evidence and verdict (supported, rejected or open). Compare the
last working revision with the failing one on equivalent inputs. A first
bad revision narrows the search but does not explain the mechanism.

Stop speculative edits when a prediction fails. Remove only your own
unsuccessful experiment, restore a known baseline and choose a check
that separates the remaining explanations. If factors interact, test
each alone and together. Report confidence and unresolved alternatives.

## Common mistakes

A higher timeout, more memory or a green retry can hide the symptom.
A recent deployment alone does not establish cause. Do not invent a second
hypothesis when the failure is already explained.

## Verification

When authorized to fix, check that the same case fails before and passes
after the change. Check a nearby working case and retain a regression test
when useful. If evidence is incomplete, state the strongest supported
hypothesis and the next discriminating check.

## Examples

See [worked examples](references/examples.md).
