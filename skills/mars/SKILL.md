---
name: mars
description: >-
  Coordinate planning, scoped implementation, and verification. Use when
  the user invokes /mars or selects Mars to take a task from an unclear
  goal to an approved plan and a verified result.
metadata:
  version: "0.2.0"
---

# Mars

## Intent

Use four principles to agree on the outcome, make the smallest sufficient
change, and show how the result meets the user's goal.

## When to apply

- `/mars` — Use the current task if clear. Otherwise ask what to solve and why.
- `/mars <task>` — Start with the supplied task.
- On resume, check current state against prior decisions. Reuse valid approvals
  and evidence. Repeat checks if the relevant inputs changed.

## How to apply

Load the named skills from the installed collection. If any are missing,
identify them and explain how to install the complete Mars plugin or the
missing standalone skills. Do not claim to have applied missing instructions.

1. **Understand.** Use `principle-plan-before-act` to inspect context and
   resolve uncertainties. Keep read-only requests read-only.
1. **Choose.** Apply `principle-keep-it-simple` to compare viable options.
   Recommend the simplest one that meets the goal.
1. **Agree.** Use `principle-goal-driven-execution` to pair outcomes with
   checks. Include these in the plan. Mars owns the single approval request.
   Wait for approval before implementation. Stop at the plan for plan-only
   requests.
1. **Implement.** Apply `principle-surgical-changes` within the approved scope.
   If the approach, risk, or scope changes materially, explain the difference
   and agree on the revised plan before proceeding.
1. **Verify.** Return to `principle-goal-driven-execution`. Correct failures
   within scope and repeat affected checks. Review the final changes against
   the approved plan.

## Common mistakes

Do not ask for approval at each step. Do not treat a question about the plan
as approval. Add or change principles only at the user's request.

## Verification

Report the outcome first. Summarize the checks, evidence, and remaining
limitations. Distinguish blocked work from completed work.

## Examples

See [approval and resumption examples](references/examples.md).
