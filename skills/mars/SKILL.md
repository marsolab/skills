---
name: mars
description: >-
  Coordinate planning, implementation, and verification. Use when the user
  invokes /mars or selects Mars. Route relevant work to Go, SQLite, macOS
  cleanup, prompt refinement, or expert consultation skills.
metadata:
  version: "0.3.2"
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

## Choose skills

Start with the four principles below. Select additional skills by the
requested outcome. Read only those needed for the current step. A mention
of a technology in an example or draft does not activate its workflow.

- `refine` — Select Rewrite when the requested output is a prompt.
  Return the edited text and stop before planning or executing the draft.
  Otherwise select Clarify only if context leaves a material user decision.
  Carry its task brief forward internally. Resume the original task without
  asking the user to paste a prompt. Skip Refine when the goal is clear.
- `advisor` — Use consult for an expert question, challenge for a premise,
  review for an artifact, debug for a blocker, or decide for alternatives.
  Choose stronger, independent, or diverse separately. Consult on request
  or when another perspective could change a consequential decision.
  Respect delegation, isolation, model approval, and cost limits. If
  unavailable, label any self-check and leave required external review open.
  Mars retains plan approval, implementation, and verification.
- `golang` — Use for Go code, modules, tooling, concurrency, tests, and
  performance. Check the project's Go version and conventions first.
- `sqlite` — Use for SQLite schemas, queries, locks, migrations, and recovery.
  Establish database constraints before recommending changes.
- `mactidy` — Use for macOS development disk or memory audits and cleanup.
  Default to inspection. Check before installing tools on a read-only task.
  Never infer cleanup permission from a performance issue or a full disk.

Combine skills when the work spans domains. For a Go service using SQLite,
inspect both connection handling and database behavior. Present one plan
and one verification report. For unrelated tasks use the principles alone.

If a required skill is missing, name it and suggest installing the Mars
plugin or the individual skill. Continue independent work. Report any
checks you could not perform.

## How to apply

1. **Understand.** Use `principle-plan-before-act` to inspect context and
   resolve uncertainties. Reuse answers from Refine. A clarification
   does not approve implementation. Keep read-only requests read-only.
1. **Choose.** Apply `principle-keep-it-simple` to compare viable options.
   Recommend the simplest one that meets the goal.
1. **Agree.** Use `principle-prove-its-done` to pair outcomes with
   checks. Include these in the plan. Mars owns the single approval request.
   Wait for approval before implementation. Stop at the plan for plan-only
   requests.
1. **Implement.** Apply `principle-surgical-changes` within the approved scope.
   Use the relevant guides for state, boundaries, types, and retries.
   If the approach, risk, or scope changes materially, explain the difference
   and agree on the revised plan before proceeding.
1. **Verify.** Return to `principle-prove-its-done` for direct checks and
   measurement analysis. Correct failures within scope. Repeat affected
   checks and review the changes against the plan.

When using Advisor, give it the relevant Refine decisions and observed
facts. Keep hypotheses separate. Compare recommendations with the simplest
viable option and the agreed scope. Verify claims with Prove It's Done.
For advice-only requests, return the assessment and stop.

## Common mistakes

Do not ask for approval at each step. Do not treat a question about the plan
as approval. Add or change principles only at the user's request.

## Verification

Report the outcome first. Summarize the checks, evidence, and remaining
limitations. Distinguish blocked work from completed work.

## Examples

See [routing, approval and resumption examples](references/examples.md).
