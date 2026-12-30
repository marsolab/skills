# Surgical Changes examples

## A shared file

**Avoid.** Restore the whole file after a formatter changes it.

**Prefer.** Compare with the original diff. Remove only the formatting
changes you introduced. Preserve the staged and unstaged edits.

## A nearby defect

**Avoid.** Fix an unrelated date parser during a label change.

**Prefer.** Change the label and its assertion. Report the parser problem
separately. Leave the parser untouched.

## Regeneration during a concurrent edit

**Avoid.** Accept every formatter and lockfile difference.

**Prefer.** Re-read current input. Preserve concurrent changes and regenerate
only required outputs. Compare serialized fields with an old reader. Pause if
another edit changes the same contract.
