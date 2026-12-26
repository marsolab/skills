---
name: principle-plan-before-act
description: >-
  Inspect context, clarify intent, compare options, and agree on a plan.
  Use when the user requests a plan, when a change involves unresolved
  decisions, or during the planning phase of Mars.
metadata:
  version: "0.2.0"
---

# Plan Before Act

## Intent

Understand the problem and why it matters. Agree on the solution before
you implement it.

## When to apply

Use before changing a system or revising an agreed approach. For a request
for analysis alone, deliver the analysis without starting implementation.

## How to apply

1. Read relevant instructions, code, tests, and prior decisions first.
1. Check assumptions against evidence. If you see a missed problem, explain
   its impact. Ask only questions that context cannot resolve. Wait for
   answers that affect the decision.
1. Compare viable options against the same requirements. Give the benefit
   and cost of each. Recommend one and explain why. If only one fits,
   explain the constraint that rules out alternatives.
1. State the scope, steps, success criteria, and checks. Ask for approval
   once and wait. Under Mars, return the proposal to Mars for this step.
   Reuse approval for an unchanged plan.

## Presentation

Follow [ASD-STE100](https://www.asd-ste100.org/) writing guidance. Use
simple words and short sentences. Give one instruction per sentence.

- Simple change — a few lines.
- Decision — a compact comparison table.
- Complex architecture or workflow — prefer an interactive HTML diagram.
  Copy the [offline template](assets/plan.html) to a separate output file.
  Replace the sample data with the actual options, steps, and checks.
  Escape untrusted text in HTML. Keep the template intact. Test the controls
  and share a short summary with the file. If HTML is unavailable, use text.

## Common mistakes

Avoid invented alternatives, questions answered by the repository, and
implicit approval. A diagram is a decision aid. It cannot grant approval.

## Verification

Can the user see what changes, why, what stays out of scope, and how to
check success? Resolve missing decisions before implementation.

## Examples

See [planning examples](references/examples.md).
