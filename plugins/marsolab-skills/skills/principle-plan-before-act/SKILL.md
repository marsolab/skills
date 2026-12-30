---
name: principle-plan-before-act
description: >-
  Inspect context, clarify intent and match planning to the risk.
  Use when the user requests a plan, when a change involves unresolved
  decisions, or during the planning phase of Mars.
metadata:
  version: "0.5.0"
---

# Plan Before Act

## Intent

Understand the problem and why it matters. Match planning to the risk.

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
1. Name the goal, exclusions, steps and acceptance checks. Identify the
   decision each open question changes. Skip questions with no effect.
   Challenge both the user's premise and your own preferred approach.

## Approval

Under Mars, follow its mode and let Mars handle approval. When used alone,
apply the same decision rules.

- **Quick** only for a directly requested, unambiguous, low-risk, local,
  easily reversible edit with an exact target and a direct check. Give
  one line describing both and proceed. Exclude conflicting work, shared
  contracts, installs, external effects, sensitive data and requests to wait.
- **Standard** for other routine changes. Give a short plan and wait for
  approval.
- **Critical** for high or irreversible risk. Include affected resources,
  possible loss, recovery and stop conditions. Obtain explicit approval
  covering the risks before acting.

Reuse approval for unchanged work. A clarification alone grants none.
If risk, target or scope changes, pause and agree on the revised part.
A request for a plan ends at the plan.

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
