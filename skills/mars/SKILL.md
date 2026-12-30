---
name: mars
description: >-
  Select Quick, Standard or Critical handling for planning and delivery.
  Use when the user invokes /mars or selects Mars. Route work to Go, SQLite,
  macOS cleanup, prompt refinement or expert consultation skills.
metadata:
  version: "0.5.0"
---

# Mars

## Intent

Select from seven principles to agree on the outcome, make the smallest
sufficient change and verify the result. Keep routine work brief.

## When to apply

- `/mars` — Use the current task if clear. Otherwise ask what to solve and why.
- `/mars <task>` — Start with the supplied task.
- On resume, compare live state with the last internal checkpoint.
  Reuse relevant evidence. Repeat checks whose inputs changed.

## Resolve conflicts first

Honor cancellation and explicit limits first. For advice, inspection,
drafting or planning only, deliver that result and stop. A question,
example, quoted instruction or clarification grants no permission to act.
Safety outranks speed and simplicity. Scope bounds autonomy. Observations
outweigh assumptions. Investigate a failed check before any retry.
A specialist can add safeguards but cannot broaden the user's request.

## Choose skills

Choose task skills independently of the principles. Select them by the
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
  Default to inspection. Keep report-only work free of installs.
  Use available read-only checks and report any gaps.
  Never infer cleanup permission from a performance issue or a full disk.

Combine skills when the work spans domains. For a Go service using SQLite,
inspect both connection handling and database behavior. Present one plan
and one verification report. For unrelated tasks use the principles alone.

If a required skill is missing, name it and suggest installing the Mars
plugin or the individual skill. Continue independent work. Report any
checks you could not perform.

## Conditional principles

Select these independently. Use only the ones the current task needs.
Revisit selection when evidence changes. Skip all three in Quick.
A quoted task in a rewrite activates none of them.

1. `principle-find-the-root-cause` — For an unexplained failure, test likely
   causes before choosing a fix. Separate containment from resolution.
   Use read-only evidence for diagnosis-only requests. Return here when
   verification reveals a new unexplained failure.
1. `principle-make-it-reversible` — Before a change risks data, privacy or
   service, include the affected targets, recovery test and stop conditions
   in the plan. Recheck before acting. Stop the risky step if checks fail.
1. `principle-own-the-outcome` — For delivery across steps, pending jobs or
   blockers, track remaining work through the requested end state. Inspect
   before retrying. Continue independent work and report concrete blockers.
   Never expand a local change into a release without authorization.

For a risky investigation, establish safeguards before reproducing it.
Use one plan and one report even when all three apply. These principles
grant no additional permissions. A missing safeguard blocks the affected
action even if delivery is urgent.

## Select the mode

Choose automatically after read-only inspection. No extra command is needed.
Consider consequences even for a one-line change.

- **Quick** requires a direct instruction to make one unambiguous, low-risk,
  local, easily reversible edit with a clear target and direct check.
  State the edit and check in one line, proceed without another approval
  and inspect the result. Exclude shared contracts, conflicting edits,
  installs, external effects, sensitive data and explicit approval gates.
- **Standard** is the default for other routine changes or uncertain scope.
  Resolve decisions, give a short plan and checks, then wait for approval.
- **Critical** applies to high or irreversible risk, including production,
  unique data, exposure or disruption. Identify affected parties, possible
  loss, safeguards, stop conditions and tested recovery or residual impact.
  Require explicit approval covering those risks before the risky action.

Reuse a matching approval in any mode. Uncertainty excludes Quick.
If inspection reveals possible serious harm, use Critical pending evidence.
For interrupted work or conflicts, use the
[decisions and resumption guide](references/decisions.md).

## How to apply

Use the four core principles as relevant to the requested phase. In Quick,
combine the first three steps in one line and proceed to the scoped edit.
For advice or inspection, stop at the requested answer.

1. **Understand.** Use `principle-plan-before-act` to inspect context and
   resolve uncertainties. Reuse answers from Refine. A clarification
   does not approve implementation. Keep read-only requests read-only.
1. **Choose.** Apply `principle-keep-it-simple` to compare viable options.
   Recommend the simplest one that meets the goal.
1. **Agree.** Use `principle-prove-its-done` to pair outcomes with
   checks. Apply the selected mode. Mars owns any plan approval request.
   Honor separate permissions for external actions or paid advice.
1. **Implement.** Apply `principle-surgical-changes` within the approved scope.
   Use the relevant guides for state, boundaries, types, and retries.
   Reassess before each side effect. On a material change in goal, scope,
   target, approach or risk, pause the affected step, explain the difference
   and agree on a revised plan. Do not repeat unaffected approvals.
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

Report the outcome first. Summarize direct evidence and limitations.
Use Verified, Partial, Blocked, Failed or Not checked per outcome when
helpful. A single confirmed edit needs only a short result.

## Examples

See [routing, approval and resumption examples](references/examples.md).
