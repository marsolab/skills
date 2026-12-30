---
name: principle-surgical-changes
description: >-
  Protect existing work and limit changes to the agreed task. Use before
  editing a working tree, when making a focused fix, and when reviewing
  a diff for unrelated changes.
metadata:
  version: "0.5.0"
---

# Surgical Changes

## Intent

Every edit must serve the agreed goal. Preserve work that belongs to others.

## When to apply

Use before editing, while making changes, and during the final review.

## How to apply

1. Identify the affected behavior and files. In Git inspect `git status --short`,
   `git diff`, and `git diff --cached`. Note untracked files and existing edits
   in the relevant paths. Outside Git, inspect the original files first.
1. Follow local style. Keep existing formatting and public contracts unless
   the task requires changing them. If overlapping edits conflict with the
   task, clarify ownership before replacing them.
1. Remove unused code and imports made obsolete by your changes. Mention
   unrelated issues separately and leave them untouched.

## Check impact beyond the diff

Trace callers, readers and writers before changing defaults, public APIs,
serialized data or storage. Test old consumers when compatibility matters.
Stop and replan if the impact exceeds the approved scope.

Re-read affected lines just before writing and compare them with the
baseline. Keep concurrent changes. Reapply your patch to the new state
only when intent is clear. Pause overlapping edits when it is uncertain.

Regenerate outputs with the project's tool only when the input changed
or the task requires it. Review lockfile and generated changes against
their inputs. Separate required updates from incidental tool churn.
Inspect staged, unstaged and untracked changes again before delivery.

## Common mistakes

Avoid adjacent refactors, whole-file formatting, and broad restore commands.
A file can contain both user edits and your own edits.

## Verification

Compare the final state with the starting state, including new files.
For each changed block, identify the requirement it serves. Undo only your
own unrelated changes. Check that prior work remains intact.

## Examples

See [scope and ownership examples](references/examples.md).
