---
name: principle-make-it-reversible
description: >-
  Limit the impact of changes and establish a way to recover.
  Use before destructive operations, migrations, production rollouts,
  permission changes or disclosure of sensitive data.
metadata:
  version: "0.5.0"
---

# Make It Reversible

## Intent

Protect the people, data and systems affected by a change. Establish what
can be undone and what will remain visible or lost.

## When to apply

Use when a mistake could destroy data, expose information, interrupt service
or affect others. Match safeguards to the impact. An ordinary local text
edit with a known diff rarely needs a separate recovery plan.

## Classify by the worst plausible effect

- **Low** — isolated, reversible edit. Preserve the baseline and check the diff.
- **Medium** — dependency or shared behavior change. Preview the impact,
  check compatibility and rehearse undo in isolation where practical.
- **High** — production, availability or unique data at risk. Use a limited
  rollout, observable stop threshold and tested recovery.
- **Irreversible** — permanent loss or disclosure. Prefer a reversible
  substitute. Identify residual consequences and require explicit authority
  covering them. Do not proceed if a required safeguard is missing.

High and irreversible operations require Critical handling in Mars.
Use Standard for medium risk. Low risk alone does not establish Quick.
Start with a dry run when supported. Check what the preview cannot prove.
If the effect is uncertain, investigate before choosing a lower level.

## How to apply

1. Identify the exact targets, owners, dependencies and current state.
   Confirm authorization and use the least access needed. Keep secrets out
   of logs, previews, backups without protection and external tools.
1. Prefer a preview, isolated copy, transaction, quarantine or small rollout.
   Define a stop condition and a check for unaffected resources.
1. Specify the recovery action and who can run it. Before risking unique
   data, test restoration in isolation and check the restored contents.
   Account for writes since the backup and incompatible schema changes.
1. If a required safety check fails or the target changes, stop that action.
   Recheck before proceeding. For an inherently irreversible effect, state
   the residual impact and confirm it is explicitly authorized. Seek a
   revised decision if the approved scope does not cover it.
1. Check the target again immediately before acting. If the stop condition
   occurs, pause further changes. Recover only within authorization and
   verify the recovered state. Preserve unrelated work.

## Common mistakes

Reverting code cannot unsend a message, revoke a copy of a secret or restore
deleted rows. A backup file alone proves little. Never test recovery over
the live original or bypass a failed safety check.

## Verification

Compare affected and protected resources with the baseline. Report the
recovery path, what was actually tested and any irreversible effects.

## Examples

See [worked examples](references/examples.md).
